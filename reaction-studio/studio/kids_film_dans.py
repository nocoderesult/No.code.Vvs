"""„Când se oprește muzica” (blender/dans.py): vocile, muzica și sunetele. Un cântec vesel de petrecere, la 120 de bătăi pe minut, oprit
de fiecare dată ca o bandă pusă pe pauză: tonul cade și se face liniște. În tăcere se aud doar jeleul care tremură, culoarea care
urcă („glu-glu”, câte o notă mai sus) și întrebarea; după răspuns, cântecul pornește din nou, chiar pe bătaie. Fiecare bulină de pe
cel mic sare cu nota ei.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en dans
  python -m studio.kids_film_dans DIR ro   (doar sunetul, pentru ascultat)"""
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
from .kids_film_oite import beee
from .kids_film_stranut import limita
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import dans as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "cand-se-opreste-muzica", F.VOCI
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = tuple((k, f) for k, _, f in F.SAY)
FRANA = 7  # în câte cadre se oprește banda

# ---------------------------------------------------------------- muzica
SB, CV, ST, MR, TR, AC, XY, GL, PZ, SX, TM, FG = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12
PROG = {SB: 36, CV: 7, ST: 114, MR: 12, TR: 61, AC: 48, XY: 13, GL: 9, PZ: 45, SX: 44, TM: 47, FG: 70}
# strofele: (cadrul, acordurile pe bătăi, melodia ca (bătaia, nota, cât ține), acordul pe care se oprește, nota lui)
C_, F_, G_, D_, A_ = ("C4", "E4", "G4"), ("F4", "A4", "C5"), ("G4", "B4", "D5"), ("D4", "F4", "A4"), ("A3", "C4", "E4")
STROFE = ((6, (C_, C_, F_, G_), ((0, "C5", .5), (.5, "E5", .5), (1, "G5", .5), (1.5, "G5", .25), (1.75, "A5", .25), (2, "G5", .5), (2.5, "E5", .5), (3, "D5", .25), (3.25, "E5", .25), (3.5, "G5", .5)), C_, "C6"),
          (114, (F_, F_, D_), ((0, "A5", .5), (.5, "C6", .5), (1, "A5", .5), (1.5, "A5", .25), (1.75, "G5", .25), (2, "F5", .5), (2.5, "A5", .5)), F_, "C6"),
          (198, (D_, G_, G_), ((0, "D5", .5), (.5, "F5", .5), (1, "A5", .5), (1.5, "A5", .25), (1.75, "B5", .25), (2, "B5", .5), (2.5, "D6", .5)), G_, "D6"),
          (306, (C_, A_, F_, G_), ((0, "E5", .5), (.5, "G5", .5), (1, "C6", .5), (1.5, "C6", .25), (1.75, "D6", .25), (2, "C6", .5), (2.5, "A5", .5), (3, "G5", .5), (3.5, "B5", .5)), C_, "E6"))
URCA = ("C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6", "G6", "A6", "C7", "D7", "E7", "G7")  # culoarea, apoi bulinele


