"""„Care e contrariul?” (blender/contrarii.py): muzica proprie, efectele și ce e scris pe ecran. O singură melodie, care își joacă
și ea contrariile: la tubă când e MARE, pe cutia muzicală când e mic, lălăită la soare, înghețată sub nor, în dansul plajei la DA.
Cuvintele fac ce spun: „mic” e mic, CALD se topește, RECE tremură, JOS cade, NU crește. Montajul e cel comun:

  python -m studio.kids_film_make DIR_FILM - OUT ro,en contrarii"""
from __future__ import annotations

import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import kids_film_amestec as A
from . import kids_film_brad as B
from . import kids_film_cadou as C
from . import kids_film_make as K
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_film_stranut import limita
from .kids_music import n, render

NUME, SETURI, N, FPS = "care-e-contrariul", ("contrarii",), 528, 24
SAY = {"mare": 7, "intreb": 27, "mic": 114, "cald": 148, "rece": 219, "sus": 268, "jos": 345, "da": 388, "nu": 457}  # la fel ca în blender/contrarii.py
NU = (457, 469, 481)
POC, PLOP, NINGE, GULP, CADE, SPLASH, BOC = 84, 111, 208, 315, 321, 336, 366
SCRIS = {"ro": ("Care e contrariul?",), "en": ("What's the opposite?",)}
FINAL = {"ro": ("cuvântul lui preferat",), "en": ("his favorite word",)}
WORDS = {"ro": (("MARE", "mic"), ("CALD", "RECE"), ("SUS", "JOS"), ("DA", "NU!")), "en": (("BIG", "small"), ("HOT", "COLD"), ("UP", "DOWN"), ("YES", "NO!"))}
CERNEALA = {"mare": (233, 48, 118), "mic": (150, 84, 214), "cald": (238, 74, 18), "rece": (24, 122, 232), "sus": (14, 152, 205), "jos": (176, 104, 30), "da": (30, 166, 70), "nu": (226, 26, 44), "?": (96, 62, 168)}
# Ce facem din glasul lui Blup la fiecare cuvânt: (cât de gros sau subțire, cât de repede). La fel ca în blender/contrarii.py, unde gura
# se mișcă după aceleași numere (verificat în kids_check).
GLAS = {"en": {"mare": (.80, .66), "mic": (1.36, .92), "cald": (.94, .80), "rece": (1.06, .90), "sus": (1.12, .82), "jos": (.90, .92)},
        "ro": {"mare": (.72, .70), "mic": (1.40, .90), "cald": (.93, .76), "rece": (1.06, .92), "sus": (1.10, .85), "jos": (.90, .92)}}
TU, BR, FG, CE, SP, MB, GT, PZ, HP, TD, TI, ST, MT, GL, PC = 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14
PROG = {TU: 58, BR: 61, FG: 70, CE: 8, SP: 114, MB: 12, GT: 24, PZ: 45, HP: 46, TI: 47, ST: 44, MT: 59, GL: 9, PC: 72}
AC = {"C": ("C4", "E4", "G4"), "F": ("C4", "F4", "A4"), "G": ("B3", "D4", "G4"), "Am": ("C4", "E4", "A4")}
MOTIV = (("C", 0, .5), ("E", .5, .5), ("G", 1, .5), ("A", 1.5, .5), ("G", 2, 1), ("E", 3, .5), ("C", 3.5, .5))  # o măsură


