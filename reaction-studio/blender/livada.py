"""Livada („Cine a mâncat căpșuna?”): masa joasă de lemn, cu fața de masă în carouri, tava albă cu patru farfurioare (câte una de
culoarea fructului ei), fructele, capacul turcoaz cu buline, iar în spate pomi cu mere, lăzi pline, floarea-soarelui și dealuri.
Personajele stau pe iarbă, la z = 0; masa e în fața lor. Axa Y negativă vine spre cameră. Fructele sunt câte o singură plasă, ca să
poată fi puse și pe farfurie, și în burta cuiva."""
from __future__ import annotations

import math

import numpy as np

import lume as L
import piata as P

try:
    import bpy
except ImportError:  # planul filmului se citește și fără Blender
    bpy = None

F = np.float32
MASA = .22  # fața de sus a mesei: joasă, ca fructele să nu acopere burțile din spate
TAVA = MASA + .115  # fundul farfurioarelor: pe el stau fructele
YT = -2.60  # tava, față de personaje
LOC = {"ananas": -.885, "pepene": -.295, "portocala": .295, "capsuna": .885}  # farfurioarele, de la stânga la dreapta
CUL = {"capsuna": (.80, .008, .016), "portocala": (1.0, .215, .002), "pepene": (.050, .42, .045), "ananas": (1.0, .60, .012)}
FARF = {"capsuna": (.93, .10, .12), "portocala": (1.0, .36, .06), "pepene": (.16, .62, .13), "ananas": (1.0, .74, .10)}


# ---------------------------------------------------------------- plase
def strung(P_, n=64, sx=1.0, sy=1.0):
    """Profil (raza, înălțimea) rotit: puncte și fețe."""
    P_ = np.asarray(P_, float); a = np.linspace(0, 2 * math.pi, n, endpoint=False); V = np.stack([np.outer(P_[:, 0], np.cos(a)) * sx, np.outer(P_[:, 0], np.sin(a)) * sy, np.repeat(P_[:, 1:], n, 1)], -1).reshape(-1, 3)
    return V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P_) - 1) for j in range(n)]


def neted(p, n=10):
    """Catmull-Rom prin punctele profilului."""
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack([o, p[-1:]])


def leaga(nume, parti, mats):
    """Mai multe bucăți (puncte, fețe, al câtelea material) într-o singură plasă."""
    V, Fc, I, n = [], [], [], 0
    for v, f, i in parti: V.append(np.asarray(v, float)); Fc += [tuple(int(q) + n for q in w) for w in f]; I += [i] * len(f); n += len(v)
    me = L.mesh(nume, np.vstack(V), Fc)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", np.array(I, np.int32)); me.update(); return me


def frunza(fi, lung, lat, sus, cadere, nt=10, nl=7, gros=.012, z0=0.0, r0=.02):
    """O frunză groasă: pleacă din axă spre unghiul fi, urcă („sus”), apoi cade („cadere”); întoarce puncte și fețe, cu spate."""
    V = []
    for fata in (1, -1):
        for i in range(nt):
            t = i / (nt - 1); r = r0 + lung * t; w = lat * max(.0, math.sin(math.pi * min(1.0, .10 + .90 * t))) ** .8; z = z0 + sus * math.sin(math.pi * t * .62) - cadere * t * t
            for j in range(nl): q = (j / (nl - 1) - .5) * 2; V.append((r * math.cos(fi) - q * w * math.sin(fi), r * math.sin(fi) + q * w * math.cos(fi), z + .10 * lat * abs(q) + fata * gros * (1 - q * q) * (1 - .6 * t)))
    f = []
    for k in (0, 1):
        for i in range(nt - 1):
            for j in range(nl - 1): a = k * nt * nl + i * nl + j; b = (a, a + nl, a + nl + 1, a + 1); f.append(b if k else b[::-1])
    return V, f


# ---------------------------------------------------------------- fructele: stau pe z = 0, cam .56 înălțime
def _jeleu(nume, col, rough=.26, sss=.12, lum=.06):
    """Coajă lucioasă, ca de jucărie, cu puțină lumină proprie (se vede și în burta cuiva)."""
    m = L.mat(nume, col, rough, .9, sss, .06); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = lum; return m


