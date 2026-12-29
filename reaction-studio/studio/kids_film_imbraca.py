"""„Când îl îmbraci de iarnă” (blender/imbraca.py): vocile, muzica și sunetele. Un vals în care fiecare haină adaugă un instrument și urcă o
notă: șosetele do, puloverul re, cizmele mi, geaca fa, fularul sol, căciula la. Când îi cade căciula peste ochi, muzica se aude ca prin lână.
„Ce lipsește?” stă pe „si”, nota care cere „do”; mănușile o duc acolo. „Gata!”, liniște, „Vreau la baie!”, un trombon oftează, apoi tot dulapul
sare în aer și se așază la loc, treaptă cu treaptă.

  python -m studio.kids_film_make DIR_FILM - OUT ro imbraca
  python -m studio.kids_film_imbraca DIR ro   (doar sunetul, pentru ascultat)"""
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
from .kids_film_cine import atac
from .kids_film_clipit import cauciuc
from .kids_film_contrarii import glas, tunde
from .kids_film_oite import puf
from .kids_film_stranut import limita
from .kids_film_trezi import lemn
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import imbraca as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "cand-il-imbraci-de-iarna", F.VOCI
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = tuple((k, f) for k, _, f in F.SAY)
CLIPIRI = ()
SOS, PUL, CIZ, GEA, FUL, CAC, MAN = range(7)
LA = [c + F.ATINGE for c in F.C0]  # când ajunge fiecare pe el

# ---------------------------------------------------------------- muzica
PZ, UK, AC, GL, CE, FL, CL, TB, XY, BS, TS, HP, ST, TU, FG = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15
PROG = {PZ: 45, UK: 24, AC: 21, GL: 9, CE: 8, FL: 73, CL: 71, TB: 57, XY: 13, BS: 32, TS: 44, HP: 46, ST: 48, TU: 58, FG: 70}
ACORD = {"C": ("C3", ("E4", "G4", "C5")), "G7": ("G2", ("F4", "G4", "B4")), "C/E": ("E3", ("E4", "G4", "C5")), "F": ("F2", ("F4", "A4", "C5")), "C/G": ("G2", ("E4", "G4", "C5")), "Dm": ("D3", ("F4", "A4", "D5"))}
MASURI = ("C", "G7", "C/E", "F", "C/G", "F")
TREAPTA = ("C5", "D5", "E5", "F5", "G5", "A5", "C6")  # nota fiecărei haine; „si” rămâne pentru întrebare
# melodia fiecărei măsuri, pe optimi (6 cadre): lasă loc numelui, urcă spre nota hainei
MEL = (((0, "E5", .4), (18, "G4", .2), (24, "C5", .5), (30, "D5", .2), (33, "E5", .2)), ((0, "F5", .4), (18, "A4", .2), (24, "D5", .5), (30, "E5", .2), (33, "F5", .2)), ((0, "G5", .4), (18, "B4", .2), (24, "E5", .5), (30, "F5", .2), (33, "G5", .2)),
       ((0, "A5", .4), (18, "C5", .2), (24, "F5", .5), (30, "G5", .2), (33, "A5", .2)), ((0, "C6", .4), (18, "D5", .2), (24, "G5", .5), (30, "A5", .2), (33, "B5", .2)), ((0, "C6", .4), (18, "E5", .2), (24, "A5", 1.0)))


