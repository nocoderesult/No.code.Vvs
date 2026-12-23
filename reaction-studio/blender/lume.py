"""Locul de joacă al lui Blup, construit din cod: tobogan de plastic, turn cu acoperiș, piscină cu bile, gazon cu fire de
iarbă, copaci cu frunze, căsuță, gard, flori, nori moi, soare cald. Axa Y negativă vine spre cameră."""
from __future__ import annotations

import math

import numpy as np

try:
    import bpy  # primul: bmesh și mathutils există abia după el
    import bmesh
    from mathutils import Vector
except ImportError:  # forma toboganului se poate folosi și fără Blender
    bmesh = bpy = Vector = None

F = np.float32
C = {"alb": (.93, .92, .88), "crem": (.96, .84, .62), "turcoaz": (.02, .50, .50), "turcoaz2": (.035, .56, .60), "galben": (1.0, .50, .008), "coral": (1.0, .20, .13),
     "albastru": (.05, .30, .95), "mov": (.42, .16, .85), "roz": (1.0, .25, .45), "verde": (.16, .60, .06), "lemn": (.62, .33, .13), "trunchi": (.34, .17, .07)}
PIT = (0.0, -1.35); PR = 2.55  # centrul și raza interioară a piscinei
TOP = 4.55  # înălțimea platformei


def mat(name, col, rough=.35, coat=.5, sss=0.0, scale=.1, vary=0.0, dark=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .08
    b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Scale"].default_value = scale
    if vary:  # nuanțe puțin diferite pe fiecare fir/frunză/copac
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "v"; oi = N.new("ShaderNodeObjectInfo"); ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .4
        L.new(oi.outputs["Random"], ad.inputs[0]); L.new(at.outputs["Fac"], ad.inputs[2])
        r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; c = np.array(col)
        e[0].position = 0; e[0].color = (*(c * (1 - vary) * (1 - dark)), 1); e[1].position = 1.2 if False else 1; e[1].color = (*np.clip(c * (1 + vary) + np.array([.10, .06, 0]) * vary, 0, 1), 1)
        L.new(ad.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"])
    return m


def obj(coll, name, me, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1)):
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = sc if hasattr(sc, "__len__") else (sc,) * 3; return o


def mesh(name, v, f, m=None, attr=None, smooth=True):
    f = [tuple(map(int, q)) for q in f]; assert not f or (max(map(max, f)) < len(v) and min(map(min, f)) >= 0), f"{name}: o față folosește un punct care nu există; Blender cade la întâmplare (docs/GRESELI.md, 3.17)"
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, q)) for q in v], [], f); me.update()
    if smooth: me.shade_smooth()
    if attr is not None: a = me.attributes.new("v", "FLOAT", "POINT"); a.data.foreach_set("value", np.asarray(attr, F))
    if m: me.materials.append(m)
    return me


def tube(path, r, m, name="teava", n=14, closed=False):
    """Țeavă rotundă pe un drum 3D, cu capetele rotunjite."""
    P = np.array(path, float); k = len(P); T = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
    up = np.array([0, 0, 1.0]) if abs(T[0][2]) < .9 else np.array([1.0, 0, 0]); V = []; a = np.linspace(0, 2 * math.pi, n, endpoint=False); N0 = np.cross(T[0], up); N0 /= np.linalg.norm(N0)
    rows = []
    for i in range(k):
        N0 = N0 - T[i] * (N0 @ T[i]); N0 /= np.linalg.norm(N0); B = np.cross(T[i], N0); rows.append(P[i] + r * (np.cos(a)[:, None] * N0 + np.sin(a)[:, None] * B))
    if not closed:
        k0 = 0
        for s, i in ((-1, 0), (1, k - 1)):
            N1 = rows[i + k0] - P[i]; cap = [P[i] + N1 * math.cos(q) + s * T[i] * r * math.sin(q) for q in (.5, 1.0, 1.35, 1.52)]
            rows = (cap[::-1] + rows) if s < 0 else rows + cap
            if s < 0: k0 = len(cap)
    V = np.vstack(rows); R = len(rows); fs = []
    for i in range(R if closed else R - 1):
        for j in range(n): fs.append((i * n + j, i * n + (j + 1) % n, ((i + 1) % R) * n + (j + 1) % n, ((i + 1) % R) * n + j))
    return mesh(name, V, fs, m)


