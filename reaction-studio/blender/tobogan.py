"""„Toboganul culorilor”: Blup numără, alunecă în piscina cu bile și iese de fiecare dată în altă culoare.
19,5 s la 24 cadre/s, pe tact de 120 bătăi (12 cadre): numărătoarea ține 3 bătăi, iar ieșirile din bile cad pe primul timp.
Imaginea se face o singură dată; doar cadrele în care Blup vorbește se randează separat pentru română și engleză.

  python tobogan.py sim  bile.npz                                  # fizica bilelor (o dată; aceeași pentru toate cadrele)
  python tobogan.py cadre bile.npz DIR 0:468:20+3 [--w 1080 --h 1920 --spp 16 --lang x|ro|en --voci DIR]"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
FPS, N, RB = 24, 440, .215
PIT, PR, TOP = (0.0, -1.35), 2.55, 4.55
D = math.radians


# ---------------------------------------------------------------- mișcarea
def tr(*k):
    """Curbă prin chei (cadru, valoare), fără depășiri; în afara lor rămâne la capăt."""
    f = np.array([a for a, _ in k], float); v = np.array([b for _, b in k], float)
    if len(f) == 1: return lambda t: v[0]
    p = PchipInterpolator(f, v); return lambda t: p(np.clip(t, f[0], f[-1]))


def slide_path():
    from lume import slide_curve
    P, L = slide_curve(400); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; s = np.linspace(0, L, 400); a = np.arctan2(-T[:, 1], -T[:, 0]); return s, P, a, L  # a = panta (0 = drept, + = coboară spre cameră)


SP = None


def on_slide(s):
    global SP
    if SP is None: SP = slide_path()
    S, P, a, L = SP; return np.interp(s, S, P[:, 0]), np.interp(s, S, P[:, 1]), np.interp(s, S, a), L


BASE = dict(x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0, sz=1.0, bx=0.0, by=0.0, wob=0.0, bulge=0.0, open=.45, width=1.0, smile=1.0, round=0.0, lid=0.0, lidlow=0.0, happy=0.0,
            lx=0.0, lz=0.0, air=0.0, pupil=1.0, brow=.2, tilt=0.0, blush=1.0, armL=.25, armR=.25, fL=0.0, fR=0.0, curc=0.0)


def ride(a, b, lean=-10, s0=1.0, back=False, spin=0.0):
    """Coborârea pe tobogan între cadrele a și b (accelerat), apoi zborul în piscină. Întoarce x,y,z,rx,rz pe cadru."""
    _, _, _, L = on_slide(0)

    def f(t):
        k = np.clip((t - a) / (b - a), 0, 1); s = s0 + (L - s0) * (.30 * k + .70 * k * k) if k > 0 else s0; y, z, th = (float(q) for q in on_slide(s)[:3]); rx = th + D(lean); off = 0.0
        if back: rx = th - D(82); off = .93
        n = np.array([-math.sin(th), math.cos(th)]); y += n[0] * off; z += n[1] * off
        if t > b:  # zborul: iese de pe tobogan și intră în bile
            q = (t - b) / FPS; v = 7.5; y = max(PIT[1] - .15, y - v * q); z = z + .6 * q - 26 * q * q
        return 0.0, y, z, rx, D(spin) * k
    return f


def shots():
    """Planurile clipului: cadre, camera, poziția și expresia lui Blup. Cheile sunt în cadre absolute."""
    S = []; Y = PIT[1]
    up = lambda a, zz=.10, hi=.78: tr((a - 3, -1.7), (a, -.75), (a + 4, hi), (a + 9, zz - .10), (a + 13, zz + .05), (a + 17, zz))  # ieșirea din bile
    st = lambda a: tr((a - 3, .92), (a, 1.22), (a + 4, 1.12), (a + 9, .78), (a + 13, 1.07), (a + 17, .97), (a + 21, 1.0))
    # 1. Numărătoarea, sus pe tobogan: pornim de pe fața lui, apoi camera se retrage și se vede cât de mare e toboganul
    def pull(t):
        k = float(np.clip((t - 7) / 25, 0, 1)); k = k * k * k * (k * (6 * k - 15) + 10); m = lambda a, b: a + (b - a) * k; return (m(.30, 0), m(-1.15, -7.0), m(5.05, 2.95)), (0, m(3.0, 1.4), m(5.12, 3.5)), m(33, 33)
    S.append(dict(n="numar", a=0, b=40, cam=pull, foc=lambda t: (0, 2.2, 5.6), fst=2.0, col="roz", bile="rosu", tr=dict(
        y=tr((0, 3.05), (30, 3.05), (35, 3.16), (39, 2.70), (40, 2.55)), z=tr((0, TOP + .02), (2, TOP + .02), (5, TOP + .20), (9, TOP + .02), (13, TOP + .02), (17, TOP + .26), (21, TOP + .02), (25, TOP + .02), (29, TOP + .30), (33, TOP + .02), (36, TOP + .02), (39, TOP + .34), (40, TOP + .30)),
        sz=tr((0, 1.02), (2, .86), (5, 1.10), (9, .88), (12, 1.0), (14, .85), (17, 1.12), (21, .86), (24, 1.0), (26, .84), (29, 1.13), (33, .74), (35, .66), (38, 1.20), (40, 1.16)), rx=tr((0, D(5)), (33, D(5)), (40, D(22))),
        rz=tr((0, D(-3)), (6, D(-9)), (18, D(9)), (29, D(-5)), (35, 0)), armL=tr((0, .98), (3, .62), (6, 1.0), (13, .55), (18, .95), (25, .55), (30, 1.05), (35, .30), (39, 1.1)), armR=tr((0, 1.02), (3, .70), (6, .95), (13, .60), (18, 1.05), (25, .55), (30, 1.0), (35, .30), (39, 1.1)),
        open=tr((0, .62), (40, .75)), lid=tr((0, 0), (8, 0), (10, 1), (12, 0), (40, 0)), lz=tr((0, .02), (30, .02), (34, -.42), (40, -.25)), brow=tr((0, .55), (30, .5), (35, .1), (39, .8)))))
    # 2. Alunecă spre noi, camera e în piscină; stropi de bile
    r = ride(40, 57)
    S.append(dict(n="aluneca1", a=40, b=66, cam=lambda t: ((.75, -4.15, 1.12 + .004 * (t - 40)), (0, 1.9 - .035 * (t - 40), 3.05 - .040 * (t - 40)), 25), foc=lambda t: (0, max(-1.2, r(t)[1] - .8), 2.0), fst=1.8, col="roz", bile="rosu", ride=r, dive=(57, 63), tr=dict(
        sz=tr((40, 1.10), (50, 1.16), (57, 1.2), (60, .95)), armL=tr((40, 1.0), (57, 1.15)), armR=tr((40, 1.0), (57, 1.15)), open=tr((40, .9), (46, 1.15)), brow=tr((40, .8)), rz=tr((40, D(6)), (50, D(-6)), (58, D(3))), lx=tr((40, .1)), lz=tr((40, .05)))))
    # 3. Unde e? Bilele se liniștesc, apoi se mișcă
    S.append(dict(n="liniste1", a=66, b=84, cam=lambda t: ((0, -7.0 + .012 * (t - 66), 2.75), (0, -1.2, 1.18), 40), foc=lambda t: (0, -1.9, .8), fst=1.2, col="rosu", bile="rosu", tr=dict(y=tr((66, Y)), z=tr((66, -1.75), (74, -1.72), (76, -1.42), (78, -1.62), (81, -1.70)), rz=tr((66, 0)))))
    # 4. ROȘU
    a = 84
    S.append(dict(n="rosu", a=84, b=132, cam=lambda t: ((0, -6.8 + 1.35 * float(np.clip((t - 92) / 34, 0, 1)) ** .8, 2.72 - .30 * float(np.clip((t - 92) / 34, 0, 1))), (0, -1.2, 1.24 + .16 * float(np.clip((t - 92) / 34, 0, 1))), 40), foc=lambda t: (0, -2.2, 1.3), fst=1.1, col="rosu", bile="rosu", vorba="red", vt=92, tr=dict(
        y=tr((84, Y)), z=up(a), sz=st(a), armL=tr((84, .6), (88, 1.12), (103, 1.0), (108, .42), (119, .42), (124, .98)), armR=tr((84, .6), (88, 1.12), (103, 1.0), (108, .42), (119, .42), (124, .98)), fL=tr((103, 0), (108, .75), (119, .75), (124, 0)), fR=tr((103, 0), (108, .75), (119, .75), (124, 0)),
        lz=tr((84, .1), (103, 0), (107, -.62), (118, -.55), (121, 0)), lx=tr((103, 0), (107, -.42), (112, -.40), (115, .42), (118, .40), (121, 0)), lid=tr((84, 0), (100, 0), (102, 1), (104, 0), (119, 0), (121, 1), (123, 0)), open=tr((84, .9), (90, .75), (104, .30), (118, .34), (122, .85)), round=tr((103, 0), (107, .9), (117, .9), (121, 0)),
        brow=tr((84, .8), (104, .8), (108, 1.0), (124, .55)), rz=tr((84, D(-8)), (100, D(4)), (108, D(-7)), (115, D(7)), (124, 0), (128, D(-5)), (132, D(3))))))
    # 5. Se învârte pe tobogan
    r5 = ride(132, 149, spin=540)
    S.append(dict(n="aluneca2", a=132, b=156, cam=lambda t: ((-4.9, -5.6, 2.5), (-.1, 1.0 - .045 * (t - 132), 3.0 - .045 * (t - 132)), 29), foc=lambda t: (0, max(-1.2, r5(t)[1]), 2.4), fst=1.8, col="rosu", bile="galben", ride=r5, dive=(149, 155), tr=dict(
        sz=tr((132, 1.05), (149, 1.12), (152, .95)), armL=tr((132, .85), (149, .9)), armR=tr((132, .85), (149, .9)), open=tr((132, .9), (149, 1.1)), brow=tr((132, .9)), lid=tr((132, 0)))))
    # 6. Doar ochii, la pândă
    S.append(dict(n="ochi", a=156, b=180, cam=lambda t: ((2.15, -6.6, 2.35), (.05, -1.3, .98), 44), foc=lambda t: (0, -2.1, .9), fst=1.1, col="galben", bile="galben", tr=dict(
        y=tr((156, Y)), z=tr((156, -1.75), (161, -1.70), (165, -.66), (167, -.56), (173, -.56), (176, -.66), (178, -1.0), (180, -1.15)), sz=tr((160, 1), (165, 1.08), (168, 1.0)), rz=tr((156, D(20))), lx=tr((165, 0), (167, -.55), (169, -.55), (171, .60), (174, .60), (176, 0)), lz=tr((165, .05)), lid=tr((165, .2), (168, .05), (170, .05)), brow=tr((165, .3), (171, .9)), armL=tr((156, .1)), armR=tr((156, .1)))))
    # 7. GALBEN
    a = 180
    S.append(dict(n="galben", a=180, b=228, cam=lambda t: ((2.15 - 1.5 * float(np.clip((t - 186) / 40, 0, 1)), -6.5 + 1.0 * float(np.clip((t - 186) / 40, 0, 1)), 2.35), (.03, -1.25, 1.36), 42), foc=lambda t: (0, -2.2, 1.3), fst=1.1, col="galben", bile="galben", vorba="yellow", vt=188, tr=dict(
        y=tr((180, Y)), z=lambda t, u=up(a): float(u(t)) + (.13 * abs(math.sin((t - 204) / 12 * math.pi)) if t > 204 else 0), sz=lambda t, u=st(a): float(u(t)) * (1 - .07 * math.cos((t - 204) / 6 * math.pi) + .07 if t > 204 else 1),
        armL=lambda t: 1.08 if t < 200 else .62 + .48 * math.sin((t - 204) / 12 * math.pi), armR=lambda t: 1.08 if t < 200 else .62 - .48 * math.sin((t - 204) / 12 * math.pi), rz=lambda t: D(14) if t < 196 else D(8) + D(12) * math.sin((t - 204) / 12 * math.pi), bx=lambda t: 0 if t < 200 else .16 * math.sin((t - 204) / 12 * math.pi),
        open=tr((180, .95), (190, .7), (204, .8)), happy=tr((180, 0), (201, 0), (204, 1), (221, 1), (224, 0)), brow=tr((180, .8), (204, .7)), lz=tr((180, .05)))))
    # 8. De sus, pe spate
    r8 = ride(228, 245, back=True, s0=1.3)
    S.append(dict(n="aluneca3", a=228, b=252, cam=lambda t: ((.35, -4.6 + .03 * (t - 228), 9.6), (0, .55 - .055 * (t - 228), 1.6), 30), foc=lambda t: (0, max(-1.2, r8(t)[1]), max(.8, r8(t)[2] + .6)), fst=2.0, col="galben", bile="albastru", ride=r8, dive=(245, 251), tr=dict(
        sz=tr((228, 1.0), (245, 1.08), (248, .95)), armL=tr((228, .75), (234, 1.0), (240, .7), (245, 1.0)), armR=tr((228, .95), (234, .7), (240, 1.0), (245, .7)), open=tr((228, 1.0)), brow=tr((228, .8)), rz=tr((228, D(10)), (236, D(-12)), (244, D(8))), lz=tr((228, .15)))))
    # 9. Bilele tremură
    S.append(dict(n="liniste3", a=252, b=276, cam=lambda t: ((-1.9 + .012 * (t - 252), -7.3, 4.05), (0, -1.15, .72), 41), foc=lambda t: (0, -1.7, .5), fst=1.8, col="albastru", bile="albastru", tr=dict(y=tr((252, Y)), x=lambda t: 0.0 if t < 262 else .10 * math.sin(t * 2.4), z=tr((252, -1.75), (261, -1.72), (264, -1.45), (266, -1.58), (269, -1.34), (271, -1.50), (274, -1.62)))))
    # 10. ALBASTRU, cu o bilă în gură
    a = 276
    S.append(dict(n="albastru", a=276, b=324, cam=lambda t: ((-1.75 + 1.2 * float(np.clip((t - 292) / 30, 0, 1)), -6.4 + .9 * float(np.clip((t - 292) / 30, 0, 1)), 1.95 + .15 * float(np.clip((t - 292) / 30, 0, 1))), (0, -1.25, 1.34), 41), foc=lambda t: (0, -2.2, 1.3), fst=1.1, col="albastru", bile="albastru", vorba="blue", vt=300, tr=dict(
        y=tr((276, Y)), z=up(a), sz=lambda t, u=st(a), w=tr((292, 1), (295, .86), (297, 1.16), (300, .95), (303, 1.0)): float(u(t)) * float(w(t)), armL=tr((276, .8), (281, .7), (290, .35), (295, .2), (297, .95), (324, 1.0)), armR=tr((276, .8), (281, .7), (290, .35), (295, .2), (297, .95), (324, 1.0)),
        open=tr((276, .62), (294, .62), (296, .95), (299, .5)), round=tr((276, 1), (296, 1), (300, 0)), bulge=tr((276, .07), (293, .10), (296, 0)), lx=tr((282, 0), (285, -.35), (288, .35), (292, 0)), lz=tr((282, 0), (285, -.45), (292, -.35), (295, .1), (300, 0)), lid=tr((276, 0), (289, 0), (291, 1), (293, 0), (311, 0), (313, 1), (315, 0)), brow=tr((276, 1.0), (294, 1.0), (300, .5)), rz=tr((276, D(-12)), (290, D(-14)), (300, D(-10)), (310, D(4)), (318, D(-8)), (324, 0)),
        by=tr((292, 0), (295, .20), (297, -.22), (301, 0))), gura_bila=(296, 6.5)))
    # 11. Săritura cea mare
    jy = tr((324, 3.15), (329, 3.2), (334, 2.2), (341, .2), (347, -1.0), (350, -1.35)); jz = tr((324, TOP + .02), (328, TOP + .02), (334, TOP + 1.55), (339, TOP + 1.65), (343, TOP + .6), (347, 1.6), (350, -.5), (352, -1.7))
    S.append(dict(n="saritura", a=324, b=354, cam=lambda t, u=tr((324, 4.30), (328, 4.15), (334, 5.05), (339, 5.15), (343, 4.55), (348, 2.75), (354, 2.0)): ((0, -6.9, 1.55), (0, .6 - .02 * (t - 324), float(u(t))), 32), foc=lambda t: (0, float(jy(t)) - .8, 4.5), fst=2.0, col="albastru", bile="toate", tr=dict(
        y=jy, z=jz, sz=tr((324, 1.0), (328, .68), (331, 1.22), (337, 1.02), (343, 1.05), (348, 1.15)), rx=tr((324, D(6)), (331, D(10)), (338, D(34)), (346, D(22))), rz=tr((324, 0)), armL=tr((324, .8), (328, .1), (332, 1.1), (337, .72), (347, .95)), armR=tr((324, .8), (328, .1), (332, 1.1), (337, .72), (347, .95)), open=tr((324, .6), (328, .3), (332, 1.15)), brow=tr((324, .4), (332, .9)), lz=tr((324, -.2), (332, 0)))))
    # 12. Toate bilele tremură
    S.append(dict(n="liniste4", a=354, b=372, cam=lambda t: ((0, -8.1, 2.9), (0, -1.2, 1.55), 38), foc=lambda t: (0, -1.9, .9), fst=1.2, col="roz", curc=1.0, bile="toate", tr=dict(y=tr((354, Y)), x=lambda t: .10 * math.sin(t * 2.4) if t > 360 else 0.0, z=tr((354, -1.75), (360, -1.72), (363, -1.45), (365, -1.58), (367, -1.38), (369, -1.52), (371, -1.65)))))
    # 13. CURCUBEU: iese cu totul, cu o piruetă
    S.append(dict(n="curcubeu", a=372, b=420, cam=lambda t: ((0, -8.0 + 2.0 * float(np.clip((t - 386) / 32, 0, 1)) ** .8, 2.9 - .4 * float(np.clip((t - 386) / 32, 0, 1))), (0, -1.2, 1.95 - .50 * float(np.clip((t - 380) / 16, 0, 1))), 38), foc=lambda t: (0, -2.1, 1.6), fst=1.2, col="roz", curc=1.0, bile="toate", vorba="rainbow", vt=388, tr=dict(
        y=tr((372, Y)), z=tr((369, -1.7), (372, -.7), (378, 1.65), (381, 1.75), (387, .02), (391, .24), (395, .10)), sz=tr((369, .92), (372, 1.25), (377, 1.08), (381, 1.0), (386, 1.08), (388, .70), (392, 1.12), (396, .96), (400, 1.0)), rz=tr((372, 0), (376, D(40)), (384, D(330)), (387, D(360)), (420, D(360))),
        armL=tr((372, .9), (378, .55), (386, .8), (390, 1.12), (404, 1.0), (408, .75), (412, 1.05), (416, .75), (420, 1.05)), armR=tr((372, .9), (378, .55), (386, .8), (390, 1.12), (404, 1.0), (408, 1.05), (412, .75), (416, 1.05), (420, .75)), open=tr((372, .9), (386, .9), (390, .8)), brow=tr((372, .9)), happy=tr((372, 0), (406, 0), (408, 1), (416, 1), (419, 0)), curc=tr((372, 1.0)))))
    # 14. Se scutură, redevine roz: „Încă o dată!”
    sh = lambda t: math.exp(-max(0, t - 434) / 3.2) * min(1, max(0, (t - 420) / 3)) * math.sin((t - 420) * 1.75)
    S.append(dict(n="inca", a=420, b=468, cam=lambda t: ((0, -5.75 + .25 * float(np.clip((t - 440) / 28, 0, 1)), 2.35), (0, -1.25, 1.42), 42), foc=lambda t: (0, -2.25, 1.35), fst=1.0, col="roz", bile="toate", vorba="again", vt=446, tr=dict(
        y=tr((420, Y)), z=lambda t, u=tr((420, .10), (438, .10), (441, .04), (444, .34), (448, .08), (452, .14), (456, .10)): float(u(t)), sz=tr((420, .96), (436, .98), (441, .84), (444, 1.13), (448, .90), (452, 1.04), (456, 1.0)), rz=lambda t, u=tr((436, 0), (439, D(-20)), (442, D(-20)), (446, D(4)), (468, 0)): D(24) * sh(t) + float(u(t)), wob=lambda t: .10 * sh(t), bx=lambda t: .10 * sh(t),
        lid=tr((420, .9), (434, .9), (437, 0), (454, 0), (456, 1), (458, 0)), lidlow=tr((420, .5), (434, .5), (437, 0)), open=tr((420, .3), (434, .3), (438, .5), (446, .75)), curc=tr((420, 1.0), (424, 1.0), (435, 0.0)), lx=tr((436, 0), (439, -.55), (442, -.5), (445, 0)), lz=tr((436, 0), (439, .62), (442, .6), (445, .02)), armL=tr((420, .15), (434, .15), (440, .3), (445, 1.12), (456, .95), (462, 1.05), (468, .98)), armR=tr((420, .15), (434, .15), (440, .85), (445, 1.12), (456, 1.05), (462, .95), (468, 1.02)), brow=tr((420, .1), (436, .6), (446, .8)))))
    return S


SH = None


def shot_at(f):
    global SH
    if SH is None: SH = shots()
    for s in SH:
        if s["a"] <= f < s["b"]: return s
    return SH[-1]


def params(f, s=None):
    """Toți parametrii lui Blup la cadrul f (poate fi și între cadre)."""
    s = s or shot_at(f); q = dict(BASE); q["curc"] = s.get("curc", 0.0)
    if "ride" in s: q["x"], q["y"], q["z"], q["rx"], rz = s["ride"](f); q["rz"] = rz
    for k, t in s["tr"].items(): q[k] = float(t(f)) + (q[k] if k == "rz" and "ride" in s else 0)
    if "vt" in s and s["a"] >= 84 and s["n"] != "inca": q["air"] = float(np.clip(1 - abs(f - s["a"] - 3) / 5.5, 0, 1)) if s["n"] != "curcubeu" else float(np.clip(1 - abs(f - 379) / 7, 0, 1))
    if "ride" in s: q["air"] = float(np.clip((f - s["dive"][0] + 1) / 3, 0, 1))
    if s["n"] == "saritura": q["air"] = float(np.clip((f - 329) / 3, 0, 1))
    if s["n"] == "numar": q["air"] = float(np.clip((f - 37) / 2, 0, 1))
    if "dive" in s and f > s["dive"][0]:
        a, b = s["dive"]; k = min(1, (f - a) / (b - a)); q["z"] = q["z"] * (1 - k) + (-1.75) * k; q["y"] = q["y"] * (1 - k) + PIT[1] * k; q["rx"] *= 1 - .8 * k
    return q


def jiggle(s):
    """Tremurul de jeleu: un arc care răspunde la accelerația corpului (turtire și aplecare)."""
    a, b = s["a"], s["b"]; sub = 4; dt = 1 / FPS / sub; T = np.arange(a, b, 1 / sub); P = [params(t, s) for t in T]; z = np.array([p["z"] for p in P]); x = np.array([p["x"] for p in P]); rz = np.array([p["rz"] for p in P])
    acc = lambda u: np.gradient(np.gradient(u, dt), dt); az, ax = np.clip(acc(z), -90, 90), np.clip(acc(x) + 1.2 * acc(rz) * .3, -90, 90); out = np.zeros((len(T), 2)); u = v = w = vv = 0.0
    for i in range(len(T)):
        v += (-900 * u - 13 * v - 1.15 * az[i]) * dt; u += v * dt; vv += (-620 * w - 11 * vv - .75 * ax[i]) * dt; w += vv * dt; out[i] = u, w
    return {a + i // sub: (float(np.clip(out[i][0], -.13, .13)), float(np.clip(out[i][1], -.16, .16))) for i in range(0, len(T), sub)}


# ---------------------------------------------------------------- fizica bilelor
def simulate():
    """Bile rigide într-o piscină rotundă (dinamică pe poziții). Blup le împinge cu forma lui adevărată."""
    from blup import sd_body
    rng = np.random.default_rng(5); r = (PR - RB) * np.sqrt(rng.uniform(size=N)); a = rng.uniform(0, 2 * math.pi, N); p = np.stack([PIT[0] + r * np.cos(a), PIT[1] + r * np.sin(a), rng.uniform(-.3, 4.2, N)], 1); v = np.zeros_like(p); FL = -.62; sub = 6; dt = 1 / FPS / sub; g = 17.0; R0 = PR + .24

    def coll(q, b0, k):
        """Blup ca obstacol: b0 = (x,y,z,rx,rz,sz)."""
        x, y, z, rx, rz, sz = b0; c = np.array([x, y, z]); near = np.linalg.norm(q - c - [0, 0, .9], axis=1) < 2.4
        if not near.any(): return
        Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]]); Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]]); M = Rx @ Rz; kk = 1 / math.sqrt(sz); sc = np.array([kk, kk, sz]); u = ((q[near] - c) @ M) / sc
        d = lambda w: sd_body(w[:, 0], w[:, 1], w[:, 2]) * min(kk, sz); d0 = d(u); hit = d0 < RB
        if not hit.any(): return
        e = .02; w = u[hit]; n = np.stack([d(w + np.eye(3)[i] * e) - d(w - np.eye(3)[i] * e) for i in range(3)], 1) / sc; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; ix = np.where(near)[0][hit]; q[ix] += (n @ M.T) * np.minimum(RB - d0[hit], .16)[:, None] * k

    def step(p, v, b0):
        v[:, 2] -= g * dt; q = p + v * dt
        for it in range(4):
            pr = cKDTree(q).query_pairs(2 * RB, output_type="ndarray")
            if len(pr): e = q[pr[:, 0]] - q[pr[:, 1]]; L = np.linalg.norm(e, axis=1) + 1e-9; c = (e / L[:, None]) * ((2 * RB - L) * .48)[:, None]; np.add.at(q, pr[:, 0], c); np.add.at(q, pr[:, 1], -c)
            if b0 is not None: coll(q, b0, 1.0)
            dx, dy = q[:, 0] - PIT[0], q[:, 1] - PIT[1]; rr = np.sqrt(dx * dx + dy * dy) + 1e-9; ins = rr < R0; q[ins, 2] = np.maximum(q[ins, 2], FL + RB); q[~ins, 2] = np.maximum(q[~ins, 2], RB)
            lo = ins & (q[:, 2] < .34) & (rr > PR - RB); f = (PR - RB) / rr[lo]; q[lo, 0] = PIT[0] + dx[lo] * f; q[lo, 1] = PIT[1] + dy[lo] * f
            # marginea moale: un colac înalt
            dr, dz = rr - R0, (q[:, 2] - .36) / 1.7; t = np.sqrt(dr * dr + dz * dz) + 1e-9; h = (t < .27 + RB) & (q[:, 2] > .30); k = (.27 + RB - t[h]); q[h, 0] += dx[h] / rr[h] * dr[h] / t[h] * k; q[h, 1] += dy[h] / rr[h] * dr[h] / t[h] * k; q[h, 2] += dz[h] / t[h] * k
            sl = (np.abs(q[:, 0]) < 1.55) & (q[:, 1] > -.62) & (q[:, 2] > .78) & (q[:, 2] < 3.0) & (q[:, 1] < .6); q[sl, 1] = np.minimum(q[sl, 1], -.62)  # capătul toboganului
        v = (q - p) / dt; sp = np.linalg.norm(v, axis=1); mx = 9.5; f = np.where(sp > mx, mx / (sp + 1e-9), 1); v = v * f[:, None] * .9975; rest = sp < .9; v[rest] *= .90; return q, v
    for _ in range(int(3.2 * FPS * sub)): p, v = step(p, v, None)
    p0 = p.copy(); out = np.zeros((468, N, 3), np.float32); vel = np.zeros_like(out)
    turn = {40: 0.0, 132: 2.1, 228: 4.0, 324: 5.2}  # fiecare rundă pornește din altă așezare a acelorași bile
    for f in range(468):
        if f == 0 or f in turn:
            t = turn.get(f, 0.0); c, s_ = math.cos(t), math.sin(t); d = p0 - [*PIT, 0]; p = np.stack([PIT[0] + d[:, 0] * c - d[:, 1] * s_, PIT[1] + d[:, 0] * s_ + d[:, 1] * c, d[:, 2]], 1); v = np.zeros_like(p)
        if f == 156:  # la „doar ochii” tăietura sare 0,8 s: bilele s-au așezat, ca ochii să se vadă clar
            q = params(f); b0 = (q["x"], q["y"], q["z"], q["rx"], q["rz"], q["sz"])
            for _ in range(19 * sub): p, v = step(p, v, b0)
        out[f] = p; s = shot_at(f); vel[f] = v
        if f in (372,): v[:, 2] += 3.0 * np.exp(-((p[:, 0] - PIT[0]) ** 2 + (p[:, 1] - PIT[1]) ** 2) / 2.5) + rng.uniform(0, 1.6, N)
        for j in range(sub):
            q = params(f + (j + 1) / sub, s); b0 = (q["x"], q["y"], q["z"], q["rx"], q["rz"], q["sz"])
            p, v = step(p, v, b0 if f >= 40 else None)
    return dict(p=out, v=vel)


# ---------------------------------------------------------------- gura care vorbește
VIS = {"X": (.10, .92, 0), "MBP": (.02, .95, 0), "AI": (.92, 1.0, 0), "E": (.55, 1.12, 0), "O": (.80, .9, .85), "U": (.42, .8, 1.0), "L": (.42, 1.0, 0), "FV": (.14, 1.0, 0), "CDGKNRSTXYZ": (.32, 1.02, 0), "WQ": (.35, .8, 1.0)}


def spune(out, tk, f0, t0=0.0, t1=9e9):
    """Pune în „out” formele gurii pentru o replică pornită la cadrul f0: (deschidere, lățime, rotunjire, cât de tare)."""
    vs = [x for x in tk["visemes"]]
    for f in range(int(f0) - 1, int(f0 + (min(t1, tk["duration"]) - t0) * FPS) + 2):
        t = t0 + (f - f0) / FPS; acc = np.zeros(3); w = 0
        for o, k in ((-.035, .25), (0, .5), (.035, .25)):
            cur = "X"
            for x in vs:
                if x["t"] <= t + o: cur = x["v"]
            acc += k * np.array(VIS.get(cur, (.35, 1, 0))); w += k
        i = int(np.clip(t * 30, 0, len(tk["amp"]) - 1)); am = tk["amp"][i] if 0 <= t < tk["duration"] else 0; o, wd, rd = acc / w; k = float(np.clip(min(t - t0 + 1.5 / FPS, min(t1, tk["duration"]) - t + 1.5 / FPS) * FPS / 2.5, 0, 1)); out[f] = (float(o * (.45 + .65 * am) + .02), float(wd), float(rd), k)


VOCI = ("culori",)  # seturile de replici ale filmului (remotion/public/kids/v/{lang}/*.json)


def talk(tracks):
    """Pentru fiecare cadru în care Blup spune ceva: (deschidere, lățime, rotunjire), din formele gurii ale vocii."""
    out = {}
    if "count" in tracks:
        c = tracks["count"]; W = c["words"]
        for i, w in enumerate(W[:3]): spune(out, c, i * 12 + 1, max(0, w["start"] - .04), (W[i + 1]["start"] - .02) if i < 2 else c["duration"])
    for s in shots():
        if s.get("vorba") in tracks: spune(out, tracks[s["vorba"]], s["vt"])
    return out


# ---------------------------------------------------------------- scena
class Scene:
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import bpy, blup as B, lume as L
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.bpy = B, L, bpy; s.sc = sc = bpy.context.scene; L.build(sc, full, dens); s.b = B.Blup(sc.collection); L.setup(sc, w, h, spp, look); s.key = L.key(sc, sc.collection, [o for o in s.b.parts.values()] + s.b.eyes); s.jig = {}; s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .18
        s.bm = {k: L.mat("bila_" + k, c, .24, .9, .22, .06) for k, c in {"rosu": (.80, .006, .010), "galben": (1.0, .66, .012), "albastru": (.006, .17, .92), "verde": (.03, .50, .05), "mov": (.30, .05, .78), "portocaliu": (1.0, .19, .006), "roz": (1.0, .10, .30)}.items()}
        me = L.ball_mesh("bila", RB, None, 32); me.materials.append(s.bm["rosu"]); s.balls = []
        for i in range(N): o = L.obj(sc.collection, "bila", me); o.material_slots[0].link = "OBJECT"; s.balls.append(o)
        s.mb = L.obj(sc.collection, "bila_gura", me); s.mb.material_slots[0].link = "OBJECT"; s.mb.material_slots[0].material = s.bm["albastru"]; s.setcol = None; from mathutils import Matrix, Euler, Vector; s.M, s.E, s.V = Matrix, Euler, Vector

    def rot(s, q): return s.M.Translation((q["x"], q["y"], q["z"])) @ s.M.Rotation(q["rx"], 4, "X") @ s.M.Rotation(q["ry"], 4, "Y") @ s.M.Rotation(q["rz"], 4, "Z")

    def frame(s, f, balls, say=None, h=.02):
        sh = shot_at(f); q = params(f, sh); n = sh["n"]
        if n not in s.jig: s.jig[n] = jiggle(sh)
        js, jb = s.jig[n].get(f, (0, 0)); o, wd, rd = q["open"], q["width"], q["round"]
        if say and f in say:
            vo, vw, vr, k = say[f]; o, wd, rd = o + (vo - o) * k, wd + (vw - wd) * k, rd + (vr - rd) * k
        p = s.B.Pose(open=float(np.clip(o, 0, 1.2)), width=wd, smile=q["smile"], round=rd, lid=float(np.clip(q["lid"], 0, 1)), lidlow=q["lidlow"], happy=q["happy"], look=(q["lx"], q["lz"]), pupil=q["pupil"], brow=q["brow"], tilt=q["tilt"], blush=q["blush"], armL=q["armL"], armR=q["armR"], armF=(q["fL"], q["fR"]),
                     sz=q["sz"] * (1 + js), bend=(q["bx"] + jb, q["by"]), wob=q["wob"], wph=f * .9, bulge=q["bulge"], air=q["air"]); s.b.pose(p, h); s.b.colour(sh["col"], q["curc"]); r = s.b.root; r.rotation_mode = "XYZ"
        M = s.rot(q); r.rotation_mode = "ZYX"
        for d in (-.25, .25, 0):  # poziția înainte și după, pentru neclaritatea de mișcare
            k = params(min(max(f + d, sh["a"]), sh["b"] - 1e-3), sh); r.location = (k["x"], k["y"], k["z"]); r.rotation_euler = (k["rx"], k["ry"], k["rz"])
            if s.blur: r.keyframe_insert("location", frame=f + d); r.keyframe_insert("rotation_euler", frame=f + d)
        if s.setcol != sh["bile"]:
            K = ["rosu", "galben", "albastru", "verde", "mov", "portocaliu"]
            for i, b in enumerate(s.balls): b.material_slots[0].material = s.bm[K[i % 6] if sh["bile"] == "toate" else sh["bile"]]
            s.setcol = sh["bile"]
        P, U = balls["p"][f], balls["v"][f] * (.25 / FPS)
        for b, x, u in zip(s.balls, P, U):
            if s.blur and abs(u[0]) + abs(u[1]) + abs(u[2]) > .004:
                for d, y in ((-.25, x - u), (.25, x + u)): b.location = y; b.keyframe_insert("location", frame=f + d)
            elif b.animation_data: b.animation_data_clear()
            b.location = x
        s.mb.location = (0, 0, -9)
        if "gura_bila" in sh:  # bila din gură, apoi zboară spre noi
            f0, v = sh["gura_bila"]; m = s.rot(params(min(f, f0), sh)) @ s.V((0, -1.0 * self_k(p), .80 * p.sz)); t = max(0, f - f0) / FPS; s.mb.location = m + s.V((-.55 * t * v * .3, -v * t, 3.6 * t - 8.5 * t * t))
        loc, tgt, lens = sh["cam"](f); s.L.camera(s.sc, loc, tgt, lens, sh["foc"](f), sh["fst"]); c = M @ s.V((0, -.6, 1.1)); s.L.aim(s.key, c + s.V((-1.8, -4.5, 2.2)), c); s.sc.frame_set(f)

    def render(s, path): s.L.altfel(s.sc); s.sc.render.filepath = str(path); s.bpy.ops.render.render(write_still=True)


def self_k(p): return 1 / math.sqrt(p.sz)


def frames(spec):
    """„0:468:20+3” = din 20 în 20, pornind de la 3; „5,9,12” = cadrele date."""
    if ":" in spec: a, b, c = spec.split(":"); st, off = (int(x) for x in c.split("+")) if "+" in c else (int(c), 0); return list(range(int(a) + off, int(b), st))
    return [int(x) for x in spec.split(",") if x]


if __name__ == "__main__":
    if sys.argv[1] == "sim":
        t = time.time(); np.savez_compressed(sys.argv[2], **simulate()); print("bilele:", round(time.time() - t, 1), "s")
    else:
        ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=16); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--simplu", action="store_true"); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
        B_ = dict(np.load(A.sim)); out = Path(A.out); out.mkdir(parents=True, exist_ok=True); say = talk(json.loads((Path(A.voci) / A.lang / "culori.json").read_text())) if A.lang != "x" else None; S_ = Scene(A.w, A.h, A.spp, A.dens, not A.simplu, blur=not A.clar)
        for f in frames(A.cadre):
            p = out / f"{A.lang}_{f:04d}.png"
            if p.exists(): continue
            t = time.time(); S_.frame(f, B_, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
