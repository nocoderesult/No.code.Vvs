"""„Nu-l trezi pe Blup!”: Blup doarme pe perna mare, iar cel mic stă chiar pe capul lui, cu beretă și cu o pensulă cât el. „Șșșt!”
Copilul spune culoarea în șoaptă, cel mic pictează: mustața albastră, ochelarii verzi, nasul roșu. Fiecare pensulă aruncată face
zgomot și Blup e tot mai aproape să se trezească. Nasul face „honc!”. Blup se vede cu nas roșu, îl claxonează singur, râde așa de
tare că îl aruncă pe cel mic în sus, iar cel mic cade cu fața pe pictură și rămâne el cu desenul: „Hopa!”, „honc!”. Un burete șterge
ecranul: de la capăt. 17 s la 24 cadre/s, pe tact de 120 de bătăi (12 cadre).

  python trezi.py cadre - DIR 0:408:20 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
from cadou import hermite, palma  # noqa: E402
from pat import ne  # noqa: E402
from tobogan import FPS, frames, spune, tr  # noqa: E402

FINAL = 408
SCHIMB = 398  # sub burete se face loc curat: de aici încolo e „înainte de început”
VOCI = ("trezi", "culori", "amestec", "forme")
KM, ZB = .56, .30  # cel mic față de cel mare; cât de sus stă Blup pe pernă
MUST, OCHE = (80, 110), (190, 224)  # când pictează mustața, ochelarii
ARUNCA, CADE = (113, 227), (120, 234)  # aruncă pensula; pensula cade cu zgomot
NAS, TREAZ = 306, 308  # „honc!”; deschide ochii
HONC, RADE = (324, 330), 336
ZBOR, PLEOSC, DEZL, ATER = 338, 348, 354, 361  # cel mic e aruncat în sus; cade cu fața pe pictură; se dezlipește; ajunge pe pernă
HONC2 = 382  # cel mic își claxonează și el nasul
SAY = (("ceculoare", "m", 25), ("blue", "m", 66), ("si", "m", 141), ("green", "m", 179), ("dar", "m", 250), ("red", "m", 283), ("oops", "m", 364))
GALBEN = (1.0, .60, .008)
GURA = .69  # cât de sus stă gura: sub mustață


def roata(t): t = float(t) % FINAL; return t - FINAL if t >= SCHIMB else t


def bump(t, a, b, r=3.0): return ne((t - a) / r) * (1 - ne((t - b) / r))


def rot(q):
    """Rotirea unui personaj, ca la Blender cu ordinea ZYX: întâi capul (rz), apoi aplecările."""
    a, b, c = q["rx"], q["ry"], q["rz"]; X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return X @ Y @ Z


def lume_din(q, v):
    """Un punct de pe corpul în repaus, dus în lume cu turtirea și aplecarea de acum."""
    k = 1 / math.sqrt(q["sz"]) * (1 + q["bulge"] * math.sin(min(max(v[2] / 1.95, 0), 1) * math.pi)); return np.array((q["x"], q["y"], q["z"])) + rot(q) @ np.array((v[0] * k, v[1] * k, v[2] * q["sz"])) * q["k"]


# ---------------------------------------------------------------- camera
_CAM = ((-9, (0, -7.55, 3.05), (0, 0, 1.80)), (22, (0, -7.5, 3.02), (0, 0, 1.80)), (50, (.10, -7.25, 2.98), (.08, 0, 1.82)), (78, (0, -6.95, 2.80), (0, 0, 1.66)), (112, (0, -6.95, 2.80), (0, 0, 1.68)), (122, (.03, -7.45, 3.0), (0, 0, 1.78)), (160, (.10, -7.25, 2.98), (.08, 0, 1.82)), (188, (0, -6.95, 2.80), (0, 0, 1.68)), (226, (0, -6.95, 2.80), (0, 0, 1.70)),
        (238, (0, -6.60, 2.86), (0, 0, 1.70)), (246, (0, -6.65, 2.88), (0, 0, 1.72)), (260, (.10, -7.25, 2.98), (.08, 0, 1.82)), (288, (.08, -7.2, 2.96), (.06, 0, 1.80)), (304, (0, -6.7, 2.74), (0, 0, 1.64)), (313, (0, -6.35, 2.66), (0, 0, 1.60)), (333, (0, -6.4, 2.66), (0, 0, 1.61)), (345, (0, -7.35, 2.98), (0, 0, 1.76)), (361, (.10, -6.85, 2.62), (.10, 0, 1.34)), (380, (.12, -6.45, 2.50), (.12, 0, 1.24)), (398, (.12, -6.40, 2.48), (.12, 0, 1.22)))
_CT = [tr(*((f, (*a, *b)[i]) for f, a, b in _CAM)) for i in range(6)]
SOC = ((CADE[0], .016), (CADE[1], .032), (NAS, .030), (PLEOSC, .090))  # tremuratul camerei


def cam(t):
    g = roata(t); v = [float(c(g)) for c in _CT]; s = 0.0
    for e, a in SOC:
        x = g - e
        if 0 <= x < 16: s += a * math.exp(-x / 3.2) * math.cos(x * 1.55)
    return (v[0] + .4 * s, v[1], v[2] + s), (v[3] + .4 * s, v[4], v[5] + s), 42


# ---------------------------------------------------------------- Blup
_K = dict(
    open=tr((308, .85), (313, .60), (322, .38), (324.5, .85), (328, .5), (330.5, .95), (336, 1.05), (346, .95), (349, .45), (355, .5), (360, .95), (398, .95)), round=tr((308, .95), (321, .95), (326, .45), (331, .05), (398, 0)), smile=tr((308, .1), (322, .25), (328, .8), (333, 1.0), (398, 1)),
    brow=tr((308, 1.25), (320, 1.05), (330, .7), (336, .5), (398, .5)), tilt=tr((308, .75), (322, .6), (332, .1), (398, 0)), wide=tr((306.5, 0), (309, 1.0), (313, 1.0), (324, .6), (331, .25), (336, 0), (398, 0)), pupil=tr((308, .52), (313, .62), (322, .80), (334, 1.0), (398, 1.06)),
    armL=tr((306, .06), (309, .95), (313.5, .90), (320, .55), (335, .5), (339, .95), (348, .8), (356, .5), (362, .85), (398, .8)), armR=tr((306, .06), (309, .95), (313, .92), (317, .14), (333, .12), (339, .95), (348, .8), (356, .5), (362, .85), (398, .8)))
_PORNIRE = tr((333.5, 1), (337, .84), (340, 1.13), (343, .97), (346, 1.03), (348, 1))  # se strânge și îl aruncă pe cel mic
_XM, _RZM = tr((351, 0), (361, -.46)), tr((351, 0), (361, .30))
_LX, _LZ = tr((236, -.40), (240, .02), (244, .36), (247, .10)), tr((236, .56), (240.5, .02), (245, .50), (247, .56))
CLIP = (317.5,)


def mare(t):
    g = roata(t); q = dict(NOU); q.update(blush=1.0, k=1.0, iris=1.0, wide=0.0, pupil=1.06, smile=1.0, x=0.0, y=.06, z=ZB, open=.1, armL=.06, armR=.06, bulge=0.0); b = math.sin(2 * math.pi * (g + 6) / 48)
    if g < TREAZ:  # doarme: respiră rar, iar cel mic urcă și coboară odată cu el
        sz, ry, br, op = .965 + .028 * b, 0.0, .32, .13 + .07 * max(0.0, -b)
        for n, c in enumerate(CADE):
            x, a = g - c, (.8, 1.35)[n]
            if 0 <= x < 20: sz *= 1 - .055 * a * math.exp(-x / 3.5) * math.cos(x * 1.0); ry += .042 * a * math.exp(-x / 7) * math.sin(x * .85); br += .50 * bump(x, 0, 9, 3); op += .10 * abs(math.sin((x - 4) * .52)) * bump(x, 3, 14, 2)
        gad = bump(g, 72, 113, 4)  # pensula îl gâdilă: zâmbește cu gura închisă, ca pensula să nu pară băgată în gură
        lucru = max(bump(g, 77, 111), bump(g, 187, 225), bump(g, 296, 307)); q.update(sz=sz * (1 - .05 * math.exp(-(g - NAS) / 2.0) if g >= NAS else 1), ry=ry, brow=br, open=min(op, .205) * (1 - .65 * lucru) * (1 - gad), round=.62 * (1 - gad), width=.60 + .22 * gad, smile=.8 + .4 * gad, lid=1.0, tilt=.15)
        k = bump(g, 236.5, 246.5, 2.5)  # aproape că se trezește: un ochi se întredeschide și se rotește
        if k > .01: q.update(doi=1.0, lidL=1 - .10 * k, lidR=1 - .56 * k, lx=float(_LX(g)), lz=float(_LZ(g)), pupil=.92)
        return q
    x = g - TREAZ
    for k, c in _K.items(): q[k] = float(c(g))
    q["sz"] = (1 + .085 * math.exp(-x / 3.2) * math.cos(x * .95)) * float(_PORNIRE(g)); q["happy"] = max(bump(g, RADE, 346.5, 2), bump(g, HONC2 + 1, 402, 3)); q["ry"] = .07 * math.sin((g - 312) * .42) * bump(g, 312, 323, 3)
    for h in HONC:
        if 0 <= g - h < 7: q["sz"] *= 1 - .055 * math.exp(-(g - h) / 2.2) * math.cos((g - h) * 1.1)
    ha = bump(g, RADE, 344, 1.5) + .8 * bump(g, HONC2, 402, 3); q["sz"] *= 1 + .045 * ha * math.sin((g - RADE) * 1.35)
    if g >= PLEOSC: y = g - PLEOSC; q["rx"] = -.17 * math.exp(-y / 5) * math.cos(y * .5); q["sz"] *= 1 - .10 * math.exp(-y / 3) * math.cos(y * .9)
    q["x"], q["rz"] = float(_XM(g)), float(_RZM(g)) - .12 * bump(g, HONC2 + 1, 402, 3); q["ry"] -= .05 * ne((g - 354) / 6); q["lid"] = max(float(np.clip(1.25 - abs(g - c) / 1.6, 0, 1)) for c in CLIP) * (1 - q["happy"]); return q


def varf(t, x0=0.0, y0=-.10, jos=.055):
    """Creștetul lui Blup, unde stă cel mic."""
    return lume_din(mare(t), np.array((x0, y0, 1.95 - .53 * (x0 * x0 + y0 * y0) - jos)))


# ---------------------------------------------------------------- pictura și cel mic
_U1 = tr((80, 0), (93, .46), (97, .54), (110, 1)); _U2 = tr((190, 0), (202, .38), (205, .42), (216, .80), (218, .83), (220, .90), (222, .93), (224, 1))


def pictat(t):
    """Cât e pictat din mustață și din ochelari, 0–1."""
    g = roata(t); return (0.0 if g < MUST[0] else float(_U1(min(g, MUST[1])))), (0.0 if g < OCHE[0] else float(_U2(min(g, OCHE[1]))))


def loc_pensula(g):
    """Unde lucrează pensula pe față acum: (x, z, apăsat?), în spațiul corpului în repaus."""
    from pictura import drum
    return drum("mustata", float(_U1(np.clip(g, *MUST)))) if g < 150 else drum("ochelari", float(_U2(np.clip(g, *OCHE))))


_AX = tr((70, 0), (79, -.05), (86, -.55), (93, -.85), (98, .05), (104, .55), (110, .75), (118, .1), (184, .1), (189, -.15), (195, -.75), (202, -.3), (207, .45), (213, .8), (217, -.5), (220.5, -.95), (222.5, .75), (226, .7), (232, 0), (300, .12), (306, .05), (310, 0))
_RX = tr((-9, .05), (20, .05), (28, .09), (70, .09), (78, .30), (112, .30), (117, .02), (134, .0), (142, .09), (182, .09), (188, .32), (225, .32), (230, 0), (246, 0), (254, .09), (288, .09), (297, .34), (306, .34), (309, .02), (338, 0))
_TUP = tr((306.5, 1), (309.5, .74), (333, .76), (336.5, .88), (338, 1))  # se face mic, să nu fie văzut
_FUGA = 3.98, 5.28  # urcă, apoi cade
SPLAT = np.array((0.0, -1.30, .84))
PERNA_LOC = np.array((.72, -.95, .395))


def mic(t):
    g = roata(t); q = dict(NOU); q.update(k=KM, blush=1.0, iris=1.0, wide=0.0, pupil=1.12, open=.35, smile=1.0, brow=.55, tilt=.0, armL=.42, armR=.42, bulge=0.0); q["sz"] = 1 + .014 * math.sin(g * .33)
    clip = max(float(np.clip(1.25 - abs(g - c) / 1.6, 0, 1)) for c in (50, 63, 136, 160, 174, 249, 270, 282, 366, 374))
    if g < ZBOR:
        ax = float(_AX(g)); q["x"], q["y"], q["z"] = varf(t, .10 * ax); q["rx"], q["ry"] = float(_RX(g)), .17 * ax + .8 * mare(t)["ry"]; q["sz"] *= float(_TUP(g)); inc = 0.0
        for n, c in enumerate(CADE):  # Blup s-a mișcat: cel mic înlemnește, se clatină
            x = g - c
            if 0 <= x < 22: q["ry"] += (.10, .15)[n] * math.exp(-x / 6) * math.sin(x * .9 + .3); inc = max(inc, bump(x, 0, (12, 13)[n], 2)); q["sz"] *= 1 + .07 * math.exp(-x / 3) * math.cos(x * 1.2)
        inc = max(inc, bump(g, NAS - .5, 340, 2)); smec = max(bump(g, 111, 117, 2), bump(g, 225, 231, 2)); q.update(wide=.9 * inc, pupil=1.12 - .42 * inc, brow=.55 + .55 * inc - .15 * smec, tilt=.75 * inc - .35 * smec, open=.30 - .12 * inc, round=.55 * inc, lid=max(clip, .30 * smec), armL=.42 + .40 * inc, armR=.42 + .40 * inc)
        s = bump(g, -9, 21, 2) if g < 30 else 0.0; q["open"] = q["open"] * (1 - s) + .07 * s; q["round"] *= 1 - s; q["width"] = 1 + .02 * s; q["brow"] += .2 * s  # „Șșșt!”
        for f in (48, 54, 60, 66, 150, 156, 162, 168, 174, 264, 270, 276, 282):  # așteaptă răspunsul: tresare pe bătaie
            if 0 <= g - f < 5: q["sz"] *= 1 - .035 * math.sin(math.pi * (g - f) / 5)
        q["ry"] += .06 * (bump(g, 50, 66, 4) - bump(g, 160, 177, 4) + bump(g, 268, 283, 4)); return q
    if g < DEZL:  # aruncat în sus, se întoarce în aer, cade cu fața pe pictură
        p0 = varf(ZBOR); u = (g - ZBOR) / (PLEOSC - ZBOR); a, b = _FUGA
        if u < 1: q["x"], q["y"] = 0.0, p0[1] + (SPLAT[1] - p0[1]) * u; q["z"] = p0[2] + (SPLAT[2] - p0[2] + b) * u - b * u * u; q["rz"] = math.pi * ne(u * 1.25); q["rx"] = -.45 * math.sin(math.pi * u); q["air"] = math.sin(math.pi * u); q["sz"] = 1 + .10 * math.sin(math.pi * u)
        else: q["x"], q["y"], q["z"] = SPLAT - np.array((0, 0, .055 * (g - PLEOSC) / (DEZL - PLEOSC))); q["rz"] = math.pi; q["sz"] = .92 + .05 * math.exp(-(g - PLEOSC) / 2) * math.cos((g - PLEOSC) * 1.3)
        q.update(open=.9, round=.5, wide=.9, pupil=.7, brow=1.1, tilt=.7, armL=.95, armR=.95); return q
    u = float(np.clip((g - DEZL) / (ATER - DEZL), 0, 1)); p0 = SPLAT - np.array((0, 0, .055)); p = p0 + (PERNA_LOC - p0) * u; p[2] += 4 * .34 * u * (1 - u); q["x"], q["y"], q["z"] = p; q["rz"] = math.pi * (1 - ne(u * 1.1)) - .16 * ne((g - ATER + 1) / 3); q["air"] = math.sin(math.pi * u) if u < 1 else 0.0; x = g - ATER
    if x >= 0: q["sz"] *= P.turtire(x, 4, .20)
    if 0 <= g - HONC2 < 7: q["sz"] *= 1 - .07 * math.exp(-(g - HONC2) / 2.2) * math.cos((g - HONC2) * 1.1)
    ras = bump(g, HONC2 + 2, 402, 3); q.update(open=.55 + .4 * ras, brow=.9 - .3 * ras, tilt=.5 * (1 - ras), wide=.55 * (1 - ras), pupil=.95, happy=ras, lid=clip * (1 - ras), armL=.95 - .90 * ne((g - DEZL) / 6), armR=.95 - .20 * ne((g - DEZL) / 6)); q["sz"] *= 1 + .05 * ras * math.sin(g * 1.3); return q


# ---------------------------------------------------------------- uneltele: pensula albastră, cea verde, nasul
def _n(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


SUS = (np.array((.98, -.62, 3.20)), _n((-.16, .10, -1.0)))  # ținută ca un steag, lângă el
GRIP = .80  # unde apucă pensula, de la vârf
_MU = ((22, 30, "arata"), (71, 80, "fata"), (110, 113, "gata"), (134, 143, "arata"), (183, 190, "fata"), (224, 227, "gata"), (246, 255, "arata"), (291, 304, "nas"))


def care(g):
    """Ce are în mâna dreaptă: 0 = pensula albastră, 1 = cea verde, 2 = nasul."""
    return 0 if g < 127 else 1 if g < 240 else 2


def in_mana(g):
    """Cât de prinsă e mâna de unealtă (0 = brațul scurt, pe lângă corp)."""
    return max(1 - ne((g - ARUNCA[0] - 1) / 4), ne((g - 133) / 4) * (1 - ne((g - ARUNCA[1] - 1) / 4)), ne((g - 245) / 4) * (1 - ne((g - NAS - 1.5) / 3.5)))


def shots(): return [dict(n="trezi", a=0, b=FINAL)]


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii)."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


UITE_MIC = ((-9, "cam"), (74, "jos"), (114, "cam"), (120, "jos"), (133, "cam"), (185, "jos"), (228, "cam"), (234, "jos"), (249, "cam"), (292, "jos"), (311, "sus"), (320, "jos"), (354, "cam"), (367, "mare"), (373, "cam"))


def ochi(q): return lume_din(q, np.array((0, -.95, 1.245)))


def privire(q, lista, g, tinte):
    """Încotro se uită, în spațiul capului: trece lin de la o țintă la alta."""
    k = max([n for n, (a, _) in enumerate(lista) if a <= g], default=0); p = tinte(lista[k][1])
    if k: w = ne((g - lista[k][0]) / 3.5); p = tinte(lista[k - 1][1]) * (1 - w) + p * w
    d = rot(q).T @ _n(p - ochi(q)); return float(np.clip(.95 * d[0], -.55, .55)), float(np.clip(d[2], -.56, .50))


# ---------------------------------------------------------------- buretele care șterge ecranul
BUR = (387, 407)


def burete_loc(t):
    """Buretele, pe „geamul” camerei: (dreapta, sus, cât e de întors) sau None."""
    t = float(t) % FINAL
    if not BUR[0] <= t <= BUR[1]: return None
    u = (t - BUR[0]) / (BUR[1] - BUR[0]); return 1.62 - 3.24 * u, .10 * math.sin(u * 2 * math.pi * 1.5), .10 * math.sin(u * 2 * math.pi * 1.5 + .7)


class Scene(P.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import bpy
        import atelier as T
        import blup as B
        import lume as L
        import pictura as Q
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); B.MOUTH_Z = GURA; s.B, s.L, s.T, s.Q, s.bpy, s.M, s.V = B, L, T, Q, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = T.construieste(sc); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22
        s.b = B.Blup(c); s.b.colour("roz"); s.m1 = B.Blup(c, "micul"); s.m1.colour(GALBEN); s.maini(); s.pic, s.pic2 = Q.Pictura(s.b.mat, B), Q.Pictura(s.m1.mat, B, True, .35)
        s.eye2 = s.b.eye.copy(); o = s.b.eyes[1]; o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = s.eye2  # al doilea ochi are privirea lui: se poate uita cruciș
        s.un = [Q.pensula(L, B, c, col, nume=n)[0] for n, col in (("pens_a", Q.ALBASTRU), ("pens_v", Q.VERDE))] + [Q.nas(L, c)]; s.ber = T.bereta(c); s.ber.parent = s.m1.root; s.bur = T.burete(c)
        s.ai = [o for b in (s.b, s.m1) for o in (*b.parts.values(), *b.eyes)] + [s.un[2], *s.un[0].children, *s.un[1].children, *s.ber.children]; s.key = L.key(sc, c, s.ai, 215); s.key.data.size = 3.4

    def maini(s):
        """Mâinile lungi ale celui mic bat spre portocaliu (atributul „mana”): altfel, galben pe galben, degetul de la „Șșșt!” nu se vede."""
        N, L = s.m1.mat.node_tree.nodes, s.m1.mat.node_tree.links; mg = N["Principled BSDF"].inputs["Base Color"].links[0].from_node; a = N.new("ShaderNodeAttribute"); a.attribute_name = "mana"; m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; L.new(a.outputs["Fac"], m.inputs[0]); L.new(mg.inputs[6].links[0].from_socket, m.inputs[6]); m.inputs[7].default_value = (1.0, .235, .006, 1); L.new(m.outputs[2], mg.inputs[6])

    def coloreaza_maini(s, br):
        from scipy.spatial import cKDTree
        me = s.m1.parts["corp"].data; v = np.empty(len(me.vertices) * 3, np.float32); me.attributes["rp"].data.foreach_get("vector", v); v = v.reshape(-1, 3); m = np.zeros(len(v), np.float32)
        for w in br: d = s.B.sd_brat(v[:, 0], v[:, 1], v[:, 2], *w[1:]); P_ = np.asarray(w[1]); i = cKDTree(P_).query(v)[1] / (len(P_) - 1); u = np.clip((i - .40) / .50, 0, 1); m = np.maximum(m, (d < .02) * u * u * (3 - 2 * u))
        a = me.attributes.get("mana") or me.attributes.new("mana", "FLOAT", "POINT"); a.data.foreach_set("value", m.astype(np.float32))

    # ------------------------------------------------ brațe lungi, prinse de lucruri din lume
    def in_corp(s, W, q, p):
        """Un punct din lume, dus în spațiul corpului în repaus (invers față de „deform”)."""
        d = rot(q).T @ (np.asarray(W, float) - np.array((q["x"], q["y"], q["z"]))) / q["k"]; v = d.copy()
        for _ in range(9): v = v + d - s.B.deform(v[None], p)[0]
        return v

    def brat(s, l, W, q, p, k=1.0, pumn=.30, desf=1.3, T=None):
        """Brațul lung din partea l până la punctul W; k = cât a plecat de la brațul scurt."""
        a, h0 = s.B.arm_pts(l, p.armR if l > 0 else p.armL, 0.0); h1 = s.in_corp(W, q, p); h = h0 + (h1 - h0) * k; d = np.linalg.norm(h - a) + 1e-6; t0 = _n(h0 - a); t1 = _n(h - a) if T is None else _n(_n(h0 - a) * (1 - k) + np.asarray(T, float) * k); return l, hermite(a, t0 * d * .75, h, t1 * d * .75, 20), np.linspace(.125, .150, 20), palma(h, t1, k=pumn, parte=-l, desf=desf)

    def sst(s, p, k):
        """„Șșșt!”: pumnul stâng sub bărbie, cu degetul arătător drept în sus, peste buze; celelalte degete, strânse, spre braț."""
        a, h0 = s.B.arm_pts(-1, .35, 0.0); h = h0 + (np.array((-.34, -1.36, .36)) - h0) * k; d = np.linalg.norm(h - a); D = lambda x, y, z: h + np.array((x, y, z))  # noqa: E731
        t0, t1 = _n(_n(h0 - a) + np.array((-.35, -.75, 0)) * k), _n(_n(h0 - a) * (1 - k) + np.array((.95, -.12, .10)) * k); e = .10 + .46 * k
        return -1, hermite(a, t0 * d * 1.1, h, t1 * d * .9, 20), np.linspace(.125, .150, 20), [(D(0, 0, 0), D(.27, -.04, .02), .150, .165), (D(.33, -.05, .06), D(.345, .02, .12 + e), .092, .078), (D(.06, -.17, -.02), D(.27, -.19, .07), .080, .072)]

    def ciupit(s, p, k, st):
        """Mâna care își claxonează nasul: două degete deasupra, degetul mare dedesubt. st = cât strânge."""
        a, h0 = s.B.arm_pts(-1, p.armL, 0.0); h = h0 + (np.array((-.46 + .03 * st, -1.24, .99)) - h0) * k; d = np.linalg.norm(h - a); D = lambda x, y, z: h + np.array((x, y, z))  # noqa: E731
        t0, t1 = _n(_n(h0 - a) * (1 - k) + np.array((-.70, -.75, .12)) * k), _n(_n(h0 - a) * (1 - k) + np.array((.95, .02, .02)) * k); u, j, e = .235 - .055 * st, -.180 + .045 * st, .45 + .55 * k
        return -1, hermite(a, t0 * d * 1.25, h, t1 * d * 1.0, 22), np.linspace(.125, .155, 22), [(D(.05, -.04, .08), D(.40 * e, .02, u * e), .088, .080), (D(.02, .06, .10), D(.34 * e, .13, (u + .03) * e), .086, .078), (D(.04, -.02, -.07), D(.35 * e, .03, j * e), .090, .074)]

    # ------------------------------------------------ unealta din mână
    def pe_fata(s, t, x, z, off=0.0):
        """Un punct de pe fața lui Blup, în lume, și încotro privește pielea acolo."""
        q = mare(t); v, n = s.B.front(x, z); return lume_din(q, np.asarray(v) + np.asarray(n) * off), rot(q) @ np.asarray(n)

    def tinta(s, nume, t):
        g = roata(t); bat = .035 * math.sin(math.pi * ((g % 6) / 6)) * (1 if any(a <= g <= b for a, b in ((47, 68), (156, 180), (264, 286))) else 0)
        if nume == "sus": return SUS[0] + np.array((.03 * math.sin(g * .26), 0, .02 * math.sin(g * .2))), SUS[1]
        if nume == "arata": return np.array((.62 + .03 * math.sin(g * .21), -2.55, 2.40 - bat * 1.6)), _n((.12, .80, .50))
        if nume == "gata": return np.array((1.02, -.95, 2.75)), _n((-.35, .25, -.75))
        if nume == "nas": p, n = s.pe_fata(t, 0.0, 1.0, .10); return p, _n((.45, -.40, .75))
        x, z, ap = loc_pensula(g); p, n = s.pe_fata(t, x, z, .015 + .16 * (1 - ap)); return p, _n(np.array((.60 + .10 * x, -.58, .58)) + .25 * n)

    def unealta(s, t):
        """(vârful, direcția cozii, e în mână?) pentru unealta de acum."""
        g = roata(t)
        for a, c in zip(ARUNCA, CADE):
            if a <= g < c + 8:  # aruncată peste umăr
                p, d = s.tinta("gata", a); x = (g - a) / FPS; v = np.array((4.6, 1.2, 3.4)); w = 13.0 * x; return p + v * x + np.array((0, 0, -9.0)) * x * x, _n((d[0] * math.cos(w) - d[2] * math.sin(w), d[1], d[0] * math.sin(w) + d[2] * math.cos(w))), False
        n = max([k for k, m in enumerate(_MU) if m[0] <= g], default=-1)
        if n < 0: return (*s.tinta("sus", t), True)
        a, b, nume = _MU[n]; p1, d1 = s.tinta(nume, t); u = ne((g - a) / (b - a))
        if u >= 1: return p1, d1, True
        if nume == "arata" and a > 30: q = mic(t); p0, d0 = lume_din(q, np.array((.55, 1.15, 1.0))), _n((.2, .3, -.9))  # scoasă de la spate
        else: p0, d0 = s.tinta("sus" if n == 0 else _MU[n - 1][2], t)
        p = p0 + (p1 - p0) * u; f = math.sin(math.pi * u)
        if nume == "arata" and a > 30: p = p + np.array((.75, 0, .10)) * f
        if nume == "fata": p = p + np.array((0, -.25, .05)) * f
        return p, _n(d0 * (1 - u) + d1 * u + np.array((.35, 0, 0)) * f), True

    def misca(s, o, fel, f, chei=("location",)):
        """Un lucru care se mișcă, cu neclaritatea lui: fel(t) → {location, rotation_euler, scale}."""
        o.animation_data_clear(); x = fel(f)
        for d in ((-.25, .25, 0) if s.blur else (0,)):
            y = (fel(f + d) or x) if d else x
            for k, v in y.items(): setattr(o, k, v)
            if s.blur:
                for k in chei: o.keyframe_insert(k, frame=f + d)

    def frame(s, f, balls=None, say=None, h=.02):
        B, L, V = s.B, s.L, s.V; t = float(f % FINAL); g = roata(t); v = say.get(f % FINAL) if say else None; q, qm = mare(t), mic(t); cm = cam(t); tin = dict(cam=np.array(cm[0]), jos=s.pe_fata(t, 0, 1.0)[0] + np.array((0, -.3, 0)), sus=np.array((.3, -6.0, 6.5)), mare=ochi(q)); qm["lx"], qm["lz"] = privire(qm, UITE_MIC, g, lambda n: tin[n])
        cr = ne((g - 311) / 3.5) * (1 - ne((g - 335) / 3)) if g >= TREAZ else 0.0  # cât de cruciș se uită la nasul lui
        if g >= TREAZ:
            if g < 350: q["lx"], q["lz"] = .52 * cr, -.10 - .34 * cr
            else: q["lx"], q["lz"] = privire(q, ((349, "cam"), (355, "mic"), (386, "cam")), g, lambda n: {**tin, "mic": ochi(qm)}[n])
        p, pm = s.poza_mica(q), s.poza_mica(qm)
        if PLEOSC <= g < DEZL + 1: lp = 1 - ne((g - DEZL + .5) / 1.5); pm.post = lambda w, k=lp: np.stack([w[:, 0] * (1 + .13 * k), w[:, 1] * (1 - .40 * k), w[:, 2]], 1)
        if v: vo, vw, vr, k = v[1]; pm.open += (vo - pm.open) * k; pm.width += (vw - pm.width) * k; pm.round += (vr - pm.round) * k; pm.open, pm.round = float(np.clip(pm.open, 0, 1.6)), float(np.clip(pm.round, 0, 1))
        # brațele celui mic: stânga face „șșșt”, dreapta ține unealta
        br = []; ks = 1 - ne((g - 20) / 5) if g < 60 else 0.0
        if ks > .03: br.append(s.sst(pm, ks))
        i = care(g); W, D_, prins = s.unealta(t); km = in_mana(g)
        if km > .03: hw = W + D_ * (GRIP if i < 2 else .0) + (np.array((0, .10, .10)) if i == 2 else 0); br.append(s.brat(1, hw, qm, pm, km, .30 if i < 2 else .62, 1.25 if i < 2 else 1.5))
        k2 = ne((g - HONC2 + 9) / 6) * (1 - ne((g - HONC2 - 3) / 3)) if g > ATER else 0.0
        if k2 > .03: br.append(s.ciupit(pm, k2, math.exp(-((g - HONC2 - .6) / 1.3) ** 2)))
        if br: pm.brat = br; pm.lipire = .03; pm.brat_fata = True
        # mâna lui Blup care își claxonează nasul
        kh = ne((g - 314) / 7) * (1 - ne((g - 334) / 3.5)) if g >= TREAZ else 0.0; st = max(math.exp(-((g - e - .6) / 1.3) ** 2) for e in HONC)
        if kh > .03: p.brat = [s.ciupit(p, kh, st)]; p.lipire = .03; p.brat_fata = True
        B.MOUTH_Z = GURA - .07 * kh; s.b.aseaza_ochii(); s.pune(s.b, f, mare, p, h); B.MOUTH_Z = GURA - .07 * k2; s.m1.aseaza_ochii(); s.pune(s.m1, f, mic, pm, max(h * 1.4, .028)); B.MOUTH_Z = GURA; s.coloreaza_maini(br); N, M2 = s.b.eye.node_tree.nodes, s.eye2.node_tree.nodes
        for n in ("PUP", "IRI", "INEL"):
            for k in ("From Min", "From Max"): M2[n].inputs[k].default_value = N[n].inputs[k].default_value
        M2["PRIV"].inputs[0].default_value = q["lx"] * (1 - 2 * cr) if g < 350 and g >= TREAZ else q["lx"]; M2["PRIV"].inputs[2].default_value = q["lz"]
        a, b = pictat(t); s.pic.pune(a, b); s.pic2.pune(1.0, 1.0) if g >= PLEOSC else s.pic2.pune(0.0, 0.0)
        # bereta
        c0 = B.deform(np.array([[.07, .12, 1.845]]), pm)[0]; kk = 1 / math.sqrt(pm.sz); s.ber.location = c0; s.ber.scale = (kk, kk, .55 + .45 * pm.sz); s.ber.rotation_euler = (.10, .16, 0)
        # uneltele
        for n, o in enumerate(s.un):
            viz = n == i and (n == 0 or g >= (0, 134.5, 246)[n])
            for x in ((o, *o.children) if n < 2 else (o,)): x.hide_render = not viz
            if not viz: o.animation_data_clear(); o.location = (0, 0, -60); continue
            if n < 2:
                o.rotation_mode = "QUATERNION"

                def fel(x): w, d, _ = s.unealta(x); return dict(location=tuple(w - d * .03), rotation_quaternion=V(tuple(d)).to_track_quat("Z", "Y"))
                s.misca(o, fel, f, ("location", "rotation_quaternion")); o.scale = (1.12,) * 3
            else:
                stg = max([math.exp(-((g - e - .5) / 1.2) ** 2) for e in (NAS, *HONC, HONC2)]) if g > 300 else 0.0; pe_mic = g >= PLEOSC + 2; r0 = .80 if pe_mic else 1.0

                def fel(x):
                    if roata(x) < NAS: return dict(location=tuple(s.unealta(x)[0]))
                    qq = mic(x) if pe_mic else mare(x); vv, nn = B.front(0, 1.0); return dict(location=tuple(lume_din(qq, np.asarray(vv) + np.asarray(nn) * (.075 if not pe_mic else .10))))
                s.misca(o, fel, f); o.scale = (r0 * (1 + .16 * stg), r0 * (1 - .22 * stg), r0 * (1 - .24 * stg))
        # buretele, planșele, fulgii, lumina
        bl = burete_loc(t); s.bur.hide_render = bl is None
        if bl:
            loc, tgt, _ = cm; A_, C_ = np.array(loc), np.array(tgt); n = _n(C_ - A_); r = _n(np.cross(n, (0, 0, 1))); u = np.cross(r, n); R = np.stack([r, n, u], 1)

            def fel(x): y = burete_loc(x) or bl; return dict(location=tuple(A_ + n * 2.75 + r * y[0] + u * y[1]), rotation_euler=(s.M(R.tolist()) @ s.M.Rotation(y[2], 3, "Y")).to_euler())
            s.misca(s.bur, fel, f, ("location", "rotation_euler"))
        for o, rz, w in s.r["planse"]: o.rotation_euler = (.03 * math.sin(2 * math.pi * g / FINAL * 5 + w), rz + .035 * math.sin(2 * math.pi * g / FINAL * 7 + 2 * w), 0)
        s.T.O.fulgi(s.r["fulgi"], t / FPS); c = np.array((q["x"], q["y"], 1.75)); L.aim(s.key, tuple(c + np.array((-2.6, -5.2, 2.6))), tuple(c)); L.camera(s.sc, *cm[:2], cm[2], (0, -.85, 1.6), 5.6 if not bl else 16.0); s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); ap.add_argument("--fin", type=float, default=.02); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
