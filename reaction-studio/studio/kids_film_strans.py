"""„Nu-i lăsa să se îmbrățișeze!” (blender/strans.py): vocile, muzica și sunetele. Îmbrățișarea e un acordeon care se strânge: când doi
prieteni se ating, notele lor se fac un acord, iar harpa curge odată cu noua culoare. Înainte de numele culorii muzica se oprește, ca să
spună copilul. După norul colorat, culorile sunt încurcate, dar instrumentele nu: cel mic are tot flautul, iar Blup tot tuba.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en strans
  python -m studio.kids_film_strans DIR ro   (doar sunetul, pentru ascultat)"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_film_brad as B
from . import kids_film_make as K
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_film_ascuns import pasare, poc
from .kids_film_brad import clinchet
from .kids_film_cine import atac
from .kids_film_contrarii import alt_glas, glas, tunde, zapada
from .kids_film_oite import puf
from .kids_film_stranut import limita
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import strans as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "nu-i-lasa-sa-se-imbratiseze", F.VOCI
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = tuple((k, f) for k, _, f in F.SAY)
CLIPIRI = (F.SCH1, F.SCH2)  # sub nor se schimbă culorile dintr-un cadru în altul

# ---------------------------------------------------------------- muzica
PZ, UK, MR, XY, GL, FL, AC, TR, BS, TS, HP, ST, TU, CL = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14
PROG = {PZ: 45, UK: 24, MR: 12, XY: 13, GL: 9, FL: 73, AC: 21, TR: 56, BS: 32, TS: 44, HP: 46, ST: 48, TU: 58, CL: 71}
AC_ = {"C": ("C4", "E4", "G4"), "F": ("C4", "F4", "A4"), "G": ("B3", "D4", "G4"), "Am": ("C4", "E4", "A4"), "D": ("D4", "F#4", "A4"), "Bb": ("D4", "F4", "A#4"), "Dm": ("D4", "F4", "A4")}
BAS = {"C": "C3", "F": "F2", "G": "G2", "Am": "A2", "D": "D3", "Bb": "A#2", "Dm": "D3"}


def music(path: Path):
    """Pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, (f % N) / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, (f % N) / 12), 9, k, int(min(127, max(1, v))), d))

    def pas(f, ac, v=1.0, doba=True):
        """O bătaie: basul jos, acordul pe contratimp."""
        add(f, BS, BAS[ac], 96 * v, .42); add(f, TU, BAS[ac], 70 * v, .25)
        for m, x in enumerate(AC_[ac]): add(f + 6 + .35 * m, UK, x, 84 * v, .28)
        if doba: drum(f, 36, 88 * v); drum(f + 6, 39 if v > .9 else 70, 58 * v); drum(f + 3, 42, 34 * v); drum(f + 9, 42, 40 * v)

    def strangere(f, ac, dur, note, v=1.0):
        """Acordeonul se strânge: două note se fac un acord; harpa curge cât se întinde culoarea."""
        for x in AC_[ac]: add(f, AC, x, 88 * v, dur); add(f, ST, x, 58 * v, dur)
        add(f, BS, BAS[ac], 104 * v, .6); add(f, TU, BAS[ac], 92 * v, .4); drum(f, 36, 104 * v); drum(f, 49, 58 * v, 1.0)
        for j, x in enumerate(note): add(f + 5 + 2.1 * j, HP, x, 66 + 2.0 * j, .5)
    gama = lambda a, k, sc=(0, 2, 4, 7, 9): [n(a) + 12 * (j // len(sc)) + sc[j % len(sc)] for j in range(k)]  # noqa: E731
    # roșu și galben: vin din aer, se strâng, culoarea curge
    for j in range(7): add(F.SCH2 + 5 + 3.4 * j, XY, n("G4") + (0, 2, 4, 5, 7, 9, 11)[j], 60 + 6 * j, .2); add(F.SCH2 + 5 + 3.4 * j, PZ, n("G3") + (0, 2, 4, 5, 7, 9, 11)[j], 70 + 5 * j, .2)
    strangere(F.ATINS1, "C", 2.6, gama("C4", 15))
    for f, x in ((12, "G4"), (18, "E4"), (24, "G4"), (30, "C5"), (36, "E5")): add(f, PZ, x, 84, .3); add(f, MR, x, 70, .25)
    for f in (24, 36): add(f, BS, "C3", 80, .4); drum(f + 6, 70, 46, .1)
    # liniște: copilul spune culoarea; numai un ceas de lemn
    for f in (48, 54): drum(f, 76 if f == 48 else 77, 62, .1)
    # „Portocaliu!”
    for j, x in enumerate(("F5", "A5", "C6")): add(60 + 1.3 * j, GL, x, 92, .9); add(60 + 1.3 * j, XY, x, 88, .4)
    pas(60, "F"); pas(72, "F")
    for f, x in ((63, "C5"), (66, "D5"), (69, "F5"), (72, "A5"), (75, "F5"), (78, "G5")): add(f + 3, CL, x, 72, .22); add(f + 3, MR, x, 86, .2, 0)
    # își dau drumul; galbenul zboară pe capul lui Blup
    drum(F.LASA1, 37, 90); add(F.LASA1, PZ, "C5", 100, .15); add(F.LASA1 + 1, PZ, "G5", 100, .15)
    for j in range(8): add(F.LASA1 + 2 + 1.4 * j, FL, n("C6") + (0, 2, 4, 5, 7, 5, 4, 2)[j], 74, .14)
    add(F.LASA1 + 15, TU, "C2", 112, .5); add(F.LASA1 + 15, BS, "C3", 104, .5); add(F.LASA1 + 15, FL, "C6", 88, .5); drum(F.LASA1 + 15, 36, 104); drum(F.LASA1 + 15, 70, 70)
    # roșu și albastru
    for j in range(5): add(F.ATINS2 - 7 + 1.5 * j, PZ, n("D4") + (0, 2, 3, 5, 7)[j], 74 + 5 * j, .2)
    strangere(F.ATINS2, "Am", 2.7, gama("A3", 15, (0, 3, 5, 7, 10)))
    for f, x in ((114, "E4"), (120, "C5"), (126, "B4"), (132, "A4"), (138, "E5")): add(f, PZ, x, 84, .3); add(f, MR, x, 70, .25)
    for f in (120, 132): add(f, BS, "A2", 80, .4); drum(f + 6, 70, 46, .1)
    for f in (144, 150): drum(f, 76 if f == 144 else 77, 62, .1)
    for j, x in enumerate(("D6", "F#6", "A6")): add(156 + 1.3 * j, GL, x, 88, .9); add(156 + 1.3 * j, XY, x, 86, .4, -12)
    pas(156, "D"); pas(168, "G")
    for f, x in ((159, "A5"), (162, "F#5"), (165, "D5"), (168, "G5"), (171, "B5"), (174, "D6")): add(f + 3, CL, x, 70, .22, -12); add(f + 3, MR, x, 84, .2)
    drum(F.LASA2, 37, 90); add(F.LASA2, PZ, "D5", 100, .15); add(F.LASA2 + 1, PZ, "A5", 100, .15)
    # „Toți odată!”: fiecare aterizare urcă încă o treaptă, apoi acordeonul uriaș
    for q, f in enumerate((192, 195, 198, 201, 204)): add(f, BS, n("G2") + q, 84 + 5 * q, .2); add(f, PZ, n("G3") + 2 * q, 84 + 5 * q, .2)
    for f, x in ((206, "G4"), (209, "B4"), (212, "D5"), (215, "F5")): add(f, TR, x, 84, .2); add(f, XY, x, 96, .2); drum(f, 36, 88)
    for j in range(12): drum(204 + j, 38, 30 + 5 * j, .1)
    a = F.STRANS
    for x in ("C3", "G3", "C4", "E4", "G4", "C5"): add(a, AC, x, 100, 1.75); add(a, ST, x, 74, 1.75)
    for x in ("C4", "E4", "G4"): add(a, TR, x, 84, .5)
    add(a, TU, "C2", 118, .7); drum(a, 36, 118); drum(a, 49, 84, 1.4)
    for j in range(20): add(a + 1 + .95 * j, HP, n("C4") + (0, 2, 4, 5, 7, 9, 11)[j % 7] + 12 * (j // 7), 70 + 2 * j, .5)  # curcubeul curge de la unul la altul
    for x in ("G4", "B4", "D5", "F5"): add(a + 9, TS, x, 82, .95)
    for j in range(10): drum(a + 10 + j, 38, 24 + 8 * j, .1)
    # puf! Apoi liniște (o pasăre): știe numai copilul. Se trezesc pe rând: câte un sunet mic, fiecare tot cu instrumentul lui
    for j, i in enumerate(sorted(range(7), key=lambda i: F.TREZ[i])):
        f = F.TREZ[i]; x = ("C5", "D5", "E5", "F5", "F#5", "G5", "C3")[j]; add(f, (PZ, XY, MR, PZ, XY, FL, TU)[j], x, 86 if j < 6 else 112, .18)
    for x in ("C4", "D#4", "F#4", "A4"): add(F.HOPA, TR, x, 74, .9); add(F.HOPA, PZ, x, 100, .2)
    add(F.HOPA, TU, "F#2", 108, .9); drum(F.HOPA, 49, 60, .8); drum(F.HOPA, 36, 100)
    # „Care e Blup?”: ceasul, basul pe vârfuri; cel mic face cu mâna: flautul lui
    for j, f in enumerate(range(312, 361, 6)): drum(f, 76 if j % 2 == 0 else 77, 40 + 3 * j, .1)
    for f, x in ((312, "C3"), (324, "D#3"), (336, "F3"), (348, "F#3")): add(f, PZ, x, 78, .3); add(f + 6, PZ, x, 58, .2, 12)
    for f, x in ((337, "G5"), (340, "A5"), (343, "G5"), (346, "A5"), (349, "B5"), (352, "A5"), (355, "B5")): add(f, FL, x, 74, .2)
    # „Eu sunt Blup!”: tuba, apoi toată formația râde
    add(F.EU - 2, TU, "G2", 104, .16); add(F.EU, TU, "C2", 122, .8); drum(F.EU, 36, 112); drum(F.EU, 49, 74, 1.2)
    for x in AC_["C"]: add(F.EU, TR, x, 86, .5); add(F.EU, AC, x, 74, .8)
    pas(372, "C"); pas(384, "G")
    for f, x in ((372, "E5"), (375, "G5"), (378, "C6"), (381, "G5"), (384, "D5"), (387, "G5"), (390, "B5"), (393, "D6")): add(f, XY, x, 88, .2); add(f, MR, x, 84, .2, -12); add(f, FL, x, 58, .2, 12)
    # încă o strângere: puf, și de la capăt
    for x in ("C3", "G3", "C4", "E4", "G4"): add(F.STRANS2, AC, x, 100, .8); add(F.STRANS2, ST, x, 70, .8)
    add(F.STRANS2, TU, "C2", 116, .5); drum(F.STRANS2, 36, 112); drum(F.PUF2, 49, 70, 1.0)
    for j in range(8): add(F.STRANS2 + 1 + .8 * j, HP, n("G4") + (0, 2, 4, 5, 7, 9, 11, 12)[j], 78 + 3 * j, .4)
    render(E, path, PROG, bpm=120, gain=.62, tail=1.0)


# ---------------------------------------------------------------- sunetele
def scartait(k: float, seed: int) -> np.ndarray:
    """Jeleu strâns de jeleu: un scârțâit moale de cauciuc care urcă și coboară."""
    t = np.arange(int(S.SR * .42)) / S.SR; u = t / t[-1]; f = (330 + 260 * np.sin(np.pi * u) ** 1.3) * k * (1 + .05 * np.sin(2 * np.pi * 23 * t + seed)); ph = 2 * np.pi * np.cumsum(f) / S.SR
    x = np.sin(ph) + .45 * np.sin(2 * ph + .4) + .22 * np.sin(3 * ph); return x * np.sin(np.pi * np.minimum(1, u * 1.02)) ** 1.1 * (.75 + .25 * np.sin(2 * np.pi * 31 * t)) * .5


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        """Ce trece de sfârșit se aude la început: filmul se reia."""
        k = int(round((frame % N) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = R.trece_banda(hihi, 160, 7000); hihi = hihi / np.abs(hihi).max(); whee, wow = (tunde(S.load(P / tracks[k]["audio"]), .03) for k in ("whee", "wow")); whee, wow = whee / np.abs(whee).max(), wow / np.abs(wow).max()
    m = R.citeste(mu); act = np.convolve(np.abs(m).max(1), np.ones(4410) / 4410, "same") > .02; Mz = np.zeros((L, 2)); put(Mz, m, 0, 10 ** (-19.0 / 20) / (np.sqrt((m[act] ** 2).mean()) + 1e-9))

    def strange(f, p=.5, g=1.0):
        put(X, S.thump(.26), f, .55 * g, p); put(X, S.boing(150, .46, .9), f, .32 * g, p); put(X, scartait(.92, 1), f + 1, .20 * g, p - .10); put(X, scartait(1.18, 2), f + 3, .16 * g, p + .10); put(X, puf(int(f) % 7 + 1), f, .30 * g, p)

    def nor(f, g=1.0):
        put(X, S.swish(.55, 240, 2600, 5), f - 1, .42 * g); put(X, S.swish(.9, 500, 5200, 6), f + 5, .24 * g)
        for j in range(5): put(X, puf(40 + j), f + 1.3 * j, .42 * g, .2 + .15 * j)
        for j in range(7): put(X, clinchet(2300 + 330 * ((j * 3) % 7), .5), f + 6 + 1.6 * j, .05 * g, .12 + .12 * j)
    # vin din aer, chicotind; se strâng, își dau drumul
    for i, (k, p) in enumerate(((1.12, .24), (1.32, .76))): put(X, glas(whee, k, 1.35), F.SCH2 + 14 + 2 * i, .15, p)
    put(X, S.whistle(1500, 620, .55, 6, 1.2), F.ATINS1 - 10, .10, .3); put(X, S.whistle(1750, 700, .55, 6, 1.2), F.ATINS1 - 9, .08, .7); put(X, zapada(.4, 3), F.ATINS1, .40)
    strange(F.ATINS1); put(X, fx["sparkle"], 34, .16); [put(X, clinchet(1900 + 260 * j, .30), 33 + 2.2 * j, .045, .25 + .08 * j) for j in range(6)]
    for i, (f, k, p) in enumerate(((15, 1.40, .62), (19, 1.18, .38))): put(X, glas(hihi, k, 1.15), f, .11, p)
    for j in range(3): put(X, S.boing(240 + 40 * j, .18, .9), 62 + 7 * j, .10, .80)  # portocaliul sare de bucurie
    put(X, fx["pop"], F.LASA1, .42); put(X, S.boing(260, .30, 1.2), F.LASA1 + 1, .24, .62); put(X, S.whistle(520, 1700, .30, 6, .7), F.LASA1 + 2, .12, .68); put(X, S.whistle(1700, 900, .26, 6, 1.0), F.LASA1 + 9, .08, .56); put(X, S.swish(.36, 400, 3600, 21), F.LASA1 + 2, .16, .66); put(X, glas(whee, 1.42, 1.2), F.LASA1 + 3, .11, .66)
    f = F.LASA1 + 15; put(X, S.thump(.22), f, .46); put(X, S.boing(190, .40, .5), f, .30); put(X, poc(420, .08, 2), f, .22)
    # albastrul vine de sub portocaliu, care cade un etaj
    put(X, S.boing(230, .24, 1.1), F.ATINS2 - 14, .20, .78); put(X, S.whistle(500, 1300, .30, 6, .7), F.ATINS2 - 13, .09, .72); put(X, S.whistle(1300, 700, .26, 6, 1.0), F.ATINS2 - 6, .07, .60); put(X, S.thump(.16), F.ATINS2 - 6, .26, .82); put(X, S.boing(300, .2, .5), F.ATINS2 - 6, .14, .82)
    strange(F.ATINS2, .52); put(X, zapada(.34, 9), F.ATINS2, .32, .6); put(X, fx["sparkle"], F.ATINS2 + 28, .15); [put(X, clinchet(1700 + 240 * j, .30), F.ATINS2 + 26 + 2.2 * j, .045, .25 + .08 * j) for j in range(6)]
    for f, k, p in ((ATI := F.ATINS2 + 8, 1.30, .62), (ATI + 4, 1.12, .38)): put(X, glas(hihi, k, 1.15), f, .11, p)
    put(X, fx["pop"], F.LASA2, .40)
    # toți odată
    for i, (f, p) in enumerate(((198, .22), (203, .78), (206, .40), (206, .62), (209, .2))): put(X, S.boing(250 + 36 * i, .20, 1.0), f, .11, p)
    for i, (f, p) in enumerate(((209, .28), (212, .72), (212, .5), (215, .24))): put(X, S.thump(.16), f, .30, p); put(X, zapada(.3, 20 + i), f, .20, p)
    for i, (k, p) in enumerate(((1.10, .3), (1.28, .7), (1.44, .5))): put(X, glas(whee, k, 1.25), 204 + 1.5 * i, .10, p)
    strange(F.STRANS, .5, 1.15); put(X, S.whistle(300, 1500, .8, 10, 1.4), F.STRANS + 1, .10); [put(X, scartait(.8 + .16 * j, 3 + j), F.STRANS + 4 + 3.5 * j, .10, .3 + .1 * j) for j in range(5)]
    nor(F.PUF1)
    # știe numai copilul: o pasăre; apoi ochii se deschid pe rând
    put(X, pasare(5), 252, .07, .85); put(X, pasare(3), 259, .04, .85)
    for i in range(7): put(X, S.bloop(380 + 46 * (6 - i), 760 + 90 * (6 - i), .07), F.TREZ[i], .15, .5)
    put(X, S.boing(150, .5, 1.3), F.HOPA, .16); put(X, glas(wow, 1.34, .80), F.HOPA + 9, .10, .30); put(X, glas(wow, 1.16, .66), F.HOPA + 11, .10, .72)
    # cel mic, roz, face cu mâna; Blup o ridică pe a lui, mare
    for j in range(5): put(X, S.whistle(1500, 2100, .10, 0, 1.0), 337 + 4 * j, .045, .42)
    put(X, S.swish(.24, 300, 2600, 31), F.EU - 2, .22, .6); put(X, S.boing(170, .34, 1.0), F.EU - 1, .22, .55); put(X, fx["sparkle"], F.EU + 1, .10, .6)
    put(X, S.whistle(700, 1700, .24, 5, .7), F.EU + 4, .09, .55); f = F.EU + 15; put(X, S.thump(.18), f, .34); put(X, S.boing(250, .30, .6), f, .22); put(X, poc(470, .07, 4), f, .16)  # cel de pe capul lui sare și aterizează la loc
    put(X, S.boing(185, .26, 1.0), F.EU + 18, .20); put(X, S.thump(.16), F.EU + 27, .28)
    for i, (f, k, g, p) in enumerate(((373, 1.0, .16, .5), (376, 1.30, .13, .30), (378, 1.46, .12, .70), (381, 1.18, .11, .4))): put(X, glas(hihi, k, 1.15), f, g, p)
    strange(F.STRANS2, .5, 1.0); nor(F.PUF2, .9)

    # vocile
    G = dict(orange=1.06, purple=1.15, oops=1.06, eu=1.06)
    for k, cine, f in F.SAY:
        x = S.load(P / tracks[k]["audio"])
        if 1 <= cine <= 6: x = alt_glas(x, tracks[k], lang, 1.12, 1.0, True)
        y = x if not 1 <= cine <= 6 else atac(x, 1.5); y = y / (np.sqrt((y[np.abs(y) > .15 * np.abs(y).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b); put(V, y, f, G.get(k, 1.0))
        if cine == F.TOTI:
            for q, (t, d, p) in enumerate(((1.20, .30, .30), (1.36, .55, .70), (1.12, .85, .5))): z = alt_glas(x, tracks[k], lang, t); z = z / (np.sqrt((z[np.abs(z) > .15 * np.abs(z).max()] ** 2).mean()) + 1e-9); put(V, z, f + d, (.34, .28, .24)[q], p)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .010).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .76
    Mz *= 1 - e; X *= 1 - 1.05 * e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return {f"{k} {f}": B.clear(parts, tracks, {k: f})[k] for k, f in SAY}


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); p = mix(tr, lg, None, o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"); print(lg, clear(p, tr))
