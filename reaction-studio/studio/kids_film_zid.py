"""„Zidul cu forme” (blender/zid.py): vocile, muzica, sunetele. Muzică de concurs, la 120 de bătăi pe minut: întrebarea pe vârfuri,
ticăitul cât așteaptă răspunsul copilului, „pop!” când ia forma, „ta-da!” când trece. Fiecare zid urcă tema cu o treaptă.
Cel mic are glasul lui Blup, mai subțire.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en zid
  python -m studio.kids_film_zid DIR ro   (doar sunetul, pentru ascultat)"""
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
from .kids_film_oite import beee, puf
from .kids_film_stranut import limita
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import zid as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "zidul-cu-forme", ("forme",)
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = {k: f for k, _, f in F.SAY}
MIC = {k for k, c, _ in F.SAY if c == "m"}  # replicile celui mic
PANA = {"sieu": F.LOV}  # replica asta se termină înainte să-l lovească zidul (docs/GRESELI.md, 4.19)

# ---------------------------------------------------------------- muzica
PZ, TU, FG, CE, GL, MR, HP, BR, ST, XY, CL, TM, SX = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13
PROG = {PZ: 45, TU: 58, FG: 70, CE: 8, GL: 9, MR: 12, HP: 46, BR: 61, ST: 48, XY: 13, CL: 71, TM: 47, SX: 44}
TREPTE = (0, 2, 4)  # fiecare zid trecut urcă tema