def capsuna():
    pr = neted([(.0, .0), (.055, .012), (.125, .075), (.195, .19), (.243, .315), (.252, .405), (.215, .475), (.12, .508), (.0, .512)], 9); V, f = strung(pr, 96); V = np.array(V)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; S, A = [], []  # semințele: rânduri pe piele, decalate
    for j, s in enumerate(np.arange(.085, l[-1] - .17, .074)):
        r, z = np.interp(s, l, pr[:, 0]), np.interp(s, l, pr[:, 1]); d = np.array((np.interp(s + .01, l, pr[:, 0]) - np.interp(s - .01, l, pr[:, 0]), np.interp(s + .01, l, pr[:, 1]) - np.interp(s - .01, l, pr[:, 1]))); d /= np.linalg.norm(d); k = max(4, int(round(2 * math.pi * r / .108)))
        for i in range(k): a = 2 * math.pi * (i + .5 * (j % 2) + .13 * j) / k; e = np.array((math.cos(a), math.sin(a), 0)); lat = np.array((-math.sin(a), math.cos(a), 0)); up = e * d[0] + np.array((0, 0, d[1])); S.append(e * r + np.array((0, 0, z))); A.append((lat, up, np.cross(lat, up)))
    S, A = np.array(S), np.array(A)
    for p, w in zip(S, A): q = np.linalg.norm(V - p, axis=1); V -= (.011 * np.exp(-(q / .024) ** 2))[:, None] * w[2]  # fiecare sămânță stă într-o gropiță
    U, uf = P.sfera(12, 8); u = U * (.0135, .0235, .008); u[:, 0] *= 1 - .35 * U[:, 1]; X = (S[:, None] - A[:, None, 2] * .006 + u[None, :, 0, None] * A[:, None, 0] + u[None, :, 1, None] * A[:, None, 1] + u[None, :, 2, None] * A[:, None, 2]).reshape(-1, 3); xf = np.vstack([uf + i * len(U) for i in range(len(S))])
    fr = [(*frunza(2 * math.pi * i / 7 + .16 * math.sin(3 * i), .235 + .03 * math.sin(2.1 * i), .072, .050, .075 + .02 * math.sin(1.7 * i), z0=.505), 2) for i in range(7)]; c = P.codita([(0, 0, .50), (.004, 0, .56), (.02, .004, .61), (.05, .006, .645)], (.024, .020, .019, .022))
    return leaga("capsuna", [(V, f, 0), (X, xf, 1), *fr, (*c, 2)], [_jeleu("coaja_capsuna", CUL["capsuna"]), L.mat("samanta_c", (1.0, .66, .16), .35, .6, .2, .02), L.mat("frunza_c", (.10, .50, .035), .45, .35, .2, .03)])


