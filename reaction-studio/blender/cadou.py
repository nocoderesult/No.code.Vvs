"""„Când îi spui că deschide cadourile abia mâine”: e seară, bradul luminează, iar Blup stă lipit de cadoul cel mare.
„Mâine?!” Fluieră nevinovat, dar mâna i se strecoară singură spre capac… Sare în cutie, rămâne înțepenit ca o brioșă,
alunecă înăuntru și își trage capacul după el. Cineva aprinde lumina: cutia încremenește. Apoi, cu capacul pe cap:
„Surpriză!” 19 s la 24 cadre/s, pe tact de 120 (12 cadre), pe „Dansul Zânei Dulciurilor”. Doar „Mâine?!” și „Surpriză!”
se randează separat pentru română și engleză.

  python cadou.py cadre - DIR 0:456:20+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
import brad as R  # noqa: E402  (decorul, mișcările și ajutoarele filmului dinainte)
from brad import lin  # noqa: E402
from tobogan import FPS, D, frames, spune, tr  # noqa: E402

FINAL = 456
VOCI = ("cadou",)
SAY = {"maine": 14, "surpriza": 398}
CU = np.array([.92, -1.05]); SEMI, HC = .78, 1.30  # cutia: centrul, jumătate de lățime, înălțimea
SCAP, HCAP = .835, .285  # capacul: jumătate de lățime, înălțimea
BLUP0 = (-.98, -.72)  # unde stă Blup cât fluieră
DESCHIDE, SARE, INTRA, POC, INCHIS, LUMINA, POP = 144, 216, 246, 270, 288, 324, 396


def net(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- cutia și capacul, pe cadre
_ung = tr((144, 0), (147, 8), (150, 9), (153, 16), (156, 17), (159, 30), (161, 34))
_tilt = tr((288, 0), (291, -6), (294, 1), (297, 7), (300, -1), (303, -7), (306, 0), (309, 8), (312, -2), (315, -9), (318, 1), (324, 13), (346, 13), (352, 5), (356, 0), (358, -1.2), (361, 0))
_hop = tr((288, 0), (290, 0), (293, .13), (296, 0), (299, .15), (302, 0), (305, .14), (308, 0), (311, .17), (314, 0), (317, .12), (320, 0))
_szc = tr((230, 1), (233, .84), (236, 1.10), (239, .97), (242, 1.0), (266, 1.0), (270, 1.14), (273, .92), (276, 1.04), (280, 1.0), (287, 1.0), (289, .93), (292, 1.05), (296, .94), (299, 1.06), (302, .94), (305, 1.06), (308, .93), (311, 1.07), (314, .94), (317, 1.05), (320, .95), (324, 1.0), (355, 1.0), (357, .95), (361, 1.0), (390, 1.0), (394, .84), (398, 1.13), (402, .92), (406, 1.04), (411, 1.0))
UMFL = ((290, 180, .17), (296, 0, .19), (299, -90, .12), (302, 190, .18), (308, -10, .20), (311, -90, .13), (314, 180, .22), (320, 175, .26))  # umflăturile din cutie: cadrul, direcția, cât


def cutia(f):
    """Forma cutiei: turtire, umflături, înclinare pe o muchie, săritură. Când se aprinde lumina, încremenește."""
    g = f if f < LUMINA else (LUMINA - .5 if f < 346 else f); U = [(180, .035), (0, .035), (-90, .03)] if POC <= f < POP else []
    for t, a, k in UMFL:
        d = g - t + 2
        if 0 <= d < 14: U.append((a, k * (math.sin(min(d / 4.5, 1) * math.pi / 2) if d < 4.5 else math.exp(-.30 * (d - 4.5)))))
    if LUMINA <= f < 354: U = [(a, k * (1 - float(net((f - 346) / 8)))) if k > .05 else (a, k) for a, k in U + ([(175, .26)] if f >= 346 else [])]
    if POC <= f < POC + 14: k = .16 * math.exp(-.28 * (f - POC)) * math.cos(.9 * (f - POC)); U += [(180, k), (0, k), (-90, k)]
    return dict(sz=float(_szc(f)), tilt=D(float(_tilt(f))) if f > 288 else 0.0, hop=float(_hop(f)) if f > 288 else 0.0, umf=U)


def unghi(f):
    """Cât e deschis capacul, în grade (balamaua e în spate)."""
    if f < DESCHIDE: return 0.0
    if f < 161: return float(_ung(f))
    if f < 279: t = f - 161; return 102 - 68 * math.exp(-.30 * t) * math.cos(.42 * t)
    if f < 289: return 102 * (1 - ((f - 279) / 9.0) ** 2) if f < 288 else 0.0
    if f < LUMINA: return sum(9 * math.exp(-.45 * (f - t)) * math.sin(min(1.0, (f - t) / 2) * math.pi / 2) for t, _, _ in UMFL if f >= t)
    return 7.5 * (1 - float(net((f - 346) / 8)))


def lumina(f):
    """Lumina aurie din cutie: cât se vede prin deschizătură."""
    if f < DESCHIDE: return 0.0
    if f < LUMINA: return float(np.clip(unghi(f) / 26, 0, 1))
    if f < POP: return .25 * float(np.clip(unghi(f) / 8, 0, 1)) + .30 * float(net((f - 362) / 8))
    return 1.0 - .55 * float(net((f - POP - 8) / 20))


# ---------------------------------------------------------------- planurile
def pe(*k): return tr(*k)


def bataie(t, a=.03): return a * math.sin((t % 12) / 12 * 2 * math.pi)


def shots():
    S = []
    # 1. Lipit de cadou. „Mâine?!”
    S.append(dict(n="vrea", a=0, b=48, cam=lambda t: ((-.04, lin(t, 0, 48, -9.2, -8.95), 1.75), (-.04, 0, 1.94), 45), foc=lambda t: (-.3, -1.6, 1.2), fst=2.4, tr=dict(
        x=pe((0, -.56), (10, -.56), (14, -.68), (48, -.74)), y=pe((0, -.80)), rz=pe((0, D(27)), (9, D(27)), (13, D(0)), (34, D(2)), (39, D(14)), (45, D(4))), ry=pe((0, D(7)), (9, D(7)), (13, D(-4)), (32, D(-3)), (40, D(4)), (48, D(0))),
        sz=pe((0, 1.0), (5, 1.03), (9, 1.0), (12, .88), (16, 1.09), (20, .98), (24, 1.0), (35, .96), (42, 1.02), (48, 1.0)), lx=pe((0, .50), (9, .50), (12, 0), (34, 0), (38, .72), (43, .72), (46, .05)), lz=pe((0, .34), (9, .34), (12, .05), (34, -.05), (38, .12), (46, .06)),
        pupil=pe((0, 1.18), (9, 1.18), (13, .72), (23, .76), (28, 1.22), (38, 1.20), (43, 1.0)), open=pe((0, .50), (9, .42), (12, .15), (15, .7), (34, .10), (41, .08), (46, .22)), smile=pe((0, 1.1), (9, 1.0), (13, -.9), (22, -1.0), (36, -1.0), (40, -.4), (45, 1.05)), brow=pe((0, .75), (9, .7), (13, 1.35), (24, 1.25), (30, .85), (38, .6), (45, -.15)),
        tilt=pe((0, 0), (11, 0), (15, 1.2), (28, 2.0), (36, 2.0), (41, .3), (45, -1.0)), lid=pe((0, 0), (4, 0), (6, 1), (8, 0)), lidlow=pe((22, 0), (28, .22), (36, .22), (45, .42)), armL=pe((0, .42), (10, .42), (15, .92), (30, .84), (38, .25), (48, .18)), fL=pe((0, .75), (10, .75), (15, .25), (38, .1)), armR=pe((0, .35)), cheek=pe((0, .25), (10, .2), (14, 0)))))
    # 2. Fluieră și se uită în altă parte; mâna se strecoară singură. Capacul se deschide, iese lumină
    S.append(dict(n="mana", a=48, b=SARE, cam=lambda t: ((-.12, lin(t, 48, 216, -9.6, -9.25), 1.80), (-.12, 0, 1.98), 44), foc=lambda t: (-.6, -1.6, 1.3), fst=2.6, tr=dict(
        x=pe((48, BLUP0[0]), (160, BLUP0[0]), (176, BLUP0[0] + .07), (190, BLUP0[0])), y=pe((48, BLUP0[1])), rz=lambda t: D(float(_r2(t))), ry=lambda t: D(3.2) * math.sin((t - 48) / 24 * math.pi) * float(net((160 - t) / 8)) + D(5) * float(net((t - 164) / 8) * net((190 - t) / 6)), bx=pe((160, 0), (176, .16), (190, 0), (208, 0), (214, -.10)),
        sz=lambda t: float(_s2(t)) + (bataie(t, .028) if t < 116 or 136 < t < 146 else 0), lx=pe((48, -.45), (116, -.50), (119, .78), (126, .78), (129, 0), (137, .0), (141, -.45), (148, -.45), (151, .80), (160, .80), (164, .35), (188, .35), (191, 0), (192, -.80), (196, -.80), (198, .80), (202, .80), (204, -.80), (208, -.80), (210, .75), (216, .75)),
        lz=pe((48, .55), (116, .50), (119, .22), (126, .22), (129, .02), (137, .02), (141, .5), (148, .5), (151, .15), (164, .12), (188, .10), (191, 0), (210, .05)), pupil=pe((48, .95), (118, .9), (128, .82), (150, .85), (164, .95), (168, 1.08), (174, 1.18), (180, 1.30), (190, 1.0)),
        open=lambda t: float(_o2(t)) + (.07 * math.sin((t % 6) / 6 * 2 * math.pi) if t < 116 or 139 < t < 149 else 0), round=pe((48, 1), (116, 1), (119, .1), (137, .1), (141, 1), (149, 1), (153, .4), (163, .3), (168, .35), (186, .2), (190, 0)), width=pe((48, .9), (118, .9), (128, 1.2), (137, 1.2), (141, .9), (164, 1.0)), smile=pe((48, .4), (118, .5), (128, 1.2), (137, 1.2), (150, .3), (168, .7), (190, 1.15)),
        brow=pe((48, .75), (116, .7), (119, 1.05), (128, .9), (141, .6), (150, 1.0), (163, .7), (168, .85), (174, 1.05), (180, 1.3), (189, .1), (212, -.1), (216, .6)), tilt=pe((48, .4), (128, .9), (140, .4), (163, 0), (188, 0), (192, -.9), (212, -.8)), lidlow=pe((48, .12), (118, .1), (150, 0), (186, 0), (192, .40), (212, .35), (216, 0)), lid=pe((48, 0), (68, 0), (70, 1), (72, 0), (100, 0), (102, 1), (104, 0), (186, 0), (188, 1), (190, 0)),
        armR=pe((48, .15), (55, .25), (60, .62), (72, .92), (110, .95), (134, .92), (144, .60), (159, .95), (166, .8), (174, .45), (180, .62), (190, .2), (212, .1), (216, .5)), fR=pe((48, .1), (60, .55), (134, .7), (142, 1.0), (160, 1.0), (172, .4), (190, 0)), armL=pe((48, .12), (160, .15), (168, .45), (180, .72), (190, .25), (212, .1), (216, .5)), fL=pe((48, 0), (168, .4), (190, 0)), cheek=pe((118, 0), (128, .3), (138, 0), (190, .2)))))
    # 3. Sare… și rămâne înțepenit
    S.append(dict(n="sare", a=SARE, b=INTRA, cam=lambda t: ((lin(t, 216, 232, .0, .50), -9.9, 2.05), (lin(t, 216, 232, .0, .62), 0, 2.30), 45), foc=lambda t: (.2, -1.5, 1.6), fst=3.2, tr=dict(
        x=pe((216, BLUP0[0]), (220, -.62), (226, .30), (231, CU[0]), (246, CU[0])), y=pe((216, BLUP0[1]), (231, CU[1])), z=lambda t: (1.06 * (t - 216) / 15 + 4 * 1.30 * (t - 216) / 15 * (1 - (t - 216) / 15)) if t < 231 else float(_z3(t)), sz=pe((216, 1.25), (223, 1.04), (229, 1.12), (233, .70), (237, 1.12), (241, .95), (246, 1.0)),
        ry=pe((216, D(15)), (224, D(-4)), (231, 0)), open=pe((216, 1.2), (229, 1.25), (233, .25), (238, .35), (246, .16)), smile=pe((216, 1.2), (230, 1.2), (236, .1), (246, .0)), round=pe((229, 0), (233, .6), (240, .3), (246, .2)), brow=pe((216, 1.0), (233, 1.35), (246, .9)), pupil=pe((216, 1.1), (232, .72), (246, .85)), lz=pe((216, .2), (228, -.1), (236, -.45), (243, -.45), (246, 0)), lx=pe((216, .5), (230, 0)), happy=pe((218, 0), (220, 1), (227, 1), (229, 0)),
        armL=pe((216, .8), (220, 1.15), (229, 1.15), (233, .70), (238, 1.0), (246, .92)), armR=pe((216, .8), (220, 1.15), (229, 1.15), (233, .70), (238, 1.0), (246, .92)), tilt=pe((232, 0), (240, .8)))))
    # 4. Alunecă înăuntru, își trage capacul; cutia se zbate
    S.append(dict(n="intra", a=INTRA, b=LUMINA, cam=lambda t: ((lin(t, 246, 324, .70, .74), lin(t, 246, 324, -8.7, -8.3), 1.95), (lin(t, 246, 324, .88, .90), 0, 2.10), 45), foc=lambda t: (CU[0], -1.8, 1.4), fst=2.4, tr=dict(
        x=pe((246, CU[0])), y=pe((246, CU[1])), z=pe((246, .84), (249, .84), (252, .88), (255, .62), (258, .68), (261, .36), (263, .42), (266, .02), (270, -1.05)), sz=pe((246, 1.0), (249, .95), (252, 1.06), (255, .92), (258, 1.06), (261, .90), (263, 1.08), (267, 1.12), (270, 1.0)), ry=lambda t: D(8) * math.sin((t - 246) * .95) * float(net((t - 246) / 5) * net((270 - t) / 4)), bx=lambda t: .10 * math.sin((t - 246) * .95 + .6) * float(net((270 - t) / 4)),
        lx=pe((246, 0), (250, -.6), (254, .6), (258, 0)), lz=pe((246, 0), (250, -.4), (254, -.4), (258, .05), (268, .5)), open=pe((246, .16), (254, .12), (258, .30), (263, .55), (268, .7)), round=pe((246, .2), (254, .2), (258, .9)), smile=pe((246, 0), (256, -.2)), cheek=pe((246, .1), (254, .55), (262, .75)), brow=pe((246, .9), (254, .5), (260, 1.3)), tilt=pe((246, .8)), pupil=pe((246, .85), (262, .75)),
        armL=pe((246, .92), (254, .98), (262, 1.10), (268, 1.25)), armR=pe((246, .92), (254, .98), (262, 1.10), (268, 1.25)))))
    # 5. Se aprinde lumina: nimeni nu mișcă. Capacul se ridică… doi ochi
    S.append(dict(n="ochi", a=LUMINA, b=POP, cam=lambda t: ((.60, lin(t, 324, 396, -7.6, -7.2), 1.75), (.84, 0, lin(t, 324, 396, 1.672, 1.712)), 46), foc=lambda t: (CU[0], -1.85, 1.4), fst=2.4, tr=dict(
        x=pe((324, CU[0])), y=pe((324, CU[1] + .24)), z=pe((324, -1.05), (359, -1.05), (364, -.30), (368, -.33), (373, .16), (376, .10), (390, .10), (395, -.30), (396, -.30)), sz=pe((324, 1.0), (390, 1.0), (395, .86)), lx=pe((366, 0), (376, 0), (378, -.85), (382, -.85), (384.5, .85), (388, .85), (390, 0)), lz=pe((366, .1), (376, 0)), pupil=pe((366, .8), (390, .85), (393, 1.1)), brow=pe((366, .7), (390, .5), (394, .9)), lid=pe((366, 0), (373, 0), (374.5, 1), (376, 0), (390, 0), (391.5, 1), (393, 0)), armL=pe((324, .1)), armR=pe((324, .1)))))
    # 6. „Surpriză!”
    S.append(dict(n="surpriza", a=POP, b=FINAL, cam=lambda t: ((.62, lin(t, 396, 402, -8.4, -9.4) + lin(t, 410, 456, 0, .35), 2.05), (.86, 0, 2.32), 46), foc=lambda t: (CU[0], -1.9, 1.9), fst=2.8, tr=dict(
        x=pe((396, CU[0])), y=pe((396, CU[1])), z=pe((396, -.20), (399, 1.16), (403, .74), (407, .92), (412, .84), (456, .84)), sz=lambda t: float(_s6(t)) + (bataie(t, .022) if t > 414 else 0), open=pe((396, .6), (399, 1.0), (424, .95), (456, .9)), smile=pe((396, 1.2)), brow=pe((396, 1.1), (402, 1.2), (426, .8)), pupil=pe((396, 1.1)), happy=pe((396, 0), (426, 0), (428, 1), (456, 1)), cheek=pe((396, .1), (426, .1), (430, .3)),
        rz=lambda t: D(7) * math.sin((t - 408) / 12 * math.pi) * float(net((t - 408) / 8)), ry=lambda t: D(3.5) * math.sin((t - 414) / 12 * math.pi) * float(net((t - 408) / 8)), armL=pe((396, .3), (400, 1.18), (408, .92), (414, 1.10), (420, .84), (426, 1.08), (432, .84), (438, 1.08), (444, .84), (450, 1.08), (456, .9)), armR=pe((396, .3), (400, 1.18), (408, .92), (414, .84), (420, 1.10), (426, .84), (432, 1.08), (438, .84), (444, 1.08), (450, .84), (456, .9)))))
    return S


_r2 = tr((48, -14), (60, -9), (72, -14), (84, -9), (96, -14), (108, -9), (116, -10), (120, 6), (127, 6), (131, -3), (139, -4), (142, -13), (148, -13), (152, 4), (160, 6), (166, 27), (184, 27), (190, 0), (212, 2), (216, 14))
_s2 = tr((48, 1.0), (117, 1.0), (120, .95), (124, 1.03), (130, 1.0), (149, 1.0), (152, .94), (157, 1.03), (163, .98), (168, 1.03), (174, 1.06), (180, 1.12), (187, .95), (191, 1.0), (207, 1.0), (213, .72), (216, .80))
_o2 = tr((48, .20), (116, .20), (119, .10), (127, .24), (137, .24), (141, .20), (149, .20), (153, .15), (163, .30), (168, .55), (174, .80), (180, 1.15), (187, .6), (191, .25), (210, .30), (216, .9))
_z3 = tr((231, 1.06), (233.5, .74), (237, .92), (241, .82), (246, .84))
_s6 = tr((396, .84), (399, 1.26), (403, .86), (407, 1.07), (412, .98), (416, 1.0))
SH = None


def shot_at(f):
    global SH
    if SH is None: SH = shots()
    for s in SH:
        if s["a"] <= f < s["b"]: return s
    return SH[-1]


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))  # totul se calculează din cadru, fără fizică dinainte


def talk(tracks):
    out = {}
    for k, f in SAY.items():
        if k in tracks: spune(out, tracks[k], f)
    return out


# ---------------------------------------------------------------- jeleul strâns
def in_cutie(w, zr, k=1.0, a=.725, sus=.36):
    """Sub marginea cutiei (înălțimea zr) jeleul ia forma ei; deasupra se revarsă peste margine, ca o brioșă."""
    dx, dy = w[:, 0] - CU[0], w[:, 1] - CU[1]; r = (np.abs(dx) ** 6 + np.abs(dy) ** 6) ** (1 / 6) + 1e-9; jos = 1 / (1 + (r / a) ** 9) ** (1 / 9); t = net((w[:, 2] - zr + .02) / sus); burta = 1 + .11 * np.exp(-((w[:, 2] - zr - .34) / .24) ** 2) * (1 - net((r - 1.0) / .35)); c = 1 + (jos + (burta - jos) * t - 1) * k; o = w.copy(); o[:, 0] = CU[0] + dx * c; y = dy * c; f = np.where(y < -.36, -.36 - .15 * np.tanh((-.36 - y) / .15), y); o[:, 1] = CU[1] + f + (y - f) * net((w[:, 2] - zr - .02) / .26); return o


def pe_perete(w, xp, zs, d=.34):
    """Obrazul lipit de cutie: jeleul se turtește pe peretele x = xp, până la înălțimea zs."""
    o = w[:, 0] - (xp - d); x = np.where(o > 0, xp - d + d * (1 - np.exp(-np.maximum(o, 0) / d)), w[:, 0]); k = (1 - net((w[:, 2] - zs) / .22)) * (1 - net((np.abs(w[:, 1] - CU[1]) - SEMI) / .20)); q = w.copy(); q[:, 0] += (x - w[:, 0]) * k; return q


def palma(h, T, ax=(0, 1.0, 0), k=1.0, parte=1, desf=1.0):
    """Degetele de la capătul unui braț: trei în evantai și unul mare, în planul imaginii (ax = direcția privirii). k: 0 = pumn, 1 = întinse."""
    T = np.asarray(T, float) / np.linalg.norm(T); N = np.cross(T, np.asarray(ax, float)); N /= np.linalg.norm(N) + 1e-9; o = []
    for a, l, r in ((-.66 * desf, .285, .066), (0.0, .325, .070), (.66 * desf, .285, .066), (parte * 1.72, .235, .066)): d = T * math.cos(a) + N * math.sin(a); o.append((h + d * .05, h + d * (.08 + (l - .08) * k), r * 1.15, r))
    return o


def hermite(p0, t0, p1, t1, n=44): u = np.linspace(0, 1, n)[:, None]; return (2 * u ** 3 - 3 * u ** 2 + 1) * p0 + (u ** 3 - 2 * u ** 2 + u) * t0 + (-2 * u ** 3 + 3 * u ** 2) * p1 + (u ** 3 - u ** 2) * t1


# ---------------------------------------------------------------- cutia
def contur(a, r=.085, n=8, m=16):
    """Pătrat cu colțuri rotunde, jumătatea laturii a; pornește din colțul din dreapta-spate."""
    r = min(r, a * .98); P = []; Q = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for k in range(4):
        q = k * math.pi / 2; c = (a - r) * np.array(Q[k], float); e = (a - r) * np.array(Q[(k + 1) % 4], float); u = np.array([math.cos(q + math.pi / 2), math.sin(q + math.pi / 2)])
        P += [c + r * np.array([math.cos(q + math.pi / 2 * j / (n - 1)), math.sin(q + math.pi / 2 * j / (n - 1))]) for j in range(n)] + [c + r * u + (e - c) * j / m for j in range(1, m)]
    return np.array(P)


def inele(rows):
    """Contururi la mărimi și înălțimi diferite, puse unul peste altul: puncte, fețe, coordonate pentru desenul hârtiei."""
    import blup as B
    C = [contur(a) for a, _ in rows]; n = len(C[0]); V = np.vstack([np.c_[c, np.full(n, z)] for c, (_, z) in zip(C, rows)]); per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(contur(SEMI), axis=0), axis=1))]; h = np.r_[0, np.cumsum([abs(z1 - z0) + abs(a1 - a0) for (a0, z0), (a1, z1) in zip(rows[:-1], rows[1:])])]
    return V, B.grid_faces(len(rows), n, True), np.c_[np.tile(per, len(rows)), np.repeat(h, n), np.zeros(len(V))]


def hartie(name, col, buline=(.95, .93, .86), k=3.3, r=.17):
    """Hârtie de cadou cu buline, desenată după coordonatele din repaus („rp”), ca să nu alunece când se îndoaie cutia."""
    import bpy
    import lume as L
    m = L.mat(name, col, .38, .45); N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; sp = N.new("ShaderNodeSeparateXYZ"); K.new(at.outputs["Vector"], sp.inputs[0])

    def M(op, *a):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, x in enumerate(a):
            if hasattr(x, "node"): K.new(x, q.inputs[i])
            else: q.inputs[i].default_value = x
        return q.outputs[0]
    v = M("MULTIPLY", sp.outputs["Y"], k); u = M("ADD", M("MULTIPLY", sp.outputs["X"], k), M("MULTIPLY", M("MODULO", M("FLOOR", v), 2.0), .5)); fu, fv = M("SUBTRACT", M("SUBTRACT", u, M("FLOOR", u)), .5), M("SUBTRACT", M("SUBTRACT", v, M("FLOOR", v)), .5); d = M("SQRT", M("ADD", M("MULTIPLY", fu, fu), M("MULTIPLY", fv, fv)))
    s = N.new("ShaderNodeMapRange"); s.interpolation_type = "SMOOTHSTEP"; s.inputs["From Min"].default_value = r + .02; s.inputs["From Max"].default_value = r - .02; K.new(d, s.inputs["Value"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(s.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (*buline, 1); K.new(mx.outputs[2], b.inputs["Base Color"]); assert bpy; return m


def banda(P, W, lat, grosime=.012):
    """Panglică lată W de-a lungul drumului P; „lat” e direcția lățimii, iar mijlocul e puțin bombat."""
    import blup as B
    P = np.asarray(P, float); lat = np.asarray(lat, float); lat = np.broadcast_to(lat, P.shape); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; nn = np.cross(T, lat); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; S_ = np.linspace(-1, 1, 7); W = np.broadcast_to(np.asarray(W, float), (len(P),))
    V = (P[:, None] + lat[:, None] * (S_[None, :, None] * W[:, None, None] / 2) + nn[:, None] * (grosime * (1 - S_ ** 4))[None, :, None]).reshape(-1, 3); return V, B.grid_faces(len(P), 7)


class Cutie:
    """Cadoul cel mare: cutie de hârtie care se poate umfla și înclina, căptușeală aurie care luminează, capac cu fundă."""
    def __init__(s, c, col=(.010, .40, .44), aur=(1.0, .50, .05)):
        import blup as B
        import bpy
        import lume as L
        s.B = B; s.bpy = bpy; s.o = []; hm = hartie("hartie_mare", col); pm = L.mat("panglica_mare", aur, .26, .8); pm.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .25
        s.inm = L.mat("captuseala", (1.0, .55, .12), .7, 0); b = s.inm.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1.0, .47, .07, 1); b.inputs["Emission Strength"].default_value = 0; s.inm.cycles.emission_sampling = "NONE"; g = SEMI - .037
        E = [(SEMI - .03, 0), (SEMI, .025)] + [(SEMI, z) for z in np.linspace(.06, HC - .02, 26)] + [(SEMI - .006, HC), (SEMI - .031, HC), (g, HC - .02), (g, HC - .06)]; I = [(g, z) for z in np.linspace(HC - .06, .05, 14)] + [(.4, .05), (.02, .05)]
        s.piese = []
        for nume, rows, m in (("cutie_ext", E, hm), ("cutie_int", I, s.inm)):
            V, F, U = inele(rows); me = bpy.data.meshes.new(nume); me.materials.append(m); o = L.obj(c, nume, me); s.piese.append((me, V, F, {"rp": U})); s.o.append(o)
        VV, FF, off = [], [], 0
        for k in range(4):  # panglica de pe fiecare latură
            a = k * math.pi / 2; n = np.array([math.cos(a), math.sin(a), 0]); z = np.linspace(.012, HC - .03, 26); V, F = banda(np.outer(np.ones(len(z)), n * (SEMI + .006)) + np.c_[z * 0, z * 0, z], .30, np.cross(n, [0, 0, 1.0])); VV.append(V); FF.append(F + off); off += len(V)
        me = bpy.data.meshes.new("cutie_panglica"); me.materials.append(pm); s.o.append(L.obj(c, "cutie_panglica", me)); s.piese.append((me, np.vstack(VV), np.vstack(FF), None))
        # capacul: cutiuță întoarsă, panglici în cruce, fundă mare
        s.cap = bpy.data.objects.new("capac_mare", None); c.objects.link(s.cap); s.cap.rotation_mode = "XYZ"

        def pune(nume, V, F, m, attr=None): me = bpy.data.meshes.new(nume); B.set_mesh(me, V, F, attr); me.materials.append(m); o = L.obj(c, nume, me); o.parent = s.cap; s.o.append(o); return o
        q = SCAP - .035; V, F, U = inele([(SCAP - .004, 0), (SCAP, .012)] + [(SCAP, z) for z in np.linspace(.03, HCAP - .03, 6)] + [(SCAP - .008, HCAP - .008), (SCAP - .03, HCAP), (.55, HCAP + .004), (.28, HCAP + .006), (.02, HCAP + .006)]); pune("capac_ext", V, F, hm, {"rp": U}); V, F, U = inele([(SCAP - .004, 0), (q, .0), (q, .02), (q, HCAP - .05), (.4, HCAP - .05), (.02, HCAP - .05)]); pune("capac_int", V, F, s.inm)
        e = SCAP + .006; h = HCAP + .008; drum = np.array([(-e, 0, .01), (-e, 0, h * .5), (-e, 0, h - .03), (-e + .03, 0, h), (-.5, 0, h + .006), (0, 0, h + .010), (.5, 0, h + .006), (e - .03, 0, h), (e, 0, h - .03), (e, 0, h * .5), (e, 0, .01)]); V, F = banda(drum, .31, (0, 1.0, 0)); pune("capac_p1", V, F, pm); V, F = banda(drum[:, [1, 0, 2]], .31, (-1.0, 0, 0)); pune("capac_p2", V, F, pm)
        s.funda = bpy.data.objects.new("funda", None); c.objects.link(s.funda); s.funda.parent = s.cap; s.funda.location = (0, 0, HCAP + .01)

        def fp(nume, V, F): o = pune(nume, V, F, pm); o.parent = s.funda; md = o.modifiers.new("g", "SOLIDIFY"); md.thickness = .022; md.offset = 0; md = o.modifiers.new("n", "SUBSURF"); md.levels = md.render_levels = 1; return o
        for sg in (-1, 1):  # cele două bucle, apoi capetele care atârnă peste marginea din față
            t = np.linspace(0, 1, 40); x = .62 * np.sin(math.pi * t) ** .85; z = .235 * np.sin(2 * math.pi * t); r = math.radians(27); P = np.c_[sg * (x * math.cos(r) - z * math.sin(r)), 0 * t - .02, x * math.sin(r) + z * math.cos(r) + .07]; V, F = banda(P, .13 + .27 * np.sin(math.pi * t) ** .7, (0, 1.0, 0), .03); fp("bucla", V, F)
            K = np.array([(0, -.05, .09), (.16, -.30, .10), (.27, -.62, .055), (.33, -.875, .0), (.37, -.915, -.13), (.41, -.93, -.33), (.47, -.95, -.50)]); u = np.linspace(0, len(K) - 1, 30); P = np.c_[[np.interp(u, np.arange(len(K)), K[:, i]) for i in range(3)]].T; P[:, 0] *= sg; V, F = banda(P, .17 + .07 * u / 6, np.array([.93, -.36 * sg, 0]), .012); fp("capat", V, F)
        o = pune("nod", *_bila(.135), pm); o.parent = s.funda; o.location = (0, -.03, .10); o.scale = (1.0, 1.0, .92)

    def deforma(s, V, q):
        x, y, z = (V[:, i].astype(float).copy() for i in range(3)); h = z / HC; k = 1 + (1 / math.sqrt(q["sz"]) - 1) * 1.25 * np.sin(np.clip(h, 0, 1) * math.pi) ** .8; x *= k; y *= k
        for a, amp in q["umf"]:
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); p = (x * c + y * d) / SEMI; l = (-x * d + y * c) / SEMI; g = np.exp(-(l / .66) ** 2) * np.exp(-((h - .50) / .34) ** 2) * np.clip((p - .2) / .8, 0, 1); x += c * amp * g; y += d * amp * g
        z = z * q["sz"]; a = q["tilt"]
        if a: px = SEMI * (1 if a > 0 else -1); X = x - px; x, z = px + X * math.cos(a) + z * math.sin(a), -X * math.sin(a) + z * math.cos(a)
        return np.stack([x + CU[0], y + CU[1], z + q["hop"]], 1)

    def rama(s, q):
        """Marginea de sus: mijlocul și axele ei (pentru capac)."""
        l, r, f, b = s.deforma(np.array([(-SEMI, 0, HC), (SEMI, 0, HC), (0, -SEMI, HC), (0, SEMI, HC)], float), q); c = (l + r + f + b) / 4; X = (r - l) / np.linalg.norm(r - l); Y = b - f; Y = Y - X * (Y @ X); Y /= np.linalg.norm(Y); return c, np.stack([X, Y, np.cross(X, Y)], 1)

    def capac(s, f, q):
        """Capacul așezat pe cutie, deschis cu unghi(f) în jurul muchiei din spate: (poziția, matricea)."""
        c, A = s.rama(q); u = math.radians(unghi(f)); sus = -.225 + .225 * float(net(unghi(f) / 24)); h = np.array([0, SCAP, 0.0]); Rx = np.array([[1, 0, 0], [0, math.cos(-u), -math.sin(-u)], [0, math.sin(-u), math.cos(-u)]]); p = h - Rx @ h + np.array([0, 0, sus]); return c + A @ p, A @ Rx


def _bila(r, n=20):
    import blup as B
    a = np.linspace(0, math.pi, n); b = np.linspace(0, 2 * math.pi, 2 * n, endpoint=False); V = np.array([[r * math.sin(i) * math.cos(j), r * math.sin(i) * math.sin(j), r * math.cos(i)] for i in a for j in b]); return V, B.grid_faces(n, 2 * n, True)


# ---------------------------------------------------------------- mâna care se strecoară
MANA = [(57, (-.12, -1.10, 1.05)), (60, (-.02, -1.20, 1.52)), (63, (.02, -1.24, 1.60)), (66, (.10, -1.26, 1.98)), (72, (.34, -1.30, 2.36)), (78, (.62, -1.34, 2.30)), (84, (.98, -1.38, 2.42)), (87, (1.10, -1.40, 2.30)), (90, (1.12, -1.40, 2.14)), (96, (1.02, -1.42, 2.34)), (102, (.74, -1.42, 2.22)), (108, (.60, -1.42, 2.40)), (114, (.34, -1.42, 2.02)),
        (120, (.10, -1.50, 1.535)), (123, (.24, -1.50, 1.82)), (126, (.40, -1.50, 1.535)), (129, (.54, -1.50, 1.82)), (132, (.70, -1.50, 1.535)), (135, (.46, -1.62, 1.86)), (139, (.08, -1.80, 1.62)), (143, (-.06, -1.86, 1.24))]
_mx, _my, _mz = (tr(*[(a, p[i]) for a, p in MANA]) for i in range(3))


class Scene(R.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import blup as B
        import bpy
        import lume as L
        import odaie as O
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.O, s.bpy, s.M, s.V = B, L, O, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; O.BRAD = (1.95, 1.72); O.build(sc); s.lum = O.lumini_; s.b = B.Blup(c); L.setup(sc, w, h, spp, look); s.jig = {}; s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .18
        for o, (x, y) in zip([o for o in bpy.data.objects if o.name.startswith("cadou")], ((3.25, -.55), (2.72, -1.25), (3.30, -.50), (2.30, -1.95))): o.location[:2] = x, y  # loc pentru cadoul cel mare
        s.brad = O.brad(c); s.brad.scale = (.80,) * 3; s.bec, s.becuri, s.fir = O.luminite(c, s.brad); s.ninge = O.ninsoare(c); s.stea = O.stea(c); s.stea.parent = s.brad; s.stea.location = (0, 0, O.VARF + .27); rng = np.random.default_rng(8); K = [("rosu", "simplu"), ("auriu", "simplu"), ("turcoaz", "buline"), ("alb", "dungi"), ("mov", "simplu"), ("portocaliu", "buline"), ("roz", "simplu")]
        for i in range(38): t = (i + .5) / 38; z = .95 + (O.VARF - 1.6) * t ** .85; g = O.Glob(c, rng.uniform(.105, .155), *K[i % 7]); g.e.parent = s.brad; a = 2.39996 * i; g.e.location = (O.raza(z) * .98 * math.cos(a), O.raza(z) * .98 * math.sin(a), z)
        s.cut = Cutie(c); me = bpy.data.meshes.new("brat"); me.materials.append(s.b.mat); s.brat = L.obj(c, "brat", me); s.key = L.key(sc, c, [*s.b.parts.values(), *s.b.eyes, s.brat, *(o for o in s.cut.o if "_int" not in o.name)])
        fc = bpy.data.collections.new("fara_captuseala"); s.lum[2].light_linking.receiver_collection = fc  # lampa bradului stă chiar lângă capacul deschis și lângă mâna care-l trage: nu le atinge
        for o in (*(o for o in s.cut.o if "_int" in o.name), s.brat): fc.objects.link(o); fc.collection_objects[-1].light_linking.link_state = "EXCLUDE"
        s.aur = L.light(sc, c, "AREA", 0, (*CU, .55), (*CU, 3), 1.1, (1, .66, .24)); s.fata = L.light(sc, c, "AREA", 0, (CU[0] - .25, CU[1] - .35, 1.75), (BLUP0[0] + .3, BLUP0[1] - .6, 1.25), .8, (1, .64, .22)); s.fata.visible_glossy = False
        cul = [(1.0, .50, .05), (1.0, .16, .36), (.010, .42, .47), (.95, .93, .88), (.34, .05, .62), (1.0, .20, .012)]; rng = np.random.default_rng(3); s.conf = []
        for i in range(150): q = cul[i % 6]; o = L.obj(c, "confetti", bpy.data.meshes.get(f"conf{i % 6}") or L.rbox(.135, .010, .075, L.mat(f"conf{i % 6}", q, .35, .4), .004, f"conf{i % 6}", 1), (0, 0, -30)); a = rng.uniform(0, 2 * math.pi); s.conf.append((o, a, rng.uniform(.5, 4.2), rng.uniform(4.0, 10.5), rng.uniform(.75, 1.35), rng.uniform(0, 6.28), rng.uniform(4, 11), rng.uniform(-1.2, 1.2)))
        m = L.mat("scanteie", (1.0, .62, .10), .4, 0); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1.0, .60, .12, 1); b.inputs["Emission Strength"].default_value = 7; m.cycles.emission_sampling = "NONE"; me = bpy.data.meshes.new("scanteie"); V, F = _bila(1.0, 8); B.set_mesh(me, V, F, None); me.materials.append(m)
        rng = np.random.default_rng(12); s.scant = [(L.obj(c, "scanteie", me, (0, 0, -30)), rng.uniform(-.60, .60), rng.uniform(-.60, .30), rng.uniform(150, 236), rng.uniform(26, 44), rng.uniform(.9, 1.7), rng.uniform(.020, .038), rng.uniform(0, 6.28)) for _ in range(30)]
        s.stl = 0.0; s.vizibile = s.becuri; s.halo = (0, 0)

    # ---- corpul strâns: în cutie sau lipit de ea
    def strans(s, f, sh, q):
        M = s.rot(q); Mi = np.array(M.inverted()); M = np.array(M); n = sh["n"]; c = cutia(f); zr = HC * c["sz"] + c["hop"]

        def post(v):
            w = v @ M[:3, :3].T + M[:3, 3]
            if n == "vrea": w = pe_perete(w, CU[0] - SEMI - .012, 1.52)
            elif n == "sare":
                if f < 227: return v
                w = in_cutie(w, zr)
            elif n in ("intra", "ochi", "surpriza"): w = in_cutie(w, zr)
            else: return v
            return w @ Mi[:3, :3].T + Mi[:3, 3]
        return post

    def poza(s, f, sh, q, say=None):
        if sh["n"] not in s.jig: s.jig[sh["n"]] = R.jiggle(sh)
        js, jb = s.jig[sh["n"]].get(int(f), (0, 0)); p = s.pose(q, js, jb, say); p.post = s.strans(f, sh, q)
        if sh["n"] == "mana": p.brat = s.brat_din_corp(f, q, p)
        return p

    def pe_dos(s, W, M, p):
        """Din lume înapoi pe corpul în repaus (deformarea e aproape identitate, deci câțiva pași ajung)."""
        Mi = np.array(M.inverted()); W = np.atleast_2d(np.asarray(W, float)); T_ = W @ Mi[:3, :3].T + Mi[:3, 3]; v = T_.copy()
        for _ in range(8): v = v + (T_ - s.B.deform(v, p))
        return v

    def brat_din_corp(s, f, q, p):
        """Mâna care se strecoară: de la umăr până la ținta din cadrul f, ca un furtun de jeleu crescut din corp."""
        a, h0 = s.B.arm_pts(1, q["armR"], q["fR"])
        if not 57 <= f <= 172: return None
        if f < 143: w = np.array([_mx(f), _my(f), _mz(f)])
        else: P, A = s.cut.capac(min(f, 161), cutia(f)); w = P + A @ np.array([-SCAP - .04, -SCAP + .12, .10])
        h = s.pe_dos(w, s.rot(q), p)[0]; k = float(net((f - 57) / 3) * net((172 - f) / 10)); h = h0 + (h - h0) * k; L_ = float(np.linalg.norm(h - a)); d0 = (h0 - a) / np.linalg.norm(h0 - a); jos = float(net((f - 110) / 8) * net((140 - f) / 5)); ax = (np.array(s.rot(q).inverted()) @ np.array([0, 1.0, 0, 0]))[:3]; t1 = np.array([.60, -.15, .05]) * (1 - jos) + np.array([.42, -.05, -.62]) * jos; t1 = t1 / np.linalg.norm(t1); t1 = d0 + (t1 - d0) * k; P = hermite(a, d0 * L_ * 1.5, h, t1 * L_ * .9, 16); u = np.linspace(0, 1, 16); return 1, P, .125 + .045 * net((u - .70) / .22), palma(h, P[-1] - P[-3], ax, k, -1, .92 + .22 * math.sin(f * .85))

    def corp(s, f, sh): q = R.params(f, sh); return s.rot(q), s.poza(f, sh, q), q

    def capac(s, f, sh, C):
        """Unde e capacul: pe cutie sau, după ce scoate capul, pe el (ca o pălărie)."""
        q = cutia(f); p, A = s.cut.capac(f, q); n = sh["n"]
        if n == "surpriza" or (n == "ochi" and f >= 357):
            v = s.pe_corp(C, [(0, 0, 1.95), (0, 0, 1.55), (.25, 0, 1.80)]); up = (v[0] - v[1]) / np.linalg.norm(v[0] - v[1]); an = 0.0; e = 0.0
            if n == "surpriza": u = (f - 398) / 13; e = 1.25 * 4 * u * (1 - u) if 0 < u < 1 else 0.0; an = .15 + (.55 * math.sin(u * math.pi) if 0 < u < 1 else 0) + (.22 * math.exp(-.16 * (f - 411)) * math.sin(.75 * (f - 411)) if f > 411 else 0)
            Ry = np.array([[math.cos(an), 0, math.sin(an)], [0, 1, 0], [-math.sin(an), 0, math.cos(an)]]); Z = Ry @ up; X = np.array([1.0, 0, 0]); X = X - Z * (X @ Z); X /= np.linalg.norm(X); H_ = np.stack([X, np.cross(Z, X), Z], 1); ph = v[0] - Z * (HCAP - .075) + np.array([0, 0, e])
            if n == "surpriza" or ph[2] > p[2]: return ph, H_
        return p, A

    def brat_la(s, f, sh):
        """Mâinile care ies din cutie, bâjbâie după capac și îl trag la loc: [(drum, raze, degete)]; gol = nu e nevoie de ele."""
        if sh["n"] != "intra" or not 271 <= f < 288: return []
        p, A = s.cut.capac(f, cutia(f)); o = []
        for l in (-1, 1):
            t = f - (271 if l < 0 else 272)
            if t < 0: continue
            b = np.array([CU[0] + l * .40, CU[1] + .05, .62]); k = float(net((t + 1) / 4)); sus = np.array([CU[0] + l * .52 + .13 * math.sin(t * 1.25) * k, CU[1] - .12, 2.02 + .10 * math.sin(t * 1.9)]); m = b + (sus - b) * k; e = float(net((t - 3.5) / 3.5)); g = p + A @ np.array([l * .44, -SCAP + .03, -.06])
            h = m + (g - m) * e; jos = float(net((f - 284.6) / 2.4)); h = h + (np.array([CU[0] + l * .40, CU[1] - .20, 1.0]) - h) * jos; L_ = float(np.linalg.norm(h - b)); t0 = np.array([l * .30, -.10, 1.0]); t1 = np.array([l * .25, -.10, 1.0]) * (1 - e) + (A @ np.array([-l * .10, -.80, .55])) * e
            P = hermite(b, t0 * L_ * 1.15, h, t1 * L_ * .7, 20); u = np.linspace(0, 1, 20); o.append((P, .100 + .050 * net((u - 1 + .34 / max(L_, .34)) / (.20 / max(L_, .20))), palma(h, t1, k=k * (1 - .85 * jos), parte=-l, desf=1.0 + .25 * math.sin(t * 1.6))))
        return o

    def plasa_bratelor(s, Q, h=.02):
        """Brațele de jeleu ca o singură suprafață (același material ca trupul)."""
        T_ = np.vstack([p for p, _, _ in Q]); lo, hi = T_.min(0) - .5, T_.max(0) + .5; X, Y, Z = np.meshgrid(*[np.arange(a, b, h, dtype=np.float32) for a, b in zip(lo, hi)], indexing="ij"); d = np.full(X.shape, 9.0, np.float32)
        for q in Q: d = np.minimum(d, s.B.sd_brat(X, Y, Z, *q))
        return s.B.polygonise(d, lo.astype(np.float32), h)

    def frame(s, f, balls=None, say=None, h=.02):
        sh = shot_at(f); q = R.params(f, sh); n = sh["n"]; L, O = s.L, s.O; p = s.poza(f, sh, q, say.get(f) if say else None); s.b.pose(p, h); s.b.colour("roz"); r = s.b.root; r.rotation_mode = "ZYX"; r.animation_data_clear()
        for d in (-.25, .25, 0):
            k = R.params(min(max(f + d, sh["a"]), sh["b"] - 1e-3), sh); r.location = (k["x"], k["y"], k["z"] + .035); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3
            if s.blur: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]
        if POC <= f < 359: r.animation_data_clear(); r.location = (0, 0, -30)
        C = s.corp(f, sh); c = cutia(f)
        for me, V, F, at in s.cut.piese: s.B.set_mesh(me, s.cut.deforma(V, c), F, at)
        lum = lumina(f); s.cut.inm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .03 + .17 * lum; s.aur.data.energy = 12 * lum * (1 - .84 * float(net((f - 262) / 9)) if n == "intra" else 1); s.fata.data.energy = (36 if n == "mana" else 36 - 24 * float(net((f - 216) / 5))) * lum if n in ("mana", "sare") else 0

        def cap(t): P, A = s.capac(t, sh, s.corp(t, sh)); return P, tuple(s.M(A.tolist()).to_euler("XYZ"))
        s.pune(s.cut.cap, f, sh, cap); Q = s.brat_la(f, sh)
        if not Q: s.brat.data.clear_geometry()
        else: V, F = s.plasa_bratelor(Q, h); s.B.set_mesh(s.brat.data, V, F, {"gura": np.ones(len(V), np.float32), "obraz": np.zeros(len(V), np.float32), "rz": np.full(len(V), .5, np.float32), "rp": V})
        for o, a, vr, vz, vt, ph, w, la in s.conf:
            def zb(t, a=a, vr=vr, vz=vz, vt=vt, ph=ph, w=w, la=la):
                t = (t - POP - 1.5) / FPS
                if t < 0: return None
                e = (1 - math.exp(-2.4 * t)) / 2.4; c_ = np.array([CU[0] + math.cos(a) * vr * e + .10 * la * math.sin(3 * t + ph), CU[1] + math.sin(a) * vr * e * (1.25 if math.sin(a) < 0 else .5) - .1, max(.02, 1.5 + vz * e - vt * 1.25 * t)])
                if np.linalg.norm((c_ - np.array([CU[0], CU[1], 2.0])) / np.array([1.25, 1.0, 1.15])) < 1 or (abs(c_[0] - CU[0]) < .9 and abs(c_[1] - CU[1]) < .9 and c_[2] < 1.4): return None  # nu trece prin Blup sau prin cutie
                return c_, (w * t + ph, .8 * math.sin(2.5 * t + ph), 1.7 * w * t)
            s.pune(o, f, sh, zb)
        for o, x, y, t0, dur, h, rz, ph in s.scant:
            u = (f - t0) / dur; viu = 0 < u < 1 and not (f > 229 and u < (231 - t0) / dur + .02 and f - t0 < 4); k = rz * math.sin(math.pi * min(1, max(0, u))) ** .6 * (.75 + .25 * math.sin(.9 * f + ph)); o.location = (CU[0] + x + .10 * math.sin(.16 * f + ph), CU[1] + y, HC - .15 + h * u ** .8) if viu else (0, 0, -30); o.scale = (max(k, .001),) * 3
        # luminile: seara doar bradul și luna; la „clic” se aprinde lampa
        noapte = f < LUMINA; dim = .30 if noapte else (.80 if n == "surpriza" else .95); w = 1.0 if (f // 12) % 2 == 0 else .55; s.halo = (2.6 * w, 2.6 * (1.55 - w)); s.stl = .8 if noapte else .4
        for m, v in zip(s.bec, s.halo): m.node_tree.nodes["EM"].inputs[1].default_value = v
        for o, e in zip(s.lum, O.ENERGII): o.data.energy = e * dim if e > 300 else e * (1.15 if noapte else 1)
        s.lum[2].data.energy = 190 if noapte else 90; s.sc.world.node_tree.nodes["Background"].inputs[1].default_value = O.AMBIENT * dim; O.fulgi(s.ninge, f / FPS); loc, tgt, lens = sh["cam"](f); L.camera(s.sc, loc, tgt, lens, sh["foc"](f), sh["fst"]); k = C[0] @ s.V((0, -.6, 1.1)); k.z = max(k.z, 1.0); L.aim(s.key, k + s.V((-1.8, -4.5, 2.2)), k); s.key.data.energy = 105 if noapte else 170; s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
