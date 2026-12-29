"""„Zidul cu forme 2”: aceeași arenă, seara, iar găurile din ziduri luminează ca neonul: romb, oval, dreptunghi. Copilul spune forma,
Blup o ia („pop!”) și trece. Al patrulea zid nu are nicio gaură: Blup încearcă repede toate cele trei forme, strânge din ochi și… BUF.
În zid rămâne o gaură chiar în forma lui. „Ce formă e asta?”, întreabă cel mic. „E Blup!” Zidul pleacă pe lângă cameră, iar în spatele
lui vine deja rombul: filmul se leagă singur.
16 s la 24 cadre/s, pe tact de 120 de bătăi (12 cadre). Zidurile ajung la Blup exact pe bătaie.

  python zid2.py cadre - DIR 0:384:20 [--w 1080 --h 1920 --spp 12 --lang x|en --voci DIR]"""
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
import zid as Z1  # noqa: E402
from amestec import NOU  # noqa: E402
from arena_noapte import LOCURI, NEON, ZIDURI  # noqa: E402
from cadou import hermite, palma  # noqa: E402
from pat import ne, turtire  # noqa: E402
from tobogan import FPS, frames, spune, tr  # noqa: E402
from zid import GALBEN, bump, ochi, privire  # noqa: E402

FINAL = 384
VOCI = ("forme2", "forme")
TREC = (36, 108, 180)  # mijlocul zidului e exact la el
POP = tuple(t - 12 for t in TREC)  # ia forma
SPAIMA = (("romb", 228), ("oval", 240), ("dreptunghi", 252))  # încearcă pe rând tot ce a învățat
BUF, SPART = 276, 274  # zidul fără gaură trece peste el; de aici se vede gaura
APRINS = 299  # se aprinde neonul din jurul găurii lui
INTRA, IESE = 348, 364  # sare în gaura lui și se potrivește; sare înapoi
YZ = -.95  # unde se oprește al patrulea zid
SAY = (("romb", "b", 11), ("ceurmeaza", "b", 39), ("oval", "b", 91), ("si", "b", 111), ("dreptunghi", "b", 163), ("faraforma", "b", 198), ("romb2", "b", 227), ("oval2", "b", 239), ("dreptunghi2", "b", 251), ("ceforma", "m", 292), ("eblup", "b", 346))


# ---------------------------------------------------------------- camera
_CAM = ((0, (-.55, -7.4, 3.15), (.10, 0, 1.74)), (12, (-.50, -7.3, 3.0), (.06, 0, 1.70)), (24, (-.42, -7.0, 2.45), (0, 0, 1.52)), (36, (-.30, -7.2, 2.10), (0, 0, 1.46)), (50, (.05, -7.8, 2.55), (0, 0, 1.52)), (62, (.45, -7.9, 3.60), (.02, 0, 1.74)), (84, (.55, -7.6, 3.50), (.02, 0, 1.68)), (96, (.50, -7.2, 2.70), (.02, 0, 1.48)),
        (108, (.40, -7.2, 2.10), (.02, 0, 1.42)), (121, (.08, -7.8, 2.45), (0, 0, 1.50)), (133, (-.45, -7.9, 3.60), (-.02, 0, 1.74)), (156, (-.55, -7.6, 3.50), (-.02, 0, 1.68)), (168, (-.48, -7.2, 2.70), (-.02, 0, 1.48)), (180, (-.36, -7.2, 2.10), (-.02, 0, 1.42)), (193, (-.05, -7.8, 2.45), (0, 0, 1.50)), (204, (0, -7.8, 3.45), (0, 0, 1.72)),
        (228, (0, -7.2, 3.25), (0, 0, 1.62)), (256, (0, -7.1, 3.0), (0, 0, 1.56)), (268, (0, -8.4, 2.45), (0, 0, 1.52)), (276, (0, -9.4, 2.35), (0, 0, 1.54)), (300, (0, -9.8, 2.35), (0, 0, 1.54)), (342, (0, -9.5, 2.30), (0, 0, 1.54)), (362, (0, -9.4, 2.25), (0, 0, 1.54)), (373, (-.25, -7.9, 2.35), (.04, 0, 1.56)), (384, (-.55, -7.4, 3.15), (.10, 0, 1.74)))
_CT = [tr(*((f, (*a, *b)[i]) for f, a, b in _CAM)) for i in range(6)]
SOC = (*((t + 12, .030) for t in TREC), (BUF, .150), (INTRA, .035), (IESE + 8, .025))  # tremuratul camerei


def cam(t):
    g = float(t) % FINAL; v = [float(c(g)) for c in _CT]; s = 0.0
    for e, a in SOC:
        x = g - e
        if 0 <= x < 18: s += a * math.exp(-x / 3.4) * math.cos(x * 1.55)
    return (v[0] + .4 * s, v[1], v[2] + s), (v[3] + .4 * s, v[4], v[5] + s), 42


