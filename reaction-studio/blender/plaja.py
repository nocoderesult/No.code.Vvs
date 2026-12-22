"""Plaja lui Blup, construită din cod: nisip cu vălurele, mare turcoaz cu spumă care vine și pleacă, palmieri, umbrelă în
dungi, castel de nisip, minge, găletușă, o insulă și o barcă cu pânze. Axa Y negativă vine spre cameră; marea e în spate."""
from __future__ import annotations

import math

import numpy as np

import lume as L

F = np.float32
C = {"nisip": (.91, .66, .36), "nisip2": (.99, .80, .51), "nisip_ud": (.66, .47, .28), "castel": (.86, .62, .35), "trunchi": (.52, .31, .15), "frunza": (.13, .47, .035), "cocos": (.30, .15, .06),
     "corai": (1.0, .17, .13), "alb": (.94, .92, .88), "galben": (1.0, .56, .012), "albastru": (.02, .27, .88), "turcoaz": (.02, .56, .58), "mov": (.42, .16, .85)}
MAREA = -.30  # nivelul mării
VAL = 88  # cadre pentru un val care vine și pleacă: filmul are un număr întreg de valuri, ca reluarea să nu se vadă
CASTEL = (-1.42, .85)


def neted(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- nisipul
def nisip_z(x, y, groapa=0.0, raza=1.05):
    """Înălțimea nisipului: drept în mijloc, vălurele fine, coboară spre mare; „groapa” = cât s-a înfundat Blup în el."""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.sqrt(x * x + y * y); plat = neted(1.2, 2.4, r); z = -.46 * neted(3.0, 8.4, y)
    z = z + plat * (.050 * np.sin(x * .62 + 1.1) * np.sin(y * .47 + .4) + .022 * np.sin(x * 1.7 + y * 1.1)) + .0135 * (.25 + .75 * plat) * np.sin(10.5 * (y + .16 * np.sin(1.35 * x + .6) + .07 * np.sin(3.3 * x))) * (1 - neted(4.6, 6.2, y))
    z = z + .34 * neted(2.6, 6.5, np.abs(x)) * (1 - neted(1.5, 6.0, y)) * (1 + .35 * np.sin(y * .9 + x))
    if groapa: q = r / raza; z = z - groapa * np.exp(-q ** 4 * 1.4) + groapa * .42 * np.exp(-((q - 1.28) / .23) ** 2) * (1 + .25 * np.sin(9 * np.arctan2(y, x)) + .12 * np.sin(23 * np.arctan2(y, x)))
    return z


class Nisip:
    def __init__(s, coll):
        bpy = L.bpy; u = np.linspace(-1, 1, 261); s.X, s.Y = np.meshgrid(np.sign(u) * (np.abs(u) * 5.2 + np.abs(u) ** 5 * 40), np.concatenate([np.linspace(-14, -5.2, 24, endpoint=False), np.linspace(-5.2, 3.4, 190, endpoint=False), np.linspace(3.4, 9.6, 90)]), indexing="ij"); nx, ny = s.X.shape
        i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"); a = (i * ny + j).ravel(); f = np.concatenate([np.stack([a, a + ny, a + ny + 1], 1), np.stack([a, a + ny + 1, a + 1], 1)]).astype(np.int32)
        m = bpy.data.materials.new("nisip"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Specular IOR Level"].default_value = .25
        tc = N.new("ShaderNodeTexCoord"); n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 5; K.new(tc.outputs["Object"], n1.inputs["Vector"]); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = .32, .70; e[0].color, e[1].color = (*C["nisip"], 1), (*C["nisip2"], 1); K.new(n1.outputs["Fac"], r.inputs[0])
        ud = N.new("ShaderNodeAttribute"); ud.attribute_name = "ud"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(ud.outputs["Fac"], mx.inputs[0]); K.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*C["nisip_ud"], 1); K.new(mx.outputs[2], b.inputs["Base Color"])
        ro = N.new("ShaderNodeMapRange"); ro.inputs["To Min"].default_value = .92; ro.inputs["To Max"].default_value = .16; K.new(ud.outputs["Fac"], ro.inputs["Value"]); K.new(ro.outputs[0], b.inputs["Roughness"])
        n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 95; n2.inputs["Detail"].default_value = 2; K.new(tc.outputs["Object"], n2.inputs["Vector"]); bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .22; bu.inputs["Distance"].default_value = .012; K.new(n2.outputs["Fac"], bu.inputs["Height"]); K.new(bu.outputs[0], b.inputs["Normal"])
        s.me = bpy.data.meshes.new("nisip"); s.me.materials.append(m); s.f = f; s.g = None; s.pune(0.0, True); s.o = L.obj(coll, "nisip", s.me)

    def pune(s, groapa=0.0, prima=False, raza=1.05):
        if not prima and s.g == groapa: return
        s.g = groapa; V = np.stack([s.X, s.Y, nisip_z(s.X, s.Y, groapa, raza)], -1).reshape(-1, 3).astype(F)
        if prima:
            import blup as B
            ud = neted(4.9, 6.3, s.Y + .30 * np.sin(s.X * .9) + .16 * np.sin(s.X * 2.3 + 1)); B.set_mesh(s.me, V, s.f, {"ud": ud.ravel().astype(F)})
        else: s.me.vertices.foreach_set("co", V.ravel()); s.me.update()


# ---------------------------------------------------------------- marea
class Mare:
    """Apa: valuri care vin spre mal, turcoaz lângă nisip și albastră în larg, cu plasa de lumină a apei puțin adânci."""
    def __init__(s, coll):
        bpy = L.bpy; import blup as B
        s.B = B; v = np.linspace(0, 1, 170); s.y = 4.7 + 14 * v + 420 * v ** 5; u = np.linspace(-1, 1, 150); s.Y = np.repeat(s.y[None], len(u), 0); s.X = u[:, None] * (s.y[None] + 10) * .95; nx, ny = s.X.shape; i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"); a = (i * ny + j).ravel(); f = np.concatenate([np.stack([a, a + ny, a + ny + 1], 1), np.stack([a, a + ny + 1, a + 1], 1)]).astype(np.int32)
        m = bpy.data.materials.new("marea"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; ad = N.new("ShaderNodeAttribute"); ad.attribute_name = "ad"; r = N.new("ShaderNodeValToRGB"); cr = r.color_ramp; P = [(0, (.50, .93, .80)), (.10, (.16, .84, .76)), (.32, (.02, .62, .72)), (.62, (.008, .40, .72)), (1, (.006, .22, .60))]
        while len(cr.elements) < len(P): cr.elements.new(.5)
        for e, (q, c) in zip(cr.elements, P): e.position = q; e.color = (*c, 1)
        K.new(ad.outputs["Fac"], r.inputs[0]); tc = N.new("ShaderNodeTexCoord"); s.mp = mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, .62, 1); K.new(tc.outputs["Object"], mp.inputs["Vector"])
        no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.1; K.new(mp.outputs[0], no.inputs["Vector"]); ad2 = N.new("ShaderNodeVectorMath"); ad2.operation = "MULTIPLY_ADD"; ad2.inputs[1].default_value = (.55, .55, .55); K.new(no.outputs["Color"], ad2.inputs[0]); K.new(mp.outputs[0], ad2.inputs[2])
        vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 1.05; K.new(ad2.outputs[0], vo.inputs["Vector"]); st = N.new("ShaderNodeMapRange"); st.interpolation_type = "SMOOTHSTEP"; st.inputs["From Min"].default_value = .085; st.inputs["From Max"].default_value = .0; K.new(vo.outputs["Distance"], st.inputs["Value"])
        fa = N.new("ShaderNodeMapRange"); fa.inputs["From Min"].default_value = .03; fa.inputs["From Max"].default_value = .55; fa.inputs["To Min"].default_value = .62; fa.inputs["To Max"].default_value = 0; K.new(ad.outputs["Fac"], fa.inputs["Value"]); mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; K.new(st.outputs[0], mu.inputs[0]); K.new(fa.outputs[0], mu.inputs[1])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(mu.outputs[0], mx.inputs[0]); K.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.90, 1.0, .97, 1); K.new(mx.outputs[2], b.inputs["Base Color"]); K.new(mx.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .16
        b.inputs["Roughness"].default_value = .16; b.inputs["Specular IOR Level"].default_value = .45; n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 2.6; n2.inputs["Detail"].default_value = 3; K.new(mp.outputs[0], n2.inputs["Vector"]); bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .20; bu.inputs["Distance"].default_value = .10; K.new(n2.outputs["Fac"], bu.inputs["Height"]); K.new(bu.outputs[0], b.inputs["Normal"])
        s.me = bpy.data.meshes.new("marea"); s.me.materials.append(m); B.set_mesh(s.me, s.val(0), f, {"ad": np.clip(((s.Y - 5.2) / 60) ** .5, 0, 1).ravel().astype(F)}); s.o = L.obj(coll, "marea", s.me); s.o.visible_shadow = False
        sp = bpy.data.materials.new("spuma"); sp.use_nodes = True; b = sp.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.97, .99, 1, 1); b.inputs["Roughness"].default_value = .6; b.inputs["Emission Color"].default_value = (1, 1, 1, 1); b.inputs["Emission Strength"].default_value = .22
        s.sm = bpy.data.meshes.new("spuma"); s.sm.materials.append(sp); s.so = L.obj(coll, "spuma", s.sm); s.so.visible_shadow = False; s.pune(0)

    def nivel(s, f): return MAREA + .040 * math.sin(2 * math.pi * f / VAL)

    def val(s, f):
        w = 2 * math.pi * f / VAL; a = neted(5.5, 14, s.Y) * (1 - neted(60, 160, s.Y)); z = s.nivel(f) + a * (.075 * np.sin(1.05 * s.Y + .25 * np.sin(.5 * s.X) + 2 * w) + .05 * np.sin(.62 * s.Y - .35 * s.X + 3 * w)); return np.stack([s.X, s.Y, z], -1).reshape(-1, 3).astype(F)

    def pune(s, f):
        s.me.vertices.foreach_set("co", s.val(f).ravel()); s.me.update(); s.mp.inputs["Location"].default_value = (.35 * math.sin(2 * math.pi * f / VAL), -.5 * math.cos(2 * math.pi * f / VAL), .25 * math.sin(2 * math.pi * f / VAL))
        # spuma: fâșii albe pe linia unde apa întâlnește nisipul, și două valuri mici în urma ei
        V, Q, o = [], [], 0; x = np.linspace(-14, 14, 420)
        for k, (dy, la, ph) in enumerate(((0.0, .17, 0.0), (1.15, .085, 1.7), (2.5, .07, 3.1))):
            lv = s.nivel(f - 5 * k); y = np.full(x.shape, 6.0)
            for _ in range(6): y = y + (nisip_z(x, y) - lv) / .16  # unde nisipul e la nivelul apei
            w = 2 * math.pi * f / VAL; y = y + dy + (.13 * np.sin(1.15 * x + ph + w) + .07 * np.sin(2.9 * x + 2 * ph - w) + .03 * np.sin(7.1 * x + ph)) * (1 if k else .8); g = la * (.62 + .38 * np.sin(2.1 * x + ph + 2 * w) * np.sin(.8 * x + 2 * ph)) * (1 if k == 0 else np.clip(np.sin(.75 * x + 2.2 * ph + w) * 2.2, 0, 1)); n = 7
            for j in range(n): t = j / (n - 1); yy = y + g * (t - .35) * 2 + .018 * np.sin(17 * x + 5 * j) * (j in (0, n - 1)); z = (np.maximum(nisip_z(x, yy), lv) + .016 * math.sin(math.pi * t) + .004) if k == 0 else (np.full(x.shape, lv + .05 + .02 * math.sin(math.pi * t))); V.append(np.stack([x, yy, z], 1))
            for j in range(n - 1):
                a = o + j * len(x) + np.arange(len(x) - 1); Q += [np.stack([a, a + 1, a + len(x) + 1], 1), np.stack([a, a + len(x) + 1, a + len(x)], 1)]
            o += n * len(x)
        s.B.set_mesh(s.sm, np.vstack(V), np.vstack(Q).astype(np.int32))


