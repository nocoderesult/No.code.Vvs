"""Pictura de pe fața lui Blup („Nu-l trezi pe Blup!”): desenul e o hartă întinsă peste corpul în repaus (atributul „rp”), deci se
mișcă odată cu jeleul. Fiecare punct al hărții știe când a trecut pensula pe la el, așa că vopseaua apare exact sub ea.
Mustața e albastră, ochelarii sunt verzi; nasul roșu e o bilă adevărată (nu e pictat)."""
from __future__ import annotations

import math

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

try:
    import bpy
except ImportError:  # drumul pensulei se poate citi și fără Blender
    bpy = None

F = np.float32
X0, X1, Z0, Z1, PX = -1.16, 1.16, .30, 1.98, 520  # cât din corp acoperă harta; puncte pe unitate
ALBASTRU, VERDE, ROSU = (.004, .11, .86), (.012, .46, .055), (.86, .008, .012)
_M = ((.00, .876, .058), (.13, .852, .080), (.30, .836, .092), (.48, .848, .082), (.64, .905, .062), (.745, 1.00, .044), (.755, 1.09, .034), (.69, 1.125, .028), (.635, 1.085, .024))
_C, _R = (.345, 1.245), (.315, .375)  # ramele ochelarilor: în jurul ochilor, unite la mijloc


def _rama(s, a0, a1, n=26): a = np.linspace(a0, a1, n); return [(s * (_C[0] + _R[0] * math.cos(q)), _C[1] + _R[1] * math.sin(q), .041 + .004 * math.sin(3 * q)) for q in a]


# fiecare trăsătură: (punctele (x, z, jumătate de lățime), când începe, când se termină), în fracțiuni din desenul ei
LINII = {"mustata": ([(-x, z, w) for x, z, w in _M], 0.0, .46), "mustata2": (list(_M), .54, 1.0),
         "ochelari": (_rama(-1, 0, 2 * math.pi), 0.0, .38), "ochelari2": (_rama(1, math.pi, -math.pi), .42, .80),
         "brat": ([(-.655, 1.29, .036), (-.80, 1.315, .034), (-.96, 1.335, .030)], .83, .90), "brat2": ([(.655, 1.29, .036), (.80, 1.315, .034), (.96, 1.335, .030)], .93, 1.0)}
DESEN = {"mustata": (ALBASTRU, ("mustata", "mustata2")), "ochelari": (VERDE, ("ochelari", "ochelari2", "brat", "brat2"))}


def _curba(p, n=500):
    """Linia netedă prin puncte, cu pas egal: (n, 3) = x, z, jumătatea lățimii."""
    p = np.asarray(p, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; c = CubicSpline(l, p); d = c(np.linspace(0, l[-1], 4 * n)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(d[:, :2], axis=0), axis=1))]
    return np.stack([np.interp(np.linspace(0, s[-1], n), s, d[:, k]) for k in range(3)], 1)


_CURBE = {k: _curba(v[0]) for k, v in LINII.items()}


def drum(desen, u):
    """Unde e vârful pensulei când desenul e făcut cât „u” (0–1): (x, z, apăsat?). Între două trăsături pensula se ridică."""
    L = [(k, *LINII[k][1:]) for k in DESEN[desen][1]]; u = float(np.clip(u, 0, 1))
    for i, (k, a, b) in enumerate(L):
        if u <= b or i == len(L) - 1:
            if u >= a: c = _CURBE[k]; q = c[int(round(np.clip((u - a) / (b - a), 0, 1) * (len(c) - 1)))]; return float(q[0]), float(q[1]), 1.0
            v = (u - L[i - 1][2]) / (a - L[i - 1][2]); w = v * v * (3 - 2 * v); p, q = _CURBE[L[i - 1][0]][-1], _CURBE[k][0]; return float(p[0] + (q[0] - p[0]) * w), float(p[1] + (q[1] - p[1]) * w), 1 - math.sin(math.pi * v)
    return 0.0, 1.0, 0.0


