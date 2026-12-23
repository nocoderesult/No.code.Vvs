"""„Nu clipi!” (blender/clipit.py): vocile, muzica și sunetele. La 120 de bătăi pe minut: ropot de tobă cât se privesc, apoi un ceas
care ticăie, iar la fiecare număr muzica mai urcă o treaptă și mai primește un instrument. La „zece” e o notă ținută și cauciucul
care scârțâie; „poc!”, liniște, greieri și… un sforăit. Pleoapele se ridică cu câte un „poc”, iar cel mic cade pe un fluierat.
Sforăitul se aude și de la început, abia perceptibil, sub ceas: cine revede filmul îl descoperă.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en clipit
  python -m studio.kids_film_clipit DIR ro   (doar sunetul, pentru ascultat)"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_film_brad as B
from . import kids_film_cadou as C
from . import kids_film_make as K
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_film_ascuns import poc
from .kids_film_contrarii import glas, tunde
from .kids_film_pat import greieri
from .kids_film_stranut import limita
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import clipit as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "nu-clipi", ("clipit", "numere")
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = {k: f for k, _, f in F.SAY}
BLUP = {"castigat"}  # vorbește Blup; restul le spune cel mic
CLIPIRI = tuple(SAY[str(i)] + 1 for i in range(1, 11))  # cifra apare mare și se strânge într-un cadru, pe bătaie: voit
PANA = {"10": F.POC - 1}  # „Zece!” se termină înainte de „poc” (docs/GRESELI.md, 4.19)

# ---------------------------------------------------------------- muzica
PZ, FG, CL, XY, GL, TU, BR, TM, SX, ST, MR, TB, WH = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13
PROG = {PZ: 45, FG: 70, CL: 71, XY: 13, GL: 9, TU: 58, BR: 61, TM: 47, SX: 44, ST: 48, MR: 12, TB: 57, WH: 59}
BAS = ("A2", "A2", "C3", "C3", "D3", "D3", "E3", "F3", "F#3", "G#3")  # câte o treaptă mai sus la fiecare două numere, apoi la fiecare
NOTE = ("C5", "D5", "E5", "F5", "G5", "A5", "B5", "C6", "D6", "E6")  # numerele urcă pe gamă


def music(path: Path):
    """120 BPM; pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))

    def ropot(a, b, v0, v1, pas=1.5):  # ropotul tobei mici: crește
        q = np.arange(a, b, pas)
        for j, f in enumerate(q): drum(f, 38, v0 + (v1 - v0) * j / max(1, len(q) - 1) + (6 if j % 2 == 0 else 0), .08)
    # se privesc: ropotul care a început la sfârșitul filmului
    ropot(0, F.ATINGE - .5, 34, 74); add(0, SX, "A4", 46, 1.1); add(0, SX, "E5", 42, 1.1); add(0, PZ, "A2", 84, .3); add(6, PZ, "E3", 70, .2)
    drum(F.ATINGE, 36, 104); drum(F.ATINGE, 49, 56, .6); add(F.ATINGE, TM, "A2", 98, .5); [add(F.ATINGE, BR, x, 78, .14) for x in ("A3", "C4", "E4")]
    # „Nu clipi!”: degetul face „nu-nu” pe clopoței
    for f, x in ((19, "E5"), (23.5, "D#5"), (28, "E5"), (32.5, "D#5"), (37, "E5")): add(f, XY, x, 62, .10); add(f, CL, x, 46, .10, -12); drum(f, 76, 40)
    for f, x in ((24, "A2"), (30, "E3"), (36, "A2"), (42, "E3")): add(f, PZ, x, 66, .2); add(f, FG, x, 40, .14)
    for j, x in enumerate(("E4", "A4", "C5", "E5")): add(43 + 1.25 * j, XY, x, 58 + 5 * j, .1)
    # numără: ceasul, basul care urcă, clopotul fiecărui număr; la fiecare două numere intră încă un instrument
    for i, a in enumerate(F.NUM):
        fin = i == 9; b0 = BAS[i]; v = 60 + 4 * i
        add(a, GL, NOTE[i], 78, .9); add(a, GL, NOTE[i], 50, .9, 12); drum(a, 36, 72 + 4 * i); add(a, TU if i > 5 else FG, b0, v + 8, .24, -12 if i > 5 else 0)
        for j in range(4 if not fin else 1): q = a + 6 * j; drum(q, 76 if j % 2 == 0 else 77, 58 + 4 * i); add(q, PZ, b0, v - 8 * (j % 2), .2, 0 if j % 2 == 0 else 7)
        if i >= 4 and not fin:
            for j in range(4): add(a + 6 * j + 3, PZ, b0, v - 22, .1, 12); drum(a + 6 * j + 3, 42, 26 + 3 * i, .08)
        if i >= 6 and not fin: [add(a + 12 + 6 * j, BR, x, 44 + 5 * i, .12, (0, 1, 2)[i - 6]) for j in range(2) for x in ("E4", "G#4", "B4")]; ropot(a + 12, a + 24, 16 + 6 * (i - 6), 34 + 10 * (i - 6), 3)
        if i >= 1: add(a, SX, ("A5", "C6", "D6", "E6", "F6")[min(4, i // 2)], 26 + 3 * i, 1.9 if not fin else .7)
    # 1: se apropie de fața lui; 2: se apleacă spre noi; 3: îi flutură mâna prin fața ochilor
    for f, x in ((57, "C5"), (60, "B4"), (66, "C5")): add(f, CL, x, 56, .12)
    for j, x in enumerate(("A4", "A#4", "B4", "C5", "C#5", "D5")): add(80 + 1.6 * j, CL, x, 48 + 4 * j, .13); add(80 + 1.6 * j, FG, x, 40 + 3 * j, .13, -12)
    for j in range(12): add(101 + 1.5 * j, XY, ("E5", "G5", "B5", "G5")[j % 4], 62 - j, .08); add(101 + 1.5 * j, MR, ("E5", "G5", "B5", "G5")[j % 4], 54, .08, -12)
    # 4: se strâmbă
    for j, x in enumerate(("D4", "C#4", "D4", "C#4", "D4", "C#4", "D4")): add(125 + 2.35 * j, WH, x, 70 - 2 * j, .17); add(125 + 2.35 * j, TB, x, 44, .15, -12)
    # 5: pana îl gâdilă
    for j in range(16): add(149 + 1.15 * j, GL, ("B5", "C6")[j % 2], 40 + (j % 4) * 5, .08); add(149 + 1.15 * j, XY, ("G5", "A5")[j % 2], 38, .08)
    # 6: trage aer în piept, suflă
    for j, x in enumerate(("D4", "E4", "F4", "G4", "A4", "B4", "C5")): add(171 + 1.5 * j, CL, x, 44 + 5 * j, .13); add(171 + 1.5 * j, PZ, x, 42 + 4 * j, .1)
    drum(F.SUFLA, 49, 60, .5); [add(F.SUFLA + .5 * j, GL, x, 62, .3) for j, x in enumerate(("D6", "F6", "A6", "D7"))]
    # 7, 8, 9: sare pe pompă
    for i, (a, b, _) in enumerate(F.SARI[:3]): [add(a + j * (b - a) / 5, XY, x, 66 + 4 * i, .08, i) for j, x in enumerate(("E4", "G4", "B4", "E5", "G5"))]; add(b, TM, ("E2", "F2", "F#2")[i], 92 + 5 * i, .5); drum(b, 36, 100)
    # 10: săritura cea mare, apoi totul stă în loc pe o singură coardă
    a, b, _ = F.SARI[3]; ropot(a - 1, b, 40, 96); [add(a + j * (b - a) / 8, XY, x, 72 + 3 * j, .08) for j, x in enumerate(("E4", "G#4", "B4", "D5", "E5", "G#5", "B5", "D6"))]; [add(a + 1, ST, x, 66, 1.0) for x in ("G#4", "B4", "D5", "F5")]
    drum(b, 36, 116); add(b, TM, "E2", 112, .6); add(b, TU, "E2", 100, .22); [add(b + 1, SX, x, 58, .72) for x in ("E6", "F6")]; [drum(b + 2.5 * j, 76 if j % 2 == 0 else 77, 60 + 6 * j) for j in range(1, 4)]
    drum(F.POC, 49, 96, 1.2); drum(F.POC, 36, 118); add(F.POC, TM, "A1", 112, .7, 12)
    # „Am clipit!”: fagotul coboară, trist
    for f, x, v, d in ((292, "E4", 74, .34), (297, "D#4", 70, .34), (302, "D4", 66, .40)): add(f, WH, x, v, d); add(f, FG, x, v - 12, d, -12)  # se termină înainte de „t”-ul din „clipit”
    add(316, PZ, "A2", 62, .3)  # apoi liniște: se aud greierii și sforăitul
    add(F.BOLD, PZ, "C5", 62, .1)
    # se ridică pleoapele
    for i, f in enumerate(F.OCHI): [add(f + .8 * j, XY, x, 74, .09, 3 * i) for j, x in enumerate(("C5", "E5", "G5"))]; add(f, TM, ("C3", "D#3")[i], 84, .4); [add(f + 1, SX, x, 40, .75 if i == 0 else .25, 3 * i) for x in ("C6", "F#6")]
    # „Am câștigat?”: fanfara câștigătorului
    f = F.INTREB
    for d, a, v in ((0, ("C4", "E4", "G4"), 62), (4, ("C4", "E4", "G4"), 66), (8, ("C4", "E4", "G4"), 70), (12, ("F4", "A4", "C5"), 82)): [add(f + d, BR, x, v, .16 if d < 12 else .26) for x in a]; drum(f + d, 38, 44 + 2 * d)
    for d, x in ((0, "C2"), (6, "G2"), (12, "F2")): add(f + d, TU, x, 84, .22); drum(f + d, 36, 80)
    # cel mic cade: gamă în jos, bufnitură
    for j, x in enumerate(("B4", "A#4", "A4", "G#4", "G4", "F#4", "F4", "E4")): add(F.CADE + 3 + 1.2 * j, CL, x, 66 - 2 * j, .1); add(F.CADE + 3 + 1.2 * j, FG, x, 50, .1, -12)
    drum(F.JOS, 36, 118); add(F.JOS, TM, "A2", 112, .5); add(F.JOS, TU, "A2", 96, .2, -12); drum(F.JOS, 49, 52, .4)
    # pleoapele cad la loc și ropotul o ia de la capăt
    drum(F.INCHIDE, 76, 92); drum(F.INCHIDE + 1, 77, 80); add(F.INCHIDE, XY, "A4", 74, .1); add(F.INCHIDE + 1, XY, "E4", 70, .1)
    ropot(F.INCHIDE + 3, N - .2, 12, 34); add(392, SX, "A4", 40, 1.3); add(396, SX, "E5", 36, 1.0)
    for f, x in ((390, "A2"), (396, "A2"), (402, "E3")): add(f, PZ, x, 70, .2); add(f, FG, x, 42, .14)
    render(E, path, PROG, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- sunetele
def _zgomot(m: int, seed: int, lo: float, hi: float) -> np.ndarray: x = R.trece_banda(np.random.default_rng(seed).standard_normal(m), lo, hi); return x / np.abs(x).max()


def pfff(dur=.34, tare=1.0, seed=1) -> np.ndarray:
    """Pompa strivită: aerul iese cu putere pe furtun, cu un oftat de burduf."""
    m = int(dur * S.SR); t = np.arange(m) / S.SR; u = t / dur; a, b = _zgomot(m, seed, 900, 3400), _zgomot(m, seed + 9, 3400, 8200); e = np.minimum(1, t / .012) * (1 - u) ** 1.5; o = np.sin(2 * np.pi * np.cumsum(190 + 260 * tare * u) / S.SR) * np.minimum(1, t / .02) * (1 - u) ** 2; return (a + .55 * b * (1 - .5 * u) + .55 * o) * e


def cauciuc(dur: float, f0: float, f1: float, seed=1) -> np.ndarray:
    """Balonul care se întinde: cauciuc frecat, din ce în ce mai subțire."""
    m = int(dur * S.SR); t = np.arange(m) / S.SR; u = t / dur; r = np.random.default_rng(seed); f = f0 * (f1 / f0) ** u * (1 + .05 * np.interp(u, np.linspace(0, 1, 14), r.uniform(-1, 1, 14))); ph = 2 * np.pi * np.cumsum(f) / S.SR; x = np.sin(ph) + .5 * np.sin(2 * ph + 1) + .3 * np.sin(3 * ph); g = np.interp(u, np.linspace(0, 1, 18), r.uniform(.25, 1, 18)); return (x / 1.8 * g + .22 * _zgomot(m, seed + 3, 600, 3800)) * np.sin(np.pi * np.clip(u, 0, 1)) ** .5


def poc_mare(seed=1) -> np.ndarray:
    """Balonul s-a spart: pocnet scurt, gros, cu ecoul sălii. Fără vârf ascuțit: se ascultă și cu căști."""
    m = int(.8 * S.SR); t = np.arange(m) / S.SR; x = _zgomot(m, seed, 180, 6500) * np.exp(-t / .016) * 1.15 + np.sin(2 * np.pi * np.cumsum(70 + 210 * np.exp(-t / .02)) / S.SR) * np.exp(-t / .06) * .9 + _zgomot(m, seed + 1, 250, 2600) * np.exp(-t / .13) * .16; return np.tanh(1.5 * x) * np.minimum(1, t / .0012)


def fuu(dur=.40, seed=2) -> np.ndarray:
    """Suflă: aer printre buze."""
    m = int(dur * S.SR); t = np.arange(m) / S.SR; u = t / dur; return (_zgomot(m, seed, 700, 2600) + .4 * _zgomot(m, seed + 5, 2600, 7000)) * np.minimum(1, t / .025) * (1 - u) ** .8


def trage(dur=.36, seed=3) -> np.ndarray:
    """Trage aer în piept."""
    m = int(dur * S.SR); t = np.arange(m) / S.SR; u = t / dur; return (_zgomot(m, seed, 1100, 4200) * .8 + .3 * _zgomot(m, seed + 5, 4200, 8800)) * u ** 1.6 * np.clip((dur - t) / .02, 0, 1)


def vavava(dur=.75, f0=330.0, bataie=5.16, seed=1) -> np.ndarray:
    """Se strâmbă cu gura mare: „va-va-va”, pe bătaia capului."""
    m = int(dur * S.SR); t = np.arange(m) / S.SR; k = .5 - .5 * np.cos(2 * np.pi * bataie * t); f = f0 * (1 + .10 * k + .012 * np.sin(2 * np.pi * 27 * t)); ph = 2 * np.pi * np.cumsum(f) / S.SR; o = np.zeros(m)
    for j in range(1, 16): h = j * f; F1, F2 = 420 + 520 * k, 950 + 620 * k; o += np.sin(ph * j) / j ** .55 * (np.exp(-((h - F1) / 190) ** 2) + .55 * np.exp(-((h - F2) / 260) ** 2) + .10 * np.exp(-((h - 3000) / 600) ** 2))
    return o / np.abs(o).max() * (.35 + .65 * k) * np.minimum(1, t / .02) * np.clip((dur - t) / .06, 0, 1)


def cu_final(x: np.ndarray, ton: float) -> np.ndarray:
    """Glasul urcat, dar cu ultima consoană neatinsă: subțiat odată cu vocea, „t”-ul din „clipit” se pierde și rămâne „clipi”."""
    k = int(.01 * S.SR); e = 20 * np.log10(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-7); e -= e.max(); on = np.flatnonzero(e > -48); j = np.flatnonzero(np.diff(on) >= 4)
    if not len(j): return glas(x, ton, 1.0)
    a, b = int(on[j[-1]] + 1) * k, int(on[j[-1] + 1]) * k; return np.r_[glas(x[:a], ton, 1.0), np.zeros(b - a), x[b - int(.004 * S.SR):]]


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB; t = np.arange(L) / S.SR * FPS

    def put(dst, x, frame, g=1.0, pan=.5):
        """Ce trece de sfârșit se aude la început: filmul se reia."""
        k = int(round((frame % N) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = hihi / np.abs(hihi).max()
    x = R.citeste(mu)[:L]; act = np.convolve(np.abs(x).max(1), np.ones(4410) / 4410, "same") > .02; put(Mz, x * 10 ** (-18.6 / 20) / (np.sqrt((x[act] ** 2).mean()) + 1e-9), 0)
    # sforăitul de sub ceas: Blup doarme de la primul cadru
    for i, f in enumerate((-14, 36, 84, 132, 178, 226)): put(X, R.sforait(.80, 5 + i), f, .085, .44)
    # cel mic sare pe pompă; tabla coboară
    put(X, S.whistle(520, 1150, .28, 6, .9), F.INTRA, .10, .72); put(X, pfff(.26, .5, 3), F.ATINGE, .40, .66); put(X, S.boing(300, .26, 1.0), F.ATINGE + .3, .22, .64)
    for i in range(5): put(X, S.swish(.11, 900, 3600, 5 + i), 18 + 4.5 * i, .09, .42)
    put(X, S.swish(.24, 260, 2200, 8), 42.5, .24); put(X, S.clack(np.random.default_rng(3), .8), 47.5, .34); put(X, B.clinchet(1568, .4), 48, .10)
    for i, f in enumerate(F.NUM):  # beculețele tablei se aprind din nou
        if i: put(X, S.clack(np.random.default_rng(20 + i), .35), f - .4, .14)
    put(X, S.boing(240, .20, 1.0), 57, .14, .56); put(X, C.scartiit(520, 760, .16, 4), 59, .07, .60)
    put(X, S.whistle(420, 900, .34, 5, .8), 80, .07, .58); put(X, S.bloop(260, 640, .14), 84, .18, .56)
    for i in range(5): put(X, S.swish(.13, 700, 3200, 15 + i), 101 + 3.6 * i, .20, .40 + .08 * (i % 2))
    put(X, S.bloop(240, 520, .12), 124, .20, .58); put(X, vavava(.50, 330, 1.35 * FPS / (2 * np.pi)), 128.5, .30, .58)
    # pana: foșnet mic, iar Blup râde în somn
    put(X, S.swish(.18, 900, 3000, 25), 145, .12, .60)
    for i in range(9): put(X, C.fosnet(.10, 30 + i, 2400, 8200, 70), 149 + 2.1 * i, .10, .46 + .04 * (i % 2))
    y = R.trece_banda(glas(hihi, .84, 1.0), 120, 1500); put(X, y / np.abs(y).max(), 151, .34, .42)
    # confetti
    put(X, trage(.42), 171.5, .20, .58); put(X, fuu(.42), F.SUFLA, .42, .54)
    for i in range(16): put(X, C.fosnet(.06, 50 + i, 2600, 9000, 60), F.SUFLA + 1 + .95 * i, .13 * (1 - i / 24), .5 + .22 * np.sin(i * 2.4))
    # pompa: sare, strivește, balonul crește
    for i, (a, b, _) in enumerate(F.SARI):
        put(X, S.boing(210 + 40 * i, .26, 1.1), a, .24, .64); put(X, S.whistle(600 + 90 * i, 1250 + 160 * i, (b - a) / FPS * .92, 5, .8), a + .3, .08 + .015 * i, .62)
        put(X, pfff(.34 + .04 * i, .7 + .12 * i, 11 + i), b, .54 + .05 * i, .60); put(X, S.thump(.24), b, .26 + .05 * i, .62); put(X, S.bloop(180, 420 + 60 * i, .20), b + 1.5, .18, .48)
        put(X, cauciuc(.30 + .03 * i, 330 + 90 * i, 620 + 170 * i, 7 + i), b + 3.5, .15 + .03 * i, .30)
    put(X, cauciuc(.30, 700, 1500, 21), 275, .22, .28); put(X, cauciuc(.16, 1100, 1900, 23), 279, .18, .28)
    put(X, poc_mare(4), F.POC, .92, .40); put(X, S.swish(.5, 500, 5200, 33), F.POC + .5, .20, .5); put(X, S.boing(150, .4, 1.2), F.POC + 1, .22, .46)
    for i in range(13): put(X, C.fosnet(.06, 80 + i, 2600, 9200, 60), F.POC + 5 + 1.7 * i, .11 * (1 - i / 14), .5 + .36 * np.sin(i * 1.9))
    # „Am clipit!”; apoi doar greierii și sforăitul
    e = np.clip((t - 316) / 3, 0, 1) * np.clip((F.OCHI[0] - t) / 1.5, 0, 1); put(X, greieri(L) * e, 0, .045)
    put(X, R.sforait(.62, 9), F.SFOR, .72, .44); put(X, S.whistle(780, 430, .42, 9, 1.2) * np.linspace(1, .3, int(S.SR * .42)), F.SFOR + 9, .10, .44)
    put(X, S.bloop(420, 880, .10), F.SFOR + 4, .14, .62)  # „ce se aude?”
    put(X, S.boing(420, .16, 1.2), F.BOLD, .26, .48); put(X, S.bloop(520, 300, .10), F.BOLD, .26, .48)
    for i, f in enumerate(F.OCHI): put(X, poc(480 + 150 * i, .13, i), f, .70, .56 - .14 * i); put(X, S.bloop(240, 1150, .13), f, .36, .56 - .14 * i); put(X, C.scartiit(420, 760, .16, 5 + i), f + 1, .08, .5)
    put(X, S.boing(340, .18, 1.2), F.OCHI[0] + .5, .16, .66)
    # cel mic cade
    put(X, S.whistle(1250, 330, (F.JOS - F.CADE - 3) / FPS, 6, 1.0), F.CADE + 3, .15, .72); put(X, S.thump(.45), F.JOS, .72, .80); put(X, pfff(.22, .3, 31), F.JOS - 6, .16, .66); put(X, S.boing(130, .32, 1.0), F.JOS + 1, .20, .80)
    put(X, poc(300, .12, 7), F.INCHIDE, .46, .44); put(X, poc(260, .12, 8), F.INCHIDE + .9, .46, .56); put(X, fx["pop"], F.INCHIDE, .14)

    # vocile
    G = dict(castigat=.96)
    for k, f in SAY.items():
        x = tunde(S.load(P / tracks[k]["audio"]), .02); x = tunde(glas(x, .97, 1.04) if k in BLUP else cu_final(x, 1.26) if (lang, k) == ("ro", "amclipit") else glas(x, 1.26, 1.0), .02)
        x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f + .4, G.get(k, 1.0), .48 if k in BLUP else .54)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .010).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .78
    Mz *= 1 - e; X *= 1 - 1.02 * e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, SAY)


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # cifra e pe tablă, în 3D; titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"), tr))
