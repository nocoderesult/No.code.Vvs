"""„Cioc-cioc! Cine e?”: vin musafirii la Blup. În geamul mat al ușii se vede numai umbra celui care bate; copilul ghicește cine e înainte să
se deschidă. Pisica, iepurașul, cel mic (atât de scund, că nu ajunge la geam) și elefantul, care se înțepenește în ușă. POC! Când aterizează,
toți sar, iar Blup, strâns lângă el, țâșnește afară ca un săpun. Ușa se închide, musafirii se așază comod… cioc-cioc-cioc! În geam e umbra lui Blup,
apoi fața lui lipită de geam. „Cine e?”: numai copilul știe. Întâi întrebi, apoi deschizi.
20 s la 24 cadre/s, pe tact de 120 de bătăi pe minut (12 cadre).

  python usa.py cadre - DIR 0:480:24+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
from hol import UW, UX, YG, YW  # noqa: E402
from pat import ne, turtire  # noqa: E402
from strans import lant, lipit, ne_  # noqa: E402
from tobogan import D, frames, spune, tr  # noqa: E402
from trezi import bump, lume_din, rot  # noqa: E402

FINAL = 480
BLUP, PISICA, IEPURE, MIC, ELEF = range(5)
K = (1.0, .68, .64, .42, 1.06)
K_USA = 1.27  # cât e de mare elefantul în ușă: abia încape
BATE = {PISICA: (0, 4, 8), IEPURE: (84, 88, 92), MIC: (160, 163, 166), ELEF: (240, 252, 264), BLUP: (396, 400, 404)}
INTREB = (11, 95, 169, 269, 410)
PIS, MIAU, IEP, NIM, EU, ELE = 44, 76, 122, 190, 212, 298  # răspunsurile
DESCH, INCH = (48, 126, 200, 302), (70, 147, 224, 371)  # ușa: începe să se deschidă, începe să se închidă
POC, BUF, IESE, AFARA = 334, 343, 346, 365  # elefantul trece prin ușă, aterizează; Blup țâșnește și cade în zăpadă
FATA = 432  # Blup își lipește fața de geam
VEDE = 453  # cel mic e singurul care se întoarce și îl vede; îl arată cu mâna, dar filmul se reia
VOCI = ("usa",)
TOTI = 9
SAY = (("cine", BLUP, INTREB[0]), ("pisica", BLUP, PIS), ("miau", PISICA, MIAU), ("cine", BLUP, INTREB[1]), ("iepure", BLUP, IEP), ("cine", BLUP, INTREB[2]), ("nimeni", BLUP, NIM), ("eu", MIC, EU), ("cine", BLUP, INTREB[3]), ("elefant", BLUP, ELE), ("cine", TOTI, INTREB[4]))


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii)."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


def A3(*v): return np.array(v, float)


# ---------------------------------------------------------------- ușa
def usa(t):
    """Cât e deschisă ușa, în grade: spre cameră, pe balamaua din dreapta. Tremură la fiecare bătaie."""
    a = 0.0
    for d, c in zip(DESCH, INCH):
        if t < d or t > c + 14: continue
        u = float(np.clip((t - d) / 8, 0, 1)); v = float(np.clip((t - c) / 8, 0, 1)); a = max(a, (108 * (1 - (1 - u) ** 2.2) + 7 * math.exp(-max(0, t - d - 8) / 3) * math.sin(max(0, t - d - 8) * .9)) * (1 - v ** 1.8) + (3.0 * math.exp(-(t - c - 8) / 1.8) * abs(math.sin((t - c - 8) * 1.3)) if t > c + 8 else 0))
    for j, B_ in BATE.items():
        for b in B_:
            if 0 <= t - b < 8: a += {ELEF: 2.4, MIC: .25}.get(j, .7) * math.exp(-(t - b) / 2) * abs(math.cos((t - b) * 1.7))
    return a


def clanta(t):
    """Unde e clanța acum."""
    a = math.radians(usa(t)); x, y = -2 * UW + .15, -.30; return A3(UX + UW + x * math.cos(a) - y * math.sin(a), YW + .06 + x * math.sin(a) + y * math.cos(a), 1.34)


# ---------------------------------------------------------------- locurile și săriturile
B0 = A3(-.98, 1.22, 0)
PRISPA, PRAG = A3(UX, YW + 1.05, 0), A3(UX - .10, YW + .62, 0)
LOC = {PISICA: A3(-.03, -1.66, 0), IEPURE: A3(1.30, -1.04, 0), ELEF: A3(.0, .32, 0)}
LOC2 = {PISICA: A3(-.93, -1.76, 0), IEPURE: A3(1.26, -1.46, 0)}  # se feresc în ultima clipă din calea elefantului
AF = .27
SARI = {PISICA: ((58, 66, PRISPA, A3(UX - .38, 1.45, 0), .50), (68, 77, A3(UX - .38, 1.45, 0), LOC[PISICA], .70), (POC + 1, BUF - 1, LOC[PISICA], LOC2[PISICA], .10), (BUF + 1, BUF + 10, LOC2[PISICA], LOC2[PISICA], .24)),
        IEPURE: ((135, 142, PRISPA, A3(UX - .05, 1.30, 0), .85), (144, 153, A3(UX - .05, 1.30, 0), LOC[IEPURE], 1.0), (POC + 1, BUF - 1, LOC[IEPURE], LOC2[IEPURE], .50), (BUF + 1, BUF + 12, LOC2[IEPURE], LOC2[IEPURE], .60)),
        MIC: ((220, 231, PRAG, "blup", 1.15), (347, 358, "aer", "elef", .30))}
HOP = {BLUP: ((-3, 6, .34), (84, 92, .16), (160, 167, .08)), PISICA: ((84, 91, .07),), IEPURE: ((160, 167, .10),), MIC: (), ELEF: ()}  # tresar la ciocănit
for _b, _h in zip(BATE[ELEF], (.16, .22, .30)):
    for _j in (BLUP, PISICA, IEPURE): HOP[_j] += ((_b + (_j % 3 > 0), _b + 8 + (_j % 3 > 0), _h),)


def loc(x, t):
    if isinstance(x, str):
        if x == "aer": x, t = "blup", BUF
        j = BLUP if x == "blup" else ELEF; q = corp(j, t); return lume_din(q, A3(0 if j == BLUP else -.34, .02 if j == BLUP else .30, (1.95 if j == BLUP else 1.90) - AF * .62))
    return x


def sar(j, t):
    """Pe unde sare j: (locul, turtirea, în aer 0–1, cât merge în lateral)."""
    H = SARI[j]; p = loc(H[0][2], t); sz = 1.0
    for a, b, p0, p1, h in H:
        if t < a: return p, sz * (1 - .22 * ne((t - a + 4) / 4)), 0.0, 0.0
        P0, P1 = loc(p0, t), loc(p1, t)
        if t < b:
            u = (t - a) / (b - a); z0, z1 = P0[2], P1[2]; top = max(z0, z1) + h; r0, r1 = math.sqrt(max(top - z0, 1e-3)), math.sqrt(max(top - z1, 1e-3)); um = r0 / (r0 + r1); z = top - (top - z0) * ((um - u) / um) ** 2 if u < um else top - (top - z1) * ((u - um) / (1 - um)) ** 2
            q = P0 + (P1 - P0) * u; q[2] = z; return q, 1 + .05 * math.exp(-(t - a) / 4) + .05 * ne((u - .7) / .3), ne(u * 5) * (1 - ne((u - .85) / .15)), float(P1[0] - P0[0])
        p, sz = P1, turtire(t - b, 5, .24)
    return p, sz, 0.0, 0.0


def elef(t):
    """Elefantul: vine până în ușă, se înțepenește, împinge de două ori și POC!: (locul, turtirea, în aer, mărimea, cât e de strâns)."""
    P0 = A3(UX, YW + .34, 0)
    if t < POC:
        y = 1.95 * (1 - ne((t - 305) / 9)); y += .07 * math.exp(-max(0, t - 313) / 3) * math.sin(max(0, t - 313) * 1.1) - .11 * bump(t, 316, 321, 2.5) - .17 * bump(t, 326, POC + 9, 3); s = 1 - .05 * bump(t, 316, 321, 2.5) - .07 * bump(t, 326, POC + 9, 3); return P0 + (0, y, 0), s, 0.0, K_USA, ne((t - 309) / 5)
    if t < BUF: u = (t - POC) / (BUF - POC); p = P0 + (LOC[ELEF] - P0) * u ** .85; p[2] = 4 * .62 * u * (1 - u); return p, 1 + .07 * (1 - u), ne(u * 4) * (1 - ne((u - .8) / .2)), K_USA + (K[ELEF] - K_USA) * ne(u), 1 - ne(u * 3)
    return LOC[ELEF].copy(), turtire(t - BUF, 7, .22), 0.0, K[ELEF], 0.0


def zbor(t):
    """Blup, scăpat dintre elefant și perete: sus, peste toți, afară pe ușă. (locul, cât s-a rostogolit)"""
    a, b, c = IESE, IESE + 9.5, AFARA; P0, P1, P2 = B0 + (-.62, .06, 0), A3(UX + .10, YW + .10, 1.50), A3(UX + .60, YW + 3.7, .02)
    if t < b: u = (t - a) / (b - a); p = P0 + (P1 - P0) * np.array((u, u ** 1.35, u)); p[2] += 4 * 1.05 * u * (1 - u)
    else: u = min((t - b) / (c - b), 1.0); p = P1 + (P2 - P1) * u; p[2] = P1[2] + .30 * u - (P1[2] + .30 - P2[2]) * u * u
    r = 2 * math.pi * ne((t - a - 1) / (c - a - 1)); return p + .95 * np.array((-math.sin(r), 0, 1 - math.cos(r))), r  # se rostogolește în jurul mijlocului, nu al picioarelor: altfel ar coborî și ar urca în aer


def _q(j, **k):
    q = dict(NOU); q.update(k=K[j], pupil=1.10 if j else 1.06, brow=.5, smile=1.0, blush=.8 if j else 1.0, open=.35, armL=.35, armR=.35); q.update(k); return q


def corp(j, t):
    """Corpul j la cadrul t: locul, turtirea, întoarcerea. Fața vine din „chip”."""
    t = float(t) % FINAL; b2 = math.sin(2 * math.pi * t / 24 + 1.3 * j); leg = math.sin(2 * math.pi * t / 48 + .8 * j)
    if j == BLUP:
        if t >= AFARA + 14: return geam_blup(t)
        if t >= IESE: p, r = zbor(t); q = _q(j, air=float(t < AFARA), ry=r, sz=turtire(t - AFARA, 7, .30) if t >= AFARA else 1.0); q["x"], q["y"], q["z"] = p; return q
        st = ne((t - POC - 3) / 6); q = _q(j, sz=1 + .016 * b2, ry=D(1.6) * leg); q["x"], q["y"], q["z"] = B0 + (-.62 * st, .06 * st, 0); q["sz"] *= 1 - .20 * bump(t, BUF - 1, IESE + 1, 2)
        us = [bump(t, a, b, 5) for a, b in ((-20, 26), (80, 110), (158, 184), (236, 282), (300, POC))]; q["rz"] = D(9) + D(24) * max(us); q["ry"] += D(5) * bump(t, 28, 42, 4) - D(5) * bump(t, 111, 121, 3) + D(8) * bump(t, 184, 206, 5); q["rx"] = D(4) * bump(t, 208, 220, 4)
        for d in DESCH: k = bump(t, d - 7, d + 5, 4); q["rz"] += D(8) * k; q["ry"] += D(6) * k
    elif j == ELEF:
        p, sz, air, k, _ = elef(t); q = _q(j, sz=sz * (1 + .014 * b2 * (t > BUF + 12)), air=.7 * air, k=k, ry=D(1.4) * leg * (t > BUF)); q["x"], q["y"], q["z"] = p; q["rx"] = -D(9) * bump(t, 326, BUF - 2, 3)
        if t < POC: q["ry"] = D(4) * math.sin((t - 313) * .55) * ne((t - 313) / 4) * (1 - ne((t - 324) / 4))
        q["rz"] = D(9) * bump(t, 392, 424, 6)
    else:
        p, sz, air, dx = sar(j, t); q = _q(j, sz=sz * (1 + .016 * b2), air=.7 * air, ry=D(2.0) * leg - D(10) * float(np.sign(dx)) * air); q["x"], q["y"], q["z"] = p
        if j == PISICA: q["rz"] = D(24) * max(bump(t, 86, 118, 6), bump(t, 162, 196, 6), bump(t, 238, 296, 6), bump(t, 306, POC, 5), bump(t, 392, 424, 6)) + D(6)
        if j == IEPURE: q["rz"] = -D(6) + D(12) * max(bump(t, 166, 198, 6), bump(t, 238, 296, 6), bump(t, 306, POC, 5), bump(t, 392, 424, 6))
        for i, a, b in ((PISICA, 0, DESCH[0]), (IEPURE, 84, DESCH[1])):  # cât așteaptă la ușă, se leagănă pe ritm: umbra trăiește
            if j == i and a <= t < b + 2: q["ry"] += D(3.4) * math.sin(2 * math.pi * (t - a) / 24) * (1 - ne((t - b + 5) / 5))
        if j == MIC and t < 220:  # sare pe loc, să ajungă la geam; apoi face cu mâna
            q["z"] += sum(.84 * math.sin(math.pi * float(np.clip((t - a) / 8, 0, 1))) for a in (174, 184)); q["y"] -= .0
        if j == MIC and BUF <= t < 347: q["z"] += .10 * math.sin(math.pi * (t - BUF) / 8)
        if j == MIC and t >= VEDE - 1:
            q["rz"] = D(40) * bump(t, VEDE, VEDE + 13, 4) + D(12) * ne((t - VEDE - 13) / 4)
            for a in (VEDE + 13, VEDE + 21): u = float(np.clip((t - a) / 7, 0, 1)); q["z"] += .15 * 4 * u * (1 - u); q["sz"] *= turtire(t - a - 7, 4, .14)
    for a, b, h in HOP[j]:
        if j == BLUP and t >= BUF: continue
        u = float(np.clip((t - a) / (b - a), 0, 1)); q["z"] += h * 4 * u * (1 - u); q["sz"] *= turtire(t - b, 5, .10 + .12 * h)
        if 0 < u < 1: q["air"] = max(q["air"], .5)
    if j == MIC and 231 <= t < BUF: q["sz"] *= 1 - .03 * b2
    return q


def geam_blup(t):
    """Blup, afară: bate, face cu mâna, apoi își lipește fața de geam și alunecă, scârțâind."""
    q = _q(BLUP, sz=1 + .02 * math.sin(2 * math.pi * t / 24)); l = lipita(t); y = YW + 1.15 - .70 * l
    z = .72 + .16 * sum(math.sin(math.pi * float(np.clip((t - a) / 9, 0, 1))) for a in (411, 421)) + l * (.24 - .34 * ne((t - 446) / 26) + .015 * math.sin(t * 2.1)); q["x"], q["y"], q["z"] = UX + .02, y, z
    q["ry"] = D(3) * math.sin(2 * math.pi * t / 24); q["sz"] *= 1 - .05 * sum(math.exp(-(t - b) / 1.5) for b in BATE[BLUP] if t >= b); return q


def lipita(t): return float(t >= FATA - .5)  # fața ajunge toată odată pe geam, exact pe bătaie: pe jumătate trecută prin el ar arăta ca o coroană


def pleosc(t): x = t - FATA; return .13 * math.exp(-x / 2.6) * math.cos(x * 1.05) if x >= -.5 else 0.0  # se lățește și tremură


# ---------------------------------------------------------------- umbrele din geam
def umbra(j, t):
    """Umbra lui j pe geam: (dreapta față de mijloc, cât de sus stau picioarele, mărimea) sau None. Piere când ușa ajunge pe muchie: de acolo încolo s-ar vedea pe dos."""
    if j == PISICA: return (-.18, .50, .85) if t < DESCH[0] + 4 else None  # puțin la stânga: în dreapta încape coada
    if j == IEPURE:
        if not 78 <= t < DESCH[1] + 4: return None
        u = float(np.clip((t - 78) / 6, 0, 1)); return 2.3 * (1 - u), .46 + .30 * abs(math.sin(math.pi * u)) * (u < 1), .90
    if j == MIC: return (-.05, -.44 + corp(MIC, t)["z"] * .95, .50) if 158 <= t < DESCH[2] + 4 else None
    if j == ELEF:
        if not 234 <= t < DESCH[3] + 4: return None
        x = 2.95 - .95 * ne((t - 234) / 6) - .95 * ne((t - 246) / 6) - .95 * ne((t - 258) / 6); h = sum(math.sin(math.pi * float(np.clip((t - b + 6) / 6, 0, 1))) for b in BATE[ELEF]); return x + .28, .46 + .14 * h, (.93, 1.12)  # în trei pași, întâi se vede trompa
    return (.02, corp(BLUP, t)["z"] - 2.3 * (1 - ne((t - 388) / 7)), 1.0) if t >= 388 else None  # se ridică de jos: apărută dintr-un cadru în altul, părea o greșeală


# ---------------------------------------------------------------- camera
_CAM = ((0, (.18, -7.45, 3.05), (.20, 1.2, 2.40)), (40, (.16, -7.15, 3.05), (.23, 1.2, 2.34)), (58, (.14, -7.8, 3.9), (.18, 1.0, 1.95)), (78, (.08, -8.5, 4.80), (.14, .3, 1.55)), (100, (.18, -8.2, 4.70), (.26, .5, 1.66)), (120, (.26, -7.9, 4.60), (.34, .6, 1.72)),
        (150, (.10, -8.6, 4.90), (.16, .25, 1.52)), (176, (.22, -8.2, 4.70), (.30, .5, 1.64)), (198, (.28, -7.8, 4.45), (.36, .8, 1.64)), (212, (.38, -7.3, 4.05), (.44, 1.2, 1.44)), (234, (.10, -8.3, 4.75), (.16, .4, 1.60)), (268, (.28, -7.8, 4.45), (.38, .9, 1.78)), (296, (.40, -7.4, 4.25), (.50, 1.1, 1.76)),
        (328, (.46, -7.1, 4.10), (.56, 1.3, 1.66)), (POC + 1, (.42, -7.3, 4.15), (.50, 1.2, 1.66)), (BUF + 1, (.08, -8.9, 5.00), (.12, .1, 1.52)), (368, (.14, -8.5, 4.90), (.22, .4, 1.62)), (394, (.10, -8.5, 4.85), (.17, .3, 1.56)), (428, (.14, -8.3, 4.80), (.22, .5, 1.64)), (479, (.20, -7.8, 4.65), (.30, .8, 1.76)))
_CT = [tr(*((f, (a if w == 0 else b)[i]) for f, a, b in _CAM)) for w in (0, 1) for i in range(3)]


def cam(t):
    g = float(np.clip(t, 0, FINAL - 1)); c = np.array([k(g) for k in _CT]); s = 0.0
    for a, k in (*((b, x) for b, x in zip(BATE[ELEF], (.05, .08, .12))), (POC, .06), (BUF, .15)):
        if 0 <= g - a < 16: s += k * math.exp(-(g - a) / 3.0) * math.cos((g - a) * 1.5)
    c[2] += s; c[5] += s; return tuple(c[:3]), tuple(c[3:]), 40


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def shots(): return [dict(n="usa", a=0, b=FINAL)]


# ---------------------------------------------------------------- jeleul: apăsat de vecini, de tocul ușii, de geam
def atingeri(Q, viz):
    """Pentru fiecare corp, cu cine se atinge (ca în „strans”): normala, distanța până la perete, cât ține vecinul în înălțime."""
    o = [[] for _ in Q]; C = [lume_din(q, A3(0, 0, .85)) for q in Q]
    for i in range(len(Q)):
        for j in range(i + 1, len(Q)):
            if not (viz[i] and viz[j]): continue
            d = C[j] - C[i]; ri, rj = 1.06 * Q[i]["k"], 1.06 * Q[j]["k"]; n_ = math.hypot(d[0], d[1])
            if abs(d[2]) > .80 * max(Q[i]["k"], Q[j]["k"]) or n_ < 1e-3 or n_ >= ri + rj: continue
            n = A3(d[0], d[1], 0) / n_; a = ri - (ri + rj - n_) * (.30 if ri > rj * 1.3 else .70 if rj > ri * 1.3 else .5)
            for m, x, nn, dd in ((i, j, n, a), (j, i, -n, n_ - a)): k = Q[m]["k"]; N_ = rot(Q[m]).T @ nn; o[m].append((N_, dd / k + .85 * N_[2] + .06, (Q[x]["z"] - Q[m]["z"]) / k, (Q[x]["z"] + 1.95 * Q[x]["k"] - Q[m]["z"]) / k))
    return o


def in_toc(q, c):
    """Corpul strâns de tocul ușii: subțire în dreptul peretelui, umflat în față."""
    lim, py, k = (UW - .05) / q["k"], q["y"], q["k"]

    def f(v):
        u = py + k * v[:, 1] - YW; w = c * np.exp(-((u - .12) / .34) ** 2); g = c * ne_((-u - .02) / .55); x = v[:, 0]; y = lim * np.tanh(x / lim); return np.stack([(x + (y - x) * w) * (1 + .13 * g), v[:, 1], v[:, 2] * (1 + .03 * g)], 1)
    return f


def de_geam(q, umfl=0.0):
    """Fața lipită de geam: tot ce ar trece de el se turtește și se întinde în lături. Păstrează o zecime din relief. În dreptul gurii vine în față și fundul
    ei, care e mai adânc decât geamul: altfel prin gură s-ar vedea umbra albastră."""
    d = (q["y"] - (YG - .09)) / q["k"]

    def f(v):
        x, y, z = v[:, 0], v[:, 1], v[:, 2]; u = np.maximum(0, -y - d); r = 1 + (.10 + umfl) * ne_(u / .30); Y = np.where(u > 0, -d - .10 * u - .03 * (1 - np.exp(-u / .0333)), y)
        g = 1 - ne_((np.hypot(x / .46, (z - .80) / .36) - .75) / .25); A = -y - .30; Y = np.where((g > 0) & (A > 0), Y * (1 - g) + g * (-d - .012 - .10 * A), Y); r = np.maximum(r, 1 + (.10 + umfl) * g * (A > 0))
        return np.stack([x * r, Y, .95 + (z - .95) * r], 1)
    return f


# ---------------------------------------------------------------- fețele
def uite(j):
    """Încotro se uită corpul j."""
    if j == BLUP: o = [(-9, "geam"), (25, "cam"), (42, "geam"), (47, "cam"), (56, "clanta"), (60, ("t", PISICA)), (82, "geam"), (109, "cam"), (120, "cam"), (128, "clanta"), (137, ("t", IEPURE)), (158, "geam"), (183, "cam"), (192, "geam"), (202, "afara"), (215, ("t", MIC)), (236, "geam"), (282, "cam"), (294, "geam"), (299, "cam"), (304, "clanta"), (310, ("t", ELEF)), (IESE + 2, "cam"), (AFARA + 10, "cam")]
    elif j == PISICA: o = [(-9, "cam"), (70, "cam"), (86, "geam"), (112, "cam"), (126, "geam"), (138, ("t", IEPURE)), (156, "cam"), (166, "geam"), (186, "cam"), (200, "afara"), (217, ("t", MIC)), (234, "cam"), (240, "geam"), (284, "cam"), (302, "geam"), (312, ("t", ELEF)), (352, ("t", ELEF)), (372, "cam"), (397, "geam"), (426, "cam"), (446, ("t", IEPURE)), (460, "cam")]
    elif j == IEPURE: o = [(-9, "cam"), (150, "cam"), (163, "geam"), (186, "cam"), (200, "afara"), (216, ("t", MIC)), (234, "cam"), (241, "geam"), (286, "cam"), (302, "geam"), (312, ("t", ELEF)), (354, ("t", ELEF)), (374, "cam"), (398, "geam"), (427, "cam"), (448, ("t", PISICA)), (461, "cam")]
    elif j == MIC: o = [(-9, "cam"), (218, ("t", BLUP)), (232, "cam"), (240, "geam"), (288, "cam"), (302, "geam"), (312, ("t", ELEF)), (347, "jos"), (360, "cam"), (398, "geam"), (428, "cam"), (VEDE, "geam"), (VEDE + 13, "cam")]
    else: o = [(-9, "cam"), (314, "cam"), (346, "cam"), (398, "geam"), (425, "cam"), (448, ("t", MIC)), (462, "cam")]
    return tuple(o)


UITE = [uite(j) for j in range(5)]
CLIP = ((-12, 30, 64, 112, 142, 186, 210, 286, 308, 418, 428), (24, 82, 116, 158, 188, 230, 290, 318, 368, 430, 456), (12, 118, 156, 190, 226, 288, 322, 370, 432, 462), (206, 236, 290, 316, 366, 434, 458), (299, 372, 390, 436, 464))


def chip(j, t, q):
    """Fața corpului j la cadrul t."""
    w = lid = hap = rnd = tilt = 0.0; op, sm, br = .32, 1.0, .5; ob = 0.0
    for c in CLIP[j]: lid = max(lid, float(np.clip(1.5 - abs(t - c - 2) / 1.4, 0, 1)))

    def pune(k, **v):
        nonlocal w, lid, hap, rnd, tilt, op, sm, br, ob
        d = dict(w=w, lid=lid, hap=hap, rnd=rnd, tilt=tilt, op=op, sm=sm, br=br, ob=ob)
        for n, x in v.items(): d[n] = d[n] * (1 - k) + x * k
        w, lid, hap, rnd, tilt, op, sm, br, ob = (d[n] for n in ("w", "lid", "hap", "rnd", "tilt", "op", "sm", "br", "ob"))
    BUM = max(bump(t, b, b + 7, 1.5) for b in BATE[ELEF])
    if j == BLUP:
        pune(bump(t, -20, 9, 3), w=.95, rnd=.8, op=.50, br=1.1, lid=0); pune(bump(t, 10, 25, 3), br=.95, op=.25, w=.2)
        for a, b in ((25, 43), (109, 121), (183, 189), (282, 297)): pune(bump(t, a, b, 3), op=.12, sm=.55, br=.95, tilt=.22, lid=0)
        for a, b in ((PIS - 1, 60), (IEP - 1, 138), (ELE - 1, 310)): pune(bump(t, a, b, 3), op=.72, sm=1, br=.85, w=.15)
        pune(bump(t, 66, 78, 3), hap=1, op=.55, lid=0); pune(bump(t, 144, 154, 3), hap=1, op=.55, lid=0); pune(bump(t, 83, 92, 2), w=.6, rnd=.6, op=.35, br=.95, lid=0); pune(bump(t, 159, 169, 3), w=.2, op=.12, sm=.5, br=.8)
        pune(bump(t, NIM - 1, 214, 3), w=.45, rnd=.35, op=.22, sm=.35, br=.9, tilt=.55, lid=0); pune(bump(t, 215, 229, 2), w=.8, rnd=.6, op=.55, br=1.05, lid=0); pune(bump(t, 230, 238, 3), hap=1, op=.6, lid=0)
        pune(bump(t, 239, 297, 3), w=.75, rnd=.4, op=.22, sm=.25, br=1.0, tilt=.65, lid=0); pune(BUM, w=1, rnd=.9, op=.55, br=1.15); pune(bump(t, 311, POC, 3), w=.55, rnd=.7, op=.34, br=.9, lid=0); pune(bump(t, POC, BUF - 1, 2), w=1, rnd=.9, op=.8, br=1.15, tilt=.5, lid=0)
        pune(bump(t, BUF, IESE, 1), lid=1, w=0, op=.10, rnd=.3, br=.2, tilt=-.3); pune(ne((t - IESE) / 2) * (t < AFARA + 14), w=1, rnd=.85, op=1.0, br=1.15, lid=0)
        if t >= FATA - 2: pune(1.0, w=.55, rnd=.8, op=.40, br=.12, tilt=.75, lid=0, sm=.5)  # rugător; sprâncenele stau jos, altfel rămân în spatele geamului
    elif j == PISICA:
        pune(bump(t, 56, 75, 3), op=.85, w=.35, br=.85, lid=0); pune(bump(t, MIAU - 1, 90, 3), hap=1, op=.6, lid=0); pune(bump(t, 226, 236, 3), hap=1, op=.6, lid=0)
    elif j == IEPURE:
        pune(bump(t, 133, 154, 3), op=.9, w=.35, br=.9, lid=0); pune(bump(t, 155, 160, 2), hap=1, op=.6, lid=0); pune(bump(t, 228, 238, 3), hap=1, op=.6, lid=0)
    elif j == MIC:
        pune(bump(t, 196, 222, 3), op=.75, br=.9, w=.2); pune(bump(t, 220, 232, 2), op=.95, w=.5, br=1.0, lid=0); pune(bump(t, 232, 239, 2), hap=1, op=.6, lid=0); pune(bump(t, BUF, 358, 2), w=1, rnd=.9, op=.6, br=1.15, lid=0)
    else:
        pune(bump(t, 300, 313, 3), op=.7, br=.8, w=.2); pune(bump(t, 314, 324, 2), lid=1, op=.10, sm=.1, br=.1, tilt=-.55, ob=1); pune(bump(t, 325, POC + 1, 2), lid=1, op=.08, sm=0, br=0, tilt=-.75, ob=1.5); pune(bump(t, POC + 1, BUF + 1, 2), w=1, rnd=.8, op=.9, br=1.1, lid=0); pune(bump(t, BUF + 2, 356, 3), w=.5, rnd=.4, op=.35, br=.9, lid=0)
    if j in (PISICA, IEPURE, MIC) and t > 84:
        if j != MIC: pune(bump(t, 92 if j == PISICA else 160, 198, 4), op=.20, w=.25, br=.85, rnd=.25)
        if t > 232: pune(bump(t, 239, 297, 3), w=.75, rnd=.5, op=.26, sm=.3, br=1.0, tilt=.6, lid=0); pune(BUM, w=1, rnd=.9, op=.6, br=1.15); pune(bump(t, 299, 314, 3), op=.55, w=.4, br=.9); pune(bump(t, 315, POC, 3), w=.6, rnd=.7, op=.35, br=.95, lid=0); pune(bump(t, POC, BUF - 1, 2), w=1, rnd=.9, op=.8, br=1.15, lid=0)
        if j != MIC: pune(bump(t, BUF, BUF + 3, 1), lid=1, op=.3, w=0); pune(bump(t, BUF + 4, 362, 2), w=.9, rnd=.7, op=.45, br=1.0, lid=0)
    if j and t > 360:  # se așază comod, oftează; apoi ciocănitul
        pune(bump(t, 372 + 2 * (j % 3), 394, 4), hap=1, op=.42, sm=1, w=0, rnd=0, lid=0, br=.6); pune(bump(t, 396, 409, 2), w=.7, rnd=.4, op=.22, br=1.0, hap=0, lid=0); pune(bump(t, 409, 424, 3), op=.45, w=.3, br=.95)
        pune(ne((t - 425 - (j % 3)) / 4), op=.20, sm=.45, w=.25, br=1.0, tilt=.30, rnd=.10); pune(bump(t, 446, 458, 3), op=.12, w=.1, br=.8)
        if j == MIC: pune(ne((t - VEDE - 3) / 3), op=.62, sm=.8, w=1, br=1.1, tilt=.15, rnd=.75, lid=0)
    q.update(open=float(op), smile=float(np.clip(sm, 0, 1)), round=float(np.clip(rnd, 0, 1)), lid=float(np.clip(lid, 0, 1)), happy=float(np.clip(hap, 0, 1)), wide=float(np.clip(w * (1 - lid) * (1 - hap), 0, 1)), iris=1 - .14 * w, brow=float(np.clip(br, 0, 1.15)), tilt=tilt, cheek=ob)


def brate(j, t, q):
    """Brațele scurte (0 = pe lângă corp, 1 = sus)."""
    a = .36 + .06 * math.sin(t * .19 + 1.9 * j); L = R = a; fL = fR = .25; w = math.sin(t * 1.05 + j)

    def spre(k, l=None, r=None, f=None):
        nonlocal L, R, fL, fR
        if l is not None: L += (l - L) * k
        if r is not None: R += (r - R) * k
        if f is not None: fL += (f - fL) * k; fR += (f - fR) * k
    if j == BLUP:
        spre(bump(t, -20, 8, 4), .85, .95); spre(bump(t, 26, 42, 3), .25, .70, .7); spre(bump(t, 110, 120, 3), .70, .30, .7); spre(bump(t, NIM, 212, 4), .80, .55, .1); spre(bump(t, 239, 296, 3), .75, .80, .8); spre(bump(t, POC, BUF, 2), .95, .95); spre(ne((t - IESE) / 3), .95 + .08 * w, .95 - .08 * w)
        if t > 389:
            c = sum(math.exp(-((t - b) / 1.3) ** 2) for b in BATE[BLUP]); L, R = .45, .80 + .22 * c; k = bump(t, 409, FATA - 2, 3); L += (.92 + .12 * w - L) * k; R += (.92 - .12 * w - R) * k; k = float(t >= FATA - .5); L += (.12 - L) * k; R += (.12 - R) * k; fL = fR = .25 * (1 - k)  # pe geam, mâinile stau pe lângă corp: ridicate, ar ieși prin rama ușii
    elif j == PISICA:
        c = sum(math.exp(-((t - b) / 1.3) ** 2) for b in BATE[PISICA])
        if t < 58: L, R = .50, .72 + .28 * c
        spre(bump(t, 56, 78, 2), .92, .92); spre(bump(t, MIAU, 88, 3), .85 + .1 * w, .85 - .1 * w)
    elif j == IEPURE:
        c = sum(math.exp(-((t - b) / 1.3) ** 2) for b in BATE[IEPURE])
        if t < 134: L, R = .50, .72 + .28 * c
        spre(bump(t, 134, 156, 2), .95, .95)
    elif j == MIC: spre(bump(t, 172, 196, 3), .95, .95); spre(bump(t, 196, 221, 3), .55, .85 + .16 * w); spre(bump(t, 221, 232, 2), .95, .95); spre(bump(t, 232, 296, 4), .75 + .08 * w, .75 - .08 * w); spre(bump(t, BUF, 358, 2), 1.0, 1.0); spre(ne((t - 358) / 4), .55, .55)
    else: spre(bump(t, 312, POC, 3), .85, .85, .6); spre(bump(t, POC, BUF, 2), .95, .95)
    if j in (PISICA, IEPURE) and t > 238: spre(bump(t, 239, 296, 3), *((.72, .16) if j == PISICA else (.16, .78)), .8); spre(bump(t, BUF, 356, 2), *((.95, .30) if j == PISICA else (.30, .95)))
    if j and t > 420: k = bump(t, 427 + j % 3, 444 + 2 * (j % 3), 4); spre(k, .74, .74, .15)  # ridică din umeri: „Nu știu!”
    if j == MIC: spre(ne((t - VEDE - 9) / 4), .30, .96 + .04 * math.sin(t * 1.6), .1)  # „El e!”
    q.update(armL=float(L), armR=float(R), fL=float(fL), fR=float(fR))


def urechi(j, t, vz):
    """Urechile, coada, trompa: rămân în urmă când sare; ciulite la ciocănit, lăsate de frică la BUM."""
    fr = max(bump(t, b, b + 9, 2) for b in BATE[ELEF]) * .55 + .35 * bump(t, 239, 296, 4); s = float(np.clip(vz * 2.6, -.55, .75)); w = math.sin(2 * math.pi * t / 24 + j); at = bump(t, 396, 424, 3)
    if j == PISICA: a = .10 + .05 * w + .75 * fr * (t > 238) - .10 * at; tr_ = .45 * bump(t, 25, 32, 2) + .30 * bump(t, 440, 446, 2); su = 1 - ne((t - 64) / 10); return dict(ur=(a + tr_, a, s), coada=su * math.sin(2 * math.pi * t / 24) + (1 - su) * .7 * math.sin(2 * math.pi * t / 32), coada_jos=float(ne((t - POC - 1) / 6)), coada_sus=float(su))  # afară ține coada sus: în geam se vede și ea
    if j == IEPURE: a = .10 + .05 * w + .65 * fr * (t > 238) + .45 * max(0, s) - .08 * at; f = .85 * bump(t, 108, 116, 3) + .80 * bump(t, 180, 196, 4) + .75 * ne((t - 430) / 5); return dict(ur=(a, a + f, s))
    if j == ELEF:
        x = t - POC; a = 1.0 if t >= 300 and x < 0 else .22 + .10 * w; a = a if x < 0 else a + (1.0 - a) * math.exp(-x / 3.2) * math.cos(x * .85)
        if t < 300: a = .10 + .30 * (.5 + .5 * math.sin(2 * math.pi * t / 24))  # umbra își flutură urechile
        g = max(bump(t, 270, 300, 5), .16 * bump(t, 398, 425, 5)); return dict(tr_aer=float(bump(t, POC + 1, 354, 4)), tr_jos=float(ne((t - 352) / 12)), ur=(a, a, .3 if 300 <= t < POC else .6 * s), trompa=float(g), leg=math.sin(2 * math.pi * t / 24) * (.5 + .5 * g))
    return {}


class Scene(Z.Scene):
    pune = T.Scene.pune

    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import animale as A
        import blup as B
        import bpy
        import hol as H
        import lume as L
        import odaie as O
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.A, s.B, s.L, s.H, s.O, s.bpy, s.M, s.V = A, B, L, H, O, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = H.construieste(sc); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22
        s.b = B.Blup(c); s.b.colour("roz"); m = B.Blup(c, "micul"); m.colour("galben"); s.toti = [s.b, A.Animal(c, "pisica"), A.Animal(c, "iepure"), m, A.Animal(c, "elefant")]; s.ai = [o for b in s.toti for o in (*b.parts.values(), *b.eyes, *(x for x, _ in getattr(b, "mic", [])))]
        s.key = L.key(sc, c, s.ai, 235); s.key.data.size = 3.8; s.plin = L.key(sc, c, s.ai, 95); s.plin.data.size = 4.2; s.plin.data.color = (1.0, .84, .62); s.plin.visible_glossy = False; s.afara = L.key(sc, c, s.ai, 260); s.afara.data.size = 2.6; s.afara.data.color = (.72, .86, 1.0); L.aim(s.afara, (UX - 1.2, YW + 1.6, 6.2), (UX, YW + 1.9, .8))
        mu = O.lumina_proprie("umbra_geam", (.040, .095, .30), 1.0); s.umbre = []
        for b in s.toti:  # umbra = aceeași plasă, turtită pe geam, prinsă de foaia ușii
            e = bpy.data.objects.new("umbra", None); c.objects.link(e); e.parent = s.r["foaie"]; U = []
            for o in (b.parts["corp"], *(x for x, _ in getattr(b, "mic", []) if x.name.endswith("mustati"))):
                u = bpy.data.objects.new("umbra", o.data); c.objects.link(u); u.parent = e; u.visible_shadow = False
                for sl in u.material_slots: sl.link = "OBJECT"; sl.material = mu
                U.append(u)
            s.umbre.append((e, U))
        me = bpy.data.meshes.new("umbra_elef"); me.materials.append(mu); s.um_el = bpy.data.objects.new("umbra", me); c.objects.link(s.um_el); s.um_el.visible_shadow = False; s.um_el.parent = s.umbre[ELEF][0]
        zp = O.lumina_proprie("zapada_sare", (.80, .90, 1.0), .95); bob = L.ball_mesh("bobita", 1, zp, 14); r = np.random.default_rng(8); s.st = [(L.obj(c, "strop", bob, (0, 0, -60)), (AFARA - 1, A3(UX + .12 + l * r.uniform(.62, .98), YW + 3.4 + r.uniform(-.4, .5), .1), A3(l * r.uniform(.5, 2.4), r.uniform(-1.4, .3), r.uniform(1.8, 4.6)), r.uniform(.07, .18))) for l in (-1, 1) for _ in range(20)]  # sare în lături: nimic alb peste fața lui
        for o in sc.objects:
            if o.name.split(".")[0] in ("scandura", "podea", "covor", "pres"): o.visible_glossy = False

    def frame(s, f, balls=None, say=None, h=.02):
        L, r = s.L, s.r; t = float(f % FINAL); v = say.get(f % FINAL) if say else None; cm = cam(t); Q = [corp(j, t) for j in range(5)]; fata = [lume_din(q, A3(0, -.95, 1.15)) for q in Q]; g = usa(t); N = len(Q)
        viz = [t < AFARA + 14 or t >= 388, t >= DESCH[0] - 1, t >= DESCH[1] - 1, t >= DESCH[2] - 1, t >= DESCH[3] - 1]; A = atingeri(Q, [bool(x) and Q[j]["y"] < YW - .2 for j, x in enumerate(viz)])
        tin = dict(cam=A3(*cm[0]), geam=A3(UX, YW, 1.9), clanta=clanta(t), afara=A3(UX, YW + 3, 2.0), jos=A3(0, -1.5, .5))
        for j, (b, q) in enumerate(zip(s.toti, Q)):
            um = umbra(j, t); se = viz[j]; ob = [*b.parts.values(), *b.eyes, *(x for x, _ in getattr(b, "mic", []))]; e, U = s.umbre[j]
            for o in U: o.hide_render = um is None or j == ELEF
            if j == ELEF:
                s.um_el.hide_render = um is None
                if um is not None: s.B.set_mesh(s.um_el.data, *s.A.umbra_elefant(max(bump(t, 236, 266, 4) * .35, bump(t, 272, 305, 6) * (.92 + .08 * math.sin(t * .5))), .5 + .5 * math.sin(2 * math.pi * t / 24)))
            for o in ob: o.hide_render = not se
            if not se and um is None: b.root.animation_data_clear(); b.root.location = (0, 0, -60); continue
            chip(j, t, q); brate(j, t, q); q["lx"], q["lz"] = Z.privire(q, UITE[j], t, lambda n: fata[n[1]] if isinstance(n, tuple) else tin[n]); p = s.poza_mica(q); p.cheek = q["cheek"]
            if v and v[0] in (j, TOTI) and (v[0] != TOTI or j != BLUP): vo, vw, vr, k = v[1]; p.open += (vo - p.open) * k; p.width += (vw - p.width) * k; p.round += (vr - p.round) * k; p.open, p.round = float(np.clip(p.open, 0, 1.6)), float(np.clip(p.round, 0, 1))
            vz = corp(j, t + .5)["z"] - corp(j, t - .5)["z"] if se else 0.0; [setattr(p, k, x) for k, x in urechi(j, t, vz).items()]; post = [lipit(*x) for x in A[j]]
            if j == ELEF and t < BUF: post.append(in_toc(q, elef(t)[4]))
            if j == MIC and 231 <= t < BUF or j == MIC and t >= 358: post.append(T.lasat(.17))
            if j == BLUP and lipita(t) > 0 and t > AFARA: post.append(de_geam(q, pleosc(t)))
            p.post = lant(*post)
            if j == BLUP and t < BUF:  # brațul care trage de clanță
                k = max(bump(t, d - 7, d + 4, 5) for d in DESCH)
                if k > .03: d = min(DESCH, key=lambda x: abs(t - x)); W = clanta(min(t, d + 4)) + A3(-.02, -.12, .02); p.brat = [s.brat(1, W, q, p, k, .85, 1.5, (.15, .95, .10))]; p.brat_fata = False; p.lipire = .04; p.brate = (1.0, 0.0)
            s.pune(b, f, lambda y, j=j: corp(j, max(y, 0.0)), p, h if j in (BLUP, ELEF) else max(h * 1.35, .027))
            if um is not None:
                e.animation_data_clear(); kx, kz = um[2] if isinstance(um[2], tuple) else (um[2], um[2]); e.scale = (kx, .004, kz); e.rotation_euler = (0, q["ry"], 0)
                for d in ((-.25, .25, 0) if s.blur else (0,)):
                    x = umbra(j, t + d) or um; e.location = (x[0] - UW, YG - YW - .06, x[1])
                    if s.blur: e.keyframe_insert("location", frame=f + d)
        fo = r["foaie"]; fo.animation_data_clear()
        for d in ((-.25, .25, 0) if s.blur else (0,)):
            fo.rotation_euler = (0, 0, math.radians(usa(t + d) if t + d >= 0 else g))
            if s.blur: fo.keyframe_insert("rotation_euler", frame=f + d)
        N = s.bpy.data.materials["geam_mat"].node_tree.nodes; N["EM"].inputs[1].default_value = 1.05 * (1 - .45 * min(1, g / 60)); r["lumini"][3].data.energy = 70 * (1 - .5 * min(1, g / 60)); s.O.fulgi(r["fulgi"], t / 24)
        for o in r["bec"]: x = .62 + .38 * math.sin(2 * math.pi * t / 48 + 1.57 * o["k"]); z = (.085 if o.location.z > 5 else .062) * (1 + .10 * x); o.scale = (z,) * 3
        for o, d in s.st:
            t0, p0, v0, rr = d; x = (t - t0) / 24; o.hide_render = not 0 <= x < .9
            if not o.hide_render: o.location = tuple(p0 + v0 * x + A3(0, 0, -4.9 * x * x)); o.scale = (rr,) * 3
        for o in r["pendul"]: o.rotation_euler = (0, D(13) * math.sin(2 * math.pi * t / 24), 0)
        c = A3(0, .2, 1.0); L.aim(s.key, tuple(c + A3(-3.4, -6.6, 3.8)), tuple(c)); L.aim(s.plin, tuple(c + A3(4.4, -5.8, 1.2)), tuple(c)); L.camera(s.sc, *cm, (0, 0, 1.2), 6)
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