def harti(seed=5):
    """Cele două hărți, pe rânduri de jos în sus: culoarea (RGB, 1) și (momentul, acoperirea, firele, 1). Momentul: 0–1 mustața, 1–2 ochelarii."""
    w, h = int((X1 - X0) * PX), int((Z1 - Z0) * PX); x = X0 + (np.arange(w) + .5) / PX; z = Z0 + (np.arange(h) + .5) / PX; X, Z = np.meshgrid(x, z); Q = np.stack([X.ravel(), Z.ravel()], 1)
    cul = np.zeros((h * w, 4), F); cul[:, 3] = 1; T = np.full(h * w, 9.0, F); A = np.zeros(h * w, F); S = np.zeros(h * w, F); rng = np.random.default_rng(seed)
    for nr, (c, linii) in enumerate(DESEN.values()):
        for k in linii:
            C = _CURBE[k]; n = len(C); _, a, b = LINII[k]; d, i = cKDTree(C[:, :2]).query(Q, distance_upper_bound=.15); bun = np.isfinite(d); i = np.minimum(i, n - 1)
            tg = np.gradient(C[:, :2], axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-9; lat = np.zeros(h * w, F); lat[bun] = ((Q[bun] - C[i[bun], :2]) * np.stack([-tg[i[bun], 1], tg[i[bun], 0]], 1)).sum(1)
            mar = gaussian_filter1d(rng.standard_normal((2, n)), 7, axis=1); mar /= np.abs(mar).max(); lw = C[i, 2] * (1 + .07 * np.where(lat > 0, mar[0][i], mar[1][i]))  # marginea tremură puțin, ca de pensulă
            u = lat / np.maximum(lw, 1e-4); m = np.clip((lw - d) * PX * .8 + .5, 0, 1) * bun; fir = np.zeros(h * w, F)
            for q in range(5): fir += np.sin(u * (5 + 4.3 * q) + rng.uniform(0, 6.3) + 1.3 * np.sin(i / n * (4 + 3 * q))) / 5  # firele pensulei, în lungul ei
            t = nr + a + (b - a) * i / (n - 1); nou = bun & (m > A); cul[nou, :3] = np.array(c, F) * (1 + .10 * fir[nou, None]); S[nou] = fir[nou]; gol = bun & (T > 8.5) & (d < lw + .05); T[nou | gol] = np.where(A[nou | gol] > .5, np.minimum(T[nou | gol], t[nou | gol]), t[nou | gol]); A = np.maximum(A, m)
    return cul.reshape(h, w, 4), np.stack([T, A, .5 + .5 * S, np.ones_like(T)], 1).reshape(h, w, 4).astype(F)


def adancime(B):
    """Cât de în față e pielea feței (−y) în fiecare loc al hărții: vopseaua nu apare pe mâna care trece prin fața ei."""
    n, m = 233, 169; X, Z = np.meshgrid(np.linspace(X0, X1, n, dtype=F), np.linspace(Z0, Z1, m, dtype=F)); lo, hi = np.zeros_like(X), np.full_like(X, 1.3)
    for _ in range(18): y = (lo + hi) / 2; ins = B.sd_body(X, -y, Z) < 0; lo = np.where(ins, y, lo); hi = np.where(ins, hi, y)
    return np.stack([lo, lo, lo, np.ones_like(lo)], 2).astype(F)


_IMG: dict = {}


def _imagine(nume, a):
    if nume in _IMG:
        try: _IMG[nume].name; return _IMG[nume]
        except ReferenceError: pass
    h, w = a.shape[:2]; im = bpy.data.images.new(nume, w, h, alpha=True, float_buffer=True, is_data=True); im.pixels.foreach_set(np.ascontiguousarray(a, F).ravel()); im.update(); im.pack(); _IMG[nume] = im; return im


class Pictura:
    """Vopseaua de pe un Blup. `pune(mustata, ochelari)` spune cât din fiecare desen e făcut (0–1). oglinda=True: urma lăsată de o
    îmbrățișare, ca într-o oglindă și puțin ștearsă."""

    def __init__(s, mat, B, oglinda=False, sters=0.0):
        N, L = mat.node_tree.nodes, mat.node_tree.links; b = N["Principled BSDF"]; c, t = harti()

        def M(op, *a):
            q = N.new("ShaderNodeMath"); q.operation = op
            for i, x in enumerate(a):
                if hasattr(x, "node"): L.new(x, q.inputs[i])
                else: q.inputs[i].default_value = x
            return q.outputs[0]

        def pas(x, a, e): q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Min"].default_value = a; q.inputs["From Max"].default_value = e; L.new(x, q.inputs["Value"]); return q.outputs[0]
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; sp = N.new("ShaderNodeSeparateXYZ"); L.new(at.outputs["Vector"], sp.inputs[0]); x = M("MULTIPLY", sp.outputs[0], -1.0) if oglinda else sp.outputs[0]
        uv = N.new("ShaderNodeCombineXYZ"); L.new(M("DIVIDE", M("SUBTRACT", x, X0), X1 - X0), uv.inputs[0]); L.new(M("DIVIDE", M("SUBTRACT", sp.outputs[2], Z0), Z1 - Z0), uv.inputs[1]); ti = []
        for nume, a in (("pictura_culoare", c), ("pictura_timp", t), ("pictura_fata", adancime(B))): q = N.new("ShaderNodeTexImage"); q.image = _imagine(nume, a); q.interpolation = "Linear"; q.extension = "CLIP"; L.new(uv.outputs[0], q.inputs[0]); ti.append(q)
        se = N.new("ShaderNodeSeparateColor"); L.new(ti[1].outputs["Color"], se.inputs[0]); tm, ac, fi = se.outputs; s.v = []; vaz = None
        for i in range(2):  # cât e făcut din fiecare desen
            v = N.new("ShaderNodeValue"); v.outputs[0].default_value = -.1; s.v.append(v); e = M("MULTIPLY", M("GREATER_THAN", tm, i - .0005 if i else -1.0), M("LESS_THAN", tm, i + 1.0005)); e = M("MULTIPLY", e, pas(M("SUBTRACT", M("ADD", v.outputs[0], float(i)), tm), -.004, .012)); vaz = e if vaz is None else M("MAXIMUM", vaz, e)
        fata = M("MULTIPLY", pas(sp.outputs[1], -.02, -.20), pas(M("ADD", sp.outputs[1], ti[2].outputs["Color"]), -.19, -.13)); m = M("MULTIPLY", M("MULTIPLY", ac, vaz), fata)
        if sters: no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 6.5; no.inputs["Detail"].default_value = 3; L.new(at.outputs["Vector"], no.inputs["Vector"]); m = M("MULTIPLY", m, M("SUBTRACT", 1.0, M("MULTIPLY", pas(no.outputs["Fac"], .46, .62), sters)))
        mg = b.inputs["Base Color"].links[0].from_node; piele = mg.inputs[6].links[0].from_socket; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(m, mx.inputs[0]); L.new(piele, mx.inputs[6]); L.new(ti[0].outputs["Color"], mx.inputs[7]); L.new(mx.outputs[2], mg.inputs[6])  # sub gură: gura deschisă taie vopseaua
        ss = b.inputs["Subsurface Weight"].links[0].from_socket; L.new(M("MULTIPLY", ss, M("SUBTRACT", 1.0, M("MULTIPLY", m, .85))), b.inputs["Subsurface Weight"])  # vopseaua nu e jeleu
        bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .55; bu.inputs["Distance"].default_value = .018; L.new(M("MULTIPLY", m, M("ADD", .75, M("MULTIPLY", fi, .25))), bu.inputs["Height"]); L.new(bu.outputs[0], b.inputs["Normal"]); L.new(bu.outputs[0], b.inputs["Coat Normal"])

    def pune(s, mustata=0.0, ochelari=0.0):
        for v, k in zip(s.v, (mustata, ochelari)): v.outputs[0].default_value = float(k) * 1.02 if k > 0 else -.1


def pensula(L, B, coll, culoare, lung=1.45, nume="pensula"):
    """O pensulă groasă, de copil: coadă de lemn vopsită, inel de metal, smoc rotund. Vârful e în origine, coada urcă pe Z.
    Întoarce (goala de care e prinsă, materialul vopselei)."""
    e = bpy.data.objects.new(nume, None); coll.objects.link(e)

    def strung(n, pr, m, k=40):
        a = np.linspace(0, 2 * math.pi, k, endpoint=False); V = np.array([(r * math.cos(q), r * math.sin(q), z) for r, z in pr for q in a]); me = bpy.data.meshes.new(n); B.set_mesh(me, V, B.grid_faces(len(pr), k, True)); me.materials.append(m); o = L.obj(coll, n, me); o.parent = e; return o
    vop = bpy.data.materials.get(nume + "_vopsea") or L.mat(nume + "_vopsea", culoare, .16, .9, .12, .05); par = L.mat("par_pensula", (.93, .80, .58), .62, .1); inel = L.mat("inel_pensula", (.86, .87, .90), .22, .6); inel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .85; lemn = L.mat("coada_pensula", (.66, .335, .105), .30, .8)
    t = np.linspace(0, 1, 26); r = .150 * np.sin(np.clip(t * 1.22 + .0, 0, 1) * math.pi / 2) ** .62 * (1 - .22 * np.clip((t - .55) / .45, 0, 1)); strung(nume + "_varf", [(max(1e-3, a), .30 * q - .02) for a, q in zip(r, t)], vop)
    strung(nume + "_par", [(.118, .24), (.128, .30), (.118, .38), (.108, .43)], par); strung(nume + "_inel", [(.106, .40), (.122, .415), (.122, .47), (.114, .485), (.114, .535), (.122, .55), (.122, .60), (.112, .618), (.092, .624), (.06, .626)], inel)
    z = np.linspace(0, 1, 30); r = .072 + .030 * np.exp(-((z - .16) / .15) ** 2) - .020 * np.clip((z - .35) / .5, 0, 1) + .016 * np.exp(-((z - .93) / .07) ** 2); r[-4:] *= np.array([.97, .84, .58, .02]); strung(nume + "_coada", [(a, .60 + (lung - .60) * q) for a, q in zip(r, z)], lemn); return e, vop


def nas(L, coll, r=.135):
    """Nasul roșu de clovn: o bilă lucioasă."""
    return L.obj(coll, "nas_rosu", L.ball_mesh("nas_rosu", r, L.mat("nas_rosu", ROSU, .16, 1.0, .25, .05), 48))


class OchiPictati:
    """Ochi deschiși, pictați pe pleoapele închise: Blup doarme, dar pare că se uită țintă. Desenul e făcut din unghiurile ochiului
    („pl” din blup.py: unde stă fiecare punct al pleoapei când ochiul e închis), așa că urcă odată cu pleoapa. Cere `lidjos = 1`, ca
    pleoapa închisă să acopere tot ochiul. Vopseaua e mată, cu marginea puțin tremurată și cu urme de pensulă."""

    def __init__(s, b):
        m = b.mat.copy(); m.name = b.mat.name + "_pleoape"; b.parts["ple"].data.materials[0] = m; N, L = m.node_tree.nodes, m.node_tree.links; bs = N["Principled BSDF"]

        def M(op, *a):
            q = N.new("ShaderNodeMath"); q.operation = op
            for i, x in enumerate(a):
                if hasattr(x, "node"): L.new(x, q.inputs[i])
                else: q.inputs[i].default_value = x
            return q.outputs[0]

        def pas(x, a, e): q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Min"].default_value = a; q.inputs["From Max"].default_value = e; L.new(x, q.inputs["Value"]); return q.outputs[0]

        def amestec(f, a, c):
            q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; L.new(f, q.inputs[0])
            for x, i in ((a, 6), (c, 7)):
                if hasattr(x, "node"): L.new(x, q.inputs[i])
                else: q.inputs[i].default_value = (*x, 1)
            return q.outputs[2]

        def zgomot(sc, mp=None, det=1):
            q = N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = sc; q.inputs["Detail"].default_value = det
            if mp: w = N.new("ShaderNodeMapping"); w.inputs["Scale"].default_value = mp; L.new(nz.outputs[0], w.inputs["Vector"]); L.new(w.outputs[0], q.inputs["Vector"])
            else: L.new(nz.outputs[0], q.inputs["Vector"])
            return q.outputs["Fac"]
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "pl"; nz = N.new("ShaderNodeVectorMath"); nz.operation = "NORMALIZE"; L.new(at.outputs["Vector"], nz.inputs[0]); sp = N.new("ShaderNodeSeparateXYZ"); L.new(nz.outputs[0], sp.inputs[0])

        def unghi(d):
            q = N.new("ShaderNodeVectorMath"); q.operation = "DOT_PRODUCT"; L.new(nz.outputs[0], q.inputs[0]); d = np.array(d, float); q.inputs[1].default_value = tuple(d / np.linalg.norm(d)); return M("ARCCOSINE", q.outputs["Value"])
        tr = M("MULTIPLY", M("SUBTRACT", zgomot(1.7, None, 0), .5), .15); a = M("ADD", unghi((0, -1, 0)), tr)
        ov = M("ADD", M("SQRT", M("ADD", M("POWER", M("DIVIDE", sp.outputs[0], .945), 2.0), M("POWER", M("DIVIDE", M("SUBTRACT", sp.outputs[2], .005), .925), 2.0))), M("MULTIPLY", tr, .9)); fata = pas(sp.outputs[1], .10, -.06)
        dungi = zgomot(5.0, (1.0, 1.0, 5.5), 2); raze_ = zgomot(2.2, (1.0, 1.0, 4.0), 0)
        alb = amestec(pas(dungi, .40, .66), (.86, .88, .93), (.97, .97, .99)); iris = amestec(pas(sp.outputs[2], .45, -.62), (.075, .010, .036), (.86, .17, .235)); iris = amestec(M("MULTIPLY", pas(raze_, .46, .66), .26), iris, (.95, .27, .29))
        c = amestec(pas(a, .805, .770), alb, amestec(pas(a, .715, .650), (.028, .004, .016), iris)); c = amestec(pas(a, .485, .445), c, (.007, .002, .006))
        lum = M("MAXIMUM", pas(M("ADD", unghi((-.40, -1, .50)), M("MULTIPLY", tr, .7)), .262, .228), pas(M("ADD", unghi((.36, -1, -.36)), M("MULTIPLY", tr, .5)), .126, .098)); c = amestec(lum, c, (1.0, 1.0, 1.0)); contur = M("MULTIPLY", pas(ov, .950, .972), pas(ov, 1.030, 1.005)); c = amestec(contur, c, (.115, .008, .034))
        mk = M("MULTIPLY", pas(ov, 1.030, 1.000), fata); mg = bs.inputs["Base Color"].links[0].from_node; piele = mg.inputs[6].links[0].from_socket; q = amestec(mk, piele, c); L.new(q, mg.inputs[6])
        ss = bs.inputs["Subsurface Weight"].links[0].from_socket; L.new(M("MULTIPLY", ss, M("SUBTRACT", 1.0, M("MULTIPLY", mk, .9))), bs.inputs["Subsurface Weight"]); L.new(M("ADD", .28, M("MULTIPLY", mk, .30)), bs.inputs["Roughness"]); L.new(M("MULTIPLY", .75, M("SUBTRACT", 1.0, M("MULTIPLY", mk, .85))), bs.inputs["Coat Weight"]); L.new(M("ADD", .17, M("MULTIPLY", mk, .12)), bs.inputs["Emission Strength"])
        bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .45; bu.inputs["Distance"].default_value = .016; L.new(M("MULTIPLY", mk, M("ADD", .75, M("MULTIPLY", dungi, .35))), bu.inputs["Height"]); L.new(bu.outputs[0], bs.inputs["Normal"]); L.new(bu.outputs[0], bs.inputs["Coat Normal"])
