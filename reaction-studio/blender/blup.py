"""Blup în Blender (Cycles): jeleu modelat din cod, ca în poza de profil (cupolă lată, ochi mari cu pleoape, sprâncene,
gură adevărată cu dinți și limbă, două mânuțe). Corpul e o suprafață implicită (SDF) refăcută la fiecare cadru, deci
gura e o scobitură reală, mâinile se lipesc moale de corp, iar jeleul se turtește, se întinde și tremură."""
from __future__ import annotations

import math

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.sparse import coo_matrix
from skimage.measure import marching_cubes

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:  # fizica și planul cadrelor merg și fără Blender
    bpy = Matrix = Vector = None

F = np.float32
H = 1.95  # înălțimea corpului în repaus
PROF = np.array([(0, 0), (.62, 0), (.88, .055), (1.02, .22), (1.075, .50), (1.065, .80), (1.0, 1.12), (.87, 1.42), (.65, 1.69), (.35, 1.885), (0, 1.95)], F)
YK = .93  # adâncimea față de lățime

PAL = {"roz": (1.0, .085, .25), "rosu": (.90, .012, .018), "galben": (1.0, .62, .008), "albastru": (.002, .15, .74),
       "verde": (.05, .62, .07), "mov": (.36, .06, .85), "portocaliu": (1.0, .22, .01)}


def smooth_poly(p, n=14):
    """Catmull-Rom prin punctele profilului (jumătatea din dreapta), oglindit la capete ca vârful să fie rotund."""
    q = np.vstack([[-p[1, 0], p[1, 1]], p, [-p[-2, 0], p[-2, 1]]]); out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    out.append(q[-2]); return np.array(out, F)


def _table(prof=PROF):
    """Distanța cu semn în planul (rază, înălțime), pe o grilă fină."""
    p = smooth_poly(prof); full = np.vstack([p, p[::-1][1:-1] * [-1, 1]])
    r = np.arange(0, 1.9, .02, dtype=F); z = np.arange(-.5, 2.6, .02, dtype=F)
    R, Z = np.meshgrid(r, z, indexing="ij"); P = np.stack([R, Z], -1).reshape(-1, 2); a = full; b = np.roll(full, -1, 0)
    best = np.full(len(P), 1e9, F); ins = np.zeros(len(P), bool)
    for i in range(len(a)):
        e = b[i] - a[i]; L = (e * e).sum()
        if L < 1e-12: continue
        w = P - a[i]; t = np.clip((w @ e) / L, 0, 1)[:, None]; best = np.minimum(best, ((w - e * t) ** 2).sum(1))
        c = (a[i, 1] > P[:, 1]) != (b[i, 1] > P[:, 1])
        if c.any():
            xs = (b[i, 0] - a[i, 0]) * (P[:, 1] - a[i, 1]) / (b[i, 1] - a[i, 1] + 1e-12) + a[i, 0]; ins ^= c & (P[:, 0] < xs)
    d = np.sqrt(best); d[ins] *= -1
    return d.reshape(R.shape).astype(F)


TAB = _table()
ALT = 0.0  # cât de mult e corpul altă siluetă decât a lui (vezi „silueta”)


def silueta(prof=None, k=1.0):
    """Schimbă silueta corpului cu totul (Blup-bol): „prof” are tot atâtea puncte ca PROF, k = cât din drum. Fața rămâne la locul
    ei și se așază pe noua siluetă, nedeformată. Fără argumente: iar el. După ea, ochii se reașază cu Blup.aseaza_ochii()."""
    global TAB, ALT
    k = 0.0 if prof is None else float(k)
    if k != ALT or k: TAB = _table(PROF + (np.asarray(prof, F) - PROF) * k) if k else _table()
    ALT = k


# —— corpul ca o formă geometrică, văzută din față („Zidul cu forme”): contur în planul (x, z), grosime, muchii moi ——
FORMA, KF = None, 0.0  # forma și cât din drumul până la ea (vezi „forma”)
_FORME: dict = {}


def _miez(nume):
    """Miezul unei forme: conturul (x, z) și cât se umflă în jurul lui (raza colțurilor)."""
    if nume == "patrat": return np.array([(-.70, .28), (.70, .28), (.70, 1.68), (-.70, 1.68)]), .28
    if nume == "triunghi": return np.array([(-1.13, .30), (1.13, .30), (0, 2.28)]), .30
    if nume == "cerc": t = np.linspace(0, 2 * math.pi, 120, endpoint=False); return np.stack([.70 * np.cos(t), 1.0 + .70 * np.sin(t)], 1), .30
    if nume == "romb": return np.array([(0, .25), (.93, 1.34), (0, 2.43), (-.93, 1.34)]), .20  # mai înalt decât lat, ca să nu pară un pătrat întors
    if nume == "oval": t = np.linspace(0, 2 * math.pi, 160, endpoint=False); return np.stack([1.40 * np.cos(t), .97 + .87 * np.sin(t)], 1), .06
    if nume == "dreptunghi": return np.array([(-1.26, .28), (1.26, .28), (1.26, 1.70), (-1.26, 1.70)]), .24
    if nume != "inima": raise ValueError(nume)
    C, T, R = np.array([.60, 1.42]), np.array([0, .27]), .42; d = T - C; l = np.linalg.norm(d); a = math.atan2(d[1], d[0]) + math.acos(R / l)  # doi lobi și laturi drepte până la vârf: vârful rămâne plin
    q = [T] + [C + R * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(a, math.pi - math.acos(min(1.0, 0.0)) + .55, 40)]; dr = np.array(q); return np.vstack([dr, [[0, 1.42]], (dr * [-1, 1])[:0:-1]]), .22


