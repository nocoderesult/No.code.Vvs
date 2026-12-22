"""„Când îl lași pe cel mic să împodobească bradul” (blender/brad.py): muzica (Jingle Bells, melodie din 1857, din domeniul
public, cântată de orchestra noastră), efectele și singura replică scrisă pe ecran, de la primul la ultimul cadru.
Montajul propriu-zis e cel comun:

  python -m studio.kids_film_make DIR_FILM - OUT ro,en brad"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import kids_film_make as K
from . import kids_film_sound as S
from .kids_music import n, render

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "blender"))
NUME, SETURI, N, FPS = "impodobim-bradul", ("brad",), 444, 24
SAY = {"gata": 175, "opa": 234, "tada": 409}  # la fel ca în blender/brad.py
AGAT, STEA, ZBANG, GHIR, STEA2, LUM = (12, 24, 36, 60, 72, 84), 156, 253, 360, 372, 408
PLOP = (312, 318, 324, 330, 336, 342, 348, 354)
CLIPIRI = (414, 418)  # luminițele pâlpâie o dată când se aprind
SCRIS = {"ro": ("Când îl lași pe cel mic", "să împodobească bradul"), "en": ("When you let the little one", "decorate the tree")}


# ---------------------------------------------------------------- muzica
def music(path: Path):
    """120 BPM. „Jingle Bells” ține bătaia glumei: câte un glob pe fiecare notă, câte o săritură pe „jingle all the way”;
    la scârțâit rămâne un singur ciupit de contrabas, iar globurile cad pe „oh, what fun it is to ride”."""
    E = []; GL, GT, TU, PZ, XY, BR, CL, FG, HP, CB = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10
    add = lambda t, ch, note, vel, d: E.append((max(0, t), ch, note, vel, d))
    drum = lambda t, k, v, d=.2: E.append((max(0, t), 9, k, v, d))
    M = {"C": ("C4", "E4", "G4"), "F": ("C4", "F4", "A4"), "G": ("B3", "D4", "G4"), "G7": ("B3", "F4", "G4"), "Am": ("C4", "E4", "A4")}

    def mel(t, x, d, vel=104, sus=12):
        add(t, GL, n(x) + sus, vel, d); add(t, XY, n(x) + sus, int(vel * .72), d * .5); add(t, CL, n(x), int(vel * .66), d * .9)

    def acomp(t, c, low):
        add(t, TU, n(low), 96, .42); drum(t, 36, 84)
        for j, x in enumerate(M[c]): add(t + .5 + j * .012, GT, n(x) + 12, 68, .3); add(t + .5, PZ, n(x), 54, .24)
        drum(t + .5, 39 if int(t) % 2 else 37, 58)
    # fluturatul de la început, apoi „Jingle bells, jingle bells”
    for i, x in enumerate(("G4", "A4", "B4", "D5")): add(i * .25, XY, n(x) + 12, 70 + 7 * i, .18); add(i * .25, PZ, n(x), 60, .2)
    for t in (1, 2, 3): mel(t, "E5", .9 if t < 3 else 1.6)
    for t in (5, 6, 7): mel(t, "E5", .9 if t < 7 else 1.3)
    for t, c, lo in ((1, "C", "C2"), (2, "C", "G2"), (3, "C", "C2"), (4, "C", "G2"), (5, "C", "C2"), (6, "C", "G2"), (7, "C", "C2"), (8, "C", "G2")): acomp(t, c, lo)
    for i, x in enumerate(("G5", "E5")): add(4 + i * .5, XY, n(x) + 12, 66, .2); add(8 + i * .5, XY, n(x) + 12, 66, .2)
    # „jingle all the way”: la fiecare notă sare mai sus
    for t, x, c, lo in ((9, "E5", "C", "C2"), (10, "G5", "C", "E2"), (11, "C5", "C", "G2"), (12, "D5", "G", "G2")):
        mel(t, x, .85); acomp(t, c, lo); [add(t + j * .11, PZ, n(q) + (t - 9) * 2, 50 + 6 * j, .16) for j, q in enumerate(("C4", "E4", "G4", "C5"))]
    mel(13, "E5", 2.2, 112); drum(13, 49, 84, 1.4)
    for j, x in enumerate(("C4", "E4", "G4", "C5", "E5")): add(13 + j * .06, HP, n(x), 88, 1.4); add(13, BR, n(x) - 12, 52, 1.1)
    for t, lo in ((13, "C2"), (14, "G2"), (15, "C2"), (16, "G2")): acomp(t, "C", lo)
    for t, x in ((15, "G5"), (15.5, "E5"), (16, "C5")): add(t, XY, n(x) + 12, 80, .2); add(t, GL, n(x) + 12, 72, .3)
    # liniște: doar pași mici de contrabas și fagot
    for t, x in ((17, "C2"), (18, "B1"), (19, "A#1"), (20, "A1")): add(t, CB, n(x) + 12, 96, .3); add(t, FG, n(x) + 12, 62, .22)
    drum(20.0, 38, 34, .08); [drum(20 + .125 * i, 38, 26 + 9 * i, .08) for i in range(1, 8)]
    # ZBANG, apoi totul plutește
    drum(21.08, 49, 120, 1.6); drum(21.08, 36, 124); drum(21.08, 47, 112); add(21.08, TU, n("C2"), 118, .5); [add(21.08, BR, n(x), 96, .30) for x in ("C4", "F#4", "B4")]
    for i, x in enumerate(("C5", "D5", "E5", "F#5", "G#5", "A#5", "C6", "D6", "E6", "F#6")): add(21.3 + i * .14, HP, n(x), 104 - 2 * i, .5)
    for i in range(8): add(23.0 + i * .25, GL, n(("G#6", "E6")[i % 2]), 74 - 2 * i, .25)
    for i, x in enumerate(("C6", "A#5", "G#5", "F#5", "E5", "D5", "C5", "A#4")): add(24.9 + i * .125, HP, n(x), 60 + 5 * i, .3)
    # „oh, what fun it is to ride”: câte un glob pe fiecare notă
    for i, x in enumerate(("F5", "F5", "F5", "F5", "F5", "E5", "E5", "E5")): add(26 + i * .5, XY, n(x) + 12, 108, .22); add(26 + i * .5, GL, n(x) + 12, 88, .3); add(26 + i * .5, PZ, n(x), 78, .22)
    for i, (c, lo) in enumerate((("F", "F2"), ("F", "A2"), ("F", "C3"), ("C", "G2"))): add(26 + i, TU, n(lo) - (12 if n(lo) > 45 else 0), 92, .36); drum(26 + i, 36, 80); [add(26.5 + i, GT, n(x) + 12, 62, .25) for x in M[c]]
    for i, x in enumerate(("D5", "F5", "A5", "D6")): add(30 + i * .11, HP, n(x) + 0, 82, .7)
    add(31, GL, n("G6"), 120, 1.4); add(31, 11, n("G5"), 92, 1.6); add(31, TU, n("G1"), 100, .35); drum(31, 36, 96)
    # se uită la el însuși: tip… tip…
    for t, x in ((32.2, "D5"), (32.85, "B4")): add(t, PZ, n(x), 84, .2); add(t, XY, n(x) + 12, 60, .15)
    [drum(33.4 + .1 * i, 38, 24 + 10 * i, .06) for i in range(6)]
    # se aprind luminițele: toată formația
    drum(34, 49, 122, 1.8); drum(34, 36, 120); drum(34, 47, 90); add(34, 11, n("C5"), 104, 2.4); add(34, 11, n("G5"), 84, 2.2)
    for x in ("C4", "E4", "G4", "C5"): add(34, BR, n(x), 92, 1.2); add(34, GT, n(x) + 12, 74, .5)
    for i, x in enumerate(("C5", "E5", "G5", "C6", "E6", "G6")): add(34 + i * .07, GL, n(x), 100, .6); add(34 + i * .07, HP, n(x) - 12, 86, .9)
    for t, lo in ((34, "C2"), (35, "G2"), (36, "C2")): acomp(t, "C", lo)
    for t, x in ((35, "E5"), (35.5, "E5"), (36, "E5")): mel(t, x, .4, 98)
    for i, x in enumerate(("G4", "B4")): add(36.5 + i * .25, XY, n(x) + 12, 80, .2)
    render(E, path, {GL: 9, GT: 24, TU: 58, PZ: 45, XY: 12, BR: 61, CL: 71, FG: 70, HP: 46, CB: 32, 11: 14}, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- efecte
def clinchet(f=2350.0, dur=.34) -> np.ndarray:
    """Glob de sticlă atins: câteva tonuri înalte care se sting."""
    t = np.arange(int(S.SR * dur)) / S.SR; return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in ((1, .55, .085), (1.52, .34, .06), (2.31, .22, .04), (3.07, .12, .025))) * np.minimum(1, t / .0015)


def zurgalai(seed: int, dur=.16) -> np.ndarray:
    """Clopoței de sanie: multe tonuri metalice foarte înalte, scuturate scurt."""
    rng = np.random.default_rng(seed); t = np.arange(int(S.SR * dur)) / S.SR; x = np.zeros(len(t))
    for _ in range(22): d = rng.uniform(0, .035); f = rng.uniform(5200, 12500); x += np.where(t > d, np.sin(2 * np.pi * f * (t - d)) * np.exp(-(t - d) / rng.uniform(.018, .05)), 0) * rng.uniform(.3, 1)
    return x / (np.abs(x).max() + 1e-9)


def scart(dur=.32, f0=22.0, f1=58.0, rez=(420, 760, 1280), seed=1) -> np.ndarray:
    """Creangă care scârțâie: mici desprinderi din ce în ce mai dese, prin rezonanța lemnului."""
    from scipy.signal import butter, sosfilt
    rng = np.random.default_rng(seed); m = int(S.SR * dur); x = np.zeros(m); t = 0.0
    while t < dur - .004: k = t / dur; i = int(t * S.SR); x[i:i + 40] += rng.uniform(.6, 1) * np.hanning(80)[40:][:len(x[i:i + 40])]; t += rng.uniform(.85, 1.15) / (f0 + (f1 - f0) * k)
    y = sum(sosfilt(butter(2, [r * .90, r * 1.12], "band", fs=S.SR, output="sos"), x) * a for r, a in zip(rez, (1, .8, .5))); e = np.sin(np.pi * np.linspace(0, 1, m)) ** .6; y = y * e; return y / (np.abs(y).max() + 1e-9)


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    import subprocess
    L = int(S.SR * N / FPS); M = np.zeros((L, 2)); F = np.zeros((L, 2)); V = np.zeros(L); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(frame / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        if dst.ndim == 1: dst[k:k + m] += x[:m]
        else: x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "magic": "kids/m/magic.wav", "tada": "kids/tada.wav"}.items()}
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mu), "-ar", str(S.SR), "-ac", "2", "-f", "f32le", "-"], check=True, capture_output=True).stdout
    put(M, np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float), 0); M *= 10 ** (-19.5 / 20) / (np.sqrt((M ** 2).mean()) + 1e-9)
    # clopoțeii de sanie: pe bătaie și pe jumătate, cât merge melodia
    for i, f in enumerate((*range(12, 204, 6), *range(312, 360, 6), *range(408, 444, 6))): put(M, zurgalai(i), f, .075 if f % 12 == 0 else .042, .42 + .16 * (i % 2))
    # fiecare glob: ia din lădiță, zboară, clinchet, creanga se lasă tot mai jos
    for i, a in enumerate(AGAT):
        if i: put(F, S.bloop(520, 700, .05), a - 7, .16, .28); put(F, S.swish(.20, 700, 4800, a), a - 5, .20, .45)
        put(F, clinchet(2500 - 110 * i), a, .34, .66); put(F, clinchet(3100 - 90 * i, .2), a + 2.5, .12, .7); put(F, S.boing(265 - 17 * i, .34, .7), a + .5, .20 + .02 * i, .62)
    # sare pe fiecare notă, tot mai sus; rămâne în aer, dă din mâini, pune steaua, cade la loc
    for i, a in enumerate((108, 120, 132, 144)): put(F, S.whistle(260 + 90 * i, 420 + 170 * i, .30, 22, .8), a - 1, .20); put(F, S.boing(150 + 35 * i, .28, .7), a, .20)
    for i, a in enumerate((116, 128.5, 141)): put(F, S.thump(.22), a, .30 + .07 * i); put(F, S.boing(118 - 8 * i, .22, .8), a + .4, .12)
    for i in range(4): put(F, S.swish(.09, 700, 3400, 40 + i), 149.6 + 3.3 * i, .20 - .02 * i, .46 if i % 2 else .54)
    put(F, S.swish(.25, 900, 6000, 3), 151, .22, .6); put(F, fx["sparkle"], STEA, .42, .6); put(F, clinchet(1980, .6), STEA, .30, .6); put(F, fx["magic"], STEA, .14)
    put(F, S.whistle(1250, 260, .26, 9, 1.2), 160, .20); put(F, S.thump(.3), 166, .80); put(F, S.boing(150, .5, 1.4), 166.5, .34); put(F, fx["pop"], 174, .30); put(F, S.swish(.2, 700, 4200, 6), 171, .24)
    # scârțâitul, alunecarea globurilor, clinchete mărunte
    for i, (a, d) in enumerate(((206.5, .26), (213.5, .30), (220.5, .36), (242.5, .24), (248.5, .20))): put(F, scart(d, 20 + 6 * i, 46 + 12 * i, (380 + 40 * i, 720 + 60 * i, 1240 + 90 * i), i), a, .52, .62); put(F, clinchet(2700 + 130 * i, .16), a + 3, .13, .66); put(F, clinchet(3300 - 90 * i, .14), a + 4.4, .08, .6)
    put(F, S.bloop(640, 860, .07), 233, .22); put(F, S.bloop(860, 620, .07), 245, .18)
    # ZBANG: arc uriaș, vâjâit în sus, globurile care zornăie
    put(F, S.boing(82, 1.0, 2.6), ZBANG, .56); put(F, S.boing(230, .7, 1.8), ZBANG, .26); put(F, S.thump(.6), ZBANG, .78); put(F, S.swish(.8, 350, 6500, 8), ZBANG - 1, .46); put(F, S.whistle(420, 2500, 1.15, 8, .7), ZBANG + 2, .24); put(F, scart(.16, 90, 160, (520, 900, 1500), 9), ZBANG - 1, .6)
    rng = np.random.default_rng(5)
    for i in range(9): put(F, clinchet(rng.uniform(1900, 3600), .22), ZBANG + 1 + i * 1.5, .15, rng.uniform(.3, .8))
    for i in range(7): put(F, clinchet(rng.uniform(2600, 4200), .4), 278 + i * 2.6, .055, rng.uniform(.15, .85))
    put(F, S.whistle(2300, 420, .92, 8, 1.5), 290, .24); put(F, S.swish(.8, 300, 3200, 12), 294, .30)
    # plop, plop, plop: fiecare glob se lipește de jeleu; apoi beculețele și steaua
    for i, a in enumerate(PLOP): pan = (.30, .66, .34, .62, .5, .68, .72, .28)[i]; put(F, S.bloop(260 + 22 * (i % 4), 820 + 60 * (i % 3), .13), a, .62, pan); put(F, fx["pop"], a, .34, pan); put(F, clinchet(2300 + 90 * i, .22), a + .5, .20, pan); put(F, S.boing(230 - 8 * i, .24, .7), a + .5, .13, pan)
    put(F, S.swish(.4, 1200, 8000, 21), GHIR - 7, .30); put(F, fx["magic"], GHIR - 3, .20); [put(F, clinchet(3000 + 160 * i, .16), GHIR + i * .8, .09, .3 + .06 * i) for i in range(8)]
    put(F, S.whistle(1900, 900, .28, 8, 1.2), STEA2 - 7, .16); put(F, S.bloop(240, 760, .15), STEA2, .70); put(F, clinchet(1568, 1.0), STEA2, .50); put(F, S.thump(.3), STEA2, .60); put(F, S.boing(140, .6, 1.5), STEA2 + 1, .30)
    for a, fr in ((386, 700), (394, 800)): put(F, S.bloop(fr, fr * 1.22, .08), a, .24)
    # se aprind luminițele
    put(F, S.bloop(180, 1250, .16), LUM - 1, .42); put(F, fx["sparkle"], LUM, .46); put(F, fx["magic"], LUM, .26); put(F, fx["tada"], LUM + 1, .055)
    for i in range(10): put(F, clinchet(rng.uniform(2600, 5200), .3), LUM + 3 + i * 3.1, .06, rng.uniform(.2, .8))
    for a in (426, 438): put(F, S.boing(240, .2, .5), a, .08)

    # vocea
    def clip(k): return S.load(P / tracks[k]["file"]) if "file" in tracks[k] and (P / tracks[k]["file"]).exists() else S.load(P / "kids" / "v" / lang / f"b_{k}.mp3")

    def fade(x, a=.006, b=.02): x = x.copy(); i, j = int(a * S.SR), int(b * S.SR); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
    for k, f in SAY.items(): put(V, fade(clip(k)), f)
    act = np.abs(V) > .02; V *= 10 ** (-15.0 / 20) / (np.sqrt((V[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    e = np.minimum(.72, .50 * e * np.where(np.arange(L) > 404 / FPS * S.SR, 1.4, 1.0)[:, None])  # la „Ta-daa!” cântă toată formația, deci se lasă mai jos
    M *= 1 - e; F *= 1 - e; X = M + F + np.stack([V, V], 1); k = int(.03 * S.SR); X[-k:] *= np.linspace(1, 0, k)[:, None]; X = np.tanh(X * 1.05) / 1.05; S.save(out, X); return {"muzica": M.mean(1), "efecte": F.mean(1), "voce": V}


def clear(parts: dict, tracks: dict, say: dict = SAY) -> dict:
    """Cu câți dB stă vocea peste muzică + efecte, în banda vorbirii (300–4000 Hz), la fiecare replică."""
    from scipy.signal import butter, sosfiltfilt
    b = butter(4, [300, 4000], "band", fs=S.SR, output="sos"); v = sosfiltfilt(b, parts["voce"]); r = sosfiltfilt(b, parts["muzica"] + parts["efecte"]); o = {}
    for k, f in say.items(): a = int(f / FPS * S.SR); q = slice(a, a + int(tracks[k]["duration"] * S.SR)); m = np.abs(v[q]) > .15 * np.abs(v[q]).max(); o[k] = round(float(10 * np.log10((v[q][m] ** 2).mean() / ((r[q][m] ** 2).mean() + 1e-12))), 1)
    return o


# ---------------------------------------------------------------- replica scrisă
@lru_cache(None)
def eticheta(L: tuple, accent: str = "", cul: tuple = (233, 48, 118), W_: int = 1080, maxim: int = 850) -> Image.Image:
    """Două rânduri pe o etichetă albă, cu colțuri rotunde, ca scrisul pe care îl pun oamenii pe Instagram. `accent` = cuvântul colorat."""
    s = 2; mare = 82

    def lat(x, z): return sum(K.font(z, ord(c) > 255).getlength(c) for c in x)
    while max(lat(x, mare) for x in L) > maxim: mare -= 1
    H, px, py = int(mare * 1.18), int(mare * .42), int(mare * .20); T = H * len(L) + 2 * py + 60; m = Image.new("L", (W_ * s, T * s), 0); D = ImageDraw.Draw(m)
    for i, x in enumerate(L): w = lat(x, mare); y = 30 + i * H; D.rounded_rectangle([(W_ / 2 - w / 2 - px) * s, y * s, (W_ / 2 + w / 2 + px) * s, (y + H + 2 * py) * s], radius=int(mare * .42) * s, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(9 * s)).point(lambda v: 255 if v > 134 else (0 if v < 120 else int((v - 120) / 14 * 255))); sh = m.filter(ImageFilter.GaussianBlur(9 * s)); o = Image.new("RGBA", m.size, (0, 0, 0, 0)); q = Image.new("RGBA", m.size, (24, 18, 60, 0)); q.putalpha(sh.point(lambda v: int(v * .36))); o.alpha_composite(q, (0, 7 * s)); q = Image.new("RGBA", m.size, (255, 255, 255, 0)); q.putalpha(m); o.alpha_composite(q); D = ImageDraw.Draw(o)
    for i, x in enumerate(L):
        cx = W_ / 2 - lat(x, mare) / 2; base = 30 + py + i * H + H * .5
        a = x.find(accent) if accent else -1
        for j, c in enumerate(x): f = K.font(mare * s, ord(c) > 255); D.text((cx * s, base * s), c, font=f, fill=(*(cul if 0 <= a <= j < a + len(accent) else (70, 22, 74)), 255), anchor="lm"); cx += K.font(mare, ord(c) > 255).getlength(c)
    return o.resize((W_, T), Image.LANCZOS)


def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    im = im.convert("RGBA"); im.alpha_composite(eticheta(SCRIS[lang]), (0, 262)); return im


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / "muzica.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / "muzica.wav", o / f"mix_{lg}.wav"), tr))
