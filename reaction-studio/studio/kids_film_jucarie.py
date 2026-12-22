"""„Când îi iei cea mai tare jucărie” (blender/jucarie.py): muzica („Marșul” din „Spărgătorul de nuci” de Ceaikovski, 1892,
din domeniul public, cântat de orchestra noastră), efectele și singura replică scrisă pe ecran, de la primul la ultimul
cadru. Montajul propriu-zis e cel comun:

  python -m studio.kids_film_make DIR_FILM - OUT ro,en jucarie"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_film_brad as B
from . import kids_film_cadou as C
from . import kids_film_make as K
from . import kids_film_sound as S
from .kids_music import n, render

NUME, SETURI, N, FPS = "cea-mai-tare-jucarie", ("culori", "jucarie"), 456, 24
SAY = (("wow", 87), ("cutie", 158), ("vrum", 206), ("vrum", 402))  # la fel ca în blender/jucarie.py
BUM, UAU, MANA, IMB, START, GO, ROB, DING, SAR, AMAN = 12, 84, 108, 156, 204, 228, 300, 360, 384, 396
GOALE = (395,)  # robotul a sărit afară din cadru: două cadre cu scena goală, apoi aterizează în cutie
SCRIS = {"ro": ("Când îi iei", "cea mai tare jucărie"), "en": ("When you buy them", "the coolest toy ever")}
TR, BR, HO, BC, PZ, VI, GL, FL, TI, TU, BP = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11  # canalele
PROG = {TR: 56, BR: 61, HO: 60, BC: 70, PZ: 45, VI: 48, GL: 9, FL: 72, TI: 47, TU: 58, BP: 80}


# ---------------------------------------------------------------- muzica
class Partitura:
    """120 BPM, o bătaie = 12 cadre; pozițiile sunt în cadre."""

    def __init__(s): s.E = []

    def add(s, f, ch, x, v, d): s.E.append((max(0, f / 12), ch, n(x) if isinstance(x, str) else x, int(min(127, v)), d))

    def drum(s, f, k, v, d=.2): s.E.append((max(0, f / 12), 9, k, int(min(127, v)), d))

    def ruliu(s, a, b, v0, v1, k=38, pas=1.0):
        m = int((b - a) / pas)
        for i in range(m): s.drum(a + i * pas, k, v0 + (v1 - v0) * i / max(1, m - 1), .06)

    def acord(s, f, q, d, v=96, mare=True):
        """Trompetele pe vocea de sus, alămurile și cornii sub ele."""
        s.add(f, TR, q[-1], v + 6, d); s.add(f, TR, q[-2], v - 8, d); [s.add(f, BR, x, v - 14, d) for x in q]
        if mare: s.add(f, HO, q[0], v - 6, d); s.add(f, FL, n(q[-1]) + 12, v - 8, d)

    def bas(s, f, x, v=100, d=.45): s.add(f, TU, x, v, d); s.add(f, PZ, n(x) + 12, v - 14, d); s.drum(f, 36, v - 6)

    def fanfara(s, t0, v=98, final=False, marea=True, tobe=True, pana=8):
        """Re, re-re-re, mi, mi, fa#, re, mi. Acordurile: sol, sol, mi minor, mi minor, si minor, sol, mi minor."""
        G, Em, Bm = ("G4", "B4", "D5"), ("G4", "B4", "E5"), ("B4", "D5", "F#5")
        sir = [(0, G, .55, "G2")] + [(1 + i / 3, G, .26, "D3" if i == 0 else None) for i in range(3)]
        sir += [(2, Em, .55, "E2"), (3, Bm, .55, "D2"), (4, ("B4", "D5", "G5"), .95, "G2")] if final else [(2, Em, .55, "E2"), (3, Em, .55, "B2"), (4, Bm, .55, "B1"), (5, G, .55, "D2"), (6, Em, 1.3, "E2")]
        for b, q, d, lo in sir:
            if b >= pana: break
            f = t0 + 12 * b; s.acord(f, q, d, v if b % 1 == 0 else v - 8, marea)
            if lo: s.bas(f, lo, v + 2)
            if tobe: s.drum(f, 38, v - 20 if b % 1 == 0 else v - 28)
        if tobe:
            for b in range(int(min(pana, 5 if final else 8))): s.drum(t0 + 12 * b + 6, 42, 56); s.drum(t0 + 12 * b + 9, 38, 34, .06)