def contur(nume, plus=0.0, n=160):
    """Conturul (x, z) al formei mărite cu `plus` (gaura din zid), n puncte la distanțe egale, în sens trigonometric."""
    from skimage.measure import find_contours
    if nume not in _FORME: _FORME[nume] = _tabel2(*_miez(nume))
    q = max(find_contours(_FORME[nume], plus), key=len) * .02 + np.array([-2.0, -.6]); q = q[:-1]; q = q if ((np.roll(q[:, 0], -1) - q[:, 0]) * (np.roll(q[:, 1], -1) + q[:, 1])).sum() < 0 else q[::-1]
    c = np.vstack([q, q[:1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; u = np.linspace(0, l[-1], n, endpoint=False); return np.stack([np.interp(u, l, c[:, k]) for k in (0, 1)], 1)


def _tabel2(P, r):
    """Distanța cu semn până la un contur închis umflat cu r, pe o grilă fină (x de la −2 la 2, z de la −0,6 la 3,1)."""
    x = np.arange(-2.0, 2.0, .02, dtype=F); z = np.arange(-.6, 3.1, .02, dtype=F); X, Z = np.meshgrid(x, z, indexing="ij"); Q = np.stack([X, Z], -1).reshape(-1, 2); a = np.asarray(P, F); b = np.roll(a, -1, 0)
    best = np.full(len(Q), 1e9, F); ins = np.zeros(len(Q), bool)
    for i in range(len(a)):
        e = b[i] - a[i]; l = float((e * e).sum())
        if l < 1e-12: continue
        w = Q - a[i]; t = np.clip((w @ e) / l, 0, 1)[:, None]; best = np.minimum(best, ((w - e * t) ** 2).sum(1)); c = (a[i, 1] > Q[:, 1]) != (b[i, 1] > Q[:, 1])
        if c.any(): ins ^= c & (Q[:, 0] < (b[i, 0] - a[i, 0]) * (Q[:, 1] - a[i, 1]) / (b[i, 1] - a[i, 1] + 1e-12) + a[i, 0])
    d = np.sqrt(best); d[ins] *= -1; return (d.reshape(X.shape) - r).astype(F)


def forma(nume=None, k=1.0):
    """Corpul devine o formă (pătrat, triunghi, inimă, romb, oval, dreptunghi), k = cât din drum. Fața rămâne la locul ei, pe partea plată din față. Fără
    argumente: iar el. După ea, ochii se reașază cu Blup.aseaza_ochii(). Brațele se trag înăuntru cu Pose.brate."""
    global FORMA, KF
    FORMA, KF = (nume, float(np.clip(k, 0, 1))) if nume else (None, 0.0)
    if nume and nume not in _FORME: _FORME[nume] = _tabel2(*_miez(nume))


def sd_forma(x, y, z, gros=.62, r=.30):
    d2 = map_coordinates(_FORME[FORMA], [(np.ravel(x) + 2.0) / .02, (np.ravel(z) + .6) / .02], order=1, mode="nearest").reshape(np.shape(x)); d2 = d2 + np.maximum(np.abs(x) - 1.98, 0)
    a = d2 + r; b = np.abs(y) - (gros - r) - .13 * np.sqrt(np.clip(-d2 / .9, 0, 1))  # fața puțin bombată, ca o pernă
    return (np.minimum(np.maximum(a, b), 0) + np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) - r).astype(F)


def sd_body(x, y, z):
    r = np.sqrt(x * x + (y / YK) ** 2)
    d = map_coordinates(TAB, [np.ravel(r) / .02, (np.ravel(z) + .5) / .02], order=1, mode="nearest").reshape(np.shape(r)).astype(F)
    return (1 - KF) * d + KF * sd_forma(x, y, z) if KF else d


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k): return -smin(-a, -b, k)


def sd_ell(x, y, z, r):
    k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def sd_caps(x, y, z, a, b, ra, rb):
    a = np.asarray(a, F); b = np.asarray(b, F); e = b - a; L = float(e @ e)
    t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1] + (z - a[2]) * e[2]) / L, 0, 1)
    return np.sqrt((x - a[0] - e[0] * t) ** 2 + (y - a[1] - e[1] * t) ** 2 + (z - a[2] - e[2] * t) ** 2) - (ra + (rb - ra) * t)


def front(x, z):
    """Punctul de pe fața corpului (spre −Y) la lățimea x și înălțimea z, cu normala."""
    lo, hi = 0.0, 1.3
    if ALT or KF:  # o siluetă scobită (bolul) se caută dinspre cameră, nu din mijloc
        hi = 1.5
        while hi > .06 and float(sd_body(np.array([x], F), np.array([.03 - hi], F), np.array([z], F))[0]) > 0: hi -= .03
        lo = hi - .03
    for _ in range(26):
        m = (lo + hi) / 2
        if float(sd_body(np.array([x], F), np.array([-m], F), np.array([z], F))[0]) < 0: lo = m
        else: hi = m
    p = np.array([x, -lo, z], F); e = .02
    g = [float(sd_body(*[np.array([p[j] + (e if j == i else 0)], F) for j in range(3)])[0] - sd_body(*[np.array([p[j] - (e if j == i else 0)], F) for j in range(3)])[0]) for i in range(3)]
    n = np.array(g, F); return p, n / np.linalg.norm(n)


EYE = dict(x=.315, z=1.245, r=(.255, .20, .30))
MOUTH_Z = .80


