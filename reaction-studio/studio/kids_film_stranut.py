"""„Hap-ciu!” (blender/stranut.py): muzica proprie, efectele și ce e scris pe ecran. Întâi întrebarea, pe etichetă albă; în
vârtejuri, alb + culoarea = ? ca în „Ce culoare iese?”. Trasul aerului dinainte de strănut trece din ultimul cadru în primul,
deci reluarea nu se aude. Montajul propriu-zis e cel comun:

  python -m studio.kids_film_make DIR_FILM - OUT ro,en stranut"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_film_amestec as A
from . import kids_film_brad as B
from . import kids_film_cadou as C
from . import kids_film_make as K
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_music import n, render

NUME, SETURI, N, FPS = "si-a-pierdut-culoarea", ("stranut",), 480, 24
SAY = {"ciu": 2, "unde": 38, "albastru": 73, "nu": 144, "galben": 170, "nunu": 238, "rosu": 274, "roz": 366}  # la fel ca în blender/stranut.py
CIU = 8
# rundele: (tăietura spre vârtej, POC, sfârșit, culoarea bilei, ce iese, cadrul cuvântului)
RUNDE = [(108, 132, 168, "albastru", "bleu", 144), (204, 228, 264, "galben", "galbui", 238), (312, 360, 420, "rosu", "roz", 364)]
SCRIS = {"ro": ("Ce culoare îl face", "din nou ROZ?"), "en": ("Which color turns him", "PINK again?")}
WORDS = {"ro": ("NU!", "NU!", "ROZ!"), "en": ("NOPE!", "NO!", "PINK!")}
CERNEALA = {"bleu": (38, 122, 226), "galbui": (236, 160, 0), "roz": (233, 48, 118)}
CL, FG, PZ, XY, GL, TU, MT, ST, BR, FL, GT, HP, CE, TI = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14
PROG = {CL: 71, FG: 70, PZ: 45, XY: 13, GL: 9, TU: 58, MT: 59, ST: 44, BR: 61, FL: 73, GT: 24, HP: 46, CE: 8, TI: 47}
M = {"C": ("C4", "E4", "G4"), "F": ("C4", "F4", "A4"), "G": ("B3", "D4", "G4"), "Am": ("C4", "E4", "A4")}
VESEL = (("E5", 0, .5), ("G5", .5, .5), ("A5", 1, .5), ("F5", 1.5, .25), ("A5", 1.75, .25), ("G5", 2, .25), ("B5", 2.25, .25), ("C6", 2.5, .5))  # intră după „Sunt iar roz!”


# ---------------------------------------------------------------- muzica
def music(path: Path):
    """120 BPM, pozițiile sunt în cadre (12 = o bătaie). Strănutul oprește totul; apoi un fagot singur, trei încercări care urcă
    câte un ton, fanfara când iese ROZ și o cutie muzicală la floare."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))

    def vartej(a, p, up):
        """Notele se rotesc tot mai repede și urcă; tobele cresc; o clipă de liniște, apoi POC."""
        L = p - a - 3; f = 0.0; i = 0; sc = ("C4", "E4", "G4", "B4", "G4", "E4")
        while f < L:
            k = f / L; add(a + f, XY, sc[i % 6], 52 + 42 * k, .16, up + int(k * 7)); add(a + f, PZ, sc[(i + 2) % 6], 44 + 38 * k, .16, up + int(k * 7))
            if k > .35: drum(a + f, 38, 24 + 66 * (k - .35) / .65, .08)
            f += 6 if k < .3 and L > 30 else (3 if k < .75 else 1.5); i += 1
        for q in np.arange(0, L - 1, 6): add(a + q, FG, "G2", 76, .35, up + int(q / L * 5)); drum(a + q, 36, 70)

    def ceva(a, at, b, up, mel):
        """Pe vârfuri până la săritură, apoi bila urcă și coboară pe xilofon până în gură."""
        for i, f in enumerate(range(a, at - 10, 6)):
            if i % 2 == 0: add(f, TU, ("C2", "G2")[i // 2 % 2], 74, .3, up); drum(f, 77 if i % 4 else 76, 46)
            else: [add(f, PZ, x, 54, .22, up) for x in M["C" if i < 3 else "F"][:2]]
            if i < len(mel): add(f, CL, mel[i], 48, .3, up)
        for i, x in enumerate(("G4", "A4", "B4", "C5", "D5", "E5", "F5")): add(at - 7 + i, XY, x, 62 + 5 * i, .12, up)
        drum(at, 36, 116); drum(at, 47, 100); add(at, TU, "C2", 112, .4, up); L = b - at; u = ("C5", "E5", "G5", "C6", "E6", "C6", "G5", "E5")
        for i, x in enumerate(u): add(at + 1 + i * (L - 1) / len(u), XY, x, 84 - 3 * abs(i - 4), .14, up); add(at + 1 + i * (L - 1) / len(u), PZ, x, 52, .14, up - 12)
        drum(b, 36, 112); drum(b, 47, 90); add(b, TU, "G1", 112, .3, up)

    def poc(p, up, tari=1.0):
        drum(p, 49, 112 * tari, 1.0); drum(p, 36, 120)
        for j, x in enumerate(("C3", "G3", "E4", "C5")): add(p, BR, x, 84 * tari, .35, up)
        for i, x in enumerate(("C5", "E5", "G5", "C6", "E6")): add(p + i * .8, GL, x, 92, .4, up)
        for x in M["C"]: add(p + 6, GT, x, 70, .3, up + 12); add(p + 6, PZ, x, 58, .3, up)
        drum(p + 6, 39, 78)

    def vai(fr, note, up):
        """Trompetă cu surdină: „nu, nu, nu”."""
        for i, (f, x) in enumerate(zip(fr, note)): last = i == len(fr) - 1; add(f, MT, x, 96, 1.0 if last else .38, up); add(f, FG, x, 72, .9 if last else .36, up - 24); drum(f, 36, 74)

    # strănutul: corzile tremură din ultimul cadru până aici
    for x in ("G4", "B4", "D5", "F5"): add(0, ST, x, 100, .60)
    for i in range(8): drum(i, 38, 60 + 6 * i, .08); add(i, FL, "A5" if i % 2 else "G5", 70 + 4 * i, .09)
    drum(CIU, 49, 124, 1.6); drum(CIU, 36, 127); drum(CIU, 47, 116); drum(CIU, 55, 112, .8); add(CIU, TU, "C2", 122, .5); [add(CIU, BR, x, 98, .22) for x in ("C3", "D#3", "F#3")]
    for i, x in enumerate(("C7", "A6", "G6", "E6", "D6", "C6", "A5", "G5", "E5", "C5")): add(10 + 1.25 * i, XY, x, 86 - 4 * i, .14); add(10.6 + 1.25 * i, GL, x, 58 - 3 * i, .3)
    # alb: un fagot singur; clarinetul întreabă
    for i, x in enumerate(("A2", "E2", "A2", "E2")): add(24 + 12 * i, FG, x, 88, .34); drum(24 + 12 * i, 77, 44)
    for i in range(4): [add(30 + 12 * i, PZ, x, 50, .2) for x in ("C4", "E4")]
    for f, x, d in ((25, "E5", .3), (28.5, "D5", .3), (32, "C5", .5)): add(f, CL, x, 70, d)
    for i, x in enumerate(("G4", "B4", "D5", "F5", "G5", "B5")): add(65 + i, HP, x, 56 + 5 * i, .5)
    add(70, GL, "G6", 88, .8)
    # 1. albastru
    ceva(72, 94, 106, 0, ("E5", "G5", "E5")); vartej(108, 132, 0); poc(132, 0); vai((144, 150), ("E4", "D#4"), 0)
    for f in np.arange(155, 164.5, 1.5): drum(f, 70, 70); drum(f, 54, 40)
    add(165, GL, "C6", 70, .4)
    # 2. galben
    ceva(168, 190, 202, 2, ("E5", "G5", "E5")); vartej(204, 228, 2); poc(228, 2); vai((239, 245, 251), ("F4", "E4", "D#4"), 2)
    for f in np.arange(244, 256.5, 1.5): drum(f, 70, 74); drum(f, 54, 42)
    add(258, GL, "D6", 66, .4)
    # 3. a mai rămas una: ceasul bate, corzile stau la pândă
    for i, f in enumerate(range(264, 288, 6)): drum(f, 76 if i % 2 == 0 else 77, 62); add(f, PZ, ("E3", "B3")[i % 2], 60, .2)
    for x in ("E3", "B3", "E4"): add(264, ST, x, 46, 2.1)
    for f, x, d in ((266, "B4", .3), (269.5, "D5", .3)): add(f, CL, x, 58, d)
    ceva(276, 296, 310, 4, ()); vartej(312, 360, 4)
    for i in range(16): add(328 + 2 * i, TI, "B2", 44 + 4 * i, .2)
    for x in ("B3", "D#4", "F#4", "A4"): add(336, ST, x, 72, 1.75)
    # ROZ! acordul mare; cât spune el „Sunt iar roz!” rămân basul și tobele, apoi intră toată formația și aterizează pe bătăi
    u = 4; drum(360, 49, 124, 1.8); drum(360, 36, 124); drum(360, 57, 104, 1.4)
    for q, c in enumerate(("C", "C", "C", "F", "G")):
        f = 360 + 12 * q; add(f, TU, {"C": "C2", "F": "F2", "G": "G2"}[c], 112 if q != 1 else 86, .4, u); drum(f, 36, 106 if q != 1 else 80); drum(f + 6, 39, 98 if q > 1 else 54)
        if q > 1: drum(f, 42, 60); drum(f + 6, 54, 62); drum(f + 3, 70, 42); drum(f + 9, 70, 40)
        for h, x in ((0, c), (6, "C" if c == "G" else c)):
            for j, y in enumerate(M[x]):
                if h or q > 1: add(f + h + .2 * j, GT, y, 80 if q > 1 else 44, .35, u + 12)
                if q > 1: add(f + h, PZ, y, 58, .3, u); add(f + h, ST, y, 56, .45, u)
    add(414, TU, "C2", 112, .5, u); drum(414, 49, 96, 1.0)
    for x, s, d in VESEL: add(384 + 12 * s, GL, x, 110, d, u); add(384 + 12 * s, XY, x, 84, d * .6, u); add(384 + 12 * s, CL, x, 74, d * .85, u - 12); add(384 + 12 * s, BR, x, 82, d * .8, u - 12); add(384 + 12 * s, BR, x, 66, d * .8, u - 24)
    for i, x in enumerate(("C5", "E5", "G5", "C6", "E6", "G6")): add(360 + i, HP, x, 88, .5, u)
    # floarea: cutie muzicală, apoi nasul gâdilat
    for i, x in enumerate(("C4", "E4", "G4", "C5", "E5")): add(420 + 1.6 * i, HP, x, 66, .6)
    for f, x, d in ((420, "E5", .5), (426, "G5", .5), (432, "C6", 1.0), (444, "A5", .5), (449, "G5", .4)): add(f, CE, x, 92, d); add(f, GL, x, 58, d); add(f, CL, x, 42, d, -12)
    for f, c in ((426, "C"), (438, "F"), (446, "G")): [add(f + .2 * j, GT, x, 62, .5, 12) for j, x in enumerate(M[c])]
    for f, x in ((432, "F2"), (444, "G2")): add(f, TU, x, 70, .5)
    for i in range(4): add(452 + 2 * i, FL, "B5" if i % 2 else "A5", 50 + 4 * i, .14)
    for x in ("D4", "G4"): add(452, ST, x, 60, .6)
    for x in ("F4", "B4"): add(464, ST, x, 74, .30)
    for j in range(4): [add(468 + 3 * j, ST, x, 74 + 7 * j, .26) for x in ("G4", "B4", "D5", "F5")]
    for i in range(12): add(468 + i, FL, "A5" if i % 2 else "G5", 44 + 3 * i, .09); drum(468 + i, 38, 22 + 4 * i, .08)
    render(E, path, PROG, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- efecte
def haa(d: float, a=.84, b=1.12) -> np.ndarray:
    """Trage aer în piept înainte de strănut: „haaa”, tot mai sus și mai tare. E chiar „ha” din „Hapciu!”, cu glasul lui Blup, întins de 8 ori."""
    x = S.load(K.PUB / "kids" / "m" / "haa.wav"); x = R.banda(np.stack([x, x], 1), (0, a), (d * .55, a + .35 * (b - a)), (d, b))[:, 0]; m = min(len(x), int(d * S.SR)); x = x[:m]; u = np.arange(m) / m; r = np.random.default_rng(int(d * 1000))
    x = x * (.42 + .58 * u ** 1.3) + .16 * R.trece_banda(r.standard_normal(m), 1600, 7500) * (.4 + .6 * u); return x / np.abs(x).max() * np.clip(u * d / .05, 0, 1) ** .7 * np.clip((1 - u) * d / .012, 0, 1) * .8


def ciu(seed=4) -> np.ndarray:
    """„…CIU!”: aerul care țâșnește, o bubuitură moale și ecoul scurt din fața camerei."""
    d = .62; m = int(S.SR * d); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); w = r.standard_normal(m); a = R.trece_banda(w, 2600, 11000) * np.exp(-t / .055) * np.minimum(1, t / .002); b = R.trece_banda(w, 700, 3400) * np.exp(-t / .13) * np.minimum(1, t / .004); c = np.sin(2 * np.pi * np.cumsum(150 * np.exp(-t / .05) + 52) / S.SR) * np.exp(-t / .11); return (a / np.abs(a).max() * .75 + b / np.abs(b).max() * .55 + c * .8) * np.minimum(1, (d - t) / .08)


def snif(seed=1) -> np.ndarray:
    """Miroase floarea: aer tras scurt."""
    d = .20; m = int(S.SR * d); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); x = R.trece_banda(r.standard_normal(m), 1500, 6500) * (t / d) ** 1.4 * np.minimum(1, (d - t) / .018); return x / np.abs(x).max() * .5


def pauza(x: np.ndarray) -> int:
    """Unde se închid buzele între „ha” și „ciu”: clipa cea mai slabă de după prima vocală."""
    h = int(.01 * S.SR); e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); a = int(np.argmax(e > .35 * e.max())); q = a + 6; return h * (q + int(np.argmin(e[q:q + 18])))