def rbox(sx, sy, sz, m, r=.05, name="cutie", seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, sx * .45, sy * .45, sz * .45), segments=seg, profile=.5, affect="EDGES")
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(m); return me


# ---------- toboganul ----------
SL = np.array([(3.95, TOP), (3.3, TOP), (2.95, TOP - .12), (2.45, TOP - .72), (1.6, TOP - 1.95), (.95, TOP - 2.86), (.42, TOP - 3.32), (-.05, TOP - 3.46), (-.42, TOP - 3.44)])  # (y, z)


def slide_curve(n=80):
    """Drumul toboganului ca listă (y, z), netezit."""
    q = np.vstack([2 * SL[0] - SL[1], SL, 2 * SL[-1] - SL[-2]]); out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for t in np.linspace(0, 1, 12, endpoint=False): out.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    out.append(q[-2]); out = np.array(out); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]; u = np.linspace(0, s[-1], n); return np.stack([np.interp(u, s, out[:, 0]), np.interp(u, s, out[:, 1])], 1), s[-1]


def slide(coll, w=2.75):
    """Jgheab în U din plastic gros + margini rotunde de altă culoare."""
    P, _ = slide_curve(90); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn = np.stack([-T[:, 1], T[:, 0]], 1); Nn *= np.sign(Nn[:, 1])[:, None]
    h = w / 2; prof = []
    for x in np.linspace(-h, h, 41):
        k = abs(x) / h; prof.append((x, .62 * max(0, (k - .62) / .38) ** 1.7))
    top = np.array(prof); th = .10; under = np.array([(x * 1.0 + np.sign(x) * (0.07 if abs(x) > h * .9 else 0), z - th) for x, z in prof[::-1]]); ring = np.vstack([top, under]); n = len(ring); V = []; Fc = []
    for (y, z), (ny, nz) in zip(P, Nn): V += [(x, y + ny * u, z + nz * u) for x, u in ring]
    for i in range(len(P) - 1):
        for j in range(n): Fc.append((i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n))
    Fc += [tuple(range(n)), tuple((len(P) - 1) * n + j for j in range(n))[::-1]]
    obj(coll, "tobogan", mesh("tobogan", V, Fc, mat("plastic_turcoaz", C["turcoaz2"], .22, 1.0, .15, .1)))
    for s in (-1, 1):
        obj(coll, "margine", tube([(s * (h + .02), y + ny * .64, z + nz * .64) for (y, z), (ny, nz) in zip(P, Nn)], .115, mat("plastic_galben", C["galben"], .25, 1.0, .15, .08), n=18))
        obj(coll, "buton", ball_mesh("buton", .19, mat("plastic_galben", C["galben"], .25, 1.0, .15, .08), 28), (s * (h + .02), P[-1][0] + Nn[-1][0] * .64, P[-1][1] + Nn[-1][1] * .64))
    return P


def cloth(name, col):
    """Pânză prin care trece lumina: dedesubt rămâne caldă, nu întunecată."""
    m = mat(name, col, .6, 0); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = .22; return m


