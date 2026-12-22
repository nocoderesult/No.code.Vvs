"""Piața lui Blup, construită din cod: lăzi de lemn în trepte, tejghea, copertine în dungi, tarabe și copaci în spate.
Fructele sunt din același jeleu ca Blup și au exact forma corpului lui, îmbrăcat în fruct: așa se poate ascunde printre ele."""
from __future__ import annotations

import math

import numpy as np
from scipy.interpolate import PchipInterpolator

F = np.float32
H = 1.95  # înălțimea lui Blup în repaus
JOS = -2.3  # solul, față de tejghea
CUL = {"capsuna": (.80, .006, .012), "portocala": (1.0, .215, .0), "pepene": (.16, .50, .05), "bol": (1.0, .085, .25)}
DUNGA = (.010, .115, .016)
ASCUNSE = [(l, np.array([[l * .30, 0, .80], [l * .34, 0, .86]]), np.array([.05, .05]), ()) for l in (1, -1)]  # mânuțele, strânse în corp


# ---------------------------------------------------------------- formele
# silueta bolului (raza, înălțimea), punct cu punct în locul celei din blup.PROF: perete, buză, scobitură. Pornește de la BAZA,
# ca fața să rămână unde e la Blup
BAZA = .24
BOL = np.array([(0, .24), (.56, .24), (.80, .30), (.99, .60), (1.12, 1.06), (1.21, 1.52), (1.245, 1.80), (1.145, 1.80), (.90, 1.50), (.48, 1.36), (0, 1.33)], F)


def forma(chei, zs=1.0):
    """Costumul: raza corpului înmulțită pe înălțime, corpul scurtat."""
    m = PchipInterpolator(*zip(*chei))

    def post(v, sz=1.0, k=1.0):
        w = np.array(v, float)
        if k <= 0 or not len(w): return w
        u = np.clip(w[:, 2] / (H * sz), 0, 1.15); q = 1 + (m(np.minimum(u, 1.0)) - 1) * k; w[:, 0] *= q; w[:, 1] *= q
        w[:, 2] *= 1 + (zs - 1) * k; return w
    return post


FORME = {
    "capsuna": forma(((0, .34), (.12, .56), (.30, .84), (.50, 1.02), (.68, 1.13), (.85, 1.22), (1, 1.20))),
    "portocala": forma(((0, .36), (.12, .68), (.30, .89), (.50, 1.0), (.70, 1.06), (.85, 1.08), (1, 1.04))),
    "pepene": forma(((0, .42), (.12, .74), (.30, .96), (.50, 1.09), (.70, 1.15), (.85, 1.16), (1, 1.10)), .93)}


def varf(B):
    """Înălțimea creștetului la raza r (corpul în repaus)."""
    p = B.smooth_poly(B.PROF); s = p[p[:, 1] > 1.0][::-1]; return lambda r: np.interp(r, s[:, 0], s[:, 1])


def seminte(B):
    """Semințele căpșunii: pe rânduri, așezate pe piele. Întoarce centrele, axele (lat, sus, normală) și fața de care țin."""
    C, A = [], []
    for j, z in enumerate((.27, .47, .67, .87, 1.07, 1.27, 1.47, 1.65)):
        r = float(np.interp(z, B.smooth_poly(B.PROF)[:, 1][60:], B.smooth_poly(B.PROF)[:, 0][60:])); n = max(5, int(round(2 * math.pi * r / .47)))
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (j % 2)) / n; d = np.array([math.sin(a), -math.cos(a) * B.YK]); lo, hi = .2, 1.4
            for _ in range(24):
                m = (lo + hi) / 2; lo, hi = (m, hi) if B.sd_body(*[np.array([q], F) for q in (d[0] * m, d[1] * m, z)])[0] < 0 else (lo, m)
            p = np.array([d[0] * lo, d[1] * lo, z]); e = .02; g = np.array([float(B.sd_body(*[np.array([p[k] + (e if k == t else 0)], F) for k in range(3)])[0] - B.sd_body(*[np.array([p[k] - (e if k == t else 0)], F) for k in range(3)])[0]) for t in range(3)])
            nn = g / np.linalg.norm(g); lat = np.cross((0, 0, 1.0), nn); lat /= np.linalg.norm(lat); C.append(p); A.append((lat, np.cross(nn, lat), nn))
    C, A = np.array(C), np.array(A); f = C[:, 1] < -.2; x, z = C[:, 0], C[:, 2]
    zona = np.stack([f & (np.abs(x + .315) < .40) & (np.abs(z - 1.28) < .47), f & (np.abs(x - .315) < .40) & (np.abs(z - 1.28) < .47), f & (np.abs(x) < .46) & (z > .40) & (z < 1.02)], 1)
    return C, A, zona