# ---------------------------------------------------------------- zidurile
_ZT = ((-72, 17.8), (-64, 16.2), (-50, 13.0), (-24, 6.9), (-10, 2.95), (-4, 1.10), (0, 0), (4, -1.10), (8, -3.4), (12, -7.6), (15, -12.0))  # față de trecere
_Z = [tr((-86, 17.8), (-76, 16.2), (-40, 11.0), (-12, 6.55), (0, 5.2), (10, 4.10), (20, 2.90), (28, 1.80), (32, 1.05), (36, 0), (40, -1.10), (44, -3.4), (48, -7.6), (51, -12.0))] + [tr(*((t + f, y) for f, y in _ZT)) for t in TREC[1:]]
_Z.append(tr((TREC[2] + 4, 17.8), (TREC[2] + 14, 16.2), (222, 12.0), (252, 6.1), (264, 3.0), (270, 1.50), (274, .52), (BUF, 0), (279, -.80), (282, -1.20), (286, -.88), (291, -.97), (297, YZ), (362, YZ), (366, -1.30), (370, -2.70), (374, -5.60), (378, -9.8), (380, -12.0)))
_VZ = ((-86, 51), (TREC[1] - 72, TREC[1] + 15), (TREC[2] - 72, TREC[2] + 15), (TREC[2] + 4, 380))
_SUS = tr((0, -3.75), (4.5, .20), (6.5, -.06), (9, 0))  # fiecare zid se ridică din podea, la poartă


def _g(i, t): t = float(t) % FINAL; return t - FINAL if i == 0 and t > 200 else t


def zid_y(i, t):
    """Unde e zidul i pe drum; None = nu se vede. Primul pornește spre sfârșitul filmului, ascuns de al patrulea."""
    g = _g(i, t); a, b = _VZ[i]; return float(_Z[i](g)) if a <= g <= b else None


def zid_z(i, t):
    """Iese din podea la poartă; când trece de Blup se ridică puțin, ca să treacă prin gaura lui și camera."""
    y = zid_y(i, t) or 0.0; return float(_SUS(_g(i, t) - _VZ[i][0])) + .55 * ne((-y - 1.3) / 4.0)


def zid_inclinat(i, t):
    """Se apleacă puțin când pornește și când se oprește: e din burete."""
    g = _g(i, t); a = .012 * math.sin(g * .55 + i)
    if i == 3: x = g - 280; a = a * (x < 0) + (.10 * math.exp(-x / 6) * math.sin(x * .62) if 0 <= x < 40 else 0.0) - .10 * bump(g, 362, 372, 4)
    return a


# ---------------------------------------------------------------- Blup
HOP = tuple(h for t in TREC for h in ((t - 9, t + 9, .36), (t + 12, t + 18, .20))) + tuple((p - 4, p + 4, .13) for _, p in SPAIMA) + ((267, 285, .36),)
ATER = tuple(sorted((b, .22 if h > .3 else .14 if h > .15 else .10) for _, b, h in HOP)) + ((372, .22),)
CLIP = (62, 80, 122, 134, 152, 196, 312, 326, 378)
_K = dict(
    open=tr((0, .55), (8, .65), (22, .7), (30, .95), (40, .9), (50, .4), (62, .30), (88, .28), (94, .7), (104, .95), (112, .8), (122, .4), (134, .28), (160, .28), (166, .7), (176, .95), (186, .9), (191, .4), (195, .5), (201, .95), (224, .8), (258, .9), (264, 1.15), (268, .40), (285, .38), (291, .30), (300, .30), (312, .42), (326, .35), (336, .75), (344, .9), (360, 1.0), (372, .7), (384, .55)),
    round=tr((0, .55), (6, .35), (12, 0), (50, 0), (60, .5), (88, .5), (92, 0), (122, 0), (132, .5), (160, .5), (164, 0), (193, 0), (198, .85), (222, .5), (228, .3), (258, .4), (264, .7), (268, 0), (286, 0), (290, .75), (308, .7), (322, .5), (332, .1), (338, 0), (376, 0), (384, .55)),
    brow=tr((0, .9), (10, .5), (36, .4), (52, .6), (62, .95), (90, .95), (96, .5), (108, .4), (124, .6), (134, .95), (162, .95), (168, .5), (180, .4), (189, .5), (198, 1.15), (262, 1.1), (268, -1.3), (286, -1.2), (290, .95), (312, .9), (330, 1.0), (338, .6), (366, .5), (378, .8), (384, .9)),
    tilt=tr((193, 0), (199, .85), (262, .95), (268, .95), (285, .9), (290, .45), (314, .35), (332, 0)), pupil=tr((0, .86), (12, 1.06), (191, 1.06), (198, .72), (262, .68), (288, .72), (304, .92), (330, 1.06), (374, 1.06), (384, .86)), wide=tr((0, .7), (10, .1), (56, .1), (62, .45), (88, .45), (94, .1), (128, .1), (134, .45), (160, .45), (166, .1), (192, .1), (198, 1.0), (240, .7), (262, 1.0), (267, 0), (287, 0), (291, .55), (304, .25), (314, 0), (374, 0), (384, .7)),
    width=tr((264, 1.0), (268, 1.22), (285, 1.22), (289, 1.0)), smile=tr((191, 1.0), (198, .2), (262, .1), (267, -.75), (285, -.70), (290, .3), (296, .5), (312, .7), (334, 1.0)),
    armL=tr((0, .85), (10, .75), (22, .9), (32, .9), (44, .6), (56, .5), (62, .80), (88, .80), (94, .9), (104, .9), (116, .6), (128, .5), (134, .80), (160, .80), (166, .9), (176, .9), (185, .5), (193, .45), (199, .85), (222, .62), (258, .8), (264, .95), (296, .75), (304, .35), (330, .45), (340, .8), (370, .75), (378, .75), (384, .85)),
    armR=tr((0, .80), (10, .75), (22, .9), (32, .9), (44, .6), (52, .85), (60, .80), (88, .80), (94, .9), (104, .9), (116, .6), (124, .85), (132, .80), (160, .80), (166, .9), (176, .9), (185, .5), (193, .45), (199, .95), (222, .70), (258, .8), (264, .95), (296, .75), (304, .30), (330, .55), (340, .8), (370, .75), (378, .7), (384, .80)))
