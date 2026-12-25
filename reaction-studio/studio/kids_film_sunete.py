"""„Pisica face… MUUU?!” (blender/sunete.py): vocile, muzica și sunetele. Muzica e o horă de fermă (banjo, contrabas, vioară, fluierat) care se oprește
de fiecare dată când iese glasul greșit: în liniște se aude tot hazul. Cât ascultă toți și răspunde copilul, bat doar două bețe de lemn. Cu fiecare
animal hora urcă un ton și ține mai mult. Mugetul e făcut din note (coarde vocale + gură care se deschide), la fel în ambele limbi.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en sunete
  python -m studio.kids_film_sunete DIR ro   (doar sunetul, pentru ascultat)"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_film_amestec as A
from . import kids_film_brad as B
from . import kids_film_cadou as C
from . import kids_film_make as K
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_film_cine import atac
from .kids_film_clipit import cauciuc
from .kids_film_contrarii import alt_glas, glas, glas_curat, tunde
from .kids_film_oite import puf
from .kids_film_pat import rasuflare
from .kids_film_stranut import limita
from .kids_film_trezi import lemn
from .kids_film_turn import vant
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import sunete as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "pisica-face-muu", ("tracks", *F.VOCI)
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = tuple((k, f) for k, _, f in F.SAY)
CLIPIRI = ()
BLUP, MIC, PISICA, CAINE, VACA = range(5)
LOC = (.46, .46, .80, .20, .74)  # de unde vine glasul fiecăruia, stânga–dreapta

# ---------------------------------------------------------------- muzica
BJ, GT, FD, BS, TU, TM, WH, GL, XY, PZ, TS, ST, CE = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13
PROG = {BJ: 105, GT: 25, FD: 110, BS: 32, TU: 58, TM: 59, WH: 78, GL: 9, XY: 13, PZ: 45, TS: 44, ST: 48, CE: 8}


def music(path: Path):
    """Pozițiile sunt în cadre (12 = o bătaie). Tonalitatea e „u” semitonuri peste Sol: cu fiecare animal urcă."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, (f % N) / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, (f % N) / 12), 9, k, int(min(127, max(1, v))), d))
    AC = {"G": ("G3", "B3", "D4", "G4"), "C": ("G3", "C4", "E4", "G4"), "D": ("A3", "D4", "F#4", "A4")}; BA = {"G": ("G2", "D2"), "C": ("C3", "G2"), "D": ("D3", "A2")}; ROL = (0, 2, 1, 3, 2, 1, 3, 2)

    def rol(a, b, ac, u=0, v=1.0):
        """Banjo: note iuți, câte patru pe bătaie."""
        for j, f in enumerate(np.arange(a, b, 3.0)): add(f, BJ, AC[ac][ROL[j % 8]], (92 if j % 4 == 0 else 68) * v, .22, u)

    def pas(f, ac, u=0, v=1.0, plin=True):
        """O bătaie: basul jos, chitara și palmele pe contratimp."""
        add(f, BS, BA[ac][int(f // 12) % 2], 104 * v, .42, u); drum(f, 36, 88 * v)
        for m, x in enumerate(AC[ac][1:]): add(f + 6 + .3 * m, GT, x, 76 * v, .2, u)
        if plin: drum(f + 6, 39, 62 * v); drum(f + 6, 38, 34 * v); drum(f + 3, 42, 34 * v); drum(f + 9, 42, 40 * v)

    def hora(f0, note, u=0, v=1.0, fl=False):
        """Vioara (și fluieratul) peste banjo: (cadrul, nota, cât ține)."""
        for f, x, d in note:
            add(f0 + f, FD, x, 92 * v, d, u); add(f0 + f, FD, n(x) - 5 if d > .3 else n(x) - 12, 58 * v, d, u)
            if fl: add(f0 + f, WH, x, 66 * v, d, u + 12)

    def vers(f0, u):
        """„Pisica face…”: banjoul pe vârfuri, apoi se oprește brusc."""
        rol(f0, f0 + 21, "G", u, .72); add(f0, BS, "G2", 100, .4, u); add(f0 + 12, BS, "D2", 92, .35, u); drum(f0, 36, 92); drum(f0 + 12, 36, 74); drum(f0 + 6, 42, 36); drum(f0 + 18, 42, 40)
        for x in ("G3", "D4"): add(f0, PZ, x, 84, .3, u)

    def nani(f0, u, jos=False):
        """S-a încurcat: trompeta cu surdină râde pe înfundate, în jos."""
        for f, x, d in ((0, "D4", .30), (4.5, "C#4", .30), (9, "C4" if jos else "A#3", .5)): add(f0 + f, TM, x, 88, d, u); add(f0 + f, TU, x, 74, d, u - 24)

    def lovit(f, u, v=1.0):
        """„NU!”"""
        for x in ("G2", "D3", "G3"): add(f, PZ, x, 108 * v, .2, u)
        for x in ("G3", "C#4", "F4"): add(f, ST, x, 74 * v, .25, u)
        drum(f, 36, 100 * v); drum(f, 39, 70 * v)

    def asculta(a, b, u, v=1.0):
        """Răspunde copilul: două bețe de lemn și contrabasul ciupit, tot mai aproape."""
        for j, f in enumerate(range(a, b, 4)): drum(f, 76 if j % 2 == 0 else 77, (52 + 3 * j) * v, .1); add(f, PZ, ("G2", "D3")[j % 2], (60 + 4 * j) * v, .18, u)

    def bravo(f, u, v=1.0):
        for j, x in enumerate(("G4", "B4", "D5", "G5")): add(f + 1.0 * j, GL, x, 88 * v, .8, u + 12); add(f + 1.0 * j, XY, x, 88 * v, .3, u + 12)
        add(f, BS, "G2", 108 * v, .5, u); drum(f, 36, 100 * v); drum(f, 49, 44 * v, .8)
    a1, a2, a3 = F.ZICE; g1, g2, g3 = F.GRESIT; o1, o2, o3 = F.OPRIT; n1, n2, n3 = F.NU; h1, h2, h3 = F.ASC; b1, b2, b3 = F.BUN
    # PISICA (Sol)
    vers(a1, 0); nani(o1 + 3, 0); lovit(n1, 0); asculta(h1 + 1, b1 - 1, 0); bravo(b1, 0); rol(90, 108, "G", 0, .95); pas(90, "G"); pas(99, "D", 0, .9, False)
    hora(90, ((0, "D5", .2), (3, "E5", .2), (6, "G5", .3), (9, "F#5", .2), (12, "E5", .2), (15, "F#5", .2)))
    # CÂINELE (La)
    vers(a2, 2); drum(F.SARE, 49, 40, .6); [add(F.SARE + 1.2 * j, XY, n("G4") + 2 * j, 70 + 3 * j, .1, 2) for j in range(8)]; nani(o2 + 3, 2); lovit(n2, 2); asculta(h2 + 1, b2 - 1, 2)
    for h in F.HAM: [add(h, ch, x, v, .3, 2) for ch, x, v in ((TU, "G2", 112), (BS, "G2", 112), (ST, "G3", 78), (ST, "D4", 78))]; drum(h, 36, 116); drum(h, 49, 56, .6)
    bravo(197, 2, .8); rol(199, 216, "C", 2); pas(198, "C", 2); pas(207, "D", 2, 1, False)
    hora(198, ((0, "E5", .2), (3, "G5", .2), (6, "A5", .3), (9, "F#5", .2), (12, "A5", .2), (15, "B5", .2)), 2, 1.0, True)
    # VACA (Si bemol), apoi furtuna
    vers(a3, 3); nani(o3 + 3, 3, True); lovit(n3, 3, 1.1)
    for j, f in enumerate(range(h3, b3 - 1, 2)): add(f, TS, n("G3") + j, 46 + 7 * j, .14, 3); drum(f, 38, 22 + 9 * j, .1)
    asculta(h3 + 1, b3 - 2, 3, 1.05)
    for x in ("G1", "G2", "D3"): add(b3, TU, x, 118, 1.4, 3); add(b3, ST, n(x) + 24, 72, 2.4, 3)
    drum(b3, 49, 78, 1.4); drum(b3, 36, 124); [drum(b3 + 2 * j, 41 if j % 2 else 43, 64 + (j % 4) * 6, .15) for j in range(1, 17)]
    # cel mic coboară cu pălăria
    for j, x in enumerate(("G6", "F#6", "E6", "D6", "C6", "B5", "A5", "G5")): add(F.VINE + 2.6 * j, WH, x, 74, .22, 5 - 12); add(F.VINE + 2.6 * j, CE, x, 78, .3, 5 - 12)
    add(F.CADE, TU, "C2", 96, .3, 5); add(F.CADE, PZ, "C3", 100, .2, 5)
    # „Și Blup?”: vârfuri, apoi se umflă, tot mai sus
    for f, x in ((351, "G2"), (354, "D3"), (357, "G2")): add(f, PZ, x, 78, .15, 5)
    for q, f in enumerate(F.PUF):
        for x in ("G2", "D3"): add(f, TU, x, 80 + 12 * q, .4, 5 + 2 * q)
        for j in range(5): add(f + 2 * j, TS, n("D4") + 2 * q + (j % 2), 40 + 8 * q + 3 * j, .14, 5); drum(f + 2 * j, 38, 16 + 10 * q + 3 * j, .1)
    # bula urcă: celestă, apoi POC
    for j, x in enumerate(("G4", "B4", "D5", "F#5", "A5", "B5", "D6")): add(F.BLP + 8 + 2.2 * j, CE, x, 62 + 3 * j, .5, 5)
    # toți râd: hora întreagă
    for j, (f, ac) in enumerate(((F.RAD, "C"), (F.RAD + 12, "D"))): pas(f, ac, 7); rol(f, f + 12, ac, 7)
    drum(F.RAD, 49, 62, .8); hora(F.RAD, ((0, "E5", .3), (4, "G5", .15), (6, "E5", .2), (9, "C5", .2), (12, "D5", .2), (15, "F#5", .2), (18, "A5", .3), (23, "D5", .35)), 7, 1.05, True)
    # iar MUUU, se ascund, și înapoi în Sol
    for j, x in enumerate(("D5", "C5", "B4", "A4", "G4", "F#4")): add(F.FUGE + 1 + 3 * j, BJ, x, 78 + 3 * j, .2); add(F.FUGE + 1 + 3 * j, PZ, x, 62 + 3 * j, .15, -12)
    drum(474, 38, 50); drum(477, 38, 66)
    render(E, path, PROG, bpm=120, gain=.62, tail=.9)


# ---------------------------------------------------------------- glasurile
def _ne(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def muu(dur=1.4, f0=112.0, seed=1, urca=.50) -> np.ndarray:
    """Mugetul: „mmm” cu gura închisă, apoi „uuu” larg, care urcă și cade. Se aude și într-un telefon: formanții stau peste 400 Hz."""
    t = np.arange(int(S.SR * dur)) / S.SR; u = t / dur; r = np.random.default_rng(seed); z = np.interp(t, np.arange(0, dur + .1, .035), r.standard_normal(len(np.arange(0, dur + .1, .035))))
    f = f0 * (.84 + urca * _ne(u / .30) - .46 * _ne((u - .60) / .40)) * (1 + .009 * np.sin(2 * np.pi * 5.4 * t) + .010 * z); ph = 2 * np.pi * np.cumsum(f) / S.SR; x = sum(np.sin(k * ph + .7 * k) / k ** .85 for k in range(1, 26)); x = x * (1 + .30 * np.sin(ph / 2) * (1 - _ne(u / .4))) + .10 * r.standard_normal(len(t))
    g = _ne((t - .05) / .15) * (1 - _ne((u - .84) / .16)); inchis = R.trece_banda(x, 90, 360); larg = R.trece_banda(x, 100, 460) + .95 * R.trece_banda(x, 480, 980) + .30 * R.trece_banda(x, 1900, 2900); y = inchis * (1 - g) + larg * g; y = np.tanh(1.9 * y / np.abs(y).max())
    return y * np.minimum(1, t / .035) * np.clip((dur - t) / min(.22, dur * .28), 0, 1)


def latrat(seed=1, ton=1.0) -> np.ndarray:
    """Pieptul unui câine: o lovitură de glas, scurtă și groasă, pusă sub „Ham!”."""
    m = int(.24 * S.SR); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); f = 210 * ton * (1 + .9 * np.exp(-((t - .035) / .035) ** 2) - .3 * t / .24); ph = 2 * np.pi * np.cumsum(f) / S.SR; x = sum(np.sin(k * ph) / k ** .7 for k in range(1, 18)) + .7 * r.standard_normal(m)
    y = R.trece_banda(x, 160, 700) + .9 * R.trece_banda(x, 760, 1700) + .25 * R.trece_banda(x, 2200, 3600); return np.tanh(2 * y / np.abs(y).max()) * np.minimum(1, t / .008) * np.exp(-np.maximum(0, t - .06) / .055)


def parasuta(dur: float) -> np.ndarray:
    """Borul pălăriei bate în vânt."""
    t = np.arange(int(S.SR * dur)) / S.SR; r = np.random.default_rng(4); return R.trece_banda(r.standard_normal(len(t)), 260, 1500) * np.clip(np.sin(2 * np.pi * 15 * t), 0, 1) ** 2 * np.hanning(len(t)) * .8


def _tar(x, e=.80): return x * (e / (np.sqrt((x ** 2).sum() / (.22 * S.SR)) + 1e-9))  # un strigăt scurt: aceeași energie, oricât de scurt e cuvântul („Ham!” e mai scurt decât „Woof!”)


def _val(x, prag=.15): return x / (np.sqrt((x[np.abs(x) > prag * np.abs(x).max()] ** 2).mean()) + 1e-9)


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); X = np.zeros((L, 2)); V = np.zeros((L, 2)); G = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        """Ce trece de sfârșit se aude la început: filmul se reia."""
        k = int(round((frame % N) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0

    def rec(k, lim=None): return tunde(S.load(P / "kids" / "v" / (lim or "ro") / f"{k}.mp3"), .03)
    fx = {"pop": S.load(P / "sfx/pop.wav")}; hihi = R.trece_banda(rec("f_hihi"), 160, 7000); hihi = hihi / np.abs(hihi).max(); whee = rec("c_whee"); whee = whee / np.abs(whee).max(); wow = rec("c_wow"); wow = wow / np.abs(wow).max()
    m = R.citeste(mu); act = np.convolve(np.abs(m).max(1), np.ones(4410) / 4410, "same") > .02; Mz = np.zeros((L, 2)); put(Mz, m, 0, 10 ** (-18.6 / 20) / (np.sqrt((m[act] ** 2).mean()) + 1e-9))

    def fir(dur, seed, g, f, pan=.5): put(X, C.fosnet(dur, seed, 1500, 8200, 55), f, g, pan)  # fân și paie

    def hop(f, ton, p, g=1.0): put(X, S.boing(ton, .22, 1.0), f, .10 * g, p)

    def jos(f, ton, p, g=1.0): put(X, S.thump(.16), f, .24 * g, p); put(X, S.boing(ton, .22, .5), f, .07 * g, p)
    # ---------------- animalele: glasurile încurcate, apoi cele bune
    mi, vaca = tunde(S.load(P / tracks["s_cat"]["audio"]), .04), glas(rec("s_cow"), .40, .80)
    w = tracks["s_dog"]["words"]; ha1 = tunde(S.load(P / tracks["s_dog"]["audio"])[:int((w[0]["end"] + .06) * S.SR)], .04)

    def miau(ton, timp): return alt_glas(mi, tracks["s_cat"], lang, ton, timp, prag=.04)

    def ham(ton, timp):  # numai primul „ham”
        return glas_curat(ha1, ton, timp, ton ** .55) if lang == "ro" else tunde(alt_glas(ha1, tracks["s_dog"], lang, ton, timp)[:int((w[0]["end"] + .06) / timp * S.SR)], .04)

    def vac(dur, f0, seed): y = muu(dur, f0, seed); z = vaca[:len(y)]; z = np.pad(z, (0, len(y) - len(z))) * np.clip((len(y) - np.arange(len(y))) / (.2 * S.SR), 0, 1); return _val(y) + .55 * _val(z)
    a, b = F.MU; put(G, vac((b - a + 2) / FPS, 108, 1), a, 1.22, LOC[PISICA]); a, b = F.IAR; put(G, vac((b - a + 1) / FPS, 118, 5), a, 1.12, LOC[PISICA])
    put(G, _val(miau(1.10, .92)), F.BUN[0], 1.05, LOC[PISICA]); put(G, _val(miau(1.34, 1.08)), F.MIU[0], 1.0, LOC[CAINE])
    for q, h in enumerate(F.HAM): put(G, _tar(ham(.66, 1.0)), h, 1.25, LOC[CAINE]); put(G, _val(latrat(3 + q, .86 + .06 * q)), h, .85, LOC[CAINE])
    for q, h in enumerate(F.HAMIC): put(G, _tar(ham(1.72, 1.30), .62), h, (.76, .66)[q], LOC[VACA])
    a, b = F.FURT; put(G, vac((b - a + 1) / FPS, 84, 9), a, 1.50, .62)
    # ---------------- ce se întâmplă în jur
    put(X, rasuflare(.5, 2, 1.1), 10, .16, LOC[PISICA])  # pisica ia aer
    a, b = F.MU; put(X, S.thump(.4), a, .34, .7); fir(.5, 3, .16, a + 1, .75); put(X, S.boing(150, .4, 1.0), a, .08, .5); hop(26, 330, .46); jos(35, 300, .46, .7)
    put(X, S.swish(.4, 200, 1500, 5), F.APARE - 1, .22, .66); put(X, S.boing(120, .5, .8), F.APARE, .16, .66); put(X, S.bloop(260, 700, .14), F.APARE + 4, .10, .66)  # vaca se ridică de după gard
    put(X, S.boing(430, .18, 1.2), F.OPRIT[0], .11, .80)  # se miră de ce i-a ieșit din gură
    for q, u in enumerate(F.ASC): put(X, S.bloop(420, 980, .13), u - 1, .12, (LOC[PISICA], LOC[CAINE], LOC[VACA])[q]); put(X, cauciuc(.22, 300, 520, 3 + q), u - 1, .05, (LOC[PISICA], LOC[CAINE], LOC[VACA])[q])  # se întinde urechea
    for q, u in enumerate(F.BUN[:2]): put(X, B.clinchet(2350 + 260 * q), u + 2, .06, .5)
    put(X, glas(hihi, 1.30, 1.1), 94, .10, LOC[PISICA]); put(X, glas(hihi, 1.50, 1.15), 96, .07, .44); hop(87, 260, .8); jos(98, 260, .8, .8); jos(128, 240, .46, .5)
    # câinele: fânul tremură, apoi sare
    for q, u in enumerate((99, 111, 114)): fir(.22, 5 + q, .10 + .03 * q, u, LOC[CAINE])
    put(X, S.swish(.45, 300, 3600, 4), F.SARE - 1, .30, LOC[CAINE]); put(X, S.whistle(500, 1500, .30, 0, .8), F.SARE, .07, LOC[CAINE]); fir(.7, 9, .30, F.SARE, LOC[CAINE]); put(X, puf(3), F.SARE + 10, .34, LOC[CAINE]); jos(F.SARE + 10, 200, LOC[CAINE], 1.1)
    put(X, rasuflare(.3, 5, 1.2), 126, .13, LOC[CAINE]); put(X, S.boing(380, .18, 1.2), F.OPRIT[1], .11, LOC[CAINE]); put(X, S.thump(.08), F.OPRIT[1] + 2, .14, LOC[CAINE])
    for q, h in enumerate(F.HAM):
        put(X, S.thump(.30), h, .26, .40); put(X, S.swish(.24, 200, 1700, 8 + q), h + 2, .10, .45);  # lătratul e mai tare decât vântul lui
        put(X, S.boing(160, .26, .9), h + 1, .12, .46); fir(.25, 14 + q, .10, h + 1, .3)
    put(X, glas(hihi, 1.08, 1.1), 200, .11, LOC[CAINE]); put(X, glas(hihi, 1.50, 1.2), 203, .07, .44); hop(205, 240, .3); jos(214, 230, .4, .8)
    # vaca e mare, dar fricoasă: se ascunde la foșnetul din fân și la „Ham!”, apoi scoate ochii peste gard
    for u, g in ((113, 1.0), (189, .30)): put(X, S.swish(.26, 1500, 240, 40 + u), u, .13 * g, LOC[VACA]); put(X, S.bloop(760, 300, .13), u, .07 * g, LOC[VACA]); put(X, S.thump(.12), u + (4 if u < 150 else 11), .12 * g, LOC[VACA])  # la „Ham!” foarte încet: câinele se aude primul
    for q, u in enumerate((148, 203)): put(X, S.bloop(300, 560, .16), u, .06, LOC[VACA]); put(X, S.boing(300, .18, .9), u + (10 if q == 0 else 9), .06, LOC[VACA])
    # vaca: se laudă, i se subțiază glasul, apoi trage aer cât pentru toată ferma
    put(X, rasuflare(.45, 7, .7), 227, .16, LOC[VACA]); put(X, S.boing(250, .20, 1.1), F.OPRIT[2], .10, LOC[VACA])
    put(X, vant(.62, 1.6, 6)[::-1], 277, .22, .66); put(X, rasuflare(.55, 8, .55), 277, .22, .70); put(X, cauciuc(.5, 90, 190, 6), 278, .10, .70)
    a, b = F.FURT; z = vant((b - a) / FPS + .5, 1.5, 3); put(X, z, a - 1, .44, .5); put(X, vant((b - a) / FPS + .3, 2.2, 8), a, .19, .3); put(X, S.thump(.6), a, .60, .5); put(X, R.bum(4, .9, .8), a, .20, .6)
    for q in range(7): fir(.30, 20 + q, .10, a + 2 + 5 * q, (.25, .7, .4, .8, .3, .6, .5)[q])
    for q, u in enumerate((a + 6, a + 15, a + 23, a + 31)): put(X, S.clack(np.random.default_rng(q), 1.0), u, .11, .62)  # ușile șurii
    for q in range(15): put(X, lemn(980 - 14 * q, q), a + 2 + 2.3 * q, .045, .58)  # moara vâjâie
    # cel mic pleacă cu pălăria și se întoarce ca o parașută
    put(X, fx["pop"], F.IA - 1, .30, .46); y = glas(whee, 1.42, .95); put(X, y * np.linspace(1, .22, len(y)), F.IA, .30, .36)
    put(X, parasuta((F.CADE - F.VINE) / FPS), F.VINE, .16, .46); put(X, glas(wow, 1.45, 1.1), F.VINE + 5, .08, .46); put(X, fx["pop"], F.CADE, .22, .46); jos(F.CADE, 420, .46, .7)
    put(X, S.bloop(500, 1200, .10), 344, .08, .46)  # își saltă pălăria
    # Blup se umflă; toți își pun mâinile la urechi
    for q, u in enumerate(F.PUF): put(X, A.gulp(), u - 1, .30, .46); put(X, cauciuc(.34, 110 + 40 * q, 230 + 90 * q, 10 + q), u, .13 + .02 * q, .46); put(X, rasuflare(.34, 11 + q, .8), u, .14, .46)
    for q, (u, p) in enumerate(((376, .8), (378, .2), (380, .72), (383, .46))): put(X, S.thump(.06), u, .12, p); put(X, S.bloop(700, 380, .08), u, .05, p)
    # „Blup.”: o bulă mică, în liniște
    put(X, S.bloop(380, 1050, .09), F.BLP + 5, .16, .46); put(X, pfff_mic(), F.BLP + 7, .06, .46); put(X, fx["pop"], F.POC, .30, .50); put(X, S.bloop(1600, 900, .06), F.POC, .10, .50)
    # râd toți, fiecare pe tonul lui
    for q, (u, k, g, p) in enumerate(((F.RAD, 1.45, .20, .46), (F.RAD + 1, 1.22, .20, .80), (F.RAD + 2.5, .92, .20, .20), (F.RAD + 4, .62, .24, .72), (F.RAD + 5, 1.0, .20, .44), (F.RAD + 13, 1.36, .14, .46), (F.RAD + 14, 1.16, .14, .8), (F.RAD + 15, .84, .14, .2))): put(X, glas(hihi, k, 1.0), u, g, p)
    # iar MUUU: toți tresar, vaca și câinele se ascund la loc, coada iese din fân
    put(X, S.thump(.3), F.IAR[0], .30, .7); hop(459, 300, .46, .8); put(X, S.swish(.35, 1500, 220, 6), F.FUGE + 1, .22, .66); fir(.45, 31, .26, F.FUGE + 5, LOC[CAINE]); put(X, puf(8), F.FUGE + 7, .24, LOC[CAINE]); put(X, S.thump(.16), F.FUGE + 8, .24, .6)
    fir(.18, 33, .10, F.COADA, LOC[CAINE]); put(X, S.bloop(520, 980, .08), F.COADA + 1, .09, LOC[CAINE])

    # ---------------- vocile
    for k, cine, f in F.SAY:
        x = S.load(P / tracks[k]["audio"])
        if cine == MIC: x = alt_glas(x, tracks[k], lang, 1.14, 1.0, True)
        if k == "blup": x = alt_glas(x, tracks[k], lang, 1.16, 1.10, True)
        y = x if cine == BLUP else atac(x, 1.5); y = _val(y); a, b = int(.005 * S.SR), int(.03 * S.SR); y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b)
        if cine != F.TOTI: put(V, y, f, 1.08 if cine == MIC else .92 if k == "blup" else 1.0, .5 if cine == BLUP else .47); continue
        for q, (t_, d, p, g) in enumerate(((1.0, 0, .46, .80), (1.42, .3, .46, .46), (1.22, .5, .80, .44), (.78, .3, .20 if f != F.NU[1] else .60, .46))): put(V, _val(alt_glas(x, tracks[k], lang, t_)), f + d, g, p)  # toți deodată
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); k = 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9); V *= k; G *= k * .92
    q = np.maximum(np.abs(V).max(1), np.abs(G).max(1)); e = np.convolve((q > .010).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    ev = np.convolve((np.abs(V).max(1) > .010).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); ev = np.convolve(np.clip(ev * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    Mz *= 1 - .74 * e; X *= 1 - .78 * ev; S.save(out, limita(Mz + X + V + G, .86)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1), "animale": G.mean(1)}


def pfff_mic() -> np.ndarray:
    """Aerul care mai rămăsese în Blup iese ca dintr-un balonaș."""
    t = np.arange(int(.32 * S.SR)) / S.SR; return R.trece_banda(np.random.default_rng(6).standard_normal(len(t)), 700, 3200) * np.exp(-t / .12) * np.minimum(1, t / .02)


def clear(parts: dict, tracks: dict) -> dict: return {f"{k} {f}": B.clear(parts, tracks, {k: f})[k] for k, f in SAY}


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); p = mix(tr, lg, None, o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"); print({k: round(v, 1) for k, v in clear(p, tr).items()})