def tipat(x: np.ndarray, sus=520.0) -> np.ndarray:
    """„ciu!” rostit potolit devine strigăt: tonul urcă până începe pe la 520 Hz, iar timbrul lui Blup rămâne."""
    h = int(.04 * S.SR); e = [float((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h // 4)]; T = []
    for i, v in enumerate(e):
        if v < .12 * max(e): continue
        y = x[i * (h // 4):i * (h // 4) + h] * np.hanning(h); r = np.correlate(y, y, "full")[h - 1:]; a, b = int(S.SR / 700), int(S.SR / 140); k = a + int(np.argmax(r[a:b]))
        if r[k] > .5 * r[0]: T.append(S.SR / k)
    k = float(np.clip(sus / T[0], 1.0, 2.2)) if T else 1.4
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(S.SR), "-ac", "1", "-i", "-", "-af", f"rubberband=pitch={k:.3f}:formant=preserved:tempo=1.12", "-f", "f32le", "-ar", str(S.SR), "-"], input=x.astype(np.float32).tobytes(), check=True, capture_output=True).stdout, np.float32).astype(float)
    q = np.convolve(np.abs(y), np.ones(441) / 441, "same"); return y[max(0, int(np.argmax(q > .10 * q.max())) - 220):]  # fără liniștea din față


def limita(x: np.ndarray, sus=.96, w=.012) -> np.ndarray:
    """Vârfurile (strănutul, POC) coboară lin, câteva sutimi de secundă, fără să hârâie."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    k = 2 * int(w * S.SR) + 1; g = np.minimum(1, sus / np.maximum(np.abs(x).max(1), 1e-9)); return x * uniform_filter1d(minimum_filter1d(g, k), k)[:, None]


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); F = np.zeros((L, 2)); V = np.zeros(L); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(frame / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        if dst.ndim == 1: dst[k:k + m] += x[:m]
        else: x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "magic": "kids/m/magic.wav", "tada": "kids/tada.wav"}.items()}
    put(Mz, R.citeste(mu), 0); Mz *= 10 ** (-19.0 / 20) / (np.sqrt((Mz ** 2).mean()) + 1e-9); rng = np.random.default_rng(12)
    # HAAA (din ultimele cadre)… CIU! culoarea sare de pe el, petalele cad
    mare = haa(23 / FPS, .88, 1.46); k = int(15 / FPS * S.SR); put(F, mare[k:], 0, .62); put(F, ciu(), CIU, .92); put(F, fx["pop"], CIU + .4, .34); put(F, S.swish(.5, 500, 7000, 3), CIU - .5, .36); put(F, S.boing(150, .5, 1.4), CIU + 3, .24); put(F, C.fosnet(.5, 7, 3000, 12000, 26), CIU + 2, .12, .62)
    for i in range(18): f = CIU + rng.uniform(2, 15); h = 1500 - 75 * (f - CIU); put(F, S.bloop(h, h * .72, .06), f, rng.uniform(.07, .17), rng.uniform(.1, .9))
    for f, h in ((17, 760), (21.5, 900)): put(F, S.bloop(h, h * 1.3, .05), f, .22)
    # se uită la mâini, la burtă… și la noi
    for f, a, pan in ((25, 520, .3), (39, 620, .7)): put(F, S.swish(.18, 500, 3200, int(f)), f, .16, pan); put(F, S.bloop(a, a * 1.4, .08), f + 2, .26, pan)
    put(F, S.whistle(900, 420, .22, 5, 1.2), 50, .08); put(F, S.boing(230, .45, 2.2), 56, .24); put(F, S.bloop(420, 1300, .10), 56, .34); put(F, fx["sparkle"], 69, .30)
    # cele trei încercări
    for i, (at, b, a, p, pan) in enumerate(((94, 106, 108, 132, .36), (190, 202, 204, 228, .5), (296, 310, 312, 360, .64))):
        put(F, S.boing(170 + 24 * i, .34, 1.8), at - 7.5, .26); put(F, S.swish(.24, 400, 3600, at), at - 7, .22); put(F, S.thump(.34), at, .70); put(F, fx["pop"], at + .3, .34, pan); d = (b - at) / FPS
        put(F, S.whistle(560 + 60 * i, 1500 + 160 * i, d * .52, 9, .8), at, .16, pan); put(F, S.whistle(1500 + 160 * i, 600, d * .50, 9, 1.2), at + (b - at) * .5, .16, .5); put(F, S.swish(d, 500, 4200, 30 + i), at, .24)
        for q in range(3 - i - 1): put(F, S.bloop(700 + 160 * q, 520, .05), at + 9 + q, .26, .55 + .1 * q)  # bilele rămase recad pe băncuță
        put(F, S.thump(.2), b, .60); put(F, fx["pop"], b, .32); put(F, A.gulp(), b + 1.5, .74); put(F, S.boing(205, .36, .9), b + 3, .20)
        x = A.fierbe((p - a - 2) / FPS, 25 + i); put(F, x, a + 1, .40); w = (p - a - 1) / FPS; put(F, S.swish(w + .1, 260, 2800, 40 + i) * np.linspace(.2, 1, int(S.SR * (w + .1))), a, .30); put(F, S.whistle(300, 1040, min(.62, w * .6), 16, 1.4), p - 1 - min(15, w * .6 * FPS), .17)
        put(F, S.bloop(180, 1250, .16), p - 2, .62); put(F, fx["pop"], p - .2, .80); put(F, S.thump(.4), p + .3, .62); put(F, S.boing(150, .6 if i < 2 else .3, 1.6), p + 1, .24); put(F, fx["sparkle"], p + 2, .20 if i < 2 else .24)
        for _ in range(10): put(F, S.bloop(rng.uniform(500, 1100), rng.uniform(900, 2100), .05), p + rng.uniform(3, 14), rng.uniform(.06, .15), rng.uniform(.15, .85))
    put(F, S.swish(1.0, 900, 8000, 50) * np.linspace(0, 1, int(S.SR * 1.0)) ** 2, 335, .5); put(F, S.boing(120, .5, .5), 145, .20); put(F, S.boing(135, .5, .5), 239, .18)
    # se scutură ca un cățel ud
    for sc, ori in ((155, 3), (244, 4)):
        for q in range(2 * ori): put(F, S.swish(.11, 700, 5200, 60 + q), sc + 1.5 * q, .34, .28 if q % 2 else .72); put(F, S.boing(300 + 40 * (q % 2), .10, .4), sc + 1.5 * q, .13)
        for _ in range(16): f = sc + rng.uniform(1, 14); h = rng.uniform(500, 1200); put(F, S.bloop(h, h * 1.6, .045), f, rng.uniform(.06, .15), .12 if rng.uniform() < .5 else .88)
        put(F, fx["sparkle"], sc + 2 * ori + 4, .16)
    # ROZ! inimioare, salturi, curcubeul
    put(F, fx["magic"], 361, .24); put(F, fx["tada"], 362, .08)
    for i, f in enumerate((362, 363, 364, 365, 366, 367, 384, 386, 390, 398, 400)): put(F, S.bloop(620 + 70 * i, 1250 + 110 * i, .07), f, .17, .2 + .06 * i); put(F, B.clinchet(2300 + 190 * i, .3), f + .6, .05, .2 + .06 * i)
    for a, b in ((372, 384), (386, 396), (398, 408)): put(F, S.boing(210, .24, 1.5), a, .16 if a == 372 else .20); put(F, S.thump(.24), b, .56)
    # floarea: „pluc!”, snif, snif… haa… HAAA
    put(F, S.bloop(260, 1050, .10), 423, .50, .66); put(F, S.swish(.24, 600, 4200, 70), 421, .18, .66)
    for i, f in enumerate((437, 443)): put(F, snif(i + 1), f, .34, .56)
    put(F, haa(.36), 451.5, .40); put(F, mare[:k], 465, .62)
    for i in range(8): put(F, B.clinchet(2900 + 240 * (i % 3), .16), 450 + 2.2 * i, .026, .6)

    # vocea
    def clip(k): return S.load(P / "kids" / "v" / lang / f"h_{k}.mp3")

    def fade(x, a=.006, b=.02): x = x.copy(); i, j = int(a * S.SR), int(b * S.SR); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
    for k_, f in SAY.items():
        x = clip(k_)
        if k_ == "ciu": x = tipat(x[pauza(x):]); f = CIU - .3
        x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); put(V, fade(x), f, 1.15 if k_ == "ciu" else 1.0)
    act = np.abs(V) > .15 * np.abs(V).max(); V *= 10 ** (-14.0 / 20) / (np.sqrt((V[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    e[:int(24 / FPS * S.SR)] *= .3  # strănutul rămâne aproape la toată tăria
    t = np.arange(L) / S.SR * FPS; e = e * np.where((t > 362) & (t < 384), .74, .58)[:, None]; Mz *= 1 - e; F *= 1 - e; X = limita(Mz + F + np.stack([V, V], 1)); S.save(out, X); return {"muzica": Mz.mean(1), "efecte": F.mean(1), "voce": V}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, {k: f for k, f in SAY.items() if k != "ciu"})  # strănutul e făcut să bubuie


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    im = im.convert("RGBA")
    if f < RUNDE[0][0]: im.alpha_composite(B.eticheta(SCRIS[lang], WORDS[lang][2][:-1]), (0, 262)); return im
    for i, (a, p, e, c2, c3, w) in enumerate(RUNDE):
        if not a <= f < e: continue
        u = float(np.clip((f - 370) / 6, 0, 1)) if i == 2 else 0.0; u = u * u * (3 - 2 * u)  # la ROZ rămâne doar cuvântul, mai sus: loc pentru salturi
        t = f / FPS; out = float(np.clip((e - f) / FPS / .16, 0, 1)) * (1 - u); sp = lambda f0: K.spring((f - f0 + 1) / FPS) if f >= f0 else 0.0; cy = 356; X = (150, 345, 540, 735, 930); D = 176  # noqa: E731
        wob = lambda j: 5 * np.sin(t * 5.2 + j); sw = 1 + (.05 * np.sin(t * 22) * np.clip((f - (p - 20)) / 18, 0, 1) if f < p else 0)  # noqa: E731
        A.pune(im, A.bomboana("alb", D), X[0], cy + wob(0), sp(a) * out); A.pune(im, A.bomboana(c2, D), X[2], cy + wob(2), sp(a + 3) * out)
        for ch, x, f0, j in (("+", X[1], a + 1.5, 1), ("=", X[3], a + 5, 3)): A.pune(im, K.letter(ch, 170, (96, 62, 168))[0], x, cy - 6 + wob(j), sp(f0) * out)
        if f < p: A.pune(im, K.letter("?", 215, (233, 48, 118))[0], X[4], cy - 8 + wob(4), sp(a + 7) * sw, 9 * np.sin(t * 6.5))
        else: A.pune(im, A.bomboana(c3, int(D * 1.14)), X[4], cy + wob(4), sp(p) * out)
        if f >= w: tx = WORDS[lang][i]; K.draw(im, tx, [CERNEALA[c3]], 540, 566 - 186 * u, min(215, int(1500 / len(tx))), (f - w + 1) / FPS, (e - f) / FPS)
    return im


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / "muzica.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / "muzica.wav", o / f"mix_{lg}.wav"), tr))
