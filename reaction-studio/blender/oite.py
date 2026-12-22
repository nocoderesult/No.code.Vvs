"""„Când îl adormi pe cel mic, dar adormi tu primul”: noaptea, pe deal, Blup numără oițe ca să-l adoarmă pe cel mic. Oițele
(cei mici, în cojoace de lână) sar pe rând prin fața lunii și aterizează pe pilotă, iar cifra apare pe lună. La trei Blup cască,
la patru doarme. A cincea o numără cel mic, singur. Adorm și oițele, una câte una; cel mic e mai treaz ca oricând: „Încă o
dată!” Toți tresar, oițele zboară înapoi peste pat și se ia de la capăt. 16 s la 24 cadre/s, pe tact de 120 de bătăi.

  python oite.py cadre - DIR 0:384:20+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
from pat import ne, turtire  # noqa: E402
from tobogan import FPS, D, frames, spune, tr  # noqa: E402

FINAL = 384
VOCI = ("oite",)
LA = (12, 60, 108, 156, 204)  # cadrul în care aterizează fiecare oiță
SALT = 30  # cât ține un salt
CINCI, IAR, TRES = 240, 324, 331  # cel mic spune „Cinci!”; „Încă o dată!”; toți tresar
SAY = (("1", "b", 11), ("2", "b", 59), ("3", "b", 109), ("4", "b", 157), ("5", "m", CINCI), ("iar", "m", IAR))
DORM = 176  # Blup a adormit
RESP = 28  # cadre pe o respirație
ZM, ZP = 1.15, 1.28  # fața saltelei și a pilotei
CAM = ((0, -10.4, 5.3), (0, .5, 2.35), 38)
MARE, K0 = (.52, 1.60, 1.60), .88  # locul lui Blup și mărimea
MIC, K1 = (-1.14, 1.50, 1.50), .52  # locul celui mic
# oițele: culoarea; H = locul de pe pilotă; M = pe unde trece prin fața lunii; I = vârful zborului de întoarcere
OITE = (dict(c=(.90, .012, .018), H=(.02, -.22), M=(-.20, 2.2, 5.05), I=(-.78, 3.0, 4.58), k=.46),
        dict(c=(1.0, .24, .008), H=(-1.40, -.30), M=(-.45, 2.3, 4.95), I=(-2.02, 2.48, 3.7), k=.46),
        dict(c=(.22, .72, .02), H=(1.42, -.30), M=(.25, 2.3, 5.10), I=(2.32, 2.96, 5.52), k=.46),
        dict(c=(.01, .42, .90), H=(-.78, -2.02), M=(-.15, 2.2, 5.0), I=(-1.33, 3.0, 5.7), k=.435),
        dict(c=(.32, .05, .84), H=(.80, -2.02), M=(.30, 2.3, 4.62), I=(-1.91, 2.57, 5.66), k=.435))
MICUL = (1.0, .60, .008)
PLEC = tuple(TRES + 3 + d for d in (0, 7, 8, 1, 6))  # când zboară fiecare înapoi; drumurile (I) sunt căutate cu calculatorul: nu se ating și nu acoperă fețele
RAND = tuple((3.10 + .98 * j, 5.20 + .12 * j, 0.0) for j in range(6))  # coada de după gard


# ---------------------------------------------------------------- mișcarea
def salt(t, t0, T, Q, M, H, e=1.55):
    """Drumul prin aer de la Q la H, prin M; în vârf, în fața lunii, plutește o clipă."""
    Q, M, H = (np.asarray(q, float) for q in (Q, M, H)); s = float(np.clip(2 * (t - t0) / T - 1, -1, 1)); u = .5 + .5 * (.42 * s + .58 * math.copysign(abs(s) ** e, s)); C = 2 * M - .5 * (Q + H); return (1 - u) ** 2 * Q + 2 * u * (1 - u) * C + u * u * H, u


def arc(x, a=.44, p=4.2, t=6.5, q=0.0):
    """O aterizare moale, cu greutate: se turtește, se întinde, se mai leagănă de două ori. x = cadre de la atingere, q = cât era
    întinsă în cădere."""
    return 1.0 if x < 0 else 1 - a * math.exp(-x / t) * math.sin(math.pi * x / p) + q * math.exp(-x / .9)


CADERE = .20  # cât se lungește în ultimele cadre de cădere


def ureche(i, t):
    """Cât se ridică urechile (radiani): rămân în urma corpului când sare, când cade și când aterizează."""
    t = roata(float(t)) if i == 0 else float(t); e, f0 = LA[i], PLEC[i]
    if e - SALT <= t < e: return D(-24 * ne((t - e + SALT) / 6) + 66 * ne((t - e + SALT * .62) / (SALT * .5)))
    if e <= t < f0:
        o = D(42) * math.exp(-(t - e) / 5.5) * math.cos(math.pi * (t - e) / 4.2)
        for n in range(i + 1, 5): y = t - LA[n] - 1.5; o += D(26) * math.exp(-y / 6.0) * math.sin(math.pi * y / 5.0) if y > 0 else 0.0
        y = t - TRES; return o - D(9) * somn_oaie(i, t) * (t < TRES) + (D(30) * ne(y / 2) if y > 0 else 0.0)
    if f0 <= t < f0 + 28: u = (t - f0) / 28; return D(30) * (1 - ne(u / .18)) - D(26) * math.sin(math.pi * min(1.0, u / .5)) + D(40) * ne((u - .5) / .4)
    b = ((t + 8 * i) % 24) / 24; return D(15) * math.sin(2 * math.pi * (b - .55))


def roata(t): return t - FINAL if t >= LA[0] - SALT + FINAL else t  # ultimul salt al primei oițe e începutul filmului


def coada(i, t):
    """Locul în rând al oiței i (0 = la rând): rândul înaintează după fiecare salt."""
    j = float(i)
    for n in range(i): a = LA[n] - SALT; j -= ne((t - a - 1) / 9)
    return j


def in_rand(i, t):
    j = coada(i, t); a, b = int(math.floor(j)), min(5, int(math.floor(j)) + 1); p = np.array(RAND[a]) + (np.array(RAND[b]) - RAND[a]) * (j - a); mers = 4 * (j - a) * (1 - (j - a)); return p, mers


def oaia(i, t):
    """Oița i la cadrul t."""
    m = OITE[i]; t = roata(float(t)) if i == 0 else float(t); e = LA[i]; s0 = e - SALT; q = dict(NOU); q.update(k=m["k"], open=.45, brow=.5, armL=.55, armR=.55, pupil=1.12, smile=1.0, blush=.5, rz=0.0); w = 1.7 * i; f0 = PLEC[i]; H = np.array([*m["H"], ZP]); sg = (-1, 1)[i % 2]
    if s0 <= t < e:  # în zbor, prin fața lunii
        p, u = salt(t, s0, SALT, RAND[0], m["M"], H); q["x"], q["y"], q["z"] = p; a = math.sin(math.pi * u); q["ry"] = D((-9, 14, -12, 10, -14)[i]) * a; q["armL"] = q["armR"] = .75 + .25 * a; q["open"] = .30 + .45 * a; q["happy"] = ne((a - .80) / .15) * (i in (1, 2)); q["sz"] = 1 + .07 * a + CADERE * ne((t - e + 9) / 8); q["air"] = .55 * a; q["k"] *= 1 + .36 * a; q["z"] -= .20 * a
        if i == 2: roteste(q, 2 * math.pi * ne((t - s0 - 4) / 21))
        return q
    if e <= t < f0:  # pe pilotă
        x = t - e; q["x"], q["y"], q["z"] = H; q["sz"] = arc(x, q=CADERE); q["z"] -= .13 * math.exp(-x / 6.0) * math.sin(math.pi * x / 4.2) + .07 * ne(x / 4) * ne((f0 - t) / 3); q["armL"] = q["armR"] = .85 - .45 * ne((x - 5) / 6); q["open"] = .62 - .25 * ne((x - 6) / 8)
        for n in range(i + 1, 5):  # sare puțin când aterizează alta
            y = t - LA[n] - 1.5
            dx = m["H"][0] - OITE[n]["H"][0]; g = math.exp(-.35 * float(np.hypot(dx, m["H"][1] - OITE[n]["H"][1]))); s_ = float(np.clip(dx / .8, -1, 1))
            if y > 0: q["ry"] += D(17) * g * s_ * math.exp(-y / 9.0) * math.sin(math.pi * y / 11); q["x"] += .10 * g * s_ * math.sin(math.pi * min(1.0, y / 22)) * math.exp(-max(0.0, y - 11) / 7.0)  # valul o împinge și o apleacă în partea cealaltă
            if 0 <= y < 11: h = .40 * g; u = y / 11; q["z"] += 4 * h * u * (1 - u); q["sz"] += .10 * math.sin(math.pi * u); q["armL"] = q["armR"] = q["armL"] + .4 * math.sin(math.pi * u)
            elif 11 <= y < 34: q["sz"] *= arc(y - 11, .24)
        if x > 14: q["sz"] += .018 * math.sin((t - e) * math.pi / 12); q["ry"] = D(3.0) * math.sin((t - e) * math.pi / 24 + w)
        c = cascat(t, (103, 111, 122, 0, 0)[i]) if i < 3 else 0.0  # căscatul lui Blup se ia
        q["open"] += (1.05 - q["open"]) * c; q["round"] = .9 * c; q["lid"] = max(c, .30 * ne((t - 125) / 10) * (i < 3), ne((x + .4) / 1.2) * (1 - ne((x - 4) / 2.5))); q["sz"] += .07 * c; q["brow"] += .5 * c
        if x < 9: q["doi"] = True; q["lidL"] = q["lidR"] = q["lid"]  # turtită tare: pleoapa merge exact după ochi, să nu iasă ochiul prin ea
        s = somn_oaie(i, t); ex = expir(t)
        if s > 0: q["lid"] = max(q["lid"], s); q["open"] += (.10 + .16 * ex - q["open"]) * s; q["round"] = max(q["round"], s); q["smile"] = 1 - .4 * s; q["brow"] += (.1 - q["brow"]) * s; q["ry"] += (sg * D(13) - q["ry"]) * s; q["armL"] = q["armR"] = q["armL"] + (.18 - q["armL"]) * s; q["sz"] += (-.10 + .03 * (1 - 2 * ex)) * s
        a = ne((t - TRES + .5) / 1.5)  # tresare
        if a > 0: q["lid"] *= 1 - a; q["wide"] = a; q["open"] = .5; q["round"] = 1.0; q["pupil"] = 1.12 - .35 * a; q["iris"] = 1 - .14 * a; q["sz"] += .10 * a - .22 * ne((t - f0 + 3) / 3); q["armL"] = q["armR"] = .9 * a; q["brow"] = 1.0
        return q
    if f0 <= t < f0 + 28:  # zboară înapoi, toate odată, peste pat
        p, u = salt(t, f0, 28, H, m["I"], RAND[i] if i < 5 else RAND[4], 1.4); q["x"], q["y"], q["z"] = p; a = math.sin(math.pi * u); q["armL"] = q["armR"] = 1.0; q["open"] = .75; q["air"] = a; q["sz"] = 1 + .08 * a; q["ry"] = sg * D(16) * a; q["brow"] = .8
        q["k"] *= 1 + .22 * a
        if i in (1, 2, 4): roteste(q, (1, 1, 1, 1, -1)[i] * 2 * math.pi * ne((t - f0 - 3) / 23))
        return q
    p, mers = in_rand(i, t); q["x"], q["y"], q["z"] = p; b = ((t + 8 * i) % 24) / 24; u = float(np.clip((b * 24 - 6) / 14, 0, 1)); q["z"] += 4 * .62 * u * (1 - u) + .25 * mers; q["sz"] = turtire(b * 24, 6, .16) if b * 24 < 6 else 1.04; q["armL"] = q["armR"] = .4 + .5 * (u > 0) * math.sin(math.pi * u); q["rz"] = D(-24); return q


def roteste(q, a):
    """O roată în aer cu fața la noi: se învârte în jurul mijlocului, nu al tălpilor."""
    h = .95 * q["k"] * q["sz"]; q["ry"] += a; q["x"] -= h * math.sin(q["ry"]); q["z"] += h * (1 - math.cos(q["ry"]))


def cascat(t, a):
    """Un căscat pornit la cadrul a: 0 → 1 → 0."""
    return ne((t - a) / 6) * (1 - ne((t - a - 12) / 6)) if a else 0.0


def expir(t): return .5 - .5 * math.cos((t - DORM) / RESP * 2 * math.pi)


def somn_oaie(i, t): return ne((t - 258 - 6 * i) / 7) if t < TRES else 1.0


_K = dict(
    lid=tr((-18, 0), (40, 0), (56, .10), (74, .24), (84, .60), (89, 1), (101, 1), (108, .52), (122, .60), (130, .97), (136, .97), (139.5, .15), (147, .38), (158, .66), (168, .90), (174, 1), (TRES, 1), (TRES + 2, 0), (366, 0)),
    open=tr((-18, .55), (0, .66), (9, .50), (24, .40), (50, .34), (58, .40), (74, .26), (82, .50), (89, 1.28), (98, 1.22), (105, .34), (120, .16), (135, .10), (139, .34), (150, .14), (170, .18), (180, .12), (TRES, .12), (TRES + 2, .55), (346, .45), (356, .50), (366, .55)),
    round=tr((-18, 0), (76, 0), (86, .9), (99, .9), (106, .2), (112, 0), (168, .1), (178, .9), (TRES, .9), (TRES + 3, 1), (343, .9), (352, 0), (366, 0)),
    smile=tr((-18, 1), (60, .9), (80, .4), (108, .5), (130, .1), (150, .3), (176, .4), (TRES, .4), (348, .5), (358, 1), (366, 1)),
    brow=tr((-18, .6), (20, .45), (60, .35), (80, .6), (90, 1.0), (102, .7), (112, .25), (132, -.05), (138, .9), (150, .35), (174, .05), (TRES, .05), (TRES + 2, 1.2), (350, .8), (366, .6)),
    armL=tr((-18, .55), (-6, .92), (4, .92), (14, .40), (40, .40), (52, .72), (62, .40), (78, .36), (88, 1.0), (98, 1.0), (108, .20), (136, .16), (140, .45), (150, .22), (178, .12), (TRES, .12), (TRES + 3, 1.0), (346, .85), (358, .45), (366, .55)),
    armR=tr((-18, .45), (6, .45), (13, .70), (24, .42), (56, .38), (62, .62), (78, .36), (88, 1.0), (98, 1.0), (108, .20), (136, .16), (140, .45), (150, .22), (178, .12), (TRES, .12), (TRES + 3, 1.0), (346, .85), (358, .40), (366, .45)),
    sz=tr((-18, 1), (60, 1), (78, .97), (89, 1.12), (98, 1.10), (107, .92), (118, .97), (134, .93), (139, 1.05), (148, .98), (168, .94), (177, .84), (184, .95), (192, .92), (TRES, .92), (TRES + 3, 1.16), (342, .92), (349, 1.05), (357, .99), (366, 1)),
    ry=tr((-18, 0), (20, 2), (60, -1), (108, 1), (124, 0), (134, -6), (139, 3), (150, 0), (164, -3), (177, -13), (184, -10), (192, -11), (TRES, -11), (TRES + 3, 3), (346, -3), (366, 0)),
    by=tr((-18, 0), (80, 0), (89, .07), (98, .06), (108, -.05), (124, -.04), (134, -.16), (139, .06), (150, -.02), (170, -.10), (180, -.06), (TRES, -.06), (TRES + 3, .05), (366, 0)))


def mare(t):
    """Blup cel mare: numără, cască, se luptă cu somnul, adoarme, tresare."""
    t = roata(float(t)); q = dict(NOU); q.update(x=MARE[0], y=MARE[1], z=MARE[2], k=K0, blush=1.0, rz=D(5)); q.update({k: float(v(t)) for k, v in _K.items()}); q["ry"] = D(q["ry"])
    for e in LA: x = t - e; q["z"] += .05 * math.exp(-x / 4.0) * math.sin(x * 1.1) if 0 <= x < 24 else 0.0  # patul se leagănă la fiecare aterizare
    s = ne((t - DORM) / 8) * (1 - ne((t - TRES) / 2)); ex = expir(t); q["sz"] += .040 * (1 - 2 * ex) * s; q["open"] += (.10 + .24 * ex) * s; q["x"] -= .10 * s; q["z"] -= .06 * s; q["wob"] = .012 * s * ex * math.sin(t * 2.3)
    a = float(np.clip((t - TRES - 1) / 11, 0, 1)); q["z"] += 4 * .46 * a * (1 - a); q["air"] = 4 * a * (1 - a); b = ne((t - TRES + .5) / 1.5) * (1 - ne((t - 350) / 8)); q["wide"] = b; q["pupil"] = 1.12 - .32 * b; q["iris"] = 1 - .14 * b; q["rz"] += D(9) * math.sin((t - 343) * 1.25) * ne((t - 343) / 2) * (1 - ne((t - 352) / 5)); return q


def mic(t):
    """Cel mic: treaz de tot."""
    t = roata(float(t)); q = dict(NOU); q.update(x=MIC[0], y=MIC[1], z=MIC[2], k=K1, open=.50, smile=1.0, brow=.5, armL=.55, armR=.55, pupil=1.18, blush=.9, rz=D(-3)); ac = 1 - ne((t - 172) / 8) * (1 - ne((t - CINCI + 4) / 4)) - .8 * ne((t - 256) / 8) * (1 - ne((t - IAR) / 5))
    b = (t % 12) / 12; q["sz"] = 1 + .035 * ac * math.cos(2 * math.pi * b); q["z"] += .05 * ac * abs(math.sin(math.pi * b))
    for e in (*LA[:4], CINCI + 1, IAR + 1, IAR + 13, 350, 362):  # sare de bucurie la fiecare oiță
        x = t - e - 1
        if 0 <= x < 12: u = x / 12; q["z"] += 4 * .40 * u * (1 - u); q["armL"] = q["armR"] = .55 + .45 * math.sin(math.pi * u); q["open"] = .75; q["happy"] = max(q["happy"], ne((x - 2) / 2) * ne((11 - x) / 2) * (e != LA[3])); q["air"] = 4 * u * (1 - u)
        elif 12 <= x < 26: q["sz"] *= turtire(x - 12, 4, .16)
    v = ne((t - 80) / 6) * (1 - ne((t - 104) / 6)) + ne((t - 126) / 6) * (1 - ne((t - 150) / 4)); q["ry"] = D(8) * v; q["open"] -= .25 * v; q["brow"] += .4 * v  # îl privește nedumerit cum cască
    g = ne((t - 178) / 4) * (1 - ne((t - 236) / 5)); q["open"] += (.24 - q["open"]) * g; q["round"] = g * (1 - ne((t - 214) / 6)); q["brow"] += .5 * g; q["armL"] = q["armR"] = q["armL"] + (.30 - q["armL"]) * g
    for e in (190, 199): x = t - e; q["x"] += .20 * math.sin(math.pi * x / 7) if 0 <= x < 7 else 0.0; q["ry"] += D(9) * math.sin(math.pi * x / 7) if 0 <= x < 7 else 0.0  # îl împinge: „hei!”
    l = ne((t - 258) / 6) * (1 - ne((t - IAR + 5) / 5)); q["open"] += (.16 - q["open"]) * l; q["armL"] = q["armR"] = q["armL"] + (.25 - q["armL"]) * l; q["brow"] += .15 * l; r = ne((t - 308) / 5) * (1 - ne((t - IAR + 2) / 3)); q["smile"] = 1 + .5 * r; q["width"] = 1 + .25 * r; q["lidlow"] = .35 * r; q["brow"] += .5 * r; q["open"] += .10 * r
    x = t - IAR + 5; q["sz"] -= .16 * math.sin(math.pi * float(np.clip(x / 6, 0, 1))); return q


# ---------------------------------------------------------------- privirea
OCHI_MARE, OCHI_MIC = np.array([MARE[0], MARE[1] - .80, MARE[2] + 1.10]), np.array([MIC[0], MIC[1] - .48, MIC[2] + .65])
UITE_MARE = ((-18, "o0"), (22, "mic"), (33, "o1"), (66, "mic"), (76, "cam"), (108, "cam"), (138, "o2"), (150, "cam"), (TRES, "cam"), (342, "mic"), (352, "cam"), (364, "o0"))
UITE_MIC = ((-18, "o0"), (26, "mare"), (33, "o1"), (70, "mare"), (90, "o2"), (110, "mare"), (131, "o3"), (166, "mare"), (182, "o4"), (207, "mare"), (221, "cam"), (257, "o0"), (264, "o1"), (270, "o2"), (277, "o3"), (283, "o4"), (290, "mare"), (300, "cam"), (337, "o2"), (352, "cam"), (365, "o0"))


def punct(n, t):
    if n == "cam": return np.array([0, -10.0, 4.6])
    if n == "mare": return OCHI_MARE
    if n == "mic": return OCHI_MIC
    q = oaia(int(n[1]), t); return np.array([q["x"], q["y"], q["z"] + .5])


def privire(ochi, lista, t):
    """Încotro se uită: trece lin de la o țintă la alta. Întoarce (dreapta, sus) pentru Pose.look."""
    t = roata(float(t)); k = max([n for n, (a, _) in enumerate(lista) if a <= t], default=0); p = punct(lista[k][1], t)
    if k: w = ne((t - lista[k][0]) / 4); p = punct(lista[k - 1][1], t) * (1 - w) + p * w
    d = p - ochi; d /= np.linalg.norm(d); return float(np.clip(.95 * d[0], -.58, .58)), float(np.clip(1.0 * (d[2] - .22), -.42, .58))


def ochi_oaie(i, t):
    q = oaia(i, t); o = np.array([q["x"], q["y"] - .4, q["z"] + .6]); z = [n for n in range(5) if n != i and LA[n] - 24 <= roata(float(t)) < LA[n] + 6]
    if z and LA[i] <= t: p = punct(f"o{z[0]}", t)
    elif 186 < t < TRES: p = punct("cam", t)
    else: p = punct("cam", t) + np.array([2.2 * math.sin(t / 24 * math.pi + i), 0, 0])
    d = p - o; d /= np.linalg.norm(d); return float(np.clip(.95 * d[0], -.5, .5)), float(np.clip(d[2] - .22, -.4, .55))


# ---------------------------------------------------------------- lâna, scufia
def lana(h=.045, seed=4):
    """Cojocul de lână, în spațiul corpului: smocuri rotunde peste tot, afară de față."""
    import blup as B
    rng = np.random.default_rng(seed); p = B.smooth_poly(B.PROF, 10).astype(float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = int(s[-1] / .235); b = []
    for i in range(n + 1):
        u = s[-1] * i / n; r, z = np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1]); r1, z1 = np.interp(u + .03, s, p[:, 0]) - np.interp(u - .03, s, p[:, 0]), np.interp(u + .03, s, p[:, 1]) - np.interp(u - .03, s, p[:, 1]); l = math.hypot(r1, z1) + 1e-9; nr, nz = z1 / l, -r1 / l; m = max(1, int(round(2 * math.pi * r / .25)))
        for j in range(m):
            a = 2 * math.pi * (j + .5 * (i % 2)) / m + rng.uniform(-.10, .10); q = .045 + rng.uniform(-.01, .03); x, y, w = (r + nr * q) * math.sin(a), -(r + nr * q) * math.cos(a) * B.YK, z + nz * q
            if y < .05 and (x / .74) ** 2 + ((w - 1.10) / .655) ** 2 < 1: continue
            b.append((x, y, w, rng.uniform(.165, .215)))
    ax = [np.arange(a, c, h, dtype=np.float32) for a, c in ((-1.45, 1.45), (-1.40, 1.40), (-.28, 2.32))]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); d = np.maximum(B.sd_body(X, Y, Z) + .06, -.28 - Y)
    for x, y, z, r in b:
        i0 = [int(max(0, (v - .42 - a[0]) / h)) for v, a in zip((x, y, z), ax)]; q = tuple(slice(i, i + int(.84 / h) + 2) for i in i0); d[q] = B.smin(d[q], np.sqrt((X[q] - x) ** 2 + (Y[q] - y) ** 2 + (Z[q] - z) ** 2) - r, .055)
    return B.polygonise(d, np.array([a[0] for a in ax], np.float32), h)


def urechi(h=.035):
    """Urechile (în lateral, puțin lăsate) și copitele din față."""
    import blup as B
    ax = [np.arange(a, c, h, dtype=np.float32) for a, c in ((-1.75, 1.75), (-.62, .34), (1.05, 1.85))]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); d = np.full(X.shape, 9.0, np.float32)
    for s in (-1, 1): a = math.radians(20); x, z = s * X - 1.26, Z - 1.44; u, w = x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a); d = np.minimum(d, np.maximum(B.sd_ell(u, Y + .12, w, (.33, .10, .17)), -B.sd_ell(u - .03, Y + .24, w, (.22, .09, .095))))
    return B.polygonise(d, np.array([a[0] for a in ax], np.float32), h)


def copite(h=.035):
    """Piciorușele din față, care se văd când zboară."""
    import blup as B
    ax = [np.arange(a, c, h, dtype=np.float32) for a, c in ((-.75, .75), (-1.0, -.1), (-.50, .30))]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); d = np.full(X.shape, 9.0, np.float32)
    for s in (-1, 1): d = np.minimum(d, B.sd_caps(X, Y, Z, (s * .34, -.50, .16), (s * .37, -.58, -.20), .15, .17))
    return B.polygonise(d, np.array([a[0] for a in ax], np.float32), h)


def lant(t):
    """Unghiul vârfului scufiei: un arc cu frecare, tras de mișcarea capului. Pozitiv = spre dreapta."""
    return float(np.interp(roata(float(t)) % FINAL, np.arange(FINAL + 1), SCUFIE))


def _scufie():
    dt, a, v, o = 1 / 4, 2.35, 0.0, np.zeros(2 * FINAL + 1); X = [mare(f / 4 - 30) for f in range(3)]
    for n in range(2 * FINAL * 4 + 1):  # două ture, ca sfârșitul să se lege de început
        f = (n * dt) % FINAL; q0, q1, q2 = (mare(f + e) for e in (-.5, 0, .5)); ax = ((q2["x"] + 1.7 * math.sin(q2["ry"])) - 2 * (q1["x"] + 1.7 * math.sin(q1["ry"])) + (q0["x"] + 1.7 * math.sin(q0["ry"]))) / .25; az = (q2["z"] + 1.7 * q2["sz"] - 2 * (q1["z"] + 1.7 * q1["sz"]) + q0["z"] + 1.7 * q0["sz"]) / .25
        tinta = 2.35 - 4.95 * ne((f - 172) / 5) * (1 - ne((f - TRES - 1) / 6)); acc = -.085 * (a - tinta) - .30 * v - 1.1 * ax * math.cos(a * .5) + .9 * az * math.sin(a * .5); v += float(np.clip(acc, -.5, .5)) * dt; a += v * dt
        if n % 4 == 0: o[n // 4] = a
    r = o[FINAL:2 * FINAL + 1].copy(); return r


SCUFIE = None


def scufia(a, n=40, k=44):
    """Scufia de noapte ca un tub moale: a = cât se îndoaie vârful (rad.), cu semn. Întoarce punctele și unde stă moțul."""
    s = np.linspace(0, 1, n); th = a * np.clip((s - .10) / .90, 0, 1) ** 1.05; L_ = 1.95; ds = L_ / (n - 1); x, z = np.r_[0, np.cumsum(np.sin(th[:-1]) * ds)], np.r_[0, np.cumsum(np.cos(th[:-1]) * ds)]; R = np.interp(s, (0, .10, .24, .42, .62, .82, 1), (.70, .69, .60, .44, .29, .185, .10)); q = np.linspace(0, 2 * math.pi, k, endpoint=False)
    V = np.stack([x[:, None] + np.cos(th)[:, None] * R[:, None] * np.cos(q), .95 * R[:, None] * np.sin(q), z[:, None] - np.sin(th)[:, None] * R[:, None] * np.cos(q)], -1); return V.reshape(-1, 3), (float(x[-1]), 0.0, float(z[-1]))


# ---------------------------------------------------------------- smocuri de lână care zboară
def _smocuri():
    g = np.random.default_rng(12); o = []
    for i, e in enumerate(LA):
        for _ in range(5): a = g.uniform(0, 6.28); o.append(dict(t=e, p=(OITE[i]["H"][0] + .5 * math.cos(a), OITE[i]["H"][1] + .35 * math.sin(a), 1.6), v=(2.2 * math.cos(a), 1.2 * math.sin(a) - .6, g.uniform(2.0, 4.0)), f=g.uniform(0, 6.28), w=g.uniform(1.6, 3.0), k=g.uniform(.05, .085)))
        for _ in range(4): a = g.uniform(0, 6.28); o.append(dict(t=PLEC[i], p=(OITE[i]["H"][0] + .4 * math.cos(a), OITE[i]["H"][1], 1.7), v=(2.6 * math.cos(a), g.uniform(-1.5, 1.5), g.uniform(3.0, 5.2)), f=g.uniform(0, 6.28), w=g.uniform(1.6, 3.0), k=g.uniform(.05, .09)))
    return o


SMOC = _smocuri()


def smoc(d, t):
    t = t if t >= d["t"] else t + FINAL; a = (t - d["t"]) / FPS
    if not 0 <= a < 1.9: return None
    e = (1 - math.exp(-2.6 * a)) / 2.6; z = d["p"][2] + (d["v"][2] + .9) * e - .9 * a; p = (d["p"][0] + d["v"][0] * e + .14 * math.sin(d["w"] * a + d["f"]) * min(1, a), d["p"][1] + d["v"][1] * e, max(1.38, z)); liber = min(max(ne((abs(p[0] - x) - w) / .25), ne((zz - p[2]) / .2)) for x, w, zz in ((MARE[0] - .1, 1.05, 1.75), (MIC[0], .62, 1.75))) if p[1] < 1.4 else 1.0  # nu trece niciun smoc alb prin fața unei fețe
    return p, d["k"] * ne(a * 10) * ne((1.9 - a) / .5) * liber, (a * 2, d["f"] + a, a)


# ---------------------------------------------------------------- Z-urile
ZZ = tuple((DORM + 10 + 14 * n, n) for n in range(10) if DORM + 10 + 14 * n < TRES - 12)  # (cadrul în care pornește, al câtelea)


def zet(a, n, t):
    """Un Z care iese din somnul lui Blup, urcă legănat și se topește: poziția, mărimea, înclinarea. None = nu se vede."""
    x = roata(float(t)) - a; life = 40
    if not 0 <= x < life or t >= TRES + 4: return None
    u = x / life; k = (.32 + .34 * u) * ne(x / 7) * (1 - ne((x - life + 9) / 9)) * (1 - ne((t - TRES) / 3)); return (MARE[0] + .70 + .50 * u + .13 * math.sin(u * 7 + n), MARE[1] - .55, MARE[2] + 1.05 + 1.75 * u), k, D(-10 + 16 * math.sin(u * 5 + 2 * n))


# ---------------------------------------------------------------- filmul
def shots(): return [dict(n="oite", a=0, b=FINAL)]


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii). „b” = Blup, „m” = cel mic."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n: (cine, v) for n, v in o.items()})
    return out


def apropie(t):
    """Cât e camera aproape de Blup care adoarme (a) și de cel mic, înainte să strige (b)."""
    t = roata(float(t)); return ne((t - 162) / 27) * (1 - ne((t - 207) / 27)), ne((t - 260) / 52) * (1 - ne((t - TRES - 1) / 10))


def cam(t):
    """Trei planuri dintr-o singură mișcare: tot patul (numărătoarea), Blup care adoarme, cel mic care pune ceva la cale."""
    u = apropie(t); t = roata(float(t)); P_ = [np.array(q, float) for q in CAM[:2]]; o = [q.copy() for q in P_]
    for w, (a, b) in zip(u, (((.05, -6.7, 4.25), (-.10, 1.1, 2.48)), ((-.86, -4.3, 3.66), (-.74, 1.4, 2.06)))): o[0] += (np.array(a) - P_[0]) * w; o[1] += (np.array(b) - P_[1]) * w
    s = sum(.035 * math.exp(-(t - e) / 3.0) * math.cos((t - e) * 1.5) for e in LA if 0 <= t - e < 20) + (.05 * math.exp(-(t - TRES) / 3.5) * math.cos((t - TRES) * 1.4) if 0 <= t - TRES < 24 else 0); o[0][2] += s; o[1][2] += s
    return tuple(o[0]), tuple(o[1]), CAM[2]


def cifra(t):
    """Ce scrie pe lună: (cifra 1–5 sau 0, cât de mare)."""
    t = roata(float(t)); c = [(LA[0], 1), (LA[1], 2), (LA[2], 3), (LA[3], 4), (CINCI + 1, 5)]; n, a = max(((k, e) for e, k in c if t >= e), default=(0, 0))
    if not n or t > TRES + 10: return 0, 0.0
    x = t - a; return n, float(np.interp(x, (0, 4, 7, 10, 14), (0, 1.22, .94, 1.03, 1))) * (1 - ne((t - TRES - 2) / 7)) * (1 + .02 * math.sin(t * .26))


class Scene(P.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        global SCUFIE
        import bpy
        import blup as B
        import deal as G
        import dormitor as M
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.G, s.bpy, s.M, s.V, s.W = B, L, G, bpy, Matrix, Vector, M; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = G.construieste(sc); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .34
        SCUFIE = _scufie() if SCUFIE is None else SCUFIE
        s.b = B.Blup(c); s.b.colour("roz"); s.m1 = B.Blup(c, "micul"); s.m1.colour(MICUL); s.o = []; s.haine = []; lv, lf = lana(); uv, uf = urechi(); cv, cf = copite(); s.lv, s.uv, s.cv = lv.astype(float), uv.astype(float), cv.astype(float)
        ml = L.mat("lana", (.94, .90, .84), .95, 0, .22, .07); b = ml.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = .55; b.inputs["Sheen Roughness"].default_value = .4; b.inputs["Emission Color"].default_value = (1.0, .93, .86, 1); b.inputs["Emission Strength"].default_value = .13; N, K = ml.node_tree.nodes, ml.node_tree.links; at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 26; no.inputs["Detail"].default_value = 3; bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .55; bu.inputs["Distance"].default_value = .03; K.new(at.outputs["Vector"], no.inputs["Vector"]); K.new(no.outputs["Fac"], bu.inputs["Height"]); K.new(bu.outputs[0], b.inputs["Normal"])
        for i, m in enumerate(OITE):
            q = B.Blup(c, f"oaie{i}"); q.colour(m["c"]); s.o.append(q); h = []
            for n, V, f_, mt in (("lana", lv, lf, ml), ("urechi", uv, uf, L.mat(f"ureche{i}", m["c"], .35, .5, .3, .05)), ("copite", cv, cf, L.mat(f"copita{i}", tuple(.34 * x for x in m["c"]), .35, .5, .2, .05))): me = bpy.data.meshes.new(n); me.materials.append(mt); B.set_mesh(me, V, f_, {"rp": V}); o = L.obj(c, n, me); o.parent = q.root; h.append(o)
            s.haine.append(h)
        # al unsprezecelea doarme și aici în sertar (vezi pat.py)
        S = P.SOMN; s.s11 = B.Blup(c, "somn"); s.s11.colour(S["c"]); pt = L.cloud("paturica", [(-.24, 0, 0, .20), (0, -.02, .03, .24), (.24, 0, 0, .20)], L.mat("paturica", (.40, .74, .95), .8, 0, .15, .06), .035); s.pt = L.obj(c, "paturica", pt, (S["x"], S["y"] - .30, S["z"] + .24), (0, 0, 0), (1.22, .95, .95))
        # scufia lui Blup: dungi, tiv pufos, moț
        s.cap = bpy.data.objects.new("scufie", None); c.objects.link(s.cap); n, k = 40, 44; dungi = [L.mat("scufie_a", (.015, .42, .52), .78, 0, .15, .05), L.mat("scufie_b", (.96, .86, .66), .78, 0, .15, .05)]; alb = L.mat("lana_scufie", (.97, .94, .88), .9, 0, .25, .06); V, _ = scufia(2.3); f = B.grid_faces(n, k, True)[:, ::-1]; me = bpy.data.meshes.new("scufie"); [me.materials.append(x) for x in dungi]; B.set_mesh(me, V, f); rind = np.minimum(np.asarray(f).min(1) // k, n - 2); me.polygons.foreach_set("material_index", ((rind // 4) % 2).astype(np.int32)); s.con = L.obj(c, "scufie", me)
        tiv = [(.70 * math.cos(2 * math.pi * i / 15), .665 * math.sin(2 * math.pi * i / 15), .02 * math.sin(i * 2.4), .135) for i in range(15)]; s.tiv = L.obj(c, "scufie_tiv", L.cloud("scufie_tiv", tiv, dungi[1], .035)); s.mot = L.obj(c, "scufie_mot", L.cloud("scufie_mot", [(0, 0, 0, .16), (.09, .02, .05, .10), (-.08, -.03, .05, .10), (.02, -.09, -.03, .10), (-.03, .08, -.05, .10), (0, -.02, .12, .10)], alb, .03)); cap = [s.con, s.tiv, s.mot]
        for o in cap: o.parent = s.cap
        toti = [o for b in (s.b, s.m1, *s.o) for o in (*b.parts.values(), *b.eyes)] + cap + [o for h in s.haine for o in h]
        s.key = L.key(sc, c, toti, 300, (-2.6, -7.4, 6.4)); s.key.data.size = 4.6; L.aim(s.key, (-2.6, -7.4, 6.4), (0, .2, 2.0)); s.key2 = L.key(sc, c, [*s.s11.parts.values(), *s.s11.eyes], 26, (-1.6, -1.6, 3.2)); L.aim(s.key2, (-1.6, -1.6, 3.2), (S["x"], S["y"], 1.0))
        sm = L.cloud("smoc", [(0, 0, 0, .6), (.45, .1, .1, .42), (-.4, 0, .15, .45), (.05, -.3, .3, .4)], ml, .12); s.sm = [(L.obj(c, "smoc", sm, (0, 0, -60)), d) for d in SMOC]
        s.cm = [G.lumineaza(f"cifra{i}", tuple(x * .96 + .02 for x in m["c"]), 1.05) for i, m in enumerate(OITE)]
        for o, m in zip(s.r["cifre"], s.cm): o.data.materials.clear(); o.data.materials.append(m)
        zm = L.mat("zet", (.95, .93, 1.0), .45, .3); b = zm.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.80, .84, 1, 1); b.inputs["Emission Strength"].default_value = .75; zt = bpy.data.curves.new("zet", "FONT"); zt.body = "Z"; zt.font = s.r["cifre"][0].data.font; zt.align_x, zt.align_y = "CENTER", "CENTER"; zt.extrude = .06; zt.bevel_depth = .05; zt.bevel_resolution = 3; zt.materials.append(zm); s.z = [(L.obj(c, "zet", zt, (0, 0, -60)), a, n) for a, n in ZZ]

    def frame(s, f, balls=None, say=None, h=.02):
        W, B, r, G = s.W, s.B, s.r, s.G; v = say.get(f) if say else None; q, qm = mare(f), mic(f); t = roata(float(f))
        q["lx"], q["lz"] = privire(OCHI_MARE, UITE_MARE, f); qm["lx"], qm["lz"] = privire(OCHI_MIC, UITE_MIC, f); p, pm = s.poza_mica(q), s.poza_mica(qm)
        if v:
            vo, vw, vr, k = v[1]; x = p if v[0] == "b" else pm; x.open += (vo - x.open) * k; x.width += (vw - x.width) * k; x.round += (vr - x.round) * k; x.open, x.round = float(np.clip(x.open, 0, 1.6)), float(np.clip(x.round, 0, 1))
        s.pune(s.b, f, mare, p, h); s.pune(s.m1, f, mic, pm, max(h * 1.6, .032)); Q = []
        for i, b in enumerate(s.o):
            qi = oaia(i, f); Q.append(qi); qi["lx"], qi["lz"] = ochi_oaie(i, f); po = s.poza_mica(qi); po.spr = 0.0; s.pune(b, f, lambda x, i=i: oaia(i, x), po, max(h * 1.8, .036))  # sprâncenele ar ieși prin lână
            ur = ureche(i, f); sx = np.sign(s.uv[:, 0]); a_, b_ = np.abs(s.uv[:, 0]) - 1.0, s.uv[:, 2] - 1.44; uv = np.stack([sx * (1.0 + a_ * math.cos(ur) - b_ * math.sin(ur)), s.uv[:, 1], 1.44 + a_ * math.sin(ur) + b_ * math.cos(ur)], -1)
            for o, V in zip(s.haine[i], (s.lv, uv, s.cv)): o.data.vertices.foreach_set("co", B.deform(V, po).astype(np.float32).ravel()); o.data.update()
        # scufia: stă pe creștet, vârful se leagănă
        e = s.cap; e.rotation_mode = "ZYX"; e.animation_data_clear(); V, vf = scufia(lant(f)); s.con.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); s.con.data.update(); s.mot.location = vf
        for d in ((-.25, .25, 0) if s.blur else (0,)):
            k = mare(f + d); M = s.M.Translation((k["x"], k["y"], k["z"])) @ s.M.Rotation(k["rz"], 4, "Z") @ s.M.Rotation(k["ry"], 4, "Y") @ s.M.Rotation(k["rx"], 4, "X") @ s.M.Scale(k["k"], 4); sz = k["sz"]; u = 1 / math.sqrt(max(.5, sz)); by = k["by"]; e.location = M @ s.V((.02, .04 + by * .76, 1.61 * sz + .02)); e.rotation_euler = (k["rx"] - D(5) - by * .7, k["ry"] + D(4), k["rz"]); e.scale = (k["k"] * u, k["k"] * u, k["k"])
            if s.blur: [e.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]
        # cel din sertar respiră rar
        S = P.SOMN; z = math.sin(2 * math.pi * f / 48); s.s11.pose(B.Pose(open=.10, round=1.0, lid=1.0, smile=.2, brow=.05, armL=.15, armR=.15, sz=.93 + .03 * z, blush=1.0), .045); ro = s.s11.root; ro.location = (S["x"], S["y"], S["z"]); ro.rotation_euler = (D(-14), D(7), D(14)); ro.scale = (S["k"],) * 3; s.pt.scale = (1.22, .95, .95 * (1 + .05 * z))
        # patul: pilota se lasă sub fiecare oiță; cocoașele de peste picioarele celor doi
        G_, U_, T_ = [], [], []  # adâncitura de sub oiță, valul rotund care pleacă de la ea, pânza trasă spre ea
        for i, qi in enumerate(Q):
            x, H = t - LA[i], OITE[i]["H"]; k_ = OITE[i]["k"] / .46
            if 0 <= x and t < PLEC[i]:
                lov = math.exp(-x / 5.0) * math.sin(math.pi * min(x, 12.6) / 4.2) * ne(x / 1.5); jos = .17 * ne(x / 3) + .34 * lov; G_.append((*H, -.55 * jos * k_, .74)); G_.append((*H, -.45 * jos * k_ - .03, .36)); T_.append((*H, k_ * (.17 * ne(x / 3) + .46 * max(0.0, lov)), .78))
                if x < 24: U_.append((*H, .15 * k_ * ne(x / 3) * math.exp(-x / 7.5), .64 + .115 * x, .30 + .012 * x))
            elif 0 <= t - PLEC[i] < 24: y = t - PLEC[i]; G_.append((*H, .10 * math.exp(-y / 4.5) * math.sin(y * .75) - .16 * (1 - ne(y / 4)), .50)); T_.append((*H, .17 * k_ * (1 - ne(y / 5)), .78))
        ex = expir(t); ad = ne((t - DORM) / 8) * (1 - ne((t - TRES) / 2)); sus = max(0.0, q["z"] - MARE[2]); C = [(q["x"], 1.02, (.66 + .035 * (1 - 2 * ex) * ad) * (1 + .15 * sus), .84), (qm["x"], .98, .40, .50), (.5 * (q["x"] + qm["x"]) - .06, .98, .36, .56)]; V, U = W.pilota(P.margine(0), C, G_, f, 0.0, U_, T_); B.set_mesh(r["pilota"].data, V, W.FATA, {"uvp": U}); B.set_mesh(r["saltea"].data, W.saltea(G_), W.FATA_S)
        for (o, sg) in r["perne"]: o.location = (sg * 1.02, 2.30, 1.62); o.rotation_euler = (1.02, 0, sg * -.10)
        a, b = r["pernute"]; ap = max(0.0, MARE[2] - q["z"]); a.location = (MARE[0], MARE[1] - .02, ZM + .27 - ap / 2); a.rotation_euler = (.05, 0, .03); a.scale = (1, 1, max(.3, .92 - ap / .58)); b.location = (MIC[0], MIC[1] - .02, ZM + .20); b.rotation_euler = (.04, 0, -.05); b.scale = (.98, .98, .66)
        for o, d in s.sm:
            o.animation_data_clear(); x = smoc(d, f)
            if x is None: o.location = (0, 0, -60); continue
            o.location = x[0]; o.scale = (x[1],) * 3; o.rotation_euler = x[2]
        for o, a, n in s.z:
            x = zet(a, n, f)
            if x is None: o.location = (0, 0, -60); continue
            o.location = x[0]; G.spre_camera(o); o.rotation_euler.rotate_axis("Z", x[2]); o.scale = (x[1],) * 3
        # cerul: cifra de pe lună, stelele, norii, licuricii
        n, k = cifra(f); cz = G.px(330, 58)
        for i, o in enumerate(r["cifre"]): o.hide_render = i + 1 != n or k < .02; o.scale = (cz * max(k, .001),) * 3
        for i, m in enumerate(r["stele"]): m.node_tree.nodes["EM"].inputs[1].default_value = 1.05 + .45 * math.sin(2 * math.pi * f / FINAL * (8 + 3 * i) + 2.1 * i)
        for o, x, a in r["nori"]: o.location.x = x + a * math.sin(2 * math.pi * f / FINAL)
        G.zboara(r["licurici"], f, FINAL)
        loc, tgt, lens = cam(f); v = apropie(f)[1]; s.L.camera(s.sc, loc, tgt, lens, tuple(np.array((0, .4, 1.9)) * (1 - v) + np.array((MIC[0], MIC[1] - .45, MIC[2] + .6)) * v), 4.0 - 1.2 * v); s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