def music(path: Path):
    """Pozițiile sunt în cadre (12 = o bătaie, 36 = o măsură de vals)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, (f % N) / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, (f % N) / 12), 9, k, int(min(127, max(1, v))), d))

    def vals(f, ac, strat, v=1.0, doi=True):
        """O măsură: basul pe unu, acordul pe doi și trei; „strat” = câte haine sunt deja pe el, deci câte instrumente cântă."""
        b, A_ = ACORD[ac]; add(f, BS, b, 100 * v, .7); add(f, PZ, b, 92 * v, .4, 12); drum(f, 36, 78 * v)
        for q in (12, 24) if doi else (12,):
            for m, x in enumerate(A_): add(f + q + .3 * m, UK, x, 80 * v, .30)
            drum(f + q, 42, 40 * v)
            if strat >= 2: add(f + q, TU, b, 58 * v, .25, 12)
            if strat >= 3: [add(f + q, AC, x, 62 * v, .42) for x in A_]
            if strat >= 5: drum(f + q, 38, 34 * v)
        if strat >= 2: add(f, TU, b, 96 * v, .6); drum(f, 41, 70 * v)
        if strat >= 4: [add(f, ST, x, 52 * v, 2.6) for x in A_]
    for i, ac in enumerate(MASURI):
        c = F.C0[i]; vals(c, ac, i)
        for f, x, d in MEL[i]:
            add(c + f, XY, x, 88, d); add(c + f, PZ, x, 74, d, -12 if n(x) > n("G5") else 0)
            if i >= 1: add(c + f, CL, x, 66, d, -12)
            if i >= 4: add(c + f, FL, x, 64, d)
        for ch, v, up in ((GL, 104, 12), (CE, 88, 0)): add(LA[i], ch, TREAPTA[i], v, 1.0, up)  # nota hainei, când ajunge pe el
        add(LA[i], ST, TREAPTA[i], 58, .8, -12); drum(LA[i], 36, 88)
        if i in (GEA, CAC): drum(LA[i], 49, 44, .8)
    # „Ce lipsește?”: „si” și ceasul de lemn; mănușile se ivesc pe rând
    for x in ("G2", "D3"): add(F.INTR, PZ, x, 88, .3)
    for j, f in enumerate(range(F.INTR, F.C0[MAN], 6)):
        drum(f, 76 if j % 2 == 0 else 77, 50 + 2 * j, .1); add(f, PZ, ("G3", "B3", "D4", "F4")[j % 4], 60 + 2.6 * j, .2)
        if j % 2 == 0: add(f, GL, "B5", 50 + 3 * j, .3)
    for x in ("F3", "B3"): add(F.INTR, TS, x, 40, 3.0)
    for x in ("G3", "B3", "F4"): add(F.INTR + 36, TS, x, 46, 3.0)
    # mănușile: tot valsul, apoi „do”
    vals(F.C0[MAN], "C", 6, 1.05, doi=False)
    for f, x, d in ((0, "E5", .3), (6, "G5", .3), (12, "B5", .3), (18, "D6", .4)): [add(F.C0[MAN] + f, ch, x, v, d, up) for ch, v, up in ((XY, 92, 0), (FL, 74, 0), (CL, 70, -12), (PZ, 84, -12))]
    g = LA[MAN]; drum(g, 49, 78, 1.4); drum(g, 36, 112); add(g, TU, "C2", 108, .9); add(g, BS, "C3", 108, .9); add(g + 2, GL, "C7", 100, 1.2); add(g, GL, "C6", 104, 1.2)
    for x in ("C4", "E4", "G4", "C5"): add(g, TB, x, 82, 1.0); add(g, ST, x, 78, 2.0); add(g, AC, x, 70, 1.2)
    for j, x in enumerate(("C4", "E4", "G4", "C5", "E5", "G5", "C6", "E6")): add(g + .8 * j, HP, x, 82, .9)
    # liniște; apoi numai ceasul cu pendul și două picioare care nu mai stau
    for j, f in enumerate(range(F.GOL + 6, F.BAIE - 2, 3)): add(f, FG, n("E3") + (j % 2), 46 + 5 * j, .16); add(f, PZ, n("E3") + (j % 2), 40 + 4 * j, .12, 12)
    # după „Vreau la baie!”: trombonul oftează
    for f, x, d in ((383, "D4", .40), (388, "C#4", .40), (393, "C4", .25)): add(f, TB, x, 84, d); add(f, FG, x, 72, d, -12)
    # „Iar?!”: tot dulapul în aer, apoi la loc, treaptă cu treaptă
    for x in ("G2", "D3", "G3", "B3", "F4"): add(F.ZB, ST, x, 90, .7); add(F.ZB, TB, x, 74, .4)
    drum(F.ZB, 49, 82, 1.2); drum(F.ZB, 36, 118); drum(F.ZB, 41, 100); add(F.ZB, TU, "G1", 108, .8, 12)
    for j in range(14): add(F.ZB + 1 + .9 * j, HP, n("G4") + (0, 2, 4, 5, 7, 9, 11)[j % 7] + 12 * (j // 7), 78, .3)
    for j, x in enumerate(("G5", "F5", "E5", "D5", "C5", "B4", "G4")): add(F.ZE - 1 + 1.7 * j, XY, x, 90 - 3 * j, .15); add(F.ZE - 1 + 1.7 * j, PZ, x, 82, .15)
    render(E, path, PROG, bpm=120, gain=.62, tail=1.0)


# ---------------------------------------------------------------- sunetele
def fermoar(dur=.34, sus=True, seed=1) -> np.ndarray:
    """„Zzzip!”: dințișorii fermoarului, din ce în ce mai repede."""
    m = int(dur * S.SR); t = np.arange(m) / S.SR; u = t / dur; f = 60 + 190 * (u if sus else 1 - u) ** .8; ph = np.cumsum(f) / S.SR % 1; z = R.trece_banda(np.random.default_rng(seed).standard_normal(m), 1400, 7000); z = z / np.abs(z).max() * np.exp(-ph * 5.5); c = 2 * np.pi * np.cumsum(500 + 1500 * (u if sus else 1 - u)) / S.SR
    x = z + .16 * np.sin(c) * np.exp(-ph * 4); return x / np.abs(x).max() * np.minimum(1, t / .01) * np.minimum(1, (dur - t) / .03)


def lana(dur=.26, seed=1) -> np.ndarray:
    """Lâna trasă peste cap: un foșnet moale și jos."""
    m = int(dur * S.SR); x = R.trece_banda(np.random.default_rng(seed).standard_normal(m), 260, 2200) * np.sin(np.pi * np.linspace(0, 1, m)) ** .7; return x / np.abs(x).max()


def infundat(m: np.ndarray, a: float, b: float) -> np.ndarray:
    """Muzica auzită prin căciulă, între cadrele a și b."""
    from scipy.signal import butter, sosfiltfilt
    y = sosfiltfilt(butter(2, 520, "low", fs=S.SR, output="sos"), m, axis=0) * 1.15; f = np.arange(len(m)) / S.SR * FPS; k = np.interp(f, (a, a + 1.5, b, b + 4), (0, 1, 1, 0))[:, None]; return m * (1 - k) + y * k


TON = {SOS: (1.18, 1.34), PUL: (.92,), CIZ: (.84, .94), GEA: (.84,), FUL: (1.10,), CAC: (1.0,), MAN: (1.30, 1.46)}  # vocile hainelor: perechile vorbesc în doi


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB; r = np.random.default_rng(5)

    def put(dst, x, frame, g=1.0, pan=.5):
        """Ce trece de sfârșit se aude la început: filmul se reia."""
        k = int(round((frame % N) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0
    fx = {"pop": S.load(P / "sfx/pop.wav"), "sparkle": S.load(P / "sfx/sparkle.wav")}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = hihi / np.abs(hihi).max()
    m = R.citeste(mu); act = np.convolve(np.abs(m).max(1), np.ones(4410) / 4410, "same") > .02; Mz = np.zeros((L, 2)); put(Mz, m, 0, 10 ** (-18.5 / 20) / (np.sqrt((m[act] ** 2).mean()) + 1e-9)); Mz = infundat(Mz, LA[CAC] + 1, F.INTR + 5)
    st, dr = .30, .62  # coada e în stânga, cel mic în dreapta
    # coada coboară câte o treaptă: pași mici, unul după altul, tot mai puțini
    for k in range(1, 6):
        for q in range(7 - k): f = F.C0[k] - 1 + .8 * q; put(X, lemn(300 + 60 * q, k * 7 + q), f, .20 * .86 ** q, .34 - .02 * q); put(X, S.thump(.10), f, .22 * .86 ** q, .34)
    # săriturile și aterizările
    for i in range(6): a = F.C0[i] + F.SARE; put(X, S.boing((300, 250, 170, 160, 290, 230)[i], .24, 1.2), a - 1, .17, st); put(X, S.swish(.34, 260, 2600, 20 + i), a, .15, .46)
    for q in (0, 1): put(X, S.thump(.10), LA[SOS] + 1.5 * q, .34, dr); put(X, lana(.12, 3 + q), LA[SOS] + 1.5 * q, .16, dr)
    put(X, lana(.30, 7), LA[PUL] - 4, .34, dr); put(X, fx["pop"], LA[PUL], .34, dr); put(X, S.boing(210, .26, .8), LA[PUL], .15, dr)
    for q in (0, 1): put(X, S.thump(.30), LA[CIZ] + 2.2 * q, .46, dr); put(X, lemn(240, 40 + q), LA[CIZ] + 2.2 * q, .34, dr); put(X, cauciuc(.12, 420, 300, 4 + q), LA[CIZ] + 1 + 2.2 * q, .10, dr)
    put(X, C.fosnet(.34, 3, 900, 6500, 90), LA[GEA] - 5, .24, dr); put(X, puf(2), LA[GEA], .40, dr); put(X, S.boing(120, .34, 1.0), LA[GEA], .20, dr); put(X, fermoar(.36), LA[GEA] + 2.5, .26, dr)
    for q in range(3): put(X, S.swish(.20, 300 + 160 * q, 1900 + 500 * q, 31 + q), LA[FUL] - 5 + 3 * q, .22, .40 + .14 * q)
    put(X, lana(.22, 9), LA[FUL], .24, dr); put(X, S.boing(260, .22, .8), LA[FUL], .12, dr)
    put(X, S.whistle(1500, 420, .34, 6, .8), LA[CAC] - 8, .10, .5); put(X, lana(.24, 12), LA[CAC], .30, dr); put(X, S.thump(.30), LA[CAC], .46, dr); put(X, S.boing(150, .36, 1.0), LA[CAC] + 1, .18, dr); put(X, S.bloop(500, 1100, .12), F.INTR + 6, .18, dr); put(X, fx["pop"], F.INTR + 8, .30, dr)
    # mănușile se ascund după Blup și se ivesc pe rând
    for q in (0, 1): put(X, S.swish(.30, 300, 2200, 50 + q), F.ASC + 1.5 * q, .12, st)
    for q, f in enumerate((F.MUTA[0], (F.MUTA[0] + F.MUTA[1]) / 2)): put(X, S.boing(190, .20, 1.0), f, .10, .6 - .2 * q); put(X, S.thump(.22), f + 6.5, .24, .5 - .2 * q)
    for q, f in enumerate((222, 234, 246, 258, 270)): put(X, S.bloop(620 + 60 * q, 1250 + 80 * q, .09), f - 3, .10, .22 + .16 * (q % 2)); put(X, S.bloop(1250, 640, .09), f + 5, .05, .22 + .16 * (q % 2))
    put(X, glas(hihi, 1.42, 1.15), 254, .09, .30); put(X, S.whistle(700, 1300, .30, 0, 1.0), 278, .06, .3)
    put(X, fx["pop"], F.C0[MAN] + 1, .30, st); put(X, S.boing(330, .24, 1.2), F.C0[MAN], .18, st); put(X, S.swish(.30, 400, 3000, 61), F.C0[MAN] + F.SARE, .16, .45)
    for q in (0, 1): put(X, fx["pop"], LA[MAN] + 1.5 * q, .44, .48 + .24 * q); put(X, S.thump(.14), LA[MAN] + 1.5 * q, .28, .5 + .2 * q)
    put(X, fx["sparkle"], F.GATA + 4, .30, dr); put(X, S.boing(190, .24, 1.0), F.GATA + 3, .12, .3); put(X, S.thump(.4), F.GATA + 12, .44, .45)
    # rotund ca o minge: se leagănă; apoi picioarele nu mai stau
    for q, f in enumerate((328, 339)): put(X, cauciuc(.26, 150 + 30 * q, 210 + 30 * q, q), f, .07, dr)
    for j, f in enumerate(np.arange(F.GOL + 7, F.ZB - 2, 3.5)):
        if not F.BAIE - 1 <= f < F.BAIE + 20: put(X, lemn(420 + 90 * (j % 2), 70 + j), f, .22 * min(1, (f - F.GOL - 4) / 8) * (1 if f < F.BAIE + 6 else .7), dr - .05 + .1 * (j % 2))
    for f in (F.GOL + 8, F.GOL + 17): put(X, R.tic(.8), f, .10, .70)  # pendulul: se aude abia în liniște
    for q in range(4): put(X, S.bloop(760 + 140 * q, 1500 + 160 * q, .06), F.BAIE + 15 + 1.3 * q, .09, .45 + .06 * q)  # hainele deschid ochii
    # tot dulapul în aer, apoi la loc
    put(X, S.thump(.5), F.ZB, .60); put(X, fx["pop"], F.ZB, .50); put(X, puf(5), F.ZB, .40); put(X, fermoar(.24, False, 4), F.ZB - 1, .20, dr); put(X, C.fosnet(.4, 9, 700, 5200, 110), F.ZB, .26)
    for q in range(6): put(X, S.swish(.30 + .05 * q, 260 + 60 * q, 2400 + 200 * q, 70 + q), F.ZB + 1.6 * q, .14, r.uniform(.15, .85))
    put(X, S.thump(.24), F.ZB + 5, .30, dr); put(X, S.boing(230, .28, 1.0), F.ZB + 5, .14, dr)
    for q in range(7): f = F.ZE - 1 + .45 * (q % 4) + .8 * q; put(X, lemn(300 + 60 * q, 90 + q), f, .26, .36); put(X, S.thump(.12), f, .28, .36)
    for q, f in enumerate((F.MUTA[2], (F.MUTA[2] + F.MUTA[3]) / 2)): put(X, S.thump(.2), f + 7, .20, .4 + .2 * q)

    # vocile
    G = dict(vreaubaie=1.10, gata=1.05, iar=1.05)
    for k, cine, f in F.SAY:
        x = tunde(S.load(P / tracks[k]["audio"]), .02); x = x if cine in (F.BLUP, F.TOATE) else atac(x, 2.6 if cine == FUL else 1.4)  # „F” e cea mai slabă consoană: se auzea „Bularul”

        def pune(ton, d=0.0, g=1.0, p=.5, x=x, k=k, f=f): z = glas(x, ton, 1.0, True); z = z / (np.sqrt((z[np.abs(z) > .15 * np.abs(z).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); z[:a] *= np.linspace(0, 1, a); z[-b:] *= np.linspace(1, 0, b); put(V, z, f + d, g * G.get(k, 1.0), p)
        if cine == F.BLUP: pune(1.0)
        elif cine == F.MIC: pune(1.20, p=.54)
        elif cine == F.TOATE: [pune(t, d, g, p) for t, d, p, g in ((1.0, 0, .5, .92), (1.30, .25, .30, .32), (.80, .12, .66, .32), (1.46, .40, .74, .18), (.90, .30, .40, .20))]
        else: T_ = TON[cine]; [pune(t, .5 * j, (1.0, .40)[j] * (1.0 if len(T_) == 1 else .93), .46 + .06 * j) for j, t in enumerate(T_)]
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .012).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .64  # valsul se aude și sub nume: fiecare haină îi adaugă un instrument
    Mz *= 1 - e; X *= 1 - 1.15 * e; S.save(out, limita(Mz + X + V, .88)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, dict(SAY))


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); p = mix(tr, lg, None, o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"); print(clear(p, tr))