# ---------------------------------------------------------------- palmierii
def trunchi(P, r0, r1, m, inele=26):
    """Trunchi curbat, cu inele: raza crește puțin și se strânge la fiecare inel."""
    n, k = inele * 5, 16; P = np.asarray(P, float); t = np.linspace(0, 1, n); s = np.linspace(0, 1, len(P)); from scipy.interpolate import CubicSpline
    Q = CubicSpline(s, P)(t); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N0 = np.cross(T, [0, 1.0, 0]); N0 /= np.linalg.norm(N0, axis=1)[:, None]; B0 = np.cross(T, N0); fr = (t * inele) % 1; r = (r0 + (r1 - r0) * t ** .8) * (1 + .13 * fr ** 2) * (1 + .55 * np.exp(-t * 16)); a = np.linspace(0, 2 * math.pi, k, endpoint=False)
    V = Q[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * N0[:, None] + np.sin(a)[None, :, None] * B0[:, None]); V = V.reshape(-1, 3); Fc = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    return L.mesh("trunchi_p", V, Fc, m, np.repeat(.15 + .75 * fr, k)), Q[-1], T[-1]


def coroana(m, seed=3, n=13, lung=2.35):
    """Coroana palmierului: frunze arcuite, fiecare cu foițele ei pe două rânduri."""
    rng = np.random.default_rng(seed); V, Fc, A = [], [], []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-.16, .16); sus = rng.uniform(.25, 1.05) if i % 3 else rng.uniform(-.25, .20); ln = lung * rng.uniform(.86, 1.08); d = np.array([math.cos(a), math.sin(a), 0]); lat = np.array([-d[1], d[0], 0]); t = np.linspace(0, 1, 30); R = np.array([d * ln * (q * .96) + np.array([0, 0, ln * (sus * q * .72 - (.72 + .30 * sus) * q ** 2.2)]) for q in t]); T = np.gradient(R, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; v0 = rng.uniform(.05, .45)
        for sg in (-1, 1):  # nervura: două fețe înguste
            for q in range(29): k = len(V); w = .030 * (1 - t[q]) + .006; V += [R[q] + lat * w * sg, R[q + 1] + lat * w * sg * .97, R[q + 1] + np.array([0, 0, .022]), R[q] + np.array([0, 0, .022])]; Fc.append((k, k + 1, k + 2, k + 3)); A += [v0 + .35] * 4
        for q in range(2, 30):
            for sg in (-1, 1):
                l = ln * .30 * math.sin(math.pi * min(1, t[q] * .86 + .14)) ** .7 * rng.uniform(.9, 1.08); e = lat * sg * .80 + T[q] * .52 + np.array([0, 0, .10]); e /= np.linalg.norm(e); w = T[q] * .036; k = len(V); p0 = R[q]; p1 = p0 + e * l * .5 + np.array([0, 0, -.035 * l]); p2 = p0 + e * l + np.array([0, 0, -.32 * l]); V += [p0 - w * .6, p0 + w * .6, p1 + w, p1 - w, p2]; Fc += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]; c = v0 + rng.uniform(0, .25); A += [c, c, c + .12, c + .12, c + .25]
    me = L.mesh("coroana_p", V, Fc, m, np.clip(A, 0, 1)); return me


