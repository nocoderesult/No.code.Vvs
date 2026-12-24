"""„Nu lăsa turnul să cadă!”: șapte culori una peste alta, în zăpadă. Turnul cade chiar din primul cadru, prietenii se înfig în zăpadă
până la ochi și râd. „Încă o dată!”: sar pe rând unul pe capul altuia și fiecare își spune culoarea. Apoi vine spre ei un fulg mare:
„Suflă!” Copilul suflă, vântul îl duce, turnul se leagănă. Când toți răsuflă ușurați, cu ochii închiși, fulgul se așază chiar în vârf:
îl vede numai copilul. „Hopa!” și turnul cade iar: ultimul cadru se leagă de primul.
19,5 s la 24 cadre/s, pe tact de 120 de bătăi pe minut (12 cadre). După fiecare „Suflă!” e o pauză, ca să apuce copilul să sufle.

  python turn.py cadre - DIR 0:468:24+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import warnings
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import trezi as Z  # noqa: E402
from amestec import NOU  # noqa: E402
from dans import cer_jos  # noqa: E402
from pat import ne, turtire  # noqa: E402
from tobogan import D, frames, spune, tr  # noqa: E402
from trezi import bump, lume_din, rot  # noqa: E402

FINAL = 468
NUME = ("mov", "albastru", "verde", "galben", "portocaliu", "rosu")  # curcubeul, de jos în sus (Blup, roz, e dedesubt)
K = (1.0, .57, .55, .53, .51, .49, .47)  # mărimile: Blup, apoi prietenii
AF = .27  # cât se lasă fiecare pe capul celui de dedesubt (din mărimea lui)
GROPI = ((-1.42, -1.30), (-2.00, -.20), (-1.74, 1.45), (1.74, 1.45), (2.06, -.20), (1.42, -1.30))  # unde cad: un curcubeu în jurul lui Blup; la fiecare i se văd ochii cât așteaptă
ADANC = .88  # cât intră în zăpadă: rămân afară ochii
INAINTE = 4  # cu câte cadre înainte de capăt se desface turnul: primul cadru îl prinde chiar când se rupe
RUPE = FINAL - INAINTE  # de aici încolo timpul se numără de la capăt (−4, −3, …)
PUF = (7, 9, 11, 13, 15, 17)  # cadrul în care cade fiecare în zăpadă
CACIULA, SCUTURA = 20, 28  # pe Blup îi cade zăpadă în cap; se scutură
ZBOR = (14, 15, 16, 16, 17, 18)  # cât ține săritura până în vârf
SUS = tuple(64 + 24 * i for i in range(6))  # 64 … 184: aterizează în vârf
SAR = tuple(a - z for a, z in zip(SUS, ZBOR))
CURC, URA, VINE, SUFLA, TIC, OH, LEAN = 203, 208, 220, (280, 340), 388, 430, 446  # curcubeul; bucuria; fulgul; cele două suflări; se așază; „Hopa!”; se apleacă
VOCI = ("culori", "amestec", "turn")
TOTI = 9
RITM = {("orange", "ro"): 1.12, ("orange", "en"): 1.06}  # cea mai lungă culoare: se termină înainte să aterizeze următorul
SAY = (("again", 0, 27), ("purple", 1, 66), ("blue", 2, 91), ("green", 3, 115), ("yellow", 4, 139), ("orange", 5, 163), ("red", 6, 187), ("rainbow", TOTI, 211), ("sufla1", 0, 235), ("sufla2", TOTI, 302), ("oops", 0, OH))
_NUL = np.zeros(3)


def la_ritm(k, tk):
    """Replica, spusă puțin mai repede acolo unde spune RITM: aceleași guri, pe timpii noi."""
    q = RITM.get((k, tk.get("lang")), 1.0)
    if q == 1: return tk
    n = max(2, round(len(tk["amp"]) / q)); return {**tk, "duration": tk["duration"] / q, "visemes": [{**x, "t": x["t"] / q} for x in tk["visemes"]], "amp": list(np.interp(np.linspace(0, len(tk["amp"]) - 1, n), range(len(tk["amp"])), tk["amp"]))}


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii). 0 = Blup, 1…6 = prietenii, 9 = toți odată."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, la_ritm(k, tracks[k]), f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


def tau(t): t = float(t) % FINAL; return t - FINAL if t >= RUPE else t


# ---------------------------------------------------------------- turnul: un lanț care se îndoaie
SMUC = (.020, .022, .024, -.026, -.036, -.040)  # cât îl smucește fiecare aterizare, dinspre partea din care vine
VANT = ((SUFLA[0], .112, 14, 32, 1.4), (SUFLA[1], -.200, 16, 26, 2.0))  # (cadrul, cât, cât ține, legănarea, cu cât rămâne în urmă fiecare)


def leg(t, j):
    """Cât se îndoaie turnul la încheietura j: legănatul lui, smuciturile, vântul, iar la urmă căderea. Valul urcă de jos în sus."""
    u = t - .9 * j; a = (.004 + .0022 * sum(ne((t - x) / 10) for x in SUS)) * math.sin(2 * math.pi * u / 48)
    for x0, k in zip(SUS, SMUC):
        if u > x0: a += k * math.exp(-(u - x0) / 15) * math.sin(2 * math.pi * (u - x0) / 27)
    for x0, k, d, per, lag in VANT:
        u = t - lag * j
        if u > x0: a += k * math.exp(-(u - x0) / d) * math.sin(2 * math.pi * (u - x0) / per)
    return a + (.100 * ((t - LEAN) / 18) ** 2.0 if t > LEAN else 0.0)


def turtit(j, t):
    """Cât e de turtit corpul j: povara celor de deasupra, valul fiecărei aterizări, bucuria, răsuflatul."""
    s = f = 1.0
    for m, a in enumerate(SUS):
        d = m + 1 - j  # câte corpuri sunt până la cel care aterizează
        if d > 0: s -= (.028 if j == 0 else .019) * ne((t - a + 1) / 4); f *= turtire(t - a - 1.2 * (d - 1), 5, .16 * .90 ** (d - 1) + (.06 if j == 0 else 0))
        elif d == 0: f *= turtire(t - a, 6, .26)
    x = t - URA - 1.5 * j
    if 0 <= x < 40: f *= 1 + .13 * math.exp(-x / 9) * math.sin(x * .62)  # „Ura!”: valul urcă
    f *= 1 - .045 * bump(t, TIC - 14 + 1.0 * (6 - j), TIC - 2, 5)  # răsuflă ușurați
    return s * f


def dezaxat(j, t):
    """Portocaliul nimerește strâmb: (cât e într-o parte, cât atârnă), apoi e tras la loc."""
    if j != 5 or t < SUS[4]: return (.26, 0.0) if j == 5 else (0.0, 0.0)
    x = t - SUS[4]; return .26 * (1 - ne((x - 8) / 6)), .34 * math.sin(math.pi * float(np.clip(x / 15, 0, 1))) ** 1.2 - .10 * bump(x, 14, 19, 3)


def lant(t):
    """Turnul la cadrul t: pentru fiecare corp (locul bazei, aplecarea, îndoirea, turtirea), apoi vârful și cât e de aplecat."""
    n = sum(t >= a for a in SUS); P = np.zeros(3); th = .35 * leg(t, 0); o = []
    for j in range(n + 1):
        dx, at = dezaxat(j, t); sz = turtit(j, t); d = leg(t, j + 1); bx = math.tan(d / 2) * 1.95 * sz / 1.6; rx = .012 * j; ry = th + at; q = dict(x=P[0] + dx, y=P[1], z=P[2], rx=rx, ry=ry, bx=bx, sz=sz); o.append(q)
        hz = 1.95 * K[j] * sz; h = hz - AF * K[min(j + 1, 6)]; P = np.array((q["x"], q["y"], q["z"])) + rot(dict(rx=rx, ry=ry, rz=0.0)) @ np.array((bx * K[j] * (h / hz) ** 1.6, 0.0, h)); th = ry + d
    return o, P, th


@lru_cache(None)
def ruptura():
    """Turnul în clipa în care se desface, cu viteza fiecăruia."""
    a, b = lant(RUPE - 1e-6)[0], lant(RUPE - 1.0)[0]; return [(np.array((p["x"], p["y"], p["z"])), np.array((p["x"] - q["x"], p["y"] - q["y"], p["z"] - q["z"])), p["ry"], p["sz"]) for p, q in zip(a, b)]


# ---------------------------------------------------------------- unde e fiecare
AVANT = ((-.12, -.02, .17), (-.10, -.05, .16), (-.09, .05, .15), (.03, .06, .12), (.04, -.03, .09), (.02, -.08, .06))  # încotro sare fiecare când se desface turnul
ROATA = (-.8, -1.0, -2 * math.pi, 2 * math.pi, 1.1, 2 * math.pi)  # cât se rotește în cădere, cu fața spre noi


def _q(j, **k):
    q = dict(NOU); q.update(k=K[j], pupil=1.10 if j else 1.06, brow=.5, smile=1.0, blush=.8 if j else 1.0, open=.30, armL=.35, armR=.35); q.update(k); return q


def corp(j, t):
    """Corpul j la cadrul t (0 = Blup, 1…6 = prietenii): locul, turtirea, brațele. Fața vine din „chip”."""
    t = tau(t)
    if j == 0:
        x = t + INAINTE; p, _, ry0, sz0 = ruptura()[0]; q = _q(0, **lant(t)[0][0])
        if x < 60: q["sz"] = q["sz"] * (1 + (sz0 - 1) * math.exp(-x / 2.0) * math.cos(x * .75) + .11 * math.exp(-x / 7) * math.sin(x * .72)) * turtire(t - CACIULA, 5, .15); q["ry"] += ry0 * math.exp(-x / 4) * math.cos(x * .5)
        s = bump(t, SCUTURA, SCUTURA + 9, 2); q["rz"] = D(17) * s * math.sin((t - SCUTURA) * 1.75); q["wob"] = .05 * s * math.sin((t - SCUTURA) * 1.75 + 1); q["wph"] = t * 1.2
    else:
        m = j - 1; hx, hy = GROPI[m]; jos = np.array((hx, hy, -ADANC * K[j])); l = -1 if hx < 0 else 1
        if t < PUF[m]:  # cade
            p0, v0, ry0, sz0 = ruptura()[j]; x, S = t + INAINTE, PUF[m] + INAINTE; v = .35 * v0 + np.array(AVANT[m]); a = 2 * (jos - p0 - v * S) / S ** 2; p = p0 + v * x + .5 * a * x * x; u = x / S; R = ROATA[m]
            q = _q(j, ry=ry0 * (1 - ne(u * 1.5)) + (R * ne((u - .08) / .84) if abs(R) > 6 else R * math.sin(math.pi * u)), sz=1 + (sz0 - 1) * math.exp(-x / 2) + .07 * math.sin(math.pi * min(1.0, x / 7)), air=.8 * ne(x / 3))
        elif t < SAR[m]:  # în zăpadă, până la ochi
            x = t - PUF[m]; r = bump(t, PUF[m] + 8, 45, 4); w = ne((t - SAR[m] + 16) / 4) * (1 - ne((t - SAR[m] + 4) / 3)); c = ne((t - SAR[m] + 4) / 3); p = jos.copy()
            p[2] += -.13 * K[j] * math.sin(math.pi * min(x, 5) / 5) + .035 * r * abs(math.sin(t * .8 + 1.3 * j)) + .075 * w - .05 * c; q = _q(j, sz=turtire(x, 5, .28) * (1 + .012 * math.sin(t * .26 + j)) - .20 * c, ry=D(8) * w * math.sin(t * 1.35), rz=D(7) * r * math.sin(t * .8 + 1.3 * j) - l * D(6))
        elif t < SUS[m]:  # sare pe turn: urcă pe lângă el, apoi vine deasupra
            u = (t - SAR[m]) / ZBOR[m]; _, T, th = lant(t); T = T + np.array((dezaxat(j, t)[0], 0, 0)); e = ne((u - .34) / .66); um = .68; zv = T[2] + .62; z0 = jos[2] - .05; z = z0 + (zv - z0) * (1 - (1 - u / um) ** 2) if u < um else zv - (zv - T[2]) * ((u - um) / (1 - um)) ** 2
            p = np.array((hx + (T[0] - hx) * e + l * (.34 if abs(hx) < 2 else .10) * math.sin(math.pi * min(1.0, u * 1.2)), hy + (T[1] - hy) * ne(u / .85), z)); g = 2 * math.pi * ne((u - .10) / .82)
            q = _q(j, sz=1 + .11 * math.exp(-max(0.0, t - SAR[m] - 1) / 5) - .20 * (1 - ne((t - SAR[m]) / 1.5)), ry=th * ne((u - .6) / .4) + (g if m == 2 else -g if m == 5 else -l * D(12) * math.sin(math.pi * u)), rz=(g if m == 1 else 0.0) - l * D(6) * (1 - u), rx=.012 * j * ne(u), air=.8 * ne(u * 6) * (1 - ne((u - .8) / .2)))
        else: p = None; q = _q(j, **lant(t)[0][j])
        if p is not None: q["x"], q["y"], q["z"] = p
    if t > VINE: q["rz"] += D(2.6) * frica(t) * math.sin(t * 2.3 + 1.7 * j)
    brate(j, t, q); return q


def frica(t):
    """Cât tremură toți, cât așteaptă să sufle copilul."""
    return max(bump(t, 246, SUFLA[0], 10), bump(t, SUFLA[0] + 24, SUFLA[1], 8))


def zbuciuma(j, t):
    """Cât dă din mâini, ca să nu cadă."""
    return max(bump(t, SUFLA[1] + 4, SUFLA[1] + 28, 4), ne((t - LEAN + 1) / 5), 1 - ne((t - 5) / 6) if t < 12 else 0.0, bump(t, SUS[4], SUS[4] + 13, 2) if j == 5 else 0.0)


def brate(j, t, q):
    """Brațele: echilibru în turn, sus de bucurie, moriște când se clatină."""
    m = j - 1; z = zbuciuma(j, t); a = .36 + .07 * math.sin(t * .19 + 1.9 * j) + (.46 * bump(t, 14, SUS[5] - 4, 8) if not j else 0.0); L, R = a, a  # Blup ține mâinile sus: cei din spate nu rămân ascunși după ele
    if j and t >= SUS[m] or not j and t > SUS[0]: L, R = a + float(np.clip(1.5 * q["ry"], -.3, .3)), a - float(np.clip(1.5 * q["ry"], -.3, .3))
    if j and PUF[m] <= t < SAR[m]: L = R = .55
    sus = max(bump(t, URA + 1.5 * j, 226, 3), (1.0 if SAR[m] <= t < SUS[m] else 1 - ne((t - SUS[m] - 5) / 5)) if j and t >= SAR[m] and t < SUS[m] + 12 else 0.0, .9 * bump(t, 30, 46, 4) if not j else 0.0, .75 * bump(t, SUFLA[0] + 12, SUFLA[0] + 17, 3))
    L, R = L + (1.0 - L) * sus, R + (1.0 - R) * sus; w = t * 1.15 + 2.1 * j
    q["armL"], q["armR"] = L + (.62 + .36 * math.sin(w) - L) * z, R + (.62 + .36 * math.sin(w + math.pi) - R) * z


# ---------------------------------------------------------------- fulgul
_A, _B = SUFLA
_FU = ((VINE - 3, (-3.3, -.6, 8.3)), (233, (-2.15, -.6, 7.05)), (253, (-1.74, -.6, 6.74)), (_A + 1, (-1.22, -.6, 6.30)), (_A + 6, (.5, -.4, 7.55)), (_A + 12, (3.6, .3, 8.6)), (_A + 16, (3.4, -.5, 8.1)), (_A + 28, (2.15, -.6, 6.9)), (_A + 42, (1.66, -.6, 6.58)), (_B + 1, (1.20, -.6, 6.30)), (_B + 6, (-.6, -.3, 7.7)), (_B + 13, (-3.9, .5, 9.2)))
_FD = ((TIC - 26, (.95, -.15, 9.2)), (TIC - 18, (-.42, -.15, 8.15)), (TIC - 10, (.36, -.12, 7.25)), (TIC - 4, (-.10, -.08, 6.72)), (TIC, (0, -.05, 0)))
_FUC, _FDC = ([tr(*((f, p[i]) for f, p in S)) for i in range(3)] for S in (_FU, _FD))
RF = 1.75  # mărimea fulgului


def varf(t):
    """Vârful capului roșului și cât e de aplecat."""
    q = corp(6, t); return lume_din(q, np.array((0, 0, 1.95))) + rot(q) @ np.array((q["bx"] * q["k"], 0, 0)), q["ry"] + q["bx"] * .8


def fulgul(t):
    """Fulgul mare la cadrul t: (locul, rotirea, mărimea) sau None cât nu se vede."""
    t = tau(t); w = 2 * math.pi * t / 96; plan = 1.0
    if t < 22:  # turnul cade, el își vede de drum
        x = t + INAINTE; p, th = varf(RUPE - 1e-6); return p + .23 * RF * np.array((math.sin(th), 0, math.cos(th))) + np.array((-.02 * x, -.02 * x, .10 * x + .012 * x * x)), (.25 * math.sin(x * .4), th - .10 * x, .3 * math.sin(x * .3)), RF
    if VINE - 3 <= t < _B + 13: p = np.array([c(t) for c in _FUC]); s = sum(ne((t - g) / 14) for g in SUFLA); return p + np.array((.16 * math.sin(t * .22), 0, .07 * math.sin(t * .37))), (.22 * math.sin(t * .21), w + 9.0 * s, .30 * math.sin(t * .17)), RF
    if TIC - 26 <= t < TIC + 1e-6:
        p = np.array([c(t) for c in _FDC]); e = ne((t - TIC + 10) / 10); T, th = varf(t); q = p.copy(); q[2] = T[2] + .23 * RF + (max(p[2], 6.35) - 6.35 if t < TIC - 4 else (6.72 - 6.35) * (TIC - t) / 4); q[0] = p[0] * (1 - e) + (p[0] + T[0]) * e; plan = 1 - e
        return q, (.35 * plan * math.sin(t * .30), (w - 2 * math.pi * TIC / 96) * plan + th * e, .5 * plan * math.sin(t * .23)), RF
    if t > TIC: T, th = varf(t); b = .05 * math.exp(-(t - TIC) / 5) * math.sin((t - TIC) * .9); return T + .23 * RF * np.array((math.sin(th), 0, math.cos(th))) + np.array((0, -.05, b)), (0.0, th + b, 0.0), RF
    return None


# ---------------------------------------------------------------- camera
_CAM = ((-26, (0, -7.35, 1.70), (0, 0, 1.94)), (-20, (0, -7.8, 1.90), (0, 0, 2.12)), (-8, (0, -12.4, 3.60), (0, 0, 3.22)), (0, (0, -13.3, 3.90), (0, 0, 3.46)), (9, (0, -12.4, 3.68), (0, 0, 3.08)), (21, (0, -11.05, 3.32), (0, 0, 2.45)), (60, (0, -10.95, 3.30), (0, 0, 2.43)),  # cade; se apropie de Blup
        (112, (0, -11.0, 3.30), (0, 0, 2.44)), (136, (0, -11.2, 3.36), (0, 0, 2.49)), (160, (0, -11.5, 3.42), (0, 0, 2.56)), (186, (0, -11.9, 3.48), (0, 0, 2.68)), (214, (0, -11.9, 3.40), (0, 0, 2.68)),  # se dă înapoi cât crește turnul; curcubeul
        (_A - 40, (.75, -10.5, 1.02), (-.06, 0, 2.84)), (_A - 1, (.80, -10.0, .95), (-.06, 0, 2.86)), (_A + 9, (.45, -11.6, 1.55), (0, 0, 2.92)), (_A + 18, (0, -11.5, 1.60), (0, 0, 2.84)),  # de jos: turnul uriaș, fulgul pe cerul curat; tresare la suflare
        (_A + 32, (-.75, -10.4, 1.02), (.06, 0, 2.85)), (_B - 1, (-.80, -9.8, .95), (.06, 0, 2.87)), (_B + 10, (-.35, -12.4, 1.90), (0, 0, 2.96)), (_B + 27, (0, -12.0, 2.30), (0, 0, 2.86)),
        (TIC - 5, (0, -7.0, 4.20), (0, 0, 5.20)), (TIC + 11, (0, -6.75, 4.20), (0, 0, 5.25)), (OH - 3, (0, -7.4, 1.76), (0, 0, 1.93)), (FINAL - 26, (0, -7.35, 1.70), (0, 0, 1.94)))  # aproape, sus: fulgul se așază; apoi coboară pe turn odată cu ochii care se deschid, până la Blup
_CT = [tr(*((f, (a if w == 0 else b)[i]) for f, a, b in _CAM)) for w in (0, 1) for i in range(3)]


def cam(t):
    """Se apropie când cad toți în zăpadă, se dă înapoi cât crește turnul, tresare la fiecare căzătură."""
    g = tau(t); g = g - FINAL if g > LEAN else g; c = np.array([k(g) for k in _CT]); s = 0.0
    for a, k in (*((x, .045) for x in PUF), *((x, .030 + .006 * i) for i, x in enumerate(SUS))):
        if 0 <= g - a < 16: s += k * math.exp(-(g - a) / 3.0) * math.cos((g - a) * 1.5)
    c += np.array((.05 * math.sin(4 * math.pi * g / FINAL), 0, .02 * math.sin(6 * math.pi * g / FINAL), .02 * math.sin(4 * math.pi * g / FINAL), 0, 0)); c[2] += s; c[5] += s; return tuple(c[:3]), tuple(c[3:]), 40


# ---------------------------------------------------------------- fețele
def uite(j):
    """Încotro se uită corpul j."""
    m = j - 1; o = [(-9, "sus"), (15, "jos_st"), (20, "sus"), (25, "cam"), (46, "urm")] if not j else [(-9, "cam"), (PUF[m] + 4, "blup"), (46, "urm"), (SAR[m] - 15, "varf"), (SUS[m] - 3, "cam"), (SUS[m] + 20, "urm")]
    if not j: o += [(a + d, n) for a in SUS[1:] for d, n in ((-4, "cam"), (8, "urm"))]
    o = [x for x in o if x[0] < 200] + [(200, "cam"), (VINE + 2 + .8 * (6 - j), "fulg"), (231 if not j else 243, "cam"), (SUFLA[0] + 2, "fulg"), (SUFLA[0] + 12, "cam"), (SUFLA[0] + 18, "fulg"), (299 if not j else 301 + .7 * (6 - j), "cam"), (SUFLA[1] + 2, "fulg"), (SUFLA[1] + 10, "cam"), (domino(j) + 1, "varf"), (OH - 3 + .5 * (6 - j), "cam")]
    return tuple(sorted(o))


def domino(j): return TIC + 12 + 4 * (6 - j)  # își dau seama pe rând, de sus în jos, pe trioletele muzicii; până atunci (½ s) știe doar copilul


UITE = [uite(j) for j in range(7)]
CLIP = ((40, 58, 82, 128, 176, 196, 232, 264, 328), (44, 100, 150, 198, 250), (36, 70, 124, 172, 234, 267, 330), (52, 92, 148, 204, 257), (30, 76, 118, 170, 236, 326), (42, 98, 142, 200, 246, 270), (56, 108, 156, 206, 231, 261, 332))  # clipitul obișnuit al fiecăruia


def chip(j, t, q):
    """Fața corpului j la cadrul t."""
    t = tau(t); m = j - 1; w = lid = hap = rnd = 0.0; op, sm, br, tilt = .28, 1.0, .5, 0.0
    for c in CLIP[j]: lid = max(lid, float(np.clip(1.5 - abs(t - c - 2) / 1.4, 0, 1)))
    if j == 0:
        if t < 26: k = 1 - ne((t - 16) / 5); w = .8 * k; op = .28 + .30 * k; rnd = .8 * k; br = .5 + .5 * k; lid = max(lid * (1 - k), bump(t, CACIULA, 23, 1.5))
        s = bump(t, SCUTURA, SCUTURA + 8, 2); hap = s
    else:
        if t < PUF[m]: w = 1.0; op = .95; rnd = .25; br = 1.0  # cade: țipă de râs
        elif t < SAR[m]: x = t - PUF[m]; hap = bump(t, PUF[m] + 6, 27 + 2.5 * ((j * 2) % 5), 3); lid = max(lid * (1 - hap), 1 - ne((x - 4) / 3) if x < 8 else 0.0); op = .45 * hap; w = .25 * ne((t - SAR[m] + 14) / 4); br = .5 + .4 * w * 4
        elif t < SUS[m]: u = (t - SAR[m]) / ZBOR[m]; op = .85; hap = bump(u, .25, .75, .12) if j in (1, 4) else 0.0; br = .9; lid = 0.0
        else: x = t - SUS[m]; lid = max(lid if x > 24 else 0.0, bump(x, .5, 4, 1.5)); op = .28 + .40 * math.exp(-x / 12)
    if t >= SUS[0]:  # povara: cine e dedesubt strânge din ochi la fiecare aterizare
        for i, a in enumerate(SUS):
            if i > m and a <= t < a + 14:
                y = t - a - 1.2 * (i - m - 1); g = bump(y, 0, 6, 2)
                if (i + j) % 2: hap = max(hap, g); lid *= 1 - g
                else: lid = max(lid, g)
    if j == 5: e = bump(t, SUS[4] + 3, SUS[4] + 12, 2); w = max(w, e); lid *= 1 - e; rnd = max(rnd, .7 * e); br += .5 * e
    if t >= 200:
        u = bump(t, URA + 1.5 * j, 223, 3); hap = max(hap, u); op = max(op, .75 * u); br += .4 * u; lid *= 1 - u
        for a, b in ((VINE + 3 + .8 * (6 - j), SUFLA[0] - 1), (SUFLA[0] + 19, SUFLA[1] - 1)): f = bump(t, a, b, 4); rnd = max(rnd, .85 * f); op = op * (1 - f) + .20 * f; br += .45 * f; w = max(w, .35 * f); sm -= .5 * f; lid *= 1 - .7 * f
        for a in SUFLA: f = bump(t, a + 1, a + 9, 1.6); lid, hap = (lid, max(hap, f)) if j in (0, 3) else (max(lid, f), hap); sm = max(sm, f); rnd *= 1 - f; op = op * (1 - f) + .22 * f; w *= 1 - f; br = max(br, .95 * bump(t, a + 1, a + 16, 3))
        v = bump(t, SUFLA[0] + 11, SUFLA[0] + 17, 3); op = max(op, .62 * v); hap = max(hap, v if j in (0, 2, 4, 6) else 0.0)
        z = bump(t, SUFLA[1] + 7, SUFLA[1] + 30, 3); w = max(w, z); rnd = max(rnd, .75 * z); op = op * (1 - z) + .52 * z; br += .6 * z; tilt += .35 * z; lid *= 1 - z
        r = bump(t, TIC - 15 + .8 * (6 - j), domino(j), 3); lid = max(lid, r); op = op * (1 - r) + .10 * r; w *= 1 - r; sm = max(sm, r); rnd *= 1 - r; br = br * (1 - r) + .35 * r
        o = ne((t - domino(j)) / 2.5); lid *= 1 - o; w = max(w, .75 * o); rnd = max(rnd, .8 * o); op = op * (1 - o) + .18 * o; br += .5 * o; tilt += .3 * o; hap *= 1 - o
        c = ne((t - LEAN) / 8); op = op * (1 - c) + .80 * c; rnd = rnd * (1 - c) + .30 * c; w = max(w, c); br += .15 * c
    q.update(open=op, smile=float(np.clip(sm, 0, 1)), round=float(np.clip(rnd, 0, 1)), lid=float(np.clip(lid, 0, 1)), happy=float(np.clip(hap, 0, 1)), wide=float(np.clip(w * (1 - lid), 0, 1)), iris=1 - .14 * w, brow=float(np.clip(br, 0, 1.15)), tilt=tilt)
    if j == 0: q["lidlow"] = .16 * ne((t - SUS[2]) / 20) * (1 - ne((t - LEAN) / 6)) * (t > 0); q["blush"] = 1.0 + .35 * ne((t - SUS[1]) / 40) * (t > 0)


def curcubeul(t):
    """Turnul e gata: pe cer se desenează curcubeul (cât s-a desenat, cât de tare se vede). Se stinge odată cu turnul."""
    return ne((t - CURC) / 20), 1 - ne((t - LEAN - 2) / 13) if t > CURC else 0.0


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def shots(): return [dict(n="turn", a=0, b=FINAL)]


# ---------------------------------------------------------------- zăpada care țâșnește
def _stropi(seed=4):
    """Bulgărașii: (cadrul, de unde, viteza pe cadru, raza)."""
    g = np.random.default_rng(seed); o = []

    def jet(t, p, n, r0, vr, vz, afara, raza=(.028, .085)):
        for i in range(n): a = 2 * math.pi * (i * .618034 % 1) + g.uniform(-.15, .15); d = np.array((math.cos(a), math.sin(a))); v = d * g.uniform(*vr) + np.array(afara) * g.uniform(.2, 1.0); o.append((t + g.uniform(0, 1.2), (p[0] + r0 * d[0], p[1] + r0 * d[1], p[2]), (v[0], v[1], g.uniform(*vz)), g.uniform(*raza)))
    for m, (x, y) in enumerate(GROPI):
        n = np.hypot(x, y); af = (.05 * x / n, .05 * y / n - .01); jet(PUF[m], (x, y, .05), 24, .50, (.02, .085), (.10, .26), af); jet(SAR[m] + 1, (x, y, .05), 13, .42, (.015, .06), (.09, .20), af); jet(SAR[m] + 1.5, (x, y, .9), 6, .20, (.03, .07), (.02, .10), af, (.05, .10))
    jet(SCUTURA + 1, (0, 0, 1.95), 13, .42, (.06, .13), (.05, .16), (0, .05), (.05, .11)); jet(SCUTURA + 4, (0, 0, 1.9), 9, .42, (.06, .13), (.03, .12), (0, .05), (.04, .09)); return o


GR = -.0185  # căderea, pe cadru²


def strop(d, t):
    t0, p, v, r = d; x = tau(t) - t0
    if x < 0 or x > 40: return None
    z = p[2] + v[2] * x + .5 * GR * x * x
    return None if z < -.02 and x > 2 else (np.array((p[0] + v[0] * x, p[1] + v[1] * x, z)), r)


def pe_ecran(X, c): d = np.asarray(c[1], float) - c[0]; d /= np.linalg.norm(d); dr = np.cross(d, (0, 0, 1.0)); dr /= np.linalg.norm(dr); v = np.asarray(X, float) - c[0]; a = v @ d; return v @ dr / a, v @ np.cross(dr, d) / a, a


def pe_fata(d, F_):
    """Trece bulgărașul prin fața cuiva? (alb pe față, ar părea un dinte sau o pată)"""
    for t in range(int(math.ceil(d[0] + 4)), int(d[0] + 40)):
        x = strop(d, t)
        if x is None: continue
        a, b, z = pe_ecran(x[0], cam(t))
        if any(z < zf + .3 and ((a - fa) / (.70 * k / zf)) ** 2 + ((b - fb) / (.62 * k / zf)) ** 2 < 1 for fa, fb, zf, k in F_[t]): return True
    return False


def _alege():
    F_ = {}
    for t in range(0, 230):
        c = cam(t); F_[t] = [(*pe_ecran(lume_din(q, np.array((0, -.95, 1.10))), c), q["k"]) for q in (corp(j, t) for j in range(7))]
    return [d for d in _stropi() if not pe_fata(d, F_)]


STROPI = _alege()


def curbe():
    """Vântul copilului: trei dâre care urcă pe lângă turn și îl trec pe deasupra. Doar prima face o buclă; trei bucle una peste alta
    arătau ca un nod."""
    from livada import neted
    sus = ((-1.25, -.9, 6.60), (-.20, -.9, 7.20), (.80, -.9, 7.30), (1.20, -.9, 6.92), (.86, -.9, 6.62), (.56, -.9, 6.98), (1.05, -.9, 7.42), (2.1, -.6, 7.50), (3.8, 0, 7.7))
    drept = lambda d: ((-1.35, -.9, 6.45 + d), (-.30, -.9, 7.02 + d), (1.0, -.9, 7.22 + d), (2.3, -.6, 7.15 + d), (3.9, 0, 6.9 + d))  # noqa: E731
    o = []
    for g, l in zip(SUFLA, (1, -1)):
        for dx, dt, r, v in ((0.0, 0.0, .090, sus), (.42, 2.2, .062, drept(.62)), (-.42, 3.4, .052, drept(-.10))):
            P = [(-1.45 + .3 * dx, -3.5, -.5), (-2.15 + dx * .6, -2.6, 1.5), (-1.70 + dx * .5, -1.8, 3.5), (-2.00 + dx * .35, -1.1, 5.3), *v]; o.append((g - 2 + dt, np.array(neted([(l * x, y, z) for x, y, z in P], 9)), r))
    return o


def pulbere():
    """Zăpada fină luată de vânt: (cadrul, curba, pe unde pe lângă ea, raza, cât de repede)."""
    g = np.random.default_rng(21); C = curbe(); return [(C[3 * n][0] + g.uniform(0, 7), C[3 * n][1], np.array((g.uniform(-.34, .34), g.uniform(-.5, .1), g.uniform(-.10, .34))), g.uniform(.022, .060), g.uniform(12.5, 17)) for n in range(2) for _ in range(34)]


def fir(d, t):
    t0, P, e, r, dur = d; u = (t - t0) / dur
    if not 0 < u < 1: return None
    x = u * (len(P) - 1); i = min(int(x), len(P) - 2); return P[i] + (P[i + 1] - P[i]) * (x - i) + e * (.5 + .5 * u), r * min(1.0, 6 * u, 5 * (1 - u)) + 1e-3


# ---------------------------------------------------------------- scena
def lin(nume, f, d, grade):
    """Oprește o neclaritate de mișcare ruptă: la primul sau la ultimul cadru, un drum care nu se leagă sare la celălalt capăt al filmului
    și obiectul se vede ca o elice (docs/GRESELI.md, 2.94)."""
    assert d < 1.6 and grade < 80, f"cadrul {f}: „{nume}” sare {d:.2f} unități și {grade:.0f} grade într-un sfert de cadru (docs/GRESELI.md, 2.94)"


def lasat(k):
    """Poalele jeleului se lasă moale peste capul celui de dedesubt."""
    def f(v): u = np.clip(1 - v[:, 2] / .80, 0, 1); d = k * u * u * (3 - 2 * u) * np.clip(v[:, 0] ** 2 + v[:, 1] ** 2, 0, 1.1); return np.stack([v[:, 0], v[:, 1], v[:, 2] - d], 1)
    return f


class Scene(Z.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import blup as B
        import bpy
        import iarna as I
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.I, s.bpy, s.M, s.V = B, L, I, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = I.construieste(sc, dens); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22; jos = (0, 0, -60)
        s.b = B.Blup(c); s.b.colour("roz"); s.toti = [s.b]
        for i, n in enumerate(NUME): b = B.Blup(c, f"mic{i}"); b.colour(n); s.toti.append(b)
        s.ai = [o for b in s.toti for o in (*b.parts.values(), *b.eyes)]; s.key = L.key(sc, c, s.ai, 520); s.key.data.size = 5.0; s.plin = L.key(sc, c, s.ai, 230); s.plin.data.size = 5.5; s.plin.data.color = (1.0, .84, .62)
        zap = I.zapada("zapada_b"); bob = L.ball_mesh("bobita", 1, zap, 14); s.st = [(L.obj(c, "strop", bob, jos), d) for d in STROPI]; s.fir = [(L.obj(c, "fir", bob, jos), d) for d in pulbere()]
        s.cap = [L.obj(c, "caciula", L.cloud("caciula", [(0, 0, .02, .40), (.34, -.02, -.06, .27), (-.34, -.02, -.05, .26), (.04, -.29, -.07, .23), (.18, .22, -.02, .28), (-.20, .20, 0, .28), (.07, 0, .28, .25)], zap, .04), jos) for _ in range(7)]
        mp = I.zapada("zapada_puf", (.80, .83, .88), .16, 0); puf = [L.cloud(f"puf{i}", b, mp, .07) for i, b in enumerate(([(0, 0, 0, .62), (.62, 0, .10, .42), (-.58, .05, .04, .46), (.12, -.1, .55, .46), (-.30, 0, .40, .36), (1.0, 0, -.06, .26)], [(0, 0, .05, .58), (.55, 0, .30, .44), (-.60, 0, 0, .42), (0, .1, .58, .38), (-.95, 0, -.05, .26)], [(0, 0, 0, .66), (.58, .1, .16, .40), (-.50, -.1, .28, .44), (.20, 0, .58, .34)]))]; g = np.random.default_rng(9); s.puf = [(L.obj(c, "puf", puf[(i + m) % 3], jos), m, 2 * math.pi * i / 10 + g.uniform(-.2, .2), g.uniform(.17, .33), g.uniform(0, 1)) for m in range(6) for i in range(10)]
        # gropile: un guler de zăpadă și fundul albastru, care se vede cât e goală
        fund = I.zapada("groapa", (.20, .34, .78), .02, 0); a = np.linspace(0, 2 * math.pi, 12, endpoint=False); gul = [L.cloud(f"guler{i}", [(.60 * math.cos(q), .60 * math.sin(q), .015 + .035 * math.sin(3 * q + i), .115 + .035 * math.sin(5 * q + 2 * i)) for q in a], zap, .035) for i in range(3)]; n = 40; disc = L.mesh("fund", [(0, 0, 0)] + [(.60 * math.cos(2 * math.pi * i / n), .60 * math.sin(2 * math.pi * i / n), 0) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], fund)
        for m, (x, y) in enumerate(GROPI): k = K[m + 1] / .54; L.obj(c, "guler", gul[m % 3], (x, y, 0), (0, 0, 1.1 * m), k); L.obj(c, "fund", disc, (x, y, .030), (0, 0, 0), k)
        # vântul: dâre albe cu margine albastră, ca fulgul
        s.vant = []
        for t0, P, r in curbe():
            o = []
            for nm, plus in (("fulg_mare", 0.0), ("fulg_margine", .022)): me = bpy.data.meshes.new("vant"); me.materials.append(bpy.data.materials[nm]); q = bpy.data.objects.new("vant", me); c.objects.link(q); q.visible_shadow = False; o.append((q, plus))
            s.vant.append((t0, P, r, o))
        for o in sc.objects:
            if o.name.split(".")[0] in ("sol", "deal", "munte", "guler", "fund"): o.visible_glossy = False
        cer_jos(sc, (.40, .44, .72))

    def pune(s, b, f, fel, p, h):
        """Ca în „pat”, dar unghiurile se iau de lângă cele de acum: o tumbă întreagă nu se vede ca o elice la trecerea dintre mișcări."""
        b.pose(p, h); r = b.root; r.rotation_mode = "ZYX"; r.animation_data_clear(); q0 = fel(f); a0 = (q0["rx"], q0["ry"], q0["rz"])
        for d in ((-.25, .25, 0) if s.blur else (0,)):
            k = fel(f + d) if d else q0; lin(b.root.name, f, math.dist([k[i] for i in "xyz"], [q0[i] for i in "xyz"]), max(abs(math.degrees((k[i] - q0[i] + math.pi) % (2 * math.pi) - math.pi)) for i in ("rx", "ry", "rz"))); r.location = (k["x"], k["y"], k["z"]); r.rotation_euler = tuple(a - 2 * math.pi * round((a - b_) / (2 * math.pi)) for a, b_ in zip((k["rx"], k["ry"], k["rz"]), a0)); r.scale = (k["k"],) * 3
            if s.blur: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]

    def duce(s, o, fel, f):
        """Mută un obiect cu tot cu neclaritatea de mișcare; „fel” dă (locul, matricea rotirii, mărimea). Drumul trebuie să fie întreg și cu un
        sfert de cadru înainte de 0 și după capătul filmului."""
        from mathutils import Matrix
        o.animation_data_clear(); o.rotation_mode = "QUATERNION"; p0, R0, k0 = fel(f); q0 = Matrix(np.asarray(R0).tolist()).to_quaternion()
        for d in ((-.25, .25, 0) if s.blur else (0,)):
            p, R, k = fel(f + d) if d else (p0, R0, k0); q = Matrix(np.asarray(R).tolist()).to_quaternion(); q = q if q.dot(q0) >= 0 else -q; lin(o.name, f, math.dist(tuple(p), tuple(p0)), math.degrees(2 * math.acos(min(1.0, abs(q.dot(q0)))))); o.location, o.rotation_quaternion, o.scale = tuple(p), q, k if hasattr(k, "__len__") else (k,) * 3
            if s.blur: [o.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_quaternion")]

    def dara(s, t):
        """Dârele de vânt: fereastra care aleargă pe curbă, subțiată la capete."""
        for t0, P, r, obs in s.vant:
            u = (t - t0) / 13; n = len(P); a, b = (u - .50) * n, u * n; i0, i1 = int(max(0, math.floor(a))), int(min(n, math.ceil(b)))
            for o, plus in obs:
                o.hide_render = i1 - i0 < 5
                if o.hide_render: continue
                Q = P[i0:i1]; k = len(Q); x = np.arange(i0, i1); w = np.clip(np.minimum(((x - a) / (.40 * n)) ** 1.3, (b - x) / (.05 * n)), 0, 1); rr = (r + plus) * np.sqrt(w) + 1e-4; T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N0 = np.cross(T, np.array((0, 1.0, .05))); N0 /= np.linalg.norm(N0, axis=1)[:, None]; B0 = np.cross(T, N0); an = np.linspace(0, 2 * math.pi, 9, endpoint=False)
                V = Q[:, None] + rr[:, None, None] * (np.cos(an)[None, :, None] * N0[:, None] + np.sin(an)[None, :, None] * B0[:, None]) + (np.array((0, .05, 0)) if plus else 0); s.B.set_mesh(o.data, V.reshape(-1, 3), s.B.grid_faces(k, 9, True))

    def frame(s, f, balls=None, say=None, h=.02):
        L, r = s.L, s.r; t = float(f % FINAL); ta = tau(t); v = say.get(f % FINAL) if say else None; cm = cam(t); Q = [corp(j, t) for j in range(7)]; T = lant(ta)[1]; fu = fulgul(t)
        m = next((i for i, a in enumerate(SUS) if ta < a + 7), 5); u = Q[m + 1]; tin = dict(cam=np.array(cm[0]), sus=np.array((.8, -2.6, 5.6)), jos_st=np.array((-2.4, -3.0, .4)), blup=np.array((0, -.95, 1.3)), urm=np.array((u["x"], u["y"] - .4, u["z"] + .8 * u["k"])), varf=T + np.array((0, -.3, .6)), fulg=fu[0] if fu else np.array(cm[0]))
        if ta > TIC: tin["varf"] = varf(ta)[0] + np.array((0, -.6, .5))
        for j, (b, q) in enumerate(zip(s.toti, Q)):
            chip(j, t, q); q["lx"], q["lz"] = Z.privire(q, UITE[j], ta, lambda n: tin[n]); p = s.poza_mica(q)
            if v and v[0] in (j, TOTI): vo, vw, vr, k = v[1]; p.open += (vo - p.open) * k; p.width += (vw - p.width) * k; p.round += (vr - p.round) * k; p.open, p.round = float(np.clip(p.open, 0, 1.6)), float(np.clip(p.round, 0, 1))
            if j: x = ta - SUS[j - 1]; p.post = lasat(.17 * ne((x + 2) / 3)) if x > -2 else None
            s.pune(b, f, lambda y, j=j: corp(j, y), p, h if j == 0 else max(h * 1.6, .032))
            # căciula de zăpadă: cade după fiecare „puf” și zboară când sare
            a, z = (CACIULA, SCUTURA + 2) if j == 0 else (PUF[j - 1] + 4 + j % 3, SAR[j - 1] + 1); e = ne((ta - a) / 2) * (ta < z); o = s.cap[j]; o.hide_render = e < .02
            if not o.hide_render: kk = (.86 if j == 0 else .74) * q["k"] * (.55 + .45 * e); o.location = tuple(lume_din(q, np.array((0, .03, 1.90 + 1.1 * (1 - e))))); o.rotation_mode = "ZYX"; o.rotation_euler = (q["rx"], q["ry"], q["rz"] + j); o.scale = (kk, kk, kk * (.9 if j else .8))
        for o, d in s.st:
            x = strop(d, t); o.hide_render = x is None
            if x is not None: s.misca(o, lambda y, d=d, x=x: (lambda a: dict(location=tuple(a[0]), scale=(a[1],) * 3))(strop(d, y) or x), f)
        for o, d in s.fir:
            x = fir(d, ta); o.hide_render = x is None
            if x is not None: s.misca(o, lambda y, d=d, x=x: (lambda a: dict(location=tuple(a[0]), scale=(a[1],) * 3))(fir(d, tau(y)) or x), f)
        for o, m, a, ra, fz in s.puf:
            x = ta - PUF[m] + .5; o.hide_render = not 0 < x < 11
            if not o.hide_render: e = 1 - math.exp(-x / 2.2); k = ra * min(1.0, x / 1.5) * (1 - ne((x - 4 - 2 * fz) / 5)); g = GROPI[m]; o.location = (g[0] + (.40 + .55 * e) * math.cos(a), g[1] + (.40 + .55 * e) * math.sin(a), .10 + .30 * e * (.6 + .6 * fz)); o.scale = (max(k, 1e-3),) * 3; o.rotation_euler = (0, .5 * math.sin(3 * a), a)
        if fu is None: r["fulg"].animation_data_clear(); r["fulg"].location = (0, 0, -60)
        else: s.misca(r["fulg"], lambda y: (lambda a: dict(location=tuple(a[0]), rotation_euler=a[1], scale=(a[2],) * 3))(fulgul(y) or fu), f, ("location", "rotation_euler", "scale"))
        o, rev, put = r["curcubeu"]; a, b = curcubeul(ta); o.hide_render = b < .01; rev.default_value, put.default_value = a, b; s.dara(ta); s.I.sclipeste(r["sclipici"], t, FINAL)
        c = np.array((.4 * T[0], 0, 1.0 + .34 * T[2])); L.aim(s.key, tuple(c + np.array((-4.2, -7.0, 4.2))), tuple(c)); L.aim(s.plin, tuple(c + np.array((5.4, -6.6, .8))), tuple(c)); L.camera(s.sc, *cm, (0, -.6, 2.0), 5.6)
        if s.blur:  # și camera are neclaritatea ei: coborârea pe turn ar fi sacadată fără ea
            k = s.sc.camera; k.animation_data_clear()
            for d in (-.25, .25, 0): x = cam(t + d); L.aim(k, x[0], x[1]); [k.keyframe_insert(y, frame=f + d) for y in ("location", "rotation_euler")]
        s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); ap.add_argument("--fin", type=float, default=.02); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
