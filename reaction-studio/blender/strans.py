"""„Nu-i lăsa să se îmbrățișeze!”: în parcul de iarnă, cât doi prieteni se strâng în brațe, culorile lor se amestecă. Roșu și galben:
portocaliu. Albastru și roșu: mov. Când își dau drumul, fiecare e iar el. Apoi se strâng toți deodată și puf! Când se risipește norul,
fiecare are culoarea altcuiva: întâi vede numai copilul. „Care e Blup?” Cel mic, roz, face cu mâna, dar Blup e cel mare, albastru.
Se strâng din nou, ca să-și ia culorile înapoi: ultimul cadru se leagă de primul.
18 s la 24 cadre/s, pe tact de 120 de bătăi pe minut (12 cadre).

  python strans.py cadre - DIR 0:432:24+3 [--w 1080 --h 1920 --spp 12 --lang x|ro|en --voci DIR]"""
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
import trezi as Z  # noqa: E402
import turn as T  # noqa: E402
from amestec import NOU  # noqa: E402
from dans import cer_jos  # noqa: E402
from pat import ne, turtire  # noqa: E402
from tobogan import D, frames, spune, tr  # noqa: E402
from trezi import bump, lume_din, rot  # noqa: E402

FINAL = 432
NUME = ("rosu", "galben", "albastru", "mov", "portocaliu", "verde")  # prietenii 1…6
ROSU, GALBEN, ALBASTRU, MOV, PORT, VERDE = range(1, 7)
K = (1.0, .66, .64, .65, .62, .61, .60)
ATINS1, LASA1, ATINS2, LASA2, STRANS, PUF1, SCH1 = 7, 84, 108, 180, 216, 236, 243  # se ating, își dau drumul; toți strânși; puful; culorile schimbate
TREZ = (290, 266, 286, 270, 274, 282, 278)  # când deschide ochii fiecare (Blup ultimul); până atunci, ½ s, știe numai copilul
HOPA, INTREB, EU, RAD, STRANS2, PUF2, SCH2 = 294, 313, 362, 372, 396, 400, 407
VOCI = ("culori", "amestec", "strans")
TOTI = 9
SAY = (("rg", 0, 2), ("orange", 0, 60), ("rb", 0, 95), ("purple", 0, 156), ("toti", 0, 190), ("oops", TOTI, HOPA), ("care", ROSU, INTREB), ("eu", 0, EU))
ALTUL = ("albastru", "roz", "verde", "rosu", "galben", "mov", "portocaliu")  # după puf: ce culoare are fiecare (Blup, roșul, galbenul, …)
_NUL = np.zeros(3)


def roata(t):
    """După al doilea puf (cadrul SCH2) timpul se numără de la capăt: −25, −24, …"""
    t = float(t) % FINAL; return t - FINAL if t >= SCH2 else t


def talk(tracks):
    """Gura care vorbește: f → (cine, forma gurii)."""
    out = {}
    for k, cine, f in SAY:
        if k in tracks: o = {}; spune(o, tracks[k], f); out.update({n % FINAL: (cine, v) for n, v in o.items()})
    return out


# ---------------------------------------------------------------- locurile
MOV0 = np.array((0, .45, .55))  # Blup, pe movilă
ST, DR = np.array((-1.70, .95, .56)), np.array((1.70, .95, .56))  # cei care așteaptă, câte doi unul peste altul
PS, PD = np.array((-.60, -1.50, 0)), np.array((.60, -1.50, 0))  # doi care se îmbrățișează
CAP = np.array((0, .47, 0))  # pe capul lui Blup (înălțimea se socotește)
GRUP = {k: np.array(v, float) for k, v in {MOV: (-1.15, -1.32, 0), ROSU: (0, -1.58, 0), ALBASTRU: (1.15, -1.32, 0), VERDE: (-1.54, .15, .72), PORT: (1.54, .15, .72)}.items()}
BLUP_G = np.array((0, .12, .55))
AF = .27


def grup(t):
    """Cât de strânși sunt toți: 1 = se ating, sub 1 = se strâng, peste 1 = s-au desfăcut."""
    c = 1.06 - .15 * ne((t - STRANS + 4) / 6) if t < SCH1 else 1.14 - .23 * ne((t - STRANS2 + 5) / 6)
    v = bump(t, STRANS + 6, SCH1, 6) + bump(t, STRANS2 + 1, SCH2, 2); return c + .012 * v * math.sin(t * 2.6)


def in_grup(j, t): c = np.array((0, -.25, 0)); p = GRUP[j]; k = grup(t); return np.array((c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k, p[2]))


# ---------------------------------------------------------------- săriturile: (de la, până la, de unde, unde, cât urcă, tumba)
def _sus(jos, j, z=0.0): return np.array((jos[0], jos[1] + .02, jos[2] + 1.95 * K[j] - AF * .62 + z))


SARI = {ROSU: ((-13, ATINS1, (-3.1, -1.5, 0), PS, .60, 0), (206, 212, PS, ROSU, .10, 0)),
        GALBEN: ((-13, ATINS1, (3.1, -1.5, 0), PD, .60, 0), (LASA1 + 1, LASA1 + 15, PD, "cap", 1.05, 1)),
        ALBASTRU: ((ATINS2 - 14, ATINS2, DR, PD, .80, 0), (206, 212, PD, ALBASTRU, .10, 0)),
        MOV: ((198, 209, ST, MOV, .50, 0),),
        PORT: ((ATINS2 - 13, ATINS2 - 6, _sus(DR, ALBASTRU), DR, .02, 0), (203, 212, DR, PORT, .50, 0)),
        VERDE: ((199, 206, _sus(ST, MOV), ST, .02, 0), (209, 215, ST, VERDE, .30, 0))}


