"""„Care e contrariul?”: Blup joacă contrariile cu trupul lui de jeleu, pe plajă. MARE cât palmierii, apoi se dezumflă ca un
balon și e MIC cât turnul castelului de nisip; CALD, topit la soare, apoi RECE sub un norișor cu zăpadă; SUS, apoi JOS, în
nisip. Contrariul lui DA e cuvântul preferat al oricărui copil: NU! NU! NU!, tot mai mare, până e iar uriaș (reluarea).
22 s la 24 cadre/s, pe tact de 120 bătăi (12 cadre).

  python contrarii.py cadre - DIR 0:528:22+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
from cadou import hermite, palma  # noqa: E402
from tobogan import FPS, D, frames, spune, tr  # noqa: E402

FINAL = 528
VOCI = ("contrarii",)
SAY = (("mare", 7), ("intreb", 27), ("mic", 114), ("cald", 148), ("rece", 219), ("sus", 268), ("jos", 345), ("da", 388), ("nu", 457), ("nu", 469), ("nu", 481))
POC, NINGE, SPLASH, BOC = 84, 208, 336, 366  # se dezumflă; zăpada îi cade în cap; aterizează; nuca de cocos
UR = 2.70  # cât de mare e uriașul
YU = 2.80  # unde stă: în spatele castelului
CASTEL = (-1.42, .87, .835)  # vârful turnului din mijloc
CUL = {"cald": (.96, .030, .004), "rece": (.018, .30, .95)}


# ---------------------------------------------------------------- mișcările
def zgudui(t, *f0, a=.05):
    """Camera tremură scurt după fiecare izbitură."""
    x = z = 0.0
    for f in f0:
        if t >= f: q = t - f; e = a * math.exp(-q / 3.2); x += e * math.sin(q * 2.9); z += e * math.cos(q * 2.3)
    return x, z


def topit(m):
    """Se topește: poalele se lățesc, trupul se lasă."""
    def post(v):
        z = np.clip(v[:, 2] / 1.95, 0, 1.2); e = 1 + .62 * m * np.clip(1 - z / .50, 0, 1) ** 1.7 + .06 * m; w = v.copy(); a = np.arctan2(v[:, 1], v[:, 0]); u = 1 + .055 * m * np.clip(1 - z / .35, 0, 1) * np.sin(5 * a + .8); w[:, 0] *= e * u; w[:, 1] *= e * u; w[:, 2] *= 1 - .17 * m; return w
    return post


# poza de uriaș: la fel la cadrul 0 și la cadrul 528, ca reluarea să nu se vadă
P0 = dict(k=2.78, open=1.30, armL=1.05, armR=1.05, rx=D(-9), brow=1.0, sz=1.03, cheek=.10, width=1.10)
CAM0 = ((.5, -7.4, .55), (0, 2.4, 2.95), 30)

# drumul balonului care se dezumflă: cadrul, centrul lui (x, y, z), mărimea, rotirea
ZBOR = ((84, 0, 2.8, 2.65, 2.92, 0), (87, -.55, 2.3, 3.7, 2.15, -35), (90, 1.05, 1.5, 3.9, 1.55, 70), (93, .75, 1.0, 2.1, 1.12, 215), (96, -1.05, .8, 1.9, .82, 330), (99, -.75, .7, 3.5, .60, 455), (102, .85, .7, 3.2, .42, 590), (105, .15, .8, 1.75, .28, 720), (108, -1.30, .87, 1.30, .18, 760))


def zbor():
    T = [tr(*((q[0], q[i]) for q in ZBOR)) for i in range(1, 6)]; r = lambda t: D(float(T[4](t)))  # noqa: E731
    return dict(x=lambda t: float(T[0](t)) - math.sin(r(t)) * .95 * float(T[3](t)), y=T[1], z=lambda t: float(T[2](t)) - math.cos(r(t)) * .95 * float(T[3](t)), k=T[3], ry=r)


def shots():
    S = []; sh = lambda t, *f, a=.05: zgudui(t, *f, a=a)  # noqa: E731
    # 1. MARE! Cât palmierii. „Care e contrariul?”
    S.append(dict(n="mare", a=0, b=84, cam=lambda t: ((CAM0[0][0], CAM0[0][1], CAM0[0][2]), (sh(t, 4, a=.09)[0], 2.4, CAM0[1][2] + sh(t, 4, a=.09)[1]), CAM0[2]), foc=lambda t: (0, .2, 3.4), fst=5.0, tr=dict(
        y=tr((0, YU)), k=lambda t, u=tr((0, P0["k"]), (3, 2.96), (6, 2.60), (10, 2.76), (15, UR), (62, UR), (76, 2.80), (84, 2.96)): float(u(t)) + .018 * math.sin(t * 2.6) * float(np.clip((t - 66) / 14, 0, 1)),
        sz=tr((0, P0["sz"]), (3, 1.08), (6, .90), (10, 1.04), (14, .985), (20, 1.0), (24, .955), (30, 1.03), (36, .955), (42, 1.03), (48, .955), (54, 1.03), (60, .97), (66, 1.0)), rx=tr((0, P0["rx"]), (5, D(-3)), (20, D(2)), (28, D(9)), (52, D(8)), (62, D(1)), (84, D(-3))), rz=tr((0, 0), (22, 0), (30, D(-8)), (42, D(8)), (54, D(-7)), (62, 0)),
        open=tr((0, P0["open"]), (4, 1.5), (16, 1.15), (24, .35), (58, .45), (64, .30), (70, .10), (84, .10)), width=tr((0, P0["width"]), (20, 1.0), (72, .8)), smile=tr((0, 1.0), (60, 1.0), (72, .5)), brow=tr((0, P0["brow"]), (20, .7), (28, 1.05), (56, .9), (64, .6), (76, 1.1)), tilt=tr((22, 0), (30, .45), (54, .35), (62, 0), (74, .6)),
        armL=tr((0, P0["armL"]), (4, 1.16), (18, .75), (27, .55), (36, .72), (52, .60), (62, .35), (76, .55), (84, .75)), armR=tr((0, P0["armR"]), (4, 1.16), (18, .75), (27, .55), (36, .78), (52, .60), (62, .35), (76, .55), (84, .75)), fL=tr((22, 0), (32, .55), (54, .45), (62, 0)), fR=tr((22, 0), (32, .55), (54, .45), (62, 0)),
        cheek=tr((0, P0["cheek"]), (6, 0), (66, 0), (76, .75), (84, 1.15)), lx=tr((0, 0), (60, 0), (62, -.42), (66, -.42), (68, .42), (72, .42), (74, 0)), lz=tr((0, -.10), (24, -.32), (58, -.32), (62, -.05), (76, -.1), (84, -.4)), lid=tr((0, 0), (20, 0), (21.5, 1), (23, 0), (57, 0), (58.5, 1), (60, 0)), pupil=tr((0, 1.05), (66, 1.0), (80, .72)))))
    # 2. Se dezumflă ca un balon și zboară peste tot
    S.append(dict(n="fas", a=84, b=108, cam=lambda t: (CAM0[0], (-.04 * (t - 84) / 24, 2.4, 2.90), 30), foc=lambda t: (0, 1.2, 3.0), fst=8.0, tr=tot(zbor(), dict(
        open=tr((84, .5), (86, .9), (108, .7)), round=tr((84, .2), (86, 1.0)), width=tr((84, .8)), cheek=tr((84, 1.1), (88, .3), (92, 0)), brow=tr((84, 1.2)), tilt=tr((84, .6)), pupil=tr((84, .70)), sz=lambda t: 1 + .06 * math.sin(t * 2.4), armL=lambda t: .75 + .4 * math.sin(t * 1.9), armR=lambda t: .75 + .4 * math.sin(t * 1.9 + 1.7)))))
    # 3. mic! Pe turnul castelului
    S.append(dict(n="mic", a=108, b=144, cam=lambda t: ((float(tr((108, -.35), (112, -.40), (121, -1.18), (144, -1.30))(t)), float(tr((108, -4.3), (112, -4.05), (121, -1.36), (144, -1.08))(t)), float(tr((108, .62), (112, .62), (121, .72), (144, .77))(t))), (float(tr((108, -.62), (112, -.66), (121, CASTEL[0]), (144, CASTEL[0]))(t)), CASTEL[1], float(tr((108, 1.02), (112, 1.0), (121, .90), (144, .90))(t))), 50), foc=lambda t: (CASTEL[0], CASTEL[1] - .16, .98), fst=9.0, tr=dict(
        x=tr((108, CASTEL[0] + .10), (111, CASTEL[0])), y=tr((108, CASTEL[1])), k=tr((108, .17)), z=tr((108, CASTEL[2] + .34), (111, CASTEL[2] - .035), (114, CASTEL[2] + .015), (117, CASTEL[2] - .035)), sz=tr((108, 1.10), (110, 1.08), (111.5, .66), (115, 1.18), (118, .93), (122, 1.03), (126, .98), (132, 1.03), (138, .98), (144, 1.02)),
        open=tr((108, .8), (111, .3), (113, .5), (122, .8), (144, .85)), smile=tr((108, .2), (113, 1.2)), happy=tr((126, 0), (128, 1), (137, 1), (139, 0)), round=tr((108, .8), (112, 0)), brow=tr((108, 1.1), (118, .9), (144, .8)), pupil=tr((108, .8), (114, 1.25)), lid=tr((110, 0), (111, 1), (112.5, 1), (114, 0)), rz=tr((114, 0), (122, D(6)), (130, D(-5)), (138, D(5)), (144, 0)),
        armL=tr((108, 1.0), (111, .5), (115, 1.05), (122, .55), (144, .5)), armR=lambda t: float(tr((108, 1.0), (111, .5), (115, 1.05), (120, 1.0), (144, 1.0))(t)) + .16 * math.sin((t - 118) / 6 * math.pi) * float(np.clip((t - 117) / 4, 0, 1)))))
    # 4. CALD, topit la soare… vine un norișor… RECE!
    fr = lambda t: .05 * math.sin(t * 2.75) * float(np.clip((t - 214) / 5, 0, 1)) * (1 - .45 * float(np.clip((t - 240) / 20, 0, 1)))  # noqa: E731
    S.append(dict(n="cald", a=144, b=264, cam=lambda t: ((lin(t, 144, 204, .10, -.10), lin(t, 144, 204, -6.0, -6.35) if t < 206 else lin(t, 206, 262, -6.35, -5.95), 1.5), (sh(t, NINGE, a=.045)[0], 0, 1.40 + sh(t, NINGE, a=.045)[1]), 40), foc=lambda t: (0, -1.0, 1.2), fst=2.4, tr=dict(
        topit=tr((144, .28), (172, .92), (200, 1.0), (NINGE, 1.0), (212, .30), (217, 0)), rx=tr((144, D(3)), (156, D(-4)), (170, D(5)), (182, D(4)), (190, D(-4)), (204, D(-5)), (NINGE, D(8)), (212, D(-3)), (217, 0)), rz=lambda t: D(4.5) * math.sin((t - 144) / 24 * math.pi) * float(np.clip((186 - t) / 8, 0, 1)),
        sz=lambda t, u=tr((144, 1.0), (180, 1.0), (190, 1.05), (204, 1.04), (207, 1.0), (NINGE + 1, .72), (212, 1.05), (216, .95), (220, 1.02), (225, 1.0)): float(u(t)) * (1 + .028 * math.sin((t - 144) / 6 * math.pi) * float(np.clip((190 - t) / 8, 0, 1))),
        x=lambda t: fr(t), open=lambda t, u=tr((144, .55), (158, .70), (184, .62), (192, .40), (204, .75), (NINGE, .35), (212, .55), (216, .40), (232, .26), (264, .26)): float(u(t)) + .13 * math.sin(t * 2.2) * float(np.clip((t - 234) / 3, 0, 1)), width=tr((144, .95), (190, .9), (212, 1.0)), smile=tr((144, -.35), (184, -.25), (194, .8), (206, .9), (NINGE + 1, .1), (216, -.45), (264, -.25)), round=tr((144, 0)),
        lid=tr((144, .30), (150, .34), (170, .55), (184, .48), (189, 0), (207, 0), (NINGE, 1), (211, 1), (213, 0), (236, 0), (237.5, 1), (239, 0)), brow=tr((144, .5), (170, .75), (188, 1.1), (206, 1.0), (NINGE, .1), (213, 1.3), (264, 1.0)), tilt=tr((144, .8), (184, .7), (192, .1), (206, 0), (214, .9)), pupil=tr((144, .95), (188, 1.12), (207, 1.15), (213, .62), (264, .74)),
        lx=tr((144, 0), (184, 0), (187, .30), (193, .05), (212, 0), (244, 0), (247, .35), (255, .35), (258, 0)), lz=tr((144, -.12), (170, -.25), (184, -.15), (188, .55), (206, .58), (213, .0), (222, .02), (244, 0), (247, .45), (255, .45), (258, 0)), cheek=tr((144, .10), (264, .10)),
        armL=tr((144, .10), (184, .08), (192, .40), (205, .55), (NINGE, .15), (212, .75), (218, .36), (264, .36)), fL=tr((206, 0), (214, .2), (220, .95), (264, .95)), armR=lambda t: float(tr((144, .30), (152, .74), (184, .70), (192, .45), (205, .55), (NINGE, .15), (212, .75), (218, .36), (264, .36))(t)) + .17 * math.sin(t / 3 * math.pi) * float(np.clip((t - 152) / 4, 0, 1) * np.clip((186 - t) / 6, 0, 1)), fR=tr((146, 0), (154, .60), (184, .55), (192, 0), (214, .2), (220, .95), (264, .95)))))
    # 5. SUS! … se uită în jos
    S.append(dict(n="sus", a=264, b=330, cam=lambda t: ((lin(t, 264, 320, .55, .30), lin(t, 264, 320, -5.9, -5.45), 4.85), (0, 0, 5.42), 38), foc=lambda t: (0, -1.0, 5.6), fst=2.6, tr=dict(
        z=lambda t: (lin(t, 264, 284, 1.7, 4.72) if t < 284 else 4.60 + .12 * math.cos((t - 284) / 14 * math.pi)) if t < 321 else 4.60 + .12 * math.cos(37 / 14 * math.pi) - .072 * (t - 321) ** 2 - .10 * (t - 321), sz=tr((264, 1.05), (274, 1.04), (284, .92), (290, 1.03), (296, .98), (312, 1.0), (320, .90), (324, 1.03), (330, 1.03)), rx=tr((264, D(-12)), (284, D(-4)), (300, 0), (305, D(13)), (312, D(12)), (315, 0), (321, 0), (326, D(-8))), rz=tr((264, D(-6)), (284, D(5)), (294, D(-4)), (302, 0)),
        air=tr((264, 1)), open=tr((264, 1.2), (284, 1.15), (300, .85), (305, .40), (312, .30), (319, .12), (322, 1.3), (330, 1.45)), round=tr((302, 0), (307, .7), (319, .4), (322, .55), (330, .5)), smile=tr((264, 1.2), (300, 1.1), (307, 0), (316, -.55), (330, -.3)), width=tr((264, 1.1), (304, .9), (318, .75), (323, 1.1)),
        happy=tr((284, 0), (287, 1), (298, 1), (301, 0)), brow=tr((264, 1.0), (300, .7), (308, 1.25), (330, 1.35)), tilt=tr((300, 0), (309, .8), (330, .9)), pupil=tr((264, 1.1), (304, 1.05), (309, .58), (330, .55)), lx=tr((264, 0)), lz=tr((264, .30), (282, .05), (301, 0), (304, -.62), (312, -.62), (314.5, .0), (330, .0)), lid=tr((313, 0), (314, 1), (315, 0), (317, 0), (318, 1), (319, 0)), cheek=tr((315, 0), (319, .5), (321, 0)),
        armL=lambda t: (float(tr((264, 1.15), (284, 1.0), (300, .85), (308, .45), (319, .30), (322, 1.15))(t)) + .14 * math.sin(t / 6 * math.pi) * float(np.clip((t - 282) / 4, 0, 1) * np.clip((302 - t) / 4, 0, 1))), armR=lambda t: (float(tr((264, 1.15), (284, 1.0), (300, .85), (308, .45), (319, .30), (322, 1.15))(t)) - .14 * math.sin(t / 6 * math.pi) * float(np.clip((t - 282) / 4, 0, 1) * np.clip((302 - t) / 4, 0, 1))))))
    # 6. JOS. Pleosc în nisip… și o nucă de cocos
    S.append(dict(n="jos", a=330, b=384, cam=lambda t: ((lin(t, 330, 384, -.35, -.15), lin(t, 338, 380, -5.95, -5.35), 1.55), (sh(t, SPLASH, a=.12)[0] + sh(t, BOC, a=.03)[0], 0, .98 + sh(t, SPLASH, a=.12)[1]), 38), foc=lambda t: (0, -1.0, .8), fst=2.6, tr=dict(
        z=tr((330, 5.2), (333, 2.9), (SPLASH, -.04), (338, -.16), (384, -.16)), gr=tr((335, 0), (337, .30), (384, .30)), sz=tr((330, 1.12), (335, 1.10), (336.5, .40), (338, .36), (342, .84), (345, .56), (349, .72), (353, .63), (358, .67), (365, .67), (367, .42), (370, .80), (373, .58), (377, .69), (381, .65), (384, .66)), rz=tr((336, 0), (345, D(-7)), (365, D(-6)), (384, D(-5))),
        open=tr((330, 1.45), (335, 1.4), (337, .30), (343, .30), (358, .16), (365, .16), (367, .55), (371, .14), (384, .14)), round=tr((330, .5), (337, 0)), width=tr((330, 1.1), (340, .9), (358, .8)), smile=tr((330, -.3), (338, -.4), (358, -.35), (384, -.5)), lid=tr((335, 0), (336, 1), (340, 1), (343, .42), (364, .42), (366, 1), (369, 1), (371, .52), (384, .52)), brow=tr((330, 1.3), (337, .2), (344, .35), (365, .3), (368, 1.0), (373, .05), (384, .05)), tilt=tr((330, .9), (340, .2), (384, .1)), pupil=tr((330, .55), (343, .95)),
        lx=tr((336, 0), (343, .30), (347, -.05), (384, 0)), lz=tr((330, 0), (358, 0), (384, .0)), armL=tr((330, 1.15), (336, .95), (340, .30), (365, .22), (367, .7), (373, .15), (384, .12)), armR=tr((330, 1.15), (336, .95), (340, .30), (365, .22), (367, .7), (373, .15), (384, .12)), bulge=tr((336, 0), (338, .10), (344, .03)))))
    # 7. DA! Contrariul…? (știe el ce știe)
    S.append(dict(n="da", a=384, b=456, cam=lambda t: ((lin(t, 384, 456, .28, -.05), lin(t, 384, 456, -5.95, -5.35), 1.5), (0, 0, 1.34), 40), foc=lambda t: (0, -1.0, 1.25), fst=2.2, tr=dict(
        rx=lambda t: (D(3) + D(13) * math.sin((t - 385) / 12 * 2 * math.pi) * float(np.clip((t - 384) / 2, 0, 1)) * float(np.clip((422 - t) / 5, 0, 1))) if t < 422 else float(tr((422, D(3)), (429, D(9)), (440, D(8)), (446, D(3)), (456, D(6)))(t)), sz=tr((384, .97), (388, 1.05), (394, .97), (400, 1.04), (406, .97), (412, 1.04), (418, .98), (424, 1.0), (430, 1.04), (440, .99), (450, 1.02), (456, .86)), rz=tr((384, D(-3)), (396, D(4)), (408, D(-4)), (420, 0), (430, D(11)), (441, D(10)), (447, D(-2)), (456, 0)),
        open=tr((384, .7), (398, .85), (416, .70), (426, .40), (440, .35), (446, .14), (452, .30), (456, .15)), smile=tr((384, 1.2), (424, 1.0), (440, .9), (447, 1.45), (456, 1.4)), happy=tr((394, 0), (397, 1), (416, 1), (419, 0)), brow=tr((384, .8), (424, .6), (431, 1.15), (441, 1.0), (446, .0), (450, -.25), (456, -.35)), tilt=tr((424, 0), (431, .5), (441, .4), (446, -.7), (456, -.9)), lid=tr((423, 0), (424.5, 1), (426, 0), (443, 0), (446, .32), (456, .36)), lidlow=tr((443, 0), (447, .35), (456, .35)), pupil=tr((384, 1.1), (446, 1.0)),
        lx=tr((384, 0), (442, 0), (444, -.45), (448, -.45), (450, .42), (453, .42), (455, 0)), lz=tr((384, 0), (430, 0)), armL=tr((384, .7), (390, .95), (402, .85), (414, .95), (424, .45), (440, .40), (447, .55), (456, .35)), armR=tr((384, .7), (390, .95), (402, .85), (414, .95), (424, .60), (430, .98), (440, .96), (447, .55), (456, .35)), fL=tr((442, 0), (447, .7), (456, .75)), fR=tr((424, 0), (430, .35), (440, .35), (447, .7), (456, .75)))))
    # 8. NU! NU! NU! De fiecare dată mai mare, până e iar uriaș
    kk = tr((456, 1.0), (458, 1.46), (461, 1.30), (464, 1.36), (467, 1.28), (470, 1.96), (473, 1.76), (476, 1.83), (479, 1.72), (482, 2.50), (485, 2.24), (489, 2.34), (494, 2.30), (508, 2.52), (520, 2.72), (528, P0["k"]))
    S.append(dict(n="nu", a=456, b=528, cam=lambda t: ((lin(t, 456, 505, .25, CAM0[0][0]), lin(t, 456, 505, -6.3, CAM0[0][1]), lin(t, 456, 505, .80, CAM0[0][2])), (sh(t, 458, 470, 482, a=.085)[0], CAM0[1][1], lin(t, 456, 505, 2.30, CAM0[1][2]) + sh(t, 458, 470, 482, a=.085)[1]), lin(t, 456, 505, 32, CAM0[2])), foc=lambda t: (0, YU - 1.0 * float(kk(t)), 1.25 * float(kk(t))), fst=4.0, tr=dict(
        y=tr((456, YU)), k=lambda t: float(kk(t)) + .012 * math.sin(t * 2.6) * float(np.clip((t - 494) / 10, 0, 1) * np.clip((524 - t) / 8, 0, 1)), z=lambda t: sum(.26 * math.sin(math.pi * float(np.clip((t - q) / 4, 0, 1))) for q in (466, 478)), sz=tr((456, .84), (458, 1.05), (461, .90), (464, 1.02), (467, .84), (470, 1.05), (473, .90), (476, 1.02), (479, .84), (482, 1.06), (485, .89), (489, 1.03), (494, .97), (512, 1.03), (528, P0["sz"])), rz=tr((456, 0), (459, D(-9)), (466, D(-6)), (471, D(10)), (478, D(7)), (483, D(-7)), (490, D(3)), (498, 0)),
        rx=tr((456, D(5)), (458, D(-6)), (466, D(5)), (470, D(-7)), (478, D(5)), (482, D(-9)), (492, D(3)), (508, D(1)), (528, P0["rx"])), open=tr((456, .3), (458, 1.2), (466, .3), (470, 1.25), (478, .3), (482, 1.35), (491, .30), (495, .10), (511, .10), (519, .55), (528, P0["open"])), smile=tr((456, .6), (458, -.8), (491, -.75), (500, -.3), (514, .3), (528, 1.0)), width=tr((456, 1.0), (490, 1.05), (500, .8), (514, .85), (528, P0["width"])), round=tr((456, 0)),
        brow=tr((456, -.2), (458, -.8), (490, -.75), (500, .2), (516, .9), (528, P0["brow"])), tilt=tr((456, -.9), (490, -1.0), (502, 0)), lid=tr((456, .2), (458, .16), (464, .16), (465, .8), (467, .16), (476, .16), (477, .8), (479, .16), (492, .1), (500, 0), (506, 0), (507.5, 1), (509, 0)), pupil=tr((456, .95), (490, .85), (512, 1.0), (528, 1.05)), cheek=tr((456, .2), (458, 0), (490, 0), (498, .85), (511, .95), (520, .45), (528, P0["cheek"])), lx=tr((456, 0)), lz=tr((456, 0), (500, -.05), (528, -.10)),
        armL=tr((456, .30), (458, .85), (465, .20), (470, .92), (477, .20), (482, 1.0), (492, .40), (508, .50), (528, P0["armL"])), armR=tr((456, .30), (458, .85), (465, .20), (470, .92), (477, .20), (482, 1.0), (492, .40), (508, .50), (528, P0["armR"])))))
    return S


SH = None


def shot_at(f):
    global SH
    if SH is None: SH = shots()
    for s in SH:
        if s["a"] <= f < s["b"]: return s
    return SH[-1]


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


# la fel ca GLAS din studio/kids_film_contrarii.py (verificat în kids_check): (cât de gros sau subțire, cât de repede)
GLAS = {"en": {"mare": (.80, .66), "mic": (1.36, .92), "cald": (.94, .80), "rece": (1.06, .90), "sus": (1.12, .82), "jos": (.90, .92)},
        "ro": {"mare": (.72, .70), "mic": (1.40, .90), "cald": (.93, .76), "rece": (1.06, .92), "sus": (1.10, .85), "jos": (.90, .92)}}
BALBAIE = .13


def intins(tk, timp, d=0.0):
    """Aceeași replică, spusă de „timp” ori mai repede (sub 1: mai rar) și pornită cu d secunde mai târziu: gura ține pasul cu glasul."""
    dur = tk["duration"] / timp + d; m = int(dur * 30) + 1; a = np.interp((np.arange(m) / 30 - d) * timp * 30, np.arange(len(tk["amp"])), tk["amp"], left=0, right=0)
    return {**tk, "duration": dur, "visemes": [{"t": max(0.0, x["t"] / timp + d), "v": x["v"]} for x in tk["visemes"]], "amp": a.tolist()}


def talk(tracks):
    out = {}
    for k, f in SAY:
        if k not in tracks: continue
        tk = tracks[k]; g = GLAS[tk["lang"]].get(k)
        if g: tk = intins(tk, g[1], -.035 / g[1] + (BALBAIE if k == "rece" else 0))
        if k == "rece": tk["visemes"] = [{"t": 0.0, "v": "CDG"}, {"t": .07, "v": "X"}] + tk["visemes"]; tk["amp"][0] = tk["amp"][1] = .6
        spune(out, tk, f)
    return out


# ---------------------------------------------------------------- scena
class Scene(R.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import bpy
        import blup as B
        import lume as L
        import plaja as P
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.bpy, s.M, s.V = B, L, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; B.PAL.update(CUL); s.pl = P.Plaja(sc); s.b = B.Blup(c); R.cerneala(s.b.mat); L.setup(sc, w, h, spp, look); s.key = L.key(sc, c, [*s.b.parts.values(), *s.b.eyes]); s.jig = {}; s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .18
        s.sun = next(o for o in c.objects if o.type == "LIGHT" and o.data.type == "SUN"); rng = np.random.default_rng(6); nor = bpy.data.materials["nor"]; jos = (0, 0, -60)
        zap = L.mat("zapada", (.92, .96, 1.0), .75, .05, .35, .10); zap.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.85, .93, 1, 1); zap.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .10
        s.norisor = L.obj(c, "norisor", L.cloud("norisor", [(0, 0, .06, .50), (.58, 0, 0, .38), (-.58, .02, -.02, .40), (.22, 0, .34, .38), (-.26, 0, .30, .34), (1.0, 0, -.08, .22), (-1.0, 0, -.08, .24)], nor, .045), jos); s.bulgare = L.obj(c, "bulgare", L.cloud("bulgare", [(0, 0, 0, .44), (.30, .02, .06, .30), (-.30, 0, .04, .32), (.05, 0, .30, .28)], zap, .045), jos)
        s.caciula = L.obj(c, "caciula", L.cloud("caciula", [(0, 0, .02, .40), (.34, -.02, -.06, .27), (-.34, -.02, -.05, .26), (.04, -.29, -.07, .23), (.18, .22, -.02, .28), (-.20, .20, 0, .28), (.07, .0, .28, .25)], zap, .035), jos); a = np.linspace(0, 2 * math.pi, 13, endpoint=False)
        s.gramada = L.obj(c, "gramada", L.cloud("gramada", [(1.16 * math.cos(q), 1.10 * math.sin(q), .04 + .05 * math.sin(5 * q), .27 + .06 * math.sin(3 * q + 1)) for q in a], zap, .05), jos)
        bila = L.ball_mesh("bobita", 1, zap, 14); s.fulgi = [(L.obj(c, "fulg", bila, jos), rng.uniform(-1.45, 1.45), rng.uniform(-2.6, 1.0), rng.uniform(0, 1), rng.uniform(.75, 1.15), rng.uniform(0, 6.28), rng.uniform(.016, .036)) for _ in range(110)]
        s.stropi = [(L.obj(c, "strop_z", bila, jos), 2 * math.pi * (i * .618034 % 1), rng.uniform(1.4, 3.6), rng.uniform(.6, 2.8), rng.uniform(.035, .10), rng.uniform(11, 20)) for i in range(54)]
        nis = L.ball_mesh("bobita_n", 1, L.mat("nisip_zbor", P.C["nisip"], .95, 0), 12); s.nisip = [(L.obj(c, "strop_n", nis, jos), 2 * math.pi * (i * .618034 % 1), rng.uniform(1.3, 4.2), rng.uniform(1.6, 5.2), rng.uniform(.018, .062), rng.uniform(12, 24)) for i in range(150)]
        ab = L.cloud("aburel", [(0, 0, 0, .34), (.27, 0, .04, .25), (-.27, 0, .02, .26), (.05, 0, .26, .25)], nor, .06); s.aburi = [L.obj(c, "aburel", ab, jos) for _ in range(12)]
        pic = L.ball_mesh("picatura", 1, L.mat("sudoare", (.42, .80, 1.0), .05, 1.0, .1, .05), 20)
        for v in pic.vertices:
            if v.co.z > 0: q = (1 - v.co.z) ** .55; v.co.x *= q; v.co.y *= q; v.co.z *= 1.55
        s.sudori = [L.obj(c, "picatura", pic, jos) for _ in range(5)]; s.nuca = L.obj(c, "nuca", L.bpy.data.meshes["cocos"], jos, (0, 0, 0), .20); s.minge0 = tuple(s.pl.minge.location)

    def rot(s, q): return s.M.Translation((q["x"], q["y"], q["z"])) @ s.M.Rotation(q["rx"], 4, "X") @ s.M.Rotation(q["ry"], 4, "Y") @ s.M.Rotation(q["rz"], 4, "Z") @ s.M.Scale(q["k"], 4)

    def in_lume(s, q, p, X): M = s.rot(q); return np.array([M @ s.V(v) for v in s.B.deform(np.atleast_2d(np.asarray(X, float)), p)])

    def brate(s, f, n, q):
        """RECE: se strânge în brațe și își freacă burta, să se încălzească."""
        if n != "cald" or f < 213: return None
        k = lin(f, 213, 220, 0, 1); o = []
        for l, zt in ((1, .37), (-1, .55)):
            a, h0 = s.B.arm_pts(l, q["armR" if l > 0 else "armL"], q["fR" if l > 0 else "fL"]); pt, nn = s.B.front(-l * .30, zt + l * .035 * math.sin(f * 1.25) * float(np.clip((f - 220) / 4, 0, 1))); h = h0 + (pt + nn * .10 - h0) * k; L_ = float(np.linalg.norm(h - a)); d0 = (h0 - a) / np.linalg.norm(h0 - a); t0 = d0 + (np.array([l * .75, -1.0, -.45]) - d0) * k; t1 = d0 + (np.array([-l * 1.0, .16, .05]) - d0) * k; t1 = t1 / np.linalg.norm(t1); P = hermite(a, t0 * L_ * 1.25, h, t1 * L_ * .85, 18)
            o.append((l, P, np.linspace(.125, .140, 18), palma(h, t1, tuple(nn), .55 * k, -1, 1.35) if k > .3 else ()))
        return o

    def misca(s, o, f, pos, e=(-.25, .25)):
        """Pune obiectul la pos(f), cu neclaritatea mișcării."""
        o.animation_data_clear()
        if s.blur:
            for d in e: o.location = pos(f + d); o.keyframe_insert("location", frame=f + d)
        o.location = pos(f)

    def frame(s, f, balls=None, say=None, h=.02):
        sh = shot_at(f); q = R.params(f, sh); n = sh["n"]; N = s.b.mat.node_tree.nodes; L = s.L; ins = lambda t: min(max(t, sh["a"]), sh["b"] - 1e-3)  # noqa: E731
        if n not in s.jig: s.jig[n] = R.jiggle(sh)
        js, jb = s.jig[n].get(f, (0, 0)); js, jb = (0, 0) if n == "fas" else (js * (.5 if n in ("jos", "sus") else 1), jb); p = s.pose(q, js, jb, say.get(f) if say else None); p.lidL = p.lidR = p.lid; m = q.get("topit", 0.0)
        if m > .01: p.post = topit(m)
        p.brat = s.brate(f, n, q)
        if p.brat: p.lipire = .030
        s.b.pose(p, h); r = s.b.root; r.rotation_mode = "ZYX"; r.animation_data_clear()
        for d in (-.25, .25, 0):
            k = R.params(ins(f + d), sh); r.location = (k["x"], k["y"], k["z"]); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3
            if s.blur: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]
        # culoarea: roz; roșu încins la soare; albastru când îl prinde zăpada
        PAL = s.B.PAL; cald = n == "cald"; b_, c1, R1 = ("roz", "roz", -.7) if not cald else ("cald", "rece", lin(f, NINGE + 1, NINGE + 11, -.7, 3.0))
        for nm, v in (("CUL", b_), ("C1", c1), ("C2", c1), ("C3", c1)): N[nm].outputs[0].default_value = (*PAL[v], 1)
        for nm, v in (("CURC", 0), ("R1", R1), ("OF2", 3.0), ("VART", 0.0), ("K", 0.0), ("FAZA", f / 24)): N[nm].outputs[0].default_value = v
        s.pl.frame(f, round(q.get("gr", 0.0), 4), .92); s.decor(f, n, q, p); s.efecte(f, n, q, p)
        loc, tgt, lens = sh["cam"](f); L.camera(s.sc, loc, tgt, lens, sh["foc"](f), sh["fst"]); kk = q["k"]; ce = s.rot(q) @ s.V((0, -.6, 1.1)) if n != "fas" else s.rot(q) @ s.V((0, 0, .95)); L.aim(s.key, ce + s.V((-1.8, -4.5, 2.2)) * kk, ce); s.key.data.energy = 260 * kk * kk; s.key.data.size = 2.6 * kk; s.sc.frame_set(f)

    def decor(s, f, n, q, p):
        """Soarele, lumina, palmierul din stânga (lipsește la „cald”, ca să se vadă soarele) și mingea care sare la izbituri."""
        cald = n == "cald"; rec = lin(f, NINGE - 2, NINGE + 8, 0, 1) if cald else 0.0; pl = s.pl; pl.soare.location = (-25, 150, 17.5) if cald else (0, 0, -900); pl.soare.scale = (25 * (1 + .03 * math.sin(f / 6 * math.pi)) * (1 - .10 * rec),) * 3; pl.soare.rotation_euler = (math.pi / 2, 0, 0)
        for o in pl.palmieri[:5]: o.hide_render = cald
        for o in pl.umbra: o.hide_render = n not in ("mare", "fas", "nu")  # umbra frunzelor numai în planurile largi, unde nu cade pe el
        pl.umbrela.location[:2] = (3.0, -.6) if n in ("mare", "fas", "nu") else (2.05, 1.9)
        s.sun.data.energy = 4.3 + (.9 * (1 - rec) - .7 * rec if cald else 0); s.sun.data.color = tuple(np.array((1, .925, .80)) * (1 - (cald and 1)) + (np.array((1, .84, .60)) * (1 - rec) + np.array((.90, .95, 1.0)) * rec) * (cald and 1)); x, y, z = s.minge0; dz = 0.0
        for f0, a in ((4, .30), (25, .10), (37, .10), (49, .10), (SPLASH, .30), (458, .16), (470, .24), (482, .34)):
            if f0 <= f < f0 + 11: u = (f - f0) / 11; dz = max(dz, a * 4 * u * (1 - u))
        pl.minge.location = (x, y, z + dz)

    def efecte(s, f, n, q, p):
        jos = (0, 0, -60); V = s.V
        for o in (s.norisor, s.bulgare, s.caciula, s.gramada, s.nuca, *s.aburi, *s.sudori): o.animation_data_clear(); o.location = jos
        for o, *_ in (*s.fulgi, *s.stropi, *s.nisip): o.animation_data_clear(); o.location = jos
        if n == "fas":  # fâșâitul: rotocoale de aer rămase în urma lui
            T = [tr(*((z[0], z[i]) for z in ZBOR)) for i in range(1, 5)]
            for i, o in enumerate(s.aburi):
                f0 = 85 + 1.8 * i; t = (f - f0) / FPS
                if not 0 <= t < .42: continue
                e = math.sin(math.pi * min(1, (t + .06) / .48)) ** .7; o.scale = (.62 * float(T[3](f0)) ** .6 * e,) * 3; o.location = (float(T[0](f0)), float(T[1](f0)) + .3, float(T[2](f0)) + .25 * t)
        if n == "cald":
            # norișorul vine legănat, se strânge și dă drumul zăpezii
            x = float(tr((172, 3.4), (190, -.10), (197, .06), (203, 0), (264, .05))(f)); z = 2.72 + .04 * math.sin(f / 12 * math.pi); u = tr((198, 1), (203, .80), (205, 1.14), (209, .96), (214, 1.0))(f)
            if f >= 172: s.norisor.location = (x, .05, z); s.norisor.scale = (.74 * (2 - u), .74, .74 * u)
            if 204 <= f < NINGE: s.misca(s.bulgare, f, lambda t: V((0, -.05, 2.58 - .050 * (t - 203.5) ** 2)))
            if f >= NINGE - .5:
                X = s.in_lume(q, p, [(0, .02, 1.80), (0, .02, 1.95)]); up = X[1] - X[0]; e = lin(f, NINGE - 1, NINGE + 3, .7, 1.0); s.caciula.location = X[0] + up * 1.25; s.caciula.scale = (.92 * e, .92 * e, .92 * e * q["sz"]); s.caciula.rotation_euler = (q["rx"], 0, q["rz"] + .2); s.gramada.location = (0, 0, -.05); g = lin(f, NINGE, NINGE + 8, .05, 1.0); s.gramada.scale = (.80 + .20 * g, .80 + .20 * g, g)
            for o, a, v, vz, rr, life in s.stropi:
                t = (f - NINGE + .5) / FPS
                if 0 <= f - NINGE < life: e = min(1.0, (life - (f - NINGE)) / 6); o.scale = (rr * e,) * 3; s.misca(o, f, lambda w, a=a, v=v, vz=vz: V((math.cos(a) * (.55 + v * (w - NINGE + .5) / FPS), -.25 + .8 * math.sin(a) * (.55 + v * (w - NINGE + .5) / FPS), 1.42 + vz * (w - NINGE + .5) / FPS - 5.5 * ((w - NINGE + .5) / FPS) ** 2)))
            for o, x0, y0, u0, v, ph, rr in s.fulgi:
                if f < 206: continue
                T = 2.6 / v; w = ((f - 206) / FPS / T + u0); z = 2.6 - 2.6 * (w % 1)
                if w < 1 and u0 > (f - 206) / FPS * v / 2.6 + .02 and f < 206 + 10: continue  # la început cad de sus, nu apar în aer
                o.location = (x0 + .14 * math.sin(2.1 * w * T + ph), y0, max(.03, z)); o.scale = (rr * min(1.0, (f - 205) / 6),) * 3
            if f < NINGE:  # aburi din creștet și picături de sudoare
                for i, o in enumerate(s.aburi[:8]):
                    t = ((f - 144) / FPS * .95 + i / 8) % 1; X = s.in_lume(q, p, [((-.22 if i % 2 else .24), 0, 1.90)])[0]; e = math.sin(math.pi * t) ** .8 * (1 - lin(f, 198, 206, 0, 1)); o.scale = (.36 * e * (.6 + .6 * t),) * 3; o.location = (X[0] + (.10 + .16 * t) * math.sin(3.5 * t + i * 2.1), X[1] + .1, X[2] + .05 + .78 * t)
                for i, (o, x, f0) in enumerate(zip(s.sudori, (-.60, .64, -.20, .52, -.70), (148, 157, 168, 180, 188))):
                    t = (f - f0) / 26
                    if not 0 <= t < 1: continue
                    z = 1.66 - 1.0 * t ** 1.5; pt, nn = s.B.front(x * (1 + .22 * t), z); X = s.in_lume(q, p, [pt + nn * .035])[0]; o.location = X; e = min(1, t * 6, (1 - t) * 6); o.scale = (.052 * e, .045 * e, .062 * e)
        if n == "jos":
            for o, a, v, vz, rr, life in s.nisip:
                t = (f - SPLASH + .5) / FPS
                if 0 <= f - SPLASH < life:
                    e = min(1.0, (life - (f - SPLASH)) / 6); o.scale = (rr * e,) * 3; s.misca(o, f, lambda w, a=a, v=v, vz=vz: V((math.cos(a) * (1.0 + v * (w - SPLASH + .5) / FPS), .9 * math.sin(a) * (1.0 + v * (w - SPLASH + .5) / FPS), max(.01, .06 + vz * (w - SPLASH + .5) / FPS - 6.5 * ((w - SPLASH + .5) / FPS) ** 2))))
            if 356 <= f:
                top = float(s.in_lume(q, p, [(0, 0, 1.95)])[0][2]) if f <= BOC else 1.15

                def nuca(t):
                    if t <= BOC: return V((0, -.05, 1.28 + .034 * (BOC - t) ** 2 + .16 * (BOC - t)))
                    u = (t - BOC) / FPS; return V((.10 + 2.3 * u, -.25 - 1.3 * u, max(.17, 1.30 + 2.9 * u - 7.2 * u * u)))
                s.misca(s.nuca, f, nuca); s.nuca.rotation_euler = (f * .5, f * .3, 0); _ = top


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