UITA = ((-12, 7, .50), (46, 55, .60), (118, 127, -.60), (188, 195, .72), (232, 236, -.22), (244, 248, .22))  # se uită peste umăr la zid
ASTEAPTA = ((60, 88), (132, 160))  # se apleacă spre copil și așteaptă răspunsul
_FT = [(ZIDURI[i][0], tr((p - 1.5, 0), (p + 2.2, 1), (t + 6, 1), (t + 10, 0)), p - 1.5, t + 10) for i, (p, t) in enumerate(zip(POP, TREC))] + [(n, tr((p - 1.5, 0), (p + 1.6, 1), (p + 6.5, 1), (p + 9.8, 0)), p - 1.5, p + 9.8) for n, p in SPAIMA]
_POP = tr((-6, 1), (-2, .76), (1.5, 1.13), (4, .95), (7, 1))
_POPM = tr((-4, 1), (-1.5, .84), (1.5, 1.09), (4, .97), (6, 1))
_TADA = tr((262, 0), (269, 1), (288, 1), (298, 0), (341, 0), (347, 1), (364, 1), (371, 0))  # brațele lungi, sus, cu degetele răsfirate


def _ciclic(a, b, r, g): return max(bump(g, a, b, r), bump(g - FINAL, a, b, r))


def forma_lui(t):
    """Ce formă are corpul și cât din ea: (nume, k)."""
    g = float(t) % FINAL
    for n, k, a, b in _FT:
        if a < g < b: return n, .97 * float(k(g))
    return None, 0.0


def sus(g):
    """Cât de sus și cât de în față e: săriturile, plus saltul în gaura lui și înapoi."""
    z = sum(4 * h * ((g - a) / (b - a)) * (1 - (g - a) / (b - a)) for a, b, h in HOP if a < g < b); y = 0.0
    if 342 < g < INTRA: u = (g - 342) / (INTRA - 342); y = YZ * u; z = .30 * u + 4 * .34 * u * (1 - u)
    elif INTRA <= g <= IESE: y, z = YZ, .30
    elif IESE < g < 372: u = (g - IESE) / (372 - IESE); y = YZ * (1 - ne(u)); z = .30 * (1 - u) + 4 * .30 * u * (1 - u)
    return y, z


