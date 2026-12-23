"""„Când îi spui că deschide cadourile abia mâine” (blender/cadou.py): muzica („Dansul Zânei Dulciurilor” de Ceaikovski,
1892, din domeniul public, verificat după partitură și cântat de orchestra noastră), efectele și singura replică scrisă
pe ecran, de la primul la ultimul cadru. Montajul propriu-zis e cel comun:

  python -m studio.kids_film_make DIR_FILM - OUT ro,en cadou"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_film_brad as B
from . import kids_film_make as K
from . import kids_film_sound as S
from .kids_music import n, render

NUME, SETURI, N, FPS = "cadourile-abia-maine", ("cadou",), 456, 24
SAY = {"maine": 14, "surpriza": 398}  # la fel ca în blender/cadou.py
DESCHIDE, SARE, INTRA, POC, INCHIS, LUMINA, POP = 144, 216, 246, 270, 288, 324, 396
SCRIS = {"ro": ("Când îi spui că deschide", "cadourile abia mâine"), "en": ("When you say presents", "have to wait until morning")}


# ---------------------------------------------------------------- muzica
def music(path: Path):
    """120 BPM, o bătaie = 12 cadre = o optime din partitură. Celesta cântă tema, Blup o fluieră nevinovat; pe „do, do, do”
    se deschide capacul și intră corul; cutia se închide și totul fuge în vârful degetelor; la „clic” se face liniște.
    „Surpriză!” e aceeași temă, dar în major, cu toată orchestra; ultima notă se leagă de prima."""
    E = []; CE, PZ, BA, XY, BC, BR, CO, HP, GL, TI = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10
    add = lambda f, ch, note, vel, d: E.append((max(0, f / 12), ch, note, vel, d))  # noqa: E731  („f” e în cadre)
    drum = lambda f, k, v, d=.2: E.append((max(0, f / 12), 9, k, v, d))  # noqa: E731

    def viori(f, *q, v=66, d=.26): [add(f + j * .10, PZ, n(x), v, d) for j, x in enumerate(q)]

    def bas(f, x="E2", v=92): add(f, BA, n(x), v, .34); add(f, PZ, n(x) + 12, int(v * .72), .3)

    def cel(f, *q, v=104, d=.9): [add(f, CE, n(x) - 12, v - 16 * bool(j), d) for j, x in enumerate(q)]
    # lipit de cutie: un clinchet, două ciupituri… „Mâine?!” (muzica se oprește), un oftat de clarinet
    bas(0); cel(0, "E7", "B6", v=84); cel(6, "G7", v=70); viori(12, "G3", "B3", "E4", v=62)
    for f, x, v in ((27, "E4", 60), (31.5, "D#4", 56), (36, "D4", 50)): add(f, BC, n(x), v, .40)
    bas(36, v=70); viori(42, "A3", "C4", "D#4", v=50, d=.14)
    # tema: celesta deasupra, corzi ciupite dedesubt
    for f, q in ((60, ("G7", "B6", "E6")), (66, ("E7", "G6", "B5")), (72, ("G7", "B6", "E6")), (84, ("F#7", "A6", "E6", "C6")), (96, ("D#7", "F#6", "C6", "A5")), (108, ("E7", "G6", "C#6", "A#5"))): cel(f, *q, v=92, d=.45 if f in (60, 66) else .85)
    for f in (120, 126, 132): cel(f, "D7", "G#6", "F6", "B5", v=100, d=.45)
    for f in (144, 150, 156): cel(f, "C#7", "G6", "E6", "A#5", v=100, d=.45)
    for f in range(48, 168, 24): bas(f)
    for f, q in ((60, ("G3", "B3", "E4")), (84, ("A3", "C4", "F#4")), (108, ("A#3", "C#4", "G4")), (132, ("B3", "D4", "G#4")), (156, ("C#4", "E4", "A#4"))): viori(f, *q)
    # degetele se plimbă pe capac: tip, tip, tip
    for f, x in ((120, "D6"), (126, "D6"), (132, "D6")): add(f, XY, n(x), 92, .15); drum(f, 76, 70)
    # se vede lumina: corul, tot mai larg pe fiecare „do”
    for f, x, v in ((160, "E4", 50), (164, "G4", 58), (168, "C5", 78), (174, "E5", 88), (180, "G5", 104)): add(f, CO, n(x), v, (196 - f) / 12)
    for f, v in ((168, 92), (174, 100), (180, 116)): cel(f, "C7", "G6", "E6", "C6", v=v, d=.5); add(f, GL, n("C6"), v - 24, .5)
    bas(168, "C2", 100); viori(180, "C4", "E4", "G4", v=84); [add(180 + i * 1.3, HP, n(x), 82, .8) for i, x in enumerate(("C4", "E4", "G4", "C5", "E5", "G5", "C6"))]; drum(180, 55, 74, 1.0)
    # se uită în stânga, în dreapta: nimeni?
    for f, q, x in ((192, ("B6", "G5", "E6"), "B5"), (198, ("E7", "G6", "B5"), "E6"), (204, ("C7", "A5", "E6"), "C6"), (210, ("E7", "F#6", "C6"), "E6")): cel(f, *q, v=88, d=.4); add(f, XY, n(x), 78, .14); bas(f, "E3" if f % 12 else "E2", 74)
    [drum(207 + i * 1.5, 38, 22 + 9 * i, .06) for i in range(6)]
    # sare: arpegiu în sus; cade în cutie: „pom!”
    cel(216, "B6", "G5", "E6", v=112); drum(216, 36, 90)
    for i, x in enumerate(("E4", "G4", "B4", "E5", "G5", "B5", "E6")): add(216 + i * 1.6, XY, n(x), 74 + 4 * i, .2); add(216 + i * 1.6, PZ, n(x) - 12, 66 + 4 * i, .2)
    add(231, TI, n("E2"), 118, 1.0); add(231, BC, n("E2") + 12, 104, .9); add(231, BA, n("E1"), 112, .5); drum(231, 47, 112); drum(231, 36, 118)
    # înțepenit; alunecă înăuntru cu clarinetul bas
    for f, x, v in ((246, "E3", 84), (249, "D#3", 78), (252, "D3", 84), (255, "C#3", 80), (258, "C3", 86), (261, "B2", 88), (264, "A#2", 92), (267, "A2", 96)): add(f, BC, n(x) + 12, v, .24); add(f, BC, n(x), v - 8, .24); add(f, PZ, n(x) + 12, 52, .12)
    add(270, BC, n("G#2"), 104, .5); drum(270, 47, 90)
    # mâna caută capacul, îl trage la loc
    for i, x in enumerate(("E4", "F#4", "G4", "A#4", "B4")): add(272 + 3 * i, PZ, n(x), 60 + 7 * i, .14); add(272 + 3 * i, XY, n(x) + 12, 46 + 6 * i, .10)
    add(INCHIS, TI, n("E2"), 116, .7); drum(INCHIS, 36, 112); drum(INCHIS, 49, 58, .3); viori(INCHIS, "E3", "B3", "E4", "G4", v=100, d=.2); bas(INCHIS, "E2", 112)
    # se foiește: note mici care fug
    for i, x in enumerate(("B4", "E5", "G5", "E5", "A#4", "E5", "G5", "E5", "A4", "D#5", "F#5", "D#5")): f = 289.5 + 2.9 * i; add(f, XY, n(x) + 12, 72 + 3 * i, .10); add(f, PZ, n(x), 62 + 3 * i, .10)
    for i, f in enumerate((296, 302, 308, 314, 320)): add(f, TI, n(("E2", "D#2", "E2", "D#2", "B1")[i]), 82 + 6 * i, .2); drum(f, 47, 74 + 6 * i)
    # „clic”: tăcere. Doar două ciupituri când ies ochii, apoi unul în stânga, unul în dreapta
    add(364, PZ, n("E3"), 58, .15); add(373, PZ, n("B3"), 66, .15); add(373, XY, n("B5"), 52, .1)
    for f, x in ((378, "G5"), (384.5, "E5")): add(f, XY, n(x) + 12, 74, .12); add(f, PZ, n(x) - 12, 60, .12)
    [drum(388.5 + 1.25 * i, 38, 20 + 12 * i, .05) for i in range(6)]
    # „Surpriză!”: tema în major, cu toată orchestra
    drum(POP, 49, 122, 1.8); drum(POP, 36, 122); drum(POP, 47, 96); add(POP, TI, n("E2"), 118, 1.0)
    for x in ("E4", "G#4", "B4", "E5"): add(POP, BR, n(x), 94, .85)
    for i, x in enumerate(("E5", "G#5", "B5", "E6", "G#6", "B6")): add(POP + i * .8, GL, n(x), 100, .6); add(POP + i * .8, HP, n(x) - 12, 88, 1.0)
    for f, x, d in ((396, "G#6", .45), (402, "E6", .45), (408, "G#6", .9), (420, "F#6", .9), (432, "D#6", .9), (444, "E6", .95)): cel(f, x[:-1] + "7", x, v=112, d=d); add(f, GL, n(x), 108, d); add(f, XY, n(x), 84, d * .5); add(f, BR, n(x) - 12, 62, d * .8)
    for f, lo, q in ((396, "E2", ()), (408, "", ("G#3", "B3", "E4")), (420, "B1", ("A3", "D#4", "F#4")), (432, "F#2", ("A3", "D#4", "F#4")), (444, "E2", ("G#3", "B3", "E4"))):
        if lo: bas(f, lo, 104); drum(f, 36, 92)
        viori(f + (6 if lo else 0), *q, v=84); drum(f + 6, 39, 58)
        if f > 396: drum(f, 39 if not lo else 42, 74)
    render(E, path, {CE: 8, PZ: 45, BA: 32, XY: 13, BC: 71, BR: 61, CO: 52, HP: 46, GL: 9, TI: 47}, bpm=120, gain=.66, tail=.6)


# ---------------------------------------------------------------- efecte
def fosnet(dur=.22, seed=1, lo=1800, hi=9500, des=60) -> np.ndarray:
    """Hârtie de cadou mototolită: pocnituri mici, dese, neregulate."""
    from scipy.signal import butter, sosfilt
    rng = np.random.default_rng(seed); m = int(S.SR * dur); x = np.zeros(m)
    for _ in range(int(des * dur * 4)): i = int(rng.uniform(0, m - 200)); k = int(rng.uniform(30, 190)); x[i:i + k] += rng.standard_normal(k) * np.hanning(k) * rng.uniform(.15, 1) ** 2
    x = sosfilt(butter(2, [lo, hi], "band", fs=S.SR, output="sos"), x) * np.sin(np.pi * np.linspace(0, 1, m)) ** .5; return x / (np.abs(x).max() + 1e-9)


def scartiit(f0=900.0, f1=1300.0, dur=.12, seed=1) -> np.ndarray:
    """Jeleu frecat de carton: scârțâit scurt, ca un balon."""
    t = np.arange(int(S.SR * dur)) / S.SR; f = f0 * (f1 / f0) ** (t / dur) * (1 + .03 * np.sin(2 * np.pi * 43 * t + seed)); ph = 2 * np.pi * np.cumsum(f) / S.SR; return (np.sin(ph) + .5 * np.sin(2 * ph + 1) + .3 * np.sin(3 * ph)) * np.sin(np.pi * t / dur) ** .7 * (.75 + .25 * np.sign(np.sin(2 * np.pi * 61 * t))) * .4


def clic() -> np.ndarray:
    """Întrerupătorul de pe perete: două pocnete scurte."""
    t = np.arange(int(S.SR * .09)) / S.SR; rng = np.random.default_rng(2); x = lambda d, f, g: g * np.where(t >= d, (np.sin(2 * np.pi * f * (t - d)) + .7 * rng.standard_normal(len(t))) * np.exp(-np.maximum(t - d, 0) / .0032), 0); return x(0, 2100, .7) + x(.028, 1450, 1.0) + .6 * np.where(t >= .028, np.sin(2 * np.pi * 240 * (t - .028)) * np.exp(-np.maximum(t - .028, 0) / .012), 0)  # noqa: E731


def nota(x: str) -> float: return 440 * 2 ** ((n(x) - 69) / 12)


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); M = np.zeros((L, 2)); F = np.zeros((L, 2)); V = np.zeros(L); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(frame / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        if dst.ndim == 1: dst[k:k + m] += x[:m]
        else: x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "magic": "kids/m/magic.wav", "tada": "kids/tada.wav"}.items()}
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mu), "-ar", str(S.SR), "-ac", "2", "-f", "f32le", "-"], check=True, capture_output=True).stdout
    put(M, np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float), 0); M *= 10 ** (-18.5 / 20) / (np.sqrt((M ** 2).mean()) + 1e-9)
    # lipit de cutie, se freacă de hârtie; „Mâine?!”: se dezumflă; ochii fug într-o parte
    put(F, fosnet(.35, 3), 1, .16, .62); put(F, scartiit(620, 840, .16, 2), 4, .10, .6); put(F, S.bloop(300, 760, .10), 11, .34, .4); put(F, S.boing(210, .4, 1.2), 12, .26, .4); put(F, S.whistle(620, 330, .42, 5, 1.2), 28, .07, .4)
    for f, fr in ((37, 620), (45, 520)): put(F, S.bloop(fr, fr * 1.25, .07), f, .22, .4)
    # fluieră tema, nevinovat
    for f, x, d in ((60, "G6", .22), (66, "E6", .22), (72, "G6", .44), (84, "F#6", .44), (96, "D#6", .44), (108, "E6", .36), (144, "C#6", .20)): q = nota(x); put(F, S.whistle(q * .93, q, d, 6, .12), f, .30, .38)
    put(F, S.whistle(nota("C#6"), nota("C#6") * 1.7, .26, 6, 1.6), 149, .24, .38)
    # mâna se întinde singură, pipăie, bate darabana pe capac
    for i, (f, a, b, d) in enumerate(((57, 180, 420, .40), (66, 260, 620, .34), (81, 300, 560, .22), (99, 520, 380, .22), (110, 340, 640, .22))): put(F, S.boing(a * .8, d, 1.2), f, .13, .58); put(F, scartiit(a * 2.6, b * 2.4, d * .6, i), f, .045, .58)
    for i, f in enumerate((120, 126, 132)): put(F, S.bloop(420, 300, .05), f, .46, .64); put(F, S.thump(.12), f, .34, .64); put(F, fosnet(.08, 20 + i), f, .12, .66)
    # capacul: trei scârțâituri, apoi lumina
    for i, (f, d) in enumerate(((144, .16), (150, .18), (156, .26))): put(F, B.scart(d, 26 + 8 * i, 60 + 18 * i, (300 + 40 * i, 620 + 60 * i, 1100 + 80 * i), 40 + i), f, .55, .66)
    put(F, fx["magic"], 157, .24, .6); put(F, S.swish(.5, 1800, 9000, 14), 158, .20, .64); put(F, S.boing(120, .5, .8), 162, .22, .66); put(F, fx["sparkle"], 179, .34, .6)
    for i in range(9): put(F, B.clinchet(3000 + 210 * ((i * 5) % 7), .3), 163 + i * 3.1, .055, .5 + .04 * i)
    # ochii în stânga, în dreapta
    for f, fr in ((192, 560), (198, 700), (204, 560), (210, 760)): put(F, S.bloop(fr, fr * 1.2, .07), f, .26, .36 + .1 * (fr > 600))
    # se ghemuiește, sare, cade în cutie, rămâne înțepenit
    put(F, S.boing(140, .3, .6), 209, .24, .4); put(F, S.boing(170, .6, 2.4), 216, .44, .42); put(F, S.whistle(420, 1500, .34, 8, .8), 216, .22, .45); put(F, S.whistle(1500, 520, .28, 8, 1.3), 224, .20, .55); put(F, S.swish(.55, 400, 5200, 31), 216, .34)
    put(F, S.thump(.5), 231, 1.15, .6); put(F, S.bloop(200, 520, .16), 231, .60, .6); put(F, fosnet(.3, 8), 231, .40, .6); put(F, S.boing(92, .8, 1.6), 232, .46, .6)
    for i, (f, a, b) in enumerate(((247, 760, 980), (250.4, 980, 700), (253.7, 700, 1050), (257, 1050, 720), (260.4, 720, 1100), (263.7, 1100, 640))): put(F, scartiit(a, b, .13, i), f, .20, .6); put(F, fosnet(.1, 50 + i), f, .10, .6)
    # „plop!” înăuntru; mâna iese, bâjbâie, trage capacul
    put(F, S.bloop(900, 190, .20), 268, .62, .6); put(F, S.bloop(190, 760, .14), 271, .62, .6); put(F, S.boing(105, .5, 1.5), 270, .34, .6); put(F, fx["pop"], 270, .5, .6)
    for i, f in enumerate((273, 276, 279)): put(F, S.bloop(360 + 60 * i, 540 + 60 * i, .06), f, .20, .6)
    put(F, S.swish(.4, 500, 5200, 33), 280, .40, .6); put(F, S.thump(.28), INCHIS, 1.05, .6); put(F, fosnet(.14, 9), INCHIS, .40, .6); put(F, B.scart(.07, 90, 120, (380, 760, 1350), 5), INCHIS, .5, .6)
    # se foiește: foșnet, bufnituri, jeleu care se izbește de pereți
    for i, (f, g) in enumerate(((290, .5), (296, .6), (302, .7), (308, .8), (314, .9), (320, 1.0))): put(F, fosnet(.20, 70 + i), f - 1, .34 * g + .10, .5 + .08 * (-1) ** i); put(F, S.thump(.22), f, .72 * g + .1, .6); put(F, S.boing((150, 190, 170, 215, 160, 230)[i], .26, 1.0), f + .4, .24 * g + .04, .6); put(F, S.bloop((260, 340, 300, 380, 320, 420)[i], (420, 260, 480, 300, 520, 330)[i], .08), f + 2.6, .22, .6)
    for i, f in enumerate((293, 299, 305, 311, 317)): put(F, B.zurgalai(80 + i, .10), f, .10, .6); put(F, scartiit(800 + 90 * i, 1200 - 60 * i, .09, i), f, .09, .6)
    # „clic!”: nimeni nu mișcă. Un ceas: tic… tac. Cutia se lasă încet la loc
    put(F, clic(), LUMINA, .85, .3)
    for f, fr in ((334, 1750), (346, 1450)): t = np.arange(int(S.SR * .05)) / S.SR; put(F, np.sin(2 * np.pi * fr * t) * np.exp(-t / .006) + .4 * np.sin(2 * np.pi * fr * .5 * t) * np.exp(-t / .01), f, .17, .3)
    put(F, B.scart(.36, 18, 30, (300, 560, 980), 21), 347, .34, .6); put(F, S.thump(.2), 356, .55, .6); put(F, fosnet(.1, 91), 356, .24, .6); put(F, S.whistle(520, 300, .16, 5, 1.2), 357.5, .05, .6)
    # se ridică capacul: doi ochi
    put(F, scartiit(420, 560, .14, 7), 361, .10, .6); put(F, S.bloop(300, 560, .10), 363, .24, .6); put(F, scartiit(480, 700, .20, 8), 369, .12, .6); put(F, S.bloop(380, 800, .12), 371, .34, .6)
    for f, fr in ((374.5, 900), (391.5, 860)): put(F, S.bloop(fr, fr * .75, .05), f, .20, .6)
    for f, fr, pan in ((378, 520, .42), (384.5, 660, .72)): put(F, S.bloop(fr, fr * 1.3, .08), f, .32, pan)
    put(F, S.boing(130, .22, .4), 392.5, .20, .6)
    # „Surpriză!”: arcul, confetti, capacul care zboară și îi cade pe cap
    put(F, S.boing(98, .9, 2.8), POP, .52, .6); put(F, S.thump(.4), POP, .95, .6); put(F, fx["pop"], POP, .8, .6); put(F, S.bloop(220, 1150, .16), POP, .50, .6); put(F, S.swish(.7, 900, 9500, 41), POP, .46); put(F, fosnet(.7, 44, 2600, 12000, 40), POP + 1, .20); put(F, fx["sparkle"], POP + 1, .30)
    put(F, S.whistle(700, 1700, .28, 9, .8), POP + 1, .12, .6); put(F, S.whistle(1700, 640, .26, 9, 1.3), POP + 8, .12, .6); put(F, S.thump(.2), 411, .70, .6); put(F, S.boing(260, .3, .8), 411, .26, .6); put(F, B.clinchet(2100, .3), 411, .20, .6)
    for i in range(8): put(F, B.clinchet(2500 + 190 * ((i * 3) % 8), .25), 404 + i * 5.2, .05, .25 + .07 * i)
    for f in (414, 426, 438, 450): put(F, S.boing(230, .18, .5), f, .08, .6)
    for i, f in enumerate(range(408, 456, 6)): put(F, B.zurgalai(120 + i), f, .07 if f % 12 == 0 else .04)

    # vocea
    def clip(k): return S.load(P / tracks[k]["file"]) if "file" in tracks[k] and (P / tracks[k]["file"]).exists() else S.load(P / "kids" / "v" / lang / f"d_{k}.mp3")

    def fade(x, a=.006, b=.02): x = x.copy(); i, j = int(a * S.SR), int(b * S.SR); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
    for k, f in SAY.items(): put(V, fade(clip(k)), f)
    act = np.abs(V) > .02; V *= 10 ** (-15.0 / 20) / (np.sqrt((V[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    e = np.minimum(.72, .50 * e * np.where(np.arange(L) > 390 / FPS * S.SR, 1.4, 1.0)[:, None])  # la „Surpriză!” cântă toată orchestra, deci se lasă mai jos
    M *= 1 - e; F *= 1 - e; X = M + F + np.stack([V, V], 1); k = int(.03 * S.SR); X[-k:] *= np.linspace(1, 0, k)[:, None]; X = np.tanh(X * 1.05) / 1.05; S.save(out, X); return {"muzica": M.mean(1), "efecte": F.mean(1), "voce": V}


def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    im = im.convert("RGBA"); im.alpha_composite(B.eticheta(SCRIS[lang]), (0, 262)); return im


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / "muzica.wav"); print(lg, B.clear(mix(tr, lg, Path("-"), o / "muzica.wav", o / f"mix_{lg}.wav"), tr, SAY))
