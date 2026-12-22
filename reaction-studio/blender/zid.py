"""„Zidul cu forme”: Blup e concurentul, iar din castelul gonflabil ies ziduri de burete cu câte o gaură. Pătrat, triunghi, inimă:
copilul are vreo două secunde să spună forma, Blup o ia („pop!”) și trece. Al patrulea zid are doar o gaură mică și rotundă.
„Cerc!”, zice cel mic, și trece el; pe Blup îl lipește de ecran. De acolo începe filmul, deci se leagă singur.
16 s la 24 cadre/s, pe tact de 120 de bătăi (12 cadre). Zidurile ajung la Blup exact pe bătaie.

  python zid.py cadre - DIR 0:384:20 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
import pat as P  # noqa: E402
from amestec import NOU  # noqa: E402
from arena import KM, MIC, ZIDURI  # noqa: E402
from cadou import hermite, palma  # noqa: E402
from pat import ne, turtire  # noqa: E402
from tobogan import FPS, frames, spune, tr  # noqa: E402

FINAL = 384
VOCI = ("forme",)
DEZL, ACASA = 17, 29  # se dezlipește de ecran; aterizează la locul lui
TREC = (96, 168, 240)  # mijlocul zidului e exact la el
POP = tuple(t - 12 for t in TREC)  # ia forma
LOV, LIPIT = 324, 336  # zidul al patrulea îl lovește; se lipește de ecran
SAY = (("ce", "b", 44), ("patrat", "b", 79), ("dar", "b", 113), ("triunghi", "b", 151), ("si", "b", 185), ("inima", "b", 223), ("cerc", "m", 284), ("sieu", "b", 302))
DE = 6.05  # cât de departe de cameră e „geamul” de care se lipește
KG = 1.02  # mărimea lui pe geam
GALBEN = (1.0, .60, .008)


def roata(t): t = float(t) % FINAL; return t - FINAL if t >= LIPIT else t  # de la lipirea de ecran încolo e „înainte de început”


def bump(t, a, b, r=3.0): return ne((t - a) / r) * (1 - ne((t - b) / r))


# ---------------------------------------------------------------- camera
_CAM = ((-48, (0, -8.0, 3.70), (0, 0, 1.66)), (-30, (.30, -8.1, 3.78), (.10, 0, 1.68)), (-8, (.42, -8.15, 3.80), (.14, 0, 1.68)), (14, (.10, -8.0, 3.72), (.04, 0, 1.66)), (30, (0, -7.95, 3.70), (0, 0, 1.63)), (88, (.03, -7.45, 3.62), (0, 0, 1.58)), (100, (0, -7.6, 3.70), (0, 0, 1.60)),
        (114, (0, -8.0, 3.72), (0, 0, 1.65)), (160, (-.03, -7.45, 3.62), (0, 0, 1.64)), (172, (0, -7.6, 3.70), (0, 0, 1.64)), (186, (0, -8.0, 3.72), (0, 0, 1.65)), (232, (.03, -7.45, 3.62), (0, 0, 1.60)), (244, (0, -7.6, 3.70), (0, 0, 1.62)), (258, (.10, -8.0, 3.72), (.08, 0, 1.65)),
        (284, (.34, -8.0, 3.70), (.34, 0, 1.64)), (318, (.30, -7.6, 3.64), (.28, 0, 1.60)), (327, (.12, -7.8, 3.68), (.10, 0, 1.64)), (336, (0, -8.0, 3.70), (0, 0, 1.66)))
_CT = [tr(*((f, (*a, *b)[i]) for f, a, b in _CAM)) for i in range(6)]
SOC = ((ACASA, .030), *((t + 12, .035) for t in TREC), (LOV + 1, .060), (LIPIT, .110))  # tremuratul camerei


def cam(t):
    g = roata(t); v = [float(c(g)) for c in _CT]; s = 0.0
    for e, a in SOC:
        x = (g - e) if e < LIPIT else g + FINAL - LIPIT
        if 0 <= x < 16: s += a * math.exp(-x / 3.2) * math.cos(x * 1.55)
    return (v[0] + .4 * s, v[1], v[2] + s), (v[3] + .4 * s, v[4], v[5] + s), 42


def geam(t, dx=0.0, dy=0.0, d=DE):
    """Un punct de pe „geam”, fix pe ecran oricum s-ar mișca camera: poziția, susul ecranului, înclinarea corpului."""
    loc, tgt, _ = cam(t); a, b = np.array(loc), np.array(tgt); n = (b - a) / np.linalg.norm(b - a); r = np.cross(n, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, n); return a + n * d + r * dx + u * dy, u, math.asin(n[2]), math.atan2(-n[0], n[1])


# ---------------------------------------------------------------- zidurile
_ZT = ((0, 17.8), (8, 16.2), (22, 13.0), (48, 6.9), (62, 2.95), (68, 1.10), (72, 0), (76, -1.10), (80, -3.4), (84, -7.6), (87, -12.0))  # față de trecerea dinainte
_Z = [tr((-31, 16.8), (-22, 16.4), (0, 12.9), (56, 5.6), (84, 2.45), (92, 1.10), (96, 0), (100, -1.10), (104, -3.4), (108, -7.6), (111, -12.0))] + [tr(*((t + f, y) for f, y in _ZT)) for t in TREC[:2]]
_Z.append(tr((TREC[2] + 4, 17.8), (TREC[2] + 12, 16.2), (268, 12.2), (300, 4.9), (318, 1.75), (LOV, .95), (327, .25), (330, -.35), (334, -.12), (339, 1.7), (345, 7.4), (353, 17.8)))
_VZ = ((-31, 110), (TREC[0], TREC[0] + 86), (TREC[1], TREC[1] + 86), (TREC[2] + 4, 361))  # al patrulea dispare abia după ce primul s-a ridicat în fața lui
_SUS = tr((0, -3.75), (4.5, .20), (6.5, -.06), (9, 0))  # fiecare zid se ridică din podea, la poartă


def zid_y(i, t):
    """Unde e zidul i pe drum; None = nu se vede. Al patrulea se întoarce singur în castel după ce lovește."""
    t = float(t) % FINAL; g = t if i == 3 else roata(t); a, b = _VZ[i]; return float(_Z[i](g)) if a <= g <= b else None


def zid_z(i, t):
    """Cât de sus e zidul: iese din podea la poartă, cu un mic salt, nu apare din senin."""
    t = float(t) % FINAL; g = t if i == 3 else roata(t); return float(_SUS(g - _VZ[i][0]))


def zid_inclinat(i, t):
    """Se apleacă puțin când pornește, când trece și când se oprește: e din burete."""
    t = float(t) % FINAL; g = t if i == 3 else roata(t); a = .012 * math.sin(g * .55 + i)
    if i == 3: x = g - LOV; a += -.13 * math.exp(-x / 5) * math.sin(x * .55) if 0 <= x < 30 else 0.0
    return a


# ---------------------------------------------------------------- Blup
HOP = ((32, 42, .34),) + tuple(h for t in TREC for h in ((t - 9, t + 9, .36), (t + 12, t + 18, .20))) + ((273, 279, .20),)
ATER = tuple(sorted([(ACASA, .24)] + [(b, .30 if h > .3 else .14) for _, b, h in HOP]))
UITA = ((42, 54, .64), (114, 125, -.64), (186, 197, .64), (258, 267, .70), (279, 285, .60))  # se uită peste umăr la zid
ASTEAPTA = ((58, 74), (129, 147), (201, 219))  # se apleacă spre copil și așteaptă răspunsul
CLIP = (38, 57, 72, 112, 128, 143, 184, 200, 215, 257, 286, 300)
_K = dict(
    open=tr((29, .9), (38, .8), (43, .35), (60, .4), (64, .28), (74, .28), (78, .5), (92, .8), (104, .95), (110, .9), (113, .4), (128, .35), (133, .25), (146, .25), (150, .5), (164, .85), (176, .95), (182, .9), (185, .4), (200, .35), (205, .25), (218, .25), (222, .5), (236, .85), (248, .95), (256, .9), (264, .45), (269, .5), (272, 1.10), (282, .9), (286, .35), (300, .35), (320, .30), (323, .25), (325, 1.40)),
    round=tr((58, 0), (62, .55), (74, .55), (78, 0), (129, 0), (133, .55), (146, .55), (150, 0), (201, 0), (205, .55), (218, .55), (222, 0), (268, 0), (272, .95), (283, .95), (286, .6), (302, .5), (320, .6), (325, .55)),
    brow=tr((29, .5), (43, .4), (48, .9), (74, .95), (79, .5), (92, .6), (110, .4), (116, .9), (146, .95), (151, .5), (164, .6), (182, .4), (188, .9), (218, .95), (223, .5), (236, .6), (256, .4), (268, .4), (272, 1.15), (322, 1.0)),
    tilt=tr((266, 0), (273, .85), (322, .85)), pupil=tr((266, 1.06), (272, .72), (284, .80), (300, .88), (320, .82), (325, .62)), wide=tr((266, 0), (272, 1.0), (300, .55), (318, .5), (324, 1.0)),
    armL=tr((29, .75), (35, .9), (42, .5), (54, .35), (60, .55), (74, .55), (80, .9), (104, .9), (112, .5), (126, .3), (131, .55), (146, .55), (152, .9), (176, .9), (184, .5), (198, .35), (203, .55), (218, .55), (224, .9), (250, .9), (262, .4), (272, .75), (284, .6), (300, .30), (306, .62), (318, .55), (324, 1.0)),
    armR=tr((29, .75), (35, .9), (42, .5), (46, .95), (54, .85), (60, .55), (74, .55), (80, .9), (104, .9), (112, .5), (126, .35), (131, .55), (146, .55), (152, .9), (176, .9), (184, .5), (188, .95), (198, .85), (203, .55), (218, .55), (224, .9), (250, .9), (262, .4), (272, .95), (284, .85), (300, .75), (306, .85), (318, .80), (324, 1.0)))
_KF = [tr((p - 1.5, 0), (p + 2.2, 1), (t + 6, 1), (t + 10, 0)) for p, t in zip(POP, TREC)]
_MUTA, _POP = tr((256, 0), (272, -.34), (LOV, -.34)), tr((-6, 1), (-2, .76), (1.5, 1.13), (4, .95), (7, 1))
_TURTIT = tr((-48, 1.25), (-46, .86), (-43.5, 1.10), (-41, .97), (-38, 1.0), (9, 1.0), (13, .92), (16, .74), (18.5, -.34), (21, .16), (23.5, -.05), (26, 0))


def forma_lui(t):
    """Ce formă are corpul și cât din ea: (nume, k)."""
    g = roata(t)
    for (f, _, _), p, a, k in zip(ZIDURI, POP, TREC, _KF):
        if p - 1.5 < g < a + 10: return f, .97 * float(k(g))
    return None, 0.0


_JOS, _CAD = tr((-40, 0), (-26, .22), (-20, .26), (-8, .62), (-2, .66), (15, 1)), tr((0, 0), (.25, .42), (.70, .16), (1, 0))


_OX, _OZ = tr((-44, 0), (-41, -.20), (-37, .20), (-31, .20), (-28, .34), (-17, .34), (-14, 0), (10, 0)), tr((-31, -.05), (-28, -.42), (-17, -.42), (-14, .02), (10, .02))


def pe_geam(t):
    """Locul lui pe „geam”, la cadrul t: alunecă încet în jos, cu scârțâit."""
    g = roata(t); jos = .36 * float(_JOS(g)); c, u, rx, rz = geam(t, 0.0, .02 - jos); return c - u * .97 * KG, rx, rz


def mare(t):
    t = float(t); g = roata(t); q = dict(NOU); q.update(open=.5, smile=1.0, blush=1.0, k=1.0, iris=1.0, wide=0.0, pupil=1.06, brow=.3)
    if g < ACASA:
        p, rx, rz = pe_geam(t); u = float(np.clip((g - DEZL) / (ACASA - DEZL), 0, 1)); q["k"] = KG + (1 - KG) * u; e = u ** 1.25; p = p * (1 - e) + np.array((0, 0, 0)) * e; p[2] += 1.5 * u * (1 - u); q["x"], q["y"], q["z"] = p; q["rx"] = rx * (1 - ne(u * 2.2)) + .22 * math.sin(math.pi * u); q["rz"] = rz * (1 - u)
        strans = ne((g - 11) / 2.5) * (1 - ne((g - DEZL) / 1.5)); q.update(open=.42 + .5 * ne((g - DEZL) / 2), round=(.80 + .10 * strans) * (1 - ne((g - DEZL - 3) / 4)), width=1 + .30 * (1 - strans) * (1 - ne((g - DEZL + 2) / 3)), smile=.15 + .6 * u, doi=1.0, brow=.9 - 1.3 * strans, lid=.92 * strans, wide=.85 * (1 - strans) * (1 - u), pupil=.74 + .3 * u, armL=.80, armR=.80, air=.8 * math.sin(math.pi * u) if u else 0.0)
        q["lid"] = max(q["lid"], *(float(np.clip(1.25 - abs(g - c) / 1.7, 0, 1)) for c in (-34, -14))); q["lidL"], q["lidR"] = max(q["lid"], -.25 * (1 - strans) * (1 - u) if q["lid"] < .02 else 0), max(q["lid"], .44 * (1 - ne((g - 10) / 3))); q["sz"] = 1 + .05 * math.exp(-(g + 48) / 4) * math.cos((g + 48) * .9); q["wob"] = .03 * math.exp(-(g + 48) / 6) if g < -20 else 0.0; q["lx"], q["lz"] = (float(_OX(g)), float(_OZ(g))) if g < DEZL else (0.0, 0.0); return q
    if g >= LOV:  # lovit de zid: zboară spre ecran
        u = (g - LOV) / (LIPIT - LOV); a, (b, rx, rz) = np.array((-.34, 0, 0)), pe_geam(LIPIT + .001); e = 1 - (1 - u) ** 1.35; p = a + (b - a) * e; p[2] += 1.1 * u * (1 - u); q["x"], q["y"], q["z"] = p; q["k"] = 1 + (KG - 1) * u; q["rx"] = float(_CAD(u)) + rx * ne((u - .4) / .6); q["rz"] = rz * u + .25 * math.sin(math.pi * u); q["ry"] = -.18 * math.sin(math.pi * u); q["air"] = ne(u * 5) * (1 - ne((u - .8) / .2)); q["sz"] = 1 + .10 * math.sin(math.pi * u)
        for k in ("open", "round", "brow", "tilt", "pupil", "wide", "armL", "armR"): q[k] = float(_K[k](min(g, 325.0)))
        q["smile"] = .2; q["armL"] += .06 * math.sin(g * 1.9); q["armR"] += .06 * math.sin(g * 1.9 + 2); return q
    for k, c in _K.items(): q[k] = float(c(g))
    q["x"] = float(_MUTA(g)) + .03 * math.sin(g * .13); q["z"] = sum(4 * h * ((g - a) / (b - a)) * (1 - (g - a) / (b - a)) for a, b, h in HOP if a < g < b); q["air"] = ne(q["z"] / .25) * (1 - forma_lui(t)[1])
    x, a = max(((g - f, a) for f, a in ATER if f <= g), key=lambda v: -v[0], default=(99, 0)); q["sz"] = turtire(x, 5, a)
    for a, _, h in HOP: q["sz"] *= 1 - .45 * h * ne((g - a + 4) / 3) * (1 - ne((g - a) / 1.5))  # se ghemuiește înainte de săritură
    for p in POP: q["sz"] *= float(_POP(g - p))
    q["sz"] *= 1 + .012 * math.sin(g * .26); q["rz"] = sum(a * bump(g, s, e) for s, e, a in UITA); q["ry"] = .05 * math.sin(g * .17) * (1 - forma_lui(t)[1])
    q["happy"] = max(ne((g - e - 7) / 3) * (1 - ne((g - e - 16) / 3)) for e in TREC); q["rx"] = sum(.13 * bump(g, a, b, 4) for a, b in ASTEAPTA) - .10 * bump(g, 304, 318); q["y"] = -sum(.16 * bump(g, a, b, 4) for a, b in ASTEAPTA); q["ry"] += sum(k * .10 * bump(g, a, b, 4) for (a, b), k in zip(ASTEAPTA, (1, -1, 1))); q["lid"] = max(float(np.clip(1.25 - abs(g - c) / 1.6, 0, 1)) for c in CLIP) * (1 - q["happy"]); q["smile"] = 1 - .8 * ne((g - 268) / 4)
    for a, b in ASTEAPTA: q["sz"] *= 1 - .055 * bump(g, a, b, 2) * abs(math.sin(math.pi * (g - 60) / 6))
    v = bump(g, 302, 316, 2); q["armL"] += .10 * v * math.sin(g * .9); q["armR"] += .10 * v * math.sin(g * .9 + 1.2); return q


# ---------------------------------------------------------------- cel mic
HOPM = ((258, 266, .50), (266, 274, .46), (274, 282, .40), (289, 296, .22), (317, 334, .47), (338, 347, .42), (347, 355, .30), (358, 364, .16), (364, 370, .16), (388, 396, .40), (396, 404, .40), (404, 412, .40))
_MX = tr((258, 3.30), (282, MIC[0]), (328, MIC[0]), (334, 1.30), (338, 1.30), (355, .74), (388, .74), (412, 3.0)); _MY = tr((258, .10), (282, MIC[1]), (320, MIC[1]), (326, -.05), (330, -.45), (334, -1.25), (338, -1.25), (355, -2.80), (388, -2.80), (412, -2.60))


def mic(t):
    t = float(t) % FINAL; g = t + FINAL if t < 30 else t
    if not 258 <= g <= 412: return None
    q = dict(NOU); q.update(k=KM * .97, x=float(_MX(g)), y=float(_MY(g)), open=.6, smile=1.0, brow=.55, tilt=.30, armL=.5, armR=.5, pupil=1.1, iris=1.0, wide=0.0, blush=1.0); q["z"] = sum(4 * h * ((g - a) / (b - a)) * (1 - (g - a) / (b - a)) for a, b, h in HOPM if a < g < b)
    x, a = max(((g - b, .8 * h) for _, b, h in HOPM if b <= g), key=lambda v: -v[0], default=(99, 0)); q["sz"] = turtire(x, 4, min(.26, a)); q["air"] = ne(q["z"] / .2) * (1 - cerc_mic(t)); q["rz"] = -.75 * bump(g, 258, 279) + .35 * bump(g, 283, 287) + 1.1 * ne((g - 386) / 3) - .25 * bump(g, 300, 312)
    ras = bump(g, 345, 380); q["happy"] = max(ras, bump(g, 293, 299)); q["open"] = .5 + .55 * ras; q["armL"] = q["armR"] = .45 + .5 * max(bump(g, 284, 298), .8 * ras, float(np.clip(q["z"] * 2.2, 0, 1))); q["sz"] *= 1 + .05 * ras * math.sin(g * 1.35); q["lid"] = max(float(np.clip(1.25 - abs(g - c) / 1.6, 0, 1)) for c in (285, 306, 342)) * (1 - q["happy"])
    if g >= 338: q["rx"] = -.16 * bump(g, 340, 384)
    return q


_CERC = tr((311, 0), (315, .95), (328, .95), (334, 0))


def cerc_mic(t): t = float(t) % FINAL; return float(_CERC(t))


def ochi(q):
    """Mijlocul ochilor unui Blup, în lume (aproximativ), pentru privire."""
    c, s = math.cos(q["rz"]), math.sin(q["rz"]); return np.array((q["x"] + s * .9 * q["k"], q["y"] - c * .9 * q["k"], q["z"] + 1.245 * q["k"] * q["sz"]))


UITE_MARE = ((29, "cam"), (41, "zid"), (56, "cam"), (113, "zid"), (127, "cam"), (185, "zid"), (199, "cam"), (257, "zid"), (274, "mic"), (281, "zid"), (290, "mic"), (302, "cam"))
UITE_MIC = ((258, "mare"), (283, "zid"), (289, "cam"), (300, "mare"), (314, "cam"), (338, "mare"), (386, "cam"))


def privire(q, lista, t, tinte):
    """Încotro se uită, în spațiul capului: trece lin de la o țintă la alta."""
    k = max([n for n, (a, _) in enumerate(lista) if a <= t], default=0); p = tinte(lista[k][1])
    if k: w = ne((t - lista[k][0]) / 3.5); p = tinte(lista[k - 1][1]) * (1 - w) + p * w
    d = p - ochi(q); d /= np.linalg.norm(d) + 1e-9; c, s = math.cos(q["rz"]), math.sin(q["rz"]); x, y = c * d[0] + s * d[1], -s * d[0] + c * d[1]
    return float(np.clip(.95 * x + (.9 * np.sign(x) * y if y > 0 else 0), -.60, .60)), float(np.clip(d[2] - .20, -.44, .58))


# ---------------------------------------------------------------- publicul, confetti
def oaia(i, t):
    """Oițele sar de bucurie după fiecare trecere: (cât sar, turtirea, vesele?, legănat)."""
    g = roata(t); z, sz, v = 0.0, 1.0, False
    for e, n, h in (*((t_ + 11, 3, .55) for t_ in TREC), (LIPIT - FINAL + 2, 1, .35), (LIPIT - FINAL + 14, 3, .22)):
        s = e + (i * 5) % 7
        for j in range(n):
            a = s + 10 * j; u = (g - a) / 9
            if 0 < u < 1: z = 4 * h * (1 - .25 * j) * u * (1 - u); sz = 1 + .10 * math.sin(math.pi * u)
            x = g - a - 9
            if 0 <= x < 4: sz = 1 - .16 * math.sin(math.pi * x / 4)
        if s - 2 <= g < s + 10 * n + 8 and (n == 3): v = True
    return z, sz, v, .06 * math.sin(2 * math.pi * g / FINAL * 8 + i * 1.3)


def _confetti():
    g = np.random.default_rng(31); o = []
    for n, t in enumerate(TREC):
        for i in range(46):
            s = 1 if i % 2 else -1; o.append(dict(n=n, t=t + 8 + g.uniform(0, 3), p=(s * 2.75, g.uniform(.9, 2.8), .7), v=(-s * g.uniform(.6, 5.6), g.uniform(-.4, 1.6), g.uniform(5.0, 9.5)), w=g.uniform(-9, 9, 3), f=g.uniform(0, 6.28), k=g.uniform(.75, 1.25), c=int(g.integers(4))))
    return o


CONF = _confetti()


def confetti(d, t):
    a = (roata(t) - d["t"]) / FPS
    if not 0 <= a < 2.1: return None
    e = (1 - math.exp(-2.1 * a)) / 2.1; z = d["p"][2] + (d["v"][2] + 1.5) * e - 1.5 * a; k = d["k"] * ne(a * 9) * ne((2.1 - a) / .4) * ne((z - .1) / .25)
    return (d["p"][0] + d["v"][0] * e + .12 * math.sin(4 * a + d["f"]), d["p"][1] + d["v"][1] * e, max(.1, z)), k, tuple(d["f"] + w * a for w in d["w"])


# ---------------------------------------------------------------- filmul
def shots(): return [dict(n="zid", a=0, b=FINAL)]


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii). „b” = Blup, „m” = cel mic."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


def turtit(k):
    """Lipit de geam: partea din față se face plată, iar corpul se lățește."""
    if abs(k) < .01: return None

    def g(v):
        v = v.copy(); x, z = v[:, 0], v[:, 2] - .97; a = np.arctan2(z, x); r = np.hypot(x, z); s = 1 + k * (.13 + .030 * np.clip(r / 1.0, 0, 1) * (np.sin(3 * a + .5) + .8 * np.sin(5 * a - .6))); y = v[:, 1] * (1 - .52 * k); yf = -.98 + .74 * max(k, 0)
        z = z - .13 * max(k, 0) * np.clip(1 - (x / 1.12) ** 2, 0, 1) * np.clip((-.25 - z) / .60, 0, 1)
        if k > 0: d = np.maximum(yf - y, 0); y = np.where(y < yf, yf - .035 * (1 - np.exp(-d / .25)), y)
        return np.stack([x * s, y, .97 + z * s], 1)
    return g


_PALME = tr((-51, 0), (-48, 1), (9, 1), (16, .25), (19, 0))


def palme(B, k):
    """Palmele lipite de geam, cu degetele răsfirate, de o parte și de alta a capului."""
    o = []
    for l in (-1, 1):
        a, h0 = B.arm_pts(l, .85, 0.0); h = h0 + (np.array((l * 1.00, -.86, 1.92 + .06 * l)) - h0) * k; L = float(np.linalg.norm(h - a)); d0 = (h0 - a) / np.linalg.norm(h0 - a); t1 = d0 + (np.array((l * .20, -.05, 1.0)) - d0) * k; t1 /= np.linalg.norm(t1); Q = hermite(a, d0 * L * 1.2, h, t1 * L * .7, 18); o.append((l, Q, np.linspace(.125, .145, 18), palma(h, t1, k=.9 * k, parte=-l, desf=1.35)))
    return o


class Scene(P.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import bpy
        import arena as A
        import blup as B
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.A, s.bpy, s.M, s.V = B, L, A, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = A.construieste(sc, dens); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22
        s.b = B.Blup(c); s.b.colour("roz"); s.m1 = B.Blup(c, "micul"); s.m1.colour(GALBEN); s.ai = [o for b in (s.b, s.m1) for o in (*b.parts.values(), *b.eyes)]; s.key = L.key(sc, c, s.ai, 230); s.key.data.size = 3.4
        ms = {(f, n): A.placa(f"conf_{f}_{n}", [(lambda q: (q - (q.max(0) + q.min(0)) / 2) * .105)(B.contur(f))], .035, A.burete(n), .010, 1) for f, _, _ in ZIDURI[:3] for n in ("galben", "albastru", "portocaliu", "turcoaz")}
        s.cf = [(L.obj(c, "confetti", ms[ZIDURI[d["n"]][0], ("galben", "albastru", "portocaliu", "turcoaz")[d["c"]]], (0, 0, -60)), d) for d in CONF]

    def misca(s, o, fel, f, chei=("location",)):
        """Un lucru care se mișcă, cu neclaritatea lui: fel(t) → {location, rotation_euler, scale}."""
        o.animation_data_clear(); x = fel(f)
        for d in ((-.25, .25, 0) if s.blur else (0,)):
            y = (fel(f + d) or x) if d else x
            for k, v in y.items(): setattr(o, k, v)
            if s.blur:
                for k in chei: o.keyframe_insert(k, frame=f + d)

    def frame(s, f, balls=None, say=None, h=.02):
        B, L, r = s.B, s.L, s.r; t = float(f % FINAL); g = roata(t); v = say.get(f % FINAL) if say else None; q, qm = mare(t), mic(t); cm = cam(t)
        i = min([n for n in range(4) if zid_y(n, t) is not None], key=lambda n: abs(zid_y(n, t)) if zid_y(n, t) > -1.5 else 99, default=0); yz = zid_y(i, t); tinte = dict(cam=np.array(cm[0]), zid=np.array((MIC[0] if i == 3 else 0, 8.0 if yz is None else max(yz, 1.2), 1.3)), mic=ochi(qm) if qm else np.array((3.0, 0, .7)), mare=ochi(q)); T = lambda n: tinte[n]  # noqa: E731
        if ACASA <= g < LOV: q["lx"], q["lz"] = privire(q, UITE_MARE, g, T)
        p = s.poza_mica(q); fo, kf = forma_lui(t); p.brate = max(0.0, 1 - 1.5 * kf); p.post = turtit(float(_TURTIT(g))) if g < 26 else turtit(1.25 * ne((g - LIPIT + 1.6) / 1.6)) if g > LIPIT - 1.6 else None
        kp = float(_PALME(g if g < LOV else g - FINAL)); pm = None
        if kp > .03: p.brat = palme(B, kp); p.lipire = .03
        if qm: gm = t + FINAL if t < 30 else t; qm["lx"], qm["lz"] = privire(qm, UITE_MIC, gm, T); pm = s.poza_mica(qm); pm.brate = max(0.0, 1 - 1.5 * cerc_mic(t))
        if v:
            vo, vw, vr, k = v[1]; x = p if v[0] == "b" else pm
            if x: x.open += (vo - x.open) * k; x.width += (vw - x.width) * k; x.round += (vr - x.round) * k; x.open, x.round = float(np.clip(x.open, 0, 1.6)), float(np.clip(x.round, 0, 1))
        B.forma(fo, kf); s.b.aseaza_ochii(); s.pune(s.b, f, lambda x: mare(x % FINAL) if not (f % FINAL == 0 and x < f) else mare(x), p, h); B.forma()
        for o in (*s.m1.parts.values(), *s.m1.eyes): o.hide_render = pm is None
        if pm: km = cerc_mic(t); B.forma("cerc" if km else None, km); s.m1.aseaza_ochii(); s.pune(s.m1, f, lambda x: mic(x), pm, max(h * 1.5, .03)); B.forma()
        else: s.m1.root.animation_data_clear(); s.m1.root.location = (0, 0, -60)
        # zidurile
        for n, e in enumerate(r["ziduri"]):
            y = zid_y(n, t)
            if y is None: e.animation_data_clear(); e.location = (0, 0, -40); continue
            s.misca(e, lambda x, n=n, y=y: dict(location=(0, y if zid_y(n, x) is None else zid_y(n, x), zid_z(n, x) + .02 * abs(math.sin(x * .8 + n))), rotation_euler=(zid_inclinat(n, x), 0, 0)), f, ("location", "rotation_euler"))
        # oițele, semnele de deasupra porții, confetti, stegulețele, baloanele
        for n, (ro, calm, vesel) in enumerate(r["oite"]):
            x0, y0, k, z0 = s.A.LOCURI[n]; z, sz, ve, ry = oaia(n, t); ro.location = (x0, y0, z0 + .27 + z * k); u = 1 / math.sqrt(sz); ro.scale = (k * u, k * u, k * sz); ro.rotation_euler = (0, ry, math.atan2(x0, 8.0 + y0) * -.9)
            for o in calm: o.hide_render = ve
            for o in vesel: o.hide_render = not ve
        for n, o in enumerate(r["semne"]): e = (*TREC, 306)[n]; k = 1 + .30 * bump(g, e - 22, e + 6, 3) * (1 + .35 * math.sin(g * .9)); o.scale = (k,) * 3
        for o, d in s.cf:
            x = confetti(d, t)
            if x is None or x[1] < .02: o.animation_data_clear(); o.location = (0, 0, -60); continue
            s.misca(o, lambda y, d=d, x=x: (lambda z: dict(location=z[0], rotation_euler=z[2], scale=(z[1],) * 3))(confetti(d, y) or x), f, ("location", "rotation_euler"))
        for n, (o, _) in enumerate(r["steaguri"]): o.rotation_euler.x = .22 * math.sin(2 * math.pi * g / FINAL * 14 + n * .8)
        for o, (x, y, z), w in r["baloane"]: o.location = (x + .10 * math.sin(2 * math.pi * g / FINAL * 5 + w), y, z + .07 * math.sin(2 * math.pi * g / FINAL * 7 + 2 * w)); o.rotation_euler = (0, .06 * math.sin(2 * math.pi * g / FINAL * 5 + w), 0)
        c = np.array((q["x"], q["y"], q["z"] + 1.0)); L.aim(s.key, tuple(c + np.array((-2.6, -4.8, 3.2))), tuple(c)); fata = c + np.array((0, -.8 * (g >= ACASA), 0)); L.camera(s.sc, *cm[:2], cm[2], tuple(fata), 3.2 if g < ACASA else 5.6); s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); ap.add_argument("--fin", type=float, default=.02); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
