"""Efecte sonore sintetizate din cod (originale, fără drepturi de autor de plătit)."""
from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def _t(d):
    return np.arange(int(SR * d)) / SR


def _env(n, a=0.005, decay=None):
    t = np.arange(n) / SR
    e = np.minimum(t / max(a, 1e-4), 1.0)
    if decay:
        e *= np.exp(-t / decay)
    return e


def _lp(x, fc):
    a = math.exp(-2 * math.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def _hp(x, fc):
    return x - _lp(x, fc)


def _saw(f, t):
    ph = np.cumsum(f / SR) if np.ndim(f) else f * t
    return 2 * (ph - np.floor(ph + 0.5))


def _sine(f, t):
    ph = np.cumsum(f / SR) if np.ndim(f) else f * t
    return np.sin(2 * math.pi * ph)


def _norm(x, peak=0.89):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def boom():
    t = _t(1.3)
    f = 42 + 70 * np.exp(-t / 0.09)
    x = _sine(f, t) * _env(len(t), 0.003, 0.42)
    x += 0.35 * _sine(f * 2.01, t) * _env(len(t), 0.003, 0.12)
    click = _lp(rng.standard_normal(len(t)), 900) * _env(len(t), 0.001, 0.02) * 3
    return _norm(np.tanh(2.2 * (x + click)))


def gulp():
    out = []
    for f0, f1, d in ((260, 120, 0.11), (220, 90, 0.14)):
        t = _t(d)
        f = f0 + (f1 - f0) * (t / d)
        out.append(_sine(f, t) * np.sin(np.pi * t / d) ** 2)
        out.append(np.zeros(int(SR * 0.05)))
    return _norm(np.concatenate(out), 0.7)


def scribble():
    t = _t(1.1)
    x = np.zeros(len(t))
    pos = 0
    while pos < len(t) - 2000:
        n = min(int(SR * rng.uniform(0.04, 0.13)), len(t) - pos)
        seg = rng.standard_normal(n) * np.sin(np.pi * np.arange(n) / n)
        x[pos:pos + n] += seg
        pos += n + int(SR * rng.uniform(0.01, 0.05))
    return _norm(_lp(_hp(x, 2500), 7000), 0.45)


def hmm():
    t = _t(0.7)
    f = 132 * (1 + 0.06 * t / 0.7)
    x = _saw(f, t)
    x = _lp(_lp(x, 500), 700)
    e = np.sin(np.pi * np.clip(t / 0.7, 0, 1)) ** 0.6
    return _norm(x * e, 0.55)


def sad_trombone():
    notes = [(293.7, 0.32), (277.2, 0.32), (261.6, 0.32), (246.9, 1.05)]
    out = []
    for i, (f0, d) in enumerate(notes):
        t = _t(d)
        vib = 1 + (0.018 * np.sin(2 * math.pi * 5.5 * t) * np.clip((t - 0.15) / 0.3, 0, 1) if i == 3 else 0)
        f = f0 * (1 - 0.02 * t / d) * vib
        x = _saw(f, t) * 0.7 + _sine(f, t) * 0.5
        bright = 600 + 1400 * np.sin(np.pi * np.clip(t / min(d, 0.4), 0, 1)) ** 2
        x = _lp(x, float(np.mean(bright)))
        e = np.minimum(t / 0.04, 1) * np.minimum((d - t) / 0.06, 1)
        out.append(x * e)
    return _norm(np.concatenate(out), 0.75)


def slap():
    t = _t(0.35)
    x = rng.standard_normal(len(t)) * _env(len(t), 0.0005, 0.03)
    x = _hp(x, 900) * 1.4 + _sine(120, t) * _env(len(t), 0.001, 0.05)
    return _norm(x, 0.85)


def laugh():
    out = []
    for i in range(6):
        d = 0.11
        t = _t(d)
        f0 = 820 - i * 40
        f = f0 * (1 - 0.35 * t / d) * (1 + 0.04 * np.sin(2 * math.pi * 30 * t))
        x = (_sine(f, t) + 0.3 * _sine(2 * f, t)) * np.sin(np.pi * t / d) ** 1.5
        out += [x, np.zeros(int(SR * 0.06))]
    return _norm(np.concatenate(out), 0.6)


def ding():
    t = _t(1.4)
    x = np.zeros(len(t))
    for f, a, dec in ((1568, 1.0, 0.5), (3136, 0.45, 0.25), (4704, 0.2, 0.12), (2093, 0.35, 0.35)):
        x += a * _sine(f, t) * _env(len(t), 0.002, dec)
    t2 = int(SR * 0.12)
    y = np.zeros(len(t))
    y[t2:] = 0.6 * x[: len(t) - t2] * 1.0
    return _norm(x + _lp(y, 6000), 0.7)


def crunch():
    t = _t(0.5)
    x = rng.standard_normal(len(t))
    imp = (rng.random(len(t)) > 0.995) * rng.standard_normal(len(t)) * 6
    x = _lp(x + imp, 2500) * _env(len(t), 0.002, 0.12)
    x += 0.8 * _sine(70, t) * _env(len(t), 0.002, 0.08)
    return _norm(np.tanh(2 * x), 0.85)


def steam():
    t = _t(2.2)
    e = np.clip(t / 0.4, 0, 1) * np.clip((2.2 - t) / 0.4, 0, 1)
    x = _hp(rng.standard_normal(len(t)), 3500) * e * 0.6
    x += 0.25 * _sine(1900 + 80 * np.sin(2 * math.pi * 6 * t), t) * e
    return _norm(x, 0.5)


def boing():
    t = _t(0.8)
    f = 180 + 260 * t / 0.8 + 90 * np.sin(2 * math.pi * 16 * t) * np.exp(-t / 0.35)
    x = _sine(f, t) * _env(len(t), 0.004, 0.35)
    return _norm(x, 0.7)


def whoosh():
    t = _t(0.45)
    x = rng.standard_normal(len(t))
    x = _lp(x, 1800) - _lp(x, 300)
    e = np.sin(np.pi * t / 0.45) ** 2
    return _norm(x * e, 0.5)


def sparkle():
    t = _t(1.3)
    x = np.zeros(len(t))
    for i, f in enumerate((1047, 1319, 1568, 2093, 2637)):
        k = int(SR * i * 0.07)
        tt = t[: len(t) - k]
        x[k:] += 0.6 * _sine(f, tt) * _env(len(tt), 0.002, 0.25) + 0.2 * _sine(f * 2, tt) * _env(len(tt), 0.002, 0.1)
    return _norm(x, 0.55)


def record_scratch():
    t = _t(0.45)
    f = 2200 * np.exp(-t / 0.12) + 300 + 500 * np.sin(2 * np.pi * 9 * t)
    x = _saw(f, t) * 0.4 + rng.standard_normal(len(t)) * 0.5
    x = _hp(_lp(x, 5000), 400) * _env(len(t), 0.003, 0.16)
    return _norm(x, 0.7)


def stamp():
    t = _t(0.5)
    x = _sine(62 + 40 * np.exp(-t / 0.03), t) * _env(len(t), 0.001, 0.09)
    x += _lp(rng.standard_normal(len(t)), 1800) * _env(len(t), 0.0005, 0.025) * 2.5
    x += _hp(rng.standard_normal(len(t)), 3000) * _env(len(t), 0.0005, 0.01) * 0.6
    return _norm(np.tanh(2.5 * x), 0.95)


def pop():
    t = _t(0.18)
    f = 500 + 900 * np.exp(-t / 0.02)
    return _norm(_sine(f, t) * _env(len(t), 0.001, 0.04), 0.6)


def swoosh_in():
    t = _t(0.35)
    x = rng.standard_normal(len(t))
    x = _lp(x, 3500) - _lp(x, 500)
    return _norm(x * np.sin(np.pi * t / 0.35) ** 3, 0.55)


LIBRARY = {f.__name__: f for f in (boom, gulp, scribble, hmm, sad_trombone, slap, laugh, ding, crunch,
                                   steam, boing, whoosh, sparkle, record_scratch, stamp, pop, swoosh_in)}


def write_wav(path: Path, mono: np.ndarray):
    st = np.repeat(np.clip(mono, -1, 1)[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        data = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32767
        if w.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
    return data


def write_library(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    for name, fn in LIBRARY.items():
        p = folder / f"{name}.wav"
        if not p.exists():
            write_wav(p, fn())


def mix_track(items: list[tuple[Path, float]], duration: float, out: Path, gain: float = 0.9):
    buf = np.zeros(int(SR * duration) + 1)
    for path, at in items:
        x = read_wav(path)
        i = int(SR * at)
        n = min(len(x), len(buf) - i)
        if n > 0:
            buf[i:i + n] += x[:n] * gain
    write_wav(out, buf)