def music(path: Path):
    """120 BPM; pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))
    # lipit de ecran: doi pași mici la fagot, apoi „plop” și harpa care îl duce la locul lui
    for f, x in ((0, "C3"), (6, "G2"), (12, "C3")): add(f, FG, x, 92, .3); add(f, PZ, x, 88, .22, 12); add(f, TU, x, 62, .2)
    for f, x in ((3, "E5"), (9, "G5")): add(f, XY, x, 74, .12); add(f, CL, x, 56, .14)
    for i, x in enumerate(("G3", "C4", "E4", "G4", "C5", "E5", "G5", "C6")): add(17 + 1.35 * i, HP, x, 62 + 3 * i, .35)
    # aterizează; fanfara scurtă de deschidere
    drum(29, 36, 104); drum(29, 49, 72, 1.0)
    for f, x, v in ((30, "C", 92), (33, "C", 78), (34.5, "C", 82), (36, "G", 98)):
        a = ("C4", "E4", "G4") if x == "C" else ("D4", "G4", "B4"); [add(f, BR, y, v - 20, .2 if f < 36 else .5) for y in a]; add(f, TU, "C2" if x == "C" else "G2", v, .25); drum(f, 38, 40)
    add(40, GL, "G6", 60, .5)
    # de trei ori: întrebarea, așteptarea, „pop!”, trecerea
    for i, (t, up, q) in enumerate(zip(F.TREC, TREPTE, (44, 113, 185))):
        a = t - 52  # întrebarea: pizzicato pe vârfuri
        for j, x in enumerate(("C3", "E3", "G3", "E3")): add(a + 6 * j, PZ, x, 60, .22, up); add(a + 6 * j, FG, x, 40, .18, up)
        for j, (f, x) in enumerate(((a + 3, "E4"), (a + 9, "G4"), (a + 15, "C5"), (a + 21, "G4"))): add(f, PZ, x, 46, .15, up)
        w0 = q + 20 if i else 62  # ticăitul, tot mai apăsat, cu viorile care urcă
        k = np.arange(w0 - w0 % 6 + 6, t - 13, 6)
        for j, f in enumerate(k): drum(f, 76 if j % 2 == 0 else 77, 66 + 6 * j); add(f, PZ, ("G3", "G#3", "A3", "A#3", "B3")[min(j, 4)], 48 + 5 * j, .15, up)
        for x in ("G4", "B4", "D5"): add(k[0], SX, x, 38, (t - 13 - k[0]) / 12, up)
        # „pop!” și saltul
        for j, x in enumerate(("C5", "E5", "G5", "C6")): add(t - 12 + 1.1 * j, XY, x, 84, .15, up); add(t - 12 + 1.1 * j, GL, x, 54, .3, up)
        for j in range(8): drum(t - 8 + j, 38, 18 + 8 * j, .08)
        for j, x in enumerate(("G2", "A2", "B2")): add(t - 9 + 3 * j, TM, x, 60 + 10 * j, .3, up)
        # trece: „ta-da!”
        drum(t, 36, 112); drum(t, 49, 84 + 8 * i, 1.4); add(t, TU, "C2", 108, .5, up); add(t, TM, "C3", 96, .6, up); [add(t, BR, x, 82 + 4 * i, .55, up) for x in ("C4", "E4", "G4", "C5")]; [add(t, ST, x, 50, .9, up) for x in ("C5", "E5", "G5")]
        for f, x in ((t + 6, "G5"), (t + 9, "G5"), (t + 12, "C6")): add(f, MR, x, 88, .3, up); add(f, GL, x, 70, .4, up); add(f, CE, x, 44, .4, up)
        for f, b in ((t + 6, "G2"), (t + 12, "C2")): add(f, TU, b, 84, .25, up); drum(f + 3, 39, 66)
        for f in (t + 6, t + 12): [add(f, PZ, x, 60, .15, up) for x in ("E4", "G4")]
        drum(t + 6, 39, 84); drum(t + 12, 39, 88); drum(t + 12, 36, 90)
    # al patrulea zid: gaura e prea mică
    for j, x in enumerate(("G3", "F#3", "F3", "E3")): add(258 + 3 * j, FG, x, 72 - 3 * j, .25); add(258 + 3 * j, PZ, x, 52, .15)
    add(271, SX, "B4", 74, .7); add(271, SX, "F5", 74, .7); add(271, PZ, "B2", 92, .3); add(271, TM, "B2", 70, .4)
    for f, x in ((266, "C6"), (274, "E6"), (282, "G6")): add(f, XY, x, 74, .12); add(f, GL, x, 50, .2)
    # „Cerc!”, zice cel mic; „Și eu?!”
    for j, x in enumerate(("E6", "G6", "C7")): add(297.5 + 1.3 * j, GL, x, 58, .4); add(297.5 + 1.3 * j, XY, x, 48, .15, -12)
    for f, x in ((288, "C3"), (294, "G2"), (300, "C3")): add(f, PZ, x, 58, .2)
    for j, x in enumerate(("C3", "C#3", "D3", "D#3", "E3", "F3")): add(303 + 3 * j, FG, x, 56 + 5 * j, .22); add(303 + 3 * j, PZ, x, 52 + 5 * j, .18, 12)
    for j in range(16): drum(306 + j, 38, 12 + 5 * j, .08)
    for x in ("G4", "A#4", "C#5", "E5"): add(308, SX, x, 50, 1.05)
    # BUM! ... iar pe ecran: pleosc
    drum(F.LOV, 36, 124); drum(F.LOV, 41, 110, .5); add(F.LOV, TM, "C3", 122, .8); add(F.LOV, TU, "C2", 116, .3); [add(F.LOV, BR, x, 92, .2) for x in ("C4", "D#4", "F#4", "A4")]
    drum(F.LIPIT, 36, 110); drum(F.LIPIT, 49, 58, .5); add(F.LIPIT, TU, "C2", 112, .25); add(F.LIPIT, TM, "C3", 100, .4)
    # cel mic râde: clarinet și xilofon, apoi pașii fagotului care duc înapoi la început
    for j, x in enumerate(("E5", "G5", "E5", "G5", "A5", "G5", "E5", "C5")): add(348 + 3 * j, CL, x, 58, .14); add(348 + 3 * j, XY, x, 62, .12)
    for f, x in ((348, "C3"), (354, "G2"), (360, "C3"), (366, "G2"), (372, "C3"), (378, "G2")): add(f, FG, x, 62, .25); add(f, PZ, x, 56, .2, 12)
    render(E, path, PROG, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- sunetele
def rulaj(i: int, f0: int, f1: int, seed=1, loc=None) -> np.ndarray:
    """Zidul care vine pe role: huruit moale, tot mai tare cu cât e mai aproape. „loc(i, cadru)” = unde e zidul (altfel, cele din episodul 1)."""
    loc = loc or F.zid_y
    m = int((f1 - f0) / FPS * S.SR); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); y = np.array([y if (y := loc(i, f0 + q * FPS)) is not None else 18.0 for q in np.arange(0, t[-1] + .05, .02)]); d = np.interp(t, np.arange(0, t[-1] + .05, .02), np.abs(y + 1.0)); v = np.abs(np.gradient(d, 1 / S.SR)); v = np.convolve(v, np.ones(2205) / 2205, "same")
    a = (1 / (1 + (d / 4.2) ** 2)) * np.clip(v / 3.0, .15, 1.6); x = R.trece_banda(r.standard_normal(m), 55, 330); x /= np.abs(x).max(); ph = 2 * np.pi * np.cumsum(5.0 + 1.6 * v) / S.SR; toc = R.trece_banda(r.standard_normal(m), 500, 1800); toc = toc / np.abs(toc).max() * np.clip(np.sin(ph), 0, 1) ** 12
    return (x * (.75 + .25 * np.sin(ph)) + .22 * toc) * a * np.minimum(1, t / .06) * np.minimum(1, (t[-1] - t) / .06)


def pleosc_sticla(seed=1) -> np.ndarray:
    """Jeleu lipit de geam: palmă udă, geamul care sună scurt, ventuza."""
    r = np.random.default_rng(seed); m = int(.42 * S.SR); t = np.arange(m) / S.SR; z = r.standard_normal(m); a, b = R.trece_banda(z, 220, 1500), R.trece_banda(z, 1500, 6500); x = a / np.abs(a).max() * np.exp(-t / .045) + .5 * b / np.abs(b).max() * np.exp(-t / .018); x += .55 * np.sin(2 * np.pi * 188 * t) * np.exp(-t / .07) + .16 * np.sin(2 * np.pi * 1130 * t) * np.exp(-t / .10); y = S.bloop(520, 210, .16); x[int(.05 * S.SR):int(.05 * S.SR) + len(y)] += .5 * y
    return x / np.abs(x).max() * .9


def ventuza() -> np.ndarray:
    """Se dezlipește de geam: „ploc!”."""
    x = np.zeros(int(.26 * S.SR)); a = S.bloop(180, 1250, .10); b = poc(300, .12, 4); x[:len(a)] += a; k = int(.055 * S.SR); x[k:k + len(b)] += b * .9; return x


def consoana(x: np.ndarray, tinta=-13.0, urca=16.0) -> np.ndarray:
    """Consoana de la sfârșit se aude: „cerc”, nu „cer”. Ce vine după ultima pauză scurtă urcă până la `tinta` dB sub vocală."""
    k = int(.01 * S.SR); e = 20 * np.log10(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-7); e -= e.max(); on = np.flatnonzero(e > -48); j = np.flatnonzero(np.diff(on) >= 5)
    if not len(j): return x
    a = int(on[j[-1] + 1]); g = min(urca, tinta - e[a:].max()); w = np.zeros(len(x)); w[max(0, a * k - k):] = 1; w = np.convolve(w, np.ones(k) / k, "same"); return x * 10 ** (max(0, g) * w / 20)


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(max(0, frame) / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = hihi / np.abs(hihi).max(); st, dr = .42, .64  # unde stau Blup și cel mic
    x = R.citeste(mu); act = np.convolve(np.abs(x).max(1), np.ones(4410) / 4410, "same") > .02; put(Mz, x * 10 ** (-18.0 / 20) / (np.sqrt((x[act] ** 2).mean()) + 1e-9), 0)
    # se dezlipește de ecran și sare la locul lui; cel mic fuge
    put(X, glas(hihi, 1.24, 1.10), 0, .60, dr); put(X, C.scartiit(520, 760, .24, 2), 2, .15, st); put(X, C.scartiit(640, 1180, .24, 5), 11, .20, st); put(X, ventuza(), F.DEZL - 1.2, .74, st); put(X, S.whistle(1350, 480, .46, 5, 1.0), F.DEZL + 1, .075, st); put(X, S.thump(.4), F.ACASA, .62, st); put(X, S.boing(150, .32, 1.0), F.ACASA + .5, .17, st); put(X, S.boing(170, .22, 1.0), 32, .10, st); put(X, S.thump(.25), 42, .34, st)
    for i, f in enumerate((4, 12, 20)): put(X, S.boing(320 + 30 * i, .16, 1.2), f, .08, dr + .1 * i)
    # zidurile
    for i, (a, b) in enumerate(((0, 111), (100, 183), (172, 255), (246, 324))): put(X, rulaj(i, a, b, i + 1), a, .60, .5 if i < 3 else .56)
    for t in (*F.TREC[:2], F.TREC[2] + 4, 353): put(X, S.thump(.16), t + 4, .16, st)  # zidul următor se ridică din podea, departe
    for i, t in enumerate(F.TREC):
        up = 2 ** (F_TREPTE[i] / 12); put(X, S.swish(.20, 500, 2400, 7 + i), t - 21, .10, st)
        put(X, fx["pop"], t - 12, .56, st); put(X, poc(300 * up, .12, i), t - 12, .40, st); put(X, C.scartiit(300 * up, 620 * up, .16, i), t - 11, .13, st); put(X, S.boing(190 * up, .26, 1.1), t - 9, .16, st)
        put(X, S.swish(.62, 180, 2100, 11 + i), t - 1, .50); put(X, S.swish(.34, 90, 700, 21 + i), t + 6, .60); put(X, S.thump(.4), t + 9, .50, st); put(X, S.boing(150, .28, .9), t + 9.5, .12, st); put(X, S.thump(.22), t + 18, .26, st)
        put(X, B.clinchet(1318.5 * up, .5), t + 1, .16); put(X, B.clinchet(1760 * up, .7), t + 4, .17); put(X, fx["sparkle"], t + 6, .16)
        for j, (d, q, w) in enumerate(((8, .16, 1.0), (9.5, .84, 1.12), (11, .24, .92), (13.5, .78, 1.06))): put(X, beee(w, .40), t + d, .13, q)
        for j, q in enumerate((.2, .8)): put(X, poc(520 + 90 * j, .09, 9 + j), t + 8 + 1.2 * j, .30, q); put(X, C.fosnet(.30, 30 + j, 2500, 9000, 70), t + 9 + j, .06, q)
    # gaura cea mică
    put(X, S.whistle(980, 420, .34, 6, 1.0), 270.5, .085, st)
    for i, f in enumerate((258, 266, 274)): put(X, S.boing(330 + 40 * i, .18, 1.2), f, .11, .92 - .12 * i); put(X, S.thump(.18), f + 8, .16, .84 - .08 * i)
    put(X, S.boing(420, .14, 1.0), 289, .08, dr); put(X, fx["pop"], 312, .30, dr); put(X, poc(620, .10, 3), 312, .28, dr); put(X, S.boing(380, .18, 1.1), 317, .11, dr)
    # BUM! zboară, se lipește de geam
    put(X, S.thump(.7), F.LOV, .95, st); put(X, S.boing(96, .50, 1.2), F.LOV, .32, st); put(X, puf(3), F.LOV, .40, st); put(X, S.whistle(420, 1650, .48, 7, .8), F.LOV + 1, .13, st); put(X, S.swish(.45, 300, 2800, 44), F.LOV + 3, .24, st); put(X, B.clinchet(1568, .4), 328, .10, dr); put(X, S.thump(.2), 334, .20, dr)
    put(X, pleosc_sticla(), F.LIPIT - .3, .92, st); put(X, S.thump(.45), F.LIPIT, .60, st); put(X, rulaj(3, 338, 353, 9), 338, .34, .5)
    put(X, beee(1.0, .46), 342.5, .20, .22)
    put(X, glas(hihi, 1.24, 1.10), 350, .62, dr); put(X, glas(hihi, 1.32, 1.16), 367, .40, dr)
    put(X, C.scartiit(900, 640, .26, 3), 359, .085, st); put(X, C.scartiit(700, 540, .22, 6), 377, .08, st)
    for i, f in enumerate((347, 355, 364, 370)): put(X, S.boing(340 + 20 * i, .14, 1.1), f, .07, dr)

    # vocile
    G = dict(ce=1.0, dar=1.0, si=1.0, cerc=.95, sieu=1.05)
    for k, f in SAY.items():
        x = tunde(S.load(P / tracks[k]["audio"]), .02) if k not in MIC else tunde(glas((consoana if k == "cerc" and lang == "ro" else np.asarray)(S.load(P / tracks[k]["audio"])), 1.26, 1.0), .02)
        x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f + .4, G.get(k, 1.0), .56 if k in MIC else .48)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * (.70 if lang == "ro" else .78)
    Mz *= 1 - e; X *= 1 - 1.02 * e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


F_TREPTE = TREPTE


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, SAY)


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = json.loads((K.PUB / "kids" / "v" / lg / "forme.json").read_text()); o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"), tr))
