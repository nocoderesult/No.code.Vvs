"""„Nu-l trezi pe Blup!” (blender/trezi.py): vocile în șoaptă, muzica pe vârfuri, sunetele. La 120 de bătăi pe minut: pizzicato de
hoț cât cel mic pândește, ticăitul cât așteaptă răspunsul copilului, câte o melodie mică pentru fiecare desen; când cade pensula,
muzica se oprește și se aude doar sforăitul întrerupt. „Honc!”, liniște, apoi fanfara de circ.
Șoapta e chiar glasul celui mic, cu suflu în loc de coarde vocale, ca să rămână ușor de înțeles.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en trezi
  python -m studio.kids_film_trezi DIR ro   (doar sunetul, pentru ascultat)"""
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
from .kids_film_stranut import limita, snif
from .kids_film_zid import pleosc_sticla, ventuza
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import trezi as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "nu-l-trezi-pe-blup", ("trezi", "culori", "amestec", "forme")
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = {k: f for k, _, f in F.SAY}
SOAPTA = {k for k in SAY if k != "oops"}  # replicile spuse în șoaptă
PANA = {"red": F.NAS - 2}  # culoarea se termină înainte de „honc!” (docs/GRESELI.md, 4.19)

# ---------------------------------------------------------------- muzica
PZ, FG, CL, FL, XY, GL, CE, HP, TU, BR, TM, SX, ST, MU, MR = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15
PROG = {PZ: 45, FG: 70, CL: 71, FL: 73, XY: 13, GL: 9, CE: 8, HP: 46, TU: 58, BR: 61, TM: 47, SX: 44, ST: 48, MU: 59, MR: 12}