def music(path: Path):
    """Fanfara iese din cutie odată cu robotul. Mâna lui Blup lucrează pe vârfuri, pe corzi ciupite; îmbrățișarea e dulce, iar
    când robotul se uită la cameră nu mai cântă nimeni. „Vrum!”: toată orchestra pleacă în cursă. La robot rămâne liniște, cu
    marșul trecând pe lângă el (vezi mix). O idee, un arpegiu, și fanfara se termină pe sol."""
    P = Partitura(); add, drum = P.add, P.drum
    # tremură de nerăbdare: tobă mică și timpan, tot mai tare
    P.ruliu(0, 12, 26, 88); [add(i * 1.0, TI, "D2", 50 + 5 * i, .1) for i in range(12)]; [add(f, PZ, x, 74, .12) for f, x in ((0, "D4"), (3, "D4"), (6, "D4"), (8, "F#4"), (10, "A4"))]
    # POC! robotul iese pe fanfară
    P.fanfara(BUM, 98); drum(BUM, 49, 118, 1.6); add(BUM, TI, "G2", 118, .6); [add(BUM + i * .8, GL, x, 96, .6) for i, x in enumerate(("G5", "B5", "D6", "G6"))]
    [add(72 + 4 * i, GL, x, 104, .5) for i, x in enumerate(("D6", "G6", "B6"))]; add(UAU, TI, "E2", 104, .8); drum(UAU, 49, 96, 1.4); [add(f, BP, x, 58, d) for f, x, d in ((60, "F#5", .4), (72, "D5", .4), (84, "E5", .9))]
    # mâna pe furiș: corzi ciupite și fagot
    for f, x in ((105, "E4"), (108, "C5"), (117, "D5"), (120, "C5"), (129, "B4"), (132, "A4"), (141, "G4"), (144, "F#4"), (153, "D4")): add(f, PZ, x, 92, .16); add(f, BC, n(x) - 12, 74, .20); add(f, PZ, n(x) - 12, 66, .16)
    for i, x in enumerate(("E3", "F#3", "G3", "G#3", "A2", "B2", "C3", "D3")): add(108 + 6 * i, PZ, x, 80, .2); add(108 + 6 * i, BC, n(x) - 12, 60, .18)
    for f in (108, 120, 132, 144): drum(f + 6, 42, 40)
    # „O cutie!”: dulce, pe corzi și clopoței; robotul se întoarce spre cameră și se face liniște
    for f, q in ((IMB, ("B3", "D4", "G4", "B4")), (168, ("B3", "D4", "G4"))): [add(f, VI, x, 62, 1.0) for x in q]
    for f, x, d in ((156, "B5", .7), (165, "C6", .22), (168, "B5", .7), (177, "A5", .22), (180, "G5", .5)): add(f, GL, x, 84, d); add(f, HO, n(x) - 12, 56, d)
    add(156, PZ, "G2", 84, .4); add(168, PZ, "D3", 72, .4); add(180, PZ, "E3", 70, .3)
    # „Vrum, vrum!”: fagotul turează, toba crește
    for a, b, x0, x1 in ((207, 212, 43, 50), (214, 225, 43, 57)):
        k = int((b - a) / .75)
        for i in range(k): u = i / max(1, k - 1); m = x0 + (x1 - x0) * u; add(a + i * .75, BC, int(m) + (i % 2), 80 + 24 * u, .07); add(a + i * .75, TU, int(m) - 12 + (i % 2), 66 + 20 * u, .07)
    P.ruliu(216, 228, 30, 108); [add(216 + i, TI, "D2", 52 + 5 * i, .1) for i in range(12)]; [add(222 + 1.5 * i, FL, x, 84 + 6 * i, .12) for i, x in enumerate(("A5", "B5", "C6", "C#6"))]
    # cursa
    P.fanfara(GO, 106, pana=6); drum(GO, 49, 120, 1.6); add(GO, TI, "G2", 116, .5); [add(GO + 12 * b, GL, x, 92, .4) for b, x in ((0, "D6"), (2, "E6"), (3, "E6"), (4, "F#6"), (5, "D6"))]
    for b in range(6):
        for q in (("B4", "G4", "D4") if b in (0, 1, 5) else (("D5", "B4", "F#4") if b == 4 else ("B4", "G4", "E4"))): add(GO + 12 * b + 6, PZ, q, 78, .14); add(GO + 12 * b + 9, PZ, q, 60, .12)
    # robotul, singur: doar o idee, pe clopoței
    for i, x in enumerate(("D6", "G6", "B6", "D7")): add(DING + i * 1.0, GL, x, 118 - 4 * i, 1.1)
    for i in range(3): add(DING + 4 * i, BP, "D5", 66, .22); add(DING + 4 * i, PZ, "D5", 88, .16); add(DING + 4 * i, PZ, "B4", 74, .16)
    [add(372, VI, x, 54, .95) for x in ("E4", "G4", "B4")]; add(372, BP, "E5", 62, .5); add(372, PZ, "E3", 86, .3); P.ruliu(374, 396, 18, 100, pas=1.0); [add(376 + i, TI, "D2", 34 + 4 * i, .1) for i in range(20)]
    for i, x in enumerate(("A5", "B5", "C6", "C#6")): add(SAR + 3 * i, FL, x, 98 + 5 * i, .26); add(SAR + 3 * i, VI, n(x) - 12, 84 + 6 * i, .26); add(SAR + 3 * i, GL, x, 90, .2)
    # amândoi în cutie: fanfara se încheie pe sol
    P.fanfara(AMAN, 108, final=True); drum(AMAN, 49, 122, 1.8); add(AMAN, TI, "G2", 120, .6); [add(AMAN + i * .7, GL, x, 104, .7) for i, x in enumerate(("D6", "G6", "B6", "D7"))]
    for b, x in ((1, "D6"), (2, "E6"), (3, "F#6"), (4, "G6")): add(AMAN + 12 * b, GL, x, 102, .5)
    for b in range(4):
        for q in ("B4", "G4", "D4") if b < 2 else (("B4", "G4", "E4") if b == 2 else ("C5", "A4", "D4")): add(AMAN + 12 * b + 6, PZ, q, 78, .14)
    P.ruliu(437, 444, 60, 110); drum(444, 49, 120, 1.0); drum(444, 57, 100, 1.0); add(444, TI, "G2", 122, .8); [add(444 + i * .6, GL, x, 110, .8) for i, x in enumerate(("G6", "B6", "D7", "G7"))]; add(444, HO, "G3", 104, .9)
    render(P.E, path, PROG, bpm=120, gain=.62, tail=.6)