def tower(coll):
    alb, gal, cor, tq = mat("plastic_alb", C["alb"], .3, .8), mat("plastic_galben", C["galben"], .25, 1.0, .15, .08), mat("plastic_coral", C["coral"], .28, 1.0, .1, .08), mat("plastic_turcoaz", C["turcoaz2"], .22, 1.0, .15, .1)
    lemn = mat("lemn_cald", C["crem"], .45, .3)
    obj(coll, "platforma", rbox(3.7, 2.7, .26, lemn, .1), (0, 4.75, TOP - .19))
    for x in (-1.72, 1.72):
        for y in (3.52, 5.98): obj(coll, "stalp", tube([(x, y, 0), (x, y, TOP + 3.05)], .155, alb, n=20))
        obj(coll, "balustrada", tube([(x, 3.6, TOP + 1.05), (x, 5.95, TOP + 1.05)], .10, gal))
        for i, y in enumerate(np.linspace(3.98, 5.55, 5)): obj(coll, "bara", tube([(x, y, TOP - .05), (x, y, TOP + 1.05)], .065, (cor, tq)[i % 2]))
    obj(coll, "balustradaS", tube([(-1.7, 5.98, TOP + 1.05), (1.7, 5.98, TOP + 1.05)], .10, gal))
    for i, x in enumerate(np.linspace(-1.3, 1.3, 7)): obj(coll, "baraS", tube([(x, 5.98, TOP - .05), (x, 5.98, TOP + 1.05)], .065, (cor, tq)[i % 2]))
    # acoperiș: con în dungi, cu marginea ondulată
    n = 96; V, A, Fc = [], [], []; rows = 14
    for r in range(rows + 1):
        t = r / rows
        for i in range(n):
            a = 2 * math.pi * i / n; R = 2.75 * (1 - t) ** .92; sc = .16 * abs(math.sin(a * 8)) * (1 - t) ** 3 if r == 0 else 0; V.append((R * math.cos(a), 4.75 + R * math.sin(a), TOP + 2.75 - sc + 1.95 * t ** .82))
    m1, m2 = cloth("prelata_rosie", (.95, .13, .09)), cloth("prelata_alba", (.92, .90, .86)); me = bpy.data.meshes.new("acoperis")
    for r in range(rows):
        for i in range(n): Fc.append((r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i))
    me.from_pydata(V, [], Fc); me.materials.append(m1); me.materials.append(m2)
    for p in me.polygons: p.material_index = (p.index % n) // 6 % 2; p.use_smooth = True
    o = obj(coll, "acoperis", me); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .05
    obj(coll, "glob", bpy.data.meshes.new_from_object(bpy.data.objects["acoperis"]) if False else ball_mesh("glob_acop", .24, gal), (0, 4.75, TOP + 4.75))
    # scara din spate-stânga
    for y in (6.35, 7.15): pass
    for s in (-1, 1): obj(coll, "scara", tube([(-1.95 + s * .0, 6.0 + s * .0, TOP + .9), (-1.95, 6.05, TOP)], .07, gal))


def ball_mesh(name, r, m, seg=32):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth()
    if m: me.materials.append(m)
    return me


def torus(R, r, m, name="inel", n=72, k=18, squash=1.0, a0=0, a1=2 * math.pi):
    V, Fc = [], []; full = abs(a1 - a0 - 2 * math.pi) < 1e-6; nn = n if full else n + 1
    for i in range(nn):
        a = a0 + (a1 - a0) * i / n
        for j in range(k): b = 2 * math.pi * j / k; V.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * squash * math.sin(b)))
    for i in range(n):
        for j in range(k): Fc.append((i * k + j, ((i + 1) % nn) * k + j, ((i + 1) % nn) * k + (j + 1) % k, i * k + (j + 1) % k))
    return mesh(name, V, Fc, m)


def pit(coll):
    """Piscină cu margini moi din segmente colorate, ca la locurile de joacă."""
    cols = ["alb", "albastru", "galben", "alb", "coral", "turcoaz2"]; seg = 12
    for lv, (z, r) in enumerate(((.17, .27), (.56, .25))):
        for i in range(seg):
            c = cols[(i + lv * 2) % len(cols)]; a0 = 2 * math.pi * (i + .5 * lv) / seg; m = mat("perna_" + c, C[c], .38, .55, .2, .08); g = .018
            # segment umflat la mijloc, strâns la capete
            n, k = 18, 18; V, Fc = [], []
            for q in range(n + 1):
                t = q / n; a = a0 + g + (2 * math.pi / seg - 2 * g) * t; e = min(1.0, (min(t, 1 - t) * n / 3.0 + .02)) ; rr = r * math.sqrt(max(0.0, 1 - (1 - e) ** 2)) if e < 1 else r
                for j in range(k): b = 2 * math.pi * j / k; V.append((PIT[0] + (PR + .24 + rr * math.cos(b)) * math.cos(a), PIT[1] + (PR + .24 + rr * math.cos(b)) * math.sin(a), z + rr * .92 * math.sin(b)))
            for q in range(n):
                for j in range(k): Fc.append((q * k + j, (q + 1) * k + j, (q + 1) * k + (j + 1) % k, q * k + (j + 1) % k))
            for q, a in ((0, a0 + g * .8), (n, a0 + 2 * math.pi / seg - g * .8)):  # capetele, închise
                V.append((PIT[0] + (PR + .24) * math.cos(a), PIT[1] + (PR + .24) * math.sin(a), z)); c0 = len(V) - 1
                for j in range(k): Fc.append((c0, q * k + j, q * k + (j + 1) % k) if q == 0 else (c0, q * k + (j + 1) % k, q * k + j))
            obj(coll, "perna", mesh("perna", V, Fc, m))


