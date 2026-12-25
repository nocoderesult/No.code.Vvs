"""„Nu lăsa turnul să cadă!” (blender/turn.py): vocile, muzica și sunetele. Șapte culori, șapte note: Blup e „do”, movul e „re”, apoi
„mi, fa, sol, la”, iar roșul e „si”. Cine sare urcă pe gamă pe lângă turn și aterizează pe nota lui; „si” cere „do”, iar „do” e
curcubeul. Fiecare prieten aduce încă un instrument. La fulg muzica tace. Gama coboară când își dau seama, unul câte unul, că fulgul e
în vârf; turnul cade cu ea cu tot, iar din zăpadă se aude urcând la loc: puf, puf, puf.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en turn
  python -m studio.kids_film_turn DIR ro   (doar sunetul, pentru ascultat)"""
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
from .kids_film_brad import clinchet, scart, zurgalai
from .kids_film_cine import atac
from .kids_film_clipit import fuu
from .kids_film_contrarii import alt_glas, glas, tunde, zapada
from .kids_film_oite import puf
from .kids_film_stranut import limita
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import turn as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "nu-lasa-turnul-sa-cada", F.VOCI
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = tuple((k, f) for k, _, f in F.SAY)
GAMA = ("C", "D", "E", "F", "G", "A", "B")  # Blup, mov, albastru, verde, galben, portocaliu, roșu

# ---------------------------------------------------------------- muzica
PZ, UK, MR, XY, GL, CL, AC, TR, BS, MB, TS, HP, ST, TU, CO = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15
PROG = {PZ: 45, UK: 24, MR: 12, XY: 13, GL: 9, CL: 71, AC: 21, TR: 56, BS: 32, MB: 10, TS: 44, HP: 46, ST: 48, TU: 58, CO: 52}
AC_ = {"C": ("C4", "E4", "G4"), "G": ("B3", "D4", "G4"), "F": ("A3", "C4", "F4"), "Dm": ("A3", "D4", "F4"), "G7": ("B3", "F4", "G4"), "Am": ("A3", "C4", "E4")}
PAS = ("G", "C", "F", "C", "Dm", "G7")  # acordul fiecărei note: re, mi, fa, sol, la, si