def mars(path: Path):
    """Marșul care trece pe lângă robot: aceeași fanfară, fără sfârșit, ca să avem de unde lua."""
    P = Partitura()
    for t in (0, 96): P.fanfara(t, 106)
    render(P.E, path, PROG, bpm=120, gain=.62, tail=.4)


# ---------------------------------------------------------------- efecte
def servo(f0=220.0, f1=420.0, dur=.18, seed=1) -> np.ndarray:
    """Motorașul robotului: un zumzet scurt care urcă sau coboară."""
    from scipy.signal import butter, sosfilt
    t = np.arange(int(S.SR * dur)) / S.SR; f = f0 * (f1 / f0) ** (t / dur); ph = np.cumsum(f) / S.SR; x = 2 * (ph % 1) - 1 + .5 * np.sin(2 * np.pi * 3.02 * ph); x += .12 * np.random.default_rng(seed).standard_normal(len(t)); x = sosfilt(butter(2, [260, 3200], "band", fs=S.SR, output="sos"), x)
    e = np.minimum(1, np.minimum(t / .012, (dur - t) / .02)); return x * np.maximum(e, 0) * .5


def metal(f=1320.0, dur=.10) -> np.ndarray:
    """Un clinc scurt de tablă."""
    t = np.arange(int(S.SR * dur)) / S.SR; return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / d) for a, k, d in ((1, 1, .022), (.6, 2.76, .014), (.4, 5.4, .008), (.8, .5, .02))) * .5


def bip(f=880.0, dur=.07) -> np.ndarray:
    """Glasul robotului: un bip rotund."""
    t = np.arange(int(S.SR * dur)) / S.SR; x = np.tanh(2.2 * np.sin(2 * np.pi * f * t)) * .6 + .25 * np.sin(4 * np.pi * f * t); return x * np.maximum(np.minimum(1, np.minimum(t / .004, (dur - t) / .012)), 0) * .6


def clipit() -> np.ndarray:
    """Pleoapele de tablă: clic-clic."""
    a = metal(2100, .05); x = np.zeros(int(S.SR * .13)); x[:len(a)] += a * .8; k = int(.062 * S.SR); x[k:k + len(a)] += metal(1700, .05); return x