# ---------- natura ----------
def leafy(name, blobs, n, m, size=.19, seed=1):
    """Coroană din multe frunze rotunjite, puțin îndoite, așezate pe câteva bile suprapuse."""
    rng = np.random.default_rng(seed); W = np.array([b[3] ** 2 for b in blobs]); W = W / W.sum(); V, Fc, A = [], [], []
    shape = np.array([(0, 0), (.26, .16), (.42, .45), (.34, .78), (0, 1.0), (-.34, .78), (-.42, .45), (-.26, .16)])
    for _ in range(n):
        b = blobs[rng.choice(len(blobs), p=W)]; d = rng.normal(size=3); d /= np.linalg.norm(d); p = np.array(b[:3]) + d * b[3] * rng.uniform(.80, 1.06)
        if any(np.linalg.norm(p - np.array(q[:3])) < q[3] * .74 for q in blobs): continue
        t = rng.normal(size=3); t[2] -= .35; t -= d * (t @ d) * .72; t /= np.linalg.norm(t); w = np.cross(t, d); w /= np.linalg.norm(w) + 1e-9; nn = np.cross(w, t); s = size * rng.uniform(.75, 1.3); k = len(V)
        for x, y in shape: V.append(p + (w * x + t * y) * s + nn * s * (.22 * abs(x) - .20 * y * y))
        Fc.append(tuple(range(k, k + 8))); A += [np.clip(.42 * (d[2] * .5 + .5) + rng.uniform(0, .30), 0, 1)] * 8
    return mesh(name, V, Fc, m, A)


def trees(coll, rng):
    m = mat("frunze", (.20, .56, .035), .42, .15, vary=.42); m2 = mat("frunze2", (.36, .62, .05), .42, .15, vary=.40); tr = mat("scoarta", C["trunchi"], .8, 0)
    kinds = [leafy("coroana0", [(0, 0, 0, 1.45), (1.0, .2, -.35, 1.0), (-1.0, -.1, -.3, 1.05), (.1, -.5, .75, .95)], 5200, m, .22, 1), leafy("coroana1", [(0, 0, 0, 1.5), (.2, 0, 1.05, 1.1), (-.35, .2, -.75, 1.1)], 5000, m2, .22, 2)]
    trunk = tube([(0, 0, -3.4), (.05, .02, -2.2), (0, 0, -1.0), (0, 0, .2)], .24, tr, "trunchi", 14)
    spots = [(-5.6, 7.2, 1.25), (5.9, 7.6, 1.3), (-8.6, 10.5, 1.5), (8.8, 11.2, 1.5), (-4.0, 13.5, 1.6), (3.6, 14.2, 1.7), (-12, 14, 1.8), (12.2, 14.5, 1.8), (0.2, 17, 1.8), (-8, 18, 2.0), (7.6, 18.5, 2.0), (-16, 19, 2.2), (16, 19, 2.2)]
    for i, (x, y, s) in enumerate(spots):
        z = 3.3 * s; o = obj(coll, "copac", kinds[i % 2], (x, y, z), (0, 0, rng.uniform(0, 6.28)), s); obj(coll, "trunchi", trunk, (x, y, z), (0, 0, 0), s)
    bush = leafy("tufis", [(0, 0, .25, .62), (.55, .1, .15, .45), (-.55, 0, .15, .48)], 1500, m, .15, 5)
    for x, y, s in ((-3.9, 4.2, 1.1), (4.1, 4.4, 1.2), (-6.4, 3.4, 1.3), (6.8, 3.6, 1.25), (-5.0, 1.3, .8), (5.3, 1.0, .85), (-9, 6, 1.6), (9.4, 6.4, 1.6), (2.9, 7.6, 1.3), (-2.9, 7.7, 1.3)): obj(coll, "tufis", bush, (x, y, 0), (0, 0, rng.uniform(0, 6.28)), s)