def palmieri(coll):
    tr = L.mat("scoarta_p", C["trunchi"], .8, 0, vary=.42); fr = L.mat("frunza_p", C["frunza"], .38, .25, vary=.55); co = L.mat("cocos", C["cocos"], .55, .2); K = [coroana(fr, s) for s in (3, 8, 12)]; bm = L.ball_mesh("cocos", 1, co, 20); O = []
    for i, (P, sc) in enumerate((([(-3.35, 3.1, -.1), (-3.15, 3.15, 1.6), (-2.72, 3.1, 3.3), (-2.05, 3.0, 5.05)], 1.0), ([(4.1, 4.4, -.1), (3.98, 4.4, 1.9), (3.55, 4.35, 3.9), (2.75, 4.2, 5.95)], 1.06), ([(-5.3, 6.4, -.3), (-5.35, 6.4, 1.6), (-5.05, 6.3, 3.4), (-4.3, 6.2, 5.0)], .95), ([(6.9, 3.4, .1), (7.0, 3.4, 2.2), (6.8, 3.4, 4.2), (6.2, 3.3, 6.0)], 1.0))):
        me, top, T = trunchi(P, .20 * sc, .115 * sc, tr); O.append(L.obj(coll, "trunchi_p", me)); q = L.obj(coll, "coroana_p", K[i % 3], tuple(top + T * .05), (.10 * T[1], .28 * T[0], 1.3 * i), sc); O.append(q)
        for a in (.3, 2.3, 4.3): O.append(L.obj(coll, "cocos", bm, tuple(top + np.array([.17 * math.cos(a + i), .17 * math.sin(a + i), -.14])), (0, 0, 0), .13 * sc))
    return O