def music(path: Path):
    """Pozițiile sunt în cadre (12 = o bătaie); bătăile cad pe 4, 16, 28, … ca aterizările."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, (f % N) / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, (f % N) / 12), 9, k, int(min(127, max(1, v))), d))

    def nota(f, i, v=1.0, oct=5, ch=(XY, MR), d=.3): [add(f, c, f"{GAMA[i]}{oct}", (104 if c != MR else 96) * v, d) for c in ch]
    # din zăpadă se aude gama: fiecare „puf”, nota lui; pe Blup cade „do”-ul de sus
    for m, f in enumerate(F.PUF): nota(f, m + 1, .82 + .03 * m, 4, (XY, PZ, MR), .25); drum(f, 36, 96 + 3 * m)
    add(F.CACIULA, XY, "C5", 108, .4); add(F.CACIULA, GL, "C6", 92, .8); add(F.CACIULA, TU, "C2", 100, .4)
    # „Încă o dată!”: doar basul lui Blup, pe vârfuri
    for f, x in ((28, "C3"), (40, "G2"), (52, "C3"), (58, "G2")): add(f, PZ, x, 92, .3); add(f, BS, x, 84, .35, -12 if x != "G2" else 0)
    for f in (34, 46, 58): add(f, PZ, "E4", 60, .15); add(f, PZ, "G4", 60, .15); drum(f, 70, 52, .1)
    # turnul: urcă pe gamă și aterizează pe nota lui; cu fiecare prieten, încă un instrument
    for i, a in enumerate(F.SUS):
        w = AC_[PAS[i]]; p = min(4.0, F.ZBOR[i] / (i + 1.0)); z = a - F.SAR[i]
        for k in range(i + 1): f = a - p * (i + 1 - k); add(f, XY, f"{GAMA[k]}5", 70 + 5 * k + (18 if k == i else 0), .16); add(f, PZ, f"{GAMA[k]}4", 74 + 4 * k, .16)
        nota(a, i + 1, 1.06, 5, (XY, MR, GL), .5); add(a, CL, f"{GAMA[i + 1]}5", 70, .9)
        final = i == 5; beats = 1 if final else 2
        for b in range(beats):
            f = a + 12 * b; add(f, BS, w[0] if not b else w[1], 100, .42, -12); drum(f, 36, 92 if not b else 74)
            if i >= 1: [add(f + 6 + .35 * m, UK, x, 84, .25) for m, x in enumerate(w)]  # ukulele
            if i >= 2: [add(f + 3 * q, MR, x, 62, .16, 12) for q, x in enumerate((w[0], w[2], w[1], w[2])) if q]  # marimba
            if i >= 3: [add(f, AC, x, 50, .9) for x in w]; drum(f + 6, 42, 60); drum(f + 3, 42, 36); drum(f + 9, 42, 40)  # acordeon, cinel
            if i >= 4 and b: drum(f, 38, 84); drum(f, 39, 70)
            if i >= 4: add(f + 6, GL, w[2], 60, .3, 24)
            if i < 3: drum(f + 6, 70, 50, .1)
        if final: [add(a + 6 * q, TR, x, 84, .4) for q, x in enumerate(("G4", "B4", "D5"))]; [drum(a + q, 38, 46 + 5 * j, .1) for j, q in enumerate(np.arange(4, 20, 2.0))]
        del z
    # „si” cere „do”: curcubeul. Harpa urcă, apoi toată formația
    c = F.CURC
    for j in range(15): add(c - 7 + .95 * j, HP, n("C4") + (0, 2, 4, 5, 7, 9, 11)[j % 7] + 12 * (j // 7), 70 + 3 * j, .5)
    a = 208; drum(a, 49, 104, 1.6); drum(a, 36, 118); add(a, TU, "C2", 112, .8); add(a, BS, "C2", 112, .9)
    for x in ("C4", "E4", "G4", "C5"): add(a, TR, x, 88, .9); add(a, AC, x, 62, 1.1); add(a, ST, x, 70, 1.3); add(a, CO, x, 74, 1.3); add(a, UK, x, 92, .8)
    for j, x in enumerate(("C6", "E6", "G6", "C7")): add(a + 1.5 * j, GL, x, 92, .9); add(a + 1.5 * j, XY, x, 80, .3, -12)
    # fulgul: melodia lui, din cutiuța muzicală, pe tonuri întregi (nu știi unde se duce); dedesubt coardele tremură, inima bate
    for f0, up, b0, b1 in ((F.VINE - 1, 0, F.VINE + 6, F.SUFLA[0]), (F.SUFLA[0] + 17, 2, F.SUFLA[0] + 19, F.SUFLA[1])):
        for j, x in enumerate(("E6", "D6", "C6", "A#5")): add(f0 + 4 * j, MB, x, 96 - 6 * j, .9, up)
        m = (b1 - b0) / 12
        for x in ("B3", "F4"): add(b0, TS, x, 58, m * .55, up); add(b0 + (b1 - b0) * .5, TS, x, 78, m * .5, up + 1)
        for f in np.arange(4 + 12 * np.ceil((b0 - 4) / 12), b1 - 2, 12): u = (f - b0) / (b1 - b0); add(f, TU, "B1", 62 + 40 * u, .22, up); add(f + 3, TU, "B1", 46 + 34 * u, .18, up); drum(f, 41, 58 + 46 * u, .3); drum(f + 3, 41, 40 + 40 * u, .3)
        for j in range(6): drum(b1 - 6 + j, 38, 34 + 11 * j, .1)
    # suflarea: harpa zboară cu vântul; apoi un „uf!” vesel până vine fulgul înapoi
    for g, sg in zip(F.SUFLA, (1, -1)):
        for j in range(12): add(g + .6 * j, HP, (n("C5") if sg > 0 else n("C7")) + sg * (0, 2, 4, 7, 9)[j % 5] + sg * 12 * (j // 5), 84 - 3 * j, .4)
        drum(g, 49, 72 if sg > 0 else 96, 1.4)
    a = F.SUFLA[0] + 11; [add(a + d, UK, x, 84, .2) for d in (0, 3) for x in AC_["C"]]; [add(a + d, GL, x, 82, .3, 12) for d, x in ((0, "G5"), (3, "C6"))]; add(a, BS, "C3", 90, .3, -12); add(a + 3, BS, "C3", 96, .3, -12)
    # turnul se leagănă tare: tuba și clarinetul alunecă în stânga și în dreapta
    for j in range(4):
        f = F.SUFLA[1] + 6.5 + 6.5 * j; k = .86 ** j
        for q, x in enumerate(("F#2", "F2", "E2") if j % 2 == 0 else ("C2", "C#2", "D2")): add(f - 2.2 + 1.5 * q, TU, x, 104 * k, .16); add(f - 2.2 + 1.5 * q, CL, x, 82 * k, .16, 24)
    # se liniștesc: muzica se termină frumos, ca și cum filmul ar fi gata
    for f, w, b in ((TIN := F.TIC - 24, "F", "F2"), (F.TIC - 18, "G", "G2"), (F.TIC - 12, "C", "C3")):
        for x in AC_[w]: add(f, ST, x, 56, .5 if w != "C" else .95); add(f, UK, x, 62, .45 if w != "C" else .9)
        add(f, PZ, b, 84, .4)
    for d, x in ((-24, "A5"), (-21, "C6"), (-18, "B5"), (-15, "D6"), (-12, "C6")): add(F.TIC + d, MB, x, 78, .5 if d < -12 else 1.0)
    del TIN
    # „tic”: un singur clopoțel, apoi liniște (doar o pasăre): fulgul stă în vârf și numai copilul știe. Gama coboară pe triolete, cum își dau seama
    add(F.TIC, GL, "C7", 104, 1.0); add(F.TIC, MB, "C7", 90, .8)
    for j in range(6, -1, -1): f = F.domino(j); add(f, PZ, f"{GAMA[j]}4" if j else "C3", 100, .2); add(f, XY, f"{GAMA[j]}5" if j else "C4", 88, .15)
    # se apleacă: ropot; se rupe: gama cade cu ei cu tot
    for j, f in enumerate(np.arange(F.LEAN + 2, F.RUPE, 1.5)): u = (f - F.LEAN) / (F.RUPE - F.LEAN); drum(f, 38, 24 + 70 * u, .1); (j % 2 == 0) and drum(f, 41, 30 + 60 * u, .2)
    for j in range(7): add(F.RUPE + 1.35 * j, XY, f"{GAMA[6 - j]}6", 104 - 3 * j, .12); add(F.RUPE + 1.35 * j, MR, f"{GAMA[6 - j]}5", 100, .12)
    drum(F.RUPE, 49, 88, 1.0); render(E, path, PROG, bpm=120, gain=.62, tail=1.0)


# ---------------------------------------------------------------- sunetele
def vant(dur: float, sus=1.0, seed=1) -> np.ndarray:
    """Suflarea copilului: aer care vine din față, fluieră pe lângă turn și se duce."""
    m = int(S.SR * dur); u = np.arange(m) / m; g = np.random.default_rng(seed); z = g.standard_normal(m); e = np.minimum(1, u / .10) * (1 - u) ** 1.25
    jos = R.trece_banda(z, 180, 900 * sus); mij = R.trece_banda(z, 700 * sus, 2600 * sus); sub = R.trece_banda(z, 2600, 8200); x = jos / np.abs(jos).max() + 1.1 * mij / np.abs(mij).max() * np.sin(np.pi * np.minimum(1, u * 1.35)) + .45 * sub / np.abs(sub).max() * np.exp(-u / .22)
    f = (620 + 520 * np.sin(np.pi * u) ** 1.4 * sus) * (1 + .03 * np.sin(2 * np.pi * 6.5 * u * dur)); x = x * .72 + .16 * np.sin(2 * np.pi * np.cumsum(f) / S.SR) * np.sin(np.pi * u) ** 1.2; return x / np.abs(x).max() * e


def leagana(f0: float, f1: float, dur: float) -> np.ndarray:
    """„Uuu-iii”: turnul se apleacă într-o parte; tonul urcă și coboară cu el."""
    t = np.arange(int(S.SR * dur)) / S.SR; u = t / dur; f = f0 * (f1 / f0) ** np.sin(np.pi * u) * (1 + .018 * np.sin(2 * np.pi * 9 * t)); ph = 2 * np.pi * np.cumsum(f) / S.SR; return (np.sin(ph) + .30 * np.sin(2 * ph) + .14 * np.sin(3 * ph)) * np.sin(np.pi * u) ** .8 * .5


TON = (1.0, 1.0, 1.04, 1.07, 1.10, 1.14, 1.18)  # fiecare prieten vorbește puțin mai subțire decât cel de dedesubt (mai mult de atât, „Mov” se auzea „Moți”)


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        """Ce trece de sfârșit se aude la început: filmul se reia."""
        k = int(round((frame % N) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = R.trece_banda(hihi, 160, 7000); hihi = hihi / np.abs(hihi).max(); whee, wow = (tunde(S.load(P / tracks[k]["audio"]), .03) for k in ("whee", "wow")); whee, wow = whee / np.abs(whee).max(), wow / np.abs(wow).max(); LOC = [.5 + .20 * x / 1.9 for x, _ in F.GROPI]
    m = R.citeste(mu); act = np.convolve(np.abs(m).max(1), np.ones(4410) / 4410, "same") > .02; Mz = np.zeros((L, 2)); put(Mz, m, 0, 10 ** (-19.0 / 20) / (np.sqrt((m[act] ** 2).mean()) + 1e-9))
    # turnul cade: scârțâie, fluieră în jos, țipă de râs, apoi „puf” în zăpadă, unul câte unul
    for j in range(5): put(X, scart(.34, 14 + 4 * j, 30 + 8 * j, (300 + 40 * j, 560, 940), j), F.LEAN + 1 + 3.4 * j, .16 + .05 * j, .46 + .03 * j)
    put(X, S.whistle(700, 1500, .74, 8, 1.6), F.LEAN, .13); put(X, S.whistle(1750, 330, .62, 7, 1.3), F.RUPE, .26); put(X, S.swish(.5, 260, 3000, 3), F.RUPE, .34)
    for i, (d, k) in enumerate(((0, 1.12), (1.5, 1.30), (3, 1.44))): put(X, glas(whee, k, 1.55), F.RUPE + d, .20, (.34, .66, .5)[i])
    for m_, f in enumerate(F.PUF): z = zapada(.5, 3 + m_); put(X, z, f, .52, LOC[m_]); put(X, S.thump(.22), f, .46, LOC[m_]); put(X, S.boing(210 + 34 * m_, .22, .9), f + 1, .12, LOC[m_])
    put(X, S.whistle(1500, 700, .18, 5, 1.0), F.CACIULA - 4, .10); put(X, zapada(.45, 12), F.CACIULA, .60); put(X, puf(4), F.CACIULA + .5, .5)
    for j in range(5): put(X, zurgalai(20 + j, .14), F.SCUTURA + 1.75 * j, .13, .42 + .04 * j); put(X, puf(30 + j), F.SCUTURA + 1.75 * j, .20, .42 + .04 * j)
    for i, (f, k, g, p) in enumerate(((23, 1.42, .16, .30), (26, 1.24, .15, .70), (30, 1.55, .13, .62))): put(X, glas(hihi, k, 1.15), f, g, p)
    # săriturile: din zăpadă, pe lângă turn, pe capul celui de dedesubt; fiecare „boing” e pe nota lui
    for i, (a, b) in enumerate(zip(F.SAR, F.SUS)):
        h = 440 * 2 ** ((n(f"{GAMA[i + 1]}4") - 69) / 12); p = LOC[i]; put(X, S.boing(h * .55, .16, .8), a - 9, .07, p); w = .5 if i else 1.0; put(X, zapada(.34, 40 + i), a, .34 * w, p); put(X, S.boing(h * .6, .30, 1.3), a, .24 * w, p); put(X, S.whistle(h, h * 2.1, (b - a) / FPS * .72, 6, .7), a + 1, .075, p); put(X, S.swish(.30, 400, 3600, 50 + i), a + 1, .10 * w, p)  # cel dinainte încă își spune culoarea
        put(X, S.thump(.20), b, .50); put(X, S.boing(h, .40, .35), b, .30); put(X, poc(h, .08, i), b, .26)
        for q in range(i): put(X, S.boing(h * .8 - 18 * q, .14, .5), b + 1.4 * (q + 1), .055 * .85 ** q)  # valul coboară prin turn
    for j in range(3): put(X, leagana(300 + 20 * j, 420, .28), F.SUS[4] + 3 + 5 * j, .06 * .7 ** j, .62)  # portocaliul nimerește strâmb
    # curcubeul și bucuria
    put(X, fx["sparkle"], F.CURC, .22); [put(X, clinchet(1900 + 260 * j, .30), F.CURC + 2.2 * j, .055, .15 + .10 * j) for j in range(8)]
    for i, (f, k, g, p) in enumerate(((213, 1.30, .10, .40), (216, 1.48, .09, .62))): put(X, glas(hihi, k, 1.2), f, g, p)
    # fulgul: sclipește când apare
    for f, p in ((F.VINE - 2, .12), (F.VINE + 7, .22), (F.VINE + 16, .30), (F.SUFLA[0] + 17, .88), (F.SUFLA[0] + 27, .76)): put(X, clinchet(3100, .4), f, .07, p); put(X, clinchet(4150, .3), f + 1.5, .045, p)
    # copilul suflă: vântul, apoi turnul se leagănă
    for i, (g, per, k) in enumerate(zip(F.SUFLA, (32, 26), (.8, 1.0))):
        put(X, vant(1.05 + .2 * i, 1.0 + .25 * i, 60 + i), g - 1, .74 + .16 * i, (.42, .58)[i]); put(X, fuu(.5, 7 + i), g - 1, .20)
        put(X, S.whistle(900, 2600, .42, 9, .8), g + 2, .06, (.7, .3)[i])
        for j in range(5 if i else 3): f = g + per * (.02 + .5 * j); a = .20 * k * .72 ** j; put(X, leagana(*((250, 390) if j % 2 else (230, 460)), per / 48 * 1.05), f, a, .5 + (.16 if (j + i) % 2 else -.16)); put(X, scart(per / 48, 16, 34, (260, 480, 800), 70 + 5 * i + j), f, a * .8, .5)
    put(X, glas(wow, 1.34, .80), F.SUFLA[1] + 8, .15, .36); put(X, glas(wow, 1.16, .66), F.SUFLA[1] + 12, .15, .62)
    for i, (d, k) in enumerate(((11, 1.36), (13, 1.2))): put(X, glas(hihi, k, 1.2), F.SUFLA[0] + d, .13, (.4, .6)[i])
    # răsuflă ușurați; fulgul se așază: „tic”; o pasăre, cât nimeni nu bagă de seamă
    for j in range(4): put(X, glas(fuu(.62, 90 + j), 1.0 - .07 * j), F.TIC - 14 + 1.6 * j, .13, .40 + .07 * j)
    put(X, clinchet(3520, .9), F.TIC, .30); put(X, clinchet(5280, .6), F.TIC + .6, .14); [put(X, pasare(q), F.TIC + d, g, .85) for q, d, g in ((3, -6, .035), (5, 5, .075))]
    for j in range(6, -1, -1): put(X, S.bloop(380 + 46 * j, 760 + 90 * j, .07), F.domino(j), .15, .5)  # ochii se deschid pe rând

    # vocile
    G = dict(rainbow=1.04, sufla1=1.12, sufla2=1.10, oops=1.08, purple=1.15)
    for (k, cine, f) in F.SAY:
        x = S.load(P / tracks[k]["audio"]); culoare = 1 <= cine <= 6
        if culoare: x = alt_glas(x, tracks[k], lang, TON[cine], F.RITM.get((k, lang), 1.0), True)
        y = x if not culoare else atac(x, 1.5); y = y / (np.sqrt((y[np.abs(y) > .15 * np.abs(y).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b); put(V, y, f, G.get(k, 1.0), .5 if cine in (0, F.TOTI) else .5 + .5 * (LOC[cine - 1] - .5))
        if cine == F.TOTI:  # toți odată: glasul lui Blup rămâne în față, prietenii îl însoțesc
            for q, (t, d, p) in enumerate(((1.20, .30, .30), (1.36, .55, .70), (1.12, .85, .5))): z = alt_glas(x, tracks[k], lang, t); z = z / (np.sqrt((z[np.abs(z) > .15 * np.abs(z).max()] ** 2).mean()) + 1e-9); put(V, z, f + d, (.34, .28, .24)[q], p)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .010).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .74
    for k, cine, f in F.SAY:  # numele culorii e lecția: muzica și efectele coboară și mai mult sub el
        if 1 <= cine <= 6: a, b = int((f - 1) / FPS * S.SR), int((f + 19) / FPS * S.SR); e[a:b] = np.minimum(.84, e[a:b] * 1.14)
    Mz *= 1 - e; X *= 1 - 1.05 * e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return {f"{k} {f}": B.clear(parts, tracks, {k: f})[k] for k, f in SAY}


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); p = mix(tr, lg, None, o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"); print(lg, clear(p, tr))