def portocala():
    V, f = strung(neted([(.0, .0), (.10, .010), (.205, .085), (.268, .235), (.232, .395), (.13, .492), (.045, .505), (.0, .498)], 9), 96); m = _jeleu("coaja_portocala", CUL["portocala"], .34)
    N, K = m.node_tree.nodes, m.node_tree.links
    if "PORI" not in N:
        vo = N.new("ShaderNodeTexVoronoi"); vo.name = "PORI"; vo.inputs["Scale"].default_value = 34; tc = N.new("ShaderNodeTexCoord"); K.new(tc.outputs["Object"], vo.inputs["Vector"]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = .05; mr.inputs["From Max"].default_value = .40; K.new(vo.outputs["Distance"], mr.inputs["Value"]); bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .16; bu.inputs["Distance"].default_value = .012; K.new(mr.outputs[0], bu.inputs["Height"]); K.new(bu.outputs[0], N["Principled BSDF"].inputs["Normal"])
    st = [(*frunza(2 * math.pi * i / 5 + .3, .070, .026, .012, .004, z0=.497, r0=.0), 1) for i in range(5)]; c = P.codita([(0, 0, .49), (.004, 0, .545), (.018, 0, .585)], (.020, .017, .019)); fr = [(*frunza(-.30, .265, .082, .085, .040, z0=.555), 2), (*frunza(2.55, .175, .062, .060, .030, z0=.550), 2)]
    return leaga("portocala", [(V, f, 0), *st, (*c, 1), *fr], [m, L.mat("codita_p", (.12, .34, .03), .6, .1), L.mat("frunza_p", (.070, .44, .035), .30, .7, .15, .03)])


def pepene():
    """O felie: vârful în sus, coaja jos. Fața rotunjită ușor, semințe în ea."""
    n, R, g, A = 60, .60, .105, math.radians(37); mats = [_felie(R), L.mat("samanta_p", (.020, .008, .006), .25, .9)]
    # conturul feliei, din vârf în jos: colțuri rotunjite; apoi inele spre interior, ca fața să fie bombată la margini
    from skimage.measure import find_contours
    x = np.arange(-.50, .50, .006); z = np.arange(-.12, .74, .006); X, Z = np.meshgrid(x, z, indexing="ij"); rr = np.sqrt(X * X + (R - Z) ** 2); d = np.maximum(rr - R, (np.abs(X) * math.cos(A) - (R - Z) * math.sin(A))); q = .055; d = _rotund(d, q, X, Z, R, A); c = max(find_contours(d, 0.0), key=len) * .006 + np.array((x[0], z[0])); c = c[:-1]
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1))]; u = np.linspace(0, l[-1], 4 * n, endpoint=False); C = np.stack([np.interp(u, l, np.r_[c[:, k], c[0, k]]) for k in (0, 1)], 1); m0 = C.mean(0); T = np.roll(C, -1, 0) - np.roll(C, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn = np.stack([T[:, 1], -T[:, 0]], 1); Nn *= np.sign((Nn * (C - m0)).sum(1).mean()); Nn = np.array([np.roll(Nn, k, 0) for k in range(-4, 5)]).mean(0)
    rows = [(0.0, 0.0)] + [(.034 * (1 - math.sin(t)), g - .034 * (1 - math.cos(t))) for t in np.linspace(math.pi / 2, 0, 6)]; V, f = [], []; k = len(C)  # muchia: un sfert de cerc
    inel = [(C - Nn * .0, y) for y in np.linspace(-(g - .034), g - .034, 5)]; sus = [(C - Nn * (.034 * (1 - math.cos(t))), g - .034 * (1 - math.sin(t))) for t in np.linspace(0, math.pi / 2, 7)[1:]]; centru = [(m0 + (C - Nn * .034 - m0) * s, g + .012 * (1 - s)) for s in (.86, .70, .52, .34, .16, .02)]
    drum = [(p, -y) for p, y in (sus + centru)[::-1]] + inel + sus + centru; del rows
    for p, y in drum: V += [(a, y, b) for a, b in p]
    V = np.array(V)
    for i in range(len(drum) - 1):
        for j in range(k): f.append((i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k))
    U, uf = P.sfera(14, 8); S = []
    for sx, sz, ro in ((0, .400, 0), (-.095, .290, .25), (.095, .290, -.25), (0, .215, 0), (-.185, .185, .42), (.185, .185, -.42)):
        for y in (-1, 1): u = U * (.018, .010, .034); u[:, 0] *= 1 - .40 * U[:, 2]; a, b = math.cos(ro), math.sin(ro); S.append((np.stack([u[:, 0] * a - u[:, 2] * b + sx, u[:, 1] + y * (g + .004), u[:, 0] * b + u[:, 2] * a + sz], 1), uf, 1))
    return leaga("pepene", [(V, f, 0)] + S, mats)


def _felie(R):
    """Miez roșu, alb, coajă verde: culoarea vine din distanța până la mijlocul pepenelui, deci marginile sunt curate la orice mărime."""
    m = _jeleu("felie", (.88, .020, .030), .34, .14); N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    if "FELIE" in N: return m
    tc = N.new("ShaderNodeTexCoord"); tc.name = "FELIE"; sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Object"], sp.inputs[0])

    def op(o, a, c):
        q = N.new("ShaderNodeMath"); q.operation = o
        for i, x in enumerate((a, c)):
            if hasattr(x, "node"): K.new(x, q.inputs[i])
            else: q.inputs[i].default_value = x
        return q.outputs[0]
    z = op("SUBTRACT", R, sp.outputs["Z"]); d = op("DIVIDE", op("POWER", op("ADD", op("MULTIPLY", sp.outputs["X"], sp.outputs["X"]), op("MULTIPLY", z, z)), .5), R); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = .815, (.88, .020, .030, 1); e[1].position, e[1].color = .912, (*CUL["pepene"], 1)
    for x, c in ((.842, (.86, .84, .50)), (.900, (.78, .90, .46))): q = e.new(x); q.color = (*c, 1)
    K.new(d, r.inputs[0]); K.new(r.outputs[0], b.inputs["Base Color"]); K.new(r.outputs[0], b.inputs["Emission Color"]); return m


def _rotund(d, q, X, Z, R, A):
    """Colțurile feliei, rotunjite cu raza q: distanța adevărată până la felia micșorată, minus q."""
    from scipy.ndimage import distance_transform_edt as edt
    ins = d < -q; h = .006; e = edt(~ins) * h - edt(ins) * h; return e - q


def ananas():
    """Butoiaș auriu cu romburi și un moț de frunze."""
    pr = neted([(.0, .0), (.12, .008), (.205, .075), (.245, .21), (.240, .335), (.185, .440), (.09, .478), (.0, .482)], 12); n = 160; V, f = strung(pr, n); V = np.array(V); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]
    s = np.repeat(l, n); a = np.tile(np.linspace(0, 2 * math.pi, n, endpoint=False), len(pr)); k = 9; v = s / .084; u = a * k / (2 * math.pi); p, q = u + v / 2, u - v / 2; dp, dq = np.abs(p - np.round(p)), np.abs(q - np.round(q)); e = np.minimum(.5 - dp, .5 - dq); rom = np.clip(e / .30, 0, 1); rom = rom * rom * (3 - 2 * rom)
    T = np.gradient(pr, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N2 = np.stack([T[:, 1], -T[:, 0]], 1); Nn = np.stack([np.repeat(N2[:, 0], n) * np.cos(a), np.repeat(N2[:, 0], n) * np.sin(a), np.repeat(N2[:, 1], n)], 1); cap = np.clip(np.minimum(s, l[-1] - s) / .09, 0, 1); V = V + Nn * (.024 * rom * cap)[:, None]
    m = _jeleu("coaja_ananas", CUL["ananas"], .34); N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    if "ROMB" not in N: at = N.new("ShaderNodeAttribute"); at.name = "ROMB"; at.attribute_name = "v"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(at.outputs["Fac"], mx.inputs[0]); mx.inputs[6].default_value = (.70, .20, .004, 1); mx.inputs[7].default_value = (*CUL["ananas"], 1); K.new(mx.outputs[2], b.inputs["Base Color"]); K.new(mx.outputs[2], b.inputs["Emission Color"])
    fr = []; g = np.random.default_rng(6)
    for i in range(24):
        t = i / 23; fi = 2.39996 * i; lu = .20 + .13 * (1 - t) if i > 5 else .20; w = .040 - .012 * t; inc = .25 + .95 * t; nt, nl = 10, 5; X = []
        for fata in (1, -1):
            for j in range(nt):
                y = j / (nt - 1); r = .035 * (1 - t) + lu * y * math.cos(inc) + .10 * (1 - t) * y * y; z = .465 + lu * 1.25 * y * math.sin(inc) - .10 * (1 - t) * y ** 3; ww = w * (1 - y) ** .65
                for c in range(nl): o = (c / (nl - 1) - .5) * 2; X.append((r * math.cos(fi) - o * ww * math.sin(fi), r * math.sin(fi) + o * ww * math.cos(fi), z + .35 * ww * abs(o) + fata * .006 * (1 - o * o)))
        ff = [(h, h + nl, h + nl + 1, h + 1) if kk else (h + 1, h + nl + 1, h + nl, h) for kk in (0, 1) for j in range(nt - 1) for c in range(nl - 1) for h in (kk * nt * nl + j * nl + c,)]; fr.append((X, ff, 1 + (int(g.integers(2)))))
    me = leaga("ananas", [(V, f, 0), *fr], [m, L.mat("mot_ananas", (.055, .40, .10), .35, .5, .15, .03), L.mat("mot_ananas2", (.12, .52, .10), .35, .5, .15, .03)]); at = me.attributes.new("v", "FLOAT", "POINT"); at.data.foreach_set("value", np.r_[rom * cap + (1 - cap) * .6, np.zeros(len(me.vertices) - len(V))].astype(F)); return me


FRUCTE = {"capsuna": capsuna, "portocala": portocala, "pepene": pepene, "ananas": ananas}
CENTRU = {"capsuna": .30, "portocala": .25, "pepene": .27, "ananas": .30}  # înălțimea mijlocului (în jurul lui se rotește)


def fruct(c, nume, parinte=None):
    """Un fruct cu axa în mijlocul lui: rădăcina se mișcă, plasa stă sub ea."""
    me = bpy.data.meshes.get(nume) or FRUCTE[nume](); e = bpy.data.objects.new("f_" + nume, None); c.objects.link(e); o = L.obj(c, "fruct_" + nume, me, (0, 0, -CENTRU[nume])); o.parent = e
    if parinte: e.parent = parinte
    return e, o


# ---------------------------------------------------------------- masa, tava, capacul
def carouri(nume, a, b, c, pas=.17):
    """Pânză în carouri: alb, culoarea, iar unde se întâlnesc două dungi, culoarea plină."""
    m = bpy.data.materials.new(nume); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = .75; at = N.new("ShaderNodeAttribute"); at.attribute_name = "carou"; sp = N.new("ShaderNodeSeparateXYZ"); K.new(at.outputs["Vector"], sp.inputs[0]); st = []
    for ax in "XY":
        q = N.new("ShaderNodeMath"); q.operation = "DIVIDE"; q.inputs[1].default_value = pas * 2; K.new(sp.outputs[ax], q.inputs[0]); w = N.new("ShaderNodeMath"); w.operation = "PINGPONG"; w.inputs[1].default_value = .5; K.new(q.outputs[0], w.inputs[0]); r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .243; r.inputs["From Max"].default_value = .257; K.new(w.outputs[0], r.inputs["Value"]); st.append(r.outputs[0])
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; K.new(st[0], ad.inputs[0]); K.new(st[1], ad.inputs[1]); h = N.new("ShaderNodeMath"); h.operation = "MULTIPLY"; h.inputs[1].default_value = .5; K.new(ad.outputs[0], h.inputs[0]); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].color, e[1].color = (*a, 1), (*c, 1); x = e.new(.5); x.color = (*b, 1); K.new(h.outputs[0], r.inputs[0]); K.new(r.outputs[0], p.inputs["Base Color"]); return m