# ---------------------------------------------------------------- lucrurile de pe plajă
def umbrela(coll, x, y, inc=(.10, -.20), h=2.55, R=1.38):
    bpy = L.bpy; e = bpy.data.objects.new("umbrela", None); coll.objects.link(e); e.location = (x, y, nisip_z(x, y) - .1); e.rotation_euler = (inc[0], inc[1], 0); pus = lambda me, loc=(0, 0, 0): setattr(L.obj(coll, "umbrela_p", me, loc), "parent", e)
    pus(L.tube([(0, 0, 0), (0, 0, h + .16)], .036, L.mat("bat_umbrela", C["alb"], .35, .6), "bat", 14)); pus(L.ball_mesh("varf", .07, L.mat("varf", C["galben"], .3, 1.0), 20), (0, 0, h + .18)); n, rows = 96, 16; V, Fc = [], []
    for r in range(rows + 1):
        t = r / rows
        for i in range(n): a = 2 * math.pi * i / n; bur = abs(math.sin(a * 4)); rr = R * math.sin(t * 1.35) / math.sin(1.35) * (1 - .035 * (1 - bur) * t); V.append((rr * math.cos(a), rr * math.sin(a), h + .62 * (math.cos(t * 1.35) - 1) / (1 - math.cos(1.35)) + .030 * bur * t))
    for r in range(rows):
        for i in range(n): Fc.append((r * n + i, (r + 1) * n + i, (r + 1) * n + (i + 1) % n, r * n + (i + 1) % n))
    me = bpy.data.meshes.new("panza"); me.from_pydata(V, [], Fc); me.materials.append(L.cloth("panza_corai", C["corai"])); me.materials.append(L.cloth("panza_alba", C["alb"]))
    for p in me.polygons: p.material_index = (p.index % n) // 12 % 2; p.use_smooth = True
    o = L.obj(coll, "panza", me); o.parent = e; s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .02; return e