def grass(coll, rng, dens=1.0, zone=((-7.5, 7.5, -8.5, 6.5, .40), (-16, 16, 6.5, 13, .75)), liber=None):
    m = mat("iarba", (.17, .50, .03), .5, .1, vary=.45); kinds = []
    for q in range(3):
        V, Fc, A = [], [], []
        for _ in range(46):
            x, y = rng.uniform(-.30, .30, 2); a = rng.uniform(0, 6.28); h = rng.uniform(.10, .24); w = rng.uniform(.010, .017); dx, dy = math.cos(a) * w, math.sin(a) * w; lx, ly = rng.normal(0, .045, 2); k = len(V)
            V += [(x - dx, y - dy, -.01), (x + dx, y + dy, -.01), (x + dx * .8 + lx * .3, y + dy * .8 + ly * .3, h * .55), (x - dx * .8 + lx * .3, y - dy * .8 + ly * .3, h * .55), (x + lx, y + ly, h)]; Fc += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]; v = rng.uniform(0, .55); A += [v * .4, v * .4, v, v, min(1, v + .35)]
        kinds.append(mesh(f"smoc{q}", V, Fc, m, A))
    n = 0
    for x0, x1, y0, y1, st in zone:
        for x in np.arange(x0, x1, st / math.sqrt(dens)):
            for y in np.arange(y0, y1, st / math.sqrt(dens)):
                px, py = x + rng.uniform(-.2, .2), y + rng.uniform(-.2, .2)
                if (px - PIT[0]) ** 2 + (py - PIT[1]) ** 2 < (PR + .52) ** 2 or (liber and liber(px, py)): continue
                obj(coll, "g", kinds[n % 3], (px, py, 0), (0, 0, rng.uniform(0, 6.28)), rng.uniform(.8, 1.35) * (1.6 if y0 > 6 else 1)); n += 1
    return n


def flowers(coll, rng, zona=(-7, 7, -7, 6.5), n=130, liber=None):
    st = mat("tulpina", (.12, .42, .04), .5, .1); mid = mat("miez", (1.0, .55, .02), .5, .2); r = 0
    pal = [mat("petala_" + k, C[k], .5, .2, .3, .03) for k in ("alb", "roz", "galben", "mov")]; heads = []
    for m in pal:
        bm = bmesh.new()
        for i in range(6):
            a = i * math.pi / 3; M = np.array([math.cos(a), math.sin(a)]) * .052
            g = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1); 
            for v in g["verts"]:
                x, y, z = v.co.x * .048, v.co.y * .030, v.co.z * .012; v.co = Vector((M[0] + x * math.cos(a) - y * math.sin(a), M[1] + x * math.sin(a) + y * math.cos(a), z))
        me = bpy.data.meshes.new("floare"); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(m); heads.append(me)
    stem = tube([(0, 0, 0), (.01, 0, .14), (0, 0, .27)], .008, st, "tulpina", 6); core = ball_mesh("miez", .03, mid, 12)
    for i in range(n):
        x, y = rng.uniform(*zona[:2]), rng.uniform(*zona[2:])
        if (x - PIT[0]) ** 2 + (y - PIT[1]) ** 2 < (PR + .6) ** 2 or (abs(x) < 1.9 and y > -1) or (liber and liber(x, y)): continue
        s = rng.uniform(.9, 1.5); t = (rng.uniform(-.35, .1), rng.uniform(-.25, .25), rng.uniform(0, 6)); obj(coll, "tulpina", stem, (x, y, 0), (0, 0, 0), s); obj(coll, "floare", heads[int(rng.integers(4))], (x, y, .275 * s), t, s); obj(coll, "miez", core, (x, y, .285 * s), (0, 0, 0), s)


