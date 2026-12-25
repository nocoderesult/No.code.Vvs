"""„Cioc-cioc! Cine e?” (blender/usa.py): vocile, muzica și sunetele. Fiecare musafir are ciocănitul lui (pisica: lemn, repede; iepurașul: iute și
subțire; cel mic: abia se aude; elefantul: BUM) și instrumentul lui (clarinet, xilofon, piculină cu celestă, trombon cu tubă). Cât întreabă Blup
și cât se gândește copilul, muzica stă pe vârfuri: doar un ceas de lemn. La final întrebarea rămâne în aer și se rezolvă la primul ciocănit.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en usa
  python -m studio.kids_film_usa DIR ro   (doar sunetul, pentru ascultat)"""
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
from .kids_film_ascuns import pasare
from .kids_film_brad import scart
from .kids_film_cada import chit
from .kids_film_cine import atac
from .kids_film_clipit import cauciuc, poc_mare
from .kids_film_contrarii import alt_glas, glas, tunde, zapada
from .kids_film_oite import puf
from .kids_film_pat import rasuflare
from .kids_film_stranut import limita
from .kids_film_trezi import lemn
from .kids_film_zid import pleosc_sticla, ventuza
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import usa as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "cine-e-la-usa", F.VOCI
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = tuple((k, f) for k, _, f in F.SAY)
CLIPIRI = (0,)  # ultimul cadru se leagă de primul printr-o tăietură, pe ciocănit
P_, I_, M_, E_, B_ = F.PISICA, F.IEPURE, F.MIC, F.ELEF, F.BLUP

# ---------------------------------------------------------------- muzica
PZ, UK, MR, XY, GL, CE, PC, CL, TB, BS, TS, HP, ST, TU, FG, TM = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16
PROG = {PZ: 45, UK: 24, MR: 12, XY: 13, GL: 9, CE: 8, PC: 72, CL: 71, TB: 57, BS: 32, TS: 44, HP: 46, ST: 48, TU: 58, FG: 70}
AC_ = {"C": ("C4", "E4", "G4"), "F": ("C4", "F4", "A4"), "G": ("B3", "D4", "G4"), "Am": ("C4", "E4", "A4"), "Dm": ("D4", "F4", "A4"), "G7": ("B3", "F4", "G4")}
BAS = {"C": "C3", "F": "F2", "G": "G2", "Am": "A2", "Dm": "D3", "G7": "G2"}


