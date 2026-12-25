"""Vocea lui Blup în engleză, jucată din interiorul modelului Kokoro-82M (Apache 2.0), fără filtru de ton la sfârșit.

Modelul lucrează în trei pași: cât ține fiecare sunet, ce melodie are vorba (F0, în Hz), apoi sunetul însuși. Îl deschidem între pași și îi dăm altă
melodie: mai sus și mai largă. Glasul de personaj mic (tractul vocal mai scurt) iese din viteza de redare, cu duratele lungite dinainte exact cu
atât: cuvintele rămân la aceeași secundă ca în replica veche, deci buzele din filmele deja randate se potrivesc.

De ce: filtrul de până acum (rubberband ×1,12) strica vocea. Pe UTMOS22 (cât de firesc sună o voce sintetică, 1–5): 4,2 vocea din care porneam,
2,7 după filtru, 4,0 jucată de aici; glasul celui mic, 1,4–2,1 cu filtru, 3,4 de aici (docs/GRESELI.md, 4.29).

  pip install onnx==1.23.2                          # deschide modelul (voices/kokoro/)
  python -m studio.kids_kokoro aduce                # nota de naturalețe (UTMOS22, MIT, 411 MB) în voices/utmos/
  python -m studio.kids_kokoro refa SET [SET:CHEIE,CHEIE …]     # reface replicile EN ale unor seturi, la aceleași durate"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import voice

ROOT = Path(__file__).resolve().parent.parent
CACHE, KOKORO, NOTA = ROOT / "voices" / "cache", ROOT / "voices" / "kokoro", ROOT / "voices" / "utmos" / "utmos22_strong.onnx"
VOCE, RATA = "af_heart", 24000
INALT, TRACT = 315, 1.10  # glasul lui Blup: înălțimea (Hz; în română are 325) și cât de scurt e tractul vocal față de al vocii din model
VARIANTE = ((1.25, 0, 1), (1.40, 0, 1), (1.05, 0, 1), (1.25, 3, 1), (1.25, 6, 1))  # (cât se întinde melodia, stilul luat de la o replică mai lungă cu atâtea foneme, tractul)
REZERVE = ((1.25, 0, 1.06), (1.25, 0, .95), (1.40, 0, 1.10), (1.05, 3, 1.05), (1.05, 0, .91))  # se încearcă doar când nicio variantă nu se aude exact
LA_FEL = {"blew": "blue", "read": "red", "won": "one", "to": "two", "too": "two", "for": "four", "ate": "eight", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six",
          "7": "seven", "8": "eight", "9": "nine", "10": "ten", "blub": "blup", "blupp": "blup"}  # Whisper le scrie altfel, dar se aud la fel
CAP_, COADA = .040, .120  # tăcerea dinainte și de după replică, ca la voice.speak
D, F0, TARIE, TEXT = "/encoder/Round_output_0", "/encoder/Reshape_output_0", "/encoder/Reshape_1_output_0", "/encoder/MatMul_1_output_0"


# ---------------------------------------------------------------- modelul deschis
@lru_cache(None)
def _deschis() -> dict:
    """Modelul, tăiat în trei: „dur” (textul → duratele), „mel” (→ melodia și tăria), „sun” (→ sunetul). Puse cap la cap dau exact modelul întreg."""
    import onnx
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    from onnx.utils import Extractor

    m = onnx.load(str(KOKORO / "kokoro-v1.0.onnx"))
    for n in (D, F0, TARIE, TEXT): m.graph.value_info.append(onnx.helper.make_tensor_value_info(n, onnx.TensorProto.FLOAT, None))
    e = Extractor(m); taie = {"dur": (["tokens", "style", "speed"], [D]), "mel": (["tokens", "style", D], [TEXT, F0, TARIE]), "sun": (["style", TEXT, F0, TARIE], ["audio"])}
    return {**{k: ort.InferenceSession(e.extract_model(*v).SerializeToString(), _optiuni(), providers=["CPUExecutionProvider"]) for k, v in taie.items()},
            "kokoro": Kokoro(str(KOKORO / "kokoro-v1.0.onnx"), str(KOKORO / "voices-v1.0.bin"))}


def _optiuni():
    import onnxruntime as ort

    o = ort.SessionOptions(); o.log_severity_level = 3; o.intra_op_num_threads = 2; return o


@lru_cache(4096)
def _intrari(text: str):
    k = _deschis()["kokoro"]; t = k.tokenizer.tokenize(" ".join(k.tokenizer.phonemize(text, "en-us").split())); return np.array([[0, *t, 0]], np.int64), len(t)


def _stil(n: int):
    v = _deschis()["kokoro"].get_voice_style(VOCE); return np.asarray(v[min(n, len(v)) - 1], np.float32).reshape(1, 256)


def _melodie(tok, st, d): return _deschis()["mel"].run(None, {"tokens": tok, "style": st, D: d})


def _sunet(st, a, f, n): return _deschis()["sun"].run(None, {"style": st, TEXT: a, F0: f, TARIE: n})[0].reshape(-1)


@lru_cache(4096)
def _ca_in_model(text: str, viteza: float):
    """Replica așa cum o spune modelul: duratele, apoi unde începe și cât ține vorba (biblioteca taie tăcerea de la capete)."""
    from kokoro_onnx.trim import trim

    tok, n = _intrari(text); st = _stil(n); d = _deschis()["dur"].run(None, dict(tokens=tok, style=st, speed=np.array([viteza], np.float32)))[0]
    t, (cap, _) = trim(_sunet(st, *_melodie(tok, st, d))); return d, int(cap), len(t)


def pe_masura(d: np.ndarray, phi: float) -> np.ndarray:
    """Duratele (cadre de 25 ms) înmulțite cu phi, cu rotunjirea dusă mai departe, ca niciun cuvânt să nu alunece."""
    return np.maximum(np.diff(np.round(np.r_[0, np.cumsum(d.reshape(-1))] * float(phi))), 1).astype(np.float32).reshape(d.shape)


def _intins(q: np.ndarray, d0: np.ndarray, d1: np.ndarray, n: int) -> np.ndarray:
    """Curba q (două valori pe cadru), mutată de pe duratele d0 pe duratele d1."""
    u = np.interp(np.arange(n) + .5, 2 * np.r_[0, np.cumsum(d1.reshape(-1))], 2 * np.r_[0, np.cumsum(d0.reshape(-1))]) - .5; return np.interp(u, np.arange(q.size), q.reshape(-1)).astype(np.float32).reshape(1, n)


def rosteste(text: str, inalt: float = INALT, intins: float = 1.25, tract: float = TRACT, viteza: float = 1.0, stil: int = 0, cap_=CAP_, coada=COADA) -> np.ndarray:
    """Replica la voice.SR, cu vorbele unde sunt în varianta neschimbată a modelului: `cap_` secunde dinainte, replica, `coada` secunde după.
    Capetele vin tot din model. Melodia și tăria se prezic pe duratele neschimbate și se întind odată cu ele: prezise pe durate mai lungi, tăria
    pornește cu 3–4 sutimi mai devreme și cuvântul capătă o silabă în față („Green!” se auzea „A green”)."""
    d0, cap, lung = _ca_in_model(text, viteza); y = _joc(text, d0, inalt, intins, tract, stil); c, z, k = int(cap_ * voice.SR), int(coada * voice.SR), int(.010 * voice.SR)
    i = round(cap * voice.SR / RATA) - c; m = c + int(lung * voice.SR / RATA) + z; y = np.r_[np.zeros(max(0, -i)), y[max(0, i):max(0, i + m)]]; y = np.r_[y, np.zeros(max(0, m - len(y)))].astype(np.float32); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); return y


def _joc(text: str, d0: np.ndarray, inalt: float, intins: float, tract: float, stil: int) -> np.ndarray:
    """Sunetul întreg al modelului la voice.SR, cu duratele d0 (cadre de 25 ms), melodia și tractul cerute."""
    from scipy.signal import resample_poly

    phi = Fraction(tract).limit_denominator(40); tok, n = _intrari(text); st = _stil(n + stil); d1 = pe_masura(d0, phi); a = _melodie(tok, st, d1)[0]; f, e = (_intins(q, d0, d1, 2 * a.shape[-1]) for q in _melodie(tok, st, d0)[1:]); v = f > 60; x = f.copy()
    x[v] = np.clip(inalt * (f[v] / np.exp(np.median(np.log(f[v])))) ** intins, .48 * inalt, min(620, 1.95 * inalt)) / float(phi)
    r = Fraction(voice.SR, RATA) / phi; return resample_poly(_sunet(st, a, x.astype(np.float32), e).astype(np.float64), r.numerator, r.denominator)


def dupa_pauza(text: str, din: dict, inalt: float, intins: float, tract: float, viteza: float = 1.0, stil: int = 0) -> np.ndarray:
    """Un cuvânt de o silabă, care fusese tăiat dintr-o propoziție (`din`). Singur, modelul îi pune o silabă în față („a small”); tăiat din „We go up!”, se leagă
    de vorba dinainte („wow”). Aici e spus după o pauză („Ready? Up!”), cu duratele din propoziția veche, deci stă pe buzele filmului."""
    d, cap, _ = _ca_in_model(din["text"], din["viteza"] * viteza); w = _intrari(text)[0].reshape(-1)[1:-1]; m = len(w); fr = f"Ready? {text}"
    for q in (din["text"], fr):
        if not np.array_equal(_intrari(q)[0].reshape(-1)[-1 - m:-1], w): raise RuntimeError(f"„{q}” nu se termină cu „{text}”")
    d0 = _ca_in_model(fr, 1.0)[0].copy(); q = d0.reshape(-1); q[-1 - m:-1] = np.maximum(d.reshape(-1)[-1 - m:-1], 1); y = _joc(fr, d0, inalt, intins, tract, stil)
    L = int((CAP_ + (din["b"] - din["a"]) / viteza + COADA) * voice.SR); loc = CAP_ + d.reshape(-1)[:-1 - m].sum() * .025 - cap / RATA - din["a"] / viteza  # unde începe cuvântul în mp3
    fata = min(.02, loc); i, j, k = int((q[:-1 - m].sum() * .025 - fata) * voice.SR), int((loc - fata) * voice.SR), int(.008 * voice.SR); z = y[i:i + L - j].copy(); z[:k] *= np.linspace(0, 1, k); z = np.r_[np.zeros(j), z]; z = np.r_[z, np.zeros(L - len(z))].astype(np.float32); z[-k:] *= np.linspace(1, 0, k); return z


# ---------------------------------------------------------------- alegerea variantei
@lru_cache(None)
def _nota():
    import onnxruntime as ort

    return ort.InferenceSession(str(NOTA), _optiuni(), providers=["CPUExecutionProvider"]) if NOTA.exists() else None


def firesc(y: np.ndarray, sr: int = voice.SR) -> float | None:
    """UTMOS22: cât de firesc sună replica, 1–5 (None dacă modelul de notă nu e descărcat)."""
    from scipy.signal import resample_poly

    if _nota() is None: return None
    q = Fraction(16000, sr); x = resample_poly(np.asarray(y, np.float64), q.numerator, q.denominator); t = np.abs(x) > .05 * np.abs(x).max(); x = np.clip(x * .1 / np.sqrt((x[t] ** 2).mean()), -1, 1)
    return float(_nota().run(None, {"wave": x[None].astype(np.float32)})[0].reshape(-1)[0])


def auzit(y: np.ndarray, text: str) -> tuple[float, str]:
    """(1 dacă Whisper aude exact replica, altfel cât se potrivește, cel mult 0,9; ce a auzit)."""
    def simplu(cuv): return "".join(LA_FEL.get(voice._norm(q), voice._norm(q)) for q in cuv)
    voice.WHISPER_MODEL = "large-v3-turbo"; r = voice._whisper_words(np.r_[np.zeros(4410, np.float32), y, np.zeros(8820, np.float32)], "en"); w = [q["text"] for q in r]
    return (1.0 if simplu(w) == simplu(text.replace("-", " ").split()) else min(.9, voice._align(text, r, len(y) / voice.SR)[1])), " ".join(w)


def pastrata(text: str, ton: float = 1.0, viteza: float = 1.0, din: dict | None = None) -> Path:
    """Unde stă varianta aleasă a unei replici."""
    return CACHE / f"j_{hashlib.sha1(repr((4 if din else 3, text, round(INALT * ton, 1), round(TRACT * ton ** .55, 3), round(viteza, 3), din)).encode()).hexdigest()[:14]}.npy"


def varianta(text: str, ton: float, viteza: float, din: dict | None, v: tuple) -> np.ndarray:
    """Replica rostită cu reglajul v = (întindere, stil, tract)."""
    a = (INALT * ton, v[0], TRACT * ton ** .55 * v[2]); return dupa_pauza(text, din, *a, viteza, v[1]) if din else rosteste(text, *a, viteza, v[1], CAP_ / viteza, COADA / viteza)


def joaca(text: str, ton: float = 1.0, viteza: float = 1.0, din: dict | None = None) -> np.ndarray:
    """Cea mai firească variantă pe care Whisper o aude exact, cu capetele ei. `ton` ridică sau coboară glasul (și scurtează ori lungește tractul vocal): cel
    mic, prietenii, corul, uriașul. Ține locul filtrului `glas()` la replicile în engleză. `din` = propoziția din care e scos cuvântul (vezi `fraza`).
    Rezultatul rămâne în voices/cache/."""
    mem = pastrata(text, ton, viteza, din)
    if mem.exists(): return np.load(mem)
    a = []
    for rand in (VARIANTE, REZERVE):
        c = []
        for v in rand:
            y = varianta(text, ton, viteza, din, v); n = firesc(y); c.append((n or 0.0, v, y))
            if n is None: break
        for n, v, y in sorted(c, key=lambda q: .6 * max(0, 1.25 - q[1][0]) - q[0]):  # o melodie mai plată trebuie să fie vizibil mai firească, ca să fie aleasă
            a.append((*auzit(y, text), n, v, y))
            if a[-1][0] == 1: break
        if a[-1][0] == 1: break
    p, au, n, v, y = max(a, key=lambda q: q[0]); print(f"    „{text}” ×{ton:g}, viteza {viteza:g}: întindere {v[0]}, stil +{v[1]}, tract ×{v[2]}, firesc {n:.1f}, auzit {p:.2f} „{au}”", flush=True)
    mem.parent.mkdir(parents=True, exist_ok=True); np.save(mem, y); return y


def replica(track: dict, ton: float = 1.0, timp: float = 1.0) -> np.ndarray:
    """O replică din pistă, spusă de alt personaj (sau mai rar), cu capetele ca în mp3: locul ei în film rămâne același."""
    y = joaca(track["text"], ton, timp, track.get("fraza")); return y.astype(np.float64) / np.abs(y).max() * .89


def fraza(t: dict, fraze) -> dict | None:
    """Din care dintre propozițiile `fraze`, la ce viteză și din ce loc a fost tăiat cuvântul din pista `t` (se caută în sunetul de atunci)."""
    from scipy.signal import correlate

    brut = CACHE / f"taiat_en_{Path(t['audio']).stem}.wav"
    if not brut.exists(): return None
    v = _citeste(brut)[int(CAP_ * voice.SR):-int(COADA * voice.SR)]; m = v[400:-400]; best = (0.0, None)
    for fr in fraze:
        for viteza in (.75, .92):
            x = voice._kokoro_synth(fr, speed=viteza); c = correlate(x, m, "valid"); e = np.sqrt(np.maximum(np.convolve(x ** 2, np.ones(len(m)), "valid"), 1e-9) * (m ** 2).sum()); i = int(np.argmax(c / e))
            best = max(best, (float((c / e)[i]), {"text": fr, "viteza": viteza, "a": round((i - 400) / voice.SR, 4), "b": round((i - 400 + len(v)) / voice.SR, 4)}), key=lambda q: q[0])
    return best[1] if best[0] > .97 else None


# ---------------------------------------------------------------- seturile de replici
def _citeste(p: Path) -> np.ndarray:
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(voice.SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)


def scrie(y: np.ndarray, dst: Path, ca: Path | None = None):
    """mp3-ul replicii, la tăria celui vechi (`ca`), ca vocea și muzica să rămână la aceeași distanță în formatele vechi."""
    def tare(x): t = np.abs(x) > .10 * np.abs(x).max(); return float(np.sqrt((x[t] ** 2).mean()))
    g = tare(_citeste(ca)) / tare(y) if ca and ca.exists() else 1.0; g = min(g, .97 / float(np.abs(y).max()))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(voice.SR), "-ac", "1", "-i", "-", "-ac", "1", "-b:a", "96k", str(dst)], input=(y * g).astype(np.float32).tobytes(), check=True)


def spune(t: dict, dst: Path, fraze=(), ca: Path | None = None) -> dict:
    """Pune în `dst` replica pistei `t` cu glasul lui Blup. Textul, durata, cuvintele și buzele pistei rămân; se schimbă tăria pe cadre (`amp`)."""
    if fraze:
        if (q := fraza(t, fraze)) is None: raise RuntimeError(f"„{t['text']}”: nu găsesc locul de unde a fost tăiată din {fraze}")
        t = {**t, "fraza": q}; print(f"    „{t['text']}” e scos din „{q['text']}”, {q['a']:.2f}–{q['b']:.2f} s", flush=True)
    y = replica(t); assert abs(len(y) - t["duration"] * voice.SR) < .03 * voice.SR, (t["text"], len(y) / voice.SR, t["duration"]); scrie(y, dst, ca); return {**t, "amp": voice._amp(y.astype(np.float32)), "voce": "blup"}


def refa(seturi: list[str]):
    """Replicile EN ale seturilor („set” sau „set:cheie,cheie”), spuse din nou din model: textul, durata, cuvintele și buzele rămân; se schimbă doar glasul."""
    from .kids_slide_voice import FRAZE

    P = ROOT / "remotion" / "public"
    for s in seturi:
        s, _, doar = s.partition(":"); f = P / "kids" / "v" / "en" / f"{s}.json"; T = json.loads(f.read_text())
        for k, t in T.items():
            if doar and k not in doar.split(","): continue
            if not isinstance(t, dict) or t.get("engine") != "kokoro" or (t.get("voce") == "blup" and not doar): continue
            dst = P / t["audio"]; T[k] = spune(t, dst, FRAZE.get((s, "en"), {}).get(k, ()), dst)
        f.write_text(json.dumps(T, ensure_ascii=False)); print("gata", s, flush=True)


def aduce():
    from huggingface_hub import hf_hub_download

    NOTA.parent.mkdir(parents=True, exist_ok=True); hf_hub_download("OpenVoiceOS-Model-Exports/utmos-onnx", NOTA.name, local_dir=str(NOTA.parent)); print("gata", NOTA)


if __name__ == "__main__":
    aduce() if sys.argv[1] == "aduce" else refa(sys.argv[2:])
