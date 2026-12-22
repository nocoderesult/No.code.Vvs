"""„Apără-l pe Blup 10 secunde!” (blender/ploaie.py): degetul desenat, scrisul de pe ecran, muzica și sunetele. Fiecare bilă
care lovește umbrela se aude: loviturile vin din fizica filmului (blender/ploaie_bile.npz), deci sunetul e chiar al imaginii.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en ploaie"""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from . import kids_film_brad as B
from . import kids_film_cadou as C
from . import kids_film_make as K
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_film_stranut import limita
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import ploaie as F  # noqa: E402  (mișcarea și fizica: aceleași ca în imagine)

NUME, SETURI = "apara-l-10-secunde", ("culori", "ploaie")
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = {k: f for k, f in F.SAY}
SCRIS = {"ro": ("Apără-l pe Blup", "10 secunde!"), "en": ("Protect Blup", "for 10 seconds!")}
AICI = {"ro": ("Pune degetul aici", "fără să atingi ecranul"), "en": ("Put your finger here", "don't touch the screen")}
RIDICA = {"ro": "Ridică degetul!", "en": "Lift your finger!"}
CUVINTE = {"ro": (("ROȘU", 80, 108), ("GALBEN", 116, 156), ("ALBASTRU", 164, 204), ("TOATE!", 212, 296)), "en": (("RED", 80, 108), ("YELLOW", 116, 156), ("BLUE", 164, 204), ("ALL!", 212, 296))}
BRAVO = {"ro": "BRAVO!", "en": "BRAVO!"}
ROSU, MOV = (238, 34, 74), (52, 30, 92)
CL, FG, PZ, MR, GT, TU, GL, ST, BR, CE, HP, TI, XY = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13
PROG = {CL: 71, FG: 70, PZ: 45, MR: 12, GT: 24, TU: 58, GL: 9, ST: 44, BR: 61, CE: 8, HP: 46, TI: 47, XY: 13}
AC = {"C": ("C4", "E4", "G4"), "F": ("C4", "F4", "A4"), "G": ("B3", "D4", "G4"), "Am": ("C4", "E4", "A4"), "E": ("B3", "E4", "G#4")}
# ploaia: (început, acordul, basul, treptele pe care cad bilele la marimbă)
MASURI = ((60, "C", ("C2", "G2"), ("C5", "D5", "E5", "G5", "A5", "C6")), (108, "F", ("F2", "C3"), ("C5", "D5", "F5", "G5", "A5", "C6")), (156, "G", ("G2", "D3"), ("B4", "D5", "E5", "G5", "A5", "B5")),
          (204, "Am", ("A2", "E2"), ("A4", "C5", "D5", "E5", "G5", "A5")), (252, "E", ("E2", "B2"), ("G#4", "B4", "D5", "E5", "G#5", "B5")))


# ---------------------------------------------------------------- muzica
def pe_saisprezecimi():
    """Ploaia cântă: din fiecare șaisprezecime (3 cadre), cea mai tare lovitură în deget dă o notă, după locul în care cade."""
    e = F.simulate()["ev"]; e = e[(e[:, 1] == 0) & (e[:, 0] >= F.GO - .6) & (e[:, 0] < F.GATA)]; o = []
    for f in range(F.GO, F.GATA, 3):
        q = e[(e[:, 0] >= f - .6) & (e[:, 0] < f + 2.4)]
        if len(q): i = q[:, 3].argmax(); o.append((f, float(q[i, 2]), float(q[i, 3])))
    return o


