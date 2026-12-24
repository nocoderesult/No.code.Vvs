"""„Ce lipsește?” (blender/magie.py): vocile, muzica și sunetele. Muzica e un număr de magie pe vârfuri: corzi ciupite, fagot și celestă în re minor; la fiecare
farmec se luminează în major. Cât se gândește copilul bat doar două bețe de lemn. Când apare iepurașul în locul lui Blup, fanfara se dezumflă și se aude un
greier. „Mmm?!”-ul lui Blup fără gură e făcut din note (coarde vocale cu buzele închise), la fel în ambele limbi.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en magie
  python -m studio.kids_film_magie DIR ro   (doar sunetul, pentru ascultat)"""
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
from .kids_film_cada import chit
from .kids_film_cine import atac
from .kids_film_clipit import cauciuc, trage
from .kids_film_contrarii import glas, tunde
from .kids_film_oite import puf
from .kids_film_pat import greieri
from .kids_film_stranut import limita
from .kids_film_sunete import _ne, _val, parasuta
from .kids_film_trezi import lemn
from .kids_film_turn import vant
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import magie as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "ce-lipseste", F.VOCI
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = tuple((k, f) for k, _, f in F.SAY)
CLIPIRI = ()
BLUP, MIC, IEPURE = range(3)

# ---------------------------------------------------------------- muzica
PZ, FG, CL, CE, GL, TS, ST, TM, TR, TU, BS, XY, HP, WH, TB = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15
PROG = {PZ: 45, FG: 70, CL: 71, CE: 8, GL: 9, TS: 44, ST: 48, TM: 59, TR: 56, TU: 58, BS: 32, XY: 13, HP: 46, WH: 78, TB: 57}