def house(coll, x, y, rz, wall, roof, s=1.0):
    e = bpy.data.objects.new("casa", None); coll.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, rz); e.scale = (s,) * 3
    def put(me, loc, rot=(0, 0, 0)): o = obj(coll, "casa_p", me, loc, rot); o.parent = e
    alb = mat("tamplarie", C["alb"], .4, .4); put(rbox(5.2, 4.0, 3.6, mat("perete_" + wall, C[wall], .7, 0), .12), (0, 0, 1.8))
    V = [(-3.05, -2.5, 3.45), (3.05, -2.5, 3.45), (3.05, 2.5, 3.45), (-3.05, 2.5, 3.45), (-2.75, 0, 5.9), (2.75, 0, 5.9)]; me = mesh("fronton", V, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], mat("acoperis_" + roof, C[roof], .55, .2), smooth=False); o = obj(coll, "acop", me); o.parent = e; b = o.modifiers.new("b", "BEVEL"); b.width = .14; b.segments = 3
    tl = mat("tigla_" + roof, tuple(min(1, c * 1.15 + .02) for c in C[roof]), .5, .25); tm = rbox(.62, .52, .10, tl, .05)
    ang = math.atan2(2.45, 2.5)
    for r in range(6):
        for c in range(10): put(tm, (-2.75 + c * .61 + (.3 if r % 2 else 0), -2.52 + r * .43, 3.55 + r * .425), (ang, 0, 0))
    gl = mat("geam", (.35, .70, .95), .12, 1.0)
    for wx in (-1.5, 1.5): put(rbox(1.15, .12, 1.25, alb, .06), (wx, -2.02, 2.15)); put(rbox(.42, .06, .48, gl, .03), (wx - .25, -2.09, 2.43)); put(rbox(.42, .06, .48, gl, .03), (wx + .25, -2.09, 2.43)); put(rbox(.42, .06, .48, gl, .03), (wx - .25, -2.09, 1.88)); put(rbox(.42, .06, .48, gl, .03), (wx + .25, -2.09, 1.88)); put(rbox(1.3, .3, .2, mat("lemn_cald", C["crem"], .45, .3), .05), (wx, -2.15, 1.42))
    put(rbox(1.05, .16, 2.05, mat("usa", C["turcoaz"], .4, .5), .12), (0, -2.02, 1.05)); put(ball_mesh("clanta", .06, mat("plastic_galben", C["galben"], .25, 1.0), 12), (.35, -2.14, 1.0)); put(rbox(.55, .55, 1.4, mat("cos", C["coral"], .7, 0), .06), (1.5, .6, 5.4))


def fence(coll):
    alb = mat("gard_alb", C["alb"], .5, .3); p = bpy.data.meshes.new("ulucă"); bm = bmesh.new()
    pr = [(-.13, 0), (.13, 0), (.13, .92), (0, 1.14), (-.13, .92)]; a = [bm.verts.new((x, -.035, z)) for x, z in pr]; b = [bm.verts.new((x, .035, z)) for x, z in pr]; bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(5): bm.faces.new((a[i], b[i], b[(i + 1) % 5], a[(i + 1) % 5]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.018, segments=2, affect="EDGES"); bm.to_mesh(p); bm.free(); p.materials.append(alb); rail = rbox(24, .06, .13, alb, .02)
    for x in np.arange(-11.8, 12, .40): obj(coll, "uluca", p, (x, 8.6, 0))
    for z in (.33, .78): obj(coll, "sipca", rail, (0, 8.66, z))


def cloud(name, blobs, m, h=.06):
    """Nor moale: bile topite una în alta."""
    B = np.array(blobs, F); lo = (B[:, :3] - B[:, 3:4]).min(0) - .25; hi = (B[:, :3] + B[:, 3:4]).max(0) + .25; ax = [np.arange(a, b, h, dtype=F) for a, b in zip(lo, hi)]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); d = np.full(X.shape, 9.0, F); k = .30
    for x, y, z, r in B: e = np.sqrt((X - x) ** 2 + (Y - y) ** 2 + (Z - z) ** 2) - r; q = np.clip(.5 + .5 * (d - e) / k, 0, 1); d = d + (e - d) * q - k * q * (1 - q)
    q = np.clip(.5 + .5 * (d + (Z + .30)) / .35, 0, 1); d = d * q - (Z + .30) * (1 - q) + .35 * q * (1 - q)  # baza turtită, dar rotunjită
    from skimage.measure import marching_cubes  # aici, nu sus: planul camerei (slide_curve) se citește și fără scikit-image
    v, f, _, _ = marching_cubes(d, 0); me = bpy.data.meshes.new(name); v = v * h + lo; me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(F).ravel()); f = f[:, ::-1].astype(np.int32); me.loops.add(len(f) * 3); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, len(f) * 3, 3, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(m); return me


