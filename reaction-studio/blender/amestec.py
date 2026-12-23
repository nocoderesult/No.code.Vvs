"""„Ce culoare iese?”: Blup înghite două bile colorate, ele se amestecă în el ca o acadea și POC, iese altă culoare.
20 s la 24 cadre/s, pe tact de 120 bătăi (12 cadre). Finalul se leagă de început: bila roșie iese din el și cade înapoi.
Imaginea se face o singură dată; doar cadrele în care Blup vorbește se randează separat pentru română și engleză.

  python amestec.py cadre - DIR 0:480:20+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
from tobogan import BASE, FPS, D, frames, spune, tr  # noqa: E402

FINAL = 480
VOCI = ("culori", "amestec")  # seturile de replici folosite (remotion/public/kids/v/{lang}/*.json)
SAY = {"red": 25, "andyellow": 66, "ask": 89, "orange": 135, "yb": 170, "guess": 236, "green": 267, "br": 328, "purple": 363, "oops": 453}
POC = (132, 264, 360)  # cadrele în care iese culoarea nouă
RB = .185
MUTA = (6.0, 9.0)  # lumea se mută așa încât picnicul să fie în origine, cu parcul în spate
NOU = dict(BASE, cheek=0.0, lump=-1.0, lumpr=0.0, k=1.0, R1=-.7, OF2=3.0, VART=0.0, K=0.0, FAZA=0.0)
CUL = {"rosu": (.80, .006, .010), "galben": (1.0, .66, .012), "albastru": (.006, .17, .92), "verde": (.03, .50, .05), "mov": (.30, .05, .78), "portocaliu": (1.0, .19, .006)}


# ---------------------------------------------------------------- planurile
def inghite(f0, r=.17):
    """Înghițitura: umflătura coboară de la gură la burtă în 9 cadre și se topește."""
    return dict(lump=tr((f0, .86), (f0 + 3, .66), (f0 + 9, .34), (f0 + 13, .28)), lumpr=tr((f0 - 1, 0), (f0, r), (f0 + 7, r * 1.05), (f0 + 13, 0)))


def tot(*d):
    o = {}
    for x in d: o.update(x)
    return o


def lerp(a, b): return lambda t, a0, a1: a + (b - a) * float(np.clip((t - a0) / (a1 - a0), 0, 1))


def lin(t, a, b, x, y, p=1.0): k = float(np.clip((t - a) / (b - a), 0, 1)); k = k * k * (3 - 2 * k); return x + (y - x) * k ** p


def pocneste(f, st=1.0):
    """POC: se strânge, se umflă brusc, apoi tremură până se așază."""
    return dict(k=tr((f - 5, 1), (f - 1, .93), (f + 1, 1.10 * st), (f + 5, .99), (f + 9, 1.0)), sz=tr((f - 6, 1.0), (f - 1, .80), (f + 2, 1.22), (f + 6, .90), (f + 10, 1.07), (f + 14, .97), (f + 18, 1.0)))


def shots():
    """Planurile clipului: cadre, camera, poziția și expresia lui Blup, bilele și cerneala. Cheile sunt în cadre absolute."""
    S = []
    trem = lambda f0, f1, a=.035: (lambda t: a * math.sin(t * 2.7) * float(np.clip((t - f0) / (f1 - f0), 0, 1)) ** 1.5)
    # 1. Bila roșie cade drept în gura lui
    S.append(dict(n="roade", a=0, b=24, cam=lambda t: ((.42, -4.55 + .012 * t, .78 + .004 * t), (0, -.75, lin(t, 0, 14, 1.72, 1.32)), 31), foc=lambda t: (0, -1.1, 1.2), fst=2.2, c=("rosu", "galben", "portocaliu"),
        bile=[dict(c="rosu", zbor=(-12, 12), de=(-.55, -2.6, 2.1), h=1.35, r=.235), dict(c="galben", mana=1, pana=99)], tr=tot(inghite(13), dict(
        rx=tr((0, D(-15)), (9, D(-19)), (12, D(4)), (16, D(6)), (24, D(-1))), sz=tr((0, 1.05), (9, 1.14), (12, .78), (15, 1.10), (19, .94), (23, 1.0)),
        open=tr((0, 1.25), (9, 1.55), (11, 1.35), (12, .10), (19, .10), (23, .55)), width=tr((0, 1.10), (9, 1.2), (12, .85), (20, .9), (24, 1.0)), smile=tr((0, .6), (12, 1.2)), cheek=tr((10, 0), (12, .9), (15, .75), (18, 0)),
        happy=tr((10, 0), (12, 1), (17, 1), (20, 0)), brow=tr((0, .9), (11, 1.0), (12, .1), (20, .8)), pupil=tr((0, 1.12), (11, 1.2), (20, 1.0)), armL=tr((0, .95), (9, 1.05), (12, .45), (18, .7), (24, .55)), armR=tr((0, .86), (9, .95), (12, .62), (18, .72), (24, .66)), R1=tr((15, -.7), (24, .30)), FAZA=tr((0, 0), (24, .2))))))
    # 2. Se face roșu; aruncă și bila galbenă
    S.append(dict(n="rosu", a=24, b=72, cam=lambda t: ((-.10, -5.95 + .008 * (t - 24), 1.50), (0, 0, lin(t, 46, 56, 1.34, 1.58) if t < 58 else lin(t, 58, 64, 1.58, 1.34)), 40), foc=lambda t: (0, -1.0, 1.2), fst=2.0, c=("rosu", "galben", "portocaliu"),
        bile=[dict(c="galben", mana=1, pana=48, zbor=(48, 60), h=.95)], tr=tot(inghite(61), dict(
        R1=tr((24, .10), (30, .8), (38, 1.7), (44, 2.8)), FAZA=tr((24, .2), (72, .8)), OF2=tr((61, 1.9), (72, .95)), VART=tr((60, 0), (72, 2.4)),
        open=tr((24, .5), (50, .5), (55, 1.35), (59, 1.5), (60, .10), (66, .10), (69, .5)), width=tr((50, 1), (59, 1.2), (60, .85), (68, 1.0)), cheek=tr((58, 0), (60, .9), (63, .7), (66, 0)), happy=tr((58, 0), (60, 1), (64, 1), (67, 0)),
        lz=tr((24, -.55), (32, -.62), (36, .02), (43, .02), (46, .0)), lx=tr((24, 0), (36, 0), (42, .0), (45, .55), (49, .5)), lid=tr((24, 0), (33, 0), (35, 1), (37, 0)), brow=tr((24, .9), (34, 1.0), (40, .55), (47, .3), (52, .95), (60, .1), (68, .8)),
        rx=tr((24, D(6)), (32, D(8)), (38, 0), (46, D(4)), (52, D(-14)), (59, D(-17)), (60, D(5)), (66, 0)), rz=tr((24, D(4)), (38, D(-6)), (45, D(9)), (52, 0)), sz=tr((24, 1.0), (30, 1.03), (36, .97), (42, 1.02), (46, .86), (49, 1.14), (58, 1.10), (60, .78), (63, 1.10), (67, .95), (71, 1.0)),
        armL=tr((24, .62), (32, .75), (40, .55), (48, .8), (60, .45), (70, .6)), armR=tr((24, .92), (34, 1.0), (41, 1.02), (46, .50), (49, 1.14), (53, .9), (60, .45), (70, .6)), fL=tr((24, .5), (34, .6), (42, 0))))))
    # 3. Vârtejul: roșu și galben se învârt în burtă. „Ce culoare iese?”
    S.append(dict(n="vartej1", lat=.20, a=72, b=132, cam=lambda t: ((lin(t, 72, 132, .55, .15), lin(t, 72, 132, -5.55, -4.85), lin(t, 72, 132, 1.10, 1.02)), (0, 0, lin(t, 72, 132, 1.10, 1.02)), 38), foc=lambda t: (0, -1.05, 1.1), fst=2.0, c=("rosu", "galben", "portocaliu"), tr=dict(
        R1=tr((72, 3.0)), OF2=tr((72, .95), (90, .10), (100, 0.0)), VART=tr((72, 2.4), (90, 6.2), (110, 10.0), (124, 14.5), (132, 19.0)), K=tr((112, 0), (131, .22)), FAZA=tr((72, .8), (132, 2.0)),
        open=tr((72, .45), (86, .30), (120, .30), (124, .12)), lz=tr((72, -.5), (82, -.6), (88, .0), (118, .02), (124, -.35)), lx=tr((72, -.2), (78, .25), (84, -.1), (88, 0)), lid=tr((72, 0), (85, 0), (87, 1), (89, 0), (113, 0), (115, 1), (117, 0)), brow=tr((72, .8), (90, .95), (118, .7), (128, 1.0)), tilt=tr((72, 0), (90, .3), (118, .3), (128, -.5)),
        rz=tr((72, D(-5)), (84, D(6)), (96, D(-6)), (108, D(6)), (120, 0)), bx=trem(108, 130, .05), rx=tr((72, D(5)), (86, 0), (132, D(-2))), sz=lambda t, u=pocneste(132)["sz"]: float(u(t)) * (1 + .018 * math.sin(t / 6 * math.pi)), k=pocneste(132)["k"], cheek=tr((112, 0), (126, .85), (131, 1.0)), pupil=tr((112, 1.0), (128, .82)),
        armL=lambda t: .42 + .22 * math.sin(t / 6 * math.pi) if t < 112 else lin(t, 112, 126, .42, .16), armR=lambda t: .42 - .22 * math.sin(t / 6 * math.pi) if t < 112 else lin(t, 112, 126, .42, .16), fL=tr((112, 0), (124, .35)), fR=tr((112, 0), (124, .35)))))
    # 4. POC! PORTOCALIU
    S.append(dict(n="portocaliu", a=132, b=168, cam=lambda t: ((lin(t, 132, 168, 0, -.25), lin(t, 134, 162, -6.35, -5.6), 1.55), (0, 0, 1.42), 40), foc=lambda t: (0, -1.0, 1.2), fst=2.2, c=("rosu", "galben", "portocaliu"), poc=132, tr=tot(pocneste(132, 1.04), sarbatoreste(132, 168))))
    # 5. Alt bol: galben și albastru, amândouă deodată
    S.append(dict(n="galbast", a=168, b=228, cam=lambda t: ((lin(t, 168, 228, -1.75, -1.35), -5.65, 1.45), (0, 0, lin(t, 200, 210, 1.34, 1.62) if t < 214 else lin(t, 214, 224, 1.62, 1.34)), 40), foc=lambda t: (0, -1.0, 1.2), fst=2.0, c=("galben", "albastru", "verde"), boluri=("galben", "albastru"),
        bile=[dict(c="galben", mana=-1, pana=203, zbor=(203, 216), h=1.10), dict(c="albastru", mana=1, pana=207, zbor=(207, 222), h=1.45)], tr=tot(inghite(217), dict(
        R1=tr((218, -.7), (223, .7), (228, 1.7)), OF2=tr((224, 1.9), (228, 1.5)), VART=tr((222, 0), (228, 1.2)), FAZA=tr((168, 3.0), (228, 3.5)),
        armL=tr((168, .84), (172, 1.08), (181, 1.02), (185, .86), (198, .90), (201, .50), (204, 1.14), (209, .85), (216, .5), (228, .6)), armR=tr((168, .84), (181, .86), (185, 1.10), (195, 1.04), (201, .84), (205, .50), (208, 1.14), (213, .85), (222, .45), (228, .6)),
        lx=tr((168, -.1), (171, -.55), (180, -.5), (184, .55), (195, .5), (199, 0)), lz=tr((168, .05), (195, .10)), rz=tr((168, D(-2)), (172, D(-10)), (181, D(-8)), (186, D(10)), (196, D(8)), (202, D(-2))), brow=tr((168, .5), (173, .8), (182, .5), (187, .9), (201, .4), (208, 1.0), (222, .1)),
        open=tr((168, .5), (200, .5), (209, 1.35), (215, 1.5), (217, 1.2), (221, 1.5), (222, .10)), width=tr((200, 1.0), (214, 1.2), (222, .85)), cheek=tr((215, 0), (217, .45), (220, .5), (222, 1.0), (226, .8)), happy=tr((220, 0), (222, 1), (228, 1)),
        rx=tr((168, 0), (200, D(4)), (208, D(-15)), (221, D(-17)), (222, D(5)), (228, D(2))), sz=tr((168, .92), (172, 1.05), (177, .98), (186, 1.04), (191, .98), (201, .84), (206, 1.12), (216, .98), (220, 1.08), (222, .78), (225, 1.10), (228, .98))))))
    # 6. Vârtejul doi, de jos, mai aproape
    S.append(dict(n="vartej2", lat=.20, a=228, b=264, cam=lambda t: ((lin(t, 228, 264, -.75, -.35), lin(t, 228, 264, -5.0, -4.6), .82), (0, 0, 1.06), 36), foc=lambda t: (0, -1.05, 1.0), fst=2.0, c=("galben", "albastru", "verde"), tr=dict(
        R1=tr((228, 1.7), (233, 3.0)), OF2=tr((228, 1.5), (240, .10), (246, 0)), VART=tr((228, 1.2), (240, 5.4), (252, 9.4), (264, 17.0)), K=tr((250, 0), (263, .22)), FAZA=tr((228, 3.5), (264, 4.4)),
        happy=tr((228, 1), (231, 0)), open=tr((228, .12), (234, .35), (252, .30), (256, .12)), lz=tr((230, -.45), (234, 0), (254, -.3)), brow=tr((228, .3), (234, .95), (250, .9), (262, 1.0)), tilt=tr((250, .2), (260, -.5)), rz=tr((228, D(6)), (240, D(-7)), (252, D(5)), (258, 0)), bx=trem(246, 263, .05),
        sz=lambda t, u=pocneste(264)["sz"]: float(u(t)) * (1 + .018 * math.sin(t / 6 * math.pi)), k=pocneste(264)["k"], cheek=tr((228, .8), (233, 0), (248, 0), (258, .9), (263, 1.0)), pupil=tr((250, 1.0), (262, .82)), lid=tr((228, 0), (244, 0), (246, 1), (248, 0)),
        armL=lambda t: .42 + .22 * math.sin(t / 6 * math.pi) if t < 248 else lin(t, 248, 260, .42, .16), armR=lambda t: .42 - .22 * math.sin(t / 6 * math.pi) if t < 248 else lin(t, 248, 260, .42, .16), fL=tr((248, 0), (258, .35)), fR=tr((248, 0), (258, .35)))))
    # 7. POC! VERDE
    S.append(dict(n="verde", a=264, b=300, cam=lambda t: ((lin(t, 264, 300, -.9, -.5), lin(t, 266, 294, -6.3, -5.6), 1.55), (0, 0, 1.42), 40), foc=lambda t: (0, -1.0, 1.2), fst=2.2, c=("galben", "albastru", "verde"), poc=264, boluri=("galben", "albastru"), tr=tot(pocneste(264, 1.04), sarbatoreste(264, 300, dans=True))))
    # 8. Bilele vin singure, din două părți
    S.append(dict(n="singure", a=300, b=324, cam=lambda t: ((lin(t, 300, 324, .5, .3), -6.9, 1.45), (0, 0, 1.42), 38), foc=lambda t: (0, -1.0, 1.2), fst=2.4, c=("albastru", "rosu", "mov"), boluri=("albastru", "rosu"),
        bile=[dict(c="albastru", zbor=(298, 312), de=(-2.5, -1.6, .7), h=1.2), dict(c="rosu", zbor=(303, 318), de=(2.5, -1.7, .6), h=1.5)], tr=tot(inghite(313), dict(
        R1=tr((314, -.7), (319, .8), (324, 1.8)), OF2=tr((319, 1.9), (324, 1.4)), VART=tr((318, 0), (324, 1.4)), FAZA=tr((300, 5.0), (324, 5.4)),
        open=tr((300, .30), (304, .8), (308, 1.4), (311, 1.5), (312, .9), (314, 1.3), (317, 1.5), (318, .10)), width=tr((300, .9), (310, 1.2), (318, .85)), round=tr((300, .7), (305, 0)), cheek=tr((311, 0), (313, .5), (317, .6), (318, 1.0), (324, .85)), happy=tr((317, 0), (318, 1), (324, 1)),
        brow=tr((300, 1.0), (316, 1.0), (318, .1)), pupil=tr((300, .85), (308, 1.15), (318, 1.0)), rx=tr((300, D(-4)), (310, D(-13)), (317, D(-15)), (318, D(6)), (324, D(2))), rz=tr((300, D(-12)), (308, D(-8)), (313, D(9)), (318, 0)), sz=tr((300, 1.10), (304, .92), (309, 1.12), (312, .92), (316, 1.10), (318, .78), (321, 1.10), (324, .98)),
        armL=tr((300, 1.0), (306, .8), (311, 1.05), (318, .45), (324, .55)), armR=tr((300, 1.0), (306, .9), (311, 1.0), (318, .45), (324, .55))))))
    # 9. Vârtejul trei
    S.append(dict(n="vartej3", lat=.20, a=324, b=360, cam=lambda t: ((lin(t, 324, 360, .85, .40), lin(t, 324, 360, -5.1, -4.6), 1.05), (0, 0, 1.05), 36), foc=lambda t: (0, -1.05, 1.0), fst=2.0, c=("albastru", "rosu", "mov"), tr=dict(
        R1=tr((324, 1.8), (328, 3.0)), OF2=tr((324, 1.4), (335, .10), (340, 0)), VART=tr((324, 1.4), (336, 5.8), (348, 10.0), (360, 18.0)), K=tr((346, 0), (359, .22)), FAZA=tr((324, 5.4), (360, 6.4)),
        happy=tr((324, 1), (328, 0)), open=tr((324, .12), (330, .16), (356, .10)), round=tr((324, 0), (331, .5), (356, .5)), lz=tr((326, -.5), (334, -.5), (337, .02), (350, -.2)), lx=tr((326, .3), (331, -.3), (337, 0)), brow=tr((324, .3), (330, .9), (356, 1.0)), tilt=tr((340, .2), (356, -.5)), rz=tr((324, D(-6)), (336, D(7)), (348, D(-5)), (354, 0)), bx=trem(340, 359, .055),
        sz=lambda t, u=pocneste(360)["sz"]: float(u(t)) * (1 + .018 * math.sin(t / 6 * math.pi)), k=pocneste(360)["k"], cheek=tr((324, .85), (332, .5), (344, .5), (354, .95), (359, 1.05)), pupil=tr((344, 1.0), (358, .82)), lid=tr((324, 0), (341, 0), (343, 1), (345, 0)),
        armL=lambda t: .42 + .22 * math.sin(t / 6 * math.pi) if t < 344 else lin(t, 344, 356, .42, .16), armR=lambda t: .42 - .22 * math.sin(t / 6 * math.pi) if t < 344 else lin(t, 344, 356, .42, .16), fL=tr((344, 0), (354, .35)), fR=tr((344, 0), (354, .35)))))
    # 10. POC! MOV, cu săritură și piruetă
    S.append(dict(n="mov", a=360, b=396, cam=lambda t: ((lin(t, 360, 396, .7, .35), lin(t, 362, 392, -6.6, -5.9), 1.58), (0, 0, lin(t, 360, 370, 1.55, 1.42)), 40), foc=lambda t: (0, -1.0, 1.2), fst=2.2, c=("albastru", "rosu", "mov"), poc=360, boluri=("albastru", "rosu"), tr=tot(pocneste(360, 1.05), sarbatoreste(360, 396), dict(
        z=tr((360, 0), (374, 0), (376, .05), (381, 1.05), (386, 0), (389, .10), (392, 0)), rz=tr((360, 0), (376, 0), (386, D(360)), (396, D(360))), sz=tr((354, 1.0), (359, .80), (362, 1.22), (366, .90), (370, 1.05), (375, .74), (378, 1.16), (384, 1.05), (387, .76), (391, 1.08), (395, 1.0)), rx=tr((360, 0))))))
    # 11. Sughiț: culorile trec prin el, apoi „blup!” și bila roșie zboară în sus; la reluare cade iar în gură
    S.append(dict(n="sughit", a=396, b=480, cam=lambda t: ((lin(t, 396, 444, .25, 0), lin(t, 396, 440, -5.9, -5.5), lin(t, 446, 474, 1.35, 1.05)), (0, 0, lin(t, 396, 444, 1.28, 1.22) if t < 446 else lin(t, 446, 468, 1.22, 1.55)), 38), foc=lambda t: (0, -1.0, 1.2), fst=2.2, c=("portocaliu", "verde", "mov"), sughit=True,
        bile=[dict(c="rosu", zbor=(445, 493), spre=(-.45, -2.4, 0), h=3.6, r=.235)], tr=dict(
        z=lambda t: sum(.13 * math.sin(math.pi * float(np.clip((t - q) / 6, 0, 1))) for q in (408, 420, 432)), k=tr((396, 1), (433, 1), (441, 1.07), (443, .95), (446, 1.0)),
        sz=tr((396, 1.0), (402, .97), (406, .96), (408, .88), (410, 1.14), (414, .94), (418, .98), (420, .87), (422, 1.15), (426, .94), (430, .98), (432, .86), (434, 1.16), (438, .92), (442, .80), (445, 1.24), (449, .88), (453, 1.06), (457, .98), (462, 1.0), (470, 1.04), (480, 1.06)),
        cheek=tr((396, 0), (432, 0), (437, .8), (443, 1.15), (445, .1), (450, 0)), open=tr((396, .20), (407, .16), (409, .75), (412, .16), (419, .16), (421, .80), (424, .16), (431, .16), (433, .85), (436, .10), (443, .08), (445, 1.45), (449, 1.0), (452, .45), (464, .5), (472, 1.05), (480, 1.25)), round=tr((396, .3), (407, .6), (424, .6), (432, .8), (437, 0), (444, .2), (446, .85), (451, .3), (456, 0)), width=tr((396, .9), (444, .9), (446, 1.1), (452, 1.0), (470, 1.05), (480, 1.10)), smile=tr((396, 1.2), (470, 1.0), (480, .6)),
        happy=tr((396, .75), (404, .75), (407, 0)), lz=tr((396, 0), (424, -.1), (432, 0), (438, -.4), (444, .1), (448, .30), (454, .55), (480, .52)), lx=tr((409, 0), (412, -.45), (418, -.40), (421, 0), (424, .45), (430, .40), (433, 0)), pupil=tr((396, 1.0), (409, .80), (418, 1.0), (421, .78), (430, 1.0), (433, .72), (440, .8), (446, .78), (456, 1.05), (480, 1.12)), lid=tr((396, .2), (404, .3), (407, 0), (414, 0), (416, 1), (418, 0), (456, 0), (458, 1), (460, 0)),
        brow=tr((396, .4), (407, .4), (409, 1.0), (418, .6), (421, 1.0), (430, .6), (433, 1.1), (438, .2), (445, 1.0), (480, .9)), tilt=tr((434, 0), (440, -.8), (445, 0)), rz=tr((396, D(-5)), (406, D(5)), (420, D(-6)), (432, D(6)), (440, 0)), rx=tr((396, 0), (440, D(5)), (445, D(-10)), (450, D(3)), (456, D(-6)), (470, D(-14)), (480, D(-15))), bx=lambda t: .045 * math.sin(t * 2.7) * float(np.clip((t - 433) / 9, 0, 1)) * (t < 445),
        armL=tr((396, .20), (402, .30), (407, .22), (409, .75), (414, .35), (421, .80), (426, .35), (433, .85), (440, .15), (445, 1.05), (452, .5), (462, .7), (474, .9), (480, .95)), armR=tr((396, .20), (402, .12), (407, .22), (409, .75), (414, .35), (421, .80), (426, .35), (433, .85), (440, .15), (445, 1.05), (452, .5), (462, .7), (474, .85), (480, .86)), fL=tr((396, .5), (406, .5), (410, 0)), fR=tr((396, .5), (406, .5), (410, 0)),
        R1=tr((396, 3.0)), OF2=tr((396, 3.0)), FAZA=tr((396, 7.0), (480, 8.5)))))
    return S


def sarbatoreste(a, b, dans=False):
    """Bucuria de după POC: brațele sus, salt mic pe bătaie, ochi închiși de râs, apoi privește spre copil."""
    o = dict(R1=tr((a, 3)), OF2=tr((a, 0)), K=tr((a - 1, .3), (a + 2, 1.0)), VART=tr((a, 19), (a + 4, 24)), FAZA=tr((a, 2.0), (b, 2.4)),
             open=tr((a, 1.1), (a + 6, .85), (b, .8)), brow=tr((a, 1.0), (a + 12, .7)), armL=tr((a - 1, .2), (a + 3, 1.18), (a + 10, 1.0)), armR=tr((a - 1, .2), (a + 3, 1.18), (a + 10, 1.0)), cheek=tr((a, .4), (a + 3, 0)), happy=tr((a, 0), (b - 14, 0), (b - 12, 1), (b, 1)), pupil=tr((a, 1.15), (a + 10, 1.0)),
             z=lambda t: .16 * abs(math.sin((t - a - 12) / 12 * math.pi)) if t > a + 12 else 0.0, rz=lambda t: D(9) * math.sin((t - a) / 12 * math.pi))
    if dans:
        o["armL"] = lambda t: lin(t, a - 1, a + 3, .2, 1.15) if t < a + 12 else .72 + .42 * math.sin((t - a) / 12 * math.pi); o["armR"] = lambda t: lin(t, a - 1, a + 3, .2, 1.15) if t < a + 12 else .72 - .42 * math.sin((t - a) / 12 * math.pi); o["bx"] = lambda t: 0.0 if t < a + 12 else .13 * math.sin((t - a) / 12 * math.pi)
    return o


SH = None


def shot_at(f):
    global SH
    if SH is None: SH = shots()
    for s in SH:
        if s["a"] <= f < s["b"]: return s
    return SH[-1]


def params(f, s=None):
    s = s or shot_at(f); q = dict(NOU)
    for k, t in s["tr"].items(): q[k] = float(t(f))
    q["air"] = float(np.clip(q["z"] / .5, 0, 1)); return q


def jiggle(s):
    """Tremurul de jeleu: un arc care răspunde la accelerația corpului (turtire și aplecare)."""
    a, b = s["a"], s["b"]; sub = 4; dt = 1 / FPS / sub; T = np.arange(a, b, 1 / sub); P = [params(t, s) for t in T]; z = np.array([p["z"] + .8 * p["sz"] for p in P]); x = np.array([p["x"] + p["bx"] for p in P]); rz = np.array([p["rz"] for p in P])
    acc = lambda u: np.gradient(np.gradient(u, dt), dt); az, ax = np.clip(acc(z), -70, 70), np.clip(acc(x) + 1.2 * acc(rz) * .3, -90, 90); out = np.zeros((len(T), 2)); u = v = w = vv = 0.0
    for i in range(len(T)):
        v += (-900 * u - 13 * v - .9 * az[i]) * dt; u += v * dt; vv += (-620 * w - 11 * vv - .75 * ax[i]) * dt; w += vv * dt; out[i] = u, w
    return {a + i // sub: (float(np.clip(out[i][0], -.10, .10)), float(np.clip(out[i][1], -.16, .16))) for i in range(0, len(T), sub)}


def simulate():
    """Fizica: nimic de calculat dinainte (bilele zboară pe parabole)."""
    return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    out = {}
    for k, f in SAY.items():
        if k in tracks: spune(out, tracks[k], f)
    return out


# ---------------------------------------------------------------- cerneala din jeleu
def cerneala(mat):
    """Între culoarea de bază și restul materialului: culoarea 1 se întinde din burtă, culoarea 2 intră în vârtej, apoi
    amestecul le înghite. Totul se calculează pe corpul în repaus („rp”), deci desenul nu alunecă atunci când Blup se turtește."""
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

    def mix(f, a, b): q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; K.new(f, q.inputs[0]); K.new(a, q.inputs[6]); K.new(b, q.inputs[7]); return q.outputs[2]
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; sep = N.new("ShaderNodeSeparateXYZ"); K.new(at.outputs["Vector"], sep.inputs[0]); x, z = sep.outputs["X"], m("SUBTRACT", sep.outputs["Z"], .80)
    cb = N.new("ShaderNodeCombineXYZ"); K.new(sep.outputs["X"], cb.inputs[0]); K.new(val("FAZA", 0), cb.inputs[1]); K.new(sep.outputs["Z"], cb.inputs[2])
    no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.55; no.inputs["Detail"].default_value = 1.2; no.inputs["Distortion"].default_value = .35; K.new(cb.outputs[0], no.inputs["Vector"]); nz = m("SUBTRACT", no.outputs["Fac"], .5); d = m("SQRT", m("ADD", m("MULTIPLY", x, x), m("MULTIPLY", z, z)))
    m1 = smooth(m("ADD", m("SUBTRACT", val("R1", -.7), d), m("MULTIPLY", nz, .9)), -.05, .05)
    a = m("MULTIPLY", val("VART", 0), m("EXPONENT", m("MULTIPLY", d, -1.15))); ca, sa = m("COSINE", a), m("SINE", a); xr = m("SUBTRACT", m("MULTIPLY", x, ca), m("MULTIPLY", z, sa)); zr = m("ADD", m("MULTIPLY", x, sa), m("MULTIPLY", z, ca))
    m2 = smooth(m("SUBTRACT", m("ADD", m("ADD", xr, m("MULTIPLY", m("SINE", m("MULTIPLY", zr, 3.1)), .16)), m("MULTIPLY", nz, .80)), val("OF2", 3)), -.055, .055)
    kk = smooth(m("ADD", m("SUBTRACT", m("MULTIPLY", val("K", 0), 2.2), .6), m("SUBTRACT", m("MULTIPLY", nz, 1.1), m("MULTIPLY", d, .35))), -.22, .22)
    o = mix(m1, cul.outputs[0], rgb("C1")); o = mix(m2, o, rgb("C2")); o = mix(kk, o, rgb("C3"))
    for t in dst: K.new(o, t)


# ---------------------------------------------------------------- picnicul
def patura(coll, L):
    """Pătură în carouri, cu valuri mici."""
    import bpy
    nx, ny = 150, 130; X, Y = np.meshgrid(np.linspace(-2.25, 2.25, nx), np.linspace(-2.75, 1.55, ny), indexing="ij"); ed = np.minimum(np.minimum(X + 2.25, 2.25 - X), np.minimum(Y + 2.75, 1.55 - Y)); Z = .030 + .013 * np.sin(X * 3.1 + 1.2 * np.sin(Y * 1.7)) + .011 * np.sin(Y * 3.7 + .8) - .02 * np.exp(-ed / .05)
    X = X + .035 * np.sin(Y * 5.0); Y = Y + .035 * np.sin(X * 4.6 + 1); r = np.sqrt(X ** 2 + (Y * 1.05) ** 2); Z = np.where(r < 1.15, .030 + (Z - .030) * np.clip((r - .85) / .3, 0, 1), Z); V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    me = L.mesh("patura", V, [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]); mt = bpy.data.materials.new("carouri"); mt.use_nodes = True; N, K = mt.node_tree.nodes, mt.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .85; b.inputs["Sheen Weight"].default_value = .25
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Object"], sp.inputs[0]); st = []
    for ax in "XY":
        q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 2.35; K.new(sp.outputs[ax], q.inputs[0]); w = N.new("ShaderNodeMath"); w.operation = "PINGPONG"; w.inputs[1].default_value = .5; K.new(q.outputs[0], w.inputs[0]); s = N.new("ShaderNodeMapRange"); s.interpolation_type = "SMOOTHSTEP"; s.inputs["From Min"].default_value = .235; s.inputs["From Max"].default_value = .265; K.new(w.outputs[0], s.inputs["Value"]); st.append(s.outputs[0])
    ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .5; K.new(st[0], ad.inputs[0]); h = N.new("ShaderNodeMath"); h.operation = "MULTIPLY"; h.inputs[1].default_value = .5; K.new(st[1], h.inputs[0]); K.new(h.outputs[0], ad.inputs[2])
    r_ = N.new("ShaderNodeValToRGB"); r_.color_ramp.elements[0].color = (.94, .93, .90, 1); r_.color_ramp.elements[1].color = (.05, .42, .62, 1); e = r_.color_ramp.elements.new(.5); e.color = (.36, .72, .84, 1); K.new(ad.outputs[0], r_.inputs[0]); K.new(r_.outputs[0], b.inputs["Base Color"]); me.materials.append(mt); return L.obj(coll, "patura", me)


def bol(coll, L, x, y, m):
    """Bol de ceramică: profil rotit, cu buză groasă și o dungă colorată."""
    pr = [(.02, .02), (.20, .02), (.23, .04), (.30, .10), (.40, .22), (.455, .36), (.47, .44), (.462, .465), (.445, .455), (.43, .40), (.37, .24), (.27, .12), (.02, .09)]; n = 64; V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in pr for i in range(n)]
    Fc = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(pr) - 1) for i in range(n)]; o = L.obj(coll, "bol", L.mesh("bol", V, Fc, m), (x, y, .035)); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; return o


def gramada(seed, r=.145, n=17, R=.36):
    """Bilele din bol, așezate una peste alta (o mică relaxare)."""
    rng = np.random.default_rng(seed); p = np.stack([rng.uniform(-.2, .2, n), rng.uniform(-.2, .2, n), rng.uniform(.3, 1.1, n)], 1)
    for _ in range(500):
        p[:, 2] -= .004
        for i in range(n):
            e = p[i] - p; L_ = np.linalg.norm(e, axis=1); L_[i] = 9; h = L_ < 2 * r
            if h.any(): p[i] += (e[h] / L_[h][:, None] * ((2 * r - L_[h]) * .5)[:, None]).sum(0)
        rr = np.linalg.norm(p[:, :2], axis=1) + 1e-9; lim = np.interp(p[:, 2], [.16, .22, .30, .40, .48, .62], [.03, .12, .20, .26, R - .07, R - .02]); f = np.minimum(1, lim / rr); p[:, :2] *= f[:, None]; p[:, 2] = np.maximum(p[:, 2], .055 + r)
    return p


# ---------------------------------------------------------------- scena
class Scene:
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import bpy
        import blup as B
        import lume as L
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.bpy = B, L, bpy; s.sc = sc = bpy.context.scene; c = sc.collection; L.build(sc, False, dens)
        if full:
            rng = np.random.default_rng(7); mx, my = MUTA; lib = lambda x, y: abs(x + mx) < 2.2 and -2.7 < y + my < 1.5; L.trees(c, rng); L.grass(c, rng, dens, ((-13, 1, -14.5, 4.5, .36), (-16, 16, 6.5, 13, .75)), lib); L.flowers(c, rng, (-12.5, .5, -13.5, 6), 190, lib); L.house(c, -8.2, 13.2, .35, "crem", "coral", 1.15); L.house(c, 9.0, 14.5, -.35, "roz", "albastru", 1.1); L.fence(c)
        for o in c.objects:
            if o.parent is None and o.type != "LIGHT": o.location.x += MUTA[0]; o.location.y += MUTA[1]
        s.b = B.Blup(c); cerneala(s.b.mat); L.setup(sc, w, h, spp, look); s.key = L.key(sc, c, [o for o in s.b.parts.values()] + s.b.eyes); s.jig = {}; s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .18
        patura(c, L); cer = L.mat("ceramica", (.95, .93, .88), .22, .9); s.bm = {k: L.mat("bila_" + k, v, .16, 1.0, .20, .05) for k, v in CUL.items()}; me = L.ball_mesh("bomboana", 1, None, 48); me.materials.append(s.bm["rosu"]); s.boluri, s.asez = [], []
        for i, x in enumerate((-.86, .86)):
            vas = bol(c, L, x, -1.95, cer); G = []
            for p in gramada(3 + i): o = L.obj(c, "bomboana", me, (x + p[0], -1.95 + p[1], .035 + p[2]), sc=.145); o.material_slots[0].link = "OBJECT"; G.append(o)
            s.boluri.append(G); s.asez.append([(o, o.location.x) for o in (vas, *G)])
        s.zb = []
        for _ in range(2): o = L.obj(c, "zbor", me, (0, 0, -9)); o.material_slots[0].link = "OBJECT"; s.zb.append(o)
        rng = np.random.default_rng(11); s.pic = []  # stropii de la POC
        for i in range(44):
            o = L.obj(c, "strop", me, (0, 0, -9)); o.material_slots[0].link = "OBJECT"; a = 2 * math.pi * (i * .618034 % 1) + rng.uniform(-.12, .12); s.pic.append((o, a, rng.uniform(-.9, .15), rng.uniform(3.4, 7.6), rng.uniform(.045, .125), rng.uniform(13, 20)))
        from mathutils import Matrix, Vector
        s.M, s.V = Matrix, Vector

    def rot(s, q): return s.M.Translation((q["x"], q["y"], q["z"] + .035)) @ s.M.Rotation(q["rx"], 4, "X") @ s.M.Rotation(q["ry"], 4, "Y") @ s.M.Rotation(q["rz"], 4, "Z") @ s.M.Scale(q["k"], 4)

    def pose(s, q, js=0.0, jb=0.0, say=None):
        o, wd, rd = q["open"], q["width"], q["round"]
        if say: vo, vw, vr, k = say; o, wd, rd = o + (vo - o) * k, wd + (vw - wd) * k, rd + (vr - rd) * k
        return s.B.Pose(open=float(np.clip(o, 0, 1.6)), width=wd, smile=q["smile"], round=float(np.clip(rd, 0, 1)), lid=float(np.clip(q["lid"], 0, 1)), lidlow=q["lidlow"], happy=q["happy"], look=(q["lx"], q["lz"]), pupil=q["pupil"], brow=q["brow"], tilt=q["tilt"], blush=q["blush"], armL=q["armL"], armR=q["armR"], armF=(q["fL"], q["fR"]),
                        sz=q["sz"] * (1 + js), bend=(q["bx"] + jb, q["by"]), wob=q["wob"], bulge=q["bulge"], air=q["air"], cheek=q["cheek"], lump=(q["lump"], q["lumpr"]) if q["lumpr"] > .02 else None)

    def punct(s, f, sh, loc):
        """Un punct din spațiul corpului, în lume, la cadrul f."""
        q = params(f, sh); js, jb = s.jig[sh["n"]].get(int(f), (0, 0)); p = s.pose(q, js, jb); return s.rot(q) @ s.V(s.B.deform(np.array([loc], float), p)[0]), p, q

    def mana(s, f, sh, side, r):
        q = params(f, sh); _, h = s.B.arm_pts(side, q["armL"] if side < 0 else q["armR"], q["fL"] if side < 0 else q["fR"]); a = math.radians(-62 + 128 * (q["armL"] if side < 0 else q["armR"])); return s.punct(f, sh, h + np.array([side * math.cos(a) * r * .55, -.05, .10 + r * .92]))[0]

    def gura(s, f, sh): return s.punct(f, sh, (0, -.84, .69))[0]

    def bila(s, d, f, sh):
        """Poziția unei bile la cadrul f: în mână, în zbor (parabolă până în gură) sau nicăieri."""
        r = d.get("r", RB)
        if "mana" in d and f < d["pana"]: return s.mana(f, sh, d["mana"], r)
        if "zbor" not in d: return None
        a, b = d["zbor"]
        if not a <= f < b: return None
        if "spre" in d: p0, p1 = s.gura(a, sh), s.V(d["spre"]) + s.V((0, 0, 1.0))
        else: p0 = s.V(d["de"]) if "de" in d else s.mana(a, sh, d["mana"], r); p1 = s.gura(b - 1, sh) if b <= sh["b"] else s.gura(sh["b"] - 1, sh)
        k = (f - a) / (b - a) if "spre" in d else min(1.0, (f - a) / (b - 1 - a)); return p0.lerp(p1, k) + s.V((0, 0, 4 * d["h"] * k * (1 - k)))

    def frame(s, f, balls=None, say=None, h=.02):
        sh = shot_at(f); q = params(f, sh); n = sh["n"]; N = s.b.mat.node_tree.nodes
        if n not in s.jig: s.jig[n] = jiggle(sh)
        js, jb = s.jig[n].get(f, (0, 0)); L = s.L
        # bilele din aer: poziția și neclaritatea de mișcare; ochii le urmăresc
        priv = []
        for i, o in enumerate(s.zb):
            d = sh.get("bile", [])[i] if i < len(sh.get("bile", [])) else None; o.animation_data_clear(); o.location = (0, 0, -9)
            if not d: continue
            o.material_slots[0].material = s.bm[d["c"]]; r = d.get("r", RB); o.scale = (r,) * 3; P = {e: s.bila(d, min(max(f + e, sh["a"]), sh["b"] - 1e-3), sh) for e in (-.25, .25, 0)}
            if P[0] is None: continue
            if s.blur and P[-.25] and P[.25] and (P[.25] - P[-.25]).length > .004:
                for e in (-.25, .25): o.location = P[e]; o.keyframe_insert("location", frame=f + e)
            o.location = P[0]
            if d.get("mana") is None or f >= d["pana"]: priv.append((d["zbor"][1] if d["zbor"][1] < 490 else 0, P[0]))
        if priv and n not in ("sughit",):
            _, t = min(priv); M = s.rot(q).inverted(); u = M @ t - s.V((0, -.95, 1.25)); e = max(.35, -u.y); q["lx"], q["lz"] = float(np.clip(.8 * u.x / e, -.62, .62)), float(np.clip(.8 * u.z / e, -.62, .62))
        p = s.pose(q, js, jb, say.get(f) if say else None); s.b.pose(p, h); r = s.b.root; r.rotation_mode = "ZYX"
        # culoarea: roz de bază + cerneala planului; la sughiț culorile trec prin el una după alta
        PAL = s.B.PAL; c1, c2, c3 = sh["c"]; base = PAL["roz"]; R1, OF2, VART, K_ = q["R1"], q["OF2"], q["VART"], q["K"]
        if sh.get("sughit"):
            seq = [(396, "mov"), (408, "portocaliu"), (420, "verde"), (432, "vartej"), (445, "roz")]; i = max(j for j, (a, _) in enumerate(seq) if f >= a); a, cur = seq[i]; old = seq[max(0, i - 1)][1]
            if cur == "vartej": base, c1, c2, c3 = PAL["verde"], "rosu", "galben", "albastru"; R1, OF2, VART, K_ = lin(f, 432, 437, -.7, 3), lin(f, 433, 439, 1.8, 0), lin(f, 432, 445, 0, 16), 0.0
            else: base = PAL[old] if old in PAL else PAL["mov"]; c1 = cur; R1, OF2, VART, K_ = (lin(f, a, a + (7 if cur != "roz" else 5), -.7, 3) if i else 3.0), 3.0, 0.0, 0.0
        for nm, v in (("CUL", base), ("C1", PAL[c1]), ("C2", PAL[c2]), ("C3", PAL[c3])): N[nm].outputs[0].default_value = (*v, 1)
        N["CURC"].outputs[0].default_value = 0
        for nm, v in (("R1", R1), ("OF2", OF2), ("VART", VART), ("K", K_), ("FAZA", q["FAZA"])): N[nm].outputs[0].default_value = v
        for d in (-.25, .25, 0):
            k = params(min(max(f + d, sh["a"]), sh["b"] - 1e-3), sh); r.location = (k["x"], k["y"], k["z"] + .035); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3
            if s.blur: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]
        for G, c in zip(s.boluri, sh.get("boluri", (c1, c2) if not sh.get("sughit") else ("rosu", "galben"))):
            for o in G: o.material_slots[0].material = s.bm[c]
        for sg, B_ in zip((-1, 1), s.asez):
            for o, x0 in B_: o.location.x = x0 + sg * sh.get("lat", 0)
        # stropii: sar în toate părțile și cad
        f0 = sh.get("poc")
        for o, a, dy, v, rr, life in s.pic:
            o.animation_data_clear(); o.location = (0, 0, -9)
            if f0 is None or f - f0 >= life or f < f0: continue
            o.material_slots[0].material = s.bm[c3]; pos = lambda t: s.V((math.cos(a) * (.95 + v * t), -.55 + dy * v * t * .8, 1.05 + math.sin(a) * (.85 + v * t) - 7.5 * t * t)); t = (f - f0 + .5) / FPS; e = min(1.0, (life - (f - f0)) / 6); o.scale = (rr * e,) * 3
            if s.blur:
                for q_ in (-.25, .25): o.location = pos(t + q_ / FPS); o.keyframe_insert("location", frame=f + q_)
            o.location = pos(t)
        loc, tgt, lens = sh["cam"](f); L.camera(s.sc, loc, tgt, lens, sh["foc"](f), sh["fst"]); c = s.rot(q) @ s.V((0, -.6, 1.1)); L.aim(s.key, c + s.V((-1.8, -4.5, 2.2)), c); s.sc.frame_set(f)

    def render(s, path): s.L.altfel(s.sc); s.sc.render.filepath = str(path); s.bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--simplu", action="store_true"); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, not A.simplu, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