def loc(x, t):
    """Un loc din lista de sărituri: un punct, un loc din grup sau capul lui Blup."""
    if isinstance(x, str): q = corp(0, t); return lume_din(q, np.array((0, .02, 1.95 - AF * .62)))
    return in_grup(x, t) if isinstance(x, int) else np.asarray(x, float)


def drum(j, t):
    """Unde e prietenul j: (locul, turtirea, în aer 0–1, cât s-a rotit, merge spre)."""
    H = SARI[j]; p = loc(H[0][2], t); sz, air, rs, dx = 1.0, 0.0, 0.0, 0.0
    for a, b, p0, p1, h, tumba in H:
        if t < a: return p, sz * (1 - .22 * ne((t - a + 5) / 4)), air, rs, dx
        P0, P1 = loc(p0, t), loc(p1, t)
        if t < b:
            u = (t - a) / (b - a); z0, z1 = P0[2], P1[2]; top = max(z0, z1) + h; r0, r1 = math.sqrt(max(top - z0, 1e-3)), math.sqrt(max(top - z1, 1e-3)); um = r0 / (r0 + r1)  # gravitație: urcă și cade cu aceeași accelerație
            z = top - (top - z0) * ((um - u) / um) ** 2 if u < um else top - (top - z1) * ((u - um) / (1 - um)) ** 2
            q = P0 + (P1 - P0) * (1 - (1 - u) ** 1.5 if b == ATINS1 else u); q[2] = z  # cei doi din aer: repede la margine, mai încet spre mijloc
            if isinstance(p1, str): q[0] += .50 * math.sin(math.pi * u)
            elif j == ALBASTRU and b == ATINS2: q[0] += .46 * math.sin(math.pi * u)  # pe lângă fața lui Blup
            return q, 1 + .05 * math.exp(-(t - a) / 4) + .05 * ne((u - .7) / .3), ne(u * 5) * (1 - ne((u - .85) / .15)), 2 * math.pi * tumba * ne((u - .12) / .76), float(P1[0] - P0[0])
        p, sz = P1, turtire(t - b, 5, .24 if abs(h) > .3 else .15)
    return p, sz, 0.0, 0.0, 0.0


def _q(j, **k):
    q = dict(NOU); q.update(k=K[j], pupil=1.10 if j else 1.06, brow=.5, smile=1.0, blush=.8 if j else 1.0, open=.35, armL=.35, armR=.35); q.update(k); return q


HOP = (59, 155, EU - 1, EU + 18)  # Blup sare de bucurie: la fiecare culoare nouă și când spune cine e


def corp(j, t):
    """Corpul j la cadrul t (0 = Blup): locul, turtirea, întoarcerea. Fața vine din „chip”."""
    t = roata(t); b = math.sin(2 * math.pi * t / 24)
    if j == 0:
        g = ne((t - 205) / 9) if t < SCH2 else 0.0; p = MOV0 + (BLUP_G - MOV0) * g; h = .30 * sum(math.sin(math.pi * float(np.clip((t - a) / 9, 0, 1))) for a in HOP); sz = 1 + .016 * b
        for a in HOP: sz *= (1 - .12 * bump(t, a - 4, a, 2)) * turtire(t - a - 9, 5, .13)
        sz *= turtire(t - LASA1 - 15, 5, .14) * turtire(t - 215, 5, .16) * (1 - .06 * bump(t, STRANS, SCH1, 4)) * (1 - .06 * bump(t, STRANS2, SCH2, 3)); q = _q(0, sz=sz, ry=D(1.6) * math.sin(2 * math.pi * t / 48), rx=-D(8) * g); q["x"], q["y"], q["z"] = p[0], p[1], p[2] + h
        return q
    p, sz, air, rs, dx = drum(j, t); H = SARI[j]; q = _q(j, sz=sz * (1 + .014 * math.sin(2 * math.pi * t / 24 + 1.7 * j)), air=.7 * air); q["x"], q["y"], q["z"] = p
    if j == GALBEN and SCH1 < t < SCH2: q["z"] += .36 * math.sin(math.pi * float(np.clip((t - EU - 3) / 12, 0, 1))); q["sz"] *= turtire(t - EU - 15, 5, .14)  # zboară puțin de pe capul lui
    if j in (PORT, VERDE) and t < H[0][0]: q["z"] += .012 * b
    q["ry"] = rs + (D(-10) * np.sign(dx) * air if not rs else 0.0)
    st = stransi(j, t)
    if st:  # obraz lângă obraz, se leagănă împreună
        l, w, _ = st; q["rz"] += l * D(7) * w; v = ne((t - (12 if t < 100 else 116)) / 12) * w; q["ry"] += l * D(6) * w + D(7) * v * math.sin(2 * math.pi * (t - 12) / 24); q["sz"] *= 1 + .022 * v * math.cos(2 * math.pi * (t - 12) / 12)
    elif j in (ROSU, GALBEN) and t < ATINS1: l = 1 if j == ROSU else -1; q["rz"] = l * D(34); q["ry"] = l * D(12)
    elif j == ROSU and LASA1 < t < ATINS2: q["rz"] = D(26) * ne((t - 92) / 8)  # îl vede pe albastru venind
    if j == ALBASTRU and ATINS2 - 14 <= t < ATINS2: q["rz"] = -D(30) * ne((t - ATINS2 + 14) / 8)
    g = ne((t - 204) / 8) if t > 196 else 0.0; q["rx"] -= D(9) * g  # privesc în sus, spre cameră
    if t >= 196 and j in GRUP: q["rz"] += g * {ALBASTRU: -D(8), ROSU: 0.0, PORT: -D(10), MOV: D(8), VERDE: D(10)}[j]; q["ry"] += g * {ALBASTRU: -D(6), ROSU: 0.0, PORT: -D(8), MOV: D(6), VERDE: D(8)}[j]
    if j in (ALBASTRU, PORT) and t < ATINS2 - 14 or j == PORT and t < 203 or j in (MOV, VERDE) and t < 198: q["rz"] += (1 if q["x"] < 0 else -1) * D(12)
    return q