def minge(coll, r=.42):
    """Mingea de plajă: șase felii colorate, cu bumb alb la capete."""
    bpy = L.bpy; me = L.ball_mesh("minge_plaja", 1, None, 72)
    for k in ("alb", "corai", "alb", "galben", "alb", "albastru"): me.materials.append(L.mat("minge_" + k, C[k], .22, 1.0, .1, .05))
    for p in me.polygons: c = p.center; p.material_index = 0 if abs(c.z) > .965 else int(((math.atan2(c.y, c.x) / (2 * math.pi)) % 1) * 6) % 6; p.use_smooth = True
    o = L.obj(coll, "minge_plaja", me); o.scale = (r,) * 3; return o


def castel(coll, x=CASTEL[0], y=CASTEL[1], s=1.0):
    """Castelul de nisip: patru turnuri cu creneluri, zid cu poartă, turnul mare din mijloc și un steguleț."""
    bpy = L.bpy; m = L.mat("nisip_castel", C["castel"], .95, 0)
    N, K = m.node_tree.nodes, m.node_tree.links; no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 70; no.inputs["Detail"].default_value = 3; tc = N.new("ShaderNodeTexCoord"); K.new(tc.outputs["Object"], no.inputs["Vector"]); bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .55; bu.inputs["Distance"].default_value = .012; K.new(no.outputs["Fac"], bu.inputs["Height"]); K.new(bu.outputs[0], N["Principled BSDF"].inputs["Normal"])
    e = bpy.data.objects.new("castel", None); coll.objects.link(e); e.location = (x, y, float(nisip_z(x, y))); e.rotation_euler = (0, 0, .12); e.scale = (s,) * 3; pus = lambda me, loc=(0, 0, 0), rot=(0, 0, 0): setattr(L.obj(coll, "castel_p", me, loc, rot), "parent", e)

    def turn(r, h, dinti):
        pr = [(r * 1.10, 0), (r * 1.02, .03), (r * .94, h * .82), (r * 1.10, h * .88), (r * 1.10, h), (r * .80, h), (r * .80, h - .035), (.001, h - .035)]; n = 40; V = [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for q, z in pr for i in range(n)]; Fc = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(pr) - 1) for i in range(n)]; me = L.mesh("turn", V, Fc, m, smooth=False); d = L.rbox(r * .42, r * .30, .075, m, .012, "dinte"); return me, d, [(r * .95 * math.cos(2 * math.pi * i / dinti), r * .95 * math.sin(2 * math.pi * i / dinti), h + .025, 2 * math.pi * i / dinti + math.pi / 2) for i in range(dinti)]
    def pune(cx, cy, r, h, dinti, z=0):
        me, d, D = turn(r, h, dinti); pus(me, (cx, cy, z))
        for a, b, c, w in D: pus(d, (cx + a, cy + b, z + c), (0, 0, w))
    pus(L.rbox(1.12, .92, .10, m, .04, "soclu"), (0, 0, .03))
    for cx, cy in ((-.42, -.32), (.42, -.32), (-.42, .32), (.42, .32)): pune(cx, cy, .145, .46, 6)
    for a, b, w, d in ((0, -.32, .62, .09), (0, .32, .62, .09), (-.42, 0, .09, .48), (.42, 0, .09, .48)): pus(L.rbox(w, d, .34, m, .02, "zid"), (a, b, .20))
    pune(0, .04, .215, .74, 8, .04); po = L.mat("poarta", (.30, .16, .07), .9, 0); pus(L.rbox(.15, .03, .20, po, .012, "poarta"), (0, -.368, .16)); pus(L.tube([(0, 0, 0), (0, 0, .34)], .0095, L.mat("bat_steag", C["alb"], .4, .3), "bat_steag", 8), (.0, .20, .74)); V = [(0, 0, 0), (.20, 0, -.065), (0, 0, -.13)]; me = L.mesh("steag", [(a, b + q, c) for q in (-.004, .004) for a, b, c in V], [(0, 1, 2), (5, 4, 3)], L.mat("steag", C["corai"], .6, 0), smooth=False); pus(me, (0, .20, 1.08))
    return e