def masa(c):
    """Masă joasă din scânduri; fața de masă cade în față, cu marginea în valuri."""
    le = P.lemn(bpy, "lemn_masa", (.55, .27, .085), (.80, .47, .18)); y0, y1 = -3.42, -1.92
    for i in range(4): L.obj(c, "scandura", L.rbox(7.0, .36, .09, le, .03), (.3 * (-1) ** i, y0 + .19 + .375 * i, MASA - .070))
    for x in (-2.35, 2.35):
        for y in (y0 + .22, y1 - .22): L.obj(c, "picior", L.rbox(.16, .16, MASA + .2, le, .04), (x, y, MASA / 2 - .16))
    nx, ny = 260, 120; W = 2.42; X = np.linspace(-W, W, nx); s = np.linspace(0, 1, ny); V, U = [], []; prof = neted([(y1 + .02, MASA + .004), (-2.4, MASA + .006), (-3.0, MASA + .006), (y0 - .02, MASA + .004), (y0 - .085, MASA - .045), (y0 - .10, MASA - .14), (y0 - .13, MASA - .30)], 14); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    for x in X:
        cap = 1 - .10 * abs(math.sin(x * math.pi / .34)) ** .7  # tivul în valuri
        for t in s:
            q = t * l[-1]; q = min(q, l[-1]) if q < l[-1] - .22 else l[-1] - .22 + (q - l[-1] + .22) * (.55 + .45 * cap); y, z = np.interp(q, l, prof[:, 0]), np.interp(q, l, prof[:, 1]); jos = np.clip((MASA - .06 - z) / .22, 0, 1); V.append((x, y - .030 * jos * (1 + math.sin(x * 9.2 + .8 * math.sin(x * 3.1))), z)); U.append((x + .085, q, 0))
    me = L.mesh("fata_masa", V, [(i * ny + j, i * ny + j + 1, (i + 1) * ny + j + 1, (i + 1) * ny + j) for i in range(nx - 1) for j in range(ny - 1)], carouri("carouri", (.93, .94, .92), (.36, .66, .88), (.045, .33, .70))); a = me.attributes.new("carou", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", np.array(U, F).ravel()); o = L.obj(c, "fata_masa", me); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .012; return o


def tava(c):
    """Tava albă, ovală, cu buză, și farfurioarele colorate; întoarce {fruct: farfurioara}."""
    cer = L.mat("ceramica", (.93, .91, .86), .20, .9); pr = neted([(.0, .012), (.80, .012), (.90, .020), (.965, .060), (1.0, .085), (1.015, .080), (1.0, .055), (.94, .010), (.0, .0)], 7); V, f = strung(pr, 140, 1.27, .43); V = np.array(V); a = np.arctan2(V[:, 1] / .43, V[:, 0] / 1.27); r = np.hypot(V[:, 0] / 1.27, V[:, 1] / .43); k = (np.abs(np.cos(a)) ** 2.6 + np.abs(np.sin(a)) ** 2.6) ** (-1 / 2.6); V[:, 0] *= 1 + (k - 1) * np.clip(r, 0, 1); V[:, 1] *= 1 + (k - 1) * np.clip(r, 0, 1)
    t = L.obj(c, "tava", L.mesh("tava", V, f, cer), (0, YT, MASA + .012)); o = {}
    for n, x in LOC.items():
        pr = neted([(.0, .018), (.15, .018), (.205, .030), (.262, .068), (.276, .066), (.268, .050), (.21, .008), (.0, .0)], 7); v, g = strung(pr, 72); v = np.array(v); a = np.arctan2(v[:, 1], v[:, 0]); r = np.hypot(v[:, 0], v[:, 1]); v[:, :2] *= (1 + .030 * np.cos(12 * a) * np.clip((r - .17) / .08, 0, 1))[:, None]; m = L.mat("farf_" + n, FARF[n], .22, .9, .1, .03); o[n] = L.obj(c, "farfurie", L.mesh("farf_" + n, v, g, m), (x, YT, MASA + .030))
    return t, o


def capac(c):
    """Capacul turcoaz cu buline albe: lung cât tava, cu buză și buton aurii. Originea e pe masă, la mijloc."""
    H, sx, sy = 1.02, 1.34, .58; pr = neted([(.0, H), (.22, H - .012), (.50, H - .10), (.76, H - .32), (.90, H - .62), (.955, .16), (.985, .05), (1.035, .018), (1.05, .0)], 16); n = 340; V, f = strung(pr, n, sx, sy); V = np.array(V); a = np.arctan2(V[:, 1] / sy, V[:, 0] / sx); r = np.hypot(V[:, 0] / sx, V[:, 1] / sy); k = (np.abs(np.cos(a)) ** 2.5 + np.abs(np.sin(a)) ** 2.5) ** (-1 / 2.5); V[:, :2] *= (1 + (k - 1) * np.clip(r, 0, 1))[:, None]
    # bulinele: rânduri decalate, la distanțe egale pe suprafață
    D = []; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr * np.array([(sx + sy) / 2, 1.0]), axis=0), axis=1))]
    for j, s in enumerate(np.arange(.18, l[-1] - .13, .205)):
        i = int(np.argmin(np.abs(l - s))); ring = V[i * n:(i + 1) * n]; q = np.vstack([ring, ring[:1]]); w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = max(3, int(round(w[-1] / .235)))
        for e in range(m): x = (e + .5 * (j % 2)) / m * w[-1]; D.append([np.interp(x, w, q[:, h]) for h in range(3)])
    from scipy.spatial import cKDTree
    d = cKDTree(np.array(D)).query(V)[0]; pata = np.clip((.062 - d) / .008 + .5, 0, 1); mt = L.mat("capac", (.010, .44, .47), .16, 1.0, .1, .05); N, K = mt.node_tree.nodes, mt.node_tree.links; at = N.new("ShaderNodeAttribute"); at.attribute_name = "v"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(at.outputs["Fac"], mx.inputs[0]); mx.inputs[6].default_value = (.010, .44, .47, 1); mx.inputs[7].default_value = (.95, .95, .92, 1); K.new(mx.outputs[2], N["Principled BSDF"].inputs["Base Color"])
    e = bpy.data.objects.new("capac", None); c.objects.link(e); aur = L.mat("aur", (1.0, .52, .055), .22, 1.0); b = aur.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = .55
    o = L.obj(c, "capac_p", L.mesh("capac", V, f, mt, pata)); o.parent = e; so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .030; so.offset = -1
    ba = V[(len(pr) - 1) * n:]; o2 = L.obj(c, "capac_buza", L.tube(ba[::4] + np.array((0, 0, .022)), .034, aur, "buza_capac", 14, True)); o2.parent = e
    for loc, r in (((0, 0, H + .115), .125), ((0, 0, H + .012), .062)): o3 = L.obj(c, "capac_buton", L.ball_mesh("buton_capac", r, aur, 40), loc); o3.parent = e
    return e