def music(path: Path):
    """120 BPM, pozițiile sunt în cadre (12 = o bătaie). Pândă și numărătoare; zece secunde de ploaie care cântă la marimbă;
    potopul; liniște; pe vârfuri, „ridică degetul”; o singură bilă; tot norul; doi ochi; „Încă o dată!”."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))
    # pânda: corzile tremură, fagotul umblă pe vârfuri, timpanul numără
    for x, v in (("A3", 52), ("C4", 46), ("D#4", 46)): add(0, ST, x, v, 1.95); add(24, ST, x, v + 8, 2.9, 1)
    drum(0, 49, 44, 1.0); add(0, TI, "A2", 96, .6); add(0, BR, "A2", 60, .35)
    for f, x in ((12, "A2"), (18, "G#2"), (30, "A2"), (42, "A#2"), (54, "B2")): add(f, FG, x, 74, .3); add(f, PZ, x, 62, .2, 12)
    for f, v in ((24, 78), (36, 90), (48, 104)): add(f, TI, "E2", v, .4); drum(f, 76, 76)
    for i in range(9): drum(51 + i, 38, 22 + 9 * i, .08); add(51 + i, TI, "E2", 34 + 8 * i, .1)
    # zece secunde de ploaie
    for i, (a, c, (b1, b2), _) in enumerate(MASURI):
        tare = i >= 3; drum(a, 49 if i in (0, 3) else 81, (100, 60, 60, 112, 60)[i], 1.2); add(a, TI, b1, 100 if i in (0, 3) else 60, .5)
        for q in range(4):
            f = a + 12 * q; add(f, TU, b1 if q % 2 == 0 else b2, 104 if q == 0 else 92, .42); drum(f, 36, 108 if q % 2 == 0 else 84); drum(f + 6, 39 if q % 2 else 70, 62 if q % 2 else 48)
            for h in (0, 3, 6, 9): drum(f + h, 70, 46 if h % 6 == 0 else 32)
            for h, v in ((6, 60), (9, 44)): [add(f + h + .2 * j, GT, x, v, .25, 12) for j, x in enumerate(AC[c])]
            if tare:  # potopul: tobele se îndesesc, alămurile cad din semiton în semiton
                drum(f + 3, 36, 70); drum(f + 9, 41, 84); [drum(f + h, 38, 40 + 3 * (f + h - 204) // 8, .1) for h in (1.5, 4.5, 6, 7.5, 9, 10.5) if not 208 < f + h < 238]  # aici spune „Toate deodată!”
                add(f, BR, AC[c][q % 3], 84, .3, -12); add(f + 6, BR, AC[c][(q + 1) % 3], 74, .25, -12); add(f, TI, b1, 82, .3)
        if tare: [add(a, ST, x, 66 + 14 * (i - 3), 3.95) for x in AC[c]]
    # clarinetul răspunde după fiecare culoare (cât vorbește Blup, tace)
    for f, x, d in ((60, "G5", .45), (66, "E5", .45), (72, "C5", .4), (99, "E5", .2), (102, "F5", .2), (105, "G5", .2), (108, "A5", .5), (138, "C6", .3), (142, "A5", .3), (146, "F5", .3), (150, "A5", .4), (156, "B5", .5), (186, "D6", .3), (190, "B5", .3), (194, "G5", .3), (198, "B5", .4)): add(f, CL, x, 82, d)
    for f, x, d in ((232, "E5", .24), (235, "D#5", .24), (238, "E5", .24), (241, "F5", .24), (244, "E5", .24), (247, "D#5", .24), (250, "E5", .9)): add(f, CL, x, 78, d)
    for i in range(16): add(268 + 2 * i, XY, 76 + i, 52 + 3 * i, .14); drum(268 + 2 * i, 38, 46 + 4 * i, .1)
    for f, x, w in pe_saisprezecimi():
        tr_ = next(m[3] for m in MASURI[::-1] if f >= m[0]); i = int(np.clip((x + 1.2) / 3.0 * 6, 0, 5)); add(f, MR, tr_[i], 60 + 4.2 * min(w, 10), .22); add(f, GL, tr_[i], 20 + 2 * min(w, 10), .2, 12)
    # gata: „ta-dam!” și o cutie muzicală cât îți mulțumește
    drum(F.GATA, 49, 96, 1.6); drum(F.GATA, 36, 112); [add(F.GATA, BR, x, 92, .30) for x in ("C4", "E4", "G4", "C5")]; add(F.GATA, TU, "C2", 108, .5); add(F.GATA, TI, "C2", 100, .5)
    for i, x in enumerate(("G5", "C6", "E6", "G6")): add(301 + 2 * i, HP, x, 54, .6)
    for i, x in enumerate(("E6", "G6", "C7", "G6")): add(309 + 6 * i, CE, x, 46, .5)
    # „Acum ridică degetul!”: pe vârfuri, din semiton în semiton
    for i, x in enumerate(("C4", "C#4", "D4", "D#4", "E4", "F4", "F#4", "G4", "G#4", "A4", "A#4", "B4")): add(330 + 3 * i, PZ, x, 48 + 3 * i, .2); add(330 + 3 * i, FG, x, 40 + 2 * i, .2, -12)
    for f in (338, 350, 361): drum(f, 76, 62); drum(f + 2, 77, 50)
    for x in ("B4", "D5", "F5"): add(348, ST, x, 48, 1.45)
    # o singură bilă; apoi se adună tunetul
    add(F.TIC, XY, "G6", 104, .2); drum(F.TIC, 76, 96); add(383, FG, "C3", 54, .3)
    for i in range(12): add(385 + i, TI, "C2", 30 + 8 * i, .1); drum(385 + i, 38, 10 + 8 * i, .08); drum(385 + i, 41, 14 + 8 * i, .1)
    for x in ("C3", "D#3", "F#3", "A3"): add(385, ST, x, 58, .98)
    drum(F.PLEOSC, 49, 127, 1.8); drum(F.PLEOSC, 57, 118, 1.8); drum(F.PLEOSC, 36, 127); drum(F.PLEOSC, 41, 122); [add(F.PLEOSC, TU, x, 124, .9) for x in ("C1", "C2")]; [add(F.PLEOSC, BR, x, 96, .30) for x in ("C3", "D#3", "F#3", "A3")]; add(F.PLEOSC, TI, "C2", 124, 1.0)
    for i in range(14): add(399 + 1.4 * i, XY, 91 - 2 * i, 60 - 3 * i, .1)
    # doi ochi, ca un periscop
    for i, x in enumerate(("G3", "A3", "B3")): add(419 + 2 * i, FG, x, 60, .15)
    for f, x in ((424, "E5"), (430, "G5")): add(f, PZ, x, 76, .2); add(f, XY, x, 56, .15, 12)
    for i, x in enumerate(("C5", "D5", "E5", "F#5", "G5")): add(434 + 1.8 * i, PZ, x, 58 + 7 * i, .14)
    # „Încă o dată!”: fanfara, apoi iar la pândă
    drum(F.POP, 49, 116, 1.6); drum(F.POP, 36, 122); add(F.POP, TU, "C2", 112, .5); [add(F.POP, BR, x, 104, .45) for x in ("C4", "E4", "G4", "C5")]; [add(F.POP + 1.2 * i, HP, x, 66, .5) for i, x in enumerate(("C5", "E5", "G5", "C6", "E6", "G6"))]
    for f, x, d in ((456, "G5", .22), (459, "G5", .22), (462, "A5", .22), (465, "B5", .22), (468, "C6", .6)): add(f, CL, x, 84, d); add(f, GL, x, 50, d, 12); add(f, TU, "G2" if f < 468 else "C2", 84, .2); drum(f, 36 if f in (456, 462, 468) else 39, 88)
    for i in range(8): drum(472 + i, 38, 20 + 6 * i, .08)
    for x, v in (("A3", 40), ("C4", 36), ("D#4", 36)): add(472, ST, x, v, .66)
    render(E, path, PROG, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- sunetele
def bile() -> np.ndarray:
    """Plasticul bilelor: unde viteza uneia se schimbă brusc, sună un „toc”. La avalanșă, un huruit de sute de bile."""
    d = F.simulate(); P, V = d["p"], d["v"]; rng = np.random.default_rng(3); L = int(S.SR * N / FPS); out = np.zeros((L + S.SR, 2)); viu = P[..., 2] > -30
    for f in range(50, N - 1):
        ok = viu[f] & viu[f + 1]; dv = V[f + 1] - V[f]; dv[:, 2] += 17.0 / FPS; e = np.linalg.norm(dv, axis=1) * ok; hit = np.flatnonzero(e > 1.6); mult = 34 if 396 <= f < 420 else 12
        if f in (F.POP, F.POP - 1, F.POP + 1): continue
        if len(hit) > mult: hit = hit[np.argsort(-e[hit])[:3 * mult]]; hit = rng.choice(hit, mult, replace=False) if len(hit) > mult else hit
        for i in hit:
            a = min(1.0, (e[i] - 1.2) / 9) ** 1.1 * rng.uniform(.5, 1.0); k = int((f + rng.uniform(0, 1)) / FPS * S.SR); x = S.clack(rng, a) * a; pan = float(np.clip(.5 + P[f, i, 0] / 6, .12, .88)); out[k:k + len(x), 0] += x * (1 - pan); out[k:k + len(x), 1] += x * pan
    return out[:L] * .34


def bip(h: float, dur=.16) -> np.ndarray:
    """Numărătoarea: un „bip” moale, de jucărie."""
    t = np.arange(int(S.SR * dur)) / S.SR; return (np.sin(2 * np.pi * h * t) + .32 * np.sin(4 * np.pi * h * t) + .10 * np.sin(6 * np.pi * h * t)) * np.minimum(1, t / .004) * np.exp(-t / (dur * .42)) * .6


def tunet(dur: float) -> np.ndarray:
    """Norul se înfurie: un huruit jos, care crește."""
    m = int(S.SR * dur); r = np.random.default_rng(8).standard_normal(m); t = np.linspace(0, 1, m); x = R.trece_banda(r, 38, 170); return x / (np.abs(x).max() + 1e-9) * (.12 + .88 * t ** 1.6) * (1 + .35 * np.sin(2 * np.pi * 9 * t * dur)) * np.minimum(1, (1 - t) * 30)


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); Z = np.zeros((L, 2)); V = np.zeros(L); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(frame / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        if dst.ndim == 1: dst[k:k + m] += x[:m]
        else: x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "magic": "kids/m/magic.wav", "tada": "kids/tada.wav"}.items()}
    put(Mz, R.citeste(mu), 0); Mz *= 10 ** (-18.5 / 20) / (np.sqrt((Mz ** 2).mean()) + 1e-9); X += bile(); rng = np.random.default_rng(21)
    # pânda: norul mârâie, bilele zornăie în el
    put(X, tunet(2.2), 0, .30); put(X, S.boing(150, .4, 1.2), 1, .16); put(X, S.swish(.2, 500, 3200, 4), 22, .16)
    for f in np.arange(2, 52, 3.1): put(X, S.clack(rng, .2), f + rng.uniform(0, 1.5), .035, rng.uniform(.3, .7))
    for i, f in enumerate((24, 36, 48)): put(Z, bip(660), f, .30)  # numărătoarea nu se dă după voce
    put(Z, bip(1320, .34), F.GO, .42); put(X, S.swish(.35, 300, 5200, 5), F.GO - 3, .34); put(X, S.thump(.35), F.GO, .55); put(X, fx["pop"], F.GO, .30)
    # ceasul: un tic la fiecare secundă, bipuri la ultimele trei
    for i in range(1, 10): f = F.GO + 24 * i; put(X, R.tic(1.0, i % 2 == 0), f, .30); (put(X, bip((740, 830, 930)[i - 7]), f, .40) if i >= 7 else None)
    # el: strâns de frică, apoi curaj, dans, tachinare
    put(X, S.boing(120, .35, .5), 61, .20); put(X, S.bloop(420, 1200, .12), 77, .32); put(X, S.boing(230, .32, 1.4), 78, .22)
    for f in (108, 120, 132, 144): put(X, S.boing(205 + 10 * (f % 5), .22, 1.2), f, .13)
    for f in (180, 186, 192, 198): put(X, S.bloop(700, 1050, .06), f, .16, .4 if f % 12 else .6)
    put(X, tunet(1.0), 190, .40); put(X, tunet(2.4), 240, .30); put(X, S.swish(.4, 200, 2600, 6), 200, .40); put(X, S.whistle(980, 420, .30, 9, 1.2), 206, .10); put(X, S.boing(110, .4, .5), 252, .18)
    # gata!
    put(X, fx["tada"], F.GATA, .13); put(X, fx["sparkle"], F.GATA + 2, .30); put(X, S.bloop(300, 1200, .14), 302, .34); put(X, fx["magic"], 306, .14)
    # „ridică degetul”: trei semne în sus, apoi degetul pleacă
    for i, f in enumerate((338, 350, 361)): put(X, S.whistle(420 + 60 * i, 900 + 130 * i, .20, 0, .8), f, .12)
    put(X, S.swish(.42, 400, 6500, 9), F.SUS - 1, .42); put(X, S.whistle(500, 1900, .36, 0, .8), F.SUS, .13)
    # „tic”… și tot norul
    put(X, S.clack(np.random.default_rng(2), .9), F.TIC, .85); put(X, S.boing(420, .22, .6), F.TIC + .5, .20); put(X, S.bloop(900, 560, .07), 383, .16)
    put(X, tunet(.60), 384, .80); put(X, S.whistle(1500, 260, .30, 0, 1.0), 390, .16); put(X, S.thump(.6), F.PLEOSC, .95); put(X, S.thump(.4), F.PLEOSC + 3, .60); put(X, C.fosnet(.9, 11, 1200, 9000, 60), F.PLEOSC, .22)
    # ochii: „plop”, clipit, clipit
    put(X, S.bloop(170, 620, .24), 421, .52); put(X, S.swish(.3, 300, 1600, 12), 418, .14)
    for f, pan in ((424, .3), (430, .7)): put(X, S.swish(.10, 700, 3600, int(f)), f - 1, .14, pan)
    for f in (427.6, 434.2): put(X, S.bloop(1300, 900, .04), f, .20); put(X, S.bloop(1500, 1100, .04), f + 1.2, .14)
    put(X, S.boing(140, .28, .5), 440, .22)
    # BUM: „Încă o dată!”
    put(X, S.thump(.5), F.POP, .95); put(X, fx["pop"], F.POP, .75); put(X, S.bloop(180, 1500, .18), F.POP - .5, .55); put(X, S.boing(180, .6, 1.8), F.POP + 2, .26); put(X, fx["sparkle"], F.POP + 3, .22); put(X, S.swish(.6, 400, 7000, 14), F.POP, .34)
    for _ in range(26): f = F.POP + rng.exponential(5.0) + .5; put(X, S.clack(rng, rng.uniform(.2, .8)), f, .22 * math.exp(-(f - F.POP) / 14), rng.uniform(.08, .92))
    put(X, S.thump(.24), 459, .5); put(X, S.boing(190, .3, 1.2), 460, .18); put(X, S.swish(.34, 300, 2400, 15), 462, .16)

    # vocea
    def clip(k): return S.load(P / tracks[k]["file"]) if "file" in tracks[k] and (P / tracks[k]["file"]).exists() else S.load(P / "kids" / "v" / lang / f"{'c' if k in ('red', 'yellow', 'blue', 'again') else 'u'}_{k}.mp3")
    for k_, f in SAY.items(): x = clip(k_); x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); i = int(.005 * S.SR); x[:i] *= np.linspace(0, 1, i); x[-i:] *= np.linspace(1, 0, i); put(V, x, f, 1.12 if k_ in ("ajutor", "toate", "again") else 1.0)
    act = np.abs(V) > .15 * np.abs(V).max(); V *= 10 ** (-13.5 / 20) / (np.sqrt((V[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    t = np.arange(L) / S.SR * FPS; e = e * np.where((t > 200) & (t < 300), .84, .66)[:, None]; Mz *= 1 - e; X *= 1 - e; X += Z; S.save(out, limita(Mz + X + np.stack([V, V], 1))); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, SAY)


# ---------------------------------------------------------------- degetul
@lru_cache(None)
def axa():
    """Mijlocul degetului pe ecran, din aceeași umbrelă pe care o lovesc bilele: (x, y) de la vârf spre dreapta și raza în pixeli."""
    D = F.DEG; X = np.linspace(D["x0"], 2.7, 60); P = F.proi(np.stack([X, 0 * X, D["z"] - D["arc"] * (X - D["xm"]) ** 2], 1)); r = float(F.proi([(0, 0, D["z"])])[0][1] - F.proi([(0, 0, D["z"] + D["r"])])[0][1]); return P, r


def contur():
    """Forma mâinii: arătătorul întins peste Blup, un deget îndoit deasupra și degetul mare dedesubt. Întoarce trei poligoane (px)."""
    P, r = axa(); x0, y0 = P[0]; xs = np.linspace(0, 1, 90); L = P[-1][0] - x0
    yc = lambda x: np.interp(x, P[:, 0], P[:, 1])  # noqa: E731
    w = lambda s: r * (1.0 + .035 * np.exp(-((s - 235) / 60) ** 2) + .055 * np.exp(-((s - 520) / 75) ** 2) - .03 * np.exp(-((s - 380) / 70) ** 2))  # noqa: E731  încheieturile
    sus = [(x0 + t * L, yc(x0 + t * L) - w(t * L)) for t in xs]; jos = [(x0 + t * L, yc(x0 + t * L) + w(t * L)) for t in xs]; varf = [(x0 - w(0) * 1.06 * math.sin(a), y0 - w(0) * math.cos(a)) for a in np.linspace(0, math.pi, 40)]
    ar = sus[::-1] + varf + jos

    def capsula(a, b, r0, r1, n=26):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); m = np.array([-d[1], d[0]]); o = [tuple(a + m * r0), tuple(b + m * r1)]; an = math.atan2(m[1], m[0]); o += [tuple(b + r1 * np.array([math.cos(an - t), math.sin(an - t)])) for t in np.linspace(0, math.pi, n)]; return o + [tuple(a - m * r0)]
    return ar, capsula((1180, y0 - 214), (930, y0 - 168), 92, 82), capsula((1190, y0 + 236), (905, y0 + 168), 96, 78)


@lru_cache(None)
def masti(s=2):
    """Măștile de plin (la dublu), decupate la zona mâinii: (x, y, plin arătător, plin celelalte două)."""
    A, S, G = contur(); y0 = int(min(y for q in (A, S, G) for _, y in q)) - 30; h = int(max(y for q in (A, S, G) for _, y in q)) + 40 - y0; o = []
    for lista in ((A,), (S, G)):
        m = Image.new("L", (W * s, h * s), 0); D = ImageDraw.Draw(m); [D.polygon([(x * s, (y - y0) * s) for x, y in q], fill=255) for q in lista]; o.append(m)
    return y0, h, o[0], o[1]


def linie(D, P, s, y0, gros, cul, pas=None, faza=0.0):
    """Trage conturul: întreg sau din liniuțe care merg de-a lungul lui (pas = (liniuță, gol))."""
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    if pas is None: Q = [tuple(q) for q in np.stack([P[:, 0] * s, (P[:, 1] - y0) * s], 1)]; D.line(Q, fill=cul, width=int(gros * s), joint="curve"); return
    a = -(pas[0] + pas[1]) + faza % (pas[0] + pas[1])
    while a < d[-1]:
        t = np.linspace(max(0, a), min(d[-1], a + pas[0]), 9)
        if t[-1] > t[0]: Q = [((np.interp(u, d, P[:, 0])) * s, (np.interp(u, d, P[:, 1]) - y0) * s) for u in t]; D.line(Q, fill=cul, width=int(gros * s), joint="curve"); [D.ellipse((x - gros * s / 2, y - gros * s / 2, x + gros * s / 2, y + gros * s / 2), fill=cul) for x, y in (Q[0], Q[-1])]
        a += pas[0] + pas[1]


@lru_cache(None)
def unghie(plin: bool, s=2):
    """Unghia, lungită pe deget: roz pal, cu lunula și vârful alb. Întoarce (imagine la dublu, x, y)."""
    P, r = axa(); x0, y0 = P[0]; a, b, h = x0 - r * .88, x0 + r * .56, r * .57; o = 16; w_, h_ = int(b - a + 2 * o) * s, int(2 * h + 2 * o) * s; m = Image.new("L", (w_, h_), 0); D = ImageDraw.Draw(m); X0, Y0, X1, Y1 = o * s, o * s, w_ - o * s, h_ - o * s; ra = int(h * .98 * s)
    D.rounded_rectangle((X0, Y0, X1, Y1), radius=int(h * .62 * s), fill=255); D.rectangle((X0, Y0, X0 + ra, Y1), fill=0); D.ellipse((X0, Y0, X0 + 2 * ra, Y1), fill=255)
    z = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); f = Image.new("RGBA", (w_, h_), (255, 206, 216, 255)); G = ImageDraw.Draw(f); G.ellipse((X0 + int(.20 * r * s), Y0 - 30 * s, X0 + int(.20 * r * s) + 4 * ra, Y1 + 30 * s), fill=(255, 206, 216, 255)); v = Image.new("RGBA", (w_, h_), (255, 246, 248, 255)); mv = Image.new("L", (w_, h_), 255); ImageDraw.Draw(mv).ellipse((X0 + int(.17 * r * s), Y0 - int(.25 * h * s), X0 + int(.17 * r * s) + int(3.2 * h * s), Y1 + int(.25 * h * s)), fill=0); f.paste(v, (0, 0), mv); G = ImageDraw.Draw(f); G.ellipse((X1 - int(.34 * r * s), Y0 + int(.42 * h * s), X1 + int(.30 * r * s), Y1 - int(.42 * h * s)), fill=(255, 232, 238, 255)); G.rounded_rectangle((X0 + int(.36 * r * s), Y0 + int(.26 * h * s), X0 + int(.98 * r * s), Y0 + int(.26 * h * s) + 12 * s), radius=6 * s, fill=(255, 255, 255, 235))
    z.paste(f, (0, 0), m); e = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(9))); z.paste(Image.new("RGBA", (w_, h_), (*(MOV if plin else ROSU), 255)), (0, 0), e.filter(ImageFilter.GaussianBlur(1))); return z, a - o, y0 - h - o


def mana(im: Image.Image, plin: float, faza: float, dx=0.0, dy=0.0, alfa=1.0, text=(), pe=1.0):
    """Mâna peste imagine. plin 0 = conturul punctat („pune degetul aici”), 1 = degetul desenat, care apără."""
    if alfa <= .02: return
    s = 2; y0, h, A, C = masti(); a_, su, gr = contur(); z = Image.new("RGBA", A.size, (0, 0, 0, 0)); D = ImageDraw.Draw(z)
    tot = ImageChops.lighter(A, C); sh = tot.resize((W // 2, h // 2)).filter(ImageFilter.GaussianBlur(9)).resize(A.size); q = Image.new("RGBA", A.size, (30, 16, 60, 0)); q.putalpha(sh.point(lambda v: int(v * (.16 + .18 * plin)))); z.alpha_composite(q, (0, 14 * s))
    af = int(255 * (.60 + .38 * plin)); cul = tuple(int(ROSU[i] * (1 - plin) + MOV[i] * plin) for i in range(3)); pas = None if plin > .5 else (40, 27); gros = 9 if plin > .5 else 11
    for lista, m, k in (((su, gr), C, .94), ((a_,), A, 1.0)):
        g = np.linspace(0, 1, A.size[1])[:, None]; j0, j1 = (np.flatnonzero(np.array(m).any(1))[[0, -1]] / A.size[1]); u = np.clip((g - j0) / (j1 - j0), 0, 1); f = np.zeros((A.size[1], A.size[0], 4), np.uint8); f[..., :3] = (np.array([255, 255, 255]) * (1 - u[..., None] ** 2.2 * .16) + np.array([176, 178, 226]) * u[..., None] ** 2.2 * .16) * k; f[..., 3] = (np.array(m).astype(float) * af / 255).astype(np.uint8); z.paste(Image.fromarray(f), (0, 0), m if plin > .5 else None) if plin > .5 else z.alpha_composite(Image.fromarray(f))
        D = ImageDraw.Draw(z); [linie(D, q_, s, y0, gros, (*cul, 255), pas, faza) for q_ in lista]
    u, ux, uy = unghie(plin > .5); z.alpha_composite(u, (int(ux * s), int((uy - y0) * s)))
    P, r = axa()
    if plin > .5 and not text:  # cutele de la încheieturi
        for sx, cate, l in ((232, 2, .36), (520, 3, .44)):
            for i in range(cate): x = P[0][0] + sx + i * 17; y = np.interp(x, P[:, 0], P[:, 1]); D.arc(((x - 15) * s, (y - r * l - y0) * s, (x + 15) * s, (y + r * l - y0) * s), 270, 90, fill=(*MOV, 215), width=5 * s)
    if text and pe > .02:
        t = Image.new("RGBA", A.size, (0, 0, 0, 0)); T = ImageDraw.Draw(t); x1 = P[0][0] + r * .56 + 22; x2 = 1052; cx = (x1 + x2) / 2; mari = (76, 44) if len(text) > 1 else (92,); ys = (-26, 40) if len(text) > 1 else (2,)
        for tx, m0, yy in zip(text, mari, ys):
            while sum(K.font(m0, ord(c) > 255).getlength(c) for c in tx) > x2 - x1 - 8: m0 -= 1
            la = sum(K.font(m0, ord(c) > 255).getlength(c) for c in tx); x = cx - la / 2; yb = np.interp(cx, P[:, 0], P[:, 1]) + yy - y0
            for c in tx: f = K.font(m0 * s, ord(c) > 255); T.text((x * s, yb * s), c, font=f, fill=(*(ROSU if yy < 20 else MOV), 255), anchor="lm"); x += K.font(m0, ord(c) > 255).getlength(c)
        if pe < 1: t.putalpha(t.split()[3].point(lambda v: int(v * pe)))
        z.alpha_composite(t)
    z = z.resize((W, h), Image.LANCZOS)
    if alfa < 1: z.putalpha(z.split()[3].point(lambda v: int(v * alfa)))
    X, Y = int(round(dx)), int(round(y0 + dy)); im.alpha_composite(z.crop((max(0, -X), max(0, -Y), min(W, W - X), h)), (max(0, X), max(0, Y)))


@lru_cache(None)
def zguduit():
    """Cât coboară degetul la fiecare cadru, din loviturile adevărate."""
    e = F.simulate()["ev"]; e = e[(e[:, 1] == 0) & (e[:, 3] > 2.5)]; o = np.zeros(N)
    for t, _, _, w, _ in e:
        i = np.arange(max(0, int(math.ceil(t))), min(N, int(t) + 9)); o[i] += .55 * w ** .8 * np.exp(-(i - t) / 1.8)
    return np.minimum(o, 13)


# ---------------------------------------------------------------- ceasul și scrisul
def ceas(im: Image.Image, cat: float, nr: str, x=152, y=352, k=1.0):
    """Câte secunde mai sunt: un disc alb cu un inel care se golește."""
    s = 3; R = int(92 * k); w = (2 * R + 40) * s; z = Image.new("RGBA", (w, w), (0, 0, 0, 0)); c = w / 2; sh = Image.new("L", (w, w), 0); ImageDraw.Draw(sh).ellipse((c - R * s, c - R * s + 8 * s, c + R * s, c + R * s + 8 * s), fill=110); q = Image.new("RGBA", (w, w), (30, 16, 60, 0)); q.putalpha(sh.filter(ImageFilter.GaussianBlur(7 * s))); z.alpha_composite(q); D = ImageDraw.Draw(z); D.ellipse((c - R * s, c - R * s, c + R * s, c + R * s), fill=(255, 255, 255, 255)); r = (R - 11 * k) * s; D.arc((c - r, c - r, c + r, c + r), 0, 360, fill=(236, 226, 240, 255), width=int(15 * k * s))
    if cat > 0: D.arc((c - r, c - r, c + r, c + r), -90, -90 + 360 * min(1, cat), fill=(*ROSU, 255), width=int(15 * k * s))
    f = K.font(int((92 if len(nr) > 1 else 112) * k * s), False); D.text((c, c + 5 * s), nr, font=f, fill=(*MOV, 255), anchor="mm"); z = z.resize((w // s, w // s), Image.LANCZOS); im.alpha_composite(z, (int(x - z.width / 2), int(y - z.height / 2)))


def sageti(im: Image.Image, f: int, alfa: float):
    """Două vârfuri de săgeată care urcă: ridică!"""
    P, r = axa(); s = 2; z = Image.new("RGBA", (260 * s, 260 * s), (0, 0, 0, 0)); D = ImageDraw.Draw(z)
    for i in range(3):
        u = ((f / 12 + i / 3) % 1); y = 215 - 175 * u; a = int(255 * math.sin(math.pi * u) ** .7 * alfa); D.line([(70 * s, (y + 38) * s), (130 * s, y * s), (190 * s, (y + 38) * s)], fill=(255, 255, 255, a), width=30 * s, joint="curve"); D.line([(70 * s, (y + 38) * s), (130 * s, y * s), (190 * s, (y + 38) * s)], fill=(*ROSU, a), width=19 * s, joint="curve")
    z = z.resize((260, 260), Image.LANCZOS); im.alpha_composite(z, (520, int(P[0][1] - r - 268)))


CUL = {"ROȘU": (222, 20, 34), "RED": (222, 20, 34), "GALBEN": (238, 158, 0), "YELLOW": (238, 158, 0), "ALBASTRU": (18, 84, 226), "BLUE": (18, 84, 226)}


def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    im = im.convert("RGBA"); faza = f * 3.2; puls = 1 + .5 * math.sin(f / 6 * math.pi)
    # degetul
    if f < F.GO or f >= 474:
        a = 1.0 if f < F.GO else (f - 473) / 7; mana(im, 0.0, faza if f < F.GO else (f - N) * 3.2, dy=-4 * puls, alfa=a, text=AICI[lang])
    elif f < 330: e = f - F.GO; mana(im, 1.0, 0, dy=zguduit()[f] - 26 * math.exp(-e / 2.2) * math.cos(e * 1.1))
    elif f < F.SUS: mana(im, 0.0, faza, dy=-10 * abs(math.sin((f - 330) / 12 * math.pi)), text=(RIDICA[lang],)); sageti(im, f, min(1, (f - 329) / 4))
    elif f < F.SUS + 9: u = (f - F.SUS + 1) / 9; mana(im, 0.0, faza, dx=260 * u ** 1.6, dy=-420 * u ** 1.4, alfa=1 - u ** 2, text=(RIDICA[lang],), pe=1 - min(1, 2 * u))
    # sus: ce ai de făcut, apoi ceasul și culorile
    if f < F.GO - 4 or f >= 474:
        a = 1.0 if f < F.GO - 9 else ((F.GO - 4 - f) / 5 if f < F.GO else (f - 473) / 7); z = B.eticheta(SCRIS[lang], SCRIS[lang][1], ROSU)
        if a < 1: z = z.copy(); z.putalpha(z.split()[3].point(lambda v: int(v * a)))
        im.alpha_composite(z, (0, 214))
    for i, f0 in enumerate((24, 36, 48)):
        if f0 <= f < f0 + 12: K.draw(im, str(3 - i), [ROSU], 540, 655, 235, (f - f0 + 1) / FPS, (f0 + 12 - f) / FPS)
    if F.GO <= f < F.GATA + 4:
        t = f - F.GO; k = K.spring((t + 1) / FPS) * (1 + .14 * math.exp(-(t % 24) / 3.0)) * min(1.0, (F.GATA + 4 - f) / 4); sec = max(0, 10 - t // 24)
        if k > .05: ceas(im, 1 - t / (F.GATA - F.GO), str(sec), k=k)
    for t, a, b in CUVINTE[lang]:
        if a <= f + 1 < b: K.draw(im, t, K.RAIN if t[-1] == "!" else [CUL[t]], 632, 356, min(205, int(1000 / len(t))), (f - a + 2) / FPS, (b - f - 1) / FPS)
    if F.GATA + 3 <= f < 329: K.draw(im, BRAVO[lang], K.RAIN, 540, 372, 215, (f - F.GATA - 2) / FPS, (329 - f) / FPS)
    return im


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / "muzica.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / "muzica.wav", o / f"mix_{lg}.wav"), tr))
