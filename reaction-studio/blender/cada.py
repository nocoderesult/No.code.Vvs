"""„Nu vreau la baie!”: cel mic e supărat pe marginea căzii și nu vrea să intre. Blup suflă baloane de săpun; unul i se sparge pe
nas, cel mic râde, își pierde echilibrul și cade în spumă. „Îmi place! Mai vreau!” La fiecare „Mai!” bea din apă și crește (galben
și cu albastru = verde), până umple cada, iar Blup sare din ea ca un dop. „Gata! Ieși!” „NU VREAU SĂ IES!” Blup mai suflă un
balon: poc, uriașul râde cu toată burta, apa iese din el ca un val peste tot ecranul… și cel mic e iar mic, pe margine.
17 s la 24 cadre/s, pe tact de 120 de bătăi. Valul ascunde trecerea la început, așa că filmul se leagă singur.

  python cada.py cadre - DIR 0:408:20 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
from pat import ne, turtire  # noqa: E402
from tobogan import FPS, D, frames, spune, tr  # noqa: E402

FINAL, VAL = 408, 360  # tot filmul; cadrul în care valul acoperă tot ecranul
VOCI = ("cada",)
POC, PLOP, SUS, JOS = 96, 120, 144, 156  # balonul i se sparge pe nas; cade în spumă; țâșnește; aterizează în apă
MAI = (192, 204, 216, 228)  # la fiecare „Mai!” crește
R1, R2 = .175, .40  # balonul de pe nasul celui mic; balonul pentru uriaș
RUG, POC2, HO = 252, 336, (340, 344, 348, 352)  # Blup aterizează pe covor; al doilea balon; uriașul râde
SAY = (("nubaie", "m", 0), ("place", "m", 146), ("maivreau", "m", 168), ("mai1", "m", 192), ("mai2", "m", 204), ("mai3", "m", 216), ("mai4", "m", 230), ("iesi", "b", 254), ("nuies", "m", 276), ("vii", "b", 374))
MARG = (-.80, -1.18, 1.52)  # locul celui mic, pe marginea căzii
GAURA = (-.72, -.34)  # unde cade în spumă
PALME = (((45, 70), -1, (-.06, -1.36, 1.73), (-.80, -.25, .22)), ((307, 330), 1, (.16, -2.98, .82), (.80, -.10, .22)))  # brațul cu spumă: (de când până când, partea, unde e palma, încotro arată degetele)
SUFLA = tuple(np.array(h) + np.array(d) * .10 + np.array((0, -.02, .13)) for _, _, h, d in PALME)  # mijlocul movilei de spumă din palmă
PLUT = 1.12  # cât de sus plutește cel mic (talpa)
CREST = (.50, .22, .27, .33, .46)  # mărimea la început și cât crește la fiecare „Mai!”
NIVEL = (1.28, .13, .16, .18, .17)  # apa și cât scade de fiecare dată
K0 = .90
GALBEN, VERDE = np.array((1.0, .60, .008)), np.array((.15, .66, .03))


def roata(t): t = t % FINAL; return t - FINAL if t >= VAL else t  # de la val încolo e „înainte de început”


def el(x, a=2.5, w=.85): return 0.0 if x <= 0 else 1 - math.exp(-x / a) * math.cos(x * w)  # crește și trece puțin de țintă, ca jeleul


def rasu(t): return sum(ne((t - h) / 3) for h in HO)  # 0…4: cât a râs uriașul (la fiecare „ho” iese apă din el)


def marime(t): t = roata(float(t)); return CREST[0] + sum(c * el(t - m - 1) for c, m in zip(CREST[1:], MAI)) - .13 * rasu(t) if t >= MAI[0] else CREST[0]


def nivel(t):
    """Cât de sus e apa în cadă."""
    t = roata(float(t)); z = NIVEL[0] + .045 * ne((t - PLOP) / 4) * (1 - ne((t - SUS + 2) / 6)) + .02 * ne((t - JOS) / 4)
    return z - sum(c * ne((t - m) / 9) for c, m in zip(NIVEL[1:], MAI)) + .13 * rasu(t)


# ---------------------------------------------------------------- cel mic
_M = dict(
    lid=tr((-48, 1), (-43, 1), (-40, 0), (-12, 0), (-7, .30), (-2, .30), (0, .06), (34, .10), (37, 1), (59, 1), (66, 0), (POC - 1, 0), (POC, 1), (POC + 2, 1), (POC + 4, 0), (274, 0), (276, .15), (305, .20), (309, 1), (319, 1), (326, 0), (POC2 - 1, 0), (POC2, 1), (POC2 + 2, 1), (POC2 + 4, 0)),
    open=tr((-48, .30), (-40, .40), (-30, .25), (-16, .10), (-6, .05), (-2, .20), (0, .85), (30, .50), (34, .10), (38, .04), (60, .04), (68, .16), (80, .24), (90, .16), (POC, .12), (98, .60), (103, .80), (112, .75), (116, .95), (PLOP, 1.1), (130, .2), (142, .2), (SUS, 1.0), (164, .75), (176, .7), (190, .6), (240, .95), (247, .60), (254, .35), (264, .12), (274, .08), (277, .8), (304, .4), (308, .04), (319, .04), (326, .20), (POC2, .12), (338, .5), (341, 1.0), (352, 1.1)),
    smile=tr((-48, .6), (-32, .5), (-16, -.5), (0, -.6), (34, -.7), (60, -.5), (70, .1), (90, .3), (POC, .4), (100, 1), (112, 1), (115, -.1), (PLOP, -.3), (128, .8), (SUS, 1), (250, 1.1), (258, .2), (266, -.6), (308, -.7), (320, -.5), (328, .1), (POC2, .3), (339, 1), (352, 1)),
    round=tr((-48, .6), (-36, 0), (62, 0), (72, .5), (90, .9), (POC, .7), (99, 0), (112, 0), (116, .9), (PLOP, 1), (126, 0), (320, 0), (328, .8), (POC2, .7), (339, 0)),
    brow=tr((-48, .5), (-30, .4), (-16, -.2), (0, -.5), (34, -.5), (60, -.3), (68, .5), (90, .9), (POC, 1.0), (101, .7), (112, .6), (116, 1.1), (PLOP, 1.1), (130, .7), (SUS, .9), (190, .8), (248, .6), (258, .1), (268, -.5), (308, -.5), (319, -.3), (326, .6), (POC2, 1.0), (341, .7)),
    tilt=tr((-48, 0), (-24, -.1), (-12, -.9), (34, -.9), (60, -.8), (68, 0), (112, 0), (116, .5), (PLOP, .5), (128, 0), (256, 0), (268, -.9), (308, -.9), (319, -.8), (326, 0)),
    rz=tr((-48, 4), (-34, 15), (-20, 10), (-8, 2), (0, 3), (32, 2), (39, -40), (57, -40), (67, -10), (82, 4), (POC, 3), (PLOP, 0), (SUS, 4), (JOS, 8), (190, 6), (228, 0), (252, -8), (274, -6), (280, 0), (303, 0), (310, -26), (318, -26), (327, 0)),
    rx=tr((-48, 0), (-14, 0), (-5, -9), (1, 9), (30, 5), (37, -9), (57, -9), (66, 2), (84, -6), (95, -8), (99, 5), (103, -14), (107, 7), (111, -17), (114, -22), (PLOP, -86)),
    sz=tr((-48, .84), (-43, 1.06), (-38, 1), (-15, 1), (-5, .82), (0, 1.13), (4, .98), (7, 1), (34, 1), (38, .95), (57, .97), (66, 1.03), (90, 1.05), (POC, .95), (99, 1.06), (103, 1), (113, .93), (117, 1.08), (PLOP, .9)),
    cheek=tr((-15, 0), (-8, .7), (-2, .95), (0, .1), (35, .1), (39, .55), (58, .55), (66, 0), (306, 0), (310, .55), (319, .55), (327, 0)),
    armL=tr((-48, .5), (-16, .25), (-5, .04), (0, .10), (34, .15), (39, .30), (58, .30), (68, .28), (90, .40), (POC, .85), (103, .8)),
    fL=tr((34, 0), (39, .95), (58, .95), (67, 0), (305, 0), (310, .95), (319, .95), (327, 0)))


_ZA = tr((PLOP, 1.02), (123, .60), (127, .50), (130, .54), (134, .96), (139, .99), (143, .78), (143.8, .80))  # cât stă sub apă


def cadere(t):
    """Cade pe spate de pe margine în spumă: mijlocul corpului face un arc, corpul se dă peste cap."""
    u = float(np.clip((t - 113) / (PLOP - 113), 0, 1)); a = np.array(MARG) + (0, .05, .95 * CREST[0]); b = np.array((*GAURA, 1.32)); return a + (b - a) * np.array((u, u, u * u)) + np.array((0, 0, .34 * 4 * u * (1 - u) * .5))


def mic(t):
    """Cel mic: supărat, curios, gâdilat, fericit, uriaș, supărat iar."""
    t = roata(float(t)); q = dict(NOU); k = marime(t); q.update(x=MARG[0], y=MARG[1], z=MARG[2], k=k, blush=.85, pupil=1.12); q.update({n: float(v(t)) for n, v in _M.items()}); q["rx"], q["rz"] = D(q["rx"]), D(q["rz"]); q["armR"], q["fR"] = q["armL"], q["fL"]
    if t < 34:  # „Nu vreau la baie!”: dă din cap și bate din picior pe 12 și 24
        q["rz"] += D(13) * math.sin((t - 1) * .82) * ne((t - 1) / 3) * (1 - ne((t - 27) / 5))
        for e in (12, 24):
            x = t - e
            if -7 <= x < 0: u = (x + 7) / 7; q["z"] += 4 * .20 * u * (1 - u); q["armL"] = q["armR"] = .10 + .65 * math.sin(math.pi * u); q["air"] = .8 * math.sin(math.pi * u)
            elif 0 <= x < 10: q["sz"] *= turtire(x, 4, .20)
    if POC + 1 <= t < 114: g = ne((t - POC - 1) / 2.5) * (1 - ne((t - 110) / 4)); q["happy"] = g; q["sz"] += .05 * g * math.sin((t - POC) * 2.1); q["ry"] = D(7) * g * math.sin((t - POC) * .75)  # râde
    if 102 <= t < PLOP: w = ne((t - 102) / 3); q["armL"] = q["armL"] * (1 - w) + w * (.55 + .5 * math.sin((t - 102) * 1.25)); q["armR"] = q["armR"] * (1 - w) + w * (.55 + .5 * math.sin((t - 102) * 1.25 + 2.2))  # morișcă din brațe
    if 113 <= t < PLOP + 6: m = cadere(t); h = .95 * k * q["sz"]; q["x"], q["y"], q["z"] = m[0], m[1] + h * math.sin(q["rx"]), m[2] - h * math.cos(q["rx"]); q["wide"] = ne((t - 113) / 3); q["pupil"] = 1.12 - .3 * q["wide"]; q["armL"] = q["armR"] = 1.0
    if t < PLOP: return q
    # în apă
    q["rx"] = 0.0; q["x"], q["y"] = GAURA; q["z"] = float(_ZA(t)) if t < SUS else PLUT; q["sz"] = float(tr((PLOP, .9), (123, .70), (128, .74), (134, 1.0), (140, 1.0), (143, .84))(t)); q["pupil"], q["wide"] = 1.15, 0.0
    if t < SUS:  # sub apă: se îndreaptă, cu obrajii umflați, se uită în jur; apoi scoate ochii din spumă
        q["rx"] = D(-86) * (1 - ne((t - PLOP) / 5)); a = 1 - ne((t - 131) / 3); q["cheek"] = .9 * a * ne((t - PLOP - 1) / 3); q["open"] = .06 + .14 * (1 - a); q["round"] = a; q["armL"] = q["armR"] = .55 + .35 * a * math.sin(t * .8); q["brow"] = .8; q["lx_"] = float(tr((123, 0), (125, .45), (128, .45), (130, 0), (134, 0), (135.5, -.5), (138, -.5), (139.5, .5), (141.5, .5), (143, 0))(t)); return q
    if t < JOS: u = (t - SUS) / (JOS - SUS); q["z"] = .78 + (PLUT - .78) * u + 4 * 1.10 * u * (1 - u); q["sz"] = 1 + .16 * math.exp(-(t - SUS) / 3.0) * math.cos((t - SUS) * .7); q["armL"] = q["armR"] = 1.0; q["air"] = math.sin(math.pi * u); q["happy"] = ne((u - .30) / .2) * ne((.95 - u) / .15); return q
    x = t - JOS; b = 1 - ne((t - MAI[0] + 6) / 6); q["z"] = PLUT - .30 * math.exp(-x / 5.0) * math.cos(x * .55 - .4) * (x < 40) + .035 * b * math.sin((t - JOS) * math.pi / 12); q["sz"] = turtire(x, 5, .18) + .03 * b * math.cos((t - JOS) * math.pi / 6); q["armL"] = q["armR"] = .55 + .25 * math.sin(t * math.pi / 12) * b
    if 164 <= t < MAI[0]:  # „Mai vreau!”: sare în apă, cu brațele întinse
        y = (t - 168) % 12; q["z"] += 4 * .15 * (y / 12) * (1 - y / 12); q["armL"] = q["armR"] = .70 + .30 * math.sin(math.pi * y / 12); q["fL"] = q["fR"] = .35
    if t < MAI[0] - 4: return q
    n = sum(t >= m for m in MAI); dx = float(tr((188, GAURA[0]), (200, -.62), (212, -.42), (224, -.20), (236, .16), (250, .30), (300, .30), (352, .16))(t)); q["x"] = dx; q["y"] = float(tr((188, GAURA[1]), (204, -.26), (216, -.14), (230, -.02))(t)); q["z"] = float(tr((190, PLUT), (201, 1.12), (213, .98), (225, .76), (237, .50))(t))
    pr = [t - m for m in MAI]; q["sz"] = 1.0
    for x in pr:  # se strânge înainte de fiecare „Mai!”, apoi se umflă
        if -4 <= x < 1: q["sz"] -= .13 * ne((x + 4) / 4)
        elif 1 <= x < 12: q["sz"] += .13 * math.exp(-(x - 1) / 2.6) * math.cos((x - 1) * .8) - .13 * (1 - ne((x - 1) / 2))
    v = t - MAI[max(n - 1, 0)]; q["armL"] = q["armR"] = .30 + .65 * ne((v + 1) / 3) * (1 - ne((v - 8) / 6) * (n < 4)) if n else .5; q["blush"] = .85 - .35 * ne((t - 210) / 14)
    if t >= 246: q["armL"] = q["armR"] = float(tr((246, .95), (256, .42), (270, .30), (274, .95), (276, .20), (282, .30), (286, .90), (288, .20), (296, .3), (305, .45), (311, .30), (320, .30), (328, .35), (POC2, .75), (341, .5), (352, .9))(t)); q["sz"] = 1 + .012 * math.sin(t * math.pi / 24)
    for e in (276, 288):  # „NU VREAU SĂ IES!”: lovește cu brațele, se zguduie baia
        x = t - e
        if -4 <= x < 14: q["sz"] += .08 * ne((x + 4) / 4) if x < 0 else .10 * math.exp(-x / 4.5) * math.cos(x * .9) * (-1)
    if 276 <= t < 306: q["rz"] += D(7) * math.sin((t - 276) * .62) * ne((t - 276) / 3) * (1 - ne((t - 299) / 6)); q["bx"] = .05 * math.sin((t - 276) * .62)
    if 306 <= t < 320: q["by"] = .10 * ne((t - 306) / 4) * (1 - ne((t - 318) / 4))
    if t >= POC2 + 1: g = ne((t - POC2 - 1) / 2.5); q["happy"] = g; y = max(0.0, t - HO[0]); q["sz"] += -.07 * g * math.sin(y * math.pi / 2 + .3); q["armL"] = q["armR"] = .55 + .25 * math.sin(y * math.pi / 2) * g; q["ry"] = D(5) * g * math.sin(y * .8)
    return q


# ---------------------------------------------------------------- Blup
_B = dict(
    lid=tr((-48, 1), (-44, 1), (-41, 0), (44, 0), (47, .44), (53, .42), (56, .05), (PLOP - 1, 0), (PLOP, 1), (123, 1), (126, 0), (SUS + 12, 0), (JOS + 1, 1), (JOS + 3, 1), (JOS + 5, 0), (228, 0), (251, 0), (252, 1), (255, 0), (275, 0), (278, 1), (303, 1), (306, 0), (307, 0), (309, .44), (313, .42), (316, .05), (349, 0), (352, 1)),
    lidlow=tr((44, 0), (47, .55), (53, .5), (56, .05), (307, 0), (309, .55), (313, .5), (316, .05)),
    open=tr((-48, .5), (-40, .55), (-14, .30), (0, .42), (12, .26), (22, .30), (40, .22), (45, .10), (50, .06), (54, .06), (56, .34), (62, .30), (67, .35), (90, .26), (POC + 1, .7), (110, .72), (115, .95), (PLOP, .25), (128, .25), (142, .22), (SUS + 1, 1.05), (160, .7), (190, .6), (200, .45), (213, .40), (226, .5), (228, 1.25), (250, .95), (258, .4), (274, .2), (290, .25), (305, .3), (309, .10), (313, .06), (315, .06), (317, .34), (322, .30), (330, .3), (POC2, .6), (345, .45), (352, .9)),
    round=tr((-48, .3), (-40, 0), (48, 0), (53, .8), (56, 1), (62, .9), (68, .1), (90, .4), (POC + 1, 0), (112, 0), (115, 1), (PLOP, .3), (142, .4), (SUS + 1, .2), (150, 0), (206, .2), (218, .9), (228, .8), (246, .6), (254, 0), (308, 0), (313, .8), (317, 1), (322, .9), (328, .2), (342, .3), (350, 1)),
    smile=tr((-48, .9), (0, .7), (12, .2), (28, .4), (44, 1.0), (47, 1.35), (52, 1.1), (66, 1), (112, 1), (116, 0), (142, -.3), (SUS + 2, 1), (192, 1), (206, .3), (220, -.3), (250, .3), (254, .2), (274, -.2), (300, -.4), (308, 1.35), (314, 1.1), (336, 1), (346, .2), (352, -.3)),
    brow=tr((-48, .4), (-34, .7), (-10, .5), (0, .7), (12, .95), (30, .6), (44, .25), (48, .15), (54, .5), (60, .7), (90, .9), (POC, .7), (112, .6), (116, 1.1), (130, .75), (142, .8), (SUS, 1.1), (166, .6), (200, .9), (228, 1.2), (252, .4), (256, -.1), (274, .0), (280, .9), (304, .7), (309, .15), (316, .6), (332, .9), (342, 1.0), (352, 1.2)),
    tilt=tr((0, 0), (12, .3), (34, .2), (46, -.35), (54, -.1), (66, 0), (112, 0), (116, .5), (142, .8), (SUS, .2), (156, 0), (204, .3), (222, .8), (252, .1), (256, -.55), (272, -.4), (278, .6), (304, .5), (309, -.35), (318, 0), (340, .3), (352, .8)),
    rz=tr((-48, -2), (-34, -12), (-14, -8), (0, -9), (36, -8), (45, 2), (51, 0), (56, -22), (63, -20), (74, -10), (POC, -12), (118, -16), (142, -20), (SUS, -14), (176, -8), (200, -14), (228, -6), (252, 10), (275, 22), (300, 14), (307, 6), (313, 6), (318, 46), (326, 40), (340, 16), (350, 4)),
    ry=tr((-48, 0), (0, 2), (12, 4), (34, 1), (112, 0), (118, -5), (128, -11), (141, -14), (145, 7), (156, 3), (170, 0), (192, 3), (216, 9), (227, 12)),
    armL=tr((-48, .5), (-36, .55), (-30, .9), (-18, .85), (-8, .45), (12, .6), (30, .45), (46, .40), (51, .74), (62, .74), (69, .45), (POC, .7), (112, .75), (116, 1.0), (124, .5), (142, .7), (SUS + 1, 1.0), (160, .6), (190, .6), (206, .9), (226, 1.0), (250, 1.0), (256, .35), (274, .3), (280, .75), (300, .7), (308, .35), (340, .45), (348, 1.0)),
    armR=tr((-48, .5), (0, .45), (12, .65), (30, .45), (62, .45), (POC, .7), (112, .75), (116, 1.0), (124, .5), (142, .5), (SUS + 1, 1.0), (160, .6), (190, .6), (206, .9), (226, 1.0), (250, 1.0), (255, .5), (258, 1.0), (262, .75), (265, 1.05), (272, .8), (280, .75), (300, .6), (309, .42), (314, .72), (322, .72), (329, .5), (340, .5), (348, 1.0)),
    fL=tr((46, 0), (51, .75), (62, .75), (69, 0)),
    fR=tr((308, 0), (314, .75), (322, .75), (329, 0)),
    cheek=tr((47, 0), (52, .85), (54, .9), (62, .10), (66, 0), (196, 0), (212, .5), (226, .8), (229, 0), (309, 0), (313, .85), (316, .9), (322, .1), (326, 0)))
DOP = ((1.55, .02, 1.34), (-.84, -2.36, .02))  # Blup sare din cadă ca un dop și aterizează pe covor
_DX, _DY = tr((MAI[3], DOP[0][0]), (230, 1.40), (232, 1.18), (235, .86), (240, .36), (246, -.36), (RUG, DOP[1][0])), tr((MAI[3], DOP[0][1]), (230, -1.22), (232, -1.98), (235, -2.36), (239, -2.52), (RUG, DOP[1][1]))  # întâi spre noi, apoi peste cadă


def mare(t):
    """Blup: întreabă, așteaptă, face cu ochiul, suflă baloane, e împins afară din cadă, vine cu alt balon."""
    t = roata(float(t)); q = dict(NOU); q.update({n: float(v(t)) for n, v in _B.items()}); q["ry"], q["rz"] = D(q["ry"]), D(q["rz"]); q.update(k=K0, blush=1.0, pupil=1.08); q["sz"] = 1 + .014 * math.sin(t * math.pi / 12)
    if t < MAI[3]:  # plutește în cadă; pe măsură ce crește cel mic, e tot mai înghesuit
        q["x"] = float(tr((-48, .62), (62, .62), (76, .47), (104, .45), (113, .56), (118, .60), (128, .52), (141, .46), (146, .64), (192, .66), (203, .90), (215, 1.20), (227, 1.52))(t)); q["y"] = .18 - .10 * ne((t - 205) / 20); q["z"] = .92 + .022 * math.sin(t * math.pi / 24) + float(tr((192, 0), (204, .05), (215, .17), (227, .40))(t))
        for e, a in ((PLOP, .07), (JOS, .05), *((m, .06) for m in MAI)): x = t - e; q["z"] += a * math.exp(-x / 7.0) * math.sin(x * .55) if 0 <= x < 30 else 0.0
        for e in (12, 24): x = t - e; q["sz"] += .045 * math.exp(-x / 3.0) * math.sin(x * 1.1) if 0 <= x < 12 else 0.0  # tresare la fiecare bătaie din picior
        q["sz"] += float(tr((45, 0), (52, .05), (55, .06), (62, -.05), (68, 0), (112, 0), (116, .08), (121, -.08), (126, 0), (SUS - 2, 0), (SUS + 1, .10), (SUS + 6, 0), (208, 0), (224, .07), (227.5, -.10))(t))
        if POC + 3 <= t < 112: g = ne((t - POC - 3) / 3) * (1 - ne((t - 107) / 5)); q["happy"] = g; q["sz"] += .03 * g * math.sin(t * 2.1)
        if 160 <= t < 188: g = ne((t - 160) / 3) * (1 - ne((t - 183) / 5)); q["happy"] = g; q["armL"] = q["armR"] = .62 + .16 * g * math.sin(t * math.pi / 6)
        f = ne((t - 206) / 8); q["wide"] = f * .8; q["iris"] = 1 - .12 * f; q["pupil"] = 1.08 - .22 * f; return q
    if t < RUG:  # dopul: un arc prin fața uriașului, cu o tumbă
        u = (t - MAI[3]) / (RUG - MAI[3]); a, b = np.array(DOP[0]), np.array(DOP[1]); p = np.array((float(_DX(t)), float(_DY(t)), 0.0)); p[2] = a[2] + (b[2] - a[2]) * u + 4 * 2.35 * u * (1 - u); q["x"], q["y"], q["z"] = p; q["sz"] = 1 + .14 * math.exp(-(t - MAI[3]) / 4.0) * math.cos((t - MAI[3]) * .6); q["air"] = min(1.0, 4 * u * (1 - u) * 1.5)
        w = -2 * math.pi * ne((u - .06) / .80); h = .95 * q["k"] * q["sz"]; q["ry"] = w + D(12) * (1 - ne(u / .2)); q["x"] -= h * math.sin(w); q["z"] += h * (1 - math.cos(w)); q["wide"] = .8; q["iris"], q["pupil"] = .88, .86; return q
    x = t - RUG; q["x"], q["y"], q["z"] = DOP[1]; q["ry"] = -2 * math.pi; q["sz"] *= turtire(x, 7, .32)
    y = t - 264  # „Ieși!”: o săritură scurtă
    if -7 <= y < 0: u = (y + 7) / 7; q["z"] += 4 * .22 * u * (1 - u)
    elif 0 <= y < 11: q["sz"] *= turtire(y, 4, .16)
    v = ne((t - 276) / 3) * (1 - ne((t - 301) / 6)); q["ry"] += D(-15) * v; q["bx"] = -.26 * v; q["x"] -= .06 * v; q["wob"] = .035 * v * math.sin(t * 2.4); q["armL"] += .12 * v * math.sin(t * 1.9); q["armR"] += .12 * v * math.sin(t * 1.9 + 1)  # vocea uriașului îl suflă
    q["sz"] += float(tr((308, 0), (313, .05), (316, .06), (322, -.05), (328, 0), (340, 0), (347, -.10), (352, .10))(t)); w = ne((t - 340) / 4) * (1 - ne((t - 350) / 2)); q["wide"] = .8 * w; q["pupil"] -= .25 * w
    if t >= POC2: q["sz"] += .012 * sum(math.exp(-(t - h) / 2.5) * math.cos((t - h) * 1.4) for h in HO if t >= h); q["z"] += .10 * sum(math.sin(math.pi * (t - h) / 4) for h in HO if h <= t < h + 4)  # râsul uriașului îl saltă
    return q


# ---------------------------------------------------------------- corpurile strânse în cadă și unul lângă altul
def strans(q, cu, alt=None, umple=0.0):
    """Deformarea unui corp aflat în cadă: ce e sub margine încape, ce e deasupra se revarsă; alt = (unde e planul de atingere, partea)."""
    from mathutils import Euler
    import baie as G
    R = np.array(Euler((q["rx"], q["ry"], q["rz"]), "ZYX").to_matrix()); p, k = np.array((q["x"], q["y"], q["z"])), q["k"]

    def f(v):
        w = (v @ R.T) * k + p
        if alt: s = alt[1]; d = s * (w[:, 0] - alt[0]) / .11; w[:, 0] = alt[0] - s * .11 * np.logaddexp(0, -d)  # planul de atingere: obraz lipit de obraz
        if cu > 0: w[:, 0], w[:, 1] = G.in_cada(w[:, 0], w[:, 1], w[:, 2], cu, umple=umple)
        return ((w - p) / k) @ R
    return f


def atingere(qm, qb, t):
    """Unde se ating cei doi când cel mic crește: planul dintre ei (None = nu se ating)."""
    if not MAI[0] - 6 <= t < MAI[3]: return None
    a, b = qm["x"] + 1.06 * qm["k"], qb["x"] - 1.02 * qb["k"]; return (a + b) / 2 if a > b - .12 else None


# ---------------------------------------------------------------- baloanele de săpun
def _baloane():
    """Baloanele suflate din palmă: (pornire, viață, de unde, încotro, raza, fază). Primul e cel care ajunge pe nas."""
    g = np.random.default_rng(21); o = []
    for i in range(11): a = 54.5 + .75 * i; o.append((a, g.uniform(34, 60), (g.uniform(-.06, .06), g.uniform(-.05, .05), g.uniform(-.03, .08)), (g.uniform(-1.9, .5), g.uniform(-.9, .2), g.uniform(.6, 2.1)), g.uniform(.045, .115), g.uniform(0, 6.28)))
    for i in range(5): a = 317 + 1.1 * i; o.append((a, g.uniform(30, 44), (0, 0, 0), (g.uniform(-.2, 1.2), g.uniform(-.8, .2), g.uniform(.6, 1.8)), g.uniform(.04, .08), g.uniform(0, 6.28)))
    return o


BALOANE = _baloane()
AMB = [(x, y, z, r, w) for x, y, z, r, w in ((-1.9, 1.2, 3.2, .10, 0.3), (1.75, .9, 3.0, .13, 1.9), (.15, 1.5, 3.9, .075, 3.4), (2.05, -.2, 4.3, .09, 4.6), (-2.1, .3, 4.5, .12, 5.4), (1.15, 1.6, 4.9, .10, 2.6))]


def nas(q): h = 1.03 * q["k"] * q["sz"]; return np.array((q["x"] + .93 * q["k"] * math.sin(q["rz"]) - h * math.sin(-q["ry"]), q["y"] - .93 * q["k"] * math.cos(q["rz"]) - h * math.sin(q["rx"]), q["z"] + h * math.cos(q["rx"])))


def drum(t, a, b, p0, p1, h, leg):
    """Drumul unui balon mare: pleacă repede, încetinește, plutește legănat până pe nas."""
    u = float(np.clip((t - a) / (b - a), 0, 1)); e = 1 - (1 - u) ** 1.7; p = p0 + (p1 - p0) * e; p[2] += 4 * h * e * (1 - e) + leg * math.sin(t * .42) * (1 - e); p[0] += leg * .8 * math.sin(t * .31 + 1) * (1 - e); return p


# ---------------------------------------------------------------- picături și spumă aruncată
def _stropi():
    """Fiecare strop: (cadrul, de unde, viteza, raza). Unitățile: pe secundă; gravitația 13."""
    g = np.random.default_rng(5); A, S = [], []

    def inel(t, c, n, v, h, r, e=.25, jos=0.0):
        for i in range(n): a = 2 * math.pi * (i + g.uniform(-.3, .3)) / n if t > 180 else math.radians(50 + 260 * (i + g.uniform(.2, .8)) / n); w = v * g.uniform(.6, 1.25); A.append((t + g.uniform(0, 1.2), (c[0] + e * math.cos(a), c[1] + e * math.sin(a), c[2]), (w * math.cos(a), w * math.sin(a) - jos, h * g.uniform(.55, 1.2)), r * g.uniform(.55, 1.3)))

    def spuma(t, c, n, v, h, r):
        for i in range(n): a = math.radians(100 + 190 * (i + g.uniform(.2, .8)) / n); w = v * g.uniform(.5, 1.2); S.append((t + g.uniform(0, 1.0), (c[0] + .25 * math.cos(a), c[1] + .25 * math.sin(a), c[2]), (w * math.cos(a), w * math.sin(a) - .3, h * g.uniform(.5, 1.15)), r * g.uniform(.6, 1.3)))
    inel(PLOP, (*GAURA, 1.35), 20, 1.7, 4.6, .055); spuma(PLOP, (*GAURA, 1.38), 9, 1.7, 3.6, .36); inel(SUS, (*GAURA, 1.35), 12, 1.3, 4.0, .045); spuma(SUS, (*GAURA, 1.4), 6, 1.4, 3.4, .30); inel(JOS, (*GAURA, 1.35), 14, 1.6, 3.2, .05)
    for i, m in enumerate(MAI): inel(m + 1, (-.55 + .15 * i, -.2, NIVEL[0] - .12 * i), 9 + 2 * i, 1.6 + .3 * i, 3.4 + .4 * i, .05 + .008 * i, .55 + .25 * i)
    inel(MAI[3], (1.5, .0, 1.3), 14, 1.5, 4.2, .07); spuma(MAI[3], (1.5, 0, 1.4), 6, 1.2, 3.8, .3)
    for i, h in enumerate(HO): inel(h, (.15, -.15, 1.35), 12 + 5 * i, 2.6 + .5 * i, 4.6 + .6 * i, .07 + .014 * i, 1.25, .8 + .4 * i); spuma(h, (.15, -.4, 1.45), 4 + i, 2.4, 4.4, .36)
    return A, S


STROPI, SPUMA = _stropi()


def _sparte():
    """Balonul spart: raze scurte care țâșnesc de pe marginea lui. (cadrul, unghiul, raza balonului, cât fuge, grosimea, lungimea)."""
    g = np.random.default_rng(12); o = []
    for e, R, n, v, r in ((POC, R1, 10, .30, .020), (POC2, R2, 13, .62, .042)):
        for i in range(n): o.append((e, 2 * math.pi * (i + g.uniform(-.28, .28)) / n, R, v * g.uniform(.65, 1.25), r * g.uniform(.8, 1.25), r * g.uniform(2.6, 4.4)))
    return o


SPARTE = _sparte()


def zboara(d, t, frana=0.0):
    """Unde e stropul la cadrul t: aruncat în sus, cade; spuma (frana > 0) încetinește în aer. None = nu se vede."""
    a = (t - d[0]) / FPS
    if a < 0 or a > 1.6: return None
    p, v = d[1], d[2]; e = (1 - math.exp(-frana * a)) / frana if frana else a; g = 13.0 if not frana else 6.5; z = p[2] + v[2] * e - .5 * g * a * a; x, y = p[0] + v[0] * e, p[1] + v[1] * e
    r = (abs(x) / 2.2) ** 2.35 + (abs(y) / 1.12) ** 2.35; jos = nivel(t) if r < 1 else 1.55 if r < 1.32 and z > 1.3 else .02
    return None if z < jos and a > .06 else (np.array((x, y, max(z, jos))), a)


# coroana de apă de la plonjon (când sare Blup afară, uriașul umple cada: acolo zboară doar stropi): (cadrul, unde, raza, înălțimea, vârfuri, cât ține)
COROANE = ((PLOP, GAURA, .55, .90, 9, 11), (SUS, GAURA, .48, .42, 8, 8), (JOS, GAURA, .52, .46, 9, 9), (HO[1], (.2, 0), 1.9, .55, 15, 8), (HO[2], (.15, 0), 1.95, .85, 15, 9), (HO[3], (.1, 0), 2.0, 1.35, 14, 12))


def coroana(d, t, z):
    """Pânza rotundă de apă care sare în jurul celui căzut: groasă, cu vârfuri rotunjite, se deschide spre afară."""
    e, (cx, cy), R, H, n, dur = d; u = (t - e) / dur
    if not 0 < u < 1: return None
    a = np.linspace(0, 2 * math.pi, 144, endpoint=False); r0 = R * (.40 + .85 * (1 - (1 - u) ** 2)); h = H * 4 * u * (1 - u) * (1.15 - .4 * u) * (.52 + .48 * (.5 + .5 * np.cos(n * a + 1.3 * np.sin(2 * a))) ** .8 + .10 * np.sin(3 * a + 2)); g = .052 * (1 - .45 * u); P_ = []
    for v in np.linspace(0, 1, 9): P_.append((r0 * (1 + (.18 + .40 * u) * v * v) + g * (1 - .3 * v), z - .06 + (h + .06) * v))
    c = r0 * (1.18 + .40 * u)
    for q in np.linspace(.15, math.pi - .15, 7): P_.append((c + g * .85 * math.cos(q), z + h + g * 1.1 * math.sin(q)))
    for v in np.linspace(1, 0, 9): P_.append((r0 * (1 + (.18 + .40 * u) * v * v) - g * (1 - .3 * v), z - .06 + (h + .06) * v))
    V = []
    for i, (r, zz) in enumerate(P_):  # rămâne în cadă: ce ar trece de margine se lipește de ea
        x, y = cx + r * np.cos(a), cy + r * np.sin(a) * .92; m = .955 if i < 12 else .925; q = np.maximum(1, (np.abs(x / (2.30 * m)) ** 2.35 + np.abs(y / (1.22 * m)) ** 2.35) ** (1 / 2.35)); V.append(np.stack([x / q, y / q, zz], -1))
    return np.concatenate(V)


NCOR = 25  # rândurile din coroană


def _sorb():
    """Picăturile pe care le soarbe când crește: (cadrul, durata, unghiul, raza de unde vin, mărimea)."""
    g = np.random.default_rng(31); return [(m - 2 + g.uniform(0, 5), g.uniform(6, 9), g.uniform(0, 6.28), g.uniform(.95, 1.5), (.045 + .012 * i) * g.uniform(.7, 1.3)) for i, m in enumerate(MAI) for _ in range(9 + 2 * i)]


SORB = _sorb()
BULE = [(121.5 + 1.7 * i, 9 + (i * 7) % 5, (.09 * math.sin(i * 2.3), .07 * math.cos(i * 1.7)), .022 + .008 * ((i * 5) % 4)) for i in range(10)]  # „blub, blub”: (cadrul, durata, abaterea, raza)
PALARIE = (MAI[3] + 1, 259)  # spuma de pe cap rămâne în aer când sare Blup și îi cade la loc după ce aterizează

# ---------------------------------------------------------------- valurile din cadă
UNDE = [(PLOP, *GAURA, .16), (SUS, *GAURA, .10), (JOS, *GAURA, .13), *((m + 1, -.5, -.2, .06) for m in MAI[:3]), (12, .3, 0, .012), (24, .3, 0, .012)]


def val(t):
    """Înălțimea apei în fiecare punct: legănatul din cadă și inelele de la fiecare plonjon."""
    def f(x, y):
        z = .014 * np.sin(2.3 * x + .16 * t) * np.cos(2.0 * y - .11 * t) + .010 * np.sin(4.1 * x - 3.0 * y + .21 * t)
        for e, cx, cy, a in UNDE:
            w = t - e
            if not 0 <= w < 44: continue
            r = np.hypot(x - cx, y - cy); c = w * .15; z = z + a * math.exp(-w / 9.0) * np.cos(6.2 * (r - c)) * np.exp(-((r - c) / .55) ** 2) * (1 if w > 1 else w)
        return z
    return f


# ---------------------------------------------------------------- filmul
def shots(): return [dict(n="cada", a=0, b=FINAL)]


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii). „b” = Blup, „m” = cel mic (și când e uriaș)."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


_CAM = ((-48, (-.02, -7.7, 3.50), (.02, 0, 1.92)), (-12, (-.09, -7.25, 3.36), (-.04, 0, 1.86)), (34, (-.10, -7.25, 3.36), (-.06, 0, 1.88)), (51, (-.10, -7.40, 3.40), (-.07, 0, 1.93)), (62, (-.14, -7.20, 3.37), (-.12, 0, 1.97)), (76, (-.27, -6.60, 3.28), (-.29, 0, 1.99)), (97, (-.32, -6.30, 3.24), (-.36, 0, 1.99)),
        (113, (-.28, -6.9, 3.42), (-.26, 0, 1.88)), (124, (-.26, -6.6, 3.42), (-.28, 0, 1.62)), (143, (-.18, -6.35, 3.30), (-.18, -.1, 1.64)), (148, (-.16, -7.0, 3.40), (-.14, 0, 2.05)), (157, (-.14, -7.2, 3.42), (-.10, 0, 1.98)), (168, (-.10, -7.4, 3.46), (-.04, 0, 1.96)), (191, (.0, -10.0, 4.20), (.0, 0, 2.26)), (228, (.0, -10.9, 4.45), (.0, 0, 2.34)), (250, (-.02, -11.2, 4.60), (.0, 0, 2.20)),
        (276, (.0, -10.9, 4.45), (.02, 0, 2.30)), (306, (.0, -10.7, 4.38), (.02, 0, 2.32)), (335, (.0, -9.9, 4.10), (.0, 0, 2.44)), (344, (.0, -10.4, 4.25), (.02, 0, 2.36)), (360, (0, -10.7, 4.3), (0, 0, 2.30)))
_CT = [tr(*((f, (*a, *b)[i]) for f, a, b in _CAM)) for i in range(6)]
SOC = ((12, .012), (24, .012), (PLOP, .045), (JOS, .028), (192, .018), (204, .024), (216, .032), (228, .060), (RUG, .040), (276, .055), (288, .055), (300, .03), *((h, .03 + .012 * i) for i, h in enumerate(HO)))  # tremuratul camerei


def cam(t):
    t = roata(float(t)); v = [float(c(t)) for c in _CT]; s = sum(a * math.exp(-(t - e) / 3.2) * math.cos((t - e) * 1.55) for e, a in SOC if 0 <= t - e < 18); return (v[0] + .4 * s, v[1], v[2] + s), (v[3] + .4 * s, v[4], v[5] + s), 44


UITE_MIC = ((-48, "cam"), (-34, "b"), (-13, "cam"), (4, "b"), (13, "cam"), (59, "bal"), (POC + 1, "cam"), (103, "b"), (112, "cam"), (SUS, "cam"), (170, "b"), (180, "cam"), (228, "cam"), (234, "b"), (262, "b"), (276, "cam"), (284, "b"), (296, "cam"), (319, "bal"), (POC2 + 1, "cam"))
UITE_MARE = ((-48, "cam"), (-37, "m"), (-13, "cam"), (1, "m"), (22, "cam"), (29, "m"), (43, "cam"), (54, "m"), (68, "bal"), (POC + 1, "m"), (122, "gaura"), (SUS, "m"), (164, "cam"), (174, "m"), (217, "cam"), (228, "cam"), (253, "m"), (262, "m"), (300, "m"), (306, "cam"), (314, "bal"), (POC2 + 1, "m"), (344, "cam"))


def ochi(q): h = 1.25 * q["k"] * q["sz"]; return np.array((q["x"] + .75 * q["k"] * math.sin(q["rz"]) + h * math.sin(q["ry"]), q["y"] - .75 * q["k"] * math.cos(q["rz"]) - h * math.sin(q["rx"]), q["z"] + h))


def privire(q, lista, t, tinte):
    """Încotro se uită, în spațiul capului: trece lin de la o țintă la alta."""
    k = max([n for n, (a, _) in enumerate(lista) if a <= t], default=0); p = tinte(lista[k][1])
    if k: w = ne((t - lista[k][0]) / 3.5); p = tinte(lista[k - 1][1]) * (1 - w) + p * w
    d = p - ochi(q); d /= np.linalg.norm(d) + 1e-9; c, s = math.cos(q["rz"]), math.sin(q["rz"]); x, y = c * d[0] + s * d[1], -s * d[0] + c * d[1]
    return float(np.clip(.95 * x + (.9 * np.sign(x) * y if y > 0 else 0), -.60, .60)), float(np.clip(d[2] - .20, -.44, .58))


class Scene(P.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import bpy
        import baie as G
        import blup as B
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.G, s.bpy, s.M, s.V = B, L, G, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = G.construieste(sc); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .34
        s.b = B.Blup(c); s.b.colour("roz"); s.m1 = B.Blup(c, "micul"); s.m1.colour(tuple(GALBEN))
        em = s.m1.eyes[1].data.copy(); s.oc2 = s.m1.eye.copy(); em.materials[0] = s.oc2; s.m1.eyes[1].data = em  # ochiul lui drept are privirea lui, ca să se poată uita cruciș
        me = bpy.data.meshes.new("apa"); B.set_mesh(me, G.apa(1.28, lambda x, y: 0 * x * y), G.FATA_APA); me.materials.append(G.mat_apa(plin=.38)); s.apa = L.obj(c, "apa", me); sc.cycles.transparent_max_bounces = 14
        sp = G.mat_spuma(); s.mov = [G.smoc_spuma(i, sp) for i in range(7)]; g = np.random.default_rng(14); s.sp = []
        for i in range(64):  # spuma de pe apă: smocuri mari pe margini, mici spre mijloc
            a, u = g.uniform(0, 6.283), math.sqrt(g.uniform(.02, 1)); x, y = G.oval(a, .84 * u); s.sp.append((L.obj(c, "spuma", s.mov[i % 7], (0, 0, -60), (0, 0, g.uniform(0, 6.28))), float(x), float(y), g.uniform(.55, 1.15) * (.75 + .35 * u), g.uniform(0, 6.28)))
        for a, k in ((-1.36, .62), (-.88, .85), (-.70, .55), (-2.62, .75), (3.0, .7), (.12, .8)): x, y = G.oval(a, 1.0, .05); L.obj(c, "spuma_m", s.mov[int(k * 10) % 7], (x, y, 1.565), (0, 0, a), k * .72); L.obj(c, "spuma_m", s.mov[int(k * 20) % 7], (x * 1.035, y * 1.06, 1.45), (.9, 0, a + math.pi / 2), k * .5)  # spuma trecută peste margine
        s.haia, s.haib = [L.obj(c, "spuma_cap", G.topite(f"pufoasa{i}", b, sp, .03, .05), (0, 0, -60)) for i, b in enumerate(CACIULI)]  # căciulile de spumă
        s.palma = L.obj(c, "spuma_mana", s.mov[2], (0, 0, -60)); bm = G.mat_balon(); q, sc_ = G.balon_mesh(bm); s.bal = [(L.obj(c, "balon", q, (0, 0, -60)), L.obj(c, "balon_s", sc_, (0, 0, -60))) for _ in range(2 + len(BALOANE) + len(AMB))]
        ap = G.mat_apa("strop", G.ALBASTRU, .22); st = L.ball_mesh("strop", 1, ap, 20); s.st = [(L.obj(c, "strop", st, (0, 0, -60)), d) for d in STROPI]; s.fl = [(L.obj(c, "spuma_z", s.mov[i % 7], (0, 0, -60)), d) for i, d in enumerate(SPUMA)]
        s.cor = [L.obj(c, "coroana", bpy.data.meshes.new("coroana")) for _ in COROANE]; [o.data.materials.append(ap) for o in s.cor]; s.sg = [L.obj(c, "sorb", st, (0, 0, -60)) for _ in SORB]
        bl = s.r["bule"] = G.O.lumina_proprie("bula", (.80, .95, 1.0), .95); bl = L.ball_mesh("bula", 1, bl, 16); s.bu = [L.obj(c, "bula", bl, (0, 0, -60)) for _ in BULE]; s.sb = [L.obj(c, "bula", bl, (0, 0, -60)) for _ in SPARTE]
        # valul care acoperă ecranul: o pânză groasă de apă în fața camerei, cu creasta de spumă
        s.vl = bpy.data.objects.new("val", None); c.objects.link(s.vl); mv = G.mat_apa("val", G.ALBASTRU, .30); s.pz = L.obj(c, "val_p", bpy.data.meshes.new("val")); s.pz.data.materials.append(mv); s.pz.parent = s.vl; g = np.random.default_rng(9); s.cr = []
        sv = sp.copy(); sv.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .42; mv = [m.copy() for m in s.mov]; [m.materials.clear() or m.materials.append(sv) for m in mv]
        for i in range(72): o = L.obj(c, "val_s", mv[i % 7]); o.parent = s.vl; s.cr.append((o, -1.30 + 2.6 * (i % 48 + g.uniform(-.4, .4)) / 47, g.uniform(-.055, .045) if i < 48 else g.uniform(-.16, -.07), g.uniform(.34, .70) * (1 if i < 48 else .72), g.uniform(0, 6.28)))
        s.pet = [(L.obj(c, "val_b", q), L.obj(c, "val_b", sc_), g.uniform(-1.15, 1.15), .30 + 2.6 * (i + g.uniform(0, .8)) / 40, g.uniform(.020, .050) * (1 + 1.3 * (i % 5 == 0)), g.uniform(0, 6.28)) for i in range(40)]  # bule de aer care urcă prin val
        for o in s.pet: o[0].parent = o[1].parent = s.vl
        s.surf = G.rata(c); s.surf.parent = s.vl; s.surf.rotation_mode = "ZYX"
        # lucrurile care saltă când strigă uriașul
        s.salt = [(o, o.location.copy(), o.rotation_euler.copy(), i) for i, o in enumerate([o for o in c.objects if o.name.split(".")[0] in ("sticla", "capac", "eticheta", "ghiveci", "planta", "prosop_r", "prosop_s", "papuc", "papuc_m")])]
        toti = [o for b in (s.b, s.m1) for o in (*b.parts.values(), *b.eyes)] + [s.haia, s.haib, s.palma]
        s.key = L.key(sc, c, toti, 260, (-2.6, -7.2, 6.0)); s.key.data.size = 4.2; L.aim(s.key, (-2.6, -7.2, 6.0), (0, 0, 1.9))

    def baloane(s, t, qm, qb):
        """Unde e fiecare balon: cele două mari, cele mici suflate din palmă, cele din aer."""
        o = []; pm, pb = SUFLA
        u = ne((t - 53.5) / 7); o.append((drum(t, 54, 87, pm, nas(mic(min(t, POC))) + np.array((0, -R1 * .92, .03)), .32, .10), R1 * u) if 53.5 < t < POC else None)
        u = ne((t - 315) / 9); o.append((drum(t, 316, 332, pb, nas(mic(min(t, POC2))) + np.array((0, -R2 * .9, .05)), .25, .10), R2 * u) if 315 < t < POC2 else None)
        for a, vi, d, v, r, w in BALOANE:
            x = (t - a) / FPS; p0 = (pm if a < 200 else pb) + np.array(d)
            if not 0 < t - a < vi: o.append(None); continue
            e = (1 - math.exp(-2.0 * x)) / 2.0; o.append((p0 + np.array(v) * e + np.array((.06 * math.sin(3 * x + w), .04 * math.sin(2.2 * x), .22 * x + .04 * math.sin(4 * x + w))), r * ne((t - a) / 3) * (1 if t - a < vi - .6 else 1.15)))
        for x, y, z, r, w in AMB: o.append((np.array((x + .14 * math.sin(t * .045 + w), y, z + .25 * math.sin(t * .021 + w))), r))
        return o

    def pe_dos(s, W, M, p):
        """Din lume înapoi pe corpul în repaus."""
        Mi = np.linalg.inv(M); T_ = np.atleast_2d(W) @ Mi[:3, :3].T + Mi[:3, 3]; v = T_.copy()
        for _ in range(8): v = v + (T_ - s.B.deform(v, p))
        return v

    def brat_spuma(s, t, q, p):
        """Brațul care ține spuma și suflă peste ea: vine prin față, cu palma în sus și degetele desfăcute."""
        from mathutils import Euler
        for (a, b), l, h1, dir_ in PALME:
            k = ne((t - a) / 5) * (1 - ne((t - b + 5) / 5))
            if k < .02: continue
            M = np.eye(4); Rm = np.array(Euler((q["rx"], q["ry"], q["rz"]), "ZYX").to_matrix()); M[:3, :3] = Rm * q["k"]; M[:3, 3] = (q["x"], q["y"], q["z"]); a0, h0 = s.B.arm_pts(l, q["armL" if l < 0 else "armR"], q["fL" if l < 0 else "fR"]); h = s.pe_dos(np.array(h1), M, p)[0]; h = h0 + (h - h0) * k; L_ = float(np.linalg.norm(h - a0)); t1 = Rm.T @ np.array(dir_, float); t1 /= np.linalg.norm(t1); d0 = np.array((l * .86, -.62, -.10)); P_ = hermite(a0, d0 * L_ * 1.1, h, t1 * L_ * .8, 18); u = np.linspace(0, 1, 18); ax = Rm.T @ np.array((0, .80, .60)); return l, P_, .125 + .035 * k * np.clip((u - .72) / .2, 0, 1), palma(h, t1, tuple(ax), .72 * k, -l, 1.5) if k > .25 else ()
        return None

    def pe_cap(s, o, q, p, k, dz=0.0):
        """Pune un lucru pe creștet: urmează capul turtit, aplecat, rotit."""
        from mathutils import Euler
        v = s.B.deform(np.array([(0, .02, 1.90)]), p)[0]; E = Euler((q["rx"], q["ry"], q["rz"]), "ZYX"); w = np.array(E.to_matrix()) @ (v * q["k"] + np.array((0, 0, dz))) + np.array((q["x"], q["y"], q["z"])); o.location = w; o.rotation_mode = "ZYX"; o.rotation_euler = E; o.scale = (k,) * 3; return w

    def cap(s, V, q):
        """Creștetul unui Blup, în lume, fără deformări (pentru căciula care zboară)."""
        from mathutils import Euler
        return np.array(Euler((q["rx"], q["ry"], q["rz"]), "ZYX").to_matrix()) @ np.array((0, .02, 1.90 * q["sz"])) * q["k"] + np.array((q["x"], q["y"], q["z"]))

    def misca(s, o, fel, f):
        """Un lucru aruncat: poziția, mărimea și neclaritatea de mișcare."""
        o.animation_data_clear(); x = fel(f)
        if x is None: o.location = (0, 0, -60); return
        o.scale = (x[1],) * 3
        if len(x) > 2: o.rotation_euler = x[2]
        if s.blur:
            for e in (-.25, .25): y = fel(f + e) or x; o.location = y[0]; o.keyframe_insert("location", frame=f + e)
        o.location = x[0]

    def frame(s, f, balls=None, say=None, h=.02):
        B, G, L, r = s.B, s.G, s.L, s.r; t = roata(float(f)); v = say.get(f % FINAL) if say else None; qm, qb = mic(t), mare(t); z = nivel(t); W = val(t); bal = s.baloane(t, qm, qb); cm = cam(t); mari = [b for b in (bal[0] if t < 200 else bal[1],) if b]
        tinte = dict(cam=np.array(cm[0]), m=ochi(qm), b=ochi(qb), gaura=np.array((*GAURA, 1.4)), bal=mari[0][0] if mari else nas(qm) + np.array((0, -.3, 0))); T = lambda n: tinte[n]  # noqa: E731
        qm["lx"], qm["lz"] = privire(qm, UITE_MIC, t, T); qb["lx"], qb["lz"] = privire(qb, UITE_MARE, t, T); qm["lx"] = qm.get("lx_", qm["lx"]); pm, pb = s.poza_mica(qm), s.poza_mica(qb)
        if 57 <= t < 68 or 317 <= t < 327: a = ne((t - (58 if t < 200 else 318)) / 3); pm.lidL, pm.lidR = max(pm.lid, 1 - ne((t - (64 if t < 200 else 323)) / 3)), pm.lid + (.12 - pm.lid) * a  # deschide un singur ochi
        if 294 <= t < 306: pb.lidL, pb.lidR = pb.lid, min(pb.lid, 1 - .86 * ne((t - 295) / 3))  # după strigăt, Blup se uită întâi cu un singur ochi
        if v:
            vo, vw, vr, k = v[1]; x = pb if v[0] == "b" else pm; x.open += (vo - x.open) * k; x.width += (vw - x.width) * k; x.round += (vr - x.round) * k; x.open, x.round = float(np.clip(x.open, 0, 1.6)), float(np.clip(x.round, 0, 1))
        # strânși în cadă
        xa = atingere(qm, qb, t); cu = ne((t - MAI[0]) / 8); pm.post = strans(qm, cu, (xa, 1) if xa is not None else None, .26 * ne((t - 224) / 14)) if t >= MAI[0] - 6 else None; pb.post = strans(qb, ne((t - MAI[0]) / 8), (xa, -1) if xa is not None else None) if MAI[0] - 6 <= t < MAI[3] else None
        s.m1.colour(tuple(GALBEN + (VERDE - GALBEN) * min(1.0, float(tr((191, 0), (200, .30), (212, .58), (224, .82), (236, 1), (339, 1), (358, .25))(t)))))
        pb.brat = s.brat_spuma(t, qb, pb); pb.lipire = .05 if pb.brat else None; s.pune(s.b, f, mare, pb, h); s.pune(s.m1, f, mic, pm, max(h * 1.4, .028) if qm["k"] < 1 else h * 1.05)
        cr = ne((t - 80) / 5) * (1 - ne((t - POC - 1) / 2)) + ne((t - 328) / 4) * (1 - ne((t - POC2 - 1) / 2)); N, Q = s.m1.eye.node_tree.nodes, s.oc2.node_tree.nodes
        for n in ("PUP", "IRI", "INEL"): Q[n].inputs["From Min"].default_value, Q[n].inputs["From Max"].default_value = N[n].inputs["From Min"].default_value, N[n].inputs["From Max"].default_value
        for M, e in ((N, 1), (Q, -1)): M["PRIV"].inputs[0].default_value = pm.look[0] * (1 - .7 * cr) + e * .46 * cr; M["PRIV"].inputs[2].default_value = pm.look[1] * (1 - cr) - .34 * cr  # cruciș, spre balonul de pe nas
        # apa și spuma
        B.set_mesh(s.apa.data, G.apa(z, W), G.FATA_APA); C = []
        if t < MAI[3]: C.append((qb["x"], qb["y"], 1.00 * K0 + .10))
        if t >= 129: C.append((qm["x"], qm["y"], 1.0 * qm["k"] * ne((t - 128) / 5) + .08))
        gr = float(tr((PLOP - 1, 0), (PLOP + 3, .85), (129, .42), (134, 0))(t)); C += [(*GAURA, gr)] if gr > .02 else []; ka = float(G.kin(z)) - .075
        for o, hx, hy, k, w in s.sp:
            x, y = hx + .04 * math.sin(t * .05 + w), hy + .03 * math.sin(t * .043 + 2 * w); k0 = k
            for _ in range(3):
                for cx, cy, cr_ in C:
                    dx, dy = x - cx, y - cy; d = math.hypot(dx, dy) + 1e-6; q = cr_ + .16 * k0
                    if d < q: x, y = cx + dx / d * q, cy + dy / d * q
                e = (abs(x / (G.A0 * ka)) ** G.NE + abs(y / (G.B0 * ka)) ** G.NE) ** (1 / G.NE)
                if e > 1: x, y = x / e, y / e
            for cx, cy, cr_ in C: k *= ne((math.hypot(x - cx, y - cy) - cr_ + .22) / .22)
            zi = z + float(W(np.float64(x), np.float64(y))) - .03
            for e, a in ((PLOP, .55), (SUS, .30), (JOS, .30)):
                c_ = (t - e - 3 * math.hypot(x - GAURA[0], y - GAURA[1])) / 9
                if 0 < c_ < 1: zi += a * math.exp(-1.6 * math.hypot(x - GAURA[0], y - GAURA[1])) * 4 * c_ * (1 - c_)
            o.location = (x, y, zi) if k > .05 else (0, 0, -60); o.scale = (k,) * 3
        # căciulile de spumă, rățușca, spuma din palmă
        s.haia.rotation_mode = "ZYX"; a, b = PALARIE
        if a < t < b: u = (t - a) / (b - a); p0, p1 = (s.cap(s.V, mare(x)) for x in (a, b)); q_ = p0 + (p1 - p0) * ne(u) ** 1.0; s.haia.location = (q_[0] - 4 * .86 * u ** 1.6 * (1 - u), q_[1] - 4 * .30 * u * (1 - u), q_[2] + 4 * 1.55 * u * (1 - u)); s.haia.rotation_euler = (.25 * math.sin(t * .5), .35 * math.sin(t * .37), 1.2 * u); s.haia.scale = (K0 * (1.04 + .05 * math.sin(t)),) * 3
        else: x = t - b; s.pe_cap(s.haia, qb, pb, .98 * K0); s.haia.scale = (.98 * K0 * (1 + .25 * math.exp(-x / 2.5) * math.cos(x * .8)),) * 2 + (.98 * K0 * (1 - .40 * math.exp(-x / 2.5) * math.cos(x * .8)),) if 0 <= x < 16 else s.haia.scale
        kb = .60 * float(tr((128, 0), (131, 1), (190, 1), (236, 1.7), (HO[3], 1.7))(t))
        if t >= 129: s.pe_cap(s.haib, qm, pm, kb)
        else: s.haib.location = (0, 0, -60)
        s.rata(t, qm, pm, kb, z, W); km = float(tr((47, 0), (51, .72), (54.5, .72), (61, .12), (63, 0))(t)) if t < 200 else float(tr((309, 0), (313.5, .74), (316, .74), (322, .12), (324, 0))(t))
        if km > .02: s.palma.location = SUFLA[t > 200]; s.palma.scale = (km,) * 3
        else: s.palma.location = (0, 0, -60)
        # baloanele, stropii
        for (a, b), p in zip(s.bal, bal):
            for o in (a, b): o.location = tuple(p[0]) if p else (0, 0, -60); o.scale = ((p[1],) * 3 if not p or p[1] < R1 * .99 else (p[1] * (1 + .03 * math.sin(t * .9)), p[1], p[1] * (1 - .03 * math.sin(t * .9)))) if p else (1,) * 3
        n1, n2 = nas(mic(POC)) + np.array((0, -.12, 0)), nas(mic(POC2)) + np.array((0, -.25, 0))

        def strop(d):
            def x(g): p = zboara(d, roata(float(g))); return None if p is None else (p[0], d[3] * (1 - .5 * ne((p[1] - .8) / .6)))
            return x

        def puf(d): return lambda g: (lambda p: None if p is None else (p[0], d[3] * (1 - .35 * ne((p[1] - .6) / .8)), (p[1] * 5 + d[3] * 9, p[1] * 3, d[3] * 20)))(zboara(d, roata(float(g)), 1.5))
        for o, d in s.st: s.misca(o, strop(d) if t >= 0 else lambda g: None, f)
        for o, (e, w, R, v, gr, lg) in zip(s.sb, SPARTE):
            u = (t - e + .5) / 5.5
            if not 0 < u < 1: o.location = (0, 0, -60); continue
            d = R * .85 + v * (1 - (1 - u) ** 2.2); n0 = n1 if e == POC else n2; o.location = (n0[0] + d * math.cos(w), n0[1] - .10, n0[2] + d * math.sin(w) - .10 * u * u); o.rotation_euler = (0, -w, 0); a = 1 - ne((u - .45) / .55); o.scale = (lg * a, gr * a, gr * a)
        for o, d in s.fl: s.misca(o, puf(d) if t >= 0 else lambda g: None, f)
        for o, d in zip(s.cor, COROANE):
            V = coroana(d, t, z); o.hide_render = V is None
            if V is not None: B.set_mesh(o.data, V, G.B.grid_faces(NCOR, 144, True))
        for o, (a, dur, w, ra, r0) in zip(s.sg, SORB):  # apa sare din cadă în el
            u = (t - a) / dur
            if not 0 < u < 1: o.location = (0, 0, -60); continue
            p0 = np.array((qm["x"] + ra * math.cos(w) * (.8 + .5 * qm["k"]), qm["y"] + .62 * ra * math.sin(w) - .25, z)); p1 = np.array((qm["x"], qm["y"], qm["z"] + .75 * qm["k"])); p = p0 + (p1 - p0) * u * u; o.location = (p[0], p[1], p[2] + 4 * .42 * u * (1 - u)); o.scale = (r0 * ne(u * 4),) * 3
        for o, (a, dur, d, r0) in zip(s.bu, BULE):
            u = (t - a) / dur; o.location = (qm["x"] + d[0], qm["y"] - .62 + d[1], .92 + (z - .90) * u) if 0 < u < 1 else (0, 0, -60); o.scale = (r0 * (1 + .5 * u),) * 3
        # baia tremură când strigă uriașul
        b = sum(a * abs(math.sin((t - e) * .9)) * math.exp(-(t - e) / 5.0) for e, a in ((228, .7), (276, 1.0), (288, 1.0), (300, .5), *((h, .6 + .15 * i) for i, h in enumerate(HO))) if 0 <= t - e < 16)
        for o, p, e, i in s.salt: o.location = p + s.V((0, 0, .075 * b * (1 if o.name.startswith(("sticla", "capac", "eticheta")) else .6))); o.rotation_euler = (e.x, e.y + .05 * b * math.sin(t * 1.7), e.z)
        G.fulgi(r["fulgi"], (f % FINAL) / FPS); s.valul(f, cm); u = ne((t - 60) / 14) * (1 - ne((t - 104) / 8)); fo = np.array((0, -.9, 2.0)) * (1 - u) + np.array((-.8, -1.5, 2.05)) * u; c0, c1 = np.array(cm[0]), np.array(cm[1])
        if 358 <= f % FINAL < 370: fo = c0 + (c1 - c0) / np.linalg.norm(c1 - c0) * 2.0  # clar pe creasta valului
        L.camera(s.sc, *cm[:2], cm[2], tuple(fo), 5.6); s.sc.frame_set(f)

    def rata(s, t, qm, pm, kb, z, W):
        """Rățușca mov: plutește, e aruncată în sus când țâșnește cel mic și îi aterizează pe cap, unde rămâne."""
        e = s.r["rata"]; x0, y0 = -1.55, .42; e.scale = (.95,) * 3; e.rotation_mode = "ZYX"; pl = lambda x, y: z + float(W(np.float64(x), np.float64(y))) - .05  # noqa: E731
        if t < -34: e.location = (0, 0, -60); return  # a plecat cu valul
        if t < SUS + 1: h = -.6 * (1 - el(t + 34, 3.0, .75)) if t < 0 else .55 * math.sin(math.pi * float(np.clip((t - PLOP - 3) / 12, 0, 1))) if t > PLOP else 0.0; e.location = (x0 + .05 * math.sin(t * .05), y0, pl(x0, y0) + h); e.rotation_euler = (.05 * math.sin(t * .13), .09 * math.sin(t * .11) - .5 * h, .45 + .12 * math.sin(t * .05)); return
        w = s.pe_cap(e, qm, pm, .95, .135 * kb / .6 + .02); a, b = SUS + 1, 163
        if t < b: u = (t - a) / (b - a); p = np.array((x0, y0, z)) * (1 - u) + np.array(w) * u; e.location = (p[0], p[1], p[2] + 4 * 1.45 * u * (1 - u)); e.rotation_euler = (0, 2 * math.pi * u, .45 * (1 - u)); return
        h = sum(4 * a_ * ((t - e_) / 9) * (1 - (t - e_) / 9) for e_, a_ in ((172, .10), *((m + 2, .22 + .05 * i) for i, m in enumerate(MAI)), (276, .30), (288, .30), *((q + 1, .2) for q in HO[:1])) if 0 <= t - e_ < 9); x = t - b
        e.location = tuple(np.array(w) + np.array((0, 0, h))); e.scale = (.95 * (1 + .12 * math.exp(-x / 3) * math.sin(x)), .95 * (1 + .12 * math.exp(-x / 3) * math.sin(x)), .95 * (1 - .18 * math.exp(-x / 3) * math.sin(x)))
        if t >= HO[1]: u = (t - HO[1]) / 14; e.location = (e.location[0] - .50 * u, e.location[1] - 1.3 * u, e.location[2] + 4 * 1.05 * u * (1.3 - u)); e.rotation_euler = (0, -5 * u, -1.2 * u)

    def valul(s, f, cm):
        """Pânza de apă din fața camerei: urcă până acoperă tot, apoi se scurge cu rățușca pe creastă."""
        g = float(f % FINAL); vis = 351 <= g < 377
        for o in (s.pz, *[c[0] for c in s.cr], *[o for c in s.pet for o in c[:2]]): o.hide_render = not vis
        for o in s.surf.children: o.hide_render = not 361 <= g < 377
        s.vl.animation_data_clear()
        if not vis: return
        D0 = 2.3; hf = D0 * 18 / 44; wf = hf * 9 / 16; top = tr((351, -1.55), (354, -.75), (357, .55), (359.4, 1.45), (361, 1.45), (364, .95), (369, -.35), (376, -1.85)); nx, ny = 70, 60; X = np.linspace(-1.5 * wf, 1.5 * wf, nx); V = []
        cr = lambda x: .10 * np.sin(5.5 * x / wf + .35 * g) + .06 * np.sin(11 * x / wf - .5 * g + 1) - .10 * (x / wf) ** 2  # noqa: E731
        zf = lambda x, q: .30 * hf * np.exp(-((q - .16) / .22) ** 2) + .050 * hf * np.sin(8 * q + .8 * np.sin(2.1 * x / wf + .25 * g) - 1.1 * g) + .030 * hf * np.sin(5 * x / wf + 3.5 * q + .6 * g + 1.5 * np.sin(3 * q)) + .015 * hf * np.sin(11 * x / wf - 7 * q + .9 * g)  # noqa: E731
        for j in range(ny): q = (j / (ny - 1)) ** 1.6 * 3.4; V.append(np.stack([X, hf * (cr(X) - q), zf(X, q)], -1))
        s.B.set_mesh(s.pz.data, np.concatenate(V), s.B.grid_faces(ny, nx, False)[:, ::-1])
        for o, x, dy, k, w in s.cr: x = x * wf; o.location = (x, hf * (float(cr(np.float64(x))) + dy), .30 * hf + .05 * math.sin(w)); o.scale = (k * hf * .95,) * 3; o.rotation_euler = (w + g * .12, w * 2, w)
        for a, b, x, q, k, w in s.pet:
            q = .22 + (q - .22 - .055 * (g - 351)) % 2.7; x = x * wf + .03 * math.sin(.5 * g + w)
            for o in (a, b): o.location = (x, hf * (float(cr(np.float64(x))) - q), float(zf(np.float64(x), q)) + .8 * k * hf); o.scale = (k * hf * 1.5 * min(1.0, 4 * (q - .22)),) * 3
        u = float(np.clip((g - 361) / 14, 0, 1)); x = wf * (.42 - .72 * u); a = .20 * math.sin((g - 361) * .55) - .10; R_ = s.M.Rotation(a, 3, "Z") @ s.M.Rotation(-.55 + .5 * u, 3, "Y") @ s.M.Rotation(-math.pi / 2 + .25, 3, "X"); s.surf.location = (x, hf * (float(cr(np.float64(x))) - .02 + .03 * math.sin(g * .9)), .46 * hf); s.surf.rotation_euler = R_.to_euler("ZYX"); s.surf.scale = (.62,) * 3
        loc, tgt = np.array(cm[0]), np.array(cm[1]); d = tgt - loc; d /= np.linalg.norm(d); dr = np.cross(d, (0, 0, 1)); dr /= np.linalg.norm(dr); su = np.cross(dr, d); s.vl.rotation_mode = "QUATERNION"; M = s.M((tuple(dr) + (0,), tuple(su) + (0,), tuple(-d) + (0,), (0, 0, 0, 1))).transposed(); s.vl.rotation_quaternion = M.to_quaternion()
        for e in (((-.12, .12, 0) if g < 360 else (-.05, .05, 0)) if s.blur else (0,)):  # neclaritate puțină: altfel creasta de spumă arată ca hârtia ruptă
            p = loc + d * D0 + su * hf * float(top(g + e)); s.vl.location = p
            if s.blur: s.vl.keyframe_insert("location", frame=f + e)


# căciulile de spumă: bile strânse pe creștet (Blup) și un moț mai mic (cel mic); fără vârf răsucit
CACIULI = ([(0, 0, .02, .30), (.26, -.05, -.05, .20), (-.27, -.03, -.06, .21), (.02, -.26, -.08, .19), (.03, .26, -.07, .22), (.20, .20, -.08, .19), (-.20, .19, -.08, .19), (.18, -.20, -.10, .16), (-.18, -.20, -.10, .17), (.10, 0, .21, .19), (-.13, .04, .19, .17), (0, -.10, .23, .13), (.40, .02, -.17, .13), (-.41, .04, -.18, .13)],
           [(0, 0, .03, .30), (.24, -.04, -.05, .20), (-.24, -.02, -.06, .20), (0, -.23, -.07, .18), (.02, .24, -.07, .20), (.10, .05, .20, .17), (-.11, -.03, .19, .16), (.34, .03, -.15, .12), (-.35, .02, -.15, .13)])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