def galetusa(coll, x, y, rz=.4):
    bpy = L.bpy; e = bpy.data.objects.new("galetusa", None); coll.objects.link(e); e.location = (x, y, float(nisip_z(x, y))); e.rotation_euler = (0, 0, rz); m = L.mat("galeata", C["turcoaz"], .25, 1.0, .1, .05); g = L.mat("lopata", C["galben"], .25, 1.0, .1, .05); pr = [(.001, .01), (.15, .01), (.155, .03), (.205, .33), (.225, .335), (.225, .36), (.195, .36), (.145, .05), (.001, .05)]; n = 48; V = [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for q, z in pr for i in range(n)]; Fc = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(pr) - 1) for i in range(n)]
    pus = lambda me, loc=(0, 0, 0), rot=(0, 0, 0): setattr(L.obj(coll, "galeata_p", me, loc, rot), "parent", e)  # noqa: E731
    pus(L.mesh("galeata", V, Fc, m)); pus(L.tube([(.215 * math.cos(a), .02, .34 + .20 * math.sin(a)) for a in np.linspace(.05, math.pi - .05, 20)], .013, g, "toarta", 10)); pus(L.tube([(.42, -.05, .05), (.50, .06, .46)], .022, g, "coada", 12)); pus(L.rbox(.17, .035, .22, g, .03, "lopata"), (.40, -.075, .02), (.25, .18, 0)); return e


def scoica(coll, x, y, s=.13, rz=0.0, cul=(1.0, .62, .50)):
    """O scoică în evantai, cu nervuri, așezată cu burta în sus."""
    n, k = 46, 14; V = []
    for i in range(n):
        a = -1.05 + 2.1 * i / (n - 1); rr = 1 + .035 * math.cos(a * 22)
        for j in range(k): t = j / (k - 1); V.append((math.sin(a) * t * rr, math.cos(a) * t * rr - .12, .36 * math.sin(math.pi * (.10 + .90 * t)) * max(0.0, math.cos(a * 1.45)) ** .45 + .030 * math.cos(a * 22) * math.sin(math.pi * t) - .03))  # marginea intră în nisip
    Fc = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]; me = L.mesh("scoica", V, Fc, L.mat("scoica_%d" % int(cul[1] * 100), cul, .35, .5, .2, .03)); return L.obj(coll, "scoica", me, (x, y, float(nisip_z(x, y)) + .004), (.10, 0, rz), s)


def stea_de_mare(coll, x, y, s=.3, rz=0.0, cul=(1.0, .36, .04)):
    """O stea de mare adevărată, cu cinci brațe rotunde și bobițe pe spate (fără față)."""
    n, k = 110, 14; V = [(0, 0, .30)]
    for j in range(1, k + 1):
        t = j / k
        for i in range(n): a = 2 * math.pi * i / n; q = .30 + .70 * (.5 + .5 * math.cos(5 * a)) ** 1.5; bob = .030 * max(0, math.cos(5 * a)) ** 6 * (.5 + .5 * math.cos(t * 26)) * (1 - t); V.append((math.cos(a) * q * t, math.sin(a) * q * t, .30 * math.sqrt(max(0, 1 - t ** 2.2)) * (1 - .45 * t) + bob - .02 * (t > .99)))
    Fc = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, k) for i in range(n)]; return L.obj(coll, "stea_de_mare", L.mesh("stea_de_mare", V, Fc, L.mat("stea_%d" % int(cul[1] * 100), cul, .55, .25, .2, .03)), (x, y, float(nisip_z(x, y)) - .01), (0, 0, rz), s)


def pietricele(coll, rng):
    """Pietricele rotunjite de valuri, presărate în fața castelului."""
    M = [L.mat("piatra_%d" % i, c, .45, .3) for i, c in enumerate(((.90, .86, .80), (.62, .46, .38), (.46, .52, .56), (.95, .74, .60)))]; B_ = [L.ball_mesh("piatra_%d" % i, 1, m, 18) for i, m in enumerate(M)]
    for i in range(30):
        x, y = rng.uniform(-2.6, 2.6), rng.uniform(-4.4, -.9)
        if abs(x) < .95 and y > -1.7: continue
        q = rng.uniform(.022, .055); L.obj(coll, "piatra", B_[i % 4], (x, y, float(nisip_z(x, y)) + q * .22), (0, 0, rng.uniform(0, 3)), (q * rng.uniform(1.0, 1.5), q, q * .62))


