"""Odaia lui Blup în seara de Ajun, construită din cod: fereastră cu ninsoare, perete cu lambriu, podea de lemn, covor
împletit, brad din cetină (mii de ace), cadouri, luminițe, lădiță cu globuri. Axa Y negativă vine spre cameră."""
from __future__ import annotations

import math

import numpy as np

import lume as L

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None

F = np.float32
YW = 3.4  # peretele din spate
FER = (-1.75, 1.32, 2.35, 5.75)  # fereastra: centrul x, jumătate de lățime, jos, sus
BRAD = (2.0, .95)  # trunchiul
VARF = 4.42
AMBIENT, ENERGII = .62, (780, 210, 80)  # lumina generală și cele trei lămpi
lumini_ = ()
GLOB = {"rosu": (.78, .010, .022), "auriu": (1.0, .50, .06), "turcoaz": (.010, .42, .47), "alb": (.92, .90, .86), "mov": (.34, .05, .62), "albastru": (.012, .16, .78), "portocaliu": (1.0, .20, .012), "roz": (1.0, .16, .36)}


def retea(name, V, Fc, m, attr=None):
    """Plasă mare, pusă repede (fără liste Python)."""
    import blup as B
    me = bpy.data.meshes.new(name); B.set_mesh(me, np.asarray(V, F), np.asarray(Fc, np.int32), {"v": np.asarray(attr, F)} if attr is not None else None); me.materials.append(m); return me


