"""„Ce lipsește?”: teatru de magie în pod, cu cel mic magician. Blup nu mai are gură: „Mmm?!”. Copilul spune ce lipsește, bagheta i-o pune la loc…
dar îi ia mâinile: vrea să aplaude și n-are cu ce. A treia oară dispare Blup cu totul, iar în locul lui e un iepuraș nedumerit. „Unde e Blup?”
Chiar în spatele magicianului. „În spate!” … „BAU!” Jobenul și bagheta zboară, Blup râde, iar bagheta îi cade în cap: plop, gura a
dispărut iar și filmul se reia fără tăietură.
20 s la 24 cadre/s, pe tact de 120 de bătăi pe minut (12 cadre).

  python magie.py cadre - DIR 0:480:24+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
from pat import ne, turtire  # noqa: E402
from strans import lant, ne_  # noqa: E402
from teatru import TAB  # noqa: E402
from tobogan import D, frames, spune, tr  # noqa: E402
from trezi import bump, lume_din, rot  # noqa: E402

FINAL = 480
BLUP, MIC, IEPURE = range(3)
K = (1.0, .62, .76)
CE, GURA, ABRA, PUF1 = 20, 66, 82, 108  # „Ce lipsește?”; „Gurița!”; „Abracadabra!”; gura e la loc
PLOP = (113, 117)  # îi dispar brațele, întâi cel din dreapta ecranului
BRAVO, APL, ACUM, MAINI, FLIC, PUF2 = 120, (129, 135), 149, 180, 195, 204  # „Bravo!”; aplaudă fără mâini; „Și acum?”; „Mânuțele!”; bagheta; brațele la loc
SALTA = (213, 221)  # flutură din mâini și saltă de bucurie
DISP, SARI, INCH, PUF3, DESCH = 226, (252, 266), (267, 277), 288, (292, 301)  # „Și acum… dispare Blup!”; el sare după cortină; se închide; puf; se deschide
COB, SUIE, UNDE = (314, 324), (322, 334), 324  # cel mic coboară în față; iepurașul îi ia locul pe podium; „Unde e Blup?”
VINE = (322, 348)  # Blup iese tiptil din spatele cortinei și vine în spatele celui mic
SPATE, BU = (362, 389), 416  # „În spate!” de două ori; „BAU!”
ZB, PLEC = (423, 437), (425, 437)  # cel mic sare înapoi pe podium; iepurașul iese din scenă în dreapta
ACASA, CAD, PRINS, PAL = (432, 443), 455, 466, 459  # Blup sare la locul lui; bagheta îi cade în cap; cel mic o prinde; jobenul la loc
MM = (2, 14, 48, 60, CAD - FINAL + 5)  # „Mmm!”
TREM = 2 * math.pi * 95 / FINAL  # tremuratul mâinilor care caută: un număr întreg de ori, ca finalul să se lege de început
VOCI = ("cine", "ascuns", "magie")
SAY = (("lipseste", MIC, CE), ("gura", MIC, GURA), ("abra", MIC, ABRA), ("bravo", BLUP, BRAVO), ("siacum", MIC, ACUM), ("maini", MIC, MAINI), ("dispare", MIC, DISP), ("unde", MIC, UNDE), ("spate", IEPURE, SPATE[0]), ("spate", IEPURE, SPATE[1]), ("bau", BLUP, BU))


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii)."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


def A3(*v): return np.array(v, float)
def _n(v): return np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)


# ---------------------------------------------------------------- locurile
B0, B1, CORT, SP = A3(-.55, -.55, 0), A3(-.74, -.62, 0), A3(-.28, 2.36, 0), A3(-.38, .80, 0)
M0, M1 = A3(TAB[0], TAB[1], TAB[2] - .015), A3(-.30, -1.35, 0)
I0, I1, I2 = A3(-.42, 2.02, 0), M0, A3(3.60, .30, 0)
HOP = {BLUP: ((PUF1, PUF1 + 9, .16), (APL[0] - 1, APL[0] + 5, .07), (APL[1] - 1, APL[1] + 5, .07), *((a, a + 7, .10) for a in SALTA), (244, 251, .08)),
       MIC: ((GURA - 1, GURA + 7, .16), (PUF1, PUF1 + 9, .20), (MAINI, MAINI + 8, .14), (PUF2, PUF2 + 9, .20), (PUF3, PUF3 + 8, .16), (SPATE[1], SPATE[1] + 7, .08)),
       IEPURE: ((SPATE[1], SPATE[1] + 7, .16), (SPATE[1] + 8, SPATE[1] + 14, .10))}


def drum(t, legs, P0):
    """Locul de pe un drum din sărituri: legs = ((a, b, unde, cât de sus), …); întoarce (locul, cât e în aer, de când a aterizat)."""
    p, air, at = A3(*P0), 0.0, 99.0
    for a, b, q, h in legs:
        if t >= b: p, at = A3(*q), t - b; continue
        if t > a: u = (t - a) / (b - a); p = p + (q - p) * u + A3(0, 0, 4 * h * u * (1 - u)); air, at = min(1.0, 5 * u, 5 * (1 - u)), 99.0
        break
    return p, air, at


_VX = tr((VINE[0], -2.70), (330, -1.86), (335, -1.80), (343, -.49), (VINE[1], SP[0])); _VY = tr((VINE[0], 2.36), (336, 2.36), (343, 1.55), (VINE[1], SP[1]))
_LAT = tr((SPATE[0] + 7, 0), (SPATE[0] + 13, .46), (SPATE[0] + 21, .46), (SPATE[1] + 1, .04), (SPATE[1] + 7, -.02), (SPATE[1] + 13, -.44), (SPATE[1] + 20, -.44), (BU - 2, 0))  # fuge în partea cealaltă de cum se întoarce cel mic
_JOS = tr((VINE[1] - 2, .0), (VINE[1] + 7, .34), (SPATE[0] + 7, .34), (SPATE[0] + 12, 0), (SPATE[0] + 21, 0), (SPATE[1] + 1, .24), (SPATE[1] + 7, .22), (SPATE[1] + 12, 0), (SPATE[1] + 21, 0), (BU - 2, .06), (BU + 2.5, 1.02), (BU + 8, .96), (ACASA[0] - 2, .0))  # cât se ridică pe vârfuri


def blup_loc(t):
    if t < VINE[0]: return drum(t, ((PUF2, PUF2 + 8, B1, .26), (*SARI, CORT, .95)), B0)
    if t < ACASA[0]:
        pas = .10 * abs(math.sin(math.pi * (t - VINE[0]) / 6)) * (1 - ne((t - VINE[1] + 3) / 3)); return A3(_VX(t) + _LAT(t), _VY(t) + .10 * abs(_LAT(t)), pas + _JOS(t)), float(np.clip(_JOS(t) * 2, 0, .8)), 99.0
    return drum(t, ((*ACASA, B0, .62),), SP)


def mic_loc(t): return drum(t, ((*COB, M1, .50), (*ZB, M0, 1.35)), M0)


def iep_loc(t): return drum(t, ((*SUIE, I1, .62), (*PLEC, I2, .80)), I0)


LOC = (blup_loc, mic_loc, iep_loc)


def _q(j, **k):
    q = dict(NOU); q.update(k=K[j], pupil=1.06 if j == BLUP else 1.12, brow=.5, smile=1.0, blush=1.0 if j == BLUP else .8, open=.35, armL=.35, armR=.35); q.update(k); return q


def corp(j, t):
    """Corpul j la cadrul t: locul, turtirea, întoarcerea. Fața vine din „chip”."""
    t = float(t) % FINAL; b2 = math.sin(2 * math.pi * t / 24 + 1.3 * j); leg = math.sin(2 * math.pi * t / 48 + .8 * j); p, air, at = LOC[j](t)
    q = _q(j, sz=1 + .016 * b2, ry=D(1.8) * leg, air=air); q["sz"] *= turtire(at, 6, .11 if j == BLUP else .16) if at < 30 else 1.0
    if j == BLUP:
        q["rz"] = D(13) * bump(t, 16, 44, 5) + D(17) * bump(t, ABRA, PUF1 - 2, 5) - D(21) * bump(t, 139, 145, 3) + D(24) * bump(t, 146, 153, 3) + D(13) * bump(t, 154, 186, 5) + D(17) * bump(t, FLIC - 2, PUF2 - 2, 4) + D(15) * bump(t, DISP, 246, 5) + D(18) * bump(t, 461, 470, 4)
        q["rz"] -= D(16) * bump(t, SPATE[0] + 8, SPATE[0] + 24, 4) - D(16) * bump(t, SPATE[1] + 9, SPATE[1] + 24, 4)
        for a in (48, 60): x = t - a; p[2] += .05 * math.exp(-max(0, x) / 3) * abs(math.sin(x * .8)) * (x > 0); q["ry"] += D(5) * bump(t, a - 1, a + 4, 2.5) * (1 if a == 48 else -1)  # „mm!”, „mm!”
        q["ry"] += D(4) * math.sin(t * TREM) * bump(t - FINAL if t > 440 else t, -18, 13, 4)
        for a in APL: x = bump(t, a - 1, a + 2, 1.5); q["sz"] *= 1 - .07 * x; q["bulge"] += .05 * x  # aplaudă din tot corpul, dar fără mâini
        q["ry"] += -D(9) * bump(t, 139, 145, 3) + D(9) * bump(t, 146, 153, 3) + D(5.5) * math.sin(2 * math.pi * (t - 158) / 24) * bump(t, 158, 184, 4); q["rx"] = D(5) * bump(t, 139, 153, 3) + D(5) * bump(t, 186, 196, 4)
        q["sz"] *= 1 + .09 * bump(t, PUF1, PUF1 + 4, 2) + .09 * bump(t, PUF2, PUF2 + 4, 2); q["bulge"] += .06 * bump(t, PUF1 - 5, PUF1, 3) + .05 * bump(t, PUF2 - 5, PUF2, 3)
        q["sz"] *= 1 - .09 * bump(t, SARI[0] - 5, SARI[0] - 1, 2)
        if VINE[0] <= t < ACASA[0]:
            q["rz"] += D(14) * bump(t, VINE[0], 341, 5); q["ry"] += D(9) * bump(t, 327, 337, 4); q["sz"] *= 1 - .20 * bump(t, SPATE[0] + 9, SPATE[0] + 22, 4) - .20 * bump(t, SPATE[1] + 9, SPATE[1] + 21, 4) - .12 * bump(t, BU - 5, BU - 2, 2) + .08 * bump(t, BU, BU + 7, 2); q["rx"] = D(8) * bump(t, BU - 1, BU + 9, 2); p[1] -= .22 * bump(t, BU - 1, BU + 8, 2)
        q["ry"] += D(4) * math.sin(2 * math.pi * t / 8) * bump(t, BU + 8, CAD - 2, 5); q["sz"] *= 1 - .045 * abs(math.sin(math.pi * t / 4)) * bump(t, BU + 8, CAD - 2, 4); q["rx"] -= D(7) * bump(t, ACASA[1], CAD - 1, 4)
        if t >= CAD: x = t - CAD; q["sz"] *= 1 - .13 * math.exp(-x / 2.6) * math.cos(x * 1.05)
    elif j == MIC:
        q["rz"] = -D(15) + D(14) * bump(t, 17, 45, 4) - D(9) * bump(t, 47, 57, 4) + D(14) * bump(t, 58, 67, 4) - D(12) * bump(t, 70, PUF1 + 8, 5) + D(15) * bump(t, 120, 138, 4) - D(10) * bump(t, 138, 148, 4) + D(14) * bump(t, 150, 178, 5) - D(12) * bump(t, 184, 222, 5) - D(8) * bump(t, DISP, 262, 5) - D(14) * bump(t, 264, COB[0], 5) - D(10) * bump(t, 297, COB[0], 4)
        k = ne((t - COB[0]) / 6) * (1 - ne((t - ZB[1] + 2) / 5)); q["rz"] = q["rz"] * (1 - k) + k * (-D(128) * bump(t, SPATE[0] + 10, SPATE[0] + 24, 5) + D(128) * bump(t, SPATE[1] + 9, SPATE[1] + 22, 5) + D(24) * bump(t, SPATE[0] - 2, SPATE[0] + 6, 4) + D(24) * bump(t, SPATE[1] - 2, SPATE[1] + 5, 4))
        q["ry"] += D(4) * math.sin(2 * math.pi * t / 24) * (bump(t, 44, 66, 4) + bump(t, 160, 180, 4)) - D(6) * bump(t, 14, 42, 5) - D(7) * bump(t, PUF1 - 5, PUF1 + 2, 3) - D(7) * bump(t, PUF2 - 5, PUF2 + 2, 3) - D(6) * bump(t, 240, 262, 4); q["rx"] = D(5) * bump(t, 44, 64, 4) + D(20) * bump(t, 121, 130, 4) + D(5) * bump(t, 160, 178, 4) + D(6) * bump(t, 297, COB[0] - 2, 3)
        q["ry"] += D(6) * math.sin((t - PAL) * .95) * bump(t, PAL + 1, 468, 2); x = bump(t, ZB[1] + 1, CAD, 5); p[0] += .022 * x * math.sin(t * 2.6)  # tremură
        if ZB[0] <= t < ZB[1]: q["sz"] *= 1 + .12 * math.sin(math.pi * (t - ZB[0]) / (ZB[1] - ZB[0]))
        q["sz"] *= (1 - .15 * bump(t, COB[0] - 3, COB[0] - .5, 2)) * (1 - .10 * bump(t, PAL, PAL + 4, 1.5)) * (1 + .06 * bump(t, 297, COB[0] - 2, 2)) * (1 - .16 * bump(t, BU + 1, ZB[0] - 1, 2))
    else:
        q["rz"] = D(6) * bump(t, 298, 312, 4) - D(26) * bump(t, SUIE[0], SUIE[1] + 2, 4) - D(24) * bump(t, SPATE[0] - 3, SPATE[0] + 14, 4) - D(26) * bump(t, SPATE[1] - 3, SPATE[1] + 14, 4) - D(22) * bump(t, 411, PLEC[0], 4) + D(34) * bump(t, PLEC[0], PLEC[1] + 6, 4)
        q["sz"] *= 1 - .04 * abs(math.sin(math.pi * t / 4)) * bump(t, BU + 4, PLEC[1], 3); q["rx"] = D(7) * bump(t, SPATE[1] - 1, SPATE[1] + 14, 3)
    q["x"], q["y"], q["z"] = (float(a) for a in p)
    for a, b, h in HOP[j]:
        u = float(np.clip((t - a) / (b - a), 0, 1)); q["z"] += h * 4 * u * (1 - u); q["sz"] *= turtire(t - b, 5, .10 + .10 * h)
        if 0 < u < 1: q["air"] = max(q["air"], .5)
    return q


# ---------------------------------------------------------------- ce îi lipsește lui Blup
def gura(t): return float(np.interp(t, (PUF1 - .5, PUF1, PUF1 + 2.5, CAD + .5, CAD + 1.5, CAD + 2.5), (0, .72, 1, 1, .6, 0)))  # apare și dispare dintr-odată: nicio clipă cât o gaură mică
def brat_(t, i): return (1 - ne((t - PLOP[i]) / 3)) if t < PUF2 - 2 else ne((t - PUF2 + .5) / 3) * (1 + .22 * bump(t, PUF2 + 2, PUF2 + 6, 3))  # i = 0: cel din dreapta ecranului


# ---------------------------------------------------------------- jobenul și bagheta
LB, SB = 1.04, .80  # de la mâner la mijlocul stelei; mărimea baghetei


def arunca(t, a, b, p0, p1, h):
    u = (t - a) / (b - a); return p0 + (p1 - p0) * u + A3(0, 0, 4 * h * u * (1 - u))


def _R(ax, a):
    c, s = math.cos(a), math.sin(a); return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])


def pal_purtat(t):
    """Jobenul pe capul celui mic: (locul, rotirea)."""
    q = corp(MIC, t); jos = .60 * bump(t, PAL, 469.5, 1.5) + .05 * bump(t, 121, 130, 4) - .08 * bump(t, 297, 306, 2); return lume_din(q, A3(0, .04, 1.63 - jos)), rot(q) @ _R("y", D(-5) + D(13) * bump(t, PAL, 469.5, 1.5)) @ _R("x", D(-6) + D(10) * bump(t, PAL, 469.5, 1.5))


def pal(t):
    t = float(t) % FINAL
    if not ZB[0] + 1 <= t < PAL: return (*pal_purtat(t), .92)
    a = ZB[0] + 1; (p0, R0), (p1, _) = pal_purtat(a), pal_purtat(PAL); u = (t - a) / (PAL - a); w = math.sin(math.pi * u); return arunca(t, a, PAL, p0, p1, 2.35), R0 @ _R("z", 2 * math.pi * 3 * u) @ _R("x", D(20) * w * math.sin(9 * u)) @ _R("y", D(16) * w * math.cos(8 * u)), .92


def _spre(d):
    """Rotirea care duce axa z a baghetei pe direcția d, cu fața stelei spre cameră."""
    z = _n(d); y = _n(A3(0, 1, 0) - z * z[1]); return np.stack([np.cross(y, z), y, z], 1)


def mana(t):
    """Mâna cu bagheta, pe corpul celui mic în repaus: (unde, încotro arată bagheta)."""
    W, d = A3(-1.10, -.52, 1.00), A3(-.38, -.20, .90)
    def spre(k, w, e):
        nonlocal W, d
        W, d = W + (A3(*w) - W) * k, d + (A3(*e) - d) * k
    spre(bump(t, 14, 44, 5), (-1.08, -.58, 1.16), (-.52, -.12, .84 + .05 * math.sin(t * .8))); spre(bump(t, 46, 64, 5), (-1.02, -.60, 1.12), (-.50, -.20, .84))
    for a, b in ((ABRA + 1, PUF1 - 2), (274, PUF3 - 2)): u = float(np.clip((t - a) / (b - a), 0, 1)); f = 2 * math.pi * 2 * u; spre(bump(t, a - 3, b, 4), (-.98 + .10 * math.cos(f), -.70, 1.34 + .12 * math.sin(f)), (-.30 + .46 * math.cos(f), -.34, .86 + .40 * math.sin(f)) if a < 200 else (-.42 + .46 * math.cos(f), .24, .80 + .40 * math.sin(f)))
    for a in (PUF1, PUF2, PUF3): x = bump(t, a - 3, a + 5, 2); spre(x, (-1.06, -.84, 1.10), (-.62, -.34, .76) if a != PUF3 else (-.72, .60, .30))  # bobârnacul
    spre(bump(t, 116, 140, 5), (-1.12, -.40, 1.20), (-.45, .0, .90)); spre(bump(t, FLIC - 3, FLIC + 6, 3), (-.94, -.60, 1.44), (.10, -.20, .98)); spre(bump(t, DISP + 2, 246, 5), (-1.05, -.62, 1.18), (-.60, -.20, .80)); spre(bump(t, 249, 268, 4), (-1.04, -.46, 1.20), (.30, -.10, .95)); spre(ne((t - 295) / 5) * (t < ZB[0] + 20), (-1.08, -.50, .92), (-.13, -.12, .98)); spre(bump(t, COB[0] + 5, 343, 4), (-1.06, -.48, .80), (-.06, -.64, .38)); spre(bump(t, 345, 362, 4), (-1.16, -.34, 1.24), (-.24, -.05, .95))
    return W, _n(d)


def bagh_tinuta(t): q = corp(MIC, t); W, d = mana(t); return lume_din(q, W), rot(q) @ d


def bagh(t):
    """Bagheta: (locul mânerului, rotirea, mărimea). La „BAU!” îi scapă din mână, se învârte prin aer și îi cade lui Blup în cap cu steaua în jos."""
    t = float(t) % FINAL; a = ZB[0] + 1
    if not a <= t < PRINS: p, d = bagh_tinuta(t); return p, _spre(d), SB
    p0, d0 = bagh_tinuta(a); cap = lume_din(corp(BLUP, CAD), A3(.10, -.18, 1.95)) + A3(0, 0, (LB + .16) * SB); a0 = math.atan2(d0[0], d0[2]); a1 = -math.pi * 5
    if t < CAD: u = (t - a) / (CAD - a); w = a0 + (a1 - a0) * u; y0 = d0[1] * (1 - ne(u * 6)); return arunca(t, a, CAD, p0, cap, 2.55), _spre(A3(math.sin(w), y0, math.cos(w))), SB
    p1, d1 = bagh_tinuta(PRINS); u = (t - CAD) / (PRINS - CAD); a2 = math.atan2(d1[0], d1[2]) - 4 * math.pi; w = a1 + (a2 - a1) * ne(u); return arunca(t, CAD, PRINS, cap, p1, .75), _spre(A3(math.sin(w), d1[1] * ne(u * 1.2 - .2), math.cos(w))), SB


def varf(t): p, R, s = bagh(t); return p + R[:, 2] * LB * s


def vizibil(j, t): return (not INCH[1] - 1 <= t < VINE[0] + 1, True, PUF3 - 1 <= t < PLEC[1])[j]


ATINGE = ((PUF1 - 2, PUF1 + 2), (PUF2 - 1, PUF2 + 4), (CAD - 1, CAD + 2))  # bagheta îi atinge capul: așa se face farmecul


def tinute(t):
    """Pentru tinute.py: steaua și bățul baghetei."""
    p, R, s = bagh(t); c = p + R[:, 2] * LB * s
    return [("steaua", [c, *(c + R @ A3(.21 * math.cos(a), 0, .21 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 6)[:-1])], .02, MIC), ("bățul", [p + R[:, 2] * x * s for x in (.45, .65, .85)], .02, MIC)]


# ---------------------------------------------------------------- cortina
def deschis(t):
    t = float(t) % FINAL; d = .75 * (1 - ne((t - INCH[0]) / (INCH[1] - INCH[0]))) if t < DESCH[0] else .93 * ne((t - DESCH[0]) / (DESCH[1] - DESCH[0])) + .05 * bump(t, DESCH[1] - 2, DESCH[1] + 4, 3); return d - .18 * ne((t - 446) / 26) if t > 446 else d


def umfl(t):
    """Cine se ghicește prin pânza trasă: Blup, apoi nimic, apoi ceva mai mic."""
    k = ne((t - INCH[1] + 3) / 4) * (1 - ne((t - PUF3) / 2)); e = bump(t, PUF3 + 2, DESCH[0] + 1, 2); o = []
    if k > .02: o.append((CORT[0] + .05 * math.sin(t * 1.4), .95, 1.35, .34 * k))
    if e > .02: o.append((I0[0], .85, 1.0, .24 * e))
    return o


# ---------------------------------------------------------------- camera
_CAM = ((0, (.12, -7.75, 2.10), (.14, 0, 1.78)), (22, (.13, -7.60, 2.08), (.15, 0, 1.76)), (41, (.10, -7.45, 2.04), (.12, 0, 1.72)), (49, (-.77, -5.82, 1.72), (-.77, 0, 1.40)), (60, (-.78, -5.64, 1.70), (-.78, 0, 1.38)), (69, (.08, -7.15, 2.00), (.10, 0, 1.70)), (84, (.16, -7.35, 2.06), (.18, 0, 1.76)), (103, (.20, -7.00, 2.06), (.20, 0, 1.76)),
        (111, (-.86, -6.05, 1.72), (-.86, 0, 1.30)), (134, (-.86, -5.90, 1.70), (-.86, 0, 1.28)), (145, (-.84, -5.98, 1.72), (-.84, 0, 1.30)), (153, (.12, -7.45, 2.04), (.14, 0, 1.68)), (180, (.12, -7.10, 2.00), (.14, 0, 1.64)), (196, (.10, -7.20, 2.04), (.12, 0, 1.68)), (208, (-.15, -8.60, 2.16), (-.13, 0, 1.70)), (222, (-.15, -8.45, 2.13), (-.13, 0, 1.68)),
        (240, (.00, -7.60, 2.10), (.02, 0, 1.74)), (260, (.12, -8.10, 2.24), (.14, 0, 1.78)), (282, (.14, -7.80, 2.18), (.16, 0, 1.72)), (289, (-.10, -7.10, 2.08), (-.10, 0, 1.66)), (296, (-.74, -5.45, 1.86), (-.68, 0, 1.46)), (311, (-.72, -5.15, 1.84), (-.66, 0, 1.44)), (324, (.02, -7.90, 2.70), (.04, 0, 1.52)), (348, (.05, -7.95, 3.00), (.07, 0, 1.40)), (374, (.05, -7.65, 2.95), (.05, 0, 1.36)), (402, (.04, -7.50, 2.92), (.04, 0, 1.38)),
        (415, (-.04, -7.30, 2.86), (-.04, 0, 1.46)), (422, (.02, -7.60, 2.84), (.02, 0, 1.70)), (438, (.12, -8.35, 2.56), (.14, 0, 1.95)), (453, (.10, -7.95, 2.30), (.12, 0, 1.86)), (463, (.10, -7.70, 2.14), (.12, 0, 1.79)), (479, (.12, -7.75, 2.10), (.14, 0, 1.78)))
_CT = [tr(*((f, (a if w == 0 else b)[i]) for f, a, b in _CAM)) for w in (0, 1) for i in range(3)]


def cam(t):
    g = float(np.clip(t, 0, FINAL - 1)); c = np.array([k(g) for k in _CT]); s = 0.0
    for a, k in ((PUF1, .045), (PUF2, .04), (PUF3, .06), (BU, .09), (CAD, .06)):
        if 0 <= g - a < 16: s += k * math.exp(-(g - a) / 3.0) * math.cos((g - a) * 1.5)
    c[2] += s; c[5] += s; return tuple(c[:3]), tuple(c[3:]), 40


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def shots(): return [dict(n="magie", a=0, b=FINAL)]


# ---------------------------------------------------------------- fețele
def uite(j):
    """Încotro se uită corpul j."""
    B, M, I = (("t", x) for x in (BLUP, MIC, IEPURE))
    if j == BLUP: return ((-9, "cam"), (18, M), (40, "cam"), (68, M), (74, "cam"), (84, "varf"), (110, "cam"), (122, M), (131, "cam"), (139, "stanga"), (146, "dreapta"), (153, "cam"), (158, M), (165, "cam"), (184, M), (190, "varf"), (206, "mana_d"), (212, "mana_s"), (218, "cam"), (228, M), (238, "cam"), (251, "cort"), (264, "cam"), (337, M), (345, "cam"), (355, M), (377, "cam"), (386, M), (403, "cam"), (410, M), (422, M), (438, "cam"), (456, "sus"), (461, "cam"))
    if j == MIC: return ((-9, B), (18, "cam"), (47, B), (57, "cam"), (70, B), (76, "cam"), (84, "varf"), (106, B), (120, "cam"), (138, B), (149, "cam"), (158, B), (164, "cam"), (184, B), (194, "varf"), (204, B), (216, "cam"), (226, B), (252, B), (268, "cort"), (297, I), (320, "cam"), (360, I), (368, "cam"), (387, I), (394, "cam"), (420, "cam"), (439, "varf"), (457, B), (470, "cam"), (475, B))
    return ((-9, "cam"), (306, M), (314, "cam"), (337, B), (346, M), (353, "cam"), (360, M), (378, "cam"), (387, M), (404, "cam"), (411, B), (427, "cam"))


UITE = [uite(j) for j in range(3)]
CLIP = ((30, 56, 96, 156, 174, 240, 353, 474), (52, 78, 144, 170, 222, 258, 326, 350, 441, 470), (305, 340, 354, 380, 407))


def chip(j, t, q):
    """Fața corpului j la cadrul t."""
    w = lid = hap = rnd = tilt = 0.0; op, sm, br = .32, 1.0, .5; ob = 0.0
    for c in CLIP[j]: lid = max(lid, float(np.clip(1.5 - abs(t - c - 2) / 1.4, 0, 1)))

    def pune(k, **v):
        nonlocal w, lid, hap, rnd, tilt, op, sm, br, ob
        d = dict(w=w, lid=lid, hap=hap, rnd=rnd, tilt=tilt, op=op, sm=sm, br=br, ob=ob)
        for n, x in v.items(): d[n] = d[n] * (1 - k) + x * k
        w, lid, hap, rnd, tilt, op, sm, br, ob = (d[n] for n in ("w", "lid", "hap", "rnd", "tilt", "op", "sm", "br", "ob"))
    ras = .16 * abs(math.sin(math.pi * t / 4))
    if j == BLUP:
        g = t - FINAL if t > 456 else t; pune(1 - ne((g - 14) / 5), w=1, br=1.15, tilt=.55, lid=0); pune(bump(t, 18, 42, 4), w=.5, br=.95, tilt=.75); pune(bump(t, 43, 65, 3), w=.45, br=1.0, tilt=.95)
        for a in MM: pune(bump(g, a - 1, a + 4, 2), w=.95, br=1.15, tilt=.6, lid=0, ob=.95)  # își umflă obrajii: ar zice ceva
        pune(bump(t, GURA + 2, 80, 3), w=.6, br=1.1, tilt=.1, lid=0); pune(bump(t, 83, PUF1 - 1, 4), w=.8, br=.9, tilt=.25, lid=0)
        pune(bump(t, PUF1 - 2, BRAVO, 2), hap=0, w=.45, op=.95, sm=1, br=.95, lid=0); pune(bump(t, 122, 138, 3), hap=1, op=.62, sm=1, w=0, lid=0); pune(bump(t, 138, 154, 2), op=.10, sm=.30, w=.75, br=.85, tilt=.45, lid=0); pune(bump(t, 153, 179, 3), op=.40, rnd=.58, sm=.25, w=.95, br=1.1, tilt=.70)
        pune(bump(t, 160, 178, 4), op=.40, sm=.12, rnd=.62, w=.55, br=1.0, tilt=.98); pune(bump(t, MAINI + 2, 194, 3), op=.36, sm=.7, w=.3, br=.9, tilt=.4); pune(bump(t, 193, PUF2 - 1, 3), op=.20, w=.8, sm=.6, br=.9, tilt=.2)
        pune(bump(t, PUF2 - 1, 219, 2), op=.95, sm=1, w=.6, br=1.0, lid=0); pune(bump(t, 218, 228, 2), hap=1, op=.75, sm=1, w=0); pune(bump(t, 230, 247, 3), op=.28, rnd=.60, sm=.3, w=.95, br=1.1, tilt=.35, lid=0); pune(bump(t, 247, 280, 3), hap=.0, op=.62, sm=1, w=.2, br=.7)
        if t > 300: pune(bump(t, 318, BU - 3, 3), op=.03, sm=1, lid=.20, w=0, br=.30, tilt=-.28); pune(bump(t, 329, 337, 3), lid=0, br=1.0, tilt=.1, w=.5); [pune(bump(t, a + 8, a + 23, 3), lid=0, w=.7, br=1.0, tilt=.2, op=.05, sm=.8) for a in SPATE]
        pune(bump(t, BU - 6, BU - 1, 2), op=.12, rnd=.7, ob=.8, lid=.12, br=.5, tilt=-.3, sm=.4); pune(bump(t, BU - 1, BU + 9, 1.5), op=1.05, rnd=.85, sm=.3, w=.95, br=1.1, tilt=-.15, lid=0, ob=0); pune(bump(t, BU + 9, CAD, 3), hap=1, op=.80 + ras, sm=1, w=0, rnd=0, lid=0, br=.7, tilt=0)
    elif j == MIC:
        g = t - FINAL if t > 456 else t; pune(1 - ne((g - 14) / 5), w=.9, op=.34, rnd=.55, sm=.4, br=1.1, tilt=.3, lid=0); pune(bump(t, 16, 44, 4), op=.20, sm=.6, w=.5, br=.95, tilt=.1); pune(bump(t, 44, 66, 3), op=.18, sm=.75, w=.4, br=1.0)
        pune(bump(t, GURA, 80, 3), op=.5, sm=1, w=.2, br=.8); pune(bump(t, ABRA - 1, PUF1 - 2, 3), br=.12, tilt=-.35, sm=.8, op=.25, w=0); pune(bump(t, PUF1, 137, 3), hap=1, op=.55, sm=1, lid=0); pune(bump(t, 138, 149, 2), hap=0, w=1, op=.30, rnd=.5, sm=.3, br=1.15, tilt=.3, lid=0)
        pune(bump(t, 160, 179, 3), op=.18, sm=.75, w=.4, br=1.0); pune(bump(t, MAINI, 193, 3), op=.5, sm=1, br=.8); pune(bump(t, FLIC - 2, PUF2 - 1, 3), br=.12, tilt=-.35, op=.25, sm=.8, w=0); pune(bump(t, PUF2 + 1, DISP - 2, 3), hap=1, op=.55, lid=0); pune(bump(t, DISP, 262, 4), lid=.18, br=.22, tilt=-.25, sm=1, op=.2)
        pune(bump(t, 274, PUF3 - 1, 3), br=.12, tilt=-.35, op=.25, sm=.8, w=0, lid=0); pune(bump(t, PUF3, DESCH[0] + 3, 2), op=.5, sm=1, br=.9, w=.3); pune(bump(t, 298, COB[1], 2), w=1, op=.42, rnd=.7, sm=.2, br=1.15, tilt=.4, lid=0); pune(bump(t, COB[1], SPATE[0] + 8, 3), op=.16, rnd=.5, sm=.25, w=.5, br=1.05, tilt=.90)
        pune(bump(t, SPATE[0] + 22, SPATE[1] + 9, 3), op=.14, rnd=.4, sm=.2, w=.35, br=1.0, tilt=.8); pune(bump(t, SPATE[1] + 21, ZB[0] - 4, 3), op=.10, rnd=.3, sm=.25, w=.4, br=1.0, tilt=.7)
        pune(bump(t, ZB[0] - 4, ZB[1] + 3, 1.5), op=1.15, rnd=.35, sm=.55, w=1, br=1.15, tilt=.5, lid=0, ob=0); pune(bump(t, ZB[1] + 2, 445, 3), op=.30, sm=.65, w=.7, br=1.0, tilt=.7, lid=0); pune(bump(t, 444, PAL + 1, 2), op=.45, rnd=.75, sm=.2, w=1, br=1.15, tilt=.5, lid=0); pune(bump(t, PAL - 1, 470, 2), op=.22, sm=.2, rnd=.4, tilt=.4, br=.7, w=0, lid=.6)
    else:
        pune(1.0, op=.03, sm=.28, lid=max(lid, .20), br=.62, w=0); pune(bump(t, 292, 304, 2), w=.45, lid=0, br=.9, tilt=.2); pune(bump(t, SUIE[0], SUIE[1], 2), op=.16, sm=.6, lid=0, br=.7); pune(bump(t, SPATE[0] - 3, SPATE[0] + 14, 3), lid=.24, br=.55, op=.10, sm=.35); pune(bump(t, SPATE[0] + 14, SPATE[1] - 4, 3), lid=.40, br=.35, op=.03, sm=.10)
        pune(bump(t, SPATE[1] - 3, SPATE[1] + 15, 2), lid=0, br=.12, tilt=-.50, w=.35, op=.3, sm=.45); pune(bump(t, SPATE[1] + 15, BU, 3), lid=.42, br=.35, tilt=.1, op=.03, sm=.05); pune(bump(t, BU + 1, BU + 9, 1.5), w=.9, op=.30, rnd=.5, sm=.4, br=1.1, lid=0); pune(ne((t - BU - 8) / 3), hap=1, op=.70 + ras, sm=1, w=0, rnd=0, lid=0, br=.7, tilt=0)
    q.update(open=float(op), smile=float(np.clip(sm, 0, 1)), round=float(np.clip(rnd, 0, 1)), lid=float(np.clip(lid, 0, 1)), happy=float(np.clip(hap, 0, 1)), wide=float(np.clip(w * (1 - lid) * (1 - hap), 0, 1)), iris=1 - .14 * w, brow=float(np.clip(br, 0, 1.15)), tilt=tilt, cheek=ob)


def brate(j, t, q):
    """Brațele scurte (0 = pe lângă corp, 1 = sus)."""
    a = .36 + .06 * math.sin(2 * math.pi * 14 * t / FINAL + 1.9 * j); L = R = a; fL = fR = .25; w = math.sin(t * math.pi / 3 + j)
    if j == BLUP: L, R = .66 + .06 * w, .82 + .05 * w  # ridicate: jos, peste podium, brațul scurt e doar un ciot neted

    def spre(k, l=None, r=None, f=None):
        nonlocal L, R, fL, fR
        if l is not None: L += (l - L) * k
        if r is not None: R += (r - R) * k
        if f is not None: fL += (f - fL) * k; fR += (f - fR) * k
    if j == BLUP:
        spre(bump(t, GURA, 80, 3), .97, .88); spre(bump(t, PUF1, PLOP[1] + 3, 2), .97, .84); spre(bump(t, PUF2 - 1, 227, 3), .95, .95, .05); spre(bump(t, SARI[0] - 2, SARI[1], 3), .95, .95); spre(bump(t, SARI[1] + 1, 279, 2), .40, .98)
        spre(bump(t, ACASA[0], CAD, 4), .80 + .14 * w, .84 - .10 * w, .2)
    elif j == MIC:
        spre(bump(t, 14, 42, 4), None, .60, .5); spre(bump(t, 44, 65, 4), None, .72, .5); spre(bump(t, GURA, 80, 3), None, .95); spre(bump(t, ABRA, PUF1, 4), None, .62, .6); spre(bump(t, PUF1, 120, 3), None, .97); spre(bump(t, 120, 132, 3), None, .10, .8); spre(bump(t, 138, 150, 2), None, .80, .5); spre(bump(t, 152, 178, 4), None, .72, .5); spre(bump(t, MAINI, 192, 3), None, .95); spre(bump(t, PUF2, 222, 3), None, .92 + .05 * w)
        spre(bump(t, DISP, 262, 4), None, .30, .7); spre(bump(t, PUF3, 297, 3), None, .97); spre(bump(t, 299, COB[0], 2), None, .75, .6); spre(bump(t, UNDE - 2, 358, 4), None, .78, .55); spre(bump(t, SPATE[0] + 24, SPATE[1] + 8, 4), None, .74, .6); spre(bump(t, SPATE[1] + 4, ZB[0], 4), None, .70, .55); spre(bump(t, ZB[0] - 4, ZB[1] + 4, 2), .98, .98, .1); spre(bump(t, ZB[1] + 5, CAD, 4), .62, .62, .8); spre(bump(t, CAD - 6, PAL, 3), .97, .97, .2); spre(bump(t, PAL + 1, 474, 2), .60, .62, .2); spre(bump(t, PAL + 1, 467, 2), None, .44 + .34 * math.sin((t - PAL) * 1.05), .45)  # nu mai vede nimic: pipăie prin aer
    else: spre(bump(t, 296, 312, 3), .12, .12, .1); spre(bump(t, SUIE[0], SUIE[1], 3), .9, .9); spre(bump(t, SUIE[1] + 2, SPATE[0] - 3, 4), .15, .15, .2); spre(bump(t, BU, PLEC[1], 3), .55 + .10 * w, .55 - .10 * w, .7)
    q.update(armL=float(L), armR=float(R), fL=float(fL), fR=float(fR))


def _maini(t):
    """Mâinile lui Blup, gest după gest: (de la, până la, cât de repede, partea sau 0 = amândouă, l → (ținta pe corp, cât de desfăcute degetele, evantaiul, încotro arată))."""
    s = math.sin; pu = sum(bump(t, a - 1, a + 3, 2) for a in (48, 60)); b = bump(t, BU - 1, BU + 10, 2); r = s(t * math.pi / 4)
    cauta = lambda l: ((l * (.47 + .05 * s(t * TREM + l)), -1.02, .64 + .05 * math.cos(t * TREM + l)), .72, 1.35, (-l * .52, -.10, .85))  # își caută gura, cu mâinile pe lângă locul ei
    bau = lambda l: ((l * (1.14 - .04 * b), -.62 - .16 * b, 1.58 + .34 * b + .05 * s(t * .9 + l)), .85, 1.6, (l * .10, -.40, .90))
    return ((-9, 15, 4, 0, cauta),
            (15, 43, 4, 0, lambda l: ((l * (1.12 if l < 0 else 1.06), -.64, .86 + .05 * s(t * .52) + .10 * max(0, s(t * math.pi / 12))), .92, 1.6, (l * .62, -.30, .72))),  # „ce mi-ai făcut?”
            (43, 68, 4, 0, lambda l: ((l * (.66 - .12 * pu), -.98, .80), .72, 1.25, (-l * .93, -.18, .10))),  # „aici!”
            (68, PUF1 - 2, 4, 0, lambda l: ((l * (.88 + .012 * s(t * 2.4)), -.84, .78 + .03 * s(t * .6)), .80, 1.4, (-l * .42, -.20, .80))),  # cu mâinile la obraji, cât așteaptă farmecul
            (PUF2 + 3, 226, 4, 0, lambda l: ((l * (.97 if l < 0 else .90), -.46, (1.50 if l < 0 else 1.42) + .11 * s(t * 1.05 + 1.6 * l)), .95, 1.6, (l * .16, -.28, .94))),  # „mânuțele!”
            (226, 248, 4, 1, lambda l: ((.20, -1.10, .47), .70, 1.25, (-.93, .02, .25))),  # „cine, eu?”
            (248, 262, 4, 0, lambda l: ((l * .92, -.30, 1.86), .92, 1.6, (l * .12, -.20, .95))),  # „hai!”
            (VINE[1] - 2, SPATE[0] + 8, 4, 0, bau), (SPATE[0] + 22, SPATE[1] + 8, 4, 0, bau), (SPATE[1] + 21, BU + 10, 3, 0, bau),  # se pregătește de „BAU!”
            (BU + 10, CAD + 4, 4, 0, lambda l: ((l * (.62 + .02 * r), -1.02, .60 + .035 * r), .75, 1.4, (-l * .78, -.16, .38))),  # se ține de burtă de râs
            (CAD + 4, FINAL + 15, 4, 0, cauta))


def gesturi(j, t):
    """Brațele lungi: [(partea, ținta pe corp, cât a ajuns, cât de desfăcute degetele, evantaiul, încotro arată degetele)]. Gesturile se topesc unul în altul: mâna nu se retrage între ele."""
    if j != BLUP or PLOP[0] <= t < PUF2 + 2: return []
    o = []; G = [(bump(t, a, b, r), l0, f) for a, b, r, l0, f in _maini(t)]
    for l in (-1, 1):
        x = [(k, f(l)) for k, l0, f in G if k > .005 and l0 in (0, l)]; S_ = sum(k for k, _ in x)
        if S_ > .03: W, pu, de, T_ = (sum(k * np.asarray(y[n], float) for k, y in x) / S_ for n in range(4)); o.append((l, tuple(W), float(min(1.0, S_)), float(pu), float(de), tuple(T_)))
    return o


def urechi(t, vz):
    """Urechile iepurașului: rămân în urmă când sare, una căzută când e plictisit, săgeată spre Blup la „În spate!”."""
    s = float(np.clip(vz * 2.6, -.6, .8)); w = math.sin(2 * math.pi * t / 24); a = .10 + .05 * w + .35 * max(0, s); sup = bump(t, SPATE[1] - 2, SPATE[1] + 14, 3)
    arat = [bump(t, x, x + 14, 2) + .16 * bump(t, x + 1, x + 4, 1.5) for x in SPATE]; st, dr = a * (1 - sup), a * (1 - sup) + .62 * bump(t, 303, 318, 3) + .75 * bump(t, SPATE[0] + 17, SPATE[1] - 3, 3) + .70 * bump(t, SPATE[1] + 17, BU, 4)
    return dict(ur=(st + (.86 - st) * arat[0] + (.90 - st) * arat[1], dr - (.52 + dr) * arat[1], s))  # „În spate”: arată cu urechea, ca o săgeată; a doua oară cu amândouă


def in_palarie(q, H, R):
    """Capul celui mic intră în calota jobenului: ce e deasupra borului se strânge până la peretele ei."""
    M = np.asarray(R).T @ rot(q) * q["k"]; c = np.asarray(R).T @ (A3(q["x"], q["y"], q["z"]) - H)

    def f(v):
        w = v @ M.T + c; r = np.hypot(w[:, 0], w[:, 1]) + 1e-9; u = ne_((w[:, 2] + .035) / .06); e = r * (1 - u) + np.minimum(r, .405) * u; w = np.stack([w[:, 0] * e / r, w[:, 1] * e / r, w[:, 2] * (1 - u) + np.minimum(w[:, 2], .50) * u], 1); return (w - c) @ np.linalg.inv(M).T
    return f


# ---------------------------------------------------------------- steluțele și norii
def farmece():
    """Tot ce scânteiază: [(t0, viața, drumul p(x), mărimea, felul)], din vârful baghetei, spre Blup și la fiecare „puf”."""
    r = np.random.default_rng(23); o = []

    def dus(p0, v, g=3.0, fr=.10): return lambda x: p0 + v * (1 - math.exp(-fr * x)) / fr / 24 + A3(0, 0, -.5 * g * (x / 24) ** 2)

    def spre(p0, p1, dur): c = (p0 + p1) / 2 + A3(r.normal(0, .25), -.35 + r.normal(0, .15), .45 + r.normal(0, .25)); return lambda x: (lambda u: p0 * (1 - u) ** 2 + 2 * c * u * (1 - u) + p1 * u * u)(min(x / dur, 1.0))

    def urma(a, b, pas=.5):
        for f in np.arange(a, b, pas): o.append((f, r.uniform(11, 19), dus(varf(f) + r.normal(0, .035, 3), r.normal(0, .35, 3), 1.6), r.uniform(.040, .085), "stea"))

    def zboara(a, b, tinta, n):
        for f in np.linspace(a, b - 6, n): o.append((f, 7.0, spre(varf(f), tinta + r.normal(0, .10, 3), 7.0), r.uniform(.055, .095), "stea"))

    def puf(f, c, n, v, spr=(1, .55, 1), jos=0.0, r0=.15, viata=(13, 24)):
        for _ in range(n): d = _n(r.normal(0, 1, 3) * spr); d[1] = -abs(d[1]); d[2] += jos; o.append((f, r.uniform(*viata), dus(c + d * r0, d * v * r.uniform(.55, 1.15), 3.4), r.uniform(.055, .12), "stea"))

    def nori(f, c, n, raza, m, spr=(1, .5, 1)):
        for i in range(n): d = _n(r.normal(0, 1, 3) * spr); o.append((f + r.uniform(0, 1.5), r.uniform(12, 18), (lambda c=c, d=d, e=raza * r.uniform(.6, 1.1): (lambda x: c + d * e * (1 - math.exp(-x / 3.2)) + A3(0, 0, .012 * x)))(), m * r.uniform(.6, 1.1), f"nor{i % 4}"))
    q1, q2 = corp(BLUP, PUF1), corp(BLUP, PUF2); gu = lume_din(q1, A3(0, -1.18, .80)); um = [lume_din(q2, A3(l * 1.05, -.25, .95)) for l in (-1, 1)]; pl = [lume_din(corp(BLUP, f), A3(l * 1.12, -.20, .95)) for f, l in zip(PLOP, (1, -1))]
    urma(ABRA + 1, PUF1 + 2); zboara(PUF1 - 16, PUF1, gu, 16); puf(PUF1, gu, 34, 7.4, (1, .12, .9), r0=.50, viata=(8, 13)); [(puf(f, c, 12, 2.6), nori(f, c, 7, .36, .13)) for f, c in zip(PLOP, pl)]
    urma(FLIC - 2, PUF2 + 2); [zboara(PUF2 - 12, PUF2, c, 8) for c in um]; [(puf(PUF2, c, 20, 4.2), nori(PUF2, c, 8, .42, .14)) for c in um]
    urma(274, PUF3 + 2); c3 = A3(CORT[0], .85, 1.05); zboara(PUF3 - 14, PUF3, c3, 16); puf(PUF3, c3, 60, 7.0, (1, .35, 1)); nori(PUF3, c3 + A3(0, .10, 0), 30, 1.15, .36, (1, .25, 1))
    cap = lume_din(corp(BLUP, CAD), A3(.10, -.20, 1.98)); puf(CAD, cap, 24, 3.8, (1, .5, .7), .4); puf(CAD + 2, lume_din(corp(BLUP, CAD + 2), A3(0, -1.18, .80)), 14, 3.4, (1, .15, 1), r0=.30, viata=(8, 13)); return o


class Scene(Z.Scene):
    pune, duce = T.Scene.pune, T.Scene.duce

    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import animale as A
        import blup as B
        import bpy
        import dormitor as DO
        import lume as L
        import odaie as O
        import teatru as TT
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.A, s.B, s.L, s.TT, s.bpy, s.M, s.V = A, B, L, TT, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = TT.construieste(sc); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22; sc.cycles.transparent_max_bounces = 10
        s.b = B.Blup(c); s.b.colour("roz"); m = B.Blup(c, "micul"); m.colour("galben"); s.toti = [s.b, m, A.Animal(c, "iepure")]; s.ai = [o for b in s.toti for o in (*b.parts.values(), *b.eyes, *(x for x, _ in getattr(b, "mic", [])))]
        rec = [o for o in sc.objects if o.parent in (s.r["joben"], s.r["bagheta"])]; s.ai += rec
        s.key = L.key(sc, c, s.ai, 235); s.key.data.size = 3.8; s.plin = L.key(sc, c, s.ai, 95); s.plin.data.size = 4.2; s.plin.data.color = (1.0, .84, .62); s.plin.visible_glossy = False
        for o in sc.objects:
            if o.name.split(".")[0] in ("patura", "scandura_p", "scandura_a", "spate", "covor"): o.visible_glossy = False
        # steaua: umflată la mijloc, ca o jucărie; norii: patru culori vesele, niciodată doar roz
        P = np.array([(x, 0, z) for x, _, z in DO.stea5(1.0)]); n = len(P); V = np.vstack([P, [(0, -.32, 0), (0, .32, 0)]]); F_ = [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]; au = L.mat("scanteie", (1.0, .62, .08), .30, .8); b = au.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1.0, .66, .12, 1); b.inputs["Emission Strength"].default_value = .75
        me = {"stea": L.mesh("scanteie", V, F_, au)}; me.update({f"nor{i}": L.ball_mesh(f"nor{i}", 1.0, L.cloth(f"nor{i}", k), 24) for i, k in enumerate(((.10, .55, 1.0), (.55, .28, 1.0), (.95, .95, 1.0), (.20, .86, .82)))}); s.farm = farmece(); s.ob = {}
        for k, m_ in me.items(): s.ob[k] = [L.obj(c, k, m_, (0, 0, -60)) for _ in range(self_max(s.farm, k))]
        for v in s.ob.values():
            for o in v: o.visible_shadow = o.name.startswith("nor"); o.visible_glossy = False
        s.bec = bpy.data.materials.get("bec_p"); s.O = O

    def frame(s, f, balls=None, say=None, h=.02):
        L, r = s.L, s.r; t = float(f % FINAL); v = say.get(f % FINAL) if say else None; cm = cam(t); Q = [corp(j, t) for j in range(3)]; fata = [lume_din(q, A3(0, -.95, 1.15)) for q in Q]
        viz = [vizibil(j, t) for j in range(3)]; hp, hr, _ = pal(t)
        tin = dict(cam=A3(*cm[0]), varf=varf(t), cort=A3(CORT[0], CORT[1], 1.2), stanga=fata[BLUP] + A3(-3.0, -1.2, -1.7), dreapta=fata[BLUP] + A3(3.0, -1.2, -1.7), mana_s=A3(*B1) + A3(-1.15, -1.5, 1.35), mana_d=A3(*B1) + A3(1.15, -1.5, 1.35), sus=fata[BLUP] + A3(.2, -1.0, 3.0))
        for j, (b, q) in enumerate(zip(s.toti, Q)):
            ob = [*b.parts.values(), *b.eyes, *(x for x, _ in getattr(b, "mic", []))]
            for o in ob: o.hide_render = not viz[j]
            if not viz[j]: b.root.animation_data_clear(); b.root.location = (0, 0, -60); continue
            chip(j, t, q); brate(j, t, q); q["lx"], q["lz"] = Z.privire(q, UITE[j], t, lambda n: fata[n[1]] if isinstance(n, tuple) else tin[n]); p = s.poza_mica(q); p.cheek = q["cheek"]
            if v and v[0] == j: vo, vw, vr, k = v[1]; p.open += (vo - p.open) * k; p.width += (vw - p.width) * k; p.round += (vr - p.round) * k; p.open, p.round = float(np.clip(p.open, 0, 1.6)), float(np.clip(p.round, 0, 1))
            if j == BLUP and BU <= t < BU + 9: k = bump(t, BU, BU + 6, 1.5); p.open, p.round = max(p.open, 1.10 * k), p.round + (.55 - p.round) * k  # „BAU!”: gura e larg deschisă de cum țâșnește
            if j == BLUP: p.fata = (1.0, 1.0, gura(t)); p.brate = (brat_(t, 1), brat_(t, 0))
            if j == MIC and PAL + .6 <= t < 470.5: p.fata = (0.0, 0.0, 1.0)  # sub joben: ochii ar ieși prin bor
            if j == IEPURE: vz = corp(j, t + .5)["z"] - corp(j, t - .5)["z"]; [setattr(p, k, x) for k, x in urechi(t, vz).items()]
            ge = gesturi(j, t)
            if j == MIC:
                if not ZB[0] + 1 <= t < PAL: p.post = lant(in_palarie(q, hp, hr))
                k = 1 - bump(t, ZB[0], PRINS - 1, 1.2) if t > 300 else 1.0; W, d = mana(t)
                if k > .03: ge = [(-1, tuple(W - d * .05), k, .0, 1.0, tuple(_n(A3(-.35, -.35, .25) + .15 * d)))]
            if ge: p.brat = [s.brat(l, lume_din(q, A3(*W)), q, p, k, pu * k, de, T_) for l, W, k, pu, de, T_ in ge]; p.brat_fata = True; p.lipire = .03
            s.pune(b, f, lambda y, j=j: corp(j, y), p, h if j == BLUP else max(h * 1.35, .027))
        s.duce(r["joben"], pal, f); s.duce(r["bagheta"], bagh, f)
        s.TT.trage(r["cortina"], deschis, t, umfl(t)); s.TT.praf(r["praf"], t, FINAL)
        # scânteile și norii
        liber_ = {k: iter(v) for k, v in s.ob.items()}
        for v_ in s.ob.values():
            for o in v_: o.location = (0, 0, -60); o.hide_render = True
        for i, (t0, viata, dr, m, fel) in enumerate(s.farm):
            x = t - t0
            if not 0 <= x < viata: continue
            o = next(liber_[fel]); u = x / viata; o.hide_render = False; o.location = tuple(dr(x)); k = min(1.0, .35 + x / 2.5) * (1 - ne((u - .45) / .55)) if fel == "stea" else ne((x + 1) / 3.5) * (1 - ne((u - .38) / .62)); o.scale = (max(m * k, .001),) * 3; o.rotation_euler = (.5 * math.sin(i + .2 * x), .18 * x * (1 if i % 2 else -1) + i, .6 * math.sin(2 * i + .25 * x))
        # teatrul trăiește: stelele și luna de carton, discul, becurile
        for i, (o, fz) in enumerate(r["stele"]): o.rotation_euler = (math.pi / 2, D(7) * math.sin(2 * math.pi * t / 48 + fz), 0)
        r["disc"].rotation_euler = (0, 0, 2 * math.pi * 12 * t / FINAL); st = max(bump(t, a - 1, a + 10, 4) for a in (PUF1, PUF2, PUF3, CAD)); s.bec.node_tree.nodes["EM"].inputs[1].default_value = 1.25 + .10 * math.sin(2 * math.pi * t / 24) + .55 * st
        c = A3(.1, -.2, 1.0); L.aim(s.key, tuple(c + A3(-3.7, -6.5, 3.8)), tuple(c)); L.aim(s.plin, tuple(c + A3(4.1, -5.7, 1.2)), tuple(c)); fo = ne((t - INCH[0]) / 10) * (1 - ne((t - COB[1]) / 8)); L.camera(s.sc, *cm, (.1, -.6 + 2.0 * fo, 1.3), 9)
        if s.blur:
            k = s.sc.camera; k.animation_data_clear()
            for d in (-.25, .25, 0): x = cam(t + d); L.aim(k, x[0], x[1]); [k.keyframe_insert(y, frame=f + d) for y in ("location", "rotation_euler")]
        s.sc.frame_set(f)


def self_max(farm, fel):
    """Câte obiecte de felul acesta se văd deodată, cel mult."""
    return max(sum(1 for a, v, _, _, k in farm if k == fel and 0 <= t - a < v) for t in range(FINAL)) + 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); ap.add_argument("--fin", type=float, default=.02); A_ = ap.parse_args()
    out = Path(A_.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A_.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A_.voci) / A_.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A_.w, A_.h, A_.spp, A_.dens, blur=not A_.clar)
    for f in frames(A_.cadre):
        p = out / f"{A_.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A_.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A_.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