class Pose:
    """Tot ce se poate anima. Unghiurile sunt în radiani; „look” e direcția privirii (dreapta, sus)."""
    def __init__(s, **k):
        s.open = .55; s.width = 1.0; s.smile = 1.0; s.round = 0.0  # gura: deschisă, lățime, colțuri ridicate, „o”
        s.lid = 0.0; s.lidlow = 0.0; s.happy = 0.0; s.look = (0.0, 0.0); s.pupil = 1.0  # pleoape: 0 = deschis, 1 = închis
        s.lidjos = 0.0  # 1 = pleoapa coboară până jos de tot: pe ea încape un ochi pictat întreg (clipit.py)
        s.lidL = None; s.lidR = None  # fiecare ochi cu pleoapa lui (somnoros); sub 0 = ținută larg deschisă. None = ca „lid”
        s.brow = 0.0; s.tilt = 0.0; s.blush = 1.0
        s.armL = .25; s.armR = .25; s.armF = (0.0, 0.0)  # 0 = jos pe lângă corp, 1 = sus; armF = spre față
        s.sz = 1.0; s.bend = (0.0, 0.0); s.wob = 0.0; s.wph = 0.0; s.bulge = 0.0; s.air = 0.0  # air: în aer, baza se rotunjește ca o picătură
        s.cheek = 0.0; s.lump = None  # obrajii umflați (gura plină); înghițitura care coboară: (înălțime, rază)
        s.gat = 0.0  # se lungește ca un gât: burta devine coloană, capul rămâne întreg
        s.brat = None  # un braț lung cât trebuie: (partea, puncte pe corpul în repaus, raze, degete) sau o listă; îl înlocuiește pe cel scurt
        s.brat_fata = False  # True: brațul lung trece prin fața gurii („Șșșt!”, mâna la nas) și nu mai e tăiat de ea
        s.iris = 1.0  # mărimea irisului: sub 1 = ochi holbați
        s.lipire = None  # cât de moale se topește brațul lung în corp, departe de umăr (None = la fel peste tot): mic = degetele se văd clar pe față
        s.post = None  # încă o deformare, după toate: funcție(puncte) → puncte (corpul strâns într-o cutie, turtit de un perete)
        s.fata = (1.0, 1.0, 1.0)  # cât se vede din față: (ochiul stâng, ochiul drept, gura). 0 = neted, ca un fruct; 1 = întreagă
        s.spr = 1.0  # sprâncenele: 0 = ascunse (sub lână, sub căciulă)
        s.plus = ()  # forme topite în corp înainte de ochi și gură (urechi, coadă): (funcție(X, Y, Z) → distanță, cât de moale)
        s.dupa = ()  # la fel, dar după ce s-a săpat gura (trompa care trece prin fața ei)
        s.loc = None  # cât spațiu în plus cer formele astea: ((x0, x1), (y0, y1), (z0, z1))
        s.gura_o = (1.0, 1.0, 0.0)  # gura rotundă: de câte ori mai lată, mai înaltă și cu cât mai jos (un „MUUU!” uriaș crește în jos, nu peste nas)
        s.obr = (0.0, 1.0)  # obrajii ieșiți de lângă gură: cu cât mai sus (minus: mai jos) și cât de mari (hainele cu față îi au mai mici)
        s.brate = 1.0  # brațele scurte: 0 = trase înăuntru (corpul e o formă geometrică); (stâng, drept) = fiecare cu cât iese
        s.__dict__.update(k)


def buze(x, p: Pose):
    """Marginea de sus și cea de jos a gurii. Zâmbet: sus aproape drept, jos rotund; supărat (smile < 0): invers, ca o boltă."""
    u = x / (.285 * p.width); zc = MOUTH_Z + .07; dep = .055 + .30 * max(p.open, .035); arc = np.sqrt(np.clip(1 - u * u, 0, 1)); top = zc + .055 * p.smile * u * u; bot = top - dep * arc
    if p.smile < -.15: k = min(1.0, (-p.smile - .15) / .65); k = k * k * (3 - 2 * k); A = max(dep, .125); b0 = zc - .03 - .80 * A; top = top * (1 - k) + (b0 + A * arc) * k; bot = bot * (1 - k) + (b0 + (A - .86 * dep) * arc) * k
    return top, bot


def gura_o(p: Pose):
    """Gura rotundă: raza pe lățime, raza pe înălțime și înălțimea mijlocului ei."""
    o = max(p.open, .035); kx, kz, jos = p.gura_o; return (.10 + .07 * o) * kx, (.10 + .13 * o) * kz, MOUTH_Z - .02 - jos


def mouth2d(x, z, p: Pose):
    """Distanța (aprox.) la conturul gurii, în planul feței: zâmbet deschis, gură supărată sau „o”."""
    w = .285 * p.width; top, bot = buze(x, p)
    m = np.maximum(z - top, (bot - z) * .75); m = np.maximum(m, (np.abs(x) - w) * .9)
    if p.round > 0:
        rx, rz, zc = gura_o(p); k = np.sqrt((x / rx) ** 2 + ((z - zc) / rz) ** 2); e = (k - 1) * min(rx, rz)
        m = m * (1 - p.round) + e * p.round
    return m.astype(F)


def gura2d(x, z, p: Pose):
    """Gura, crescută din mijlocul ei cât spune „fata”. La 0 nu mai e nimic de scobit."""
    e = p.fata[2]
    if e == 1: return mouth2d(x, z, p)
    if e < .02: return np.full(np.shape(x), 9.0, F)
    return mouth2d(x / e, MOUTH_Z - .03 + (z - MOUTH_Z + .03) / e, p) * F(e)


def arm_pts(side, lift, fwd):
    """Umărul și mâna: lift 0 = atârnă pe lângă corp, 1 = sus, bucuros."""
    a = math.radians(-62 + 128 * lift); L = .56; sh = np.array([side * .93, -.04, .74 + .10 * lift])
    hand = sh + np.array([side * math.cos(a) * L, -.10 - .42 * fwd, math.sin(a) * L])
    return sh, hand


def sd_brat(X, Y, Z, P, r, degete=()):
    """Un braț lung: lanț de capsule pe drumul P, cu raza r[i]; degetele = capsule (de la, la, raza, raza) topite în palmă."""
    P, r = np.asarray(P, F), np.asarray(r, F); e = np.full(X.shape, 9.0, F)
    for i in range(len(P) - 1): e = np.minimum(e, sd_caps(X, Y, Z, P[i], P[i + 1], r[i], r[i + 1]))
    if len(degete):
        g = np.full(X.shape, 9.0, F)
        for a, b, ra, rb in degete: g = np.minimum(g, sd_caps(X, Y, Z, np.asarray(a, F), np.asarray(b, F), ra, rb))
        e = smin(e, g, .05)
    return e


