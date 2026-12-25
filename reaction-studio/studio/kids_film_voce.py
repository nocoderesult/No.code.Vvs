"""Vocea unui film, ascultată și aleasă chiar în film. O replică pe care Whisper o aude exact când e singură se poate pierde sub muzică („Two!” se auzea
„Chew!”): aici se ascultă bucata ei din amestecul întreg, iar în engleză replicile neînțelese primesc, pe rând, celelalte variante din kids_kokoro.

  python -m studio.kids_film_voce NUME ro|en DIR [--alege] [--pune FILM]

NUME = modulul de montaj (usa, strans, …). DIR primește muzica, amestecul și, cu --pune, filme/FILM-{limbă}.mp4 cu sunetul nou peste aceeași imagine.
--alege (doar en): varianta găsită intră în mp3-ul replicii (glasul lui Blup) sau în voices/cache/ (alt personaj). Unelte: scripts/voice-setup.sh."""
from __future__ import annotations

import importlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

from . import kids_film_make as K, kids_kokoro as Q, voice

INCERCARI = 14


def piste(M, lang: str) -> tuple[dict, dict]:
    """Replicile filmului și setul fiecăreia."""
    sets = {q: json.loads((K.PUB / "kids" / "v" / lang / f"{q}.json").read_text()) for q in M.SETURI}
    return {k: t for T in sets.values() for k, t in T.items()}, {k: q for q, T in sets.items() for k in T}


def amestec(M, tr: dict, lang: str, d: Path) -> tuple[Path, dict]:
    mu, wav = d / f"muzica_{lang}.wav", d / f"mix_{lang}.wav"
    if not mu.exists(): M.music(mu)
    return wav, M.mix(tr, lang, Path("-"), mu, wav)


def asculta(wav: Path, M, tr: dict, k: str, f: int, lang: str) -> tuple[int, str]:
    """(0–2, ce s-a auzit): 1 dacă bucata replicii e exactă, încă 1 dacă bucata mai lungă începe cu ea."""
    def simplu(c): return [Q.LA_FEL.get(voice._norm(q), voice._norm(q)) if lang == "en" else voice._norm(q) for q in c]
    x = Q._citeste(wav); sr = voice.SR; say = M.SAY.items() if isinstance(M.SAY, dict) else M.SAY; dupa = min([g for _, g in say if g > f] + [10 ** 9]); a = int((f / M.FPS - .12) * sr); d = tr[k]["duration"]
    x = np.r_[x, x]; r = []; t = simplu(tr[k]["text"].replace("-", " ").replace("…", " ").split())
    for b in (min(a + int((d + .45) * sr), int((dupa / M.FPS + .03) * sr)), a + int((d + .75) * sr)):
        r.append(simplu(q["text"] for q in voice._whisper_words(np.r_[np.zeros(6000, np.float32), x[max(0, a):b], np.zeros(12000, np.float32)], lang)))
    return int("".join(r[0]) == "".join(t)) + int(r[1][:len(t)] == t), " ".join(r[0]) + " / " + " ".join(r[1])


def firesti(M, tr: dict, p: dict) -> dict:
    """Nota de naturalețe a fiecărei replici, așa cum sună în film, fără muzică."""
    say = M.SAY.items() if isinstance(M.SAY, dict) else M.SAY; r = {}
    for k, f in say:
        a = int(f / M.FPS * voice.SR); x = np.asarray(p["voce"][a:a + int((tr[k]["duration"] + .12) * voice.SR)], np.float32); r[f"{k} {f}"] = round(Q.firesc(x) or 0, 1) if np.abs(x).max() > 1e-4 else 0
    return r


