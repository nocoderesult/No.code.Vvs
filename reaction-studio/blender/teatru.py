"""Teatrul făcut acasă, în pod („Ce îi lipsește?”): pereți și acoperiș din scânduri de miere, grinzi cu beculețe, o fereastră
rotundă prin care intră soarele ca un reflector, cortină din pături în dungi prinsă cu cârlige de rufe pe o sfoară, în spatele ei un
fundal bleumarin cu stele și semilună de carton, valize vechi, gramofon, tobă, mingi, covor împletit și podiumul rotund al celui mic.
Personajele joacă pe covor, la z = 0; axa Y negativă vine spre cameră. Cortina e o pânză adevărată: are mereu aceeași lățime, deci cu
cât e mai strânsă, cu atât are cutele mai adânci. Nicio ladă cu capac: copiii ar încerca să se închidă în ea (docs/GRESELI.md, 1)."""
from __future__ import annotations

import math

import numpy as np

try:  # fără Blender rămân doar numerele: sunetul și planul randării au nevoie numai de ele
    import bpy
    import blup as B
    import dormitor as DO
    import hol as H
    import livada as V
    import lume as L
    import odaie as O
    import piata as PI
except ImportError:
    bpy = B = DO = H = V = L = O = PI = None

A3 = lambda *p: np.array(p, float)
YW, SUS, STR, JOSS = 3.6, 7.9, 5.2, 2.1  # peretele din spate; creasta; jumătatea podului la streașină; streașina
YC, ZC, XC, PANZA, CUTE = 1.35, 4.62, 3.15, 3.65, 7  # cortina: planul, sfoara, marginea de afară, lățimea unei pături, câte cute
FX, FZ, FR = 0.0, 6.00, .60  # fereastra rotundă
TAB = (1.15, -.10, .86)  # podiumul celui mic: x, y, înălțimea
UNGHI = math.atan2(SUS - JOSS, STR)


def _inele(k, n):
    """Triunghiurile dintre k inele de câte n puncte (plasele mari primesc doar triunghiuri: docs/GRESELI.md, 2.54)."""
    return [f for i in range(k - 1) for j in range(n) for a, b, d, e in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j),) for f in ((a, b, d), (a, d, e))]


# ---------------------------------------------------------------- podul
def pod(c):
    """Peretele din scânduri în picioare, acoperișul în două ape, căpriorii și grinda."""
    mi = PI.lemn(bpy, "scandura_p", (.60, .285, .095), (.40, .165, .048), .8); gr = PI.lemn(bpy, "grinda", (.30, .120, .038), (.19, .068, .020), .7)
    L.obj(c, "spate", L.rbox(12, .04, 9, L.mat("spate_p", (.10, .035, .010), .9, 0), .01), (0, YW + .10, 4.2)); L.obj(c, "spate", L.rbox(12, .04, 9, L.mat("spate_p", (.10, .035, .010), .9, 0), .01), (0, YW + .16, 4.2))
    for i in range(17): L.obj(c, "scandura_p", L.rbox(8.4, .10, .60, mi, .02), (-4.96 + .62 * i, YW + .02 * ((i * 7) % 3 - 1), 4.1), (0, math.pi / 2, 0))
    y0, y1 = -.5, YW + .1
    for s in (-1, 1):
        for k in range(13): d = .31 + .62 * k; L.obj(c, "scandura_a", L.rbox(y1 - y0, .60, .08, mi, .02), (s * d * math.cos(UNGHI), (y0 + y1) / 2, SUS - d * math.sin(UNGHI)), (s * UNGHI, 0, math.pi / 2))
        for y in (.75, 2.15, YW - .16): L.obj(c, "caprior", L.rbox(7.8, .20, .26, gr, .035), (s * 3.9 * math.cos(UNGHI), y, SUS - .20 - 3.9 * math.sin(UNGHI)), (0, s * UNGHI, 0))
    L.obj(c, "grinda", L.rbox(6.4, .22, .26, gr, .035), (0, YW - .20, 4.78))


