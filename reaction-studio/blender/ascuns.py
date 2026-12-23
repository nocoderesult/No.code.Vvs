"""„Îl găsești pe Blup?”: Blup se joacă de-a v-ați ascunselea la piață. Sare în lada cu căpșuni și e căpșună printre căpșuni,
apoi portocală printre portocale și pepene printre pepeni; de fiecare dată îl dă de gol chicotitul. La urmă fructele stau
cuminți, căpșuna din vârf tremură, dar ochii îi deschide… bolul. 18 s la 24 cadre/s, pe tact de 120 bătăi (12 cadre);
ultimul cadru se leagă de primul.

  python ascuns.py cadre - DIR 0:432:22+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
import piata as P  # noqa: E402
from amestec import lin  # noqa: E402
from tobogan import FPS, D, frames, spune, tr  # noqa: E402

FINAL = 432
VOCI = ("ascuns",)
SAY = (("gasesti", 19), ("capsuna", 74), ("portocala", 170), ("pepene", 266), ("siacum", 305), ("aici", 361))
PAS = 9.0  # distanța dintre tarabe
# fiecare rundă ține 8 bătăi: aterizează (im), se dă de gol (hi), iese pe bătaia a șasea (re), sare mai departe (la); locul lui: (rândul, coloana)
RUNDE = (dict(n="capsuna", im=12, hi=42, re=72, la=96, loc=(1, 2)), dict(n="portocala", im=108, hi=138, re=168, la=192, loc=(2, 0)), dict(n="pepene", im=204, hi=234, re=264, la=288, loc=(1, 0)))
BOL = dict(vine=298, hi=323, ochi=348, gura=357, re=360, la=396)  # la „hi” tremură căpșuna din vârf: o păcăleală
TAIE = 408  # în plină alergare, camera și Blup se mută înapoi cu 4·PAS: lumea se repetă exact, deci nu se vede
ASEZ = {"capsuna": dict(k=.63, r=(4, 3, 4, 3, 4), dx=1.31, dy=.98, dz=.55, y0=-.75), "portocala": dict(k=.655, r=(3, 4, 3, 4, 3), dx=1.34, dy=1.00, dz=.56, y0=-.72), "pepene": dict(k=.88, r=(3, 2, 3, 2), dx=1.86, dy=1.35, dz=.78, y0=-.45)}
LAT = 5.5  # lățimea interioară a lăzii


# ---------------------------------------------------------------- așezarea fructelor
def fructe(i):
    """Fructele din lada i, în repaus: poziția, înclinarea, mărimea; al lui Blup e marcat."""
    n = RUNDE[i]["n"]; a = ASEZ[n]; rng = np.random.default_rng(20 + i); o = []
    for j, m in enumerate(a["r"]):
        for c in range(m):
            el = (j, c) == RUNDE[i]["loc"]; t = {"capsuna": .20, "portocala": .42, "pepene": .26}[n] * (0 if el else 1)
            o.append(dict(x=PAS * i + (c - (m - 1) / 2) * a["dx"] + (0 if el else rng.uniform(-.04, .04)), y=a["y0"] + a["dy"] * j + (0 if el else rng.uniform(-.05, .05)), z=.12 + a["dz"] * j + (0 if el else rng.uniform(-.03, .05)), rx=rng.uniform(-t, t) + (.05 if el else 0), ry=rng.uniform(-t, t), rz=0 if el else rng.uniform(0, 6.28), k=a["k"] * (1 if el else rng.uniform(.95, 1.04)), el=el, s=rng.uniform(0, 1), ax=rng.normal(size=3)))
    return o


FR = [fructe(i) for i in range(3)]
EL = [next(o for o in f if o["el"]) for f in FR]
TINTA = [(PAS * i, .55, 1.70) for i in range(3)]  # unde plonjează
PRAG = [(PAS * i, -1.95, .92) for i in range(3)]  # unde iese și dansează: pe scândura din față
MASA = (PAS * 3, -.55, .02)


def salt(t, d, t0, amp):
    """Săritura unui fruct când pică Blup lângă el: întârzie cu distanța. Întoarce (înălțimea, cât a trecut din ea)."""
    tau = t - t0 - 1.5 * d; h = amp * math.exp(-d / 2.4); T = 24 * 2 * math.sqrt(2 * h / 30)
    if tau <= 0: return 0.0, 0.0, h
    if tau < T: u = tau / T; return 4 * h * u * (1 - u), u, h
    u = (tau - T) / (T * .45); return (4 * h * .13 * u * (1 - u) if u < 1 else 0.0), 1.0, h


def lovituri(i):
    """Ce face fructele din lada i să sară: (cadrul, locul, cât de tare). Din aceleași numere se aud și căzând la loc."""
    q, e = RUNDE[i], EL[i]; return (q["im"], TINTA[i][:2], 1.60), (q["re"], (e["x"], e["y"]), .42), (q["re"] + 9, PRAG[i][:2], .22), (q["la"], PRAG[i][:2], .30)


def misca_fruct(o, i, t):
    """Unde e fructul o la cadrul t: săriturile la aterizare, la ieșire și la plecare, plus tremurul de lângă locul lui Blup."""
    q = RUNDE[i]; x, y, z, rx, ry = o["x"], o["y"], o["z"], o["rx"], o["ry"]; e = EL[i]
    for t0, (cx, cy), amp in lovituri(i):
        d = math.hypot(o["x"] - cx, o["y"] - cy); s, u, h = salt(t, d, t0, amp)
        if s or 0 < u < 1:
            f = math.sin(math.pi * u); v = np.array([o["x"] - cx, o["y"] - cy]) / max(d, .5); z += s; x += .22 * h * f * v[0]; y += .16 * h * f * v[1] - .10 * h * f
            rx += o["ax"][0] * .55 * h * f; ry += o["ax"][1] * .55 * h * f
    if not o["el"]:
        d = math.hypot(o["x"] - e["x"], o["y"] - e["y"]); a = .035 * math.exp(-max(0, d - 1.0) / .7) * float(np.clip((t - q["hi"]) / 3, 0, 1) * np.clip((q["hi"] + 12 - t) / 4, 0, 1)); x += a * math.sin(t * 2.3 + 1); ry += 1.2 * a * math.sin(t * 2.3 + 2)
    return x, y, z, rx, ry


# ---------------------------------------------------------------- Blup
def zbor(a, b, p0, p1, h):
    """Săritura de la p0 la p1 între cadrele a și b, cu vârful la h deasupra liniei dintre ele."""
    def f(t):
        u = float(np.clip((t - a) / (b - a), 0, 1))
        return p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + (p1[2] - p0[2]) * u + 4 * h * u * (1 - u)
    return f


AZ = tr((-36, .25), (-29, 2.1), (-20, 3.6), (-9, 4.15), (0, 3.92), (6, 3.20), (12, 1.70))


def ACASA(T):
    """Săritura cea mare, peste reluare: de la masă înapoi la căpșuni. Stă o clipă în aer (acolo e coperta), apoi cade."""
    return -PAS * (1 - lin(T, -36, -9, 0, 1)), MASA[1] + (TINTA[0][1] - MASA[1]) * lin(T, -36, 4, 0, 1), float(AZ(T))


def scufunda(t, im):
    """Se afundă între fructe."""
    u = float(np.clip((t - im) / 5, 0, 1)); return .35 * u, -1.9 * u ** 1.3, 1 - .45 * u


def plan_zbor0(a, b):
    """Căderea în căpșuni (începutul filmului) sau urcarea de la masă (finalul): aceeași săritură."""
    d = 0 if a >= 0 and a < 100 else FINAL; im = 12 + d; T = lambda t: t - d  # noqa: E731

    def poz(t):
        x, y, z = ACASA(min(T(t), 12)); dy, dz, q = scufunda(t, im); return x, y + dy, z + dz, q
    return dict(x=lambda t: poz(t)[0], y=lambda t: poz(t)[1], z=lambda t: poz(t)[2], k=lambda t: .92 * poz(t)[3])


def runda(i):
    """Cele două planuri ale rundei i: ascuns între fructe, apoi iese, spune ce e și sare mai departe."""
    q = RUNDE[i]; im, hi, re, la = q["im"], q["hi"], q["re"], q["la"]; e = EL[i]; n = q["n"]; k0 = e["k"]; M = lambda t: misca_fruct(e, i, t); b2 = RUNDE[i + 1]["im"] + 5 if i < 2 else BOL["vine"]  # noqa: E731
    trem = lambda t: float(np.clip((t - hi) / 2, 0, 1) * np.clip((hi + 11 - t) / 3, 0, 1))  # noqa: E731
    sus = tr(*(((hi + 8, 0), (hi + 14, .72), (re, .72)), ((re - 13, 0), (re - 7, .68), (re, .68)), ((hi - 2, 0), (hi + 4, .78), (re, .78)))[i])  # se ridică puțin, cât să tragă cu ochiul
    # 1. ascuns: un fruct ca toate celelalte, până îl umflă râsul
    fata = [dict(eL=tr((hi + 11, 0), (hi + 14, 1.12), (hi + 16, 1)), eR=tr((re - 4, 0), (re - 1, 1.1), (re, 1)), em=tr((re - 2, 0), (re, 1))),
            dict(eL=tr((re - 10, 0), (re - 7, 1.12), (re - 5, 1)), eR=tr((re - 9, 0), (re - 6, 1.12), (re - 4, 1)), em=tr((re - 2, 0), (re, 1))),
            dict(eL=tr((re - 4, 0), (re - 1, 1.12), (re, 1)), eR=tr((re - 3, 0), (re, 1.1)), em=tr((hi, 0), (hi + 3, 1.1), (hi + 5, 1)))][i]
    ochi = [dict(lx=tr((hi + 14, 0), (hi + 15, .5), (hi + 17, .5), (hi + 18, 0)), lz=tr((0, 0))), dict(lx=tr((re - 7, -.5), (re - 5, -.5), (re - 4, .5), (re - 2, .5), (re - 1, 0)), lz=tr((0, 0))), dict(lx=tr((0, 0)), lz=tr((0, 0)))][i]
    asc = dict(x=lambda t: M(t)[0] + .10 * trem(t) * math.sin(t * 2.4), y=lambda t: M(t)[1], z=lambda t: M(t)[2] + float(sus(t)) + .13 * trem(t) * abs(math.sin(t * 1.2)), rx=lambda t: M(t)[3], ry=lambda t: M(t)[4] + D(12) * trem(t) * math.sin(t * 2.4 + .6), k=tr((0, k0)), sz=lambda t, u=tr((re - 5, 1.0), (re - 2, .86), (re, .92)): float(u(t)) * (1 + .05 * trem(t) * math.sin(t * 2.6 + 1.2)),
               vad=lambda t: 1.0 if t >= im + 6 else 0.0, forma=tr((0, 1)), haina=tr((0, 1)), brat_=tr((0, 0)), open=tr((hi, .35), (re - 2, .45), (re, .9)) if i < 2 else (lambda t: .42 + .20 * math.sin(t * 1.9)), smile=tr((0, 1.2)), brow=tr((0, .5)), aer=tr((0, 0)), cheie=tr((re - 3, .15 if i < 2 else .34), (re, .6)), **fata, **ochi)
    # 2. iese „poc”, dansează pe marginea lăzii, se lasă pe vine și sare la taraba următoare
    p0 = M(re)[:3]; p0 = (p0[0], p0[1], p0[2] + float(sus(re))); f1 = zbor(re, re + 9, p0, PRAG[i], 1.25); p2 = TINTA[i + 1] if i < 2 else (PAS * 3 + 7.5, -1.2, 3.2); im2 = RUNDE[i + 1]["im"] if i < 2 else BOL["vine"] + 2; f2 = zbor(la, im2, PRAG[i], p2, 1.9 if i < 2 else 1.5)

    def poz(t):
        if t < re + 9: return (*f1(t), 1.0)
        if t < la: return (*PRAG[i], 1.0)
        x, y, z = f2(min(t, im2)); dy, dz, c = scufunda(t, im2) if i < 2 else (0, 0, 1); return x, y + dy, z + dz, c
    bat = lambda t: abs(math.sin((t - re - 9) / 12 * math.pi)) if re + 9 < t < la - 6 else 0.0  # noqa: E731
    ies = dict(x=lambda t: poz(t)[0], y=lambda t: poz(t)[1], z=lambda t: poz(t)[2] + .10 * bat(t), k=lambda t, u=tr((re, k0), (re + 6, 1.05), (re + 10, 1.0), (la, 1.0), (im2, .92)): float(u(t)) * poz(t)[3],
               sz=tr((re, .92), (re + 2, 1.16), (re + 7, 1.10), (re + 9.5, .76), (re + 12, 1.07), (re + 15, .97), (la - 5, 1.0), (la - 2, .74), (la + 1.5, 1.10), (la + 7, 1.02), (im2, 1.05), (im2 + 1.5, .85), (im2 + 5, .8)),
               rz=lambda t: D(8) * math.sin((t - re - 9) / 12 * math.pi) * (re + 9 < t < la - 4) + float(tr((la - 1, 0), (la + 3, D(34)), (im2 - 4, D(22)), (im2, 0))(t)), ry=tr((la - 1, 0), (la + 3, D(14)), (im2 - 3, D(6)), (im2, 0)), rx=tr((re, D(-6)), (re + 9, D(4)), (re + 14, 0), (la - 2, D(8)), (la + 2, D(-8)), (im2, D(6))),
               vad=tr((0, 1)), forma=tr((la, 1), (la + 5, 0)), haina=tr((la - .5, 1), (la + 2.5, 0)), R1=tr((la, -.7), (la + 1, -.5), (la + 7, 3.0)), brat_=tr((re, 0), (re + 3, 1)), aer=tr((la + 1, 0), (la + 4, 1)), cheie=tr((re, .6), (re + 4, 1)), eL=tr((0, 1)), eR=tr((0, 1)), em=tr((0, 1)),
               open=tr((re, .9), (re + 6, .75), (la - 8, .85), (la, 1.1)), smile=tr((0, 1.2)), width=tr((0, 1.05)), brow=tr((re, 1.0), (re + 14, .6), (la, .9)), happy=tr((re + 16, 0), (re + 18, 1), (la - 3, 1), (la - 1, 0)), pupil=tr((re, 1.15)), lz=tr((re, 0), (la, 0), (la + 4, -.15), (im2, -.5)), lx=tr((la - 2, 0), (la + 2, .4), (im2 - 2, 0)),
               armL=lambda t: float(tr((re, .5), (re + 4, 1.15), (re + 14, .9), (la - 3, .2), (la + 2, 1.15))(t)) + .16 * math.sin((t - re) / 6 * math.pi) * (re + 12 < t < la - 5), armR=lambda t: float(tr((re, .5), (re + 4, 1.15), (re + 14, .9), (la - 3, .2), (la + 2, 1.15))(t)) - .16 * math.sin((t - re) / 6 * math.pi) * (re + 12 < t < la - 5))
    return dict(n=f"ascuns{i}", a=im + 5, b=re, fel=n, i=i, tr=asc), dict(n=f"iese{i}", a=re, b=b2, fel=n, i=i, tr=ies)


def shots():
    S = []
    cade = dict(plan_zbor0(0, 17), sz=tr((0, 1.05), (11, 1.09), (12.5, .84), (17, .8)), rx=tr((0, D(4)), (12, D(14))), rz=tr((0, 0)), ry=lambda t: D(5) * math.sin(t / 5), vad=tr((0, 1)), forma=tr((0, 0)), haina=tr((0, 0)), brat_=tr((0, 1)), aer=tr((0, 1)), cheie=tr((0, 1)), eL=tr((0, 1)), eR=tr((0, 1)), em=tr((0, 1)),
                open=tr((0, 1.05), (12, 1.2)), smile=tr((0, 1.25)), width=tr((0, 1.08)), brow=tr((0, .9)), pupil=tr((0, 1.12)), lz=tr((0, -.18), (6, -.45), (12, -.55)), armL=lambda t: 1.08 + .10 * math.sin(t * .9), armR=lambda t: 1.08 - .10 * math.sin(t * .9))
    S.append(dict(n="cade", a=0, b=17, fel="bol", i=0, tr=cade))
    for i in range(3): S += runda(i)
    v, oc, gu, re, la = (BOL[q] for q in ("vine", "ochi", "gura", "re", "la")); z0 = plan_zbor0(la, FINAL); cl = lambda t: D(5.0) * math.exp(-max(0, t - v) / 5) * math.cos((t - v) * 1.15)  # noqa: E731
    bol = dict(x=lambda t: MASA[0] if t < la else z0["x"](t) + 4 * PAS, y=lambda t: MASA[1] if t < la else z0["y"](t), z=lambda t: MASA[2] if t < la else MASA[2] + (z0["z"](t) - z0["z"](la)) + (z0["z"](la) - MASA[2]) * lin(t, la, la + 8, 0, 1), k=tr((la - 1, 1.12), (la + 8, .92)),
               sz=tr((v, 1.0), (oc - 3, 1.0), (oc - 1, .93), (oc + 2, 1.05), (oc + 5, 1.0), (re - 2, .97), (re + 1, 1.12), (re + 5, .92), (re + 9, 1.03), (re + 13, .97), (re + 18, 1.0), (la - 6, 1.0), (la - 2, .72), (la + 2, 1.12), (la + 9, 1.03), (FINAL, 1.05)),
               rx=lambda t: .5 * cl(t) + float(tr((la - 2, D(5)), (la + 3, D(-10)), (FINAL, D(4)))(t)) * (t >= la - 2), ry=lambda t: cl(t) + D(4) * math.sin((t - re) / 6 * math.pi) * (re + 6 < t < la - 5) + (D(5) * math.sin((t - FINAL) / 5) if t > FINAL - 14 else 0), rz=lambda t: D(360) * lin(t, la + 3, la + 16, 0, 1) if t > la else 0.0,
               vad=tr((0, 1)), forma=tr((la, 1), (la + 6, 0)), haina=tr((0, 0)), brat_=tr((re, 0), (re + 3, 1)), aer=tr((la, 0), (la + 5, 1)), cheie=tr((oc - 2, .5), (oc + 2, 1)), eL=tr((oc, 0), (oc + 3, 1.14), (oc + 5, 1)), eR=tr((oc + 2, 0), (oc + 5, 1.14), (oc + 7, 1)), em=tr((gu, 0), (gu + 3, 1.08), (gu + 5, 1)),
               open=tr((gu, .3), (re, .8), (re + 16, .8), (la - 4, .5), (la + 2, 1.15), (FINAL, 1.05)), smile=tr((0, 1.25)), width=tr((0, 1.08)), brow=tr((oc, .2), (re, 1.0), (la, .6), (FINAL, .9)), happy=tr((re + 15, 0), (re + 17, 1), (la - 4, 1), (la - 2, 0)), pupil=tr((0, 1.12)), lx=tr((oc + 4, 0), (oc + 5, -.5), (oc + 7, -.5), (oc + 8.5, .5), (oc + 10, .5), (re - 1, 0)), lz=tr((oc, 0), (la, 0), (la + 4, .2), (FINAL - 14, .1), (FINAL, -.18)),
               armL=lambda t: float(tr((re, .5), (re + 4, 1.15), (re + 14, .95), (la - 3, .2), (la + 2, 1.08))(t)) + .14 * math.sin((t - re) / 6 * math.pi) * (re + 12 < t < la - 5) + (.10 * math.sin((t - FINAL) * .9) if t > la + 4 else 0), armR=lambda t: float(tr((re, .5), (re + 4, 1.15), (re + 14, .95), (la - 3, .2), (la + 2, 1.08))(t)) - .14 * math.sin((t - re) / 6 * math.pi) * (re + 12 < t < la - 5) - (.10 * math.sin((t - FINAL) * .9) if t > la + 4 else 0))
    S.append(dict(n="bol", a=v, b=FINAL, fel="bol", i=3, tr=bol))
    return S


SH = None


def shot_at(f):
    global SH
    if SH is None: SH = shots()
    for s in SH:
        if s["a"] <= f < s["b"]: return s
    return SH[-1]


NOU = dict(vad=1.0, forma=0.0, haina=0.0, brat_=1.0, aer=0.0, cheie=1.0, eL=1.0, eR=1.0, em=1.0)


def params(f, s=None):
    s = s or shot_at(f); q = {**NOU, **R.params(f, s)}; q["air"] = q["aer"]
    if s["n"] == "bol": q["z"] -= P.BAZA * q["k"] * q["forma"]  # bolul stă pe masă, nu în aer
    return q


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    out = {}
    for k, f in SAY:
        if k in tracks and k not in ("gasesti", "siacum"): spune(out, tracks[k], f)  # primele două se aud din ascunzătoare
    return out


# ---------------------------------------------------------------- camera
CAM = (((.0, -11.2, 6.0), (0, .3, 3.05)), ((.35, -8.6, 3.85), (0, -1.1, 2.35)))  # larg, cât îl cauți; aproape, când iese
CAMB = (((.0, -9.2, 3.85), (0, -.5, 1.72)), ((.0, -8.5, 3.05), (0, -.5, 1.62)))


def cam(t):
    """O singură mișcare: stă la fiecare tarabă, se apropie când îl găsești, apoi aleargă după el."""
    T = t - FINAL if t >= BOL["la"] else t; st = lambda a, b: lin(t, a, b, 0, 1)  # noqa: E731
    if T < 0: w = lin(T, BOL["la"] - FINAL, -8, 0, 1); cx = PAS * (3 + w); i, j = 3, 0
    else:
        i = 0; w = 0.0
        for n, q in enumerate(RUNDE):
            e = RUNDE[n + 1]["im"] + 1 if n < 2 else BOL["vine"] + 5
            if t >= q["la"] - 1: i, w = n, st(q["la"] - 1, e)
        cx = PAS * (i + w); j = i + 1 if w else i
    ap = 0.0
    for q in RUNDE: ap = max(ap, .16 * lin(t, q["im"], q["re"], 0, 1) if t < q["re"] else (.16 + .84 * lin(t, q["re"] - 1, q["re"] + 9, 0, 1)) * lin(t, q["la"] + 1, q["la"] + 11, 1, 0))
    ap = max(ap, 0 if t < BOL["vine"] else .35 * lin(t, BOL["vine"] + 8, BOL["ochi"], 0, 1) + .65 * lin(t, BOL["ochi"], BOL["re"] + 4, 0, 1)) * (lin(t, BOL["la"], BOL["la"] + 12, 1, 0) if t > BOL["la"] else 1)
    g = lambda s: (CAMB if s % 4 == 3 else CAM); mix = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))  # noqa: E731
    A = [mix(g(i)[0][h], g(i)[1][h], ap) for h in (0, 1)]; B_ = [mix(g(j)[0][h], g(j)[1][h], ap) for h in (0, 1)]; L_, T_ = mix(A[0], B_[0], w), mix(A[1], B_[1], w); s = z = 0.0
    for f0, a in (*((q["im"], .10 + .015 * n) for n, q in enumerate(RUNDE)), *((q["re"] + 9, .05) for q in RUNDE), (BOL["re"], .05)):
        if t >= f0: q = t - f0; e = a * math.exp(-q / 3.2); s += e * math.sin(q * 2.9); z += e * math.cos(q * 2.3)
    sus = 1.5 * math.sin(math.pi * w) if T < 0 else .35 * math.sin(math.pi * w)  # la săritura cea mare se uită după el, spre cer
    return (cx + L_[0], L_[1], L_[2]), (cx + T_[0] + s, T_[1], T_[2] + z + sus), 40


def alearga(t):
    """Cât de repede fuge camera (unități pe cadru)."""
    a, b = cam(min(max(t - .5, 0), FINAL - 1e-3)), cam(min(max(t + .5, 0), FINAL - 1e-3)); return abs(b[0][0] - a[0][0])


# ---------------------------------------------------------------- scena
class Scene(R.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import bpy
        import blup as B
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.bpy, s.M, s.V = B, L, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.d = P.decor(sc, L, PAS)
        s.b = B.Blup(c); P.coaja(s.b.mat); R.cerneala(s.b.mat); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; s.jig = {}
        # costumele: semințele și pălăria căpșunii, frunzele portocalei, codița pepenelui
        s.sem = P.seminte(B); s.pal = {n: P.palarie(B, n) for n in ("capsuna", "portocala", "pepene")}; ms, mf = L.mat("samanta", (1.0, .62, .13), .35, .6, .2, .03), L.mat("frunza_fruct", (.085, .37, .025), .38, .45)
        s.bf = B.build_body(B.Pose(fata=(0, 0, 0), brat=P.ASCUNSE), .03)[:2]; s.costum = []
        for n, mt in (("seminte", ms), ("palarie", mf)): me = bpy.data.meshes.new(n); me.materials.append(mt); o = bpy.data.objects.new(n, me); o.parent = s.b.root; c.objects.link(o); s.costum.append(o)
        s.key = L.key(sc, c, [*s.b.parts.values(), *s.b.eyes, *s.costum])
        # fructele adevărate: același corp, același jeleu
        s.mf = {}
        for n in ("capsuna", "portocala", "pepene"): m = s.b.mat.copy(); m.name = "fruct_" + n; s.vopseste(m.node_tree.nodes, n); s.mf[n] = m
        s.pl = {n: s.fruct(n, ms, mf) for n in s.mf}; s.fr = []
        for i, q in enumerate(RUNDE):
            for o in FR[i]: s.fr.append((L.obj(c, "fruct", s.pl[q["n"]], (o["x"], o["y"], o["z"]), (o["rx"], o["ry"], o["rz"]), o["k"]), i, o))
            a = ASEZ[q["n"]]; P.lada(c, L, PAS * i, LAT, len(a["r"]), a["dy"], a["dz"], a["y0"] - .72, s.d["lz"]); P.asternut(c, L, PAS * i, LAT, len(a["r"]), a["dy"], a["dz"], a["y0"] - .72, s.d["pa" if i == 2 else "fz"], np.random.default_rng(40 + i), i == 2)
        o = R.patura(c, L); o.scale = (.98, .62, 1)
        for x in (PAS * 3, -PAS): q = o if x > 0 else o.copy(); q.location = (x, .25, -.02); (c.objects.link(q) if x < 0 else None)
        # fructele din bol: (fel, x, y, z, mărime)
        rng = np.random.default_rng(8); s.inbol = []
        G = [("portocala", -.62, -.50, 1.48, .39), ("capsuna", .02, -.74, 1.48, .38), ("portocala", .66, -.46, 1.48, .40), ("capsuna", .82, .22, 1.50, .38), ("pepene", .16, .46, 1.42, .54), ("capsuna", -.80, .18, 1.50, .38), ("capsuna", -.32, -.20, 1.94, .38), ("portocala", .34, -.26, 1.96, .39), ("capsuna", .02, .02, 2.36, .38)]
        for n, x, y, z, k in G: s.inbol.append((L.obj(c, "inbol", s.pl[n], (0, 0, -60), (0, 0, 0), k), np.array([x, y, z]), rng.uniform(-.35, .35, 2), rng.uniform(0, 6.28), k, rng.normal(size=3)))
        # frunzulițe care sar la fiecare plonjon
        v, f = P.frunza(0, .34, .10, lambda r: 0.0, .10, 6, 3, .2, 0.0, .03); me = L.mesh("frunzulita", v, f, mf); s.foi = [(L.obj(c, "foaie", me, (0, 0, -60)), 2 * math.pi * (j * .618034 % 1), rng.uniform(1.2, 4.2), rng.uniform(3.2, 6.8), rng.uniform(.7, 1.25), rng.uniform(16, 26), rng.uniform(-9, 9, 3)) for j in range(22)]

    def vopseste(s, N, n, tinta=None, R1=-.7):
        """Culoarea fructului n; „tinta” + R1: cerneala care îl face altceva din burtă spre margini."""
        c = P.CUL[n]
        for a, v in (("CUL", c), ("C1", P.CUL[tinta or n]), ("C2", c), ("C3", c)): N[a].outputs[0].default_value = (*v, 1)
        for a, v in (("CURC", 0), ("R1", R1), ("OF2", 3.0), ("VART", 0.0), ("K", 0.0), ("FAZA", 0.0)): N[a].outputs[0].default_value = v
        st = float(np.clip(1 - (R1 + .7) / 1.6, 0, 1)); N["DUNGI"].outputs[0].default_value = st if n == "pepene" else 0.0; N["PORI"].outputs[0].default_value = st if n == "portocala" else 0.0

    def fruct(s, n, ms, mf):
        """Fructul fără față: corpul lui Blup în costum, cu semințe și codiță, o singură plasă."""
        f0 = lambda v: P.FORME[n](v); v, f = s.bf; B = s.B; parti = [(f0(v), f, 0)]  # noqa: E731
        if n == "capsuna": q = P.boabe(s.sem[0], s.sem[1], np.ones(len(s.sem[0]))); parti.append((f0(q[0]), q[1], 1))
        q = s.pal[n]; parti.append((f0(q[0]), q[1], 2)); V, Fc = P.uneste([(a, b) for a, b, _ in parti]); me = s.bpy.data.meshes.new("fr_" + n); nv = len(V); z = np.zeros(nv, np.float32); rp = np.zeros((nv, 3), np.float32); rp[:len(v)] = v
        B.set_mesh(me, V, Fc, {"gura": z + 1, "obraz": z, "rz": z, "rp": rp})
        for m in (s.mf[n], ms, mf): me.materials.append(m)
        me.polygons.foreach_set("material_index", np.concatenate([np.full(len(b), k, np.int32) for _, b, k in parti])); me.update(); return me

    def brate(s, q):
        """Mânuțele cresc din corp când iese din ascunzătoare."""
        e = q["brat_"]
        if e >= .999: return None
        if e <= .01: return P.ASCUNSE
        o = []
        for l, r, f in ((-1, q["armL"], q["fL"]), (1, q["armR"], q["fR"])): a, b = s.B.arm_pts(l, r, f); c0 = np.array([l * .32, 0, .82]); o.append((l, np.array([c0 + (a - c0) * e, c0 + (b - c0) * e]), np.array([.125, .175]) * (.3 + .7 * e), ()))
        return o

    def frame(s, f, balls=None, say=None, h=.02):
        sh = shot_at(f); q = params(f, sh); n = sh["fel"]; N = s.b.mat.node_tree.nodes; L = s.L; ins = lambda t: min(max(t, sh["a"]), sh["b"] - 1e-3)  # noqa: E731
        if sh["n"] not in s.jig: s.jig[sh["n"]] = R.jiggle(sh) if not sh["n"].startswith("ascuns") else {}
        js, jb = s.jig[sh["n"]].get(int(f), (0, 0)); dx = mut = -4 * PAS if f >= TAIE else 0.0  # după tăietura ascunsă, totul se petrece cu 4·PAS mai la stânga
        p = s.pose(q, js, jb, say.get(f) if say and q["em"] > .5 else None); p.air = q["aer"]; p.fata = tuple(0.0 if q[k] < .02 else float(q[k]) for k in ("eL", "eR", "em")); p.lidL = p.lidR = p.lid; p.blush = q["em"] * (1 - q["forma"] * (n == "pepene")); sz = q["sz"] * (1 + js); fo = q["forma"]
        kb = fo if n == "bol" else 0.0
        if kb != s.B.ALT: s.B.silueta(P.BOL if kb else None, kb); s.b.aseaza_ochii()
        p.post = (lambda v: P.FORME[n](v, sz, fo)) if fo > .001 and n != "bol" else None; p.brat = s.brate(q); vad = q["vad"] > .5; r = s.b.root
        s.b.pose(p, h if vad else .08); r.rotation_mode = "ZYX"; r.animation_data_clear()
        for d in (-.25, .25, 0):
            k = params(ins(f + d), sh); r.location = (k["x"] + dx if vad else 0, k["y"], k["z"] if vad else -60); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3
            if s.blur and vad: [r.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler", "scale")]
        s.vopseste(N, n, "bol" if q["R1"] > -.65 else None, q["R1"]); N["BUZA"].outputs[0].default_value = float(np.clip(fo * 3 - 2, 0, 1)) if n == "bol" else 0.0
        # costumul: semințele de pe față dispar când apare fața
        ha = q["haina"]; C, A, zona = s.sem
        if n == "capsuna" and ha > .02 and vad: V, Fc = P.boabe(C, A, ha * (1 - np.clip((zona * np.array(p.fata)).max(1) * 1.6, 0, .999))); s.B.set_mesh(s.costum[0].data, s.B.deform(V, p), Fc)
        else: s.costum[0].data.clear_geometry()
        if ha > .02 and vad: V, Fc = s.pal[n]; c0 = np.array([0, 0, 1.93]); s.B.set_mesh(s.costum[1].data, s.B.deform(c0 + (V - c0) * ha, p), Fc)
        else: s.costum[1].data.clear_geometry()
        s.lazi(f); s.bolul(f, sh, q, p, dx)
        # camera, cu alergatul ei
        v = alearga(f); s.sc.render.motion_blur_shutter = .18 if v < .12 else .42; loc, tgt, lens = cam(f); foc = (s.rot(q) @ s.V((0, -.8, 1.2)))[1] if sh["n"][:4] in ("iese", "cade") else (-1.2 if n == "bol" else .4); cm = L.camera(s.sc, (loc[0] + mut, *loc[1:]), (tgt[0] + mut, *tgt[1:]), lens, (loc[0] + mut, foc, 1.8), .26); cm.animation_data_clear()
        if s.blur and v >= .12:
            cm.rotation_mode = "XYZ"
            for d in (-.25, .25, 0): a, b, _ = cam(min(max(f + d, 0), FINAL - 1e-3)); L.aim(cm, (a[0] + mut, *a[1:]), (b[0] + mut, *b[1:])); [cm.keyframe_insert(x, frame=f + d) for x in ("location", "rotation_euler")]
        kk = max(q["k"], .2); ce = s.rot(q) @ s.V((0, -.6, 1.1)); ce.x += dx; L.aim(s.key, ce + s.V((-1.8, -4.5, 2.2)) * kk, ce); s.key.data.energy = 260 * kk * kk * (q["cheie"] if vad else 0); s.key.data.size = 2.6 * kk; s.sc.frame_set(f)

    def lazi(s, f):
        """Fructele din lăzi: sar când pică Blup, tresar când chicotește, îi fac loc când iese."""
        for o, i, d in s.fr:
            q = RUNDE[i]; o.animation_data_clear(); el = d["el"]; ascuns = el and q["im"] + 6 <= f; act = q["im"] - 1 <= f < q["la"] + 14
            if ascuns: o.location = (0, 0, -60); continue
            if s.blur and act:
                for e in (-.25, .25): x, y, z, rx, ry = misca_fruct(d, i, f + e); o.location = (x, y, z); o.rotation_euler = (rx, ry, d["rz"]); [o.keyframe_insert(w, frame=f + e) for w in ("location", "rotation_euler")]
            x, y, z, rx, ry = misca_fruct(d, i, f) if act else (d["x"], d["y"], d["z"], d["rx"], d["ry"]); o.location = (x, y, z); o.rotation_euler = (rx, ry, d["rz"])
        # frunzulițele
        for o, a, v, vz, k, life, w in s.foi:
            o.animation_data_clear(); o.location = (0, 0, -60)
            for i, q in enumerate(RUNDE):
                t = f - q["im"]
                if not 0 <= t < life: continue
                X, Y, Z = TINTA[i]; g = lambda e: (X + math.cos(a) * (.4 + v * (e + .5) / FPS), Y - .3 + .55 * math.sin(a) * (.4 + v * (e + .5) / FPS), Z - .1 + vz * (e + .5) / FPS - 7.5 * ((e + .5) / FPS) ** 2)  # noqa: E731
                o.scale = (k * min(1.0, (life - t) / 6),) * 3; o.rotation_euler = tuple(w * t / FPS)
                if s.blur:
                    for e in (-.25, .25): o.location = g(t + e); o.keyframe_insert("location", frame=f + e)
                o.location = g(t)

    def bolul(s, f, sh, q, p, dx):
        """Fructele din bol stau cuminți pe el, tresar odată cu el și zboară când sare."""
        la = BOL["la"]; vis = f >= RUNDE[2]["la"]
        for o, X, inc, rz, k, ax in s.inbol:
            o.animation_data_clear(); o.location = (0, 0, -60)
            if not vis or f >= BOL["la"] + 24: continue

            def poz(t):
                if t < BOL["vine"]: return np.array([MASA[0], MASA[1], MASA[2] - P.BAZA * 1.12]) + X * 1.12, (0, 0)
                qq = params(min(t, la - 1e-3), shot_at(BOL["vine"])); sp = float(qq["sz"]); M = s.rot(qq); v, hi, re = BOL["vine"], BOL["hi"], BOL["re"]; ti = float(np.clip((t - hi) / 2, 0, 1) * np.clip((hi + 13 - t) / 3, 0, 1)) * (1.0 if X[2] > 2.2 else .22 if X[2] > 1.7 else 0)
                z = X[2] * sp + .16 * X[2] * math.exp(-max(0, t - v) / 4.0) * abs(math.sin((t - v) * .55 + ax[0])) + .30 * (X[2] - .9) * max(0.0, math.sin(math.pi * float(np.clip((t - re - 1 - 2 * abs(X[0])) / 9, 0, 1))))
                b = np.array(M @ s.V((X[0] / math.sqrt(sp) + .07 * ti * math.sin(t * 2.4), X[1] / math.sqrt(sp), z + .05 * ti * abs(math.sin(t * 1.2))))); w = (0, D(13) * ti * math.sin(t * 2.4 + .6))
                if t < la: return b, w
                u = (t - la) / FPS; d = X[:2] / (np.linalg.norm(X[:2]) + .2); return b + np.array([d[0] * 4.2 * u, (2.6 + 1.2 * d[1]) * u, (14.5 + 1.4 * ax[2]) * u - 15.5 * u * u]), (ax[0] * 5 * u, ax[1] * 5 * u)
            for e in ((-.25, .25, 0) if s.blur else (0,)):
                b, (rx, ry) = poz(f + e); b[0] += dx; o.location = b; o.rotation_euler = (inc[0] + rx, inc[1] + ry, rz)
                if s.blur and e: [o.keyframe_insert(w, frame=f + e) for w in ("location", "rotation_euler")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.ce == "iconite":  # Blup în fiecare costum, pe fond transparent: cerculețele de jos, cu ce a fost găsit
        S_ = Scene(A.w, A.h, A.spp, blur=False); tine = {*S_.b.parts.values(), *S_.b.eyes, *S_.costum}; ascunse = [o for o in S_.sc.objects if o.type == "MESH" and o not in tine]
        for n, f in (("capsuna", RUNDE[0]["re"] + 14), ("portocala", RUNDE[1]["re"] + 14), ("pepene", RUNDE[2]["re"] + 14), ("bol", BOL["re"] + 13)):
            S_.frame(f); [setattr(o, "hide_render", True) for o in ascunse]; S_.sc.render.film_transparent = True; S_.sc.render.image_settings.color_mode = "RGBA"; r = S_.b.root; r.rotation_euler = (0, 0, 0); z = r.location.z + (1.05 if n != "bol" else 1.10); S_.sc.frame_current = f; S_.L.camera(S_.sc, (r.location.x, r.location.y - 9, z + .5), (r.location.x, r.location.y, z), 94); S_.render(out / f"{n}.png")
        sys.exit()
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, A.dens, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