def stransi(j, t):
    """Se îmbrățișează acum? (încotro e celălalt, cât de strâns, cât au ieșit la loc brațele scurte)"""
    for (a, b), st, dr in (((ATINS1, LASA1), ROSU, GALBEN), ((ATINS2, LASA2), ROSU, ALBASTRU)):
        if a - 1 <= t < b and j in (st, dr): return (1 if j == st else -1), ne((t - a + 1) / 4) * (1 - ne((t - b + 6) / 5)), ne((t - b + 3) / 3)
    return None


# ---------------------------------------------------------------- culorile
def culori(j, t):
    """(culoarea lui, a doua culoare, cât s-a întins, din ce parte)."""
    from blup import PAL
    t = roata(t); ale = ("roz", *NUME)
    if t >= SCH1: return PAL[ALTUL[j]], PAL[ALTUL[j]], -1.0, 1
    for (a, b), st, dr, n in (((ATINS1, LASA1), ROSU, GALBEN, "portocaliu"), ((ATINS2, LASA2), ROSU, ALBASTRU, "mov")):
        if a <= t < b + 8 and j in (st, dr): return PAL[ale[j]], PAL[n], (-.3 + 3.8 * ne((t - a - 4) / 32) ** 1.1) if t < b else 3.5 - 4.2 * ne((t - b) / 6), 1 if j == st else -1
    if t >= STRANS:  # culorile fug de la unul la altul
        v = (t - STRANS) / 11; i = int(min(v, 1)); a = ale[(j + 2 * i) % 7]; b = ale[(j + 2 * i + 2) % 7]; return PAL[a], PAL[b], -.4 + 4.2 * ne(v - i), 1 if j % 2 else -1
    return PAL[ale[j]], PAL[ale[j]], -1.0, 1


# ---------------------------------------------------------------- camera
_CAM = ((-25, (0, -9.2, 2.70), (0, 0, 1.66)), (0, (0, -8.65, 2.52), (0, 0, 1.56)), (40, (0, -8.15, 2.34), (0, 0, 1.44)), (84, (0, -8.35, 2.42), (0, 0, 1.52)), (100, (.22, -8.6, 2.52), (0, 0, 1.64)), (150, (.12, -8.05, 2.30), (0, 0, 1.46)), (182, (0, -8.4, 2.55), (0, 0, 1.55)),
        (206, (0, -9.7, 3.85), (0, 0, 1.50)), (234, (0, -9.2, 3.70), (0, 0, 1.44)), (250, (-.20, -9.7, 3.90), (0, 0, 1.52)), (292, (-.80, -9.25, 3.70), (0, 0, 1.47)), (318, (-.85, -9.05, 3.60), (0, 0, 1.45)),
        (356, (.80, -9.0, 3.50), (0, 0, 1.45)), (363, (.62, -8.50, 3.30), (0, 0, 1.61)), (377, (.40, -8.65, 3.28), (0, 0, 1.57)), (390, (0, -9.2, 3.20), (0, 0, 1.58)), (SCH2, (0, -9.2, 2.70), (0, 0, 1.66)))
_CT = [tr(*((f, (a if w == 0 else b)[i]) for f, a, b in _CAM)) for w in (0, 1) for i in range(3)]


def cam(t):
    g = roata(t); c = np.array([k(g) for k in _CT]); s = 0.0
    for a, k in ((ATINS1, .05), (ATINS2, .05), (ATINS2 - 6, .03), (LASA1 + 15, .025), (STRANS - 2, .05), (PUF1, .06), (STRANS2, .05)):
        if 0 <= g - a < 16: s += k * math.exp(-(g - a) / 3.0) * math.cos((g - a) * 1.5)
    c[2] += s; c[5] += s; return tuple(c[:3]), tuple(c[3:]), 40


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def shots(): return [dict(n="strans", a=0, b=FINAL)]


# ---------------------------------------------------------------- jeleul: turtit unde se ating, cu a doua culoare
def lipit(N_, d, z0=-9.0, z1=9.0, gros=.24, umfl=.15):
    """Corpul apăsat de un perete: N_ = încotro e celălalt (în spațiul corpului), d = cât e până la locul în care se ating, z0…z1 = cât
    ține celălalt în înălțime. Brațele nu se turtesc: au ieșit din corp."""
    N_ = np.asarray(N_, float); N_ = N_ / np.linalg.norm(N_)

    def f(v):
        s = v @ N_; u = np.maximum(0, s - (d - gros)); e = gros * (1 - np.exp(-u / gros)); el = np.sqrt((v[:, 0] / 1.10) ** 2 + (v[:, 1] / 1.06) ** 2 + ((v[:, 2] - .85) / 1.14) ** 2)
        w = (1 - ne_((el - 1.03) / .10)) * ne_((v[:, 2] - z0 + .35) / .35) * (1 - ne_((v[:, 2] - z1 + .30) / .55)); o = v - np.outer((u - e) * w, N_); b = umfl * np.clip(u / .45, 0, 1) ** 1.2 * w; r = o - np.array((0, 0, .85)); return o + (r - np.outer(r @ N_, N_)) * b[:, None]
    return f