def insula(coll):
    v = L.mat("deal_insula", (.16, .47, .06), .9, 0); ns = L.mat("mal_insula", C["nisip2"], .9, 0); b = L.ball_mesh("insula", 1, v, 48); bn = L.ball_mesh("insula_n", 1, ns, 48); O = []
    for x, y, r, h in ((-17, 96, 11, 5.2), (-8.5, 99, 7.5, 3.4), (25, 128, 15, 6.0)): O.append(L.obj(coll, "insula", b, (x, y, MAREA - .4), (0, 0, 0), (r, r * .5, h))); O.append(L.obj(coll, "insula_n", bn, (x, y - 1, MAREA - .2), (0, 0, 0), (r * 1.16, r * .6, .9)))
    fr = L.bpy.data.materials["frunza_p"]; tr = L.bpy.data.materials["scoarta_p"]; K = coroana(fr, 21, 9, 2.4)
    for x, y, z, s in ((-12, 94, 4.0, 1.5), (-20, 93, 4.2, 1.7), (-7, 97, 3.0, 1.4)): me, top, T = trunchi([(x, y, z - 1.5), (x + .2 * s, y, z + 1.3 * s), (x + .9 * s, y, z + 2.8 * s)], .2 * s, .13 * s, tr, 12); O.append(L.obj(coll, "trunchi_i", me)); O.append(L.obj(coll, "coroana_i", K, tuple(top), (0, 0, x), s))
    return O


def barca(coll):
    bpy = L.bpy; e = bpy.data.objects.new("barca", None); coll.objects.link(e); e.location = (7.6, 62, MAREA); e.rotation_euler = (0, 0, -.35); pus = lambda me, loc=(0, 0, 0), sc=(1, 1, 1): setattr(L.obj(coll, "barca_p", me, loc, (0, 0, 0), sc), "parent", e)
    pus(L.ball_mesh("coca", 1, L.mat("coca", C["corai"], .3, .8), 32), (0, 0, .25), (2.1, .62, .62)); pus(L.rbox(3.5, .9, .14, L.mat("punte", C["alb"], .4, .4), .05, "punte"), (0, 0, .72)); pus(L.tube([(0, 0, .6), (0, 0, 5.2)], .07, L.mat("catarg", C["trunchi"], .6, .2), "catarg", 10)); al = L.cloth("panza_barca", C["alb"]); g = L.cloth("panza_barca2", C["galben"])
    for P, m in ((((.16, 0, 1.2), (.16, 0, 5.0), (2.15, 0, 1.35)), al), (((-.16, 0, 1.3), (-.16, 0, 4.5), (-1.65, 0, 1.4)), g)):
        n = 12; V, Fc = [], []; A, B_, C_ = (np.array(q, float) for q in P)
        for i in range(n + 1):
            for j in range(n + 1 - i): u, v = i / n, j / n; q = A + (B_ - A) * u + (C_ - A) * v; q[1] -= .28 * math.sin(math.pi * min(1, u + v)) * (u + v) * .9; V.append(q)
        ix = lambda i, j: i * (n + 1) - i * (i - 1) // 2 + j  # noqa: E731
        for i in range(n):
            for j in range(n - i):
                Fc.append((ix(i, j), ix(i, j + 1), ix(i + 1, j)))
                if j < n - i - 1: Fc.append((ix(i, j + 1), ix(i + 1, j + 1), ix(i + 1, j)))
        pus(L.mesh("panza_b", V, Fc, m))
    return e


def soare(coll):
    """Soarele de poveste: un disc cald, cu halou moale; apare doar în planul „cald”."""
    bpy = L.bpy; m = bpy.data.materials.new("soare"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); tc = N.new("ShaderNodeTexCoord"); le = N.new("ShaderNodeVectorMath"); le.operation = "LENGTH"; K.new(tc.outputs["Object"], le.inputs[0]); r = N.new("ShaderNodeValToRGB"); K.new(le.outputs["Value"], r.inputs[0]); cr = r.color_ramp; P = [(0, (1.0, .93, .62, 1)), (.285, (1.0, .86, .40, 1)), (.31, (1.0, .72, .20, .62)), (.55, (1.0, .74, .30, .20)), (1.0, (1.0, .80, .45, 0))]
    while len(cr.elements) < len(P): cr.elements.new(.5)
    for e, (q, c) in zip(cr.elements, P): e.position = q; e.color = c
    em = N.new("ShaderNodeEmission"); K.new(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.25; tp = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); K.new(r.outputs[1], mx.inputs[0]); K.new(tp.outputs[0], mx.inputs[1]); K.new(em.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], N["Material Output"].inputs[0])
    n = 64; V = [(0, 0, 0)] + [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), 0) for i in range(n)]; o = L.obj(coll, "soare", L.mesh("soare", V, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], m, smooth=False), (0, 0, -90)); o.visible_shadow = False; o.visible_diffuse = o.visible_glossy = False; return o