def music(path: Path):
    """Pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, (f % N) / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, (f % N) / 12), 9, k, int(min(127, max(1, v))), d))

    def pas(f, ac, v=1.0):
        """O bătaie: basul jos, acordul pe contratimp, degete care pocnesc."""
        add(f, BS, BAS[ac], 96 * v, .42)
        for m, x in enumerate(AC_[ac]): add(f + 6 + .35 * m, UK, x, 82 * v, .26)
        drum(f, 36, 84 * v); drum(f + 6, 39, 52 * v); drum(f + 3, 42, 32 * v); drum(f + 9, 42, 38 * v)

    def ceas(a, b, x=("C3", "G3"), v=1.0):
        """Copilul se gândește: ceas de lemn, coarde ciupite pe vârfuri."""
        for j, f in enumerate(range(a, b, 6)): drum(f, 76 if j % 2 == 0 else 77, 56 * v, .1); add(f, PZ, x[j % len(x)], 66 * v, .2)

    def raspuns(f, ac="C", v=1.0):
        for j, x in enumerate(AC_[ac]): add(f + 1.1 * j, GL, x, 88 * v, .9, 12); add(f + 1.1 * j, XY, x, 86 * v, .4, 12); add(f, ST, x, 60 * v, .7)
        add(f, BS, BAS[ac], 104 * v, .5); drum(f, 36, 96 * v); drum(f, 49, 40 * v, .8)
    # ciocănitul pisicii; întrebarea stă pe un fir de coarde
    for x in ("C3", "G3"): add(0, PZ, x, 100, .3)
    for x in ("B3", "F4"): add(11, TS, x, 46, 1.0)
    ceas(24, 44, ("C3", "D#3", "G3", "D#3"))
    # PISICA: clarinetul merge pe vârfuri
    raspuns(F.PIS); pas(48, "C"); pas(60, "Am"); pas(72, "Dm", .8)
    for f, x, d in ((49, "G4", .4), (54, "G#4", .2), (57, "A4", .4), (62, "C5", .4), (66, "D#5", .2), (68, "E5", .5), (77, "D5", .3)): add(f, CL, x, 84, d); add(f, MR, x, 62, .2)
    # IEPURAȘUL
    for j in range(3): add(78 + 2 * j, XY, n("G4") + 2 * j, 70 + 6 * j, .15)
    for x in ("B3", "F4"): add(95, TS, x, 46, 1.0)
    ceas(108, 122, ("D3", "F3", "A3"))
    raspuns(F.IEP, "F"); pas(126, "F"); pas(138, "C"); pas(150, "G", .8)
    for f, x in ((126, "C5"), (128, "F5"), (130, "A5"), (134, "F5"), (136, "C6"), (139, "E5"), (141, "G5"), (143, "C6"), (147, "G5"), (150, "D5"), (152, "G5"), (154, "B5")): add(f, XY, x, 88, .15); add(f, PZ, x, 78, .15, -12)
    # CEL MIC: în geam nu e nimeni
    for x in ("B3", "F4"): add(169, TS, x, 42, 1.0)
    ceas(184, 190, ("E3", "B2"))
    for f, x, d in ((190, "C3", .3), (195, "B2", .3), (200, "A#2", .3), (205, "A2", .8)): add(f, FG, x, 88, d); add(f, PZ, x, 70, .2, 12)
    for j, x in enumerate(("E6", "G6", "C7")): add(F.EU + 1.6 * j, PC, x, 72, .25, -12); add(F.EU + 1.6 * j, CE, x, 92, .7)
    pas(216, "C", .9); pas(228, "F", .9)
    for f, x in ((220, "C6"), (222, "E6"), (224, "G6"), (226, "A6"), (228, "C7"), (231, "A6"), (234, "F6")): add(f, PC, x, 62, .15, -12); add(f, CE, x, 88, .4); add(f, MR, x, 70, .2, -24)
    # ELEFANTUL: fiecare BUM, cu o treaptă mai sus și mai tare
    for q, f in enumerate(F.BATE[E_]):
        for x in ("C2", "G2"): add(f, TU, n(x) + q, 100 + 10 * q, .6); add(f, TB, n(x) + 12 + q, 78 + 10 * q, .4)
        add(f, ST, n("C3") + q, 66 + 10 * q, .8); drum(f, 36, 100 + 12 * q); drum(f, 41, 92 + 14 * q); drum(f, 49, 36 + 16 * q, .8)
        for j in range(4): add(f + 4 + 2 * j, TS, n("D#4") + q + (j % 2), 40 + 6 * q, .16)
    for x in ("C#4", "G4", "A#4"): add(269, TS, x, 48, 2.4)
    ceas(282, 298, ("C#2", "G2"), 1.05)
    raspuns(F.ELE, "C", 1.1)
    for f, x, d in ((299, "C3", .2), (302, "C3", .2), (305, "E3", .25), (308, "G3", .6)): add(f, TB, x, 98, d); add(f, TU, x, 104, d, -12)
    pas(306, "C", .9)
    # se înțepenește: împinge o dată, împinge a doua oară…
    for a, b, u in ((315, 322, 0), (325, F.POC, 3)):
        for j in range(int(b - a)): add(a + j, TS, n("G3") + u + j, 52 + 6 * j, .10); drum(a + j, 38, 18 + 7 * j, .08)
        add(a, TU, n("C2") + u, 98, .5); add(a, FG, n("C3") + u, 86, .5)
    for x in ("G3", "B3", "D4", "F4"): add(F.POC, TB, x, 88, .35); add(F.POC, ST, x, 82, .5)
    drum(F.POC, 49, 74, .9); drum(F.POC, 36, 112)
    for x in ("C2", "G2", "C3"): add(F.BUF, TU, x, 122, .8); add(F.BUF, TB, x, 104, .5)
    drum(F.BUF, 36, 124); drum(F.BUF, 41, 118); drum(F.BUF, 57, 88, 1.4)
    # Blup zboară afară: harpa urcă și coboară cu el
    G_ = [n("C4") + 12 * (j // 7) + (0, 2, 4, 5, 7, 9, 11)[j % 7] for j in range(15)]
    for j, x in enumerate(G_): add(F.IESE + .62 * j, HP, x, 84, .4)
    for j, x in enumerate(G_[::-1]): add(F.IESE + 9.6 + .62 * j, HP, x, 74 - j, .4)
    add(F.AFARA, TU, "C2", 84, .4); add(F.INCH[3] + 8, PZ, "G4", 84, .15); add(F.INCH[3] + 8, PZ, "C4", 84, .15)
    # liniște: se așază comod
    for f, ac in ((380, ("F3", "C4", "E4", "A4")), (388, ("C3", "G3", "E4", "G4"))):
        for j, x in enumerate(ac): add(f + .7 * j, CE, x, 74, .9, 12); add(f + .7 * j, MR, x, 66, .8)
    # din nou ciocănitul; toți întreabă; răspunde numai copilul
    for x in ("G2", "D3"): add(396, PZ, x, 92, .3)
    for x in ("B3", "F4"): add(410, TS, x, 48, 1.1)
    for j, f in enumerate(range(426, 480, 6)):
        drum(f, 76 if j % 2 == 0 else 77, 50 + 2.5 * j, .1); add(f, PZ, ("G2", "B2", "D3", "F3")[j % 4], 66 + 3 * j, .2)
        if j % 2: add(f, UK, "F4", 50 + 2 * j, .2); add(f + .4, UK, "B4", 50 + 2 * j, .2)
    for j, x in enumerate(("G4", "B4", "D5", "F5", "G5", "B5")): add(462 + 3 * j, PZ, x, 70 + 6 * j, .15); add(462 + 3 * j, XY, x, 58 + 6 * j, .15)
    render(E, path, PROG, bpm=120, gain=.62, tail=1.0)


# ---------------------------------------------------------------- sunetele
def tromba(dur=.62, f0=300.0, seed=1) -> np.ndarray:
    """Elefantul: o trâmbiță de jucărie, răgușită, care urcă și tremură."""
    t = np.arange(int(S.SR * dur)) / S.SR; u = t / dur; r = np.random.default_rng(seed); f = f0 * (1 + .85 * np.minimum(1, u / .30) ** .8 - .30 * np.clip((u - .72) / .28, 0, 1)) * (1 + .022 * np.sin(2 * np.pi * 27 * t)); ph = 2 * np.pi * np.cumsum(f) / S.SR
    x = np.tanh(2.4 * (np.sin(ph) + .55 * np.sin(2 * ph + .5) + .34 * np.sin(3 * ph + 1.1))) + .16 * r.standard_normal(len(t)); y = R.trece_banda(x, 420, 3400) + .5 * R.trece_banda(x, 180, 420); return y / np.abs(y).max() * np.minimum(1, t / .025) * np.minimum(1, (dur - t) / .12) * (.8 + .2 * np.sin(2 * np.pi * 27 * t))


def bubuit(mare: float, seed: int) -> np.ndarray:
    """Pasul elefantului: o lovitură rotundă, apoi geamul care zuruie."""
    m = int(.9 * S.SR); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); f = 46 + 90 * np.exp(-t / .045); x = np.sin(2 * np.pi * np.cumsum(f) / S.SR) * np.exp(-t / .17) * 1.25 + .5 * R.trece_banda(r.standard_normal(m), 90, 700) / 1.0 * np.exp(-t / .05)
    z = R.trece_banda(r.standard_normal(m), 1900, 5200) * (np.sin(2 * np.pi * 31 * t) > .35) * np.exp(-t / .16) * (t > .03); return np.tanh(1.3 * x) * .9 * mare + .16 * mare * z


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        """Ce trece de sfârșit se aude la început: filmul se reia."""
        k = int(round((frame % N) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0
    fx = {"pop": S.load(P / "sfx/pop.wav")}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = R.trece_banda(hihi, 160, 7000); hihi = hihi / np.abs(hihi).max(); whee = tunde(S.load(P / "kids" / "v" / "ro" / "c_whee.mp3"), .03); whee = whee / np.abs(whee).max()
    m = R.citeste(mu); act = np.convolve(np.abs(m).max(1), np.ones(4410) / 4410, "same") > .02; Mz = np.zeros((L, 2)); put(Mz, m, 0, 10 ** (-19.0 / 20) / (np.sqrt((m[act] ** 2).mean()) + 1e-9))

    def hop(f, ton=230, p=.5, g=1.0): put(X, S.boing(ton, .24, 1.1), f, .20 * g, p); put(X, S.swish(.22, 400, 3200, int(ton) % 9 + 1), f, .10 * g, p)

    def jos(f, g=1.0, p=.5, ton=260): put(X, S.thump(.20), f, .40 * g, p); put(X, S.boing(ton, .26, .6), f, .18 * g, p)

    def deschide(f, k=1.0):
        put(X, cauciuc(.30, 180, 420, int(f) % 7), f - 7, .10 * k, .42); put(X, C.clic(), f, .40 * k, .62); put(X, scart(.36, 26, 84, (380, 720, 1240), int(f) % 5 + 1), f + 1, .17 * k, .66); put(X, S.swish(.4, 300, 2600, 11), f + 2, .10 * k, .62)

    def inchide(f, k=1.0): put(X, scart(.26, 80, 30, (380, 720, 1240), int(f) % 5 + 2), f + 1, .10 * k, .64); put(X, C.clic(), f + 8, .27 * k, .60); put(X, S.thump(.14), f + 8, .36 * k, .60); put(X, lemn(330, 3), f + 8, .26 * k, .60)
    # cine cum bate la ușă
    for b in F.BATE[P_]: put(X, lemn(560, 1 + b), b, .62, .60); put(X, S.thump(.10), b, .30, .60)
    for b in F.BATE[I_]: put(X, lemn(820, 1 + b), b, .50, .60); put(X, S.thump(.08), b, .18, .60)
    for b in F.BATE[M_]: put(X, lemn(1650, 1 + b), b, .20, .60)
    for q, b in enumerate(F.BATE[E_]): put(X, bubuit((.62, .78, .95)[q], 5 + q), b, .80, .58); put(X, S.clack(np.random.default_rng(q), 1.2), b + 1, .10, .70)
    for b in F.BATE[B_]: put(X, lemn(500, 1 + b), b, .58, .60); put(X, S.thump(.10), b, .28, .60)
    # Blup tresare
    put(X, S.bloop(300, 900, .12), 1, .13, .3); put(X, S.boing(210, .3, 1.0), 6, .14, .32); put(X, S.boing(250, .2, .9), F.BATE[I_][0], .10, .32)
    for q, b in enumerate(F.BATE[E_]): [put(X, S.boing((210, 300, 340)[i], .22, 1.0), b + 1.5 + i, .07 + .02 * q, (.3, .48, .72)[i]) for i in range(3)]; put(X, S.thump(.14), b + 9, .16 + .04 * q, .5)
    # musafirii intră
    for f in F.DESCH: deschide(f)
    for f in F.INCH: inchide(f, 1.0 if f != F.INCH[2] else .8)
    (a, b, *_), (a2, b2, *_) = F.SARI[P_][:2]; hop(a, 260, .62); jos(b, .7, .56, 300); hop(a2, 270, .52); jos(b2, .9, .47, 290)
    (a, b, *_), (a2, b2, *_) = F.SARI[I_][:2]; hop(a, 330, .64); put(X, S.whistle(700, 1500, .22, 0, .8), a, .05, .64); jos(b, .7, .62, 380); hop(a2, 350, .62); put(X, S.whistle(800, 1700, .26, 0, .8), a2, .05, .66); jos(b2, .9, .70, 360); put(X, glas(hihi, 1.35, 1.1), b2 + 1, .09, .70)
    for j in range(2): put(X, S.boing(420, .16, 1.0), 78 + 3.2 * j, .10, .66)
    # cel mic sare afară, să ajungă la geam; apoi pe capul lui Blup
    for j, f in enumerate((174, 184)): put(X, S.boing(520, .20, 1.2), f, .13, .58); put(X, S.bloop(700, 1500, .08), f + 4, .06, .58); put(X, S.thump(.08), f + 8, .10, .58)
    put(X, R.trece_banda(np.random.default_rng(3).standard_normal(int(.8 * S.SR)), 300, 1100) * np.hanning(int(.8 * S.SR)) / 3, 201, .10, .62)  # vântul de afară
    (a, b, *_), (a2, b2, *_) = F.SARI[M_][:2]; put(X, S.whistle(700, 2300, .42, 8, .8), a, .10, .5); put(X, glas(whee, 1.50, 1.3), a + 1, .09, .45); put(X, fx["pop"], b, .22, .32); put(X, S.boing(430, .24, .7), b, .16, .32); put(X, glas(hihi, 1.45, 1.1), b + 2, .10, .32)
    # elefantul se înțepenește: tocul scârțâie, jeleul se freacă, POC!
    put(X, cauciuc(.34, 120, 170, 2), 311, .16, .60); put(X, S.thump(.24), 313, .40, .60)
    for f, d, g in ((315, .30, .8), (325, .40, 1.0)): put(X, cauciuc(d, 130, 330, 5), f, .20 * g, .58); put(X, scart(d, 16, 46, (240, 460, 900), 4), f, .20 * g, .64); put(X, rasuflare(d, 3, .8), f, .10 * g, .58)
    put(X, poc_mare(3), F.POC, .62, .56); put(X, fx["pop"], F.POC, .30, .56); put(X, tromba(.42, 270, 2), F.POC + 1, .15, .5); put(X, S.swish(.4, 200, 2400, 7), F.POC, .24, .5)
    put(X, bubuit(1.1, 9), F.BUF, .85); put(X, S.boing(95, .6, 1.0), F.BUF, .36); put(X, S.clack(np.random.default_rng(9), 1.4), F.BUF + 1, .12, .7)
    for i, (f, k, p) in enumerate(((F.BUF + 2, 280, .3), (F.BUF + 3, 350, .72))): put(X, S.boing(k, .24, 1.1), f, .11, p); put(X, S.thump(.14), F.BUF + 10 + i, .24, p)
    # Blup țâșnește afară ca un săpun
    put(X, cauciuc(.14, 220, 700, 8), F.IESE - 3, .18, .3); put(X, ventuza(), F.IESE - .5, .30, .3); put(X, S.whistle(420, 2100, .40, 9, .7), F.IESE, .16, .42); put(X, S.whistle(2100, 520, .40, 9, 1.2), F.IESE + 9.5, .13, .60); put(X, glas(whee, 1.0, 1.15), F.IESE + 1, .20, .48)
    put(X, S.boing(430, .24, 1.0), F.BUF + 4, .09, .3); put(X, S.bloop(900, 420, .16), 352, .07, .36); put(X, S.boing(440, .22, .6), 358, .12, .40)
    put(X, puf(4), F.AFARA, .50, .60); put(X, zapada(.6, 6), F.AFARA, .40, .60); put(X, S.thump(.22), F.AFARA, .30, .60); put(X, zapada(.3, 8), F.AFARA + 5, .14, .62)
    # se așază: oftează fiecare pe tonul lui
    for f, k, g, p in ((381, .74, .16, .5), (383, 1.15, .10, .32), (384.5, 1.30, .09, .70), (386, 1.7, .06, .45)): put(X, rasuflare(.42, int(f), k), f, g, p)
    put(X, S.boing(150, .4, .4), 379, .10)
    # Blup la geam: sare, face cu mâna, își lipește fața, alunecă scârțâind
    for f in (411, 421): put(X, S.boing(230, .20, 1.0), f, .08, .60); put(X, S.thump(.10), f + 9, .12, .60)
    put(X, pleosc_sticla(2), F.FATA, .34, .60); put(X, chit(1.15), F.FATA + 6, .10, .60)
    for f, a, b, d in ((446, 1500, 1180, .30), (455, 1320, 1010, .28), (464, 1180, 860, .34)): put(X, cauciuc(d, a, b, int(f)), f, .055, .60)
    put(X, pasare(2), 389, .03, .82)
    put(X, S.bloop(620, 1700, .11), F.VEDE + 3, .11, .42)  # cel mic îl vede pe Blup și îl arată
    for q, a in enumerate((F.VEDE + 13, F.VEDE + 21)): put(X, S.boing(500 + 60 * q, .20, 1.1), a, .11, .42); put(X, S.thump(.08), a + 7, .10, .42)

    # vocile
    G = dict(miau=1.0, eu=1.08, nimeni=1.04)
    for k, cine, f in F.SAY:
        x = S.load(P / tracks[k]["audio"])
        if cine == M_: x = alt_glas(x, tracks[k], lang, 1.14, 1.0, True)
        y = x if cine == B_ else atac(x, 1.5); y = y / (np.sqrt((y[np.abs(y) > .15 * np.abs(y).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b)
        if cine != F.TOTI: put(V, y, f, G.get(k, 1.0)); continue
        for q, (t, d, p, g) in enumerate(((1.06, 0, .36, .95), (1.24, .35, .70, .42), (.74, .20, .5, .40), (1.42, .60, .44, .26))): z = alt_glas(x, tracks[k], lang, t); z = z / (np.sqrt((z[np.abs(z) > .15 * np.abs(z).max()] ** 2).mean()) + 1e-9); put(V, z, f + d, g, p)  # toți deodată: pisica, iepurașul, elefantul, cel mic
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .010).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .76
    Mz *= 1 - e; X *= 1 - 1.05 * e; S.save(out, limita(Mz + X + V, .86)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return {f"{k} {f}": B.clear(parts, tracks, {k: f})[k] for k, f in SAY}


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); p = mix(tr, lg, None, o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"); print({k: round(v, 1) for k, v in clear(p, tr).items()})