def ne_(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def lant(*F_):
    F_ = [f for f in F_ if f]
    if not F_: return None

    def g(v):
        for f in F_: v = f(v)
        return v
    return g


def atingeri(Q):
    """Pentru fiecare corp, cu cine se atinge: (normala în spațiul lui, distanța până la peretele dintre ei, cât ține vecinul în înălțime)."""
    o = [[] for _ in Q]; C = [lume_din(q, np.array((0, 0, .85))) for q in Q]
    for i in range(7):
        for j in range(i + 1, 7):
            d = C[j] - C[i]
            if abs(d[2]) > .85: continue
            L = math.hypot(d[0], d[1]); ri, rj = 1.06 * Q[i]["k"], 1.06 * Q[j]["k"]
            if L < 1e-3 or L >= ri + rj: continue
            n = np.array((d[0], d[1], 0)) / L; a = ri - (ri + rj - L) * (.30 if ri > rj * 1.3 else .70 if rj > ri * 1.3 else .5)  # cel mare se turtește mai puțin
            for m, x, nn, dd in ((i, j, n, a), (j, i, -n, L - a)): k = Q[m]["k"]; N_ = rot(Q[m]).T @ nn; o[m].append((N_, dd / k + .85 * N_[2] + .06, (Q[x]["z"] - Q[m]["z"]) / k, (Q[x]["z"] + 1.95 * Q[x]["k"] - Q[m]["z"]) / k))
    return o


def doua_culori(mat):
    """A doua culoare se întinde din locul în care se ating, cu margine de lichid. Se calculează pe corpul în repaus („rp”)."""
    N, L = mat.node_tree.nodes, mat.node_tree.links; cul = N["CUL"]; dst = [q.to_socket for q in cul.outputs[0].links]

    def m(op, a, b, c=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if hasattr(x, "node"): L.new(x, q.inputs[i])
            else: q.inputs[i].default_value = x
        return q.outputs[0]
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; lc = N.new("ShaderNodeCombineXYZ"); lc.name = "LOC"; dd = N.new("ShaderNodeVectorMath"); dd.operation = "DISTANCE"; L.new(at.outputs["Vector"], dd.inputs[0]); L.new(lc.outputs[0], dd.inputs[1])
    no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.7; no.inputs["Detail"].default_value = 1.0; no.inputs["Distortion"].default_value = .3; L.new(at.outputs["Vector"], no.inputs["Vector"]); fr = N.new("ShaderNodeValue"); fr.name = "FRONT"; fr.outputs[0].default_value = -1
    x = m("ADD", m("SUBTRACT", fr.outputs[0], dd.outputs["Value"]), m("MULTIPLY_ADD", no.outputs["Fac"], .9, -.45)); sm = N.new("ShaderNodeMapRange"); sm.interpolation_type = "SMOOTHSTEP"; sm.inputs["From Min"].default_value = -.07; sm.inputs["From Max"].default_value = .07; L.new(x, sm.inputs["Value"])
    c1 = N.new("ShaderNodeRGB"); c1.name = "C1"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(sm.outputs[0], mx.inputs[0]); L.new(cul.outputs[0], mx.inputs[6]); L.new(c1.outputs[0], mx.inputs[7])
    for t in dst: L.new(mx.outputs[2], t)


# ---------------------------------------------------------------- brațele
def imbratisare(s, q, p, l, k=1.0):
    """Brațul din afară trece pe sub gură, prin fața burții, până pe burta celuilalt; l = încotro e celălalt. Unul trece peste
    burta celuilalt; al doilea îi ține brațul, mai în față, ca să se vadă amândouă mâinile."""
    from cadou import palma
    from livada import neted
    c = np.array((q["x"], q["y"], q["z"])); g = q["k"]
    P = [(-l * .93, -.02, .72), (-l * 1.10, -.52, .58)] + ([(-l * .62, -1.12, .46), (l * .10, -1.20, .32), (l * .72, -1.16, .28), (l * 1.36, -1.14, .30)] if l > 0 else [(-l * .72, -1.10, .36), (-l * .16, -1.38, .20), (l * .26, -1.47, .21), (l * .52, -1.47, .28)])
    W = np.array([s.in_corp(c + g * np.array(x), q, p) for x in P[1:]]); a0, _ = s.B.arm_pts(-l, p.armL if l > 0 else p.armR, 0.0); H = neted(np.vstack([np.asarray(a0)[None], W]), 40); n = max(6, int(round(8 + (len(H) - 8) * k))); H = H[:n]; T_ = H[-1] - H[-4]; T_ /= np.linalg.norm(T_)
    return -l, H, np.linspace(.135, .150, len(H)), palma(H[-1], T_, (0, 1.0, 0), k, l, 1.35)


# ---------------------------------------------------------------- fețele
def uite(j):
    """Încotro se uită corpul j."""
    if j == 0: o = [(-25, "pereche"), (28, "cam"), (42, "pereche"), (57, ("t", PORT)), (74, "cam"), (LASA1 + 3, ("t", GALBEN)), (102, "pereche"), (134, "cam"), (146, "pereche"), (154, ("t", MOV)), (170, "cam"), (200, "pereche"), (208, "cam"), (TREZ[0], "mana"), (HOPA + 3, "cam"), (INTREB + 3, ("t", ROSU)), (EU - 5, "cam")]
    elif j == GALBEN: o = [(-25, ("t", ROSU)), (30, ("t", ROSU)), (50, "cam"), (LASA1 - 4, "sus"), (LASA1 + 16, "pereche"), (130, "cam"), (146, "pereche"), (178, "cam"), (TREZ[j], "mana"), (HOPA + 5, ("t", 0)), (330, "cam"), (EU + 4, ("t", 0)), (384, "cam")]
    elif j == ROSU: o = [(-25, ("t", GALBEN)), (30, ("t", GALBEN)), (50, "cam"), (LASA1 - 2, ("t", GALBEN)), (100, ("t", ALBASTRU)), (152, "cam"), (LASA2, ("t", ALBASTRU)), (190, "cam"), (TREZ[j], "mana"), (HOPA + 6, "cam"), (EU + 3, ("t", 0)), (RAD + 6, "cam")]
    elif j == ALBASTRU: o = [(-25, "pereche"), (60, "cam"), (88, "pereche"), (ATINS2 + 22, ("t", ROSU)), (152, "cam"), (LASA2, ("t", ROSU)), (190, "cam"), (TREZ[j], "mana"), (HOPA + 4, ("t", 0)), (330, "cam"), (346, ("t", 0)), (366, "cam")]
    elif j == PORT: o = [(-25, "pereche"), (52, "pereche"), (60, "cam"), (LASA1, "pereche"), (150, "cam"), (160, "pereche"), (190, "cam"), (TREZ[j], "mana"), (HOPA + 5, ("t", ALBASTRU)), (336, "cam")]
    elif j == MOV: o = [(-25, "pereche"), (64, "cam"), (LASA1, "pereche"), (156, "cam"), (190, "pereche"), (200, "cam"), (TREZ[j], "mana"), (HOPA + 5, ("t", ROSU)), (336, "cam")]
    else: o = [(-25, "pereche"), (66, "cam"), (LASA1 + 4, ("t", GALBEN)), (104, "pereche"), (160, "cam"), (190, "pereche"), (212, "cam"), (TREZ[j], "mana"), (HOPA + 5, ("t", MOV)), (330, "cam"), (EU + 4, ("t", 0)), (384, "cam")]
    return tuple(o)


UITE = [uite(j) for j in range(7)]
CLIP = ((-12, 36, 66, 118, 148, 184, 326, 354), (54, 78, 162, 192, 322, 350), (56, 122, 150, 186, 334), (-8, 24, 70, 160, 188, 318, 342), (-16, 12, 44, 82, 130, 176, 328, 358), (6, 34, 96, 126, 180, 316, 348), (-10, 20, 52, 90, 142, 182, 324, 352))


def chip(j, t, q):
    """Fața corpului j la cadrul t."""
    t = roata(t); w = lid = hap = rnd = tilt = 0.0; op, sm, br = .32, 1.0, .5
    for c in CLIP[j]: lid = max(lid, float(np.clip(1.5 - abs(t - c - 2) / 1.4, 0, 1)))

    def pune(k, **v):
        nonlocal w, lid, hap, rnd, tilt, op, sm, br
        d = dict(w=w, lid=lid, hap=hap, rnd=rnd, tilt=tilt, op=op, sm=sm, br=br)
        for n, x in v.items(): d[n] = d[n] * (1 - k) + x * k
        w, lid, hap, rnd, tilt, op, sm, br = (d[n] for n in ("w", "lid", "hap", "rnd", "tilt", "op", "sm", "br"))
    st = stransi(j, t); H = SARI.get(j, ())
    if t < 200:  # săriturile dintre îmbrățișări: gura mare
        for a, b, _, _, h, _ in H: pune(bump(t, a - 1, b - 1, 3), op=.90 if h > .1 else .55, w=.35, lid=0, br=.9)
    for (a, b), x, y in (((ATINS1, LASA1), ROSU, GALBEN), ((ATINS2, LASA2), ROSU, ALBASTRU)):
        if j in (x, y) and st:
            pune(bump(t, a, a + 24, 3), hap=1, op=.45, lid=0, w=0, br=.75); pune(bump(t, a + 30 + (3 if j == x else 0), a + 46, 3), w=.8, rnd=.85, op=.42, br=1.0, lid=0); pune(bump(t, a + 52, b - 3, 4), op=.70, br=.7, sm=1)
    if j == 0:
        pune(bump(t, -26, 8, 4), w=.45, rnd=.6, op=.40, br=.9, lid=0); pune(bump(t, 26, 40, 4), w=.35, rnd=.7, op=.28, br=.9); pune(bump(t, 58, 80, 4), op=.8, br=.8); pune(bump(t, LASA1 + 2, LASA1 + 15, 3), w=.6, rnd=.8, op=.5, br=1.0, lid=0); pune(bump(t, LASA1 + 16, LASA1 + 24, 2), hap=1, op=.5, lid=0)
        pune(bump(t, ATINS2 - 6, ATINS2 + 2, 3), w=.4, op=.6); pune(bump(t, 132, 146, 4), w=.35, rnd=.7, op=.28, br=.9); pune(bump(t, 154, 176, 4), op=.8, br=.8); pune(bump(t, 188, 212, 4), op=.75, br=.9)
    if j == PORT: pune(bump(t, 52, 82, 4), op=.9, br=.95, w=.3); pune(bump(t, ATINS2 - 15, ATINS2 - 5, 2), w=1, rnd=.9, op=.6, br=1.1, lid=0)
    if j == MOV: pune(bump(t, 148, 178, 4), op=.9, br=.95, w=.3)
    if j == VERDE: pune(bump(t, LASA1 + 2, LASA1 + 16, 3), w=.5, rnd=.7, op=.5)
    if 186 < t < STRANS + 8 and j: pune(bump(t, 190, STRANS, 4), op=.85, br=.9, w=.2)
    if t >= STRANS - 4:
        g = max(bump(t, STRANS - 1, SCH1 + 4, 3), bump(t, STRANS2 - 1, SCH2 + 4, 3)); pune(g, hap=1, op=.55, lid=0, w=0, rnd=0, br=.7)
        if SCH1 - 2 <= t < 392:
            a = TREZ[j]; d = 1 - ne((t - a) / 2.5); pune(d, hap=0, lid=1, op=.10, w=0, br=.45); x = bump(t, a, HOPA + 13, 2.5); pune(x, w=.95, rnd=.75, op=.30, br=1.1, lid=0, tilt=.35); y = bump(t, HOPA + 13, EU + 2, 5); pune(y, op=.30, w=.25, br=.75)
            if j == ROSU: pune(bump(t, INTREB, EU - 3, 4), op=.55, w=.15, br=.95, sm=1); pune(bump(t, EU + 3, RAD + 1, 3), w=.9, rnd=.9, op=.35, br=1.1, lid=0)
            if j == 0: pune(bump(t, INTREB + 22, EU - 4, 4), op=.10, sm=.35, w=0, br=.30, tilt=-.45, lid=.18); pune(bump(t, EU - 2, RAD + 6, 3), op=.75, br=1.0, w=.3, lid=0)
            if j not in (0, ROSU): pune(bump(t, EU + 2, RAD + 2, 3), w=.6, rnd=.6, op=.45, br=1.0)
            pune(bump(t, RAD + 3 + .7 * j, 391, 3), hap=1 if j in (0, 1, 3, 5) else .0, op=.85, br=.8, lid=0, w=0, rnd=0)
    q.update(open=float(op), smile=float(np.clip(sm, 0, 1)), round=float(np.clip(rnd, 0, 1)), lid=float(np.clip(lid, 0, 1)), happy=float(np.clip(hap, 0, 1)), wide=float(np.clip(w * (1 - lid) * (1 - hap), 0, 1)), iris=1 - .14 * w, brow=float(np.clip(br, 0, 1.15)), tilt=tilt)


def brate(j, t, q):
    """Brațele scurte (0 = pe lângă corp, 1 = sus)."""
    t = roata(t); a = .36 + .06 * math.sin(t * .19 + 1.9 * j); L = R = a; fL = fR = .25
    if t < 200:
        for x, y, *_ in SARI.get(j, ()): k = bump(t, x - 1, y, 3); L += (.92 - L) * k; R += (.92 - R) * k; fL += (.55 - fL) * k; fR += (.55 - fR) * k
    b = {PORT: ((53, 82),), MOV: ((149, 178),)}.get(j, ()); w = math.sin(t * 1.05 + j)
    for x, y in b: k = bump(t, x, y, 4); L += (.92 + .10 * w - L) * k; R += (.92 - .10 * w - R) * k
    if j == GALBEN and LASA1 + 5 < t < 200: k = bump(t, LASA1 + 5, 110, 3); L += (.80 + .14 * w - L) * k; R += (.80 - .14 * w - R) * k  # își ține echilibrul pe capul lui Blup
    if t > 186 and j: k = bump(t, 192, STRANS - 3, 4); L += (.9 - L) * k; R += (.9 - R) * k
    if SCH1 <= t < 392:  # își privește mâna: „Hopa!”
        k = bump(t, TREZ[j], HOPA + 14, 3); s = 1 if j in (0, ALBASTRU, PORT, GALBEN) else -1; v = .74 + .07 * math.sin(t * .9)
        if s > 0: R += (v - R) * k; fR += (.9 - fR) * k
        else: L += (v - L) * k; fL += (.9 - fL) * k
        k = bump(t, RAD + 4, 392, 3); L += (.80 + .10 * w - L) * k; R += (.80 - .10 * w - R) * k
    if j == 0 and t < 208: L, R = .05 + .03 * w, .05 - .03 * w; fL = fR = .10  # Blup ține mâinile jos, să nu acopere fețele de lângă el
    q.update(armL=float(L), armR=float(R), fL=float(fL), fR=float(fR))


def mana_sus(j, t):
    """Mâinile lungi, care se văd printre vecini: (partea, locul în lume, cât e ridicată, încotro) sau None."""
    if j == ROSU and SCH1 < t < 392:  # cel mic, roz acum: își vede mâna, apoi face „eu, eu!” cu ea
        w = bump(t, INTREB + 17, EU - 6, 4); k = max(bump(t, TREZ[j], HOPA + 13, 4), w); a = math.sin((t - INTREB) * .80) * w; sus = np.array((-.46 - .05 * w + .08 * a, -1.72 - .04 * w, 1.46 + .06 * w - .03 * abs(a)))
        return -1, np.array((-.40, -1.42, .88)) * (1 - k) + sus * k, k, (-.10 + .50 * a, -.10, 1.0)
    if j == 0 and SCH1 < t < 392:  # Blup, albastru acum: își vede mâna; la „Eu!” o ridică sus de tot
        w = ne((t - EU + 2) / 4) * (1 - ne((t - RAD - 12) / 5)); return 1, np.array((1.03 + .09 * w, -.60 + .15 * w, 2.40 + .52 * w + .05 * math.sin(t * .9) * w)), max(bump(t, TREZ[0], HOPA + 13, 3), w), (.10, -.10, 1.0)
    return None


# ---------------------------------------------------------------- norul colorat și zăpada care sare
NUANTE = ((.50, .74, 1.0), (.98, .50, .74), (.66, .52, .98), (.52, .92, .66), (1.0, .84, .42), (1.0, .62, .30))  # pastel, nu alb: culorile se amestecă în nor; în mijloc albastru, nu roz
NOR = tuple((x, z, r, i, d) for i, (x, z, r, d) in enumerate(((0, 1.55, .92, 0), (-.86, 1.25, .84, .5), (.88, 1.35, .84, .4), (-.44, 2.25, .82, .7), (.50, 2.35, .82, .9), (0, .62, .80, .8), (-1.42, 1.85, .66, 1.3), (1.46, 1.90, .66, 1.4), (-.92, .42, .72, 1.2), (.96, .45, .72, 1.1), (0, 3.10, .78, 1.3), (-.72, 3.00, .60, 1.7), (.74, 3.08, .60, 1.8), (-1.62, .80, .60, 1.6), (1.64, .88, .60, 1.7), (.02, 3.72, .56, 2.0), (-1.50, .22, .50, 2.0), (1.52, .24, .50, 2.1))))


def nor(n, t):
    """Bucata n din nor: (locul, mărimea) sau None. Crește din mijloc, îi acoperă pe toți când se schimbă culorile, apoi se deschide în lături."""
    x, z, r, i, d = NOR[n]; t = roata(t)
    for a, sch in ((PUF1, SCH1), (PUF2 - FINAL, SCH2 - FINAL), (PUF2, SCH2)):
        u = t - a - .35 * d
        if u < 0 or t > a + 28: continue
        v = float(np.clip((t - sch - 1 - .5 * (2.0 - d)) / 13, 0, 1)); e = 1 - math.exp(-u / 1.7); k = r * (1 - math.exp(-u / 1.15)) * (.93 + .013 * min(u, 14)) * (1 - ne((v - .30) / .70)); o = 1 - (1 - v) ** 2.2
        if k < .02: continue
        dx, dz = x + (.35 if x == 0 and i % 2 else -.35 if x == 0 else 0), z - 1.55; m = math.hypot(dx, dz) + .25; return np.array((x * (.2 + .8 * e) + 3.3 * o * dx / m, -2.55 + .12 * math.sin(2.1 * n), 1.55 + (z - 1.55) * (.2 + .8 * e) + 2.6 * o * dz / m)), k
    return None


def vata(seed, n=21, nu=132, nv=88):
    """Un bulgăre de vată de zahăr (raza 1): un miez rotund cu gâlme mari și mici, bombate, cu cute adânci între ele, ca un nor de desen."""
    g = np.random.default_rng(seed); i = np.arange(n); z = 1 - 2 * (i + .5) / n; a = i * 2.39996 + g.uniform(0, 6) + g.uniform(-.18, .18, n); q = np.sqrt(1 - z * z); R = np.where(i % 3 == 1, g.uniform(.26, .31, n), g.uniform(.37, .44, n)); C = np.stack([q * np.cos(a), q * np.sin(a), z], 1) * (1.0 - R + g.uniform(-.05, .05, n))[:, None]
    th = np.linspace(0, 2 * math.pi, nu, endpoint=False); ph = np.linspace(.0, math.pi, nv); D_ = np.stack([np.sin(ph)[:, None] * np.cos(th)[None], np.sin(ph)[:, None] * np.sin(th)[None], np.repeat(np.cos(ph)[:, None], nu, 1)], -1).reshape(-1, 3)
    b = D_ @ C.T; h = b * b - (C ** 2).sum(1) + R ** 2; e = np.where(h > 0, b + np.sqrt(np.maximum(h, 0)), .30); e = np.concatenate([e, np.full((len(D_), 1), .66)], 1); rad = np.log(np.exp(46 * e).sum(1)) / 46
    return D_ * rad[:, None], [(i * nu + j, (i + 1) * nu + j, (i + 1) * nu + (j + 1) % nu, i * nu + (j + 1) % nu) for i in range(nv - 1) for j in range(nu)]


SALT = ((ATINS1 - 1, (0, -1.5), 9), (ATINS2 - 1, (.55, -1.5), 7), (208, (-1.1, -1.35), 5), (208, (1.1, -1.35), 5))


def _stropi():
    r = np.random.default_rng(12); o = []
    for t0, (x, y), n in SALT:
        for i in range(n): l = 1 if i % 2 else -1; o.append((t0, np.array((x + l * r.uniform(.45, .75), y + r.uniform(-.25, .30), .03)), np.array((l * r.uniform(1.0, 2.5), r.uniform(-.7, .8), r.uniform(1.4, 2.5))), r.uniform(.035, .075)))
    return tuple(o)


STROPI = _stropi()


def strop(d, t):
    t0, p, v, r = d; x = (roata(t) - t0) / 24
    if x < 0: return None
    q = p + v * x + np.array((0, 0, -9.0 * x * x / 2)); return None if q[2] < -.05 else (q, r * min(1.0, x * 14))


def movila_z(x, y):
    """Movila de zăpadă pe care stau Blup și cei din spate."""
    P = lambda cx, cy, a, b: 1 - ne_((np.hypot(x - cx, (y - cy) * 1.05) - a) / (b - a))  # noqa: E731
    H = [.58 * P(0, .42, .60, 1.18), .745 * P(-1.52, .17, .30, .90), .745 * P(1.52, .17, .30, .90), .585 * P(-1.70, .97, .46, 1.10), .585 * P(1.70, .97, .46, 1.10), .45 * P(0, 1.5, .8, 2.2)]; h = sum(np.exp(9 * a) - 1 for a in H); return np.log1p(h) / 9 - .035 + .012 * np.sin(3.1 * x + 1.7 * y) * np.sin(2.3 * y - x)


class Scene(Z.Scene):
    pune = T.Scene.pune

    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import blup as B
        import bpy
        import iarna as I
        import lume as L
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.I, s.bpy, s.M, s.V = B, L, I, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; s.r = I.construieste(sc, dens); L.setup(sc, w, h, spp, look); s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .22; jos = (0, 0, -60)
        s.b = B.Blup(c); s.toti = [s.b] + [B.Blup(c, f"mic{i}") for i in range(6)]
        for b in s.toti: doua_culori(b.mat)
        s.ai = [o for b in s.toti for o in (*b.parts.values(), *b.eyes)]; s.key = L.key(sc, c, s.ai, 520); s.key.data.size = 5.0; s.plin = L.key(sc, c, s.ai, 230); s.plin.data.size = 5.5; s.plin.data.color = (1.0, .84, .62)
        zap = I.zapada("zapada_b"); X, Y = np.meshgrid(np.linspace(-3.6, 3.6, 150), np.linspace(-1.0, 4.0, 110), indexing="ij"); V = np.stack([X, Y, movila_z(X, Y)], -1).reshape(-1, 3); nx, ny = X.shape; F_ = [(i * ny + k, (i + 1) * ny + k, (i + 1) * ny + k + 1, i * ny + k + 1) for i in range(nx - 1) for k in range(ny - 1)]; L.obj(c, "sol", L.mesh("movila", V, F_, zap, smooth=True))
        bob = L.ball_mesh("bobita", 1, zap, 14); s.st = [(L.obj(c, "strop", bob, jos), d) for d in STROPI]
        FORME = [vata(k) for k in range(4)]; s.nor = []
        for n, (_, _, _, i, _) in enumerate(NOR): m = I.zapada(f"nor_{i % 6}", NUANTE[i % 6], .16, 0); m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*NUANTE[i % 6], 1); o = L.obj(c, "nor", L.mesh(f"nor{n}", *FORME[n % 4], m, smooth=True), jos); o.visible_shadow = False; s.nor.append(o)
        for o in sc.objects:
            if o.name.split(".")[0] in ("sol", "deal", "munte"): o.visible_glossy = False
        cer_jos(sc, (.40, .44, .72)); s.r["fulg"].location = jos; s.r["curcubeu"][0].hide_render = True
        s.licar = [x for x in s.r["sclipici"]]

    def frame(s, f, balls=None, say=None, h=.02):
        L, r = s.L, s.r; t = float(f % FINAL); ta = roata(t); v = say.get(f % FINAL) if say else None; cm = cam(t); Q = [corp(j, t) for j in range(7)]; fata = [lume_din(q, np.array((0, -.95, 1.15))) for q in Q]; A = atingeri(Q)
        tin = dict(cam=np.array(cm[0]), sus=np.array((.6, -2.0, 5.0)), pereche=np.array((0, -2.0, .75)))
        for j, (b, q) in enumerate(zip(s.toti, Q)):
            chip(j, t, q); brate(j, t, q); l = 1 if j in (0, ALBASTRU, PORT, GALBEN) else -1; ms = mana_sus(j, ta); mana = ms[1] if ms else lume_din(q, np.array((l * 1.25, -1.35, 1.10))); q["lx"], q["lz"] = Z.privire(q, UITE[j], ta, lambda n: mana if n == "mana" else fata[n[1]] if isinstance(n, tuple) else tin[n]); p = s.poza_mica(q)
            if v and v[0] in (j, TOTI): vo, vw, vr, k = v[1]; p.open += (vo - p.open) * k; p.width += (vw - p.width) * k; p.round += (vr - p.round) * k; p.open, p.round = float(np.clip(p.open, 0, 1.6)), float(np.clip(p.round, 0, 1))
            post = [lipit(*x) for x in A[j]]; st = stransi(j, ta)
            if st: p.brate = (st[2], st[2])
            if st and not st[2]: p.brat = [imbratisare(s, q, p, st[0], st[1])]; p.brat_fata = False; p.lipire = .04
            if ta > 200: g = ne((ta - 205) / 5); li, lr = {0: (0, 0), MOV: (1, 0), ROSU: (0, 0), ALBASTRU: (0, 1), VERDE: (1, 0), PORT: (0, 1), GALBEN: (1, 1)}[j]; p.brate = (1 - g * (1 - li), 1 - g * (1 - lr)) if j else (.5 * (1 - g),) * 2
            elif j == 0: p.brate = (.5, .5)
            m = mana_sus(j, ta)
            if m and m[2] > .02: l, W, k, T_ = m; p.brat = [s.brat(l, W, q, p, k, 1.0, 1.6, T_)]; p.brat_fata = False; x = list(p.brate); x[0 if l < 0 else 1] = 0.0; p.brate = tuple(x)
            pe_cap = j == PORT and ta < ATINS2 - 13 or j == VERDE and ta < 199 or j == GALBEN and ta >= LASA1 + 15
            if pe_cap: post.append(T.lasat(.17))
            p.post = lant(*post); s.pune(b, f, lambda y, j=j: corp(j, y), p, h if j == 0 else max(h * 1.4, .028))
            c0, c1, fr, l = culori(j, t); N = b.mat.node_tree.nodes; N["CUL"].outputs[0].default_value = (*c0, 1); N["C1"].outputs[0].default_value = (*c1, 1); N["FRONT"].outputs[0].default_value = fr; lc = N["LOC"]; lc.inputs[0].default_value = 1.0 * l; lc.inputs[1].default_value = -.25; lc.inputs[2].default_value = .8
        for o, d in s.st:
            x = strop(d, t); o.hide_render = x is None
            if x is not None: s.misca(o, lambda y, d=d, x=x: (lambda a: dict(location=tuple(a[0]), scale=(a[1],) * 3))(strop(d, y) or x), f)
        for n, o in enumerate(s.nor):
            x = nor(n, t); o.hide_render = x is None
            if x is not None: o.location = tuple(x[0]); o.scale = (x[1],) * 3; o.rotation_euler = (0, .35 * math.sin(2.3 * n), 1.1 * n)
        s.I.sclipeste(r["sclipici"], t, FINAL); s.ascunde_licar()
        c = np.array((0, -.6, 1.2)); L.aim(s.key, tuple(c + np.array((-4.2, -7.0, 4.2))), tuple(c)); L.aim(s.plin, tuple(c + np.array((5.4, -6.6, .8))), tuple(c)); L.camera(s.sc, *cm, (0, -1.3, 1.2), 5.6)
        if s.blur:
            k = s.sc.camera; k.animation_data_clear()
            for d in (-.25, .25, 0): x = cam(t + d); L.aim(k, x[0], x[1]); [k.keyframe_insert(y, frame=f + d) for y in ("location", "rotation_euler")]
        s.sc.frame_set(f)

    def ascunde_licar(s):
        """Sclipirile de pe zăpadă nu trec niciodată peste personaje."""
        for x in s.licar:
            o = x[0] if isinstance(x, (tuple, list)) else x
            if abs(o.location.x) < 2.3 and o.location.y < 1.6: o.hide_render = True


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--dens", type=float, default=1.0); ap.add_argument("--clar", action="store_true"); ap.add_argument("--fin", type=float, default=.02); A_ = ap.parse_args()
    out = Path(A_.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A_.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A_.voci) / A_.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A_.w, A_.h, A_.spp, A_.dens, blur=not A_.clar)
    for f in frames(A_.cadre):
        p = out / f"{A_.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A_.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A_.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