def clouds(coll, locuri=None):
    m = bpy.data.materials.new("nor"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); em = N.new("ShaderNodeEmission"); L.new(em.outputs[0], N["Material Output"].inputs[0])
    g = N.new("ShaderNodeNewGeometry"); d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = Vector((-.35, -.35, .87)); L.new(g.outputs["Normal"], d.inputs[0]); r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "B_SPLINE"; mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; L.new(d.outputs["Value"], mr.inputs["Value"]); L.new(mr.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].position = .15; e[0].color = (.50, .70, .96, 1); e[1].position = .78; e[1].color = (1, 1, 1, 1); L.new(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = .96
    A = cloud("nor0", [(0, 0, 0.1, .62), (.75, 0, .02, .48), (-.75, .05, .0, .50), (.25, 0, .48, .52), (-.32, 0, .38, .42), (1.35, 0, -.05, .28), (-1.35, 0, -.05, .30)], m); B = cloud("nor1", [(0, 0, .1, .52), (.6, 0, .28, .50), (-.62, 0, .0, .40), (1.2, 0, .0, .36)], m)
    for i, (x, y, z, s) in enumerate(locuri or ((-13, 46, 27, 6.2), (12, 50, 31, 7), (1.5, 58, 40, 7.5), (-25, 54, 37, 8), (25, 52, 24, 6), (-4.5, 60, 20, 5.5), (9, 62, 50, 8))): obj(coll, "nor", (A, B)[i % 2], (x, y, z), (0, 0, .1 * i), s)


def hills(coll):
    m = mat("deal", (.22, .56, .07), .9, 0); m2 = mat("deal2", (.33, .66, .20), .9, 0)
    for x, y, r, h, mm in ((-22, 38, 21, 7, m), (20, 40, 24, 8.5, m), (0, 52, 34, 10, m2), (-46, 50, 30, 10, m2), (46, 52, 30, 11, m2)): obj(coll, "deal", ball_mesh("deal", 1, mm, 64), (x, y, -.4), (0, 0, 0), (r, r * .55, h))


def sky(sc, strength=1.0):
    w = bpy.data.worlds.new("cer"); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); r = N.new("ShaderNodeValToRGB"); L.new(sp.outputs["Z"], r.inputs[0]); e = r.color_ramp.elements
    e[0].position = 0.0; e[0].color = (.74, .92, 1.0, 1); e[1].position = .75; e[1].color = (.055, .34, .92, 1); q = e.new(.22); q.color = (.30, .68, 1.0, 1); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength


def light(sc, coll, kind, energy, loc, tgt, size=1.0, col=(1, 1, 1), angle=.045):
    l = bpy.data.lights.new("lumina", kind); l.energy = energy; l.color = col
    if kind == "AREA": l.size = size
    else: l.angle = angle
    o = bpy.data.objects.new("lumina", l); coll.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o


def ground(coll):
    """Solul verde, cu o gaură rotundă pentru piscină."""
    n = 96; R = [PR + .16, PR + .6, 6, 14, 40, 130]; V = [(PIT[0] + r * math.cos(2 * math.pi * i / n), PIT[1] + r * math.sin(2 * math.pi * i / n), 0) for r in R for i in range(n)]
    Fc = [(a * n + i, (a + 1) * n + i, (a + 1) * n + (i + 1) % n, a * n + (i + 1) % n) for a in range(len(R) - 1) for i in range(n)]; obj(coll, "sol", mesh("sol", V, Fc, mat("sol", (.11, .33, .03), .9, 0)), (0, 0, -.004))
    V = [(PIT[0] + r * math.cos(2 * math.pi * i / n), PIT[1] + r * math.sin(2 * math.pi * i / n), z) for r, z in ((PR + .16, .2), (PR + .1, -1.0), (.01, -1.0)) for i in range(n)]
    obj(coll, "fund", mesh("fund", V, [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(2) for i in range(n)], mat("fund", (.03, .22, .24), .8, 0)))