def sfera(nu=10, nv=6):
    """O sferă mică: puncte și fețe."""
    V = [(0, 0, 1)] + [(math.sin(math.pi * j / nv) * math.cos(2 * math.pi * i / nu), math.sin(math.pi * j / nv) * math.sin(2 * math.pi * i / nu), math.cos(math.pi * j / nv)) for j in range(1, nv) for i in range(nu)] + [(0, 0, -1)]
    f = [(0, 1 + i, 1 + (i + 1) % nu) for i in range(nu)]; n = len(V) - 1
    for j in range(nv - 2):
        for i in range(nu): a, b = 1 + j * nu + i, 1 + j * nu + (i + 1) % nu; f += [(a, a + nu, b + nu), (a, b + nu, b)]
    f += [(n, n - nu + (i + 1) % nu, n - nu + i) for i in range(nu)]; return np.array(V), np.array(f, np.int32)


def boabe(C, A, k):
    """Semințele ca o singură plasă: picături lunguiețe, pe jumătate în piele; k = mărimea fiecăreia."""
    U, f = sfera(); u = U * (.034, .062, .024); u[:, 0] *= 1 - .35 * U[:, 1]
    V = C[:, None] + (u[None, :, 0, None] * A[:, None, 0] + u[None, :, 1, None] * A[:, None, 1] + u[None, :, 2, None] * A[:, None, 2]) * np.asarray(k)[:, None, None]
    return V.reshape(-1, 3), np.vstack([f + i * len(U) for i in range(len(C))])


def frunza(fi, L, lat, z0, curl, nt=9, nl=5, taper=.35, start=.05, pliu=.05):
    """O frunză lipită de creștet: pleacă din mijloc spre unghiul fi și se răsucește la vârf. z0(r) = pielea."""
    V, f = [], []
    for i in range(nt):
        t = i / (nt - 1); r = start + (L - start) * t; w = lat * max(.02, math.sin(math.pi * min(1, .12 + .88 * t)) ** .75) * (1 - taper * t)
        for j in range(nl): q = (j / (nl - 1) - .5) * 2; x, y = r * math.cos(fi) - q * w * math.sin(fi), r * math.sin(fi) + q * w * math.cos(fi); V.append((x, y, float(z0(math.hypot(x, y))) + .030 + curl * t * t + pliu * abs(q) * w / lat))
    for i in range(nt - 1):
        for j in range(nl - 1): a = i * nl + j; f += [(a, a + nl, a + nl + 1), (a, a + nl + 1, a + 1)]
    return np.array(V), np.array(f, np.int32)


def codita(P, r, n=9):
    """O codiță: tub pe punctele P, cu capătul rotunjit."""
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; r = np.broadcast_to(r, len(P)).astype(float); a = np.linspace(0, 2 * math.pi, n, endpoint=False); V = []; N0 = np.cross(T[0], (0, 1.0, .2)); N0 /= np.linalg.norm(N0)
    for p, t, q in zip(P, T, r): N0 = N0 - t * (N0 @ t); N0 /= np.linalg.norm(N0); b = np.cross(t, N0); V.append(p + q * (np.cos(a)[:, None] * N0 + np.sin(a)[:, None] * b))
    V.append(np.repeat((P[-1] + T[-1] * r[-1] * .5)[None], n, 0)); V = np.vstack(V); k = len(P) + 1
    return V, np.array([q for i in range(k - 1) for j in range(n) for q in ((i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n))], np.int32)