def polygonise(d, org, h, it=3):
    """Suprafața din volum, netezită puțin (Taubin), ca buzele și marginea ochilor să nu aibă zimți."""
    v, f, _, _ = marching_cubes(d, 0.0, allow_degenerate=False); n = len(v); e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = coo_matrix((np.ones(len(e), F), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr(); A = A + A.T; dg = 1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)
    for _ in range(it):
        for k in (.60, -.62): v = v + k * ((A @ v) * dg[:, None] - v)
    return (v * h + org).astype(F), f[:, ::-1].astype(np.int32)


def build_body(p: Pose, h=.02):
    lim = [(-1.76, 1.76), (-1.35, 1.12 if not ALT else 1.35), (-.08, 2.16 if not KF else 2.80)]  # până la 1,76: brațul întins drept în lateral nu se mai taie
    lungi = [] if not p.brat else (p.brat if isinstance(p.brat, list) else [p.brat])
    for w in lungi: q = np.asarray(w[1], F); lim = [(min(a, float(q[:, k].min()) - .45), max(b, float(q[:, k].max()) + .45)) for k, (a, b) in enumerate(lim)]  # loc și pentru brațul lung
    if p.loc: lim = [(min(a, c), max(b, d)) for (a, b), (c, d) in zip(lim, p.loc)]
    ax = [np.arange(a, b, h, dtype=F) for a, b in lim]
    X, Y, Z = np.meshgrid(*ax, indexing="ij", sparse=False)
    d = sd_body(X, Y, Z)
    # obrajii: două umflături moi, mai mari când zâmbește
    adanc = float(front(.5, .93)[0][1]) + .853 if KF else 0.0  # pe o formă plată, obrajii și gura stau mai în spate, odată cu fața
    for s in (-1, 1):
        if p.fata[2] < .02 or p.obr[1] < .05: continue
        c = p.cheek; d = smin(d, sd_ell(X - s * (.50 + .10 * c), Y + .70 - adanc, Z - (.93 + p.obr[0] - .10 * c), tuple(q * p.fata[2] * p.obr[1] for q in (.24 + .10 * c, .22 + .14 * c, .17 + .02 * p.smile + .13 * c))), .16)
    if p.lump: d = smin(d, sd_ell(X, Y + .84, Z - p.lump[0], (p.lump[1] * 1.15, p.lump[1] * .95, p.lump[1])), .22)
    for s, l, ff in ((-1, p.armL, p.armF[0]), (1, p.armR, p.armF[1])):
        lung = next((w for w in lungi if w[0] == s), None)
        if lung and p.brat_fata: continue
        if lung:  # lanț de capsule topite una în alta; se calculează doar în jurul lui
            P = np.asarray(lung[1], F); i0 = [int(np.clip((P[:, k].min() - .55 - ax[k][0]) / h, 0, len(ax[k]) - 2)) for k in range(3)]; i1 = [int(np.clip((P[:, k].max() + .55 - ax[k][0]) / h, 2, len(ax[k]))) for k in range(3)]; q = tuple(slice(a, b) for a, b in zip(i0, i1)); k = .13 if p.lipire is None else p.lipire + (.13 - p.lipire) * np.clip(1 - (np.sqrt((X[q] - P[0, 0]) ** 2 + (Y[q] - P[0, 1]) ** 2 + (Z[q] - P[0, 2]) ** 2) - .30) / .25, 0, 1); d[q] = smin(d[q], sd_brat(X[q], Y[q], Z[q], *lung[1:]), k); continue
        e = p.brate[(s + 1) // 2] if isinstance(p.brate, (tuple, list)) else p.brate  # un singur număr = amândouă brațele
        if e < .06: continue
        a, b = arm_pts(s, l, ff); a = a * np.array([.55 + .45 * e, 1, 1]); d = smin(d, sd_caps(X, Y, Z, a, a + (b - a) * e, .125 * (.4 + .6 * e), .175 * (.4 + .6 * e)), .13)
    for g, k in p.plus: d = smin(d, g(X, Y, Z), k)
    for s, e in zip((-1, 1), p.fata):  # orbitele, ca ochii să stea în jeleu
        if e < .02: continue
        q, n = front(s * EYE["x"], EYE["z"]); r = [v * 1.10 * e for v in EYE["r"]]
        d = smax(d, -sd_ell(X - q[0], Y - (q[1] + .10 * e), Z - q[2], r), .05 * max(e, .2))
    m = gura2d(X, Z, p); base = d
    carve = np.maximum(np.maximum(m, -base - .24), Y + .30)
    d = smax(base, -carve, .028)
    for w in lungi if p.brat_fata else ():  # brațul care trece prin fața gurii: se adaugă după ce s-a săpat gura, altfel îl taie și pe el
        P = np.asarray(w[1], F); q = tuple(slice(int(np.clip((P[:, k].min() - .75 - ax[k][0]) / h, 0, len(ax[k]) - 2)), int(np.clip((P[:, k].max() + .75 - ax[k][0]) / h, 2, len(ax[k])))) for k in range(3)); k = .13 if p.lipire is None else p.lipire + (.13 - p.lipire) * np.clip(1 - (np.sqrt((X[q] - P[0, 0]) ** 2 + (Y[q] - P[0, 1]) ** 2 + (Z[q] - P[0, 2]) ** 2) - .30) / .25, 0, 1); d[q] = smin(d[q], sd_brat(X[q], Y[q], Z[q], *w[1:]), k)
    for g, k in p.dupa: d = smin(d, g(X, Y, Z), k)
    v, f = polygonise(d, np.array([a[0] for a in ax], F), h)
    mm = np.where(v[:, 1] < -.30, gura2d(v[:, 0], v[:, 2], p), 1.0)
    pe_brat = np.zeros(len(v), bool)
    for w in lungi if p.brat_fata else (): pe_brat |= sd_brat(v[:, 0], v[:, 1], v[:, 2], *w[1:]) < .012
    for g, _ in p.dupa: pe_brat |= g(v[:, 0], v[:, 1], v[:, 2]) < .012
    mm = np.where(pe_brat, 1.0, mm)  # pe mână nu se desenează gura
    inside = sd_body(v[:, 0], v[:, 1], v[:, 2])
    # pereții gurii: după adâncime, nu după conturul văzut din față. Altfel, la capul întors, peretele rămâne de culoarea pielii și se rupe zimțat
    per = (v[:, 1] < -.30) & (mm < .03) & (inside < 0) & ~pe_brat; mm = np.where(per, np.minimum(mm, .006 - .022 * np.clip((-inside - .030) / .035, 0, 1)), mm)
    bl = sum(np.exp(-(((v[:, 0] - s * .60) / .17) ** 2 + ((v[:, 2] - .93) / .115) ** 2)) for s in (-1, 1)) * (v[:, 1] < 0) * ~pe_brat
    return v, f, mm.astype(F), (bl * p.blush).astype(F), inside.astype(F)


def build_teeth(p: Pose, h=.012):
    dy = float(front(0, MOUTH_Z)[0][1]) + .99 if KF else 0.0
    ax = [np.arange(a, b, h, dtype=F) for a, b in (((-.36, .36), (-1.12 + dy, -.55 + dy), (MOUTH_Z - .42, MOUTH_Z + .25)) if p.gura_o == (1.0, 1.0, 0.0) else ((-.52, .52), (-1.16 + dy, -.50 + dy), (MOUTH_Z - .72, MOUTH_Z + .25)))]; X, Y, Z = np.meshgrid(*ax, indexing="ij")
    b = sd_body(X, Y, Z); m = mouth2d(X, Z, p); org = np.array([a[0] for a in ax], F); out = []; are = p.fata[2] > .7
    top = buze(X, p)[0]
    if are and p.open > .22 and p.round < .5:  # dinții de sus: o bandă albă rotunjită
        t = smax(np.maximum(m + .012, (top - .075) - Z), np.maximum(b + .035, -(b + .10)), .025); out.append(("dinti", t))
    else: out.append(("dinti", None))
    if are and p.open > .16:
        w = .285 * p.width; zb = float(buze(np.zeros(1, F), p)[1][0])
        if p.round > .5: _, rz, zc = gura_o(p); zb = zc - rz
        t = smax(sd_ell(X, Y + .80 - dy, Z - (zb + .01), (w * .66 * p.gura_o[0], .20, (.10 + .05 * p.open) * p.gura_o[1])), np.maximum(m + .010, b + .055), .02); out.append(("limba", t))
    else: out.append(("limba", None))
    res = {}
    for n, t in out:
        res[n] = polygonise(t, org, h) if t is not None and t.min() < 0 < t.max() else (np.zeros((0, 3), F), np.zeros((0, 3), np.int32))
    return res


def deform(v, p: Pose):
    """Turtit/întins cu volum păstrat, aplecat, tremurat. Lucrează pe orice puncte din spațiul corpului."""
    v = np.array(v, dtype=np.float64); z = v[:, 2] / H; k = 1 / math.sqrt(max(p.sz, .05))
    k = k * (1 + p.bulge * np.sin(np.clip(z, 0, 1) * math.pi))
    if p.air:
        q0 = np.clip(1 - z / .42, 0, 1) ** 2; rr = (v[:, 0] ** 2 + v[:, 1] ** 2) / 1.1; k = k * (1 - .20 * p.air * q0); v[:, 2] -= p.air * .26 * q0 * np.clip(1 - rr, 0, 1)
    x = v[:, 0] * k; y = v[:, 1] * k; zz = v[:, 2] * p.sz; q = np.clip(z, 0, 1.3) ** 1.6
    if p.gat:
        u = np.clip((v[:, 2] - .05) / .38, 0, 1); u = u * u * (3 - 2 * u); b = np.clip(np.minimum(u, 1 - u) / .30, 0, 1); w = 1 - .32 * min(1.0, p.gat / .9) * b * b * (3 - 2 * b); x = x * w; y = y * w; zz = zz + p.gat * u
    x = x + p.bend[0] * q + p.wob * np.sin(p.wph + z * 5.0) * np.clip(z, 0, 1); y = y + p.bend[1] * q; v = np.stack([x, y, zz], 1)
    return p.post(v) if p.post else v


def set_mesh(me, v, f, attrs=None, normals=None):
    me.clear_geometry(); n, m = len(v), len(f)
    if n == 0: return
    f = np.asarray(f, np.int32); assert f.ndim == 2 and f.shape[1] == 3, "set_mesh primește triunghiuri: un patrulater se sparge și jumătate din formă lipsește (docs/GRESELI.md, 2.54)"
    assert not len(f) or (f.max() < n and f.min() >= 0), f"{me.name}: o față folosește un punct care nu există (docs/GRESELI.md, 3.17)"
    me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(v, F).ravel()); me.loops.add(m * 3); me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(m); me.polygons.foreach_set("loop_start", np.arange(0, m * 3, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.shade_smooth()
    for k, a in (attrs or {}).items():
        if np.ndim(a) == 2: at = me.attributes.new(k, "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.asarray(a, F).ravel())
        else: at = me.attributes.new(k, "FLOAT", "POINT"); at.data.foreach_set("value", a)


def nodes(mat): mat.use_nodes = True; return mat.node_tree.nodes, mat.node_tree.links


def jelly(name="jeleu"):
    """Jeleu: lumină care intră în corp (subsurface), luciu de bomboană, marginile mai luminoase, gura și obrajii din
    atribute. Culoarea se schimbă din nodul „CUL”, curcubeul din „CURC”."""
    m = bpy.data.materials.new(name); N, L = nodes(m); b = N["Principled BSDF"]
    cul = N.new("ShaderNodeRGB"); cul.name = "CUL"; cul.outputs[0].default_value = (*PAL["roz"], 1)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35
    lum = N.new("ShaderNodeHueSaturation"); lum.inputs["Saturation"].default_value = .86; lum.inputs["Value"].default_value = 1.35
    # curcubeul: benzi moi pe înălțimea din repaus
    rz = N.new("ShaderNodeAttribute"); rz.attribute_name = "rz"; ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp; cr.interpolation = "EASE"
    cols = ["mov", "albastru", "verde", "galben", "portocaliu", "rosu"]; st = [(q, PAL[c] if c != "verde" else (.05, .80, .08)) for i, c in enumerate(cols) for q in (i / 6 + .035, (i + 1) / 6 - .035)]  # dungi clare, cu trecere scurtă
    while len(cr.elements) < len(st): cr.elements.new(.5)
    for i, (q, c) in enumerate(st): cr.elements[i].position = q; cr.elements[i].color = (*c, 1)
    curc = N.new("ShaderNodeValue"); curc.name = "CURC"; curc.outputs[0].default_value = 0
    mixr = N.new("ShaderNodeMix"); mixr.data_type = "RGBA"; L.new(rz.outputs["Fac"], ramp.inputs[0])
    # trecerea curcubeu → culoare curge de sus în jos, cu margine de lichid
    tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 2.2; no.inputs["Detail"].default_value = 0; L.new(tc.outputs["Object"], no.inputs["Vector"]); val = N.new("ShaderNodeMath"); val.operation = "MULTIPLY_ADD"; val.inputs[1].default_value = -.55; L.new(no.outputs["Fac"], val.inputs[0]); L.new(rz.outputs["Fac"], val.inputs[2])
    pr = N.new("ShaderNodeMath"); pr.operation = "MULTIPLY_ADD"; pr.inputs[1].default_value = 1.75; pr.inputs[2].default_value = -.65; L.new(curc.outputs[0], pr.inputs[0]); dif = N.new("ShaderNodeMath"); dif.operation = "SUBTRACT"; L.new(pr.outputs[0], dif.inputs[0]); L.new(val.outputs[0], dif.inputs[1])
    fm = N.new("ShaderNodeMapRange"); fm.interpolation_type = "SMOOTHSTEP"; fm.inputs["From Min"].default_value = -.03; fm.inputs["From Max"].default_value = .03; L.new(dif.outputs[0], fm.inputs["Value"]); L.new(fm.outputs[0], mixr.inputs[0])
    L.new(cul.outputs[0], mixr.inputs[6]); L.new(ramp.outputs[0], mixr.inputs[7])
    L.new(mixr.outputs[2], lum.inputs["Color"]); mf = N.new("ShaderNodeMix"); mf.data_type = "RGBA"; L.new(lw.outputs["Facing"], mf.inputs[0]); L.new(mixr.outputs[2], mf.inputs[6]); L.new(lum.outputs[0], mf.inputs[7])
    ob = N.new("ShaderNodeAttribute"); ob.attribute_name = "obraz"; mb = N.new("ShaderNodeMix"); mb.data_type = "RGBA"; mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = .42; mul.name = "OBR"
    L.new(ob.outputs["Fac"], mul.inputs[0]); L.new(mul.outputs[0], mb.inputs[0]); L.new(mf.outputs[2], mb.inputs[6]); mb.inputs[7].default_value = (1.0, .10, .17, 1)
    gu = N.new("ShaderNodeAttribute"); gu.attribute_name = "gura"; mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = .004; mr.inputs["From Max"].default_value = -.012; L.new(gu.outputs["Fac"], mr.inputs["Value"])
    mg = N.new("ShaderNodeMix"); mg.data_type = "RGBA"; L.new(mr.outputs[0], mg.inputs[0]); L.new(mb.outputs[2], mg.inputs[6]); mg.inputs[7].default_value = (.055, .004, .014, 1)
    L.new(mg.outputs[2], b.inputs["Base Color"])
    # puțină lumină proprie, în culoarea lui: umbra de pe jeleu rămâne roz, nu gri-albăstruie (și obrajii nu se întunecă)
    L.new(mg.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .17
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L.new(mr.outputs[0], inv.inputs[1])
    sss = N.new("ShaderNodeMath"); sss.operation = "MULTIPLY"; sss.inputs[1].default_value = .55; L.new(inv.outputs[0], sss.inputs[0]); L.new(sss.outputs[0], b.inputs["Subsurface Weight"])
    b.inputs["Subsurface Radius"].default_value = (1, .35, .40); b.inputs["Subsurface Scale"].default_value = .12; b.subsurface_method = "BURLEY"
    b.inputs["Roughness"].default_value = .28; b.inputs["Coat Weight"].default_value = .75; b.inputs["Coat Roughness"].default_value = .10; b.inputs["Specular IOR Level"].default_value = .4
    return m


def simple(name, col, rough=.4, coat=0.0, sss=0.0, scale=.05, emit=0.0):
    m = bpy.data.materials.new(name); N, _ = nodes(m); b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .05; b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Scale"].default_value = scale
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m


def eye_mat():
    """Ochiul: alb, iris prună cu lumină jos, pupilă mare, două luminițe fixe; „PRIV” rotește privirea."""
    m = bpy.data.materials.new("ochi"); N, L = nodes(m); b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeVectorMath"); nz.operation = "NORMALIZE"; L.new(tc.outputs["Object"], nz.inputs[0])
    pr = N.new("ShaderNodeCombineXYZ"); pr.name = "PRIV"; pr.inputs[1].default_value = -1; pn = N.new("ShaderNodeVectorMath"); pn.operation = "NORMALIZE"; L.new(pr.outputs[0], pn.inputs[0])

    def ang(v):
        d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; L.new(nz.outputs[0], d.inputs[0])
        if hasattr(v, "node"): L.new(v, d.inputs[1])
        else: d.inputs[1].default_value = Vector(v).normalized()
        a = N.new("ShaderNodeMath"); a.operation = "ARCCOSINE"; L.new(d.outputs["Value"], a.inputs[0]); return a.outputs[0]

    def step(a, r, s=.018):
        q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Min"].default_value = r + s; q.inputs["From Max"].default_value = r - s; L.new(a, q.inputs["Value"]); return q

    def mix(f, a, c):
        q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; L.new(f, q.inputs[0])
        for s, i in ((a, 6), (c, 7)):
            if hasattr(s, "node"): L.new(s, q.inputs[i])
            else: q.inputs[i].default_value = (*s, 1)
        return q.outputs[2]
    a = ang(pn.outputs[0]); sep = N.new("ShaderNodeSeparateXYZ"); L.new(nz.outputs[0], sep.inputs[0])
    gr = N.new("ShaderNodeMapRange"); gr.inputs["From Min"].default_value = .45; gr.inputs["From Max"].default_value = -.62; L.new(sep.outputs["Z"], gr.inputs["Value"])
    iris = mix(gr.outputs[0], (.060, .008, .030), (.80, .16, .22)); ring = step(a, .70, .05); ring.name = "INEL"; iris2 = mix(ring.outputs[0], (.022, .003, .012), iris)
    pup = step(a, .47, .035); pup.name = "PUP"; c = mix(pup.outputs[0], iris2, (.004, .001, .003)); irm = step(a, .80); irm.name = "IRI"; c = mix(irm.outputs[0], (.93, .94, .97), c)
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .22; b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .02
    g1 = step(ang((-.40, -1, .50)), .235, .02); g2 = step(ang((.36, -1, -.36)), .105, .018); ad = N.new("ShaderNodeMath"); ad.operation = "MAXIMUM"; L.new(g1.outputs[0], ad.inputs[0]); L.new(g2.outputs[0], ad.inputs[1])
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1); es = N.new("ShaderNodeMath"); es.operation = "MULTIPLY"; es.inputs[1].default_value = 1.25; L.new(ad.outputs[0], es.inputs[0]); L.new(es.outputs[0], b.inputs["Emission Strength"])
    return m


def sphere_mesh(name, seg=64, ring=32):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); return me


def grid_faces(nu, nv, wrap=False):
    f = []
    for i in range(nu - 1):
        for j in range(nv - (0 if wrap else 1)):
            a, b = i * nv + j, i * nv + (j + 1) % nv; c, d = a + nv, (i + 1) * nv + (j + 1) % nv; f += [(a, b, d), (a, d, c)]
    return np.array(f, np.int32)


def lid_patch(edge, back, upper=True, nu=40, nv=14):
    """O pleoapă: calotă puțin mai mare decât ochiul, cu buza rotunjită, de la spate până la unghiul „edge”."""
    u = np.linspace(.02, math.pi - .02, nu); vs = np.linspace(math.radians(back), math.radians(edge), nv); s = 1 if upper else -1
    rows = [(v, 1.105) for v in vs] + [(vs[-1] - s * .05, 1.085), (vs[-1] - s * .065, 1.05), (vs[-1] - s * .05, 1.015)] + [(vs[-1] + s * .10, 1.005)]
    P = np.array([[(math.cos(a) * r, -math.sin(a) * math.cos(v) * r, math.sin(a) * math.sin(v) * r) for v, r in rows] for a in u], F)
    f = grid_faces(nu, len(rows)); return P.reshape(-1, 3), f if upper else f[:, ::-1]


def lash(edge, k, nu=36, nv=8):
    """Linia pleoapei închise: un arc subțire, întunecat, mai gros la mijloc (în spațiul ochiului)."""
    u = np.linspace(.20, math.pi - .20, nu); v = math.radians(edge); C = np.stack([np.cos(u), -np.sin(u) * math.cos(v), np.sin(u) * math.sin(v)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; NN = C / np.linalg.norm(C, axis=1)[:, None]; B = np.cross(T, NN); a = np.linspace(0, 2 * math.pi, nv, endpoint=False); r = .085 * k * np.sqrt(np.clip(np.sin((u - .20) / (math.pi - .40) * math.pi), 0, 1)) + 1e-4
    P = (C * 1.112)[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * NN[:, None] * .7 + np.sin(a)[None, :, None] * B[:, None]); return P.reshape(-1, 3).astype(F), grid_faces(nu, nv, True)


class Blup:
    def __init__(s, coll, name="Blup"):
        s.root = bpy.data.objects.new(name, None); coll.objects.link(s.root); s.mat = jelly(name + "_jeleu"); s.eye = eye_mat()
        brow = simple("spranceana", (.085, .006, .022), .45, .2)
        s.parts = {}
        for k, mt in (("corp", s.mat), ("dinti", simple("dinti", (.95, .93, .90), .25, .6)), ("limba", simple("limba", (.93, .11, .20), .35, .5, .5, .04)), ("spr", brow), ("ple", s.mat)):
            me = bpy.data.meshes.new(name + k); me.materials.append(mt); o = bpy.data.objects.new(name + k, me); o.parent = s.root; coll.objects.link(o); s.parts[k] = o
        em = sphere_mesh("glob"); em.materials.append(s.eye); s.eyes = []
        for i in range(2):
            o = bpy.data.objects.new(f"{name}ochi{i}", em); o.parent = s.root; coll.objects.link(o); s.eyes.append(o)
        s.aseaza_ochii()

    def aseaza_ochii(s):
        """Unde stau ochii pe corp (se cheamă din nou după „silueta”)."""
        s.base = []
        for sg in (-1, 1):
            q, n = front(sg * EYE["x"], EYE["z"]); c = q + np.array([0, .085, 0]); ang = math.atan2(n[0], -n[1])
            R = Matrix.Rotation(ang * .75, 4, "Z") @ Matrix.Rotation(math.asin(n[2]) * -.55, 4, "X"); s.base.append((np.array(c), Matrix.Translation(Vector(c)) @ R @ Matrix.Diagonal((*EYE["r"], 1))))

    def colour(s, c, rainbow=0.0):
        N = s.mat.node_tree.nodes; N["CUL"].outputs[0].default_value = (*(PAL[c] if isinstance(c, str) else c), 1); N["CURC"].outputs[0].default_value = rainbow

    def pose(s, p: Pose, h=.02):
        v, f, mm, bl, _ = build_body(p, h); set_mesh(s.parts["corp"].data, deform(v, p), f, {"gura": mm, "obraz": bl, "rz": np.clip(v[:, 2] / H, 0, 1).astype(F), "rp": v})
        for k, (tv, tf) in build_teeth(p).items(): set_mesh(s.parts[k].data, deform(tv, p) if len(tv) else tv, tf)
        baza = [(c, M) if e == 1 else (c - np.array([0, .085 * (1 - e), 0]), Matrix.Translation(Vector(c - np.array([0, .085, 0]))) @ Matrix.Scale(max(e, .001), 4) @ Matrix.Translation(-Vector(c - np.array([0, .085, 0]))) @ M) for (c, M), e in zip(s.base, p.fata)]
        # sprâncenele: două arcuri rotunjite, chiar pe suprafață
        V, Fc, off = [np.zeros((0, 3))], [np.zeros((0, 3), np.int32)], 0
        for sg, e in zip((-1, 1), p.fata):
            if e * p.spr < .02: continue
            nu, nv = 26, 12; ts = np.linspace(-1, 1, nu); pts = []
            for t in ts:
                x = sg * (.335 + t * .125); z = 1.645 + p.brow * .10 + .045 * (1 - t * t) - p.tilt * .055 * t * 1.0; q, n = front(x, min(z, 1.86)); pts.append((q + n * .018, n))
            C = np.array([a for a, _ in pts]); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; NN = np.array([b for _, b in pts]); B = np.cross(T, NN)
            rad = .036 * e * p.spr * np.sqrt(np.clip(1 - np.abs(ts) ** 5, .0004, 1)); a = np.linspace(0, 2 * math.pi, nv, endpoint=False)
            P = C[:, None] + rad[:, None, None] * (np.cos(a)[None, :, None] * NN[:, None] * .75 + np.sin(a)[None, :, None] * B[:, None]); V.append(P.reshape(-1, 3)); Fc.append(grid_faces(nu, nv, True) + off); off += nu * nv
        UL = []
        for _, l in zip(s.base, (p.lidL, p.lidR)):
            l = p.lid if l is None else l; up = 62 - (100 + 36 * p.lidjos) * l; lo = -78 + 42 * max(p.lidlow, l * .95 * (1 - p.lidjos)); UL.append((up + (24 - up) * p.happy, lo + (27 - lo) * p.happy))  # happy: ochi închiși de bucurie, ca două arcuri
        for (_, M), (up, lo), e in zip(baza, UL, p.fata):
            shut = float(np.clip(1 - (up - lo - 6) / 26, 0, 1))
            if shut > 0 and e > .02: P, f2 = lash((up + lo) / 2 if up < lo else up - 2, shut); Mn = np.array(M); V.append(P @ Mn[:3, :3].T + Mn[:3, 3]); Fc.append(f2 + off); off += len(P)
        set_mesh(s.parts["spr"].data, deform(np.vstack(V), p), np.vstack(Fc))
        # ochii + pleoapele
        V, Fc, off, G, PL = [np.zeros((0, 3))], [np.zeros((0, 3), np.int32)], 0, [np.zeros((0, 3))], [np.zeros((0, 3))]  # pleoapa merge mereu exact după ochi: altfel, la o turtire sau o aplecare, ochiul iese prin ea (docs/GRESELI.md, 2.5)
        for i, (c, M) in enumerate(baza):
            s.eyes[i].hide_render = p.fata[i] < .02
            if p.fata[i] < .02: continue
            e = 1e-3; c0 = deform(c[None], p)[0]; J = np.stack([(deform((c + np.eye(3)[k] * e)[None], p)[0] - c0) / e for k in range(3)], 1)
            if p.post: U, S_, W_ = np.linalg.svd(J); J = U @ np.diag(np.clip(S_, .74, 1.10)) @ W_  # strâns într-o cutie, ochiul nu se umflă peste măsură
            A = Matrix.Identity(4)
            for r in range(3):
                for k in range(3): A[r][k] = J[r, k]
                A[r][3] = c0[r] - J[r] @ c
            s.eyes[i].matrix_parent_inverse = A; s.eyes[i].matrix_basis = M  # exact, cu tot cu înclinare: matrix_local ar pierde-o, iar ochiul ar ieși prin pleoapă
            for (P, f2), du in ((lid_patch(UL[i][0], 125), 62 - (100 + 36 * p.lidjos) - UL[i][0]), (lid_patch(UL[i][1], -125, False), 0.0)):
                g, k = math.cos(math.radians(du)), math.sin(math.radians(du)); PL.append(np.stack([P[:, 0], P[:, 1] * g + P[:, 2] * k, -P[:, 1] * k + P[:, 2] * g], 1)); Mn = np.array(M); W = P @ Mn[:3, :3].T + Mn[:3, 3]; V.append(W); Fc.append(f2 + off); off += len(W); G.append(c0 + (W - c) @ J.T)
        W = np.vstack(V); set_mesh(s.parts["ple"].data, np.vstack(G), np.vstack(Fc), {"gura": np.ones(len(W), F), "obraz": np.zeros(len(W), F), "rz": np.clip(W[:, 2] / H, 0, 1).astype(F), "rp": W, "pl": np.vstack(PL)})
        N = s.eye.node_tree.nodes; N["PRIV"].inputs[0].default_value = p.look[0]; N["PRIV"].inputs[2].default_value = p.look[1]
        N["PUP"].inputs["From Min"].default_value = .47 * p.pupil + .035; N["PUP"].inputs["From Max"].default_value = .47 * p.pupil - .035
        for k, r, w in (("IRI", .80, .018), ("INEL", .70, .05)): N[k].inputs["From Min"].default_value = r * p.iris + w; N[k].inputs["From Max"].default_value = r * p.iris - w