def build(sc, full=True, dens=1.0):
    coll = sc.collection; rng = np.random.default_rng(7); sky(sc); ground(coll)
    slide(coll); tower(coll); pit(coll); hills(coll); clouds(coll); light(sc, coll, "SUN", 4.1, (-5, -7, 9.5), (0, 0, 0), col=(1, .925, .80))
    if full: trees(coll, rng); grass(coll, rng, dens); flowers(coll, rng); house(coll, -8.2, 13.2, .35, "crem", "coral", 1.15); house(coll, 9.0, 14.5, -.35, "roz", "albastru", 1.1); fence(coll)


def key(sc, coll, only, energy=260, off=(-2.6, -4.6, 2.6)):
    """Lumina de față a personajului: rotundă, moale, îl urmează și cade doar pe el (light linking)."""
    o = light(sc, coll, "AREA", energy, off, (0, 0, 1), 2.6, (1, .96, .92)); o.data.shape = "DISK"; c = bpy.data.collections.new("doar_blup")
    for x in only: c.objects.link(x)
    o.light_linking.receiver_collection = c; o.visible_glossy = False; return o


def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def altfel(sc):
    """De chemat înainte de fiecare cadru. Cu „persistent data”, dacă un obiect care se mișcă are exact aceeași poză ca în cadrul randat
    înainte pe aceeași mașină, Cycles crede că nu s-a schimbat nimic, dar îi caută mișcarea în alt loc: obiectul iese întunecat sau
    negru („Numără oițele”, cadrele 199–206, 22 dec. 2026). O deplasare sub o sutime de pixel, când da, când nu, e destul ca două
    cadre la rând să nu fie niciodată identice."""
    sc["altfel"] = 1 - sc.get("altfel", 0)
    for o in sc.objects:
        if o.animation_data: o.delta_location.x = 1e-5 * sc["altfel"]


LAT = None  # (cât se apropie, cât se mută în sus): același film, pe lat (1920×1080), pentru televizor; vezi randare.py și studio/kids_film_lat.py


def camera(sc, loc, tgt, lens=50, focus=None, fstop=2.0):
    c = sc.camera; z, dy = LAT or (1.0, 0.0); lens *= z
    if c is None: cam = bpy.data.cameras.new("cam"); c = bpy.data.objects.new("cam", cam); sc.collection.objects.link(c); sc.camera = c
    c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens; c.data.sensor_fit = "VERTICAL"; c.data.sensor_height = 36; c.data.clip_end = 400; c.data.shift_y = dy
    if focus is not None: c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector(focus) - Vector(loc)).length; c.data.dof.aperture_fstop = fstop
    else: c.data.dof.use_dof = False
    return c


def setup(sc, w=1080, h=1920, spp=16, look="Khronos PBR Neutral", threads=4, exposure=0.0):
    """Setările de randare. Măsurate pe GitHub (22 dec. 2026, 540×960, 16 mostre): cu 1 reflexie în loc de 2, fără arbore de
    lumini și cu subsurface Burley imaginea e la fel, iar cadrul iese de circa două ori mai repede. Datele nu se păstrează între
    cadre: la „Nu vreau la baie!”, pe una din cele 18 mașini, marginea căzii a rămas neagră de la un cadru încolo. Fără ele, cadrul
    ține cel mult o secundă în plus."""
    sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = spp; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.adaptive_min_samples = 4
    cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 1; cy.use_light_tree = False; cy.denoising_prefilter = "FAST"; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4
    sc.render.use_persistent_data = False; sc.view_settings.view_transform = look; sc.view_settings.exposure = exposure; sc.render.threads_mode = "FIXED"; sc.render.threads = threads; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "PNG"