def alege(M, tr: dict, unde: dict, d: Path) -> None:
    """Replicile EN neînțelese în amestec: variantele vocii, de la cea mai firească, până când una se aude bine."""
    cereri, pus, joaca0 = {}, {}, Q.joaca

    def joaca(text, ton=1.0, viteza=1.0, din=None):
        c = (text, ton, viteza, json.dumps(din)); cereri[c] = 1; return pus[c] if c in pus else joaca0(text, ton, viteza, din)

    Q.joaca = joaca; wav = amestec(M, tr, "en", d)[0]; stare = {}
    for k, f in (M.SAY.items() if isinstance(M.SAY, dict) else M.SAY):
        n, au = asculta(wav, M, tr, k, f, "en"); print(f"  {k} {f} „{tr[k]['text']}” {n}/2: {au}", flush=True)
        if n == 2 or k in stare or (n == 1 and sum(q == k for q, _ in (M.SAY.items() if isinstance(M.SAY, dict) else M.SAY)) > 1): continue
        c = next((q for q in cereri if q[0] == tr[k]["text"]), None); alt = c is not None; c = c or (tr[k]["text"], 1.0, 1.0, json.dumps(tr[k].get("fraza"))); din = json.loads(c[3]); v = []
        for q in Q.VARIANTE + Q.REZERVE:
            y = Q.varianta(c[0], c[1], c[2], din, q)
            for e in (.03, .06, .09) if din else (0,): z = Q._scoate(y, din["a"] / c[2], din["b"] / c[2], e / c[2]) if din else y; v.append(((Q.firesc(z) or 0) - .6 * max(0, 1.25 - q[0]), q, z))
        mp3 = K.PUB / tr[k]["audio"]; stare[k] = {"c": c, "f": f, "v": sorted(v, key=lambda q: -q[0])[:INCERCARI], "bun": (n, None), "mp3": mp3, "vechi": mp3.read_bytes(), "alt": alt}
    for i in range(INCERCARI):
        act = [k for k, s in stare.items() if s["bun"][0] < 2 and i < len(s["v"])]
        if not act: break
        for k in act: _pune(stare[k], stare[k]["v"][i][2], pus, d)
        wav = amestec(M, tr, "en", d)[0]
        for k in act:
            s = stare[k]; n, au = asculta(wav, M, tr, k, s["f"], "en"); print(f"    {k}, varianta {i} {s['v'][i][1]} firesc {s['v'][i][0]:.1f}: {n}/2 {au}", flush=True)
            if n > s["bun"][0]: s["bun"] = (n, i)
    for k, s in stare.items():
        n, i = s["bun"]; s["mp3"].write_bytes(s["vechi"])
        if i is None: print(f"  RĂMÂNE „{tr[k]['text']}” {n}/2", flush=True); continue
        y = s["v"][i][2]; c = s["c"]; np.save(Q.pastrata(c[0], c[1], c[2], json.loads(c[3])), y); print(f"  ALES „{tr[k]['text']}” {n}/2, {s['v'][i][1]}", flush=True)
        if not s["alt"]: z = _pune(s, y, pus, d); g = K.PUB / "kids" / "v" / "en" / f"{unde[k]}.json"; T = json.loads(g.read_text()); T[k]["amp"] = voice._amp(z.astype(np.float32)); g.write_text(json.dumps(T, ensure_ascii=False))
    Q.joaca = joaca0


def _pune(s: dict, y: np.ndarray, pus: dict, d: Path) -> np.ndarray:
    z = y.astype(np.float64) / np.abs(y).max() * .89
    if s["alt"]: pus[s["c"]] = y
    else: v = d / "vechi.mp3"; v.write_bytes(s["vechi"]); Q.scrie(z, s["mp3"], v)
    return z


def pune(film: str, lang: str, wav: Path, d: Path) -> Path:
    """Sunetul nou peste imaginea filmului gata: aceleași cadre, aceeași durată."""
    src, dst = K.PUB.parents[1] / "filme" / f"{film}-{lang}.mp4", d / f"{film}-{lang}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", K.egal(wav), "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(dst)], check=True)
    n = [subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames,duration", "-of", "csv=p=0", str(q)], capture_output=True, text=True, check=True).stdout.strip() for q in (src, dst)]
    if n[0] != n[1]: raise RuntimeError(f"{film}-{lang}: imaginea s-a schimbat ({n[0]} → {n[1]})")
    return dst


if __name__ == "__main__":
    nume, lang, d = sys.argv[1], sys.argv[2], Path(sys.argv[3]); d.mkdir(parents=True, exist_ok=True); M = importlib.import_module(f"studio.kids_film_{nume}"); tr, unde = piste(M, lang)
    if not shutil.which("ffprobe"): sys.exit("lipsește ffmpeg")
    if "--alege" in sys.argv and lang == "en": alege(M, tr, unde, d); tr, unde = piste(M, lang)
    wav, p = amestec(M, tr, lang, d); r = firesti(M, tr, p); print(f"{nume} {lang}: naturalețe {np.mean(list(r.values())):.2f}, cea mai slabă {min(r, key=r.get)} {min(r.values())}", r, flush=True)
    for k, f in (M.SAY.items() if isinstance(M.SAY, dict) else M.SAY):
        n, au = asculta(wav, M, tr, k, f, lang); print(f"  {'✓' if n else '✗'} „{tr[k]['text']}” ({f / M.FPS:.1f} s) {n}/2: {au}", flush=True)
    if "--pune" in sys.argv: print("gata", pune(sys.argv[sys.argv.index("--pune") + 1], lang, wav, d))