def uneste(parti):
    V, f, n = [], [], 0
    for v, q in parti: V.append(np.asarray(v, float)); f.append(np.asarray(q, np.int32) + n); n += len(v)
    return np.vstack(V), np.vstack(f)


def palarie(B, fel):
    """Codița și frunzele fructului, în spațiul corpului în repaus (se deformează odată cu el)."""
    z0 = varf(B)
    if fel == "capsuna": return uneste([frunza(2 * math.pi * j / 8 + .15 * math.sin(3 * j), .74 + .10 * math.sin(5.1 * j + 1), .235, z0, .16 + .05 * math.sin(2.3 * j)) for j in range(8)] + [codita([(0, 0, 1.93), (.01, 0, 2.03), (.04, .01, 2.13), (.10, .02, 2.22)], (.062, .052, .048, .055))])
    if fel == "portocala":
        z1 = lambda r: 2.02 + .55 * r + .10 * math.sin(3 * r)  # noqa: E731
        return uneste([frunza(2 * math.pi * j / 5 + .3, .20, .075, z0, .015, taper=.1) for j in range(5)] + [codita([(0, 0, 1.93), (.0, 0, 2.02), (.03, 0, 2.10)], (.050, .042, .045))] + [frunza(-.35, .78, .21, z1, -.10, taper=.05, start=.02, pliu=.07), frunza(2.65, .52, .16, z1, -.06, taper=.05, start=.02, pliu=.06)])
    if fel == "pepene": return uneste([codita([(.05 * t * math.cos(7.2 * t) + .10 * t, .05 * t * math.sin(7.2 * t), 1.92 + .17 * math.sin(min(1.0, t) * 1.5) + .10 * max(0, t - 1)) for t in np.linspace(0, 2.2, 26)], np.linspace(.060, .034, 26))])
    return np.zeros((0, 3)), np.zeros((0, 3), np.int32)


