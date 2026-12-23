"""Sunetele lui Blup și jingle-ul seriei „Ghicește!”, sintetizate din cod (originale, fără drepturi de plătit)."""
from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

from .sfx import SR, _env, _hp, _lp, _norm, _saw, _sine, _t

rng = np.random.default_rng(11)


def blup():
    # bula de jeleu: ton care cade repede + un mic „plop” de apă
    t = _t(0.32)
    f = 900 * np.exp(-t / 0.05) + 220
    x = _sine(f, t) * _env(len(t), 0.002, 0.09)
    x += 0.4 * _sine(f * 1.5, t) * _env(len(t), 0.002, 0.04)
    return _norm(x, 0.8)


def jiggle():
    t = _t(0.5)
    f = 260 + 60 * np.sin(2 * math.pi * 22 * t)
    x = _sine(f, t) * _env(len(t), 0.01, 0.2) * (0.6 + 0.4 * np.sin(2 * math.pi * 11 * t))
    return _norm(x, 0.5)


def tick(f0=1800):
    t = _t(0.12)
    x = _sine(f0, t) * _env(len(t), 0.0005, 0.02) + 0.5 * _hp(rng.standard_normal(len(t)), 4000) * _env(len(t), 0.0005, 0.008)
    return _norm(x, 0.6)


def drumroll():
    t = _t(1.0)
    hits = np.zeros(len(t))
    k = 0
    while k < len(t):
        hits[k] = 1.0
        k += int(SR * 0.045)
    x = np.convolve(hits, _lp(rng.standard_normal(1200), 2500) * _env(1200, 0.0005, 0.006), mode="same")
    x *= np.linspace(0.3, 1.0, len(t))
    return _norm(x, 0.55)


def tada():
    t = _t(1.4)
    x = np.zeros(len(t))
    for i, f in enumerate((523, 659, 784, 1047)):
        k = int(SR * i * 0.06)
        tt = t[: len(t) - k]
        tone = _sine(f, tt) + 0.5 * _sine(2 * f, tt) + 0.25 * _sine(3 * f, tt)
        x[k:] += tone * _env(len(tt), 0.003, 0.5 if i == 3 else 0.18)
    return _norm(x, 0.75)


def siren():
    t = _t(1.6)
    f = np.where((t * 2.5) % 1 < 0.5, 740, 990)
    x = 0.6 * _saw(f.astype(float), t) + 0.4 * _sine(f.astype(float), t)
    x = _lp(x, 2600) * _env(len(t), 0.02) * np.minimum(1, (1.6 - t) / 0.2)
    return _norm(x, 0.5)


def chomp():
    x = np.zeros(int(SR * 0.6))
    for k in (0, int(SR * 0.22)):
        t = _t(0.16)
        b = _lp(rng.standard_normal(len(t)), 1500) * _env(len(t), 0.001, 0.04) + 0.6 * _sine(120 + 200 * np.exp(-t / 0.02), t) * _env(len(t), 0.001, 0.05)
        x[k:k + len(t)] += b
    return _norm(x, 0.7)


def roar():
    t = _t(1.1)
    f = 95 + 25 * np.sin(2 * math.pi * 3 * t)
    x = 0.6 * _saw(f, t) + _lp(rng.standard_normal(len(t)), 700) * 0.8
    x = _lp(x, 1400) * _env(len(t), 0.08) * np.minimum(1, (1.1 - t) / 0.35)
    return _norm(np.tanh(2 * x), 0.75)


def honk():
    t = _t(0.5)
    x = (_saw(392, t) + _saw(494, t)) * _env(len(t), 0.01) * np.minimum(1, (0.5 - t) / 0.08)
    return _norm(_lp(x, 2200), 0.6)


def whoosh_dark():
    t = _t(0.5)
    x = rng.standard_normal(len(t))
    x = _lp(x, 900) - _lp(x, 120)
    e = np.sin(np.pi * t / 0.5) ** 2
    return _norm(x * e, 0.55)


def confetti():
    t = _t(0.9)
    x = _hp(rng.standard_normal(len(t)), 5000) * _env(len(t), 0.002, 0.25)
    for i in range(14):
        k = int(rng.uniform(0, 0.6) * SR)
        f = rng.uniform(2000, 4200)
        tt = t[: min(len(t) - k, int(SR * 0.08))]
        x[k:k + len(tt)] += 0.6 * _sine(f, tt) * _env(len(tt), 0.001, 0.02)
    return _norm(x, 0.4)


def buzzer():
    t = _t(0.55)
    f = 155 + 6 * np.sin(2 * math.pi * 30 * t)
    x = np.sign(_sine(f, t)) * 0.5 + 0.5 * _saw(f * 1.01, t)
    x = _lp(x, 1800) * _env(len(t), 0.01) * np.minimum(1, (0.55 - t) / 0.06)
    return _norm(x, 0.6)


