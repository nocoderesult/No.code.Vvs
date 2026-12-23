"""„Când se oprește muzica”: jocul statuilor, la petrecerea din grădină. Cel mic e DJ: stă pe butonul roșu al casetofonului și anunță
regula („Când zic stop, nu te miști!”). Blup dansează pe pătratele colorate; la „Stop!” încremenește și se umple de culoarea pătratului
pe care stă: albastru, apoi galben, apoi pe jumătate albastru, pe jumătate galben… verde. Cel mic vrea și el („E rândul meu!”), sare pe
ring, iar Blup întinde mâna pe la spate și apasă butonul: cel mic a rămas pe pătratul cu buline și se umple de buline. Sare înapoi pe
buton, muzica pornește: de la capăt. 17 s la 24 cadre/s, 120 de bătăi pe minut (o bătaie = 12 cadre, prima la cadrul 6).

  python dans.py cadre - DIR 0:408:20 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
from pat import ne, turtire  # noqa: E402
from tobogan import FPS, frames, spune, tr  # noqa: E402
from trezi import _n, bump, rot  # noqa: E402

FINAL, BAT = 408, 12
START, STOP = (6, 114, 198, 306), (54, 150, 234, 354)  # muzica pornește, muzica se oprește
VOCI = ("dans", "culori", "amestec", "trezi")
KM = .48  # cel mic față de cel mare
SAY = (("candstop", "m", 3), ("stop", "m", 50), ("ceculoare", "m", 65), ("blue", "M", 100), ("yellow", "M", 185), ("ask", "m", 246), ("green", "M", 292), ("randul", "m", 308), ("stop", "M", 349), ("buline", "m", 376))
GALBEN = (1.0, .60, .008)
CE = {"albastru": (.002, .15, .76), "galben": (1.0, .60, .008), "verde": (.022, .50, .045)}
SPUS = (105, 189, 295)  # culoarea a fost spusă: o ia tot ringul
APASA = 354  # palma lui Blup pe buton
PLEACA, VINE = 318, 330  # cel mic sare de pe casetofon pe ring
INAPOI = 396  # sare înapoi pe buton; aterizează la cadrul 6 al reluării


def roata(t): t = float(t) % FINAL; return t - FINAL if t >= 402 else t  # ultima săritură a lui Blup e începutul filmului
def roata_m(t): t = float(t) % FINAL; return t + FINAL if t < 6 else t  # cel mic aterizează pe buton abia la cadrul 6
def shots(): return [dict(n="dans", a=0, b=FINAL)]
def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii). „M” = Blup, „m” = cel mic."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


# ---------------------------------------------------------------- muzica: când cântă, bătaia, cât s-au învârtit rolele
def canta(t):
    """1 cât se aude muzica, 0 în tăcere; se oprește în două cadre."""
    g = float(t) % FINAL; return max(ne((g - a) / 1.5) * (1 - ne((g - b) / 2.5)) for a, b in zip(START, STOP))


def bataie(t, k=4.0, faza=0.0):
    """Lovitura de tobă: urcă în două cadre, se stinge în vreo zece."""
    x = (float(t) - 6 - faza) % BAT; return ne((x + .5) / 2.0) * math.exp(-max(x - 1.5, 0) / k) * canta(t)


def role(t):
    """Cât s-au rotit rolele (radiani): merg cu muzica, se frânează ca o bandă oprită; la capăt, un număr întreg de dinți."""
    g = float(t) % FINAL; s = 0.0
    for a, b in zip(START, STOP):
        if g > a: s += min(g, b) - a
        if g > b: x = min(g - b, 6.0); s += x - x * x / 12
    return math.radians(5.0) * s


# ---------------------------------------------------------------- camera
_CAM = ((-8, (0, -6.35, 2.05), (0, 0, 1.66)), (1, (0, -6.35, 2.05), (0, 0, 1.66)), (11, (0, -7.0, 2.12), (0, 0, 1.56)), (18, (-.12, -7.15, 2.14), (-.12, 0, 1.53)), (30, (.12, -7.15, 2.14), (.12, 0, 1.53)), (42, (0, -7.1, 2.14), (0, 0, 1.52)), (53, (-.40, -7.0, 2.18), (-.45, 0, 1.46)),
        (58, (-.66, -6.05, 2.46), (-.72, 0, 1.24)), (62, (-.64, -6.25, 2.48), (-.70, 0, 1.25)), (100, (-.66, -5.85, 2.38), (-.72, 0, 1.25)), (112, (-.52, -6.5, 2.24), (-.56, 0, 1.38)), (121, (-.34, -7.1, 2.14), (-.35, 0, 1.52)), (138, (.10, -7.15, 2.14), (.10, 0, 1.53)), (149, (.40, -7.0, 2.18), (.45, 0, 1.46)),
        (154, (.68, -6.25, 2.46), (.76, 0, 1.24)), (158, (.66, -6.45, 2.48), (.74, 0, 1.25)), (185, (.68, -6.05, 2.40), (.76, 0, 1.25)), (197, (.46, -6.6, 2.24), (.50, 0, 1.40)), (206, (.26, -7.1, 2.14), (.26, 0, 1.52)), (222, (-.12, -7.15, 2.14), (-.12, 0, 1.53)), (233, (0, -7.0, 2.18), (0, 0, 1.46)),
        (238, (0, -6.00, 2.48), (0, 0, 1.22)), (242, (0, -6.20, 2.50), (0, 0, 1.23)), (288, (0, -5.60, 2.36), (0, 0, 1.24)), (294, (0, -5.95, 2.36), (0, 0, 1.26)), (303, (0, -6.3, 2.24), (0, 0, 1.40)), (313, (.02, -7.2, 2.16), (.02, 0, 1.55)), (330, (.08, -7.35, 2.18), (.08, 0, 1.36)), (352, (.10, -7.25, 2.18), (.10, 0, 1.34)),
        (358, (.08, -6.70, 2.12), (.08, 0, 1.19)), (362, (.08, -6.88, 2.14), (.08, 0, 1.20)), (392, (.10, -6.45, 2.08), (.10, 0, 1.19)), (400, (.04, -6.35, 2.05), (.04, 0, 1.52)), (FINAL, (0, -6.35, 2.05), (0, 0, 1.66)))
_CT = [tr(*((f, (*a, *b)[i]) for f, a, b in _CAM)) for i in range(6)]


def cam(t):
    g = float(t) % FINAL; g = g - FINAL if g >= 400 else g; v = [float(c(g)) for c in _CT]; s = 0.0
    for e, a in ((54, .035), (150, .035), (234, .040), (354, .035)):
        x = g - e
        if 0 <= x < 14: s += a * math.exp(-x / 3.0) * math.cos(x * 1.6)
    b = .05 * bataie(t, 3.5); return (v[0], v[1] + b, v[2] + s), (v[3], v[4], v[5] + s), 42


# ---------------------------------------------------------------- Blup
# săriturile: pleacă, aterizează, cât de sus, unde ajunge (x), piruetă (+1 / −1)
HOP = ((-6, 6, .60, 0.0, 0), (10, 18, .28, -.40, 0), (22, 30, .28, .40, 0), (33.5, 42, .46, 0.0, 1), (45.5, 54, .50, -.75, 0), (117, 126, .32, -.28, 0), (129, 138, .44, .24, -1), (141.5, 150, .50, .75, 0), (201, 210, .32, .36, 0), (213, 222, .44, -.30, 1), (225.5, 234, .50, 0.0, 0),
       (309, 318, .32, -.30, 0), (321, 330, .44, -.52, -1), (334, 342, .24, -.52, 0), (346, 354, .20, -.52, 0), (382, 389, .13, -.46, 0), (390, 397, .13, -.42, 0))
X0 = -.42
ATINGE = tuple(b for _, b, *_ in HOP)
_RY = tr((-6, .03), (0, 0), (6, 0), (10, -.03), (18, -.15), (22, -.10), (30, .15), (34, .08), (42, 0), (47, .05), (54, -.09), (58, -.12), (98, -.10), (113, 0), (118, .04), (126, .15), (130, .08), (138, 0), (143, -.05), (150, .13), (154, .19), (160, .16), (184, .23), (196, 0), (202, -.04), (210, -.15), (214, -.08), (222, 0), (234, 0), (305, 0), (310, 0), (318, -.15), (322, -.08), (330, 0), (336, .06), (342, .13), (347, .04), (354, -.05), (380, -.04), (389, .07), (397, -.06), (402, 0))
# brațele scurte, în dans: sus când se apleacă în partea aceea
_AL = tr((-6, .35), (-2, 1.0), (3, .95), (6, .40), (10, .30), (17, .98), (21, .85), (29, .12), (33, .30), (37, .72), (42, .35), (47, .8), (54, .5), (108, .4), (114, .25), (118, .45), (125, .12), (130, .30), (134, .72), (138, .35), (145, .9), (150, .5), (190, .4), (198, .25), (202, .5), (209, .98), (213, .30), (217, .72), (222, .35), (229, .9), (234, .5), (292, .95), (300, .8), (306, .4), (310, .5), (317, .98), (321, .30), (325, .72), (330, .35), (338, .15), (342, .12), (346, .3), (354, .20), (376, .25), (384, .62), (396, .45), (402, .35))
_AR = tr((-6, .35), (-2, 1.0), (3, .95), (6, .40), (10, .25), (17, .12), (21, .30), (29, .98), (33, .45), (37, .72), (42, .35), (47, .8), (54, .5), (108, .4), (114, .25), (118, .5), (125, .98), (130, .45), (134, .72), (138, .35), (145, .9), (150, .5), (190, .4), (198, .25), (202, .4), (209, .12), (213, .45), (217, .72), (222, .35), (229, .9), (234, .5), (292, .95), (300, .8), (306, .4), (310, .4), (317, .12), (321, .45), (325, .72), (330, .35), (336, .5), (354, .5), (384, .5), (396, .45), (402, .35))
_LX = tr((56, 0), (60, 0), (62, -.46), (69, -.46), (71.5, .46), (78, .46), (80.5, 0), (99, 0), (154, 0), (157, .40), (165, .40), (168, -.10), (172, 0), (237, 0), (240, -.48), (249, -.48), (252, .48), (260, .48), (263, 0))
_LZ = tr((56, 0), (79, 0), (81, -.44), (90, -.40), (94, -.02), (152, 0), (157, .06), (165, .06), (168, -.44), (177, -.38), (181, 0), (238, 0), (241, -.30), (260, -.30), (263, -.42), (277, -.40), (281, .10), (288, 0))
CLIP = (24, 96, 122, 206, 288, 338)


def incremenit(t):
    """0 → 1 cât stă ca o statuie; brațele lungi pornesc din aer, cu câteva cadre înainte de aterizare."""
    g = roata(t); return max(ne((g - a + 5) / 5) * (1 - ne((g - b) / 7)) for a, b in ((54, 98), (150, 181), (234, 283)))


def mare(t):
    g = roata(t); q = dict(NOU); q.update(blush=1.0, k=1.0, iris=1.0, wide=0.0, pupil=1.08, brow=.35, open=.72, smile=1.0, y=0.0); x, z, rz, air = X0, 0.0, 0.0, 0.0
    for a, b, h, x1, sp in HOP:
        if g >= b: x = x1; rz += 2 * math.pi * sp; continue
        if g > a: u = (g - a) / (b - a); x += (x1 - x) * u; z = 4 * h * u * (1 - u); air = math.sin(math.pi * u); rz += 2 * math.pi * sp * ne(u)
        break
    d, j = min(((g - e, n) for n, e in enumerate(ATINGE) if e <= g), default=(99, 0)); sz = turtire(d, 4, .10 + .22 * min(HOP[j][2], .5)) * (1 + .085 * air)
    for a, *_ in HOP: sz *= 1 - .10 * bump(g, a - 2.5, a - .3, 1.6) * (g < a)
    q["x"], q["z"], q["rz"], q["air"], q["ry"] = x, z, rz, air, float(_RY(g)); q["armL"], q["armR"] = float(_AL(g)), float(_AR(g)); c = canta(t)
    # în dans: șoldurile se leagănă pe jumătăți de bătaie
    q["bx"] = .055 * c * math.sin(2 * math.pi * (g - 6) / 24 + math.pi) * (1 - air); q["wob"] = .02 * c * math.sin(2 * math.pi * (g - 6) / 12)
    q["happy"] = max(bump(g, a, b, 2.5) for a, b in ((-7, 5), (12, 20), (116, 124), (203, 211), (297, 316), (378, 398))); q["open"] += .22 * bataie(t, 5) + .15 * air
    # statuie: tremură ca jeleul, apoi doar ochii se mai mișcă
    f = incremenit(t)
    if f > 0:
        for e, w in ((54, 1.0), (150, 1.1), (234, 1.0)):
            u = g - e
            if 0 <= u < 48: sz *= 1 + .065 * w * math.exp(-u / 9) * math.sin(u * 1.55); q["wob"] = .075 * w * math.exp(-u / 11) * math.sin(u * 1.25 + .6); q["ry"] += .035 * w * math.exp(-u / 10) * math.sin(u * 1.4); q["wph"] = 0.0
        q["wide"] = .85 * f; q["pupil"] = 1.08 - .16 * f; q["brow"] = .35 + .60 * f; q["open"] = q["open"] * (1 - f) + .05 * f; q["smile"] = 1 - 1.05 * f; q["width"] = 1 - .22 * f; q["cheek"] = .55 * f; q["happy"] *= 1 - f; q["tilt"] = .30 * f; q["bx"] *= 1 - f
        q["lx"], q["lz"] = f * float(_LX(g)), f * float(_LZ(g))
        for e in (81, 168, 262):  # vede culoarea care urcă: „oo!”
            o = bump(g, e, e + 13, 3); q["open"] = max(q["open"], .34 * o); q["round"] = max(q["round"], .92 * o); q["cheek"] *= 1 - o; q["width"] = q["width"] * (1 - o) + 1.0 * o; q["tilt"] += .25 * o
        k = bump(g, 158, 183, 5); q["ry"] += .045 * k * math.sin((g - 158) * .52); q["x"] += .03 * k * math.sin((g - 158) * .52)  # stă să cadă
    for a, b in ((99, 114), (184, 198), (290, 304)): k = bump(g, a, b, 3); q["brow"] += .35 * k; q["wide"] = max(q["wide"], .25 * k); sz *= 1 + .035 * k * math.sin((g - a) * .7)
    k = bump(g, 334, 380, 4)  # planul lui: se uită la noi, șmecherește, cu mâna pe la spate
    if k > .01: q["tilt"] -= .42 * k; q["brow"] = q["brow"] * (1 - k) + .30 * k; q["open"] = q["open"] * (1 - k) + .16 * k; q["lid"] = .30 * k; q["lidlow"] = .20 * k; q["happy"] *= 1 - k; q["width"] = 1 + .12 * k; q["lx"] = .30 * bump(g, 361, 376, 3); q["lz"] = -.26 * bump(g, 361, 376, 3); q["bx"] *= 1 - .6 * k
    k = bump(g, 378, 399, 3); q["open"] += .30 * k; sz *= 1 + .030 * k * math.sin(g * 1.6)  # râde
    if q["happy"] < .1: q["lid"] = max(q["lid"], *(float(np.clip(1.25 - abs(g - e) / 1.6, 0, 1)) for e in CLIP))
    q["sz"] = sz; return q


# ---------------------------------------------------------------- culoarea care urcă în Blup
_NIV = tr((-9, -.4), (60, -.4), (72, .55), (82, 1.35), (92, 2.95), (115, 2.95), (119, 1.7), (125, -.4), (155, -.4), (166, .55), (175, 1.35), (184, 2.95), (199, 2.95), (203, 1.7), (209, -.4), (239, -.4), (250, .55), (259, 1.35), (268, 2.95), (307, 2.95), (311, 1.7), (317, -.4), (402, -.4))
_VERDE = tr((264, 0), (270, .05), (280, .62), (289, 1.7), (293, 2.4))


def cerneala(t):
    """(nivelul culorii, stânga, dreapta, cât s-a întins verdele de la mijloc)."""
    g = roata(t); a, b = ("albastru", "albastru") if g < 135 else ("galben", "galben") if g < 225 else ("albastru", "galben"); v = float(_VERDE(g)) if g > 260 else 0.0
    if g >= 295: a = b = "verde"; v = 0.0
    return float(_NIV(g)), CE[a], CE[b], v


# ---------------------------------------------------------------- cel mic
SALTM = ((14, 18, .07), (26, 30, .07), (38, 42, .08), (43.5, 54, .56), (104, 114, .42), (122, 126, .07), (134, 138, .07), (139.5, 150, .56), (188, 198, .42), (206, 210, .07), (218, 222, .07), (223.5, 234, .56), (296, 306, .44))  # pe buton
SALTR = ((333, 342, .26), (345, 354, .32))  # pe ring
LOCM = (.64, -1.80)  # pătratul cu buline
BUL = ((.02, 1.74, .100), (-.60, 1.50, .110), (.63, 1.47, .115), (-.80, 1.06, .125), (.83, 1.03, .110), (-.52, .80, .105), (.55, .77, .115), (-.86, .56, .120), (.90, .53, .125), (-.38, .36, .115), (.42, .33, .120), (.02, .24, .105), (-.68, .20, .100), (.72, .18, .095))  # x, z, raza
CUL_BUL = ("rosu", "albastru", "verde", "mov", "portocaliu", "turcoaz")


def adanc(t):
    """Cât e afundat butonul: rămâne jos în tăcere, tresare la fiecare săritură."""
    g = float(t) % FINAL; d = .125 * max(ne((g - a) / 1.2) * (1 - ne((g - b) / 3)) for a, b in zip(STOP, (*START[1:], FINAL + 6))); d = max(d, .125 * (1 - ne((g - 6) / 3)) if g < 12 else 0.0)
    for _, b, h in SALTM:
        x = g - b
        if 0 <= x < 9: d += (.03 + .07 * h) * math.exp(-x / 2.0) * math.cos(x * 1.1)
    x = g - 6
    if 0 <= x < 9: d += .06 * math.exp(-x / 2.0) * math.cos(x * 1.1)
    x = g - APASA
    if 0 <= x < 9: d += .05 * math.exp(-x / 2.0) * math.cos(x * 1.1)
    return max(d, 0.0)


def varf(t):
    import petrecere as T
    return T.CH + T.BH + .012 - adanc(t)


_RXM = tr((6, 0), (14, .05), (46, .02), (54, .06), (60, .20), (92, .22), (103, .05), (114, 0), (142, 0), (150, .06), (157, .34), (180, .34), (188, .04), (198, 0), (226, 0), (234, .05), (241, .22), (284, .20), (295, .02), (306, 0), (318, .05), (324, .35), (330, 0), (352, 0), (362, .02), (368, .16), (376, .12), (380, -.06), (396, 0), (402, -.30), (414, 0))
_RZM = tr((6, 0), (18, -.12), (30, .12), (42, 0), (54, -.10), (60, -.22), (98, -.22), (114, 0), (126, .12), (138, -.10), (150, .10), (157, .24), (184, .24), (198, 0), (210, -.12), (222, .12), (234, 0), (306, 0), (330, 0), (342, -.28), (354, -.10), (359, -.55), (366, -.50), (371, -.04), (396, 0), (404, .5), (414, 0))
UITE_MIC = ((0, "cam"), (55, "mare"), (66, "cam"), (76, "mare"), (99, "cam"), (103, "mare"), (110, "cam"), (152, "mare"), (186, "cam"), (236, "mare"), (247, "cam"), (262, "mare"), (296, "cam"), (320, "ring"), (331, "cam"), (355, "mare"), (366, "burta"), (377, "cam"), (398, "buton"), (408, "cam"))
CLIPM = (24, 63, 97, 129, 173, 209, 246, 285, 312, 339, 372, 392)


def mic(t):
    import petrecere as T
    g = roata_m(t); q = dict(NOU); q.update(k=KM, blush=1.0, iris=1.0, wide=0.0, pupil=1.12, open=.55, smile=1.0, brow=.55, tilt=0.0, armL=.35, armR=.35); c = canta(t); q["rx"], q["rz"] = float(_RXM(g)), float(_RZM(g)); sz = 1.0
    if g < PLEACA or g >= INAPOI:
        q["x"], q["y"] = T.BUTON[0], T.BUTON[1]; q["z"] = varf(t)
        for a, b, h in SALTM:
            if a < g < b: u = (g - a) / (b - a); q["z"] = varf(a) + (varf(b) - varf(a)) * u + 4 * h * u * (1 - u); q["air"] = math.sin(math.pi * u) * min(1, h * 3); sz *= 1 + .20 * min(h, .5) * math.sin(math.pi * u)
            x = g - b
            if 0 <= x < 16 and h > .2: sz *= turtire(x, 4, .16 + .16 * h)
            elif 0 <= x < 7: sz *= 1 - .055 * math.exp(-x / 2) * math.cos(x * 1.2)
            if h > .2: sz *= 1 - .13 * bump(g, a - 3, a - .3, 2) * (g < a)
    if PLEACA <= g < VINE:  # tumbă de pe casetofon pe ring, pe lângă Blup
        u = (g - PLEACA) / (VINE - PLEACA); z0 = varf(PLEACA); q["x"] = LOCM[0] * u + .30 * math.sin(math.pi * u); q["y"] = T.BUTON[1] + (LOCM[1] - T.BUTON[1]) * u; q["z"] = z0 * (1 - u) + 4 * 1.0 * u * (1 - u); q["rx"] += 2 * math.pi * ne(u); q["air"] = math.sin(math.pi * u); sz *= 1 + .10 * math.sin(math.pi * u); q["armL"] = q["armR"] = .95
    if g >= VINE and g < INAPOI:
        q["x"], q["y"] = LOCM; q["rx"] += 2 * math.pi; q["z"] = 0.0
        for a, b, h in SALTR:
            if a < g < b: u = (g - a) / (b - a); q["z"] = 4 * h * u * (1 - u); q["air"] = math.sin(math.pi * u); sz *= 1 + .10 * math.sin(math.pi * u)
        d = min((g - e for e in (VINE, 342, 354) if e <= g), default=99); sz *= turtire(d, 4, .22)
    if g >= INAPOI:  # înapoi pe buton, pe lângă Blup, prin dreapta
        u = (g - INAPOI) / (FINAL + 6 - INAPOI); z1 = T.CH + T.BH + .012; q["x"] = LOCM[0] * (1 - u) + 1.0 * math.sin(math.pi * u ** 1.4); q["y"] = LOCM[1] + (T.BUTON[1] - LOCM[1]) * ne(u * .9 + .05); q["z"] = z1 * u + 4 * .62 * u * (1 - u); q["rx"] += 2 * math.pi; q["air"] = math.sin(math.pi * u); sz *= 1 + .12 * math.sin(math.pi * u)
    if INAPOI - 5 < g < INAPOI: sz *= 1 - .16 * ne((g - INAPOI + 5) / 3.5)
    # chipul și brațele
    if c > .01: q["armL"] = .35 + .50 * c * max(0, math.sin(2 * math.pi * (g - 6) / 24)); q["armR"] = .35 + .50 * c * max(0, -math.sin(2 * math.pi * (g - 6) / 24)); q["ry"] += .10 * c * math.sin(2 * math.pi * (g - 6) / 24)
    for a, b, h in SALTM:
        if h > .2: k = bump(g, a + 1, b - 1, 3); q["armL"] = max(q["armL"], .98 * k); q["armR"] = max(q["armR"], .98 * k); q["open"] = max(q["open"], .95 * k)
    for a, b in ((57, 98), (153, 181), (237, 290)):  # se apleacă, îl cercetează
        k = bump(g, a, b, 4); q["wide"] = max(q["wide"], .65 * k); q["open"] = q["open"] * (1 - k) + .26 * k; q["brow"] += .30 * k; q["armL"] = q["armL"] * (1 - k) + .16 * k; q["armR"] = q["armR"] * (1 - k) + .16 * k
    k = bump(g, 157, 176, 4); q["wide"] *= 1 - k; q["lid"] = .42 * k; q["lidlow"] = .34 * k; q["tilt"] = -.45 * k; q["brow"] -= .55 * k; q["open"] = q["open"] * (1 - k) + .07 * k; q["smile"] = 1 - .9 * k  # „ai mișcat?”
    for a, b in ((66, 92), (244, 270)): k = bump(g, a, b, 3); q["armL"], q["armR"] = q["armL"] + .45 * k, q["armR"] + .45 * k; q["tilt"] += .35 * k
    k = bump(g, 270, 292, 5); q["armL"], q["armR"] = q["armL"] + .5 * k, q["armR"] + .5 * k; sz *= 1 + .035 * k * math.sin((g - 270) * 1.3); q["round"] = .85 * k; q["open"] = q["open"] * (1 - k) + .45 * k
    q["happy"] = max(bump(g, a, b, 2.5) for a, b in ((104, 113), (188, 197), (296, 305), (321, 329), (333, 341), (386, 396)))
    if g >= VINE and g < INAPOI:
        k = 1 - ne((g - 352) / 3); q["armL"], q["armR"] = (.55 + .42 * math.sin(2 * math.pi * (g - 330) / 12)) * k + .90 * (1 - k), (.55 - .42 * math.sin(2 * math.pi * (g - 330) / 12)) * k + .90 * (1 - k); s = bump(g, 354, 372, 2)
        q["wide"] = max(q["wide"], s); q["brow"] += .5 * s; q["tilt"] += .55 * s; q["open"] = q["open"] * (1 - s) + .14 * s; q["round"] = max(q["round"], .7 * s); q["pupil"] -= .25 * s; r = bump(g, 378, 397, 3); q["armL"] = q["armL"] * (1 - .25 * r); q["armR"] = q["armR"] * (1 - .25 * r); q["open"] += .25 * r
        u = g - 354
        if 0 <= u < 30: sz *= 1 + .07 * math.exp(-u / 7) * math.sin(u * 1.6); q["wob"] = .08 * math.exp(-u / 9) * math.sin(u * 1.3)
        for i in range(len(BUL)):  # fiecare bulină îl gâdilă
            u = g - pop(i)
            if 0 <= u < 6: sz *= 1 + .022 * math.exp(-u / 2) * math.cos(u * 1.6); q["ry"] += .03 * (-1) ** i * math.exp(-u / 2)
        q["rz"] += .10 * r * math.sin((g - 378) * 1.1)
    if q["happy"] < .1: q["lid"] = max(q["lid"], *(float(np.clip(1.25 - abs(g - e) / 1.6, 0, 1)) for e in CLIPM))
    q["sz"] = sz; return q


STINS = np.array((.255, .245, .310))  # un pătrat stins: gri-lila, ca să se vadă dintr-o privire care a rămas aprins


def pop(i): return 359.5 + 1.55 * i  # când apare bulina i


def bulina(i, t):
    """Cât de mare e bulina i de pe cel mic: sare în față, apoi, în zborul înapoi, se strânge."""
    g = roata_m(t); x = g - pop(i)
    if x < 0 or g < 100: return 0.0
    return (1 + .45 * math.exp(-x / 1.8) * math.cos(x * 1.25)) * ne(x / 1.2) * (1 - ne((g - 397 - .45 * i) / 3))


# ---------------------------------------------------------------- pătratele, notele, oițele
def patrat(i, n, x, y, t, baza, crem):
    """(culoarea, tăria luminii) pentru pătratul i: clipește blând pe bătaie; în tăcere se stinge tot, în afară de cel de sub picioare."""
    g = float(t) % FINAL; b = np.array(baza); c = canta(t); fel = (round(x / 1.5 - .5) + round((y + .2) / 1.8)) % 2; pu = ne(((g - 6 + 12 * fel) % 24) / 3) * (1 - ne((((g - 6 + 12 * fel) % 24) - 4) / 9)); viu = .20 + .42 * pu  # fiecare pătrat, o dată pe secundă
    activ = {54: ("albastru",), 150: ("galben",), 234: ("albastru", "galben"), 354: ("buline",)}; e = max((s for s in STOP if g >= s - 1), default=None)
    if e is None or c > .99: return b, viu
    a = n in activ[e] and y == (-2.0 if e == 354 else -.2); k = ne((g - e + 1) / 4); sf = {54: 114, 150: 198, 234: 306, 354: 415}[e]; k *= 1 - ne((g - sf) / 5) if g >= sf else 1; col, al = (b, .95 + .20 * math.sin((g - e) * .42)) if a else (b * .10 + STINS, .02)
    r = (105, 189, 295, 380)[STOP.index(e)]; x0, y0 = ((-.75, 0), (.75, 0), (0, 0), LOCM)[STOP.index(e)]; w = ne((g - r - math.hypot(x - x0, y - y0) * 1.7) / 4)  # valul: culoarea spusă o ia tot ringul
    if w > 0:
        if e == 354: tinta, ta = b, .85
        else: tinta, ta = np.array(crem[("albastru", "galben", "verde")[STOP.index(e)]]), .80
        col, al = col * (1 - w) + tinta * w, al * (1 - w) + ta * w
    return b * (1 - k) + col * k, viu * (1 - k) + al * k


def nota(i, t):
    """Nota i: (locul, unghiul, mărimea) sau None. Ies din casetofon pe bătaie, la „stop” rămân o clipă în aer, apoi pică."""
    g = float(t) % FINAL
    for n, (a, b) in enumerate(zip(START, STOP)):
        s = a + 5.0 * i + 1
        if s > b - 4 or not s <= g < b + 34: continue
        u = (min(g, b + 1) - s) / FPS; sg = -1 if i % 2 else 1; x0 = sg * (.35 + .42 * ((i * 7 + n * 3) % 4)); p = np.array((x0 + .16 * math.sin(3.6 * u + i) + sg * .10 * u, 3.38 + .05 * (i % 3), 2.05 + 1.30 * u)); r = .32 * math.sin(4.2 * u + i); k = ne(u * 5)
        x = g - b - 12
        if x > 0: v = x / FPS; p[2] -= 7.5 * v * v; r += 2.2 * v * sg
        return None if p[2] < 1.6 else (p, r, 1.45 * k)
    return None


def oaia(i, t):
    """Oițele de pe boxe: țopăie pe rând; la „stop” încremenesc aplecate. (cât sar, turtirea, veselă?, aplecarea)"""
    g = float(t) % FINAL; c = canta(t); a = 6 + 12 * i; x = (g - a) % 24; u = np.clip((x - 12) / 11, 0, 1) if c > .5 else 0; z = .30 * 4 * u * (1 - u) * c; d = x if x < 8 else 99; sz = 1 - .13 * math.exp(-d / 2) * math.cos(d * 1.1) * c; s = (-1) ** i; sil = 1 - c
    e = max((s_ for s_ in STOP if g >= s_), default=None); w = 0.0 if e is None else .22 * math.exp(-(g - e) / 7) * math.sin((g - e) * 1.2) * .4
    return z, sz * (1 + .10 * math.sin(math.pi * float(u)) * c), c > .5, s * (.10 * c * math.sin(2 * math.pi * (g - 6) / 24) + .16 * sil) + w * sil


def cer_jos(sc, jos=(.34, .20, .34)):
    """Sub orizont, cerul oglindit se închide treptat: fără podea în oglindiri, marginea de jos a personajelor ieșea albă, ca un contur."""
    N, K = sc.world.node_tree.nodes, sc.world.node_tree.links; bg = N["Background"]; de = bg.inputs[0].links[0].from_socket; sp = next(n for n in N if n.bl_idname == "ShaderNodeSeparateXYZ")
    mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = .05; mr.inputs["From Max"].default_value = -.75; K.new(sp.outputs["Z"], mr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(mr.outputs[0], mx.inputs[0]); K.new(de, mx.inputs[6]); mx.inputs[7].default_value = (*jos, 1); K.new(mx.outputs[2], bg.inputs[0])


class Scene(Z.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import blup as B
        import bpy
        import lume as L
        import petrecere as T
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.T, s.bpy, s.M, s.V = B, L, T, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = T.construieste(sc, dens); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22
        s.b = B.Blup(c); s.b.colour("roz"); s.urca(s.b.mat); s.m1 = B.Blup(c, "micul"); s.m1.colour(GALBEN); s.pete(s.m1.mat); s.ai = [o for b in (s.b, s.m1) for o in (*b.parts.values(), *b.eyes)]; s.key = L.key(sc, c, s.ai, 205); s.key.data.size = 3.4
        s.plin = L.key(sc, c, s.ai, 85); s.plin.data.size = 4.0; s.plin.data.color = (1.0, .84, .62); s.plin.visible_glossy = False  # umple partea din umbră: pe galben, umbra albastră a cerului arăta ca o vânătaie verde
        s.jos = L.key(sc, c, [*s.b.parts.values(), *s.b.eyes], 0, (0, -2.4, .12)); s.jos.data.size = 1.5; s.jos.visible_glossy = False  # lumina pătratului aprins, de jos
        for o in sc.objects:
            if o.name.split(".")[0] in ("sol", "g", "patrat", "rama_ring", "talpa_ring", "copac", "trunchi", "deal"): o.visible_glossy = False  # iarba, tufele și pătratele, oglindite în obraji, lăsau pete
        cer_jos(sc)

    # ------------------------------------------------ jeleul care se umple de culoare
    def urca(s, mat):
        """Culoarea urcă din tălpi (nivelul NIV), alta în stânga decât în dreapta; verdele se naște la mijloc și se întinde (VER). Marginea e ca un
        lichid: valuri mici și o dungă mai luminoasă. Totul pe corpul în repaus („rp”), ca desenul să nu alunece când se turtește."""
        N, K = mat.node_tree.nodes, mat.node_tree.links; cul = N["CUL"]; dst = [q.to_socket for q in cul.outputs[0].links]

        def val(n, v): q = N.new("ShaderNodeValue"); q.name = n; q.outputs[0].default_value = v; return q.outputs[0]

        def rgb(n): q = N.new("ShaderNodeRGB"); q.name = n; return q.outputs[0]

        def m(op, *a):
            q = N.new("ShaderNodeMath"); q.operation = op
            for i, x in enumerate(a):
                if hasattr(x, "node"): K.new(x, q.inputs[i])
                else: q.inputs[i].default_value = x
            return q.outputs[0]

        def smooth(x, a, b): q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Min"].default_value = a; q.inputs["From Max"].default_value = b; K.new(x, q.inputs["Value"]); return q.outputs[0]

        def mix(f, a, b):
            q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; K.new(f, q.inputs[0]); K.new(a, q.inputs[6])
            if hasattr(b, "node"): K.new(b, q.inputs[7])
            else: q.inputs[7].default_value = b
            return q.outputs[2]
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; sep = N.new("ShaderNodeSeparateXYZ"); K.new(at.outputs["Vector"], sep.inputs[0]); x, z = sep.outputs["X"], sep.outputs["Z"]; fz = val("FAZA", 0)
        cb = N.new("ShaderNodeCombineXYZ"); K.new(x, cb.inputs[0]); K.new(fz, cb.inputs[1]); K.new(m("MULTIPLY", z, .8), cb.inputs[2]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.9; no.inputs["Detail"].default_value = 1.0; K.new(cb.outputs[0], no.inputs["Vector"]); nz = m("SUBTRACT", no.outputs["Fac"], .5)
        val_ = m("MULTIPLY", m("SINE", m("ADD", m("MULTIPLY", x, 4.6), m("MULTIPLY", fz, 5.0))), .045); d = m("SUBTRACT", m("ADD", m("ADD", val("NIV", -.4), val_), m("MULTIPLY", nz, .42)), z); masca = smooth(d, -.018, .018)
        st = smooth(m("ADD", m("ADD", x, m("MULTIPLY", m("SINE", m("ADD", m("MULTIPLY", z, 5.2), m("MULTIPLY", fz, 3.0))), .055)), m("MULTIPLY", nz, .30)), -.022, .022); doua = mix(st, rgb("CS"), rgb("CD"))
        ver = smooth(m("SUBTRACT", m("ADD", val("VER", 0.0), m("MULTIPLY", nz, .85)), m("ABSOLUTE", x)), -.03, .03); plin = mix(ver, doua, rgb("CV")); marg = m("MULTIPLY", m("SUBTRACT", 1.0, smooth(m("ABSOLUTE", m("SUBTRACT", d, .035)), .0, .05)), .38); plin = mix(marg, plin, (1, 1, 1, 1)); o = mix(masca, cul.outputs[0], plin)
        for t in dst: K.new(o, t)
        N["CV"].outputs[0].default_value = (*CE["verde"], 1)

    def pete(s, mat):
        """Bulinele de pe cel mic: câte un cerc de culoare, cu raza lui („B0”, „B1”…), pe corpul în repaus."""
        N, K = mat.node_tree.nodes, mat.node_tree.links; cul = N["CUL"]; dst = [q.to_socket for q in cul.outputs[0].links]; at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; c = cul.outputs[0]
        for i, (x, z, _) in enumerate(BUL):
            p, _ = s.B.front(x, z); d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; K.new(at.outputs["Vector"], d.inputs[0]); d.inputs[1].default_value = tuple(float(v) for v in p); su = N.new("ShaderNodeMath"); su.operation = "SUBTRACT"; v = N.new("ShaderNodeValue"); v.name = f"B{i}"; v.outputs[0].default_value = -.1; K.new(v.outputs[0], su.inputs[0]); K.new(d.outputs["Value"], su.inputs[1])
            mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = -.006; mr.inputs["From Max"].default_value = .006; K.new(su.outputs[0], mr.inputs["Value"]); q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; K.new(mr.outputs[0], q.inputs[0]); K.new(c, q.inputs[6]); q.inputs[7].default_value = (*s.T.CUL[CUL_BUL[i % 6]], 1); c = q.outputs[2]
        for t in dst: K.new(c, t)

    # ------------------------------------------------ brațele lungi
    def poza_brat(s, l, h, p, k, T, pumn=1.0, desf=1.55, ies=None, arc=(.95, .80)):
        """Brațul lung din partea l până la punctul h (în spațiul corpului): k = cât a plecat de la brațul scurt, T = încotro arată palma."""
        a, h0 = s.B.arm_pts(l, p.armR if l > 0 else p.armL, 0.0); h1 = h0 + (np.asarray(h, float) - h0) * k; d = np.linalg.norm(h1 - a) + 1e-6; t0 = _n(_n(h0 - a) * (1 - k) + (np.asarray(ies, float) if ies is not None else _n(np.asarray(h, float) - a)) * k); t1 = _n(_n(h0 - a) * (1 - k) + np.asarray(T, float) * k)
        return l, hermite(a, t0 * d * arc[0], h1, t1 * d * arc[1], 22), np.linspace(.128, .150, 22), palma(h1, t1, k=pumn * k, parte=-l, desf=desf)

    def brate(s, t, q, p):
        """Brațele de statuie: ca la discotecă, o mână sus și una jos; în echilibru pe sârmă; mâinile sus. La urmă, mâna care apasă butonul pe la spate."""
        g = roata(t); o = []; k = [ne((g - a + 5) / 5) * (1 - ne((g - b) / 7)) for a, b in ((54, 98), (150, 181), (234, 283))]
        if k[0] > .03: o += [s.poza_brat(1, (1.04, -.42, 1.98), p, k[0], (.36, -.05, .93)), s.poza_brat(-1, (-1.14, -.52, .44), p, k[0], (-.74, -.10, -.60))]
        if k[1] > .03: w = math.sin((g - 158) * .52) * bump(g, 158, 183, 5); o += [s.poza_brat(-1, (-1.18, -.38, 1.44 + .20 * w), p, k[1], (-.70, -.05, .70 + .3 * w)), s.poza_brat(1, (1.20, -.38, .84 - .20 * w), p, k[1], (.90, -.05, -.30 - .3 * w))]
        if k[2] > .03: o += [s.poza_brat(l, (l * 1.10, -.45, 1.92), p, k[2], (l * .26, -.05, .96)) for l in (-1, 1)]
        kb = ne((g - 335) / 9) * (1 - ne((g - 388) / 9))
        if kb > .03:
            sus = .52 * (1 - ne((g - 349.5) / 4.0)) + .30 * ne((g - 384) / 5); W = np.array((s.T.BUTON[0] + .06, s.T.BUTON[1] - .10, varf(t) + .16 + sus)); h = s.in_corp(W, q, p); T = _n(rot(q).T @ np.array((-.62, .30, -.72))); o.append(s.poza_brat(1, h, p, kb, T, 1.15, 1.6, _n((.62, .60, .50)), (.80, .42)))
        return o

    # ------------------------------------------------ cadrul
    def frame(s, f, balls=None, say=None, h=.02):
        L, r, T = s.L, s.r, s.T; t = float(f % FINAL); g = roata(t); v = say.get(f % FINAL) if say else None; q, qm = mare(t), mic(t); cm = cam(t); G = T.CUL
        tin = dict(cam=np.array(cm[0]), mare=np.array((q["x"], -.6, 1.2 + q["z"])), ring=np.array((*LOCM, .4)), burta=np.array((qm["x"], qm["y"] - 1.6, -.5)), buton=np.array((*T.BUTON[:2], 2.6))); qm["lx"], qm["lz"] = Z.privire(qm, UITE_MIC, roata_m(t) % FINAL, lambda n: tin[n])
        p, pm = s.poza_mica(q), s.poza_mica(qm)
        if v:
            vo, vw, vr, k = v[1]; x = p if v[0] == "M" else pm; x.open += (vo - x.open) * k; x.width += (vw - x.width) * k; x.round += (vr - x.round) * k; x.open, x.round = float(np.clip(x.open, 0, 1.6)), float(np.clip(x.round, 0, 1)); x.cheek *= 1 - k
        br = s.brate(t, q, p)
        if br: p.brat = br; p.lipire = .03
        s.pune(s.b, f, mare, p, h); s.pune(s.m1, f, mic, pm, max(h * 1.3, .026))
        # culoarea din jeleu, bulinele
        N = s.b.mat.node_tree.nodes; n, a, b, ve = cerneala(t); N["NIV"].outputs[0].default_value = n; N["CS"].outputs[0].default_value = (*a, 1); N["CD"].outputs[0].default_value = (*b, 1); N["VER"].outputs[0].default_value = ve - .45 if ve > 0 else -9.0; N["FAZA"].outputs[0].default_value = g / FPS * 1.1
        N = s.m1.mat.node_tree.nodes
        for i, (_, _, ra) in enumerate(BUL): N[f"B{i}"].outputs[0].default_value = ra * bulina(i, t) if bulina(i, t) > .02 else -.1
        # ringul
        crem = {k: G[k] for k in ("albastru", "galben", "verde")}
        for i, (o, nm, x, y) in enumerate(r["patrate"]): c, al = patrat(i, nm, x, y, t, G["crem" if nm == "buline" else nm], crem); o.color = (*(float(w) for w in c), float(al)); o.pass_index = 100 if t < 54 or t >= 353 or canta(t) > .99 else int(100 * max(canta(t), .16))
        lum = max(bump(g, a + 2, b, 4) for a, b in ((54, 113), (150, 197), (234, 305))); cl = np.array(CE["albastru"] if g < 135 else CE["galben"] if g < 225 else CE["verde"]); s.jos.data.energy = 26 * lum; s.jos.data.color = tuple(np.clip(cl * 1.1 + .06, 0, 1)); L.aim(s.jos, (q["x"], -2.3, .10), (q["x"], 0, .55))
        # casetofonul
        for i, m in enumerate(r["boxe"]): s.misca(m, lambda x, i=i, m=m: dict(location=(T.BOXE[i], T.CF - T.CY - .06 - .055 * bataie(x, 3.2), .885), scale=(1 + .035 * bataie(x, 3.2),) * 3), f, ("location", "scale"))
        for o in r["role"]: s.misca(o, lambda x: dict(rotation_euler=(0, role(x), 0)), f, ("rotation_euler",))
        for o, i, sg in r["bare"]:
            c = canta(t); j = int((g - 6) // 6) % 97 if g >= 6 else 0; x = ((g - 6) % 6) if g >= 6 else 0; a = .35 + .62 * abs(math.sin(j * 12.9898 + i * 4.1 + sg)); a = a * (.55 + .45 * math.exp(-x / 5)) * (1 - .10 * i); o.scale = (1, 1, max(.08, .08 + (a - .08) * c))
        s.misca(r["buton"], lambda x: dict(location=(0, T.BUTON[1] - T.CY, T.CH - adanc(x))), f); an = .10 * math.sin(2 * math.pi * (g - 6) / 24) * canta(t); e = max((x for x in STOP if g >= x), default=None); an += 0 if e is None else .10 * math.exp(-(g - e) / 9) * math.sin((g - e) * .9) * (1 - canta(t)); r["antena"].rotation_euler = (0, an + .06, 0)
        # arcada pulsează ușor, notele, oițele
        for o, p0, ra, ax, u in r["arcada"]: k = 1 + .045 * bataie(t - 3.0 * abs(2 * u - 1), 4); o.scale = (ra * k, ra * k, ra * k * 1.08)
        for i, o in enumerate(r["note"]):
            x = nota(i, t)
            if x is None: o.animation_data_clear(); o.location = (0, 0, -60); continue
            s.misca(o, lambda y, i=i, x=x: (lambda z: dict(location=tuple(z[0]), rotation_euler=(0, z[1], 0), scale=(z[2],) * 3))(nota(i, y) or x), f, ("location", "rotation_euler", "scale"))
        for i, (ro, calm, vesel) in enumerate(r["oite"]):
            x0, y0, k = T.OITE[i]; z, sz, ve, ry = oaia(i, t); ro.location = (x0, y0, T.CH + .27 * k + z); u = 1 / math.sqrt(sz); ro.scale = (k * u, k * u, k * sz); ro.rotation_euler = (0, ry, -.12 * (-1) ** (i + 1))
            for o in calm: o.hide_render = ve
            for o in vesel: o.hide_render = not ve
        c = np.array((q["x"], q["y"], q["z"] + 1.0)); L.aim(s.key, tuple(c + np.array((-2.6, -4.8, 3.2))), tuple(c)); L.aim(s.plin, tuple(c + np.array((3.6, -4.4, 1.0))), tuple(c)); L.camera(s.sc, *cm[:2], cm[2], (q["x"], -.8, 1.2), 5.0); s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); ap.add_argument("--fin", type=float, default=.02); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
