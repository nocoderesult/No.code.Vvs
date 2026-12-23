"""Vocea personajului: replică → audio + cuvinte cu timpi + forme de gură (vizeme) + volum pe cadru.

Motoare:
  elevenlabs – ElevenLabs v4 prin fal.ai (calitate top, râde/oftează din etichete ca [laughs]); costă puțin per replică
  piper      – voce locală, gratuită (EN + RO), fără râs natural; râsul și icnetul se fac din sunete separate
Etichete acceptate în text: [laughs] [chuckles] [gasps] [sighs] [whispers] (Piper le transformă în sunete).
Timpii cuvintelor vin de la ElevenLabs sau, pentru Piper, din Whisper (care verifică și ce s-a auzit).
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import subprocess
import unicodedata
import urllib.request
import wave
from pathlib import Path

import numpy as np

from .util import ROOT, log

SR = 44100
FPS = 30
TAG_RE = re.compile(r"\[(laughs|laugh|chuckles|gasps|gasp|sighs|sigh|whispers|excited|shouting)\]", re.I)

PIPER_VOICES = {"en": "en_US-joe-medium", "ro": "ro_RO-mihai-medium"}
ELEVEN_VOICES = {"en": "Charlie", "ro": "Charlie"}

_whisper = None
# modelul care verifică ce s-a auzit; „large-v3-turbo” e mult mai sigur pe română (mai lent)
WHISPER_MODEL = __import__("os").environ.get("WHISPER_MODEL", "small")

# OmniVoice (k2-fsa; codul Apache 2.0, modelul CC BY-NC, doar necomercial): rulează în mediul lui separat (torch), în loturi, prin studio/omni_batch.py.
# speak(engine="omni") doar citește fișierul generat dinainte și face restul (cuvinte, vizeme, volum).
OMNI_DIR = ROOT / "voices" / "omni"


def omni_path(text: str, lang: str, voice: str = "blup") -> Path:
    key = hashlib.sha1(f"omni|{lang}|{voice}|{text}".encode()).hexdigest()[:12]
    return OMNI_DIR / f"{lang}_{voice}_{key}.wav"

NUMBER_WORDS = {
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "hundred", "thousand", "percent",
    "unu", "una", "doi", "doua", "trei", "patru", "cinci", "sase", "sapte", "opt", "noua", "zece", "suta", "sute", "mie",
    "procent", "la",
}


CIFRE = {w: str(i + 1) for lista in ("unu doi trei patru cinci sase sapte opt noua zece", "one two three four five six seven eight nine ten") for i, w in enumerate(lista.split())}


def _norm(w: str) -> str:
    w = unicodedata.normalize("NFKD", w.lower())
    w = "".join(c for c in w if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9']", "", w)


# ------------------------------------------------------------------ audio utilitare
def _read_mono(path: Path, sr: int = SR) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def _write_wav(path: Path, x: np.ndarray, sr: int = SR):
    x = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def _trim(x: np.ndarray, thr: float = 0.012) -> np.ndarray:
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx):
        return x
    a, b = max(0, idx[0] - int(0.02 * SR)), min(len(x), idx[-1] + int(0.06 * SR))
    return x[a:b]


def _pitch(x: np.ndarray, factor: float) -> np.ndarray:
    """Schimbă tonul (și viteza) prin reeșantionare simplă."""
    n = int(len(x) / factor)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


# ------------------------------------------------------------------ sunete non-verbale (pentru Piper)
def _gasp() -> np.ndarray:
    t = np.arange(int(SR * 0.42)) / SR
    rng = np.random.default_rng(3)
    n = rng.standard_normal(len(t)).astype(np.float32)
    # inspirație: zgomot filtrat cu „formant” care urcă, atac rapid
    env = np.minimum(t / 0.05, 1) * np.exp(-np.maximum(t - 0.18, 0) / 0.08)
    f = 900 + 1600 * t / 0.42
    tone = 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR)
    y = np.convolve(n, np.ones(6) / 6, mode="same") * 0.5 + tone * 0.4
    return (y * env * 0.5).astype(np.float32)


def _sigh() -> np.ndarray:
    t = np.arange(int(SR * 0.7)) / SR
    rng = np.random.default_rng(5)
    n = np.convolve(rng.standard_normal(len(t)), np.ones(14) / 14, mode="same")
    env = np.minimum(t / 0.08, 1) * np.exp(-t / 0.35)
    return (n * env * 0.6).astype(np.float32)


_KOKORO = None


def _kokoro_synth(text: str, voice: str = "af_heart", speed: float = 1.0) -> np.ndarray:
    """Kokoro-82M (Apache 2.0) prin ONNX: voce engleză naturală, gratuită, pe procesor."""
    global _KOKORO
    from kokoro_onnx import Kokoro  # import târziu: pachet opțional

    if _KOKORO is None:
        d = ROOT / "voices" / "kokoro"
        _KOKORO = Kokoro(str(d / "kokoro-v1.0.onnx"), str(d / "voices-v1.0.bin"))
    samples, sr = _KOKORO.create(text, voice=voice, speed=speed, lang="en-us")
    y = np.asarray(samples, dtype=np.float32)
    return np.interp(np.linspace(0, len(y) - 1, int(len(y) * SR / sr)), np.arange(len(y)), y).astype(np.float32)


def _piper_synth(text: str, lang: str, length_scale: float = 0.93) -> tuple[np.ndarray, int]:
    from piper import PiperVoice, SynthesisConfig  # import târziu: pachet opțional

    voice = PiperVoice.load(str(ROOT / "voices" / f"{PIPER_VOICES[lang]}.onnx"))
    cfg = SynthesisConfig(length_scale=length_scale, noise_scale=0.8, noise_w_scale=0.95)
    chunks = [c.audio_int16_array.astype(np.float32) / 32768 for c in voice.synthesize(text, syn_config=cfg)]
    sr = voice.config.sample_rate
    y = np.concatenate(chunks) if chunks else np.zeros(1, np.float32)
    return np.interp(np.linspace(0, len(y) - 1, int(len(y) * SR / sr)), np.arange(len(y)), y).astype(np.float32), SR


def _laugh(lang: str) -> np.ndarray:
    """Râs din silabe „ha” cu ton și lungimi diferite (nu sună a robot care citește „ha ha ha”)."""
    base, _ = _piper_synth("Ha!", "en", 0.8)
    base = _trim(base)
    out = []
    for i, (p, gain) in enumerate([(1.18, 1.0), (1.10, 0.95), (1.22, 1.0), (1.05, 0.85), (0.98, 0.7)]):
        syl = _pitch(base, p)[: int(0.16 * SR)]
        syl *= np.hanning(len(syl)) ** 0.3 * gain
        out += [syl, np.zeros(int(SR * (0.035 + 0.01 * i)), np.float32)]
    return np.concatenate(out)


def _piper_line(text: str, lang: str) -> tuple[np.ndarray, list[dict]]:
    parts = TAG_RE.split(text)
    audio, events, pos = [], [], 0
    i = 0
    while i < len(parts):
        chunk = parts[i]
        if i % 2 == 1:
            tag = chunk.lower()
            if tag.startswith("laugh") or tag == "chuckles":
                x = _laugh(lang)
                events.append({"t": pos / SR, "type": "laugh", "dur": len(x) / SR})
            elif tag.startswith("gasp"):
                x = _gasp()
                events.append({"t": pos / SR, "type": "gasp", "dur": len(x) / SR})
            elif tag.startswith("sigh"):
                x = _sigh()
                events.append({"t": pos / SR, "type": "sigh", "dur": len(x) / SR})
            else:
                x = np.zeros(0, np.float32)
            audio += [x, np.zeros(int(SR * 0.06), np.float32)]
            pos += len(x) + int(SR * 0.06)
        elif chunk.strip():
            x, _ = _piper_synth(chunk.strip(), lang)
            x = _trim(x)
            audio += [x, np.zeros(int(SR * 0.05), np.float32)]
            pos += len(x) + int(SR * 0.05)
        i += 1
    y = np.concatenate(audio) if audio else np.zeros(SR // 2, np.float32)
    return y, events


# ------------------------------------------------------------------ ElevenLabs prin fal.ai
def _eleven_line(text: str, lang: str, voice: str, out: Path) -> tuple[np.ndarray, list[dict], list[dict]]:
    from .fal_pack import fal

    res = fal("elevenlabs/tts/eleven-v4", {"text": text, "voice": voice, "language_code": lang, "stability": 0.3,
                                          "timestamps": True, "output_format": "mp3_44100_128"}, wait=300)
    mp3 = out.with_suffix(".src.mp3")
    mp3.write_bytes(urllib.request.urlopen(res["audio"]["url"], timeout=120).read())
    y = _read_mono(mp3)
    words = []
    for w in res.get("timestamps") or []:
        txt = w.get("text") or w.get("word") or ""
        if txt.strip() and not TAG_RE.fullmatch(txt.strip()):
            words.append({"text": txt.strip(), "start": float(w.get("start", 0)), "end": float(w.get("end", 0))})
    return y, words, []


# ------------------------------------------------------------------ timpii cuvintelor (Whisper) + verificare
def _whisper_words(y: np.ndarray, lang: str) -> list[dict]:
    global _whisper
    from faster_whisper import WhisperModel

    if _whisper is None:
        _whisper = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
    x16 = np.interp(np.linspace(0, len(y) - 1, int(len(y) * 16000 / SR)), np.arange(len(y)), y).astype(np.float32)
    segs, _ = _whisper.transcribe(x16, language=lang, word_timestamps=True, vad_filter=False)
    return [{"text": w.word.strip(), "start": float(w.start), "end": float(w.end)} for s in segs for w in s.words]


def _align(script: str, heard: list[dict], total: float) -> tuple[list[dict], float]:
    """Pune cuvintele din scenariu (scrise corect) pe timpii auziți de Whisper. Întoarce și cât s-a potrivit."""
    words = [w for w in TAG_RE.sub(" ", script).split() if _norm(w)]
    heard = [w for w in heard if _norm(w["text"]) not in ("ha", "hah", "haha", "he", "heh", "fa")]
    a = [_norm(w) for w in words]
    b = [_norm(w["text"]) for w in heard]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times: list[tuple[float, float] | None] = [None] * len(words)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
            for k in range(i2 - i1):
                times[i1 + k] = (heard[j1 + k]["start"], heard[j1 + k]["end"])
        elif tag == "replace" and j2 > j1:
            st, en = heard[j1]["start"], heard[j2 - 1]["end"]
            n = i2 - i1
            for k in range(n):
                times[i1 + k] = (st + (en - st) * k / n, st + (en - st) * (k + 1) / n)
    # golurile: interpolare între vecini
    for i, tm in enumerate(times):
        if tm is None:
            prev_end = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), 0.0)
            nxt = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), total)
            times[i] = (prev_end, max(prev_end + 0.12, min(nxt, prev_end + 0.4)))
    # cât de clar s-a auzit: asemănare pe litere (mai corect decât pe cuvinte întregi, mai ales în română)
    match = difflib.SequenceMatcher(a="".join(a), b="".join(b), autojunk=False).ratio() if a else 1.0
    # Whisper scrie numerele cu cifre („100 %”); nu le socotim greșeli de pronunție
    if any(any(ch.isdigit() for ch in w) for w in b):
        a2 = [w for w in a if w not in NUMBER_WORDS]
        b2 = [w for w in b if not any(ch.isdigit() for ch in w)]
        if a2:
            match = max(match, difflib.SequenceMatcher(a="".join(a2), b="".join(b2), autojunk=False).ratio())
        a3 = [CIFRE.get(w, w) for w in a]  # „Patru!” auzit „4.” e auzit corect
        match = max(match, difflib.SequenceMatcher(a="".join(a3), b="".join(b), autojunk=False).ratio())
    return [{"text": w, "start": round(t[0], 3), "end": round(t[1], 3)} for w, t in zip(words, times)], match


# ------------------------------------------------------------------ vizeme
_V = {
    "a": "AI", "ă": "AI", "â": "AI", "î": "AI", "e": "E", "i": "E", "y": "E", "o": "O", "u": "U", "w": "U",
    "m": "MBP", "b": "MBP", "p": "MBP", "f": "FV", "v": "FV", "l": "L", "n": "L", "t": "L", "d": "L", "ț": "CDG",
    "s": "CDG", "ș": "CDG", "z": "CDG", "c": "CDG", "g": "CDG", "k": "CDG", "j": "CDG", "h": "CDG", "r": "L",
    "x": "CDG", "q": "CDG",
}


VOWEL_HOLD = {"AI": 2.2, "O": 2.2, "E": 1.8, "U": 1.8}


def _visemes(words: list[dict], events: list[dict]) -> list[dict]:
    out = [{"t": 0.0, "v": "X"}]
    for w in words:
        letters = [c for c in w["text"].lower() if c in _V]
        # litere duble / mute (ex. „th”, „ee”) — păstrăm schimbările, nu fiecare literă
        seq = []
        for c in letters:
            v = _V[c]
            if not seq or seq[-1] != v:
                seq.append(v)
        if not seq:
            continue
        dur = max(0.05, w["end"] - w["start"])
        # vocalele țin mai mult decât consoanele (în vorbire, cam de două ori): gura stă deschisă pe vocală și trece
        # repede prin consoane, nu le dă tuturor literelor același timp
        wts = [VOWEL_HOLD.get(v, 1.0) for v in seq]
        acc = 0.0
        for v, wt in zip(seq, wts):
            out.append({"t": round(w["start"] + dur * acc / sum(wts), 3), "v": v})
            acc += wt
        out.append({"t": round(w["end"], 3), "v": "X"})
    for e in events:
        if e["type"] == "laugh":
            n = int(e["dur"] / 0.1)
            for i in range(n):
                out.append({"t": round(e["t"] + i * 0.1, 3), "v": "AI" if i % 2 == 0 else "E"})
            out.append({"t": round(e["t"] + e["dur"], 3), "v": "X"})
        elif e["type"] == "gasp":
            out.append({"t": round(e["t"], 3), "v": "O"})
            out.append({"t": round(e["t"] + e["dur"], 3), "v": "X"})
    out.sort(key=lambda v: v["t"])
    # fără „X” între două foneme apropiate (gura nu se închide între toate cuvintele)
    clean = []
    for i, v in enumerate(out):
        if v["v"] == "X" and i + 1 < len(out) and out[i + 1]["t"] - v["t"] < 0.09:
            continue
        clean.append(v)
    return clean


def _amp(y: np.ndarray) -> list[float]:
    hop = SR // FPS
    n = int(np.ceil(len(y) / hop))
    pad = np.pad(y, (0, n * hop - len(y)))
    rms = np.sqrt((pad.reshape(n, hop) ** 2).mean(axis=1))
    ref = np.percentile(rms[rms > 1e-4], 92) if np.any(rms > 1e-4) else 1.0
    a = np.clip(rms / (ref + 1e-6), 0, 1)
    a = np.convolve(a, [0.25, 0.5, 0.25], mode="same")
    return [round(float(v), 3) for v in a]


# ------------------------------------------------------------------ API public
def speak(text: str, lang: str, out_dir: Path, engine: str = "auto", voice: str | None = None) -> dict:
    """Generează replica și întoarce un SpeechTrack (calea audio e relativă la out_dir)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{engine}|{lang}|{voice}|{text}".encode()).hexdigest()[:12]
    wav = out_dir / f"v_{lang}_{key}.wav"
    meta = wav.with_suffix(".json")
    if meta.exists() and wav.exists():
        return json.loads(meta.read_text())
    used = engine
    words: list[dict] = []
    events: list[dict] = []
    if engine in ("auto", "elevenlabs"):
        try:
            y, words, events = _eleven_line(text, lang, voice or ELEVEN_VOICES.get(lang, "Charlie"), wav)
            used = "elevenlabs"
        except Exception as e:  # noqa: BLE001
            if engine == "elevenlabs":
                raise
            log(f"    ElevenLabs indisponibil ({str(e)[:90]}) → folosesc vocea gratuită Piper")
            used = "piper"
    if engine == "kokoro":
        used = "kokoro"
        y = _kokoro_synth(text, voice or "af_heart")
    if engine == "omni":
        used = "omni"
        src = omni_path(text, lang, voice or "blup")
        if not src.exists():
            raise FileNotFoundError(f"lipsește {src.name}: rulează întâi studio/omni_batch.py pentru replica „{text}”")
        y = _trim(_read_mono(src))
    if used in ("piper", "auto"):
        used = "piper"
        # Piper citește cuvintele scrise cu majuscule literă cu literă; accentul rămâne doar în subtitrări
        tts_text = re.sub(r"\b[A-ZĂÂÎȘȚ]{2,}\b", lambda m: m.group(0).lower(), text)
        y, events = _piper_line(tts_text, lang)
    peak = np.max(np.abs(y)) or 1.0
    y = (y / peak * 0.89).astype(np.float32)
    y = np.concatenate([np.zeros(int(SR * 0.04), np.float32), y, np.zeros(int(SR * 0.12), np.float32)])
    shift = 0.04
    for e in events:
        e["t"] += shift
    _write_wav(wav, y)
    total = len(y) / SR
    heard = _whisper_words(y, lang)
    if used == "elevenlabs" and words:
        words = [{**w, "start": w["start"] + shift, "end": w["end"] + shift} for w in words]
        match = 1.0
    else:
        words, match = _align(text, heard, total)
    # niciun cuvânt nu se suprapune peste un râs/icnet (Whisper greșește timpii lângă sunetele non-verbale)
    for e in events:
        a, b = e["t"], e["t"] + e["dur"]
        for w in words:
            if a - 0.05 <= w["start"] < b:
                ln = max(0.12, w["end"] - w["start"])
                w["start"] = round(b + 0.02, 3)
                w["end"] = round(max(w["end"], w["start"] + min(ln, 0.45)), 3)
        for i in range(1, len(words)):
            if words[i]["start"] < words[i - 1]["end"]:
                words[i]["start"] = words[i - 1]["end"]
                words[i]["end"] = max(words[i]["end"], words[i]["start"] + 0.1)
    heard_text = " ".join(w["text"] for w in heard)
    track = {
        "audio": wav.name, "duration": round(total, 3), "engine": used, "text": text, "lang": lang,
        "words": words, "visemes": _visemes(words, events), "amp": _amp(y), "events": events,
        "heard": heard_text, "match": round(match, 2),
    }
    meta.write_text(json.dumps(track, ensure_ascii=False))
    if match < 0.6:
        log(f"    ⚠ vocea nu sună clar ({match:.0%} potrivire): „{heard_text}” — reformulează replica")
    return track
