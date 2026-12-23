"""„Când îi iei cea mai tare jucărie”: dimineața de Crăciun. Din cutie sare un robot cu luminițe, Blup rămâne cu gura căscată…
apoi ia robotul de antenă, îl pune deoparte și îmbrățișează cutia. „Vrum, vrum!” Robotul se uită la cameră, clipește, iar la
urmă sare și el în cutie. 19 s la 24 cadre/s, pe tact de 120 (12 cadre), pe „Marșul” din „Spărgătorul de nuci”. Doar
replicile se randează separat pentru română și engleză.

  python jucarie.py cadre - DIR 0:456:20+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
import brad as R  # noqa: E402
import cadou as C  # noqa: E402  (cutia, capacul, jeleul strâns, odaia)
from brad import lin  # noqa: E402
from cadou import CU, HC, HCAP, SEMI, bataie, hermite, in_cutie, net, palma, pe, pe_perete  # noqa: E402
from tobogan import FPS, D, frames, spune, tr  # noqa: E402

FINAL = 456
VOCI = ("culori", "jucarie")
SAY = (("wow", 87), ("cutie", 158), ("vrum", 206), ("vrum", 402))
BUM, UAU, IMB, START, CURSA, ROB, AMAN = 12, 84, 156, 204, 252, 300, 396
CU0, BLUP0, RX, RY = (.92, -1.05), (-.94, -.80), 2.15, -1.0  # cutia, Blup, robotul singur
JOS = (2.14, -2.02)  # unde e lăsat robotul


# ---------------------------------------------------------------- cutia: pe unde merge și cum tremură
_x3 = tr((START, -1.75), (228, -1.75), (233, -1.45), (239, -.45), (246, 1.55), (252, 3.9))
_x6 = tr((AMAN, -3.3), (400, -3.0), (440, 2.4), (447, 3.8), (456, 7.6))


def cu(t):
    """Mijlocul cutiei la cadrul t."""
    if t < START: return np.array(CU0)
    if t < CURSA: return np.array([float(_x3(t)), -1.30])
    if t < ROB: return np.array([-4.3 + 8.4 * (t - CURSA) / 48, -1.32 + .16 * math.sin((t - CURSA) / 24 * math.pi)])
    if t < AMAN: return np.array([RX - 3.6 + 7.2 * (t - 303) / 18, -2.40]) if t < 323 else np.array([RX + 3.6 - 7.2 * (t - 326) / 18, -2.40])
    return np.array([float(_x6(t)), -1.30])


_sz1 = tr((BUM - .5, .90), (13.5, 1.14), (17, .90), (20, 1.05), (24, 1.0), (35, 1.0), (37, .94), (41, 1.0), (47, 1.0), (49, .94), (53, 1.0), (59, 1.0), (61, .94), (65, 1.0))
_ti3 = tr((204, 0), (207, -3), (211, 0), (216, -4), (222, 0), (226, 4), (229, 5), (234, -13), (243, -7), (252, -2))
_sz6 = tr((AMAN - 1, 1.0), (397.5, .76), (401, 1.10), (405, .95), (409, 1.0))


def cutia(f):
    """Forma cutiei: tremură de nerăbdare, sare capacul, turează „motorul”, se apleacă în viraje, saltă pe timp."""
    sz, hop, ti, U = 1.0, 0.0, 0.0, []; b = (f % 12) / 12
    if f < BUM: sz = 1 + .035 * math.sin(f * 2.7) - .10 * float(net((f - 8) / 4)); ti = 2.2 * math.sin(f * 2.1); U = [(180, .05 + .04 * math.sin(f * 2.7)), (0, .05 + .04 * math.sin(f * 2.7)), (-90, .04)]
    elif f < IMB: sz = float(_sz1(f))
    elif f < START: k = math.exp(-.22 * (f - 157)) if f > 157 else 0; sz = 1 - .05 * k + .02 * math.sin((f - 156) / 12 * 2 * math.pi) * float(net((f - 180) / 6)); U = [(180, -.05 * float(net((f - 157) / 3)))]
    else:
        plin = 1.0 if f >= 228 else float(max(net((f - 205) / 2) * net((212 - f) / 3), net((f - 214) / 2) * net((226 - f) / 3))); sz = 1 + .030 * plin * math.sin(f * 2.6); ti = float(_ti3(f)) if f < CURSA else 0.0; U = [(180, .035), (0, .035), (-90, .03)]
        if f >= CURSA and not ROB <= f < AMAN: ti = 5.0 * math.sin((f - CURSA) / 24 * math.pi + .4); hop = .16 * abs(math.sin(b * math.pi)) ** 1.3; sz *= 1 - .07 * math.exp(-((b if b < .5 else b - 1) / .10) ** 2)
        if f >= AMAN: sz *= float(_sz6(f)); hop *= float(net((f - 404) / 6))
        if ROB <= f < AMAN: ti = -7.0 if f < 323 else 7.0; hop = .06 * abs(math.sin(f * .8))
    return dict(sz=sz, tilt=D(ti), hop=hop, umf=U)


def lipit(w, xp, zs, d=.40, moale=.62):
    """Ca pe_perete, dar peste marginea cutiei capul se revarsă rotund, nu cu colț."""
    o = w[:, 0] - (xp - d); x = np.where(o > 0, xp - d + d * (1 - np.exp(-np.maximum(o, 0) / d)), w[:, 0]); q = w.copy(); q[:, 0] += (x - w[:, 0]) * (1 - net((w[:, 2] - zs) / moale)); return q


def lumina(f):
    """Lumina aurie din cutie, când sare capacul."""
    if f < BUM: return .35
    if f < UAU: return 1.0 - .45 * float(net((f - 40) / 30))
    return .55 if f < IMB else (.40 if f < START else 0.0)


# ---------------------------------------------------------------- mâna lui Blup pe antena robotului
MANA = [(108, (-.10, -1.30, 1.40)), (113, (.30, -1.45, 2.65)), (118, (.88, -1.35, 3.46)), (120.5, (.92, -1.08, 3.19)), (122.5, (.93, -1.12, 3.40)), (124.5, (.92, -1.08, 3.19)), (126.5, (.93, -1.12, 3.40)), (128.5, (.92, -1.05, 3.19)), (133, (.92, -1.05, 3.19)), (140, (1.02, -1.15, 3.74)), (145, (1.55, -1.55, 3.84)), (150, (2.08, -1.95, 3.40)), (156, (*JOS, 2.02))]
_mx, _my, _mz = (tr(*[(a, p[i]) for a, p in MANA]) for i in range(3))


def mana(t): return np.array([float(_mx(t)), float(_my(t)), float(_mz(t))])
DESF = tr((108, 1.0), (112, 1.60), (119, 1.70), (129, 1.60), (132.5, .72), (156, .72))


# ---------------------------------------------------------------- robotul
def misca(t, k): return [2.6 if (int(t) // 4) % 3 == i else .25 for i in range(3)] if k else [.25] * 3


def brat_r(l, k, u=0.0): """Mâna robotului: k = 0 jos, 1 sus; u o leagănă."""; return (l * (.66 + .28 * k), -.10 - .12 * math.sin(k * math.pi), .10 + .92 * k + u)


_z1 = tr((12, -.75), (15.5, .20), (19, .06), (34, .06), (37.5, .64), (41, .54), (46, .54), (49.5, 1.04), (53, .94), (58, .94), (61.5, 1.25), (65, 1.15), (84, 1.15))
_h1 = tr((21, 0), (23.5, -.75), (26.5, -.75), (28, .75), (30.5, .75), (33, 0))
_h2 = tr((156, .25), (162, 0), (165, -.70), (178, -.70), (181, 0), (204, 0))
_l2 = tr((156, 0), (164, 0), (176, 0), (180, .42), (186, .42), (187.5, 1), (189, .42), (193, .42), (194.5, 1), (196, .42), (204, .42))
_h5 = tr((300, 0), (303, -.10), (306, -.80), (309, -.75), (313, 0), (318, .80), (326, .85), (330, .80), (335, 0), (340, -.80), (346, -.80), (349, 0), (374, 0), (378, -.30), (396, -.30))
_l5 = tr((300, .42), (305, .30), (310, .05), (322, .05), (345, .10), (349, .42), (352, .42), (353.5, 1), (355, .42), (358, .42), (360, 0), (396, 0))
_s5 = tr((359, 1), (361, 1.07), (364, 1), (372, 1), (381, .74), (384, .76), (386, 1.22), (396, 1.05))
_z5 = tr((384, 0), (386, .35), (390, 2.2), (396, 4.9))
_z6 = tr((396, 1.95), (399, .46), (402, .92), (406, .68), (410, .78))


def robotul(f):
    """Poza robotului la cadrul f (vezi robot.STA); None = nu se vede."""
    b = math.sin((f % 24) / 24 * 2 * math.pi)
    if f < BUM: return None
    if f < UAU:
        k1, k2 = float(net((f - 35) / 4)), float(net((f - 47) / 4)); g = float(net((f - 60) / 4)); d = b * g; w = [2.6 if f >= 72 + 0 * i else .25 for i in range(3)] if f < 76 else misca(f, f >= 72)
        return dict(x=CU0[0], y=CU0[1] + .05, z=float(_z1(f)), hz=float(_h1(f)), ty=.09 * d, hy=-.10 * d, aL=brat_r(-1, k1, .16 * d), aR=brat_r(1, k2, -.16 * d), lid=float(tr((12, 1), (18, 1), (21, 0))(f)), pupil=float(tr((59, 1), (62, 1.25), (70, 1.1))(f)), lz=.10, b0=w[0], b1=w[1], b2=w[2], gura=2.0 if f >= 60 and (f // 6) % 2 == 0 else .2, ant=3.0 if f >= 60 else .3, anty=.25 * math.sin(f * 1.1) * math.exp(-.06 * (f - 14)))
    if f < IMB:
        w = misca(f, f < 131)
        if f < 132: u = float(net((f - 118) / 3)); s_ = float(net((f - 129) / 2)); return dict(x=CU0[0], y=CU0[1] + .05, z=1.15 - .05 * sum(math.exp(-((f - t) / 1.0) ** 2) for t in (120.5, 124.5, 128.5)), sz=1 + .02 * b, ty=.07 * b * (1 - u), hy=-.08 * b * (1 - u), hx=-.16 * u, aL=brat_r(-1, .52 - .3 * u, .10 * b), aR=brat_r(1, .95 - .5 * u, .12 * b), lid=0.0, lidlow=.55 * (1 - u), lz=.2 + .7 * u, pupil=1.05 - .35 * s_, b0=w[0], b1=w[1], b2=w[2], gura=1.6 if (f // 6) % 2 == 0 and u < .5 else .2, ant=3.0 - 1.8 * u)
        h = mana(f); a = .30 * math.sin((f - 133) * .52) * float(net((f - 134) / 5) * net((157 - f) / 6)); L_ = 1.875; w = math.sin(f * 1.5); return dict(x=h[0] - L_ * math.sin(a), y=h[1], z=h[2] - .16 - L_ * math.cos(a), ry=a, lid=0.0, pupil=.62, lz=.55, lx=.3 * math.sin(f * .5), aL=(-.88, -.12, .50 + .34 * w), aR=(.88, -.12, .50 - .34 * w), clL=1.0, clR=1.0, ant=1.2, gura=1.4 if (f // 3) % 2 else .2)
    if f < START:
        t = f - IMB; e = math.exp(-.20 * t); return dict(x=JOS[0], y=JOS[1], z=0.0, sz=1 - .24 * math.exp(-.33 * t) * math.cos(.85 * t), ry=.07 * e * math.sin(.8 * t), rz=D(-6), hz=float(_h2(f)), lx=float(tr((160, 0), (164, -.85), (177, -.85), (180, 0))(f)), lz=0.0, lid=float(_l2(f)), pupil=float(tr((156, .7), (166, 1.0))(f)), aL=brat_r(-1, 0, .16 * e * math.sin(.9 * t)), aR=brat_r(1, 0, -.16 * e * math.sin(.9 * t)), anty=.55 * e * math.sin(1.1 * t), ant=.25)
    if f < ROB: return None
    if f < AMAN:
        v1, v2 = math.exp(-((f - 314) / 4.0) ** 2), math.exp(-((f - 336) / 4.0) ** 2); idee = float(net((f - 359) / 2)); sr = float(net((f - 384) / 2)); an = .40 * (v1 - v2); w = misca(f, f >= 372); ap = float(net((f - 373) / 6) * net((386 - f) / 2))
        return dict(x=RX, y=RY - .5 * sr, z=float(_z5(f)) if f > 384 else 0.0, sz=float(_s5(f)), ty=.16 * (v1 - v2) - .10 * ap, hz=float(_h5(f)), hy=.06 * (v1 - v2), hx=.10 * ap, lx=float(np.clip(1.1 * _h5(f), -.9, .9)) * float(net((372 - f) / 6)), lz=.1 * idee, lid=float(_l5(f)), pupil=1 + .22 * idee, anty=an + .35 * math.sin((f - 359) * 1.1) * math.exp(-.15 * abs(f - 359)) * idee, ant=.25 + 4.0 * idee, b0=w[0], b1=w[1], b2=w[2], gura=.2 + 2.0 * idee * ((f // 4) % 2),
                    aL=brat_r(-1, .16 * v2 + 1.0 * sr, -.06 * ap), aR=brat_r(1, .16 * v1 + .95 * float(net((f - 360) / 3) * net((374 - f) / 4)) + 1.0 * sr, -.06 * ap))
    c = cu(f); q = cutia(f); w = misca(f, True); return dict(x=c[0] + .40, y=c[1] - .34, z=float(_z6(f)) * q["sz"] + q["hop"], rz=D(8), ty=.08 * b, hy=-.10 * b, aL=brat_r(-1, .98, .20 * b), aR=brat_r(1, .98, -.20 * b), lz=.1, lidlow=.55, pupil=1.12, anty=-.22 + .14 * math.sin(f * .9), ant=3.0, b0=w[0], b1=w[1], b2=w[2], gura=2.0 if (f // 6) % 2 == 0 else .3)


# ---------------------------------------------------------------- planurile
def shots():
    S = []; vb = lambda t: .018 * math.sin(t * 2.7) if t < BUM else 0.0  # noqa: E731  (tremură de nerăbdare)
    # 1. Cadoul tremură, Blup la fel. POC: capacul zboară, robotul iese pas cu pas, pe fanfară
    S.append(dict(n="bum", a=0, b=UAU, cam=lambda t: ((.0, lin(t, 0, 84, -9.9, -9.5), 1.90), (.0, 0, 2.22), 45), foc=lambda t: (.2, -1.6, 1.7), fst=3.0, tr=dict(
        x=lambda t: float(pe((0, -.56), (11, -.56), (15, -1.02), (22, -.98), (84, -.94))(t)) + vb(t), y=pe((0, -.80)), rz=pe((0, D(27)), (11, D(27)), (15, D(12)), (84, D(16))), ry=pe((0, D(7)), (11, D(7)), (15, D(-11)), (24, D(-3)), (84, D(-3))),
        sz=lambda t: float(pe((0, 1.0), (7, .97), (11, .90), (14, 1.16), (18, .95), (23, 1.0), (84, 1.0))(t)) + (bataie(t, .022) if t > 34 else vb(t) * 1.2), lx=pe((0, .55), (12, .55), (16, .62), (84, .66)), lz=pe((0, .30), (12, .35), (17, .22), (36, .26), (40, .42), (52, .55), (64, .66), (84, .66)),
        pupil=pe((0, 1.22), (11, 1.25), (13, .70), (22, .82), (60, 1.0), (72, 1.15), (84, 1.22)), open=pe((0, .62), (11, .50), (14, 1.0), (24, .35), (36, .55), (48, .72), (60, .92), (84, 1.05)), smile=pe((0, 1.15), (12, 1.1), (16, .5), (36, .8), (84, .9)), round=pe((11, 0), (14, .55), (26, .55), (60, .25), (84, .25)), brow=pe((0, .85), (12, .8), (15, 1.35), (30, 1.0), (60, 1.25), (84, 1.3)),
        lid=pe((0, 0), (26, 0), (28, 1), (30, 0), (54, 0), (56, 1), (58, 0)), armL=pe((0, .55), (11, .60), (15, 1.10), (24, .55), (60, .62), (84, .70)), armR=pe((0, .35), (11, .35), (15, 1.0), (24, .45), (60, .60), (84, .70)), fL=pe((0, .8), (11, .8), (15, .2), (30, .5), (84, .55)), fR=pe((15, .2), (30, .5), (84, .55)), cheek=pe((0, .25), (11, .3), (14, 0)))))
    # 2. „Uau!”… dar privirea îi alunecă în jos. Mâna prinde robotul de antenă și îl mută
    S.append(dict(n="uau", a=UAU, b=IMB, cam=lambda t: ((lin(t, 128, 154, .02, .88), lin(t, 84, 130, -9.0, -8.8) - lin(t, 128, 154, 0, .9), 1.95), (lin(t, 128, 154, .02, .88), 0, 2.28), 45), foc=lambda t: (.0, -1.6, 1.8), fst=3.0, tr=dict(
        x=pe((84, BLUP0[0]), (106, BLUP0[0]), (112, -.78), (156, -.72)), y=pe((84, BLUP0[1])), rz=pe((84, D(16)), (106, D(16)), (111, D(22)), (156, D(24))), ry=pe((84, D(-3)), (104, D(-2)), (112, D(8)), (156, D(9))),
        sz=lambda t: float(pe((84, .96), (88, 1.08), (93, 1.0), (103, 1.0), (106, .95), (110, 1.03), (156, 1.0))(t)) + bataie(t, .020), lx=pe((84, .66), (102, .66), (106, .60), (156, .62)), lz=pe((84, .66), (101, .66), (107, -.20), (156, -.24)), pupil=pe((84, 1.2), (102, 1.15), (107, 1.32), (116, 1.42), (156, 1.42)),
        open=pe((84, .95), (90, .9), (102, .55), (108, .25), (118, .30), (156, .34)), smile=pe((84, .9), (106, 1.0), (116, 1.3), (156, 1.35)), round=pe((84, .3), (96, .2), (106, .55), (114, .05), (156, 0)), brow=pe((84, 1.3), (103, 1.0), (108, 1.25), (156, .95)), lid=pe((98, 0), (100, 0), (102, 1), (104, 0), (134, 0), (136, 1), (138, 0)), armL=pe((84, .72), (106, .5), (114, .45), (156, .45)), armR=pe((84, .72), (106, .55), (110, .75), (156, .75)), fL=pe((84, .5), (156, .7)), fR=pe((84, .5), (156, .5)), cheek=pe((108, 0), (118, .30)))))
    # 3. „O cutie!” O îmbrățișează. Robotul se uită la ei, apoi la cameră
    S.append(dict(n="imbr", a=IMB, b=START, cam=lambda t: ((.74, lin(t, 156, 204, -10.35, -10.0), 1.85), (.74, 0, 2.14), 45), foc=lambda t: (.7, -1.9, 1.3), fst=3.4, tr=dict(
        x=lambda t: -.42 + .035 * math.sin((t - 176) / 12 * 2 * math.pi) * float(net((t - 176) / 6)), y=pe((156, -1.0)), rz=pe((156, D(13)), (178, D(13)), (184, D(16)), (204, D(16))), ry=pe((156, D(4)), (162, D(6)), (178, D(6)), (184, D(9)), (204, D(9))), sz=lambda t: float(pe((156, .97), (160, 1.05), (166, 1.0), (180, 1.0), (184, .96), (190, 1.0))(t)) + bataie(t, .018),
        lx=pe((156, .45), (178, .45)), lz=pe((156, .06), (178, .10)), pupil=pe((156, 1.45)), open=pe((156, .5), (178, .5), (184, .16), (204, .16)), smile=pe((156, 1.3), (204, 1.4)), brow=pe((156, 1.2), (180, .8), (186, .35)), happy=pe((180, 0), (183, 1), (204, 1)), armL=pe((156, .5)), armR=pe((156, .6)), fL=pe((156, .7)), cheek=pe((156, .2), (182, .35)))))
    # 4. „Vrum, vrum!”: turează cutia… și pleacă
    S.append(dict(n="start", a=START, b=CURSA, cam=lambda t: ((lin(t, 230, 250, -1.55, -.95), -9.1, 1.85), (lin(t, 230, 250, -1.45, -.55), 0, 2.10), 45), foc=lambda t: (-1.6, -2.0, 1.7), fst=3.0, tr=dict(
        x=lambda t: float(cu(t)[0]), y=lambda t: float(cu(t)[1]), z=pe((204, .84)), rz=pe((204, D(20)), (226, D(26)), (231, D(44)), (252, D(44))), ry=lambda t: D(float(pe((204, 0), (207, -4), (211, 2), (216, -5), (222, 2), (227, 9), (233, -15), (243, -8), (252, -5))(t))),
        sz=lambda t: float(pe((204, 1.0), (226, 1.0), (229, .88), (234, 1.06), (252, 1.0))(t)) + .022 * math.sin(t * 2.6), lx=pe((204, .25), (226, .3), (230, .55)), lz=pe((204, .05)), pupil=pe((204, 1.15)), open=pe((204, .4), (214, .35), (224, .4), (230, 1.0), (252, 1.05)), smile=pe((204, 1.25)), brow=pe((204, .3), (222, .15), (230, 1.0)), armL=pe((204, .62), (252, .70)), armR=pe((204, .62), (252, .70)), fL=pe((204, 1.0)), fR=pe((204, 1.0)), cheek=pe((204, .15), (206, .5), (212, .15), (215, .5), (224, .15)))))
    # 5. Cursa: camera merge pe lângă ei, camera fuge în urmă
    S.append(dict(n="cursa", a=CURSA, b=ROB, urm=True, cam=lambda t: ((float(cu(t)[0]) + .10, -8.7, 1.95), (float(cu(t)[0]) + .22, 0, 2.18), 45), foc=lambda t: (float(cu(t)[0]), -2.1, 1.8), fst=2.8, tr=dict(
        x=lambda t: float(cu(t)[0]), y=lambda t: float(cu(t)[1]), z=lambda t: .84 + cutia(t)["hop"], rz=lambda t: D(38 + 5 * math.sin((t - 252) / 24 * math.pi)), ry=lambda t: D(-7 + 7 * math.sin((t - 252) / 24 * math.pi + .1)), sz=lambda t: 1.0 + .05 * math.cos((t % 12) / 12 * 2 * math.pi + 2.6), lx=pe((252, .50), (276, .50), (280, -.10), (288, -.10), (292, .5)), lz=pe((252, .05)), pupil=pe((252, 1.12)), open=pe((252, 1.05), (276, 1.15), (300, 1.05)), smile=pe((252, 1.3)),
        brow=pe((252, .9)), happy=pe((264, 0), (266, 1), (276, 1), (278, 0)), armL=lambda t: .86 + .26 * math.sin((t - 252) / 12 * math.pi), armR=lambda t: .86 - .26 * math.sin((t - 252) / 12 * math.pi), fL=pe((252, .35)), fR=pe((252, .35)))))
    # 6. Robotul, singur: trec pe lângă el, o dată încolo, o dată încoace. Clipește… și îi vine o idee
    S.append(dict(n="robot", a=ROB, b=AMAN, cam=lambda t: ((RX, lin(t, 344, 384, -7.2, -6.9), 1.45), (RX, 0, 1.70), 45), foc=lambda t: (RX, RY - .3, 1.3), fst=3.0, tr=dict(
        x=lambda t: float(cu(t)[0]), y=lambda t: float(cu(t)[1]), z=lambda t: .84 + cutia(t)["hop"], rz=lambda t: D(46) if t < 323 else D(-46), ry=lambda t: D(-9) if t < 323 else D(9), sz=pe((300, 1.0)), lx=lambda t: .5 if t < 323 else -.5, open=pe((300, 1.05)), smile=pe((300, 1.3)), brow=pe((300, .9)), armL=pe((300, .95)), armR=pe((300, .95)), fL=pe((300, .3)), fR=pe((300, .3)))))
    # 7. Amândoi în cutie
    S.append(dict(n="amandoi", a=AMAN, b=FINAL, urm=True, cam=lambda t: ((float(_c7(t)) + .02, lin(t, 396, 410, -8.9, -9.2), 1.95), (float(_c7(t)) + .10, 0, 2.20), 45), foc=lambda t: (float(cu(t)[0]), -2.1, 1.8), fst=3.0, tr=dict(
        x=lambda t: float(cu(t)[0]) - .42, y=lambda t: float(cu(t)[1]) + .10, z=lambda t: .84 * cutia(t)["sz"] + cutia(t)["hop"], rz=lambda t: D(13 + 4 * math.sin((t - 396) / 24 * math.pi)), ry=lambda t: D(-5 + 5 * math.sin((t - 396) / 24 * math.pi)), sz=lambda t: float(pe((396, 1.0), (398, .84), (402, 1.12), (407, .98), (411, 1.0))(t)) + .035 * math.cos((t % 12) / 12 * 2 * math.pi + 2.6) * float(net((t - 408) / 6)),
        lx=pe((396, .75), (408, .75), (412, .1), (430, .1), (433, .5)), lz=pe((396, .15), (412, .05)), pupil=pe((396, .85), (402, 1.2)), open=pe((396, .8), (402, .9), (456, 1.1)), smile=pe((396, 1.2)), brow=pe((396, 1.35), (410, .9)), happy=pe((420, 0), (422, 1), (434, 1), (436, 0)), armL=lambda t: .95 + .22 * math.sin((t - 396) / 12 * math.pi), armR=pe((396, .5)), fL=pe((396, .2)), fR=pe((396, .1)))))
    return S


_c7 = tr((396, -3.05), (400, -2.9), (440, 2.35), (446, 3.0), (456, 3.3))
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
    for k, f in SAY:
        if k in tracks: spune(out, tracks[k], f)
    return out


# ---------------------------------------------------------------- scena
class Scene(C.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        super().__init__(w, h, spp, dens, full, look, blur); import robot; c = s.sc.collection; bpy, L = s.bpy, s.L; s.rob = robot.Robot(c); k = s.key.light_linking.receiver_collection
        for o in s.rob.o: k.objects.link(o)
        for o, (x, y) in zip([o for o in bpy.data.objects if o.name.startswith("cadou")], ((3.9, .75), (3.25, .15), (3.95, .80), (-3.3, .35))): o.location[:2] = x, y  # loc de trecut cu cutia
        # dimineața: cer senin, fără lună, geamurile caselor stinse
        r = next(n for n in bpy.data.materials["seara"].node_tree.nodes if n.type == "VALTORGB").color_ramp.elements
        for e, q in zip(r, ((1.0, .70, .46, 1), (.52, .74, 1.0, 1), (.13, .40, .95, 1))): e.color = q
        bpy.data.objects["luna"].location = (0, 0, -60); bpy.data.materials["geam_cald"].node_tree.nodes["EM"].inputs[1].default_value = .30; pf = L.mat("puf", (.95, .95, .97), .9, 0); b = pf.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.9, .93, 1, 1); b.inputs["Emission Strength"].default_value = .22; pf.cycles.emission_sampling = "NONE"; me = L.ball_mesh("puf", 1, pf, 22); rng = np.random.default_rng(5)
        s.puf = [(L.obj(c, "puf", me, (0, 0, -30)), t0, rng.uniform(-.55, .25), rng.uniform(.13, .22), rng.uniform(-.5, .5), rng.uniform(.3, .9)) for t0 in (*np.arange(206, 212, 1.5), *np.arange(215, 225, 1.5), *np.arange(228, 300, 1.4), *np.arange(400, 456, 1.4))]

    # ---- corpul strâns
    def strans(s, f, sh, q):
        M = s.rot(q); Mi = np.array(M.inverted()); M = np.array(M); n = sh["n"]; c = cutia(f); zr = HC * c["sz"] + c["hop"]

        def post(v):
            w = v @ M[:3, :3].T + M[:3, 3]
            if n == "imbr" or (n == "bum" and f < 14): e = 1 - net((np.hypot(v[:, 0], v[:, 1]) - 1.0) / .22)[:, None]; w = w + (lipit(w, CU[0] - SEMI - .012, 1.50) - w) * e  # doar trupul se turtește de cutie, nu și brațele
            elif n in ("start", "cursa", "robot"): w = in_cutie(w, zr)
            elif n == "amandoi": w = pe_perete(in_cutie(w, zr), CU[0] - .02, 9.0, .30)
            else: return v
            return w @ Mi[:3, :3].T + Mi[:3, 3]
        return post

    def poza(s, f, sh, q, say=None):
        if sh["n"] not in s.jig: s.jig[sh["n"]] = R.jiggle(sh)
        js, jb = s.jig[sh["n"]].get(int(f), (0, 0)); p = s.pose(q, js, jb, say); p.post = s.strans(f, sh, q); p.brat = s.brate(f, sh, q, p) or None; return p

    def brate(s, f, sh, q, p):
        """Brațele lungi: cel care mută robotul și cele două care îmbrățișează cutia."""
        n = sh["n"]; M = s.rot(q); ax = (np.array(M.inverted()) @ np.array([0, 1.0, 0, 0]))[:3]; Mi = np.array(M.inverted())[:3, :3]; u = np.linspace(0, 1, 18); o = []

        def brat(l, tinta, dir_, k, t0, r=.120, bun=.9, start=1.4, desf=None):
            a, h0 = s.B.arm_pts(l, q["armR" if l > 0 else "armL"], q["fR" if l > 0 else "fL"]); h = s.pe_dos(tinta, M, p)[0]; h = h0 + (h - h0) * k; L_ = float(np.linalg.norm(h - a)); d0 = (h0 - a) / np.linalg.norm(h0 - a); d0 = d0 + (Mi @ np.asarray(t0, float) - d0) * k; t1 = Mi @ np.asarray(dir_, float); t1 = t1 / np.linalg.norm(t1); t1 = d0 + (t1 - d0) * k; P = hermite(a, d0 * L_ * start, h, t1 * L_ * bun, 18); return l, P, r + .045 * net((u - .74) / .20), palma(h, P[-1] - P[-3], ax, k if desf is None else k * (.80 + .27 * desf), -l, 1.0 - .25 * k if desf is None else desf)
        if n == "uau" and 108 <= f: o.append(brat(1, mana(f), (.12, 0, -1.0), float(net((f - 107.5) / 4.5)), (.25, -.25, 1.0), .125, .55, 1.15, float(DESF(f))))  # degetele desfăcute cât îl mângâie pe cap, strânse când îl ia
        if n == "imbr": k = 1.0; c = CU; m = .04 * math.sin((f - 176) / 12 * 2 * math.pi) * float(net((f - 176) / 6)); o += [brat(1, np.array([c[0] + SEMI - .02 + m, c[1] + .10, HC + .13]), (.75, 0, -.62), k, (.6, 0, .75), .125, .5, .9), brat(-1, np.array([c[0] + .50 + m, c[1] - SEMI - .17, .74]), (1.0, .10, .28), k, (.30, -.80, -.75), .125, .7, 1.0)]
        return o

    def capac(s, f, sh, C_):
        """Capacul: tremură pe cutie, zboară, apoi e casca de pilot."""
        if f < START:
            c, A = s.cut.rama(cutia(f)); t = (f - BUM) / FPS
            if t < 0: j = .035 * abs(math.sin(f * 2.4)); return c + A @ np.array([0, 0, -.225 + j]), A
            if t > .8: return np.array([0, 0, -30.0]), np.eye(3)
            a = 5.5 * t; Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); return np.array([CU0[0] + .5 * t, CU0[1] - .5 * t, 1.12 + 13.0 * t - 5 * t * t]), Rx
        v = s.pe_corp(C_, [(0, 0, 1.95), (0, 0, 1.55), (.25, 0, 1.80)]); up = (v[0] - v[1]) / np.linalg.norm(v[0] - v[1]); an = -.13 + .07 * math.sin((f % 12) / 12 * 2 * math.pi) if sh["n"] != "robot" or f < 323 else .13; Ry = np.array([[math.cos(an), 0, math.sin(an)], [0, 1, 0], [-math.sin(an), 0, math.cos(an)]]); Z = Ry @ up; g = D(24 if f < 323 or f >= AMAN else -24); X = np.array([math.cos(g), math.sin(g), 0]); X = X - Z * (X @ Z); X /= np.linalg.norm(X)
        return v[0] - Z * (HCAP - .075), np.stack([X, np.cross(Z, X), Z], 1)

    def frame(s, f, balls=None, say=None, h=.02):
        CU[:] = cu(f); sh = shot_at(f); q = R.params(f, sh); n = sh["n"]; L, O = s.L, s.O; p = s.poza(f, sh, q, say.get(f) if say else None); s.b.pose(p, h); s.b.colour("roz"); r = s.b.root; r.rotation_mode = "ZYX"; r.animation_data_clear(); ins = lambda t: min(max(t, sh["a"]), sh["b"] - 1e-3)  # noqa: E731
        for d in (-.25, .25, 0):
            k = R.params(ins(f + d), sh); r.location = (k["x"], k["y"], k["z"] + .035); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3
            if s.blur: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]
        C_ = s.corp(f, sh); c = cutia(f); s.brat.data.clear_geometry()
        for me, V, F, at in s.cut.piese: s.B.set_mesh(me, s.cut.deforma(V, c), F, at)
        for o in s.cut.o[:3]:  # cutia merge: neclaritate de mișcare
            o.animation_data_clear(); o.location = (0, 0, 0)
            if s.blur and f >= START:
                for d in (-.25, .25, 0): w = cu(ins(f + d)) - cu(f); o.location = (w[0], w[1], 0); o.keyframe_insert("location", frame=f + d)
        lum = lumina(f); s.cut.inm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .03 + .20 * lum; s.aur.location = (*CU, .55); s.aur.data.energy = 14 * lum; s.fata.data.energy = 30 * lum * float(net((f - 11) / 2)) if n == "bum" else 0

        def cap(t):
            CU[:] = cu(ins(t)); P, A = s.capac(t, sh, s.corp(t, sh)); CU[:] = cu(f); return P, tuple(s.M(A.tolist()).to_euler("XYZ"))
        s.pune(s.cut.cap, f, sh, cap); w = robotul(f)
        if w:
            s.rob.pose(w)

            def rb(t): k = robotul(ins(t)) or w; return (k.get("x", 0), k.get("y", 0), k.get("z", 0)), (k.get("rx", 0), k.get("ry", 0), k.get("rz", 0))
            s.pune(s.rob.root, f, sh, rb)
        else: s.rob.root.animation_data_clear(); s.rob.root.location = (0, 0, -40)
        # confetti la „POC” și când sare robotul în cutie; scântei aurii; pufuri din „motor”
        for o, a, vr, vz, vt, ph, w_, la in s.conf:
            def zb(t, a=a, vr=vr, vz=vz, vt=vt, ph=ph, w=w_, la=la):
                t0, c0 = (BUM, CU0) if t < IMB else (AMAN + 1, cu(AMAN + 1)); t = (t - t0 - .5) / FPS
                if t < 0 or (t0 == BUM and START > f >= IMB) or (f >= START and t0 == BUM): return None
                e = (1 - math.exp(-2.4 * t)) / 2.4; c_ = np.array([c0[0] + math.cos(a) * vr * e + .10 * la * math.sin(3 * t + ph), c0[1] + math.sin(a) * vr * e * (1.25 if math.sin(a) < 0 else .5) - .1, max(.02, 1.5 + vz * e - vt * 1.25 * t)])
                if abs(c_[0] - CU[0]) < .85 and abs(c_[1] - CU[1]) < .85 and c_[2] < 3.1: return None  # nu trece prin cutie sau prin cine e în ea
                return c_, (w * t + ph, .8 * math.sin(2.5 * t + ph), 1.7 * w * t)
            s.pune(o, f, sh, zb)
        for o, x, y, t0, dur, hh, rz, ph in s.scant:
            u = (f - (t0 - 144)) / dur; k = rz * math.sin(math.pi * min(1, max(0, u))) ** .6 * (.75 + .25 * math.sin(.9 * f + ph)); viu = 0 < u < 1 and f < UAU + 20 and f > BUM; o.location = (CU0[0] + 1.15 * x + .10 * math.sin(.16 * f + ph), CU0[1] + y - .35, HC - .15 + hh * u ** .8) if viu else (0, 0, -30); o.scale = (max(k, .001),) * 3
        for o, t0, y, rz, vx, vz in s.puf:
            t = (f - t0) / FPS; viu = 0 < t < .62 and shot_at(t0) is sh; k = rz * float(net(t / .16)) * float(1 - net((t - .24) / .38)); c0 = cu(t0); v0 = -1 if n != "robot" or t0 < 323 else 1; o.location = (c0[0] + v0 * (.92 + (.9 + .5 * vx) * t), c0[1] + y, .12 + rz * .5 + vz * t) if viu else (0, 0, -30); o.scale = (max(k, .001),) * 3
        # luminile de dimineață
        w = 1.0 if (f // 12) % 2 == 0 else .55
        for m, v in zip(s.bec, (2.2 * w, 2.2 * (1.55 - w))): m.node_tree.nodes["EM"].inputs[1].default_value = v
        s.lum[0].data.energy = O.ENERGII[0] * .92; s.lum[1].data.energy = 300; s.lum[1].data.color = (.92, .95, 1.0); s.lum[2].data.energy = 60; s.stl = .35; s.sc.world.node_tree.nodes["Background"].inputs[1].default_value = O.AMBIENT * .98; O.fulgi(s.ninge, f / FPS); s.halo = (2.2 * w, 2.2 * (1.55 - w))
        if s.sc.camera: s.sc.camera.animation_data_clear()
        for d in ((-.25, .25, 0) if s.blur and sh.get("urm") else (0,)):
            loc, tgt, lens = sh["cam"](ins(f + d)); cam = L.camera(s.sc, loc, tgt, lens, sh["foc"](f), sh["fst"])
            if d or sh.get("urm"): cam.keyframe_insert("location", frame=f + d); cam.keyframe_insert("rotation_euler", frame=f + d)
        k = s.V((RX, RY - .4, 1.2)) if n == "robot" else C_[0] @ s.V((0, -.6, 1.1)); k.z = max(k.z, 1.0); L.aim(s.key, k + s.V((-1.8, -4.5, 2.2)), k); s.key.data.energy = 165; s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
