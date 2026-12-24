"""„Pisica face… MUUU?!”: la fermă, glasurile s-au încurcat. Blup spune „Pisica face…”, pisica deschide gura și iese glasul vacii. Toți încremenesc,
cel mic (cu o pălărie de paie mult prea mare) strigă „NU!”, pisica ascultă cu urechea întinsă — aici răspunde copilul — și abia apoi: „Miau!”.
La fel câinele, care sare din căpiță și miaună, și vaca, uriașă, care latră ca un cățeluș. Când vaca își găsește glasul, „MUUUUU!” suflă totul: paiele,
urechile, obrajii, iar cel mic pleacă agățat de pălărie, ca de o parașută. „Și Blup?” Blup se umflă, toți își acoperă urechile… „Blup.”
Pisica râde: „MUUU!” Vaca și câinele se ascund la loc și filmul se reia fără tăietură.
20 s la 24 cadre/s, pe tact de 120 de bătăi pe minut (12 cadre).

  python sunete.py cadre - DIR 0:480:24+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
import turn as T  # noqa: E402
from amestec import NOU  # noqa: E402
from ferma import BALOT, CAPITA  # noqa: E402
from pat import ne, turtire  # noqa: E402
from strans import lant, lipit, ne_  # noqa: E402
from tobogan import D, frames, spune, tr  # noqa: E402
from trezi import bump, lume_din, rot  # noqa: E402

FINAL = 480
BLUP, MIC, PISICA, CAINE, VACA = range(5)
K = (1.0, .42, .70, .82, 1.42)
ZICE = (0, 108, 216)  # „Pisica face…”, „Câinele face…”, „Vaca face…”
GRESIT, OPRIT = (25, 133, 241), (46, 147, 255)  # iese glasul altcuiva; își dă seama
NU, ASC, BUN = (60, 160, 268), (70, 170, 277), (86, 184, 290)  # „Nu!”; ascultă (răspunde copilul); glasul bun
MU, MIU, HAM, HAMIC = (25, 45), (133, 143), (184, 193), (241, 247)  # MUUU din pisică, miau din câine, lătratul lui, lătratul din vacă
APARE, SARE = 40, 118  # vaca se ridică de după gard; câinele sare din căpiță
FURT, IA, VINE, CADE = (290, 326), 299, 319, 340  # furtuna; pălăria îl ia pe cel mic; se întoarce; aterizează
SI_B, PUF, BLP, POC, RAD = 346, (360, 370, 380), 396, 420, 428  # „Și Blup?”; se umflă; „Blup.”; se sparge bula; râd
IAR, FUGE, COADA = (457, 469), 461, 471  # iar MUUU; se ascund; coada iese din fân
VOCI = ("contrarii", "sunete")
TOTI = 9
SAY = (("p_face", BLUP, ZICE[0]), ("nu", MIC, NU[0]), ("c_face", BLUP, ZICE[1]), ("nu", TOTI, NU[1]), ("v_face", BLUP, ZICE[2]), ("nu", TOTI, NU[2]), ("si_blup", MIC, SI_B), ("blup", BLUP, BLP))
AF = .06  # cât se afundă cel mic în creștetul lui Blup


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii). Glasurile animalelor se văd din „chip”: nu sunt cuvinte."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


def A3(*v): return np.array(v, float)
def _n(v): return np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)


# ---------------------------------------------------------------- locurile
B0, P0, C0, V0 = A3(-.10, .15, 0), A3(BALOT[0], BALOT[1], BALOT[2] + .03), A3(CAPITA[0], CAPITA[1], .42), A3(1.50, 3.05, .92)
VANT = _n((-.42, -.90, .06))  # încotro suflă vaca
HOP = {BLUP: ((26, 34, .13), (60, 68, .05), (87, 97, .16), (119, 128, .17), (160, 168, .06), (205, 214, .12), (268, 276, .08), (459, 468, .13)),
       MIC: ((26, 36, .16), (60, 69, .20), (88, 98, .20), (120, 129, .15), (160, 169, .20), (206, 215, .16), (268, 277, .22), (459, 468, .12)),
       PISICA: ((45, 52, .10), (87, 98, .30), (120, 128, .10), (206, 214, .12)), CAINE: ((147, 154, .12), (206, 214, .16)), VACA: ((88, 98, .10), (216, 224, .10))}


def furt(t): return bump(t, FURT[0], FURT[1] - 1, 5)
def lat(t, a): x = t - a; return (1 - math.exp(-x / 1.2)) * math.exp(-x / 5.5) if x > 0 else 0.0  # cât împinge un lătrat


def umflat(t):
    """Cât aer are Blup în el (0–1): trei înghițituri, apoi îl scapă pe tot într-un „blup.”."""
    if t < PUF[0]: return 0.0
    g = sum(w * ne((t - a) / 6) for a, w in zip(PUF, (.34, .33, .33)))
    if t > BLP: x = t - BLP; g = (1 - ne(x / 6)) - .10 * math.exp(-max(0, x - 5) / 4) * math.sin(max(0, x - 5) * .8)
    return g


def _q(j, **k):
    q = dict(NOU); q.update(k=K[j], pupil=1.10 if j else 1.06, brow=.5, smile=1.0, blush=.8 if j else 1.0, open=.35, armL=.35, armR=.35); q.update(k); return q


def _pune(q, p): q["x"], q["y"], q["z"] = (float(a) for a in p)


SUS_VACA = tr((APARE, 0), (APARE + 6, 1), (113, 1), (118, 0), (148, 0), (154, .86), (157, .86), (160.5, 1), (184.5, 1), (189, 0), (203, 0), (208, .86), (211, .86), (215, 1), (FUGE - 1, 1), (FUGE + 8, 0))  # cât se vede vaca de după gard: e mare, dar fricoasă. Se ascunde la foșnetul din fân și la „Ham!”, apoi scoate întâi ochii


def corp(j, t):
    """Corpul j la cadrul t: locul, turtirea, întoarcerea. Fața vine din „chip”."""
    t = float(t) % FINAL; b2 = math.sin(2 * math.pi * t / 24 + 1.3 * j); leg = math.sin(2 * math.pi * t / 48 + .8 * j); st = furt(t); rd = bump(t, RAD, 452, 5); trem = math.sin(t * 2.45 + j)
    q = _q(j, sz=1 + .016 * b2, ry=D(1.7) * leg)
    if j == BLUP:
        g = umflat(t); tr_ = bump(t, 385, BLP, 3); p = B0 + A3(.018 * tr_ * math.sin(t * 2.9), -.34 * g, 0); q["k"] = 1 + .27 * g; q["bulge"] = .045 * g; q["ry"] = q["ry"] * (1 - .8 * g) + D(1.3) * tr_ * math.sin(t * 2.5)
        q["rz"] = D(26) * bump(t, 8, 50, 5) + D(20) * bump(t, 82, 100, 4) - D(12) * bump(t, 113, 149, 5) - D(13) * bump(t, 180, 204, 4) + D(24) * bump(t, 222, 257, 5) + D(18) * bump(t, 284, 292, 4) + D(24) * bump(t, 460, 473, 4)
        q["ry"] += -D(8) * bump(t, MU[0], MU[1], 3) - D(7) * bump(t, 222, 292, 6) - D(9) * st + D(1.5) * trem * st + D(3) * math.sin(2 * math.pi * t / 12) * rd - D(5) * bump(t, *IAR, 3); q["rx"] = D(6) * st + D(5) * bump(t, 71, 84, 4) + D(5) * bump(t, 171, 182, 4) - D(6) * bump(t, 283, 291, 4) - D(5) * bump(t, 348, 359, 4)
        for a in HAM: k = lat(t, a); p[0] += .30 * k; q["ry"] += D(13) * k; q["sz"] *= 1 - .09 * k
        p += st * A3(-.20, -.26, 0); q["sz"] *= 1 - .05 * abs(math.sin(math.pi * t / 6)) * rd
        for a in PUF: q["sz"] *= 1 + .06 * bump(t, a, a + 5, 3)
        if t > BLP: q["sz"] *= turtire(t - BLP - 3, 6, .10)
        q["x0"] = 0
        _pune(q, p)
    elif j == MIC:
        p, ry, air = mic_loc(t); q["ry"] += ry; q["air"] = air
        for a in NU: q["rz"] += D(25) * math.sin(2 * math.pi * (t - a) / 7) * bump(t, a, a + 13, 2)
        q["rz"] += D(24) * bump(t, 28, 56, 5) - D(24) * bump(t, 121, 156, 5) + D(22) * bump(t, 226, 262, 5) + D(22) * bump(t, 460, 472, 4); q["rx"] = D(5) * bump(t, 71, 84, 4) + D(5) * bump(t, 171, 182, 4) + D(9) * bump(t, 362, 394, 6); _pune(q, p)
    elif j == PISICA:
        p = P0.copy(); i1, m1, m2 = bump(t, 10, 24, 6), bump(t, MU[0], MU[1], 2), bump(t, IAR[0], IAR[1], 2); q["bulge"] = .10 * i1 * (1 - m1) + .05 * bump(t, 450, 456, 3); q["sz"] *= 1 + .05 * i1 - .03 * (m1 + m2); p[1] -= .12 * (m1 + m2); q["rx"] = D(9) * (m1 + m2) + D(6) * bump(t, 71, 84, 4) - D(5) * i1 * (1 - m1); p[0] += .012 * trem * (m1 + m2) + .24 * umflat(t)
        q["rz"] = -D(8) - D(26) * bump(t, 122, 158, 5) - D(24) * bump(t, 180, 202, 4) - D(10) * bump(t, 226, 262, 5) - D(22) * bump(t, 350, 420, 6) + D(4) * bump(t, MU[0], MU[1], 3) + D(8) * bump(t, 70, 104, 4) + D(8) * bump(t, *IAR, 3); q["ry"] += D(15) * bump(t, ASC[0], 84, 4) + D(6) * lat(t, HAM[0]) + D(6) * lat(t, HAM[1]) + D(3) * math.sin(2 * math.pi * t / 12 + 1) * rd + D(9) * umflat(t)
        p += st * A3(-.05, -.14, 0); q["rx"] += D(8) * st; q["ry"] += -D(8) * st + D(2) * trem * st; q["sz"] *= 1 - .05 * abs(math.sin(math.pi * t / 6 + 1)) * rd; _pune(q, p)
    elif j == CAINE:
        p, sz, air = caine_loc(t); q["sz"] *= sz; q["air"] = air; q["rz"] = D(10) + D(24) * bump(t, 148, 158, 4) + D(20) * bump(t, 226, 262, 5) + D(20) * bump(t, 350, 420, 6) + D(22) * bump(t, 455, 461, 3)
        p[0] -= .32 * umflat(t); i2 = bump(t, 126, 132, 4); q["sz"] *= 1 + .05 * i2; q["bulge"] = .08 * i2; q["ry"] += -D(15) * bump(t, ASC[1], 182, 4) - D(13) * bump(t, 256, 266, 4) - D(9) * umflat(t) + D(3) * math.sin(2 * math.pi * t / 12 + 2) * rd; q["rx"] = D(6) * bump(t, MIU[0], MIU[1], 3) + D(5) * bump(t, 171, 182, 4)
        for a in HAM: k = math.exp(-max(0, t - a) / 2.2) * (t >= a - .5); q["rx"] += D(15) * k; q["sz"] *= 1 + .10 * k; p[1] -= .16 * k; p[0] += .04 * k; q["rx"] -= D(8) * bump(t, a - 4, a - 1, 2)
        p += st * A3(-.08, -.16, 0); q["rx"] += D(8) * st; q["ry"] += -D(9) * st + D(2) * trem * st; q["sz"] *= 1 - .05 * abs(math.sin(math.pi * t / 6 + 2)) * rd; _pune(q, p)
    else:
        u = float(SUS_VACA(t)); p = V0 + A3(0, 0, -3.35 * (1 - u) + .18 * math.exp(-max(0, t - APARE - 6) / 3.5) * math.sin(max(0, t - APARE - 6) * .9)); p[2] += .15 * bump(t, 110, 113, 1.2) + sum(.10 * math.exp(-(t - a) / 3.5) * math.sin((t - a) * .9) for a in (160, 215) if t > a); p += A3(.14, 0, .32) * bump(t, 374, 408, 8); p[0] += .38 * (bump(t, 147, 164, 5) + bump(t, 202, 217, 5)); i3 = bump(t, 278, 290, 9); m3 = bump(t, FURT[0], FURT[1] - 2, 3)
        q["rz"] = -D(20) + D(34) * bump(t, 44, 66, 4) + D(12) * bump(t, 70, 84, 4) + D(26) * bump(t, 86, 104, 4) - D(6) * bump(t, 122, 206, 6) - D(14) * bump(t, 256, 267, 4) + D(8) * bump(t, 276, 326, 6) + D(26) * bump(t, 456, 462, 3); q["ry"] += -D(6) * bump(t, 256, 266, 4) + D(3) * math.sin(2 * math.pi * t / 12 + 3) * rd
        q["bulge"] = .13 * i3 * (1 - m3) + .05 * bump(t, 226, 240, 6); q["sz"] *= 1 + .07 * i3 * (1 - m3) - .05 * m3; q["rx"] = -D(8) * i3 * (1 - m3) + D(15) * m3; p += A3(-.10, .10, .22) * i3 * (1 - m3) + A3(-.16, -.42, .62) * m3; q["ry"] += D(12) * bump(t, ASC[2] - 2, 287, 4); p[0] += .016 * trem * m3
        for a in HAMIC: k = ne((t - a + 1) / 1.5) * math.exp(-max(0, t - a - .5) / 1.8); q["rx"] += D(11) * k; q["sz"] *= 1 + .06 * k; p[2] += .10 * k  # două lătrături mici: tot capul sare puțin
        q["sz"] *= 1 - .05 * abs(math.sin(math.pi * t / 6 + 3)) * rd; _pune(q, p)
    for a, b, h in HOP[j]:
        u = float(np.clip((t - a) / (b - a), 0, 1)); q["z"] += h * 4 * u * (1 - u); q["sz"] *= turtire(t - b, 5, .10 + .12 * h)
        if 0 < u < 1: q["air"] = max(q["air"], .5)
    return q


def mic_loc(t):
    """Cel mic stă pe creștetul lui Blup; furtuna îl ia cu pălărie cu tot și îl aduce înapoi ca o parașută: (locul, cât e aplecat, în aer)."""
    Q = corp(BLUP, t if t < IA or t >= CADE else (IA if t < (IA + VINE) / 2 else CADE)); sus = lume_din(Q, A3(0, .02, 1.95 - AF)); st = furt(t)
    if t < IA: return sus, .75 * Q["ry"] - D(16) * st * (1 + .25 * math.sin(t * 2.2)), .3 * st
    if t < VINE: u = (t - IA) / (VINE - IA); e = A3(-1.9, -2.6, 7.4); return sus + (e - sus) * A3(u ** 1.6, u ** 1.5, u ** 1.25) + A3(.45 * math.sin(u * 7.0), 0, 0) * u, D(-20 - 22 * math.sin(u * 9)), 1.0
    if t < CADE: u = (t - VINE) / (CADE - VINE); e = sus + A3(.7, -.4, 5.2); w = u ** .92; return e + (sus - e) * A3(w, w, w) + A3(.42 * math.sin(u * 8.2) * (1 - u) ** .7, 0, 0), D(17) * math.cos(u * 8.2) * (1 - u) ** .6, 1.0 - ne((u - .85) / .15)
    return sus, .75 * Q["ry"], 0.0


def palarie(t):
    """Pălăria față de cel mic: (cât coboară peste ochi, cât e dată pe spate)."""
    jos = 1.0 * bump(t, CADE - 1, 345, 3) + .95 * bump(t, 383, 404, 5) + .9 * bump(t, 462, 471, 4); sar_ = sum(.20 * h * 4 * u * (1 - u) for a, b, h in HOP[MIC] for u in (float(np.clip((t - a - 2) / (b - a + 2), 0, 1)),)); fl = furt(t) * (t < IA + 6)
    return jos, sar_ + .10 * bump(t, IA, CADE - 4, 4), -.26 + .10 * jos + .25 * fl * math.sin(t * 2.0)


def caine_loc(t):
    """Câinele: ascuns în căpiță, sare afară la SARE, se ascunde la loc la FUGE."""
    jos = C0 + A3(0, 0, -1.75)
    if t < SARE: return jos, 1.0, 0.0
    if t < SARE + 10: u = (t - SARE) / 10; z = jos[2] + (C0[2] - jos[2]) * u + 4 * 1.05 * u * (1 - u); return A3(C0[0], C0[1], z), 1 + .10 * math.sin(math.pi * u), ne(u * 4) * (1 - ne((u - .85) / .15))
    if t < FUGE: return C0.copy(), turtire(t - SARE - 10, 6, .20), 0.0
    u = min((t - FUGE) / 8, 1.0); return C0 + A3(0, 0, 4 * .22 * u * (1 - u) - 1.95 * u ** 1.6), 1 + .05 * u, .5


# ---------------------------------------------------------------- camera
_CAM = ((0, (.98, -8.10, 3.40), (.90, .5, 2.12)), (20, (1.04, -7.85, 3.35), (.96, .5, 2.09)), (31, (.86, -7.45, 3.24), (.80, .4, 2.01)), (45, (.88, -8.40, 3.46), (.79, .6, 2.17)), (62, (.64, -9.40, 3.66), (.55, .6, 2.24)), (77, (1.06, -8.95, 3.58), (.99, .6, 2.21)), (93, (.94, -7.85, 3.38), (.86, .5, 2.10)), (106, (.50, -9.1, 3.62), (.45, .5, 2.20)),
        (120, (-.84, -8.8, 3.54), (-.83, .4, 2.14)), (138, (-.88, -7.85, 3.34), (-.88, .4, 2.01)), (150, (-.88, -8.40, 3.46), (-.87, .4, 2.09)), (162, (-.46, -10.6, 3.87), (-.43, .5, 2.28)), (178, (-.38, -10.8, 3.89), (-.36, .5, 2.29)), (188, (-.88, -8.1, 3.40), (-.88, .4, 2.05)), (203, (-.20, -10.0, 3.75), (-.16, .5, 2.22)),
        (218, (.55, -9.4, 3.65), (.58, .8, 2.24)), (234, (.95, -8.1, 3.48), (1.02, 1.2, 2.36)), (244, (1.08, -7.35, 3.40), (1.20, 1.4, 2.40)), (256, (.92, -8.3, 3.52), (.98, 1.0, 2.34)), (276, (1.20, -9.3, 3.68), (1.25, .8, 2.36)), (289, (1.08, -8.3, 3.54), (1.14, 1.1, 2.42)),
        (300, (-.04, -10.7, 3.90), (.0, .5, 2.42)), (326, (-.08, -11.2, 3.98), (-.05, .5, 2.44)), (344, (-.02, -9.7, 3.70), (-.02, .4, 2.26)), (360, (-.04, -9.5, 3.64), (-.04, .3, 2.20)), (386, (-.14, -10.8, 3.90), (-.13, .3, 2.32)), (398, (-.08, -8.7, 3.50), (-.08, .3, 2.10)), (420, (.0, -9.5, 3.66), (.0, .4, 2.22)), (448, (.16, -9.9, 3.72), (.16, .4, 2.24)), (460, (.84, -8.5, 3.48), (.78, .5, 2.16)), (479, (.98, -8.10, 3.40), (.90, .5, 2.12)))
_CT = [tr(*((f, (a if w == 0 else b)[i]) for f, a, b in _CAM)) for w in (0, 1) for i in range(3)]


def cam(t):
    g = float(np.clip(t, 0, FINAL - 1)); c = np.array([k(g) for k in _CT]); s = .022 * math.sin(g * 2.6) * (bump(g, MU[0], MU[1], 2) + .8 * bump(g, IAR[0], IAR[1], 2)) + .050 * math.sin(g * 2.35) * furt(g)
    for a, k in ((MU[0], .05), *((b, .09) for b in HAM), (FURT[0], .10), (CADE, .05)):
        if 0 <= g - a < 16: s += k * math.exp(-(g - a) / 3.0) * math.cos((g - a) * 1.5)
    x = .030 * math.sin(g * 1.7 + 1) * furt(g); c[2] += s; c[5] += s; c[0] += x; c[3] += x; return tuple(c[:3]), tuple(c[3:]), 40


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def shots(): return [dict(n="sunete", a=0, b=FINAL)]


def ecran(p, cm):
    """Unde cade punctul p în cadru: (dreapta, sus) față de mijloc, în înălțimi de cadru, și cât e de departe."""
    a, b = A3(*cm[0]), A3(*cm[1]); w = _n(b - a); r = _n(np.cross(w, (0, 0, 1))); u = np.cross(r, w); d = np.asarray(p, float) - a; z = float(d @ w); return float(d @ r) / z * cm[2] / 36, float(d @ u) / z * cm[2] / 36, z


# ---------------------------------------------------------------- jeleul: apăsat de vecini, fluturat de vânt
def atingeri(Q, viz, t):
    """Pentru fiecare corp, cu cine se atinge (ca în „strans”): normala, distanța până la perete, cât ține vecinul în înălțime."""
    o = [[] for _ in Q]; g = min(1.0, max(0.0, umflat(t)) * 1.6); C = [lume_din(q, A3(0, 0, .85)) for q in Q]
    for i in range(len(Q)):
        for j in range(i + 1, len(Q)):
            if not (viz[i] and viz[j]) or MIC in (i, j): continue
            d = C[j] - C[i]; ri, rj = 1.06 * Q[i]["k"] * (1 + Q[i]["bulge"]), 1.06 * Q[j]["k"]; n_ = math.hypot(d[0], d[1])
            if abs(d[2]) > .80 * max(Q[i]["k"], Q[j]["k"]) or n_ < 1e-3 or n_ >= ri + rj: continue
            n = A3(d[0], d[1], 0) / n_; a = ri - (ri + rj - n_) * (.30 if ri > rj * 1.3 else .70 if rj > ri * 1.3 else .5) * (1 - g if i == BLUP else 1)
            for m, x, nn, dd in ((i, j, n, a), (j, i, -n, n_ - a)): k = Q[m]["k"]; N_ = rot(Q[m]).T @ nn; w = 1 - g if m == BLUP else 1.0; o[m].append((N_, dd / k + .85 * N_[2] + .06 + .30 * (1 - w), (Q[x]["z"] - Q[m]["z"]) / k, (Q[x]["z"] + 1.95 * Q[x]["k"] - Q[m]["z"]) / k, max(.24 * w, .03), .15 * w))
    return o


def vant(q, a, t, j):
    """Obrajii fluturați de vânt: valuri mici care aleargă pe jeleu, mai tari în partea spre care suflă."""
    d = rot(q).T @ VANT

    def f(v):
        s = v @ d; w = ne_((s + .15) / .9) * ne_((v[:, 2] - .10) / .4) * (1 - .75 * np.exp(-(((np.abs(v[:, 0]) - .315) / .34) ** 2 + ((v[:, 2] - 1.25) / .36) ** 2)) * (v[:, 1] < 0)); u = a * w * (np.sin(7.5 * v[:, 2] + 4.0 * v[:, 0] - 2.3 * t + j) + .5 * np.sin(12 * v[:, 2] - 6 * v[:, 0] - 3.1 * t)); return v + np.outer(u, d) + np.stack([a * .7 * w * np.sin(9 * v[:, 2] - 2.0 * t + j), 0 * s, 0 * s], 1)
    return f


# ---------------------------------------------------------------- fețele
def uite(j):
    """Încotro se uită corpul j."""
    P, C, V, M, B = (("t", x) for x in (PISICA, CAINE, VACA, MIC, BLUP))
    if j == BLUP: o = [(-9, "cam"), (9, P), (50, "cam"), (58, P), (70, "cam"), (84, P), (99, "cam"), (112, C), (149, "cam"), (157, C), (170, "cam"), (182, C), (204, "cam"), (221, V), (257, "cam"), (266, V), (276, "cam"), (283, V), (292, "cam"), (342, M), (351, "cam"), (402, "bula"), (424, "cam"), (459, P), (472, "cam")]
    elif j == MIC: o = [(-9, "cam"), (6, P), (50, "cam"), (56, P), (70, "cam"), (84, P), (100, "cam"), (112, C), (150, "cam"), (156, C), (170, "cam"), (182, C), (205, "cam"), (224, V), (260, "cam"), (265, V), (276, "cam"), (284, V), (300, "cam"), (340, "cam"), (347, B), (353, "cam"), (361, B), (402, "bula"), (424, "cam"), (459, P), (473, "cam")]
    elif j == PISICA: o = [(-9, "cam"), (49, B), (54, "cam"), (112, C), (152, "cam"), (157, C), (172, "cam"), (182, C), (206, "cam"), (226, V), (262, "cam"), (283, V), (292, "cam"), (344, M), (354, B), (404, "bula"), (424, "cam"), (471, "cam")]
    elif j == CAINE: o = [(-9, "cam"), (149, P), (157, "cam"), (208, "cam"), (224, V), (262, "cam"), (283, V), (292, "cam"), (344, M), (354, B), (404, "bula"), (424, "cam"), (457, P)]
    else: o = [(-9, P), (62, "cam"), (68, P), (100, "cam"), (108, C), (155, "cam"), (159, C), (209, "cam"), (257, C), (262, "cam"), (344, M), (354, B), (404, "bula"), (424, "cam"), (457, P)]
    return tuple(o)


UITE = [uite(j) for j in range(5)]
CLIP = ((56, 104, 128, 176, 210, 262, 332, 337, 352, 424), (56, 104, 128, 176, 210, 262, 350, 412), (7, 57, 104, 130, 176, 212, 262, 331, 336, 352, 424, 475), (130, 157, 210, 262, 330, 335, 352, 424), (56, 74, 104, 130, 176, 226, 262, 332, 352, 424))


def chip(j, t, q):
    """Fața corpului j la cadrul t."""
    w = lid = hap = rnd = tilt = 0.0; op, sm, br = .32, 1.0, .5; ob = 0.0
    for c in CLIP[j]: lid = max(lid, float(np.clip(1.5 - abs(t - c - 2) / 1.4, 0, 1)))

    def pune(k, **v):
        nonlocal w, lid, hap, rnd, tilt, op, sm, br, ob
        d = dict(w=w, lid=lid, hap=hap, rnd=rnd, tilt=tilt, op=op, sm=sm, br=br, ob=ob)
        for n, x in v.items(): d[n] = d[n] * (1 - k) + x * k
        w, lid, hap, rnd, tilt, op, sm, br, ob = (d[n] for n in ("w", "lid", "hap", "rnd", "tilt", "op", "sm", "br", "ob"))
    st = furt(t); n = {PISICA: 0, CAINE: 1, VACA: 2}.get(j, 9); trem = .07 * math.sin(t * 2.6)
    for i in range(3):  # cei din jur: tresar, se miră, „nu!”, așteaptă răspunsul copilului, se bucură
        if i == n or (j == CAINE and i == 0) or (j == VACA and i == 0): continue
        g, o_, nu, a, b = GRESIT[i], OPRIT[i], NU[i], ASC[i], BUN[i]; e = (i != 2)
        pune(bump(t, g + (2 if i == 0 else 4), o_ + 2, 2), w=.95 if i == 0 else .75, rnd=.75 if i == 0 else .4, op=.46 if i == 0 else .24, sm=.4, br=1.1, lid=0); pune(bump(t, o_ + 3, nu - 2, 3), w=.55, op=.12, sm=.35, br=.95, tilt=.5, rnd=0); pune(bump(t, nu - 1, nu + 9, 2), op=.45, sm=.45, br=.35, tilt=-.10, w=.2, rnd=.2)
        pune(bump(t, a, b - 3, 3), op=.24, sm=.75, w=.35, br=1.0, lid=0)
        if e: pune(bump(t, b + 1, b + 17, 3), hap=1, op=.62, sm=1, w=0, rnd=0, lid=0)
    if j in (BLUP, MIC, PISICA): pune(bump(t, SARE, SARE + 9, 2), w=1, rnd=.6, op=.42, br=1.1, lid=0)
    if j == BLUP:
        pune(bump(t, 208, 218, 3), op=.4, br=.8)
        for a in HAM: pune(bump(t, a, a + 5, 1.5), lid=1, op=.42, rnd=.35, sm=.25, br=.2, w=0, hap=0)
        pune(bump(t, 282, 291, 3), w=1, op=.36, rnd=.45, sm=.2, br=1.1, tilt=.65, lid=0); q["gura_o"] = (1 + .50 * st, 1 + .10 * st, .10 * st); pune(st, lid=1, op=1.0 + 2 * trem, sm=0, br=.15, tilt=.85, w=0, rnd=.92); pune(bump(t, 328, 341, 2), w=.9, op=.10, sm=.30, br=1.05, tilt=.2, rnd=0)
        pune(bump(t, 343, 351, 3), op=.26, w=.3, br=.9); pune(bump(t, 351, 358, 2), w=.85, op=.16, sm=.55, br=1.1, lid=0)
        k = bump(t, PUF[0], BLP - 2, 4); pune(k, op=.05, sm=.35, rnd=.60, w=.50, br=1.0, tilt=-.20, ob=.50, lid=0); pune(bump(t, 384, BLP - 2, 3), w=1, br=1.15, tilt=.40, lid=0)
        for a in PUF: pune(bump(t, a - 1, a + 3, 2), op=.34, rnd=.95, sm=.2, lid=.18, ob=.30, br=.7, w=.2)
        pune(bump(t, BLP - 1, BLP + 5, 1.5), op=.20, rnd=1, sm=.3, w=.45, br=.9, ob=0, lid=0); pune(bump(t, 404, 420, 3), op=.18, sm=.85, w=.4, br=.95, rnd=.2)
    elif j == MIC:
        for a in HAM: pune(bump(t, a, a + 5, 1.5), lid=1, op=.4, rnd=.3, sm=.3, br=.2, w=0, hap=0)
        pune(bump(t, 282, 291, 3), w=1, op=.36, rnd=.45, sm=.2, br=1.1, tilt=.65, lid=0); pune(bump(t, 291, IA + 6, 3), lid=1, op=.55, sm=.2, w=0); pune(bump(t, IA + 4, CADE - 2, 4), w=1, rnd=.35, op=.80, sm=.8, br=1.1, lid=0)
        pune(bump(t, 345, 359, 2), w=.45, br=1.0, lid=0); pune(bump(t, 361, 384, 3), w=.9, op=.30, rnd=.5, sm=.3, br=1.1, tilt=.6); pune(bump(t, 383, 406, 3), op=.24, rnd=.92, sm=.15, w=0, br=1.0, tilt=.5); pune(bump(t, 404, 419, 3), op=.18, w=.5, br=1.0, sm=.8); pune(bump(t, POC, POC + 6, 1.5), w=1, rnd=.8, op=.4, br=1.15, lid=0)
    elif j == PISICA:
        pune(bump(t, 10, 23, 5), op=.14, rnd=.95, sm=.2, br=.95, w=.35, ob=.4); m = max(bump(t, MU[0], MU[1] - 1, 1.6), bump(t, IAR[0], IAR[1] - 1, 1.6)); q["gura_o"] = (1 + .55 * m, 1 + .32 * m, .175 * m); pune(m, op=1.10 + trem, rnd=.96, sm=.25, w=.70, br=1.05, lid=0, tilt=.15, ob=0, hap=0)
        pune(bump(t, OPRIT[0], 68, 2), w=1, op=.10, rnd=.5, sm=.2, br=1.15, tilt=.45, lid=0); pune(bump(t, ASC[0], 84, 3), op=.12, sm=.5, br=.85, w=.25, tilt=.30, lid=0)
        k = t - BUN[0]; pune(bump(t, BUN[0], BUN[0] + 5, 1.5), op=.80, rnd=.15, sm=1, w=.1, br=.95, hap=0); pune(bump(t, BUN[0] + 7, BUN[0] + 12, 2), op=.30, rnd=.8, sm=.6); pune(bump(t, BUN[0] + 12, 106, 3), hap=1, op=.55, sm=1)
        pune(bump(t, MIU[0] + 3, 157, 2), w=.9, op=.16, sm=.15, br=1.0, tilt=.10, rnd=.3)
        for a in HAM: pune(bump(t, a, a + 5, 1.5), lid=1, op=.25, sm=.3, br=.2, w=0, hap=0)
    elif j == CAINE:
        pune(bump(t, SARE, SARE + 13, 2), op=.75, sm=1, w=.35, br=.9, lid=0); pune(bump(t, 126, 132, 3), op=.12, rnd=.8, sm=.3, br=.9, w=.2, ob=.4)
        pune(bump(t, MIU[0], MIU[0] + 4, 1.5), op=.42, rnd=.10, sm=.9, w=.1, br=.95, hap=0); pune(bump(t, MIU[0] + 5, MIU[1] + 1, 1.5), op=.20, rnd=.95, sm=.4, br=.95)
        pune(bump(t, OPRIT[1], 168, 2), w=1, op=.14, rnd=.4, sm=.2, br=1.15, tilt=.45, lid=0); pune(bump(t, ASC[1], 180, 3), op=.12, sm=.5, br=.85, w=.25, tilt=.30, lid=0)
        for a in HAM: pune(bump(t, a - .5, a + 3, 1), op=1.02, rnd=.10, sm=.8, w=.45, br=.55, tilt=-.45, lid=0, hap=0); pune(bump(t, a + 4, a + 7, 1.5), op=.18, sm=.8)
        pune(bump(t, 203, 218, 3), hap=1, op=.6)
    else:
        pune(bump(t, APARE, 58, 1), w=1, op=.14, rnd=.5, sm=.15, br=1.15, tilt=.35, lid=0); pune(bump(t, 59, 68, 2), op=.2, sm=.3, br=.4, tilt=-.15, w=.2); pune(bump(t, 70, 83, 3), op=.2, sm=.6, w=.3, br=.9); pune(bump(t, 87, 104, 3), hap=1, op=.45)
        pune(bump(t, 109, 119, 1.5), w=1, rnd=.6, op=.26, sm=.3, br=1.15, tilt=.45, lid=0, hap=0); pune(bump(t, 183.5, 204, 1.5), w=1, rnd=.6, op=.36, sm=.2, br=1.15, tilt=.55, lid=0, hap=0); pune(bump(t, 203, 212, 2), w=.9, op=.10, sm=.35, rnd=.2, br=1.1, tilt=.45, lid=0, hap=0)  # se sperie de foșnet și de lătrat, apoi se uită peste gard
        pune(bump(t, 212, 222, 3), op=.55, br=.95, w=.2); pune(bump(t, 226, 240, 5), op=.10, sm=.75, lid=.45, br=.85, tilt=-.10, ob=.5)
        for a in HAMIC: pune(bump(t, a - .5, a + 2.5, 1), op=.52, rnd=.85, sm=.1, w=.35, br=1.0, lid=0, ob=0, hap=0); pune(bump(t, a + 3, a + 5.5, 1), op=.07, rnd=.3, sm=.45, w=.35, br=1.0, lid=0, ob=0)
        pune(bump(t, 252, 266, 2), w=1, op=.13, rnd=.55, sm=.15, br=1.15, tilt=.45, lid=0); pune(bump(t, 267, 276, 2), w=.5, op=.12, sm=.35, br=.8, tilt=.45); pune(bump(t, 279, 289, 4), op=.10, rnd=.9, sm=.2, br=1.0, w=.25, ob=1.0, lid=0)
        m = bump(t, FURT[0], FURT[1] - 1, 2.5); q["gura_o"] = (1 + .60 * m, 1 + .22 * m, .065 * m); pune(m, op=1.42 + trem, rnd=.96, sm=.25, w=.25, br=.55, tilt=.05, lid=.10, ob=0); pune(bump(t, 329, 342, 3), hap=1, op=.30, sm=1, w=0, ob=0)
    if j in (PISICA, CAINE):
        pune(bump(t, 280, 291, 3), w=1, op=.34, rnd=.5, sm=.2, br=1.1, tilt=.65, lid=0); (pune(st, lid=0, hap=1, op=.80 + trem, sm=1, br=.7, tilt=0, w=0, rnd=0) if j == CAINE else pune(st, lid=1, op=.62 + trem, sm=0, br=.15, tilt=.85, w=0, rnd=.90)); pune(bump(t, 328, 342, 2), w=.9, op=.10, sm=.25, br=1.05, tilt=.2, rnd=0)
    if j in (PISICA, CAINE, VACA):  # Blup se umflă: tot mai speriați, apoi ochii strânși
        pune(bump(t, 345, 359, 3), op=.26, w=.3, br=.9); pune(bump(t, 361, 377, 3), w=.8, op=.24, rnd=.4, sm=.3, br=1.05, tilt=.5, lid=0); pune(bump(t, 378 + j, 399 + j, 3), lid=1, op=.12, sm=.10, w=0, br=.1, tilt=.40, rnd=0); pune(bump(t, 404 + j, 420, 3), op=.14, sm=.55, w=.65, br=1.0, rnd=.3)
    pune(bump(t, RAD - 2 + j, 453, 3), hap=1, op=.62 + .22 * abs(math.sin(math.pi * t / 6 + j)), sm=1, w=0, rnd=0, lid=0, br=.7, tilt=0)
    if j == PISICA: m = bump(t, IAR[0], IAR[1] - 1, 1.6); pune(m, op=1.10 + trem, rnd=.96, sm=.25, w=.70, br=1.05, lid=0, tilt=.15, hap=0); pune(bump(t, IAR[1] + 1, 476, 2), w=1, op=.10, rnd=.4, sm=.35, br=1.15, tilt=.35, lid=0)
    elif t > 454: pune(bump(t, IAR[0] + 1, 471, 2), w=.95, rnd=.7, op=.42, sm=.35, br=1.1, lid=0, hap=0)
    q.update(open=float(op), smile=float(np.clip(sm, 0, 1)), round=float(np.clip(rnd, 0, 1)), lid=float(np.clip(lid, 0, 1)), happy=float(np.clip(hap, 0, 1)), wide=float(np.clip(w * (1 - lid) * (1 - hap), 0, 1)), iris=1 - .14 * w, brow=float(np.clip(br, 0, 1.15)), tilt=tilt, cheek=ob)


def brate(j, t, q):
    """Brațele scurte (0 = pe lângă corp, 1 = sus)."""
    a = .36 + .06 * math.sin(t * .19 + 1.9 * j); L = R = a; fL = fR = .25; w = math.sin(t * 1.05 + j)

    def spre(k, l=None, r=None, f=None):
        nonlocal L, R, fL, fR
        if l is not None: L += (l - L) * k
        if r is not None: R += (r - R) * k
        if f is not None: fL += (f - fL) * k; fR += (f - fR) * k
    st = furt(t)
    if j == BLUP:
        spre(bump(t, 3, 24, 4), .30, .84, .55); spre(bump(t, MU[0] + 1, 44, 2), .92, .80, .65); spre(bump(t, ASC[0], 84, 4), .20, .62, .7); spre(bump(t, 87, 102, 3), .30, .92 - .06 * w)
        spre(bump(t, 110, 131, 4), .84, .30, .55); spre(bump(t, ASC[1], 182, 4), .62, .62, .7)
        for h in HAM: spre(bump(t, h, h + 6, 2), .85, .95, .3)
        spre(bump(t, 205, 215, 3), .9, .9); spre(bump(t, 218, 239, 4), .30, .98, .2); spre(bump(t, ASC[2], 284, 3), .62, .62, .7); spre(bump(t, 284, 291, 3), .80, .86, .8); spre(st, .80 + .10 * w, .62 - .10 * w, .9); spre(bump(t, 351, 359, 3), .55, .55, .8); spre(bump(t, PUF[0], BLP + 2, 5), .52, .52, 0); spre(bump(t, RAD, 453, 4), .45 + .10 * w, .45 - .10 * w, .7)
    elif j == MIC:
        for a_ in NU: spre(bump(t, a_ - 1, a_ + 13, 3), .75 + .20 * w, .75 - .20 * w, .3)
        spre(bump(t, 26, 46, 2), .95, .95); spre(bump(t, 88, 102, 3), .95, .95); spre(bump(t, ASC[0], 84, 3), .70, .70, .6); spre(bump(t, ASC[1], 182, 3), .70, .70, .6); spre(bump(t, 283, CADE + 10, 4), 1.0, 1.0, .15); spre(bump(t, SI_B, 358, 3), .40, .92); spre(bump(t, 384, 407, 4), .62, .62, .55); spre(bump(t, RAD, 453, 4), .85 + .1 * w, .85 - .1 * w)
    elif j == PISICA:
        spre(bump(t, ASC[0] - 1, 84, 4), .25, .97, .35); spre(bump(t, BUN[0], 104, 3), .92 + .06 * w, .92 - .06 * w); spre(bump(t, MIU[0] + 6, 156, 4), .70, .30, .9)
        for h in HAM: spre(bump(t, h, h + 6, 2), .85, .95, .3)
    elif j == CAINE:
        spre(bump(t, SARE, SARE + 13, 2), .97, .97); spre(bump(t, MIU[0], 144, 3), .60, .60, .5); spre(bump(t, OPRIT[1], 158, 2), .80, .80, .6); spre(bump(t, ASC[1] - 1, 181, 4), .97, .25, .35)
        for h in HAM: spre(bump(t, h, h + 4, 1.5), .16, .13, .20)
        spre(bump(t, 203, 216, 3), .92 + .06 * w, .92 - .06 * w)
    else: spre(bump(t, APARE + 3, 66, 3), .85, .85, .4); spre(bump(t, 212, 226, 3), .45, .97 + .03 * w, .3); spre(bump(t, OPRIT[2], 266, 3), .75, .75, .6); spre(bump(t, FURT[0], FURT[1], 3), .55, .55, .8)
    if j in (PISICA, CAINE): spre(bump(t, 283, 291, 3), .9, .9, .3); spre(st, .85 + .10 * w, .70 - .10 * w, .8)
    if j in (PISICA, CAINE, VACA): spre(bump(t, 372 + 2 * j, 402 + j, 5), 1.0, 1.0, .05); spre(bump(t, RAD, 453, 4), .50 + .12 * w, .50 - .12 * w, .7); spre(bump(t, IAR[0], FUGE + 8, 3), .95, .95)
    q.update(armL=float(L), armR=float(R), fL=float(fL), fR=float(fR))


def gesturi(j, t):
    """Brațele lungi: [(partea, ținta pe corp, cât a ajuns, cât de desfăcute degetele, evantaiul, încotro arată degetele)]."""
    o = []
    if j in (PISICA, CAINE):
        i = j - PISICA
        if i: k = bump(t, OPRIT[1], 161, 4); o += [(l, (l * .20, -1.20, .60), k, .62, 1.10, (-l * .38, -.06, .92)) for l in (-1, 1)]  # câinele își acoperă gura: „Ce-a fost asta?!”
        k = bump(t, ASC[i] - 1, BUN[i] - 1, 4); o.append((1, (1.06, -.20, 1.58), k, .85, .75, (.06, -.22, .97)) if i == 0 else (-1, (-1.06, -.34, 1.34), k, .85, .85, (-.10, -.22, .97)))  # mâna pâlnie la ureche
        k = bump(t, 372 + 2 * i, 403 + i, 5); o += [(l, (l * (.78 if i == 0 else .98), -.44, 1.66 if i == 0 else 1.24), k, .62, 1.25, (-l * .40, -.10, .90)) for l in (-1, 1)]  # își astupă urechile
    if j == VACA:
        k = bump(t, ASC[2] - 2, 288, 4); o.append((1, (1.30, -.42, 1.62), k, 0.0, 1.0, (.06, -.16, .98))); k = bump(t, 376, 405, 5); o += [(l, (l * 1.02, -.42, 1.52), k, 0.0, 1.0, (-l * .30, -.05, .95)) for l in (-1, 1)]
    return [x for x in o if x[2] > .03]


def in_palarie(q, H, R):
    """Capul celui mic intră în calota pălăriei: ce e deasupra borului se strânge până la peretele ei, ca să nu iasă prin paie."""
    M = np.asarray(R).T @ rot(q) * q["k"]; c = np.asarray(R).T @ (A3(q["x"], q["y"], q["z"]) - H)

    def f(v):
        w = v @ M.T + c; r = np.hypot(w[:, 0], w[:, 1]) + 1e-9; u = ne_((w[:, 2] + .015) / .045); rm = np.interp(w[:, 2], (0, .16, .27, .34), (.345, .325, .25, .12)); e = r * (1 - u) + np.minimum(r, rm) * u; w = np.stack([w[:, 0] * e / r, w[:, 1] * e / r, w[:, 2] * (1 - u) + np.minimum(w[:, 2], .315) * u], 1); return (w - c) @ np.linalg.inv(M).T
    return f


def urechi(j, t, vz):
    """Urechile și coada: rămân în urmă când sare, ciulite când ascultă, date de vânt în furtună, lipite de cap când Blup se umflă."""
    s = float(np.clip(vz * 2.6, -.6, .8)); w = math.sin(2 * math.pi * t / 24 + j); st = furt(t); fl = .5 + .5 * math.sin(t * 2.3 + j); fric = bump(t, 376, 400, 5); mir = max(bump(t, OPRIT[i], OPRIT[i] + 13, 2) for i in range(3))
    if j == PISICA: a = .12 + .05 * w + .25 * fl * st + .85 * fric - .08 * mir; asc = bump(t, ASC[0], 84, 3); return dict(ur=(a, a * (1 - asc) - .10 * asc, s * (1 - st) - .9 * st), ur_k=(1.0, 1 + .50 * asc), coada=math.sin(2 * math.pi * t / 24) * (1 - st) + st * math.sin(t * 2.1), coada_jos=bump(t, ASC[0] - 5, BUN[0], 6), coada_sus=0.0)
    if j == CAINE:
        m = bump(t, OPRIT[1], 166, 2); asc = bump(t, ASC[1], 181, 3); lt = sum(math.exp(-max(0, t - h) / 3) * abs(math.sin((t - h) * 1.2)) * (t >= h) for h in HAM); zb = bump(t, SARE, SARE + 10, 2); a = float(np.clip(.04 + .04 * w + .92 * m + .55 * lt + .80 * zb + .30 * bump(t, 256, 266, 3) + (.55 + .40 * fl) * st, 0, 1.05)) * (1 - fric); return dict(ur=(max(a, .74 * asc), a, s * (1 - st) - .9 * st), ur_k=(1 + .16 * asc, 1.0), coada=math.sin(2 * math.pi * t / 12))
    if j == VACA: a = float(np.clip(.10 + .08 * w + .75 * bump(t, APARE, 66, 3) + .55 * bump(t, 200, 218, 3) - .25 * bump(t, OPRIT[2], 276, 3) + .30 * st * fl, -.3, 1)) * (1 - fric) - .3 * fric; asc = bump(t, ASC[2] - 4, 286, 3); return dict(ur=(a, a + .8 * asc, s), ur_k=(1.0, 1 + .45 * asc), coada=w)
    return {}


def pal(y):
    """Pălăria mult prea mare a celui mic: (locul, rotirea, mărimea)."""
    y = max(y, 0.0); q = corp(MIC, y); jos, sus, sp = palarie(y); R = rot(q); X = np.array([[1, 0, 0], [0, math.cos(sp), -math.sin(sp)], [0, math.sin(sp), math.cos(sp)]]); return lume_din(q, A3(0, .05, 1.62 - .60 * jos)) + R @ A3(0, 0, sus), R @ X, 1.08


# ---------------------------------------------------------------- lucrurile care zboară
_BULA = (tr((0, 0), (.16, -.42), (.34, -.82), (.62, -1.04), (.84, -1.00), (1, -.84)), tr((0, 0), (.16, -.16), (.34, .10), (.62, .36), (1, .40)), tr((0, 0), (.16, -.02), (.34, .26), (.62, 1.16), (.84, 1.86), (1, 2.10)))  # drumul bulei față de gură


def bula(t):
    """Bula de la „Blup.”: (locul, raza) sau None. Iese rotundă din gură, ocolește ochii și urcă până la cel mic."""
    if not BLP + 3 <= t < POC: return None
    u = (t - BLP - 3) / (POC - BLP - 3); q = corp(BLUP, t); g = lume_din(q, A3(-.06, -1.10, .80)); return g + A3(*(k(u) for k in _BULA)) + A3(.025 * math.sin(t * .9), 0, 0), .05 + .26 * ne(u / .55) + .010 * math.sin(t * 1.3)


def _gurile(f):
    """[(unde e gura pe ecran, cât e de mare, cât e de departe)] pentru fețele care se văd."""
    cm = cam(f); o = []
    for j in range(5):
        if j == CAINE and not SARE <= f < FUGE + 6 or j == VACA and not APARE <= f < FUGE + 6: continue
        q = corp(j, f); x, y, z = ecran(lume_din(q, A3(0, -1.0, .80)), cm); r = .40 * q["k"] / z * cm[2] / 36; o.append((x, y, r * 1.15, r, z))
    return o


def _zboruri(n=140):
    """Drumurile paielor: [listă de (t0, t1, funcția locului, rotirea)] pentru fiecare; cele care ar trece prin dreptul unei guri nu se fac (docs/GRESELI.md, 2.60)."""
    r = np.random.default_rng(12); G = {f: _gurile(f) for f in (*range(24, 48), *range(116, 146), *range(288, 346))}; o = [[] for _ in range(n)]

    def liber(fel, a, b):
        for f in range(int(a), int(math.ceil(b))):
            if f not in G: continue
            p = fel(f)
            if p[1] < cam(f)[0][1] + .4: break
            x, y, z = ecran(p, cam(f))
            if any(abs(x - gx) < rx + .02 and abs(y - gy) < ry + .02 and z < gz for gx, gy, rx, ry, gz in G[f]): return False
        return True

    def arunca(t0, p0, v0, g=8.5):
        def f(t): x = (t - t0) / 24; return p0 + v0 * x + A3(0, 0, -.5 * g * x * x)
        return f

    def dus(t0, p0, v0, a, w, h):
        def f(t): x = (t - t0) / 24; return p0 + v0 * x * (1 + .5 * x) + a * np.array((math.sin(w * x + h), 0, math.cos(w * x * 1.3 + h)))
        return f
    for i in range(n):
        for _ in range(12):  # din balot, la primul MUUU: puține
            if i >= 16: break
            t0 = MU[0] + r.uniform(0, 9); p0 = P0 + A3(r.uniform(-.75, .75), -.52, r.uniform(-.35, .0)); fe = arunca(t0, p0, A3(r.uniform(-1.6, 1.6), r.uniform(-2.2, -.4), r.uniform(1.0, 3.0)))
            if liber(fe, t0, t0 + 18): o[i].append((t0, t0 + 18, fe, r.uniform(-9, 9, 3))); break
        for _ in range(12):  # din căpiță, când sare câinele
            if i >= 60: break
            t0 = SARE + r.uniform(0, 4); a = r.uniform(0, 6.28); p0 = A3(CAPITA[0] + .55 * math.cos(a), CAPITA[1] + .45 * math.sin(a), .95); fe = arunca(t0, p0, A3(2.3 * math.cos(a) + r.normal(0, .4), 1.6 * math.sin(a) - .6, r.uniform(2.6, 6.4)))
            if liber(fe, t0, t0 + 28): o[i].append((t0, t0 + 28, fe, r.uniform(-10, 10, 3))); break
        for _ in range(16):  # furtuna: din spate spre cameră
            t0 = FURT[0] + r.uniform(0, 32); p0 = A3(r.uniform(-3.4, 4.2), r.uniform(.8, 4.5), r.uniform(.25, 4.2)); fe = dus(t0, p0, VANT * r.uniform(8, 14) + A3(r.normal(0, .8), 0, r.uniform(-.4, 1.2)), r.uniform(.10, .30), r.uniform(7, 14), r.uniform(0, 6))
            if liber(fe, t0, t0 + 30): o[i].append((t0, t0 + 30, fe, r.uniform(-14, 14, 3))); break
    return o


CAP = ((BLUP, (.62, -.42, 1.50), .4), (BLUP, (-.58, -.46, 1.52), -.6), (PISICA, (.10, -.30, 1.90), .9), (PISICA, (-.34, -.34, 1.80), -.3), (CAINE, (-.12, -.30, 1.92), .5), (CAINE, (.30, -.36, 1.84), -.7), (VACA, (.34, -.55, 1.86), .3), (VACA, (-.36, -.50, 1.88), -.5))  # paiele rămase pe capete după furtună


def aripi(t):
    """Moara: încet, iar în furtună vâjâie. Un număr întreg de sferturi pe film, ca să se lege."""
    global _AR
    if _AR is None: f = np.arange(0, FINAL + .1, .25); v = np.array([.30 + 7.5 * bump(x, FURT[0], FURT[1] + 4, 8) + 1.6 * bump(x, MU[0], MU[1] + 6, 6) for x in f]); c = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)]; _AR = f, c / c[-1] * round(c[-1] * .025 / (math.pi / 2)) * (math.pi / 2)
    return float(np.interp(t % FINAL, *_AR)) + math.floor(t / FINAL) * _AR[1][-1]  # și înainte de primul cadru, pentru neclaritatea de mișcare


_AR = None


class Scene(Z.Scene):
    pune, duce = T.Scene.pune, T.Scene.duce

    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import animale as A
        import blup as B
        import bpy
        import dans
        import ferma as F
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.A, s.B, s.L, s.F, s.bpy, s.M, s.V = A, B, L, F, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = F.construieste(sc, dens); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22; sc.cycles.transparent_max_bounces = 10
        s.b = B.Blup(c); s.b.colour("roz"); m = B.Blup(c, "micul"); m.colour("galben"); s.toti = [s.b, m, *(A.Animal(c, x, labe=True) for x in ("pisica", "caine", "vaca"))]; s.ai = [o for b in s.toti for o in (*b.parts.values(), *b.eyes, *(x for x, _ in getattr(b, "mic", [])))]
        pl = [o for o in sc.objects if o.name.startswith("palarie") and o.type == "MESH"]; s.coada = L.obj(c, "coada_c", L.tube([(0, 0, -.35), (.03, 0, 0), (.09, 0, .22), (.05, 0, .44), (-.09, 0, .60)], .088, L.mat("coada_c", A.CUL["caine"], .34, .6, .25, .06), "coada_c", 16)); s.ai += [s.coada, *pl]
        s.key = L.key(sc, c, s.ai, 235); s.key.data.size = 3.8; s.plin = L.key(sc, c, s.ai, 95); s.plin.data.size = 4.2; s.plin.data.color = (1.0, .84, .62); s.plin.visible_glossy = False
        for o in sc.objects:
            if o.name.split(".")[0] in ("sol", "g", "copac", "trunchi", "deal", "gard", "capita", "balot_p", "paie_jos"): o.visible_glossy = False
        dans.cer_jos(sc); s.zb = _zboruri(len(s.r["zbor"])); s.bul = s.bula_mat(c)

    def bula_mat(s, c):
        """Bula de săpun: aproape străvezie, cu marginea luminoasă și ape de curcubeu."""
        m = s.bpy.data.materials.new("bula"); m.use_nodes = True; N, Q = m.node_tree.nodes, m.node_tree.links; t = N.new("ShaderNodeBsdfTransparent"); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (.86, .97, 1.0, 1); e.inputs[1].default_value = 1.15; w = N.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = .30; r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"
        for k, x in (("From Min", .15), ("From Max", .85), ("To Min", .12), ("To Max", .92)): r.inputs[k].default_value = x
        Q.new(w.outputs["Facing"], r.inputs["Value"]); a = N.new("ShaderNodeValToRGB"); a.color_ramp.interpolation = "EASE"; a.color_ramp.elements[0].color = a.color_ramp.elements[1].color = (.82, .97, 1.0, 1)
        for x, cul in ((.42, (.70, .95, 1.0, 1)), (.60, (1.0, .50, .80, 1)), (.74, (1.0, .90, .45, 1)), (.86, (.62, 1.0, .85, 1))): a.color_ramp.elements.new(x).color = cul
        Q.new(w.outputs["Facing"], a.inputs[0]); Q.new(a.outputs[0], e.inputs[0]); g = N.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = .03; x1, x2 = N.new("ShaderNodeMixShader"), N.new("ShaderNodeMixShader"); Q.new(r.outputs[0], x1.inputs[0]); Q.new(t.outputs[0], x1.inputs[1]); Q.new(e.outputs[0], x1.inputs[2]); x2.inputs[0].default_value = .14; Q.new(x1.outputs[0], x2.inputs[1]); Q.new(g.outputs[0], x2.inputs[2]); Q.new(x2.outputs[0], N["Material Output"].inputs[0]); o = s.L.obj(c, "bula", s.L.ball_mesh("bula", 1.0, m, 40), (0, 0, -60)); o.visible_shadow = False; return o

    def frame(s, f, balls=None, say=None, h=.02):
        L, r = s.L, s.r; t = float(f % FINAL); v = say.get(f % FINAL) if say else None; cm = cam(t); Q = [corp(j, t) for j in range(5)]; fata = [lume_din(q, A3(0, -.95, 1.15)) for q in Q]; st = furt(t)
        viz = [True, True, True, SARE <= t < FUGE + 9, APARE <= t < FUGE + 9]; A = atingeri(Q, viz, t); bl = bula(t); tin = dict(cam=A3(*cm[0]), bula=bl[0] if bl else fata[MIC])
        for j, (b, q) in enumerate(zip(s.toti, Q)):
            ob = [*b.parts.values(), *b.eyes, *(x for x, _ in getattr(b, "mic", []))]
            for o in ob: o.hide_render = not viz[j]
            if not viz[j]: b.root.animation_data_clear(); b.root.location = (0, 0, -60); continue
            chip(j, t, q); brate(j, t, q); q["lx"], q["lz"] = Z.privire(q, UITE[j], t, lambda n: fata[n[1]] if isinstance(n, tuple) else tin[n]); p = s.poza_mica(q); p.cheek = q["cheek"]
            if v and v[0] in (j, TOTI) and (v[0] != TOTI or j != VACA) and not (v[0] == TOTI and NU[1] <= t < NU[1] + 20 and j == CAINE): vo, vw, vr, k = v[1]; p.open += (vo - p.open) * k; p.width += (vw - p.width) * k; p.round += (vr - p.round) * k; p.open, p.round = float(np.clip(p.open, 0, 1.6)), float(np.clip(p.round, 0, 1))
            vz = corp(j, t + .5)["z"] - corp(j, t - .5)["z"] if 1 < t < FINAL - 1 else 0.0; [setattr(p, k, x) for k, x in urechi(j, t, vz).items()]; post = [lipit(*x) for x in A[j]]
            if j == MIC and (t < IA or t >= CADE): post.append(T.lasat(.17))
            if st > .02 and j != VACA: post.append(vant(q, {BLUP: .078, MIC: .06}.get(j, .072) * st, t, j))
            if j == MIC:  # pălăria trasă peste ochi: ochii dispar sub bor, nu ies prin calotă
                hp, hr, _ = pal(t); post.append(in_palarie(q, hp, hr)); e = float(np.clip((1.62 - .60 * palarie(t)[0] - 1.22) / .24, 0, 1)); p.fata = (e, e, 1.0); p.lid = max(p.lid, float(np.clip(1.6 * palarie(t)[0], 0, 1)))
                if p.lid > .05: p.lidL = p.lidR = None
            if j == BLUP and umflat(t) > 0: p.brate = 1 - .92 * float(ne(umflat(t) * 1.5))
            p.post = lant(*post); p.gura_o = q.get("gura_o", p.gura_o); ge = gesturi(j, t)
            if ge: p.brat = [s.brat(l, lume_din(q, A3(*W)), q, p, k, pu * k, de, T_) for l, W, k, pu, de, T_ in ge]; p.brat_fata = True; p.lipire = .03
            s.pune(b, f, lambda y, j=j: corp(j, max(y, VINE if j == MIC and f >= VINE else 0.0)), p, h if j in (BLUP, VACA) else max(h * 1.35, .027))
        s.duce(r["palarie"], lambda y: pal(max(y, VINE if f >= VINE else 0.0)), f)  # pălăria mult prea mare a celui mic; la întoarcere pornește din alt loc al cerului
        # coada câinelui, ieșită din fân
        k = 1 - ne((t - SARE + 3) / 4) if t < 300 else ne((t - COADA) / 5); viu = 1 + .4 * bump(t, 60, 118, 4); s.coada.hide_render = k < .02
        def dat(y): a = D(26) * viu * math.sin(2 * math.pi * y / 12) + .12; c, n = math.cos(a), math.sin(a); return A3(CAPITA[0] + .40, CAPITA[1] - .30, .86 - .80 * (1 - k)), np.array([[c, 0, n], [0, 1, 0], [-n, 0, c]]), 1.0
        s.duce(s.coada, dat, f)
        x = max(bump(t, 98, 106, 3), bump(t, 110, SARE, 3)); z = 1 + .035 * x * math.sin(t * 2.2) - .16 * bump(t, SARE + 9, SARE + 12, 2) + .10 * bump(t, SARE - 1, SARE + 4, 2) + .06 * bump(t, FUGE + 5, FUGE + 9, 3); r["capita"].scale = (1 + .5 * (1 - z), 1 + .5 * (1 - z), z)
        # paiele: în aer și, după furtună, pe capete
        for i, o in enumerate(r["zbor"]):
            z = next((x for x in s.zb[i] if x[0] <= t < x[1]), None); o.hide_render = z is None
            if i < len(CAP) and 324 <= t < 446 and not (300 <= t < 330 and z is not None):
                j, p0, a = CAP[i]; o.hide_render = False; x = max(0, t - RAD - 3 * i % 7) / 24; w = lume_din(Q[j], A3(*p0)) + A3(.5 * x * (1 if p0[0] > 0 else -1), -.5 * x, -4 * x * x); o.animation_data_clear(); o.location = tuple(w); o.rotation_mode = "XYZ"; o.rotation_euler = (.3, a + 3 * x, a); o.scale = (.95,) * 3; continue
            if z is None: continue
            t0, _, fe, w = z

            def fel(y, fe=fe, w=w, t0=t0, i=i): e = w * (y - t0) / 24 + i; return fe(max(y, t0)), np.array(s.M.Rotation(e[0], 3, "X") @ s.M.Rotation(e[1], 3, "Y") @ s.M.Rotation(e[2], 3, "Z")), 1.0 if t0 < FURT[0] else 2.0
            s.duce(o, fel, f)
        o = s.bul; o.animation_data_clear(); o.location = (0, 0, -60)
        if bl: o.location = tuple(bl[0]); k = 1 + .05 * math.sin(t * 1.1); o.scale = (bl[1] * k, bl[1], bl[1] / k)
        # ferma trăiește: moara, girueta, ușile șurii, floarea-soarelui, fluturii
        def ar(y): a = aripi(y); return A3(0, -1.55, 6.25), np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]), 1.0
        s.duce(r["aripi"], ar, f); r["girueta"].rotation_euler = (0, 0, .5 + .10 * math.sin(2 * math.pi * t / 160) + st * (.9 + .5 * math.sin(t * .9)))
        for g, u in zip((-1, 1), r["usi"]): u.rotation_euler = (0, 0, g * (.05 + st * (.55 + .30 * math.sin(t * 1.15 + g))))
        for i, e in enumerate(r["fs"]): e.rotation_euler.y = .16 * (i < 0) + .07 * math.sin(2 * math.pi * t / 24 + .9 * i) - st * (.34 + .16 * math.sin(t * 1.9 + i))
        for i, (e, a, b) in enumerate(r["fluturi"]):
            w = 2 * math.pi * (t / FINAL + .37 * i); du = ne((t - 292) / 9) * (1 - ne((t - 350) / 26)); e.location = ((-1.35, 3.05)[i] + .55 * math.sin(2 * w) - 5 * du, (1.0, 5.6)[i] + .5 * math.cos(w), (2.95, 4.55)[i] + .24 * math.sin(3 * w) + 2.2 * du); e.rotation_euler = (.5, 0, math.atan2(-1.5 * math.cos(2 * w), .3) * .35 + (-.5, .5)[i]); k = .25 + .95 * abs(math.sin(math.pi * (t + 3 * i) / 6)); a.rotation_euler = (0, k, 0); b.rotation_euler = (0, -k, 0)
        c = A3(.3, .1, 1.0); L.aim(s.key, tuple(c + A3(-3.7, -6.5, 3.8)), tuple(c)); L.aim(s.plin, tuple(c + A3(4.1, -5.7, 1.2)), tuple(c)); fo = max(bump(t, 226, 258, 6), bump(t, 278, 300, 5)); L.camera(s.sc, *cm, (.3, -.6 + 2.2 * fo, 1.3), 9)
        if s.blur:
            k = s.sc.camera; k.animation_data_clear()
            for d in (-.25, .25, 0): x = cam(t + d); L.aim(k, x[0], x[1]); [k.keyframe_insert(y, frame=f + d) for y in ("location", "rotation_euler")]
        s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); ap.add_argument("--fin", type=float, default=.02); A_ = ap.parse_args()
    out = Path(A_.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A_.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A_.voci) / A_.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A_.w, A_.h, A_.spp, A_.dens, blur=not A_.clar)
    for f in frames(A_.cadre):
        p = out / f"{A_.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A_.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A_.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
