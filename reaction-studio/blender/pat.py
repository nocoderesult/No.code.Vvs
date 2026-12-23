"""„Câți sunt în pat?”: e noapte, dar Blup sare în pat. La fiecare săritură mai iese unul mic de sub pilotă și Blup numără: unu,
doi… zece. Când sunt toți în aer, se deschide ușa: lumină din hol, umbra unui părinte cu mâinile în șold. Toți dispar sub
pilotă și se prefac că dorm. Ușa se închide, un ochi se deschide, chicotit… și de la capăt. Al unsprezecelea doarme
de-adevăratelea, în sertarul noptierei. 16 s la 24 cadre/s, pe tact de 120 bătăi (12 cadre); ultimul cadru se leagă de primul.

  python pat.py cadre - DIR 0:384:20+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
import amestec as R  # noqa: E402
from amestec import NOU  # noqa: E402
from tobogan import FPS, D, frames, spune, tr  # noqa: E402

FINAL = 384
VOCI = ("numere",)
LA = tuple(12 + 24 * i for i in range(10))  # cadrul în care aterizează Blup și se spune numărul 1…10
SAY = tuple((str(i + 1), f - 1) for i, f in enumerate(LA))
SUS = LA[-1] + 6  # 234: saltul cel mare, toți odată
LUM, STOP, CONT = 246, 247, 263  # se deschide ușa; toți înțepenesc în aer; cad
CADE = 272  # aterizează pe saltea
TRAGE = (274, 285)  # pilota se trage peste ei
UMBRA, PLEACA, INCHIS = 253, 322, 338  # vine umbra, pleacă, ușa e închisă
OCHI, CHIC, SAR = 345, 354, 378  # un ochi; chicotit; sare iar
RESP = 30  # cadre pe o respirație, cât se preface că doarme (expiră în a doua jumătate)
ZM, ZP, ZB = 1.15, 1.28, 1.69  # fața saltelei, a pilotei, a pernei din mijloc
CAM = ((0, -10.4, 5.3), (0, .5, 2.35), 38)
CASA = (0.0, 1.58)  # locul lui Blup cel mare
K0 = .88
MARE = (0.0, 1.60, 2.98)  # unde înțepenește Blup cel mare
# cei mici, în ordinea în care ies. c: culoarea; S: ascunzișul; E: pe unde iese; H: unde sare; Z: unde înțepenește în aer;
# d: decalajul săriturii; h: înălțimea ei; k: mărimea; f: tumba (x = peste cap, z = piruetă)
MICI = (dict(c=(.90, .012, .018), S=(-1.2, .05), E=(-1.38, .98, .95), H=(-1.42, .36), Z=(-1.52, .90, 3.62), d=1.0, h=1.0, k=.43, f=""),
        dict(c=(1.0, .20, .008), S=(1.2, .05), E=(1.38, .98, .95), H=(1.42, .34), Z=(1.52, .90, 3.70), d=-1.0, h=1.1, k=.44, f="x"),
        dict(c=(1.0, .60, .008), S=(0, .05), E=(-.98, .98, .95), H=(-.60, -.52), Z=(-1.78, .50, 2.66), d=0.0, h=.85, k=.455, f=""),
        dict(c=(.30, .78, .02), S=(0, -.88), E=(1.0, .98, .95), H=(.62, -.50), Z=(1.78, .50, 2.60), d=1.5, h=.90, k=.43, f="z"),
        dict(c=(.005, .50, .30), S=(1.2, -.88), E=(2.36, -.70, .50), H=(1.48, -.74), Z=(1.44, 0, 1.78), d=-.5, h=.95, k=.445, f=""),
        dict(c=(.01, .50, .86), S=(-1.2, -.88), E=(-2.36, -.72, .50), H=(-1.50, -.76), Z=(-1.44, 0, 1.82), d=.5, h=.9, k=.435, f="x"),
        dict(c=(.004, .11, .74), S=(-1.2, -1.75), E=(-2.36, -1.62, .50), H=(-.92, -1.58), Z=(-.54, -.20, 2.02), d=1.2, h=.80, k=.44, f="z"),
        dict(c=(.32, .05, .84), S=(1.2, -1.75), E=(2.36, -1.62, .50), H=(.94, -1.56), Z=(.54, -.20, 1.94), d=-.8, h=.85, k=.43, f="x"),
        dict(c=(.92, .84, .74), S=(0, -1.75), E=(0, -2.62, .72), H=(0, -1.9), Z=(0, -1.70, 1.74), d=0.0, h=1.0, k=.455, f="x"))
SOMN = dict(c=(1.0, .27, .44), k=.36, x=-2.62, y=1.36, z=.74)  # al unsprezecelea, în sertar

ne = lambda x: float(np.clip(x, 0, 1)) ** 2 * (3 - 2 * float(np.clip(x, 0, 1)))  # noqa: E731


def arc(u, p0, p1, h): u = float(np.clip(u, 0, 1)); p0, p1 = np.asarray(p0, float), np.asarray(p1, float); return p0 + (p1 - p0) * u + np.array([0, 0, 4 * h * u * (1 - u)])


def zbor(t, t0, t1, p0, z, p1, h=0.0):
    """Saltul cel mare: urcă încetinind până la z (la STOP), rămâne în aer, apoi cade pe p1 (la t1)."""
    p0, z, p1 = (np.asarray(q, float) for q in (p0, z, p1))
    if t <= STOP: u = float(np.clip((t - t0) / (STOP - t0), 0, 1)); return p0 + (z - p0) * (1 - (1 - u) ** 2) + np.array([0, 0, 4 * h * u * (1 - u)])
    zf = z - np.array([0, 0, .07])
    if t <= CONT: return z + (zf - z) * ((t - STOP) / (CONT - STOP)) ** 2
    u = float(np.clip((t - CONT) / (t1 - CONT), 0, 1)); q = zf + (p1 - zf) * u; q[2] = zf[2] + (p1[2] - zf[2]) * u * u; return q


def turtire(x, c, a):
    """Turtirea jeleului după aterizare: x = cadre de la atingere, c = cât stă jos, a = cât de tare."""
    if x < 0: return 1.0
    if x < c: return 1 - a * math.sin(math.pi * x / c) ** .8 + .07 * ne((x - c + 2.2) / 2.2)
    return 1 + .07 * math.exp(-(x - c) / 7.0) * math.cos((x - c) * .80)


def brate(x, c):
    """Brațele rămân în urmă: se ridică în cădere, iar la aterizare coboară."""
    return .12 + .86 * (1 - ne(x / 2.5) if x < c else ne((x - c - 1) / 6))


def expir(t):
    """Respirația lui Blup când se preface că doarme: 0 = a inspirat, 1 = suflă."""
    return .5 - .5 * math.cos((t - TRAGE[1]) / RESP * 2 * math.pi)


# ---------------------------------------------------------------- Blup cel mare
def mare(t):
    """Unde e Blup și cum arată la cadrul t: poziție, turtire, față."""
    q = dict(NOU); q.update(x=CASA[0], y=CASA[1], z=ZB, k=K0, open=.55, smile=1.0, brow=.55, armL=.7, armR=.7, blush=1.0, lz=-.10); t = float(t)
    if t < SUS or t >= SAR:  # săriturile de numărat
        a = (t - FINAL if t >= SAR else t) - LA[0]; n = int(math.floor(a / 24)); x = a - 24 * n; h = .98 + .02 * max(n, 0)
        if x < 6: q["z"] -= (.27 + .008 * max(n, 0)) * math.sin(math.pi * x / 6)
        else: u = (x - 6) / 18; q["z"] += 4 * h * u * (1 - u)
        q["sz"] = turtire(x, 6, .27); s = -1 if n % 2 else 1; q["rz"] = D(7) * s * math.sin(2 * math.pi * (x - 6) / 18) * (x > 6) + D(4) * math.sin(t / 24 * math.pi); q["ry"] = D(5) * s * (math.sin(math.pi * (x - 6) / 18) if x > 6 else 0)
        sus = ne((x - 6) / 4) * ne((24 - x) / 5) if x > 6 else 0.0; q["armL"] = q["armR"] = brate(x, 6); q["open"] = .30 + .38 * sus; q["happy"] = ne((x - 6) / 2.5) * ne((20 - x) / 2.5) if n in (3, 6) else 0.0
        q["lx"] = .30 * s * ne((x - 2) / 4) * ne((20 - x) / 5); q["lz"] = -.28 * ne((x - 2) / 4) * ne((20 - x) / 5) + .02; q["air"] = float(np.clip((q["z"] - ZB - .05) / .35, 0, 1)); q["pupil"] = 1.1
        if t < LA[0] or t >= SAR: q["open"] = .62 * ne((x - 6) / 4); q["lx"] = q["lz"] = 0.0
        q["lid"] = float(np.clip(1.4 - abs(x - 3) / 1.6, 0, 1)) if n in (2, 5, 8) else 0.0
        return q
    if t < CADE:  # saltul cel mare, cu oprirea din aer
        q["x"], q["y"], q["z"] = zbor(t, SUS, CADE, (*CASA, ZB), MARE, (0, 1.64, ZB)); fr = ne((t - LUM) / 3); q["sz"] = turtire(6 + min(t, STOP) - SUS, 6, .27) + .015 * fr * math.sin(t * 2.6) * ne((CONT - t) / 4); q["air"] = float(np.clip((q["z"] - ZB - .05) / .35, 0, 1))
        q["armL"] = q["armR"] = .95 - .25 * fr; q["open"] = .70 * (1 - fr) + .30 * fr; q["round"] = fr; q["smile"] = 1 - fr; q["brow"] = .6 + .5 * fr; q["pupil"] = 1.1 - .35 * fr; q["wide"] = fr; q["iris"] = 1 - .16 * fr; q["lx"] = .10 * fr; q["ry"] = D(4) * math.sin((min(t, STOP) - SUS) * .5); return q
    # se preface că doarme; apoi un ochi, suflă pana, chicotit, se strânge și sare
    x = t - CADE; som = ne((t - 277) / 4) * (1 - ne((t - OCHI) / 3)); q["y"] = 1.64 - .06 * ne((t - 366) / 8); q["z"] = ZB - (.30 * math.sin(math.pi * min(x, 7) / 7) if x < 7 else 0) - .13 * ne((x - 7) / 6) * (1 - ne((t - 372) / 6)); q["sz"] = turtire(x, 7, .30)
    ex = expir(t); q["sz"] += (.035 * (1 - 2 * ex) - .08) * som; q["ry"] = D(8) * ne((t - 277) / 6) * (1 - ne((t - CHIC + 4) / 6)); q["by"] = .08 * som; q["armL"] = q["armR"] = .18 + .10 * som; q["open"] = som * (.10 + .24 * ex); q["round"] = som; q["smile"] = 1 - .5 * som; q["brow"] = .15
    q["lid"] = som; o = ne((t - OCHI) / 2); q["lidL"], q["lidR"] = max(som, 1 - o), max(som, 1 - ne((t - OCHI - 7) / 2)); q["doi"] = 1.0
    q["lx"] = float(tr((OCHI, 0), (OCHI + 2, 0), (OCHI + 3.5, .55), (OCHI + 5.5, .55), (OCHI + 7, -.10), (CHIC, 0))(t)); c = ne((t - CHIC + 2) / 3) * ne((SAR - 5 - t) / 3); q["happy"] = c; q["sz"] += .045 * c * math.sin((t - CHIC) * 1.35); q["brow"] += .5 * ne((t - OCHI) / 3); q["open"] = max(q["open"] * (1 - o), .50 * c, .16 * o); q["smile"] = max(q["smile"], o)
    if t < 280: f = 1 - ne((t - 276) / 4); q["lidL"] = q["lidR"] = 1 - f; q["open"] = .25 * f; q["round"] = f; q["smile"] = 1 - f
    j = ne((t - 369) / 5) * (1 - ne((t - SAR + 2.5) / 2.5)); q["sz"] -= .24 * j; q["z"] -= .10 * j; q["armL"] = q["armR"] = q["armL"] * (1 - j) + .1 * j; q["open"] = q["open"] * (1 - ne((t - 372) / 6)) + .1 * ne((t - 372) / 6)
    return q


# ---------------------------------------------------------------- cei mici
def mic(i, t):
    """Al i-lea mic la cadrul t, sau None cât e sub pilotă. În aer se rotunjește și dedesubt, ca Blup."""
    q = mic_(i, t)
    if q is not None: q["air"] = .8 * float(np.clip((q["z"] - (ZM if t >= CADE else ZP) - .06) / .35, 0, 1))
    return q


def mic_(i, t):
    m = MICI[i]; e = LA[i + 1]; t = float(t)
    if t < e - 1.5 or t >= TRAGE[1]: return None
    S, H, w = m["S"], m["H"], i * 1.7; q = dict(NOU); q.update(k=m["k"], open=.55, brow=.5, armL=.8, armR=.8, pupil=1.12, smile=1.0, blush=.6); cr = .45 + .55 * ne((t - e + 1.5) / 5); fata = D(-9 if H[0] > .2 else 9 if H[0] < -.2 else 0)
    if t >= CADE + m["d"]:  # pe saltea, pilota vine peste el
        x = t - CADE - m["d"]; q["x"], q["y"] = S; q["z"] = ZM - .07 * math.sin(math.pi * min(x, 5) / 5); q["sz"] = turtire(x, 5, .28) - .10 * ne((x - 3) / 4); q["lid"] = ne(x / 5); q["open"] = .2; q["round"] = 1 - ne(x / 5); q["armL"] = q["armR"] = .2; q["rz"] = fata; return q
    ies = SUS + m["d"] if i < 8 else e
    if t >= ies:  # saltul cel mare, cu toții
        q["x"], q["y"], q["z"] = zbor(t, ies, CADE + m["d"], (*H, ZP) if i < 8 else m["E"], m["Z"], (*S, ZM), 0 if i < 8 else .50); fr = ne((t - LUM - .4 * (i % 4)) / 3); x = min(t, STOP) - ies; pl = 4 * (x / (STOP - ies)) * (1 - x / (STOP - ies)); cad = ne((t - CONT) / 5)
        q["sz"] = turtire(5 + x, 5, .27) + .02 * fr * math.sin(t * 2.6 + w) * ne((CONT - t) / 4); q["open"] = .62 * (1 - fr) + .30 * fr; q["round"] = fr; q["smile"] = 1 - fr; q["brow"] = .6 + .5 * fr; q["pupil"] = 1.12 - .35 * fr; q["iris"] = 1 - .16 * fr; q["wide"] = fr; q["armL"] = q["armR"] = .95 - .2 * fr
        q["ry"] = D((-13, 12, -9, 10, 9, -10, -8, 8, -5)[i]) * (.35 + .65 * fr) * (1 - cad); q["rz"] = fata * (1 + .5 * pl)
        if i == 8: q["k"] *= cr; q["rx"] = D(-16) * math.sin(math.pi * float(np.clip(x / 14, 0, 1)))  # fără tumbă: e cel mai aproape, îi vedem fața tot timpul
        return q
    if t < e + 24 + m["d"]:  # țâșnește de sub pilotă
        u = (t - e) / (24 + m["d"]); q["x"], q["y"], q["z"] = arc(u, m["E"], (*H, ZP), 1.42 if abs(m["E"][0]) < 2 else 1.62); q["k"] *= cr; q["sz"] = 1 + .10 * math.exp(-max(0, t - e) / 5.0) * math.cos((t - e) * .7); q["rz"] = fata + (2 * math.pi * ne((t - e - 2) / 18) if m["f"] == "z" else 0.0); q["rx"] = -2 * math.pi * ne((t - e - 1) / 19) if m["f"] == "x" else 0.0; q["open"] = .75; q["armL"] = q["armR"] = 1.0
        return q
    n = int(math.floor((t - LA[0] - m["d"]) / 24)); x = t - LA[0] - m["d"] - 24 * n; q["x"], q["y"] = H; q["z"] = ZP  # sare odată cu cel mare
    if x < 5: q["z"] -= .085 * math.sin(math.pi * x / 5)
    else: u = (x - 5) / 19; q["z"] += 4 * m["h"] * u * (1 - u)
    s = -1 if (n + i) % 2 else 1; sus = ne((x - 5) / 4) * ne((24 - x) / 5) if x > 5 else 0.0; q["sz"] = turtire(x, 5, .27); q["ry"] = D(9) * s * math.sin(math.pi * (x - 5) / 19) * (x > 5); q["rz"] = fata + D(8) * s * sus; q["armL"] = q["armR"] = brate(x, 5); q["open"] = .28 + .35 * sus; q["happy"] = ne((x - 6) / 2.5) * ne((21 - x) / 2.5) if (n + 2 * i) % 3 == 0 else 0.0
    q["lid"] = float(np.clip(1.4 - abs(x - 3) / 1.6, 0, 1)) if (n + i) % 3 == 1 else 0.0; return q


def ascuns(i, t):
    """Cocoașa celui de sub pilotă: (x, y, înălțime, rază)."""
    m = MICI[i]; e = LA[i + 1]; S, E, k = m["S"], m["E"], m["k"]; h0 = 1.44 * k
    if t < e + 3 and t < 260:  # stă, se foiește, apoi fuge la margine și țâșnește
        L = (E[0], .62) if E[1] > .5 else (E[0], -2.22) if E[1] < -2.2 else (math.copysign(1.72, E[0]), E[1]); u = ne((t - e + 13) / 12); f = math.sin(math.pi * u); foi = (1 - u) * (.55 + .45 * math.sin(t * .31 + i * 2.1)); g = (-(L[1] - S[1]), L[0] - S[0]); g = np.array(g) / (np.hypot(*g) + 1e-6) * .07 * f * math.sin(t * 1.9)
        return S[0] + (L[0] - S[0]) * u + g[0] + .045 * foi * math.sin(t * 1.25 + i), S[1] + (L[1] - S[1]) * u + g[1] + .03 * foi * math.sin(t * .9 + 2 * i), h0 * (1 + .06 * math.sin(t * 1.25 + i * 1.3) * foi) * (1 - ne((t - e + .5) / 2.5)), .84 * k + .02 * f
    if t >= CADE:
        c = ne((t - CHIC + i % 3) / 3) * ne((SAR + 4 - t) / 6); foi = ne((t - 366) / 12) * (.55 + .45 * math.sin((t - FINAL) * .31 + i * 2.1)); r = 1 + .035 * math.sin((t - TRAGE[1]) / RESP * 2 * math.pi + i * .4) * (1 - c) * (1 - ne((t - 366) / 12)); tt = t - FINAL
        return S[0] + .05 * c * math.sin((t - CHIC) * 1.5 + 2 * i) + .045 * foi * math.sin(tt * 1.25 + i), S[1] + .03 * foi * math.sin(tt * .9 + 2 * i), h0 * r * (1 + .06 * foi * math.sin(tt * 1.25 + i * 1.3)) * (1 + .10 * c * math.sin((t - CHIC) * 1.35 + i)), .84 * k
    return S[0], S[1], 0.0, .4


def adancimi(t):
    """Cât se lasă patul sub fiecare: pentru pilotă și pentru saltea."""
    G = []; q = mare(t); a = (t - FINAL if t >= SAR else t) - LA[0]; x = a - 24 * math.floor(a / 24); lov = t < SUS or t >= SAR; j = min(0.0, q["z"] - ZB)
    if lov and x >= 6: j = .05 * math.exp(-(x - 6) / 5.0) * math.sin((x - 6) * .9)
    if SUS <= t < CADE: j = .06 * math.exp(-(t - SUS) / 5.0) * math.sin((t - SUS) * .9)
    G.append((q["x"], q["y"], .55 * j, .66))
    for i in range(9):
        p = mic(i, t)
        if p is None: continue
        b = ZM if t >= CADE else ZP
        if p["z"] < b and t > LA[i + 1] + 10: G.append((p["x"], p["y"], p["z"] - b, .32))
    return G


def margine(t):
    """Unde e marginea de sus a pilotei: trasă; aruncată la picioare de saltul cel mare; trasă iar peste ei."""
    from dormitor import SUS as S0, Y0
    j = Y0 + .42
    if t < SUS - 1 or t >= TRAGE[1] + 5: return S0
    if t < TRAGE[0]: u = float(np.clip((t - SUS + 1) / 11, 0, 1)); u = 1 - (1 - u) ** 2.2; return S0 + (j - S0) * u
    return float(tr((TRAGE[0], j), (TRAGE[0] + 3, j + .25), (TRAGE[1] - 2, S0 - .15), (TRAGE[1], S0 + .10), (TRAGE[1] + 5, S0))(t))


# ---------------------------------------------------------------- penele
def pene():
    """Penele din perne: când pornesc, de unde, încotro."""
    g = np.random.default_rng(12); o = []
    for n, k in ((5, 4), (6, 5), (7, 7), (8, 8), (9, 10)):
        for _ in range(k): s = g.choice([-1, 1]); a = g.uniform(-.9, .9); o.append(dict(t=LA[n] + g.uniform(0, 3), p=(s * g.uniform(.6, 1.6), 2.0 + g.uniform(-.2, .3), 1.75), v=(s * g.uniform(-.8, 1.6) + a, g.uniform(-3.6, -.6), g.uniform(3.6, 7.2)), f=g.uniform(0, 6.28), w=g.uniform(1.6, 3.0), k=g.uniform(.8, 1.35), r=g.uniform(-2.5, 2.5, 3)))
    return o


PENE = pene()


def moale(t):
    """Timpul penelor: cât stau toți înțepeniți în aer, abia se mai mișcă și ele."""
    return float(t) if t <= STOP else STOP + .22 * (t - STOP) if t < CONT else STOP + .22 * (CONT - STOP) + (t - CONT)


def pana(d, t):
    """Pana la cadrul t: aruncată în sus, frânată de aer, apoi plutește legănat. Întoarce poziția și rotația, sau None."""
    a = (moale(t) - moale(d["t"])) / FPS
    if t < d["t"] or t > 374: return None
    fr = 2.6; e = (1 - math.exp(-fr * a)) / fr; vt = .95; x = d["p"][0] + d["v"][0] * e + .30 * math.sin(d["w"] * a + d["f"]) * min(1, a); y = d["p"][1] + d["v"][1] * e; z = d["p"][2] + (d["v"][2] + vt) * e - vt * a
    if z < .25: return None
    return (x, y, z), (.9 * math.sin(d["w"] * a + d["f"]) + d["r"][0], .8 * math.cos(d["w"] * a * .9 + d["f"]) + d["r"][1] * .4, d["r"][2] + a * .8), d["k"] * ne(a * 8) * ne((374 - t) / 8)


def pe_fata(d):
    """Trece pana prin dreptul feței lui Blup? (albă pe față, ar părea dinți sau sprâncene)"""
    for t in range(int(d["t"]), 374):
        x = pana(d, t)
        if x is None: continue
        q = mare(t); (cx, cy, cz), _, _ = cam(t); k = (q["y"] - .8 - cy) / max(.1, x[0][1] - cy); ex = cx + (x[0][0] - cx) * k - q["x"]; ez = cz + (x[0][2] - cz) * k; u = K0 * q["sz"]
        if x[0][1] < q["y"] + .2 and abs(ex) < .84 and q["z"] + .35 * u < ez < q["z"] + 1.75 * u: return True
    return False


def usa_deschisa(t): return ne((t - LUM + 1) / 8) * (1 - ne((t - (INCHIS - 12)) / 12)) if t < INCHIS else 0.0


def umbra(t):
    """Umbra părintelui: (cât a intrat, cât se apleacă, respirația)."""
    v = ne((t - UMBRA) / 7) * (1 - ne((t - PLEACA) / 9)); return v, D(6) * ne((t - 288) / 10) * (1 - ne((t - 312) / 8)), .02 * math.sin(t * .22)


def shots(): return [dict(n="pat", a=0, b=FINAL)]


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    out = {}
    for k, f in SAY:
        if k in tracks: spune(out, tracks[k], f)
    return out


def cam(t):
    """Aproape nemișcată: o apropiere foarte lentă, o tresărire la fiecare aterizare, un pas spre ei când îi prinde lumina."""
    (a, b, l) = CAM; u = .5 - .5 * math.cos(2 * math.pi * t / FINAL); s = 0.0
    if t < SUS: x = (t - LA[0]) % 24; s = .030 * math.exp(-x / 3.0) * math.cos(x * 1.5) if t >= LA[0] else 0.0
    if t >= CADE: s = .05 * math.exp(-(t - CADE) / 3.5) * math.cos((t - CADE) * 1.4)
    v = ne((t - LUM + 1) / 6) * (1 - ne((t - CONT) / 10)); w = v + .10 * v * math.sin(math.pi * float(np.clip((t - LUM + 1) / 12, 0, 1)))  # tresare și ea când se aprinde lumina
    return (a[0], a[1] + .55 * u + .50 * w, a[2] - .12 * u + s - .16 * w), (b[0], b[1], b[2] + s + .06 * w), l


PENE = [d for d in PENE if not pe_fata(d)]


# ---------------------------------------------------------------- scena
class Scene(R.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import bpy
        import blup as B
        import dormitor as M
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.bpy, s.M, s.V, s.W = B, L, bpy, Matrix, Vector, M; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = M.camera_goala(sc); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22
        s.b = B.Blup(c); s.b.colour("roz"); s.m = []
        for i, m in enumerate(MICI): b = B.Blup(c, f"mic{i}"); b.colour(m["c"]); s.m.append(b)
        s.s11 = B.Blup(c, "somn"); s.s11.colour(SOMN["c"]); toti = [s.b, *s.m]
        s.key = L.key(sc, c, [o for b in toti for o in (*b.parts.values(), *b.eyes)], 300, (-2.6, -7.4, 6.4)); s.key.data.size = 4.6; L.aim(s.key, (-2.6, -7.4, 6.4), (0, .2, 2.0)); s.key2 = L.key(sc, c, [*s.s11.parts.values(), *s.s11.eyes], 26, (-1.6, -1.6, 3.2)); L.aim(s.key2, (-1.6, -1.6, 3.2), (SOMN["x"], SOMN["y"], 1.0)); s.key2.data.color = (1.0, .74, .46)
        mp = L.mat("pana", (.95, .95, 1.0), .7, 0, .25, .05); pm = mp.node_tree.nodes["Principled BSDF"]; pm.inputs["Emission Color"].default_value = (.9, .92, 1, 1); pm.inputs["Emission Strength"].default_value = .10; me = M.pana_moale(mp); s.pn = [(L.obj(c, "pana", me, (0, 0, -60)), d) for d in PENE]
        # păturica celui din sertar
        pt = L.cloud("paturica", [(-.24, 0, 0, .20), (0, -.02, .03, .24), (.24, 0, 0, .20)], L.mat("paturica", (.40, .74, .95), .8, 0, .15, .06), .035); s.pt = L.obj(c, "paturica", pt, (SOMN["x"], SOMN["y"] - .30, SOMN["z"] + .24), (0, 0, 0), (1.22, .95, .95))

    def poza_mica(s, q):
        p = s.pose(q); w = q.get("wide", 0.0); p.iris = q.get("iris", 1.0); p.blush = q["blush"]
        if q.get("doi"): p.lidL, p.lidR = q["lidL"], q["lidR"]
        elif w > .01: p.lidL = p.lidR = -.30 * w
        return p

    def pune(s, b, f, fel, p, h):
        """Așază un Blup: poza, poziția și neclaritatea de mișcare."""
        b.pose(p, h); r = b.root; r.rotation_mode = "ZYX"; r.animation_data_clear()
        for d in ((-.25, .25, 0) if s.blur else (0,)):
            k = fel(f + d) or fel(f); r.location = (k["x"], k["y"], k["z"]); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3
            if s.blur: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]

    def pune_pana(s, o, fel, f):
        o.animation_data_clear(); o.location = (0, 0, -60); x = fel(f)
        if x is None: return
        o.scale = (x[2],) * 3; o.rotation_euler = x[1]
        if s.blur:
            for e in (-.25, .25): y = fel(f + e) or x; o.location = y[0]; o.keyframe_insert("location", frame=f + e)
        o.location = x[0]

    def frame(s, f, balls=None, say=None, h=.02):
        W, B, r = s.W, s.B, s.r; q = mare(f); p = s.poza_mica(q); v = say.get(f) if say else None
        if v: vo, vw, vr, k = v; p.open += (vo - p.open) * k; p.width += (vw - p.width) * k; p.round += (vr - p.round) * k; p.open, p.round = float(np.clip(p.open, 0, 1.6)), float(np.clip(p.round, 0, 1))
        s.pune(s.b, f, mare, p, h); ye = margine(f)
        for i, b in enumerate(s.m):
            qi = mic(i, f); vis = qi is not None and not (f >= TRAGE[0] and ye > MICI[i]["S"][1] + .30)
            for o in (*b.parts.values(), *b.eyes): o.hide_render = not vis
            if vis: s.pune(b, f, lambda t, i=i: mic(i, t), s.poza_mica(qi), max(h * 1.8, .034))
            else: b.root.animation_data_clear(); b.root.location = (0, 0, -60)
        # cel care doarme: respiră rar
        z = math.sin(2 * math.pi * f / 48); pz = s.B.Pose(open=.10, round=1.0, lid=1.0, smile=.2, brow=.05, armL=.15, armR=.15, sz=.93 + .03 * z, blush=1.0); s.s11.pose(pz, .045); ro = s.s11.root; ro.location = (SOMN["x"], SOMN["y"], SOMN["z"]); ro.rotation_euler = (D(-14), D(7), D(14)); ro.scale = (SOMN["k"],) * 3; s.pt.scale = (1.22, .95, .95 + .05 * z)
        # patul
        G = adancimi(f); C = [ascuns(i, f) for i in range(9)]; tuc = ne((f - TRAGE[1] + 3) / 4) * ne((SAR + 1 - f) / 5); C.append((q["x"], 1.02, .70 * tuc, .84)); V, U = W.pilota(ye, C, G, f, .25 * math.sin(math.pi * float(np.clip((f - SUS) / 12, 0, 1))) + .30 * math.sin(math.pi * float(np.clip((f - TRAGE[0]) / 11, 0, 1)))); B.set_mesh(r["pilota"].data, V, W.FATA, {"uvp": U}); B.set_mesh(r["saltea"].data, W.saltea(G), W.FATA_S)
        t = f - FINAL if f >= SAR else f; x = (t - LA[0]) % 24 if t < SUS else t - SUS if t < CADE else t - CADE; a = 1.0 if t < SUS else 1.9 if t < CADE else .7; sa = a * (t >= LA[0]) * max(0.0, math.sin(math.pi * float(np.clip((x - 1) / (9 if t < SUS else 26 if t < CADE else 8), 0, 1))))
        for e, sg in r["perne"]: e.location = (sg * 1.02, 2.30 - .10 * sa, 1.62 + .13 * sa * (1.4 if a > 1.5 else 1)); e.rotation_euler = (1.02 - .10 * sa, sg * .10 * sa, sg * -.10 + sg * .07 * sa)
        ap = max(0.0, ZB - q["z"]) + G[0][2]; ur = max(0.0, G[0][2]) if q["z"] > ZB else 0.0; e = r["pernuta"]; e.location = (0, CASA[1] - .02, ZM + .29 + min(0.0, G[0][2]) + ur - ap / 2); e.rotation_euler = (.05, 0, .03); e.scale = (1 + .35 * ap, 1 + .35 * ap, max(.3, 1 - ap / .58))
        for o, d in s.pn: s.pune_pana(o, lambda t, d=d: pana(d, t), f)
        # ușa, umbra, licărul stelelor și al beculețelor
        u = usa_deschisa(f); r["hol"][0].data.energy = 27000 * min(1.0, u * 8); r["hol"][1].data.energy = 52000 * min(1.0, u * 8); f0, f1, _ = r["foi"]; dr = 3.95; f0.location = (W.pe_perete(dr - 7.0 * u, 0, -21)[0] - 14, -21, 6); f1.location = (W.pe_perete(dr, 0, -21)[0] + 14, -21, 6); um, ap, re = umbra(f); k = .49; r["umbra"].location = (W.pe_perete(.02 + 6.5 * (1 - um), 0, -12)[0], -12, W.pe_perete(0, 3.05, -12)[1]); r["umbra"].scale = (k, 1.0, k * (1 + re)); r["umbra"].rotation_euler = (0, -ap, 0)
        for i, m in enumerate(r["stele"]): m.node_tree.nodes["EM"].inputs[1].default_value = 1.0 + .45 * math.sin(2 * math.pi * f / FINAL * (8 + 3 * i) + 2.1 * i)
        r["becuri"].node_tree.nodes["EM"].inputs[1].default_value = 2.5 + .35 * math.sin(2 * math.pi * f / 48)
        s.W.O.fulgi(r["fulgi"], f / FPS)
        loc, tgt, lens = cam(f); s.L.camera(s.sc, loc, tgt, lens, (0, .4, 1.9), 1.3); s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
