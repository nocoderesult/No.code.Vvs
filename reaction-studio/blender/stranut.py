"""„Hap-ciu!”: Blup miroase o floare, strănută și îi zboară culoarea. Rămâne alb și o caută: încearcă bila albastră, apoi
pe cea galbenă și, la urmă, pe cea roșie. Alb + roșu = ROZ! Miroase iar o floare… și filmul se ia de la capăt.
20 s la 24 cadre/s, pe tact de 120 bătăi (12 cadre). Lumea e picnicul din „Ce culoare iese?” (amestec.py).

  python stranut.py cadre - DIR 0:480:20+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
import amestec as R  # noqa: E402
from amestec import lin, tot  # noqa: E402
from cadou import hermite  # noqa: E402
from tobogan import FPS, D, frames, spune, tr  # noqa: E402

FINAL = 480
VOCI = ("stranut",)
SAY = {"unde": 38, "albastru": 73, "nu": 144, "galben": 170, "nunu": 238, "rosu": 274, "roz": 366}  # „ciu!” nu e aici: gura strănutului e jucată, aceeași în ambele limbi
CIU = 8  # cadrul în care strănută
# rundele: (culoarea bilei, ce iese, aterizarea care aruncă bila, înghițitura, tăietura spre vârtej, POC, scuturatul)
RUNDE = [("albastru", "bleu", 94, 106, 108, 132, 155), ("galben", "galbui", 190, 202, 204, 228, 244), ("rosu", "roz", 296, 310, 312, 360, None)]
XB, YB, RB = (-.58, 0.0, .58), -1.86, .205  # bilele pe băncuță
CUL = {"alb": (.80, .85, .93), "bleu": (.23, .56, .96), "galbui": (1.0, .80, .26)}


# ---------------------------------------------------------------- planurile
def saritura(a, h=.30, st=1.0):
    """Sare pe loc și aterizează la cadrul a: pământul se zguduie, iar bila sare de pe băncuță."""
    return dict(z=tr((a - 7, 0), (a - 4, h * .8), (a - 3, h), (a - 2, h * .8), (a, 0)), sz=tr((a - 12, 1.0), (a - 8, .78), (a - 6, 1.16), (a - 3, 1.04), (a - 1, 1.02), (a + 1, .76), (a + 4, 1.12 * st), (a + 7, .97), (a + 10, 1.03)))


def inghitit(b, e):
    """Bila ajunge în gură la cadrul b: gura se închide, obrajii se umflă, ochii râd."""
    return dict(open=tr((b - 12, .5), (b - 7, 1.25), (b - 1, 1.5), (b, .10), (e, .10)), width=tr((b - 8, 1.0), (b - 1, 1.2), (b, .85), (e, .85)), cheek=tr((b - 1, 0), (b, 1.0), (e, .85)), happy=tr((b - 1, 0), (b, 1), (e, 1)), rx=tr((b - 12, 0), (b - 8, D(-12)), (b - 1, D(-17)), (b, D(6)), (e, D(3))))


def pocneste(f, st=1.0):
    """POC: se strânge, se umflă ca un balon (rămâne rotund), apoi tremură până se așază."""
    return dict(k=tr((f - 5, 1), (f - 1, .92), (f + 1, 1.13 * st), (f + 5, .99), (f + 9, 1.0)), sz=tr((f - 6, 1.0), (f - 1, .82), (f + 2, 1.09), (f + 6, .91), (f + 9, 1.04), (f + 13, .97), (f + 17, 1.0)))


def leaga(*d):
    """Leagă curbe scrise pe bucăți: (de la cadrul, curba)."""
    return lambda t: float([c for a, c in d if t >= a][-1](t))


def vartej(a, p, adanc=1.0):
    """Culoarea intră în alb ca o acadea, se strânge, tremură…"""
    L = p - a; m = p - min(14, L * .45); tct = lambda t, s: .40 + s * .20 * math.sin(t / 6 * math.pi)
    return dict(OF2=tr((a, 1.7), (a + L * .30, .15), (a + L * .45, 0.0)), VART=tr((a, .6), (a + L * .4, 5.2 * adanc), (a + L * .7, 10.0 * adanc), (p, 18.0 * adanc)), K=tr((m, 0), (p - 1, .22)), FAZA=tr((a, a / 24), (p, a / 24 + 1.1)), lump=tr((a, .66), (a + 5, .36), (a + 9, .28)), lumpr=tr((a, .17), (a + 5, .175), (a + 9, 0)),
                happy=tr((a, 1), (a + 3, 0)), open=tr((a, .10), (a + 6, .28), (m, .28), (m + 4, .10)), lz=tr((a + 2, -.5), (a + 7, -.55), (a + 10, .02), (m, .02), (p - 2, -.3)), brow=tr((a, .3), (a + 6, .95), (p, 1.0)), tilt=tr((m - 4, .2), (p - 3, -.5)), cheek=tr((a, .85), (a + 5, 0), (m, 0), (p - 5, .9), (p - 1, 1.05)), pupil=tr((m, 1.0), (p - 2, .80)), rz=lambda t: D(5.5) * math.sin((t - a) / 12 * math.pi) * float(np.clip((p - 6 - t) / 6, 0, 1)),
                bx=lambda t: .05 * math.sin(t * 2.7) * float(np.clip((t - m) / (p - 1 - m), 0, 1)) ** 1.5, sz=lambda t, u=pocneste(p)["sz"]: float(u(t)) * (1 + .018 * math.sin(t / 6 * math.pi)), k=pocneste(p)["k"], armL=lambda t: tct(t, 1) if t < m else lin(t, m, m + 10, .40, .16), armR=lambda t: tct(t, -1) if t < m else lin(t, m, m + 10, .40, .16), fL=tr((m, 0), (p - 4, .35)), fR=tr((m, 0), (p - 4, .35)))


# poza dinainte de strănut: la fel la cadrul 0 și la cadrul 480, ca reluarea să nu se vadă
P0 = dict(rx=D(-14), sz=1.10, open=1.12, round=.70, width=.95, lid=.74, brow=1.15, tilt=.55, armL=.62, cheek=.18, bx=.0, rz=D(-3))


def shots():
    S = []
    # 1. HAP-CIU! Culoarea zboară de pe el
    S.append(dict(n="stranut", a=0, b=24, cam=lambda t: ((.26, -5.05, 1.18), (.04, -.2, 1.22), 38), foc=lambda t: (.2, -1.15, 1.1), fst=2.2, tr=dict(
        rx=tr((0, P0["rx"]), (5, D(-20)), (7, D(-21)), (9, D(19)), (12, D(15)), (16, D(-6)), (20, D(3)), (24, 0)), sz=tr((0, P0["sz"]), (6, 1.18), (7, 1.18), (9, .72), (11, .80), (14, 1.12), (18, .95), (22, 1.03), (24, 1.0)), rz=tr((0, P0["rz"]), (9, 0), (14, D(5)), (19, D(-4)), (24, D(1))),
        open=tr((0, P0["open"]), (6, 1.5), (7, 1.5), (8, .8), (9, 1.3), (11, .9), (14, .22), (18, .22), (24, .40)), round=tr((0, P0["round"]), (7, .95), (8, .5), (10, .1), (13, .3), (18, .5), (24, .75)), width=tr((0, P0["width"]), (9, 1.15), (14, .8), (24, .75)), smile=tr((0, .4), (9, .2), (13, -.5), (24, -.2)),
        lid=tr((0, P0["lid"]), (5, 1), (14, 1), (17, .05), (19, 0), (20, 1), (22, 0)), brow=tr((0, P0["brow"]), (7, 1.3), (9, -.7), (13, -.5), (17, .8), (24, 1.1)), tilt=tr((0, P0["tilt"]), (7, .9), (9, -.9), (13, -.3), (18, .5), (24, .5)), cheek=tr((0, P0["cheek"]), (7, .55), (8, .9), (10, 0)), pupil=tr((0, .80), (14, .72), (24, .78)),
        armL=tr((0, P0["armL"]), (7, .82), (9, .10), (14, .85), (19, .50), (24, .62)), fL=tr((7, 0), (9, .7), (14, .1)))))
    # 2. Alb din cap până-n picioare: „Unde-i culoarea mea?!”
    S.append(dict(n="alb", a=24, b=72, cam=lambda t: ((lin(t, 24, 72, -.30, .05), lin(t, 24, 72, -6.55, -6.15), 1.50), (0, 0, 1.30), 40), foc=lambda t: (0, -1.0, 1.2), fst=2.2, tr=dict(
        rx=tr((24, D(2)), (34, D(3)), (48, D(6)), (53, D(8)), (57, D(-4)), (72, D(1))), rz=tr((24, 0), (28, D(-8)), (36, D(-8)), (41, D(9)), (48, D(8)), (53, 0), (58, D(3)), (64, D(-3)), (72, D(2))), sz=tr((24, .94), (28, 1.05), (33, .99), (39, 1.0), (42, 1.05), (47, .98), (53, .93), (57, 1.13), (61, .98), (65, 1.04), (72, 1.0)),
        lx=tr((24, -.1), (27, -.58), (36, -.55), (40, .58), (48, .55), (51, 0)), lz=tr((24, .1), (27, -.05), (48, -.05), (51, -.62), (54, -.62), (57, .02), (66, .02), (70, -.45)), pupil=tr((24, .80), (54, .78), (57, .66), (72, .85)), brow=tr((24, 1.0), (53, .7), (57, 1.35), (72, .9)), tilt=tr((24, .5), (52, .4), (57, .9), (66, .6), (72, .1)), lid=tr((24, 0), (37, 0), (38, 1), (40, 0), (48, 0), (50, .8), (51, 0)),
        open=tr((24, .25), (30, .35), (38, .30), (52, .35), (57, .9), (66, .8), (72, .3)), round=tr((24, .6), (57, .8), (68, .5), (72, 0)), smile=tr((24, -.2), (34, -.8), (62, -.8), (72, .4)), width=tr((24, .8), (72, .95)),
        armL=tr((24, .62), (28, .92), (36, .88), (41, .45), (52, .40), (57, 1.05), (68, .80), (72, .55)), fL=tr((24, .1), (28, .75), (37, .70), (41, 0)), armR=tr((24, .55), (36, .45), (41, .92), (48, .88), (53, .45), (57, 1.05), (68, .80), (72, .55)), fR=tr((24, 0), (36, 0), (41, .75), (49, .70), (53, 0)))))
    # 3. „Albastru?” Sare, bila sare și ea
    S.append(dict(n="albastru", a=72, b=108, cam=lambda t: ((lin(t, 72, 108, -.55, -.35), -6.25, 1.52), (0, 0, lin(t, 90, 99, 1.28, 1.52) if t < 101 else lin(t, 101, 106, 1.52, 1.34)), 40), foc=lambda t: (0, -1.05, 1.2), fst=2.2, tr=tot(saritura(94), inghitit(106, 108), dict(
        lx=tr((72, 0), (75, -.50), (90, -.45)), lz=tr((72, 0), (75, -.60), (81, -.60), (84, .02), (88, .02)), brow=tr((72, .6), (76, 1.0), (84, .5), (92, 1.0), (105, 1.0), (106, .1)), tilt=tr((72, -.2), (84, .1)), smile=tr((72, .4), (82, 1.0)),
        rz=tr((72, 0), (77, D(-7)), (84, D(-5)), (90, 0)), rx=tr((72, D(2)), (77, D(6)), (84, D(3)), (90, 0), (97, D(-10)), (105, D(-17)), (106, D(6)), (108, D(4))), open=tr((72, .3), (92, .5), (99, 1.25), (105, 1.5), (106, .10)), armL=tr((72, .55), (86, .40), (90, 1.0), (94, .55), (99, .95), (105, 1.0), (106, .45)), armR=tr((72, .55), (86, .40), (90, 1.0), (94, .55), (99, .95), (105, 1.0), (106, .45)), pupil=tr((72, .85), (80, 1.0), (100, 1.15), (106, 1.0))))))
    # 4. Alb cu albastru, ca o acadea
    S.append(dict(n="vartej1", a=108, b=132, cam=lambda t: ((lin(t, 108, 132, .55, .25), lin(t, 108, 132, -5.25, -4.85), 1.62), (0, 0, 1.06), 37), foc=lambda t: (0, -1.05, 1.05), fst=2.0, tr=vartej(108, 132)))
    # 5. Bleu. „Nu!” și se scutură ca un cățel ud
    S.append(dict(n="bleu", a=132, b=168, cam=lambda t: ((lin(t, 132, 168, 0, -.22), lin(t, 134, 160, -6.4, -5.85), 1.52), (0, 0, 1.38), 40), foc=lambda t: (0, -1.0, 1.2), fst=2.2, poc=132, tr=tot(pocneste(132, 1.04), nu(132, 144, 155, 3, True))))
    # 6. „Galben?”
    S.append(dict(n="galben", a=168, b=204, cam=lambda t: ((lin(t, 168, 204, .55, .35), -6.25, 1.52), (0, 0, lin(t, 186, 195, 1.28, 1.52) if t < 197 else lin(t, 197, 202, 1.52, 1.34)), 40), foc=lambda t: (0, -1.05, 1.2), fst=2.2, tr=tot(saritura(190, .36), inghitit(202, 204), dict(
        lx=tr((168, .1), (171, 0), (186, 0)), lz=tr((168, 0), (171, -.62), (177, -.62), (180, .02), (184, .02)), brow=tr((168, .5), (172, .9), (180, .5), (188, 1.0), (201, 1.0), (202, .1)), tilt=tr((168, .3), (180, .1)), smile=tr((168, .2), (178, 1.0)),
        rz=tr((168, D(4)), (173, 0), (180, D(5)), (186, 0)), rx=tr((168, D(3)), (173, D(8)), (180, D(3)), (186, 0), (193, D(-10)), (201, D(-17)), (202, D(6)), (204, D(4))), open=tr((168, .25), (188, .5), (195, 1.25), (201, 1.5), (202, .10)), armL=tr((168, .50), (182, .35), (186, 1.05), (190, .55), (195, .95), (201, 1.0), (202, .45)), armR=tr((168, .50), (182, .35), (186, 1.05), (190, .55), (195, .95), (201, 1.0), (202, .45)), pupil=tr((168, .9), (196, 1.15), (202, 1.0))))))
    # 7. Alb cu galben
    S.append(dict(n="vartej2", a=204, b=228, cam=lambda t: ((lin(t, 204, 228, -.60, -.30), lin(t, 204, 228, -5.15, -4.75), 1.56), (0, 0, 1.06), 37), foc=lambda t: (0, -1.05, 1.0), fst=2.0, tr=vartej(204, 228)))
    # 8. „Nu, nu, nu!”
    S.append(dict(n="galbui", a=228, b=264, cam=lambda t: ((lin(t, 228, 264, -.55, -.25), lin(t, 230, 256, -6.35, -5.8), 1.52), (0, 0, 1.38), 40), foc=lambda t: (0, -1.0, 1.2), fst=2.2, poc=228, tr=tot(pocneste(228, 1.04), nu(228, 238, 244, 4, False))))
    # 9. A mai rămas una. „Roșu?”
    S.append(dict(n="rosu", a=264, b=312, cam=lambda t: ((lin(t, 264, 312, -.30, .15), lin(t, 264, 290, -6.1, -6.45), 1.52), (.02, 0, lin(t, 292, 303, 1.28, 1.66) if t < 304 else lin(t, 304, 310, 1.66, 1.34)), 40), foc=lambda t: (0, -1.05, 1.2), fst=2.2, tr=tot(saritura(296, .48, 1.03), inghitit(310, 312), dict(
        lx=tr((264, 0), (267, .52), (274, .50), (277, 0), (284, 0), (286, .48), (290, .45)), lz=tr((264, 0), (267, -.60), (274, -.60), (277, .03), (284, .03), (286, -.55), (289, -.5)), brow=tr((264, .4), (269, .9), (276, .5), (281, 1.1), (292, 1.1), (309, 1.1), (310, .1)), tilt=tr((264, .2), (276, -.3), (292, 0)), smile=tr((264, .1), (276, .5), (288, 1.1)), lid=tr((264, 0), (275, 0), (276, 1), (278, 0), (290, 0)),
        rz=tr((264, D(-2)), (269, D(8)), (275, D(7)), (279, D(-5)), (286, D(4)), (292, 0)), rx=tr((264, D(3)), (269, D(7)), (276, 0), (286, D(3)), (292, 0), (299, D(-11)), (309, D(-19)), (310, D(6)), (312, D(4))), open=tr((264, .2), (274, .3), (290, .45), (302, 1.3), (309, 1.55), (310, .10)), armL=tr((264, .45), (276, .55), (280, .85), (287, .75), (291, .35), (294, 1.15), (296, .55), (302, 1.0), (309, 1.05), (310, .45)), armR=tr((264, .45), (276, .55), (280, .85), (287, .75), (291, .35), (294, 1.15), (296, .55), (302, 1.0), (309, 1.05), (310, .45)), fL=tr((276, 0), (280, .5), (287, .5), (291, 0)), fR=tr((276, 0), (280, .5), (287, .5), (291, 0)), pupil=tr((264, .9), (276, 1.1), (304, 1.2), (310, 1.0))))))
    # 10. Alb cu roșu… cel mai lung vârtej
    S.append(dict(n="vartej3", a=312, b=360, cam=lambda t: ((lin(t, 312, 360, .60, .10), lin(t, 312, 360, -5.45, -4.65), 1.62), (0, 0, 1.06), 37), foc=lambda t: (0, -1.05, 1.05), fst=2.0, tr=vartej(312, 360, 1.05)))
    # 11. ROZ!
    S.append(dict(n="roz", a=360, b=420, cam=lambda t: ((lin(t, 360, 420, .55, .05), lin(t, 362, 404, -6.75, -6.0), 1.55), (0, 0, lin(t, 360, 372, 1.55, 1.42)), 40), foc=lambda t: (0, -1.0, 1.2), fst=2.2, poc=360, tr=tot(pocneste(360, 1.05), R.sarbatoreste(360, 420), dict(
        z=tr((360, 0), (372, 0), (374, .05), (379, .74), (384, 0), (386, .06), (391, .62), (396, 0), (398, .05), (403, .34), (408, 0)), rz=tr((360, 0), (365, D(-7)), (370, D(6)), (374, 0), (379, D(-15)), (384, D(-4)), (391, D(15)), (396, D(4)), (403, D(-8)), (410, 0), (420, D(3))), rx=tr((360, 0)), sz=tr((354, 1.0), (359, .82), (362, 1.09), (366, .91), (368.5, 1.02), (371, .78), (375, 1.05), (379, .99), (382, 1.0), (384.5, .76), (387, 1.05), (391, .99), (394, 1.0), (396.5, .78), (399, 1.04), (403, .99), (408.5, .84), (411, 1.05), (414, .97), (417, 1.02), (420, 1.0)),
        armL=tr((359, .2), (363, 1.12), (368, .95), (371, .45), (376, 1.15), (384, .55), (388, 1.15), (396, .55), (401, 1.10), (409, .70), (420, .80)), armR=tr((359, .2), (363, 1.12), (368, .95), (371, .45), (376, 1.15), (384, .55), (388, 1.15), (396, .55), (401, 1.10), (409, .70), (420, .80)),
        happy=tr((360, 0), (374, 0), (377, 1), (396, 1), (400, 0), (408, 0), (411, 1), (420, 1)), brow=tr((360, 1.0), (420, .8)), open=tr((360, 1.2), (366, .8), (378, 1.1), (396, 1.0), (420, .85)), lx=tr((360, 0)), lz=tr((360, 0)), pupil=tr((360, 1.2), (420, 1.1)), smile=tr((360, 1.2))))))
    # 12. O floare… „haa… haaa…”; ultimul cadru e primul
    S.append(dict(n="floare", a=420, b=480, cam=lambda t: ((lin(t, 420, 474, -.05, .26), lin(t, 420, 474, -5.75, -5.05), lin(t, 420, 474, 1.36, 1.18)), (.04, lin(t, 420, 474, 0, -.2), lin(t, 420, 474, 1.30, 1.22)), 38), foc=lambda t: (.2, -1.15, 1.1), fst=2.2, tr=dict(
        rx=tr((420, D(-2)), (430, D(-3)), (437, D(9)), (446, D(7)), (452, D(1)), (458, D(-7)), (462, D(-3)), (466, D(-4)), (474, D(-11)), (480, P0["rx"])), sz=tr((420, .96), (426, 1.05), (431, .99), (435, .96), (439, 1.05), (442, .98), (446, 1.05), (452, .97), (458, 1.07), (463, .99), (467, 1.0), (475, 1.08), (480, P0["sz"])), rz=tr((420, D(-4)), (430, D(3)), (437, D(9)), (446, D(8)), (452, 0), (480, P0["rz"])), bx=tr((430, 0), (437, .05), (446, .05), (453, 0)),
        open=tr((420, .7), (432, .45), (436, .12), (447, .12), (452, .35), (458, .85), (463, .40), (468, .55), (476, 1.05), (480, P0["open"])), round=tr((420, 0), (447, 0), (452, .7), (463, .6), (480, P0["round"])), width=tr((420, 1.0), (450, .9), (480, P0["width"])), smile=tr((420, 1.0), (436, 1.3), (447, 1.2), (453, 0), (480, .4)),
        happy=tr((420, .3), (424, 0), (433, 0), (436, 1), (447, 1), (450, 0)), lid=tr((450, 0), (454, 0), (458, .60), (463, .10), (468, .15), (475, .68), (480, P0["lid"])), brow=tr((420, .6), (436, .7), (450, 1.0), (458, 1.15), (464, .8), (480, P0["brow"])), tilt=tr((420, 0), (448, 0), (453, .4), (480, P0["tilt"])), pupil=tr((420, 1.05), (450, .80), (480, .8)), lx=tr((420, 0), (424, .40), (434, .40), (452, .10), (456, 0)), lz=tr((420, 0), (424, -.30), (434, -.25), (452, 0)),
        cheek=tr((452, 0), (480, P0["cheek"])), armL=tr((420, .55), (430, .45), (446, .40), (458, .65), (463, .48), (480, P0["armL"])))))
    return S


def nu(p, spus, sc, ori, sec):
    """După POC: speră, se uită la mâini… nu e roz. „Nu!” Apoi se scutură până îi zboară culoarea."""
    e = sc + ori * 3
    return dict(OF2=tr((p, 0)), K=tr((p - 1, .3), (p + 2, 1.0)), VART=tr((p, 18), (p + 4, 23)), FAZA=tr((p, 2.0), (p + 36, 2.4)), open=tr((p, 1.1), (p + 4, .7), (spus - 2, .30), (sc, .35), (e, .25), (p + 36, .3)), round=tr((p + 4, 0), (spus - 3, .4), (spus, 0)), smile=tr((p, 1.2), (p + 4, .9), (spus - 4, .8), (spus - 1, -.75), (e, -.6), (e + 3, .1), (p + 36, .4)), width=tr((p, 1.1), (spus, .9)),
                lx=tr((p, 0), (p + 4, 0), (p + 6, -.50), (spus - 3, -.45), (spus - 1, 0)), lz=tr((p, 0), (p + 6, .02), (spus - 1, .02)), brow=tr((p, 1.1), (spus - 3, .9), (spus - 1, .05 if sec else 1.2), (sc, .05 if sec else 1.0), (e, .1), (e + 4, .8)), tilt=tr((p, 0), (spus - 3, .1), (spus - 1, .15 if sec else 1.0), (e, .5), (e + 4, .1)), pupil=tr((p, 1.1), (spus - 1, .95 if sec else .68), (e + 4, .9)), cheek=tr((p, .4), (p + 3, 0)), lid=tr((spus - 3, 0), (spus - 1, .44 if sec else 0), (sc - 1.5, .44 if sec else 0), (sc, 1), (e, 1), (e + 2, 0)),
                armL=tr((p - 1, .2), (p + 3, 1.10), (p + 6, .92), (spus - 2, .85), (spus + 2, .45), (sc, .35), (sc + 3, .62), (e, .62), (e + 5, .45)), fL=tr((p + 3, 0), (p + 6, .75), (spus - 2, .70), (spus + 1, 0)), armR=tr((p - 1, .2), (p + 3, 1.10), (p + 9, .55), (spus + 2, .45), (sc, .35), (sc + 3, .62), (e, .62), (e + 5, .45)),
                rz=lambda t: D(4) * math.sin((t - p) / 12 * math.pi) if t < sc else (D(38) * math.sin((t - sc) / 3 * math.pi) * float(np.clip((t - sc) / 1.5, 0, 1) * np.clip((e - t) / 3, 0, 1)) if t < e else 0.0), rx=tr((p, 0), (spus, D(3)), (sc, D(6)), (e, D(4)), (e + 5, 0)), sz=tr((p - 6, 1.0), (p - 1, .82), (p + 2, 1.09), (p + 6, .91), (p + 9, 1.04), (spus, .99), (spus + 2, .92), (sc, 1.02), (e, 1.0), (e + 2, .90), (e + 5, 1.05), (e + 8, 1.0)))


SH = None


def shot_at(f):
    global SH
    if SH is None: SH = shots()
    for s in SH:
        if s["a"] <= f < s["b"]: return s
    return SH[-1]


def cerneala_la(f):
    """Ce culoare are jeleul la cadrul f: baza, cele trei cerneluri, cât s-a întins prima și cât de alb e (0–1)."""
    if f < 24: return "roz", "alb", "alb", "alb", lin(f, CIU, CIU + 3.5, -.7, 3.0), float(np.clip((f - CIU) / 3, 0, 1))
    for c, r, _, _, a, p, sc in RUNDE:
        if a <= f < p: return "alb", "alb", c, r, -.7, .7
        if p <= f and (sc is None or f < sc): return ("alb", "alb", c, r, -.7, .45) if f < p + 4 else (r, r, r, r, -.7, .45 if sc else 0.0)
        if sc is not None and sc <= f < sc + 24: return r, "alb", "alb", "alb", lin(f, sc + 1, sc + 10, -.7, 3.0), .45 + .55 * lin(f, sc + 1, sc + 9, 0, 1)
    return "alb", "alb", "alb", "alb", -.7, 1.0


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    out = {}
    for k, f in SAY.items():
        if k in tracks: spune(out, tracks[k], f)
    return out


def ridicat(f): return 1.0 if f < 420 else lin(f, 420, 431, 0, 1)


def aproape(f): return 0.0 if f < 420 else lin(f, 431, 437, 0, 1) - lin(f, 447, 453, 0, 1)


def inima(n=46):
    """O inimă plină, rotunjită (suprafață implicită)."""
    from skimage.measure import marching_cubes
    a = np.linspace(-1.35, 1.35, n); X, Y, Z = np.meshgrid(a, a, a, indexing="ij"); d = (X * X + 2.6 * Y * Y + Z * Z - 1) ** 3 - X * X * Z ** 3 - .11 * Y * Y * Z ** 3; v, f, _, _ = marching_cubes(np.sign(d) * np.abs(d) ** (1 / 3), 0); return v * (a[1] - a[0]) + a[0], f[:, ::-1]


# ---------------------------------------------------------------- scena
class Scene(R.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        super().__init__(w, h, spp, dens, full, look, blur); L, c, bpy = s.L, s.sc.collection, s.bpy; s.B.PAL.update(CUL); me = s.zb[0].data
        for B_ in s.asez:
            for o, _ in B_: o.location.z = -60
        for o in s.zb: o.location = (0, 0, -60)
        for o, *_ in s.pic: o.location = (0, 0, -60)
        for k, v in (("roz", (1.0, .10, .28)), ("bleu", (.22, .55, .96)), ("galbui", (1.0, .78, .22))): s.bm[k] = L.mat("bila_" + k, v, .16, 1.0, .20, .05)
        # băncuța cu cele trei bile
        lemn = L.mat("lemn_banca", (.68, .33, .11), .42, .45); alb = L.mat("inel_banca", (.94, .90, .80), .4, .5); s.banca = [L.obj(c, "banca", L.rbox(1.86, .50, .075, lemn, .035, "banca"), (0, YB, .185))] + [L.obj(c, "picior", L.rbox(.13, .38, .16, lemn, .035, "picior"), (x, YB, .085)) for x in (-.70, .70)] + [L.obj(c, "inel_b", L.torus(.135, .024, alb, "inel_b", 40, 10), (x, YB, .226)) for x in XB]; s.banca0 = [tuple(o.location) for o in s.banca]
        s.bile = []
        for i, (cul, *_) in enumerate(RUNDE): o = L.obj(c, "bila", me, (XB[i], YB, .42), sc=RB); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = s.bm[cul]; s.bile.append(o)
        # stropii de culoare
        rng = np.random.default_rng(21); s.stropi = []
        for i in range(84): o = L.obj(c, "strop", me, (0, 0, -60)); o.material_slots[0].link = "OBJECT"; s.stropi.append((o, 2 * math.pi * (i * .618034 % 1) + rng.uniform(-.12, .12), rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(.045, .13), rng.uniform(13, 21), rng.uniform(0, 1)))
        # floarea: petale desprinse, miez, tulpină
        pet = L.mat("petala_mare", (.95, .94, .90), .5, .25, .25, .03); miez = L.mat("miez_mare", (1.0, .50, .012), .55, .15); verde = L.mat("tulpina_mare", (.10, .42, .035), .5, .2); nu_, nv = 20, 12; V = []
        for i in range(nu_):
            t = i / (nu_ - 1); w_ = .072 * math.sin(math.pi * min(1, t * .93 + .07)) ** .62 + .004; q = 0 if i in (0, nu_ - 1) else 1; w_ *= q  # închisă la capete: desprinsă, nu i se vede golul dinăuntru
            for j in range(nv): a = 2 * math.pi * j / nv; V.append((w_ * math.cos(a), t * .20, q * .016 * math.sin(a) * (1 - .3 * t) + .030 * math.sin(t * math.pi) - .10 * (w_ * math.cos(a)) ** 2 / .072))
        F_ = s.B.grid_faces(nu_, nv, True); s.pmesh = bpy.data.meshes.new("petala"); s.pmesh.materials.append(pet); s.B.set_mesh(s.pmesh, np.array(V), F_); s.petale = [L.obj(c, "petala", s.pmesh) for _ in range(12)]; s.miez = L.obj(c, "miez", L.ball_mesh("miez_m", 1, miez, 28)); s.miez.scale = (.098, .098, .055); s.tulp = L.obj(c, "tulpina_m", bpy.data.meshes.new("tulpina_m")); s.tulp.data.materials.append(verde); s.verde = verde
        for o in (*s.petale, s.miez): o.rotation_mode = "QUATERNION"
        # margaretele din față, doar în primul și ultimul plan
        s.fata = []
        fm = {k: bpy.data.meshes.new("petala_" + k) for k in ("mov", "galben", "corai")}
        for (k, m_), col in zip(fm.items(), ((.42, .16, .86), (1.0, .62, .03), (1.0, .20, .13))): m_.materials.append(L.mat("petala_" + k, col, .45, .3, .2, .03)); s.B.set_mesh(m_, np.array(V), F_)
        for x, y, z, k, a, cul in ((-.60, -2.62, .20, .82, .3, "mov"), (-.36, -2.90, .00, .72, 1.1, "galben"), (.63, -2.58, .13, .80, 2.0, "corai"), (.40, -2.92, -.04, .70, .7, "mov"), (-.86, -2.30, .30, .78, 1.7, "corai"), (.90, -2.28, .27, .80, .2, "galben")):
            e = bpy.data.objects.new("margareta", None); c.objects.link(e); e.location = (x, y, z); e.rotation_euler = (1.05, .18 * math.sin(a * 5), .3 * math.sin(a * 7)); e.scale = (k,) * 3
            for i in range(12): o = L.obj(c, "petala_f", fm[cul], (0, 0, 0), (0, 0, a + i * math.pi / 6)); o.parent = e; o.location = (-.075 * math.sin(a + i * math.pi / 6), .075 * math.cos(a + i * math.pi / 6), 0)
            m = L.obj(c, "miez_f", s.miez.data, (0, 0, .012)); m.scale = (.098, .098, .055); m.parent = e; t = L.obj(c, "tulpina_f", L.tube([(x, y + .02, z - .02), (x + .03, y + .08, z * .5), (x + .02, y + .10, 0)], .020, verde, "tulpina_f", 8)); s.fata.append((e, t, z))
        # inimile de la sfârșit și curcubeul
        V, F2 = inima(); im = bpy.data.meshes.new("inima"); im.materials.append(L.mat("inima", (.95, .035, .14), .18, 1.0, .15, .05)); s.B.set_mesh(im, V, F2.astype(np.int32)); rng = np.random.default_rng(5); s.inimi = [(L.obj(c, "inima", im, (0, 0, -60)), x, y, z, r, t0, rng.uniform(0, 6.28), rng.uniform(.75, 1.25)) for x, y, z, r, t0 in ((-1.05, -.55, 1.55, .15, 362), (1.02, -.60, 1.70, .17, 363), (-.62, .10, 2.10, .12, 365), (.55, .15, 2.15, .14, 364), (-1.20, -.30, .95, .11, 367), (1.22, -.35, 1.05, .12, 366), (-.98, -.50, 1.60, .13, 384), (.95, -.45, 1.45, .15, 386), (-.30, .20, 2.05, .10, 390), (.95, .05, 2.05, .11, 398), (-1.10, -.2, 1.9, .14, 400))]
        s.curcubeu(c)
        for o in (*s.b.parts.values(),): pass
        s.hs = next(q for q in s.b.mat.node_tree.nodes if q.bl_idname == "ShaderNodeHueSaturation"); s.pb = s.b.mat.node_tree.nodes["Principled BSDF"]

    def curcubeu(s, c):
        """Curcubeul din spatele dealurilor: apare când Blup își regăsește culoarea și dispare la strănut."""
        bpy = s.bpy; m = bpy.data.materials.new("curcubeu"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); at = N.new("ShaderNodeAttribute"); at.attribute_name = "u"; r = N.new("ShaderNodeValToRGB"); K.new(at.outputs["Fac"], r.inputs[0]); cr = r.color_ramp; cr.interpolation = "B_SPLINE"; P = [(0.0, (.42, .12, .90, 0)), (.14, (.36, .14, .95, .75)), (.30, (.06, .38, 1.0, 1)), (.46, (.10, .80, .25, 1)), (.62, (1.0, .80, .05, 1)), (.78, (1.0, .32, .03, 1)), (.90, (.98, .06, .08, .8)), (1.0, (.98, .06, .08, 0))]
        while len(cr.elements) < len(P): cr.elements.new(.5)
        for e, (q, col) in zip(cr.elements, P): e.position = q; e.color = col
        em = N.new("ShaderNodeEmission"); K.new(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.05; tp = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.name = "TARIE"; mu.inputs[1].default_value = 0; K.new(r.outputs[1], mu.inputs[0]); K.new(mu.outputs[0], mx.inputs[0]); K.new(tp.outputs[0], mx.inputs[1]); K.new(em.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], N["Material Output"].inputs[0])
        nu_, nv = 120, 14; V, U = [], []
        for i in range(nu_):
            a = math.pi * i / (nu_ - 1)
            for j in range(nv): u = j / (nv - 1); rr = 23.6 + 5.6 * u; V.append((rr * math.cos(a), 0, rr * math.sin(a))); U.append(u)
        me = bpy.data.meshes.new("curcubeu"); me.materials.append(m); s.B.set_mesh(me, np.array(V), s.B.grid_faces(nu_, nv), {"u": np.array(U, np.float32)}); s.arc = s.L.obj(c, "curcubeu", me, (0, 61, -3.0)); s.arc.visible_shadow = False; s.arcm = mu

    def in_lume(s, q, p, X): M = s.rot(q); return np.array([M @ s.V(v) for v in s.B.deform(np.atleast_2d(np.asarray(X, float)), p)])

    def brat_floare(s, f):
        """Brațul drept ține floarea lângă obraz; întoarce brațul, mâna și unde e capul florii (pe corpul în repaus)."""
        k = ridicat(f); H = np.array([1.08, -.98, .02]) * (1 - k) + np.array([.84, -1.14, .27]) * k; C_ = np.array([1.06, -1.12, .40]) * (1 - k) + np.array([.62, -1.40, .70]) * k; q = aproape(f); H = H + np.array([-.10, -.02, .16]) * q; C_ = C_ + np.array([-.20, -.02, .20]) * q; a = s.B.arm_pts(1, .20, .5)[0]; L_ = float(np.linalg.norm(H - a)); P = hermite(a, np.array([.75, -.75, -.45]) * L_ * 1.2, H, np.array([-.55, -.45, .20]) * L_ * .9, 16); u = np.linspace(0, 1, 16); up = (C_ - H) / np.linalg.norm(C_ - H); o = []
        for z in (.085, 0.0, -.085): o.append((H + up * z + np.array([.07, -.05, 0]), H + up * z + np.array([-.10, -.13, .01]), .064, .058))
        return (1, P, .125 + .035 * np.clip((u - .6) / .3, 0, 1), o), H, C_

    def floarea(s, f, q, p, ins):
        """Pune floarea în mâna lui; la strănut petalele zboară, iar tulpina rămâne goală."""
        n = shot_at(f)["n"]; are = n in ("stranut", "floare"); jos = (0, 0, -60)
        for o in (*s.petale, s.miez): o.animation_data_clear()
        if not are:
            s.tulp.data.clear_geometry(); s.miez.location = jos
            for o in s.petale: o.location = jos
            return
        _, H, C_ = s.brat_floare(f); up = (C_ - H) / np.linalg.norm(C_ - H); W = s.in_lume(q, p, [C_, H, H - up * .20, (C_ + H) / 2 + np.array([.05, 0, 0])]); X, Hw, T, Mj = W; u = np.linspace(0, 1, 18)[:, None]; Q = (1 - u) ** 2 * X + 2 * u * (1 - u) * Mj + u * u * Hw; Q = np.vstack([Q, Hw + (T - Hw) * np.linspace(.2, 1, 5)[:, None]]); t = s.L.tube([tuple(x) for x in Q], .024, s.verde, "tulpina_m", 10); old = s.tulp.data; s.tulp.data = t; s.bpy.data.meshes.remove(old)
        nz = np.array([-.20, -.86, .42]); nz /= np.linalg.norm(nz); ax = np.cross([0, 0, 1.0], nz); ax /= np.linalg.norm(ax); ay = np.cross(nz, ax); Rm = np.stack([ax, ay, nz], 1); s.miez.location = X + nz * .012; s.miez.rotation_quaternion = s.M(Rm.tolist()).to_quaternion()
        rng = np.random.default_rng(9)
        for i, o in enumerate(s.petale):
            a = i * math.pi / 6 + .1; r1, r2, r3, r4, r5 = rng.uniform(0, 1, 5); d = -ax * math.sin(a) + ay * math.cos(a); e1 = ax * math.cos(a) + ay * math.sin(a); B0 = np.stack([e1, d, nz], 1); o.scale = (1, 1, 1)
            if n == "floare" or f < CIU: o.location = X + d * .072; o.rotation_quaternion = s.M(B0.tolist()).to_quaternion(); continue
            if n == "stranut" and s.p8 is None: s.p8 = X.copy()
            v = d * (1.2 + 2.2 * r1) + np.array([.9 * (r2 - .2) + .5, -1.6 - 2.6 * r3, .7 + 1.8 * r4]); q0 = s.M(B0.tolist()).to_quaternion(); axr = s.V((r2 - .5, r3 - .5, r4 - .5)).normalized()
            for e in ((-.25, .25, 0) if s.blur else (0,)):
                t = max(0.0, (f + e - CIU) / FPS); dr = (1 - math.exp(-3.2 * t)) / 3.2; o.location = s.p8 + d * .072 + v * dr + np.array([.10 * math.sin(7 * t + 6 * r5), 0, -1.25 * t * t]); o.rotation_quaternion = s.rq(axr, (5 + 7 * r5) * dr * 1.6) @ q0
                if s.blur: o.keyframe_insert("location", frame=f + e); o.keyframe_insert("rotation_quaternion", frame=f + e)

    def rq(s, ax, a): from mathutils import Quaternion; return Quaternion(ax, a)

    def pune_stropi(s, f):
        """Stropii de culoare: la strănut și la POC sar în toate părțile, la scuturat zboară în lateral."""
        ev = [("ciu", CIU, "roz")] + [("poc", p, r) for _, r, _, _, _, p, _ in RUNDE] + [("scut", sc, r) for _, r, _, _, _, _, sc in RUNDE if sc]; act = [(k, f0, c) for k, f0, c in ev if 0 <= f - f0 < 34]; act = max(act, key=lambda x: x[1]) if act else None
        for o, a, r1, r2, rr, life, r3 in s.stropi:
            o.animation_data_clear(); o.location = (0, 0, -60)
            if not act: continue
            k, f0, c = act; nas = f0 + (r3 * 9 if k == "scut" else (r3 * 2.0 if k == "ciu" else 0))
            if f < nas or f - nas >= life or (k == "poc" and r3 > .55): continue
            o.material_slots[0].material = s.bm[c]

            def pos(t, a=a, r1=r1, r2=r2, k=k):
                if k == "poc": return s.V((math.cos(a) * (.95 + (3.4 + 4.2 * r1) * t), -.55 + (r2 - .85) * (3.4 + 4.2 * r1) * t * .8, 1.05 + math.sin(a) * (.85 + (3.4 + 4.2 * r1) * t) - 7.5 * t * t))
                if k == "ciu": v = 3.2 + 4.6 * r1; return s.V((math.cos(a) * (.80 + v * t), -.80 - (1.2 + 4.0 * r2) * t, .95 + math.sin(a) * (.75 + v * .85 * t) + .6 * t - 7.0 * t * t))
                sg = 1 if math.cos(a) > 0 else -1; v = 3.6 + 3.6 * r1; return s.V((sg * (.95 + v * t), -.30 + 1.1 * math.sin(a) * (.5 + 2.0 * t), .45 + 1.25 * r2 + (1.0 + 2.2 * r2) * t - 8.0 * t * t))
            e = min(1.0, (life - (f - nas)) / 6); m = 1.25 if k == "ciu" else 1.0; o.scale = (rr * e * m,) * 3; t = (f - nas + .5) / FPS
            if s.blur:
                for q_ in (-.25, .25): o.location = pos(max(0, t + q_ / FPS)); o.keyframe_insert("location", frame=f + q_)
            o.location = pos(t)

    def bila_la(s, i, f, sh):
        """Unde e bila i: pe băncuță (sare puțin când aterizează Blup), în zbor spre gură sau mâncată."""
        cul, _, at, b, *_ = RUNDE[i]; p0 = s.V((XB[i], YB, .42))
        if f >= b: return None
        if f < at:
            for z in [r[2] for r in RUNDE]:
                if z <= f < z + 9: u = (f - z) / 9; p0.z += .13 * 4 * u * (1 - u)
            return p0
        p1 = s.gura(min(b, sh["b"] - 1e-3) - 1, sh); k = min(1.0, (f - at) / (b - 1 - at)); return p0.lerp(p1, k) + s.V((0, -.25 * math.sin(k * math.pi), 4 * (1.55 if i < 2 else 2.05) * k * (1 - k)))

    def frame(s, f, balls=None, say=None, h=.02):
        sh = shot_at(f); q = R.params(f, sh); n = sh["n"]; N = s.b.mat.node_tree.nodes; L = s.L; ins = lambda t: min(max(t, sh["a"]), sh["b"] - 1e-3)  # noqa: E731
        if n not in s.jig: s.jig[n] = R.jiggle(sh)
        js, jb = s.jig[n].get(f, (0, 0)); cu_banca = n not in ("stranut", "floare"); priv = None
        # băncuța și bilele; ochii urmăresc bila care zboară
        for o, l0 in zip(s.banca, s.banca0): o.location = l0 if cu_banca else (0, 0, -60)
        for i, o in enumerate(s.bile):
            o.animation_data_clear(); o.location = (0, 0, -60); P = {e: s.bila_la(i, ins(f + e), sh) for e in (-.25, .25, 0)} if cu_banca else {0: None}
            if P[0] is None: continue
            if s.blur and P[-.25] and P[.25] and (P[.25] - P[-.25]).length > .004:
                for e in (-.25, .25): o.location = P[e]; o.keyframe_insert("location", frame=f + e)
            o.location = P[0]
            if f >= RUNDE[i][2]: priv = P[0]
        if priv: M = s.rot(q).inverted(); u = M @ priv - s.V((0, -.95, 1.25)); e = max(.35, -u.y); q["lx"], q["lz"] = float(np.clip(.8 * u.x / e, -.62, .62)), float(np.clip(.8 * u.z / e, -.62, .62))
        p = s.pose(q, js, jb, say.get(f) if say else None)
        p.lidL = p.lidR = p.lid
        if not cu_banca: p.brat = s.brat_floare(f)[0]; p.lipire = .05
        s.b.pose(p, h); r = s.b.root; r.rotation_mode = "ZYX"; r.animation_data_clear()
        # culoarea
        PAL = s.B.PAL; b_, c1, c2, c3, R1, w = cerneala_la(f); act = n.startswith("vartej") or (sh.get("poc") is not None and f < sh["poc"] + 4)
        for nm, v in (("CUL", b_), ("C1", c1), ("C2", c2), ("C3", c3)): N[nm].outputs[0].default_value = (*PAL[v], 1)
        N["CURC"].outputs[0].default_value = 0
        for nm, v in (("R1", R1), ("OF2", q["OF2"] if act else 3.0), ("VART", q["VART"] if act else 0.0), ("K", q["K"] if act else 0.0), ("FAZA", q["FAZA"])): N[nm].outputs[0].default_value = v
        s.pb.inputs["Subsurface Radius"].default_value = tuple(np.array((1, .35, .40)) * (1 - w) + np.array((.62, .60, .72)) * w); s.pb.inputs["Emission Strength"].default_value = .17 - .12 * w; s.hs.inputs["Value"].default_value = 1.35 - .25 * w
        for d in (-.25, .25, 0):
            k = R.params(ins(f + d), sh); r.location = (k["x"], k["y"], k["z"] + .035); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3
            if s.blur: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]
        if n == "stranut" and s.__dict__.get("p8") is None and f >= CIU: s.p8 = None; s.p8 = s.cap_floare(CIU - .01)
        s.floarea(f, q, p, ins); s.pune_stropi(f)
        for e, t, z in s.fata: e.location.z = z if not cu_banca else -60; t.location.z = 0 if not cu_banca else -60
        # inimile urcă legănându-se
        for o, x, y, z, rr, t0, ph, v in s.inimi:
            o.animation_data_clear(); o.location = (0, 0, -60)
            if n != "roz" or f < t0 or f - t0 > 34: continue
            t = (f - t0) / FPS; e = (1 - math.exp(-9 * t) * math.cos(13 * t)) * min(1.0, (34 - (f - t0)) / 6); o.scale = (max(.001, rr * e),) * 3; o.location = (x * (1 + .16 * t) + .10 * math.sin(3.2 * t + ph), y, z + v * .95 * t); o.rotation_euler = (.12, .28 * math.sin(3.2 * t + ph), .35 * math.sin(2.1 * t + ph))
        s.arcm.inputs[1].default_value = .62 * (lin(f, 361, 372, 0, 1) if f >= 100 else 1 - lin(f, CIU, CIU + 5, 0, 1))
        loc, tgt, lens = sh["cam"](f); L.camera(s.sc, loc, tgt, lens, sh["foc"](f), sh["fst"]); c = s.rot(q) @ s.V((0, -.6, 1.1)); L.aim(s.key, c + s.V((-1.8, -4.5, 2.2)), c); s.key.data.energy = 260 - 80 * w; s.sc.frame_set(f)

    def cap_floare(s, f): sh = shot_at(f); q = R.params(f, sh); js, jb = s.jig[sh["n"]].get(int(f), (0, 0)); p = s.pose(q, js, jb); return s.in_lume(q, p, [s.brat_floare(f)[2]])[0]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--simplu", action="store_true"); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, not A.simplu, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
