"""„Zidul cu forme 2” (blender/zid2.py), doar în engleză: vocea, muzica, sunetele. Spectacol de seară, în ritm de swing, la 120 de bătăi pe
minut: contrabas care se plimbă, pocnit din degete, vibrafon; când trece prin zid, orchestra dă două lovituri scurte. Neonul bâzâie încet
când trece pe lângă noi. La zidul fără gaură muzica se oprește: se aude doar „buf!” și cum cad bucățelele de burete.
Locul pentru „toc, toc, toc” (kids_ceas.py, pus la postare) rămâne liber cât așteaptă răspunsul copilului.

  python -m studio.kids_film_make DIR_FILM - OUT en zid2
  python -m studio.kids_film_zid2 DIR en   (doar sunetul, pentru ascultat)"""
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
from .kids_film_oite import puf
from .kids_film_stranut import limita
from .kids_film_zid import rulaj
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import zid2 as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "zidul-cu-forme-2", ("forme2", "forme")
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = {k: f for k, _, f in F.SAY}
MIC = {k for k, c, _ in F.SAY if c == "m"}  # replicile celui mic

# ---------------------------------------------------------------- muzica
BA, VB, BR, MT, CL, PZ, SX, TM, GL, HP, TB, ST = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12
PROG = {BA: 32, VB: 11, BR: 61, MT: 59, CL: 71, PZ: 45, SX: 44, TM: 47, GL: 9, HP: 46, TB: 57, ST: 48}
TREPTE = (0, 2, 5)  # fiecare zid trecut urcă tonul
POCNET = (12, 36, 48, 120)  # degetele: pe bătăile slabe, dar nu cât bate ceasul