# ---------------------------------------------------------------- muzica
def music(path: Path):
    """120 BPM, pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))

    def motiv(a, ch, oct_, v, x=1.0, up=0, leg=.9, pana=99):
        """Melodia filmului, pornită la cadrul a; x = de câte ori mai repede."""
        for h, s, d in MOTIV:
            if s < pana: add(a + 12 * s / x, ch, f"{h}{oct_}", v, d / x * leg, up)
    # MARE: pași de uriaș, melodia la tubă
    for x, v in (("C1", 118), ("C2", 124), ("G2", 104)): add(0, TU, x, v, .9)
    for x in ("C3", "G3", "C4", "E4"): add(0, BR, x, 104, .5)
    drum(0, 49, 112, 1.6); drum(0, 36, 127); add(0, TI, "C2", 122, 1.0); drum(4, 41, 118)
    motiv(12, TU, 2, 108); motiv(12, FG, 2, 74)
    for i in range(4): drum(12 + 12 * i, 36, 104 if i % 2 == 0 else 84); drum(12 + 12 * i, 41, 66); [add(18 + 12 * i, MB, x, 58, .25) for x in AC["CFCG"[i]]]; drum(18 + 12 * i, 70, 46); drum(12 + 12 * i, 70, 30)
    # așteaptă răspunsul: ceasul de lemn, corzile stau la pândă, apoi balonul se umflă
    for i, f in enumerate(range(60, 84, 6)): drum(f, 76 if i % 2 == 0 else 77, 74)
    for x in ("B3", "D4", "F4"): add(60, ST, x, 58, 1.0); add(72, ST, x, 82, .98, 1)
    for i in range(9): drum(75 + i, 38, 26 + 8 * i, .08); add(75 + i, TI, "G2", 46 + 7 * i, .1)
    # balonul scapă: melodia se rostogolește în jos, tot mai mică
    for i, x in enumerate(("G6", "E6", "C6", "D6", "B5", "G5", "A5", "F5", "D5", "E5", "C5", "A4", "B4", "G4", "E4", "F4", "D4", "B3")): add(85 + 1.3 * i, PC if i % 2 else MB, x, 78 - 1.5 * i, .12); drum(85 + 1.3 * i, 60 if i % 2 else 61, 60 - i)
    # mic: aceeași melodie, pe cutia muzicală
    add(PLOP, GL, "C7", 92, .6); drum(PLOP, 81, 70, .5); motiv(117, CE, 6, 88, 2.0); motiv(117, GL, 6, 38, 2.0)
    for i in range(4): add(117 + 6 * i, PZ, ("C5", "G4", "C5", "G4")[i], 40, .2); drum(120 + 6 * i, 70, 24)
    # CALD: moleșeală; trompeta cu surdină alunecă în jos
    for i, (f, c) in enumerate(((144, "C"), (168, "F"), (192, "G"))):
        for j, x in enumerate(AC[c]): add(f + 1.6 * j, GT, x, 62, 1.7); add(f + 1.6 * j, GT, x, 40, 1.7, 12)
        add(f, TU, ("C2", "F2", "G2")[i], 74, 1.4)
    for f, x, d in ((162, "E4", .5), (167, "D#4", .3), (170, "D4", .9), (182, "G4", .5), (187, "F#4", .3), (190, "F4", .7)): add(f, MT, x, 60, d)
    for i in range(10): drum(144 + 6 * i, 70, 30 if i % 2 else 44)
    # vine norul: pe vârfuri, apoi tremură totul
    for i, x in enumerate(("G4", "A4", "B4", "C5", "D5", "E5")): add(174 + 4 * i, PZ, x, 56 + 3 * i, .2); add(176 + 4 * i, HP, x, 40 + 3 * i, .3, 12)
    for x in ("G4", "B4", "D5"): add(198, ST, x, 74, .84)
    for i in range(6): drum(202 + i, 38, 34 + 11 * i, .08)
    drum(NINGE, 49, 104, 1.3); drum(NINGE, 36, 124); add(NINGE, TI, "D2", 112, .6); [add(NINGE, BR, x, 86, .25) for x in ("D3", "F3", "G#3")]
    # RECE: gheață, clopoței, dinți care clănțăne
    for i, x in enumerate(("C7", "B6", "G6", "E6", "D#6", "B5")): add(NINGE + 3 + 2 * i, GL, x, 84 - 5 * i, .4)
    for i, x in enumerate(("E6", "B5", "G5", "B5", "D#6", "B5", "G5", "B5")): add(222 + 5 * i, CE, x, 66, .5); add(222 + 5 * i, GL, x, 28, .4)
    for x in ("E5", "B5"): add(216, ST, x, 54, 3.7)
    for i in range(24): drum(217 + 1.5 * i + (3 if i > 11 else 0), 76 if i % 2 else 77, 34 + (i * 7) % 16, .06)
    for f in (216, 240): drum(f, 81, 56, .6); add(f, FG, "E2", 62, .4)
    # SUS: se înalță; tobele de tablă din Caraibe duc melodia
    for i, x in enumerate(("C4", "E4", "G4", "C5", "E5", "G5", "C6", "E6", "G6", "C7")): add(262 + 1.5 * i, HP, x, 46 + 4 * i, .5)  # încet: aici spune „Sus!”
    drum(264, 49, 54, 1.0); drum(264, 36, 96)
    motiv(270, SP, 5, 112, 1.5, 5, 1.1); motiv(270, GL, 6, 44, 1.5, 5); motiv(270, MB, 4, 64, 1.5, 5)
    for i in range(6): drum(270 + 6 * i, 54, 48); drum(273 + 6 * i, 70, 36); [add(270 + 6 * i, GT, x, 52, .3, 12) for x in AC["F" if i % 4 < 2 else "C"]]
    for x in ("F2", "C3", "F2"): add(270 + 12 * ("F2", "C3", "F2").index(x), TU, x, 82, .4)
    # se uită în jos: nu mai cântă nimeni, numai un fagot
    add(304, FG, "F3", 78, .35); add(309, FG, "E3", 74, .5)
    for i, f in enumerate((312, 318)): add(f, PZ, ("C4", "B3")[i], 60, .2); drum(f, 76 if i == 0 else 77, 58)
    for i in range(15): add(CADE + i, TI, "G2", 34 + 6 * i, .1); drum(CADE + i, 38, 14 + 5 * i, .08)
    # JOS: pământ… și liniște
    drum(SPLASH, 49, 122, 1.4); drum(SPLASH, 36, 127); drum(SPLASH, 41, 112); [add(SPLASH, TU, x, 122, .7) for x in ("C1", "C2")]; [add(SPLASH, BR, x, 88, .2) for x in ("C3", "D#3", "F#3")]; add(SPLASH, TI, "C2", 118, .8)
    for f, x, v in ((354, "C2", 74), (360, "G1", 70), (372, "C2", 66), (378, "G1", 62)): add(f, FG, x, v, .35, 12)
    drum(BOC, 77, 104)
    # DA: toată plaja dansează
    drum(384, 49, 96, 1.0)
    motiv(384, SP, 5, 116); motiv(384, MB, 5, 66); motiv(384, PC, 5, 50, 1, 12); motiv(384, SP, 4, 62)
    for q, c in enumerate(("C", "F", "C", "G")):
        f = 384 + 12 * q; add(f, TU, {"C": "C2", "F": "F2", "G": "G2"}[c], 104, .4); drum(f, 36, 100); drum(f + 6, 39, 84); drum(f + 9, 36, 60)
        for h in (0, 3, 6, 9): drum(f + h, 70, 52 if h in (0, 6) else 34)
        for h, v in ((3, 46), (6, 62), (9, 50)): [add(f + h + .2 * j, GT, x, v, .22, 12) for j, x in enumerate(AC[c])]
        for h, k in ((4.5, 60), (7.5, 61), (10.5, 60)): drum(f + h, k, 58)
    # …și contrariul lui DA? Pe vârfuri, în sus, din semiton în semiton
    for i, x in enumerate(("G3", "G#3", "A3", "A#3", "B3", "C4", "C#4", "D4")): add(432 + 3 * i, PZ, x, 58 + 5 * i, .2); add(432 + 3 * i, FG, x, 44 + 3 * i, .2, -12)
    for i in range(4): drum(432 + 6 * i, 76 if i % 2 == 0 else 77, 60)
    for i in range(10): drum(446 + i, 38, 22 + 6 * i, .08)
    # NU! NU! NU! De fiecare dată mai jos, mai greu, mai tare
    for i, f in enumerate(NU):
        g = f - 1; up = -2 * i
        for x in ("C4", "D#4", "F#4") + (("C3",) if i else ()) + (("C5",) if i == 2 else ()): add(g, BR, x, 102 + 10 * i, .42 if i < 2 else .8, up)
        add(g, TU, "C2", 112 + 6 * i, .5, up); add(g, TI, "C2", 108 + 8 * i, .6, up); drum(g, 36, 118 + 4 * i); drum(g, 49 if i != 1 else 57, 88 + 14 * i, .9)
        if i < 2: drum(g + 6, 41, 70); drum(g + 9, 43, 60)
    # se umflă la loc: totul urcă și cade drept în prima clipă a filmului
    for i, f in enumerate(range(498, 516, 6)): drum(f, 76 if i % 2 == 0 else 77, 56)
    for x in ("G3", "B3", "D4"): add(504, ST, x, 62, 1.0); add(516, ST, x, 88, .97, 2)
    for i, x in enumerate(("G4", "B4", "D5", "F5", "G5", "B5", "D6", "F6")): add(516 + 1.5 * i, HP, x, 58 + 7 * i, .4)
    for i in range(12): add(516 + i, TI, "G2", 40 + 6 * i, .1); drum(516 + i, 38, 20 + 6 * i, .08)
    render(E, path, PROG, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- efecte
def aer(dur: float, seed=1) -> np.ndarray:
    """Balonul care scapă aerul: „pffffiiii”, gâtul lui flutură tot mai repede și mai subțire."""
    m = int(S.SR * dur); u = np.arange(m) / m; r = np.random.default_rng(seed); f = 210 + 620 * u ** 1.6 + 60 * np.sin(2 * np.pi * 7 * u * dur) + 30 * np.interp(u, np.linspace(0, 1, 40), r.standard_normal(40)); ph = 2 * np.pi * np.cumsum(f) / S.SR
    b = np.tanh(2.2 * np.sin(ph)) * (.55 + .45 * np.sin(ph / 2 + 1)); z = R.trece_banda(r.standard_normal(m), 1800, 9000); x = R.trece_banda(b, 300, 3600) * .55 + z / np.abs(z).max() * .8 * (1 - .5 * u); return x / np.abs(x).max() * np.minimum(1, u * dur / .01) * (1 - .55 * u) * np.minimum(1, (1 - u) * dur / .05)


def scoarta(dur: float, f0: float, f1: float, seed=1) -> np.ndarray:
    """Jeleul care se umflă: cauciuc care se întinde, scârțâind."""
    m = int(S.SR * dur); u = np.arange(m) / m; r = np.random.default_rng(seed); f = f0 + (f1 - f0) * u + 14 * np.interp(u, np.linspace(0, 1, 30), r.standard_normal(30)); ph = 2 * np.pi * np.cumsum(f) / S.SR; x = np.tanh(1.6 * np.sin(ph) + .5 * np.sin(2.01 * ph)) * (.6 + .4 * np.interp(u, np.linspace(0, 1, 46), r.uniform(-1, 1, 46))); x = R.trece_banda(x, 180, 2600); return x / np.abs(x).max() * np.sin(np.pi * np.clip(u, 0, 1)) ** .5


def valuri(L: int) -> np.ndarray:
    """Marea: șase valuri pe tot filmul, ca reluarea să nu se audă."""
    r = np.random.default_rng(5); z = r.standard_normal(L); a = R.trece_banda(np.tile(z, 2), 300, 3800)[L // 2:L // 2 + L]; b = R.trece_banda(np.tile(z, 2), 90, 600)[L // 2:L // 2 + L]; k = int(.05 * S.SR); w = np.linspace(0, 1, k); a[-k:] = a[-k:] * (1 - w) + a[:k][::-1] * w; t = np.arange(L) / L; e = .35 + .65 * (.5 - .5 * np.cos(2 * np.pi * 6 * t)) ** 1.6; x = a / a.std() * e * .7 + b / b.std() * .4; q = .5 + .22 * np.sin(2 * np.pi * 3 * t); return np.stack([x * (1 - q), x * q], 1)


def nisip(dur=.8, seed=1) -> np.ndarray:
    """Pleosc în nisip: un buf moale, apoi boabele care plouă."""
    m = int(S.SR * dur); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); z = r.standard_normal(m); a = R.trece_banda(z, 700, 5200) * np.exp(-t / .09); b = R.trece_banda(z, 2500, 9000) * np.exp(-t / .30) * (r.uniform(0, 1, m) > .6); return a / np.abs(a).max() + .30 * b / np.abs(b).max()


def zapada(dur=.55, seed=2) -> np.ndarray:
    """„Pof!”: zăpada nu bubuie, înghite tot."""
    m = int(S.SR * dur); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); z = r.standard_normal(m); a = R.trece_banda(z, 140, 1300) * np.exp(-t / .07) * np.minimum(1, t / .004); b = R.trece_banda(z, 3000, 9500) * np.exp(-t / .16); return a / np.abs(a).max() + .22 * b / np.abs(b).max()


def cocos() -> np.ndarray:
    """Nuca de cocos: „boc!”, lemn gol pe dinăuntru."""
    m = int(S.SR * .28); t = np.arange(m) / S.SR; return (np.sin(2 * np.pi * 410 * t) * np.exp(-t / .045) + .6 * np.sin(2 * np.pi * 905 * t) * np.exp(-t / .022) + .35 * np.sin(2 * np.pi * 1630 * t) * np.exp(-t / .010)) * .8


def glas(x: np.ndarray, ton=1.0, timp=1.0, timbru=False) -> np.ndarray:
    """Același glas al lui Blup, mai gros sau mai subțire. timbru=True păstrează formanții."""
    if ton == 1 and timp == 1: return x
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(S.SR), "-ac", "1", "-i", "-", "-af", f"rubberband=pitch={ton:.3f}:tempo={timp:.3f}" + (":formant=preserved" if timbru else ""), "-f", "f32le", "-ar", str(S.SR), "-"], input=x.astype(np.float32).tobytes(), check=True, capture_output=True).stdout, np.float32).astype(float)


def glas_curat(x: np.ndarray, ton=1.0, timp=1.0, tract=1.0) -> np.ndarray:
    """Ce face `glas`, fără filtru de ton: WORLD desface vocea în înălțime, timbru și suflu și o reface cu alte valori. tract > 1 = personaj mai mic,
    < 1 = mai mare. Cere `pip install pyworld==0.3.5` (doar la montaj)."""
    if ton == 1 and timp == 1 and tract == 1: return x
    import pyworld as pw
    x = np.ascontiguousarray(x, np.float64); f0, t = pw.harvest(x, S.SR, f0_floor=130, f0_ceil=750); f0 = pw.stonemask(x, f0, t, S.SR); sp, ap = pw.cheaptrick(x, f0, t, S.SR), pw.d4c(x, f0, t, S.SR)
    k = np.arange(sp.shape[1]); z = np.minimum(k / tract, sp.shape[1] - 1); i = z.astype(int); a = z - i; j = np.minimum(i + 1, sp.shape[1] - 1); sp = np.exp((1 - a) * np.log(sp[:, i] + 1e-16) + a * np.log(sp[:, j] + 1e-16)); ap = (1 - a) * ap[:, i] + a * ap[:, j]
    q = np.clip(np.round(np.arange(int(round(len(f0) / timp))) * timp).astype(int), 0, len(f0) - 1); y = pw.synthesize(f0[q] * ton, np.ascontiguousarray(sp[q]), np.ascontiguousarray(ap[q]), S.SR); n = int(round(len(x) / timp)); y = np.pad(y[:n], (0, max(0, n - len(y))))
    if timp != 1: return y
    v = np.interp(np.arange(n) / S.SR, np.arange(len(f0)) * .005, np.clip(np.convolve((f0 > 0).astype(float), np.ones(5) / 5, "same") * 1.25, 0, 1)); return y * v + x * (1 - v)  # consoanele surde rămân cele înregistrate


def alt_glas(x: np.ndarray, track: dict, lang: str, ton=1.0, timp=1.0, timbru=False, prag=None) -> np.ndarray:
    """Replica `track` spusă de alt personaj (cel mic, prietenii, corul, uriașul), fără filtru de ton: filtrul strică vocea (docs/GRESELI.md, 4.29). În
    engleză o spune chiar modelul (kids_kokoro.py), cu alt ton; în română, `glas_curat`, pe x = replica încărcată și pregătită de film."""
    if ton == 1 and timp == 1: return x
    if lang != "en" or track.get("voce") != "blup": return glas_curat(x, ton, timp, 1.0 if timbru else ton ** .55)
    from .kids_kokoro import replica
    y = replica(track, ton, timp).astype(float); return y if prag is None else tunde(y, prag)


def tunde(x: np.ndarray, prag=.05) -> np.ndarray:
    """Fără liniștea din față și din spate."""
    q = np.convolve(np.abs(x), np.ones(441) / 441, "same"); k = np.flatnonzero(q > prag * q.max()); return x[max(0, k[0] - 220):k[-1] + 1100]


def urias(x: np.ndarray, ton: float, timp=.92, ecou=.30, jos=.38, g=glas) -> np.ndarray:
    """Glas de uriaș: gros, rar, dublat, cu un ecou scurt din larg. `g(x, ton, timp)` = cine îl îngroașă (`glas` sau `alt_glas`)."""
    a = tunde(g(x, ton, timp), .02); b = tunde(g(x, ton * .75, timp), .02); m = max(len(a), len(b)) + int(.34 * S.SR); y = np.zeros(m); y[:len(a)] += a; y[:len(b)] += jos * b
    for d, q in ((.12, ecou), (.23, ecou * .5)): k = int(d * S.SR); y[k:k + len(a)] += q * a[:m - k]
    return y


BALBAIE = .13  # cât ține „r-” dinainte, repetat o dată (secunde): gura pornește și ea mai târziu cu atât


def tremura(x: np.ndarray, ton: float, timp: float, g=glas) -> np.ndarray:
    """„R-rece!”: sunetul dinainte se repetă o dată, iar glasul tremură de frig."""
    x = tunde(g(x, ton, timp), .02); k = int(.07 * S.SR); c = x[:k] * np.minimum(1, np.arange(k) / 200) * np.minimum(1, np.arange(k)[::-1] / 500)
    g = np.zeros(int(BALBAIE * S.SR) - k); t = np.arange(len(x)) / S.SR; return np.concatenate([c, g, x * (1 - .28 * (.5 + .5 * np.sin(2 * np.pi * 9.5 * t)))])


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); F = np.zeros((L, 2)); V = np.zeros(L); P = K.PUB; rng = np.random.default_rng(21)

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(frame / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        if dst.ndim == 1: dst[k:k + m] += x[:m]
        else: x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "magic": "kids/m/magic.wav"}.items()}
    put(Mz, R.citeste(mu), 0); Mz *= 10 ** (-19.0 / 20) / (np.sqrt((Mz ** 2).mean()) + 1e-9); F += valuri(L) * .020
    # MARE: pământul se zguduie, mingea sare
    put(F, S.thump(.8), 3.5, 1.05); put(F, S.boing(74, .8, 1.6), 4, .40); put(F, nisip(.5, 3), 4, .16); put(F, S.boing(330, .3, 1.2), 6, .13, .78); put(F, S.thump(.2), 15, .22, .78)
    for f, h in ((23, 300), (36, 340), (47, 320)): put(F, S.boing(h * .3, .3, .5), f, .15)
    for f, h, pan in ((62, 330, .34), (68, 420, .66), (74, 380, .5)): put(F, S.bloop(h, h * 1.35, .09), f, .30, pan)
    put(F, scoarta(.62, 150, 420, 2), 69, .24); put(F, scoarta(.34, 260, 620, 3), 77, .24); put(F, S.swish(.6, 300, 3600, 4) * np.linspace(.1, 1, int(S.SR * .6)), 70, .20)
    # balonul scapă și zboară peste tot
    put(F, fx["pop"], POC - .2, .85); put(F, S.thump(.4), POC, .55); d = (PLOP - POC - 1) / FPS; x = aer(d); m = len(x); u = np.arange(m) / m; pan = np.interp(u * 24 + 84, (84, 87, 90, 93, 96, 99, 102, 105, 108), (.5, .40, .72, .66, .28, .34, .66, .52, .24)); put(F, np.stack([x * (1 - pan), x * pan], 1) * 2, POC, .34)
    for a, b, f0, f1, g in ((85, 90, 420, 1250, .17), (90, 94, 1250, 700, .17), (94, 100, 760, 1700, .16), (100, 105, 1700, 1050, .15), (105, 111, 1150, 2300, .14)): put(F, S.whistle(f0, f1, (b - a) / FPS, 8, 1.0), a, g, float(np.interp(a, (84, 90, 96, 102, 108), (.5, .72, .28, .66, .24))))
    # mic: „plop” cât un nasture
    put(F, S.bloop(900, 1900, .07), PLOP, .52, .46); put(F, S.boing(520, .26, 1.6), PLOP + 1, .20); put(F, B.clinchet(3100, .3), PLOP + .5, .07); put(F, S.bloop(1300, 1700, .05), 115, .20)
    for i in range(3): put(F, S.swish(.08, 1500, 6000, 70 + i), 121 + 6 * i, .10, .6)
    # CALD: sfârâie, picură, își face vânt
    x = C.fosnet(2.6, 11, 3500, 11000, 40); put(F, x * np.linspace(.6, 1, len(x)), 145, .055)
    for f, pan in ((157, .3), (168, .7), (179, .42), (191, .66)): put(F, S.bloop(900, 520, .07), f, .24, pan); put(F, S.bloop(620, 1100, .05), f + 5, .12, pan)
    for i in range(6): put(F, S.swish(.16, 400, 2600, 80 + i), 153 + 6 * i, .17, .66)
    put(F, S.boing(96, .5, .7), 146, .18); put(F, S.boing(88, .5, .6), 170, .15)
    # norul: vine pe vârfuri, se strânge și… pof
    put(F, S.swish(.9, 300, 1800, 90), 173, .26, .74); put(F, S.whistle(620, 880, .3, 5, 1.0), 186, .09, .55); put(F, S.bloop(700, 1150, .09), 188, .24); put(F, scoarta(.26, 420, 720, 8), 198, .15); put(F, S.whistle(1500, 700, .17, 9, 1.0), 204, .13)
    put(F, zapada(), NINGE - .2, 1.0); put(F, S.thump(.4), NINGE, .55); put(F, S.boing(140, .4, 1.4), NINGE + 3, .20)
    m = int(S.SR * 2.2); t = np.arange(m) / S.SR; w = R.trece_banda(rng.standard_normal(m), 380, 1100); w = w / np.abs(w).max() * (.5 + .5 * np.sin(2 * np.pi * .8 * t - 1)) * np.minimum(1, t / .2) * np.minimum(1, (2.2 - t) / .3); put(F, w, 212, .15)
    for _ in range(12): f = rng.uniform(212, 258); put(F, B.clinchet(rng.uniform(2700, 4300), .22), f, .035, rng.uniform(.1, .9))
    for a, b in ((214, 218), (236, 243), (248, 256)):
        for i, f in enumerate(np.arange(a, b, .95)): put(F, R.tic(.5, i % 2 == 0)[:int(.05 * S.SR)], f, .20, .5 + .06 * (-1) ** i)
    # SUS: țâșnește, plutește… se uită în jos
    put(F, S.swish(.8, 300, 5600, 95), 263, .26); put(F, S.whistle(420, 1500, .72, 7, .8), 266, .09); put(F, S.boing(240, .3, 1.2), 285, .20)
    for f in (290, 296): put(F, S.swish(.14, 700, 3200, 100 + f), f, .12, .3 if f == 290 else .7)
    put(F, S.bloop(520, 380, .12), 304, .34); put(F, S.bloop(380, 300, .12), 309, .26); put(F, A.gulp(), GULP, .58); put(F, S.bloop(900, 1100, .04), 318, .16)
    d = (SPLASH - CADE) / FPS; put(F, S.whistle(1750, 300, d, 6, 1.3) * np.linspace(.5, 1, int(S.SR * d))[:len(S.whistle(1750, 300, d, 6, 1.3))], CADE, .24); put(F, S.swish(d + .05, 400, 5200, 104) * np.linspace(.1, 1, int(S.SR * (d + .05))) ** 1.5, CADE, .40)
    # JOS: pleosc; plouă cu nisip; „boc!”
    put(F, nisip(1.0, 5), SPLASH - .2, .92); put(F, S.thump(.8), SPLASH, 1.05); put(F, S.boing(92, .7, 1.8), SPLASH + 2, .26)
    for _ in range(26): f = SPLASH + 5 + abs(rng.normal(0, 8)); put(F, R.trece_banda(rng.standard_normal(500), 2500, 8000)[:400] * np.exp(-np.arange(400) / 90), f, .05, rng.uniform(.1, .9))
    put(F, S.bloop(300, 560, .10), 343, .26); put(F, S.whistle(1300, 900, .25, 4, 1.0), 358, .07); put(F, cocos(), BOC - .3, .85); put(F, S.boing(170, .4, 1.3), BOC + 1, .24); put(F, cocos(), 377.5, .16, .7); put(F, S.thump(.15), 377.5, .20, .7)
    # DA: încuviințează pe fiecare bătaie; apoi se gândește la ceva
    for i, f in enumerate((388, 400, 412)): put(F, S.boing(200 + 14 * i, .22, 1.2), f, .20)
    put(F, S.swish(.2, 600, 4200, 110), 383.5, .20); put(F, S.bloop(420, 760, .12), 429, .34); put(F, S.bloop(520, 420, .10), 444, .26, .3); put(F, S.bloop(460, 620, .10), 450, .24, .7); put(F, C.scartiit(700, 1050, .10, 6), 447, .10)
    # NU! NU! NU! Fiecare îl umflă
    for i, f in enumerate(NU):
        put(F, S.bloop(150 - 24 * i, 520 - 90 * i, .16), f - 1, .55); put(F, S.thump(.45 + .12 * i), f, .72 + .18 * i); put(F, S.boing(150 - 26 * i, .42 + .1 * i, 1.6), f + 2, .28); put(F, scoarta(.2, 240, 460, 20 + i), f - 1.5, .15)
        put(F, S.boing(330 - 30 * i, .22, 1.0), f + 2, .08, .78); put(F, nisip(.4, 30 + i), f + 1, .10 + .05 * i)
    put(F, S.whistle(700, 460, .3, 4, 1.0), 495, .06); put(F, scoarta(.8, 110, 260, 40), 499, .20); put(F, scoarta(.62, 160, 420, 41), 513, .24); put(F, S.swish(.7, 250, 3800, 112) * np.linspace(0, 1, int(S.SR * .7)) ** 1.6, 511, .34)

    # vocea
    def clip(k): return S.load(P / "kids" / "v" / lang / f"o_{k}.mp3")

    def fade(x, a=.006, b=.02): x = x.copy(); i, j = int(a * S.SR), int(b * S.SR); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x

    def zi(x, f, g=1.0): x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); put(V, fade(x), f, g)
    def al(k): return lambda x, ton, timp=1.0, timbru=False: alt_glas(x, tracks[k], lang, ton, timp, timbru)
    def prima(x):  # în română, prima consoană se ridică: în amestec, „Rece!” se auzea „Trece”, iar „Jos!” „Sos!”
        if lang != "ro": return x
        from .kids_film_cine import atac
        return atac(x, 2.2)

    G = GLAS[lang]; zi(urias(clip("mare"), *G["mare"], .12, .20, g=al("mare")), SAY["mare"], 1.35); zi(clip("intreb"), SAY["intreb"]); zi(tunde(al("mic")(clip("mic"), *G["mic"], True), .008), SAY["mic"], 1.12)
    x = tunde(al("cald")(clip("cald"), *G["cald"]), .02); zi(R.banda(np.stack([x, x], 1), (0, 1.04), (len(x) / S.SR * .45, 1.0), (len(x) / S.SR * 1.2, .84))[:, 0], SAY["cald"], 1.0); zi(tremura(clip("rece"), *G["rece"], g=lambda *q: prima(al("rece")(*q))), SAY["rece"], 1.05)
    zi(tunde(al("sus")(clip("sus"), *G["sus"], True), .02), SAY["sus"], 1.38); zi(prima(tunde(al("jos")(clip("jos"), *G["jos"]), .02)), SAY["jos"], .95); zi(clip("da"), SAY["da"])
    for i, f in enumerate(NU): x = clip("nu"); zi(tunde(al("nu")(x, 1.04)) if i == 0 else urias(x, (.86, .74)[i - 1], ecou=(.12, .28)[i - 1], g=al("nu")), f, (1.0, 1.08, 1.22)[i])
    act = np.abs(V) > .15 * np.abs(V).max(); V *= 10 ** (-14.0 / 20) / (np.sqrt((V[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    e = e * .70; Mz *= 1 - e; F *= 1 - e; X = limita(Mz + F + np.stack([V, V], 1)); S.save(out, X); return {"muzica": Mz.mean(1), "efecte": F.mean(1), "voce": V}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, SAY)


# ---------------------------------------------------------------- ce se vede scris
@lru_cache(None)
def sageata(marime: int, ink: tuple) -> Image.Image:
    """Săgeata cu două vârfuri dintre un cuvânt și contrariul lui, desenată ca literele: albă, cu margine și grosime."""
    s = 3; w, h = int(marime * 1.05), int(marime * .52); pad = marime // 2; m = Image.new("L", ((w + 2 * pad) * s, (h + 2 * pad) * s), 0); D = ImageDraw.Draw(m); cx, cy = m.width / 2, m.height / 2; W_, H_ = w * s / 2, h * s / 2; v = H_ * 1.05; g = H_ * .30
    D.rectangle([cx - W_ + v * .8, cy - g, cx + W_ - v * .8, cy + g], fill=255)
    for sg in (-1, 1): D.polygon([(cx + sg * W_, cy), (cx + sg * (W_ - v), cy - H_), (cx + sg * (W_ - v), cy + H_)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(marime * .035 * s)).point(lambda q: int(np.clip((q - 118) * 9, 0, 255))).resize((w + 2 * pad, h + 2 * pad), Image.LANCZOS); t = max(3, int(marime * .085)); fat = m.filter(ImageFilter.GaussianBlur(t * .62)).point(lambda q: min(255, int(max(0, q - 14) * 9))); o = Image.new("RGBA", m.size, (0, 0, 0, 0)); sh = Image.new("RGBA", m.size, (18, 26, 60, 0)); sh.putalpha(fat.filter(ImageFilter.GaussianBlur(marime * .07)).point(lambda q: int(q * .42))); o.alpha_composite(sh, (0, int(marime * .10)))
    for i in range(int(marime * .085), 0, -1): q = Image.new("RGBA", m.size, (*(int(c * .62) for c in ink), 0)); q.putalpha(fat); k = Image.new("RGBA", m.size, (0, 0, 0, 0)); k.paste(q, (0, i)); o.alpha_composite(k)
    q = Image.new("RGBA", m.size, (*ink, 0)); q.putalpha(fat); o.alpha_composite(q); q = Image.new("RGBA", m.size, (255, 255, 255, 0)); q.putalpha(m); o.alpha_composite(q); return o


@lru_cache(None)
def omat(w: int, seed: int) -> Image.Image:
    """Căciulița de zăpadă de pe o literă."""
    s = 3; r = np.random.default_rng(seed); h = int(w * .5); m = Image.new("L", (w * s, h * s), 0); D = ImageDraw.Draw(m); k = 5
    for i in range(k): x = (.14 + .72 * i / (k - 1)) * w * s; q = w * s * r.uniform(.13, .18) * (1 if 0 < i < k - 1 else .8); y = h * s * .46 + r.uniform(-1, 1) * s * 2; D.ellipse([x - q, y - q * .9, x + q, y + q * r.uniform(.8, 1.5)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(2.2 * s)).point(lambda v: int(np.clip((v - 110) * 8, 0, 255))); o = Image.new("RGBA", m.size, (120, 178, 236, 0)); o.putalpha(m); t = Image.new("RGBA", m.size, (255, 255, 255, 0)); t.putalpha(m); z = Image.new("RGBA", m.size, (0, 0, 0, 0)); z.alpha_composite(o, (0, 0)); k2 = Image.new("RGBA", m.size, (0, 0, 0, 0)); k2.paste(t, (0, -2 * s), t); z.alpha_composite(k2); return z.resize((w, h), Image.LANCZOS)


def ricoseu(t: float) -> float:
    """Cade și sare de două ori: 1 = sus, 0 = jos."""
    if t < .20: return 1 - (t / .20) ** 2
    for a, b, h in ((.20, .42, .16), (.42, .56, .05)):
        if t < b: u = (t - a) / (b - a); return h * 4 * u * (1 - u)
    return 0.0


def lipeste(im: Image.Image, z: Image.Image, px: float, py: float):
    """Pune litera cu centrul în (px, py); cât iese din ecran se taie, iar ce e cu totul afară nu se mai desenează."""
    x, y = int(round(px - z.width / 2)), int(round(py - z.height / 2)); a, b, c, d = max(0, -x), max(0, -y), min(z.width, im.width - x), min(z.height, im.height - y)
    if a < c and b < d: im.alpha_composite(z.crop((a, b, c, d)), (x + a, y + b))


def cuvant(im: Image.Image, text: str, ink: tuple, cx: float, cy: float, marime: int, varsta: float, k: float = 1.0, fel: str = ""):
    """Un cuvânt care face ce spune. `varsta` = secunde de când a apărut."""
    if varsta <= 0 or k < .03: return
    G = [K.letter(c, marime, ink) for c in text]; gol = marime * .045; tot = sum(w for _, w in G) + gol * (len(G) - 1); x = cx - tot * k / 2; T = varsta
    for i, (g, w) in enumerate(G):
        q = {"cade": min(1.0, T / .06), "urlet": 1.0}.get(fel) or K.spring(T - i * .045); q *= k
        if q > .03:
            sx = sy = 1.0; dx = dy = 0.0; rot = 4.5 * np.sin(T * 5.2 + i * .9) * min(1, T); dy = -6 * np.sin(T * 5.2 + i * .7)
            if fel == "topit": u = min(1, T / 2.2); sy = 1 + (.05 + .17 * u) * (.7 + .5 * np.sin(1.9 * i + 1.0)); sx = 1 + .05 * u; dx = 3.5 * np.sin(T * 6 + i * 1.3) * u; dy = marime * .42 * (sy - 1); rot *= .4
            if fel == "frig": dx = 4.0 * np.sin(T * 61 + i * 2.1); dy = 2.4 * np.cos(T * 53 + i * 1.7); rot = 1.6 * np.sin(T * 57 + i)
            if fel == "urca": dy = -14 * abs(np.sin(T * 6.3 + i * .55))
            if fel == "cade": e = ricoseu(T - i * .035); dy = -520 * e; rot = (-7, 5, -4, 6, -5)[i % 5] * min(1, max(0, T - .2) / .2)
            if fel == "urlet": q = k * (1 + .38 * np.exp(-max(0, T - .02) / .055)); dx = 5 * np.sin(T * 47 + i * 2) * np.exp(-T / .18); dy = 4 * np.cos(T * 43 + i) * np.exp(-T / .18); rot = (-3, 3, 2)[i % 3]
            z = g.resize((max(1, int(g.width * q * sx)), max(1, int(g.height * q * sy))), Image.LANCZOS).rotate(rot, Image.BICUBIC); px, py = x + w * k / 2 + dx, cy + dy; lipeste(im, z, px, py)
            if fel == "frig" and T > .10: s_ = omat(int(w * 1.10), i + len(text)); e = min(1, (T - .10) / .25); s_ = s_.resize((max(1, int(s_.width * q)), max(1, int(s_.height * q * e)))); im.alpha_composite(s_, (int(round(px - s_.width / 2)), int(round(py - marime * .335 * q - s_.height * .62))))
        x += (w + gol) * k


CLIPIRI = (506,)  # aici „NU!” și eticheta lui se strâng și dispar: schimbare voită, nu sare imaginea
# perechile: (început, când se vede răspunsul, sfârșit, cernelurile, cum se poartă cuvintele)
PER = ((0, 114, 144, "mare", "mic", "", ""), (144, 219, 264, "cald", "rece", "topit", "frig"), (264, 345, 384, "sus", "jos", "urca", "cade"), (384, 456, 456, "da", "nu", "", ""))


def pereche(im, f, a, r, e, i, lang, cy, vechi=False):
    """CUVÂNT ↔ ? … ↔ CONTRARIUL"""
    c1, c2, m1, m2 = PER[i][3:]; w1, w2 = WORDS[lang][i]; t = f / FPS; out = float(np.clip((e - f) / FPS / .14, 0, 1)); v = 9.0 + t if vechi else (f - a + 1) / FPS; sp = lambda d: K.spring(v - d) * out; M1 = {"mare": 205}.get(c1, 178); M2 = {"mic": 92}.get(c2, 178)  # noqa: E731
    lat = lambda x, m: sum(K.letter(c, m, (0, 0, 0))[1] for c in x) + m * .045 * (len(x) - 1)  # noqa: E731
    M1 = int(M1 * min(1, 356 / lat(w1, M1))); M2 = int(M2 * min(1, 356 / lat(w2, M2))); L1, L2, sg, gol = lat(w1, M1), max(lat(w2, M2), lat("?", 215)), 126, 56; x0 = 540 - (L1 + L2 + sg + 2 * gol) / 2; x1, xs, x2 = x0 + L1 / 2, x0 + L1 + gol + sg / 2, x0 + L1 + 2 * gol + sg + L2 / 2; puls = 1 + (.10 * np.exp(-((f - 5) / 3.0) ** 2) if i == 0 else 0)
    cuvant(im, w1, CERNEALA[c1], x1, cy, M1, v, out * puls, m1); A.pune(im, sageata(120, CERNEALA["?"]), xs, cy + 5 * np.sin(t * 5.2 + 1), sp(.12))
    if f < r: sw = 1 + .06 * np.sin(t * 20) * float(np.clip((f - r + 34) / 18, 0, 1)); A.pune(im, K.letter("?", 215, CERNEALA["?"])[0], x2 - .22 * (L2 - lat("?", 215)), cy - 8 + 5 * np.sin(t * 5.2 + 3), sp(.20) * sw, 9 * np.sin(t * 6.5))
    else: cuvant(im, w2, CERNEALA[c2], x2, cy, M2, (f - r + 1) / FPS, out, m2)


def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    im = im.convert("RGBA")
    if f < POC + 2 or f >= 510:  # întrebarea: la fel în ultimele cadre și în primele, ca reluarea să nu se vadă
        z = Image.new("RGBA", im.size, (0, 0, 0, 0)); z.alpha_composite(B.eticheta(SCRIS[lang]), (0, 246)); u = 1.0 if f < POC else (.5 if f < 510 else 0.0)
        if f >= 510: u = float(np.clip((f - 509) / 5, 0, 1)); u = u * u * (3 - 2 * u)
        if u < 1: z.putalpha(z.split()[3].point(lambda v: int(v * u)))
        im.alpha_composite(z); pereche(im, f if f < 510 else f - N, 0 if f < 510 else 510 - N, 114, POC + 2, 0, lang, 512, f < 510); return im
    for i, (a, r, e, *_) in enumerate(PER):
        if i == 0 and r <= f < e: pereche(im, f, a, r, e, i, lang, 390, True); return im
        if i and a <= f < e: pereche(im, f, a, r, e, i, lang, 372); return im
    if f >= NU[0]:
        j = sum(f >= q for q in NU) - 1; v = (f - NU[j] + 1) / FPS; out = float(np.clip((509 - f) / FPS / .16, 0, 1)); w = WORDS[lang][3][1]; cuvant(im, w, CERNEALA["nu"], 540, 420, (230, 290, 350)[j], v, out, "urlet")
        if f >= 488:
            z = Image.new("RGBA", im.size, (0, 0, 0, 0)); z.alpha_composite(B.eticheta(FINAL[lang]), (0, 590)); u = min(1.0, (f - 487) / 4) * out
            if u < 1: z.putalpha(z.split()[3].point(lambda q: int(q * u)))
            im.alpha_composite(z)
    return im


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / "muzica.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / "muzica.wav", o / f"mix_{lg}.wav"), tr))
