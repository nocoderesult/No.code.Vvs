"""„Câți sunt în pat?” (blender/pat.py): muzica, sunetele și ce e scris pe ecran. Fiecare număr e o treaptă mai sus în gamă și
mai aduce un instrument, ca și cum s-ar umple patul. Când se deschide ușa, muzica se taie: rămân ceasul și greierii. Cât se
prefac că dorm, cutia muzicală cântă leagănul lui Brahms.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en pat"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_film_brad as B
from . import kids_film_cadou as C
from . import kids_film_make as K
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_film_ascuns import eticheta, poc
from .kids_film_contrarii import glas, tunde
from .kids_film_stranut import haa, limita
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import pat as F  # noqa: E402  (momentele și locurile: aceleași ca în imagine)

NUME, SETURI = "cati-sunt-in-pat", ("numere",)
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = {k: f for k, f in F.SAY}
SCRIS = {"ro": ("Câți sunt în pat?",), "en": ("How many in bed?",)}
MAI = {"ro": ("Mai e unul. Îl vezi?",), "en": ("Can you spot one more?",)}
# cifra are culoarea celui care tocmai a apărut; zece e al tuturor
CUL = ((233, 48, 118), (222, 22, 30), (240, 104, 0), (236, 164, 0), (86, 172, 20), (0, 150, 112), (16, 150, 226), (18, 74, 214), (132, 48, 214), None)
ZECE = [(233, 48, 118), (16, 150, 226)]
ROZ = (233, 48, 118)
TITLU, INTREB = F.CONT, (F.TRAGE[1] + 11, N - 11)  # titlul stă și cât sunt prinși în aer: e cadrul de copertă
FG, PZ, MR, GT, TU, GL, ST, BR, CL, CE, HP, TI, SP, MB = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14
PROG = {FG: 70, PZ: 45, MR: 12, GT: 24, TU: 58, GL: 9, ST: 48, BR: 61, CL: 71, CE: 8, HP: 46, TI: 47, SP: 114, MB: 10}
GAMA = ("C5", "D5", "E5", "F5", "G5", "A5", "B5", "C6", "D6", "E6")
BAS = ("C2", "G1", "C2", "F2", "E2", "F2", "G2", "A2", "G2", "C2")
AC = (("C4", "E4", "G4"), ("B3", "D4", "G4"), ("C4", "E4", "G4"), ("C4", "F4", "A4"), ("C4", "E4", "G4"), ("C4", "F4", "A4"), ("B3", "D4", "G4"), ("C4", "E4", "A4"), ("B3", "D4", "F4"), ("C4", "E4", "G4"))
RASP = (("E5", "G5", "C6"), ("D5", "G5", "B5"), ("G5", "E5", "C6"), ("A5", "F5", "C6"), ("G5", "C6", "E6"), ("A5", "C6", "F6"), ("B5", "G5", "D6"), ("C6", "A5", "E6"), ("D6", "F6", "G6"), ("E6", "G6", "C7"))


# ---------------------------------------------------------------- muzica
def music(path: Path):
    """120 BPM, pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))
    # avântul: primul salt
    for i, x in enumerate(("G4", "A4", "B4", "C5", "D5", "E5")): add(2 * i, HP, x, 52 + 6 * i, .3)
    for i in range(6): drum(6 + i, 38, 22 + 9 * i, .08)
    for i, f in enumerate(F.LA):
        a, b, c = RASP[i]
        # jos: tuba, tobă, numărul pe treapta lui; sus: acordul și răspunsul
        add(f, TU, BAS[i], 104, .42); drum(f, 36, 116); add(f, PZ, BAS[i], 80, .3, 12); add(f, SP, GAMA[i], 96, .4); add(f, GL, GAMA[i], 70, .5); add(f, MR, GAMA[i], 92, .3)
        add(f + 12, TU, AC[i][2], 74, .28, -12); [add(f + 12 + .3 * j, GT, x, 66, .3, 12) for j, x in enumerate(AC[i])]; drum(f + 12, 39 if i > 1 else 37, 62 + 2 * i)
        if i < 9:
            for d, x, v in ((9, a, 60), (12, b, 74), (15, a, 60), (18, c, 84)): add(f + d, CL if i % 2 else MR, x, v, .24)
        if i >= 2: [drum(f + d, 70, 34 + 16 * (d % 12 == 0) + 2 * i) for d in range(0, 24, 3)]
        if i >= 4: [add(f + d, FG, x, 62, .2, -12) for d, x in ((6, AC[i][0]), (18, AC[i][1]))]; drum(f + 6, 42, 46); drum(f + 18, 42, 50)
        if i >= 5: [add(f, ST, x, 38 + 5 * (i - 5), 1.9) for x in AC[i]]
        if i >= 7: [add(f + d, BR, x, 58 + 7 * (i - 7), .22) for d in (0, 12) for x in AC[i]]; drum(f, 49 if i == 9 else 57, 60 + 14 * (i - 7), 1.0)
        if i == 8: [drum(f + 12 + j, 38, 20 + 6 * j, .08) for j in range(12)]; [add(f + 12 + 1.5 * j, TI, "G2", 40 + 7 * j, .12) for j in range(8)]
    # saltul cel mare: totul urcă… și se taie când se aprinde lumina
    for i, x in enumerate(("C5", "E5", "G5", "C6", "D6", "E6", "G6", "A6", "C7", "D7", "E7")): add(F.SUS + 1.05 * i, HP, x, 66 + 5 * i, .4); add(F.SUS + 1.05 * i, GL, x, 44 + 4 * i, .3)
    for i in range(12): drum(F.SUS + i, 38, 40 + 6 * i, .08); add(F.SUS + i, TI, "G2", 50 + 6 * i, .1)
    for x in ("G3", "B3", "D4", "F4", "G4"): add(F.SUS, ST, x, 88, 1.0); add(F.SUS + 4, BR, x, 84, .66)
    # intră umbra: doi pași de fagot, pe vârfuri
    for f, x, v in ((254, "C2", 88), (260, "C#2", 94)): add(f, FG, x, v, .4); add(f, PZ, x, v, .3, 12); add(f, TU, x, v - 16, .35)
    # „dorm”: leagănul lui Brahms la cutia muzicală
    for f, x, d in ((288, "E5", .5), (294, "E5", .5), (300, "G5", 1.5), (318, "E5", .5), (324, "E5", .5), (330, "G5", 1.0)): add(f, MB, x, 78, d); add(f, CE, x, 40, d, 12)
    for f, x in ((300, "C4"), (306, "E4"), (312, "G4"), (330, "C4"), (336, "E4")): add(f, MB, x, 48, .6)
    # un ochi, celălalt; chicotit; se strânge și iar
    for f, x, v in ((F.OCHI, "C6", 100), (F.OCHI + 7, "E6", 100)): add(f, PZ, x, v, .2); add(f, GL, x, v - 30, .3)
    for i, x in enumerate(("G4", "C5", "E5", "G5", "E5", "C5", "G4", "B4")): add(F.CHIC + 1.5 * i, MR, x, 62 + 2 * i, .16); add(F.CHIC + 1.5 * i, PZ, x, 56, .16)
    for i in range(12): drum(366 + i, 38, 14 + 7 * i, .08); add(366 + i, TI, "G2", 30 + 7 * i, .1)
    drum(F.SAR, 49, 84, 1.0); drum(F.SAR, 36, 112); add(F.SAR, TU, "G1", 104, .4)
    for x in ("G4", "B4", "D5", "F5"): add(F.SAR, BR, x, 82, .3); add(F.SAR, SP, x, 70, .3, 12)
    render(E, path, PROG, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- sunetele
def greieri(L: int) -> np.ndarray:
    """Greierii de afară: trei ciripituri scurte, la fiecare jumătate de secundă."""
    t = np.arange(L) / S.SR; o = np.zeros(L)
    for f0, faza, g in ((4300, 0.0, 1.0), (4720, .23, .6)): u = (t + faza) % .5; p = sum(np.exp(-((u - .05 - .034 * k) / .0085) ** 2) for k in range(3)); o += g * p * np.sin(2 * np.pi * f0 * t)
    return o


def papuc(seed=1) -> np.ndarray:
    """Un pas în papuci: buf moale și un târșâit."""
    a = poc(92, .16, seed); b = C.fosnet(.13, seed, 500, 3000, 60) * .5; m = max(len(a), len(b)); o = np.zeros(m); o[:len(a)] += a; o[:len(b)] += b; return o


def rasuflare(dur=.26, seed=1, ton=1.0) -> np.ndarray: x = haa(dur, .5, 1.5); k = np.arange(0, len(x) - 1, ton); return np.interp(k, np.arange(len(x)), x)


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB; t = np.arange(L) / S.SR * FPS

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(max(0, frame) / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}
    put(Mz, R.citeste(mu), 0); viu = t < F.LUM; Mz *= 10 ** (-18.5 / 20) / (np.sqrt((Mz[viu] ** 2).mean()) + 1e-9); g = np.interp(t, (F.LUM - .2, F.LUM + .8, F.LUM + 6, F.LUM + 7), (1, 0, 0, 1.0)); Mz *= g[:, None]  # se taie scurt, ca oprită din mână
    pan = lambda x: float(np.clip(.5 + x / 6.5, .18, .82))  # noqa: E731
    for i, f in enumerate(F.LA):
        # Blup pe pernă: buf, arc de saltea, din ce în ce mai sus
        put(X, S.thump(.5), f, .74); put(X, S.boing(104 + 7 * i, .42, 1.0), f + 1, .26); put(X, C.scartiit(300, 520, .10, i), f + 1.5, .05); put(X, C.scartiit(560, 330, .12, i + 20), f + 6, .045); put(X, S.swish(.4, 300, 2600, 70 + i), f + 6, .10)
        if i == 0: continue
        m = F.MICI[i - 1]; p = pan(m["E"][0])
        for j in range(6): put(X, C.fosnet(.06, 9 * i + j, 1400, 7600, 90), f - 12 + 2 * j, .09 + .012 * j, .5 + (p - .5) * j / 6)  # aleargă pe sub pilotă
        put(X, fx["pop"], f - .4, .60); put(X, S.bloop(300 + 26 * i, 1050 + 90 * i, .13), f - .3, .34, p); put(X, S.swish(.34, 500, 5600, 30 + i), f, .17, p)
        if m["f"]: put(X, S.whistle(620 + 30 * i, 1500 + 40 * i, .34, 9 if m["f"] == "z" else 0, .8), f + 2, .075, p)
        if i < 9: put(X, S.thump(.22), f + 24 + m["d"], .20, pan(m["H"][0]))
    # saltul cel mare, pilota zboară la picioare
    su, lu = F.SUS, F.LUM; put(X, S.boing(92, .7, 1.8), su, .42); put(X, S.whistle(360, 1900, .48, 0, .7), su, .17); put(X, S.swish(.5, 250, 5200, 5), su, .42); put(X, C.fosnet(.55, 7, 700, 6000, 90), su + 1, .30)
    # ușa: scârț, lumină, toți trag aer în piept
    put(X, B.scart(.34, 15, 40, (330, 700, 1250), 2), lu - 2, .34); put(X, S.thump(.6), lu, .30)
    for j, (ton, p) in enumerate(((1.0, .5), (1.45, .25), (1.7, .75), (1.9, .4))): put(X, rasuflare(.24, j, ton), lu + 1.2 + .5 * j, .26 if j == 0 else .15, p)
    gr = np.interp(t, (lu + 2, lu + 5, F.OCHI, F.CHIC + 4), (0, 1, 1, 0)); put(X, greieri(L) * gr, 0, .020)
    for f in range(252, F.OCHI, 12): put(X, R.tic(1.0, f % 24 == 0), f, .15 if f < F.CADE else .09)
    for j, f in enumerate((lu + 5, lu + 11)): put(X, papuc(j), f, .42)
    # cad, trag pilota, sforăie
    put(X, S.whistle(1750, 240, .37, 0, 1.2), F.CONT, .20); ca = F.CADE; put(X, S.thump(.55), ca, .95); put(X, S.boing(96, .5, 1.4), ca + 1, .20)
    for i, m in enumerate(F.MICI): put(X, poc(170 + 12 * i, .12, i), ca + m["d"], .24, pan(m["S"][0]))
    put(X, C.fosnet(.46, 11, 700, 6500, 90), F.TRAGE[0], .46); put(X, S.swish(.45, 260, 3600, 9), F.TRAGE[0], .30)
    a = F.TRAGE[1]
    for j, f in enumerate((a + 1, a + 31)): put(X, S.whistle(1250, 820, .46, 4, .9), f, .055)
    for j, f in enumerate((a + 15, a + 45)): put(X, R.sforait(.56, 3 + j), f, .30)
    # pleacă, închide ușa
    for j, f in enumerate((F.PLEACA - 2, F.PLEACA + 4)): put(X, papuc(5 + j), f, .30 - .08 * j)
    put(X, B.scart(.40, 34, 13, (300, 640, 1150), 5), F.INCHIS - 11, .20); put(X, C.clic(), F.INCHIS, .55); put(X, S.thump(.2), F.INCHIS, .22)
    # un ochi, celălalt, chicotit sub pilotă, avânt
    for f, h in ((F.OCHI, 900), (F.OCHI + 7, 1150)): put(X, S.bloop(h * .5, h * 1.3, .09), f, .42)
    for j in range(6): put(X, C.fosnet(.08, 60 + j, 1500, 7500, 90), F.CHIC + 2.6 * j, .12, .3 + .08 * j)
    put(X, C.scartiit(260, 420, .16, 8), F.SAR - 6, .07); put(X, S.boing(108, .5, 1.6), F.SAR, .32); put(X, S.whistle(420, 1500, .30, 0, .8), F.SAR, .12); put(X, S.swish(.4, 300, 4600, 44), F.SAR, .24)

    # vocea
    def clip(k): f = P / "kids" / "v" / (lang if k != "hihi" else "ro") / f"{'f' if k == 'hihi' else 'n'}_{k}.mp3"; return tunde(S.load(f), .02)

    def zi(x, f, g=1.0, pan=.5):
        x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.02 * S.SR); x = x.copy(); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f, g, pan)
    for k, f in SAY.items(): zi(clip(k), f, {"10": 1.10, "8": 1.35}.get(k, 1.0))
    h = clip("hihi"); zi(h[:int(.80 * S.SR)], F.CHIC, .60)
    for j, (ton, p) in enumerate(((1.32, .28), (1.5, .72), (1.42, .5))): x = glas(h, ton)[:int(.6 * S.SR)]; x = R.trece_banda(x, 300, 2600); zi(x, F.CHIC + 3 + 2.5 * j, .20, p)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .68
    Mz *= 1 - e; X *= 1 - e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, SAY)


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    im = im.convert("RGBA")
    # titlul: de la primul cadru până cad înapoi în pat (coperta e cadrul în care sunt prinși); revine pentru reluare
    a = float(np.clip((TITLU + 1 - f) / 4, 0, 1)) if f < N - 9 else float(np.clip((f - N + 10) / 5, 0, 1))
    eticheta(im, SCRIS[lang], 262, a, SCRIS[lang][0].split()[0] if lang == "ro" else "How many")
    x, y = INTREB
    if x <= f < y: e = K.spring((f - x + 1) / FPS); eticheta(im, MAI[lang], 262, float(np.clip((y - f) / 4, 0, 1)), "unul" if lang == "ro" else "one more", k=max(.05, e) * (1 + .025 * math.sin(f / 12 * 2 * math.pi)))
    for i, q in enumerate(F.LA):
        b = F.LA[i + 1] if i < 9 else F.LUM
        if q <= f < b: K.draw(im, str(i + 1), ZECE if i == 9 else [CUL[i]], 540, 472, 232, (f - q + .6) / FPS, (b - f) / FPS)
    return im


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / "muzica.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / "muzica.wav", o / f"mix_{lg}.wav"), tr))