def music(path: Path):
    """Pozițiile sunt în cadre (12 = o bătaie); jumătatea de bătaie e la 8 din 12: swing."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))

    def acord(f, q, v, d, up=0):
        for x in q: add(f, BR, x, v, d, up)
        add(f, TB, n(q[0]) - 12, v - 6, d, up); add(f, ST, q[-1], v - 34, d + .2, up)
    # cele trei treceri: basul se plimbă, vibrafonul întreabă, orchestra răspunde
    for i, (t, up) in enumerate(zip(F.TREC, TREPTE)):
        a = 0 if i == 0 else t - 60; mers = ("A2", "C3") if i == 0 else ("A2", "C3", "D3", "E3")
        for j, x in enumerate(mers): f = a + 12 * j; add(f, BA, x, 104, .85, up); add(f + 8, BA, n(x) + (12 if j % 2 else 0), 60, .2, up); drum(f, 51, 58 + 5 * j); drum(f + 8, 51, 38); drum(f, 44 if j % 2 else 36, 52)
        for f, x, v in ((0, "E5", 78), (8, "G5", 66), (12, "A5", 82), (20, "G5", 60)) if i == 0 else ((0, "E5", 76), (8, "G5", 64), (12, "A5", 80), (20, "C6", 70), (24, "A5", 66), (32, "G5", 54), (36, "A5", 70), (44, "B5", 74)): add(a + f, VB, x, v, .55, up); add(a + f, PZ, n(x) - 12, v - 26, .15, up)
        if i:  # cât așteaptă răspunsul: viorile urcă încet, ceasul bate singur
            for x, y in (("E4", "G4"), ("F4", "A4"), ("G4", "B4")): j = ("E4", "F4", "G4").index(x); [add(a + 12 + 12 * j, SX, q, 30 + 6 * j, .98, up) for q in (x, y)]
        # „pop!” și saltul
        p = t - 12; add(p, BA, "G2", 108, .4, up); add(p + 8, BA, "B2", 88, .3, up); drum(p, 36, 84)
        for j, x in enumerate(("G4", "A4", "C5", "D5", "E5", "G5", "A5", "C6")): add(p + .8 * j, HP, x, 56 + 4 * j, .35, up)
        for j in range(7): drum(p + 5 + j, 38, 16 + 9 * j, .08)
        # trece: „ta, ta-DAA!”
        drum(t, 36, 114); drum(t, 49, 80 + 8 * i, 1.4); add(t, TM, "C3", 98, .6, up); add(t, BA, "C2", 114, .5, up); acord(t, ("E4", "G4", "A4", "C5"), 86 + 2 * i, .32, up)
        acord(t + 8, ("D4", "F4", "A4", "B4"), 70 + 2 * i, .16, up); drum(t + 8, 38, 74); acord(t + 12, ("E4", "G4", "A4", "C5"), 92 + 2 * i, .42, up); drum(t + 12, 36, 96); drum(t + 12, 57, 66, 1.0); add(t + 12, BA, "C2", 106, .5, up)
        for f, x, v in ((13, "G5", 74), (20, "A5", 70), (24, "C6", 88)) if i < 2 else (): add(t + f, MT, x, v, .22, up); add(t + f, GL, x, v - 14, .4, up)
    # al patrulea zid: niciun desen; basul coboară pe vârfuri, viorile tremură
    for f, x in ((190, "D3"), (194, "C#3"), (198, "C3"), (202, "B2")): add(f, BA, x, 108, .3); add(f, PZ, n(x) + 12, 92, .15)
    for x in ("A3", "C4", "D#4", "F#4"): add(196, SX, x, 68, 2.5)
    add(204, TM, "A2", 62, 1.4)
    # panica: câte o formă pe bătaie, tot mai sus
    for j, (nume, p) in enumerate(F.SPAIMA):
        x = n("A2") + 2 * j; add(p, BA, x, 108, .3); add(p + 8, BA, x + 1, 80, .2); [add(p, PZ, x + q, 88, .15) for q in (12, 19, 24)]; add(p, VB, x + 36, 84, .2); add(p + 1.3, VB, x + 39, 74, .2); drum(p, 36, 88); drum(p, 37, 88)
        for q, v in ((4, 26), (8, 40)): drum(p + q, 38, v + 10 * j, .1)
        for q in (24, 27, 30): add(p, SX, x + q, 54 + 10 * j, .98)
    # strânge din ochi: ropotul tobei, apoi tăcere bruscă
    for j in range(20): drum(264 + .5 * j, 38, 24 + 4.4 * j, .06)
    for x in ("D#4", "F#4", "A4", "C5"): add(264, SX, x, 92, .80)
    add(264, TM, "D3", 84, .8)
    drum(F.SPART, 36, 126); drum(F.SPART, 41, 112, .5); add(F.SPART, TM, "C2", 120, .7); [add(F.SPART, TB, x, 98, .14) for x in ("C2", "F#2", "C3")]
    # cel mic vine; se aprinde conturul; „Ce formă e asta?”
    for f, x in ((284, "C4"), (292, "E4"), (299, "G4")): add(f, PZ, x, 92, .15); add(f, CL, n(x) + 12, 64, .14)
    for j, x in enumerate(("C6", "E6", "G6")): add(F.APRINS + 1.0 * j, GL, x, 74, .3)
    # se uită la contur și se recunoaște: tema, încet, apoi tot mai sigur pe ea
    for f, x, v in ((312, "A2", 72), (324, "A2", 100), (336, "C3", 108)): add(f, BA, x, v, .85); drum(f, 51, v - 34); drum(f + 8, 51, v - 50)
    for f, x, v in ((320, "G5", 84), (324, "A5", 90), (332, "C6", 80), (336, "A5", 92), (340, "B5", 98)): add(f, VB, x, v, .5); add(f, PZ, n(x) - 12, v - 18, .15)
    for j, q in enumerate((("E4", "G4"), ("F4", "A4"), ("G4", "B4", "D5"))): [add(312 + 12 * j, SX, x, 30 + 21 * j, .98) for x in q]  # ca la celelalte întrebări, dar tot mai tare
    for j, x in enumerate(("G4", "A4", "C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6")): add(342 + .6 * j, HP, x, 60 + 4 * j, .35)
    for j in range(6): drum(342 + j, 38, 20 + 11 * j, .08)
    # „E Blup!”: toată orchestra
    t = F.INTRA; drum(t, 36, 116); drum(t, 49, 58, .5); add(t, TM, "C3", 100, .3); add(t, BA, "C2", 116, .4); acord(t, ("G4", "C5", "E5", "G5"), 98, .22)  # o singură lovitură scurtă, apoi loc pentru „Blup!”
    acord(t + 12, ("G4", "C5", "E5", "G5"), 104, .5); drum(t + 12, 36, 104); drum(t + 12, 57, 88, 1.2); drum(t + 12, 49, 70, 1.2); add(t + 12, BA, "C2", 110, .5)
    for f, x, v in ((14, "G5", 78), (20, "A5", 74), (24, "C6", 92)): add(t + f, MT, x, v, .22); add(t + f, GL, x, v - 14, .4)
    for f, x, v in ((372, "G2", 104), (380, "G#2", 84)): add(f, BA, x, v, .4)  # urcă înapoi în „la”: începutul
    drum(372, 51, 56); drum(380, 51, 40)
    render(E, path, PROG, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- sunetele
def degete(seed=1) -> np.ndarray:
    """Pocnet din degete: două clicuri foarte apropiate și puțină cameră."""
    r = np.random.default_rng(seed); m = int(.16 * S.SR); t = np.arange(m) / S.SR; z = R.trece_banda(r.standard_normal(m), 1500, 5200); z /= np.abs(z).max(); x = z * np.exp(-t / .006); k = int(.011 * S.SR); x[k:] += .8 * z[:-k] * np.exp(-t[:-k] / .012); c = R.trece_banda(r.standard_normal(m), 700, 4000)
    x += .35 * np.sin(2 * np.pi * 1750 * t) * np.exp(-t / .010) + .12 * c / np.abs(c).max() * np.exp(-t / .05); return x / np.abs(x).max()


def neon(dur: float, f0=110.0, seed=1) -> np.ndarray:
    """Tubul de neon: un bâzâit moale, cu armonici, care pâlpâie abia simțit."""
    t = np.arange(int(dur * S.SR)) / S.SR; x = sum(np.sin(2 * np.pi * f0 * k * t + k * k * .7) / k ** .8 for k in range(2, 22)); x = R.trece_banda(x, 260, 3000); x /= np.abs(x).max(); return x * (.82 + .12 * np.sin(2 * np.pi * 7.3 * t) + .06 * np.sin(2 * np.pi * 19 * t + seed)) * np.minimum(1, t / .015) * np.minimum(1, (t[-1] - t) / .02)


def neon_trece(i: int, f0: int, f1: int, hz: float) -> np.ndarray:
    """Bâzâitul zidului cu neon, tot mai aproape, până trece pe lângă cameră (camera e la vreo șapte pași în fața lui Blup)."""
    x = neon((f1 - f0) / FPS, hz, i); q = np.arange(f0, f1 + 1); d = np.array([abs(y + 3.0) if (y := F.zid_y(i, f)) is not None else 30.0 for f in q]); return x * np.interp(np.arange(len(x)) / S.SR * FPS + f0, q, 1 / (1 + (d / 3.2) ** 2))


def burete(seed=3) -> np.ndarray:
    """Zidul de burete care se rupe dintr-odată: lovitură joasă și foșnet gros de spumă; nimic care să sune a explozie."""
    r = np.random.default_rng(seed); m = int(.70 * S.SR); t = np.arange(m) / S.SR; z = r.standard_normal(m); a, b = R.trece_banda(z, 80, 650), R.trece_banda(z, 650, 3000); x = a / np.abs(a).max() * np.exp(-t / .12) + .42 * b / np.abs(b).max() * np.exp(-t / .055)
    for _ in range(24): k = int(r.uniform(.02, .42) * S.SR); q = C.fosnet(.10, int(r.integers(999)), 500, 3600, 80); e = min(len(q), m - k); x[k:k + e] += .22 * r.uniform(.3, 1) * q[:e] / (np.abs(q).max() + 1e-9) * np.exp(-k / S.SR / .25)
    return x / np.abs(x).max()


def bucurie(hihi: np.ndarray, seed: int, dur=.9) -> np.ndarray:
    """Publicul de jeleu: chicoteli pe mai multe voci și lăbuțe care bat din palme, departe, în stânga și în dreapta."""
    r = np.random.default_rng(seed); m = int((dur + .9) * S.SR); o = np.zeros((m, 2))
    for j in range(5): x = glas(hihi, r.uniform(1.05, 1.62), r.uniform(.95, 1.2)); k = int(r.uniform(0, .28) * S.SR); p = .15 + .70 * (j % 2) + r.uniform(-.1, .1); e = min(len(x), m - k); o[k:k + e] += .34 * x[:e, None] * np.array([1 - p, p]) * 2
    for j in range(46): k = int((r.uniform(0, 1) ** .8) * dur * S.SR); z = R.trece_banda(r.standard_normal(1600), 700 * r.uniform(.8, 1.3), 2600); z = z / np.abs(z).max() * np.exp(-np.arange(1600) / S.SR / .009); p = r.choice([.12, .88]) + r.uniform(-.1, .1); o[k:k + 1600] += .20 * r.uniform(.4, 1) * z[:, None] * np.array([1 - p, p]) * 2 * (1 - .55 * k / (dur * S.SR))
    return o


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(max(0, frame) / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = hihi / np.abs(hihi).max(); st, r = .34, np.random.default_rng(12)  # unde stă cel mic
    x = R.citeste(mu); act = np.convolve(np.abs(x).max(1), np.ones(4410) / 4410, "same") > .02; put(Mz, x * 10 ** (-18.0 / 20) / (np.sqrt((x[act] ** 2).mean()) + 1e-9), 0)
    for j, f in enumerate(POCNET): put(X, degete(j + 1), f, .15, .40 + .2 * (j % 2))
    # zidurile: vin pe role, bâzâie, trec
    for i, (a, b) in enumerate(((0, 51), (36, 123), (108, 195), (184, 274))): put(X, rulaj(i, a, b, i + 1, F.zid_y), a, .56)
    put(X, rulaj(3, 362, 380, 9, F.zid_y), 362, .44); put(X, S.swish(.62, 160, 1900, 61), 371, .40); put(X, S.swish(.30, 90, 700, 62), 376, .32); put(X, rulaj(0, 320, 384, 5, F.zid_y), 320, .30)
    for i, (a, b) in enumerate(((0, 50), (60, 122), (132, 194))): put(X, neon_trece(i, a, b, 98.0 * 2 ** (TREPTE[i] / 12)), a, .115)
    for f in (45, 117, 192): put(X, S.thump(.16), f, .15); put(X, C.clic(), f + 1, .05)  # zidul următor s-a ridicat din podea, departe
    for i, t in enumerate(F.TREC):
        up = 2 ** (TREPTE[i] / 12); put(X, S.swish(.20, 500, 2400, 7 + i), t - 21, .09)
        put(X, fx["pop"], t - 12, .56); put(X, poc(300 * up, .12, i), t - 12, .40); put(X, C.scartiit(300 * up, 620 * up, .16, i), t - 11, .13); put(X, S.boing(190 * up, .26, 1.1), t - 9, .16)
        put(X, S.swish(.62, 180, 2100, 11 + i), t - 1, .50); put(X, S.swish(.34, 90, 700, 21 + i), t + 6, .58); put(X, S.thump(.4), t + 9, .50); put(X, S.boing(150, .28, .9), t + 9.5, .12); put(X, S.thump(.22), t + 18, .24)
        put(X, B.clinchet(1318.5 * up, .5), t + 5, .17, (.36, .5, .64)[i]); put(X, neon(.16, 220 * up, i), t + 5, .06); put(X, fx["sparkle"], t + 6, .15); put(X, bucurie(hihi, 20 + i), t + 8, .15)
    # al patrulea zid: panica, câte o formă pe bătaie
    put(X, S.whistle(980, 420, .34, 6, 1.0), 194, .075)
    for j, (_, p) in enumerate(F.SPAIMA): u = 2 ** (2 * j / 12); put(X, fx["pop"], p - .5, .46, (.44, .56, .5)[j]); put(X, poc(330 * u, .10, 30 + j), p - .5, .34); put(X, S.boing(230 * u, .20, 1.2), p + 1, .13); put(X, C.scartiit(420 * u, 260 * u, .12, 40 + j), p + 7, .09); put(X, S.thump(.2), p + 4, .20)
    put(X, C.scartiit(360, 1020, .40, 8), 263.5, .15); put(X, S.swish(.46, 160, 1500, 45), 264, .30)
    # „buf!”, apoi cad bucățelele
    put(X, S.thump(.8), F.SPART + .4, 1.0); put(X, burete(), F.SPART + .4, .62); put(X, puf(3), F.SPART + .6, .34); put(X, S.boing(92, .46, 1.1), F.SPART + 2, .20); put(X, C.scartiit(240, 160, .34, 9), 283, .10); put(X, C.scartiit(200, 260, .26, 10), 290, .06)
    for j in range(46): f = 280.5 + 17 * r.uniform(0, 1) ** 1.3; put(X, poc(r.uniform(170, 460), r.uniform(.04, .07), 60 + j), f, .10 * r.uniform(.3, 1.0), r.uniform(.12, .88))
    for f in (F.BUF + 12.4, F.BUF + 18.4): put(X, S.bloop(640, 980, .05), f, .10, .46)  # deschide ochii, pe rând
    # cel mic vine; se aprinde conturul; saltul în gaură
    for i, (a, b, _) in enumerate(F.HOPM[:2]): put(X, S.boing(340 + 40 * i, .18, 1.2), a, .10, .14 + .1 * i); put(X, S.thump(.18), b, .17, .20 + .1 * i)
    a = neon(.30, 116.5, 4); k = np.repeat((.55, .9, .5, .85, 1, 1, 1, .8), len(a) // 8 + 1)[:len(a)]; put(X, a * np.convolve(k, np.ones(300) / 300, "same") * np.linspace(1, .2, len(a)), F.APRINS, .20); put(X, B.clinchet(1568, .35), F.APRINS, .10); put(X, neon((342 - 316) / FPS, 116.5, 5), 316, .045)
    put(X, S.bloop(600, 720, .06), 317, .09)  # se uită la cel mic; mai devreme ar cădea peste „is this?”
    put(X, S.bloop(420, 980, .12), 331, .16); put(X, S.boing(170, .26, 1.4), 341.5, .18); put(X, S.swish(.28, 400, 3000, 46), 342, .22); put(X, fx["pop"], F.INTRA, .60); put(X, poc(260, .14, 71), F.INTRA, .46); put(X, S.thump(.35), F.INTRA, .52); put(X, fx["sparkle"], F.INTRA + 12, .20); put(X, bucurie(hihi, 31, 1.1), F.INTRA + 11, .17)
    put(X, glas(hihi, 1.24, 1.10), F.INTRA + 13, .46, st)
    for i, (a, b, _) in enumerate(F.HOPM[2:]): put(X, S.boing(350 + 25 * i, .15, 1.1), a, .07, .36 - .12 * i)
    put(X, S.boing(180, .24, 1.1), F.IESE, .14); put(X, S.thump(.35), F.IESE + 8, .40); put(X, S.boing(150, .24, .9), F.IESE + 8.5, .10)
    # la început: e pe loc, privește peste umăr, se întoarce spre noi
    put(X, C.scartiit(520, 700, .18, 2), 5, .12)

    # vocile
    G = dict(faraforma=1.05, eblup=1.08, ceforma=1.12)
    for k, f in SAY.items():
        x = tunde(glas(S.load(P / tracks[k]["audio"]), 1.0, 1.06 if k == "eblup" else 1.0), .02) if k not in MIC else tunde(glas(S.load(P / tracks[k]["audio"]), 1.26, 1.0), .02)
        if k == "ceforma": x = x * np.interp(np.arange(len(x)) / S.SR, (.46, .55, .72, .85), (1, 1.45, 2.0, 2.3))  # „is this?” ieșea cu 10 dB sub „What”: se auzea „is best”
        x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f + .4, G.get(k, 1.0), st + .06 if k in MIC else .5)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .78
    A = np.interp(np.arange(L) / S.SR * FPS, (174, 178, 196, 202, 354, 360, 377, 384), (1, .72, .72, 1, 1, .76, .76, 1))[:, None]  # aici nu vorbește nimeni, deci nimic nu scade singur: a treia trecere și plecarea zidului ar fi mai tari decât „buf!”
    Mz *= (1 - e) * A; X *= (1 - 1.02 * e) * A; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, SAY)


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "en"; tr = {k: v for s in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{s}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"), tr))