# ---------------------------------------------------------------- materiale
def lumina_proprie(name, col, tarie=1.0):
    """Material care strălucește singur; nu luminează camera (altfel fiecare beculeț ar aduce zgomot)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); e = N.new("ShaderNodeEmission"); e.name = "EM"; e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = tarie; K.new(e.outputs[0], N["Material Output"].inputs[0]); m.cycles.emission_sampling = "NONE"; return m


def podea(coll):
    """Scânduri lungi, spre cameră, fiecare cu nuanța ei."""
    m = bpy.data.materials.new("scanduri"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .42; b.inputs["Coat Weight"].default_value = .35; b.inputs["Coat Roughness"].default_value = .22
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.pi / 2); K.new(tc.outputs["Object"], mp.inputs["Vector"]); br = N.new("ShaderNodeTexBrick"); br.offset = .37; br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 3.1; br.inputs["Row Height"].default_value = .46; br.inputs["Mortar Size"].default_value = .012; br.inputs["Mortar Smooth"].default_value = .3
    br.inputs["Color1"].default_value = (.70, .34, .11, 1); br.inputs["Color2"].default_value = (.54, .235, .07, 1); br.inputs["Mortar"].default_value = (.20, .075, .02, 1); K.new(mp.outputs[0], br.inputs["Vector"])
    m2 = N.new("ShaderNodeMapping"); m2.inputs["Scale"].default_value = (7.5, .55, 1); K.new(tc.outputs["Object"], m2.inputs["Vector"]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.6; no.inputs["Detail"].default_value = 3; K.new(m2.outputs[0], no.inputs["Vector"])
    hs = N.new("ShaderNodeHueSaturation"); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .3; mr.inputs["From Max"].default_value = .7; mr.inputs["To Min"].default_value = .80; mr.inputs["To Max"].default_value = 1.18; K.new(no.outputs["Fac"], mr.inputs["Value"]); K.new(mr.outputs[0], hs.inputs["Value"]); K.new(br.outputs["Color"], hs.inputs["Color"]); K.new(hs.outputs[0], b.inputs["Base Color"])
    L.obj(coll, "podea", L.mesh("podea", [(-10, -12, 0), (10, -12, 0), (10, YW, 0), (-10, YW, 0)], [(0, 1, 2, 3)], m))


def perete(coll, culoare=(.25, .57, .80), semn=(.60, .82, .96)):
    """Tapet cu steluțe mici, lambriu alb jos, cu fereastra decupată."""
    m = bpy.data.materials.new("tapet"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .85
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Object"], sp.inputs[0])

    def M(op, a, c=0.0, d=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, x in enumerate((a, c) if d is None else (a, c, d)):
            if hasattr(x, "node"): K.new(x, q.inputs[i])
            else: q.inputs[i].default_value = x
        return q.outputs[0]
    k = 1.55; v = M("MULTIPLY", sp.outputs["Z"], k); u = M("ADD", M("MULTIPLY", sp.outputs["X"], k), M("MULTIPLY", M("MODULO", M("FLOOR", v), 2), .5)); fu, fv = M("SUBTRACT", M("SUBTRACT", u, M("FLOOR", u)), .5), M("SUBTRACT", M("SUBTRACT", v, M("FLOOR", v)), .5)
    d = M("SQRT", M("ADD", M("MULTIPLY", fu, fu), M("MULTIPLY", fv, fv))); a = M("ARCTAN2", fv, fu); r = M("MULTIPLY_ADD", M("COSINE", M("MULTIPLY", M("SUBTRACT", a, math.pi / 2), 5)), .022, .068); s = N.new("ShaderNodeMapRange"); s.interpolation_type = "SMOOTHSTEP"; s.inputs["From Min"].default_value = .012; s.inputs["From Max"].default_value = -.004; K.new(M("SUBTRACT", d, r), s.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(s.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*culoare, 1); mx.inputs[7].default_value = (*semn, 1); K.new(mx.outputs[2], b.inputs["Base Color"])
    c, w, z0, z1 = FER; X0, X1, Z1 = -10, 10, 13; V, Fc = [], []
    for x0, x1, a0, a1 in ((X0, c - w, 0, Z1), (c + w, X1, 0, Z1), (c - w, c + w, 0, z0), (c - w, c + w, z1, Z1)): n = len(V); V += [(x0, YW, a0), (x1, YW, a0), (x1, YW, a1), (x0, YW, a1)]; Fc.append((n, n + 1, n + 2, n + 3))
    L.obj(coll, "perete", L.mesh("perete", V, Fc, m, smooth=False))
    alb = L.mat("lambriu", (.90, .87, .80), .42, .35); L.obj(coll, "placa", L.rbox(20, .08, 1.72, alb, .02), (0, YW - .04, .86)); L.obj(coll, "brau", L.rbox(20, .20, .13, alb, .05), (0, YW - .10, 1.76)); L.obj(coll, "plinta", L.rbox(20, .17, .34, alb, .05), (0, YW - .085, .17)); pn = L.rbox(1.18, .07, 1.02, alb, .05)
    for i in range(-6, 7): L.obj(coll, "panou", pn, (i * 1.44 + .3, YW - .10, 1.0))


def cer_de_seara(coll):
    """Ce se vede pe geam: cer de seară, lună, dealuri cu zăpadă, căsuțe cu geamuri aprinse, brazi albi."""
    c = FER[0]; m = bpy.data.materials.new("seara"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); e = N.new("ShaderNodeEmission"); K.new(e.outputs[0], N["Material Output"].inputs[0]); m.cycles.emission_sampling = "NONE"
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Object"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 1.0; mr.inputs["From Max"].default_value = 15; K.new(sp.outputs["Z"], mr.inputs["Value"]); r = N.new("ShaderNodeValToRGB"); K.new(mr.outputs[0], r.inputs[0]); q = r.color_ramp.elements
    q[0].position = 0; q[0].color = (.42, .42, .86, 1); q[1].position = 1; q[1].color = (.010, .035, .26, 1); z = q.new(.35); z.color = (.085, .20, .66, 1); K.new(r.outputs[0], e.inputs[0]); e.inputs[1].default_value = .95
    L.obj(coll, "cer", L.mesh("cer", [(-40, 22, -4), (40, 22, -4), (40, 22, 40), (-40, 22, 40)], [(0, 1, 2, 3)], m)); L.obj(coll, "luna", L.ball_mesh("luna", .95, lumina_proprie("luna", (1.0, .93, .72), 1.25), 40), (c - 3.4, 21, 10.6))
    zap = bpy.data.materials.new("zapada"); zap.use_nodes = True; N, K = zap.node_tree.nodes, zap.node_tree.links; N.remove(N["Principled BSDF"]); e = N.new("ShaderNodeEmission"); K.new(e.outputs[0], N["Material Output"].inputs[0]); zap.cycles.emission_sampling = "NONE"; g = N.new("ShaderNodeNewGeometry"); d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = Vector((-.45, -.35, .82)); K.new(g.outputs["Normal"], d.inputs[0]); r = N.new("ShaderNodeValToRGB"); K.new(d.outputs["Value"], r.inputs[0]); q = r.color_ramp.elements; q[0].position = .05; q[0].color = (.16, .26, .72, 1); q[1].position = .95; q[1].color = (.70, .82, 1.0, 1); K.new(r.outputs[0], e.inputs[0]); e.inputs[1].default_value = .85
    for x, y, rx, h in ((-6, 16, 7, 3.0), (3, 17, 8, 3.7), (-1.5, 11, 6, 1.6)): L.obj(coll, "deal_alb", L.ball_mesh("deal_alb", 1, zap, 48), (c + x, y, .4), (0, 0, 0), (rx, 3, h))
    per = lumina_proprie("casa_seara", (.20, .10, .24), .9); gl = lumina_proprie("geam_cald", (1.0, .62, .16), 1.7)
    for x, y, z, s in ((-2.3, 12.4, 1.9, 1.0), (1.6, 12.8, 2.0, 1.15), (3.4, 14.5, 3.4, .8), (-4.2, 14.5, 3.0, .8)):
        L.obj(coll, "casa_mica", L.rbox(1.1 * s, .8 * s, .9 * s, per, .04), (c + x, y, z + .45 * s)); V = [(-.72, -.55, .86), (.72, -.55, .86), (.72, .55, .86), (-.72, .55, .86), (-.60, 0, 1.52), (.60, 0, 1.52)]; L.obj(coll, "acop_alb", L.mesh("acop_alb", V, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], zap, smooth=False), (c + x, y, z), (0, 0, 0), s)
        for wx in (-.26, .26): L.obj(coll, "geam_mic", L.rbox(.26 * s, .05, .32 * s, gl, .02), (c + x + wx * s, y - .41 * s, z + .45 * s))
    for x, y, z, s in ((-.4, 11.2, 1.7, 1.0), (.5, 11.6, 1.85, 1.3), (-3.6, 11.8, 1.6, 1.4), (3.0, 11.6, 1.7, 1.1)):
        for k in range(3): L.obj(coll, "brad_alb", L.mesh("con", [(0, 0, .75)] + [(math.cos(a) * .52, math.sin(a) * .52, 0) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)], [(0, 1 + i, 1 + (i + 1) % 20) for i in range(20)], zap), (c + x, y, z + k * .42 * s), (0, 0, 0), s * (1 - .24 * k))


def fereastra(coll):
    alb = L.mat("tamplarie_alba", (.93, .91, .86), .35, .6); c, w, z0, z1 = FER; h = z1 - z0; zc = (z0 + z1) / 2
    for x in (c - w, c + w): L.obj(coll, "toc", L.rbox(.20, .46, h + .30, alb, .05), (x, YW + .02, zc))
    for z in (z0, z1): L.obj(coll, "toc", L.rbox(2 * w + .30, .46, .20, alb, .05), (c, YW + .02, z))
    L.obj(coll, "cercevea", L.rbox(.10, .12, h, alb, .03), (c, YW + .06, zc)); L.obj(coll, "cercevea", L.rbox(2 * w, .135, .10, alb, .03), (c, YW + .06, z0 + h * .60)); L.obj(coll, "pervaz", L.rbox(2 * w + .75, .62, .14, alb, .05), (c, YW - .20, z0 - .14))
    # zăpada strânsă pe pervazul de afară
    zp = L.cloud("troian", [(x, 0, 0, .16 + .05 * math.sin(x * 5)) for x in np.linspace(-w + .1, w - .1, 13)], lumina_proprie("zapada_geam", (.78, .87, 1.0), .82), .035); L.obj(coll, "troian", zp, (c, YW + .30, z0 + .17), (0, 0, 0), (1, 1, .9))
    # perdele cu falduri, prinse la mijloc, și draperia de sus
    pm = L.mat("perdea", (.86, .060, .055), .75, .05, .25, .08)
    for s in (-1, 1):
        nu, nv = 90, 60; V = []
        for i in range(nu):
            u = i / (nu - 1)
            for j in range(nv):
                t = j / (nv - 1); z = z1 + .34 - t * (z1 - 1.92 + .30); tie = math.exp(-((t - .63) / .13) ** 2); lat = .86 * (1 - .46 * tie) * (1 + .10 * max(0, t - .63)); fo = (.075 + .03 * t) * (1 - .45 * tie); V.append((c + s * (w + .42 - lat * u), YW - .30 + fo * math.sin(u * 2 * math.pi * 5.5 + .4 * math.sin(t * 5)), z))
        L.obj(coll, "perdea", L.mesh("perdea", V, [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)], pm)); t = .63; zt = z1 + .34 - t * (z1 - 1.92 + .30); aur = L.mat("snur", (1.0, .52, .07), .3, .8); L.obj(coll, "snur", L.torus(.27, .045, aur, "snur", 40, 10), (c + s * (w + .20), YW - .30, zt), (0, 0, 0), (1, .55, 1))
    L.obj(coll, "galerie", L.tube([(c - w - .62, YW - .30, z1 + .38), (c + w + .62, YW - .30, z1 + .38)], .06, L.mat("snur", (1.0, .52, .07), .3, .8)))
    for s in (-1, 1): L.obj(coll, "buton", L.ball_mesh("buton_aur", .13, L.mat("snur", (1.0, .52, .07), .3, .8), 24), (c + s * (w + .66), YW - .30, z1 + .38))


def ninsoare(coll, n=95):
    """Fulgii de afară; se mișcă din „fulgi”, după cadru."""
    m = lumina_proprie("fulg", (.95, .97, 1.0), 1.05); me = L.ball_mesh("fulg", 1, m, 10); rng = np.random.default_rng(4); O = []
    for _ in range(n): y = rng.uniform(YW + .5, 9); e = 1 + (y - YW) * .25; O.append((L.obj(coll, "fulg", me, sc=rng.uniform(.020, .046)), FER[0] + rng.uniform(-1.6, 1.6) * e, y, rng.uniform(0, 6), rng.uniform(.75, 1.5), rng.uniform(0, 6.28)))
    return O


def fulgi(O, t):
    for o, x, y, z0, v, ph in O: o.location = (x + .16 * math.sin(t * 1.3 + ph), y, 7.4 - (z0 + v * t) % 6.0)


def covor(coll, x=0.0, y=-.55, cul=((.012, .33, .36), (.90, .80, .62), (.012, .33, .36), (.93, .40, .10), (.90, .80, .62))):
    """Covor rotund, împletit: inele de șnur gros, cu răsuciri mici."""
    ms = [L.mat(f"lana{i}", c, .9, 0) for i, c in enumerate(cul)]; r = .13; k = 0; R = .10
    while R < 2.75:
        n = max(20, int(2 * math.pi * R / .055)); q = 12; V, Fc = [], []; tw = max(6, round(2 * math.pi * R / .21))
        for i in range(n):
            a = 2 * math.pi * i / n
            for j in range(q): b = 2 * math.pi * j / q; rr = r * .56 * (1 + .16 * math.cos(tw * a + b)); V.append(((R + rr * math.cos(b)) * math.cos(a), (R + rr * math.cos(b)) * math.sin(a), .022 + rr * .55 * math.sin(b)))
        for i in range(n):
            for j in range(q): Fc.append((i * q + j, ((i + 1) % n) * q + j, ((i + 1) % n) * q + (j + 1) % q, i * q + (j + 1) % q))
        L.obj(coll, "covor", L.mesh("covor", V, Fc, ms[(k // 2) % len(ms)]), (x, y, 0)); R += r; k += 1


# ---------------------------------------------------------------- bradul
def ace(P0, P1, n, rng, l=.115, w=.0085, a0=62, a1=30):
    """Acele de pe o crenguță, de la P0 la P1: triunghiuri subțiri, mai culcate spre vârf."""
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float); d = P1 - P0; LL = np.linalg.norm(d); d = d / LL; up = np.array([0, 0, 1.0]); n1 = np.cross(d, up); n1 /= np.linalg.norm(n1) + 1e-9; n2 = np.cross(n1, d); t = rng.uniform(0, 1, n); f = rng.uniform(0, 2 * math.pi, n); a = np.radians(a0 + (a1 - a0) * t) * rng.uniform(.85, 1.15, n)
    q = d * np.cos(a)[:, None] + (n1 * np.cos(f)[:, None] + n2 * (np.sin(f) * .62)[:, None]) * np.sin(a)[:, None]; q /= np.linalg.norm(q, axis=1)[:, None]; b = P0 + (P1 - P0) * t[:, None]; s = np.cross(q, rng.normal(size=(n, 3))); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; ll = l * rng.uniform(.72, 1.2, n) * (1 - .22 * t)
    V = np.stack([b - s * w, b + s * w, b + q * ll[:, None]], 1).reshape(-1, 3); g = rng.uniform(0, .30, n); A = np.stack([g * .5, g * .5, .30 + g + .22 * t], 1).ravel(); return V, A


def cetina(lung, seed, lat=.42, dens=170, l=.115, w=.0085, pas=.115):
    """O creangă de brad pe axa X: crenguțe pe ambele părți, din ce în ce mai scurte. Întoarce (V, fețe, nuanță)."""
    rng = np.random.default_rng(seed); ax = lambda x: np.array([x, 0, -.10 * (x / lung) ** 1.5 * lung + .13 * (x / lung) ** 4 * lung]); V, A = [], []; X = np.linspace(.02, lung, 9)
    for a, b in zip(X[:-1], X[1:]): v, c = ace(ax(a), ax(b), int(dens * (b - a) * (.55 + .7 * a / lung)), rng, l, w, 60, 34 if b < lung else 24); V.append(v); A.append(c)
    k = max(4, int(lung / pas))
    for i in range(k):
        x = lung * (.10 + .84 * (i + rng.uniform(-.2, .2)) / k); s = 1 if i % 2 else -1; q = lat * lung ** .75 * (1 - x / lung) ** .72 + .10; an = math.radians(rng.uniform(40, 54)); p0 = ax(x); p1 = p0 + np.array([math.cos(an) * q, s * math.sin(an) * q, rng.uniform(-.10, .02) * q]); v, c = ace(p0, p1, int(dens * q * 1.1), rng, l, w); V.append(v); A.append(c)
    V = np.vstack(V); return V, np.arange(len(V)).reshape(-1, 3), np.concatenate(A)


def raza(z): return 1.72 * max(0.0, 1 - (z - .55) / (VARF - .45)) ** .86 + .10


def mat_brad():
    m = L.mat("cetina", (.045, .235, .075), .50, .12, vary=.62); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Specular IOR Level"].default_value = .35; return m


def brad(coll, liber=None):
    """Bradul, agățat de un singur punct (ca să se poată apleca și scutura). „liber(z, unghi)” lasă loc pentru creanga mare."""
    e = bpy.data.objects.new("brad", None); coll.objects.link(e); e.location = (*BRAD, 0); m = mat_brad(); sc = L.mat("scoarta_brad", (.20, .085, .032), .8, 0); rng = np.random.default_rng(21)

    def pune(me, loc, rot=(0, 0, 0), s=1.0): o = L.obj(coll, "crg", me, loc, rot, s); o.parent = e; o.rotation_mode = "ZYX"; return o
    pune(L.tube([(0, 0, .0), (.01, 0, 1.6), (0, 0, 3.0), (0, 0, VARF - .25)], .085, sc, "trunchi", 12), (0, 0, 0)); L_ = [1.80, 1.45, 1.12, .82, .55, .34]; K = [[retea(f"cetina{i}_{j}", *cetina(q, 10 * i + j)[:2], m, cetina(q, 10 * i + j)[2]) for j in range(2)] for i, q in enumerate(L_)]
    con = L.mesh("umbra_brad", [(0, 0, VARF - .5)] + [(math.cos(a) * raza(z) * .55, math.sin(a) * raza(z) * .55, z) for z in (.75,) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], [(0, 1 + i, 1 + (i + 1) % 28) for i in range(28)], L.mat("umbra_brad", (.008, .045, .016), .95, 0)); pune(con, (0, 0, 0)); z = .52; n = 0; g = 0.0
    while z < VARF - .30:
        R = raza(z); k = max(5, round(5.5 + 5.6 * R)); h = (z - .52) / (VARF - .8); p = math.radians(-13 + 50 * h ** 1.25); i = int(np.argmin([abs(R - q) for q in L_])); g += 1.1
        for j in range(k):
            a = g + 2 * math.pi * j / k + rng.uniform(-.12, .12)
            if liber and liber(z, (a + math.pi) % (2 * math.pi) - math.pi): continue
            pune(K[i][n % 2], (0, 0, z + rng.uniform(-.06, .06)), (rng.uniform(-.25, .25), -p + rng.uniform(-.07, .07), a), R / L_[i] / math.cos(p) * rng.uniform(.92, 1.10)); n += 1
        z += .245 - .075 * h
    v, f, c = cetina(.52, 99, .10, 210); pune(retea("varf", v, f, m, c), (0, 0, VARF - .42), (0, -math.pi / 2, 0)); pune(L.mesh("ghiveci", *ghiveci(), L.mat("ghiveci", (.42, .20, .075), .75, .1)), (0, 0, 0)); return e


def ghiveci():
    pr = [(.02, .02), (.34, .02), (.38, .06), (.46, .52), (.50, .54), (.50, .64), (.44, .64), (.42, .54), (.02, .52)]; n = 40; return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in pr for i in range(n)], [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(pr) - 1) for i in range(n)]


def luminite(coll, par, ture=6.2, n=92):
    """Beculețele din brad, pe o spirală; două grupe, ca să poată clipi."""
    G = [lumina_proprie(f"bec{i}", c, 5.0) for i, c in enumerate(((1.0, .58, .16), (1.0, .70, .30)))]; ms = [L.ball_mesh(f"bec{i}", 1, m, 14) for i, m in enumerate(G)]; O = []; P = []
    for i in range(n * 6): t = i / (n * 6 - 1); z = .78 + (VARF - 1.05) * t ** .92; a = 2 * math.pi * ture * t; r = raza(z) * (.95 + .03 * math.sin(i * .9)); P.append((r * math.cos(a), r * math.sin(a), z - .05 * abs(math.sin(i * math.pi / 6))))
    fir = L.obj(coll, "fir", L.tube(P, .0085, L.mat("fir_verde", (.012, .09, .03), .6, 0), "fir", 5)); fir.parent = par
    for i in range(0, len(P), 6): o = L.obj(coll, "bec", ms[(i // 6) % 2], P[i], sc=.040); o.parent = par; O.append(o)
    return G, O, fir


# ---------------------------------------------------------------- globuri, stea, cadouri
def mat_glob(k, model="simplu"):
    """Glob de sticlă colorată: oglindă caldă; „dungi” și „buline” sunt vopsite în alb mat."""
    n = f"glob_{k}_{model}"; m = bpy.data.materials.get(n)
    if m: return m
    m = L.mat(n, GLOB[k], .16, 1.0); N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Coat Roughness"].default_value = .03; b.inputs["Metallic"].default_value = .55 if k != "alb" else .1
    if model != "simplu":
        tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Object"], sp.inputs[0]); s = N.new("ShaderNodeMapRange"); s.interpolation_type = "SMOOTHSTEP"
        if model == "dungi": q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 7.5; K.new(sp.outputs["Z"], q.inputs[0]); w = N.new("ShaderNodeMath"); w.operation = "COSINE"; K.new(q.outputs[0], w.inputs[0]); K.new(w.outputs[0], s.inputs["Value"]); s.inputs["From Min"].default_value = .30; s.inputs["From Max"].default_value = .42
        else: v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 2.6; v.inputs["Randomness"].default_value = .25; K.new(tc.outputs["Object"], v.inputs["Vector"]); K.new(v.outputs["Distance"], s.inputs["Value"]); s.inputs["From Min"].default_value = .30; s.inputs["From Max"].default_value = .27
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(s.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*GLOB[k], 1); mx.inputs[7].default_value = (.95, .93, .88, 1) if k != "alb" else (*GLOB["rosu"], 1); K.new(mx.outputs[2], b.inputs["Base Color"])
    return m


class Glob:
    """Un glob cu căpăcel auriu și ureche; originea e în vârful urechii, ca să se legene de acolo."""
    def __init__(s, coll, r, k, model="simplu"):
        s.e = bpy.data.objects.new("glob", None); coll.objects.link(s.e); s.r = r; aur = L.mat("aur", (1.0, .60, .14), .22, .5); aur.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .9; me = bpy.data.meshes.get(f"sfera_{k}_{model}") or L.ball_mesh(f"sfera_{k}_{model}", 1, mat_glob(k, model), 48)
        s.p = [L.obj(coll, "globs", me, (0, 0, -r * 1.36), sc=r), L.obj(coll, "globc", L.mesh("capac", *capac(), aur), (0, 0, -r * 1.36), sc=r), L.obj(coll, "globu", bpy.data.meshes.get("ureche") or L.torus(.13, .030, aur, "ureche", 20, 8), (0, 0, -r * .16), (math.pi / 2, 0, 0), r)]
        for o in s.p: o.parent = s.e
        s.ascunde()

    def ascunde(s): s.e.location = (0, 0, -30)


def capac():
    pr = [(0.0, 1.20), (.17, 1.20), (.20, 1.17), (.20, .97), (.17, .95)]; n = 24; return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in pr for i in range(n)], [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(pr) - 1) for i in range(n)]


def stea(coll, R=.42):
    """Stea aurie, umflată, cu muchii rotunde."""
    m = L.mat("stea", (1.0, .56, .04), .24, .9); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1.0, .50, .03, 1); b.inputs["Emission Strength"].default_value = .28; b.inputs["Metallic"].default_value = .25; P = [((R if i % 2 == 0 else R * .50) * math.sin(i * math.pi / 5), (R if i % 2 == 0 else R * .50) * math.cos(i * math.pi / 5)) for i in range(10)]
    V = [(x, -.05 * R, z) for x, z in P] + [(x, .05 * R, z) for x, z in P] + [(0, -.34 * R, 0), (0, .34 * R, 0)]; Fc = [(20, (i + 1) % 10, i) for i in range(10)] + [(21, 10 + i, 10 + (i + 1) % 10) for i in range(10)] + [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)]
    o = L.obj(coll, "stea", L.mesh("stea", V, Fc, m)); q = o.modifiers.new("b", "BEVEL"); q.width = .055 * R; q.segments = 4; q.limit_method = "NONE"; return o


def cadou(coll, x, y, rz, sx, sy, sz, cul, panglica, z=0.0):
    e = bpy.data.objects.new("cadou", None); coll.objects.link(e); e.location = (x, y, z); e.rotation_euler = (0, 0, rz); a = L.mat("hartie_" + cul, GLOB[cul], .40, .35); p = L.mat("panglica_" + panglica, GLOB[panglica], .30, .6); w = min(sx, sy) * .17

    def pune(me, loc, rot=(0, 0, 0), s=1.0): o = L.obj(coll, "cad", me, loc, rot, s); o.parent = e; return o
    pune(L.rbox(sx, sy, sz * .80, a, .035), (0, 0, sz * .40)); pune(L.rbox(sx * 1.07, sy * 1.07, sz * .24, a, .035), (0, 0, sz * .88)); zt = sz
    pune(L.rbox(w, sy * 1.02, sz * .80, p, .012), (0, 0, sz * .40 + .002)); pune(L.rbox(sx * 1.02, w, sz * .80, p, .012), (0, 0, sz * .40 + .002)); pune(L.rbox(w, sy * 1.09, sz * .25, p, .012), (0, 0, sz * .885)); pune(L.rbox(sx * 1.09, w, sz * .25, p, .012), (0, 0, sz * .885)); r = min(sx, sy) * .24
    for s in (-1, 1): pune(L.torus(r * .72, r * .34, p, "funda", 32, 12), (s * r * .82, 0, zt + r * .52), (math.pi / 2, s * .55, 0), (1.15, .80, 1.0))
    pune(L.ball_mesh("nod", r * .42, p, 20), (0, 0, zt + r * .36)); return e


def ladita(coll, x, y, rz=0.0, w=1.25, d=.85, h=.52):
    """Lădița de lemn cu globuri, din care se servește Blup."""
    e = bpy.data.objects.new("ladita", None); coll.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, rz); m = L.mat("lemn_ladita", (.78, .43, .17), .55, .2); m2 = L.mat("lemn_ladita2", (.68, .35, .125), .55, .2)

    def pune(me, loc, rot=(0, 0, 0), s=1.0): o = L.obj(coll, "lad", me, loc, rot, s); o.parent = e; return o
    pune(L.rbox(w, d, .05, m2, .015), (0, 0, .05))
    for i in range(3):
        z = .11 + i * (h - .08) / 3 + .07
        for s in (-1, 1): pune(L.rbox(w, .045, (h - .08) / 3 - .025, (m, m2)[i % 2], .018), (0, s * d / 2, z)); pune(L.rbox(.045, d, (h - .08) / 3 - .025, (m2, m)[i % 2], .018), (s * w / 2, 0, z))
    for sx in (-1, 1):
        for sy in (-1, 1): pune(L.rbox(.075, .075, h, m, .02), (sx * (w / 2 - .05), sy * (d / 2 - .05), h / 2 + .02))
    return e


def lumini(sc, coll):
    """Seara în casă: lumină caldă mare din stânga-față, albastru rece dinspre geam, strălucirea bradului."""
    w = bpy.data.worlds.new("odaie"); sc.world = w; w.use_nodes = True; N, K = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Generated"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.6; K.new(sp.outputs["Z"], mr.inputs["Value"]); r = N.new("ShaderNodeValToRGB"); K.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    e[0].position = 0; e[0].color = (1.0, .72, .50, 1); e[1].position = 1; e[1].color = (.80, .84, 1.0, 1); K.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = AMBIENT
    a = L.light(sc, coll, "AREA", ENERGII[0], (-4.6, -7.2, 7.4), (0, 0, 1.2), 3.6, (1, .87, .70)); a.data.shape = "DISK"
    b = L.light(sc, coll, "AREA", ENERGII[1], (FER[0] - .3, YW + .7, 4.3), (.2, -1.2, .9), 2.2, (.38, .58, 1.0)); b.data.shape = "SQUARE"
    c = L.light(sc, coll, "AREA", ENERGII[2], (BRAD[0] - .3, BRAD[1] - 2.6, 2.6), (*BRAD, 1.8), 2.4, (1, .66, .30)); c.data.shape = "DISK"; c.visible_glossy = False; return a, b, c


def build(sc):
    global lumini_
    c = sc.collection; podea(c); perete(c); cer_de_seara(c); fereastra(c); covor(c); lumini_ = lumini(sc, c)
    cadou(c, 3.25, -.55, -.35, .95, .80, .72, "turcoaz", "auriu"); cadou(c, 2.62, -1.05, .28, .62, .62, .46, "rosu", "alb"); cadou(c, 3.30, -.50, .15, .58, .50, .38, "mov", "auriu", .90); cadou(c, 1.72, -.62, -.2, .52, .50, .40, "auriu", "rosu"); cadou(c, -2.62, 2.45, .3, .95, .75, .85, "albastru", "alb"); cadou(c, -2.50, 2.42, -.2, .62, .52, .46, "portocaliu", "turcoaz", 1.05); cadou(c, .15, 2.55, .2, .80, .66, .70, "mov", "alb")