def semn(c):
    """Semnul întrebării albastru (se vede și pe galben, și pe roz, și pe iarbă), care sare din farfurioara goală. Originea e jos, la punct."""
    q = (.010, .13, .86); m = L.mat("albastru_semn", q, .20, 1.0, .1, .05); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*q, 1); b.inputs["Emission Strength"].default_value = .30
    e = bpy.data.objects.new("semn", None); c.objects.link(e); t = np.linspace(math.radians(172), math.radians(-62), 26); arc = [(.150 * math.cos(a), 0, .430 + .150 * math.sin(a)) for a in t]; x, z = arc[-1][0], arc[-1][2]; coada = [(x * (1 - u) - .002 * u - .028 * math.sin(math.pi * u), 0, z + (.175 - z) * u) for u in np.linspace(.12, 1, 10)]
    for me, loc in ((L.tube(neted(np.array(arc + coada)[::2], 3), .058, m, "semn", 20), (0, 0, 0)), (L.ball_mesh("punct", .068, m, 32), (0, 0, .055))): o = L.obj(c, "semn_p", me, loc); o.parent = e
    return e


# ---------------------------------------------------------------- livada din spate
def mar(c, col, nume):
    me = bpy.data.meshes.get(nume)
    if me: return me
    V, f = strung(neted([(.0, .06), (.05, .015), (.14, .0), (.25, .10), (.30, .28), (.26, .44), (.15, .52), (.05, .49), (.0, .43)], 6), 32); st = P.codita([(0, 0, .43), (.01, 0, .54), (.05, 0, .62)], .020, 7); lf = frunza(.4, .22, .07, .05, .06, 6, 5, z0=.52); return leaga(nume, [(np.array(V) - (0, 0, .27), f, 0), (np.array(st[0]) - (0, 0, .27), st[1], 1), (np.array(lf[0]) - (0, 0, .27), lf[1], 2)], [L.mat(nume, col, .28, .8, .1, .05), L.mat("codita_m", (.16, .07, .02), .7, 0), L.mat("frunza_m", (.16, .52, .04), .45, .3)])