def riser():
    t = _t(1.5)
    f = 220 * 2 ** (t / 1.5 * 2)
    x = 0.5 * _sine(f, t) + 0.3 * _sine(f * 1.5, t)
    nz = _hp(rng.standard_normal(len(t)), 2500) * (t / 1.5) ** 2 * 0.6
    x = (x + nz) * (t / 1.5) ** 1.5
    return _norm(x, 0.5)


def rustle(d=0.6, seed=5):
    """Foșnetul tufișului: rafale scurte de zgomot filtrat, ca frunzele scuturate când un animal sare în tufiș sau iese.
    Are generatorul lui de numere, ca să nu schimbe celelalte sunete la o nouă generare."""
    r = np.random.default_rng(seed)
    t = _t(d)
    n = len(t)
    x = np.zeros(n)
    k = 0
    while k < n:
        m = int(SR * r.uniform(0.02, 0.06))
        b = _hp(_lp(r.standard_normal(m), r.uniform(5000, 8500)), r.uniform(1300, 2300))
        x[k:k + m] += (b * np.sin(np.linspace(0, np.pi, m)) ** 1.5 * r.uniform(0.35, 1.0))[: n - k]
        k += int(SR * r.uniform(0.015, 0.045))
    x *= np.minimum(1, t / 0.02) * np.clip((d - t) / 0.25, 0, 1) ** 1.5
    return _norm(x, 0.55)


def _note(f, dur, kind="pluck"):
    t = _t(dur)
    if kind == "bass":
        x = (0.7 * _sine(f, t) + 0.3 * _lp(_saw(f, t), 600)) * _env(len(t), 0.004, 0.22)
    elif kind == "bell":
        x = (_sine(f, t) + 0.4 * _sine(2 * f, t) * np.exp(-t / 0.08) + 0.15 * _sine(3 * f, t) * np.exp(-t / 0.04)) * _env(len(t), 0.002, 0.28)
    else:
        x = (_sine(f, t) + 0.35 * _sine(2 * f, t) + 0.12 * _sine(3 * f, t)) * _env(len(t), 0.002, 0.12)
    return x


def jingle(bpm=120, bars=8):
    """Bucla seriei: I–V–vi–IV în Do major, bas săltăreț, acorduri de ukulele, melodie de clopoțel, palme."""
    beat = 60 / bpm
    n = int(SR * beat * 4 * bars)
    out = np.zeros(n + SR)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
    mel = [[72, 76, 79, 76], [74, 67, 71, 74], [76, 72, 69, 72], [77, 76, 74, 72],
           [72, 76, 79, 81], [79, 74, 71, 74], [76, 79, 81, 79], [77, 74, 72, 72]]
    def put(x, at, g):
        k = int(at * SR)
        out[k:k + len(x)] += g * x[: max(0, len(out) - k)]
    for b in range(bars):
        root, ch = chords[b % 4]
        t0 = b * 4 * beat
        for q in (0, 2):
            put(_note(hz(root), beat * 1.6, "bass"), t0 + q * beat, 0.55)
        for q in range(4):
            for j, m in enumerate(ch):
                put(_note(hz(m), beat * 0.9), t0 + (q + 0.5) * beat + j * 0.012, 0.16)
            put(_note(hz(mel[b][q]), beat * 1.2, "bell"), t0 + q * beat, 0.28)
            if q in (1, 3):
                tt = _t(0.12)
                put(_hp(rng.standard_normal(len(tt)), 1200) * _env(len(tt), 0.001, 0.03), t0 + q * beat, 0.25)
            tt = _t(0.05)
            for e in (0, 0.5):
                put(_hp(rng.standard_normal(len(tt)), 6000) * _env(len(tt), 0.001, 0.012), t0 + (q + e) * beat, 0.08)
    return _norm(out[:n], 0.8)


def _write(path: Path, x: np.ndarray):
    y = np.int16(np.clip(x, -1, 1) * 32767)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(y.tobytes())


def build(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, fn in [("blup", blup), ("jiggle", jiggle), ("tick", tick), ("tock", lambda: tick(1300)), ("drumroll", drumroll),
                     ("tada", tada), ("siren", siren), ("chomp", chomp), ("roar", roar), ("honk", honk),
                     ("whoosh_dark", whoosh_dark), ("confetti", confetti), ("jingle", jingle), ("rustle", rustle)]:
        _write(out_dir / f"{name}.wav", fn())


if __name__ == "__main__":
    import sys
    build(Path(sys.argv[1] if len(sys.argv) > 1 else "remotion/public/kids"))
