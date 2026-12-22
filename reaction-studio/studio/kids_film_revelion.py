"""„Când îl lași treaz până la miezul nopții” (blender/revelion.py): muzica („Auld Lang Syne”, melodie tradițională, și „Cântecul
de leagăn” de Brahms, op. 49 nr. 4, 1868, amândouă din domeniul public, cântate de orchestra noastră), efectele și singura
replică scrisă pe ecran, de la primul la ultimul cadru. Montajul propriu-zis e cel comun:

  python -m studio.kids_film_make DIR_FILM - OUT ro,en revelion"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_film_brad as B
from . import kids_film_cadou as C
from . import kids_film_make as K
from . import kids_film_sound as S
from .kids_music import n as n_, render

NUME, SETURI, N, FPS = "treaz-pana-la-miezul-noptii", ("revelion",), 456, 24
SAY = {"somn": 26, "trei": 217, "doi": 241, "ani": 379}  # la fel ca în blender/revelion.py
CLIPIRI = (353,)  # două artificii deodată luminează toată camera
CEAS, OBOSIT, PLEOAPE, NUMARA, FOCURI, ANI = 72, 96, 150, 210, 288, 372
SCRIS = {"ro": ("Când îl lași treaz", "până la miezul nopții"), "en": ("When you let them", "stay up until midnight")}
CL, TB, TU, AC, GL, PZ, BC, VI, TI, MB, CE, CH, BR, FL, HP = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15  # canalele
PROG = {CL: 71, TB: 56, TU: 58, AC: 21, GL: 9, PZ: 45, BC: 70, VI: 48, TI: 47, MB: 10, CE: 8, CH: 14, BR: 61, FL: 72, HP: 46}
# „Auld Lang Syne”, în fa: (nota, câte pătrimi); prima e în afara măsurii
SYNE = (("C4", 1), ("F4", 1.5), ("F4", .5), ("F4", 1), ("A4", 1), ("G4", 1.5), ("F4", .5), ("G4", 1), ("A4", 1), ("F4", 1.5), ("F4", .5), ("A4", 1), ("C5", 1), ("D5", 3), ("D5", 1),
        ("C5", 1.5), ("A4", .5), ("A4", 1), ("F4", 1), ("G4", 1.5), ("F4", .5), ("G4", 1), ("A4", 1), ("F4", 1.5), ("D4", .5), ("D4", 1), ("C4", 1), ("F4", 3))
ACORD = {"F": ("F2", ("A3", "C4", "F4")), "C7": ("C2", ("Bb3", "C4", "E4")), "Bb": ("Bb1", ("Bb3", "D4", "F4")), "Dm": ("D2", ("A3", "D4", "F4"))}
ARM = ("F", "C7", "F", "Bb", "F", "C7", "Dm", "F")  # câte un acord pe măsură


def n(x: str) -> int: return n_(x[0] + x[2:]) - 1 if x[1] == "b" else n_(x)  # „Bb3” = si bemol


# ---------------------------------------------------------------- muzica
class Partitura:
    """120 BPM, o bătaie = 12 cadre; pozițiile sunt în cadre."""

    def __init__(s): s.E = []

    def add(s, f, ch, x, v, d): s.E.append((max(0, f / 12), ch, n(x) if isinstance(x, str) else int(x), int(min(127, max(1, v))), d))

    def drum(s, f, k, v, d=.2): s.E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))

    def scrie(s, path, tail=.6): render(s.E, path, PROG, bpm=120, gain=.62, tail=tail); return citeste(path)


def citeste(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ar", str(S.SR), "-ac", "2", "-f", "f32le", "-"], check=True, capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)


def banda(x: np.ndarray, *puncte) -> np.ndarray:
    """O bandă de magnetofon: puncte = (secunda din film, viteza). Mai repede urcă tonul, mai încet îl coboară."""
    t = np.arange(int(puncte[-1][0] * S.SR)) / S.SR; v = np.interp(t, [p[0] for p in puncte], [p[1] for p in puncte]); p = np.clip(np.cumsum(v) - v[0], 0, len(x) - 2); i = p.astype(int); w = (p - i)[:, None]; return x[i] * (1 - w) + x[i + 1] * w


def petrecere(P: Partitura, t0=6, q=6, v=100, masuri=7):
    """Refrenul, repede, ca o polcă: tuba pe timp, acordeonul între timpi, clarinetul, trompeta și clopoțeii pe melodie."""
    f = t0
    for i, (x, d) in enumerate(SYNE):
        P.add(f, CL, n(x) + 12, v - 4, d * q / 12 * .86); P.add(f, TB, x, v - 14, d * q / 12 * .74); P.add(f, GL, n(x) + 24, v - 14, d * q / 12); f += d * q
    for m in range(masuri):
        a = t0 + q + m * 4 * q; lo, ac = ACORD[ARM[m]]; b5 = n(lo) + (7 if n(lo) < n("F2") else -5)
        for k in range(2):
            P.add(a + 2 * k * q, TU, lo if k == 0 else b5, v, .34); P.add(a + 2 * k * q, PZ, n(lo) + 12 if k == 0 else b5 + 12, v - 18, .3); P.drum(a + 2 * k * q, 36, v); P.drum(a + (2 * k + 1) * q, 38, v - 34); P.drum(a + (2 * k + 1) * q, 54, v - 24)
            [P.add(a + (2 * k + 1) * q, AC, x, v - 24, .26) for x in ac]; [P.add(a + (2 * k + 1) * q, PZ, x, v - 30, .2) for x in ac[1:]]
            for j in range(4): P.drum(a + (2 * k + j / 2) * q, 42, (60, 34, 50, 34)[j], .06)


def music(path: Path):
    """Cântecul de Anul Nou obosește odată cu Blup: polcă la 9, banda se grăbește cu acele ceasului, apoi se târăște. Tremolo cât
    își ține pleoapele, rulou de tobe la numărătoare… care adoarme și el. La miezul nopții, cântecul de leagăn de Brahms: nota lui
    cea mai de sus cade exactă pe „La mulți ani!”."""
    L = int(S.SR * N / FPS); X = np.zeros((L, 2)); tmp = path.with_name(path.stem + "_p.wav"); s_ = lambda f: f / FPS  # noqa: E731

    def pune(x, f, g=1.0, intra=0.0, iese=.02):
        k = int(s_(f) * S.SR); x = x[:L - k].copy() * g; m = len(x); i, j = int(intra * S.SR), max(1, int(iese * S.SR))
        if i: x[:i] *= np.linspace(0, 1, i)[:, None]
        x[-j:] *= np.linspace(1, 0, j)[:, None]; X[k:k + m] += x
    # 1–2. ora 9: petrecere; la ceas banda o ia la goană, apoi se poticnește
    P = Partitura(); petrecere(P); [P.drum(1.5 * i, 38, 44 + 9 * i, .06) for i in range(4)]; P.drum(6, 49, 84, 1.2); P.drum(60, 49, 78, 1.0)
    pune(banda(P.scrie(tmp), (0, 1), (s_(71), 1), (s_(84), 2.1), (s_(90), 2.2), (s_(96), .32), (s_(98), .10)), 0, 1.0, 0, .10)
    # 3. ora 11 și jumătate: același cântec, târât de un fagot; capul cade odată cu nota; tresare
    P = Partitura(); f = 0
    for x, d in SYNE[:9]: P.add(f, BC, n(x) - 12, 92, d * .98); P.add(f, TU, n(x) - 24, 58, d * .9); P.add(f, MB, n(x) + 12, 62, d); f += 12 * d
    for f in (12, 36, 60): P.add(f, PZ, "F2", 78, .3); [P.add(f + 12, PZ, x, 56, .2) for x in ("A3", "C4")]
    pune(banda(P.scrie(tmp), (0, .94), (.6, .84), (1.2, .92), (s_(30), .84), (s_(38), .62), (s_(42), .16)), 96, 1.0, .02, .05)
    P = Partitura(); [P.add(0, ch, x, v, .16) for ch, x, v in ((TB, "C6", 92), (TB, "F#5", 84), (PZ, "C5", 110), (PZ, "F#4", 104), (GL, "F#6", 90))]; P.drum(0, 38, 92); P.drum(0, 55, 86, .5)
    [P.add(a, PZ, x, 74, .12) for a, x in ((4, "F3"), (7.5, "C3"))]; pune(P.scrie(tmp), 139.5)
    # 4. pleoapele: tic-tac pe corzi ciupite, tremolo care se încordează; când scapă degetul, se face gol
    P = Partitura()
    for i, x in enumerate(("F3", "C4", "E3", "C4", "Eb3", "C4", "D3", "Bb3", "Db3", "Bb3")):
        a = 6 * i
        if a not in (24, 30): P.add(a, PZ, x, 84, .14); P.drum(a, 76 if i % 2 == 0 else 77, 58)
    for a, b, q in ((0, 22, ("F4", "Ab4", "C5")), (37, 53, ("E4", "G4", "Bb4", "Db5"))):
        for k in range(int((b - a) / 1.5)): [P.add(a + 1.5 * k, VI, n(x), 34 + 1.6 * k + 6 * (k % 2), .11) for x in q]
    [P.add(34 + .8 * i, FL, x, 84, .08) for i, x in enumerate(("C5", "E5", "G5", "C6"))]; [P.add(56 + .4 * i, GL, x, 92, .5) for i, x in enumerate(("G6", "C7"))]; [P.add(56, PZ, x, 104, .2) for x in ("C4", "E4", "G4", "C5")]; P.drum(56, 38, 70)
    pune(P.scrie(tmp), PLEOAPE)
    # 5. numărătoarea: tobă mică și timpan, tot mai tare… și adorm și ele
    P = Partitura(); f, pas, i = 0.0, .75, 0
    while f < 71:
        u = min(1.0, f / 50); z = max(0.0, (f - 50) / 21); v = (30 + 74 * u) * (1 - .82 * z); P.drum(f, 38, v - 10 * (i % 2), .06)
        if i % 2 == 0: P.add(f, TI, "C2", v + 6, .12)
        i += 1; pas = .75 if z == 0 else .75 + 6.5 * z ** 1.5; f += pas
    for f, q, v in ((6, ("C4", "E4", "G4", "Bb4"), 86), (30, ("D4", "F4", "G4", "B4"), 98)): [P.add(f, BR, x, v, .5) for x in q]; [P.add(f + 12, PZ, x, v - 18, .2) for x in q]; P.add(f, CH, "C5", 96, 1.6); P.add(f, GL, "C7", 84, .6); P.add(f, TU, "C2", v, .5)
    for k in range(30): [P.add(2 * k, VI, x, 30 + 1.5 * k, .15) for x in ("C5", "E5", "Bb5")] if 2 * k < 50 else None
    [P.add(52 + 3.4 * i, BC, x, 78 - 9 * i, .30) for i, x in enumerate(("Bb3", "A3", "Ab3", "G3", "E3"))]; pune(P.scrie(tmp), NUMARA)
    # 6. miezul nopții: cântecul de leagăn, în 3/4 (o măsură = 36 de cadre); suflătoarea cade pe primul timp
    P = Partitura(); [P.add(0, CH, x, v, 3.0) for x, v in (("F4", 108), ("F3", 100))]; P.add(0, TI, "F2", 108, 1.0); P.drum(0, 49, 66, 2.0)
    for f, x, d in ((0, "A5", .5), (6, "A5", .5), (12, "C6", 1.5), (30, "A5", .5), (36, "A5", 1.0), (48, "C6", 2.0), (72, "A5", .5), (78, "C6", .5)): P.add(f, MB, x, 104, d + .4); P.add(f, CE, x, 84, d); P.add(f, HP, n(x) - 12, 58, d)
    for f, lo, q in ((12, "F3", ("A3", "C4")), (48, "F3", ("A3", "C4"))): P.add(f, HP, lo, 84, 1.6); [P.add(f + 12 * k, HP, x, 60, .9) for k in (1, 2) for x in q]
    [P.add(8, VI, x, 40, 6.2) for x in ("F3", "A3", "C4", "F4")]; [P.add(66, VI, x, 50, 1.4) for x in ("C4", "Eb4", "A4")]; pune(P.scrie(tmp, 1.2), FOCURI, 1.0, 0, .3)
    # 7. „La mulți ani!”: nota de sus a leagănului, cu toată fanfara; refrenul… și adoarme și banda
    P = Partitura(); [P.add(0, ch, x, v, .7) for ch, v, q in ((BR, 108, ("F3", "A3", "C4", "F4")), (TB, 112, ("A4", "C5", "F5")), (VI, 84, ("F4", "A4", "C5"))) for x in q]; P.add(0, TU, "F2", 112, .6); P.add(0, TI, "F2", 120, .8); P.drum(0, 49, 120, 1.8); P.drum(0, 36, 118); [P.add(.7 * i, GL, x, 104, .8) for i, x in enumerate(("F5", "A5", "C6", "F6"))]
    Q = Partitura(); petrecere(Q, 6, 6, 104, 8); P.E += [(b - 8.5 + .5, c, x, v, d) for b, c, x, v, d in Q.E if 8.5 <= b < 14.6]  # de la „For auld lang syne”
    pune(banda(P.scrie(tmp), (0, 1), (s_(37), 1), (s_(45), .74), (s_(53), .30), (s_(56), .08)), ANI, 1.0, 0, .08)
    P = Partitura()
    for f, x, d in ((3, "A5", .5), (9, "A5", .5), (15, "C6", 1.4)): P.add(f, MB, x, 92, d + .4); P.add(f, CE, x, 72, d)
    [P.add(3, VI, x, 36, 2.0) for x in ("F3", "A3", "C4")]; P.add(15, HP, "F3", 66, 1.0); pune(P.scrie(tmp, .8), 432, 1.0, .05, .03)
    tmp.unlink(missing_ok=True); S.save(path, X / max(1.0, np.abs(X).max() / .95))


# ---------------------------------------------------------------- efecte
def trece_banda(x, lo, hi, k=2):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(k, [lo, hi], "band", fs=S.SR, output="sos"), x)


def suflatoare(dur: float, f0=392.0, urca=.07, cade=.10, tarie=1.0, seed=1, tine=False) -> np.ndarray:
    """Suflătoarea de petrecere: ancia bâzâie („fiiu!”) cât se desface hârtia, tonul cade când se strânge la loc."""
    t = np.arange(int(S.SR * dur)) / S.SR; u = np.minimum(1, t / urca); c = np.clip((t - (dur - cade)) / cade, 0, 1) * (0 if tine else 1); f = f0 * (.62 + .38 * u ** .6) * (1 - .34 * c ** 1.4) * (1 + .010 * np.sin(2 * np.pi * 6.1 * t) + .004 * np.sin(2 * np.pi * 31 * t)); ph = np.cumsum(f) / S.SR; p = ph % 1
    r = np.random.default_rng(seed); x = np.where(p < .34, np.sin(np.pi * p / .34), -.35) + .20 * np.sin(4 * np.pi * ph); x = np.tanh(1.8 * x) + .10 * r.standard_normal(len(t)); y = trece_banda(x, 700, 2100) * 1.0 + trece_banda(x, 260, 700) * .8 + trece_banda(x, 2400, 5200) * .45
    e = np.minimum(1, t / .028) * (1 - c) ** .8 * (.86 + .14 * np.exp(-t / .12)) * np.minimum(1, (dur - t) / (.004 if tine else .02)); return y * e * .62 * tarie


def hartie(dur: float, seed: int, sens=1) -> np.ndarray:
    """Sulul de hârtie care se desface sau se strânge: „frrrt”."""
    t = np.arange(int(S.SR * dur)) / S.SR; r = np.random.default_rng(seed); u = t / dur; k = (46 + 70 * (u if sens > 0 else 1 - u)); g = .35 + .65 * (np.sin(2 * np.pi * np.cumsum(k) / S.SR) > .2); return trece_banda(r.standard_normal(len(t)) * g, 1500, 8200) * np.sin(np.pi * u) ** .6 * .5


def sforait(dur: float, seed: int) -> np.ndarray:
    """Trage aer pe nas, cu un hârâit mic și moale."""
    t = np.arange(int(S.SR * dur)) / S.SR; u = t / dur; r = np.random.default_rng(seed); f = 25 + 9 * u; h = np.maximum(0, np.sin(2 * np.pi * np.cumsum(f) / S.SR)) ** 2; x = trece_banda(r.standard_normal(len(t)), 240, 900) * (.18 + .82 * h) + .30 * trece_banda(r.standard_normal(len(t)), 1200, 3600) * (.5 + .5 * h); return x * np.sin(np.pi * u ** .8) ** 1.2 * .8


def cascat(dur=1.18) -> np.ndarray:
    """Căscatul lui Blup, cu glasul lui: „Uau!” întins de trei ori se aude „aaaaah”, același în ambele limbi („Wow!” ar rămâne „wow”)."""
    x = S.load(K.PUB / "kids" / "v" / "ro" / "c_wow.mp3"); e = np.convolve(np.abs(x), np.ones(441) / 441, "same"); a = np.flatnonzero(e > .02 * e.max() + .004); x = x[a[0]:a[-1]]; T = len(x) / S.SR / (dur + .12)
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(S.SR), "-ac", "1", "-i", "-", "-af", f"rubberband=tempo={T:.4f}:pitch=0.90:formant=preserved:transients=smooth:smoothing=on:window=long,highpass=f=170,lowpass=f=5200", "-f", "f32le", "-ar", str(S.SR), "-"],
                                     input=x.astype(np.float32).tobytes(), check=True, capture_output=True).stdout, np.float32).astype(float)[3400:-4600]  # fără pocnetele de la capetele filtrului
    y = banda(np.stack([y, y], 1), (0, 1), (dur * .5, .97), (dur * .93, .80))[:, 0]; m = len(y); u = np.arange(m) / m; g = np.sqrt(np.convolve(y ** 2, np.ones(4410) / 4410, "same")) + .015; y = y / g ** .75  # nivel mai egal: nu „Uau!”, ci un oftat lung
    y *= np.sin(np.pi * u) ** .7 * np.clip(np.minimum(u, 1 - u) * dur / .06, 0, 1) ** 2; r = np.random.default_rng(6); y = y / np.abs(y).max() + .05 * trece_banda(r.standard_normal(m), 900, 4200) * np.sin(np.pi * u) ** .8; return y * .62


def tic(greu=1.0, jos=False) -> np.ndarray:
    """Pendula: „toc”, lemn plin."""
    t = np.arange(int(S.SR * .14)) / S.SR; f = 520 if jos else 690; r = np.random.default_rng(3); return (np.sin(2 * np.pi * f * t) * np.exp(-t / .016) + .55 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t / .008) + .30 * r.standard_normal(len(t)) * np.exp(-t / .0022) + .6 * np.sin(2 * np.pi * 172 * t) * np.exp(-t / .030)) * np.minimum(1, t / .0008) * .52 * greu


def dang(f=349.2, dur=2.6) -> np.ndarray:
    """Bătaia ceasului: un clopot rotund."""
    t = np.arange(int(S.SR * dur)) / S.SR; return sum(a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t / d) for a, k, d in ((1, 1, 1.1), (.65, 2.0, .8), (.45, 2.76, .5), (.30, 5.4, .22), (.5, .5, 1.3))) * np.minimum(1, t / .002) * .34


def racheta(dur=.45, f0=700, f1=2500, seed=1) -> np.ndarray:
    """Racheta care urcă: „fiuuu”."""
    t = np.arange(int(S.SR * dur)) / S.SR; u = t / dur; f = f0 * (f1 / f0) ** (u ** .8) * (1 + .010 * np.sin(2 * np.pi * 17 * t)); r = np.random.default_rng(seed); return (np.sin(2 * np.pi * np.cumsum(f) / S.SR) * .55 + trece_banda(r.standard_normal(len(t)), 1800, 6000) * .30) * np.sin(np.pi * u ** .7) ** 1.1 * .6


def bum(seed=1, dur=1.5, mare=1.0) -> np.ndarray:
    """Artificiul văzut prin geam: bubuit rotund, departe, apoi scântei care trosnesc."""
    t = np.arange(int(S.SR * dur)) / S.SR; r = np.random.default_rng(seed); f = 38 + 74 * np.exp(-t / .06); x = np.sin(2 * np.pi * np.cumsum(f) / S.SR) * np.exp(-t / .19) * 1.0 + trece_banda(r.standard_normal(len(t)), 70, 620) * np.exp(-t / .13) * 1.3 + trece_banda(r.standard_normal(len(t)), 500, 2200) * np.exp(-t / .045) * .5
    for _ in range(46): i = int((.16 + r.gamma(2.2, .16)) * S.SR); k = int(r.uniform(40, 160)); x[i:i + k] += (r.standard_normal(k) * np.hanning(k) * r.uniform(.05, .26))[:max(0, len(x) - i)] if i + k < len(x) else 0
    return x * np.minimum(1, t / .002) * mare


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); M = np.zeros((L, 2)); F = np.zeros((L, 2)); V = np.zeros(L); P = K.PUB; nota = C.nota

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(frame / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        if dst.ndim == 1: dst[k:k + m] += x[:m]
        else: x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "magic": "kids/m/magic.wav"}.items()}
    put(M, citeste(mu), 0); M *= 10 ** (-18.5 / 20) / (np.sqrt((M ** 2).mean()) + 1e-9)
    # 1. suflătoarea era deja desfăcută (din ultimul cadru): se strânge; țopăie pe fiecare bătaie
    q = suflatoare(1.0, nota("F4"), .001, .16); put(F, q[-int(13 / FPS * S.SR):], 0, .52, .40); put(F, hartie(.16, 1, -1), 10, .30, .36); put(F, fx["pop"], 13, .22, .4)
    for i, f in enumerate((24, 36, 48, 60)): put(F, S.thump(.16), f, .42); put(F, S.boing(178 + 16 * i, .26, .9), f, .17)
    put(F, S.swish(.22, 700, 5200, 5), 13, .14, .6); put(F, S.swish(.22, 700, 5200, 6), 56.5, .14, .6)
    put(F, suflatoare(.46, nota("A4"), .06, .02), 61.5, .56, .60); put(F, hartie(.13, 2), 61.5, .30, .64)
    for i, f in enumerate((2, 7, 15, 22)): put(F, C.fosnet(.30, 90 + i, 2600, 12000, 30), f, .08, .3 + .13 * i)
    # 2. ceasul: acele o iau la goană, se opresc cu un arc; bate jumătatea
    for i in range(17): u = i / 16; put(F, tic(1.0, i % 2), 74.2 + 18.4 * (u ** .78), .30 + .16 * np.sin(np.pi * u))
    put(F, S.swish(.95, 500, 4600, 7), 73, .26); put(F, S.whistle(380, 1250, .72, 9, .8), 74, .07); put(F, S.boing(240, .5, 2.4), 92.6, .20); put(F, dang(nota("C5"), 1.6), 96, .34, .62)
    # 3. cască, îi cade capul, tresare, se uită în jur
    put(F, S.swish(.42, 260, 1500, 8), 103.5, .20); put(F, cascat(), 106.5, .62); put(F, S.swish(.4, 240, 1100, 9), 124, .13)
    for i, f in enumerate((98, 117)): put(F, C.scartiit(300 + 40 * i, 240 + 30 * i, .3, i), f, .05)
    put(F, S.whistle(760, 240, .46, 4, 1.5), 127.5, .15); put(F, S.thump(.2), 137, .46); put(F, S.boing(130, .3, .5), 137, .16)
    put(F, S.bloop(300, 1150, .12), 139, .42); put(F, S.boing(260, .45, 2.2), 139.3, .26); put(F, S.bloop(520, 640, .07), 143, .32, .3); put(F, S.bloop(640, 780, .07), 147, .32, .7)
    # 4. degetele întind pleoapele: gumă care scârțâie; una scapă
    put(F, C.scartiit(520, 1180, .20, 2), 150, .20); put(F, S.bloop(360, 900, .09), 153, .32)
    for i, f in enumerate((158, 165.5)): put(F, S.bloop(600 + 90 * i, 700 + 110 * i, .06), f, .30, .3 + .4 * i)
    for i in range(7): put(F, C.scartiit(1180 + 30 * (i % 2), 1210, .06, i), 156 + 2.1 * i, .035)
    put(F, fx["pop"], 171, .45, .36); put(F, S.whistle(1300, 300, .26, 5, 1.1), 171, .24, .36); put(F, S.bloop(480, 230, .10), 174, .45, .36)
    put(F, C.scartiit(430, 1250, .20, 5), 183.5, .24, .36); put(F, S.bloop(380, 1000, .10), 187.4, .42, .36)
    put(F, C.scartiit(1100, 420, .52, 6), 190, .15); put(F, S.whistle(820, 350, .52, 4, 1.3), 190, .08); put(F, S.bloop(330, 1250, .11), 204.6, .46); put(F, S.boing(280, .32, 1.4), 206, .22)
    # 5. „Trei!… Doi…”: secundarul bate; în loc de „unu”, adoarme
    for i, f in enumerate((216, 240, 264)): put(F, tic(1.0, i % 2), f, (.86, .90, 1.05)[i], .66); put(F, tic(.6, i % 2), f + .7, .30, .7)
    for i, f in enumerate((228, 252, 276)): put(F, tic(.6, True), f, .34, .66)
    put(F, S.boing(200, .32, 1.2), 215, .20); put(F, S.thump(.14), 223, .36); put(F, S.bloop(520, 300, .12), 258, .30, .45); put(F, S.bloop(440, 230, .14), 263, .32, .45); put(F, S.swish(.42, 220, 1300, 12), 262, .16)
    put(F, S.whistle(700, 190, .46, 3, 1.4), 270, .14); put(F, S.thump(.42), 282, .70); put(F, S.boing(96, .7, 1.2), 282, .24); put(F, racheta(.50, 620, 2300, 1), 275.5, .20, .3)
    # 6. miezul nopții: ceasul bate, cerul bubuie încet după geam, iar suflătoarea sforăie pe primul timp al leagănului
    put(F, dang(nota("F4"), 2.8), FOCURI, .46, .62); put(F, dang(nota("F3"), 2.8), FOCURI, .26, .62)
    for i, (f, pan, g) in enumerate(((288, .26, 1.0), (301, .56, .62), (314, .22, .60), (327, .46, .72), (340, .24, .70), (353, .58, .60), (430, .30, .42), (443, .5, .42))):
        put(F, bum(20 + i, 1.5, g), f, .62, pan)
        if f not in (288, 430, 443): put(F, racheta(.42, 640 + 60 * i, 2100 + 130 * i, 30 + i), f - 10, .085, pan)
    for i, (f, d) in enumerate(((290, .40), (325, .42), (361, .42))): put(F, sforait(d, 50 + i), f, .42, .46)
    for i, f in enumerate((301, 337)): put(F, suflatoare(.62, nota("C5"), .16, .24, .8, 3 + i), f, .46, .42); put(F, hartie(.19, 10 + i), f, .24, .40); put(F, hartie(.24, 14 + i, -1), f + 13, .24, .40); put(F, fx["pop"], f + 18.6, .14, .42)
    # 7. sare în sus: „La mulți ani!”, confetti, „2027” din scântei… și adoarme la loc
    put(F, S.boing(140, .6, 2.6), 375, .34, .56); put(F, S.whistle(420, 1500, .30, 8, .8), 375, .16, .56); put(F, fx["pop"], 374, .55, .4); put(F, fx["pop"], 377, .5, .66); put(F, fx["pop"], 375.4, .4, .52); put(F, C.fosnet(1.1, 95, 2600, 12000, 46), 376, .20); put(F, S.swish(.6, 1500, 9500, 21), 374, .28, .3)
    put(F, fx["magic"], 374, .20, .3); put(F, fx["sparkle"], 384, .26, .34); put(F, S.thump(.3), 390, .62, .56); put(F, S.boing(170, .4, 1.4), 390, .20, .56); put(F, S.thump(.2), 402.5, .42, .56)
    for i in range(16): put(F, B.clinchet(2500 + 260 * ((i * 7) % 9), .3), 378 + i * 2.6, .040, .16 + .03 * i)
    put(F, C.fosnet(.9, 96, 3000, 13000, 34), 418, .12, .3); put(F, S.whistle(760, 210, .52, 4, 1.4), 413, .15, .58); put(F, S.thump(.4), 426, .64, .58); put(F, S.boing(100, .6, 1.2), 426, .22, .58)
    q = suflatoare(1.4, nota("F4"), .16, .1, .9, 9, True); put(F, q[:int(22.4 / FPS * S.SR)], 434, .50, .42); put(F, hartie(.20, 20), 434, .28, .40)

    # vocea
    def clip(k): return S.load(P / "kids" / "v" / lang / f"r_{k}.mp3")

    def fade(x, a=.006, b=.02): x = x.copy(); i, j = int(a * S.SR), int(b * S.SR); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
    for k, f in SAY.items():
        x = clip(k)
        if k == "doi": d = len(x) / S.SR; x = banda(np.stack([x, x], 1), (0, .94), (d * .3, .90), (d * .75, .70), (d * 1.24, .58))[:, 0]  # îi cade glasul de somn
        put(V, fade(x), f, 1.0)
    act = np.abs(V) > .02; V *= 10 ** (-15.0 / 20) / (np.sqrt((V[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    t = np.arange(L) / S.SR * FPS; e = np.minimum(.76, .56 * e * np.where((t < CEAS) | (t > ANI), 1.32, 1.0)[:, None]); M *= 1 - e; F *= 1 - e; X = M + F + np.stack([V, V], 1); X = np.tanh(X * 1.05) / 1.05; S.save(out, X); return {"muzica": M.mean(1), "efecte": F.mean(1), "voce": V}


def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    im = im.convert("RGBA"); im.alpha_composite(B.eticheta(SCRIS[lang]), (0, 262)); return im


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / "muzica.wav"); print(lg, B.clear(mix(tr, lg, Path("-"), o / "muzica.wav", o / f"mix_{lg}.wav"), tr, SAY))