def music(path: Path):
    """120 BPM; pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))

    def varfuri(a, note, v=74):  # pași pe vârfuri: basul ciupit, răspunsul fagotului, un clopoțel
        for j, x in enumerate(note): add(a + 12 * j, PZ, x, v, .22); add(a + 12 * j, FG, x, v - 26, .16); add(a + 12 * j + 6, PZ, x, v - 22, .14, 12)

    def asteapta(a, b, up=0):  # ticăitul cât se gândește copilul
        for j, f in enumerate(np.arange(a, b, 6)): drum(f, 76 if j % 2 == 0 else 77, 62 + 5 * j); add(f, PZ, ("E4", "F4", "F#4", "G4", "G#4", "A4")[min(j, 5)], 44 + 5 * j, .13, up)
    # „Șșșt!”: pașii de hoț
    varfuri(0, ("A2", "E3", "A2", "D#3"), 84)
    for f, x, v in ((3, "C5", 62), (9, "E5", 66), (15, "D#5", 60), (18, "E5", 70), (27, "C5", 50), (33, "B4", 46), (39, "A4", 50)): add(f, CL, x, v, .16); add(f, XY, x, v - 6, .10)
    varfuri(48, ("A2", "G#2"), 60); asteapta(48, 66)
    # mustața: două trăsături, două fraze care se răspund
    for j, x in enumerate(("E5", "D5", "C5", "B4", "A4", "C5", "E5", "A5")): f = 80 + 1.75 * j; add(f, CE, x, 74, .3); add(f, FL, x, 60, .16); add(f, HP, x, 48, .3, -12)
    for j, x in enumerate(("E5", "F5", "G5", "A5", "B5", "A5", "C6", "E6")): f = 97 + 1.65 * j; add(f, CE, x, 78, .3); add(f, FL, x, 64, .16); add(f, HP, x, 50, .3, -12)
    varfuri(78, ("A2", "E3", "A2"), 62); add(111, GL, "A6", 58, .5); add(111, PZ, "A3", 66, .2)
    # a căzut pensula: totul îngheață
    def ingheata(t, tare):
        drum(t, 36, 60 + 14 * tare); add(t, TM, "D3", 66 + 12 * tare, .5); [add(t, SX, x, 40 + 9 * tare, .85 if tare < 2 else 1.1) for x in ("D#5", "A5")]; add(t, MU, "D#4", 58 + 10 * tare, .12); add(t, MU, "A4", 58 + 10 * tare, .12)
    ingheata(F.CADE[0], 1)
    for f, x in ((135, "E3"), (138, "A3")): add(f, PZ, x, 72, .15); add(f, FG, x, 50, .12)
    for f, x, v in ((141, "C5", 50), (147, "E5", 52), (153, "D#5", 48)): add(f, CL, x, v, .14)
    varfuri(144, ("B2", "F3"), 62); asteapta(156, 178, 1)
    # ochelarii: două cercuri, două mici rotiri de flașnetă
    varfuri(188, ("B2", "F#3", "B2"), 64)
    for i, a in enumerate((190.5, 205)):
        for j, x in enumerate(("F#5", "G5", "A5", "B5", "C6", "B5", "A5", "G5")): f = a + 1.5 * j; add(f, CE, x, 72 + 4 * i, .3, 2 * i); add(f, FL, x, 60, .16, 2 * i); add(f, HP, x, 48, .3, 2 * i - 12)
    for f, x in ((219, "D6"), (222.5, "F#6")): add(f, GL, x, 70, .4); add(f, XY, x, 66, .12, -12)
    # a doua pensulă, pe găleată: aproape că se trezește
    ingheata(F.CADE[1], 2)
    for j, x in enumerate(("A4", "G#4", "G4", "F#4", "F4", "E4")): add(238 + 1.6 * j, SX, x, 46, .16)
    for f, x in ((247.5, "E3"), (250.5, "A3")): add(f, PZ, x, 72, .15); add(f, FG, x, 50, .12)
    # nasul
    for f, x, v in ((253, "D5", 50), (259, "F5", 54)): add(f, CL, x, v, .14)
    varfuri(252, ("D3", "G#2"), 64); asteapta(264, 283, 3)
    for j, x in enumerate(("E3", "F3", "F#3", "G3", "G#3", "A3", "A#3", "B3")): add(290 + 2 * j, PZ, x, 50 + 6 * j, .12); add(290 + 2 * j, FG, x, 42 + 6 * j, .12)
    for j in range(16): drum(290 + j, 38, 8 + 5 * j, .08)
    for x in ("G#4", "B4", "D5", "F5"): add(291, SX, x, 50, 1.2)
    # ochii deschiși: „ta-dam!”, apoi doar o coardă subțire
    for f, v in ((F.TREAZ, 98),): drum(f, 36, 96); [add(f, BR, x, v, .16) for x in ("A3", "C4", "D#4", "F#4")]; add(f, TM, "A2", 104, .6); add(f, TU, "A2", 96, .2)
    [add(310, SX, x, 38, 1.05) for x in ("E6", "F6")]
    for j, f in enumerate((312, 315, 318, 321)): drum(f, 76 if j % 2 == 0 else 77, 40 + 4 * j)
    # râde: fanfara de circ
    for j, x in enumerate(("G4", "A4", "B4", "C5")): add(333 + .75 * j, XY, x, 74, .12, 12)
    def umpa(a, b, bas, sus, v=92): add(a, TU, bas, v + 6, .22); drum(a, 36, 84); [add(b, BR, x, v - 22, .14) for x in sus]; [add(b, PZ, x, 58, .12) for x in sus]; drum(b, 38, 42)
    umpa(336, 339, "C2", ("E4", "G4", "C5")); umpa(342, 345, "G2", ("F4", "G4", "B4"))
    for f, x in ((336, "E5"), (337.5, "F5"), (339, "F#5"), (340.5, "G5"), (342, "A5"), (343.5, "B5"), (345, "C6")): add(f, MR, x, 88, .16); add(f, CL, x, 70, .12)
    # pleosc: se lipesc față în față
    drum(F.PLEOSC, 36, 118); drum(F.PLEOSC, 49, 74, .8); add(F.PLEOSC, TM, "C3", 116, .6); [add(F.PLEOSC, BR, x, 84, .14) for x in ("C4", "D#4", "F#4")]; add(F.PLEOSC, TU, "C2", 112, .2)
    for f, x in ((F.ATER, "C2"), (367, "G2"), (373, "C2"), (379, "G2"), (385, "C2"), (391, "G2"), (397, "C2"), (403, "E2")): add(f, TU, x, 92, .22); drum(f, 36, 78)
    for f, a in ((364, ("E4", "G4", "C5")), (370, ("F4", "G4", "B4")), (376, ("E4", "G4", "C5")), (388, ("F4", "A4", "C5")), (394, ("F4", "G4", "B4")), (400, ("E4", "G4", "C5"))): [add(f, BR, x, 66, .13) for x in a]; [add(f, PZ, x, 56, .12) for x in a]; drum(f, 38, 40)
    for f, x in ((361, "E5"), (363, "G5"), (365, "E5"), (367, "G5"), (369, "C6"), (371, "B5"), (373, "G5"), (376, "E5"), (385, "A5"), (387, "C6"), (389, "A5"), (391, "G5"), (393, "B5"), (395, "G5"), (397, "C6"), (400, "A5"), (402, "G#5"), (404, "B5"), (406, "G#5")): add(f, MR, x, 82, .15); add(f, CL, x, 66, .12)
    render(E, path, PROG, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- sunetele
def soapta(x: np.ndarray, parte=.62, seed=3) -> np.ndarray:
    """Vocea devine șoaptă: aceeași gură (filtrul LPC al fiecărei clipe), dar în loc de coardele vocale, suflu. `parte` = cât e șoaptă."""
    from scipy.linalg import solve_toeplitz
    from scipy.signal import lfilter
    sr = 16000; k = S.SR / sr; m = int(len(x) / k); t = np.arange(m) * k; y = np.interp(t, np.arange(len(x)), R.trece_banda(x, 60, 7600)); pe = np.append(y[0], y[1:] - .94 * y[:-1]); h, p = 160, 18; w = np.hanning(3 * h + 1)[:-1]; r = np.random.default_rng(seed); z = r.standard_normal(m + 4 * h); o = np.zeros(m + 4 * h)
    for a in range(0, m - 3 * h, h):
        s = pe[a:a + 3 * h] * w; c = np.correlate(s, s, "full")[3 * h - 1:3 * h + p].copy(); c[0] = c[0] * 1.0008 + 1e-7; A = solve_toeplitz(c[:p], c[1:p + 1]); g = np.sqrt(max(c[0] - A @ c[1:p + 1], 1e-12) / (3 * h)); u = lfilter([g], np.r_[1, -A], z[a:a + 4 * h])[h:]; o[a + 0:a + 3 * h] += u[:3 * h] * w * 1.3
    o = lfilter([1], [1, -.75], o)[:m]; q = np.interp(np.arange(len(x)) / k, np.arange(m), o); q = R.trece_banda(q, 260, 7400); v = R.trece_banda(x, 120, 9000); f = lambda a: a / (np.sqrt((a[np.abs(a) > .15 * np.abs(a).max()] ** 2).mean()) + 1e-9)  # noqa: E731
    y = f(q) * parte + f(v) * (1 - parte); e = np.sqrt(np.convolve(y ** 2, np.ones(1323) / 1323, "same")) + 1e-6; return y * np.clip((e / e.max()) ** -.38, 1, 3.2) * np.clip(e / (.02 * e.max()), 0, 1)  # silabele slabe urcă: în șoaptă se pierd primele


def ssst(dur=.62, seed=2) -> np.ndarray:
    """„Șșșșt!”"""
    m = int(dur * S.SR); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); a = R.trece_banda(r.standard_normal(m), 2300, 7200); b = R.trece_banda(r.standard_normal(m), 5200, 10500); x = a / np.abs(a).max() + .35 * b / np.abs(b).max(); u = t / dur; e = np.minimum(1, t / .05) * (.72 + .28 * np.sin(np.pi * u)); s = t > dur - .10; e[s] = 0; k = int((dur - .045) * S.SR); tt = np.maximum(t - t[k], 0); e2 = np.where(t >= t[k], np.exp(-tt / .010), 0); e = e * np.clip((dur - .10 - t) / .02, 0, 1); return (x * e + 1.25 * x * e2) * .8


def claxon(f0=392.0, dur=.34, seed=1) -> np.ndarray:
    """„Honc!”: claxonul cu pară de bicicletă. Lamela începe mai sus și cade la loc."""
    m = int(dur * S.SR); t = np.arange(m) / S.SR; f = f0 * (1 + .10 * np.exp(-t / .020) - .05 * np.clip((t - dur * .72) / (dur * .28), 0, 1)); ph = 2 * np.pi * np.cumsum(f) / S.SR; x = np.tanh(3.0 * np.sin(ph) + 1.4 * np.sin(2 * ph + .4)) + .4 * np.sin(3 * ph); a, b = R.trece_banda(x, 500, 1500), R.trece_banda(x, 1500, 4200); x = a / np.abs(a).max() + .45 * b / np.abs(b).max() + .25 * np.sin(ph); r = np.random.default_rng(seed); z = R.trece_banda(r.standard_normal(m), 900, 5000); return (x + .10 * z / np.abs(z).max()) * np.minimum(1, t / .008) * np.clip((dur - t) / .05, 0, 1) * .62


def lemn(f=720.0, seed=1) -> np.ndarray:
    """Coada pensulei lovită de podea."""
    m = int(.16 * S.SR); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); z = R.trece_banda(r.standard_normal(m), 900, 5200); return np.sin(2 * np.pi * f * t) * np.exp(-t / .016) + .6 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / .009) + .35 * np.sin(2 * np.pi * f * .5 * t) * np.exp(-t / .03) + .3 * z / np.abs(z).max() * np.exp(-t / .004)


def tabla(f=395.0, dur=.75, seed=1) -> np.ndarray:
    """Găleata lovită: tablă subțire care sună și se clatină."""
    m = int(dur * S.SR); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); x = sum(g * np.sin(2 * np.pi * f * k * t * (1 + .002 * np.sin(2 * np.pi * 9 * t)) + r.uniform(0, 6)) * np.exp(-t / d) for k, g, d in ((1, 1, .16), (1.58, .8, .20), (2.24, .7, .14), (2.92, .55, .11), (4.13, .4, .07), (5.4, .3, .05))); z = R.trece_banda(r.standard_normal(m), 1200, 8000); return (x / np.abs(x).max() + .7 * z / np.abs(z).max() * np.exp(-t / .012)) * np.minimum(1, t / .001)


def pensula(dur: float, seed=1) -> np.ndarray:
    """Pensula udă trasă pe jeleu: foșnet moale care crește și scade cu viteza ei."""
    m = int(dur * S.SR); u = np.arange(m) / m; r = np.random.default_rng(seed); a, b = R.trece_banda(r.standard_normal(m), 500, 1900), R.trece_banda(r.standard_normal(m), 1900, 5200); q = np.interp(u, np.linspace(0, 1, 26), .55 + .45 * r.uniform(0, 1, 26)); return (a / np.abs(a).max() + .5 * b / np.abs(b).max()) * np.sin(np.pi * u) ** .6 * q


def bule(dur: float, cate: int, seed=1) -> np.ndarray:
    m = int(dur * S.SR); x = np.zeros(m + S.SR); r = np.random.default_rng(seed)
    for _ in range(cate): b = S.bloop(r.uniform(380, 900), r.uniform(1100, 2300), r.uniform(.05, .10)); k = int(r.uniform(0, m)); x[k:k + len(b)] += b * r.uniform(.25, .8)
    return x[:m + 8000]


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        """Ce trece de sfârșit se aude la început: filmul se reia."""
        k = int(round((frame % N) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = hihi / np.abs(hihi).max()
    x = R.citeste(mu)[:L]; act = np.convolve(np.abs(x).max(1), np.ones(4410) / 4410, "same") > .02; put(Mz, x * 10 ** (-18.6 / 20) / (np.sqrt((x[act] ** 2).mean()) + 1e-9), 0)
    # sforăitul: trage aer cât se umflă, îl lasă fluierând; se încurcă de fiecare dată când cade ceva
    for i, f in enumerate((-16, 32, 80, 128, 176, 272)):
        k = .5 if f == 128 else 1.0; put(X, R.sforait(.92, 3 + i), f, .34 * k, .46)
        if f != 272: put(X, S.whistle(760, 420, .70, 9, 1.2) * np.linspace(1, .3, int(S.SR * .70)), f + 25, .045 * k, .46)
    put(X, ssst(), 3, .62, .52)
    # pensula albastră, pensula verde, nasul: apar cu un „pop” mic
    put(X, S.swish(.24, 500, 2600, 3), 22, .16, .62); put(X, fx["pop"], 28, .20, .62); put(X, S.swish(.26, 500, 2400, 4), 133, .16, .62); put(X, fx["pop"], 142, .24, .62); put(X, S.swish(.24, 600, 2600, 6), 246, .15, .62); put(X, fx["pop"], 254, .24, .62); put(X, claxon(523.3, .10), 256, .10, .62)
    # răspunsul corect: clinchet mic, în șoaptă și el
    for f, a in ((71, 1318.5), (183, 1480.0), (289, 1568.0)): put(X, B.clinchet(a, .5), f, .10); put(X, B.clinchet(a * 1.26, .6), f + 3, .10)
    # pictează
    for i, (a, b) in enumerate(((80, 94), (97, 110), (190, 203), (205, 217), (218, 220.5), (222, 224.5))): put(X, pensula((b - a) / FPS + .05, 5 + i), a, .30, (.40, .56, .42, .56, .36, .62)[i]); put(X, S.bloop(300, 620, .09), a, .16, .5)
    # aruncă pensula: zboară, cade; Blup mormăie
    for i, (a, c) in enumerate(zip(F.ARUNCA, F.CADE)): put(X, S.swish(.30, 400, 3000, 9 + i), a, .26, .66); put(X, S.whistle(1500, 620, (c - a) / FPS, 6, 1.0), a + 1, .05, .72)
    c = F.CADE[0]
    for d, g, q in ((0, .62, 1.0), (2.6, .42, 1.14), (4.6, .30, .92), (6.1, .20, 1.08), (7.2, .13, 1.18)): put(X, lemn(690 * q, int(10 * d)), c + d, g, .74)
    c = F.CADE[1]; put(X, tabla(410, .8, 2), c, .46, .76); put(X, S.thump(.22), c, .30, .74)
    for d, g, q in ((3.2, .24, 1.0), (5.6, .17, 1.06), (7.6, .12, 1.12), (9.2, .08, 1.18)): put(X, tabla(530 * q, .30, int(10 * d)), c + d, g, .78)
    for f, g in ((122, .34), (236, .44)): put(X, snif(int(f)), f, g, .46); put(X, glas(R.sforait(.42, int(f)), 1.35, 1.0), f + 3, .34, .46)
    for f in (120.5, 234.5): put(X, S.boing(430, .16, 1.3), f, .10, .54)
    put(X, C.scartiit(480, 900, .16, 3), 237, .16, .42); put(X, S.whistle(520, 760, .36, 16, 1.0), 239.5, .040, .42); put(X, S.bloop(520, 210, .12), 246.5, .24, .42)
    # „honc!” și ochii
    put(X, claxon(392, .40), F.NAS, .74, .50); put(X, S.thump(.2), F.NAS, .20)
    for i, d in enumerate((2, 3.1)): put(X, poc(520 + 160 * i, .12, i), F.TREAZ - 2 + d, .56, .44 + .12 * i); put(X, S.bloop(240, 1100, .12), F.TREAZ - 2 + d, .30, .44 + .12 * i)
    put(X, S.boing(300, .20, 1.2), F.TREAZ + .5, .16, .54); put(X, C.scartiit(700, 460, .20, 4), 311.5, .07, .48)  # ochii se duc spre nas
    for i, f in enumerate(F.HONC): put(X, claxon((392, 440)[i], .26, 2 + i), f, .62, .48); put(X, S.boing(260 + 40 * i, .14, 1.0), f, .08, .48)
    # râde, îl aruncă
    put(X, glas(hihi, .94, 1.0), F.RADE - .5, .85, .46); put(X, S.boing(130, .34, 1.1), F.ZBOR - 1, .30, .5); put(X, S.whistle(620, 1900, .40, 7, .8), F.ZBOR, .12, .5); put(X, S.swish(.40, 300, 2600, 31), F.ZBOR, .24)
    put(X, pleosc_sticla(4), F.PLEOSC - .3, .80); put(X, S.thump(.4), F.PLEOSC, .54); put(X, C.scartiit(340, 520, .22, 5), F.PLEOSC + 2.5, .14)
    put(X, ventuza(), F.DEZL - .8, .70, .52); put(X, S.whistle(1000, 560, .28, 6, 1.0), F.DEZL + 1, .05, .56); put(X, puf(4), F.ATER, .28, .62); put(X, S.boing(210, .24, 1.1), F.ATER + .3, .16, .62); put(X, claxon(523.3, .24, 5), F.HONC2, .60, .62); put(X, S.boing(340, .14, 1.0), F.HONC2, .08, .62)
    put(X, glas(hihi, .96, 1.0), F.HONC2 + 2.5, .66, .40); put(X, glas(hihi, 1.28, 1.05), F.HONC2 + 4, .50, .62)
    # buretele
    put(X, S.swish(.85, 260, 1500, 41), F.BUR[0], .34, .5); put(X, pensula(.80, 21), F.BUR[0], .26, .5)
    for i, f in enumerate((388, 393.5, 399)): put(X, C.scartiit(620 + 90 * i, 980 + 90 * i, .20, 7 + i), f, .11, .72 - .2 * i)
    put(X, bule(.85, 11, 6), 388, .16, .5)

    # vocile
    G = dict(oops=1.0)
    for k, f in SAY.items():
        x = tunde(S.load(P / tracks[k]["audio"]), .02); x = tunde(glas(x, 1.26, 1.0), .02); x = soapta(x) if k in SOAPTA else x
        x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f + .4, G.get(k, 1.0), .54)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .010).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .78
    Mz *= 1 - e; X *= 1 - 1.02 * e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, SAY)


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"), tr))
