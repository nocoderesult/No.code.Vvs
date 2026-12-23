"""„Cine a mâncat căpșuna?” (blender/cine.py): vocile, muzica și sunetele. Un cântec de picnic la 120 de bătăi pe minut: fiecare fruct
sare cu nota lui, capacul cade cu „clang!”, hoțul merge pe vârfuri (pizzicato la cel mic, tubă la Blup), „cronț, cronț, cronț”, apoi
ceasul bate cât se gândește copilul. După „Nu eu!” e liniște, ca să se audă „HÂC!”; pe burta străvezie, formația cântă „na-na, na-na, na”.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en cine
  python -m studio.kids_film_cine DIR ro   (doar sunetul, pentru ascultat)"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_film_amestec as A
from . import kids_film_brad as B
from . import kids_film_make as K
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_film_ascuns import pasare, poc, portelan
from .kids_film_cadou import scartiit
from .kids_film_contrarii import glas, tunde
from .kids_film_stranut import limita
from .kids_film_trezi import bule
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import cine as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "cine-a-mancat-capsuna", F.VOCI
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = tuple((k, f) for k, _, f in F.SAY)
PANA = {"nueu": F.HAC[2] - 3, "epepenele": F.NUEU[2]}  # „Nu eu!” se termină înainte de „hâc!” (docs/GRESELI.md, 4.19)
FRUCTE = ("ananas", "pepene", "portocala", "capsuna")

# ---------------------------------------------------------------- muzica
UK, MR, XY, GL, PZ, FG, CL, TU, TR, BS, AC, CT, TM = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13
PROG = {UK: 24, MR: 12, XY: 13, GL: 9, PZ: 45, FG: 70, CL: 71, TU: 58, TR: 57, BS: 32, AC: 21, CT: 10, TM: 47}
AC_ = {"C": ("C4", "E4", "G4"), "F": ("A3", "C4", "F4"), "G": ("B3", "D4", "G4"), "Am": ("A3", "C4", "E4")}


def music(path: Path):
    """Pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))

    def picnic(a, acorduri, up=0, t=1.0):
        """Ukulele, bas și perii: picnicul vesel, o bătaie pe acord."""
        for i, c in enumerate(acorduri):
            f = a + 12 * i; w = AC_[c]; add(f, BS, w[0], 100 * t, .42, up - 12); add(f + 6, BS, w[2], 78 * t, .30, up - 24); drum(f, 36, 92 * t); drum(f + 6, 42, 60 * t); drum(f + 9, 42, 38 * t)
            if i % 2: drum(f, 38, 66 * t); drum(f, 39, 58 * t)
            for j, (q, v) in enumerate(((0, 78), (6, 92), (9, 62))):
                for m, x in enumerate(w): add(f + q + .35 * (m if j != 1 else 2 - m), UK, x, v * t, .26, up)
            for x in w: add(f, AC, x, 40 * t, .9, up)

    def nana(a, up=0, tare=1.0):
        """„Na-na, na-na, na”: prins cu fructul în burtă."""
        for q, x, d in ((0, "G4", .24), (3, "G4", .24), (6, "E4", .45), (12, "A4", .24), (15, "G4", .24), (18, "E4", .45)):
            for ch, v, o in ((CL, 100, 12), (MR, 92, 12), (TR, 70, 0)): add(a + q, ch, x, v * tare, d, up + o)
        for q, x in ((0, "C3"), (6, "G2"), (12, "C3"), (18, "G2")): add(a + q, TU, x, 104 * tare, .34, up); drum(a + q, 36, 96 * tare); drum(a + q + 3, 42, 60 * tare)
        for q in (6, 18): drum(a + q, 38, 84 * tare); drum(a + q, 39, 74 * tare); [add(a + q, UK, x, 92 * tare, .2, up) for x in AC_["C"]]
    # începutul: fiecare fruct, nota lui
    picnic(0, ("C", "Am", "F"), 0); drum(0, 49, 70, 1.0); add(0, GL, "C6", 84, .8); add(0, GL, "E6", 70, .8)
    for fr, x in zip(FRUCTE, ("C5", "E5", "G5", "C6")): f = F._SAR[fr]; add(f + 6, XY, x, 108, .3); add(f + 6, GL, x, 92, .5); add(f + 6, MR, x, 96, .3, -12)
    picnic(36, ("G",), 0, .8)
    for i, a in enumerate(F.CADE[:3]):
        up, b, q, r, u, h = (0, 2, 4)[i], F.RIDICA[i], F.INTREB[i], F.RASP[i], F.NUEU[i], F.HAC[i]
        for d, k, v in ((-6, 38, 58), (-4.5, 38, 66), (-3, 45, 78), (-1.5, 43, 90)): drum(a + d, k, v, .1)
        drum(a, 49, 84, 1.2); drum(a, 36, 112); add(a, TM, "C3", 104, .8, up)
        # hoțul, pe vârfuri
        if i < 2:
            for j, x in enumerate(("E3", "F3", "F#3", "G3", "F#3")):
                f = a + 5 + 6 * j if i == 0 else a + 3 + 6 * j
                if f < b - 2: add(f, PZ, x, 96, .22, up); add(f, FG, x, 72, .18, up - 12); drum(f + 3, 76, 48, .1)
        else:
            for j, x in enumerate(("C2", "C#2", "D2", "C#2")):
                f = a + 3 + 6 * j
                if f < b - 2: add(f, TU, x, 112, .30, up); add(f, FG, x, 88, .24, up); drum(f, 36, 70); drum(f + 3, 77, 56, .1)
        for j, x in enumerate(("G4", "C5", "E5", "G5")): add(b - 1 + 1.4 * j, PZ, x, 78 + 6 * j, .15, up); add(b - 1 + 1.4 * j, CT, x, 70 + 6 * j, .4, up)
        # întrebarea: doar basul, încet; apoi ceasul și notele care urcă până la răspuns
        for f, x in ((q + 1, "C3"), (q + 7, "G2"), (q + 13, "C3"), (q + 19, "G2")):
            if f < r - 8: add(f, PZ, x, 58, .25, up)
        for j, x in enumerate(("G4", "A4", "B4", "D5")): f = r - 12 + 3 * j; add(f, CT, x, 58 + 8 * j, .25, up); add(f, PZ, x, 46 + 8 * j, .16, up)
        # răspunsul
        for m, x in enumerate(("C5", "E5", "G5", "C6")): add(r + 4 + .8 * m, GL, x, 82, .8, up); add(r + 4 + .8 * m, MR, x, 74, .3, up)  # abia după primul sunet: „Căpșuna” se auzea „Păpșuna”
        for x in AC_["C"]: add(r + 4, UK, x, 74, .8, up); add(r + 4, AC, x, 40, 1.0, up)
        add(r + 4, BS, "C3", 88, .6, up); drum(r + 6, 39, 62)
        if i < 2: add(u - 11, FG, "D#3", 86, .30, up); add(u - 5, FG, "D3", 88, .34, up); add(u - 11, PZ, "D#3", 84, .25, up); add(u - 5, PZ, "D3", 86, .25, up)
        else: add(u - 5, TU, "D3", 80, .3, up - 5)
        nana(h + 6, up, 1.0 if i < 2 else 1.12)
        for x in ("C5", "E5", "G5"): add(h, GL, x, 74, .6, up)
    # sfârșitul: toată formația, apoi ropotul care aduce începutul
    for m, x in enumerate(("C5", "E5", "G5", "C6")): add(F.HAC[2] + 2 + 1.0 * m, TR, x, 84, .3, 4 - 12); add(F.HAC[2] + 2 + 1.0 * m, GL, x, 80, .5, 4)
    a = F.CADE[3]; drum(a, 49, 92, 1.2); drum(a, 36, 118); add(a, TM, "C3", 108, .6)
    for d, k, v in ((-4.5, 38, 70), (-3, 45, 82), (-1.5, 43, 94), (6, 38, 66), (7.5, 38, 74), (9, 48, 88), (10.5, 45, 98)): drum(a + d, k, v, .1)
    for j, x in enumerate(("G4", "A4", "B4", "D5")): add(a + 6 + 1.5 * j, XY, x, 74 + 5 * j, .1); add(a + 6 + 1.5 * j, MR, x, 74 + 5 * j, .1)
    render(E, path, PROG, bpm=120, gain=.62, tail=1.0)


