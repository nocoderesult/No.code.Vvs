"""„Apără-l pe Blup 10 secunde!”: un nor plouă cu bile colorate, iar degetul celui care privește, ținut pe ecran deasupra lui
Blup, e umbrela. ROȘU, GALBEN, ALBASTRU… TOATE! După zece secunde Blup mulțumește și cere: „Acum ridică degetul!”. Cade o
singură bilă, tic… și apoi tot norul. Din grămadă se văd întâi numai ochii. „Încă o dată!”
20 s la 24 cadre/s, pe tact de 120 bătăi (12 cadre). Cadrul stă pe loc cât ține degetul (altfel degetul ar aluneca de pe el);
degetul desenat și scrisul se pun la montaj (studio/kids_film_ploaie.py), cu `proi`, exact unde e umbrela din fizică.

  python ploaie.py sim                       # fizica bilelor → ploaie_bile.npz (o dată; aceeași pentru imagine și pentru sunet)
  python ploaie.py cadre - DIR 0:480:20+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import amestec as R  # noqa: E402
from amestec import lin  # noqa: E402
from cadou import hermite, palma  # noqa: E402
from tobogan import FPS, D, frames, spune, tr  # noqa: E402

FINAL = 480
VOCI = ("culori", "ploaie")
SAY = (("ajutor", 2), ("deget", 23), ("red", 80), ("yellow", 116), ("blue", 164), ("toate", 212), ("multumesc", 304), ("ridica", 331), ("again", 446))
GO, GATA, SUS, TIC, PLEOSC, OCHI, POP = 60, 300, 366, 378, 397, 420, 444  # prima bilă pe deget; gata cele 10 s; degetul se ridică; „tic”; cade norul; ies ochii; țâșnește
FAZE = (("rosu", 60, 108), ("galben", 108, 156), ("albastru", 156, 204), ("toate", 204, 300))  # câte o măsură; potopul, două
CUL = ("rosu", "galben", "albastru", "verde", "mov", "portocaliu")
RB = .185
DEG = dict(z=2.90, r=.45, x0=-.82, arc=.045, xm=.20)  # degetul: axa, raza, vârful, cât e de bombat
NOR, SUB_NOR = (0.0, .10, 5.05), 4.98  # norul; de la SUB_NOR în jos, o bilă a ieșit din el
BAZIN = (1.95, .17, (.17, .45))  # raza colacului, grosimea, înălțimile celor două inele
FISIER = Path(__file__).resolve().parent / "ploaie_bile.npz"
CAM0 = ((0.0, -11.3, 3.3), (0.0, 0.0, 2.54), 50)


def proi(P, cam=CAM0, W=1080, H=1920):
    """Puncte din lume → pixeli."""
    P = np.atleast_2d(np.asarray(P, float)); a, b, lens = cam; a, b = np.array(a, float), np.array(b, float); f = b - a; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); d = P - a; k = lens / 36 * H / (d @ f); return np.stack([W / 2 + d @ r * k, H / 2 - d @ u * k], 1)


# ---------------------------------------------------------------- bilele
def ploaia():
    """Când pornește fiecare bilă, de unde, cu ce viteză și ce culoare are."""
    r = np.random.default_rng(12); o = []
    for k, (n, a, b) in enumerate(FAZE):
        m = (56, 56, 56, 300)[k]
        for i in range(m):
            u = (i + r.uniform(.1, .9)) / m; t = a - 6 + (b - a - 6) * (u if k < 3 else u ** .82)  # primele cad cu 6 cadre înainte, ca să lovească pe tact
            c = k if k < 3 else int(r.integers(6)); x = r.uniform(-.95, .95) if k != 1 else .75 * math.sin(i / m * 4 * math.pi) + r.uniform(-.25, .25)  # galbenele vin legănat, dintr-o parte în alta
            o.append((t, x, r.uniform(-.48, .48), 5.02 + r.uniform(-.05, .15), -r.uniform(2.8, 4.8) * (1.25 if k == 3 else 1), c))
            if i == 0: o[-1] = (a - 6.0, (-.12, .30, -.30, .10)[k], -.05, 5.02, -3.8, c)  # prima din fiecare culoare lovește chiar pe tact
    o.append((SUS - 1.5, .04, -.10, 4.95, -.6, 1))  # singura, „tic”
    n = 0
    for lv in range(13):
        for ix in range(6):
            for iy in range(4): o.append((387, -1.0 + .40 * ix + r.uniform(-.045, .045) + (.1 if lv % 2 else -.1), -.62 + .40 * iy + r.uniform(-.04, .04), 4.85 + .385 * lv + r.uniform(-.03, .03), -6.0 - r.uniform(0, .8), int(r.integers(6)))); n += 1
    return np.array(o)


def simulate(nou=False):
    """Bile rigide (dinamică pe poziții, cu săritură din umbrelă). Rezultatul se ține în depozit: sunetul se face din aceleași lovituri."""
    if FISIER.exists() and not nou:
        d = np.load(FISIER); return dict(p=d["p"].astype(np.float32) * float(d["pas"]), v=d["v"].astype(np.float32) * float(d["pasv"]), c=d["c"], ev=d["ev"])
    from blup import sd_body
    S = ploaia(); N = len(S); rng = np.random.default_rng(5); sub = 8; dt = 1 / FPS / sub; g = 17.0; p = np.full((N, 3), -60.0); v = np.zeros((N, 3)); viu = np.zeros(N, bool); out = np.full((FINAL, N, 3), -60.0, np.float32); vel = np.zeros_like(out); ev = []; R0, r0, ZI = BAZIN; q0 = {}

    def corp(q, act, b0):
        """Blup ca obstacol, cu forma lui adevărată."""
        x, y, z, rx, rz, sz, k = b0; c = np.array([x, y, z]); near = act[np.linalg.norm(q[act] - c - [0, 0, .9 * k], axis=1) < 1.75 * k + .3]
        if not len(near): return None
        Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]]); Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]]); M = Rx @ Rz; kk = 1 / math.sqrt(sz); sc = np.array([kk, kk, sz]) * k; u = ((q[near] - c) @ M) / sc
        d = lambda w: sd_body(w[:, 0], w[:, 1], w[:, 2]) * min(kk, sz) * k; d0 = d(u); hit = d0 < RB  # noqa: E731
        if not hit.any(): return None
        e = .02; w = u[hit]; n = np.stack([d(w + np.eye(3)[i] * e) - d(w - np.eye(3)[i] * e) for i in range(3)], 1) / sc; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; n = n @ M.T; ix = near[hit]; q[ix] += n * np.minimum(RB - d0[hit], .10)[:, None]; return ix, n

    def deget(q, act):
        """Umbrela: vârf rotund, spate ușor bombat, ca bilele să curgă în lături. În adâncime are margini nevăzute."""
        X, Z = q[act, 0], q[act, 2]; zc = lambda x: DEG["z"] - DEG["arc"] * (x - DEG["xm"]) ** 2; pe = X >= DEG["x0"]; dx = np.where(pe, 0.0, X - DEG["x0"]); dz = Z - zc(np.maximum(X, DEG["x0"])); L = np.sqrt(dx * dx + dz * dz) + 1e-9; h = L < DEG["r"] + RB  # noqa: E731
        sus = (Z > 2.45) & (X > DEG["x0"] - .55); q[act[sus], 1] = np.clip(q[act[sus], 1], -.60, .60)
        if not h.any(): return None
        n = np.stack([np.where(pe, 2 * DEG["arc"] * (X - DEG["xm"]) * np.sign(dz), dx / L), np.zeros(len(X)), np.where(pe, np.sign(dz), dz / L)], 1)[h]; n /= np.linalg.norm(n, axis=1)[:, None]; ix = act[h]; q[ix] += n * np.minimum(DEG["r"] + RB - L[h], .12)[:, None]; return ix, n

    for f in range(FINAL):
        out[f][viu] = p[viu]; vel[f] = v
        for i in np.flatnonzero(~viu & (S[:, 0] >= f) & (S[:, 0] < f + 1)): q0[i] = True
        for j in range(sub):
            t = f + j / sub; nou_ = (~viu) & (S[:, 0] <= t) & (S[:, 0] > -1)
            if nou_.any(): viu[nou_] = True; p[nou_] = S[nou_, 1:4]; v[nou_] = 0; v[nou_, 2] = S[nou_, 4]; S[nou_, 0] = -9
            act = np.flatnonzero(viu)
            if not len(act): continue
            if abs(t - POP) < .5 / sub:  # țâșnește: bilele zboară în toate părțile
                a = p[act] - [0, 0, .25]; L = np.linalg.norm(a, axis=1)[:, None] + 1e-9; v[act] = a / L * rng.uniform(8.5, 14.5, len(act))[:, None]; v[act, 2] = np.abs(v[act, 2]) * .8 + rng.uniform(2.0, 6.5, len(act))
                h = act[(p[act, 1] < -.2) & (np.abs(p[act, 0]) < 1.25)]; w = np.linalg.norm(v[h, :2], axis=1); v[h, 0], v[h, 1] = np.where(p[h, 0] < 0, -1, 1) * w * rng.uniform(.72, .95, len(h)), -w * rng.uniform(.15, .5, len(h))  # cele din fața lui se dau în lături, ca o cortină
            if abs(t - PLEOSC + 4) < .5 / sub: ap = np.zeros(N, bool); ap[S[:, 4] < -5.9] = True; ap[(np.linalg.norm(p[:, :2], axis=1) < R0)] = True
            if abs(t - OCHI) < .5 / sub:  # ochii își fac loc: bilele din fața lor se rostogolesc la vale
                h = act[(p[act, 1] < -.35) & (np.abs(p[act, 0]) < .95) & (p[act, 2] > 1.02)]; v[h, 1] -= rng.uniform(1.4, 2.6, len(h)); v[h, 0] += np.sign(p[h, 0]) * rng.uniform(.3, 1.2, len(h)); v[h, 2] += rng.uniform(0, .5, len(h)); ap[h] = False
            if OCHI < t < OCHI + 14: h = act[(p[act, 1] < -.25) & (np.abs(p[act, 0]) < 1.05) & (p[act, 2] > .98)]; v[h, 1] -= 16 * dt; v[h, 0] += np.sign(p[h, 0]) * 9 * dt; ap[h] = False  # …și cele care mai vin
            q = parms(t + 1 / sub); b0 = (q["x"], q["y"], q["z"], q["rx"], q["rz"], q["sz"], q["k"]); v0 = v.copy(); v[act, 2] -= g * dt; q = p.copy(); q[act] += v[act] * dt; K = []
            for it in range(4):
                pr = cKDTree(q[act]).query_pairs(2 * RB, output_type="ndarray")
                if len(pr): A, B = act[pr[:, 0]], act[pr[:, 1]]; e = q[A] - q[B]; L = np.linalg.norm(e, axis=1) + 1e-9; c = (e / L[:, None]) * ((2 * RB - L) * .48)[:, None]; np.add.at(q, A, c); np.add.at(q, B, -c)
                if PLEOSC - 4 < t < POP:  # grămada: cât e în ea, bilele stau una pe alta, în pantă, nu curg ca apa
                    h = act[q[act, 2] > 2.9]; q[h, :2] *= np.minimum(1, 1.42 / (np.linalg.norm(q[h, :2], axis=1) + 1e-9))[:, None]  # în aer, coloana rămâne strânsă
                    rr = np.linalg.norm(q[act, :2], axis=1) + 1e-9; lim = 2.42 - .52 * np.maximum(0, q[act, 2] - .55); h = (rr > lim) & (rr < lim + .5) & (q[act, 2] > .62) & ap[act]; q[act[h], :2] *= (lim[h] / rr[h])[:, None]
                if t < SUS:
                    k = deget(q, act)
                    if k: K.append((0, .52, k))
                k = corp(q, act, b0)
                if k: K.append((1, .42, k))
                if t < POP:
                    rr = np.linalg.norm(q[act, :2], axis=1) + 1e-9
                    for zi in ZI:
                        a, b = rr - R0, q[act, 2] - zi; L = np.sqrt(a * a + b * b) + 1e-9; h = L < r0 + RB
                        if h.any(): n = np.stack([q[act, 0] / rr * a / L, q[act, 1] / rr * a / L, b / L], 1)[h]; ix = act[h]; q[ix] += n * (r0 + RB - L[h])[:, None]; K.append((2, .45, (ix, n)))
                jos = act[q[act, 2] < RB]
                if len(jos): q[jos, 2] = RB; K.append((3, .40, (jos, np.tile([0.0, 0, 1], (len(jos), 1)))))
            v[act] = (q[act] - p[act]) / dt; vazut = set()
            if len(pr):  # bilele se freacă între ele
                A, B = act[pr[:, 0]], act[pr[:, 1]]; jos_ = (q[A, 2] < 2.6) & (q[B, 2] < 2.6); A, B = A[jos_], B[jos_]; m = (v[A] - v[B]) * .10; np.add.at(v, A, -m); np.add.at(v, B, m)
            pe = act[(q[act, 2] > DEG["z"] + .3) & (q[act, 2] < DEG["z"] + 1.2)]
            if GATA + 4 < t < SUS: v[pe, 0] += np.where(p[pe, 0] < DEG["xm"], -1, 1) * 9.0 * dt  # degetul se golește până îi mulțumește
            if t < SUS: vf = pe[(p[pe, 0] < DEG["x0"]) & (np.abs(v[pe, 0]) > 1.25)]; v[vf, 0] = np.clip(v[vf, 0], -1.25, 1.25)  # cad lângă el, în bazin, nu afară din cadru
            if PLEOSC - 8 < t < POP: v[act, 2] = np.minimum(v[act, 2], 2.6); w = np.linalg.norm(v[act, :2], axis=1); v[act, :2] *= np.minimum(1, 3.2 / (w + 1e-9))[:, None]
            for tip, el, (ix, n) in K:  # săritura din suprafețele fixe; o lovitură se numără o singură dată
                a = (v0[ix] * n).sum(1); h = a < -.7; m = (v[ix[h]] * n[h]).sum(1); v[ix[h]] += n[h] * np.maximum(0, -el * a[h] - m)[:, None]
                for i, w, nn in zip(ix[h], -a[h], n[h]):
                    if (i, tip) not in vazut: vazut.add((i, tip)); ev.append((t, tip, p[i, 0], w, S[i, 5]))
                    if tip == 0 and w > 2: v[i, 0] += rng.normal(.22 * np.sign(p[i, 0] - DEG["xm"]), .75)  # nu sar toate la fel
            sp = np.linalg.norm(v[act], axis=1); mx = 15.0; v[act] *= np.where(sp > mx, mx / (sp + 1e-9), 1)[:, None] * .9988; pe_jos = act[(q[act, 2] < RB + .01)]; v[pe_jos, :2] *= .988; rest = act[(sp < .5) & (q[act, 2] < 2.4)]; v[rest] *= .94; p = q
            dus = act[(np.abs(p[act, 0]) > 7) | (p[act, 1] < -11) | (p[act, 1] > 9)]; viu[dus] = False; p[dus] = -60; v[dus] = 0
    return dict(p=out, v=vel, c=S[:, 5].astype(np.int8), ev=np.array(ev, np.float32))


# ---------------------------------------------------------------- mișcarea lui Blup
P0 = dict(sz=.94, rx=D(-5), open=.80, width=.92, smile=-1.0, round=.55, pupil=.66, brow=1.0, tilt=1.0, lz=.46)  # la fel la cadrul 0 și la 480


def tact(t, a, b, h=1.0):
    """0 → 1 → 0 pe fiecare bătaie, numai între a și b."""
    return 0.0 if not a <= t < b else h * abs(math.sin((t - a) / 12 * math.pi))


C_ = dict(
    sz=tr((0, P0["sz"]), (18, .95), (24, 1.05), (30, .97), (36, 1.04), (42, .97), (48, 1.04), (55, .94), (59, .90), (62, .78), (67, .85), (72, .86), (78, 1.10), (83, .98), (89, 1.02), (96, 1.0), (204, 1.0), (208, .90), (213, 1.04), (220, .92), (236, .90), (250, .84), (256, .80), (282, .80), (290, .84), (298, .85), (303, 1.09), (308, .98), (316, 1.0), (366, 1.0), (371, .90), (375, 1.06), (377.5, 1.02), (379.5, .84), (383, 1.07), (387, .98), (392, 1.0), (396, .90), (399, .62), (417.5, .60), (425, 1.0), (428, .94), (435, .97), (441, .72), (443.5, .66), (446, 1.05), (451, 1.02), (456, .90), (461, 1.02), (470, 1.0), (480, P0["sz"])),
    z=tr((0, 0), (60, 0), (300, .06), (396, .06), (404, 0), (417.5, 0), (425, .15), (428, .11), (435, .13), (442, .04), (445, .30), (450, 1.15), (454, .90), (459, .08), (461, 0), (480, 0)),
    k=tr((0, 1), (441, 1), (446, 1.24), (454, 1.08), (462, 1.0), (480, 1)),
    rx=tr((0, P0["rx"]), (18, D(-3)), (26, 0), (52, 0), (58, D(-6)), (62, D(8)), (72, D(6)), (79, D(-7)), (90, D(-4)), (98, 0), (164, 0), (184, D(-6)), (198, D(-8)), (206, D(-8)), (236, D(-5)), (252, D(5)), (296, D(6)), (304, 0), (312, D(9)), (322, D(8)), (329, 0), (364, 0), (370, D(-10)), (386, D(-6)), (391, 0), (395, D(-8)), (399, D(6)), (417, D(5)), (425, 0), (444, 0), (461, D(-2)), (480, P0["rx"])),
    open=tr((0, P0["open"]), (20, .55), (50, .30), (56, .8), (60, .5), (63, .36), (72, .34), (77, .8), (92, .5), (98, .35), (108, .7), (154, .7), (180, .5), (186, .35), (198, .30), (206, .75), (236, .6), (250, .45), (256, .36), (290, .36), (300, .45), (326, .12), (330, .2), (364, .45), (372, .85), (377, .85), (379, .15), (386, .10), (392, .10), (395, .9), (399, .2), (417, .12), (438, .10), (443, .10), (445, 1.25), (464, 1.1), (480, P0["open"])),
    round=tr((0, P0["round"]), (24, .1), (50, .1), (56, .5), (62, 0), (76, .35), (86, 0), (200, 0), (206, .7), (236, .55), (250, .3), (255, 0), (394, 0), (396, .5), (400, 0), (466, 0), (480, P0["round"])),
    width=tr((0, P0["width"]), (24, 1.0), (62, 1.28), (72, 1.24), (78, 1.0), (204, 1.0), (250, 1.0), (256, 1.28), (290, 1.28), (300, .9), (386, .85), (392, .9), (444, 1.15), (464, 1.05), (480, P0["width"])),
    smile=tr((0, P0["smile"]), (20, .2), (50, .3), (58, -.9), (72, -.7), (81, .9), (198, 1.0), (206, -.9), (290, -.9), (300, -.3), (306, .8), (330, 1.0), (377, 1.0), (386, .0), (392, -.2), (396, -1.0), (428, .4), (438, 1.0), (464, 1.0), (480, P0["smile"])),
    pupil=tr((0, P0["pupil"]), (22, .95), (50, .95), (57, .70), (78, .9), (90, 1.05), (198, 1.05), (205, .62), (250, .64), (300, .85), (310, 1.1), (377, 1.1), (384, .95), (391, .95), (395, .58), (421, .72), (434, 1.05), (462, 1.0), (480, P0["pupil"])),
    brow=tr((0, P0["brow"]), (24, .85), (50, .9), (57, 1.2), (62, .2), (73, .5), (79, 1.1), (100, .6), (198, .6), (206, 1.25), (246, 1.1), (256, .2), (290, .2), (302, 1.0), (312, .5), (330, .6), (338, .95), (366, .9), (377, 1.0), (384, .75), (391, .9), (396, 1.3), (400, .2), (417, .3), (423, 1.0), (438, .6), (445, 1.0), (480, P0["brow"])),
    tilt=tr((0, P0["tilt"]), (24, .6), (50, .6), (58, 1.0), (72, .9), (82, 0), (180, -.25), (198, -.25), (206, 1.0), (296, 1.0), (304, .3), (312, .2), (332, -.35), (364, -.35), (370, 0), (384, 0), (392, .4), (397, .9), (424, .5), (436, 0), (462, .2), (480, P0["tilt"])),
    lz=tr((0, P0["lz"]), (18, .3), (22, -.05), (44, -.05), (46, .5), (50, .5), (56, .55), (72, .45), (78, .55), (86, .5), (89, .0), (95, .05), (98, -.05), (176, -.05), (180, .5), (200, .55), (250, .55), (290, .4), (302, .5), (307, 0), (329, -.05), (344, -.05), (347, .45), (351, -.05), (364, -.05), (368, .45), (380, .58), (384, .5), (387, -.05), (391, -.05), (394, .58), (421, .1), (434, 0), (462, 0), (474, .4), (480, P0["lz"])),
    lx=tr((0, 0), (86, 0), (89, -.5), (94, -.5), (97, .1), (99, 0), (232, 0), (235, -.4), (240, -.4), (243, .4), (248, .4), (251, 0), (299, 0), (301, .35), (304, -.2), (307, 0), (421, 0), (423, -.45), (427, -.45), (429, .45), (433, .45), (435.5, 0), (480, 0)),
    lid=tr((0, 0), (22, 0), (23.5, 1), (25, 0), (56, .05), (59, .3), (61, 1), (73, 1), (77, 0), (250, 0), (252.5, 1), (290, 1), (300, 0), (326, 0), (328, 1), (330, 0), (377.4, 0), (378.4, 1), (380.4, 1), (382, 0), (386, 0), (387.5, 1), (389, 0), (396, .2), (399, 1), (422, 1), (424, 0), (427, 0), (428, 1), (429.2, 0), (433.5, 0), (434.7, 1), (436, 0), (480, 0)),
    lidlow=tr((0, 0), (100, 0), (108, .25), (176, .25), (182, .45), (196, .45), (203, 0), (330, 0), (338, .45), (364, .45), (368, 0), (434, 0), (440, .35), (444, 0), (480, 0)),
    happy=tr((0, 0), (95, 0), (99, 1), (113, 1), (116, 0), (134, 0), (138, 1), (160, 1), (163, 0), (184, 0), (188, 1), (196, 1), (199, 0), (306, 0), (309, 1), (324, 1), (327, 0), (444, 0), (447, 1), (462, 1), (466, 0), (480, 0)),
    cheek=tr((0, .10), (56, .1), (62, .55), (72, .4), (80, 0), (250, 0), (256, .45), (290, .45), (300, 0), (396, 0), (400, .5), (421, .3), (430, .15), (438, .3), (443, 1.05), (445, 0), (480, .10)),
    armL=tr((0, .8), (20, .5), (50, .5), (60, .5), (74, .5), (82, .85), (98, .6), (108, .6), (182, .9), (187, 1.12), (198, 1.12), (205, .5), (300, .4), (330, .35), (364, .4), (370, 1.1), (392, .9), (396, .8), (400, .4), (438, .35), (443, .1), (446, 1.18), (464, 1.0), (480, .8)),
    armR=tr((0, .8), (20, .6), (25, 1.16), (48, 1.16), (56, .7), (60, .5), (74, .5), (82, .85), (98, .6), (108, .6), (182, .9), (187, 1.12), (198, 1.12), (205, .5), (300, .4), (330, .35), (364, .4), (370, 1.1), (392, .9), (396, .8), (400, .4), (438, .35), (443, .1), (446, 1.18), (464, 1.0), (480, .8)),
)


def parms(t):
    """Toată mișcarea, din cadrul t (merge și între cadre)."""
    q = dict(R.NOU); q.update({k: float(c(t)) for k, c in C_.items()}); s = math.sin
    frica = max(lin(t, 0, 1, 1, 1) * (1 - lin(t, 14, 24, 0, 1)), lin(t, 52, 58, 0, 1) * (1 - lin(t, 70, 78, 0, 1)), lin(t, 204, 209, 0, 1) * (1 - lin(t, 296, 301, 0, 1)), lin(t, 391, 395, 0, 1) * (1 - lin(t, 404, 415, 0, 1)), lin(t, 472, 480, 0, 1)); q["frica"] = frica; q["bx"] = .016 * s(t * 2.7) * frica
    if 24 <= t < 52: q["z"] += .05 * abs(s((t - 24) / 12 * math.pi)); q["armR"] += .05 * s((t - 24) / 6 * math.pi)
    d = lin(t, 106, 112, 0, 1) * (1 - lin(t, 152, 158, 0, 1))  # galben: dansează pe bătaie
    if d: u = (t - 108) / 12 * math.pi; q["z"] += d * .13 * abs(s(u)); q["sz"] *= 1 + d * (.07 * abs(s(u)) - .035); q["rz"] += d * D(8) * s(u / 1.0 + math.pi / 2) * 1.0; q["armL"] += d * .5 * s(u + math.pi / 2); q["armR"] -= d * .5 * s(u + math.pi / 2); q["bx"] += d * .05 * s(u + math.pi / 2)
    d = lin(t, 180, 186, 0, 1) * (1 - lin(t, 196, 202, 0, 1))  # albastru: își râde de nor, cu mâinile la urechi
    if d: u = (t - 180) / 12 * math.pi; q["rz"] += d * D(9) * s(u); q["bx"] += d * .06 * s(u); q["armL"] += d * .14 * s(t * 2.1); q["armR"] += d * .14 * s(t * 2.1 + 1.6); q["z"] += d * .05 * abs(s(u))
    for a in (338, 350, 361):  # „ridică”: mâinile fac semn în sus
        e = math.exp(-((t - a) / 3.0) ** 2); q["armL"] += .72 * e; q["armR"] += .72 * e; q["z"] += .06 * e
    if 212 <= t < 300: q["x"] += .012 * s(t * 3.1)
    q["air"] = float(np.clip((q["z"] - .35) / .5, 0, 1)); return q


def shots(): return [dict(n="tot", a=0, b=FINAL, tr={})]


def talk(tracks):
    out = {}
    for k, f0 in SAY:
        if k in tracks: spune(out, tracks[k], f0)
    return out


# ---------------------------------------------------------------- norul și camera
NORI = dict(
    s=tr((0, 1.24), (48, 1.24), (56, 1.08), (60, .95), (66, 1.0), (196, 1.0), (204, 1.17), (250, 1.20), (288, 1.12), (301, .70), (308, .76), (366, .72), (378, .74), (384, .80), (390, 1.22), (394, 1.30), (399, .95), (405, .52), (456, .5), (469, 1.28), (475, 1.24), (480, 1.24)),
    z=tr((0, -.74), (48, -.74), (57, .06), (61, 0), (300, 0), (306, .10), (384, .10), (390, 0), (404, 0), (418, 2.6), (456, 2.6), (469, -.84), (475, -.74), (480, -.74)),
    dark=tr((0, .42), (50, .42), (60, .30), (108, .22), (190, .22), (202, 1.0), (290, 1.0), (302, 0), (384, 0), (390, 1.0), (398, .8), (405, 0), (456, 0), (470, .42), (480, .42)))
NK = 2.3  # norul se topește la scară mare și se micșorează: rotocoalele rămân rotunde, nu se netezesc
PUF = ((0, .05, .10, .62), (.70, 0, .02, .55), (-.72, .02, .02, .56), (1.30, .02, -.04, .42), (-1.32, 0, -.04, .43), (1.76, .05, -.10, .27), (-1.78, .05, -.10, .28), (.30, 0, .58, .50), (-.38, .02, .54, .52), (.86, .04, .46, .36), (-.92, .04, .44, .36), (0, .10, .92, .30), (.42, -.42, -.02, .40), (-.40, -.44, .0, .42), (1.02, -.34, -.06, .34), (-1.04, -.34, -.06, .34), (.02, -.40, .42, .36))


def norul(t):
    q = {k: float(c(t)) for k, c in NORI.items()}; u = 1.0
    for f0, a in ((GO, .16), (108, .13), (156, .13), (204, .22), (252, .18), (390, .25)):  # se strânge și împinge afară fiecare rafală
        if f0 - 5 <= t < f0 + 14: e = t - f0; u *= 1 - a * math.exp(-max(0, e) / 4.5) * math.cos(max(0, e) * .85) if e >= 0 else 1 + a * .7 * math.sin((e + 5) / 5 * math.pi)
    tr_ = lin(t, 0, 1, 1, 1) * (1 - lin(t, 60, 66, 0, 1)) + (1 if 190 <= t < 300 or 384 <= t < 398 else 0); q["u"] = u; q["x"] = .030 * math.sin(t * 3.3) * tr_; q["zz"] = .018 * math.sin(t * 2.7 + 1) * tr_ + .035 * math.sin(t / 12 * math.pi); return q


def cam(t):
    """Nemișcată cât stă degetul pe ecran. După avalanșă se apropie de ochii dintre bile, iar la explozie sare la loc."""
    k = lin(t, 406, 424, 0, 1) * (1 - lin(t, 445, 458, 0, 1)); a = np.array(CAM0[0]) * (1 - k) + np.array((0, -7.7, 2.75)) * k; b = np.array(CAM0[1]) * (1 - k) + np.array((0, 0, 1.78)) * k; x = z = 0.0
    for f0, g in ((396, .11), (401, .09), (POP, .10)):
        if t >= f0: e = t - f0; w = g * math.exp(-e / 4.0); x += w * math.sin(e * 2.9); z += w * math.cos(e * 2.3)
    return tuple(a), (b[0] + x, b[1], b[2] + z), CAM0[2]


# ---------------------------------------------------------------- lumea: grădina cu piscina gonflabilă
def colac(L, c, z, seg, cul, faza):
    """Un inel de piscină gonflabilă, din perne lipite: strâns la cusături, bombat între ele."""
    R0, r0, _ = BAZIN; n, m = seg * 14, 22; V, F_ = [], []
    for i in range(n):
        u = (i / 14 + faza) % 1; a = 2 * math.pi * i / n; e = 1 - .16 * math.exp(-(min(u, 1 - u) / .055) ** 2)
        for j in range(m): b = 2 * math.pi * j / m; V.append(((R0 + r0 * e * math.cos(b)) * math.cos(a), (R0 + r0 * e * math.cos(b)) * math.sin(a), z + r0 * e * math.sin(b)))
    for i in range(n):
        for j in range(m): F_.append((i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m))
    me = L.mesh("colac", V, F_, cul[0])
    for q in cul[1:]: me.materials.append(q)
    me.polygons.foreach_set("material_index", np.repeat([int(i / 14 + faza) % len(cul) for i in range(n)], m).astype(np.int32)); me.update(); return L.obj(c, "colac", me)


def nor_mat(bpy, V):
    """Norul din față: alb și pufos sau negru de supărare („supărat” = 0…1)."""
    m = bpy.data.materials.new("norul"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); em = N.new("ShaderNodeEmission"); K.new(em.outputs[0], N["Material Output"].inputs[0]); g = N.new("ShaderNodeNewGeometry"); d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = V((-.38, -.50, .78)); K.new(g.outputs["Normal"], d.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; K.new(d.outputs["Value"], mr.inputs["Value"]); o = []
    for a, b, p0, p1 in (((.40, .60, .95), (1, 1, 1), .16, .74), ((.050, .045, .16), (.40, .38, .62), .20, .90)):
        r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "B_SPLINE"; e = r.color_ramp.elements; e[0].position, e[1].position = p0, p1; e[0].color = (*a, 1); e[1].color = (*b, 1); K.new(mr.outputs[0], r.inputs[0]); o.append(r.outputs[0])
    v = N.new("ShaderNodeValue"); v.name = "suparat"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(v.outputs[0], mx.inputs[0]); K.new(o[0], mx.inputs[6]); K.new(o[1], mx.inputs[7]); K.new(mx.outputs[2], em.inputs[0]); em.inputs[1].default_value = .97; return m


class Scene(R.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import bpy
        import blup as B
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.bpy, s.M, s.V = B, L, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; rng = np.random.default_rng(7); L.sky(sc); mx, my = 6.0, 12.0
        L.obj(c, "sol", L.mesh("sol", [(130 * math.cos(a), 130 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)], [tuple(range(64))], L.mat("sol", (.11, .33, .03), .9, 0)), (0, 0, -.004)); L.hills(c); L.clouds(c); next(o for o in c.objects if o.type == "MESH" and o.name.startswith("nor") and abs(o.location.x + 4.5) < .1).hide_render = True; s.sun = L.light(sc, c, "SUN", 4.2, (-5, -7, 9.5), (0, 0, 0), col=(1, .925, .80))
        lib = lambda x, y: math.hypot(x + mx, y + my) < R0 + .30  # noqa: E731
        R0 = BAZIN[0]; n0 = set(c.objects); L.grass(c, rng, dens, ((-11.5, -.5, -17.5, -5.5, .36), (-18, 6, -5.5, 2.0, .80)), lib); L.flowers(c, rng, (-11.5, -.5, -15.6, -4), 230, lib)
        for o in set(c.objects) - n0: o.location.x += mx; o.location.y += my
        L.trees(c, rng); cop = sorted((o for o in c.objects if o.name.startswith("copac")), key=lambda o: o.name); tru = sorted((o for o in c.objects if o.name.startswith("trunchi")), key=lambda o: o.name); tuf = sorted((o for o in c.objects if o.name.startswith("tufis")), key=lambda o: o.name)
        for a, b, (x, y, k) in zip(cop, tru, ((-5.0, 10.5, 1.15), (5.3, 11.5, 1.2), (-8.4, 17, 1.6), (8.8, 18, 1.6), (-12, 24, 1.9), (12.5, 25, 2.0), (-6.4, 30, 1.5), (7.4, 31, 1.6), (-17, 30, 2.2), (17, 30, 2.2), (-2.5, 40, 1.3), (3.2, 42, 1.4), (-22, 34, 2.4))): a.location = b.location = (x, y, 3.3 * k); a.scale = b.scale = (k,) * 3
        for o, (x, y, k) in zip(tuf, ((-3.7, 6.9, .85), (3.9, 7.1, .9), (-5.4, 6.0, 1.1), (5.6, 6.2, 1.1), (-6.6, 3.0, 1.2), (6.8, 3.2, 1.2), (-8, 8, 1.4), (8, 8.4, 1.4), (-9, 5, 1.4), (9, 5, 1.4))): o.location = (x, y, 0); o.scale = (k,) * 3
        L.house(c, -6.6, 29, .30, "crem", "mov", 1.0); L.house(c, 8.2, 33, -.35, "roz", "turcoaz", 1.0); L.fence(c)
        s.b = B.Blup(c); R.cerneala(s.b.mat); L.setup(sc, w, h, spp, look); s.key = L.key(sc, c, [*s.b.parts.values(), *s.b.eyes]); s.jig = {}; s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .18
        # piscina
        alb, tq, tq2 = L.mat("vinil_alb", (.93, .95, .97), .26, .9, .10, .04), L.mat("vinil_turcoaz", (.012, .52, .58), .24, .9, .10, .04), L.mat("vinil_bleu", (.10, .62, .86), .24, .9, .10, .04); colac(L, c, BAZIN[2][0], 16, (tq, alb), 0.0); colac(L, c, BAZIN[2][1], 16, (alb, tq2), .5); a = np.linspace(0, 2 * math.pi, 64, endpoint=False); L.obj(c, "fund", L.mesh("fund", [(R0 * math.cos(q), R0 * math.sin(q), .012) for q in a], [tuple(range(64))], tq2))
        # bilele și norul
        s.bm = {k: L.mat("bila_" + k, v, .16, 1.0, .20, .05) for k, v in R.CUL.items()}; d = simulate(); me = L.ball_mesh("bila", RB, None, 40); me.materials.append(s.bm["rosu"]); s.bile = []; z = d["p"][..., 2]; sub_ = (z < SUB_NOR) & (z > -30); s.iese = np.where(sub_.any(0), sub_.argmax(0), FINAL)
        for q in d["c"]: o = L.obj(c, "bila", me, (0, 0, -60)); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = s.bm[CUL[q]]; s.bile.append(o)
        s.nm = nor_mat(bpy, Vector); s.nor = L.obj(c, "norul", L.cloud("norul", [(x * NK, y * NK, z * NK, k * NK) for x, y, z, k in PUF], s.nm, .085), NOR); s.nor.visible_shadow = False; s.d = d; s.talpa = min(v.co.z for v in s.nor.data.vertices) / NK; pr = s.b.mat.node_tree.nodes["Principled BSDF"]; pr.inputs["Coat Weight"].default_value, pr.inputs["Coat Roughness"].default_value = .35, .24  # colacul alb și gardul se oglindeau în obraz ca o pată
        r = np.random.default_rng(4); s.gata_ = [(L.obj(c, "bila_g", me, (0, 0, -60)), x, r.uniform(-.55, -.15), r.uniform(-.04, .05), r.uniform(0, 6)) for x in (-1.05, -.62, -.20, .24, .66, 1.08)]  # cele care se văd deja, gata să cadă
        for o, *_ in s.gata_: o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = s.bm["rosu"]

    def rot(s, q): return s.M.Translation((q["x"], q["y"], q["z"])) @ s.M.Rotation(q["rx"], 4, "X") @ s.M.Rotation(q["ry"], 4, "Y") @ s.M.Rotation(q["rz"], 4, "Z") @ s.M.Scale(q["k"], 4)

    def pe_cap(s, l):
        """Unde stă palma pe creștet: raza din mijlocul capului spre (x, față, sus) până la piele."""
        u = np.array([l * .46, -.20, .88]); u /= np.linalg.norm(u); a, b = 0.0, 2.0
        for _ in range(26):
            m = (a + b) / 2; P = np.array([0, 0, 1.0]) + u * m
            if s.B.sd_body(P[:1], P[1:2], P[2:])[0] < 0: a = m
            else: b = m
        return np.array([0, 0, 1.0]) + u * a, u

    def brate(s, t, q):
        """Frica: mâinile pe creștet. „Mulțumesc!”: palmele pe obraji."""
        m = lin(t, 303, 309, 0, 1) * (1 - lin(t, 326, 332, 0, 1)); k = max(q["frica"], m)
        if k < .02: return None
        o = []
        for l in (1, -1):
            a, h0 = s.B.arm_pts(l, q["armR" if l > 0 else "armL"], 0.0); d0 = (h0 - a) / np.linalg.norm(h0 - a)
            if m > q["frica"]: pt, nn = s.B.front(l * .66, .80 + .02 * math.sin(t * .8)); h1 = pt + nn * .09; t1 = np.array([-l * .30, -.10, .95]); ta = np.array([l * .9, -1.0, -.45]); des = 1.35
            else: pt, nn = s.pe_cap(l); h1 = pt + nn * .085; t1 = np.array([-l * .86, -.16, .20]); ta = np.array([l * 1.0, -.30, .75]); des = 1.45
            h = h0 + (h1 - h0) * k + np.array([l * .30, -.10, .05]) * math.sin(math.pi * k); L_ = float(np.linalg.norm(h - a)); t1 = d0 + (t1 / np.linalg.norm(t1) - d0) * k; t1 /= np.linalg.norm(t1); P = hermite(a, (d0 + (ta - d0) * k) * L_ * 1.15, h, t1 * L_ * .8, 18); o.append((l, P, np.linspace(.125, .138, 18), palma(h, t1, tuple(nn), .55 * k, -l, des) if k > .3 else ()))
        return o

    def frame(s, f, balls=None, say=None, h=.02):
        q = parms(f); N = s.b.mat.node_tree.nodes; L = s.L
        if not s.jig: s.jig["tot"] = tremur()
        js, jb = s.jig["tot"].get(f, (0, 0)); p = s.pose(q, js, jb, say.get(f) if say else None); p.lidL, p.lidR = float(np.clip(C_["lid"](f + (3 if 66 < f < 80 or 284 < f < 300 else 0)), 0, 1)), float(np.clip(C_["lid"](f), 0, 1)); p.lidL *= 1 - tr((262, 0), (265, 1), (274, 1), (276.5, 0))(f); p.brat = s.brate(f, q)
        if p.brat: p.lipire = .030
        s.b.pose(p, h); r = s.b.root; r.rotation_mode = "ZYX"; r.animation_data_clear()
        for d in (-.25, .25, 0):
            k = parms(min(max(f + d, 0), FINAL - 1e-3)); r.location = (k["x"], k["y"], k["z"]); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3
            if s.blur: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]
        for nm in ("CUL", "C1", "C2", "C3"): N[nm].outputs[0].default_value = (*s.B.PAL["roz"], 1)
        for nm, v in (("CURC", 0), ("R1", -.7), ("OF2", 3.0), ("VART", 0.0), ("K", 0.0), ("FAZA", 0)): N[nm].outputs[0].default_value = v
        P, U = s.d["p"][f], s.d["v"][f] * (.25 / FPS); e = lin(f, 470, 479, 1, 0); n = norul(f); jos = n["z"]
        for i, (o, x, u) in enumerate(zip(s.bile, P, U)):
            if s.blur and x[2] > -30 and abs(u[0]) + abs(u[1]) + abs(u[2]) > .006:
                for d, y in ((-.25, x - u), (.25, x + u)): o.location = y; o.keyframe_insert("location", frame=f + d)
            elif o.animation_data: o.animation_data_clear()
            o.location = x; o.scale = (.001 if f < s.iese[i] or (PLEOSC - 12 < f < PLEOSC + 20 and x[2] > SUB_NOR) or (f >= 456 and x[2] > 4.1 and abs(x[0]) < 2.7 and abs(x[1]) < 1.6) else max(.001, e),) * 3
        s.nor.animation_data_clear(); s.nor.location = (NOR[0] + n["x"], NOR[1], NOR[2] + jos + n["zz"] + .55 * (n["u"] - 1)); s.nor.scale = (n["s"] * (2 - n["u"]) / NK, n["s"] / NK, n["s"] * n["u"] / NK); s.nm.node_tree.nodes["suparat"].outputs[0].default_value = n["dark"]
        for i, (o, x, y, z, fz) in enumerate(s.gata_):  # tremură la marginea norului, apoi cad odată cu ploaia
            o.location = (x * n["s"] + n["x"], y, s.nor.location.z + s.talpa * n["s"] * n["u"] - .13 + z - .02 * abs(math.sin(f * 1.9 + fz))) if f < 53 + i or f >= 456 else (0, 0, -60)
        loc, tgt, lens = cam(f); L.camera(s.sc, loc, tgt, lens, (0, -.9, 1.3), 1.7); kk = q["k"]; ce = s.rot(q) @ s.V((0, -.6, 1.1)); L.aim(s.key, ce + s.V((-1.8, -4.5, 2.2)) * kk, ce); s.key.data.energy = 260 * kk * kk; s.key.data.size = 2.6 * kk; s.sc.frame_set(f)


def tremur():
    """Tremurul de jeleu pe tot filmul (ca amestec.jiggle, dar cu mișcarea de aici)."""
    sub = 4; dt = 1 / FPS / sub; T = np.arange(0, FINAL, 1 / sub); P = [parms(t) for t in T]; z = np.array([p["z"] + .8 * p["sz"] for p in P]); x = np.array([p["x"] + p["bx"] for p in P]); rz = np.array([p["rz"] for p in P])
    acc = lambda u: np.gradient(np.gradient(u, dt), dt); az, ax = np.clip(acc(z), -70, 70), np.clip(acc(x) + 1.2 * acc(rz) * .3, -90, 90); out = np.zeros((len(T), 2)); u = v = w = vv = 0.0  # noqa: E731
    for i in range(len(T)): v += (-900 * u - 13 * v - .9 * az[i]) * dt; u += v * dt; vv += (-620 * w - 11 * vv - .75 * ax[i]) * dt; w += vv * dt; out[i] = u, w
    return {i // sub: (float(np.clip(out[i][0], -.08, .08)), float(np.clip(out[i][1], -.14, .14))) for i in range(0, len(T), sub)}


if __name__ == "__main__" and sys.argv[1] == "sim":
    t = time.time(); d = simulate(True); pas, pasv = 5e-4 * 4, 1e-3; m = d["p"] < -30; P = np.clip(d["p"] / pas, -32000, 32000); P[m] = -30000; np.savez_compressed(FISIER, p=P.round().astype(np.int16), v=np.clip(d["v"] / pasv, -32000, 32000).round().astype(np.int16), c=d["c"], ev=d["ev"], pas=pas, pasv=pasv); print(d["p"].shape, len(d["ev"]), "lovituri;", round(time.time() - t, 1), "s;", FISIER.stat().st_size // 1024, "KB"); sys.exit()

if __name__ == "__main__" and sys.argv[1] != "sim":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