# ---------------------------------------------------------------- coaja (se pune înainte de cerneala din amestec.py)
def coaja(mat):
    """Desenul fructelor pe jeleu: dungile pepenelui („DUNGI”) și porii portocalei („PORI”), calculate pe corpul în repaus."""
    N, K = mat.node_tree.nodes, mat.node_tree.links; cul = N["CUL"]; dst = [q.to_socket for q in cul.outputs[0].links]; b = N["Principled BSDF"]

    def val(n, v): q = N.new("ShaderNodeValue"); q.name = n; q.outputs[0].default_value = v; return q.outputs[0]

    def m(op, *a):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, x in enumerate(a):
            if hasattr(x, "node"): K.new(x, q.inputs[i])
            else: q.inputs[i].default_value = x
        return q.outputs[0]
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; sep = N.new("ShaderNodeSeparateXYZ"); K.new(at.outputs["Vector"], sep.inputs[0]); x, y, z = sep.outputs
    no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 2.3; no.inputs["Detail"].default_value = 1.5; K.new(at.outputs["Vector"], no.inputs["Vector"]); nz = m("SUBTRACT", no.outputs["Fac"], .5)
    a = m("ARCTAN2", x, m("MULTIPLY", y, -1.0)); s = m("SINE", m("ADD", m("MULTIPLY", a, 8.0), m("ADD", m("MULTIPLY", nz, 6.5), m("MULTIPLY", m("SINE", m("MULTIPLY", z, 9.0)), .35))))
    mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = .02; mr.inputs["From Max"].default_value = .42; K.new(s, mr.inputs["Value"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
    K.new(m("MULTIPLY", mr.outputs[0], val("DUNGI", 0.0)), mx.inputs[0]); K.new(cul.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*DUNGA, 1)
    r2 = m("SQRT", m("ADD", m("MULTIPLY", x, x), m("MULTIPLY", m("MULTIPLY", y, y), 1.156))); ib = m("MAXIMUM", m("GREATER_THAN", z, 1.685), m("MULTIPLY", m("GREATER_THAN", z, 1.28), m("LESS_THAN", r2, 1.10))); mb = N.new("ShaderNodeMix"); mb.data_type = "RGBA"
    K.new(m("MULTIPLY", ib, val("BUZA", 0.0)), mb.inputs[0]); K.new(mx.outputs[2], mb.inputs[6]); mb.inputs[7].default_value = (.93, .90, .86, 1)
    for t in dst: K.new(mb.outputs[2], t)
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 15; K.new(at.outputs["Vector"], vo.inputs["Vector"]); bu = N.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = .030; K.new(m("MULTIPLY", val("PORI", 0.0), .32), bu.inputs["Strength"]); q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"
    q.inputs["From Min"].default_value = .05; q.inputs["From Max"].default_value = .42; K.new(vo.outputs["Distance"], q.inputs["Value"]); K.new(q.outputs[0], bu.inputs["Height"]); K.new(bu.outputs[0], b.inputs["Normal"])


# ---------------------------------------------------------------- piața
def lemn(bpy, name, a, b, sc=1.0):
    """Lemn cu fibră, puțin altfel pe fiecare scândură."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = .55; p.inputs["Coat Weight"].default_value = .15; p.inputs["Coat Roughness"].default_value = .3
    tc = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo"); mp = N.new("ShaderNodeVectorMath"); mp.operation = "MULTIPLY_ADD"; mp.inputs[1].default_value = (.55 * sc, 7 * sc, 7 * sc); K.new(tc.outputs["Object"], mp.inputs[0]); cb = N.new("ShaderNodeCombineXYZ"); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 40; K.new(oi.outputs["Random"], mu.inputs[0]); K.new(mu.outputs[0], cb.inputs[0]); K.new(mu.outputs[0], cb.inputs[1]); K.new(cb.outputs[0], mp.inputs[2])
    no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.6; no.inputs["Detail"].default_value = 3; no.inputs["Distortion"].default_value = .6; K.new(mp.outputs[0], no.inputs["Vector"]); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = .32, .68; e[0].color, e[1].color = (*a, 1), (*b, 1); K.new(no.outputs["Fac"], r.inputs[0])
    hs = N.new("ShaderNodeHueSaturation"); mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = .84; mr.inputs["To Max"].default_value = 1.14; K.new(oi.outputs["Random"], mr.inputs["Value"]); K.new(mr.outputs[0], hs.inputs["Value"]); K.new(r.outputs[0], hs.inputs["Color"]); K.new(hs.outputs[0], p.inputs["Base Color"])
    bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .12; bu.inputs["Distance"].default_value = .02; K.new(no.outputs["Fac"], bu.inputs["Height"]); K.new(bu.outputs[0], p.inputs["Normal"]); return m


def copertina(coll, L, x, y, z, lat, ad, cad, ma, mb, n=10):
    """Copertină în dungi, cu marginea în semicercuri: pornește de la (y, z) în spate și coboară „cad” spre cameră."""
    V, f, M = [], [], []
    for i in range(n):
        x0, x1 = -lat / 2 + lat * i / n, -lat / 2 + lat * (i + 1) / n; k = len(V); nt = 8
        for j in range(nt + 1): t = j / nt; V += [(x0, -ad * t, -cad * t - .22 * math.sin(math.pi * t)), (x1, -ad * t, -cad * t - .22 * math.sin(math.pi * t))]
        for j in range(nt): a = k + 2 * j; f.append((a, a + 1, a + 3, a + 2)); M.append(i % 2)
        c, r, zz = (x0 + x1) / 2, (x1 - x0) / 2, -cad; k = len(V); V += [(x0, -ad - .02, zz), (x1, -ad - .02, zz), (x1, -ad - .04, zz - .42)] + [(c + r * math.cos(q), -ad - .04, zz - .42 - r * .80 * math.sin(q)) for q in np.linspace(0, math.pi, 12)[1:-1]] + [(x0, -ad - .04, zz - .42)]; f.append(tuple(range(k, len(V)))); M.append(i % 2)
    me = L.mesh("copertina", V, f, ma); me.materials.append(mb); me.polygons.foreach_set("material_index", np.array(M, np.int32)); me.update(); o = L.obj(coll, "copertina", me, (x, y, z)); s = o.modifiers.new("g", "SOLIDIFY"); s.thickness = .05; return o


def asternut(coll, L, x, lat, rand, dy, dz, y0, m, rng, paie=False):
    """Patul de sub fructe: frunze dese (sau paie) pe o scândură în pantă."""
    ad = dy * rand; V, f = [], []; n = 900 if paie else 520; s_ = np.array([(0, 0), (.26, .16), (.42, .45), (.34, .78), (0, 1.0), (-.34, .78), (-.42, .45), (-.26, .16)])
    for _ in range(n):
        px, u = rng.uniform(-lat / 2, lat / 2), rng.uniform(0, 1); a = rng.uniform(0, 2 * math.pi); c = np.array([px, y0 + ad * u, dz * rand * u - .02 + rng.uniform(0, .16)]); k = len(V); w, h = (.022, .62) if paie else (.30, .52); e = np.array([1, 0, 0]), np.array([0, math.cos(math.atan2(dz, dy)), math.sin(math.atan2(dz, dy))]); q = rng.uniform(.7, 1.2); up = rng.uniform(-.12, .34)
        for sx, sy in ((np.array([(-1, 0), (1, 0), (1, 1), (-1, 1)]) if paie else s_)): g = np.array([sx * w * math.cos(a) - (sy - .5) * h * math.sin(a), sx * w * math.sin(a) + (sy - .5) * h * math.cos(a)]) * q; V.append(c + e[0] * g[0] + e[1] * g[1] + np.array([0, -.3, 1]) * (up * abs(sy - .5) * h - .10 * abs(sx) * w))
        f.append(tuple(range(k, len(V))))
    at = np.repeat(rng.uniform(0, 1, n), 4 if paie else 8); L.obj(coll, "asternut", L.mesh("asternut", V, f, m, at), (x, 0, 0)); Lg = math.hypot(ad, dz * rand); L.obj(coll, "fund_lada", L.rbox(lat + .1, Lg, .08, m, .01), (x, y0 + ad / 2, dz * rand / 2 - .09), (math.atan2(dz, dy), 0, 0))


def lada(coll, L, x, lat, rand, dy, dz, y0, m):
    """Ladă în trepte: scânduri în față, pereți pe pantă, spate înalt. lat = lățimea interioară."""
    ad = dy * rand; a = math.atan2(dz, dy); X = lat / 2 + .10; g = .11
    for z, h in ((.24, .40), (.70, .36)): L.obj(coll, "scandura", L.rbox(lat + .62, g, h, m, .035), (x, y0 - .10, z))
    for s in (-1, 1):
        L.obj(coll, "stalp", L.rbox(.20, .20, 1.10, m, .04), (x + s * X, y0 - .02, .52))
        for q in (.18, .62): Lg = ad / math.cos(a) + .25; L.obj(coll, "scandura", L.rbox(Lg, g, .38, m, .035), (x + s * (X + .03), y0 + ad / 2 - .05, dz * rand / 2 + q + .12), (0, -a, math.pi / 2))
        L.obj(coll, "captuseala", L.rbox(ad / math.cos(a) + .2, .05, 1.0, m, .01), (x + s * (X + .10), y0 + ad / 2 - .05, dz * rand / 2 + .42), (0, -a, math.pi / 2))  # fără ea se vede cerul printre scânduri
    for i in range(3): L.obj(coll, "scandura", L.rbox(lat + .5, g, .42, m, .035), (x, y0 + ad + .1, dz * rand - .10 + .47 * i))
    L.obj(coll, "captuseala", L.rbox(lat + .44, .05, 1.36, m, .01), (x, y0 + ad + .17, dz * rand + .37))


def taraba(coll, L, x, y, rz, ma, mb, lemn_, bile, rng):
    """O tarabă din spate (se vede în ceață): tejghea, stâlpi, copertină și lăzi cu fructe."""
    import bpy
    e = bpy.data.objects.new("taraba", None); coll.objects.link(e); e.location = (x, y, JOS); e.rotation_euler = (0, 0, rz); q = []
    q.append(L.obj(coll, "t", L.rbox(4.6, 1.7, 1.25, lemn_, .06), (0, 0, .62)))
    for s in (-1, 1): q.append(L.obj(coll, "t", L.rbox(.14, .14, 4.4, lemn_, .03), (s * 2.35, .7, 2.2))); q.append(L.obj(coll, "t", L.rbox(.14, .14, 3.5, lemn_, .03), (s * 2.35, -1.0, 1.75)))
    q.append(copertina(coll, L, 0, .85, 4.5, 5.2, 2.5, .95, ma, mb, 8)); me = L.bpy.data.meshes.get("bila_t") or L.ball_mesh("bila_t", 1, None, 16)
    if not me.materials: me.materials.append(bile[0])
    for i in range(3):
        for j in range(11): o = L.obj(coll, "t", me, (-1.45 + 1.45 * i + rng.uniform(-.5, .5), rng.uniform(-.55, .45), 1.40 + rng.uniform(0, .22)), sc=.22); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = bile[(i + int(x)) % len(bile)]; q.append(o)
    for o in q: o.parent = e
    return e


def casuta(coll, L, x, y, w, h, hr, rz, per, aco, alb, geam, obl):
    """Căsuță de poveste, cu frontonul spre noi: pereți, acoperiș cu streașină, ferestre cu obloane, un ochi rotund în pod."""
    import bpy
    d, a, b = 4.6, w / 2, math.atan2(hr, w / 2); e = bpy.data.objects.new("casuta", None); coll.objects.link(e); e.location = (x, y, JOS); e.rotation_euler = (0, 0, rz)
    def pune(me, loc, rot=(0, 0, 0), k=1.0): o = L.obj(coll, "casuta_p", me, loc, rot, k); o.parent = e
    c = [(-a, 0), (a, 0), (a, h), (0, h + hr), (-a, h)]; V = [(px, sy * d / 2, pz) for sy in (-1, 1) for px, pz in c]; pune(L.mesh("perete_c", V, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), *((i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5))], per), (0, 0, 0))
    lg = math.hypot(a, hr) + .55
    for s in (-1, 1): pune(L.rbox(lg, d + .9, .26, aco, .08), (s * (lg / 2 - .02) * math.cos(b), 0, h + hr + .12 - lg / 2 * math.sin(b)), (0, s * b, 0))
    f0 = -d / 2 - .04; rama, st, ob_, br = L.rbox(1.12, .12, 1.42, alb, .05), L.rbox(.86, .08, 1.14, geam, .03), L.rbox(.40, .10, 1.42, obl, .04), L.rbox(.86, .10, .09, alb, .02)
    for z in (h - 1.25, h - 3.35):
        for s in (-1, 1): X = s * w * .245; pune(rama, (X, f0, z)); pune(st, (X, f0 - .05, z)); pune(br, (X, f0 - .08, z)); [pune(ob_, (X + q * .80, f0 - .02, z)) for q in (-1, 1)]
    pune(L.ball_mesh("ochi_pod_r", .56, alb, 24), (0, f0 + .12, h + hr * .36), (0, 0, 0), (1, .35, 1)); pune(L.ball_mesh("ochi_pod", .42, geam, 24), (0, f0 + .02, h + hr * .36), (0, 0, 0), (1, .35, 1)); pune(L.rbox(.62, .62, 1.5, obl, .06), (a * .52, .6, h + hr * .72))


def decor(sc, L, PAS, n=4):
    """Tot ce nu se mișcă: cer, soare, sol, copaci, case, tarabe, tejghea. Tarabele lui Blup stau la x = 0, PAS, 2·PAS…
    Lumea se repetă exact la n·PAS: camera poate alerga la nesfârșit spre dreapta, iar tăietura ascunsă nu se vede."""
    import bpy
    c = sc.collection; rng = np.random.default_rng(5); T = PAS * n; mid = PAS * (n - 1) / 2; L.sky(sc, 1.05)

    def repeta(ob, ks=(-1, 1, 2)):
        for o in ob:
            for k in ks: q = o.copy(); q.location.x += k * T; c.objects.link(q)
    nou = lambda n0, *cu: sorted((o for o in set(c.objects) - n0 if not cu or o.name.startswith(cu)), key=lambda o: o.name)  # noqa: E731
    L.obj(c, "sol", L.mesh("sol", [(mid + 190 * math.cos(a), 190 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)], [tuple(range(64))], L.mat("sol", (.13, .38, .035), .9, 0)), (0, 0, JOS - .01))
    L.obj(c, "alee", L.rbox(T + 90, 15.0, .04, L.mat("alee", (.78, .58, .40), .85, 0), .01), (mid, 9.5, JOS))
    m1, m2 = L.mat("deal", (.22, .56, .07), .9, 0), L.mat("deal2", (.33, .66, .20), .9, 0); n0 = set(c.objects)
    for x, y, r, h, m in ((0, 58, 19, 8.5, m1), (T * .5, 62, 22, 10.5, m1), (T * .25, 78, 24, 13, m2), (T * .75, 80, 21, 12, m2)): L.obj(c, "deal", L.ball_mesh("deal", 1, m, 64), (x, y, JOS - .4), (0, 0, 0), (r, r * .5, h))
    repeta(nou(n0), (-2, -1, 1, 2, 3)); n0 = set(c.objects); L.clouds(c); no = nou(n0)
    for i, o in enumerate(no):
        if i < 3: o.location = ((4.5, 18.5, 30.5)[i] * T / 36, (62, 70, 66)[i], (15.4, 17.6, 14.6)[i]); o.scale = ((4.3, 3.6, 2.9)[i],) * 3
        else: o.location.z = -900
    repeta(no[:3], (-2, -1, 1, 2, 3)); n0 = set(c.objects); L.trees(c, rng); cop, tru, tuf = (nou(n0, q) for q in ("copac", "trunchi", "tufis")); na = 9
    for i in range(na):
        x, y, k = (i + .5) * T / na + rng.uniform(-.9, .9), 21 + 5.5 * (i % 3) + rng.uniform(-1, 1), rng.uniform(1.0, 1.45)
        for o in (cop[i], tru[i]): o.location = (x, y, JOS + 3.3 * k); o.scale = (k,) * 3
    for i in range(6): tuf[i].location = ((i + .3) * T / 6, 17.4 + (i % 2), JOS); tuf[i].scale = (1.3,) * 3
    for o in (*cop[na:], *tru[na:], *tuf[6:]): o.location.z = -900
    repeta([*cop[:na], *tru[:na], *tuf[:6]])
    alb = L.mat("panza_alba", (.93, .91, .86), .8, 0); ge = L.mat("geam_c", (.30, .62, .90), .15, .9); per = [L.mat("perete_" + q, v, .8, 0) for q, v in dict(crem=(.95, .80, .55), menta=(.46, .78, .62), galben=(1.0, .68, .24), cer=(.45, .70, .92), alb=(.92, .88, .80)).items()]
    aco = [L.mat("acop_" + q, v, .6, .15) for q, v in dict(coral=(.90, .13, .08), albastru=(.05, .22, .72), verde=(.05, .38, .24), mov=(.30, .12, .55)).items()]; ob = [L.mat("oblon_" + q, v, .6, .15) for q, v in dict(verde=(.05, .42, .30), rosu=(.80, .08, .06), albastru=(.05, .25, .70)).items()]
    CS = ((0, 0, 0, 5.4, 6.4, 3.0), (1, 1, 1, 4.8, 7.3, 2.7), (2, 2, 0, 5.6, 5.9, 3.2), (3, 0, 2, 4.9, 6.9, 2.8), (4, 3, 0, 5.5, 6.2, 3.1), (1, 0, 1, 4.7, 7.2, 2.9))
    for k in range(-1, 3):  # casele satului, una lângă alta, ca într-o piațetă
        for i, (p_, a_, o_, w, h, hr) in enumerate(CS): casuta(c, L, (i + .35) * T / 6 + k * T, 35 + 1.6 * (i % 2), w, h, hr, .10 * (-1) ** i, per[p_], aco[a_], alb, ge, ob[o_])
    L.light(sc, c, "SUN", 4.3, (-5, -8, 8.5), (0, 0, 0), col=(1, .93, .82), angle=.06)
    pz = {k: L.mat("panza_" + k, v, .8, 0) for k, v in dict(turcoaz=(.02, .52, .52), coral=(1.0, .17, .11), albastru=(.05, .28, .90), galben=(1.0, .52, .02), roz=(1.0, .22, .42)).items()}
    lz = lemn(bpy, "lemn_lada", (.42, .20, .065), (.80, .50, .22)); la = lemn(bpy, "lemn_deschis", (.62, .40, .20), (.86, .64, .38), .6)
    bile = [L.mat("bila_t_" + k, v, .3, .6) for k, v in dict(rosu=(.80, .01, .02), galben=(1.0, .60, .01), verde=(.15, .55, .05), portocaliu=(1.0, .22, .01), mov=(.30, .04, .55)).items()]; nt = 6
    for k in range(-1, 3):
        rt = np.random.default_rng(77)
        for i in range(nt): taraba(c, L, 1.4 + T / nt * i + k * T, 12.5 + 1.2 * (i % 2), .10 * (-1) ** i, pz[("galben", "roz", "turcoaz", "coral", "albastru", "roz")[i]], alb, la, bile, rt)
    # tejgheaua lungă, stâlpii dintre tarabe, copertinele și șorțul
    vop = L.mat("vopsea_tejghea", (.93, .88, .76), .5, .3); pas = T / 22; ob = L.rbox(pas - .04, 7.6, .20, la, .04); os = L.rbox(.24, .24, 12, vop, .05); L.obj(c, "fata_blat", L.rbox(T + 60, .12, 1.9, vop, .03), (mid, -2.30, -1.20)); cul = [pz[k] for k in ("turcoaz", "albastru", "coral", "galben")]
    for i in range(-12, 34): L.obj(c, "blat", ob, (pas * (i + .5), 1.4, -.12))
    for i in range(-2, n + 2): L.obj(c, "stalp_c", os, (PAS * (i + .5), 5.3, 3.7))
    for i in range(-1, n + 1): copertina(c, L, PAS * i, 5.6, 9.2, 8.6, 3.3, 1.55, cul[i % n], alb, 10)
    fst = [L.rbox(.90, .10, 1.7, m, .05) for m in (alb, *cul)]
    for i in range(-15, 56): X = -PAS / 2 + .90 * (i + .5); L.obj(c, "sort", fst[0 if i % 2 else 1 + int((X + PAS / 2) // PAS) % n], (X, -2.40, -1.10))  # în culorile copertinei
    fz, pa = L.mat("frunze_lada", (.055, .30, .022), .45, .25, vary=.55), L.mat("paie", (.86, .60, .20), .7, .05, vary=.30); return dict(alb=alb, pz=pz, lz=lz, la=la, vop=vop, fz=fz, pa=pa)
