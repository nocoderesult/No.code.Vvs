"""„Când îl îmbraci de iarnă”: șapte haine cu față stau la coadă pe scară. Pe fiecare măsură coada coboară o treaptă, haina din față își spune
numele și sare pe cel mic: șosetele, puloverul, cizmele, geaca, fularul, căciula (îi cade peste ochi). „Ce lipsește?”: mănușile s-au ascuns în
spatele lui Blup, copilul le arată cu degetul. „Gata!” Cel mic e rotund ca o minge și nu mai poate lăsa brațele jos. Liniște. „Vreau la baie!”
Toate hainele deschid ochii: „Iar?!”, zboară de pe el și se așază la loc, în coadă: de aici filmul o ia de la capăt.
16,5 s la 24 cadre/s, vals pe 120 de bătăi pe minut: o măsură = 36 de cadre = o haină.

  python imbraca.py cadre - DIR 0:432:24+3 [--w 1080 --h 1920 --spp 12 --lang x|ro --voci DIR]"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp

sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import trezi as Z  # noqa: E402
import turn as T  # noqa: E402
from amestec import NOU  # noqa: E402
from hol import SN, treapta  # noqa: E402
from pat import ne, turtire  # noqa: E402
from tobogan import D, frames, spune, tr  # noqa: E402
from trezi import bump, lume_din, rot  # noqa: E402

F = np.float32
FINAL, MAS = 432, 36
SOS, PUL, CIZ, GEA, FUL, CAC, MAN = range(7); BLUP, MIC, TOATE = 100, 101, 102
FEL = ("soseta", "pulover", "cizma", "geaca", "fular", "caciula", "manusa"); PER = (SOS, CIZ, MAN); PURT = (PUL, GEA, FUL)
C0 = (0, 36, 72, 108, 144, 180, 288)  # măsura fiecăreia: aici e în față; mănușile vin abia după trei bătăi de gândit
SARE, ATINGE = 15, 24  # față de măsură: pleacă, ajunge pe el
ASC, INTR, GATA, GOL, BAIE, IAR, ZB, ZE = 206, 216, 312, 336, 360, 396, 402, 420  # mănușile se ascund; „Ce lipsește?”; „Gata!”; liniște; „Vreau la baie!”; „Iar?!”; zboară; iar la coadă
KF = (.47, .56, .47, .51, .60, .56, .45)  # mărimea cât stau la coadă
VOCI = ("haine", "brad", "cine")
SAY = (("sosete", SOS, 4), ("pulover", PUL, 39), ("cizme", CIZ, 75), ("geaca", GEA, 111), ("fular", FUL, 147), ("caciula", CAC, 183), ("lipseste", BLUP, 218), ("manusi", MAN, 290), ("gata", BLUP, 316), ("vreaubaie", MIC, BAIE), ("iar", TOATE, IAR))


def A3(*v): return np.array(v, float)


def _n(v): return v / (np.linalg.norm(v) + 1e-9)


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii)."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


# ---------------------------------------------------------------- locurile
M0, KM = A3(.66, -2.45, 0), .74
SED = .56  # înălțimea taburetului pe care stă Blup: de pe el i se vede toată fața, peste capul celui mic
B0, B1, KB = A3(1.30, -.10, 0), A3(-1.50, -.65, 0), 1.0  # Blup: la început în dreapta, apoi pe locul rămas gol din stânga (altfel cel mic, îmbrăcat, îl acoperă)
MUTA = (203, 216, ZB, ZB + 14)  # când trece dintr-o parte în alta și înapoi, în câte două sărituri
LOC = [A3(-.90, -2.34, 0)] + [A3(*treapta(i)) + A3(0, -.06, .03) for i in range(SN)]
LAT = (0, -.02, 0, -.16, .20, .10, .02)  # pe scară, fiecare puțin într-o parte: geaca umflată nu mai acoperă fața fularului
SUS = (.24, .36)  # cât îl ridică șosetele, apoi cizmele (în mărimea lui)


def coada(i, t):
    """Al câtelea e la rând haina i și unde se află în săritura dintre locuri: (locul, partea din săritură, locul următor)."""
    n = i
    if t >= ZB: return n, 0.0, n  # la final, fiecare are din nou locul de la început
    for k in range(1, 6):
        if n == 0: break
        a = C0[k] - 9 + .8 * (n - 1); u = (t - a) / 8
        if u >= 1: n -= 1
        elif u > 0: return n, float(u), n - 1
        else: break
    return n, 0.0, n


def in_rand(i, s, t):
    """La coadă: (locul, unghiurile, mărimea, turtirea)."""
    n, u, m = coada(i, t); p = LOC[n] + (LOC[m] - LOC[n]) * u + A3(LAT[i] * (1 if m else 1 - u) * (n > 0), 0, 0); p = p + A3(0, 0, (.42 + .20 * (m == 0)) * 4 * u * (1 - u)); k = KF[i] * (.90 + .20 * float(np.clip(1 - n + (n - m) * u, 0, 1))); faza = .9 * i
    if i in PER: d = A3(s * (.95 if i != MAN else .98) * k, 0, 0); f = 1 - n + (n - m) * u if n < 2 else 0.0; f = float(np.clip(f, 0, 1)); p = p + d * (1 - .06 * f) + A3(0, -s * .16 * f, 0)
    leg = math.sin(2 * math.pi * t / 36 + faza); tac = abs(math.sin(math.pi * t / 12 + .25 * i)); sz = 1 + .030 * (tac - .5)
    for kk in range(1, 6):  # turtirea după fiecare săritură
        b = C0[kk] - 1 + .8 * max(i - kk, 0)
        if i >= kk: sz *= turtire(t - b, 6, .20)
    c = C0[i]; vb = bump(t, c + 1, c + SARE - 1, 3) if i != MAN else 0.0; k = k * (1 + .10 * vb); ry = D(4.5) * leg + (D(4) * s * vb if i in PER else 0); sz *= 1 - .22 * bump(t, c + SARE - 4, c + SARE - 1, 2.5) * (i != MAN) + .05 * vb
    if t >= ZE: sz *= turtire(t - ZE - .5 * (i % 3), 6, .26)
    rz = {SOS: -.34, CIZ: -.34, FUL: .0}.get(i, .06) + .10 * leg
    if n == 0 or m == 0 and u > .5: rz += .22 * (1 if i not in (SOS, CIZ) else .5)  # în față, puțin spre cel mic
    return p, (0.0, ry, rz), k, float(sz)


def ascuns(s, t):
    """Mănușile, în spatele lui Blup: se văd doar vârfurile, câte una de o parte și de alta, și se ridică pe rând pe bătaie."""
    q = blup(t); r = .50 * max(0.0, math.sin(2 * math.pi * (t - INTR) / 24 + (0 if s < 0 else math.pi))) ** 1.2 * bump(t, INTR + 2, C0[MAN] + 9, 5); r = max(r, .50 * bump(t, C0[MAN] - 9, C0[MAN] + 9, 4)); return lume_din(q, A3(s * .52, .66, 1.12 + r)), (0.0, s * D(9), 0.0), KF[MAN], 1.0


def sus_blup(s, t): return A3(-1.10 if s < 0 else .06, -1.02, 2.22 + (s > 0) * .10 + .08 * math.sin(2 * math.pi * (t - C0[MAN]) / 12 + (s > 0) * 1.6))  # locul din aer unde își spun numele, amândouă întregi în cadru


def pe_el(i, s, t):
    """Îmbrăcată: (locul, matricea rotirii, mărimea, turtirea)."""
    q = mic(t); R = rot(q)
    if i in (SOS, CIZ):
        d = (.42 if i == SOS else .46) - .10 * bump(t, GOL + 4, ZB, 6); sar = q["sar"]; k = (.42 if i == SOS else .47) * KM; tr_ = q["tremur"]; a = A3(s * d * KM, -.43 * KM, 0); c, si = math.cos(q["rz"]), math.sin(q["rz"])
        z = max(0.0, sar) + .10 * max(0.0, s * tr_); return A3(q["x"], q["y"], z) + A3(a[0] * c - a[1] * si, a[0] * si + a[1] * c, 0), rot(dict(rx=0.0, ry=0.0, rz=q["rz"] + s * .16)), k, q["sz"] ** .5
    if i == CAC:
        a = C0[CAC] + ATINGE; jos = .50 * ne((t - a) / 3) * (1 - ne((t - INTR - 5) / 4)); w = lume_din(q, A3(0, .06 - .10 * jos, 1.55 - jos)); return w, R @ rot(dict(rx=-D(9) + D(10) * jos, ry=D(5) * math.sin(t * .35) * bump(t, a, INTR + 8, 4), rz=0.0)), (.80 + .46 * jos) * KM, q["sz"] * turtire(t - a, 6, .16) * turtire(t - INTR - 9, 5, .10)
    P = brat_p(s, q["kR"] if s > 0 else q["kL"]); d = P[2] - P[0]; a = math.atan2(d[2], abs(d[0])); return lume_din(q, P[2] - _n(d) * .04), R @ rot(dict(rx=0.0, ry=s * (math.pi / 2 - a), rz=0.0)), .40 * KM, turtire(t - C0[MAN] - ATINGE - (s > 0) * 2, 5, .20)


def brat_p(s, k, l=.52): a = math.radians(-30 + 105 * k); sh = A3(s * .80, -.05, .44); d = A3(s * math.cos(a), -.08, math.sin(a)); return np.array([sh, sh + d * (.10 + l * .5), sh + d * (.20 + l)])  # ca în haine.brat_p


def _amestec(a, b, u, h, rasuc=0.0, sens=1.0):
    """Zborul de la a la b (fiecare = loc, matrice, mărime): parabolă înaltă de h, cu o rostogolire."""
    p = a[0] + (b[0] - a[0]) * u + A3(0, 0, h * 4 * u * (1 - u)); R = Slerp([0, 1], Ro.from_matrix(np.stack([a[1], b[1]])))(u).as_matrix()
    if rasuc: R = Ro.from_euler("y", rasuc * sens * u).as_matrix() @ R
    return p, R, a[2] + (b[2] - a[2]) * u


EVANTAI = {k: n for n, k in enumerate(((SOS, 1), (CIZ, 1), (MAN, 1), (GEA, 1), (CAC, 1), (FUL, 1), (PUL, 1), (MAN, -1), (CIZ, -1), (SOS, -1)))}  # la „Iar?!” zboară fiecare în altă parte, din dreapta peste sus până în stânga


def haina(i, s, t):
    """Haina i (partea s la perechi) la cadrul t: (locul, matricea, mărimea, turtirea, unde e: „rand”, „zbor”, „el”, „asc”) sau None."""
    t = float(t) % FINAL; c = C0[i]; a, b = c + SARE + (s > 0) * (i in PER) * 1, c + ATINGE + (s > 0) * (i in PER) * 1.5

    def rand(x): p, e, k, sz = in_rand(i, s, x); return p, rot(dict(rx=e[0], ry=e[1], rz=e[2])), k, sz

    def asc(x): p, e, k, sz = ascuns(s, x); return p, rot(dict(rx=e[0], ry=e[1], rz=e[2])), k, sz
    if i == MAN:
        a1 = ASC + (s > 0) * 1.5
        if t < a1: return (*rand(t), "rand")
        if t < a1 + 10: u = (t - a1) / 10; q = _amestec(rand(a1), asc(t), u, 1.25, 2 * math.pi, 1); return (*q, 1.0, "asc")
        if t < c - 1: return (*asc(t), "asc")
        if t < a: u = ne((t - c + 1) / 6); q = asc(c - 1); w = sus_blup(s, t); return q[0] + (w - q[0]) * u + A3(0, 0, .35 * math.sin(math.pi * u)), rot(dict(rx=0.0, ry=s * D(10) * u, rz=0.0)), q[2] * (1 + .12 * u), turtire(t - c - 5, 5, .14) * (1 - .15 * bump(t, a - 3, a - 1, 2)), "zbor"
        if t < b: w = sus_blup(s, a); q = _amestec((w, rot(dict(rx=0.0, ry=s * D(10), rz=0.0)), KF[MAN] * 1.12), pe_el(i, s, t), (t - a) / (b - a), .55); return (*q, 1.05, "zbor")
    else:
        if t < a: return (*rand(t), "rand")
        if t < b:
            u = (t - a) / (b - a); q0 = rand(a)
            if i in (SOS, CIZ): q = _amestec(q0, pe_el(i, s, t), ne(u * .5 + .5) * 2 - 1 if u > 0 else 0.0, .16); return (q[0] + A3(0, -.55 * math.sin(math.pi * u), 0), q[1], q[2], 1 + .10 * math.sin(math.pi * u), "zbor")  # pe jos, prin față, cât e el în aer
            if i == CAC: q = _amestec(q0, pe_el(i, s, t), u, 1.15, -2 * math.pi); return (*q, 1.06, "zbor")
            u = (t - a) / (b - 3 - a)
            if u >= 1: return None
            m = mic(t); q = _amestec(q0, (lume_din(m, A3(0, 0, 1.95)), rot(m), KM * .80), u, .95, -2 * math.pi if i != GEA else 0.0); return (*q, 1.05, "zbor")
    z0 = ZB + .45 * ((3 * i + (s > 0)) % 7); z1 = ZE - 1 + .45 * (i % 4)
    if t < z0: return None if i in PURT else (*pe_el(i, s, t), "el")
    if t < z1:
        u = (t - z0) / (z1 - z0); m = mic(z0); w = (lume_din(m, A3(0, 0, .9)), rot(m), KM * .70) if i in PURT else pe_el(i, s, z0)[:3]; x = in_rand(i, s, ZE); fin = (x[0], rot(dict(rx=x[1][0], ry=x[1][1], rz=x[1][2])), x[2]); q = _amestec(w, fin, u, .85, 2 * math.pi, 1 if i % 2 else -1); g = D(8 + 164 * EVANTAI[i, s] / 9); e = math.sin(math.pi * min(1.0, u * 1.12)) ** .85 if u < .89 else 0.0; return (q[0] + A3(1.75 * math.cos(g) - .25, -.9, 1.05 * math.sin(g)) * e, q[1], q[2], 1.08, "zbor")
    return (*rand(t), "rand")


def purtat(i, t):
    """Puloverul, geaca, fularul pe cel mic: (cât mai are de coborât, cât e de largă) sau None."""
    t = float(t) % FINAL; b = C0[i] + ATINGE
    if t < b - 3 or t >= ZB + .45 * ((3 * i) % 7): return None
    if i == PUL and t > C0[GEA] + ATINGE + 1: return None  # sub geacă nu se mai vede
    x = t - b; u = float(np.clip(1 + x / 3, 0, 1)); return 1.30 * (1 - u ** 1.6), 1 + .16 * (1 - u) + (.10 * math.exp(-x / 4) * math.cos(x * .9) if x > 0 else 0)


# ---------------------------------------------------------------- cei doi
def _q(k, **v):
    q = dict(NOU); q.update(k=k, pupil=1.08, brow=.5, smile=1.0, blush=1.0, open=.35, armL=.35, armR=.35); q.update(v); return q


SALT = ((SARE - 2, ATINGE + 2, .98), (C0[CIZ] + SARE - 2, C0[CIZ] + ATINGE + 2, .92), (GATA + 3, GATA + 12, .34), (BAIE - 1, BAIE + 6, .16), (BAIE + 12, BAIE + 19, .16))


def mic(t):
    t = float(t) % FINAL; q = _q(KM); sz = 1 + .016 * math.sin(2 * math.pi * t / 36); sar = air = 0.0
    for a, b, h in SALT:
        u = float(np.clip((t - a) / (b - a), 0, 1)); sar += h * 4 * u * (1 - u); sz *= turtire(t - b, 6, .10 + .16 * h); sz *= 1 - .16 * bump(t, a - 3, a, 2)
        if 0 < u < 1: air = max(air, .6)
    for i in (PUL, GEA, FUL, CAC): sz *= turtire(t - C0[i] - ATINGE, 7, {PUL: .20, GEA: .24, FUL: .14, CAC: .20}[i])
    sus = SUS[0] * ne((t - ATINGE + 4) / 4) + (SUS[1] - SUS[0]) * ne((t - C0[CIZ] - ATINGE + 4) / 4); sus *= 1 - ne((t - ZB) / 5); sz *= turtire(t - ZB - 5, 7, .22); pic = ne((t - ATINGE + 3) / 3) * (1 - ne((t - ZB) / 4))
    tremur = bump(t, GOL + 6, ZB, 6) * math.sin(2 * math.pi * t / 7); rost = math.sin(2 * math.pi * (t - GATA - 12) / 22) * bump(t, GATA + 13, GOL + 6, 5)
    q["x"], q["y"], q["z"] = M0 + A3(.035 * tremur + .18 * ne((t - GATA - 3) / 9) * (1 - ne((t - ZB) / 6)), 0, sus * KM + sar); q.update(sz=sz, air=max(air, .45 * pic), sar=sar, tremur=tremur)
    geaca = ne((t - C0[GEA] - ATINGE) / 3) * (1 - ne((t - ZB) / 3)); pul = ne((t - C0[PUL] - ATINGE) / 3); dan = math.sin(2 * math.pi * t / 36); k = .80 + .08 * dan * (1 - geaca); k += (.56 - k) * pul * (1 - geaca) * (t < ZB); k += (1.04 + .03 * dan - k) * geaca
    ridic = bump(t, 5, 15, 3) * .10 + max(bump(t, a, b, 3) * .16 for a, b, _ in SALT[:2]); fal = .10 * tremur; q["kL"], q["kR"] = float(np.clip(k + ridic * (1 - geaca) + fal, 0, 1.15)), float(np.clip(k + ridic * (1 - geaca) - fal, 0, 1.15))
    if INTR - 1 <= t < C0[MAN] + ATINGE: w = bump(t, INTR + 4, C0[MAN] + 16, 4); q["kL"] += .10 * w * math.sin(2 * math.pi * t / 12); q["kR"] -= .10 * w * math.sin(2 * math.pi * t / 12)
    q["ry"] = D(3) * dan * (1 - bump(t, GATA, ZB, 8)) + D(10) * rost + D(2.5) * tremur; q["rz"] = -D(14) * max(bump(t, C0[i] - 4, C0[i] + SARE + 2, 5) for i in range(6)) - D(14) * (t > FINAL - 9) * ne((t - FINAL + 9) / 9); q["rx"] = D(4) * bump(t, GOL + 4, BAIE - 2, 4)
    return q


def blup(t):
    t = float(t) % FINAL; sz = 1 + .016 * math.sin(2 * math.pi * t / 36 + .6); u0, u1 = (float(np.clip((t - a) / (b - a), 0, 1)) for a, b in (MUTA[:2], MUTA[2:])); u = u0 - u1; w = u * 2 % 1; p = B0 + (B1 - B0) * u; st = u * u * (3 - 2 * u); q = _q(KB, x=p[0], y=p[1] + .35 * math.sin(math.pi * u), z=.34 * 4 * w * (1 - w) + SED * max(0.0, 1 - 2 * u), air=.5 * (0 < w))
    for b in (*(MUTA[0] + (MUTA[1] - MUTA[0]) * k for k in (.5, 1)), *(MUTA[2] + (MUTA[3] - MUTA[2]) * k for k in (.5, 1))): sz *= turtire(t - b, 5, .15)
    for a, b, h in ((C0[MAN] - 2, C0[MAN] + 7, .30), (GATA + 3, GATA + 12, .30)): u = float(np.clip((t - a) / (b - a), 0, 1)); q["z"] += h * 4 * u * (1 - u); sz *= turtire(t - b, 6, .16)
    for i in range(6): sz *= 1 + .05 * bump(t, C0[i] + ATINGE, C0[i] + ATINGE + 5, 2) * (1 if i % 2 else -1)
    q["sz"] = sz * (1 - .10 * bump(t, ZB + 6, ZE + 2, 4)); q["ry"] = -D(4) * (1 - 2 * st) + D(3) * math.sin(2 * math.pi * t / 36); q["rz"] = -D(16) * (1 - 2 * st) + (1 - 2 * st) * D(10) * max(bump(t, a, b, 5) for a, b in ((INTR, C0[MAN] - 3), (GATA, GOL)))
    q["armL"] = .84 + .16 * max(bump(t, C0[i] - 5, C0[i] + 5, 3) for i in range(6)); q["armR"] = .36; g = bump(t, GATA + 1, GOL - 4, 4); q["armL"] += (.95 - q["armL"]) * g; q["armR"] += (.95 - q["armR"]) * g
    w = bump(t, INTR + 1, C0[MAN] - 6, 4); q["armL"] += (.62 - q["armL"]) * w; q["armR"] += (.98 + .07 * math.sin(2 * math.pi * t / 24) - q["armR"]) * st  # în stânga, brațul dinspre cel mic stă sus: culcat, ar arăta ca un ciot sub mănușă
    q["ry"] += D(5) * w * math.sin(2 * math.pi * (t - INTR) / 24); return q


CLIPB, CLIPM = (30, 66, 130, 172, 204, 274, 332, 352), (12, 48, 84, 122, 158, 244, 281, 328)


def _clip(L_, t): return max((float(np.clip(1.5 - abs(t - c - 2) / 1.4, 0, 1)) for c in L_), default=0.0)


def chip(j, t):
    """Fața lui Blup sau a celui mic."""
    v = dict(w=0.0, lid=_clip(CLIPB if j == BLUP else CLIPM, t), hap=0.0, rnd=0.0, tilt=0.0, op=.32, sm=1.0, br=.5)

    def pune(k, **x):
        for n, a in x.items(): v[n] = v[n] * (1 - k) + a * k
    if j == BLUP:
        pune(bump(t, -20, 16, 4), op=.55, br=.75, w=.1)
        for i in range(6): pune(bump(t, C0[i] + ATINGE - 1, C0[i] + ATINGE + 8, 2), hap=float(i % 2), op=.62, lid=0, br=.8)
        pune(bump(t, INTR - 4, C0[MAN] - 4, 3), w=.45, op=.20, rnd=.3, sm=.45, br=.95, tilt=.6, lid=0); pune(bump(t, 250, 274, 3), op=.14, sm=.55, rnd=0, w=.35, br=1.0, tilt=-.15); pune(bump(t, C0[MAN] - 3, C0[MAN] + 14, 2), w=1, rnd=.85, op=.62, br=1.15, lid=0); pune(bump(t, C0[MAN] + 16, GATA + 1, 3), op=.7, w=.2, br=.9)
        pune(bump(t, GATA + 10, GOL + 10, 3), hap=1, op=.62, lid=0); pune(bump(t, GOL + 12, BAIE - 1, 4), op=.12, sm=.8, br=.5, w=0); pune(bump(t, BAIE + 4, BAIE + 16, 3), w=.7, rnd=.5, op=.30, br=1.0, sm=.3, lid=0); pune(bump(t, BAIE + 17, ZE - 6, 3), w=1, rnd=.9, op=1.0, br=1.2, tilt=.5, lid=0, sm=.4); pune(bump(t, ZE - 4, ZE + 6, 3), op=.2, sm=.4, br=.7, tilt=.4, w=0)
    else:
        pune(bump(t, -20, 14, 4), op=.45, w=.15, br=.7)
        for i in range(6): pune(bump(t, C0[i] + SARE + 2, C0[i] + ATINGE + 1, 2), w=.9, rnd=.7, op=.45, br=1.1, lid=0); pune(bump(t, C0[i] + ATINGE + 1, C0[i] + 34, 2), op=.72, hap=float(i in (PUL, FUL)), lid=0, br=.7)
        pune(bump(t, C0[PUL] + ATINGE - 3, C0[PUL] + ATINGE, 1), lid=1, op=.05); pune(bump(t, C0[GEA] + ATINGE - 3, C0[GEA] + ATINGE, 1), lid=1, op=.05); pune(bump(t, C0[CAC] + ATINGE + 1, INTR + 5, 2), op=.85, rnd=.75, sm=.2); pune(bump(t, INTR + 8, C0[MAN] - 2, 3), w=.4, op=.25, sm=.6, br=.9, tilt=.5, lid=0, hap=0)
        pune(bump(t, C0[MAN] + 1, GATA + 2, 3), op=.8, w=.3, br=.9, lid=0); pune(bump(t, GATA + 4, GOL - 2, 3), op=.85, hap=1, lid=0); pune(bump(t, GOL, BAIE - 1, 4), w=.75, rnd=.35, op=.10, sm=-.1, br=.9, tilt=.75, lid=0, hap=0); pune(bump(t, BAIE, IAR + 3, 2), w=.6, op=.30, sm=.15, br=1.05, tilt=.85, lid=0, hap=0); pune(bump(t, IAR + 3, ZE, 3), w=.9, rnd=.7, op=.55, br=1.1, lid=0); pune(bump(t, ZE, ZE + 4, 3), op=.4)
    return v


UITEB = ((-9, "scena"), (ATINGE - 4, "mic"), (32, "scena"), (58, "mic"), (68, "scena"), (94, "mic"), (104, "scena"), (130, "mic"), (140, "scena"), (166, "mic"), (176, "scena"), (202, "mic"), (210, "cam"), (227, "stanga"), (239, "dreapta"), (251, "stanga"), (263, "dreapta"), (275, "cam"), (C0[MAN], "susB"), (C0[MAN] + 18, "mic"), (GATA + 14, "cam"), (GOL + 16, "mic"), (IAR - 8, "cam"), (ZB + 2, "scara"), (ZE + 2, "scena"), (FINAL + 9, "scena"))
UITEM = ((-9, "scena"), (ATINGE + 1, "jos"), (31, "scena"), (C0[PUL] + ATINGE + 1, "cam"), (67, "scena"), (98, "jos"), (103, "scena"), (134, "cam"), (139, "scena"), (170, "cam"), (175, "scena"), (INTR + 10, "cam"), (234, "manaS"), (246, "manaD"), (257, "cam"), (267, "manaS"), (276, "manaD"), (C0[MAN], "susB"), (GATA + 1, "cam"), (GOL + 1, "jos"), (GOL + 12, "cam"), (IAR + 2, "susB"), (ZE - 6, "scena"), (FINAL + 9, "scena"))


# ---------------------------------------------------------------- camera
_CAM = ((0, (-.12, -9.7, 4.75), (-.16, .2, 1.77)), (36, (-.12, -9.55, 4.68), (-.14, .05, 1.68)), (108, (-.12, -9.3, 4.50), (-.12, -.2, 1.48)), (180, (-.10, -9.0, 4.30), (-.08, -.4, 1.44)), (216, (-.08, -8.95, 4.15), (-.08, -.7, 1.50)), (298, (-.04, -8.75, 4.02), (-.04, -.8, 1.54)),
        (326, (-.08, -8.75, 3.85), (-.10, -1.0, 1.44)), (356, (-.07, -8.35, 3.55), (-.06, -1.2, 1.38)), (386, (-.07, -8.30, 3.50), (-.06, -1.2, 1.38)), (397, (-.07, -8.6, 3.75), (-.07, -1.0, 1.40)), (411, (-.08, -9.5, 4.55), (-.10, .0, 1.68)), (422, (-.12, -9.85, 4.84), (-.16, .2, 1.77)), (431, (-.12, -9.71, 4.755), (-.16, .2, 1.77)))
_CT = [tr(*((f, (a if w == 0 else b)[i]) for f, a, b in _CAM)) for w in (0, 1) for i in range(3)]


def cam(t):
    g = float(np.clip(t, 0, FINAL - 1)); c = np.array([k(g) for k in _CT]); s = 0.0
    for a, k in ((C0[GEA] + ATINGE, .05), (C0[CAC] + ATINGE, .04), (GATA + 12, .04)):
        if 0 <= g - a < 16: s += k * math.exp(-(g - a) / 3.0) * math.cos((g - a) * 1.5)
    c[2] += s; c[5] += s; return tuple(c[:3]), tuple(c[3:]), 40


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def shots(): return [dict(n="imbraca", a=0, b=FINAL)]


def fata_hainei(i, s, unde, t, vb):
    """Fața unei haine: vorbește când îi vine rândul; pe cel mic are ochii închiși de bucurie; la „Vreau la baie!” îi deschide mari."""
    v = dict(open=.30, happy=0.0, wide=0.0, lid=_clip(((17 * i + 23) % 60 + (s > 0) * 3 + 40, (29 * i + 90) % 130 + 100), t), round=0.0, smile=1.0, width=1.0, brow=.35)
    if unde == "el": v.update(open=.12, happy=1.0, lid=0.0, brow=.3)
    if t >= BAIE + 14 + (2 * i) % 5 and t < ZE - 4: v.update(open=.55, happy=0.0, wide=1.0, lid=0.0, round=.85, brow=1.0, smile=.4)
    if unde == "zbor" and t < ZB: v.update(open=.75, happy=1.0, lid=0.0)
    if unde == "asc": v.update(open=.3, happy=float((t - INTR) % 24 < 12) if t > INTR else 0.0)
    if t >= ZE - 4: v.update(open=.30, happy=0.0)
    if vb: vo, vw, vr, k = vb; v["open"] += (vo - v["open"]) * k; v["width"] += (vw - v["width"]) * k; v["round"] += (vr - v["round"]) * k; v["happy"] *= 1 - k
    return v


class Scene(Z.Scene):
    pune = T.Scene.pune
    duce = T.Scene.duce

    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import blup as B
        import bpy
        import haine as Ha
        import hol as H
        import lume as L
        import odaie as O
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.H, s.O, s.bpy, s.M, s.V, s.Ha = B, L, H, O, bpy, Matrix, Vector, Ha; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = H.construieste(sc, True); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22
        s.b = B.Blup(c); s.b.colour("roz"); s.m = Ha.Mic(c); s.h = {(i, p): Ha.Haina(c, FEL[i], f"{FEL[i]}{'' if p < 0 else 'b'}", p) for i in range(7) for p in ((-1, 1) if i in PER else (1,))}; s.p = {i: Ha.Haina(c, FEL[i] + "_p") for i in PURT}
        ob = lambda b: [*b.parts.values(), *b.eyes, *(x for x, _ in getattr(b, "mic", []))]; s.ob = ob; doi = ob(s.b) + ob(s.m) + [o for i in PURT for o in ob(s.p[i])]; toate = doi + [o for b in s.h.values() for o in ob(b)]  # noqa: E731
        me = bpy.data.meshes.new("taburet"); me.materials.append(Ha.lana("taburet", (.015, .33, .38))); B.set_mesh(me, *Ha.strung(((0, 0), (.78, 0), (.93, .05), (1.00, .20), (1.00, .36), (.93, .51), (.78, SED), (0, SED)), 176, 44, .016, 1.0)); o = bpy.data.objects.new("taburet", me); o.location = (*B0[:2], 0.0); c.objects.link(o)
        s.key = L.key(sc, c, toate, 250); s.key.data.size = 3.8; s.plin = L.key(sc, c, toate, 95); s.plin.data.size = 4.2; s.plin.data.color = (1.0, .84, .62); s.plin.visible_glossy = False
        for o in sc.objects:
            if o.name.split(".")[0] in ("scandura", "podea", "covor", "pres", "traversa"): o.visible_glossy = False

    def frame(s, f, balls=None, say=None, h=.02):
        L, r = s.L, s.r; t = float(f % FINAL); v = say.get(f % FINAL) if say else None; cm = cam(t); qm, qb = mic(t), blup(t); ma = lambda l: lume_din(qm, brat_p(l, qm["kR"] if l > 0 else qm["kL"])[2])  # noqa: E731
        tin = dict(cam=A3(*cm[0]), mic=lume_din(qm, A3(0, -.95, 1.2)), blup=lume_din(qb, A3(0, -.95, 1.2)), scena=LOC[0] + A3(0, -.3, .75), scara=LOC[3] + A3(0, 0, .6), jos=M0 + A3(-.1, -1.5, .05), stanga=B1 + A3(-3.2, -1.0, 1.7), dreapta=B1 + A3(3.2, -1.0, 1.7), susB=B1 + A3(.1, -.2, 2.9), manaS=ma(-1), manaD=ma(1))
        for j, b, q, U in ((BLUP, s.b, qb, UITEB), (MIC, s.m, qm, UITEM)):
            c = chip(j, t); q.update(lid=c["lid"], happy=c["hap"], round=c["rnd"], open=c["op"], smile=c["sm"], brow=c["br"], tilt=c["tilt"], wide=c["w"]); q["lx"], q["lz"] = Z.privire(q, U, t, lambda n: tin[n]); p = s.poza_mica(q)
            if v and v[0] == j: vo, vw, vr, k = v[1]; p.open += (vo - p.open) * k; p.width += (vw - p.width) * k; p.round += (vr - p.round) * k; p.open, p.round = float(np.clip(p.open, 0, 1.6)), float(np.clip(p.round, 0, 1))
            if j == MIC and v and v[0] == j: k = v[1][3]; p.width *= 1 - .26 * k; p.open = p.open * (1 + .5 * k) + .08 * k; p.smile += (.60 - p.smile) * k  # „Vreau la baie!”: gura mică și rotunjită, de om care nu mai poate
            if j == MIC and C0[FUL] + ATINGE <= t < ZB: p.open = min(p.open, .52); p.gura_o = (1.0, .85, -.03)  # gura întreagă încape deasupra fularului
            if j == MIC:
                p.brate = 0.0; p.brat = [(l, brat_p(l, q["kR"] if l > 0 else q["kL"], .52), (.13, .14, .165), ()) for l in (-1, 1)]; p.lipire = .08; p.spr = 1.0 - .999 * ne((t - C0[CAC] - ATINGE + 2) / 2) * (t < ZB)
            fel = mic if j == MIC else blup; s.pune(b, f, lambda y, fel=fel: fel(y), p, h if j == MIC else h * 1.1)
            if j == MIC: pm = p
        for (i, pr), b in s.h.items():
            x = haina(i, pr, t); ob = s.ob(b)
            for o in ob: o.hide_render = x is None
            if x is None: b.root.animation_data_clear(); b.root.location = (0, 0, -60); continue
            vb = v[1] if v and v[0] in (i, TOATE) else None; c = fata_hainei(i, pr, x[4], t, vb); ochi = x[0] + x[1] @ A3(0, -.7, 1.15) * x[2]; tinta = tin["cam"] if vb or x[4] == "el" or t >= BAIE or (int(t // 36) + i) % 3 == 0 else tin["mic"]; d = x[1].T @ _n(tinta - ochi)
            p = s.B.Pose(open=float(np.clip(c["open"], 0, 1.5)), happy=c["happy"], lid=c["lid"], round=float(np.clip(c["round"], 0, 1)), smile=c["smile"], width=c["width"], brow=c["brow"], sz=x[3], look=(float(np.clip(.95 * d[0], -.5, .5)), float(np.clip(d[2], -.5, .45)))); p.maneci = (.34 + .26 * math.sin(2 * math.pi * t / 36 + i), .34 - .26 * math.sin(2 * math.pi * t / 36 + i)) if i == PUL else (.16 + .10 * math.sin(2 * math.pi * t / 36), .16 - .10 * math.sin(2 * math.pi * t / 36))
            if c["wide"]: p.lidL = p.lidR = -.30
            b.pose(p, h * (1.45 if x[4] != "rand" or coada(i, t)[0] < 2 else 1.9)); s.duce(b.root, lambda y, i=i, pr=pr, x=x: (haina(i, pr, y) or x)[:3], f)
        for i, b in s.p.items():
            x = purtat(i, t)
            for o in s.ob(b): o.hide_render = x is None
            if x is None: b.root.animation_data_clear(); b.root.location = (0, 0, -60); continue
            tr_ = t >= BAIE + 14; p = s.B.Pose(open=.1, happy=0.0 if tr_ else 1.0, sz=pm.sz, bend=pm.bend, air=pm.air, bulge=pm.bulge, look=(0.0, .1)); p.maneci = (qm["kL"], qm["kR"]); ke = 1.0 if t < C0[i] + ATINGE + 10 or i != PUL else 1.0
            if tr_: p.lidL = p.lidR = -.30
            b.pose(p, h * 1.35)

            def fel(y, i=i, x=x, ke=ke): e = purtat(i, y) or x; q = mic(y); q["x"], q["y"], q["z"] = lume_din(q, A3(0, 0, e[0])); q["k"] = KM * e[1] * ke; return q
            r_ = b.root; r_.rotation_mode = "ZYX"; r_.animation_data_clear()
            for d in ((-.25, .25, 0) if s.blur else (0,)):
                q = fel(f + d); r_.location = (q["x"], q["y"], q["z"]); r_.rotation_euler = (q["rx"], q["ry"], q["rz"]); r_.scale = (q["k"], q["k"], KM)
                if s.blur: [r_.keyframe_insert(y, frame=f + d) for y in ("location", "rotation_euler", "scale")]
        s.O.fulgi(r["fulgi"], t / 24); s.H.ninge(r, t, FINAL)
        for o in r["bec"]: x = .62 + .38 * math.sin(2 * math.pi * t / 36 + 1.57 * o["k"]); z = (.085 if o.location.z > 5 else .062) * (1 + .10 * x); o.scale = (z,) * 3
        for o in r["pendul"]: o.rotation_euler = (0, D(13) * math.sin(2 * math.pi * t / 36), 0)
        c = A3(0, -.6, 1.0); L.aim(s.key, tuple(c + A3(-3.4, -6.6, 3.8)), tuple(c)); L.aim(s.plin, tuple(c + A3(4.4, -5.8, 1.2)), tuple(c)); L.camera(s.sc, *cm, tuple(M0 + A3(0, 0, 1.0)), 7)
        if s.blur:
            k = s.sc.camera; k.animation_data_clear()
            for d in (-.25, .25, 0): x = cam(t + d); L.aim(k, x[0], x[1]); [k.keyframe_insert(y, frame=f + d) for y in ("location", "rotation_euler")]
        s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci", default=""); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--clar", action="store_true"); A_ = ap.parse_args()
    out = Path(A_.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A_.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A_.voci) / A_.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A_.w, A_.h, A_.spp, A_.dens, blur=not A_.clar)
    for f in frames(A_.cadre):
        p = out / f"{A_.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A_.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A_.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