def mare(t):
    g = float(t) % FINAL; q = dict(NOU); q.update(blush=1.0, k=1.0, iris=1.0, smile=1.0)
    for k, c in _K.items(): q[k] = float(c(g))
    fo, kf = forma_lui(g); ta = float(_TADA(g)); y, z = sus(g); q["x"] = .03 * math.sin(2 * math.pi * g / FINAL * 8) * (1 - ta); q["y"], q["z"] = y, z; q["air"] = ne(z / .25) * (1 - kf) * (1 - .85 * ta) * (not INTRA <= g <= IESE)
    x, a = max(((g - f, a) for f, a in ATER if f <= g), key=lambda v: -v[0], default=(99, 0)); q["sz"] = turtire(x, 5, a)
    for a, _, h in (*HOP, (342, 0, .4), (IESE, 0, .3)): q["sz"] *= 1 - .45 * h * ne((g - a + 4) / 3) * (1 - ne((g - a) / 1.5))  # se ghemuiește înainte de săritură
    for p in POP: q["sz"] *= float(_POP(g - p))
    for _, p in SPAIMA: q["sz"] *= float(_POPM(g - p))
    if INTRA <= g <= IESE - 4: x = g - INTRA; q["sz"] = 1 + .035 * math.exp(-x / 3) * math.cos(x * 1.3)
    q["sz"] *= 1 + .012 * math.sin(2 * math.pi * g / FINAL * 16) * (1 - ta); q["rz"] = sum(a * _ciclic(s, e, 3.0, g) for s, e, a in UITA); q["ry"] = .05 * math.sin(2 * math.pi * g / FINAL * 10) * (1 - kf) * (1 - ta)
    q["happy"] = max(max(ne((g - e - 7) / 3) * (1 - ne((g - e - 15) / 3)) for e in TREC), bump(g, 351, 361)); q["rx"] = sum(.13 * bump(g, a, b, 4) for a, b in ASTEAPTA) + .05 * bump(g, 201, 224, 4); q["y"] -= sum(.16 * bump(g, a, b, 4) for a, b in ASTEAPTA); q["ry"] += sum(k * .10 * bump(g, a, b, 4) for (a, b), k in zip(ASTEAPTA, (1, -1)))
    for a, b in ASTEAPTA: q["sz"] *= 1 - .055 * bump(g, a, b, 2) * abs(math.sin(math.pi * (g - 60) / 6))
    q["lid"] = max(float(np.clip(1.25 - abs(g - c) / 1.6, 0, 1)) for c in CLIP) * (1 - q["happy"])
    st = ne((g - 264.5) / 2.5); q["doi"] = 1.0; q["lidL"], q["lidR"] = (max(q["lid"], st * (1 - ne((g - e) / 2.2)), 0) if g < 320 else q["lid"] for e in (288, 294))  # strânge din ochi la BUF, apoi îi deschide pe rând
    if q["lidL"] < .02: q["lidL"] = -.30 * q["wide"]
    if q["lidR"] < .02: q["lidR"] = -.30 * q["wide"]
    v = bump(g, 200, 222, 2) + bump(g, 258, 266, 2); q["armL"] += .07 * v * math.sin(g * 1.7); q["armR"] += .07 * v * math.sin(g * 1.7 + 1.4); q["wob"] = .035 * bump(g, 199, 222, 3) + .05 * math.exp(-max(0, g - BUF) / 5) * (g >= BUF); q["wph"] = g * 1.9; q["ta"] = ta; return q


def palme(B, k):
    """Brațele ridicate în lături, în planul corpului, cu degetele răsfirate: conturul care rămâne în zid."""
    o = []
    for l in (-1, 1):
        a, h0 = B.arm_pts(l, .90, 0.0); h = h0 + (np.array((l * 1.30, -.03, 1.90)) - h0) * k; a = a + (np.array((l * .90, -.03, .92)) - a) * k; L = float(np.linalg.norm(h - a)); d0 = (h0 - a) / np.linalg.norm(h0 - a); t1 = d0 + (np.array((l * .42, 0, 1.0)) - d0) * k; t1 /= np.linalg.norm(t1); Q = hermite(a, d0 * L * 1.0, h, t1 * L * .8, 16); o.append((l, Q, np.linspace(.135, .155, 16), [(np.asarray(u) * 1.0, u + (np.asarray(v) - np.asarray(u)) * 1.12, ra * 1.12, rb * 1.12) for u, v, ra, rb in palma(h, t1, k=.95 * k, parte=-l, desf=1.45)]))
    return o