def motor(dur: float, turatie, seed=1) -> np.ndarray:
    """Motorul din gură al cutiei-mașinuță: „brrr”; turatie(t) = câte pocnete pe secundă."""
    from scipy.signal import butter, sosfilt
    t = np.arange(int(S.SR * dur)) / S.SR; r = np.array([turatie(q) for q in t[::256]]); r = np.interp(t, t[::256][:len(r)], r); ph = np.cumsum(r) / S.SR; k = ph % 1
    x = np.exp(-k * 5) * np.sin(2 * np.pi * 3.2 * k) + .5 * np.sin(2 * np.pi * ph * 2) + .25 * np.random.default_rng(seed).standard_normal(len(t)) * np.exp(-k * 7); x = sosfilt(butter(2, [70, 1500], "band", fs=S.SR, output="sos"), x); e = np.minimum(1, np.minimum(t / .03, (dur - t) / .05)); return np.tanh(x * 1.5) * np.maximum(e, 0) * .6


def puf(seed=1, dur=.16) -> np.ndarray:
    from scipy.signal import butter, sosfilt
    t = np.arange(int(S.SR * dur)) / S.SR; x = np.random.default_rng(seed).standard_normal(len(t)); x = sosfilt(butter(2, [180, 1400], "band", fs=S.SR, output="sos"), x); return x * np.exp(-t / .045) * np.minimum(1, t / .008) * .8