def pomi(c, rng):
    """Pomi cu mere: doi mari, care încadrează cerul, și rânduri în spate."""
    m, m2 = L.mat("frunze", (.17, .52, .035), .42, .15, vary=.42), L.mat("frunze2", (.32, .60, .05), .42, .15, vary=.40); tr = L.mat("scoarta", L.C["trunchi"], .8, 0)
    B0 = [(0, 0, 0, 1.40), (1.05, .1, -.30, 1.0), (-1.05, -.1, -.25, 1.05), (.15, -.45, .80, .95)]; B1 = [(0, 0, 0, 1.45), (.75, .2, .75, .95), (-.80, .1, .55, 1.0), (.1, -.3, -.55, 1.05)]; K = [(L.leafy("coroana0", B0, 5600, m, .22, 1), B0), (L.leafy("coroana1", B1, 5600, m2, .22, 2), B1)]; tk = L.tube([(0, 0, -3.4), (.06, .02, -2.2), (0, 0, -1.0), (0, 0, .2)], .25, tr, "trunchi", 14); ro, ga = mar(c, (.84, .020, .020), "mar_rosu"), mar(c, (1.0, .50, .03), "mar_auriu"); o = []
    for i, (x, y, s, h) in enumerate(((-3.05, 4.6, 1.02, 3.55), (3.20, 5.2, 1.06, 3.75), (-5.4, 9.5, 1.15, 3.5), (5.6, 10.0, 1.2, 3.6), (-2.5, 13.5, 1.25, 3.7), (2.6, 14.5, 1.3, 3.8), (-7.6, 16, 1.5, 4.4), (7.6, 17, 1.5, 4.4), (0.2, 20, 1.5, 4.3), (-4.6, 23, 1.7, 4.9), (5.0, 24, 1.7, 5.0))):
        me, bl = K[i % 2]; rz = 1.9 * i; L.obj(c, "copac", me, (x, y, h), (0, 0, rz), s); L.obj(c, "trunchi", tk, (x, y, h), (0, 0, 0), (s, s, h / 3.3))
        for _ in range(26 if i < 2 else 13 if i < 6 else 7):  # merele, pe partea dinspre noi
            b = bl[int(rng.integers(len(bl)))]; d = rng.normal(size=3); d[1] = -abs(d[1]) - .35; d /= np.linalg.norm(d); p = np.array(b[:3]) @ np.array(((math.cos(rz), math.sin(rz), 0), (-math.sin(rz), math.cos(rz), 0), (0, 0, 1.0))) + d * b[3] * 1.05; q = p * s + np.array((x, y, h)); k = rng.uniform(.62, .80) * (.95 if i < 2 else 1.25); e = L.obj(c, "mar_pom", ro if rng.uniform() < .78 else ga, tuple(q), (rng.uniform(-.3, .3), rng.uniform(-.3, .3), rng.uniform(0, 6.28)), k); o.append((e, i, q))
    return o


def lada(c, x, y, rz, me, rng, s=1.0):
    """Ladă de lemn plină cu fructe."""
    le = P.lemn(bpy, "lemn_lada", (.50, .25, .085), (.76, .46, .19)); e = bpy.data.objects.new("lada", None); c.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, rz); e.scale = (s,) * 3; W, D, H = 1.25, .85, .62

    def pune(m, loc, rot=(0, 0, 0), k=1.0, n="lada_p"): o = L.obj(c, n, m, loc, rot, k); o.parent = e
    for i in range(3):
        for sy in (-1, 1): pune(L.rbox(W, .055, H / 3 - .03, le, .02), (0, sy * D / 2, H / 6 + i * H / 3))
        for sx in (-1, 1): pune(L.rbox(.055, D, H / 3 - .03, le, .02), (sx * W / 2, 0, H / 6 + i * H / 3))
    for sx in (-1, 1):
        for sy in (-1, 1): pune(L.rbox(.10, .10, H + .05, le, .025), (sx * (W / 2 - .02), sy * (D / 2 - .02), H / 2))
    pune(L.rbox(W - .06, D - .06, .42, L.mat("umbra_lada", (.10, .045, .015), .9, 0), .02), (0, 0, .22))
    for r, (nx, ny, z) in enumerate(((4, 3, .56), (3, 2, .80))):
        for i in range(nx):
            for j in range(ny): pune(me, ((i - (nx - 1) / 2) * .285 + rng.uniform(-.02, .02), (j - (ny - 1) / 2) * .27 + rng.uniform(-.02, .02), z + rng.uniform(-.02, .02)), (rng.uniform(-.5, .5), rng.uniform(-.5, .5), rng.uniform(0, 6.28)), rng.uniform(.52, .58), "fruct_lada")
    return e