def gaura_blup(B, plus=.085, pas=.01):
    """Conturul găurii lăsate de Blup: umbra lui dreaptă pe zid, cu brațele sus, mărită puțin; bucățile de burete prea subțiri dispar, colțurile se rotunjesc."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt as edt
    from scipy.ndimage import gaussian_filter
    from skimage.measure import find_contours
    B.forma(); p = B.Pose(open=.5, armL=.9, armR=.9); p.brat = palme(B, 1.0); p.lipire = .03; v, f, *_ = B.build_body(p, .03); v = B.deform(v, p); w, h = int(4.8 / pas), int(3.4 / pas); im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); X = np.stack([(v[:, 0] + 2.4) / pas, (v[:, 2] + .4) / pas], 1)
    for t in X[f].reshape(len(f), 6): d.polygon([tuple(t[:2]), tuple(t[2:4]), tuple(t[4:])], fill=255)
    m = np.asarray(im) > 0; g = edt(~m) * pas < plus; b = edt(~g) * pas > .075; g = edt(~b) * pas > .075  # buretele mai subțire de 15 cm nu rămâne
    q = edt(g) * pas > .06; g = edt(~q) * pas <= .06; c = max(find_contours(gaussian_filter(g.astype(np.float32), 3.0), .5), key=len)[:-1] * pas; c = np.stack([c[:, 1] - 2.4, c[:, 0] - .4 + .30], 1)
    z = np.vstack([c, c[:1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(z, axis=0), axis=1))]; u = np.linspace(0, l[-1], 260, endpoint=False); c = np.stack([np.interp(u, l, z[:, k]) for k in (0, 1)], 1); s = (c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]).sum(); return c if s > 0 else c[::-1]


# ---------------------------------------------------------------- cel mic
KM = .54
HOPM = ((284, 292, .50), (292, 300, .42), (350, 356, .26), (358, 363, .42), (363, 369, .48))
_MX = tr((284, -3.1), (292, -1.80), (300, -.95), (358, -.95), (363, -2.3), (369, -3.9)); _MY = tr((284, -2.05), (300, -2.30), (369, -2.30))


def mic(t):
    """Cel mic vine în fața zidului spart și întreabă; pleacă înainte să pornească zidul."""
    g = float(t) % FINAL
    if not 284 <= g <= 369: return None
    q = dict(NOU); q.update(k=KM, x=float(_MX(g)), y=float(_MY(g)), smile=1.0, brow=.6, tilt=.15, armL=.45, pupil=1.1, iris=1.0, wide=0.0, blush=1.0); q["z"] = sum(4 * h * ((g - a) / (b - a)) * (1 - (g - a) / (b - a)) for a, b, h in HOPM if a < g < b)
    x, a = max(((g - b, .8 * h) for _, b, h in HOPM if b <= g), key=lambda v: -v[0], default=(99, 0)); q["sz"] = turtire(x, 4, min(.26, a)); q["air"] = ne(q["z"] / .2); ras = bump(g, 349, 364, 2); q["happy"] = ras; q["open"] = .42 + .6 * ras; q["rz"] = .55 * bump(g, 286, 303) + .22 * bump(g, 303, 340) + .60 * bump(g, 341, 356) - .9 * ne((g - 356) / 3)
    q["armR"] = .88 + .08 * bump(g, 300, 336); q["armL"] = .72 + .18 * ras + .10 * bump(g, 286, 299)  # brațele stau ridicate: unul lăsat jos, întins spre Blup, arată ca un ciot
    q["sz"] *= 1 + .06 * bump(g, 309, 340, 2) * abs(math.sin(math.pi * (g - 312) / 12))  # tresaltă pe bătaie cât așteaptă răspunsul
    q["sz"] *= 1 + .05 * ras * math.sin(g * 1.35); q["lid"] = max(float(np.clip(1.25 - abs(g - c) / 1.6, 0, 1)) for c in (304, 332)) * (1 - q["happy"]); q["ry"] = -.07 * bump(g, 302, 338); return q


UITE_MARE = ((-12, "zid"), (5, "cam"), (45, "zid"), (55, "cam"), (117, "zid"), (127, "cam"), (187, "zid"), (196, "cam"), (232, "zid"), (236, "cam"), (244, "zid"), (248, "cam"), (300, "stanga"), (307, "dreapta"), (315, "mic"), (331, "cam"), (374, "zid"))
UITE_MIC = ((284, "mare"), (302, "gaura"), (311, "cam"), (341, "mare"), (358, "cam"))


# ---------------------------------------------------------------- publicul, confetti, firimiturile
def animal(i, t):
    """Publicul sare de bucurie după fiecare trecere și la „E Blup!”; la BUF încremenește: (cât sar, turtirea, vesele?, legănat, bețișorul)."""
    g = float(t) % FINAL; z, sz, v = 0.0, 1.0, False
    for e, n, h in (*((t_ + 9, 3, .55) for t_ in TREC), (INTRA + 2, 2, .50)):
        s = e + (i * 5) % 7
        for j in range(n):
            a = s + 10 * j; u = (g - a) / 9
            if 0 < u < 1: z = 4 * h * (1 - .25 * j) * u * (1 - u); sz = 1 + .10 * math.sin(math.pi * u)
            x = g - a - 9
            if 0 <= x < 4: sz = 1 - .16 * math.sin(math.pi * x / 4)
        if s - 2 <= g < s + 10 * n + 6: v = True
    k = 1 - bump(g, BUF - 2, INTRA, 6); return z, sz, v, .06 * k * math.sin(2 * math.pi * g / 48 + i * 1.3), .10 + (.12 + .40 * k) * math.sin(2 * math.pi * g / 24 + (i % 2) * math.pi)


def _confetti():
    g = np.random.default_rng(31); o = []
    for n, t in enumerate((*TREC, INTRA - 6)):
        for i in range(46):
            s = 1 if i % 2 else -1; y = g.uniform(.9, 2.8) if n < 3 else g.uniform(-3.6, -1.9); o.append(dict(n=n, t=t + 8 + g.uniform(0, 3), p=(s * (2.75 if n < 3 else 2.1), y, .7), v=(-s * g.uniform(.6, 5.6) * (1 if n < 3 else .72), g.uniform(-.4, 1.6), g.uniform(5.0, 9.5)), w=g.uniform(-9, 9, 3), f=g.uniform(0, 6.28), k=g.uniform(.75, 1.25), c=int(g.integers(4))))
    return o


CONF = _confetti(); CULC = ("galben", "aqua", "roz", "portocaliu"); VIATA = (1.75, 1.75, 1.75, 1.20)  # cât trăiește, în secunde: ultimul se stinge înainte de primul cadru


def confetti(d, t):
    a = ((float(t) - d["t"]) % FINAL) / FPS
    v = VIATA[d["n"]]
    if not 0 <= a < v: return None
    e = (1 - math.exp(-2.1 * a)) / 2.1; z = d["p"][2] + (d["v"][2] + 1.5) * e - 1.5 * a; k = d["k"] * ne(a * 9) * ne((v - a) / .35) * ne((z - .1) / .25)
    return (d["p"][0] + d["v"][0] * e + .12 * math.sin(4 * a + d["f"]), d["p"][1] + d["v"][1] * e, max(.1, z)), k, tuple(d["f"] + w * a for w in d["w"])


def _in_fata(d, FE):
    """Trece bucățica, văzută de la cameră, prin fața lui Blup sau a celui mic?"""
    for t, o, L_ in FE:
        x = firimitura(d, t)
        if x is None: continue
        p = np.asarray(x[0]) - o
        if any(p[1] < c[1] - o[1] and np.hypot(*(p * (c[1] - o[1]) / p[1] - (c - o))[[0, 2]]) < r for c, r in L_): return True
    return False


def _firimituri(G, n=64):
    """Bucățele de burete care sar din marginea găurii, spre cameră, cad pe drum și rămân până pleacă zidul. Nu trec prin fața fețelor
    (o bucată albă peste gură arată ca un dinte), nu se opresc lângă cel mic și nu se strâng grămadă."""
    g = np.random.default_rng(5); o = []; FE = []; J = []
    for t in range(SPART, 371, 2): q, m = mare(t), mic(t); FE.append((t, np.array(cam(t)[0]), [(np.array((q["x"], q["y"] - .7, q["z"] + 1.0)), .86)] + ([(np.array((m["x"], m["y"] - .35, m["z"] + .55)), .62)] if m else [])))
    while len(o) < n:
        i = len(o); p = G[int(g.integers(len(G)))]; d = p - np.array([0, 1.35]); d /= np.linalg.norm(d) + 1e-6; d = (dict(t=SPART + g.uniform(0, 1.6), p=np.array([p[0], -.45, p[1]]), v=np.array([d[0] * g.uniform(.6, 2.6), -g.uniform(1.2, 4.6), 1.4 + d[1] * g.uniform(.5, 2.4) + g.uniform(0, 2.2)]), w=g.uniform(-8, 8, 3), k=float(g.choice([.55, .8, 1.15, 1.6], p=[.3, .35, .25, .1])), f=i % 3, r=.05))
        j = np.asarray(firimitura(d, 340)[0])[:2]
        if np.hypot(j[0] + .95, j[1] + 2.30) < 1.0 or any(np.hypot(*(j - v)) < .24 for v in J) or _in_fata(d, FE): continue
        o.append(d); J.append(j)
    return o


def firimitura(d, t):
    g = float(t) % FINAL; a = (g - d["t"]) / FPS
    if a < 0 or g > 371: return None
    G_ = 9.0; r = .075 * d["k"]; z0, vz = d["p"][2], d["v"][2]; tc = (vz + math.sqrt(vz * vz + 2 * G_ * max(0, z0 - r))) / G_
    if a < tc: p = d["p"] + d["v"] * a - np.array([0, 0, .5 * G_ * a * a]); u = a
    else:  # sare o dată, puțin, apoi se oprește
        b = a - tc; tb = .26; h = 4 * .16 * (b / tb) * (1 - b / tb) if b < tb else 0.0; m = tc + .22 * (1 - math.exp(-b / .16)); p = d["p"] + d["v"] * m; p[2] = r + h; u = m
    return tuple(p), d["k"] * (1 - ne((g - 366) / 4)), tuple(d["w"] * u)


# ---------------------------------------------------------------- filmul
def shots(): return [dict(n="zid2", a=0, b=FINAL)]


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii). „b” = Blup, „m” = cel mic."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


class Scene(P.Scene):
    misca = Z1.Scene.misca

    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import bpy
        import arena as A
        import arena_noapte as N
        import blup as B
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.A, s.N, s.bpy, s.M, s.V = B, L, A, N, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.G4 = gaura_blup(B); s.r = N.construieste(sc, dens, s.G4); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22
        s.b = B.Blup(c); s.b.colour("roz"); s.m1 = B.Blup(c, "micul"); s.m1.colour(GALBEN); s.ai = [o for b in (s.b, s.m1) for o in (*b.parts.values(), *b.eyes)]; s.key = L.key(sc, c, s.ai, 190); s.key.data.size = 3.4; s.key.light_linking.blocker_collection = s.key.light_linking.receiver_collection; s.ram = []
        for col, e in (((.16, .62, 1.0), 230), ((1.0, .16, .62), 230)): o = L.light(sc, c, "AREA", e, (0, 4, 3), (0, 0, 1), 1.6, col); o.light_linking.receiver_collection = o.light_linking.blocker_collection = s.key.light_linking.receiver_collection; s.ram.append(o)  # două lumini din spate, albastră și roz: îl desprind de fundal; zidul care trece nu le întrerupe
        cf = {n: L.mat("conf_n_" + n, tuple(.85 * v for v in NEON[n]), .5, .1) for n in CULC}
        for m in cf.values(): b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value; b.inputs["Emission Strength"].default_value = .45; m.cycles.emission_sampling = "NONE"
        F_ = [(q - (q.max(0) + q.min(0)) / 2) * .095 for q in (B.contur(n) for n, _, _ in ZIDURI[:3])]
        ms = {(i, n): A.placa(f"confn_{i}_{n}", [q], .035, cf[n], .009, 1) for i, q in enumerate(F_) for n in CULC}; s.cf = [(L.obj(c, "confetti", ms[d["n"] if d["n"] < 3 else j % 3, CULC[d["c"]]], (0, 0, -60)), d) for j, d in enumerate(CONF)]
        sp = N.spuma(); fm = [L.rbox(*q, sp, .035, "firimitura", 2) for q in ((.17, .13, .12), (.12, .15, .10), (.20, .11, .13))]; s.fi = [(L.obj(c, "firimitura", fm[d["f"]], (0, 0, -60)), d) for d in _firimituri(s.G4)]

    def frame(s, f, balls=None, say=None, h=.02):
        B, L, r = s.B, s.L, s.r; t = float(f % FINAL); v = say.get(f % FINAL) if say else None; q, qm = mare(t), mic(t); cm = cam(t); bat = math.exp(-(t % 12) / 4.0)
        i = min([n for n in range(4) if zid_y(n, t) is not None and zid_y(n, t) > -1.5], key=lambda n: zid_y(n, t), default=0); yz = zid_y(i, t); yz = 8.0 if yz is None else yz; tinte = dict(cam=np.array(cm[0]), zid=np.array((0, max(yz, 1.2), 1.6)), mic=ochi(qm) if qm else np.array((-1.0, -2.3, .7)), mare=ochi(q), gaura=np.array((.35, -1.0, 1.75)), stanga=np.array((-1.5, -1.2, 1.9)), dreapta=np.array((1.5, -1.2, 1.9))); T = lambda n: tinte[n]  # noqa: E731
        q["lx"], q["lz"] = privire(q, UITE_MARE, t, T); q["lz"] += .10 * max(bump(t, a, b, 4) for a, b in ASTEAPTA); q["lidlow"] = .6 * bump(t, 268, 288, 2); p = s.poza_mica(q); fo, kf = forma_lui(t); p.brate = max(0.0, 1 - 1.5 * kf); pm = None
        if q["ta"] > .03: p.brat = palme(B, q["ta"]); p.lipire = .03
        if qm: qm["lx"], qm["lz"] = privire(qm, UITE_MIC, t, T); pm = s.poza_mica(qm)
        if v:
            vo, vw, vr, k = v[1]; x = p if v[0] == "b" else pm
            if x: x.open += (vo - x.open) * k; x.width += (vw - x.width) * k; x.round += (vr - x.round) * k; x.open, x.round = float(np.clip(x.open, 0, 1.6)), float(np.clip(x.round, 0, 1))
        B.forma(fo, kf); s.b.aseaza_ochii(); s.pune(s.b, f, mare, p, h); B.forma(); s.m1.aseaza_ochii()
        for o in (*s.m1.parts.values(), *s.m1.eyes): o.hide_render = pm is None
        if pm: s.pune(s.m1, f, mic, pm, max(h * 1.5, .03))
        else: s.m1.root.animation_data_clear(); s.m1.root.location = (0, 0, -60)
        # zidurile: al patrulea e plin până la BUF, apoi e cel cu gaura în forma lui Blup
        for n, (e, m, _) in enumerate(r["ziduri"]):
            j = min(n, 3); y = zid_y(j, t)
            if y is None or (n == 3 and t >= SPART) or (n == 4 and t < SPART): e.animation_data_clear(); e.location = (0, 0, -40); continue
            s.misca(e, lambda x, j=j, y=y: dict(location=(0, y if zid_y(j, x) is None else zid_y(j, x), zid_z(j, x) + .02 * abs(math.sin(x * .8 + j)) * (j < 3 or t < BUF)), rotation_euler=(zid_inclinat(j, x), 0, 0)), f, ("location", "rotation_euler"))
        for o in r["ziduri"][4][0].children:
            if o.name.startswith("neon"): o.hide_render = t < APRINS
        pr = 0.0 if t < APRINS else (.55, .90, .55, .85)[int(t - APRINS)] if t < APRINS + 4 else 1.0; ne_ = [.86 + .14 * bat] * 3 + [0.0, pr * (.86 + .14 * bat)]
        for (_, m, _), k in zip(r["ziduri"], ne_):
            if m: s.N.aprinde(m, k)
        ln = r["lumini"]["neon"]; k = 0.0
        if yz < 9 and (i < 3 or t >= APRINS): col = NEON[ZIDURI[i][2]]; ln.data.color = col; k = ne_[i if i < 3 else 4]; L.aim(ln, (0, yz - .42, 1.55), (0, yz - 3.2, .95))
        ln.data.energy = 95 * k * ne((9 - yz) / 3)
        sm = [ne((t - t_ - 5) / 3) * (1 - ne((t - 372) / 6)) for t_ in TREC]
        for (m, _, _), k in zip(r["semne"], sm): s.N.aprinde(m, k)
        # publicul, becurile, reflectoarele, baloanele
        for n, (ro, calm, vesel, bt) in enumerate(r["public"]):
            x0, y0, k, z0 = LOCURI[n]; z, sz, ve, ry, rb = animal(n, t); ro.location = (x0, y0, z0 + .27 + z * k); u = 1 / math.sqrt(sz); ro.scale = (k * u, k * u, k * sz); ro.rotation_euler = (0, ry, math.atan2(x0, 8.0 + y0) * -.9); bt.rotation_euler = (0, rb, 0)
            for o in calm: o.hide_render = ve
            for o in vesel: o.hide_render = not ve
        val = lambda n, k0: .70 + .30 * (.5 + .5 * math.cos(2 * math.pi * (t / 36 - n / 3 - k0)))  # noqa: E731  valul de becuri curge spre cameră, o dată la trei bătăi
        for n, m in enumerate(r["ghirlande"][0]): m.node_tree.nodes["EM"].inputs[1].default_value = 2.5 * val(n, 0)
        for n, m in enumerate(r["margini"][0]): m.node_tree.nodes["EM"].inputs[1].default_value = 2.4 * val(n, .2)
        for n, m in enumerate(r["stele"]): m.node_tree.nodes["EM"].inputs[1].default_value = 1.05 + .45 * math.sin(2 * math.pi * t / FINAL * (8 + 3 * n) + 2.1 * n)
        for o, a, am, fz in r["fascicule"]: o.rotation_euler = (-.16, a + am * math.sin(2 * math.pi * t / FINAL * 3 + fz), 0)
        for o, (x, y, z), w in r["baloane"]: o.location = (x + .10 * math.sin(2 * math.pi * t / FINAL * 5 + w), y, z + .07 * math.sin(2 * math.pi * t / FINAL * 7 + 2 * w)); o.rotation_euler = (0, .06 * math.sin(2 * math.pi * t / FINAL * 5 + w), 0)
        for L_, fel in ((s.cf, confetti), (s.fi, firimitura)):
            for o, d in L_:
                x = fel(d, t)
                if x is None or x[1] < .02: o.animation_data_clear(); o.location = (0, 0, -60); continue
                s.misca(o, lambda y, d=d, x=x, fel=fel: (lambda z: dict(location=z[0], rotation_euler=z[2], scale=(z[1],) * 3))(fel(d, y) or x), f, ("location", "rotation_euler"))
        c = np.array((q["x"], q["y"], q["z"] + 1.0)); L.aim(s.key, tuple(c + np.array((-2.6, -4.8, 3.2))), tuple(c)); [L.aim(o, tuple(c + np.array((l * 3.3, 2.5, 1.5))), tuple(c)) for o, l in zip(s.ram, (-1, 1))]; fata = c + np.array((0, -.8, 0)) if t < BUF or t > 372 else np.array((0, -1.2, 1.2)); L.camera(s.sc, *cm[:2], cm[2], tuple(fata), 5.6 if t < BUF or t > 372 else 8.0)
        # ce strălucește: neoanele zidurilor, semnele aprinse, becurile
        s.glow = []
        for n, ((e, m, Q), k) in enumerate(zip(r["ziduri"], ne_)):
            y = zid_y(min(n, 3), t)
            if Q is None or k < .05 or y is None or (n == 4 and t < SPART): continue
            a = zid_inclinat(min(n, 3), t); ca, sa = math.cos(a), math.sin(a); W = np.stack([Q[:, 0], y + Q[:, 1] * ca - Q[:, 2] * sa, zid_z(min(n, 3), t) + Q[:, 1] * sa + Q[:, 2] * ca], 1); s.glow.append((W, .062, NEON[ZIDURI[min(n, 3)][2]], .80 * k, 15))
        s.glow += [(Q, .045, col, .7 * k, 9) for (_, Q, col), k in zip(r["semne"], sm)]
        for (_, Q), k0, cl in ((r["ghirlande"], 0, ("cald",) * 3), (r["margini"], .2, ("aqua", "roz", "cald"))): s.glow += [(Q[Q[:, 4] == n][:, :3], .092 if k0 == 0 else .062, NEON[cl[n]], .55 * val(n, k0), 8) for n in range(3)]
        s.sc.frame_set(f)

    def render(s, path): super().render(path); s.N.aura(s.sc, path, s.glow)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); ap.add_argument("--fin", type=float, default=.02); A_ = ap.parse_args()
    out = Path(A_.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A_.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A_.voci) / A_.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A_.w, A_.h, A_.spp, A_.dens, blur=not A_.clar)
    for f in frames(A_.cadre):
        p = out / f"{A_.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A_.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A_.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