def trece(x: np.ndarray, dur: float, sens: int, de_la: float = 0.0, apropiat: float = .10) -> np.ndarray:
    """O sursă care trece pe lângă noi: mai sus când vine, mai jos când pleacă, dintr-o parte în cealaltă."""
    m = int(S.SR * dur); u = np.linspace(-1, 1, m); v = 1.0 - .075 * np.tanh(u * 6); p = de_la * S.SR + np.cumsum(v); i = np.clip(p, 0, len(x) - 2); j = i.astype(int); w = (i - j)[:, None]; x = x if x.ndim == 2 else np.stack([x, x], 1); y = x[j] * (1 - w) + x[j + 1] * w
    g = 1 / (1 + (u / apropiat) ** 2) ** .75; pan = .5 + .5 * sens * np.tanh(u * 5); y = y.mean(1); return np.stack([y * np.sqrt(1 - pan), y * np.sqrt(pan)], 1) * (g * np.minimum(1, (1 - np.abs(u)) * 8))[:, None]


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); M = np.zeros((L, 2)); F = np.zeros((L, 2)); V = np.zeros(L); P = K.PUB; nota = C.nota

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(frame / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        if dst.ndim == 1: dst[k:k + m] += x[:m]
        else: x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]

    def citeste(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ar", str(S.SR), "-ac", "2", "-f", "f32le", "-"], check=True, capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "magic": "kids/m/magic.wav"}.items()}
    put(M, citeste(mu), 0); M *= 10 ** (-18.5 / 20) / (np.sqrt((M ** 2).mean()) + 1e-9)
    # cadoul tremură, Blup la fel
    for i, f in enumerate((0, 2.5, 5, 7.5, 10)): put(F, C.fosnet(.10, 10 + i), f, .16 + .03 * i, .66); put(F, S.thump(.12), f, .24 + .06 * i, .66)
    put(F, S.boing(230, .30, .8), 1, .12, .34); put(F, S.bloop(420, 900, .10), 6, .20, .34)
    # POC! capacul, confetti, motorașul care îl ridică
    put(F, S.boing(98, .9, 2.8), BUM, .50, .66); put(F, S.thump(.45), BUM, 1.0, .62); put(F, fx["pop"], BUM, .8, .62); put(F, S.swish(.7, 900, 9500, 41), BUM, .42); put(F, C.fosnet(.8, 44, 2600, 12000, 40), BUM + 1, .18); put(F, fx["sparkle"], BUM + 1, .28, .6); put(F, S.bloop(900, 300, .14), BUM + 1, .18, .34)
    for f, a, b, d in ((13, 160, 420, .20), (21, 380, 300, .10), (26.5, 300, 420, .10), (31, 420, 340, .10), (34.5, 240, 560, .14), (46.5, 240, 600, .14), (58.5, 200, 640, .15)): put(F, servo(a, b, d, int(f)), f, .26, .64)
    for f, x in ((19, 1050), (23.5, 1500), (28, 1700), (33, 1500), (38, 1250), (50, 1350), (62, 1100)): put(F, metal(x), f, .26, .64)
    for i, x in enumerate(("D6", "G6", "B6")): put(F, bip(nota(x), .09), 72 + 4 * i, .20, .64)
    put(F, fx["sparkle"], 73, .26, .64); put(F, fx["magic"], UAU, .16, .6)
    for i, f in enumerate(range(90, 108, 6)): put(F, servo(300 + 60 * (i % 2), 380 - 60 * (i % 2), .10, i), f, .13, .64); put(F, bip(nota("G5" if i % 2 else "B5"), .05), f, .10, .64)
    # privirea îi fuge în jos, spre cutie: hm!
    put(F, S.whistle(900, 420, .16, 5, 1.2), 102, .10, .36); put(F, S.bloop(300, 620, .12), 107, .30, .36)
    # mâna urcă, apucă antena, trage de trei ori… plop!
    put(F, C.scartiit(520, 1100, .38, 3), 108.5, .10, .5); put(F, S.whistle(330, 980, .40, 6, .8), 108.5, .10, .5); put(F, S.thump(.12), 118, .5, .62); put(F, S.bloop(620, 360, .07), 118, .40, .62)
    for i, f in enumerate((119, 123, 127)): put(F, C.scartiit(700 + 120 * i, 980 + 160 * i, .11, 20 + i), f, .15, .62); put(F, servo(420 + 40 * i, 300 + 40 * i, .12, 30 + i), f, .16, .64); put(F, S.boing(150 + 20 * i, .2, .8), f + .5, .16, .62)
    put(F, S.bloop(240, 1050, .15), 131, .62, .62); put(F, fx["pop"], 131, .5, .62); put(F, S.whistle(480, 1500, .46, 7, .8), 132, .15, .62); put(F, S.whistle(1500, 420, .42, 7, 1.4), 145, .15, .72)
    for i in range(8): put(F, bip(nota("E6" if i % 2 else "A5"), .05), 134 + 2.7 * i, .15, .60 + .02 * i)
    put(F, S.thump(.4), IMB, .95, .78); put(F, metal(620, .2), IMB, .55, .78); put(F, S.boing(310, .7, 2.0), IMB + .5, .24, .78); put(F, bip(nota("D5"), .12), IMB + 1, .16, .78)
    # îmbrățișarea: hârtie mototolită, jeleu care scârțâie de drag
    put(F, C.fosnet(.30, 61), IMB + 1, .30, .5); put(F, S.bloop(240, 420, .14), IMB + 1, .30, .42); put(F, C.scartiit(520, 760, .16, 9), 182, .10, .44); put(F, S.bloop(360, 560, .16), 184, .20, .42)
    # robotul: se uită la cutie, la cameră, clipește
    put(F, servo(300, 380, .12, 41), 162, .18, .78); put(F, metal(1500), 165, .14, .78); put(F, servo(380, 260, .13, 42), 178, .22, .78); put(F, metal(1250), 181, .18, .78); put(F, clipit(), 186.4, .50, .7); put(F, clipit(), 193.4, .50, .7)
    # capacul devine cască; motorul turează
    put(F, S.thump(.16), 204, .6); put(F, metal(500, .12), 204, .12); put(F, motor(.24, lambda t: 40 + 220 * t, 1), 207, .34, .42); put(F, motor(.52, lambda t: 44 + 150 * t, 2), 214, .40, .42)
    for i, f in enumerate((206, 207.5, 209, 210.5, 215, 216.5, 218, 219.5, 221, 222.5, 224)): put(F, puf(i), f, .26, .30)
    put(F, S.boing(120, .35, .7), 226, .28, .42); put(F, C.scartiit(900, 1500, .34, 12), 229.5, .15, .45); put(F, C.scartiit(1300, 950, .22, 13), 231, .10, .45); put(F, S.swish(.9, 300, 5200, 51), 231, .44, .62)
    put(F, motor(2.96, lambda t: 78 + 26 * t + 14 * np.sin(2 * np.pi * t), 3), 229, .22, .5)
    for i, f in enumerate((252, 264, 276, 288)): put(F, S.boing(190 + 20 * i, .24, .9), f, .16); put(F, S.thump(.14), f, .40)
    for i, f in enumerate(np.arange(231, 300, 3.0)): put(F, puf(40 + i), f, .10, .25)
    put(F, S.swish(1.9, 500, 3000, 52), 254, .10)
    # liniște. Marșul trece pe lângă robot, încolo și încoace; antena se leagănă după el
    mp = out.with_name(f"mars_{lang}.wav"); mars(mp); X_ = citeste(mp); X_ *= 10 ** (-13.0 / 20) / (np.sqrt((X_[:S.SR * 4] ** 2).mean()) + 1e-9); mp.unlink(missing_ok=True)
    for f, sens, t0, k in ((312, 1, 1.0, 0), (335, -1, 2.0, 1)):
        d = 1.5; put(F, trece(X_, d, sens, t0), f - 12 * d, 1.0); put(F, trece(motor(1.9, lambda t: 110, 5 + k), d, sens), f - 12 * d, .55); put(F, trece(S.swish(1.9, 500, 6500, 70 + k), d, sens, 0, .07), f - 12 * d, .75); put(F, S.boing(420, .7, 1.8), f + 2, .13, .5 + .15 * sens); put(F, metal(1750, .06), f + 3.5, .10)
    for f, a, b, d in ((303, 260, 380, .11), (313, 300, 460, .15), (335.5, 460, 300, .15), (346, 300, 380, .11), (356, 380, 520, .09)): put(F, servo(a, b, d, int(f)), f, .18)
    put(F, metal(1250), 349, .16); put(F, clipit(), 352.4, .55); put(F, clipit(), 358.6, .30)
    # o idee! se strânge ca un arc și sare
    put(F, fx["magic"], DING, .20); put(F, B.clinchet(nota("D7"), .5), DING, .30)
    for i, x in enumerate(("G5", "B5", "D6")): put(F, bip(nota(x), .07), DING + 4 * i, .20)
    put(F, servo(520, 180, .34, 71), 373, .22); put(F, C.scartiit(300, 520, .26, 15), 375, .10); put(F, S.boing(130, .7, 2.6), 384, .46); put(F, S.whistle(420, 1900, .44, 8, .8), 384.5, .20); put(F, S.swish(.5, 500, 7000, 72), 384.5, .34); put(F, bip(nota("D6"), .06), 385, .16); put(F, bip(nota("A6"), .08), 388, .16)
    # în cutie: poc, confetti, și la drum
    put(F, S.thump(.5), AMAN, 1.1); put(F, S.boing(98, .8, 2.2), AMAN, .46); put(F, C.fosnet(.3, 81), AMAN, .36); put(F, fx["pop"], AMAN + 1, .7); put(F, metal(620, .2), AMAN, .30, .6); put(F, C.fosnet(.7, 82, 2600, 12000, 40), AMAN + 2, .18); put(F, fx["sparkle"], AMAN + 2, .30)
    put(F, motor(2.4, lambda t: 74 + 22 * t, 6), 398, .24); put(F, S.swish(.8, 400, 5600, 73), 438, .34, .7)
    for i, f in enumerate((408, 420, 432, 444)): put(F, S.boing(200 + 20 * i, .22, .8), f, .13); put(F, S.thump(.14), f, .34); put(F, bip(nota(("D6", "E6", "F#6", "G6")[i]), .10), f, .16, .62)
    for i, f in enumerate(np.arange(402, 456, 3.0)): put(F, puf(80 + i), f, .11, .25)

    # vocea
    def clip(k): return S.load(P / tracks[k]["file"]) if "file" in tracks[k] and (P / tracks[k]["file"]).exists() else S.load(P / "kids" / "v" / lang / f"{'c' if k == 'wow' else 'j'}_{k}.mp3")

    def fade(x, a=.006, b=.02): x = x.copy(); i, j = int(a * S.SR), int(b * S.SR); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x

    def egal(x): a = np.abs(x) > .02; return x * (.18 / (np.sqrt((x[a] ** 2).mean()) + 1e-9))  # replicile vin din seturi diferite: același nivel
    for k, f in SAY: put(V, fade(egal(clip(k))), f)
    act = np.abs(V) > .02; V *= 10 ** (-15.0 / 20) / (np.sqrt((V[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    t = np.arange(L) / S.SR * FPS; e = np.minimum(.74, .54 * e * np.where((t < IMB) | (t > 390), 1.35, 1.0)[:, None])  # peste fanfară, muzica se lasă mai jos
    M *= 1 - e; F *= 1 - e; X = M + F + np.stack([V, V], 1); k = int(.03 * S.SR); X[-k:] *= np.linspace(1, 0, k)[:, None]; X = np.tanh(X * 1.05) / 1.05; S.save(out, X); return {"muzica": M.mean(1), "efecte": F.mean(1), "voce": V}


def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    im = im.convert("RGBA"); im.alpha_composite(B.eticheta(SCRIS[lang]), (0, 262)); return im


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / "muzica.wav"); print(lg, B.clear(mix(tr, lg, Path("-"), o / "muzica.wav", o / f"mix_{lg}.wav"), tr, dict(SAY)))