def soare(c, x, y, h, rx, rz, s=1.0):
    """Floarea-soarelui (fără față)."""
    ti, pe, mi, fr = L.mat("tija_fs", (.10, .40, .035), .55, .1), L.mat("petala_fs", (1.0, .56, .010), .45, .2, .25, .03), L.mat("miez_fs", (.16, .055, .012), .8, 0), L.mat("frunza_fs", (.10, .46, .040), .5, .2); L.obj(c, "tija", L.tube([(0, 0, 0), (.04, 0, h * .4), (-.02, 0, h * .8), (0, -.05, h)], .040 * s, ti, "tija_fs", 10), (x, y, 0)); q = []
    for r, n, l, w in ((0, 17, .40, .105), (1, 17, .34, .095)):
        for i in range(n): q.append((*frunza(2 * math.pi * (i + .5 * r) / n, l, w, .05 + .03 * r, .02 - .05 * r, 7, 5, z0=.02 * r, r0=.20), 0))
    v, f = strung(neted([(.0, .085), (.12, .080), (.22, .045), (.255, -.01), (.24, -.05), (.0, -.06)], 6), 40); e = L.obj(c, "floare_s", leaga("fs", [*q, (v, f, 1)], [pe, mi]), (x, y - .06, h), (math.radians(90) + rx, 0, rz), s)
    for k, (z, a, l) in enumerate(((h * .35, .3, .55), (h * .55, 2.7, .50), (h * .72, .1, .38))): L.obj(c, "frunza_s", leaga("fs_fr", [(*frunza(a, l, .17, .12, .16, 9, 7), 0)], [fr]), (x, y, z))
    return e


def hortensie(c, x, y, k, i, rng):
    """Tufă de hortensii: frunze late și mingi de floricele albastre și mov."""
    fr = L.mat("frunze_h", (.060, .34, .045), .45, .2, vary=.30); L.obj(c, "tufa", L.leafy("tufa_h", [(0, 0, .42, .62), (.42, .05, .30, .44), (-.42, .0, .32, .46)], 1500, fr, .20, 5) if "tufa_h" not in bpy.data.meshes else bpy.data.meshes["tufa_h"], (x, y, 0), (0, 0, 1.3 * i), k)
    for j in range(8):
        a = rng.uniform(-math.pi * .95, -.05 * math.pi); q = np.array((.78 * math.cos(a), .50 * math.sin(a), .46 + .42 * rng.uniform())); q[2] += .16 * (1 - abs(math.cos(a))); m = f"hort{(i + j) % 3}"; me = bpy.data.meshes.get(m) or minge(m, ((.075, .22, .86), (.26, .13, .80), (.16, .42, .94))[(i + j) % 3]); L.obj(c, "hortensie", me, tuple(np.array((x, y, 0)) + q * k), (rng.uniform(-.4, .4), rng.uniform(-.4, .4), rng.uniform(0, 6)), k * rng.uniform(.88, 1.12))


def minge(nume, col):
    """Mingea de hortensie: floricele cu patru petale, așezate pe o sferă."""
    m = L.mat(nume, col, .55, .1, .25, .03, vary=.18); V, f = [], []; n = 46
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; t = 2.39996 * i; d = np.array((math.sqrt(1 - z * z) * math.cos(t), math.sqrt(1 - z * z) * math.sin(t), z)); u = np.cross(d, (0, .3, 1.0)); u /= np.linalg.norm(u); w = np.cross(d, u); c0 = d * .185; V.append(c0 + d * .012); o = len(V) - 1
        for j in range(24): a = 2 * math.pi * j / 24; r = .058 * (.50 + .50 * abs(math.cos(2 * a)) ** .6); V.append(c0 + (u * math.cos(a) + w * math.sin(a)) * r + d * (.012 * abs(math.cos(2 * a)) - .004))
        f += [(o, o + 1 + j, o + 1 + (j + 1) % 24) for j in range(24)]
    s, sf = P.sfera(16, 10); V += list(s * .172); f += [tuple(int(q) + n * 25 for q in w) for w in sf]; return L.mesh(nume, V, f, m)


def scara(c, x, y, h, inc, rz):
    """Scara de cules mere, rezemată de pom."""
    le = P.lemn(bpy, "lemn_scara", (.60, .32, .11), (.86, .56, .25)); e = bpy.data.objects.new("scara", None); c.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (-inc, 0, rz)
    for s in (-1, 1): o = L.obj(c, "scara_p", L.tube([(s * .30, 0, -.05), (s * .23, 0, h)], .045, le, "lat_scara", 12)); o.parent = e
    for i in range(9): t = (i + .7) / 9.2; o = L.obj(c, "scara_p", L.tube([(-.30 + .07 * t, 0, h * t), (.30 - .07 * t, 0, h * t)], .032, le, "treapta", 10)); o.parent = e
    return e