def fereastra(c):
    """Fereastra rotundă: ramă crem, șipci în cruce, cer de zi cu un nor. E lipită de perete, nu decupată: camera abia se mișcă."""
    m = bpy.data.materials.new("cer_f"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); e = N.new("ShaderNodeEmission"); e.inputs[1].default_value = 1.35; K.new(e.outputs[0], N["Material Output"].inputs[0]); m.cycles.emission_sampling = "NONE"
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Generated"], sp.inputs[0]); ra = N.new("ShaderNodeValToRGB"); q = ra.color_ramp.elements; q[0].color = (.72, .92, 1.0, 1); q[1].color = (.10, .46, .98, 1); K.new(sp.outputs[2], ra.inputs[0]); K.new(ra.outputs[0], e.inputs[0])
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False); y = YW - .09; L.obj(c, "cer_f", L.mesh("cer_f", [(FR * math.cos(u), 0, FR * math.sin(u)) for u in a], [tuple(range(48))], m, smooth=False), (FX, y, FZ))
    al = O.lumina_proprie("nor_f", (1.0, .98, .95), 1.25); v = DO.nor(((-.16, 0, .10), (0, .06, .13), (.15, .01, .09)), -.07); L.obj(c, "nor_f", L.mesh("nor_f", v, [tuple(range(len(v)))[::-1]], al, smooth=False), (FX + .10, y - .01, FZ + .08))
    cr = L.mat("rama_f", (.92, .86, .72), .40, .4); L.obj(c, "rama_f", L.torus(FR + .06, .085, cr, "rama_f"), (FX, y - .03, FZ), (math.pi / 2, 0, 0))
    for r in (0, math.pi / 2): L.obj(c, "sipca", L.rbox(2 * FR, .06, .065, cr, .02), (FX, y - .04, FZ), (0, r, 0))


