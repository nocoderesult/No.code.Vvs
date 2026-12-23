"""„Cine a mâncat căpșuna?”: joc de memorie la picnic, în livadă. Pe masă sunt patru fructe. Pică un capac cu buline, Blup închide ochii (ca la
v-ați ascunselea), cel mic se furișează în spatele capacului: cronț, cronț. Capacul zboară: ce lipsește? „Căpșuna!” Cel mic: „Nu eu!”… HÂC!
și burta lui de jeleu devine străvezie, cu căpșuna înăuntru. La fel cu portocala. A treia oară, hoțul e chiar Blup: cel mic îl întreabă, iar
în burta mare plutește o felie de pepene. Capacul pică iar, masa e plină la loc: de la capăt. 19,5 s la 24 cadre/s, 120 de bătăi pe minut.

  python cine.py cadre - DIR 0:468:20 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import trezi as Z  # noqa: E402
from amestec import NOU  # noqa: E402
from cadou import hermite, palma  # noqa: E402
from dans import cer_jos  # noqa: E402
from pat import ne, turtire  # noqa: E402
from tobogan import frames, spune, tr  # noqa: E402
from trezi import _n, bump  # noqa: E402

FINAL, BAT = 468, 12
CADE = (48, 192, 312, 456)  # capacul lovește masa
RIDICA = (78, 216, 336, 462)  # capacul zboară (șase cadre)
RONT = ((63, 69, 75), (201, 207, 213), (321, 327, 333))  # mușcăturile
SCOATE = ((65, 73.5), (203, 211.5))  # cel mic scoate capul de după capac, chiar la a doua mușcătură
INTREB, RASP, NUEU, HAC = (83, 221, 344), (120, 246, 382), (141, 273, 405), (162, 282, 426)
VOCI = ("cine", "ascuns")
SAY = (("uite", "M", 3), ("lipseste", "M", INTREB[0]), ("ecapsuna", "M", RASP[0]), ("nueu", "m", NUEU[0]), ("siacum", "M", INTREB[1]), ("eportocala", "M", RASP[1]), ("nueu", "m", NUEU[1]), ("lipseste", "m", INTREB[2]), ("epepenele", "m", RASP[2]), ("nueu", "M", NUEU[2]))
RITM = {("lipseste", "ro"): 1.10}  # întrebarea ține cel mult o secundă (docs/GRESELI.md, 1.14)
TAIE = {("nueu", NUEU[1]): dict(ro=.28, en=.36)}  # a doua oară nu mai apucă: „Nu e–” HÂC!
FURAT = ("capsuna", "portocala", "pepene")  # în ordinea în care dispar
GALBEN = (1.0, .60, .008)
KM = .60  # cel mic față de cel mare
ACASA, ACASAM = (-.70, 0.0), (1.06, -.35)  # locurile lor: Blup, cel mic
ASCUNS, ASCUNSM = (-.40, -1.42), (.55, -1.75)  # în spatele capacului
SUS = 4.35  # capacul, deasupra ecranului


def shots(): return [dict(n="cine", a=0, b=FINAL)]
def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def la_ritm(k, tk):
    """Replica, spusă puțin mai repede acolo unde spune RITM: aceleași guri, pe timpii noi."""
    q = RITM.get((k, tk.get("lang")), 1.0)
    return tk if q == 1 else dict(tk, duration=tk["duration"] / q, visemes=[dict(x, t=x["t"] / q) for x in tk["visemes"]], amp=[tk["amp"][min(int(i * q), len(tk["amp"]) - 1)] for i in range(int(len(tk["amp"]) / q))])


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii). „M” = Blup, „m” = cel mic."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; tk = la_ritm(k, tracks[k]); spune(o, tk, f, t1=TAIE.get((k, f), {}).get(tk.get("lang"), 9e9)); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


def runda(g): return max((i for i, a in enumerate(CADE) if g >= a), default=3)


# ---------------------------------------------------------------- camera
_CAM = ((-12, (.03, -8.05, 2.68), (.03, 0, 1.05)), (0, (.03, -7.65, 2.58), (.03, 0, 1.03)), (14, (.03, -8.05, 2.68), (.03, 0, 1.05)), (44, (.03, -7.95, 2.65), (.03, 0, 1.04)), (54, (.03, -8.20, 2.74), (.03, 0, 1.03)), (76, (.06, -7.90, 2.66), (.06, 0, 1.01)), (86, (.03, -8.15, 2.72), (.03, 0, 1.03)), (118, (.06, -7.75, 2.60), (.06, 0, 1.00)), (131, (.08, -7.75, 2.58), (.08, 0, 1.00)),
        (141, (1.22, -5.55, 1.80), (1.20, 0, .70)), (158, (1.22, -5.45, 1.76), (1.20, 0, .69)), (167, (1.20, -5.10, 1.58), (1.18, 0, .62)), (183, (1.20, -5.20, 1.60), (1.18, 0, .63)), (195, (.05, -8.10, 2.71), (.05, 0, 1.03)), (212, (.05, -7.95, 2.67), (.05, 0, 1.01)), (224, (.03, -8.15, 2.72), (.03, 0, 1.03)), (245, (.06, -7.75, 2.60), (.06, 0, 1.00)), (257, (.08, -7.75, 2.58), (.08, 0, 1.00)),
        (271, (1.24, -5.55, 1.80), (1.20, 0, .72)), (280, (1.24, -5.45, 1.76), (1.20, 0, .71)), (287, (1.22, -5.10, 1.58), (1.18, 0, .65)), (303, (1.22, -5.20, 1.60), (1.18, 0, .66)), (315, (.03, -8.05, 2.71), (.03, 0, 1.03)), (333, (.0, -7.90, 2.66), (.0, 0, 1.02)), (345, (.03, -8.10, 2.70), (.03, 0, 1.03)), (380, (.08, -7.65, 2.56), (.08, 0, 1.00)), (391, (.14, -7.55, 2.52), (.07, 0, .99)),
        (408, (.42, -7.10, 2.30), (.04, 0, .93)), (424, (.58, -7.00, 2.24), (.02, 0, .92)), (432, (.72, -6.70, 2.08), (-.02, 0, .86)), (450, (.70, -6.85, 2.14), (.0, 0, .88)), (459, (.03, -8.05, 2.68), (.03, 0, 1.05)), (FINAL, (.03, -7.65, 2.58), (.03, 0, 1.03)), (FINAL + 14, (.03, -8.05, 2.68), (.03, 0, 1.05)))
_CT = [tr(*((f, (*a, *b)[i]) for f, a, b in _CAM)) for i in range(6)]


def cam(t):
    g = float(t) % FINAL; v = [float(c(g)) for c in _CT]; s = 0.0
    for e, a in (*((c, .050) for c in CADE), *((h, .030) for h in HAC[:2]), (HAC[2], .055)):
        x = g - e
        if 0 <= x < 14: s += a * math.exp(-x / 3.0) * math.cos(x * 1.6)
    return (v[0], v[1], v[2] + s), (v[3], v[4], v[5] + s), 42


# ---------------------------------------------------------------- capacul, farfurioarele, fructele, semnul întrebării
def capacul(t):
    """(locul, înclinarea, cât e de întins): cade, sare pe masă, tresare la fiecare mușcătură, apoi zboară în sus."""
    import livada as V
    g = float(t) % FINAL; i = runda(g); a, b = CADE[i], RIDICA[i]; z0 = V.MASA + .030; T = 5.0
    urm = min((c for c in CADE if c > g), default=CADE[0] + FINAL)
    if urm - g <= T and g >= RIDICA[i] + 6 or g < CADE[0] and CADE[0] - g <= T: u = 1 - (urm - g) / T; return (0.0, V.YT, z0 + (SUS - z0) * (1 - u * u)), (0, .10 * (1 - u), 0), 1.0 + .06 * u
    if g < a or g >= b + 6.5: return None
    if g >= b: u = (g - b) / 6.0; return (0.0, V.YT, z0 + (SUS - z0) * u ** 1.7 - .05 * math.sin(math.pi * min(1, u * 5))), (0, -.12 * math.sin(math.pi * min(u, 1)), .5 * u), 1 + .10 * math.sin(math.pi * min(1, u))
    x = g - a; z = z0 + .16 * max(0.0, math.sin(math.pi * x / 5)) * (x < 5) + .045 * max(0.0, math.sin(math.pi * (x - 5) / 3)) * (5 <= x < 8); ry = .055 * math.exp(-x / 4) * math.sin(x * 1.3); rx = 0.0
    if i < 3:
        for n, r in enumerate(RONT[i]):  # hoțul ridică marginea și mușcă
            y = g - r
            if -2 <= y < 7: k = math.exp(-max(y, 0) / 2.4); ry += (-1) ** n * .085 * k * math.cos(y * 1.25) * ne((y + 2) / 2); z += .10 * max(0.0, math.sin(math.pi * (y + 1) / 4)) * (y < 3); rx += .05 * k * ne((y + 2) / 2)
    x = g - b + 4; z -= .02 * ne(x / 3); return (0.0, V.YT, z), (rx, ry, 0), 1 - .05 * ne(x / 3)


def mancat(n, t):
    """A dispărut fructul n de pe masă?"""
    g = float(t) % FINAL
    return n in FURAT and CADE[FURAT.index(n)] + 6 <= g < CADE[3] + 3


_SAR = {"ananas": 12, "pepene": 18, "portocala": 24, "capsuna": 30}


def fructul(n, t):
    """(cât sare, turtirea, înclinarea) pentru fructul n de pe tavă."""
    g = float(t) % FINAL; o = list(_SAR).index(n); z, s, r = 0.0, 1.0, .05 * math.sin(o * 2.3 + 1)
    def sar(a, h, T):
        nonlocal z, s, r
        x = g - a
        if x < 0 and x + FINAL < 40: x += FINAL
        if 0 <= x < T: u = x / T; z = max(z, 4 * h * u * (1 - u)); s *= 1 + .16 * math.sin(math.pi * u) * min(1, h * 4); r += .22 * math.sin(2 * math.pi * u) * (-1) ** o * min(1, h * 3)
        elif T <= x < T + 14: y = x - T; s *= 1 - min(.26, .8 * h + .05) * math.exp(-y / 3.0) * math.cos(y * 1.15)
        elif -3 < x < 0: s *= 1 - .12 * ne((x + 3) / 3) * min(1, h * 5)
    sar(RIDICA[3] + .8 * o - 1, .30 if n != "capsuna" else .12, 9); sar(_SAR[n], .20, 7)
    for e in CADE[:3]: sar(e + .5 + .3 * o, .07, 5)
    for i in range(3): sar(RIDICA[i] + 1 + .6 * o, .13, 7)
    for h in HAC: sar(h + 1, .05, 5)
    return z, s, r


def farfuria(n, t):
    """Farfurioara goală se clatină ca o monedă când se vede că lipsește fructul."""
    if n not in FURAT: return 0.0, 0.0
    g = float(t) % FINAL; x = g - RIDICA[FURAT.index(n)] - 1
    return (.26 * math.exp(-x / 9) * math.cos(x * .95), .26 * math.exp(-x / 9) * math.sin(x * .95)) if 0 <= x < 40 and g < CADE[3] else (0.0, 0.0)


def semnul(t):
    """(x, z, mărimea, legănarea): semnul întrebării sare din farfurioara goală cât se gândește copilul."""
    import livada as V
    g = float(t) % FINAL
    for i in range(3):
        a, b = INTREB[i] + (3 if i != 1 else 1), RASP[i] + 3
        if a <= g < b + 5: x = g - a; k = (1 - math.exp(-x / 2.6) * math.cos(x * .80)) * (1 - ne((g - b) / 4)); return V.LOC[FURAT[i]], .085 * abs(math.sin(math.pi * x / BAT)), max(k, 0.0), .16 * math.sin(2 * math.pi * x / (2 * BAT))
    return None


# ---------------------------------------------------------------- săriturile și drumurile
def drum(g, hop, p0):
    """Săriturile: (pleacă, aterizează, cât de sus, unde ajunge). Întoarce (x, y, z, cât e în aer, cadre de la aterizare, cât de tare)."""
    (x, y), z, air, d, h0 = p0, 0.0, 0.0, 99.0, 0.0
    for a, b, h, p1 in hop:
        if g >= b: x, y = p1 or (x, y); d, h0 = g - b, h; continue
        if g > a: u = (g - a) / (b - a); q = p1 or (x, y); e = u * u * (3 - 2 * u) * .4 + u * .6; x, y = x + (q[0] - x) * e, y + (q[1] - y) * e; z = 4 * h * u * (1 - u); air = math.sin(math.pi * u) * min(1, h * 3)
        break
    return x, y, z, air, d, h0


HOPM = ((-6, 3, .22, None), (12, 18, .05, None), (24, 30, .05, None), (36, 42, .05, None), (48, 54, .10, None), (78, 84, .12, None), (120, 129, .26, None), (162, 168, .06, None), (192, 198, .10, None), (216, 222, .12, None), (246, 255, .26, None), (282, 288, .06, None), (312, 319, .42, ASCUNS), (335, 342, .46, ACASA), (384, 390, .10, None), (426, 437, .36, None), (456, 462, .12, None), (462, 471, .22, None))
HOPm = ((-6, 2, .26, None), (6, 12, .08, None), (18, 24, .08, None), (30, 36, .10, None), (48, 54, .12, None), (55, 61, .50, ASCUNSM), (76, 82, .55, ACASAM), (120, 125, .07, None), (162, 171, .30, None), (193, 198, .48, ASCUNSM), (214, 220, .52, ACASAM), (246, 251, .07, None), (282, 291, .30, None), (312, 318, .12, None), (328, 333, .12, None), (342, 348, .08, None), (382, 390, .24, None), (426, 432, .14, None), (435, 442, .20, None), (445, 452, .20, None), (456, 462, .14, None), (462, 470, .26, None))


def _saritura(q, g, hop, p0, moale=1.0):
    x, y, z, air, d, h = drum(g, hop, p0); sz = turtire(d, 4, (.05 + .24 * min(h, .6)) * moale) * (1 + .10 * air)
    for a, _, h, _ in hop: sz *= 1 - (.05 + .12 * min(h, .5)) * bump(g, a - 3, a - .3, 2) * (g < a)
    q["x"], q["y"], q["z"], q["air"] = x, y, z, air; return sz


def _mestecat(q, g, a, b):
    """Obrajii plini, care mestecă, și înghițitura de la sfârșit."""
    k = bump(g, a, b, 2.5); q["cheek"] = max(q["cheek"], k * (.85 + .15 * math.sin((g - a) * 1.5))); q["open"] = q["open"] * (1 - k) + .03 * k; q["smile"] = q["smile"] * (1 - k) + .25 * k; q["width"] = q["width"] * (1 - k) + .62 * k; q["round"] = max(q["round"] * (1 - k), .15 * k)
    if b <= g < b + 10: u = (g - b) / 10; q["lump"] = .60 - .42 * u; q["lumpr"] = .16 * math.sin(math.pi * min(1, u * 1.15 + .05))
    return 1 + .030 * k * math.sin((g - a) * 1.5)


def _fluiera(q, g, a, b):
    """Nevinovat: fluieră și se uită în altă parte."""
    k = bump(g, a, b, 3); q["round"] = max(q["round"], .95 * k); q["open"] = q["open"] * (1 - k) + (.10 + .05 * math.sin((g - a) * .9)) * k; q["brow"] += .45 * k; q["ry"] += .06 * k * math.sin((g - a) * .52); q["armL"], q["armR"] = q["armL"] * (1 - k) + .12 * k, q["armR"] * (1 - k) + .12 * k; return k


def _nega(q, g, a, b, ampl=.36):
    k = bump(g, a, b, 2.5); q["rz"] += ampl * k * math.sin((g - a) * .82); q["wide"] = max(q["wide"], .55 * k); q["tilt"] += .55 * k; q["brow"] += .35 * k; return k


# ---------------------------------------------------------------- Blup
_RZ = tr((-6, 0), (0, 0), (78, 0), (86, .10), (102, .14), (114, 0), (121, 0), (131, .50), (138, .50), (145, .05), (184, .05), (192, 0), (240, 0), (253, 0), (261, .50), (267, .50), (274, .05), (303, .05), (312, 0), (336, 0), (344, -.30), (378, -.34), (386, .16), (402, .18), (408, 0), (426, 0), (FINAL, 0), (FINAL + 9, 0))
UITE = ((-10, "cam"), (10, "ananas"), (17, "pepene"), (23, "portocala"), (29, "capsuna"), (38, "cam"), (80, "capsuna"), (92, "cam"), (109, "sus"), (118, "cam"), (129, "mic"), (180, "cam"), (218, "portocala"), (226, "cam"), (236, "sus"), (245, "cam"), (256, "mic"), (300, "cam"), (339, "colt"), (362, "mic"), (369, "colt"), (383, "mic"), (400, "cam"), (432, "burtaM"), (443, "cam"), (457, "capac"), (464, "cam"), (FINAL + 10, "cam"))
CLIP = (22, 99, 133, 234, 260, 356, 391)


def mare(t):
    g = float(t) % FINAL; g = g - FINAL if g >= CADE[3] + 6 else g; q = dict(NOU); q.update(blush=1.0, k=1.0, iris=1.0, wide=0.0, pupil=1.08, brow=.35, open=.62, smile=1.0, armL=.30, armR=.30, burta=0.0, vede=0.0); sz = _saritura(q, g, HOPM, ACASA); q["rz"] = float(_RZ(g))
    q["bx"] = .030 * math.sin(2 * math.pi * g / 48); q["ry"] = .022 * math.sin(2 * math.pi * g / 48 + .8)
    k = bump(g, -5, 6, 3); q["armL"] = q["armR"] = .30 + .68 * k; q["open"] += .30 * k  # „ta-daa!”
    k = bump(g, 9, 42, 4); q["armL"], q["armR"] = max(q["armL"], .62 * k), max(q["armR"], .62 * k)
    # ochii închiși și mâinile peste ei cât stă capacul (în runda a doua trage cu ochiul: de aici îi vine pofta)
    for a, b in ((50, 77), (194, 215)): k = bump(g, a, b, 2.2); q["lid"] = max(q["lid"], k); q["open"] = q["open"] * (1 - k) + .10 * k; q["brow"] += .25 * k; q["armL"], q["armR"] = q["armL"] * (1 - k) + .75 * k, q["armR"] * (1 - k) + .75 * k; q["rx"] += .05 * k; sz *= 1 + .022 * k * math.sin((g - a) * 1.047)
    k = bump(g, 201, 212, 1.8)
    if k > .01: q["doi"] = True; q["lidL"], q["lidR"] = 1.0 - .66 * k, 1.0; q["ry"] += .05 * k; q["privL"] = k
    q["ascund"] = max(bump(g, 49, 77, 3), bump(g, 193, 215, 3)); q["trage"] = bump(g, 201, 212, 2.2)
    for a, b in ((79, 87), (217, 224)): k = bump(g, a, b, 2.5); q["wide"] = max(q["wide"], .9 * k); q["open"] = q["open"] * (1 - k) + .34 * k; q["round"] = max(q["round"], .85 * k); q["brow"] += .55 * k; q["tilt"] += .25 * k; q["rx"] += .10 * k  # „oo!”
    for a, b in ((INTREB[0], 110), (INTREB[1], 237)): k = bump(g, a, b, 3); q["armL"], q["armR"] = q["armL"] * (1 - k) + .72 * k, q["armR"] * (1 - k) + .72 * k; q["tilt"] += .40 * k; q["brow"] += .20 * k; q["ry"] += .07 * k * math.sin((g - a) * .35)
    for a, b in ((110, 118), (237, 244)): k = bump(g, a, b, 2.5); q["round"] = max(q["round"], .7 * k); q["open"] = q["open"] * (1 - k) + .10 * k; q["ry"] -= .09 * k; q["brow"] += .3 * k; q["tilt"] += .3 * k  # se gândește
    for a in RASP[:2]: k = bump(g, a, a + 11, 2.5); q["armL"], q["armR"] = q["armL"] * (1 - k) + 1.0 * k, q["armR"] * (1 - k) + 1.0 * k; q["brow"] += .45 * k; q["open"] = max(q["open"], .8 * k); q["wide"] = max(q["wide"], .35 * k)  # „știu!”
    for a, b in ((132, 160), (259, 280)):  # îl bănuiește
        k = bump(g, a, b, 4); q["tilt"] -= .62 * k; q["brow"] = q["brow"] * (1 - k) + .15 * k; q["lid"] = max(q["lid"], .34 * k); q["lidlow"] = .26 * k; q["open"] = q["open"] * (1 - k) + .04 * k; q["smile"] = q["smile"] * (1 - k) - .10 * k; q["armL"], q["armR"] = q["armL"] * (1 - k) + .16 * k, q["armR"] * (1 - k) + .16 * k
    for a, b in ((163, 190), (283, 310)): k = bump(g, a, b, 2.5); q["wide"] = max(q["wide"], .8 * k); q["open"] = q["open"] * (1 - k) + .30 * k; q["brow"] += .5 * k; q["round"] = max(q["round"], .6 * k)
    # runda a treia: se ascunde (e mai mare decât capacul), mestecă, se face că plouă
    k = bump(g, 314, 338, 3); q["lid"] = max(q["lid"], k); q["brow"] += .5 * k; sz *= 1 - .20 * k; q["wob"] = .02 * k * math.sin(g * .9)
    for h in RONT[2]: y = g - h; sz *= 1 - .07 * math.exp(-max(y, 0) / 2.2) * math.cos(y * 1.3) * (0 <= y < 8); q["rx"] += .10 * bump(g, h - 2, h + 1, 2)
    sz *= _mestecat(q, g, 320, 377)
    q["drept"] = 1 - bump(g, 310, 346, 3)  # în spatele capacului, brațul din dreapta se trage înăuntru: altfel trece prin fața celui mic
    k = bump(g, 337, 384, 3); q["armL"], q["armR"] = q["armL"] * (1 - k) + .20 * k, q["armR"] * (1 - k) + .10 * k; q["fL"], q["fR"] = -.9 * k, -1.5 * k  # nevinovat, cu mâinile la spate: brațul din dreapta nu mai trece prin fața celui mic
    k = bump(g, 383, 424, 2.5); q["wide"] = max(q["wide"], .85 * k); q["pupil"] -= .18 * k; q["open"] = q["open"] * (1 - k) + .05 * k; q["brow"] += .4 * k; q["cheek"] = max(q["cheek"], .10 * k); q["armL"], q["armR"] = q["armL"] * (1 - k) + .12 * k, q["armR"] * (1 - k) + .12 * k
    _nega(q, g, NUEU[2], NUEU[2] + 16, .26)
    k = bump(g, HAC[2] - .5, HAC[2] + 15, 2); q["armL"], q["armR"] = q["armL"] * (1 - k) + 1.0 * k, q["armR"] * (1 - k) + 1.0 * k; q["wide"] = max(q["wide"], k); q["open"] = q["open"] * (1 - k) + .42 * k; q["round"] = max(q["round"], .9 * k); q["brow"] += .5 * k; q["rx"] += .05 * bump(g, HAC[2] + 6, HAC[2] + 15, 3)
    k = bump(g, 443, 455, 3); q["happy"] = max(q["happy"], k); q["open"] = q["open"] * (1 - k) + .56 * k; q["ry"] += .06 * k * math.sin(g * .9); q["armL"], q["armR"] = q["armL"] * (1 - k) + .55 * k, q["armR"] * (1 - k) + .55 * k; sz *= 1 + .025 * k * math.sin(g * 1.5)  # „bine, eu am fost!”
    q["burta"] = .85 * _creste(g, RONT[2]) * _gata(g); q["vede"] = ne((g - HAC[2] + .5) / 2.0) * (g < CADE[3] + 3)
    if q["happy"] < .1 and q["lid"] < .3: q["lid"] = max(q["lid"], *(float(np.clip(1.25 - abs(g - e) / 1.6, 0, 1)) for e in CLIP))
    q["sz"] = sz; return q


def _creste(g, r): return sum(ne((g - a - 1) / 4) for a in r) / 3  # burta crește cu fiecare mușcătură
def _gata(g): return 1 - ne((g - CADE[3] - 1) / 3)  # capacul o ascunde, apoi e iar cum a fost


# ---------------------------------------------------------------- cel mic
_RZm = tr((-6, 0), (0, -.10), (30, -.05), (46, 0), (51, -.35), (55, -.10), (61, 0), (76, 0), (84, .24), (114, .28), (121, -.10), (134, -.18), (142, 0), (160, 0), (180, 0), (188, -.05), (196, 0), (214, 0), (222, .24), (243, .28), (248, -.10), (262, -.18), (272, 0), (304, 0), (312, 0), (326, -.30), (333, -.30), (337, .05), (343, -.10), (347, -.42), (378, -.42), (383, -.38), (394, -.40), (404, -.42), (428, -.36), (442, -.12), (450, -.20), (458, 0), (FINAL, -.10), (FINAL + 8, -.10))
UITEm = ((-10, "capsuna"), (4, "capsuna"), (33, "capsuna"), (45, "capac"), (49, "mare"), (54, "cam"), (80, "colt"), (102, "cam"), (108, "colt"), (121, "mare"), (139, "cam"), (167, "burtam"), (178, "cam"), (192, "capac"), (216, "colt"), (231, "cam"), (237, "colt"), (247, "mare"), (270, "cam"), (287, "burtam"), (298, "cam"), (311, "capac"), (324, "ascuns"), (333, "cam"), (339, "pepene"), (346, "mare"), (358, "cam"), (366, "mare"), (427, "burtaM"), (442, "cam"), (457, "capac"), (463, "capsuna"), (FINAL + 10, "capsuna"))
CLIPm = (20, 95, 131, 150, 230, 262, 306, 351, 374, 397, 418)


def mic(t):
    g = float(t) % FINAL; g = g - FINAL if g >= CADE[3] + 6 else g; q = dict(NOU); q.update(k=KM, blush=1.0, iris=1.0, wide=0.0, pupil=1.12, open=.55, smile=1.0, brow=.50, tilt=0.0, armL=.35, armR=.35, burta=0.0, vede=0.0); sz = _saritura(q, g, HOPm, ACASAM); q["rz"] = float(_RZm(g)); q["ry"] = .03 * math.sin(2 * math.pi * g / 24)
    k = bump(g, -5, 6, 3); q["armL"], q["armR"] = q["armL"] + .62 * k, q["armR"] + .62 * k; q["open"] += .35 * k
    k = bump(g, 8, 43, 4); q["armL"], q["armR"] = q["armL"] * (1 - k) + (.55 + .25 * math.sin(g * .52)) * k, q["armR"] * (1 - k) + (.55 - .25 * math.sin(g * .52)) * k; q["wide"] = max(q["wide"], .45 * k); q["open"] += .15 * k; q["rx"] += .10 * k; q["pupil"] += .10 * k  # poftă
    k = bump(g, 49, 57, 2); q["tilt"] -= .50 * k; q["lid"] = max(q["lid"], .28 * k); q["lidlow"] = .3 * k; q["open"] = q["open"] * (1 - k) + .22 * k; q["width"] = 1 + .15 * k  # are un plan
    for a, b in ((60, 77), (198, 215)): k = bump(g, a, b, 2); sz *= 1 - .22 * k; q["open"] = q["open"] * (1 - k) + .1 * k
    for a, b in SCOATE: k = bump(g, a, b, 2.2); q["z"] += .70 * k; q["wide"] = max(q["wide"], .55 * k); q["ry"] += .10 * k * math.sin((g - a) * .95); sz *= 1 + .10 * k  # scoate capul de după capac, cu obrajii plini: copilul îl vede, Blup nu
    sz *= _mestecat(q, g, 64, 97) * _mestecat(q, g, 202, 229); _fluiera(q, g, 107, 118); _fluiera(q, g, 238, 244)
    for a, b in ((121, 139), (247, 271)): k = bump(g, a, b, 2); q["wide"] = max(q["wide"], .95 * k); q["pupil"] -= .28 * k; q["open"] = q["open"] * (1 - k) + .06 * k; q["smile"] = q["smile"] * (1 - k) - .1 * k; q["brow"] += .4 * k; q["tilt"] += .3 * k  # prins!
    for a, d in ((NUEU[0], 15), (NUEU[1], 7)): k = _nega(q, g, a, a + d); q["armL"], q["armR"] = q["armL"] * (1 - k) + (.45 + .3 * math.sin((g - a) * .82)) * k, q["armR"] * (1 - k) + (.45 - .3 * math.sin((g - a) * .82)) * k
    for a in HAC[:2]: k = bump(g, a - .5, a + 12, 1.6); q["armL"], q["armR"] = q["armL"] * (1 - k) + 1.0 * k, q["armR"] * (1 - k) + 1.0 * k; q["wide"] = max(q["wide"], k); q["open"] = q["open"] * (1 - k) + .40 * k; q["round"] = max(q["round"], .85 * k); q["brow"] += .55 * k; q["pupil"] -= .15 * k  # HÂC!
    for a, b in ((177, 193), (297, 312)): k = bump(g, a, b, 2.5); q["open"] = q["open"] * (1 - k) + .30 * k; q["smile"] = 1.0; q["tilt"] += .5 * k; q["brow"] += .2 * k; q["armL"], q["armR"] = q["armL"] * (1 - k) + .20 * k, q["armR"] * (1 - k) + .20 * k; q["width"] = 1 + .1 * k  # zâmbet vinovat
    # runda a treia: acum el închide ochii, îl vede pe cel mare și întreabă ca un părinte
    k = bump(g, 314, 324, 2.2); q["ascund"] = bump(g, 313, 323, 2.6); q["lid"] = max(q["lid"], k); q["open"] = q["open"] * (1 - k) + .12 * k; q["brow"] += .2 * k
    k = bump(g, 326, 343, 2); q["wide"] = max(q["wide"], k); q["open"] = q["open"] * (1 - k) + .85 * k; q["round"] = max(q["round"], .55 * k); q["brow"] += .5 * k; q["tilt"] += .2 * k; q["pupil"] -= .15 * k
    k = bump(g, 346, 425, 3); q["tilt"] -= .55 * k; q["brow"] = q["brow"] * (1 - k) + .20 * k; q["lid"] = max(q["lid"], .22 * k); q["open"] = q["open"] * (1 - k) + .08 * k; q["smile"] = q["smile"] * (1 - k) + .05 * k; q["armL"], q["armR"] = q["armL"] * (1 - k) + .30 * k, q["armR"] * (1 - k) + .30 * k; q["ry"] += .05 * k * math.sin((g - 346) * .26)
    k = bump(g, RASP[2], RASP[2] + 16, 2); q["armL"] = q["armL"] * (1 - k) + .95 * k; q["open"] = max(q["open"], .6 * k); q["lid"] *= 1 - k
    k = bump(g, 427, 455, 3); q["happy"] = max(q["happy"], bump(g, 433, 455, 3)); q["open"] = q["open"] * (1 - k) + .58 * k; q["wide"] *= 1 - k; q["armL"], q["armR"] = q["armL"] * (1 - k) + (.75 + .2 * math.sin(g * .9)) * k, q["armR"] * (1 - k) + (.75 - .2 * math.sin(g * .9)) * k; sz *= 1 + .035 * k * math.sin(g * 1.7)  # râde
    q["burta"] = (.62 * _creste(g, RONT[0]) + .50 * _creste(g, RONT[1])) * _gata(g); q["vede"] = ne((g - HAC[0] + .5) / 2.0) * (g < CADE[3] + 3)
    if q["happy"] < .1 and q["lid"] < .3: q["lid"] = max(q["lid"], *(float(np.clip(1.25 - abs(g - e) / 1.6, 0, 1)) for e in CLIPm))
    q["sz"] = sz; return q


# ---------------------------------------------------------------- burta: se umflă, apoi se vede prin ea
ZB, RB = .345, (.66, .300)  # mijlocul ferestrei din burtă și razele ei, pe corpul în repaus
FA, FW = .30, .27  # cât se înalță și cât se lățește burta plină


def umfla(b, sz):
    """Burta plină: jumătatea de jos crește ca o minge, fața urcă deasupra ei. Blup rămâne rotund."""
    if b < .01: return None

    def f(v):
        z = v[:, 2] / max(sz, .05); u = np.clip(z / .70, 0, 1); g = .14 + .86 * np.exp(-((z - .34) / .46) ** 2); w = 1 + FW * b * g
        return np.stack([v[:, 0] * w, v[:, 1] * (w + .08 * b * g), v[:, 2] + FA * b * sz * u * u * (3 - 2 * u)], 1)
    return f


# ce e în burtă: (fructul, de când, locul în corpul în repaus, mărimea, înclinarea, cât se apleacă spre noi)
IN = {"m": (("capsuna", 0, (.0, -.34, .315), 1.06, .22, .08), ("portocala", 1, (.315, -.34, .285), .98, -.16, .74)), "M": (("pepene", 2, (.0, -.36, .325), 1.16, .10, -.05),)}


def plutire(i, t, faza):
    """(dreapta, sus, înclinarea) pentru fructul din burtă: plutește, iar la „hâc!” sare."""
    g = float(t) % FINAL; x, z, r = .020 * math.sin(g * .16 + faza), .014 * math.sin(g * .21 + 1.7 * faza), .10 * math.sin(g * .13 + faza)
    for h in HAC[i:]:
        y = g - h
        if 0 <= y < 40: e = math.exp(-y / 8); z += .10 * e * math.sin(y * .62); r += .50 * e * math.sin(y * .50 + .3 * faza)
    return x, z, r


def loc_m(t):
    """Căpșuna îi face loc portocalei."""
    return ne((float(t) % FINAL - HAC[1] + 1) / 3) * (float(t) % FINAL < CADE[3] + 4)


class Scene(Z.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import blup as B
        import bpy
        import livada as T
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.T, s.bpy, s.M, s.V = B, L, T, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = T.construieste(sc, dens); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22
        sc.cycles.transparent_max_bounces = 10
        s.b = B.Blup(c); s.b.colour("roz"); s.m1 = B.Blup(c, "micul"); s.m1.colour(GALBEN); s.cu, s.bu = {}, {}
        for n, b, c0, c1, pl, te in (("M", s.b, (1.0, .62, .72), (.96, .16, .34), (.80, .030, .12), (1.0, .93, .95)), ("m", s.m1, (1.0, .95, .66), (1.0, .66, .10), (.92, .36, .004), (1.0, .99, .95))): s.fereastra(b.mat, pl, te); s.cu[n] = s.cupa(c, b, c0, c1); s.bu[n] = s.bule(c, b)
        s.inb = {n: [(*T.fruct(c, fr, (s.b if n == "M" else s.m1).root), *x) for fr, *x in IN[n]] for n in IN}
        for n in IN:
            for e, o, *_ in s.inb[n]: s.luminos(o)
        s.ai = [o for b in (s.b, s.m1) for o in (*b.parts.values(), *b.eyes)]; s.key = L.key(sc, c, s.ai, 205); s.key.data.size = 3.4
        fr = [o for n in IN for _, o, *_ in s.inb[n]]; s.luz = L.key(sc, c, fr + [q[0] for q in s.cu.values()], 150); s.luz.data.size = 1.3; bl = bpy.data.collections.new("umbra_fructe")  # lumina din burtă: pielea nu face umbră pe fructe
        for o in fr: bl.objects.link(o)
        s.luz.light_linking.blocker_collection = bl
        s.plin = L.key(sc, c, s.ai, 85); s.plin.data.size = 4.0; s.plin.data.color = (1.0, .84, .62); s.plin.visible_glossy = False
        for o in sc.objects:
            if o.name.split(".")[0] in ("sol", "g", "copac", "trunchi", "deal", "lada_p", "scandura", "fata_masa"): o.visible_glossy = False
        cer_jos(sc)

    # ------------------------------------------------ jeleul străveziu
    def fereastra(s, mat, plin, tenta):
        """La mijlocul burții, jeleul devine limpede cât spune „BUR”: se vede înăuntru, cu o buză mai groasă pe margine și un luciu ca de borcan."""
        N, K = mat.node_tree.nodes, mat.node_tree.links; out = N["Material Output"]; pr = out.inputs[0].links[0].from_socket

        def m(op, *a):
            q = N.new("ShaderNodeMath"); q.operation = op
            for i, x in enumerate(a):
                if hasattr(x, "node"): K.new(x, q.inputs[i])
                else: q.inputs[i].default_value = x
            return q.outputs[0]

        def lin(x, a, b): q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Min"].default_value = a; q.inputs["From Max"].default_value = b; K.new(x, q.inputs["Value"]); return q.outputs[0]

        def banda(x, a, b, c, d): return m("MULTIPLY", lin(x, a, b), lin(x, d, c))

        def mix(f, a, b): q = N.new("ShaderNodeMixShader"); K.new(f, q.inputs[0]); K.new(a, q.inputs[1]); K.new(b, q.inputs[2]); return q.outputs[0]

        def em(c, t): q = N.new("ShaderNodeEmission"); q.inputs[0].default_value = (*c, 1); q.inputs[1].default_value = t; return q.outputs[0]
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; sep = N.new("ShaderNodeSeparateXYZ"); K.new(at.outputs["Vector"], sep.inputs[0]); x, y, z = sep.outputs; gu = N.new("ShaderNodeAttribute"); gu.attribute_name = "gura"; v = N.new("ShaderNodeValue"); v.name = "BUR"; v.outputs[0].default_value = 0.0
        a, b = m("DIVIDE", x, RB[0]), m("DIVIDE", m("SUBTRACT", z, ZB), RB[1]); e = m("MAXIMUM", m("SQRT", m("ADD", m("MULTIPLY", a, a), m("MULTIPLY", b, b))), m("SUBTRACT", 1.0, m("DIVIDE", m("SUBTRACT", gu.outputs["Fac"], .055), .34))); fi = m("ARCTAN2", b, a); fata = m("MULTIPLY", m("LESS_THAN", y, -.15), v.outputs[0])
        k = m("MULTIPLY", lin(e, 1.0, .90), fata); buza = m("MULTIPLY", m("MULTIPLY", banda(e, .84, .97, .99, 1.16), fata), .62)
        luciu = m("MULTIPLY", m("MULTIPLY", banda(e, .66, .77, .80, .89), banda(fi, 2.15, 2.60, 2.62, 3.10)), .62)
        clar = N.new("ShaderNodeBsdfTransparent"); clar.inputs[0].default_value = (*tenta, 1); inel = N.new("ShaderNodeBsdfDiffuse"); inel.inputs[0].default_value = (*plin, 1)
        # „TREC” = 1: privit prin burta celuilalt, corpul acesta nu se vede (mâna lui Blup stă în jeleul celui mic când sunt lipiți)
        tr = N.new("ShaderNodeValue"); tr.name = "TREC"; tr.outputs[0].default_value = 0.0; lp = N.new("ShaderNodeLightPath"); gol = N.new("ShaderNodeBsdfTransparent")
        K.new(mix(m("MULTIPLY", tr.outputs[0], m("GREATER_THAN", lp.outputs["Transparent Depth"], .5)), mix(buza, mix(k, pr, mix(luciu, clar.outputs[0], em((1.0, .97, .92), .95))), mix(m("ADD", v.outputs[0], -.55), inel.outputs[0], em(plin, .55))), gol.outputs[0]), out.inputs[0])

    def cupa(s, c, b, c0, c1):
        """Înăuntrul burții: un castron de jeleu luminos, prins cu marginea de piele, exact în spatele ferestrei. Se mișcă odată cu corpul."""
        n = 72; th = np.linspace(0, 2 * math.pi, n, endpoint=False); q = 1.03; X0, Z0 = RB[0] * q * np.cos(th), ZB + RB[1] * q * np.sin(th); ys = np.array([s.B.front(float(x), float(max(z, .03)))[0][1] for x, z in zip(X0, Z0)]) + .012; P, A = [], []
        for u in np.r_[np.sin(np.linspace(.02, 1.36, 13)), .99, 1.0]: w = u ** 14; P.append(np.stack([X0 * u, ys * w + (-.10 - .34 * u * u) * (1 - w), ZB + (Z0 - ZB) * u], 1)); A.append(np.full(n, u) - .22 * np.sin(th) * u)
        P = np.vstack(P).astype(np.float32); f = s.B.grid_faces(len(A), n, True); f = np.vstack([f, [(0, (j + 1) % n, j) for j in range(1, n - 1)]]); me = s.L.mesh("cupa", P, f, None, np.concatenate(A)); m = s.bpy.data.materials.new("cupa"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; pb = N["Principled BSDF"]
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "v"; r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; r.color_ramp.interpolation = "EASE"; e[0].position, e[0].color = .05, (*c0, 1); e[1].position, e[1].color = 1.0, (*c1, 1); K.new(at.outputs["Fac"], r.inputs[0]); K.new(r.outputs[0], pb.inputs["Base Color"]); K.new(r.outputs[0], pb.inputs["Emission Color"]); pb.inputs["Emission Strength"].default_value = .62; pb.inputs["Roughness"].default_value = .8; pb.inputs["Specular IOR Level"].default_value = .1
        me.materials.append(m); o = s.L.obj(c, "cupa", me); o.parent = b.root; return o, P, np.array([s.B.front(float(x), float(max(z, .03)))[0][1] for x, _, z in P])

    def bule(s, c, b, n=7):
        """Bulele de aer din jeleu: urcă încet, iar la „hâc!” sar."""
        m = s.bpy.data.materials.get("bula")
        if not m:
            m = s.bpy.data.materials.new("bula"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; tr_ = N.new("ShaderNodeBsdfTransparent"); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (1.0, .98, .93, 1); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .42; mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = .10; mr.inputs["From Max"].default_value = .62; mr.inputs["To Min"].default_value = .06; mr.inputs["To Max"].default_value = .62; K.new(lw.outputs["Facing"], mr.inputs["Value"]); mx = N.new("ShaderNodeMixShader"); K.new(mr.outputs[0], mx.inputs[0]); K.new(tr_.outputs[0], mx.inputs[1]); K.new(e.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], N["Material Output"].inputs[0])
        me = s.bpy.data.meshes.get("bula") or s.L.ball_mesh("bula", 1.0, m, 20); o = []
        for i in range(n): q = s.L.obj(c, "bula", me); q.parent = b.root; o.append(q)
        return o

    def luminos(s, o):
        """Fructul din burtă primește puțină lumină proprie: jeleul nu trebuie să-l întunece."""
        o.data = o.data.copy()
        for i, m in enumerate(o.data.materials): q = m.copy(); b = q.node_tree.nodes["Principled BSDF"]; cul = b.inputs["Base Color"]; b.inputs["Emission Strength"].default_value = .05; o.data.materials[i] = q; b.inputs["Emission Color"].default_value = cul.default_value if not cul.is_linked else b.inputs["Emission Color"].default_value

    def in_burta(s, n, f, p, q):
        """Așază cupa și fructele din burta lui n."""
        o, P, fs = s.cu[n]; vad = q["vede"] > .01; o.hide_render = not vad; (s.b if n == "M" else s.m1).mat.node_tree.nodes["BUR"].outputs[0].default_value = q["vede"]
        if vad:  # în spatele gurii, castronul se dă înapoi: altfel marginea lui se vede printre dinți
            k = np.clip(1 - (s.B.gura2d(P[:, 0].astype(np.float32), P[:, 2].astype(np.float32), p) - .02) / .08, 0, 1); P = P.copy(); P[:, 1] = P[:, 1] * (1 - k) + np.maximum(P[:, 1], fs + .33) * k
            o.data.vertices.foreach_set("co", s.B.deform(P, p).astype(np.float32).ravel()); o.data.update()
        g = f % FINAL
        for j, o in enumerate(s.bu[n]):  # bulele
            o.hide_render = not vad
            if not vad: continue

            def urca(t, j=j): u = (.37 * j + (t % FINAL) * (.012 + .003 * (j % 3))) % 1.0; h = min((h for h in HAC if t % FINAL >= h - 1), key=lambda h: t % FINAL - h, default=None); d = .07 * math.exp(-(t % FINAL - h) / 7) * math.sin((t % FINAL - h) * .7 + j) if h else 0.0; x = RB[0] * .78 * math.sin(2.4 * j + .8); lim = RB[1] * math.sqrt(max(.05, 1 - (x / RB[0]) ** 2)) * .86; r_ = (.020 + .012 * (j % 3)) * min(1, 6 * u, 6 * (1 - u)); v = s.B.deform(np.array([(x + .03 * math.sin(t * .11 + 2 * j), -.62 + .05 * math.sin(3.1 * j), ZB - lim + 2 * lim * u + d)]), p)[0]; return dict(location=tuple(v), scale=(max(r_, .001),) * 3)
            s.misca(o, urca, f, ("location",))
        for j, (e, oo, i, loc, k, ry, rx) in enumerate(s.inb[n]):
            oo.hide_render = not (vad and HAC[i] - .5 <= g < CADE[3] + 4)
            if oo.hide_render: continue

            def fel(t, i=i, loc=loc, k=k, ry=ry, rx=rx, j=j):
                x, z, r = plutire(i, t, j * 2.1 + i); u = loc_m(t) if n == "m" and j == 0 else 0.0; v = s.B.deform(np.array([(loc[0] + x - .30 * u, loc[1], loc[2] + z)]), p)[0]; a = min(1.0, (t - HAC[i] + 1.5) / 3) if t >= HAC[i] - 1 else .3; w = k * (1 - .10 * u) * max(.3, a)
                return dict(location=tuple(v), rotation_euler=(rx, ry + r - .10 * u, 0), scale=(w,) * 3)
            s.misca(e, fel, f, ("location", "rotation_euler", "scale"))

    def poza_brat(s, l, h, p, k, T, pumn=1.0, desf=1.55, ies=None, arc=(.95, .80)):
        """Brațul lung din partea l până la punctul h (în spațiul corpului): k = cât a plecat de la brațul scurt, T = încotro arată palma."""
        a, h0 = s.B.arm_pts(l, p.armR if l > 0 else p.armL, 0.0); h1 = h0 + (np.asarray(h, float) - h0) * k; d = np.linalg.norm(h1 - a) + 1e-6; t0 = _n(_n(h0 - a) * (1 - k) + (np.asarray(ies, float) if ies is not None else _n(np.asarray(h, float) - a)) * k); t1 = _n(_n(h0 - a) * (1 - k) + np.asarray(T, float) * k)
        return l, hermite(a, t0 * d * arc[0], h1, t1 * d * arc[1], 22), np.linspace(.128, .150, 22), palma(h1, t1, k=pumn * k, parte=-l, desf=desf)

    def maini_la_ochi(s, p, q):
        """Mâinile peste ochi, ca la v-ați ascunselea; „trage” = o mână coboară puțin și ochiul se uită."""
        k = q.get("ascund", 0.0)
        if k < .03: return
        o = []
        for l in (-1, 1): u = q.get("trage", 0.0) * (l < 0); o.append(s.poza_brat(l, (l * (.35 + .10 * u), -1.24, 1.24 - .40 * u), p, k, (-l * (.20 - .1 * u), -.05, .98), 1.0, 1.30, _n((l * .70, -.62, .10)), (.95, .62)))
        p.brat = o; p.lipire = .03; p.brat_fata = True

    # ------------------------------------------------ cadrul
    def frame(s, f, balls=None, say=None, h=.02):
        L, r, T = s.L, s.r, s.T; t = float(f % FINAL); v = say.get(f % FINAL) if say else None; q, qm = mare(t), mic(t); cm = cam(t); F_ = {n: np.array((x, T.YT, T.TAVA + .28)) for n, x in T.LOC.items()}
        tin = dict(cam=np.array(cm[0]), mare=np.array((q["x"], q["y"] - .8, 1.2 + q["z"])), mic=np.array((qm["x"], qm["y"] - .5, .7)), burtaM=np.array((q["x"], -2.2, -.6)), burtam=np.array((qm["x"], qm["y"] - 1.5, -.8)), sus=np.array((-1.6, -3.4, 4.6)), colt=np.array((4.2, -4.2, 3.6)), capac=np.array((0, T.YT, 1.0)), ascuns=np.array((q["x"], q["y"] - .4, 1.1)), **F_)
        tinM = dict(tin, colt=np.array((-4.6, -4.2, 3.9)))
        q["lx"], q["lz"] = Z.privire(q, UITE, t if t < CADE[3] + 6 else t - FINAL, lambda n: tinM[n]); qm["lx"], qm["lz"] = Z.privire(qm, UITEm, t if t < CADE[3] + 6 else t - FINAL, lambda n: tin[n])
        if q.get("privL"): q["lx"], q["lz"] = .36, -.40
        p, pm = s.poza_mica(q), s.poza_mica(qm)
        if v:
            vo, vw, vr, k = v[1]; x = p if v[0] == "M" else pm; x.open += (vo - x.open) * k; x.width += (vw - x.width) * k; x.round += (vr - x.round) * k; x.open, x.round = float(np.clip(x.open, 0, 1.6)), float(np.clip(x.round, 0, 1)); x.cheek *= 1 - k
        p.brate = (1.0, q["drept"]) if q["drept"] < .99 else 1.0; s.b.mat.node_tree.nodes["TREC"].outputs[0].default_value = float(qm["vede"] > .01 and q["vede"] < .01)
        s.maini_la_ochi(p, q); s.maini_la_ochi(pm, qm); p.post, pm.post = umfla(q["burta"], p.sz), umfla(qm["burta"], pm.sz)
        s.pune(s.b, f, mare, p, h); s.pune(s.m1, f, mic, pm, max(h * 1.25, .024)); s.in_burta("M", f, p, q); s.in_burta("m", f, pm, qm)
        # capacul, tava, semnul întrebării
        if capacul(t) is None: r["capac"].animation_data_clear(); r["capac"].location = (0, 0, -60)
        else: s.misca(r["capac"], lambda x: (lambda a: dict(location=a[0], rotation_euler=a[1], scale=(1 / math.sqrt(a[2]), 1 / math.sqrt(a[2]), a[2])))(capacul(x) or capacul(t)), f, ("location", "rotation_euler", "scale"))
        for n, (e, o) in r["fructe"].items():
            o.hide_render = mancat(n, t)
            if not o.hide_render: s.misca(e, lambda x, n=n: (lambda a: dict(location=(T.LOC[n], T.YT, T.TAVA - .055 + T.CENTRU[n] * a[1] + a[0]), rotation_euler=(0, a[2], .25 * math.sin(list(T.LOC).index(n) * 2.0)), scale=(1 / math.sqrt(a[1]), 1 / math.sqrt(a[1]), a[1])))(fructul(n, x)), f, ("location", "rotation_euler", "scale"))
        for n, o in r["farf"].items(): a, b = farfuria(n, t); o.rotation_euler = (a, b, 0); o.location.z = T.MASA + .030 + .26 * max(abs(a), abs(b)) * .8
        x = semnul(t)
        if x is None: r["semn"].animation_data_clear(); r["semn"].location = (0, 0, -60)
        else: s.misca(r["semn"], lambda y: (lambda a: dict(location=(a[0], T.YT - .02, T.TAVA - .03 + a[1]), rotation_euler=(0, a[3], 0), scale=(max(a[2], .01),) * 3))(semnul(y) or x), f, ("location", "rotation_euler", "scale"))
        # livada: merele tresar la fiecare izbitură, stegulețele flutură, fluturii zboară
        g = t; iz = sum(math.exp(-(g - c) / 7) * math.sin((g - c) * .9) for c in CADE if 0 <= g - c < 40)
        for i, (e, _, q0) in enumerate(r["mere"]): e.location = (q0[0] + .030 * iz * math.sin(i), q0[1], q0[2] + .035 * iz * math.cos(1.7 * i))
        for e, i in r["steag"]: e.rotation_euler.x = .20 * math.sin(2 * math.pi * (g / 57 - i * .13)) + .30 * iz * .5
        for i, e in enumerate(r["fs"]): e.rotation_euler.y = .06 * math.sin(2 * math.pi * (g / 114 + .3 * i)) + .05 * iz
        for i, (e, a, b) in enumerate(r["fluturi"]):
            w = 2 * math.pi * (g / FINAL + .37 * i); e.location = ((-1.55, 1.15)[i] + .75 * math.sin(2 * w), 1.4 + .6 * math.cos(w), (2.75, 2.35)[i] + .28 * math.sin(3 * w) + .10 * iz); e.rotation_euler = (.5, 0, math.atan2(-1.5 * math.cos(2 * w), .3) * .35 + (-.5, .5)[i]); k = .25 + .95 * abs(math.sin(math.pi * (g + 3 * i) / 6)); a.rotation_euler = (0, k, 0); b.rotation_euler = (0, -k, 0)
        c = np.array((.55 * q["x"] + .45 * qm["x"], .5 * (q["y"] + qm["y"]), 1.0)); L.aim(s.key, tuple(c + np.array((-2.6, -4.8, 3.2))), tuple(c)); L.aim(s.plin, tuple(c + np.array((3.6, -4.4, 1.0))), tuple(c)); L.aim(s.luz, tuple(c + np.array((-2.6, -3.4, 2.6))), (c[0], c[1], .4)); a = bump(t, 140, 186, 8) + bump(t, 270, 306, 8); L.camera(s.sc, *cm[:2], cm[2], (.4, -1.5 + .5 * a, .8), 5.6); s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); ap.add_argument("--fin", type=float, default=.02); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
