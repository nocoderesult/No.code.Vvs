"""„Nu clipi!”: concurs de privit, pe scena de spectacol. Cel mic numără până la zece și face de toate ca să-l facă pe Blup să
clipească (și pe cine se uită): se holbează la el, îi flutură mâna prin fața ochilor, se strâmbă, îl gâdilă, suflă confetti în
cameră. La șapte, opt, nouă și zece sare pe pompă, iar balonul de lângă Blup crește, îi turtește obrazul și… poc! Cel mic a clipit.
Blup, nici măcar o dată. Apoi se aude cum sforăie: dormea cu ochii pictați pe pleoape. O pleoapă se ridică, apoi cealaltă: „Am
câștigat?” Cel mic cade pe spate, pleoapele cad la loc și Blup se uită iar țintă: de la capăt. 17 s la 24 cadre/s, 120 de bătăi.

  python clipit.py cadre - DIR 0:408:20 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
import trezi as Z  # noqa: E402
from amestec import NOU  # noqa: E402
from cadou import hermite  # noqa: E402
from pat import ne  # noqa: E402
from tobogan import FPS, frames, spune, tr  # noqa: E402
from trezi import _n, bump, privire, rot  # noqa: E402

FINAL = 408
SCHIMB = 396  # de aici încolo e „înainte de început”: aceeași imagine ca la cadrul 0
VOCI = ("clipit", "numere")
KM = .48  # cel mic față de cel mare
INTRA, ATINGE = 7, 14  # cel mic sare în cadru; ajunge pe pompă
NUM = tuple(48 + 24 * i for i in range(10))  # „Unu!” … „Zece!”
SARI = ((192, 200, .40), (216, 224, .48), (240, 248, .56), (259, 272, 1.02))  # săriturile pe pompă: pleacă, aterizează, cât de sus
SUFLA = 182  # suflă confetti în cameră
POC, CLIPIT, SFOR, BOLD = 282, 290, 318, 331  # balonul se sparge; „Am clipit!”; sforăie; îl împunge cu degetul
OCHI = (336, 349)  # se ridică pleoapa dreaptă, apoi stânga
INTREB, CADE, JOS, INCHIDE = 353, 368, 381, 386  # „Am câștigat?”; cel mic se clatină și cade; bufnește jos; pleoapele cad la loc
SAY = (("nuclipi", "m", 16), *((str(i + 1), "m", f) for i, f in enumerate(NUM)), ("amclipit", "m", CLIPIT), ("castigat", "M", INTREB))
GALBEN = (1.0, .60, .008)
FO, HF = np.array((.86, -1.42)), .30  # pompa: locul, înălțimea
DU = np.array((-1.13, -1.04, .15))  # duza pe care stă balonul


def roata(t): t = float(t) % FINAL; return t - FINAL if t >= SCHIMB else t


def shots(): return [dict(n="clipit", a=0, b=FINAL)]


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii)."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


# ---------------------------------------------------------------- camera
_CAM = ((-12, (0, -4.66, 1.42), (0, 0, 1.30)), (7, (0, -4.54, 1.42), (0, 0, 1.30)), (19, (.11, -6.55, 1.88), (.11, 0, 1.47)), (43, (.11, -6.42, 1.88), (.11, 0, 1.50)), (55, (.08, -6.95, 1.95), (.08, 0, 1.62)), (120, (.08, -6.72, 1.92), (.08, 0, 1.60)), (188, (.07, -6.45, 1.88), (.07, 0, 1.58)),
        (203, (0, -6.85, 1.93), (0, 0, 1.62)), (262, (-.02, -6.60, 1.90), (-.02, 0, 1.62)), (274, (-.02, -6.55, 1.90), (-.02, 0, 1.60)), (288, (.02, -7.0, 1.95), (.02, 0, 1.62)), (304, (.12, -6.2, 1.78), (.12, 0, 1.45)), (324, (.30, -5.45, 1.62), (.30, 0, 1.30)), (335, (.35, -5.05, 1.56), (.35, 0, 1.26)), (366, (.35, -4.92, 1.53), (.35, 0, 1.25)), (382, (.12, -4.85, 1.48), (.12, 0, 1.28)), (396, (0, -4.66, 1.42), (0, 0, 1.30)))
_CT = [tr(*((f, (*a, *b)[i]) for f, a, b in _CAM)) for i in range(6)]
SOC = ((14, .018), (200, .022), (224, .026), (248, .032), (272, .040), (POC, .095), (JOS, .045))  # tremuratul camerei


def cam(t):
    g = roata(t); v = [float(c(g)) for c in _CT]; s = 0.0
    for e, a in SOC:
        x = g - e
        if 0 <= x < 16: s += a * math.exp(-x / 3.2) * math.cos(x * 1.55)
    for e in NUM:  # la fiecare număr, un mic pas spre ei
        x = g - e
        if 0 <= x < 14: v[1] += .09 * math.exp(-x / 4.5) * ne(x / 1.5)
    return (v[0] + .4 * s, v[1], v[2] + s), (v[3] + .4 * s, v[4], v[5] + s), 42


# ---------------------------------------------------------------- balonul și pompa
_R = tr((-12, .17), (14, .17), (17, .205), (21, .17), (205, .17), (209, .40), (212, .36), (229, .36), (233, .60), (236, .56), (253, .56), (257, .82), (260, .78), (276.5, .78), (280, .95), (282, 1.0))
_HP = tr((0, 0), (2.4, 1), (6, .70), (12, -.10), (17, 0))


def raza(t):
    """Raza balonului; 0 după ce s-a spart."""
    g = roata(t); return 0.0 if g >= POC else float(_R(g)) + (.012 * math.sin(g * 3.1) if g > 279 else 0.0)


def balon(t):
    """(centrul, raza): stă pe duză și, cât crește, se lasă în afară, cu marginea dreaptă lipită de obrazul lui Blup."""
    r = raza(t)
    if r <= 0: return None, 0.0
    x = min(DU[0], -.60 - r + .13 * ne((r - .55) / .4)); d = np.array((x - DU[0], -.10 * r)); l = 1.14 * r + .05; return np.array((x, DU[1] + d[1], DU[2] + math.sqrt(max(l * l - float(d @ d), .3 * l * l)))), r


def burduf(t):
    """Cât de înaltă e pompa: o strivește fiecare aterizare."""
    g = roata(t); h = HF
    for e, a in zip((ATINGE, *(b for _, b, _ in SARI)), (.08, .16, .18, .19, .21)):
        if 0 <= g - e < 17: h -= a * float(_HP(g - e))
    for a, _, k in SARI: h -= .05 * bump(g, a - 6, a - .5, 2.5) * (g < a)
    return h


# ---------------------------------------------------------------- Blup
_LR = tr((332, 1), (334.5, .90), (OCHI[0] + 2, .44), (340.5, .52), (348, .50), (353, .47), (374, .44), (380, .52), (383, .47), (INCHIDE, 1.0), (396, 1.0))
_LL = tr((345, 1), (347.5, .90), (OCHI[1] + 2, .44), (353.5, .50), (374, .44), (380, .52), (383, .47), (INCHIDE, 1.0), (396, 1.0))
_TREAZ = dict(open=tr((333, .10), (337, .24), (346, .16), (352, .12), (374, .30), (380, .16), (386, .10)), round=tr((333, .3), (337, .75), (350, .5), (353, 0), (386, 0)), brow=tr((333, .35), (337, 1.15), (352, .95), (374, .75), (387, .35)), tilt=tr((333, 0), (337, .35), (352, .45), (374, .3), (387, 0)),
              armL=tr((333, .07), (350, .10), (356, .62), (373, .58), (386, .07)), armR=tr((333, .07), (350, .10), (356, .62), (373, .58), (386, .07)), lx=tr((333, 0), (338, .0), (341, .46), (346, .46), (350, .0), (370, 0), (374, .48), (379, .46), (383, 0)), lz=tr((333, -.05), (338, -.20), (341, -.20), (346, -.20), (350, -.20), (370, -.20), (374, -.22), (379, -.40), (383, -.2)))
CLIP = (364.5,)  # o clipire adevărată: se văd iar ochii pictați, o clipă


def mare(t):
    g = roata(t); q = dict(NOU); q.update(blush=1.0, k=1.0, iris=1.0, wide=0.0, pupil=1.0, smile=.9, x=0.0, y=0.0, z=0.0, bulge=0.0, armL=.07, armR=.07, brow=.35, lid=1.0, open=.10); b = math.sin(2 * math.pi * 8 * g / FINAL); sz = 1 + .013 * b
    for e in NUM:
        if 0 <= g - e < 9: sz *= 1 - .014 * math.exp(-(g - e) / 2.5) * math.cos((g - e) * 1.2)
    w = bump(g, 149, 166, 3)  # îl gâdilă pana: tot corpul râde, numai ochii nu
    if w > .01: q["ry"] += .040 * w * math.sin((g - 149) * 1.25); sz *= 1 + .030 * w * math.sin((g - 149) * 2.1); q["wob"] = .045 * w * math.sin(g * 1.7); q["open"] += .30 * w * (.6 + .4 * math.sin((g - 149) * 2.1)); q["smile"] = 1.0
    w = bump(g, SUFLA, SUFLA + 9, 2)  # vântul de la confetti
    if w > .01: q["rx"] -= .07 * w; q["wob"] = .05 * w * math.sin(g * 2.2)
    r = raza(t); ap = ne((r - .62) / .36); q["x"] += .07 * ap; q["ry"] += .045 * ap  # balonul îl împinge
    x = g - POC
    if 0 <= x < 26: sz *= 1 - .11 * math.exp(-x / 5) * math.cos(x * .95); q["ry"] += -.075 * math.exp(-x / 7) * math.sin(x * .8); q["armL"] += .40 * math.exp(-x / 5) * ne(x / 1.5); q["armR"] = q["armL"]
    s1, s2 = bump(g, SFOR, SFOR + 7, 3), bump(g, SFOR + 9, SFOR + 15, 2)  # sforăie: trage aer, îl lasă
    if g < OCHI[0]: sz *= 1 + .050 * s1 - .02 * s2; q["open"] = max(q["open"], .34 * s1 + (.15 + .06 * math.sin(g * 2.6)) * s2); q["round"] = max(s1, .7 * s2); q["width"] = 1 - .35 * max(s1, s2)
    x = g - BOLD
    if 0 <= x < 14: q["ry"] -= .055 * math.exp(-x / 4) * math.cos(x * .8); sz *= 1 - .02 * math.exp(-x / 3) * math.cos(x)
    if OCHI[0] - 1 <= g < SCHIMB:
        k = ne((g - OCHI[0] + 1) / 3) * (1 - ne((g - INCHIDE + 1) / 4))
        for n, c in _TREAZ.items(): q[n] = q.get(n, 0.0) * (1 - k) + float(c(g)) * k
        for e in OCHI:
            if 0 <= g - e < 14: sz *= 1 + .045 * math.exp(-(g - e) / 3.2) * math.cos((g - e) * .95)
        if 0 <= g - INCHIDE < 10: sz *= 1 - .035 * math.exp(-(g - INCHIDE) / 3) * math.cos((g - INCHIDE) * .9)
        q["pupil"] = 1.0 + .10 * bump(g, 352, 372, 4)
    c = max(float(np.clip(1.3 - abs(g - e) / 1.7, 0, 1)) for e in CLIP); q.update(doi=1.0, lidL=max(c, float(_LL(g))) if g >= 344 else 1.0, lidR=max(c, float(_LR(g))) if g >= 330 else 1.0); q["sz"] = sz; return q


# ---------------------------------------------------------------- cel mic
_RZ = tr((INTRA, -.9), (ATINGE, -.16), (43, -.14), (47, -.10), (55, -.12), (61, -.80), (78, -.80), (83, -.06), (95, -.06), (100, -.42), (118, -.42), (123, -.02), (142, -.02), (147, -.66), (166, -.66), (171, -.40), (189, -.40), (196, -.26), (256, -.26), (262, -.10), (POC, -.12), (319, -.12), (324, -.76), (334, -.76), (339, -.55), (354, -.55), (358, -.06), (368, -.06))
_RX = tr((ATINGE, 0), (20, .17), (40, .17), (46, 0), (57, 0), (62, .10), (77, .08), (84, .34), (93, .34), (98, .04), (119, .04), (125, .16), (141, .16), (147, .04), (179, -.05), (183, .20), (189, .16), (192, 0), (POC - 1, 0), (POC + 2, -.16), (290, .06), (316, .06), (335, .02), (339, -.10), (351, -.04), (358, .08), (368, .04))
_RY = tr((ATINGE, 0), (55, 0), (62, -.17), (77, -.17), (84, 0), (100, .05), (118, .05), (146, -.08), (166, -.08), (172, 0), (320, 0), (326, -.05), (334, -.07), (339, .10), (348, .03), (366, 0), (370, -.17), (373.5, .06), (377, .80), (381, 1.52))
_XM, _ZM = tr((350, 0), (356, -.05), (366, -.05), (371, -.09), (374, .08), (377, .42), (381, .95), (385, 1.9)), tr((372, 0), (375, .04), (378, -.02), (381, -.30), (385, -1.5))
_VRE = dict(  # chipul: cât de larg ține ochii, sprâncenele, gura
    wide=tr((ATINGE, .55), (20, .9), (44, .5), (60, .9), (78, .7), (84, 1.0), (96, .6), (122, .4), (145, .6), (190, .6), (216, .8), (264, 1.0), (281, 1.0)), brow=tr((INTRA, .8), (18, .75), (44, 1.0), (56, .5), (62, .15), (78, .3), (84, .25), (96, .6), (122, 1.0), (145, .55), (170, .5), (182, .2), (190, .5), (262, .9), (281, .95)),
    tilt=tr((INTRA, 0), (44, 0), (58, -.25), (78, -.30), (94, -.30), (100, 0), (145, -.15), (166, -.15), (172, 0), (215, .2), (264, .6), (281, .8)), lidlow=tr((190, 0), (226, .22), (252, .36), (281, .50)))
CLIPM = (288.5, 293, 299, 305, 316, 329, 345, 362)  # înainte de „poc” nu clipește niciodată


def mic(t):
    g = roata(t); q = dict(NOU); q.update(k=KM, blush=1.0, iris=1.0, wide=0.0, pupil=1.1, open=.30, smile=1.0, brow=.55, tilt=0.0, armL=.32, armR=.32, bulge=0.0, vis=INTRA <= g < 385, x=FO[0], y=FO[1], z=burduf(t)); q["sz"] = 1 + .012 * math.sin(g * .33)
    if not q["vis"]: q["z"] = -60.0; return q
    q["rz"], q["rx"], q["ry"] = float(_RZ(g)), float(_RX(g)), float(_RY(g))
    if g < ATINGE: u = (g - INTRA) / (ATINGE - INTRA); q["x"], q["y"], q["z"] = 2.45 + (FO[0] - 2.45) * u, -1.75 + (FO[1] + 1.75) * u, HF * u + 4 * .62 * u * (1 - u); q["air"] = math.sin(math.pi * u); q["sz"] *= 1 + .10 * math.sin(math.pi * u); q["ry"] = -.35 * (1 - u); q["armL"] = q["armR"] = .9
    if ATINGE <= g < ATINGE + 14: q["sz"] *= P.turtire(g - ATINGE, 4, .22)
    if g < POC:
        for n, c in _VRE.items(): q[n] = float(c(g))
        for i, (a, b, h) in enumerate(SARI):
            if a - 7 <= g < a: q["sz"] *= 1 - .20 * bump(g, a - 6, a - .5, 2.5); q["armL"] = q["armR"] = .32 - .25 * bump(g, a - 6, a, 2.5)
            if a <= g < b:
                u = (g - a) / (b - a); q["z"] = HF + 4 * h * u * (1 - u); q["air"] = math.sin(math.pi * u); q["sz"] *= 1 + (.12 + .01 * i) * math.sin(math.pi * u); q["armL"] = q["armR"] = .5 + .55 * math.sin(math.pi * min(1, u * 1.3))
                if i == 3: q["ry"] += .16 * math.sin(2 * math.pi * u); q["open"] = .9; q["x"] -= .10 * math.sin(math.pi * u); q["armL"] = q["armR"] = .5 + .5 * math.sin(math.pi * min(1, u * 1.2))
            if 0 <= g - b < 14: q["sz"] *= P.turtire(g - b, 4, .26 + .02 * i); q["armL"] = q["armR"] = .32 + .35 * math.exp(-(g - b) / 4)
        st = bump(g, 124, 141, 3)  # se strâmbă: obrajii umflați, ochii cruciș, dă din cap
        if st > .01: q["rz"] += .20 * st * math.sin((g - 124) * 1.35); b_ = ne((g - 129) / 2) * (1 - ne((g - 139) / 3)); q["cheek"] = 1.0 * st * (1 - b_); q["cr"] = st; q["open"] = (.30 * (1 - st) + .14 * st) * (1 - b_) + (1.05 + .12 * math.sin(g * 1.35)) * b_; q["round"] = .8 * st * (1 - b_); q["width"] = 1 + .22 * b_; q["smile"] = 1 + .25 * b_; q["brow"] += .35 * st; q["tilt"] = .35 * st; q["wide"] *= 1 - .6 * st; q["armL"], q["armR"] = .32 + st * (.68 + .22 * math.sin(g * 1.35)), .32 + st * (.68 - .22 * math.sin(g * 1.35))
        um = bump(g, 174, SUFLA - .5, 2.5); su = bump(g, SUFLA, SUFLA + 6, 1.2)  # trage aer în piept, suflă
        q["cheek"] = max(q["cheek"], .9 * um); q["open"] = q["open"] * (1 - max(um, su)) + .10 * um + .30 * su; q["round"] = max(q["round"], um, su); q["width"] = 1 - .4 * max(um, su); q["sz"] *= 1 + .05 * um - .06 * su
        ch = ne((g - 204) / 46) * (1 - max(bump(g, a, b + 1, 2) for a, b, _ in SARI) * .7)  # se chinuie să nu clipească: tremură tot, gura i se strâmbă
        if ch > .01: q["x"] += .010 * ch * math.sin(g * 2.7); q["rz"] += .022 * ch * math.sin(g * 2.3 + 1); q["smile"] = 1 - 1.75 * ch; q["width"] = q.get("width", 1.0) * (1 + .22 * ch); q["open"] = q["open"] * (1 - .55 * ch); q["blush"] = 1 + .9 * ch; q["pupil"] = 1.1 - .28 * ch
        for e in NUM:
            if 0 <= g - e < 7 and g < 190: q["z"] += .10 * math.sin(math.pi * (g - e) / 7); q["sz"] *= 1 + .05 * math.sin(math.pi * (g - e) / 7)
        return q
    c = max(float(np.clip(1.25 - abs(g - e) / 1.6, 0, 1)) for e in CLIPM); x = g - POC; sp = bump(g, POC - .5, POC + 4, 1.0)  # balonul s-a spart: strânge tare ochii
    q["z"] += .16 * math.sin(math.pi * float(np.clip(x / 8, 0, 1))); q["sz"] *= 1 + .10 * math.exp(-x / 3) * math.cos(x * 1.1); q["lid"] = max(c, sp); q["lidlow"] = .5 * sp
    tr_ = bump(g, 288, 312, 4); q["armL"] = q["armR"] = .32 + .55 * math.exp(-x / 9) + .45 * tr_; q["rz"] += .16 * bump(g, 294, 311, 3) * math.sin((g - 294) * .72); q["brow"] = .55 - .5 * sp + .45 * tr_; q["tilt"] = -.4 * sp + .85 * tr_; q["open"] = .30 - .16 * sp + .15 * tr_; q["smile"] = 1 - 1.1 * tr_
    au = bump(g, 320, 338, 3); q["wide"] = .55 * au; q["brow"] += .35 * au; q["tilt"] += .35 * au; q["open"] = q["open"] * (1 - au) + .12 * au; q["round"] = .6 * au; q["smile"] -= .7 * au  # „ce se aude?”
    for e, a in zip(OCHI, (1.0, .6)):  # s-a ridicat o pleoapă
        y = g - e
        if 0 <= y < 13: q["z"] += .12 * a * math.sin(math.pi * min(1, y / 7)); q["sz"] *= 1 + .12 * a * math.exp(-y / 3) * math.cos(y * 1.1)
    so = bump(g, OCHI[0], 357, 2); q["wide"] = max(q["wide"], so); q["brow"] += .65 * so; q["tilt"] += .5 * so; q["open"] = q["open"] * (1 - so) + .72 * so; q["round"] = max(q["round"], .85 * so); q["pupil"] = 1.1 - .48 * so; q["armL"] = max(q["armL"], .85 * so); q["armR"] = q["armL"]
    pl = bump(g, 358, 372, 3); q["open"] = q["open"] * (1 - pl) + .08 * pl; q["smile"] = q["smile"] * (1 - pl) - .5 * pl; q["lid"] = max(q["lid"], .36 * pl); q["brow"] = q["brow"] * (1 - pl) + .25 * pl  # se uită la noi: „ați văzut?”
    q["x"] += float(_XM(g))
    if g >= CADE: le = ne((g - CADE) / 4); q["z"] = max(burduf(t), 0) + float(_ZM(g)); q["lid"] = max(q["lid"], .36 + .64 * ne((g - 370) / 4)); q["armL"] = q["armR"] = .32 + .5 * le; q["open"] = .08 + .30 * le; q["round"] = .7 * le
    return q


UITE_MIC = ((-12, "cam"), (44, "tabla"), (52, "cam"), (57, "mare"), (80, "cam"), (97, "mare"), (121, "cam"), (145, "mare"), (171, "cam"), (201, "balon"), (208, "mare"), (213, "cam"), (225, "balon"), (232, "mare"), (237, "cam"), (249, "balon"), (257, "cam"), (274, "balon"), (285, "cam"), (320, "mare"), (357, "cam"))


# ---------------------------------------------------------------- confetti, pana, balonul spart
CONF = ((1.0, .46, .03), (1.0, .13, .30), (.010, .45, .52), (.95, .92, .86), (.36, .07, .70), (.95, .14, .05))
_C0 = None


def aproape(p):
    """Se vede locul ăsta de pe jos în planul apropiat, cu care începe și se termină filmul?"""
    d = p[1] + 4.66; return d > .3 and abs(p[0]) < .27 * d + .12 and p[2] > 1.42 - .027 * d - .43 * d - .1 and p[1] > -1.6


def _zbor(p0, v, k, vt, t):
    """Zborul unei hârtiuțe: aerul o frânează repede, apoi plutește în jos cu viteza vt."""
    e = (1 - math.exp(-k * t)) / k; return np.array((p0[0] + v[0] * e, p0[1] + v[1] * e, p0[2] + v[2] * e - vt * (t - e)))


def _ecran(p, t):
    """Punctul p, văzut de cameră la cadrul t: (dreapta, sus), împărțite la distanță."""
    a, b, _ = cam(t); a = np.array(a); n = _n(np.array(b) - a); r = _n(np.cross(n, (0, 0, 1))); d = np.asarray(p, float) - a; z = max(float(d @ n), .05); return np.array((d @ r, d @ np.cross(r, n))) / z


def _fete(cadre=range(POC + 6, SCHIMB, 2)):
    """La cadrele date: unde se văd, pe ecran, gura și fața fiecăruia, și cât de mari sunt."""
    o = []
    for f in cadre:
        for q in (mare(f), mic(f)):
            if q["z"] < -1: continue
            R, a, k = rot(q), np.array((q["x"], q["y"], q["z"])), q["k"]; g, c = (a + k * (R @ np.array((0, -1.0, z))) for z in (.80, 1.03)); e = k / np.linalg.norm(g - np.array(cam(f)[0])); o.append((f, _ecran(g, f), (.40 * e, .24 * e), _ecran(c, f), (.68 * e, .56 * e)))
    return o


def peste_fata(d, L):
    """Trece hârtiuța prin fața unei guri (ar părea ceva băgat în ea) sau, dacă e crem, peste o față (ar părea un dinte)?"""
    for f, g, mg, c, mc in L:
        x = hartie(d, f)
        if x is None or x[0][2] < .05: continue
        u = _ecran(x[0], f)
        if all(np.abs(u - g) < mg) or (d[5] == 3 and all(np.abs(u - c) < mc)): return True
    return False


def dunga(x, v0, l, a):
    """O dungă de la „poc”, la a cadre după el: (mijlocul, direcția, lungimea)."""
    c0, r0 = balon(POC - .2); fw = _n(c0 - np.array(cam(POC + a)[0])); dr = _n(np.cross(fw, (0, 0, 1))); d = dr * math.cos(x) + np.cross(dr, fw) * math.sin(x)
    return c0 - fw * .3 + d * (r0 * (.55 + .16 * a * v0)), d, l * (1.2 + .1 * a)


def dunga_peste_fata(x, v0, l, L):
    """Ar trece dunga crem peste o față? Atunci nu se face: ar părea un dinte sau o țigară (docs/GRESELI.md, 1.7)."""
    for f, _, _, c, mc in L:
        m, d, lu = dunga(x, v0, l, f - POC)
        if any((((_ecran(m + d * lu * k, f) - c) / mc) ** 2).sum() < 2.0 for k in np.linspace(-.5, .5, 7)): return True
    return False


def _confetti():
    """[(cadrul, p0, v, frâna, cât de repede cade, culoarea, unghiurile, rotirile, mărimea)]"""
    g = np.random.default_rng(23); o = []; c, r = balon(POC - .2); L = _fete()
    while len(o) < 118:
        d = _n(g.normal(size=3) + np.array((.55, -.42, .35))); p0 = c + d * r * g.uniform(.2, .85); v = d * g.uniform(4.0, 13.5); vt = g.uniform(1.0, 1.55); j = _zbor(p0, v, 3.0, vt, 4.7)
        jos = next((_zbor(p0, v, 3.0, vt, s) for s in np.linspace(.3, 4.7, 60) if _zbor(p0, v, 3.0, vt, s)[2] < 0), j)
        if j[2] > -.36 or aproape(jos): continue
        e = (POC, p0, v, 3.0, vt, len(o) % 6, g.uniform(0, 6.28, 3), g.uniform(-13, 13, 3), g.uniform(.8, 1.25))
        if not peste_fata(e, L): o.append(e)
    for i in range(44): d = _n(np.array((g.normal(-.16, .20), -1.0, g.normal(.32, .16)))); o.append((SUFLA + g.uniform(0, 5), np.array((.17 + g.normal(0, .07), -2.13 + g.normal(0, .05), .64 + g.uniform(0, .05))), d * g.uniform(5.0, 10.5), 1.7, g.uniform(.9, 1.3), (0, 1, 2, 4, 5)[i % 5], g.uniform(0, 6.28, 3), g.uniform(-15, 15, 3), g.uniform(.55, .95)))
    return o


def hartie(d, t):
    """Unde e hârtiuța la cadrul t: (locul, unghiurile) sau None. Ajunsă jos, rămâne pe podea până se reia filmul."""
    g = roata(t); a = (g - d[0]) / FPS
    if a < 0 or g >= SCHIMB: return None
    p = _zbor(d[1], d[2], d[3], d[4], a); u = d[6] + d[7] * a; p = p + np.array((.07 * math.sin(3.4 * a + d[6][0]), 0, .03 * math.sin(6.8 * a + d[6][1]))) * min(1, a * 2)
    ro = math.hypot(p[0], p[1]); dom = 1.13 * math.sqrt(max(0.0, 1 - (max(p[2], 0) / 2.02) ** 2.3)) if p[2] < 2.0 else 0.0
    if 0 < ro < dom and p[2] > -.05: p[:2] *= dom / ro  # alunecă pe lângă Blup
    jos = .012 if math.hypot(p[0], p[1] + .35) < 2.03 else -.348
    if p[2] < jos: p[2] = jos; u = np.array((math.pi / 2, 0, d[6][2]))
    return p, u


def _petice():
    """Bucățile de cauciuc: (direcția, viteza, unghiurile, rotirile, mărimea)."""
    g = np.random.default_rng(5); return [(_n(np.array((g.normal(.5, .8), g.uniform(.05, .8), g.normal(.6, .7)))), g.uniform(4, 8), g.uniform(0, 6.28, 3), g.uniform(-16, 16, 3), g.uniform(.55, 1.0)) for _ in range(10)]


def adancituri(q, L):
    """Ce apasă în jeleu: [(centrul în lume, raza)] → funcția pentru Pose.post. Pielea ocolește bila și rămâne la un fir de păr de ea."""
    R = rot(q); o = np.array((q["x"], q["y"], q["z"])); Q = [(R.T @ (np.asarray(c, float) - o) / q["k"], r / q["k"]) for c, r in L]

    def f(w):
        w = np.array(w, float)
        for c, r in Q: d = w - c; l = np.linalg.norm(d, axis=1) + 1e-9; w = w + d / l[:, None] * (.045 * np.logaddexp(0, (r - l) / .045))[:, None]
        return w
    return f


class Scene(Z.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import blup as B
        import bpy
        import lume as L
        import odaie as O
        import pictura as Q
        import spectacol as T
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.T, s.O, s.bpy, s.M, s.V = B, L, T, O, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = T.construieste(sc); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22; s.scantei = []
        s.b = B.Blup(c); s.b.colour("roz"); Q.OchiPictati(s.b); s.m1 = B.Blup(c, "micul"); s.m1.colour(GALBEN); s.maini(); s.eye2 = s.m1.eye.copy(); o = s.m1.eyes[1]; o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = s.eye2  # al doilea ochi al celui mic are privirea lui: se poate uita cruciș
        s.pompa(c); s.balonul(c); s.hartiile(c); [setattr(o, "visible_glossy", False) for o in (*s.m1.parts.values(), *s.m1.eyes)]  # galbenul lui s-ar oglindi verzui în ochii lui Blup
        s.ai = [o for b in (s.b, s.m1) for o in (*b.parts.values(), *b.eyes)] + [s.pana, s.cotor, s.bal, s.bur, s.sus, s.jos, s.furtun, *(o for o, _ in s.petice)]; s.key = L.key(sc, c, s.ai, 205); s.key.data.size = 3.2; s.rama = []
        for loc, col, e in (((-3.6, 2.0, 3.4), (.35, .55, 1.0), 210), ((3.6, 1.9, 3.2), (1.0, .42, .30), 190)): k = L.key(sc, c, s.ai, e, loc); L.aim(k, loc, (0, 0, 1.1)); k.data.size = 1.6; k.data.color = col  # conturul luminat din spate

    def pompa(s, c):
        """Pompa: burduf coral cu crem, capac cu stea, furtunul care duce la duza balonului."""
        import arena as A
        L = s.L; cr, co, au = L.mat("crem_scena", (.90, .82, .64), .34, .5, .05, .05), L.mat("coral_scena", (.90, .115, .075), .36, .6, .05, .05), L.mat("snur_aur", (1.0, .50, .06), .34, .7); n = 5; R0, R1 = .43, .35; pr = [(0, 0)]
        for i in range(n): z0, z1 = i / n, (i + 1) / n; pr += [(R1, z0 + .012), (R0 - .03, z0 + .30 / n), (R0, z0 + .5 / n), (R0 - .03, z0 + .70 / n), (R1, z1 - .012)]
        s.bur = L.obj(c, "burduf", A.strung([*pr, (0, 1)], L.mat("burduf", (.012, .46, .52), .38, .5, .12, .05), "burduf", 60), (*FO, .035)); s.jos = L.obj(c, "pompa_jos", A.strung([(0, 0), (.46, 0), (.48, .02), (.46, .04), (0, .04)], cr, "pompa_jos", 60), (*FO, .002)); s.sus = L.obj(c, "pompa_sus", A.strung([(0, -.03), (.45, -.03), (.475, -.01), (.45, .015), (0, .018)], cr, "pompa_sus", 60), (*FO, HF)); L.obj(c, "duza", A.strung([(0, 0), (.15, 0), (.16, .02), (.12, .05), (.07, .08), (.055, .15), (0, .15)], au, "duza", 40), (DU[0], DU[1], .002))
        s.sus.visible_glossy = s.jos.visible_glossy = False  # discurile crem s-ar oglindi ca două pete palide pe obrazul lui Blup
        s.drum = hermite(np.array((FO[0] - .40, FO[1] - .12, .07)), np.array((-1.0, -.75, 0)), np.array((DU[0] + .06, DU[1] - .13, .075)), np.array((-1.3, 1.15, 0)), 70); me = s.bpy.data.meshes.new("furtun"); me.materials.append(co); s.furtun = L.obj(c, "furtun", me)

    def furtun_misca(s, g):
        """Aerul fuge prin furtun ca o umflătură, de la pompă la balon."""
        u = np.linspace(0, 1, len(s.drum)); r = np.full(len(u), .048)
        for _, b, _ in SARI: r += .060 * np.exp(-((u - (g - b) / 5.0) / .085) ** 2) * (0 <= g - b < 7)
        r += .030 * np.exp(-((u - (g - ATINGE) / 4.0) / .085) ** 2) * (0 <= g - ATINGE < 6); T_ = np.gradient(s.drum, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N0 = np.cross(T_, (0, 0, 1.0)); N0 /= np.linalg.norm(N0, axis=1)[:, None]; B0 = np.cross(T_, N0); a = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        V = s.drum[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * N0[:, None] + np.sin(a)[None, :, None] * B0[:, None]); V[..., 2] += (r - .048)[:, None]; s.B.set_mesh(s.furtun.data, V.reshape(-1, 3), s.B.grid_faces(len(u), 14, True))

    def balonul(s, c):
        """Balonul turcoaz cu buline crem, bucățile lui și razele scurte de la „poc”."""
        L = s.L; m = L.mat("balon_mare", (.008, .42, .50), .14, .95, .18, .06); N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; at = N.new("ShaderNodeAttribute"); at.attribute_name = "v"; mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = .185; mr.inputs["From Max"].default_value = .165; K.new(at.outputs["Fac"], mr.inputs["Value"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(mr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (.008, .42, .50, 1); mx.inputs[7].default_value = (.95, .90, .76, 1); K.new(mx.outputs[2], b.inputs["Base Color"])
        t = np.linspace(-math.pi / 2, math.pi / 2, 90); pr = np.stack([np.cos(t), np.sin(t)], 1); j = pr[:, 1] < 0; pr[j, 1] *= 1 + .10 * (1 - pr[j, 0]) ** 1.5; gat = [(0, -1.24), (.10, -1.24), (.115, -1.20), (.07, -1.14)]; pr = np.vstack([gat, pr[2:]]); a = np.linspace(0, 2 * math.pi, 120, endpoint=False); V = np.array([(r * math.cos(x), r * math.sin(x), z) for r, z in pr for x in a]); k = np.arange(26) + .5; f = np.arccos(1 - 2 * k / 26); h = math.pi * (1 + 5 ** .5) * k; D = np.stack([np.sin(f) * np.cos(h), np.sin(f) * np.sin(h), np.cos(f)], 1); U = V / np.linalg.norm(V, axis=1)[:, None]; at = np.arccos(np.clip(U @ D.T, -1, 1)).min(1); at[V[:, 2] < -.98] = 1
        s.bal = L.obj(c, "balon_mare", s.O.retea("balon_mare", V, s.B.grid_faces(len(pr), 120, True), m, at)); s.bal.rotation_mode = "QUATERNION"; r = s.O.lumina_proprie("raza_poc", (1.0, .86, .52), 1.5); g = np.random.default_rng(12); me = L.tube([(-.5, 0, 0), (0, 0, 0), (.5, 0, 0)], .17, r, "raza_poc", 10); s.raze = []
        Lf = _fete(range(POC, POC + 6))
        for i in range(15):
            x = 2 * math.pi * (i + g.uniform(-.28, .28)) / 15; v0, l = g.uniform(.8, 1.25), g.uniform(.24, .40)
            if not dunga_peste_fata(x, v0, l, Lf): s.raze.append((L.obj(c, "raza_poc", me, (0, 0, -60)), x, v0, l))
        t = np.linspace(-1, 1, 9); V = [(x * .15 * (1 - .35 * y * y), y * .19, .05 * (x * x + y * y)) for y in t for x in t * .9]; pm = s.O.retea("petic", V, s.B.grid_faces(9, 9), m, np.array([math.hypot(x - .3, y + .2) * .5 for y in t for x in t])); s.petice = [(L.obj(c, "petic", pm, (0, 0, -60)), d) for d in _petice()]

    def hartiile(s, c):
        L = s.L; me = []
        for i, q in enumerate(CONF): m = L.mat(f"conf_s{i}", q, .45, .2); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*q, 1); b.inputs["Emission Strength"].default_value = .62; me.append(L.rbox(.115, .009, .068, m, .004, f"conf_s{i}", 1))
        s.conf = [(L.obj(c, "confetti", me[d[5]], (0, 0, -60), (0, 0, 0), d[8]), d) for d in _confetti()]; g = np.random.default_rng(31)
        for i in range(110):  # hârtiuțe rămase pe jos din spectacolul de dinainte
            a, r = g.uniform(0, 6.28), g.uniform(1.12, 3.9); x, y = r * math.cos(a), r * math.sin(a) - .2; pod = math.hypot(x, y + .35); z = .010 if pod < 1.96 else -.350
            if 1.96 <= pod < 2.16 or (abs(x - FO[0]) < .55 and abs(y - FO[1]) < .55): continue
            L.obj(c, "confetti_jos", me[i % 6], (x, y, z), (math.pi / 2 + g.uniform(-.06, .06), g.uniform(-.06, .06), g.uniform(0, 6.28)), g.uniform(.7, 1.05))
        s.palma_c = []
        for i in range(16): o = L.obj(c, "confetti_p", me[i % 6], (0, 0, -60), (g.uniform(0, 6), g.uniform(0, 6), g.uniform(0, 6)), g.uniform(.55, .85)); s.palma_c.append((o, np.array((g.normal(0, .055), g.normal(0, .045), .045 + g.uniform(0, .05)))))
        s.cap_c = [(L.obj(c, "confetti_cap", me[i], (0, 0, -60), r, .85), v) for i, v, r in ((0, (-.30, -.42, 1.86), (1.3, .2, .6)), (3, (.34, -.30, 1.87), (1.5, -.3, 2.0)), (1, (-.62, -.10, 1.66), (1.2, -.6, .3)))]  # câteva îi rămân pe cap
        s.pana, cot = (L.obj(c, n, me, (0, 0, -60)) for n, me in zip(("pana", "pana_cotor"), s.T.pana())); s.pana.rotation_mode = "QUATERNION"; cot.parent = s.pana; cot.location = (0, 0, 0); s.cotor = cot

    # ------------------------------------------------ mâinile celui mic
    def deget(s, l, h, p, k, ax, lung=.46):
        """Pumn cu degetul arătător întins pe direcția ax; h = unde stă pumnul, în spațiul corpului."""
        a, h0 = s.B.arm_pts(l, p.armR if l > 0 else p.armL, 0.0); h = h0 + (np.asarray(h, float) - h0) * k; d = np.linalg.norm(h - a) + 1e-6; ax = _n(ax); t0 = _n(h0 - a); t1 = _n(_n(h - a) * (1 - .6 * k) + ax * .6 * k); lat = _n(np.cross(ax, (0, 1.0, 0)) + 1e-6); o = h + ax * .10 + lat * l * .02
        return l, hermite(a, t0 * d * .9, h, t1 * d * .7, 22), np.linspace(.125, .150, 22), [(h - ax * .03, h + ax * .10, .150, .165), (o, o + ax * (.10 + lung * k), .094, .080), (h + lat * l * .12 + np.array((0, -.10, 0)), h + lat * l * .15 + ax * .14 + np.array((0, -.13, 0)), .082, .074)]

    def in_lume(s, h, q, p):
        """Un punct din spațiul corpului, dus în lume cu toată turtirea."""
        return np.array((q["x"], q["y"], q["z"])) + rot(q) @ s.B.deform(np.asarray(h, float)[None], p)[0] * q["k"]

    def frame(s, f, balls=None, say=None, h=.02):
        L, V = s.L, s.V; t = float(f % FINAL); g = roata(t); v = say.get(f % FINAL) if say else None; q, qm = mare(t), mic(t); cm = cam(t); c, r = balon(t); vm = qm["vis"]
        tin = dict(cam=np.array(cm[0]), mare=np.array((.18, -1.0, 1.22)), tabla=np.array((0, .8, 3.3)), balon=c if c is not None else np.array((-1.4, -1.2, 1.2))); qm["lx"], qm["lz"] = privire(qm, UITE_MIC, g, lambda n: tin[n]); cr = qm.get("cr", 0.0)
        p, pm = s.poza_mica(q), s.poza_mica(qm); p.lidjos = 1.0
        if v:
            vo, vw, vr, k = v[1]; x = p if v[0] == "M" else pm; x.open += (vo - x.open) * k; x.width += (vw - x.width) * k; x.round += (vr - x.round) * k; x.open, x.round = float(np.clip(x.open, 0, 1.6)), float(np.clip(x.round, 0, 1)); x.cheek *= 1 - k
        apasa = [(c, r)] if r > .5 else []; br = []; pan = None; pal = None
        if vm:
            k = ne((g - ATINGE - 1) / 4) * (1 - ne((g - 38) / 5))  # „Nu clipi!”: degetul face nu-nu-nu
            if k > .03 and g < 60: w = .46 * math.sin((g - 17) * 2 * math.pi / 9); br.append(s.deget(-1, (-.98 + .08 * w, -1.12, .44), pm, k, (w, -.10, 1.0), .56))
            k = ne((g - 97) / 4) * (1 - ne((g - 117) / 4))  # flutură mâna prin fața ochilor lui Blup
            if k > .03: x = math.cos((g - 100) * 2 * math.pi / 8.5); br.append(s.brat(-1, np.array((.04 + .44 * x, -1.66, 1.20 + .05 * x * x)), qm, pm, k, 1.0, 1.6, T=_n((-.30 + .45 * x, .0, 1.0))))
            k = ne((g - 143) / 4) * (1 - ne((g - 166) / 4))  # pana
            if k > .03:
                w = math.sin((g - 149) * 2.1) * bump(g, 149, 166, 3); W = np.array((.46 + .02 * w, -1.56, .33)); br.append(s.brat(-1, W, qm, pm, k, .22, 1.2, T=_n((-.9, .15, .35)))); hh = s.in_lume(br[-1][1][-1], qm, pm); d = _n((-.93, .22, .08 + .24 * w)); pan = (hh + d * .42, d)
            k = ne((g - 170) / 4) * (1 - ne((g - 188) / 4))  # confetti în palmă
            if k > .03: br.append(s.brat(-1, np.array((.22, -2.05, .52)), qm, pm, k, .85, 1.6, T=_n((-.85, -.70, .05)))); pal = s.in_lume(br[-1][1][-1], qm, pm), k
            k = ne((g - 324) / 5) * (1 - ne((g - 335) / 4))  # îl împunge cu degetul
            if k > .03:
                b_ = ne((g - BOLD + 3) / 3); W = np.array((.20 - .05 * b_, -1.70 + .24 * b_, .54)); ho = s.in_corp(W, qm, pm); ax = rot(qm).T @ _n((-.52, .84, .10)); br.append(s.deget(-1, ho, pm, k, ax, .46)); vf = s.in_lume(br[-1][3][1][1], qm, pm)
                if b_ > .3: apasa.append((vf, .075))
        if br: pm.brat = br; pm.lipire = .03; pm.brat_fata = True
        if apasa: p.post = adancituri(q, apasa)
        s.pune(s.b, f, mare, p, h)
        for o in (*s.m1.parts.values(), *s.m1.eyes): o.hide_render = not vm
        if vm:
            s.pune(s.m1, f, lambda x: (lambda y: y if y["vis"] else None)(mic(x)), pm, max(h * 1.4, .028)); s.coloreaza_maini(br); N, M2 = s.m1.eye.node_tree.nodes, s.eye2.node_tree.nodes
            for n in ("PUP", "IRI", "INEL"):
                for k in ("From Min", "From Max"): M2[n].inputs[k].default_value = N[n].inputs[k].default_value
            N["PRIV"].inputs[0].default_value = qm["lx"] * (1 - cr) + .50 * cr; M2["PRIV"].inputs[0].default_value = qm["lx"] * (1 - cr) - .50 * cr; M2["PRIV"].inputs[2].default_value = qm["lz"]
        else: s.m1.root.animation_data_clear(); s.m1.root.location = (0, 0, -60)
        # pompa, furtunul, balonul
        s.misca(s.sus, lambda x: dict(location=(*FO, max(burduf(x), .06) - .018)), f); s.misca(s.bur, lambda x: dict(scale=(1, 1, max(burduf(x), .06) - .055)), f, ("scale",)); s.furtun_misca(g); s.bal.hide_render = r <= 0
        if r > 0:
            def fb(x):
                a, b_ = balon(x)
                if a is None: a, b_ = c, r
                return dict(location=tuple(a), scale=(b_, b_, b_ * 1.02), rotation_quaternion=V(tuple(_n(a - DU))).to_track_quat("Z", "Y"))
            s.misca(s.bal, fb, f, ("location", "scale"))
        else: s.bal.animation_data_clear(); s.bal.location = (0, 0, -60)
        # „poc!”
        c0, r0 = balon(POC - .2); a = g - POC
        for o, x, v0, l in s.raze:
            viz = 0 <= a < 6; o.hide_render = not viz
            if viz: m, d, lu = dunga(x, v0, l, a); o.location = tuple(m); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = V(tuple(d)).to_track_quat("X", "Z"); k = max(0.0, 1 - a / 6); o.scale = (lu, .42 * k, .42 * k)
        for o, (d, v0, u, w, m) in s.petice:
            viz = 0 <= a < 22; o.hide_render = not viz
            if viz: s.misca(o, lambda x, d=d, v0=v0, u=u, w=w: (lambda y: dict(location=tuple(_zbor(c0 + d * r0 * .9, d * v0, 2.6, 4.6, y)), rotation_euler=tuple(u + w * y)))(max(0.0, (roata(x) - POC) / FPS)), f, ("location", "rotation_euler")); o.scale = (m,) * 3
            else: o.animation_data_clear(); o.location = (0, 0, -60)
        for o, d in s.conf:
            x = hartie(d, t); o.hide_render = x is None
            if x is None or x[0][1] < cm[0][1] + (.35 if d[0] < POC or g < POC + 9 else 2.3): o.hide_render = True; o.animation_data_clear(); o.location = (0, 0, -60); continue
            s.misca(o, lambda y, d=d, x=x: (lambda z: dict(location=tuple(z[0]), rotation_euler=tuple(z[1])))(hartie(d, y) or x), f, ("location", "rotation_euler"))
        for i, (o, d) in enumerate(s.palma_c):
            viz = pal is not None and 172 <= g < SUFLA + i * .3; o.hide_render = not viz
            if viz: o.location = tuple(pal[0] + rot(qm) @ np.array((0, -.10, 0)) + d)
        for o, x in s.cap_c:
            viz = vm and g >= 290; o.hide_render = not viz
            if viz: o.location = tuple(s.in_lume(np.array(x) + np.array((0, 0, .012)), qm, pm))
        s.pana.hide_render = s.cotor.hide_render = pan is None or g < 144
        if pan: s.pana.location = tuple(pan[0]); nf = _n(np.array((0, -1.0, .35)) - pan[1] * float(np.dot((0, -1.0, .35), pan[1]))); s.pana.rotation_quaternion = s.M(np.stack([np.cross(pan[1], nf), pan[1], nf], 1).tolist()).to_quaternion(); s.pana.scale = (.92,) * 3
        # tabela, becurile, decorul care se leagănă
        n = sum(g >= e for e in NUM); jo = ne((g - 39) / 7) - .16 * math.exp(-max(g - 46, 0) / 4) * math.sin(max(g - 46, 0) * .8) if g < 60 else 1.0; jo *= 1 - ne((g - 303) / 9); ce = "" if n == 0 or g > 314 else str(n); x = g - NUM[n - 1] if n else 99; k = 1 + .32 * math.exp(-x / 2.6) * math.cos(x * .7) if n else 1.0; G = s.r["tabela"].pune(jo, ce, k, .035 * math.exp(-max(g - 46, 0) / 14) * math.sin(max(g - 46, 0) * .42) + .03 * (math.exp(-(g - POC) / 12) * math.sin((g - POC) * .5) if g > POC else 0))
        bc = s.r["becuri"]; s.scantei = [(bc[:, :3], bc[:, 3], np.array(s.T.CALD)), *(G if jo > .02 else [])]; s.bpy.data.materials["bec"].node_tree.nodes["EM"].inputs[1].default_value = 2.6 * (1 + .07 * math.sin(2 * math.pi * g / FINAL * 8)); w = 2 * math.pi * g / FINAL
        for o, ph in s.r["stele"]: o.rotation_euler = (.03 * math.sin(4 * w + ph), .05 * math.sin(5 * w + 2 * ph), .35 * math.sin(3 * w + ph))
        for o, l, ph in s.r["baloane"]: o.location = (l[0] + .02 * math.sin(3 * w + ph), l[1], l[2] + .03 * math.sin(4 * w + 2 * ph))
        ct = np.array((.25 * (g > 14) * (g < 380), 0, 1.15)); L.aim(s.key, tuple(ct + np.array((-2.6, -5.4, 3.05))), tuple(ct)); L.camera(s.sc, *cm[:2], cm[2], (0, -1.0, 1.25), 2.0); s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); ap.add_argument("--fin", type=float, default=.02); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