def fascicul(c):
    """Raza de soare care cade din fereastră pe scenă, cu fire de praf aurii în ea: reflectorul teatrului."""
    P0, P1, r0, r1 = A3(FX, YW - .25, FZ), A3(-.30, -.75, 0), FR * .86, 1.30; ax = (P1 - P0) / np.linalg.norm(P1 - P0); e1 = np.cross(ax, A3(0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); n, k = 56, 16; W, ST = [], []
    for i in range(k):  # începe abia din fața fundalului: dacă trecea prin el, se vedea o pată în formă de U
        u = .33 + .67 * i / (k - 1); ST += [min(1.0, (u - .33) / .14) ** 1.3 * max(0.0, 1 - max(0.0, u - .42) / .24) ** 1.2] * n; p, r = P0 + (P1 - P0) * u, r0 + (r1 - r0) * u; W += [p + r * (math.cos(a) * e1 + math.sin(a) * e2) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    m = bpy.data.materials.new("raza_s"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); t, e, x, w = (N.new(f"ShaderNode{q}") for q in ("BsdfTransparent", "Emission", "MixShader", "LayerWeight")); e.inputs[0].default_value = (1.0, .80, .46, 1); e.inputs[1].default_value = 1.0; w.inputs[0].default_value = .5
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"
    for q, v in (("From Min", .92), ("From Max", .15), ("To Min", .0), ("To Max", .10)): r.inputs[q].default_value = v
    K.new(w.outputs["Facing"], r.inputs["Value"]); at, mu = N.new("ShaderNodeAttribute"), N.new("ShaderNodeMath"); at.attribute_name = "v"; mu.operation = "MULTIPLY"; K.new(r.outputs[0], mu.inputs[0]); K.new(at.outputs["Fac"], mu.inputs[1]); K.new(mu.outputs[0], x.inputs[0]); K.new(t.outputs[0], x.inputs[1]); K.new(e.outputs[0], x.inputs[2]); K.new(x.outputs[0], N["Material Output"].inputs[0]); m.cycles.emission_sampling = "NONE"
    o = L.obj(c, "raza_s", O.retea("raza_s", np.array(W), _inele(k, n), m, ST)); o.visible_shadow = o.visible_glossy = o.visible_diffuse = False
    rng = np.random.default_rng(4); me = L.ball_mesh("praf", 1.0, O.lumina_proprie("praf", (1.0, .82, .45), 1.5), 8); F = []
    for i in range(46):
        u, a, q = rng.uniform(.36, .80), rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(0, .8)); p = P0 + (P1 - P0) * u + (r0 + (r1 - r0) * u) * q * (math.cos(a) * e1 + math.sin(a) * e2); d = L.obj(c, "praf", me, tuple(p), (0, 0, 0), (rng.uniform(.010, .020),) * 3); d.visible_shadow = False; F.append((d, p, rng.uniform(0, 6.28), rng.integers(1, 4)))
    return F


def praf(F, t, total):
    for o, p, f, k in F: a = 2 * math.pi * k * t / total + f; o.location = tuple(p + A3(.16 * math.sin(a), .10 * math.cos(a), .20 * math.sin(a * 1.0 + 1.3)))


# ---------------------------------------------------------------- cortina
def mat_dungi():
    """Pături în dungi late, turcoaz și crem; culoarea se citește din pânză (0–1 pe lățime), deci dungile stau lipite de ea."""
    m = L.mat("patura", (.01, .42, .46), .86, .0, .0, .1); N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = .45; b.inputs["Sheen Roughness"].default_value = .5
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "v"; mu, fr, gt, mx = N.new("ShaderNodeMath"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath"), N.new("ShaderNodeMix"); mu.operation, fr.operation, gt.operation = "MULTIPLY", "FRACT", "GREATER_THAN"; mu.inputs[1].default_value = 4.5; gt.inputs[1].default_value = .5; mx.data_type = "RGBA"
    K.new(a.outputs["Fac"], mu.inputs[0]); K.new(mu.outputs[0], fr.inputs[0]); K.new(fr.outputs[0], gt.inputs[0]); K.new(gt.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (.004, .36, .40, 1); mx.inputs[7].default_value = (.93, .84, .66, 1)
    um, hs = N.new("ShaderNodeAttribute"), N.new("ShaderNodeHueSaturation"); um.attribute_name = "umbra"; K.new(um.outputs["Fac"], hs.inputs["Value"]); K.new(mx.outputs[2], hs.inputs["Color"]); K.new(hs.outputs[0], b.inputs["Base Color"]); return m


def panza(parte, desc, t=0.0, umfl=(), nu=190, nv=24):
    """Punctele unei pături: parte −1 / +1, desc = funcție de timp (0 închisă … 1 deschisă). Marginea de jos rămâne puțin în urmă.
    umfl = cine împinge pânza din spate: (x, z, raza, cât)."""
    u, w = np.linspace(0, 1, nu), np.linspace(0, 1, nv); U, W = np.meshgrid(u, w, indexing="ij"); d = np.array([desc(t - 2.6 * q) for q in w])[None, :]
    lat = XC - .02 - 1.60 * d; am = lat / (math.pi * CUTE) * np.sqrt(np.maximum(PANZA / lat - 1, .02)); f = 2 * math.pi * CUTE * U + .9 * parte + .35 * np.sin(2.1 * W + parte)
    x = XC - U * lat; y = YC + am * (.72 + .55 * W) * np.sin(f) + .02 * np.sin(2.7 * f + 1) * W + .03 * W * math.sin(t * .11 + parte); z = ZC - .06 - W * (ZC - .12) - .045 * (1 - W) ** 6 * np.abs(np.sin(math.pi * 6 * U))
    um = np.ones_like(x)
    for ux, uz, ur, uk in umfl:
        a, b = (parte * x - ux) / ur, (z - uz) / ur; k = np.clip(1 - a * a - b * b, 0, 1); m = min(1.0, 3 * uk); y = y - .7 * (y - YC) * m * k ** .5 - uk * k ** .8; um = um * (1 + m * np.clip(1.35 - a * a - b * b, 0, 1) ** .5 * np.clip(.34 * b - .26 * a - .02, -.42, .22))
    adanc = .5 + .5 * np.sin(f); return np.stack([parte * x, y, z], -1), U, um * (1.10 - .72 * adanc ** 1.5)  # sin(f) mare = cuta merge în spate, deci e în umbră


def cortina(c):
    """Cele două pături (se refac la fiecare cadru), sfoara și cârligele de rufe."""
    m = mat_dungi(); r = {"panza": [], "carlige": []}; sf = L.mat("sfoara_c", (.86, .74, .52), .8, 0); x = np.linspace(-3.9, 3.9, 60); L.obj(c, "sfoara_c", L.tube([(q, YC, ZC + .05 - .05 * math.cos(q * .8)) for q in x], .028, sf, "sfoara_c", 10)); le = L.mat("carlig_l", (.85, .56, .26), .55, .2)
    for p in (-1, 1): o = L.obj(c, "patura", bpy.data.meshes.new("patura")); o.data.materials.append(m); r["panza"].append(o); r["carlige"].append([L.obj(c, "carlig_l", L.rbox(.085, .13, .27, le, .025)) for _ in range(6)])
    return r


def trage(r, desc, t, umfl=()):
    """Pune cortina ca la cadrul t; „desc” e funcția de deschidere, „umfl” = cine se ghicește în spatele ei."""
    for p, o, K in zip((-1, 1), r["panza"], r["carlige"]):
        P, U, um = panza(p, desc, t, umfl); nu, nv = P.shape[:2]; m = o.data.materials[0]; vechi = o.data; o.data = bpy.data.meshes.new("patura"); B.set_mesh(o.data, np.asarray(P.reshape(-1, 3), np.float32), B.grid_faces(nu, nv)[:, ::(1 if p > 0 else -1)], {"v": U.reshape(-1).astype(np.float32), "umbra": um.reshape(-1).astype(np.float32)}); o.data.materials.append(m); bpy.data.meshes.remove(vechi)
        for k, g in enumerate(K): q = P[int((k + .5) / 6 * (nu - 1)), 0]; g.location = (q[0], q[1], ZC - .03); g.rotation_euler = (0, .10 * math.sin(3 * k + p), .25 * math.sin(5 * k))


# ---------------------------------------------------------------- fundalul de carton
def _stea(r): return [(x, z) for x, _, z in DO.stea5(r)]


def fundal(c):
    """Panoul bleumarin cu stele aurii, semiluna de carton pe sfoară și norii de jos."""
    L.obj(c, "fundal", L.rbox(6.2, .06, 4.36, L.mat("fundal", (.016, .034, .200), .82, 0), .03), (0, 3.30, 2.18)); au = L.mat("carton_aur", (1.0, .58, .06), .42, .5); al = L.mat("carton_alb", (.90, .88, .95), .7, .1); r = []; rng = np.random.default_rng(12)
    for x, z, q in ((-1.22, 3.42, .20), (-.52, 2.78, .10), (.66, 3.60, .15), (1.30, 2.80, .20), (-1.36, 2.20, .13), (1.02, 1.90, .10), (-.62, 4.00, .11), (1.36, 3.98, .11), (-1.02, 1.35, .10), (.52, 2.55, .08)):
        o = H.pune(c, "stea_c", _stea(q), 0, .05, au, netezit=.015); o.location = (x, 3.23, z); o.rotation_euler = (math.pi / 2, 0, 0); r.append((o, float(rng.uniform(0, 6.28))))
    a, b = np.linspace(.62 * math.pi, 1.95 * math.pi, 40), np.linspace(1.86 * math.pi, .71 * math.pi, 34); C = [(.46 * math.cos(u), .46 * math.sin(u)) for u in a] + [(.17 + .37 * math.cos(u), .10 + .37 * math.sin(u)) for u in b]
    o = H.pune(c, "semiluna", C, 0, .07, L.mat("carton_luna", (1.0, .74, .22), .40, .5), netezit=.02); o.location = (-.02, 3.12, 3.34); L.obj(c, "sfoara_l", L.tube([(-.02, 3.12, 3.78), (-.02, 3.12, 5.6)], .012, L.mat("sfoara_c", (.86, .74, .52), .8, 0), "sfoara_l", 6)); r.append((o, 1.0))
    for x, y, k in ((-1.30, 3.05, 1.55), (1.35, 3.00, 1.40), (.05, 3.18, 1.2)): v = [(px * k, pz * k) for px, _, pz in DO.nor(((-.42, 0, .24), (-.14, .14, .30), (.20, .12, .32), (.48, .02, .23)), -.16)]; o = H.pune(c, "nor_c", v, 0, .06, al, netezit=.02); o.location = (x, y, .52 * k * .62)
    return r


# ---------------------------------------------------------------- lucrurile din pod
def valiza(c, x, y, z, rz, w, d, h, col, k=0):
    e = bpy.data.objects.new("valiza", None); c.objects.link(e); e.location = (x, y, z); e.rotation_euler = (0, 0, rz); m = L.mat(f"valiza{k}", col, .48, .45); cu = L.mat("curea", (.33, .13, .045), .5, .4); au = L.mat("alama", (1.0, .52, .09), .22, .9)
    L.obj(c, "valiza", L.rbox(w, d, h, m, .07), (0, 0, h / 2)).parent = e; L.obj(c, "valiza_b", L.rbox(w + .02, d + .02, .035, cu, .015), (0, 0, h * .56)).parent = e
    for s in (-1, 1):
        L.obj(c, "curea", L.rbox(.11, d + .04, h + .03, cu, .02), (s * w * .27, 0, h / 2)).parent = e; L.obj(c, "catarama", L.rbox(.13, .03, .12, au, .02), (s * w * .27, -d / 2 - .03, h * .56)).parent = e
        for v in (.09, h - .09): L.obj(c, "colt", L.ball_mesh("colt_v", .075, au, 18), (s * (w / 2 - .035), -d / 2 + .035, v), (0, 0, 0), (1, 1, 1)).parent = e
    L.obj(c, "maner", L.tube([(-.17, -d / 2 - .01, h * .52), (-.14, -d / 2 - .10, h * .58), (.14, -d / 2 - .10, h * .58), (.17, -d / 2 - .01, h * .52)], .026, cu, "maner_v", 10)).parent = e; return e


def gramofon(c, x, y, z, rz):
    """Cutia de lemn, discul și pâlnia de alamă, ca o floare."""
    e = bpy.data.objects.new("gramofon", None); c.objects.link(e); e.location = (x, y, z); e.rotation_euler = (0, 0, rz); le = L.mat("lemn_g", (.42, .13, .045), .32, .8); au = L.mat("alama", (1.0, .52, .09), .22, .9)
    L.obj(c, "cutie_g", L.rbox(.74, .66, .24, le, .04), (0, 0, .12)).parent = e; L.obj(c, "brau_g", L.rbox(.80, .72, .05, au, .02), (0, 0, .035)).parent = e
    disc = bpy.data.objects.new("disc", None); c.objects.link(disc); disc.parent = e; disc.location = (0, -.03, .26); v, f = V.strung([(.001, 0), (.29, 0), (.30, .012), (.29, .024), (.001, .024)], 48); L.obj(c, "disc", L.mesh("disc", v, f, L.mat("vinil", (.012, .012, .018), .25, .8))).parent = disc; v, f = V.strung([(.001, .02), (.10, .02), (.10, .032), (.001, .032)], 32); L.obj(c, "eticheta", L.mesh("eticheta", v, f, L.mat("eticheta", (.90, .06, .10), .5, .3))).parent = disc; L.obj(c, "punct", L.ball_mesh("punct_g", .022, L.mat("carton_alb", (.90, .88, .95), .7, .1), 10), (.065, 0, .035)).parent = disc
    P = V.neted([(.0, .24, .22), (.0, .27, .52), (.0, .20, .80), (.0, -.02, .98), (.0, -.34, 1.10)], 9); k = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; W, n = [], 96
    for i in range(k):
        s = i / (k - 1); r = .035 + .02 * s + .43 * s ** 3.4; e1 = A3(1, 0, 0); e2 = np.cross(T[i], e1)
        for a in np.linspace(0, 2 * math.pi, n, endpoint=False): q = r * (1 + .065 * s ** 4 * math.cos(8 * a)); W.append(P[i] + q * (math.cos(a) * e1 + math.sin(a) * e2) + T[i] * .035 * s ** 5 * math.cos(8 * a))
    L.obj(c, "palnie", O.retea("palnie", np.array(W), _inele(k, n), L.mat("palnie", (1.0, .47, .08), .26, .9))).parent = e; return e, disc


def toba(c, x, y, z=0.0, s=1.0):
    e = bpy.data.objects.new("toba", None); c.objects.link(e); e.location = (x, y, z); e.scale = (s,) * 3; ro, cr, au = L.mat("toba", (.86, .045, .05), .28, .9), L.mat("piele_t", (.95, .90, .78), .55, .2), L.mat("alama", (1.0, .52, .09), .22, .9)
    v, f = V.strung([(.42, .04), (.42, .50)], 56); L.obj(c, "toba", L.mesh("toba", v, f, ro)).parent = e; v, f = V.strung([(.001, .535), (.40, .53), (.42, .515)], 56); L.obj(c, "toba_f", L.mesh("toba_f", v, f, cr)).parent = e
    for q in (.05, .50): L.obj(c, "cerc_t", L.torus(.43, .035, au, "cerc_t"), (0, 0, q)).parent = e
    L.obj(c, "snur_t", L.tube([(.435 * math.cos(a), .435 * math.sin(a), .10 if i % 2 else .45) for i, a in enumerate(np.linspace(0, 2 * math.pi, 16, endpoint=False))], .016, cr, "snur_t", 8, True)).parent = e
    le = L.mat("bat_t", (.86, .55, .24), .5, .3)
    for a in (.5, -.35): L.obj(c, "bat", L.tube([(-.30 * math.cos(a), -.30 * math.sin(a) - .02, .57), (.34 * math.cos(a), .34 * math.sin(a) - .02, .57)], .024, le, "bat_t", 10)).parent = e
    return e


def podium(c):
    """Podiumul rotund al celui mic, ca la circ: mov, cu margini crem și stele aurii."""
    x, y, h = TAB; e = bpy.data.objects.new("podium", None); c.objects.link(e); e.location = (x, y, 0); mv, cr, au = L.mat("podium", (.27, .040, .60), .34, .7, .08, .05), L.mat("rama_f", (.92, .86, .72), .40, .4), L.mat("carton_aur", (1.0, .58, .06), .42, .5)
    v, f = V.strung([(.64, .02), (.56, h - .08)], 72); L.obj(c, "podium", L.mesh("podium", v, f, mv)).parent = e; v, f = V.strung([(.001, h), (.55, h), (.60, h - .03), (.605, h - .08), (.57, h - .11)], 72); L.obj(c, "podium_s", L.mesh("podium_s", v, f, cr)).parent = e; L.obj(c, "podium_j", L.torus(.65, .05, cr, "podium_j"), (0, 0, .05)).parent = e
    for k in range(10): a = 2 * math.pi * k / 10 + .16; o = H.pune(c, "stea_t", _stea(.13), 0, .03, au, netezit=.010, parinte=e); r = .615; o.location = (r * math.sin(a), -r * math.cos(a), h * .47); o.rotation_euler = (math.pi / 2 - .10, 0, a)
    return e


def mingi(c, r=.19):
    """Trei mingi de jucărie, fiecare cu un brâu crem: bilele fără nimic pe ele păreau scăpate de decor."""
    br = L.mat("rama_f", (.92, .86, .72), .40, .4); a = np.linspace(-.24, .24, 7); v, f = V.strung([(r * 1.012 * math.cos(q), r * 1.012 * math.sin(q)) for q in a], 48); banda = L.mesh("brau_m", v, f, br)
    for x, y, k, col, rot in ((2.16, -.62, 0, (.92, .05, .05), (.5, .5, 0)), (1.98, -1.10, 1, (.02, .46, .72), (1.0, -.4, .6)), (-1.98, -.95, 2, (1.0, .60, .02), (.7, -.7, 0))):
        e = bpy.data.objects.new("minge_t", None); c.objects.link(e); e.location = (x, y, r); e.rotation_euler = rot; L.obj(c, "minge_t", L.ball_mesh(f"minge_t{k}", r, L.mat(f"minge_t{k}", col, .28, .9, .05, .03), 36)).parent = e; L.obj(c, "brau_m", banda).parent = e


def beculete(c):
    """Fire cu beculețe calde: două pe căpriori, unul peste sfoara cortinei."""
    fir = L.mat("fir_g", (.10, .10, .22), .6, 0); me = L.ball_mesh("bec_p", .070, H.bombat(O.lumina_proprie("bec_p", (1.0, .62, .20), 1.25), (1.0, .82, .36), (1.0, .36, .03)), 18); R = []
    def lant_(P, pas):
        L.obj(c, "fir", L.tube(P, .014, fir, "fir_t", 6))
        for i in range(pas // 2, len(P) - 1, pas): R.append(L.obj(c, "bec_p", me, (P[i][0], P[i][1] - .03, P[i][2] - .085), (0, 0, 0), (1, 1, 1.25)))
    for s in (-1, 1): lant_([(s * (.35 + 3.1 * u), 2.00, SUS - .42 - (.35 + 3.1 * u) * math.tan(UNGHI) - .10 * abs(math.sin(math.pi * 4 * u))) for u in np.linspace(0, 1, 60)], 6)
    lant_([(-3.4 + 6.8 * u, YC - .22, ZC + .42 - .34 * abs(math.sin(math.pi * 3 * u)) ** .9) for u in np.linspace(0, 1, 90)], 6); return R


# ---------------------------------------------------------------- recuzita magicianului
def joben(c, r=.50, h=.62, bor=.80):
    """Jobenul: negru-prună, cu bandă mov și o stea. Originea e în mijlocul borului, dedesubt."""
    e = bpy.data.objects.new("joben", None); c.objects.link(e); m = L.mat("joben", (.030, .012, .060), .50, .35); m.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = .5
    P = np.vstack([V.neted([(bor * .55, -.030), (bor * .86, -.012), (bor, .055), (bor + .015, .085), (bor - .02, .092), (bor * .80, .040), (r + .05, .032), (r, .075)], 6), V.neted([(r, .08), (r * .95, h * .5), (r * 1.02, h - .05), (r * .97, h), (r * .80, h + .012), (.001, h + .015)], 6)]); v, f = V.strung(P, 72); L.obj(c, "joben", L.mesh("joben", v, f, m)).parent = e
    v, f = V.strung([(r * .995, .075), (r * 1.035, .085), (r * 1.005, .235), (r * .955, .245)], 72); L.obj(c, "banda_j", L.mesh("banda_j", v, f, L.mat("banda_j", (.42, .05, .86), .34, .6))).parent = e
    o = H.pune(c, "stea_j", _stea(.135), 0, .035, L.mat("carton_aur", (1.0, .58, .06), .42, .5), netezit=.012, parinte=e); o.location = (0, -r * 1.03, .165); return e


def bagheta(c, lung=.92):
    """Bagheta: coadă mov cu spirală aurie și o stea mare în vârf (nu bețișor alb: ar semăna cu o țigară). Originea e la mâner."""
    e = bpy.data.objects.new("bagheta", None); c.objects.link(e); L.obj(c, "bagheta", L.tube([(0, 0, -.10), (0, 0, lung)], .036, L.mat("bagheta", (.36, .045, .80), .28, .8), "bagheta", 14)).parent = e; au = L.mat("aur_b", (1.0, .60, .07), .26, .9); z = np.linspace(0, lung - .05, 80)
    L.obj(c, "spirala", L.tube([(.040 * math.cos(16 * q), .040 * math.sin(16 * q), q) for q in z], .010, au, "spirala", 6)).parent = e
    m = L.mat("stea_b", (1.0, .66, .10), .26, .9); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1.0, .60, .08, 1); b.inputs["Emission Strength"].default_value = .35
    o = H.pune(c, "stea_b", _stea(.235), -.055, .055, m, netezit=.045, parinte=e); o.location = (0, 0, lung + .12); return e


# ---------------------------------------------------------------- lumina
def lumini(sc, c):
    """Zi caldă în pod: soarele prin fereastra din spate, lumină moale din stânga-față, puțin rozaliu din dreapta."""
    w = bpy.data.worlds.new("pod"); sc.world = w; w.use_nodes = True; g = w.node_tree.nodes["Background"]; g.inputs[0].default_value = (1.0, .84, .68, 1); g.inputs[1].default_value = .60
    a = L.light(sc, c, "AREA", 900, (-4.6, -7.2, 6.8), (.2, .8, 1.6), 3.8, (1, .88, .72)); a.data.shape = "DISK"
    b = L.light(sc, c, "AREA", 220, (4.8, -4.4, 3.0), (.2, .6, 1.2), 3.0, (1, .72, .56)); b.data.shape = "DISK"; b.visible_glossy = False
    s = L.light(sc, c, "AREA", 38, (FX, YW - .45, FZ), (-.30, -.75, 0), .9, (1, .80, .48)); s.data.shape = "DISK"; s.data.spread = math.radians(42); s.visible_glossy = False
    return a, b, s


def construieste(sc):
    c = sc.collection; yw, O.YW = O.YW, YW + .2; O.podea(c); O.YW = yw; pod(c); fereastra(c); r = {"praf": fascicul(c), "stele": fundal(c), "cortina": cortina(c)}
    valiza(c, -2.20, .66, 0, .12, 1.40, .84, .50, (.70, .085, .05), 0); valiza(c, -2.26, .70, .50, -.10, 1.18, .76, .40, (1.0, .50, .05), 1); valiza(c, -2.18, .68, .90, .16, .96, .66, .32, (.015, .30, .36), 2); r["gramofon"], r["disc"] = gramofon(c, -2.14, .70, 1.22, .55)
    toba(c, 2.36, .62, 0, .95); r["podium"] = podium(c); mingi(c); r["becuri"] = beculete(c)
    O.covor(c, -.05, -.45, ((.30, .16, .56), (.94, .82, .58), (.30, .16, .56), (1.0, .56, .10), (.94, .82, .58))); r["joben"], r["bagheta"] = joben(c), bagheta(c); r["lumini"] = lumini(sc, c); return r