def music(path: Path):
    """120 BPM; pozițiile sunt în cadre (12 = o bătaie). Două fișiere: cântecul (trece prin „bandă”) și notele din tăcere."""
    E, T = [], []

    def add(o, f, ch, x, v, d, up=0): o.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(o, f, k, v, d=.2): o.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))
    for a, ac, mel, fin, nota in STROFE:
        nb = len(ac)
        for i, c in enumerate(ac):
            f = a + 12 * i; b = c[0]; jos = -24 if n(b) > 57 else -12
            drum(E, f, 36, 112); drum(E, f + 6, 46, 58, .3); [drum(E, f + 3 * j, 42 if j % 2 else 70, 34 + 10 * (j % 2 == 0)) for j in range(4)]
            if i % 2: drum(E, f, 39, 96); drum(E, f, 38, 70)
            for j, up in enumerate((0, 12, 0, 12)): add(E, f + 3 * j if j < 2 else f + 6 + 3 * (j - 2), SB, b, 98 - 12 * (j % 2), .22, jos + up)  # basul sare din octavă în octavă
            for x in c: add(E, f + 6, CV, x, 66, .16); add(E, f + 9, CV, x, 46, .10); add(E, f, AC, x, 44, .95)
            if i % 2: [add(E, f + 6, TR, x, 74, .14) for x in c]
        for q, x, d in mel: add(E, a + 12 * q, ST, x, 104, d * .95); add(E, a + 12 * q, MR, x, 88, d * .8); add(E, a + 12 * q, XY, x, 50, d * .6)
        f = a + 12 * nb  # lovitura pe care se oprește banda
        drum(E, f, 36, 122); drum(E, f, 49, 88, 1.0); drum(E, f, 38, 96); add(E, f, SB, fin[0], 112, 1.0, -24 if n(fin[0]) > 57 else -12); add(E, f, ST, nota, 112, 1.0); add(E, f, MR, nota, 90, 1.0)
        for x in fin: add(E, f, TR, x, 96, 1.0); add(E, f, AC, x, 70, 1.0); add(E, f, CV, x, 70, .8)
        for d, k, v in ((-6, 38, 66), (-4.5, 38, 74), (-3, 45, 84), (-1.5, 43, 92)):  # ropotul care aduce opririle
            drum(E, f + d, k, v, .1)
    # reluarea: ropotul dinaintea primei bătăi (începe la sfârșitul filmului)
    for d, k, v in ((0, 38, 70), (1.5, 38, 78), (3, 48, 92), (4.5, 45, 102)): drum(T, d, k, v, .1)
    for j, x in enumerate(("G4", "A4", "B4", "D5")): add(T, 1.5 * j, XY, x, 74 + 5 * j, .1); add(T, 1.5 * j, MR, x, 74 + 5 * j, .1)
    for d, v in ((396, 46), (399, 56), (402, 66), (405, 76)): drum(T, d, 38, v, .1); drum(T, d + 1.5, 38, v - 14, .1)
    # tăcerea 1: albastrul urcă
    for j in range(9): add(T, 62 + 3.2 * j, MR, URCA[j], 54 + 3 * j, .2); add(T, 62 + 3.2 * j, PZ, URCA[j], 50 + 2 * j, .2, -12)
    # tăcerea 2: se clatină; cel mic îl bănuiește (doi pași pe vârfuri), apoi urcă galbenul
    for f, x in ((158, "E3"), (164, "F3"), (170, "E3"), (176, "F#3")): add(T, f, PZ, x, 92, .3); add(T, f, FG, x, 60, .22)
    for j in range(8): add(T, 158 + 3 * j, MR, URCA[j + 1], 52 + 3 * j, .2)
    # tăcerea 3: două culori, două voci; verdele se naște pe un tremolo care crește
    for j in range(9): add(T, 239 + 3.1 * j, MR, URCA[j], 44 + 2 * j, .2); add(T, 240.5 + 3.1 * j, XY, URCA[j], 28 + 2 * j, .15, 4)
    for i, (f, v) in enumerate(((269, 40), (275, 52), (281, 64), (287, 76))): add(T, f, SX, ("G4", "A4", "B4", "D5")[i], v, .52); add(T, f, SX, ("B4", "C5", "D5", "F5")[i], v, .52); [add(T, f + 1.5 * j, TM, "G2", v - 10 + 4 * j, .12) for j in range(4)]
    # răspunsurile: „ta-daa”
    for f, c in ((99, ("C5", "E5", "G5", "C6")), (185, ("F5", "A5", "C6", "F6")), (292, ("G5", "C6", "E6", "G6"))):
        for j, x in enumerate(c): add(T, f + 1.0 * j, GL, x, 82, .8); add(T, f + 1.0 * j, MR, x, 70, .3)
        for x in c[:3]: add(T, f, TR, x, 62, .55, -12)
    # tăcerea 4: cel mic e prins; fiecare bulină, o notă; apoi goarna veselă
    for f, x in ((356, "G4"), (358, "F#4")): add(T, f, FG, x, 84, .16); add(T, f, PZ, x, 78, .16)
    for i in range(len(F.BUL)): add(T, F.pop(i), XY, URCA[i], 78, .12); add(T, F.pop(i), GL, URCA[i], 52, .3, -12)
    for f, x, d in ((393, "G4", .2), (396, "C5", .22), (399, "E5", .22), (402, "G5", .45)): add(T, f, TR, x, 74, d); add(T, f, MR, x, 70, d)
    render(E, path, PROG, bpm=120, gain=.62, tail=1.2); render(T, path.with_suffix(".sub.wav"), PROG, bpm=120, gain=.62, tail=.8)


