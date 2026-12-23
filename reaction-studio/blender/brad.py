"""„Când îl lași pe cel mic să împodobească bradul”: Blup agață toate globurile pe aceeași creangă, pune steaua, zice „Gata!”…
Creanga scârțâie, globurile alunecă spre vârf și ZBANG: zboară toate și îi cad în cap. Acum el e bradul.
18,5 s la 24 cadre/s, pe tact de 120 bătăi (12 cadre). Gluma se înțelege fără cuvinte; doar „Gata!”, „Opa…” și „Ta-daa!”
se randează separat pentru română și engleză.

  python brad.py cadre - DIR 0:444:20+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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

FINAL = 444
VOCI = ("brad",)
SAY = {"gata": 175, "opa": 234, "tada": 409}
AGAT = (12, 24, 36, 60, 72, 84)  # cadrele în care mai agață câte un glob; trei sunt deja pe creangă de la început
STEA, ZBANG, PLOP, GHIR, STEA2, LUM = 156, 253, (312, 318, 312, 324, 330, 336, 342, 348, 354), 360, 372, 408
NOU = dict(BASE, cheek=0.0, gat=0.0, k=1.0)
# globurile: raza, culoarea, modelul, locul pe creangă (u de la trunchi la vârf, lateral), locul pe corpul lui Blup (x, z)
GLOBURI = [(.215, "auriu", "simplu", .90, .02, "stanga"), (.190, "turcoaz", "buline", .74, -.12, (.62, .33)), (.215, "rosu", "simplu", .80, .16, "dreapta"), (.200, "alb", "dungi", .66, .10, (-.64, .36)),
           (.180, "mov", "simplu", .965, -.06, (-.52, 1.70)), (.210, "albastru", "dungi", .60, -.15, (.02, .20)), (.190, "portocaliu", "simplu", .86, -.21, (.54, 1.69)), (.200, "rosu", "buline", .70, .26, (.95, .42)), (.180, "auriu", "buline", .60, .20, (-.97, .46))]
LADITA = (-1.62, -1.62)
LUNG, PITCH, Z0, AZ = 2.50, .30, 1.62, math.atan2(-.66, -.75)  # creanga cea mare


def lin(t, a, b, x, y): k = float(np.clip((t - a) / (b - a), 0, 1)); k = k * k * (3 - 2 * k); return x + (y - x) * k


def arc(t, k=.16, w=.70): return 0.0 if t < 0 else 1 - math.exp(-k * t) * math.cos(w * t)


# ---------------------------------------------------------------- creanga și bradul
def incarcat(f):
    """Cât de grea e creanga: 0 = goală, 1 = toate globurile."""
    return .30 + .70 * sum(arc(f - a) for a in AGAT) / 6


def indoit(f):
    """Unghiul cu care se îndoaie creanga între trunchi și vârf."""
    if f < ZBANG: return -1.62 * incarcat(f) - .035 * math.sin(f * 2.4) * float(np.clip((f - 200) / 40, 0, 1)) - .10 * float(np.clip((f - 205) / 45, 0, 1))
    t = f - ZBANG; return -1.75 * math.exp(-.075 * t) * math.cos(.60 * t)


def aluneca(f):
    """Globurile lunecă spre vârf, în trei smucituri."""
    return sum(d * float(np.clip((f - a) / 3, 0, 1)) for a, d in ((207, .035), (214, .045), (221, .05), (243, .03), (249, .06)))


def aplecat(f):
    """Bradul se lasă spre creanga grea, apoi se scutură. Unghiuri (rx, ry) în radiani."""
    if f < ZBANG: k = incarcat(f) + .5 * arc(f - STEA, .10, .55) * (f >= STEA); return D(1.9) * k, D(-2.5) * k
    t = f - ZBANG; k = 1.5 * math.exp(-.07 * t) * math.cos(.52 * t); return D(1.9) * k, D(-2.5) * k


def ax(f, n=48):
    """Linia crengii în planul ei: distanța de trunchi, înălțimea, panta."""
    u = np.linspace(0, 1, n); p = PITCH + indoit(f) * u ** 1.15; ds = LUNG / (n - 1); x = np.concatenate([[0], np.cumsum((np.cos(p[1:]) + np.cos(p[:-1])) / 2 * ds)]); z = np.concatenate([[0], np.cumsum((np.sin(p[1:]) + np.sin(p[:-1])) / 2 * ds)]); return u, x, z, p


def din_brad(P, f):
    """Din reperul crengii (x de-a lungul ei, y lateral, z sus) în lume, cu bradul aplecat."""
    P = np.atleast_2d(P); c, s = math.cos(AZ), math.sin(AZ); Q = np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2] + Z0], 1); return Q @ rotbrad(f).T + np.array([*BRAD, 0.0])


def rotbrad(f):
    a, b = aplecat(f); ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b); return np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])


BRAD = (2.0, .95)


def ciorchine(f):
    """Unde stau globurile pe creangă: cârligul și centrul fiecăruia. Se împing unele pe altele, ca un ciorchine."""
    u, x, z, _ = ax(f); al = aluneca(f); H, R = [], []; pe = [i for i in range(len(GLOBURI)) if i in (0, 1, 8) or f >= AGAT[i - 2]]
    for i, (r, _, _, q, lat, _) in enumerate(GLOBURI):
        q = min(q + al * (1.25 - .3 * q), .985 + .002 * i); H.append((np.interp(q, u, x), lat * (1 - .55 * max(0, q - .8) / .2), np.interp(q, u, z) + .01)); R.append(r)
    H = din_brad(np.array(H), f); R = np.array(R); C = H - np.array([0, 0, 1.0]) * 1.36 * R[:, None]
    for i in range(len(R)):  # legănatul de după fiecare glob nou
        a = sum((.42 if AGAT.index(q) + 2 == i else .16) * math.exp(-.11 * (f - q)) * math.sin(.62 * (f - q) + i) for q in AGAT if q <= f and i in pe) + .10 * math.sin(f * 2.1 + i * 2) * float(np.clip((f - 203) / 40, 0, 1)); C[i] += np.array([a, -.25 * a, 0]) * R[i] * 1.3
    for _ in range(160):
        for i in pe:
            o = [j for j in pe if j != i]; d = C[i] - C[o]; L = np.linalg.norm(d, axis=1); h = L < R[i] + R[o]
            if h.any(): C[i] += (d[h] / L[h][:, None] * ((R[i] + R[o][h] - L[h]) * .5)[:, None]).sum(0) * np.array([1, 1, .6])
            C[i, 2] = max(C[i, 2], R[i] + .05); e = C[i] - H[i]; C[i] = H[i] + e / np.linalg.norm(e) * 1.36 * R[i]
    return H, C


# ---------------------------------------------------------------- planurile
def tot(*d):
    o = {}
    for x in d: o.update(x)
    return o


def agata(T, first=False):
    """Bandă rulantă, câte un glob pe bătaie: stânga ia din lădiță, dreapta agață; corpul se leagănă de la una la alta."""
    K = {k: [] for k in ("armR", "fR", "armL", "fL", "sz", "rz", "lx", "lz", "rx", "bx")}
    for i, t in enumerate(T):
        if not (first and i == 0):
            for k, v in dict(armL=.04, fL=1.0, sz=.87, rz=D(-11), lx=-.48, lz=-.50, rx=D(6), bx=-.12).items(): K[k].append((t - 7, v))
            for k, v in dict(armL=.40, fL=.95, armR=.30, fR=.95).items(): K[k].append((t - 4, v))
        for k, v in dict(armR=1.0, fR=.45, armL=.30, fL=.4, sz=1.11, rz=D(15), lx=.62, lz=.10 - .07 * i, rx=D(-4), bx=.16).items(): K[k].append((t - 1, v))
        for k, v in dict(armR=.90, fR=.35, sz=.97, rz=D(12), lx=.56, lz=.02 - .07 * i, rx=D(-2), bx=.10).items(): K[k].append((t + 2, v))
    return K


def shots():
    """Planurile: cadre, camera, poziția și expresia lui Blup. Cheile sunt în cadre absolute."""
    S = []
    # 1. Agață glob după glob, pe aceeași creangă
    K = agata(AGAT[:3], True)
    for k, v in dict(armR=.80, fR=.70, armL=.30, fL=0, sz=1.02, rz=D(4), lx=.52, lz=-.02, rx=D(-2), bx=.02).items(): K[k] = [(0, v), (5, v)] + K[k]
    for k, v in dict(armR=.35, fR=0, armL=.35, fL=0, sz=1.0, rz=D(-4), lx=0, lz=0, rx=0, bx=0).items(): K[k] += [(45, v)]
    S.append(dict(n="agata1", a=0, b=48, cam=lambda t: ((-.22, -9.7 + .012 * t, 1.95), (-.22, 0, 2.05), 44), foc=lambda t: (0, -1.2, 1.2), fst=2.6, tr=tot({k: tr(*v) for k, v in K.items()}, dict(
        x=tr((0, -.78)), y=tr((0, -.55)), open=tr((0, .55), (8, .35), (12, .75), (18, .4), (24, .75), (30, .4), (36, .8), (44, .85)), brow=tr((0, .7), (12, .9), (18, .5), (24, .9), (30, .5), (36, .95), (46, .8)), happy=tr((36, 0), (41, 0), (43, 1), (48, 1)),
        lid=tr((0, 0), (15, 0), (17, 1), (19, 0)), smile=tr((0, 1.1)), cheek=tr((36, 0), (43, .25))))))
    # 2. Încă trei; creanga ajunge aproape de podea
    K = agata(AGAT[3:])
    for k, v in dict(armR=.30, fR=0, armL=.30, fL=0, sz=.98, rz=D(6), lx=.5, lz=-.3, rx=0, bx=.02).items(): K[k] = [(48, v)] + K[k] + [(94, v)]
    S.append(dict(n="agata2", a=48, b=102, cam=lambda t: ((lin(t, 48, 102, .40, .15), lin(t, 48, 102, -8.6, -8.3), .85), (-.22, -.3, 1.56), 46), foc=lambda t: (.3, -1.2, 1.0), fst=2.4, tr=tot({k: tr(*v) for k, v in K.items()}, dict(
        x=tr((48, -.78)), y=tr((48, -.55)), open=tr((48, .5), (55, .3), (60, .7), (66, .3), (72, .7), (78, .3), (84, .8), (92, .5), (98, .9)), brow=tr((48, .6), (60, .95), (66, .5), (72, .95), (78, .5), (84, 1.0), (94, .3), (100, .9)), lidlow=tr((86, 0), (91, .5), (97, .5), (100, 0)),
        lid=tr((48, 0), (64, 0), (66, 1), (68, 0)), smile=tr((48, 1.1))))))
    # 3. Steaua: sare ca o minge, tot mai sus, pe fiecare notă; la a patra săritură rămâne în aer, dă din mâini, o pune și cade
    fl = lambda t, m: m + .20 * math.sin((t - 149) * 1.9)  # bate din mână ca din aripă
    S.append(dict(n="stea", a=102, b=168, cam=lambda t: ((.78, lin(t, 102, 150, -10.3, -10.9), lin(t, 102, 150, 2.75, 3.05)), (.78, 0, lin(t, 102, 150, 2.85, 3.18)), 42), foc=lambda t: (.2, -1.2, 1.2 + sus(t)), fst=3.2, tr=dict(
        z=sus, x=lambda t: .32 + lin(t, 144, 152, 0, .42) - lin(t, 160, 166, 0, .36), y=tr((102, -.75)),
        sz=tr((102, 1.0), (106, .76), (107.6, .74), (109.2, 1.13), (112, 1.0), (115.5, 1.06), (117.4, .74), (119.4, .76), (121.2, 1.14), (124.3, 1.0), (128, 1.06), (129.9, .72), (131.4, .73), (133.2, 1.15), (136.5, 1.0), (140.5, 1.06), (142.2, .64), (143.6, .63), (145.6, 1.16), (150, 1.0), (152.5, .95), (156, 1.02), (160, .97), (163, 1.09), (165.8, 1.05), (167.2, .60), (168, .63)),
        armR=lambda t: float(AR(t)) if t < 157 else fl(t, .82) * (1 - lin(t, 159.5, 161, 0, 1)) + 1.05 * lin(t, 159.5, 161, 0, 1), armL=lambda t: float(AL(t)) if t < 148 else fl(t, .82) * (1 - lin(t, 159.5, 161, 0, 1)) + 1.05 * lin(t, 159.5, 161, 0, 1),
        fR=tr((102, .3), (150, .1), (156, .3), (160, 0)), fL=tr((102, .2), (150, 0)),
        open=tr((102, .5), (106, .12), (110, .85), (115, .6), (118, .12), (122, .9), (127, .6), (130, .10), (134, 1.0), (139, .7), (142, .08), (146, 1.1), (152, .45), (156, .8), (159.5, .8), (161, .35), (163, 1.15), (166, .9)), round=tr((102, 0), (106, .4), (110, .1), (118, .4), (122, .1), (130, .4), (134, .1), (142, .5), (146, .1), (159.5, 0), (161, .8), (166, .8)), smile=tr((102, 1.0), (106, .1), (110, 1.1), (118, .1), (122, 1.1), (130, .1), (134, 1.1), (142, 0), (146, 1.1), (159.5, 1.2), (161, -.1)),
        lx=tr((102, .32), (145, .45), (152, .52), (156, .50), (157.5, 0), (168, 0)), lz=tr((102, .50), (120, .62), (138, .62), (146, .30), (152, .05), (156, .05), (157.5, .02), (159.8, .02), (161, -.62)), brow=tr((102, .6), (106, .25), (110, 1.0), (118, .25), (122, 1.0), (130, .2), (134, 1.0), (142, .0), (146, 1.1), (156, .9), (159.5, .8), (161, 1.3)),
        rz=tr((102, D(4)), (108, D(6)), (120, D(3)), (132, D(7)), (144, D(4)), (150, D(9)), (156, D(9)), (158, D(1)), (161, 0), (165, D(-7)), (168, 0)), pupil=tr((102, 1.0), (147, 1.08), (159.8, 1.08), (161, .74)))))
    # 4. „Gata!”
    S.append(dict(n="gata", a=168, b=204, cam=lambda t: ((-.20, lin(t, 168, 204, -9.3, -8.9), 1.50), (-.20, 0, 1.56), 44), foc=lambda t: (-.4, -1.2, 1.2), fst=2.4, tr=dict(
        x=tr((168, -.74)), y=tr((168, -.55)), sz=tr((168, .80), (171, 1.14), (174, .94), (178, 1.05), (183, .98), (189, 1.0)), armL=tr((168, .4), (174, .96), (182, .86), (190, .55), (196, .12)), armR=tr((168, .4), (174, .96), (182, .86), (190, .55), (196, .12)), fL=tr((186, 0), (196, .25)), fR=tr((186, 0), (196, .25)),
        open=tr((168, .4), (174, .9), (186, .9), (196, .45)), happy=tr((168, 0), (184, 0), (186, 1), (199, 1), (201, 0)), brow=tr((168, .9), (174, 1.0), (190, .6)), smile=tr((168, 1.2)), rz=tr((168, D(6)), (174, D(-6)), (182, D(6)), (190, D(-3)), (198, 0)), cheek=tr((180, 0), (187, .3), (200, .2)))))
    # 5. Creanga scârțâie; globurile lunecă
    S.append(dict(n="scartaie", a=204, b=228, cam=lambda t: (tuple(CC() + np.array([lin(t, 204, 228, -.55, -.35), lin(t, 204, 228, -4.4, -4.0), .45])), tuple(CC() + np.array([0, 0, .16])), 46), foc=lambda t: tuple(CC() + np.array([0, -.2, 0])), fst=1.8, tr=dict(x=tr((204, -1.12)), y=tr((204, .15)), happy=tr((204, 1), (214, 1), (217, 0)), lx=tr((214, 0), (220, .6)), lz=tr((214, 0), (220, -.35)), open=tr((204, .5), (216, .4), (221, .12)), brow=tr((204, .5), (216, .6), (222, 1.0)), armL=tr((204, .1)), armR=tr((204, .1)))))
    # 6. Se uită la noi, apoi la creangă: „Opa…”
    S.append(dict(n="opa", a=228, b=252, cam=lambda t: ((-.50, lin(t, 228, 252, -5.6, -5.2), 1.35), (-.54, 0, 1.48), 44), foc=lambda t: (-.6, -1.4, 1.2), fst=2.0, tr=dict(
        x=tr((228, -.74)), y=tr((228, -.55)), open=tr((228, .35), (233, .08), (244, .3), (249, .10)), width=tr((228, 1.0), (233, .8), (246, 1.15)), smile=tr((228, 1.0), (233, .1), (246, -.5)), round=tr((230, 0), (234, .5), (244, .3), (248, 0)), lx=tr((228, 0), (231, 0), (235, .62), (243, .60), (246, 0), (252, 0)), lz=tr((228, 0), (231, 0), (235, -.22), (243, -.2), (246, .02)), brow=tr((228, .4), (232, 1.05), (244, 1.0), (249, .7)), tilt=tr((240, 0), (247, -1.0)),
        pupil=tr((228, 1.0), (234, .82), (250, .78)), rz=tr((228, 0), (235, D(8)), (243, D(7)), (247, 0)), sz=tr((228, 1.0), (234, 1.05), (243, 1.03), (250, .93)), armL=tr((228, .1), (236, .2), (248, .12)), armR=tr((228, .1), (236, .2), (248, .12)), fL=tr((228, .25), (246, .5)), fR=tr((228, .25), (246, .5)), lid=tr((228, 0), (238, 0), (240, 1), (242, 0)))))
    # 7. ZBANG
    S.append(dict(n="zbang", a=252, b=276, cam=lambda t: ((.55 + zg(t), -10.6, 2.7 + zg(t + 1.7)), (.55 + zg(t) * .6, 0, 2.95), 42), foc=lambda t: (0, -1.0, 1.4), fst=3.6, tr=dict(
        x=tr((252, -.74), (255, -.82), (262, -.88)), y=tr((252, -.55)), z=tr((252, 0), (253, 0), (258, .55), (263, 0)), sz=tr((252, .92), (254, .70), (257, 1.24), (263, .74), (267, 1.10), (271, .97), (276, 1.0)), open=tr((252, .1), (254, 1.3), (264, 1.1), (270, .5), (276, .6)), round=tr((252, 0), (254, .8), (276, .9)), brow=tr((252, .7), (254, 1.3)), pupil=tr((252, .78), (254, .62), (276, .72)),
        armL=tr((252, .12), (255, 1.18), (264, .9), (272, .45)), armR=tr((252, .12), (255, 1.18), (264, .9), (272, .45)), lx=tr((252, .2), (256, .35), (266, .2)), lz=tr((252, 0), (256, .3), (264, .62)), rx=tr((252, 0), (264, D(-4)), (274, D(-14))), rz=tr((252, D(5)), (262, D(8))))))
    # 8. De sus: globurile urcă spre noi, se opresc o clipă, apoi pornesc în jos
    S.append(dict(n="desus", a=276, b=312, cam=lambda t: ((-.45, -4.7, lin(t, 276, 312, 7.5, 7.9)), (-.50, .28, 1.0), 40), foc=lambda t: (-.5, -1.4, 1.5), fst=5.6, tr=dict(
        x=tr((276, -.5)), y=tr((276, -.35)), rx=tr((276, D(-34)), (296, D(-38)), (306, D(-30))), sz=tr((276, 1.05), (290, 1.08), (300, 1.0), (306, .84), (312, .74)), open=tr((276, .7), (296, .8), (301, .5), (305, .12)), round=tr((276, .9), (298, .9), (303, 0)), smile=tr((296, .8), (304, -.4)), brow=tr((276, 1.1), (300, 1.2), (306, .2)), pupil=tr((276, .75), (294, .70)), lz=tr((276, .30)), lx=lambda t: .30 * math.sin((t - 276) * .30) if t < 300 else 0.0, happy=tr((276, 0), (302, 0), (305, 1)),
        armL=tr((276, .55), (300, .7), (306, 1.12)), armR=tr((276, .55), (300, .7), (306, 1.12)), fL=tr((300, 0), (306, .5)), fR=tr((300, 0), (306, .5)))))
    # 9. Plop, plop, plop: i se lipesc toate, apoi luminițele și steaua
    bz = lambda t: 1.0 - sum(.12 * math.exp(-.42 * (t - p)) * math.cos(.95 * (t - p)) for p in PLOP if t >= p) - (.10 * math.exp(-.25 * (t - GHIR)) * math.cos(.9 * (t - GHIR)) if t >= GHIR else 0) - (.22 * math.exp(-.20 * (t - STEA2)) * math.cos(.75 * (t - STEA2)) if t >= STEA2 else 0)
    cl = lambda t: sum((1 if i % 2 else -1) * D(7) * math.exp(-.25 * (t - p)) * math.sin(.8 * (t - p) + .6) for i, p in enumerate(PLOP) if t >= p)
    S.append(dict(n="plop", a=312, b=384, cam=lambda t: ((-.05, lin(t, 312, 384, -9.2, -8.7), 1.85), (-.05, 0, 2.05), 44), foc=lambda t: (-.35, -1.2, 1.2), fst=2.8, tr=dict(
        x=tr((312, -.42)), y=tr((312, -.55)), sz=bz, ry=cl, bx=lambda t: .6 * cl(t), happy=tr((312, 1), (376, 1), (379, 0)), open=lambda t: .10 + .45 * sum(math.exp(-((t - p - 1.5) / 1.6) ** 2) for p in (*PLOP[::2], GHIR, STEA2)), smile=tr((312, -.3), (376, 0), (382, .4)), brow=lambda t: .15 + .8 * math.exp(-((t - STEA2 - 1) / 2) ** 2) + lin(t, 377, 381, 0, .8), tilt=tr((312, -.7), (376, -.5), (381, 0)), cheek=tr((312, .3), (378, 0)),
        lx=tr((376, 0)), lz=tr((376, .0), (382, .55)), pupil=tr((376, .8), (384, 1.0)), armL=tr((306, .85), (312, .80), (314, .46), (318, .58), (340, .54), (358, .56), (372, .54), (374, .38), (384, .46)), armR=tr((306, .85), (312, .80), (314, .46), (318, .58), (340, .54), (358, .56), (372, .54), (374, .38), (384, .46)), fL=tr((312, .5), (358, 0)), fR=tr((312, .5), (358, 0)))))
    # 10. Se uită la el însuși… se aprind luminițele: „Ta-daa!”
    S.append(dict(n="tada", a=384, b=444, cam=lambda t: ((-.40, lin(t, 384, 404, -7.4, -7.2) - lin(t, 405, 413, 0, .95) + lin(t, 414, 444, 0, .25), 1.62), (-.40, 0, 1.96), 44), foc=lambda t: (-.42, -1.3, 1.2), fst=2.4, tr=dict(
        x=tr((384, -.42)), y=tr((384, -.55)), sz=lambda t: 1.0 + (.0 if t < 405 else -.16 * math.exp(-.28 * (t - 405)) * math.cos(.7 * (t - 405))) + (.02 * math.sin((t - 420) / 6 * math.pi) if t > 420 else 0), open=tr((384, .12), (396, .14), (404, .15), (408, .8), (430, .85)), round=tr((384, .4), (396, .4), (403, 0)), smile=tr((384, .4), (398, .5), (405, 1.2)), lx=tr((384, 0), (386, -.62), (391, -.60), (394, .62), (399, .60), (402, 0)), lz=tr((384, .5), (386, -.25), (391, -.35), (394, -.25), (399, -.30), (402, 0)),
        brow=tr((384, .9), (391, .6), (399, .9), (404, .5), (408, 1.1), (430, .9)), rz=tr((384, 0), (387, D(-9)), (391, D(-8)), (395, D(9)), (399, D(8)), (403, 0), (420, D(-5)), (432, D(5)), (444, 0)), armL=tr((384, .46), (400, .48), (404, .30), (409, .98), (420, .82), (426, .92), (432, .80), (438, .92), (444, .80)), armR=tr((384, .46), (400, .48), (404, .30), (409, .98), (420, .82), (426, .92), (432, .80), (438, .92), (444, .80)), happy=tr((384, 0), (424, 0), (426, 1), (444, 1)), lid=tr((384, 0), (391, 0), (393, 1), (394.5, 0), (400, 0), (402, 1), (404, 0)), pupil=tr((384, 1.0), (406, 1.12)), cheek=tr((424, 0), (427, .25)))))
    return S


def plutire(t, T):
    """Planul de sus: urcă spre cameră, rămâne o clipă în aer, apoi cade înapoi peste el. 1 = sus de tot, 0 = pe Blup."""
    return 1 - (t / .46) ** 2 if t < 0 else 1 - (t / T) ** 2


def CC():
    """Mijlocul ciorchinelui, pentru planul de aproape."""
    global _CC
    if _CC is None: _CC = ciorchine(216)[1].mean(0)
    return _CC


_CC = None


def sus(t):
    """Săriturile spre vârful bradului: trei mici, tot mai înalte, apoi una mare, cu o clipă de plutire."""
    for a, b, h in ((108, 116, .55), (120, 128.5, 1.05), (132, 141, 1.60)):
        if a <= t < b: u = (t - a) / (b - a); return 4 * h * u * (1 - u)
    if 144 <= t < 160.5: u = min(1.0, (t - 144) / 8); return 2.86 * (1 - (1 - u) ** 2) + .07 * math.sin((t - 152) * .95) * (t > 152)
    if 160.5 <= t < 166: return 2.93 * (1 - ((t - 160.5) / 5.5) ** 2)
    return 0.0


AR = tr((102, .62), (106, .50), (110, 1.02), (116, .80), (118, .50), (122, 1.04), (128, .80), (130, .48), (134, 1.06), (140, .80), (142, .42), (146, 1.06), (151, 1.02), (156, .70), (157, .82))
AL = tr((102, .25), (106, .10), (110, .85), (116, .55), (118, .10), (122, .90), (128, .55), (130, .08), (134, .95), (140, .60), (142, .05), (146, 1.0), (148, .82))


def zg(t): return .10 * math.exp(-.22 * (t - ZBANG)) * math.sin(2.3 * t) if t >= ZBANG else 0.0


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
    a, b = s["a"], s["b"]; sub = 4; dt = 1 / FPS / sub; T = np.arange(a, b, 1 / sub); P = [params(t, s) for t in T]; z = np.array([p["z"] + .8 * p["sz"] + .25 * p["gat"] for p in P]); x = np.array([p["x"] + p["bx"] for p in P]); rz = np.array([p["rz"] for p in P])
    acc = lambda u: np.gradient(np.gradient(u, dt), dt); az, ax_ = np.clip(acc(z), -70, 70), np.clip(acc(x) + 1.2 * acc(rz) * .3, -90, 90); out = np.zeros((len(T), 2)); u = v = w = vv = 0.0
    for i in range(len(T)):
        v += (-900 * u - 13 * v - .9 * az[i]) * dt; u += v * dt; vv += (-620 * w - 11 * vv - .75 * ax_[i]) * dt; w += vv * dt; out[i] = u, w
    return {a + i // sub: (float(np.clip(out[i][0], -.10, .10)), float(np.clip(out[i][1], -.16, .16))) for i in range(0, len(T), sub)}


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))  # totul se calculează din cadru, fără fizică dinainte


def talk(tracks):
    out = {}
    for k, f in SAY.items():
        if k in tracks: spune(out, tracks[k], f)
    for t, (o, w, r, k) in list(out.items()):  # „Opa!”: gura rămâne mică și rotundă, de spaimă, nu de zâmbet
        if SAY["opa"] - 3 <= t < 252: out[t] = (min(o, .62), w * .70, max(r, .62), k)
    return out


# ---------------------------------------------------------------- luminițele de pe Blup
def raza_corp():
    import blup as B
    p = B.smooth_poly(B.PROF); p = p[p[:, 1] >= .055]; i = np.argsort(p[:, 1]); return p[i, 1], p[i, 0]


def drum_ghirlanda(n=300):
    """Pe corpul în repaus: o buclă pe creștet, apoi pe la spate în jos și două bucle pe burtă, sub gură."""
    Z, R = raza_corp(); K = [(-270, 1.86), (-180, 1.80), (-90, 1.80), (0, 1.52), (90, 1.05), (180, .52), (270, .42), (360, .40), (450, .34), (540, .22), (630, .16), (700, .16)]; th = np.linspace(-200, 690, n); z = tr(*K); z = np.array([z(q) for q in th]); z = z - .028 * np.abs(np.sin(np.arange(n) * math.pi / 6)) * (z < 1.6); r = np.interp(z, Z, R) + .018; a = np.radians(th); return np.stack([r * np.cos(a), .93 * r * np.sin(a), z], 1)


def tub(P, r, n=5):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; A = np.cross(T, [0, 0, 1.0]); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9; B_ = np.cross(T, A); q = np.linspace(0, 2 * math.pi, n, endpoint=False); V = P[:, None] + r * (np.cos(q)[None, :, None] * A[:, None] + np.sin(q)[None, :, None] * B_[:, None]); i = np.arange(len(P) - 1)[:, None] * n + np.arange(n)[None]; j = np.arange(len(P) - 1)[:, None] * n + (np.arange(n)[None] + 1) % n
    return V.reshape(-1, 3), np.concatenate([np.stack([i, j, j + n], -1).reshape(-1, 3), np.stack([i, j + n, i + n], -1).reshape(-1, 3)]).astype(np.int32)


# ---------------------------------------------------------------- scena
class Scene:
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import blup as B
        import bpy
        import lume as L
        import odaie as O
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.O, s.bpy, s.M, s.V = B, L, O, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; O.build(sc); s.lum = O.lumini_; s.b = B.Blup(c); L.setup(sc, w, h, spp, look); s.key = L.key(sc, c, [o for o in s.b.parts.values()] + s.b.eyes); s.jig = {}; s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .18
        gol = lambda z, a: z < 2.0 and abs((a - AZ + math.pi) % (2 * math.pi) - math.pi) < .20 and z > 1.25  # loc pentru creanga mare
        s.brad = O.brad(c, gol); s.bec, s.becuri, s.fir = O.luminite(c, s.brad); s.gh = bpy.data.objects.new("ghirlanda", None); c.objects.link(s.gh); s.gh.parent = s.brad
        for o in (*s.becuri, s.fir): o.parent = s.gh
        s.ninge = O.ninsoare(c); V, Fc, A_ = O.cetina(LUNG, 77, .36, 330, .125, .0100, .075); s.cv = V; s.cr = O.retea("creanga", V, Fc, O.mat_brad(), A_); s.cf, s.ca = Fc, A_; o = L.obj(c, "creanga", s.cr); o.parent = s.brad; o.location = (0, 0, Z0); o.rotation_euler = (0, 0, AZ); s.co = o
        s.lem = L.obj(c, "lemn", bpy.data.meshes.new("lemn"), (0, 0, Z0), (0, 0, AZ)); s.lem.parent = s.brad; s.lem.data.materials.append(L.mat("scoarta_brad", (.20, .085, .032), .8, 0)); s.glob = [O.Glob(c, g[0], g[1], g[2]) for g in GLOBURI]; s.stea = O.stea(c); s.stea.rotation_mode = "ZYX"
        s.cutie = O.ladita(c, *LADITA, .16, 1.0, .72, .40); s.lad = [(O.Glob(c, r, k, m), x, y, z, a) for r, k, m, x, y, z, a in ((.18, "turcoaz", "simplu", -.27, -.14, .24, .6), (.19, "rosu", "dungi", .06, -.18, .24, -.4), (.17, "auriu", "buline", .33, -.10, .24, .2), (.17, "mov", "buline", -.10, .16, .24, 2), (.18, "portocaliu", "simplu", .22, .18, .24, 1))]
        s.drum = drum_ghirlanda(); s.fb = L.obj(c, "fir_blup", bpy.data.meshes.new("fir_blup")); s.fb.data.materials.append(L.mat("fir_verde", (.012, .09, .03), .6, 0)); s.bb = [L.obj(c, "bec_b", s.becuri[i % 2].data, sc=.058) for i in range(0, len(s.drum) // 6)]; s.cald = L.light(sc, c, "AREA", 0, (-.4, -4.2, 1.0), (-.4, 0, 1.0), 2.6, (1, .62, .26)); s.cald.data.shape = "DISK"; s.cald.visible_glossy = False; s.glow = []

    def rot(s, q): return s.M.Translation((q["x"], q["y"], q["z"] + .035)) @ s.M.Rotation(q["rx"], 4, "X") @ s.M.Rotation(q["ry"], 4, "Y") @ s.M.Rotation(q["rz"], 4, "Z") @ s.M.Scale(q["k"], 4)

    def pose(s, q, js=0.0, jb=0.0, say=None):
        o, wd, rd = q["open"], q["width"], q["round"]
        if say: vo, vw, vr, k = say; o, wd, rd = o + (vo - o) * k, wd + (vw - wd) * k, rd + (vr - rd) * k
        return s.B.Pose(open=float(np.clip(o, 0, 1.6)), width=wd, smile=q["smile"], round=float(np.clip(rd, 0, 1)), lid=float(np.clip(q["lid"], 0, 1)), lidlow=q["lidlow"], happy=q["happy"], look=(q["lx"], q["lz"]), pupil=q["pupil"], brow=q["brow"], tilt=q["tilt"], blush=q["blush"], armL=q["armL"], armR=q["armR"], armF=(q["fL"], q["fR"]),
                        sz=q["sz"] * (1 + js), bend=(q["bx"] + jb, q["by"]), wob=q["wob"], bulge=q["bulge"], air=q["air"], cheek=q["cheek"], gat=max(0.0, q["gat"]))

    def corp(s, f, sh):
        """Corpul la cadrul f: matricea și poza (pentru lucrurile lipite de el)."""
        q = params(f, sh); js, jb = s.jig[sh["n"]].get(int(f), (0, 0)); return s.rot(q), s.pose(q, js, jb), q

    def pe_corp(s, C, P): M, p, _ = C; return np.array([M @ s.V(v) for v in s.B.deform(np.atleast_2d(np.array(P, float)), p)])

    def mana(s, C, side, r):
        q = C[2]; l, w = (q["armL"], q["fL"]) if side < 0 else (q["armR"], q["fR"]); _, h = s.B.arm_pts(side, l, w); a = math.radians(-62 + 128 * l); return s.pe_corp(C, h + np.array([side * math.cos(a) * r * .55, -.08, .06 + r * .80]))[0]

    # ---- unde e fiecare glob: (cârligul, centrul) la momentul f
    def globuri(s, f, sh):
        n = sh["n"]; out = [None] * len(GLOBURI)
        if n in ("plop", "tada"): return s.lipite(f, sh)
        if n == "desus":
            for i, g in enumerate(GLOBURI):
                a = 2 * math.pi * (i + .35) / 9; R = 1.00 + .20 * (i % 3); t = (f - 283 - 1.3 * (i % 3)) / FPS; sus = np.array([-.47 + R * math.cos(a) * .80, -3.10 + R * math.sin(a) * .92 + (.28 * (i % 4) - .05) * .55, 5.15 + .28 * (i % 4)]); jos = np.array([-.52 + .62 * math.cos(a), -.80 + .45 * math.sin(a), 1.75]); k = plutire(t, 1.34 + .07 * ((i * 4) % 5)); c = jos + (sus - jos) * k
                w = .9 * math.sin(f * .16 + i); out[i] = (c + 1.36 * g[0] * np.array([math.sin(w), -.5 * math.cos(w), .85 * math.cos(w)]), c)
            return out
        if f >= ZBANG and n == "zbang":
            H, C = ciorchine(ZBANG - .01); t = (f - ZBANG) / FPS
            for i, g in enumerate(GLOBURI): v = np.array([(-1) ** i * (.5 + .23 * i), -.4 + .1 * i, 12.5 + 1.1 * ((i * 3) % 5)]); c = C[i] + v * t - np.array([0, 0, 4.0]) * t * t; w = (4 + i) * t * (1 if i % 2 else -1); out[i] = (c + 1.36 * g[0] * np.array([math.sin(w), 0, math.cos(w)]), c)
            return out
        H, C = ciorchine(f)
        for i in range(len(GLOBURI)):
            if i in (0, 1, 8) or f >= AGAT[i - 2]: out[i] = (H[i], C[i]); continue
            t = AGAT[i - 2]; lua = t - 7 if not (i == 2) else -1
            if f < lua or t - f > 12: continue
            B_ = s.corp(f, sh); r = GLOBURI[i][0]; m = s.mana(B_, 1, r)
            if i > 2: st = s.mana(B_, -1, r); e = float(np.clip((f - (t - 6)) / 3.5, 0, 1)); e = e * e * (3 - 2 * e); m = st + (m - st) * e + np.array([0, -.80, -.46]) * math.sin(math.pi * e)
            k = float(np.clip((f - (t - 2.5)) / 2.5, 0, 1)); k = k * k * (3 - 2 * k); c = m + (C[i] - m) * k + np.array([0, 0, .16 * math.sin(math.pi * k)]); out[i] = (c + np.array([0, 0, 1.36 * r]), c)
        return out

    def lipite(s, f, sh):
        out = []; C = s.corp(f, sh)
        for i, (r, _, _, _, _, loc) in enumerate(GLOBURI):
            if isinstance(loc, str):  # din mâini atârnă câte un glob, ca din crengi
                sg = -1 if loc == "stanga" else 1; l, w = (C[2]["armL"], C[2]["fL"]) if sg < 0 else (C[2]["armR"], C[2]["fR"]); _, hd = s.B.arm_pts(sg, l, w); a = math.radians(-62 + 128 * l); hk = s.pe_corp(C, hd + np.array([sg * math.cos(a) * .10, -.10, math.sin(a) * .10 - .10]))[0]; t = f - PLOP[i]; an = sg * (.10 + .30 * math.sin(f * .52) * float(np.clip((f - 404) / 8, 0, 1))) + (.6 * math.exp(-.12 * t) * math.sin(.7 * t) if t > 0 else 0); up = np.array([-math.sin(an), .10, math.cos(an)]); up /= np.linalg.norm(up); c = hk - up * 1.36 * r; c[2] = max(c[2], r + .05)
                if t < -7: out.append(None); continue
                if t < 0: k = -t / 7; c = c + np.array([.25 * sg * k, -.5 * k, 5.4 * k ** .85]); up = np.array([math.sin(3 * k), 0, math.cos(3 * k)])
                out.append((c + up * 1.36 * r, c)); continue
            x, z = loc; p, nn = s.B.front(x, z); c0 = p + nn * r * .42; tg = np.array([0, 0, 1.0]) - nn * nn[2]; tg /= np.linalg.norm(tg); w = s.pe_corp(C, [c0, c0 + tg * .1]); c = w[0]; up = (w[1] - w[0]) / np.linalg.norm(w[1] - w[0]); t = f - PLOP[i]
            if t < -7: out.append(None); continue
            if t < 0: k = -t / 7; c = c + np.array([(.25 if x > 0 else -.25) * k, -.5 * k, 5.4 * k ** .85]); up = np.array([math.sin(3 * k), 0, math.cos(3 * k)])
            out.append((c + up * 1.36 * r, c))
        return out

    def steaua(s, f, sh):
        """Poziția și înclinarea stelei (sau None)."""
        n = sh["n"]
        if n == "stea" and f < STEA:
            C = s.corp(f, sh); m = s.mana(C, 1, .34) + np.array([0, 0, .04]); v = s.varf(f); k = float(np.clip((f - (STEA - 6)) / 6, 0, 1)); k = k * k * (3 - 2 * k); return m + (v - m) * k + np.array([0, 0, .35 * math.sin(math.pi * k)]), (0, .22 * math.sin(f * .5) * (1 - k), 0)
        if n in ("stea", "gata", "scartaie", "opa") or (n == "zbang" and f < ZBANG): a, b = aplecat(f); return s.varf(f), (a, b + .30 * math.exp(-.12 * (f - STEA)) * math.sin(.6 * (f - STEA)), 0)
        if n == "zbang": t = (f - ZBANG) / FPS; return s.varf(ZBANG - .01) + np.array([-.6 * t, -.8 * t, 9.5 * t - 3 * t * t]), (0, -9 * t, 0)
        if n == "desus": k = plutire((f - 286) / FPS, 1.42); M = s.M.Rotation(D(-50), 4, "X") @ s.M.Rotation(.9 * math.sin(f * .07), 4, "Y"); jos = np.array([-.52, -.85, 2.1]); return jos + (np.array([-1.12, -3.42, 5.15]) - jos) * k, tuple(M.to_euler("XYZ"))
        if n in ("plop", "tada"):
            t = f - STEA2
            if t < -7: return None
            C = s.corp(f, sh); w = s.pe_corp(C, [(0, 0, 1.94), (0, 0, 1.6)]); up = (w[0] - w[1]) / np.linalg.norm(w[0] - w[1]); an = math.atan2(up[0], up[2]) + .24 + (.45 * math.exp(-.14 * t) * math.sin(.7 * t) if t > 0 else 0); c = w[0] + np.array([math.sin(an), 0, math.cos(an)]) * .29
            if t < 0: k = -t / 7; return c + np.array([0, 0, 4.6 * k ** .85]), (0, an + 3.2 * k, 0)
            return c, (0, an, 0)
        return None

    def varf(s, f): return rotbrad(f) @ np.array([0, 0, VARF_ + .27]) + np.array([*BRAD, 0.0])

    def pune(s, o, f, sh, fn):
        """Așază un obiect la cadrul f, cu neclaritate de mișcare. fn(t) → (poziție, unghiuri) sau None."""
        o.animation_data_clear(); a = fn(f); lo, hi = max(f - .25, sh["a"]), min(f + .25, sh["b"] - 1e-3)
        if a is None: o.location = (0, 0, -30); return
        if s.blur:
            P = [(t, fn(t)) for t in (lo, hi)]
            if all(p is not None for _, p in P) and np.linalg.norm(np.array(P[1][1][0]) - np.array(P[0][1][0])) > .004:
                for t, p in P: o.location, o.rotation_euler = p[0], p[1]; o.keyframe_insert("location", frame=t); o.keyframe_insert("rotation_euler", frame=t)
        o.location, o.rotation_euler = a[0], a[1]

    def frame(s, f, balls=None, say=None, h=.02):
        sh = shot_at(f); q = params(f, sh); n = sh["n"]; L, O = s.L, s.O
        if n not in s.jig: s.jig[n] = jiggle(sh)
        js, jb = s.jig[n].get(f, (0, 0)); p = s.pose(q, js, jb, say.get(f) if say else None); s.b.pose(p, h); s.b.colour("roz"); r = s.b.root; r.rotation_mode = "ZYX"; r.animation_data_clear()
        for d in (-.25, .25, 0):
            k = params(min(max(f + d, sh["a"]), sh["b"] - 1e-3), sh); r.location = (k["x"], k["y"], k["z"] + .035); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3
            if s.blur: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]
        # bradul și creanga
        a, b = aplecat(f); s.brad.rotation_mode = "XYZ"; s.brad.rotation_euler = (a, b, 0); u, x, z, ph = ax(f); t = np.clip(s.cv[:, 0] / LUNG, 0, 1); pt = np.interp(t, u, ph); up = s.cv[:, 2]; ex = s.cv[:, 0] - t * LUNG; V = np.stack([np.interp(t, u, x) - up * np.sin(pt) + ex * np.cos(pt), s.cv[:, 1], np.interp(t, u, z) + up * np.cos(pt) + ex * np.sin(pt)], 1); s.B.set_mesh(s.cr, V, s.cf, {"v": s.ca.astype(np.float32)}); tv, tf = tub(np.stack([x, x * 0, z], 1), .034, 8); s.B.set_mesh(s.lem.data, tv, tf)
        for o in (s.co, s.lem): o.rotation_euler = (0, 0, AZ - (.42 if n == "desus" else 0)); o.scale = ((.72 if n == "desus" else 1),) * 3  # de sus, creanga nu trece prin Blup
        # globurile și steaua
        def gl(i):
            def fn(t):
                g = s.globuri(t, sh)[i]
                if g is None: return None
                d = (g[0] - g[1]) / np.linalg.norm(g[0] - g[1]); return g[0], tuple(s.V((0, 0, 1)).rotation_difference(s.V(d)).to_euler("XYZ"))
            return fn
        for i, g in enumerate(s.glob): g.e.rotation_mode = "XYZ"; s.pune(g.e, f, sh, gl(i))
        s.stea.rotation_mode = "XYZ"; s.pune(s.stea, f, sh, lambda t: s.steaua(t, sh)); gata = n in ("desus", "plop", "tada")
        lx_, ly_ = (LADITA if n not in ("plop", "tada") else (-3.6, -.4)); s.cutie.location = (lx_, ly_, 0)
        for g, x_, y_, z_, a_ in s.lad: g.e.rotation_euler = (.9, .3, a_); g.e.location = (lx_ + x_, ly_ + y_, z_ + .14)
        # luminițele din brad: sar odată cu globurile, apoi sunt pe Blup
        s.gh.location = (0, 0, -30) if gata else (0, 0, 0); s.gh.scale = (1, 1, 1)
        if n == "zbang" and f >= ZBANG: t = f - ZBANG; s.gh.location = (0, 0, .42 * t + .02 * t * t); s.gh.scale = (max(.35, 1 - .05 * t),) * 2 + (1 + .05 * t,)
        w = 1.0 if (f // 12) % 2 == 0 else .55; s.glow = []; aprins = 1.0
        if gata: aprins = 0.0 if f < LUM else min(1.0, (f - LUM + 1) / 3) * (1.0 if f < LUM + 6 or f > LUM + 9 else .55)
        S1, S2 = (2.6 * w, 2.6 * (1.55 - w)) if not gata else (.35 + 3.1 * aprins * w, .35 + 3.1 * aprins * (1.55 - w))
        for m, v in zip(s.bec, (S1, S2)): m.node_tree.nodes["EM"].inputs[1].default_value = v
        if gata and n != "desus" and f >= GHIR - 7:
            C = s.corp(f, sh); k = max(0.0, (GHIR - f) / 7); P = s.pe_corp(C, s.drum * np.array([1 + .45 * k, 1 + .45 * k, 1.0])) + np.array([0, 0, 4.6 * k ** .85]); tv, tf = tub(P, .0095); s.B.set_mesh(s.fb.data, tv, tf)
            for i, o in enumerate(s.bb): o.location = P[i * 6 + 3]
        else:
            s.fb.data.clear_geometry()
            for o in s.bb: o.location = (0, 0, -30)
        O.fulgi(s.ninge, f / FPS); s.cald.data.energy = 120 * aprins * (.88 + .12 * math.sin(f * .8)) if gata else 0; dim = 1 - .66 * aprins if gata else 1.0; s.stl = aprins if gata else 0.0; s.bpy.data.materials["stea"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .28 + 1.5 * s.stl
        for o, e in zip(s.lum, O.ENERGII): o.data.energy = e * (dim if e > 200 else 1)
        s.sc.world.node_tree.nodes["Background"].inputs[1].default_value = O.AMBIENT * dim
        loc, tgt, lens = sh["cam"](f); L.camera(s.sc, loc, tgt, lens, sh["foc"](f), sh["fst"]); M = s.rot(q); c = M @ s.V((0, -.6, 1.1 + q["gat"])); L.aim(s.key, c + s.V((-1.8, -4.5, 2.2)), c); s.key.data.energy = 200 * dim; s.sc.frame_set(f)
        s.halo = (S1, S2) if gata else (S1, S2); s.vizibile = s.bb if gata else s.becuri

    def render(s, path):
        s.L.altfel(s.sc); s.sc.render.filepath = str(path); s.bpy.ops.render.render(write_still=True); aureola(s, path)


VARF_ = 4.42


def aureola(s, path):
    """Strălucirea din jurul beculețelor: o pată caldă, moale, doar unde beculețul chiar se vede."""
    from bpy_extras.object_utils import world_to_camera_view as wv
    from PIL import Image
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255; h, w = im.shape[:2]; G = np.zeros((h, w), np.float32); cam = s.sc.camera; ln = cam.data.lens / 36 * h; dg = s.bpy.context.evaluated_depsgraph_get(); o0 = cam.matrix_world.translation
    for i, o in enumerate(s.vizibile):
        p = wv(s.sc, cam, o.matrix_world.translation); x, y, z = p.x * w, (1 - p.y) * h, p.z
        if z < .5 or not (0 <= x < w and 0 <= y < h): continue
        v = o.matrix_world.translation - o0; hit, _, _, _, ob, _ = s.sc.ray_cast(dg, o0, v.normalized(), distance=v.length - o.matrix_world.to_scale().x * 1.3)
        if hit and not ob.name.startswith(("crg", "creanga", "bec", "fir")): continue
        r = o.matrix_world.to_scale().x * ln / z; q = max(1, int(r * .6)); xi, yi = int(x), int(y); a = im[max(0, yi - q):yi + q + 1, max(0, xi - q):xi + q + 1]; lum = float(np.percentile(a.max(2), 80)); k = np.clip((lum - .72) / .22, 0, 1) * min(1.0, s.halo[i % 2] / 2.6)
        if k <= 0: continue
        R = r * 7.5; x0, x1, y0, y1 = int(max(0, x - R)), int(min(w, x + R + 1)), int(max(0, y - R)), int(min(h, y + R + 1)); X, Y = np.meshgrid(np.arange(x0, x1) - x, np.arange(y0, y1) - y); d = np.sqrt(X * X + Y * Y) / r; g = np.exp(-(d / 1.7) ** 2) * .55 + np.exp(-d / 1.9) * .42; g *= np.clip(1 - d / 7.5, 0, 1); G[y0:y1, x0:x1] = 1 - (1 - G[y0:y1, x0:x1]) * (1 - g * k * .80)
    if getattr(s, "stl", 0) > 0:
        p = wv(s.sc, cam, s.stea.matrix_world.translation); x, y, z = p.x * w, (1 - p.y) * h, p.z
        if z > .5: r = .42 * ln / z; Y, X = np.mgrid[0:h, 0:w]; d = np.hypot(X - x, Y - y) / r; G = 1 - (1 - G) * (1 - np.exp(-(d / 1.15) ** 2) * .34 * s.stl - np.exp(-d / 1.5) * .16 * s.stl)
    c = np.array([1.0, .66, .26], np.float32); im = 1 - (1 - im) * (1 - G[..., None] * c); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