def iarba_mal(coll, rng):
    """Smocuri de iarbă de plajă pe dunele din margini."""
    m = L.mat("iarba_mal", (.36, .52, .12), .6, 0, vary=.4); V, Fc, A = [], [], []
    for _ in range(34):
        a = rng.uniform(0, 6.28); h = rng.uniform(.35, .75); w = rng.uniform(.010, .016); r0 = rng.uniform(0, .10); d = np.array([math.cos(a), math.sin(a), 0]); la = np.array([-d[1], d[0], 0]) * w; b = d * r0; be = rng.uniform(.25, .6); k = len(V); V += [b - la, b + la, b + d * h * be * .35 + la * .8 + [0, 0, h * .6], b + d * h * be * .35 - la * .8 + [0, 0, h * .6], b + d * h * be + [0, 0, h * (1 - .25 * be)]]; Fc += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]; v = rng.uniform(0, .5); A += [v * .5, v * .5, v + .2, v + .2, v + .4]
    me = L.mesh("iarba_mal", V, Fc, m, np.clip(A, 0, 1))
    for x, y, s in ((-3.0, 2.3, 1.0), (-3.7, 1.5, 1.2), (-2.75, 3.6, .8), (3.2, 2.9, 1.1), (3.9, 1.9, 1.2), (-4.4, 2.9, 1.3), (4.5, 3.3, 1.2), (-3.9, 4.0, .9), (3.0, 3.9, .8), (-2.9, -.2, .9), (2.95, .3, .95)): L.obj(coll, "iarba_mal", me, (x, y, float(nisip_z(x, y)) - .02), (0, 0, rng.uniform(0, 6.28)), s)


class Plaja:
    def __init__(s, sc):
        c = sc.collection; rng = np.random.default_rng(4); L.sky(sc); L.clouds(c); s.nisip = Nisip(c); s.mare = Mare(c); s.palmieri = palmieri(c); s.umbrela = umbrela(c, 2.05, 1.9); s.castel = castel(c); s.minge = minge(c); s.minge.location = (1.52, .55, float(nisip_z(1.52, .55)) + .40); s.minge.rotation_euler = (1.05, .35, .5); s.galeata = galetusa(c, -.62, 1.55, .5); insula(c); s.barca = barca(c); s.soare = soare(c); iarba_mal(c, rng)
        for x, y, q, r, k in ((.98, -.95, .115, .5, (1.0, .62, .50)), (-1.18, -.72, .10, -.7, (.98, .80, .62)), (1.75, -.20, .09, 2.2, (.95, .55, .62)), (-2.05, .05, .11, 1.2, (1.0, .70, .45))): scoica(c, x, y, q, r, k)
        for x, y, q, r, k in ((-1.22, -2.75, .27, .35, (1.0, .36, .04)), (1.62, -1.75, .20, 1.0, (.50, .24, .80)), (.62, -3.95, .17, .1, (1.0, .58, .10))): stea_de_mare(c, x, y, q, r, k)
        for x, y, q, r, k in ((.85, -2.65, .17, -.5, (1.0, .70, .56)), (-.55, -3.55, .13, 2.6, (.98, .84, .70)), (-2.0, -1.55, .15, .9, (.95, .55, .62))): scoica(c, x, y, q, r, k)
        pietricele(c, rng); s.umbra = [L.obj(c, "umbra_palmier", L.bpy.data.meshes[k], (x, y, z), (.1, .15, a), sc_) for k, x, y, z, a, sc_ in (("coroana_p", -4.1, -7.4, 6.0, .4, 1.05), ("coroana_p.001", -.2, -8.6, 6.6, 1.9, 1.0))]  # palmieri din spatele camerei: lasă numai umbra frunzelor pe nisip
        for o in s.umbra: o.visible_camera = o.visible_glossy = o.visible_diffuse = False
        L.light(sc, c, "SUN", 4.3, (-5, -7, 9.5), (0, 0, 0), col=(1, .925, .80))

    def frame(s, f, groapa=0.0, raza=1.05):
        """Marea la cadrul f, nisipul cu groapa lui, barca legănată."""
        s.nisip.pune(groapa, raza=raza); s.mare.pune(f); w = 2 * math.pi * f / VAL; s.barca.location.z = MAREA + .12 * math.sin(w); s.barca.rotation_euler = (.05 * math.sin(w + 1), .04 * math.sin(w), -.35)