def banda_oprita(m: np.ndarray, b: float, T: float = FRANA) -> np.ndarray:
    """Ce se aude din clipa în care cineva apasă „stop”: banda încetinește până stă, iar tonul cade odată cu ea."""
    k = int(T / FPS * S.SR); u = np.arange(k) / k; poz = b / FPS * S.SR + np.cumsum((1 - u) ** 1.15); i = np.arange(len(m)); return np.stack([np.interp(poz, i, m[:, c]) for c in range(2)], 1) * ((1 - u) ** .55)[:, None]


# ---------------------------------------------------------------- sunetele
def glu(i: int, sus=1.0) -> np.ndarray:
    """Culoarea care urcă în jeleu: o înghițitură, câte puțin mai sus."""
    f = 170 * sus * 2 ** (i / 7); x = S.bloop(f, f * 2.1, .13); k = int(.035 * S.SR); y = np.zeros(len(x) + k); y[:len(x)] += x; y[k:] += .5 * S.bloop(f * 1.5, f * 2.6, .13); return y


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        """Ce trece de sfârșit se aude la început: filmul se reia."""
        k = int(round((frame % N) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = hihi / np.abs(hihi).max(); rng = np.random.default_rng(6)
    # cântecul: cântă între „start” și „stop”, apoi banda se oprește
    m = R.citeste(mu); t = R.citeste(mu.with_suffix(".sub.wav")); act = np.convolve(np.abs(m).max(1), np.ones(4410) / 4410, "same") > .02; g = 10 ** (-16.8 / 20) / (np.sqrt((m[act] ** 2).mean()) + 1e-9); at = lambda f: int(f / FPS * S.SR)  # noqa: E731
    for a, b in zip(F.START, F.STOP): y = m[at(a):at(b)].copy(); q = int(.004 * S.SR); y[:q] *= np.linspace(0, 1, q)[:, None]; put(Mz, y, a, g); put(Mz, banda_oprita(m, b), b, g)
    act = np.convolve(np.abs(t).max(1), np.ones(4410) / 4410, "same") > .01; put(Mz, t[:L], 0, 10 ** (-23.5 / 20) / (np.sqrt((t[act] ** 2).mean()) + 1e-9))
    # Blup: sare, aterizează pe bătaie; piruetele
    for a, b, h, x, sp in F.HOP:
        pan = .5 + .16 * x; put(X, S.boing(230 + 60 * h, .16, .8), a, .10 + .10 * h, pan); put(X, S.thump(.22), b, .26 + .34 * h, pan)
        if sp: put(X, S.swish((b - a) / FPS, 500, 3600, 9 + int(a) % 7), a, .20, pan)
    # cel mic: săriturile pe buton; butonul
    for a, b, h in F.SALTM:
        if h < .2: put(X, S.bloop(420, 640, .06), b, .05, .52); continue
        put(X, S.boing(420, .18, 1.0), a, .13, .52); put(X, S.whistle(700, 1250, (b - a) / FPS * .8, 6, .8), a, .05, .52); put(X, S.clack(rng, .7), b, .46, .52); put(X, poc(210, .12, b % 5), b, .50, .52); put(X, S.boing(300, .20, 1.1), b + 1, .12, .52)
    for f in F.STOP[:3]:  # jeleul încremenit tremură; notele care pică
        put(X, S.boing(150, .55, 1.1), f + 1, .30); put(X, S.boing(105, .70, .9), f + 2, .16)
        for i in range(4): put(X, S.whistle(1500 - 120 * i, 420, .34, 5, 1.3), f + 12 + 1.5 * i, .022, .3 + .13 * i); put(X, B.clinchet(1250 + 210 * i, .2), f + 24 + 2 * i, .035, .3 + .13 * i)
    # culoarea urcă; la răspuns, valul de culoare trece prin tot ringul
    for f0, f1, k in ((61, 92, 1.0), (156, 184, 1.12), (240, 268, 1.0)):
        for i in range(9): put(X, glu(i, k), f0 + i * (f1 - f0) / 9, (.20 + .012 * i) * (1 if f0 < 240 or i < 2 else .45), .5 if f0 < 240 else (.34, .66)[i % 2])  # „iese?” trebuie auzit până la capăt
    for i in range(7): put(X, glu(i + 5, 1.2), 270 + 3 * i, .16 + .02 * i)
    for f in (104, 189, 296): put(X, S.swish(.55, 380, 5200, int(f)), f, .20); put(X, fx["sparkle"], f, .14)
    for f in F.START[1:]:  # culoarea se scurge la loc în podea, muzica pornește
        put(X, S.swish(.26, 3200, 420, 31), f + 1, .16); [put(X, glu(6 - 2 * i), f + 2 + 2 * i, .10) for i in range(3)]
    # a doua oprire: se clatină, gata să cadă
    for i in range(4): u = (430, 700) if i % 2 == 0 else (700, 430); put(X, S.whistle(*u, .25, 8, 1.0), 158 + 6.04 * i, .085, .58); put(X, C.scartiit(300 + 40 * (i % 2), 420, .20, 3 + i), 158 + 6.04 * i, .07, .56)
    put(X, beee(1.08, .40), 172, .10, .74)  # o oiță scapă un „beee”
    # cel mic sare pe ring
    put(X, S.boing(420, .2, 1.1), F.PLEACA, .20, .56); put(X, S.whistle(1300, 520, .46, 6, 1.0), F.PLEACA + 1, .10, .60); put(X, S.thump(.24), F.VINE, .44, .66); put(X, S.boing(300, .18, 1.0), F.VINE + 1, .14, .66)
    for a, b, h in F.SALTR: put(X, S.boing(430, .15, .9), a, .13, .66); put(X, S.thump(.18), b, .30, .66)
    # mâna lui Blup pe la spate, „clic!”
    put(X, S.whistle(300, 760, .42, 4, 1.4), 338, .09, .46); put(X, C.scartiit(260, 420, .24, 9), 340, .05, .48); put(X, S.clack(rng, .9), F.APASA, .40); put(X, poc(190, .14, 3), F.APASA, .42); put(X, C.clic(), F.APASA, .22)
    put(X, S.boing(240, .45, 1.2), F.APASA + 1, .18, .66); put(X, S.bloop(520, 1150, .10), 357, .11, .66)  # „Stop!” se spune chiar atunci: sunetele îi fac loc
    for i in range(len(F.BUL)): put(X, S.bloop(300 + 45 * i, 760 + 70 * i, .09), F.pop(i), .24, .62 + .012 * (i % 5)); put(X, fx["pop"], F.pop(i), .10, .64)
    y = R.trece_banda(glas(hihi, .84, 1.0), 120, 1700); put(X, y / np.abs(y).max(), 383, .40, .40)
    # înapoi pe buton: zboară și cade fix pe prima bătaie
    put(X, S.boing(400, .2, 1.1), F.INAPOI, .20, .66); put(X, S.whistle(520, 1500, .62, 6, .9), F.INAPOI + 1, .11, .60)
    for i in range(6): put(X, S.bloop(1100 - 90 * i, 420, .07), 397 + 1.2 * i, .06, .62)
    put(X, S.clack(rng, .8), 6, .46, .52); put(X, poc(210, .12, 2), 6, .50, .52)

    # vocile
    G = dict(stop=1.12, blue=1.04, yellow=1.04, green=1.06)
    for (k, cine, f) in F.SAY:
        x = tunde(S.load(P / tracks[k]["audio"]), .02); x = tunde(glas(x, .97, 1.04) if cine == "M" else glas(x, 1.26, 1.0), .02)
        x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f + .4, G.get(k, 1.0), .48 if cine == "M" else .54)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .010).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .72
    e[at(348):at(362)] *= 1.07  # al patrulea „Stop!” cade pe ropotul și pe lovitura cu care se oprește cântecul
    Mz *= 1 - e; X *= 1 - 1.05 * e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return {f"{k} {f}": B.clear(parts, tracks, {k: f})[k] for k, f in SAY}


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); p = mix(tr, lg, None, o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"); print(lg, clear(p, tr))