def music(path: Path):
    """Pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, (f % N) / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, (f % N) / 12), 9, k, int(min(127, max(1, v))), d))

    def acord(f, ch, note, v, d, up=0): [add(f + .25 * j, ch, x, v, d, up) for j, x in enumerate(note)]

    def varfuri(a, b, bas, u=0, v=1.0):
        """Pe vârfuri: corzi ciupite jos, răspunsul lor sus pe contratimp."""
        for j, f in enumerate(range(a, b, 12)):
            add(f, PZ, bas[j % len(bas)], 96 * v, .2, u); add(f, BS, bas[j % len(bas)], 74 * v, .22, u); [add(f + 6, PZ, x, 58 * v, .15, u) for x in ("F3", "A3", "D4")]; drum(f + 6, 42, 30 * v)

    def cant(ch, f0, note, v=90, u=0, d=.22): [add(f0 + f, ch, x, v, d if len(r) == 0 else r[0], u) for f, x, *r in note]

    def asculta(a, b, u=0, v=1.0):
        """Răspunde copilul: două bețe de lemn și o notă ciupită, tot mai aproape."""
        for j, f in enumerate(range(a, b, 6)): drum(f, 76 if j % 2 == 0 else 77, (56 + 4 * j) * v, .1); add(f, PZ, ("D3", "A3", "D3", "A#3", "D3", "B3")[j % 6], (58 + 5 * j) * v, .16, u)

    def bravo(f, u=0, v=1.0):
        for j, x in enumerate(("D5", "F#5", "A5", "D6")): add(f + 1.0 * j, GL, x, 84 * v, .7, u); add(f + 1.0 * j, XY, x, 80 * v, .3, u)
        add(f, BS, "D2", 108 * v, .4, u); acord(f, PZ, ("D3", "F#3", "A3"), 96 * v, .2, u); drum(f, 36, 88 * v)

    def farmec(a, b, u=0):
        """Bagheta se învârte: tremolo care urcă, harpa și celesta fug spre „puf”."""
        k = int(b - a)
        for j, f in enumerate(np.arange(a, b, 6.0)): [add(f, TS, n(x) + j, 44 + 9 * j, .52, u) for x in ("D4", "F4", "G#4")]
        for j, f in enumerate(np.arange(b - min(16, k), b, 1.0)): add(f, HP, n("D4") + (0, 3, 6, 9)[j % 4] + 12 * (j // 4), 50 + 3.0 * j, .3, u)
        for j, f in enumerate(np.arange(b - min(14, k), b, 2.0)): drum(f, 38, 16 + 8 * j, .1)

    def tadaa(f, u=0, v=1.0, lung=.8):
        acord(f, TR, ("A4", "D5", "F#5"), 100 * v, lung, u); acord(f, ST, ("D4", "F#4", "A4"), 74 * v, lung, u); add(f, TU, "D2", 112 * v, .4, u); add(f, BS, "D2", 112 * v, .4, u); drum(f, 49, 66 * v, .9); drum(f, 36, 112 * v)

    def polca(a, b, ac, u=0, v=1.0, pas=12):
        """Veselie: tuba pe bătaie, corzile și palmele pe contratimp."""
        T = {"D": ("D2", ("F#3", "A3", "D4")), "A": ("A1", ("E3", "G3", "C#4")), "G": ("G1", ("D3", "G3", "B3"))}
        for j, f in enumerate(np.arange(a, b, pas)): x, y = T[ac[j % len(ac)]]; add(f, TU, x, 100 * v, .22, u); add(f, BS, x, 96 * v, .22, u); drum(f, 36, 80 * v); acord(f + pas / 2, PZ, y, 76 * v, .14, u); drum(f + pas / 2, 39, 58 * v); drum(f + pas / 2, 38, 28 * v)
    g, ab, p1, ac, ma, fl, p2 = F.GURA, F.ABRA, F.PUF1, F.ACUM, F.MAINI, F.FLIC, F.PUF2; b1, b2 = F.APL
    # A: ceva lipsește
    varfuri(0, 24, ("D2", "A2")); add(12, FG, "D3", 76, .12)  # „Mmm?!”-ul lui Blup e melodia: fagotul doar îi răspunde
    add(24, PZ, "D2", 74, .2); add(36, PZ, "A2", 70, .2); cant(CE, 42, ((0, "F5"), (2, "G#5"), (4, "B5")), 70); asculta(49, g - 1)
    bravo(g); cant(CL, g + 5, ((0, "D4"), (3, "F#4"), (6, "A4"), (9, "D5", .3)), 80); farmec(ab, p1); tadaa(p1, lung=.35)
    # B: bravo, dar cu ce?
    polca(F.BRAVO, b1 - 1, "D", v=.8); cant(CL, F.BRAVO, ((0, "F#4"), (3, "A4"), (6, "D5")), 84)
    for q, f in enumerate((b1, b2)): add(f + 1, PZ, ("D2", "C#2")[q], 100, .2); add(f + 1, FG, ("D3", "C#3")[q], 70, .2)  # în locul aplauzelor, o coardă moale
    cant(FG, 140, ((0, "D3", .12), (2, "F3", .22)), 92); cant(FG, 146.5, ((0, "E3", .12), (2, "G#3", .22)), 96); add(ac, PZ, "D2", 70, .2); asculta(ac + 14, ma - 1, 1)
    bravo(ma, 2); cant(CL, ma + 5, ((0, "D4"), (3, "F#4"), (6, "A4")), 80, 2); farmec(fl - 1, p2, 2); tadaa(p2, 2, 1.0, .4)
    polca(p2 + 6, F.DISP - 2, "DA", 2, .95, 6); cant(XY, p2 + 6, ((0, "D5"), (1.5, "E5"), (3, "F#5"), (4.5, "A5"), (6, "D6"), (9, "A5"), (10.5, "F#5"), (12, "D5"), (14, "F#5"), (16, "D5", .4)), 88, 2); cant(CL, p2 + 6, ((0, "D5"), (3, "F#5"), (6, "D6", .3), (12, "D5"), (16, "D5", .4)), 74, 2)
    # C: dispare Blup
    s0, s1 = F.SARI; i0, i1 = F.INCH; p3 = F.PUF3; d0, d1 = F.DESCH
    for j, f in enumerate(range(F.DISP, s0 - 1, 12)): add(f, PZ, ("D2", "C#2", "C2")[j % 3], 88, .3); drum(f, 47, 54, .4); [add(f, TS, x, 34 + 6 * j, .95) for x in ("D3", "F3", "A#3")]
    cant(XY, s0, [(1.2 * j, n("D4") + 2 * j, .1) for j in range(10)], 64); add(s1, TU, "D2", 96, .25); drum(s1, 36, 96)
    cant(HP, i0, [(.8 * j, n("D6") - (0, 3, 5, 7)[j % 4] - 12 * (j // 4), .3) for j in range(12)], 62)
    for j, f in enumerate(np.arange(i1 - 6, p3 - .5, 1.5)): drum(f, 38, 20 + 6.2 * j, .1)
    for j, f in enumerate(np.arange(i1, p3, 3.0)): [add(f, TS, n(x) + j, 40 + 12 * j, .3) for x in ("D4", "F4", "G#4")]
    for x in ("D2", "D3", "G#3", "B3"): add(p3, TB, x, 104, .3)
    drum(p3, 49, 84, 1.2); drum(p3, 36, 124); add(p3, TU, "D2", 118, .5)
    for f, x, l in ((d0 - .5, "A4", .1), (d0 + 1.5, "A4", .1), (d0 + 3.5, "A4", .1), (d0 + 5.5, "D5", .22)): add(f, TR, x, 104, l); add(f, TR, n(x) - 5, 84, l); add(f, TU, "D2" if x == "D5" else "A1", 92, l)
    add(d0 + 11, TU, "D2", 84, .14); add(d0 + 11, FG, "D2", 78, .14)  # fanfara amuțește: nu e Blup
    # D: Blup vine tiptil; copilul îl vede primul
    vi0, vi1 = F.VINE; q1, q2 = F.SPATE; bu = F.BU
    for j, f in enumerate(range(vi0 + 2, vi1, 6)): x = ("D3", "F3", "E3", "G#3", "A3")[j % 5]; add(f, PZ, x, 74 + 3 * j, .14); add(f, FG, n(x) - 12, 70 + 3 * j, .14); add(f + 3, CE, n(x) + 24, 50, .15)
    asculta(vi1 + 1, q1 - 1, 0, 1.05)
    for q, a in enumerate((q1, q2)):
        for x in (("D2", "A2", "D3"), ("D2", "G#2", "D3", "F3"))[q]: add(a, PZ, x, 92 + 14 * q, .16)
        if q: [(add(a + 3.2 * j, TM, x, 88, .14), add(a + 3.2 * j, TB, n(x) - 12, 76, .14)) for j, x in enumerate(("D4", "D4", "G#4"))]
        cant(CL, a + 10, [(1.4 * j, n("A3") + 3 * q + (0, 1, 3, 4, 6, 7)[j], .1) for j in range(6)], 76); cant(FG, a + 19, ((0, "D3", .12), (3, "C#3", .2)), 80, 3 * q)  # se întoarce: nimeni
    [drum(f, 38, 14 + 9 * j, .1) for j, f in enumerate(np.arange(bu - 6, bu - .5, 1.5))]
    for x in ("D1", "D2", "A2", "D#3", "G#3", "D4"): add(bu, TB, x, 108, .15); add(bu, ST, n(x) + 12, 84, .15)
    add(bu, TU, "D2", 116, .2); drum(bu, 49, 70, .5); drum(bu, 36, 120); drum(bu, 41, 96)
    # E: goana jobenului
    z0, z1 = F.ZB; cd = F.CAD
    polca(z0 + 1, cd - 1, "DAGD", 0, 1.0, 6); fuga = ("D5", "E5", "F#5", "G5", "A5", "F#5", "D5", "F#5", "G5", "A5", "B5", "G5", "E5", "G5", "A5", "B5", "C#6", "A5", "F#5", "A5")
    for j, x in enumerate(fuga): add(z0 + 1 + 1.5 * j, XY, x, 92 if j % 4 == 0 else 74, .12); add(z0 + 1 + 1.5 * j, CL, n(x) - 12, 64, .12)
    add(cd, GL, "D6", 96, .8); add(cd, GL, "G#6", 76, .8); drum(cd, 76, 120); add(F.PAL, TU, "D2", 92, .18); add(F.PAL, FG, "D2", 90, .2)
    cant(FG, 462, ((0, "A2"), (6, "C#3"), (12, "E3")), 84); add(462, PZ, "A2", 76, .2); add(474, PZ, "A2", 84, .2); [add(468 + 6 * q, PZ, x, 52, .15) for q in (0, 1) for x in ("E3", "G3", "C#4")]
    render(E, path, PROG, bpm=120, gain=.62, tail=.9)


# ---------------------------------------------------------------- glasul fără gură
def mmm(dur=.42, f0=300.0, f1=430.0, f2=None, seed=1) -> np.ndarray:
    """„Mmm?!”: coardele vocale cu buzele închise; sunetul iese pe nas. f0 → f1 (→ f2): încotro se duce tonul."""
    t = np.arange(int(S.SR * dur)) / S.SR; u = t / dur; r = np.random.default_rng(seed); f = f0 + (f1 - f0) * _ne(u / (.55 if f2 else .9)); f = f + ((f2 - f1) * _ne((u - .55) / .4) if f2 else 0); f = f * (1 + .012 * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(f) / S.SR
    x = sum(np.sin(k * ph + .6 * k) / k ** .95 for k in range(1, 15)) + .03 * r.standard_normal(len(t)); y = R.trece_banda(x, 180, 620) + .55 * R.trece_banda(x, 820, 1300) + .22 * R.trece_banda(x, 2100, 2900); y = np.tanh(1.6 * y / np.abs(y).max())
    return y * np.minimum(1, t / .025) * np.clip((dur - t) / .07, 0, 1)


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); X = np.zeros((L, 2)); V = np.zeros((L, 2)); G = np.zeros((L, 2)); P = K.PUB; rg = np.random.default_rng(23)

    def put(dst, x, frame, g=1.0, pan=.5):
        """Ce trece de sfârșit se aude la început: filmul se reia."""
        k = int(round((frame % N) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0

    def rec(k): y = tunde(S.load(P / "kids" / "v" / "ro" / f"{k}.mp3"), .03); return y / np.abs(y).max()
    pop = S.load(P / "sfx/pop.wav"); hihi = R.trece_banda(rec("f_hihi"), 160, 7000); whee = rec("c_whee")
    m = R.citeste(mu); act = np.convolve(np.abs(m).max(1), np.ones(4410) / 4410, "same") > .02; Mz = np.zeros((L, 2)); put(Mz, m, 0, 10 ** (-18.6 / 20) / (np.sqrt((m[act] ** 2).mean()) + 1e-9))

    def hop(f, ton, p, g=1.0): put(X, S.boing(ton, .22, 1.0), f, .10 * g, p)

    def jos(f, ton, p, g=1.0): put(X, S.thump(.16), f, .24 * g, p); put(X, S.boing(ton, .22, .5), f, .07 * g, p)

    def scantei(a, b, p0, p1, g=.035, des=1.6):
        """Clinchetul prafului de stele, din vârful baghetei."""
        for f in np.arange(a, b, des): u = (f - a) / (b - a); put(X, B.clinchet(rg.uniform(2100, 4300), .26), f, g * (.6 + .6 * u), p0 + (p1 - p0) * u)

    def bufneste(f, p, g=1.0, s=1): put(X, puf(s), f, .40 * g, p); put(X, S.swish(.38, 500, 5200, s), f, .22 * g, p); put(X, poc(150, .16, s), f, .34 * g, p)

    def cortina(a, b, s, g=1.0):
        """Pânza fuge pe sfoară: foșnet și cârlige de rufe."""
        put(X, C.fosnet((b - a) / FPS + .15, s, 700, 5200, 60), a, .22 * g); put(X, S.swish((b - a) / FPS + .1, 300, 2600, s), a, .20 * g)
        for q in range(9): u = q / 8; [put(X, lemn(1500 + 90 * q, 30 + q), a + (b - a) * u ** .8, .055 * g, .5 + d * (.42 - .34 * u if s == 3 else .10 + .30 * u)) for d in (-1, 1)]
        put(X, S.thump(.12), b, .16 * g)
    # ---------------- Blup fără gură
    for f, x, g in ((2, (.40, 300, 440), .95), (14, (.26, 330, 400), .90), (48, (.34, 330, 450, 340), 1.0), (60, (.34, 350, 490, 350), 1.0), (F.CAD + 5, (.46, 290, 480), .95)): put(G, _val(mmm(*x)), f, g, .40)
    for q, f in enumerate((4, 8.5, 12, 465, 470, 475)): put(X, S.thump(.05), f, .10, .40); put(X, S.bloop(420 + 60 * (q % 3), 300, .05), f, .035, .40)  # se pipăie
    scantei(16, 40, .58, .52, .018, 4.0); put(X, S.swish(.4, 300, 1600, 5), 43, .07, .5)
    # ---------------- gurița
    hop(F.GURA - 1, 420, .70); jos(F.GURA + 7, 380, .70, .7); put(X, B.clinchet(2600), F.GURA + 1, .07, .5)
    for q, f in enumerate((F.ABRA + 1, F.ABRA + 9, F.ABRA + 17)): put(X, S.swish(.34, 700 + 200 * q, 3000 + 500 * q, 11 + q), f, .09 + .02 * q, .60)
    scantei(F.ABRA + 1, F.PUF1, .62, .42, .030); bufneste(F.PUF1, .40, 1.0, 1); put(X, pop, F.PUF1 + 1, .34, .40); put(X, S.bloop(300, 1300, .13), F.PUF1 + 1, .16, .40); hop(F.PUF1 + 1, 200, .40, .8)
    for q, f in enumerate(F.PLOP): put(X, S.bloop(1250 - 260 * q, 240, .11), f, .30, (.62, .18)[q]); put(X, pop, f + .3, .24, (.62, .18)[q]); put(X, puf(4 + q), f, .16, (.62, .18)[q])  # plop, plop: mâinile
    jos(F.PUF1 + 9, 190, .40, .8); jos(F.PUF1 + 10, 380, .74, .5)
    # ---------------- aplaudă fără mâini
    for q, f in enumerate(F.APL): put(X, S.swish(.15, 260, 900, 20 + q), f - 1, .13, .40); put(X, S.boing(150 - 14 * q, .30, 1.1), f, .10, .40); jos(f + 5, 170, .40, .5)
    for q, f in enumerate((139, 146)): put(X, S.swish(.16, 400, 1500, 24 + q), f, .08, (.25, .55)[q]); put(X, lemn(640 + 160 * q, q), f + 3, .06, (.25, .55)[q])
    hop(F.MAINI, 440, .70); jos(F.MAINI + 8, 400, .70, .7); put(X, B.clinchet(2900), F.MAINI + 1, .07, .5)
    put(X, S.swish(.30, 600, 3400, 31), F.FLIC - 1, .12, .60); scantei(F.FLIC - 2, F.PUF2, .62, .42, .032); bufneste(F.PUF2, .24, .8, 5); bufneste(F.PUF2 + .8, .56, .8, 6); put(X, pop, F.PUF2 + 1, .32, .22); put(X, pop, F.PUF2 + 2.5, .32, .58); put(X, S.bloop(280, 1200, .13), F.PUF2 + 1, .14, .22); put(X, S.bloop(340, 1400, .13), F.PUF2 + 2.5, .14, .58); hop(F.PUF2 + 1, 210, .36, .8); jos(F.PUF2 + 9, 190, .36, .8)
    put(X, glas(hihi, 1.0, 1.05), F.PUF2 + 7, .20, .36); put(X, glas(hihi, 1.42, 1.15), F.PUF2 + 9, .09, .70)
    for q, f in enumerate(F.SALTA): hop(f, 240 + 20 * q, .36, .7); jos(f + 7, 200, .36, .6)
    # ---------------- dispare
    put(X, S.bloop(300, 720, .16), 232, .09, .40); put(X, cauciuc(.20, 200, 140, 7), F.SARI[0] - 5, .06, .40); hop(F.SARI[0], 180, .42, 1.1); put(X, S.whistle(420, 1500, (F.SARI[1] - F.SARI[0]) / FPS, 0, .8), F.SARI[0], .055, .46); jos(F.SARI[1], 160, .46, 1.0)
    cortina(*F.INCH, 3); scantei(274, F.PUF3, .60, .46, .034, 1.3); put(X, S.swish(.45, 500, 4200, 33), 276, .08, .58)
    bufneste(F.PUF3, .46, 1.1, 8); put(X, S.thump(.42), F.PUF3, .30, .5); put(X, R.bum(6, .8, .7), F.PUF3, .10, .5); put(X, puf(9), F.PUF3 + 2, .26, .5); cortina(*F.DESCH, 4)
    lin = np.arange(int(1.0 * S.SR)) / S.SR; put(X, greieri(len(lin)) * np.clip(lin / .12, 0, 1) * np.clip((1.0 - lin) / .25, 0, 1), F.DESCH[1] + 2, .052, .72)  # liniște: un greier
    put(X, S.bloop(760, 360, .12), 303, .10, .48)  # îi cade o ureche
    for f in (305, 307.5): put(X, lemn(1250, 3), f, .035, .44)  # clipește
    # ---------------- unde e Blup
    a, b = F.COB; hop(a, 420, .62, .9); put(X, S.swish((b - a) / FPS, 300, 1500, 35), a, .10, .56); jos(b, 360, .48, .9); a, b = F.SUIE; hop(a, 250, .50, .9); jos(b, 230, .70, .9); put(X, S.thump(.18), b, .14, .70)
    for q, f in enumerate(range(F.VINE[0] + 5, F.VINE[1], 6)): put(X, chit(.74 + .05 * (q % 2)), f, .085 + .012 * q, .14 + .07 * q)  # pași de jeleu, pe vârfuri
    put(X, cauciuc(.30, 160, 260, 12), F.VINE[1] - 1, .07, .42)
    for q, f in enumerate(F.SPATE):
        put(X, S.boing(520 - 60 * q, .20, 1.2), f - 1, .10 + .03 * q, .66); put(X, S.swish(.13, 700, 3200, 40 + q), f - 1, .10, .64)  # urechea-săgeată
        put(X, S.swish(.24, 300, 1700, 44 + q), f + 10, .11, .48); put(X, S.bloop(620, 210, .14), f + 9 - 2 * q, .11, (.56, .36)[q]); put(X, S.swish(.24, 1700, 300, 46 + q), f + 22, .09, .48)  # el se întoarce, Blup se pitește
        put(X, S.bloop(240, 560, .14), f + 23, .08, .42)
    hop(F.SPATE[1], 230, .70, .9); jos(F.SPATE[1] + 7, 220, .70, .8); jos(F.SPATE[1] + 14, 220, .70, .6)
    put(X, trage(.24, 4), F.BU - 6, .13, .42); put(X, S.thump(.34), F.BU - .5, .42, .45); put(X, S.swish(.24, 200, 2400, 50), F.BU - 1, .13, .45); put(X, S.boing(110, .4, 1.1), F.BU + 1, .06, .44)
    # ---------------- jobenul și bagheta zboară
    a, b = F.ZB; put(X, pop, a, .30, .48); y = glas(whee, 1.42, 1.0); put(X, y * np.linspace(1, .30, len(y)), a, .30, .52); put(X, S.whistle(600, 2100, (438 - a) / FPS, 5, .7), a + 1, .060, .55); put(X, S.whistle(2100, 520, (F.CAD - 439) / FPS, 5, 1.4), 439, .060, .50); jos(b, 380, .72, .8)
    put(X, parasuta((F.CAD - a) / FPS), a + 2, .13, .58); z = vant((F.CAD - a) / FPS, 1.4, 9); tz = np.arange(len(z)) / S.SR; put(X, z * np.clip(np.sin(2 * np.pi * 5.5 * tz), 0, 1), a, .14, .42)  # bagheta se învârte
    hop(F.PLEC[0], 260, .74); put(X, S.swish(.4, 1500, 300, 52), F.PLEC[0] + 2, .09, .88); jos(F.PLEC[1], 210, .94, .6); a, b = F.ACASA; hop(a, 190, .44); jos(b, 165, .38, 1.1)
    ras = np.zeros(int((F.CAD + .6 - (F.BU + 9)) / FPS * S.SR)); h1 = glas(hihi, .98, 1.0)
    for d in (0, .56): k = int(d * S.SR); x = h1[:len(ras) - k]; ras[k:k + len(x)] += x * (1 if d == 0 else .9)
    ras[-260:] *= np.linspace(1, 0, 260); put(X, ras, F.BU + 9, .30, .42); put(X, glas(hihi, .70, .95)[:int(.8 * S.SR)], F.BU + 7, .15, .72)  # Blup râde, iar râsul i se taie în două
    # ---------------- pe cap; gura dispare iar
    put(X, lemn(860, 5), F.CAD, .42, .42); put(X, B.clinchet(1900, .5), F.CAD, .15, .42); put(X, S.boing(300, .26, 1.0), F.CAD, .09, .42); put(X, S.bloop(1150, 220, .13), F.CAD + 1.6, .34, .40); put(X, pop, F.CAD + 2, .28, .40)
    put(X, puf(12), F.PAL, .34, .70); put(X, S.thump(.10), F.PAL, .20, .70); put(G, _val(mmm(.22, 520, 640)), F.PAL + 2.5, .40, .70)  # cel mic, sub joben
    put(X, poc(300, .09, 2), F.PRINS, .16, .60); put(X, B.clinchet(3000), F.PRINS, .06, .60); put(X, cauciuc(.16, 260, 420, 5), 468, .06, .70); put(X, pop, 471, .12, .70)

    # ---------------- vocile
    for k, cine, f in F.SAY:
        x = S.load(P / tracks[k]["audio"])
        if cine == MIC: x = glas(x, 1.14, 1.0, True)
        if cine == IEPURE: x = glas(x, .74 if f == F.SPATE[0] else .80, .94, True)  # iepurașul: glas gros, plictisit
        if k == "bau": x = glas(x, .88, .84, True)
        y = _val(x if cine == BLUP else atac(x, 1.5)); a, b = int(.005 * S.SR), int(.03 * S.SR); y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b)
        put(V, y, f, 1.22 if k == "bau" else 1.10 if cine == MIC else 1.12 if f == F.SPATE[1] else 1.0, {BLUP: .42, MIC: .58 if f < F.COB[0] else .48, IEPURE: .66}[cine])
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); k = 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9); V *= k; G *= k * .62

    def plic(x, prag=.010): e = np.convolve((np.abs(x).max(1) > prag).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); return np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    e, ev = np.maximum(plic(V), .75 * plic(G)), plic(V); Mz *= 1 - .74 * e; X *= 1 - .78 * ev; S.save(out, limita(Mz + X + V + G, .86)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1), "glas": G.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return {f"{k} {f}": B.clear(parts, tracks, {k: f})[k] for k, f in SAY}


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); p = mix(tr, lg, None, o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"); print({k: round(v, 1) for k, v in clear(p, tr).items()})