# ---------------------------------------------------------------- sunetele
def clang(f=430.0, dur=1.1, seed=1) -> np.ndarray:
    """Capacul de tablă care lovește masa: clopot turtit, cu o zdrăngănitură scurtă."""
    t = np.arange(int(S.SR * dur)) / S.SR; x = np.zeros(len(t)); rng = np.random.default_rng(seed)
    for k, a, d in ((1.0, 1.0, .34), (1.52, .8, .28), (2.31, .72, .22), (3.18, .5, .16), (4.27, .42, .12), (5.71, .30, .08), (7.4, .2, .05)): x += a * np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6)) * np.exp(-t / d)
    z = R.trece_banda(rng.standard_normal(len(t)), 900, 7000); x = x / np.abs(x).max() * .75 + z / np.abs(z).max() * np.exp(-t / .018) * .55; return x * np.minimum(1, t / .001)


def cront(seed=1, mare=1.0) -> np.ndarray:
    """„Cronț!”: mușcătura care pocnește de câteva ori, apoi se fărâmă."""
    rng = np.random.default_rng(seed); m = int(S.SR * .26); x = np.zeros(m); p = 0.0
    for i in range(9):
        L = int(S.SR * rng.uniform(.010, .026)); z = R.trece_banda(rng.standard_normal(L + 400), 1100 * mare ** -.4, 6800)[200:200 + L]; k = int(p * S.SR); a = (1.0 if i < 2 else .75) * float(np.exp(-i / 5.0)); L = min(L, m - k)
        if L <= 0: break
        x[k:k + L] += a * z[:L] / (np.abs(z).max() + 1e-9) * np.exp(-np.arange(L) / (S.SR * .007)); p += rng.uniform(.010, .034)
    t = np.arange(int(S.SR * .08)) / S.SR; x[:len(t)] += .55 * np.sin(2 * np.pi * (240 / mare) * t * (1 - 2.2 * t)) * np.exp(-t / .022); return x


