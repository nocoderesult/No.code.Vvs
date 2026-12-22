"""„Când îl lași treaz până la miezul nopții”: seara de Revelion. La 9, Blup țopăie cu coif și suflătoare: „Nu mi-e somn!”.
La 11 și jumătate abia mai vede. Își ține pleoapele cu degetele, numără „Trei! Doi…” și, chiar înainte de „unu”, adoarme. La
geam izbucnesc artificiile, iar el sforăie în suflătoare. „La mulți ani!”… și adoarme la loc. 19 s la 24 cadre/s, pe tact de
120 (12 cadre). Ultimul cadru (suflătoarea desfăcută în somn) se leagă de primul (suflătoarea desfăcută la petrecere).

  python revelion.py cadre - DIR 0:456:20+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
import cadou as C  # noqa: E402  (brațele lungi, confetti, odaia)
from brad import lin  # noqa: E402
from cadou import hermite, net, pe  # noqa: E402
from tobogan import FPS, D, frames, spune, tr  # noqa: E402

FINAL = 456
VOCI = ("revelion",)
SAY = (("somn", 26), ("trei", 217), ("doi", 241), ("ani", 379))
CEAS, OBOSIT, PLEOAPE, NUMARA, FOCURI, ANI = 72, 96, 150, 210, 288, 372
CEAS_XZ, RC = (2.05, 3.85), .60  # ceasul de pe perete
FEREASTRA = (-.85, 1.75, 2.35, 5.75)  # mai lată decât la Crăciun: prin ea se văd artificiile
CAM = (0.0, -9.7, 1.95)
ZARE = 13.0  # adâncimea la care explodează artificiile


# ---------------------------------------------------------------- ora
_ora = tr((0, 540.0), (72, 540.4), (74, 541.5), (80, 588), (88, 668), (92, 691), (93.6, 693.5), (95.9, 690.0), (149.9, 691.5), (150, 714), (209.9, 716), (210, 719.94), (288, 720), (456, 720.1))


def tic(x): return 0.0 if x < 0 else 1 - math.exp(-.85 * x) * math.cos(1.7 * x)


def ceasul(f):
    """Unghiurile acelor: ora, minutul, secunda. În numărătoare, secundarul bate exact pe „trei”, „doi”, „unu”, zero."""
    m = float(_ora(f)); s = (f / 24 * 1.0) % 60 if f < NUMARA else -4 + sum(tic(f - t) for t in range(216, 456, 24)); return m / 720 * 2 * math.pi, m / 60 * 2 * math.pi, s / 60 * 2 * math.pi


# ---------------------------------------------------------------- suflătoarea de petrecere
LS, WS, VARF_S = 1.72, .215, .30  # lungimea și lățimea hârtiei; cât rămâne mereu răsucit la vârf
_u = tr((0, 1.0), (8, 1.0), (10, .85), (13.5, 0), (61.5, 0), (64.5, 1.04), (66, .98), (71, 1.0), (72, .98), (95.9, .98), (96, .42), (150, .42), (209.9, 0), (301, 0), (305.5, 1.0), (313, .96), (319.5, 0), (337, 0), (341.5, 1.0), (349, .96), (355.5, 0), (434, 0), (439, 1.0), (456, 1.0))
_jos = tr((0, .05), (72, .05), (95.9, .05), (96, 1.0), (150, 1.0), (209.9, .7), (270, .6), (278, .25), (300, .25), (305, .10), (314, .25), (336, .25), (341, .10), (350, .25), (371.9, .2), (372, .1), (420, .2), (434, .25), (439, .10), (456, .10))
_mana = tr((0, 0), (12.5, 0), (17, 1), (56.5, 1), (60.5, 0), (72, 0), (95.9, 0), (96, 1), (268, 1), (277, 0), (371.9, 0), (372, 0), (375.5, 1), (414, 1), (424, 0), (456, 0))  # 0 = în gură, 1 = în mâna dreaptă


def hartia(u, jos=0.0, tremur=0.0, n=230, m=10):
    """Suflătoarea: partea umflată, dreaptă, apoi restul hârtiei făcut sul sub ea. Întoarce puncte, fețe și (lungime, lățime)."""
    import blup as B
    u = float(np.clip(u, 0, 1.06)); s = np.linspace(0, LS, n); ds = s[1] - s[0]; l = u * (LS - VARF_S); ri, pas = .034, .040; raza = np.sqrt(ri * ri + np.maximum(LS - s, 0) * pas / math.pi)
    k = -net((s - l + .02) / .05) / raza - jos * 1.25 * net(s / .25) * (1 - net((s - l) / .05)) + tremur * np.cos(s * 9) * 1.6; th = np.cumsum(k) * ds; x = np.cumsum(np.cos(th)) * ds; z = np.cumsum(np.sin(th)) * ds
    gros = .022 + .135 * (1 - net((s - l + .10) / .22)) * float(net(u / .12)) * (.50 + .50 * net(s / .5)); lat = WS / 2 * (.40 + .60 * net(s / .45)); a = np.linspace(0, 2 * math.pi, m, endpoint=False); c, q = np.cos(a), np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .8
    nx, nz = -np.sin(th), np.cos(th); V = np.stack([x[:, None] + nx[:, None] * gros[:, None] / 2 * q, lat[:, None] * c, z[:, None] + nz[:, None] * gros[:, None] / 2 * q], -1); W = np.stack([np.repeat(s[:, None], m, 1), lat[:, None] * c, np.zeros((n, m))], -1)
    return V.reshape(-1, 3), B.grid_faces(n, m, True)[:, ::-1], W.reshape(-1, 3)


# ---------------------------------------------------------------- artificiile
FOC = {"auriu": (1.0, .52, .07), "turcoaz": (.04, .82, .88), "roz": (1.0, .10, .42), "verde": (.16, .95, .16), "portocaliu": (1.0, .24, .02), "mov": (.50, .16, 1.0), "alb": (1.0, .93, .80)}
ART = [  # (cadrul, x și z pe geam, raza pe geam, culoarea, câte scântei)
    (288, -1.55, 3.95, .92, "auriu", 84), (288, -1.55, 3.95, .48, "alb", 34), (301, .05, 3.55, .74, "turcoaz", 70), (301, .05, 3.55, .36, "roz", 26), (314, -1.95, 3.35, .70, "roz", 66), (314, -1.95, 3.35, .34, "auriu", 26),
    (327, -.35, 4.15, .84, "verde", 76), (327, -.35, 4.15, .42, "alb", 30), (340, -1.60, 3.75, .84, "portocaliu", 80), (340, -1.60, 3.75, .40, "turcoaz", 30), (353, .10, 3.60, .74, "mov", 70), (353, .10, 3.60, .36, "auriu", 26),
    # perechile: al doilea foc, în aceeași clipă (deci fără încă o sclipire în casă), ca geamul să fie plin
    (288, .02, 3.70, .62, "roz", 54), (301, -1.75, 4.25, .58, "mov", 50), (314, -.55, 4.30, .62, "auriu", 54), (327, -1.95, 3.45, .56, "turcoaz", 46), (340, .10, 4.15, .58, "verde", 50), (353, -1.50, 4.05, .66, "roz", 56),
    (430, -1.75, 3.55, .66, "auriu", 66), (430, -1.75, 3.55, .32, "roz", 26), (443, -.15, 3.75, .70, "verde", 66), (443, -.15, 3.75, .34, "alb", 26)]
PER = {t: sum(1 for a in ART if a[0] == t and a[3] > .4) for t in {a[0] for a in ART}}  # câte focuri odată: lumina din casă rămâne aceeași
AN, AN_GATA = 374, 418  # „2027” din scântei


def cifra(c, n=34):
    """Drumul unei cifre rotunjite, într-o cutie de .6 pe 1."""
    arc = lambda x, z, rx, rz, a, b, k=24: [(x + rx * math.cos(t), z + rz * math.sin(t)) for t in np.linspace(D(a), D(b), k)]  # noqa: E731
    P = {"0": arc(.30, .50, .27, .47, 90, 450, 48), "1": [(.12, .78), (.36, .97), (.36, .03)], "2": arc(.30, .69, .26, .28, 165, -35) + [(.05, .04), (.57, .04)], "3": arc(.27, .74, .24, .23, 150, -75) + arc(.27, .28, .27, .25, 75, -150), "7": [(.04, .96), (.57, .96), (.24, .03)],
         "6": [(.47, .95), (.28, .80), (.13, .60), (.05, .40)] + arc(.30, .30, .25, .27, 170, 520, 40), "9": [(.13, .05), (.32, .20), (.47, .40), (.55, .60)] + arc(.30, .70, .25, .27, -10, 340, 40)}[c]
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])], 1)


def camera_focuri(f): return CAM if f < ANI else CAM7


def pe_cer(xw, zw, f):
    """Un punct văzut prin geam la (xw, zw), dus la depărtarea artificiilor."""
    import odaie as O
    c = camera_focuri(f); k = (ZARE - c[1]) / (O.YW - c[1]); return np.array([c[0] + (xw - c[0]) * k, ZARE, c[2] + (zw - c[2]) * k]), k


def foc(i, f):
    """Scânteile focului i la cadrul f: poziții, direcții, lungimi, raze (sau None)."""
    t0, xw, zw, r, _, n = ART[i]; t = (f - t0) / FPS
    if not 0 <= t < 1.55 or (t0 < ANI) != (f < ANI): return None
    c, k = pe_cer(xw, zw, t0); g = np.random.default_rng(40 + i); j = np.arange(n); z = 1 - 2 * (j + .5) / n; a = 2.39996 * j + g.uniform(0, 6); q = np.sqrt(1 - z * z); d = np.stack([q * np.cos(a), q * np.sin(a) * .8, z], 1); R_ = r * k * g.uniform(.86, 1.0, n)
    e = (1 - math.exp(-4.2 * (t + .02))) / (1 - math.exp(-4.2 * 1.5)); v = math.exp(-4.2 * t); P = c + d * (R_ * e)[:, None]; P[:, 2] -= .55 * t * t * k; T = d * (v * 4.2 * R_)[:, None]; T[:, 2] -= 1.1 * t * k
    lic = np.where(t > .55, .55 + .45 * np.sin(f * 1.9 + g.uniform(0, 6.28, n)), 1.0); rz = .032 * k * (1 - float(net((t - .75) / .8))) * lic * (1.15 if t < .12 else 1); return P, T, rz * (1 + 2.6 * min(1.0, v * 1.5)), rz


def anul(f):
    """„2027”: scânteile zboară din mijloc, fiecare la locul ei din cifre, sclipesc, apoi cad."""
    if not AN <= f < AN_GATA + 22: return None
    t = f - AN; P = []; h = .90
    for i, c in enumerate("2027"): q = cifra(c, 34) * h; P.append(q + np.array([(-1.41 + i * .74) * h, -h / 2]))
    P = np.vstack(P); n = len(P); g = np.random.default_rng(9); xc, zc = -1.10, 3.50; e = np.array([1 - math.exp(-.34 * max(0.0, t - w)) for w in g.uniform(0, 3, n)])[:, None]; c, k = pe_cer(xc, zc, f); W = np.stack([c[0] + P[:, 0] * k * e[:, 0], np.full(n, ZARE), c[2] + P[:, 1] * k * e[:, 0]], 1)
    cad = max(0.0, f - AN_GATA) / FPS; W[:, 2] -= 2.4 * cad * cad * k * g.uniform(.6, 1.3, n); rz = .036 * k * (.80 + .20 * np.sin(f * 1.3 + g.uniform(0, 6.28, n))) * (1 - float(net(cad / .85))); T = np.stack([P[:, 0], np.zeros(n), P[:, 1]], 1) * k * float(np.exp(-.34 * t)) + np.array([0, 0, -1e-3 - cad]); return W, T, rz * (1 + 3.0 * math.exp(-.30 * t) + 1.2 * min(1.0, cad * 2)), rz


def fulger(f):
    """Culoarea și tăria luminii pe care artificiile o aruncă în casă."""
    L_ = np.zeros(3)
    for t0, _, _, r, c, _ in ART:
        if f >= t0 and r > .4 and (t0 < ANI) == (f < ANI): L_ += np.array(FOC[c]) * math.exp(-(f - t0) / 8.0) * min(1.0, (f - t0 + 1) / 2) * r / .85 / PER[t0]
    if f >= AN: L_ += np.array(FOC["auriu"]) * (.95 * min(1.0, (f - AN + 1) / 4) * (1 - float(net((f - AN_GATA) / 16))))
    return L_


# ---------------------------------------------------------------- cum se mișcă Blup
CAM7 = (0.0, -8.5, 1.78)
sare = lambda t: (t % 12) / 12  # noqa: E731
bat = lambda b, k: k * math.exp(-((b if b < .5 else b - 1) / .10) ** 2)  # noqa: E731  (turtirea de pe timp)
_rs = tr((288, .15), (299, 1), (302, .92), (313, 0), (324, .10), (335, 1), (338, .92), (349, 0), (360, .10), (371, 1))  # respirația din somn: 1 = plin de aer


def shots():
    S = []; g1 = lambda t: float(net((t - 12) / 3) * net((61 - t) / 3))  # noqa: E731
    # 1. Ora 9. Suflătoarea direct la cameră, țopăială, „Nu mi-e somn!”, și încă o dată suflătoarea
    S.append(dict(n="petrecere", a=0, b=CEAS, cam=lambda t: ((CAM[0], lin(t, 0, 72, -9.95, CAM[1]), CAM[2]), (0, 0, 2.25), 45), foc=lambda t: (.2, -1.6, 1.6), fst=3.4, tr=dict(
        x=lambda t: .25 + .20 * math.sin(t / 24 * 2 * math.pi) * g1(t), y=pe((0, -.85)), z=lambda t: .34 * math.sin(sare(t) * math.pi) ** .85 * g1(t) + .05 * abs(math.sin(t / 12 * math.pi)) * (1 - g1(t)), ry=lambda t: D(8) * math.sin(t / 24 * 2 * math.pi) * g1(t),
        rz=pe((0, D(-33)), (11, D(-32)), (17, D(-3)), (30, D(6)), (42, D(-7)), (54, D(4)), (57, D(4)), (62, D(31)), (72, D(32))), sz=lambda t: float(pe((0, .97), (9, 1.0), (13, 1.03), (18, 1.0), (56, 1.0), (60.5, 1.09), (64, .93), (72, .97))(t)) - bat(sare(t), .13) * g1(t) + .05 * math.sin(sare(t) * math.pi) * g1(t),
        lx=pe((0, .10), (12, .05), (72, -.05)), lz=pe((0, .12), (72, .12)), pupil=pe((0, 1.05), (14, 1.15), (56, 1.15), (72, 1.0)), open=pe((0, .05), (10, .05), (15, .85), (24, .8), (56, .9), (60, .4), (62.5, .05), (72, .05)), round=pe((0, 1), (10, 1), (14, 0), (57, 0), (61, 1), (72, 1)), smile=pe((0, 1.0), (14, 1.35), (72, 1.0)), cheek=pe((0, 1.0), (9, .8), (13, 0), (58, 0), (61.5, 1.15), (72, .9)),
        brow=pe((0, .85), (14, 1.0), (56, .9), (62, .7), (72, .8)), lidlow=pe((0, .25), (12, 0), (58, 0), (62, .3)), happy=pe((47, 0), (49, 1), (56, 1), (58, 0)), lid=pe((19, 0), (21, 1), (23, 0)), armL=lambda t: .80 + .20 * math.sin(t / 12 * math.pi) * g1(t), armR=pe((0, .72), (12, .74), (17, .98), (56, .98), (61, .55), (72, .62)), fL=pe((0, .25)), fR=pe((0, .3), (57, .3), (61, .8), (72, .6)))))
    # 2. Ceasul: acele aleargă de la 9 la 11 și jumătate
    S.append(dict(n="ceas", a=CEAS, b=OBOSIT, cam=lambda t: ((CEAS_XZ[0] - .06, lin(t, 72, 96, -.40, -.18), CEAS_XZ[1] - .06), (CEAS_XZ[0] - .06, 3.4, CEAS_XZ[1] + .05), 45), foc=lambda t: (CEAS_XZ[0], 3.3, CEAS_XZ[1]), fst=5.0, tr=dict(z=pe((0, -40.0)))))
    # 3. Ora 11 și jumătate: se clatină, cască, îi cade capul… tresare
    S.append(dict(n="obosit", a=OBOSIT, b=PLEOAPE, cam=lambda t: (CAM, (0, 0, 2.25), 45), foc=lambda t: (.2, -1.6, 1.5), fst=3.4, tr=dict(
        x=pe((96, .25)), y=pe((96, -.85)), ry=lambda t: D(4.5) * math.sin((t - 90) / 48 * 2 * math.pi) * float(net((138 - t) / 8)) + D(float(pe((126, 0), (137, 9), (139.5, -5), (143, 1), (150, 0))(t))), rz=pe((96, D(-6)), (126, D(-4)), (137, D(4)), (140, D(-6)), (150, D(-3))),
        sz=pe((96, .95), (104, .93), (113, 1.10), (121, 1.08), (128, .93), (136, .90), (137.5, .89), (140, 1.10), (145, .98), (150, .95)), by=pe((96, -.04), (112, .05), (121, .05), (127, -.05), (137, -.24), (140, .06), (145, 0)),
        lx=pe((96, -.15), (126, -.10), (139, .0), (143, -.45), (147, .45), (150, .4)), lz=pe((96, -.25), (126, -.25), (139, .1)), pupil=pe((96, .95), (137, .95), (139.5, .62), (150, .85)), lid=pe((96, .6)), lL=pe((96, .42), (101, .52), (108, .90), (113, 1), (122, 1), (127, .62), (137, 1.0), (139, -.16), (145, -.10), (150, .30)), lR=pe((96, .66), (101, .74), (108, .95), (113, 1), (122, 1), (127, .80), (137, 1.0), (139, -.16), (145, -.05), (150, .50)),
        open=pe((96, .10), (103, .14), (111, 1.30), (120, 1.42), (128, .12), (137, .14), (140, .32), (150, .10)), round=pe((96, 0), (104, .2), (110, .62), (122, .62), (128, .1), (138, .0), (140, .5), (150, .1)), smile=pe((96, .10), (108, .4), (126, .1), (139, .3), (150, .05)), width=pe((96, .9), (110, 1.05), (122, 1.05), (128, .85)), brow=pe((96, -.30), (112, .9), (121, .8), (128, -.35), (137, -.35), (139, 1.35), (150, .3)), blush=pe((96, .8)),
        armL=pe((96, .10), (105, .25), (113, .96), (121, 1.0), (128, .16), (138, .10), (140, .45), (146, .15)), armR=pe((96, .10), (105, .20), (113, .82), (121, .86), (128, .14), (138, .10), (140, .40), (146, .12)), fL=pe((96, .2)), fR=pe((96, .3)))))
    # 4. Își ține pleoapele cu degetele
    S.append(dict(n="pleoape", a=PLEOAPE, b=NUMARA, cam=lambda t: ((.10, lin(t, 150, 210, -7.1, -6.8), 1.62), (.10, 0, 1.66), 45), foc=lambda t: (.0, -1.7, 1.3), fst=3.0, tr=dict(
        x=lambda t: .10 + .007 * math.sin(t * 2.9), y=pe((150, -.85)), rz=pe((150, 0)), ry=lambda t: D(float(pe((150, 0), (171, 0), (175, 4), (184, 3), (188, 0), (203, -3), (206, 2), (210, 0))(t))) + D(.4) * math.sin(t * 2.3), sz=lambda t: float(pe((150, 1.0), (186, 1.0), (203, .95), (206, 1.05), (210, 1.0))(t)) + .008 * math.sin(t * 3.1),
        lx=pe((150, 0), (157, 0), (159, -.42), (164, -.42), (166, .42), (171, .42), (174, -.55), (184, -.55), (187, 0), (210, 0)), lz=pe((150, .05), (172, .05), (175, .20), (184, .20), (188, .05), (200, -.15), (206, .05)), pupil=lambda t: .50 + .02 * math.sin(t * 2.6), lid=pe((150, 0)), lL=lambda t: float(_pl(t)), lR=lambda t: float(_pr(t)), lidlow=pe((150, -.10)),
        open=pe((150, .07), (171, .07), (174, .22), (183, .20), (188, .07), (200, .05), (206, .10)), smile=pe((150, -.30), (173, -.10), (176, -.45), (184, -.45), (190, -.30)), width=pe((150, 1.02)), brow=pe((150, 1.25), (172, 1.25), (176, .6), (184, .7), (188, 1.3), (203, .8), (206, 1.35)), armL=pe((150, .55)), armR=pe((150, .55)), fL=pe((150, .9)), fR=pe((150, .9)), blush=pe((150, .8)))))
    # 5. Ultimele secunde: „Trei!”, „Doi…”, și în loc de „unu” adoarme
    S.append(dict(n="numara", a=NUMARA, b=FOCURI, cam=lambda t: (CAM, (0, 0, 2.25), 45), foc=lambda t: (.2, -1.6, 1.5), fst=3.4, tr=dict(
        x=pe((210, .25)), y=pe((210, -.85)), z=pe((214, 0), (218.5, .16), (223, 0)), rz=pe((210, D(-4)), (240, D(3)), (262, D(-2)), (283, D(-24)), (288, D(-27))), ry=pe((210, D(-3)), (222, D(3)), (240, D(-3)), (256, D(4)), (268, D(-3)), (279, D(-17)), (283, D(-9)), (288, D(-8))), by=pe((210, 0), (244, 0), (262, -.12), (274, -.20), (283, -.04)),
        sz=pe((210, .95), (214, .90), (218, 1.10), (223, .95), (228, 1.0), (237, .97), (240, .94), (243, 1.03), (250, .97), (262, .93), (270, .95), (279, 1.03), (282.5, .68), (286, .86), (288, .82)), lx=pe((210, 0), (228, .25), (240, .05)), lz=pe((210, .1), (240, .0), (256, -.2)), pupil=pe((210, .95)), lid=pe((210, .5)),
        lL=pe((210, .34), (214, .40), (217, .02), (226, .22), (237, .58), (241, .30), (250, .62), (258, .70), (264, .98), (268, 1)), lR=pe((210, .52), (214, .55), (217, .10), (226, .42), (237, .78), (241, .50), (250, .82), (258, .92), (262, 1), (268, 1)), open=pe((210, .12), (214, .15), (230, .12), (258, .10), (263, .34), (270, .26), (280, .04), (288, .04)), round=pe((210, 0), (258, .2), (263, .85), (280, .9)), smile=pe((210, .3), (217, 1.0), (228, .4), (241, .5), (256, .2)), brow=pe((210, .1), (217, 1.1), (228, .2), (241, .6), (252, -.1), (268, -.35)),
        armL=pe((210, .25), (214, .20), (218, .98), (228, .75), (237, .30), (242, .70), (254, .35), (266, .15), (288, .12)), armR=pe((210, .16), (262, .16), (270, .42), (277, .34), (284, .12), (288, .10)), fL=pe((210, .3)), fR=pe((210, .4), (262, .4), (272, 1.0), (284, .3)), cheek=pe((276, 0), (288, .2)))))
    # 6. Miezul nopții: artificii la geam, iar el sforăie în suflătoare
    S.append(dict(n="focuri", a=FOCURI, b=ANI, cam=lambda t: ((CAM[0], lin(t, 288, 372, CAM[1], -9.35), CAM[2]), (0, 0, 2.25), 45), foc=lambda t: (.1, -1.8, 1.4), fst=4.0, tr=dict(
        x=pe((288, .25)), y=pe((288, -.85)), rz=pe((288, D(-27)), (372, D(-29))), ry=lambda t: D(-8) + D(2.5) * float(_rs(t)), sz=lambda t: .80 + .085 * float(_rs(t)), bulge=lambda t: .05 * (1 - float(_rs(t))), lid=pe((288, 1)), open=pe((288, .04)), round=pe((288, 1)), smile=pe((288, .3)), brow=pe((288, -.30)), cheek=lambda t: .20 + .55 * math.exp(-((t - 306) / 5) ** 2) + .55 * math.exp(-((t - 342) / 5) ** 2), armL=pe((288, .12)), armR=pe((288, .10)), fL=pe((288, .3)), fR=pe((288, .3)))))
    # 7. „La mulți ani!”… și adoarme la loc, cu suflătoarea desfăcută
    S.append(dict(n="ani", a=ANI, b=FINAL, cam=lambda t: (CAM7, (0, 0, 2.06), 45), foc=lambda t: (.5, -1.7, 1.5), fst=4.0, tr=dict(
        x=pe((372, .62)), y=pe((372, -.85)), z=pe((375, 0), (382, .52), (390, 0), (392, 0), (397, .26), (402.5, 0)), rz=pe((372, D(-29)), (378, D(-4)), (390, D(4)), (404, D(-4)), (414, D(-4)), (427, D(-31)), (456, D(-33))), ry=pe((372, D(-6)), (378, D(2)), (390, D(-5)), (402, D(5)), (411, D(1)), (423, D(-14)), (427, D(-8)), (456, D(-7))),
        sz=pe((372, .88), (375, .80), (379, 1.05), (386, 1.0), (390.5, .84), (395, 1.04), (399, 1.02), (403, .88), (407, 1.02), (412, 1.0), (421, 1.02), (426, .68), (430, .86), (434, .88), (440, .83), (456, .80)), by=pe((411, 0), (421, -.15), (427, -.03)), lx=pe((372, 0)), lz=pe((372, .15), (404, .1), (414, -.15)), pupil=pe((372, .8), (376, .75), (386, 1.15)), lid=pe((372, 1), (373.5, 1), (375, 0)),
        lL=pe((372, 1), (373.5, 1), (375, -.14), (404, -.05), (409, .0), (412, .55), (415, .48), (420, 1), (456, 1)), lR=pe((372, 1), (373.5, 1), (375, -.14), (404, -.05), (407, .05), (410, .75), (414, .70), (418, 1), (456, 1)), happy=pe((386, 0), (388, 1), (401, 1), (403, 0)), open=pe((372, .04), (376, .9), (402, 1.0), (410, .85), (416, .55), (424, .10), (430, .04), (456, .04)), round=pe((372, 1), (375, .2), (414, 0), (424, .9), (430, 1)), smile=pe((372, .4), (376, 1.35), (409, 1.3), (418, .3)), brow=pe((372, -.2), (375, 1.35), (404, 1.1), (412, .2), (420, -.3)),
        cheek=pe((372, .2), (375, 0), (424, 0), (434, .2), (438, .85), (456, .6)), armL=pe((372, .15), (376, .55), (380, 1.0), (411, .98), (417, .80), (425, .16), (456, .12)), armR=pe((372, .12), (376, .6), (380, 1.0), (411, .98), (416, .75), (423, .35), (430, .12), (456, .10)), fL=pe((372, .3)), fR=pe((372, .3), (412, .3), (420, .9), (430, .3)))))
    return S


_pl = tr((150, -.20), (171, -.20), (173.5, .62), (176, .54), (181, .60), (183.5, .60), (187.5, -.20), (190, -.18), (202, .46), (203.5, .48), (206, -.22), (210, -.20))  # pleoapa stângă: îi scapă o dată din deget
_pr = tr((150, -.20), (189, -.20), (202, .52), (203.5, .54), (206, -.22), (210, -.20))
_num = tr((210, .02), (212, .02), (217.5, 1.0), (236, .94), (239, .84), (243, 1.0), (251, .90), (259, .55), (268, .04))  # cât de sus e mâna care numără
_d1 = tr((210, 0), (213.5, 0), (217.5, 1.06), (219, 1), (252, 1), (261, .45), (267, 0))  # degetele întinse: două până la capăt, al treilea doar la „trei”
_d3 = tr((210, 0), (213.5, 0), (217.5, 1.06), (219, 1), (237.5, 1), (241, 0))
_scap = tr((170, 0), (173, 1), (179, 1), (183.5, 0))  # cât de departe e degetul scăpat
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
        import blup as B
        import bpy
        import lume as L
        import odaie as O
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.O, s.bpy, s.M, s.V = B, L, O, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; O.BRAD = (3.10, 2.05); O.FER = FEREASTRA; O.build(sc); s.lum = O.lumini_; s.b = B.Blup(c); L.setup(sc, w, h, spp, look); s.jig = {}; s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .18
        for o in bpy.data.objects:
            if o.name.startswith("cadou") and o.parent is None: o.location = (0, 0, -60)  # cadourile s-au deschis deja
        for o in bpy.data.objects:
            if o.name.startswith(("deal_alb", "casa_mica", "acop_alb", "geam_mic", "brad_alb")): o.location.z += .95
        s.brad = O.brad(c); s.brad.scale = (.80,) * 3; s.bec, s.becuri, s.fir = O.luminite(c, s.brad); s.ninge = [(o, FEREASTRA[0] + (x - FEREASTRA[0]) * 1.32, y, z0, v, ph) for o, x, y, z0, v, ph in O.ninsoare(c)]; s.stea = O.stea(c); s.stea.parent = s.brad; s.stea.location = (0, 0, O.VARF + .27); rng = np.random.default_rng(8); K = [("rosu", "simplu"), ("auriu", "simplu"), ("turcoaz", "buline"), ("alb", "dungi"), ("mov", "simplu"), ("portocaliu", "buline"), ("roz", "simplu")]
        for i in range(38): t = (i + .5) / 38; z = .95 + (O.VARF - 1.6) * t ** .85; g = O.Glob(c, rng.uniform(.105, .155), *K[i % 7]); g.e.parent = s.brad; a = 2.39996 * i; g.e.location = (O.raza(z) * .98 * math.cos(a), O.raza(z) * .98 * math.sin(a), z)
        bpy.data.objects["luna"].location = (*pe_cer(-1.98, 3.95, 0)[0][:1], 21.0, 6.4); s.luna = bpy.data.objects["luna"]
        s.face_ceas(c); s.coif = s.face_coif(c); s.face_suflatoare(c); s.baloane(c); s.fanioane(c)
        s.key = L.key(sc, c, [*s.b.parts.values(), *s.b.eyes, *s.coif_o, *s.trb_o]); s.foc = L.light(sc, c, "AREA", 0, (-2.7, -2.2, 3.6), (.2, -1.0, 1.0), 1.8, (1, 1, 1)); s.foc.data.shape = "DISK"; s.foc.visible_glossy = False
        # confetti: 170 care zboară, 130 deja pe jos
        cul = [(1.0, .50, .05), (1.0, .16, .36), (.010, .42, .47), (.95, .93, .88), (.34, .05, .62), (1.0, .20, .012)]; rng = np.random.default_rng(3); s.conf = []; me = [L.rbox(.135, .010, .075, L.mat(f"conf{i}", q, .35, .4), .004, f"conf{i}", 1) for i, q in enumerate(cul)]
        for i in range(170): a = rng.uniform(0, 2 * math.pi); s.conf.append((L.obj(c, "confetti", me[i % 6], (0, 0, -30)), a, rng.uniform(.5, 4.2), rng.uniform(4.0, 10.5), rng.uniform(.75, 1.35), rng.uniform(0, 6.28), rng.uniform(4, 11), rng.uniform(-1.2, 1.2), rng.uniform(-2.3, 2.3), rng.uniform(-3.0, 1.6)))
        for i in range(130): L.obj(c, "confetti_jos", me[i % 6], (rng.uniform(-2.9, 2.9), rng.uniform(-4.2, 2.6), .055), (math.pi / 2 + rng.uniform(-.12, .12), rng.uniform(-.12, .12), rng.uniform(0, 6.28)), rng.uniform(.8, 1.1))
        # artificiile: o plasă pentru fiecare foc
        V, F = C._bila(1.0, 6); s.bob = V, F; s.foc_o = []
        for i, col in enumerate([a[4] for a in ART] + ["auriu"]): m = O.lumina_proprie(f"foc_{col}", FOC[col], 3.2); me_ = bpy.data.meshes.new(f"foc{i}"); me_.materials.append(m); s.foc_o.append(L.obj(c, f"foc{i}", me_))
        s.stl = 0.0; s.vizibile = s.becuri; s.halo = (0, 0); s.scantei = []

    # ---- obiectele petrecerii
    def face_ceas(s, c):
        """Ceas rotund de perete: ramă aurie, cadran crem, cifre rotunjite, trei ace."""
        L, O = s.L, s.O; aur = L.mat("rama_ceas", (1.0, .50, .06), .26, .85); crem = L.mat("cadran", (.95, .91, .82), .5, .3); tq = L.mat("inel_ceas", (.010, .40, .45), .35, .6); neg = L.mat("ac_ceas", (.055, .012, .10), .35, .6); ros = L.mat("secundar", (.86, .02, .03), .35, .6); e = s.bpy.data.objects.new("ceas", None); c.objects.link(e); e.location = (CEAS_XZ[0], O.YW - .11, CEAS_XZ[1]); s.ceas = e

        def pun(me, loc=(0, 0, 0), rot=(0, 0, 0), sc=1, par=None): o = L.obj(c, "ceas_p", me, loc, rot, sc); o.parent = par or e; return o
        pun(L.torus(RC, .085, aur, "rama", 72, 20), rot=(math.pi / 2, 0, 0)); pun(L.torus(RC - .10, .030, tq, "inel_i", 72, 12), (0, -.03, 0), (math.pi / 2, 0, 0)); pun(L.ball_mesh("cadran", 1, crem, 64), (0, .03, 0), sc=(RC, .05, RC)); pun(L.ball_mesh("buton_c", .085, aur, 24), (0, -.02, RC + .11)); pun(L.torus(.10, .026, aur, "toarta", 32, 10), (0, -.02, RC + .25), (math.pi / 2, 0, 0))
        for i in range(12):
            a = i * math.pi / 6; r = RC * .595
            if i % 3: pun(L.ball_mesh("punct_c", 1, tq, 16), (RC * .72 * math.sin(a), -.030, RC * .72 * math.cos(a)), sc=(.026, .012, .026)); continue
            t = {0: "12", 3: "3", 6: "6", 9: "9"}[i]; h = .175
            for j, ch in enumerate(t): P = (cifra(ch, 30) - np.array([.30, .5])) * h + np.array([(j - (len(t) - 1) / 2) * .115, 0]); pun(L.tube([(x, 0, z) for x, z in P], .0165, neg, "cifra", 10, ch == "0"), (r * math.sin(a), -.036, r * math.cos(a)))
        s.ace = []
        for l, wd, m, y in ((.25, .072, neg, -.055), (.41, .050, neg, -.072), (.44, .018, ros, -.086)): p = s.bpy.data.objects.new("ac", None); c.objects.link(p); p.parent = e; p.location = (0, y, 0); pun(L.rbox(wd, .014, l + .09, m, wd * .45, "ac"), (0, 0, l / 2 - .045), par=p); s.ace.append(p)
        pun(L.ball_mesh("butuc", 1, aur, 24), (0, -.090, 0), sc=(.045, .025, .045))

    def face_coif(s, c):
        """Coiful de petrecere: con cu buline, ciucure pufos sus, beteală pe margine."""
        L, B = s.L, s.B; n, k = 14, 64; m = C.hartie("coif", (.010, .40, .45), (1.0, .60, .05), 6.2, .20); e = s.bpy.data.objects.new("coif", None); c.objects.link(e); V, W = [], []; H, r0 = .86, .385
        for i in range(n):
            t = i / (n - 1); r = r0 * (1 - t) ** .96 + .012
            for j in range(k): a = 2 * math.pi * j / k; V.append((r * math.cos(a), r * math.sin(a), H * t)); W.append((a * r0 * .80 * (1 - .45 * t), H * t, 0))
        me = s.bpy.data.meshes.new("coif"); me.materials.append(m); B.set_mesh(me, np.array(V), B.grid_faces(n, k, True)[:, ::-1], {"rp": np.array(W)}); aur = L.mat("beteala", (1.0, .52, .05), .30, .7); rng = np.random.default_rng(6); fire = []
        for i in range(150): a = rng.uniform(0, 2 * math.pi); q = rng.uniform(-1, 1); u = np.array([math.cos(a) * math.cos(q), math.sin(a) * math.cos(q), math.sin(q)]); fire.append((np.array([r0 * math.cos(a), r0 * math.sin(a), .02]), u * rng.uniform(.05, .10)))
        for i in range(260): z = rng.uniform(-1, 1); a = rng.uniform(0, 2 * math.pi); q = math.sqrt(1 - z * z); fire.append((np.array([0, 0, H + .05]), np.array([q * math.cos(a), q * math.sin(a), z]) * rng.uniform(.13, .17)))
        V, F = [], []
        for p, d in fire: t = np.cross(d, (0.3, .5, .8)); t = t / np.linalg.norm(t) * .012; b = np.cross(d, t); b = b / np.linalg.norm(b) * .012; k0 = len(V); V += [p + t, p - t * .5 + b * .87, p - t * .5 - b * .87, p + d + t * .7, p + d - t * .35 + b * .6, p + d - t * .35 - b * .6]; F += [(k0, k0 + 1, k0 + 4), (k0, k0 + 4, k0 + 3), (k0 + 1, k0 + 2, k0 + 5), (k0 + 1, k0 + 5, k0 + 4), (k0 + 2, k0, k0 + 3), (k0 + 2, k0 + 3, k0 + 5), (k0 + 3, k0 + 4, k0 + 5)]
        s.coif_o = [L.obj(c, "coif_con", me), L.obj(c, "coif_fire", L.mesh("coif_fire", V, F, aur, smooth=False)), L.obj(c, "coif_miez", L.ball_mesh("coif_miez", .115, aur, 24), (0, 0, H + .05)), L.obj(c, "coif_inel", L.torus(r0, .030, aur, "coif_inel", 64, 10))]
        for o in s.coif_o: o.parent = e
        return e

    def face_suflatoare(s, c):
        L = s.L; m = s.bpy.data.materials.new("dungi"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .30; b.inputs["Coat Weight"].default_value = .6; at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; sp = N.new("ShaderNodeSeparateXYZ"); K.new(at.outputs["Vector"], sp.inputs[0])
        q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY_ADD"; q.inputs[1].default_value = .8; K.new(sp.outputs["Y"], q.inputs[0]); K.new(sp.outputs["X"], q.inputs[2]); d = N.new("ShaderNodeMath"); d.operation = "MULTIPLY"; d.inputs[1].default_value = 3.1; K.new(q.outputs[0], d.inputs[0]); fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; K.new(d.outputs[0], fr.inputs[0]); r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; K.new(fr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
        e[0].position = 0; e[0].color = (.010, .42, .47, 1); e[1].position = .5; e[1].color = (1.0, .62, .05, 1); z = e.new(.25); z.color = (.95, .92, .84, 1); z = e.new(.75); z.color = (.95, .92, .84, 1); K.new(r.outputs[0], b.inputs["Base Color"])
        s.trb = s.bpy.data.objects.new("suflatoare", None); c.objects.link(s.trb); s.trb.rotation_mode = "QUATERNION"; me = s.bpy.data.meshes.new("hartie_s"); me.materials.append(m); s.hart = L.obj(c, "hartie_s", me); pr = [(-.16, .02), (-.16, .070), (-.03, .098), (.005, .104), (.03, .098), (.05, .072), (.10, .056), (.12, .045), (.12, .0)]; k = 28; mst = L.mesh("mustiuc", [(x, r * math.cos(2 * math.pi * j / k), r * math.sin(2 * math.pi * j / k)) for x, r in pr for j in range(k)], [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(pr) - 1) for j in range(k)], L.mat("mustiuc", (.86, .04, .05), .25, .8)); s.trb_o = [s.hart, L.obj(c, "mustiuc", mst)]
        for o in s.trb_o: o.parent = s.trb

    def baloane(s, c):
        """Baloane lucioase: unele pe jos, unele legate cu sfoară, care plutesc."""
        L = s.L; s.bal = []; sf = L.mat("sfoara", (.92, .90, .84), .7, 0); me = {}
        for i, (x, y, z, r, cul) in enumerate(((-2.12, -.05, .47, .47, "turcoaz"), (-1.62, 1.25, .43, .42, "portocaliu"), (-2.20, 1.55, 1.55, .43, "auriu"), (2.12, -.25, .45, .45, "auriu"), (1.72, 1.15, .40, .39, "mov"), (2.28, .95, 1.42, .42, "turcoaz"))):
            m = L.mat(f"balon_{cul}", {"turcoaz": (.010, .46, .52), "portocaliu": (1.0, .20, .012), "auriu": (1.0, .52, .05), "mov": (.36, .06, .70)}[cul], .12, 1.0, .25, .15)
            if cul not in me: a = L.ball_mesh(f"balon_{cul}", 1, m, 40); [setattr(v, "co", (v.co.x * (1 - .16 * max(0, -v.co.z)), v.co.y * (1 - .16 * max(0, -v.co.z)), v.co.z * (1.16 if v.co.z < 0 else 1.05))) for v in a.vertices]; me[cul] = a, L.mesh(f"nod_{cul}", [(.09 * math.cos(q), .09 * math.sin(q), -1.27) for q in np.linspace(0, 6.283, 12, endpoint=False)] + [(0, 0, -1.10)], [(j, (j + 1) % 12, 12) for j in range(12)], m)
            e = s.bpy.data.objects.new("balon", None); c.objects.link(e); e.location = (x, y, z); e.scale = (r,) * 3; zb = z > 1; e.rotation_euler = (0, 0, 0) if zb else (.9 + .5 * i, .5 * math.sin(i * 2.1), i * 1.3)
            for q in me[cul]: o = L.obj(c, "balon_p", q); o.parent = e
            if zb: L.obj(c, "sfoara", L.tube([(x + .05 * math.sin(t * 7), y, z - 1.27 * r - (z - 1.27 * r) * t) for t in np.linspace(0, 1, 14)], .010, sf, "sfoara", 6))
            s.bal.append((e, x, y, z, i * 1.7, zb))

    def fanioane(s, c):
        """Steguleț lângă steguleț, pe o sfoară prinsă sub pervaz."""
        L, O = s.L, s.O; y = O.YW - .60; cul = [(.86, .03, .035), (1.0, .55, .05), (.010, .42, .47), (.93, .90, .82), (.36, .06, .70)]; ms = [L.mat(f"fanion{i}", q, .75, .05) for i, q in enumerate(cul)]; P = []
        for a, b in ((-3.0, -1.55), (-1.55, -.10), (-.10, 1.35), (1.35, 2.80)): P += [(a + (b - a) * t, y, 2.12 - .30 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 24, endpoint=False)]
        P.append((2.80, y, 2.12)); L.obj(c, "sfoara_f", L.tube(P, .012, L.mat("sfoara", (.92, .90, .84), .7, 0), "sfoara_f", 8)); P = np.array(P)
        for i in range(24): x = -2.88 + i * .235; z = float(np.interp(x, P[:, 0], P[:, 2])); L.obj(c, "fanion", L.mesh(f"fanion{i % 5}", [(-.095, -.012, 0), (.095, -.012, 0), (0, -.03, -.235), (-.095, .012, 0), (.095, .012, 0), (0, -.01, -.235)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], ms[i % 5], smooth=False), (x, y, z), (0, .12 * math.sin(i * 2.3), 0))

    # ---- Blup
    def strans(s, f, sh, q): return None

    def poza(s, f, sh, q, say=None):
        if sh["n"] not in s.jig: s.jig[sh["n"]] = R.jiggle(sh)
        js, jb = s.jig[sh["n"]].get(int(f), (0, 0)); p = s.pose(q, js, jb, say); p.lidL, p.lidR = q.get("lL", p.lid), q.get("lR", p.lid); p.lidlow = q["lidlow"]; p.iris = .80 if sh["n"] == "pleoape" else 1.0
        if sh["n"] == "pleoape": p.brat = s.degete(f, p); p.lipire = .022
        if sh["n"] == "numara" and 212 <= f <= 268: p.brat = [s.numaratoare(f)]; p.lipire = .06
        return p

    def degete(s, f, p):
        """Mâinile care țin pleoapele: arătătorul sus, degetul mare jos, celelalte două răsfirate. Când scapă arătătorul, pleoapa cade."""
        o = []; E = s.B.EYE

        def deget(a, m, b, r0, r1, k=5): t = np.linspace(0, 1, k)[:, None]; Q = (1 - t) ** 2 * a + 2 * t * (1 - t) * m + t * t * b; r = np.linspace(r0, r1, k); return [(Q[i], Q[i + 1], r[i], r[i + 1]) for i in range(k - 1)]
        for l, lid, sc in ((-1, p.lidL, float(_scap(f))), (1, p.lidR, 0.0)):
            up = math.radians(62 - 100 * lid); zs = E["z"] + E["r"][2] * math.sin(up); a = s.B.arm_pts(l, .55, .9)[0]; tr_ = .010 * math.sin(f * 2.4 + l); w = .05 * math.sin(f * .55 + l)
            pal = np.array([l * .93, -1.10, 1.25 + tr_]); (q1, n1), (q2, n2) = s.B.front(l * .375, min(zs + .085, 1.65)), s.B.front(l * .395, E["z"] - .365); t1 = np.array(q1, float) + np.array(n1, float) * .100 + np.array([l * .12, -.12, .26]) * sc; t2 = np.array(q2, float) + np.array(n2, float) * .090
            L_ = float(np.linalg.norm(pal - a)); P = hermite(a, np.array([l * 1.0, -.45, -.05]) * L_ * 1.35, pal, np.array([-l * .45, -.25, .30]) * L_ * 1.0, 18); u = np.linspace(0, 1, 18); b1, b2 = pal + np.array([-l * .06, -.03, .10]), pal + np.array([-l * .08, -.03, -.08])
            dg = deget(b1, np.array([l * .78, -1.22, zs + .24]), t1, .082, .070) + deget(b2, np.array([l * .78, -1.20, E["z"] - .40]), t2, .082, .070) + deget(pal + np.array([0, -.02, .10]), pal + np.array([l * .02, -.10, .30]), pal + np.array([-l * (.02 + w), -.12, .46]), .078, .068, 4) + deget(pal + np.array([l * .05, 0, .06]), pal + np.array([l * .16, -.05, .22]), pal + np.array([l * (.20 - w), -.07, .38]), .078, .066, 4)
            o.append((l, P, .122 + .050 * net((u - .70) / .24), dg))
        return o

    def numaratoare(s, f):
        """Numără pe degete: trei; la „doi” unul se strânge; când adoarme, mâna i se lasă încet în jos."""
        l, u = -1, float(_num(f)); a = s.B.arm_pts(l, .30, .3)[0]; jos = s.B.arm_pts(l, .20, .3)[1]; pal = jos + (np.array([-1.20, -.78, 1.36]) - jos) * u + np.array([0, 0, .02 * math.sin(f * .5) * u]); T = np.array([-.20 - .75 * (1 - u), -.12, .10 + .95 * u]); T /= np.linalg.norm(T); N = np.cross(T, np.array([0, 1.0, 0])); N /= np.linalg.norm(N)
        L_ = float(np.linalg.norm(pal - a)); P = hermite(a, np.array([-1.0, -.30, -.25 * u]) * L_ * 1.15, pal, T * L_ * .95, 16); v = np.linspace(0, 1, 16); o = []
        for g, k in ((.56, float(_d1(f))), (0.0, float(_d1(f))), (-.56, float(_d3(f)))): d = T * math.cos(g) + N * math.sin(g); o.append((pal + d * .07, pal + d * (.12 + .33 * k), .092, .083))
        o.append((pal + N * .07 + np.array([0, -.11, .02]), pal - N * .08 + np.array([0, -.14, .06]), .074, .068)); return l, P, .125 + .045 * net((v - .62) / .3) + .018 * u * net((v - .75) / .25), o

    def capul(s, C_, sus=1.95): v = s.pe_corp(C_, [(0, 0, sus), (0, 0, sus - .40), (.25, 0, sus - .15)]); up = (v[0] - v[1]) / np.linalg.norm(v[0] - v[1]); return v[0], up, v[2]

    def coiful(s, f, sh, C_):
        """Coiful pe cap: stă pe-o parte, sare puțin la aterizări, alunecă atunci când adoarme."""
        v, up, _ = s.capul(C_); n = sh["n"]; an, e = .16, 0.0
        if n == "petrecere": b = sare(f); an = .16 + .10 * math.sin(f / 12 * math.pi); e = .10 * float(net((f - 12) / 4)) * max(0.0, math.sin((b - .12) / .6 * math.pi)) if .12 < b < .72 else 0.0
        elif n == "obosit": an = .34 + .05 * math.sin((f - 90) / 48 * 2 * math.pi)
        elif n == "pleoape": an = .30
        elif n in ("numara", "focuri"):
            an = .34 + .10 * float(net((f - 262) / 18))
            if 283 <= f < 293: u = (f - 283) / 10; e = .34 * 4 * u * (1 - u); an += .35 * math.sin(u * math.pi)
        elif n == "ani":
            an = .30 - .16 * float(net((f - 374) / 5)) + .26 * float(net((f - 412) / 12))
            for a, b_, k in ((383, 395, .22), (397, 407, .12), (427, 437, .30)):
                if a <= f < b_: u = (f - a) / (b_ - a); e = k * 4 * u * (1 - u); an += .25 * math.sin(u * math.pi) * (1 if a > 400 else -1)
        Ry = np.array([[math.cos(an), 0, math.sin(an)], [0, 1, 0], [-math.sin(an), 0, math.cos(an)]]); Z = Ry @ up; X = np.array([1.0, 0, 0]); X = X - Z * (X @ Z); X /= np.linalg.norm(X); H_ = np.stack([X, np.cross(Z, X), Z], 1); return v - Z * .135 + np.array([.30 * math.sin(an) * .55, -.02, e]), H_

    def suflat(s, f, C_):
        """Unde e suflătoarea: între buze sau în mâna dreaptă. Întoarce originea, direcția și „susul” ei."""
        q, n = s.B.front(0.0, s.B.MOUTH_Z - .02); g = s.pe_corp(C_, [np.array(q, float) + np.array(n, float) * .03, np.array(q, float) + np.array(n, float) * .53]); dg = g[1] - g[0]; dg = dg / np.linalg.norm(dg) + np.array([0, 0, .10]); k = float(_mana(f)); o, d = g[0], dg
        if k > 0: a, h = s.B.arm_pts(1, C_[2]["armR"], C_[2]["fR"]); w = s.pe_corp(C_, [a, h, h + (h - a) * .30]); dh = (w[1] - w[0]) / np.linalg.norm(w[1] - w[0]); dh = dh + np.array([.10, -.35, .45 * float(net((C_[2]["armR"] - .3) / .3)) - .30 * float(net((.35 - C_[2]["armR"]) / .2))]); o = g[0] * (1 - k) + w[2] * k + np.array([0, -.35, 0]) * 4 * k * (1 - k) * .5; d = dg / np.linalg.norm(dg) * (1 - k) + dh / np.linalg.norm(dh) * k
        d = d / np.linalg.norm(d); sus = np.array([0, 0, 1.0]); sus = sus - d * (sus @ d); sus /= np.linalg.norm(sus) + 1e-9; return o, d, sus

    def frame(s, f, balls=None, say=None, h=.02):
        sh = shot_at(f); q = R.params(f, sh); n = sh["n"]; L, O = s.L, s.O; r = s.b.root; r.rotation_mode = "ZYX"; r.animation_data_clear(); ins = lambda t: min(max(t, sh["a"]), sh["b"] - 1e-3)  # noqa: E731
        if n == "ceas": r.location = (0, 0, -40); s.coif.location = (0, 0, -40); s.trb.location = (0, 0, -40); s.coif.animation_data_clear(); s.trb.animation_data_clear(); C_ = None
        else:
            p = s.poza(f, sh, q, say.get(f) if say else None); s.b.pose(p, h); s.b.colour("roz")
            for d in (-.25, .25, 0):
                k = R.params(ins(f + d), sh); r.location = (k["x"], k["y"], k["z"] + .035); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3
                if s.blur: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]
            C_ = s.corp(f, sh)

            def cf(t): P, A = s.coiful(t, sh, s.corp(t, sh)); return P, tuple(s.M(A.tolist()).to_euler("XYZ"))
            s.pune(s.coif, f, sh, cf); s.trb.animation_data_clear(); trm = .10 * math.sin(f * 2.6) * float(_u(f) > .9) * float(_mana(f) < .1); V, F, W = hartia(_u(f), _jos(f), trm * .6); s.B.set_mesh(s.hart.data, V, F, {"rp": W})
            for d in ((-.25, .25, 0) if s.blur else (0,)):
                o, dr, sus = s.suflat(ins(f + d), s.corp(ins(f + d), sh)); A = np.stack([dr, np.cross(sus, dr), sus], 1); s.trb.location = o; s.trb.rotation_quaternion = s.M(A.tolist()).to_quaternion()
                if s.blur: s.trb.keyframe_insert("location", frame=f + d); s.trb.keyframe_insert("rotation_quaternion", frame=f + d)
        # ceasul
        for e, a in zip(s.ace, ceasul(f)):
            e.rotation_euler = (0, a, 0)
        if s.blur and n == "ceas":
            for d in (-.25, .25, 0):
                for e, a in zip(s.ace, ceasul(ins(f + d))): e.rotation_euler = (0, a, 0); e.keyframe_insert("rotation_euler", frame=f + d)
        else: [e.animation_data_clear() for e in s.ace]
        # baloanele saltă pe tact cât ține petrecerea
        viu = {"petrecere": 1.0, "ani": float(net((f - 376) / 4) * net((416 - f) / 6))}.get(n, 0.0)
        for e, x, y, z, ph, zb in s.bal: e.location = (x + .03 * math.sin(f * .05 + ph), y, z + (.05 * math.sin(f * .06 + ph) if zb else .10 * viu * abs(math.sin(f / 12 * math.pi + ph * .0))))
        # confetti: plouă la petrecere, explodează la „La mulți ani!”
        for i, (o, a, vr, vz, vt, ph, w_, la, x0, y0) in enumerate(s.conf):
            def zb(t, i=i, a=a, vr=vr, vz=vz, vt=vt, ph=ph, w=w_, la=la, x0=x0, y0=y0):
                if n == "petrecere":
                    if i % 3: return None
                    z = 6.6 - ((t / FPS + 4.0) * 1.15 * vt + ph * 1.1) % 6.6; c_ = np.array([x0 + .16 * math.sin(2.6 * t / FPS + ph), y0, max(.03, z)])
                elif n == "ani" and t >= 377:
                    u = (t - 377) / FPS; e = (1 - math.exp(-2.4 * u)) / 2.4; c_ = np.array([.62 + math.cos(a) * vr * 1.1 * e + .10 * la * math.sin(3 * u + ph), -.85 + math.sin(a) * vr * e * (1.25 if math.sin(a) < 0 else .5), max(.03, 1.6 + vz * .95 * e - vt * 1.25 * u)])
                else: return None
                if np.linalg.norm((c_ - np.array([.62 if n == "ani" else .25, -.85, 1.3])) / np.array([1.5, 1.15, 1.9])) < 1: return None  # nu trece prin Blup
                return c_, (w * t / FPS + ph, .8 * math.sin(2.5 * t / FPS + ph), 1.7 * w * t / FPS)
            s.pune(o, f, sh, zb)
        # artificiile
        s.scantei = []; V0, F0 = s.bob
        for i, o in enumerate(s.foc_o):
            w = (foc(i, f) if i < len(ART) else anul(f)) if n in ("focuri", "ani") else None
            if w is None or float(np.max(w[3])) < 1e-4: o.data.clear_geometry(); continue
            P, T, lg, rz = w; T = T / (np.linalg.norm(T, axis=1)[:, None] + 1e-9); A = np.cross(T, np.array([0, 1.0, 0]) + .01); A /= np.linalg.norm(A, axis=1)[:, None]; Bn = np.cross(T, A); V = P[:, None] + V0[None, :, 2:3] * T[:, None] * lg[:, None, None] + V0[None, :, 0:1] * A[:, None] * rz[:, None, None] + V0[None, :, 1:2] * Bn[:, None] * rz[:, None, None]
            m = len(V0); s.B.set_mesh(o.data, V.reshape(-1, 3), (F0[None] + (np.arange(len(P)) * m)[:, None, None]).reshape(-1, 3).astype(np.int32)); s.scantei.append((P, rz, np.array(FOC[ART[i][4] if i < len(ART) else "auriu"])))
        # luminile: petrecere aprinsă; spre miezul nopții rămân lampa mică, bradul și artificiile
        w = 1.0 if (f // 12) % 2 == 0 else .55; s.halo = (2.6 * w, 2.6 * (1.55 - w)); dim = {"petrecere": 1.0, "ceas": .95, "obosit": .74, "pleoape": .80, "numara": .66}.get(n, .40); fl = fulger(f) if n in ("focuri", "ani") else np.zeros(3); t = float(fl.max()); s.stl = .4
        for m, v in zip(s.bec, s.halo): m.node_tree.nodes["EM"].inputs[1].default_value = v
        s.lum[0].data.energy = O.ENERGII[0] * dim; s.lum[1].data.energy = 230 + 900 * t; s.lum[1].data.color = tuple(np.array((.38, .58, 1.0)) * (1 - min(1, t)) + fl / max(t, 1e-6) * min(1, t)) if t > 0 else (.38, .58, 1.0); s.lum[2].data.energy = 90; s.foc.data.energy = 150 * t; s.foc.data.color = tuple(fl / max(t, 1e-6)) if t > 0 else (1, 1, 1); s.sc.world.node_tree.nodes["Background"].inputs[1].default_value = O.AMBIENT * dim; O.fulgi(s.ninge, f / FPS)
        x_, z_ = {"petrecere": (-2.02, 3.55), "ceas": (-1.6, 3.8)}.get(n, (-2.25, 4.02)); s.luna.location = (x_ * 2.34, 21.0, 1.95 + (z_ - 1.95) * 2.34) if n not in ("focuri", "ani") else (0, 21, -60)
        if s.sc.camera: s.sc.camera.animation_data_clear()
        loc, tgt, lens = sh["cam"](f); L.camera(s.sc, loc, tgt, lens, sh["foc"](f), sh["fst"])
        if C_: k = C_[0] @ s.V((0, -.6, 1.1)); k.z = max(k.z, 1.0); L.aim(s.key, k + s.V((-1.8, -4.5, 2.2)), k)
        s.key.data.energy = 185 * (.45 + .55 * dim); s.sc.frame_set(f)

    def render(s, path):
        super().render(path)
        if s.scantei: stralucire(s, path)


def stralucire(s, path):
    """Lumina din jurul scânteilor: doar acolo unde scânteia chiar se vede în cadru, în culoarea ei."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255; h, w = im.shape[:2]; cam = s.sc.camera; Mi = np.array(cam.matrix_world.inverted()); ln = cam.data.lens / 36 * h; q = 4 if h > 1000 else 2; G = np.zeros((h // q + 1, w // q + 1, 3), np.float32)
    for P, rz, c in s.scantei:
        W = P @ Mi[:3, :3].T + Mi[:3, 3]; x = w / 2 + W[:, 0] / -W[:, 2] * ln; y = h / 2 - W[:, 1] / -W[:, 2] * ln; r = rz / -W[:, 2] * ln
        for xi, yi, ri in zip(x, y, r):
            if not (1 <= xi < w - 2 and 1 <= yi < h - 2) or ri < .4: continue
            a = im[int(yi) - 1:int(yi) + 2, int(xi) - 1:int(xi) + 2].reshape(-1, 3).max(0); d = a / (a.max() + 1e-6) - c / c.max()
            if a.max() > .62 and np.abs(d).max() < .55: G[int(yi) // q, int(xi) // q] += c / c.max() * min(1.5, (ri / (5.5 * w / 1080)) ** 2)
    u = w / 1080 / q; B1 = gaussian_filter(G, (9 * u, 9 * u, 0)) * (2 * math.pi * (9 * u) ** 2) * .30; B2 = gaussian_filter(G, (34 * u, 34 * u, 0)) * (2 * math.pi * (34 * u) ** 2) * .035; B_ = np.clip(B1 + B2, 0, .85)
    B_ = np.asarray(Image.fromarray((np.clip(B_, 0, 1) * 255).astype(np.uint8)).resize(((w // q + 1) * q, (h // q + 1) * q), Image.BICUBIC)).astype(np.float32)[:h, :w] / 255; im = 1 - (1 - im) * (1 - B_); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