def stegulete(c, y=3.6, z=4.35, sag=.62, x=3.4, n=13):
    """Ghirlandă de stegulețe între cei doi pomi."""
    al = L.mat("sfoara", (.92, .88, .78), .7, 0); t = np.linspace(-1, 1, 60); L.obj(c, "sfoara", L.tube([(x * u, y, z - sag * (1 - u * u)) for u in t], .014, al, "sfoara", 8)); o = []
    for i in range(n):
        u = -1 + 2 * (i + .5) / n; col = ((.90, .05, .05), (1.0, .60, .02), (.02, .46, .72), (.22, .60, .06), (.98, .32, .46))[i % 5]; m = L.cloth(f"steag{i % 5}", col); w, h = .19, .40; V = [(-w, 0, 0), (w, 0, 0), (w * .93, 0, -.05), (.03, 0, -h), (-.03, 0, -h), (-w * .93, 0, -.05)]; e = L.obj(c, "steag", L.mesh(f"steag{i}", V, [(0, 1, 2, 3, 4, 5)], m, smooth=False), (x * u, y - .02, z - sag * (1 - u * u)), (0, math.atan(-2 * sag * u / x) * -1, 0)); s = e.modifiers.new("s", "SOLIDIFY"); s.thickness = .015; o.append((e, i))
    return o


def fluture(c, cul, nume):
    """Fluture: două aripi care bat (rădăcina, aripa stângă, aripa dreaptă)."""
    e = bpy.data.objects.new(nume, None); c.objects.link(e); m = L.cloth("ar_" + nume, cul); al = L.mat("alb_ar", (.96, .94, .88), .5, 0); co = L.obj(c, "fl", L.tube([(0, -.10, 0), (0, 0, .01), (0, .10, 0)], .016, L.mat("corp_fl", (.07, .03, .03), .5, .2), "corp_fl", 8)); co.parent = e; ar = []
    for s in (-1, 1):
        a = np.linspace(0, 2 * math.pi, 40, endpoint=False); V, f, k = [], [], 0; I = []
        for (cx, cy, rx, ry, z, i) in ((.155, .075, .155, .120, 0, 0), (.115, -.085, .105, .090, 0, 0), (.18, .085, .045, .038, .006, 1), (.125, -.09, .030, .028, .006, 1)): V += [(s * (cx + rx * math.cos(t)), cy + ry * math.sin(t), z) for t in a]; f.append(tuple(range(k, k + 40))); I.append(i); k += 40
        w = L.obj(c, "fl", leaga(f"ar{nume}{s}", [(V, [q], i) if j == 0 else (np.zeros((0, 3)), [q], i) for j, (q, i) in enumerate(zip(f, I))], [m, al])); w.parent = e; ar.append(w)
    return e, ar[0], ar[1]


def natura(c, rng, dens=1.0):
    n = 64; V = [(r * math.cos(2 * math.pi * i / n), 20 + r * math.sin(2 * math.pi * i / n), 0) for r in (.01, 12, 40, 150) for i in range(n)]; L.obj(c, "sol", L.mesh("sol", V, [(a * n + i, (a + 1) * n + i, (a + 1) * n + (i + 1) % n, a * n + (i + 1) % n) for a in range(3) for i in range(n)], L.mat("sol", (.13, .38, .035), .9, 0)), (0, 0, -.01))
    L.hills(c); L.clouds(c, ((-9.5, 58, 14.5, 4.2), (9.5, 60, 17.0, 4.6), (-1.5, 70, 23.0, 4.4), (21, 66, 13.0, 4.2), (-24, 66, 19, 4.8), (3.0, 64, 10.6, 3.2))); L.PIT = (999.0, 999.0)
    L.grass(c, rng, dens, ((-3.6, 3.7, -1.9, 7.5, .30),), lambda x, y: abs(x - .1) < 1.9 and -1.0 < y < .55); L.grass(c, rng, dens, ((-1.7, 1.75, -4.75, -3.62, .22),)); L.flowers(c, rng, (-3.4, 3.4, .9, 7.5), 95, lambda x, y: False)
    return L.light(bpy.context.scene, c, "SUN", 4.0, (-5, -7.5, 9.0), (0, 0, 0), col=(1, .92, .79))


def construieste(sc, dens=1.0):
    c = sc.collection; rng = np.random.default_rng(23); L.sky(sc); r = dict(soare=natura(c, rng, dens)); r["mere"] = pomi(c, rng); masa(c); r["tava"], r["farf"] = tava(c); r["capac"], r["semn"] = capac(c), semn(c)
    lada(c, 2.55, 2.10, -.24, mar(c, (.84, .020, .020), "mar_rosu"), rng, 1.05); lada(c, .95, 3.60, .16, mar(c, (.84, .020, .020), "mar_rosu"), rng, 1.05); scara(c, 2.45, 4.05, 3.55, .42, -.16)
    r["fs"] = [soare(c, x, y, h, rx, rz, s) for x, y, h, rx, rz, s in ((-2.02, 1.7, 2.20, -.12, .14, 1.05), (-2.62, 2.5, 2.75, -.10, .02, 1.10), (-1.42, 2.9, 2.55, -.15, -.05, .92))]
    for i, (x, y, k) in enumerate(((1.62, 2.75, .92), (3.30, 3.10, 1.10), (.10, 4.10, .95), (-.95, 4.4, 1.0))): hortensie(c, x, y, k, i, rng)
    r["steag"] = stegulete(c); r["fluturi"] = [fluture(c, q, f"fl{i}") for i, q in enumerate(((.98, .30, .50), (.12, .42, .95)))]; r["fructe"] = {n: fruct(c, n) for n in LOC}; return r