def farfurie(f=1500.0) -> np.ndarray:
    """Farfurioara goală care se clatină ca o monedă, tot mai des, până stă."""
    x = np.zeros(int(S.SR * 1.2)); p, d, a = 0.0, .150, 1.0
    while d > .028 and p < .95: y = portelan(f, .20) * a; k = int(p * S.SR); L = min(len(y), len(x) - k); x[k:k + L] += y[:L]; p += d; d *= .84; a *= .87
    return x


def atac(x: np.ndarray, cat=2.0, t=.085) -> np.ndarray:
    """Prima consoană a cuvântului-lecție, ridicată: „c” și „p” sunt mult mai slabe decât vocala de după ele."""
    a = int(np.argmax(np.abs(x) > .02 * np.abs(x).max())); k = np.ones(len(x)); b, c = a + int(t * S.SR * .6), a + int(t * S.SR); k[:b] = cat; k[b:c] = np.linspace(cat, 1, c - b); return x * k


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        """Ce trece de sfârșit se aude la început: filmul se reia."""
        k = int(round((frame % N) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = hihi / np.abs(hihi).max(); hic = A.hic(); LOC = dict(ananas=.28, pepene=.42, portocala=.58, capsuna=.74); C, D, H_ = F.CADE, F.RIDICA, F.HAC
    m = R.citeste(mu); act = np.convolve(np.abs(m).max(1), np.ones(4410) / 4410, "same") > .02; Mz = np.zeros((L, 2)); put(Mz, m, 0, 10 ** (-19.0 / 20) / (np.sqrt((m[act] ** 2).mean()) + 1e-9))
    # fructele sar, fiecare la nota lui
    for i, fr in enumerate(FRUCTE): f = F._SAR[fr]; put(X, S.bloop(300 + 60 * i, 640 + 110 * i, .09), f, .20, LOC[fr]); put(X, S.thump(.14), f + 7, .24, LOC[fr]); put(X, poc(260 + 40 * i, .07, i), f + 7, .22, LOC[fr])
    # capacul: cade, sună, zboară
    for i, a in enumerate(C):
        put(X, S.whistle(1700, 420, .21, 5, 1.2), a - 5, .16); put(X, clang(400 + 30 * i, 1.0, i), a, .50); put(X, S.thump(.30), a, .62); put(X, clang(620 + 30 * i, .35, 9 + i), a + 5, .16); put(X, clang(700, .25, 19 + i), a + 8, .08)
        b = D[i]; put(X, clang(560, .4, 29 + i), b, .12); put(X, S.swish(.34, 420, 5200, 41 + i), b, .30); put(X, S.whistle(520, 1900, .30, 4, .8), b, .10)
        if i < 3: [put(X, S.bloop(280 + 50 * j, 560 + 90 * j, .07), b + 2 + .7 * j, .07, LOC[fr]) for j, fr in enumerate(FRUCTE)]
    # mușcăturile și mestecatul; Blup mușcă mai gros
    for i, (q, pan, k) in enumerate(((F.RONT[0], .60, 1.0), (F.RONT[1], .60, 1.0), (F.RONT[2], .44, 1.45))):
        for j, f in enumerate(q): put(X, cront(7 * i + j, k), f, .74 if i < 2 else .86, pan); put(X, clang(760 - 90 * i, .22, 50 + 3 * i + j), f + .5, .10, pan)
        c0, c1 = ((q[2] + 5, 97), (q[2] + 5, 229), (q[2] + 6, 377))[i]; f, j = c0, 0
        while f < c1 - 2: put(X, cront(90 + 10 * i + j, k), f, (.17 if i < 2 else .21) * (1 if not any(z <= f < z + 28 for z in F.INTREB) else .35), (.68, .68, .34)[i]); f += 4.19; j += 1
        g = A.gulp(); put(X, glas(g, 1.35) if i < 2 else glas(g, .86), c1 + 1, .42 if i < 2 else .55, (.68, .68, .34)[i])
    # cel mic: se furișează, sare în spatele capacului și înapoi
    for a, b, h, p1 in F.HOPm:
        if p1: put(X, S.boing(430, .16, .9), a, .14, .62); put(X, S.whistle(760, 1300, (b - a) / FPS, 6, .8), a, .045, .62); put(X, S.thump(.16), b, .24, .62)
        elif h > .15: put(X, S.boing(420, .14, .8), a, .09, .70); put(X, S.thump(.16), b, .20, .70)
    for a, b, h, p1 in F.HOPM:
        if p1: put(X, S.boing(190, .30, 1.0), a, .24, .42); put(X, S.thump(.36), b, .62, .42); put(X, S.boing(130, .32, 1.0), b + 1, .16, .42)
        elif h > .15: put(X, S.boing(230, .18, .8), a, .13, .36); put(X, S.thump(.24), b, .36, .36)
    for a, b in F.SCOATE: put(X, S.bloop(430, 1050, .11), a, .17, .62); put(X, S.bloop(900, 420, .09), b, .10, .62)  # scoate capul de după capac și se ascunde la loc
    for f in (50, 194): put(X, poc(330, .06, 1), f, .20, .38); put(X, poc(300, .06, 2), f + 1.2, .20, .38)  # mâinile la ochi
    put(X, S.bloop(500, 900, .09), 202, .14, .34); put(X, scartiit(420, 640, .18, 4), 203, .05, .34)  # trage cu ochiul
    for f, a, b in ((107, 1500, 1950), (112, 1950, 1560), (238, 1600, 2100)): put(X, S.whistle(a, b, .16, 5, 1.0), f, .075, .70)  # fluieră nevinovat
    for i in range(3):
        fr = F.FURAT[i]; put(X, farfurie(1350 + 120 * i), D[i] + 1, .16, LOC[fr]); f = F.INTREB[i] + (3 if i != 1 else 1); put(X, fx["pop"], f, .20, LOC[fr]); put(X, S.bloop(420, 1100, .12), f, .14, LOC[fr])
        for j in range(2): put(X, R.tic(.8, bool(j)), F.RASP[i] - 12 + 6 * j, .30)  # ceasul cât se gândește copilul
        put(X, fx["sparkle"], F.RASP[i] + 4, .10, .5)
        # liniștea dinaintea hâc-ului: o pasăre
        if i != 1: put(X, pasare(3 + i), H_[i] - 10, .07, .30)
        # HÂC!
        k = (1.32, 1.42, .80)[i]; y = glas(hic, k); put(X, y / np.abs(y).max(), H_[i], .78 if i < 2 else .92, .62 if i < 2 else .40); put(X, S.boing((330, 350, 170)[i], .46, 1.2), H_[i] + 1, .30, .62 if i < 2 else .40); put(X, S.bloop((420, 460, 240)[i], (1300, 1420, 800)[i], .16), H_[i] + 2, .26); put(X, bule(.8, 9, 5 + i), H_[i] + 4, .16)
        for j in range(4): put(X, S.boing((280, 300, 160)[i] + 24 * j, .16, .9), H_[i] + 8 + 5 * j, .10 * .8 ** j, .60 if i < 2 else .40)  # fructul saltă în burtă
    # la final râd amândoi
    for f, k, g, pan in ((433, 1.32, .34, .70), (444, .84, .40, .36)): y = R.trece_banda(glas(hihi, k), 160, 6500); put(X, y / np.abs(y).max(), f, g, pan)

    # vocile
    G = dict(lipseste=1.04, nueu=1.10)
    for (k, cine, f) in F.SAY:
        t = tracks[k]; q = F.RITM.get((k, lang), 1.0); x = S.load(P / t["audio"]); cut = F.TAIE.get((k, f), {}).get(lang)
        if cut: x = x[:int(cut * S.SR)]
        if f in F.RASP and lang == "ro": x = atac(x)
        x = glas(x, .97, 1.04 * q) if cine == "M" else glas(x, 1.26, q); x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f, G.get(k, 1.0), .44 if cine == "M" else .58)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .010).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .70
    for r in F.RASP: a, b = int((r - 1) / FPS * S.SR), int((r + 20) / FPS * S.SR); e[a:b] = np.minimum(.80, e[a:b] * 1.14)  # numele fructului e lecția: muzica și efectele coboară și mai mult sub el
    Mz *= 1 - e; X *= 1 - 1.05 * e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return {f"{k} {f}": B.clear(parts, tracks, {k: f})[k] for k, f in SAY if (k, f) not in F.TAIE}


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); p = mix(tr, lg, None, o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"); print(lg, clear(p, tr))
