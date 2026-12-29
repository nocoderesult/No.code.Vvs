"""Arena din „Zidul cu forme 2”: locul din `arena.py`, dar seara. Cerul trece din albastru adânc în roz, e lună, sunt stele, reflectoare
care mătură cerul, ghirlande cu becuri, baloane luminoase, un public de animale de jeleu cu bețișoare fosforescente. Gaura fiecărui zid
are o ramă de neon: forma se vede de departe, iar lumina ei cade pe Blup. Axa Y negativă vine spre cameră."""
from __future__ import annotations

import math

import numpy as np

import arena as A
import lume as L
import odaie as O
from arena import BAZA, GROS, INALT, LAT, POARTA

try:
    import bpy
    from mathutils import Vector
except ImportError:  # planul filmului se citește și fără Blender
    bpy = Vector = None

NEON = {"galben": (1.0, .66, .02), "aqua": (.05, .80, 1.0), "portocaliu": (1.0, .27, .03), "roz": (1.0, .09, .40), "cald": (1.0, .56, .20)}
CUL = {"albastru": (.010, .125, .80), "mov": (.27, .050, .74), "verde": (.045, .46, .10), "turcoaz": (.012, .46, .56)}
# zidurile, în ordine: forma, culoarea buretelui, neonul; al patrulea nu are nicio gaură (o face Blup)
ZIDURI = (("romb", "albastru", "galben"), ("oval", "mov", "aqua"), ("dreptunghi", "verde", "portocaliu"), (None, "turcoaz", "roz"))
SPUMA = (.42, .86, .90)  # miezul rupt al ultimului zid și firimiturile


def burete(n, k=1.0, col=None): return L.mat(f"burete_n_{n}_{k}", tuple(min(1, k * v) for v in (col or CUL[n])), .66, .10, .06, .05)


def neon(nume, col, tarie=1.0):
    """Tub de neon: miezul aproape alb, marginea în culoarea lui. „TARIE” îl aprinde și îl stinge."""
    m = bpy.data.materials.get(nume)
    if m: return m
    m = bpy.data.materials.new(nume); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); e, w, r, x, v, s = (N.new(f"ShaderNode{q}") for q in ("Emission", "LayerWeight", "MapRange", "Mix", "Value", "BsdfPrincipled")); w.inputs[0].default_value = .5
    r.interpolation_type = "SMOOTHSTEP"; r.inputs["From Min"].default_value = .05; r.inputs["From Max"].default_value = .62; K.new(w.outputs["Facing"], r.inputs["Value"]); x.data_type = "RGBA"; K.new(r.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*(np.array(col) * .74 + .26), 1); x.inputs[7].default_value = (*col, 1); K.new(x.outputs[2], e.inputs[0])
    v.name = "TARIE"; v.outputs[0].default_value = tarie; mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 1.45; K.new(v.outputs[0], mu.inputs[0]); K.new(mu.outputs[0], e.inputs[1]); s.inputs["Base Color"].default_value = (*(np.array(col) * .10 + .10), 1); s.inputs["Roughness"].default_value = .25
    ad = N.new("ShaderNodeAddShader"); K.new(e.outputs[0], ad.inputs[0]); K.new(s.outputs[0], ad.inputs[1]); K.new(ad.outputs[0], N["Material Output"].inputs[0]); m.cycles.emission_sampling = "NONE"; return m


def aprinde(m, k): m.node_tree.nodes["TARIE"].outputs[0].default_value = max(0.0, float(k))


def lampion(n):
    """Baloane cu bec înăuntru: folie care strânge lumina în culoarea ei."""
    c = A.CUL[n]; m = L.mat("lampion_" + n, c, .34, .5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = .62; m.cycles.emission_sampling = "NONE"; return m


# ---------------------------------------------------------------- cerul
LUNA = (-15.5, 92.0, 27.5, 3.7)  # x, y, z, raza


def cer(sc):
    """De la roz-portocaliu, la orizont, prin violet, la albastru adânc; aura lunii. Personajele primesc o lumină lila egală, nu cerul întunecat."""
    w = bpy.data.worlds.new("noapte"); sc.world = w; w.use_nodes = True; N, K = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Generated"], sp.inputs[0]); r = N.new("ShaderNodeValToRGB"); K.new(sp.outputs["Z"], r.inputs[0]); q = r.color_ramp.elements
    q[0].position = 0; q[0].color = (1.0, .34, .30, 1); q[1].position = .62; q[1].color = (.006, .010, .105, 1)
    for p, c in ((.055, (.86, .20, .40)), (.13, (.34, .09, .50)), (.23, (.085, .055, .42)), (.38, (.020, .028, .25))): e = q.new(p); e.color = (*c, 1)
    d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; K.new(tc.outputs["Generated"], d.inputs[0]); d.inputs[1].default_value = Vector((LUNA[0], LUNA[1] + 7.5, LUNA[2] - 2.2)).normalized(); h = N.new("ShaderNodeMapRange"); h.interpolation_type = "SMOOTHERSTEP"; h.inputs["From Min"].default_value = math.cos(math.radians(11.5)); h.inputs["From Max"].default_value = math.cos(math.radians(2.0)); K.new(d.outputs["Value"], h.inputs["Value"])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2; K.new(h.outputs[0], pw.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "ADD"; K.new(pw.outputs[0], mx.inputs[0]); K.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.46, .34, .42, 1)
    lp = N.new("ShaderNodeLightPath"); al = N.new("ShaderNodeMix"); al.data_type = "RGBA"; K.new(lp.outputs["Is Camera Ray"], al.inputs[0]); al.inputs[6].default_value = (.235, .200, .46, 1); K.new(mx.outputs[2], al.inputs[7]); K.new(al.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0; return al


def luna(c):
    """Luna plină, fără față: câteva cratere abia văzute."""
    import deal as DL
    def fel(x, y, r):
        k = np.ones_like(x) * .97 - .14 * np.clip((r - .55) / .45, 0, 1) ** 2
        for a, b, w in DL.CRATERE: d = np.hypot(x - a, y - b) / w; k = k - .20 * np.clip(1 - d, 0, 1) ** .35 * (d < 1)
        return k
    o = L.obj(c, "luna", DL.disc("luna", DL.lumineaza("luna", (.93, .62, .42), 1.12, "v", (1.0, .93, .76)), fel, 60, 140), LUNA[:3], sc=LUNA[3]); o.rotation_euler = (Vector((0, -7.5, 2.2)) - Vector(LUNA[:3])).to_track_quat("Z", "Y").to_euler(); return o


def stele(c, n=170):
    """Stele pe trei rânduri de licărire, numai pe partea de sus a cerului și nu peste lună."""
    M = [O.lumina_proprie(f"stea{i}", (.84, .88, 1.0), 1.0) for i in range(3)]; rng = np.random.default_rng(9); me = [L.ball_mesh(f"stea{i}", 1, m, 8) for i, m in enumerate(M)]; k = 0
    while k < n:
        a, b = math.radians(rng.uniform(-24, 24)), math.radians(9 + 27 * rng.uniform(0, 1) ** .8); d = np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)]) * 104 + np.array([0, -7.5, 2.2])
        if np.linalg.norm(d - np.array(LUNA[:3]) * 104 / 98) < 8.5: continue
        o = L.obj(c, "stea", me[k % 3], tuple(d), sc=float(rng.choice([.05, .075, .105, .15], p=[.34, .34, .22, .10]))); o.visible_shadow = False; k += 1
    return M


def reflectoare(c):
    """Patru fascicule din spatele castelului, care mătură încet cerul: [(obiect, unghiul, cât se leagănă, faza)]."""
    import blup as BL
    n, k = 40, 14; o = []
    for i, (x, col, a, am, fz) in enumerate(((-7.0, (.30, .62, 1.0), .16, .13, 0.0), (-2.6, (1.0, .30, .62), -.22, .16, 1.9), (2.6, (.26, .85, 1.0), .22, .16, 3.4), (7.0, (1.0, .42, .52), -.16, .13, 5.0))):
        nm = f"fascicul{i}"; m = bpy.data.materials.new(nm); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); t, e, s, w, r, at, mu = (N.new(f"ShaderNode{q}") for q in ("BsdfTransparent", "Emission", "AddShader", "LayerWeight", "MapRange", "Attribute", "Math")); w.inputs[0].default_value = .5; r.interpolation_type = "SMOOTHSTEP"
        for q, v in (("From Min", .95), ("From Max", .10), ("To Min", 0), ("To Max", .17)): r.inputs[q].default_value = v
        K.new(w.outputs["Facing"], r.inputs["Value"]); at.attribute_name = "v"; mu.operation = "MULTIPLY"; K.new(r.outputs[0], mu.inputs[0]); K.new(at.outputs["Fac"], mu.inputs[1]); e.inputs[0].default_value = (*col, 1); K.new(mu.outputs[0], e.inputs[1]); K.new(t.outputs[0], s.inputs[0]); K.new(e.outputs[0], s.inputs[1]); K.new(s.outputs[0], N["Material Output"].inputs[0]); m.cycles.emission_sampling = "NONE"
        V, T = [], []
        for j in range(k): u = j / (k - 1); T += [(1 - u) ** 1.25] * n; V += [((.22 + 1.7 * u) * math.cos(q), (.22 + 1.7 * u) * math.sin(q), 30 * u) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        q = L.obj(c, "fascicul", O.retea(nm, np.array(V), BL.grid_faces(k, n, True), m, T), (x, POARTA + 7.5, 1.0)); q.visible_shadow = q.visible_glossy = q.visible_diffuse = False; o.append((q, a, am, fz))
    return o


# ---------------------------------------------------------------- ghirlandele
def _sfoara(a, b, jos, n=44): u = np.linspace(0, 1, n)[:, None]; return a + (b - a) * u - np.array([0, 0, 1]) * 4 * jos * u * (1 - u)


def ghirlande(c):
    """Sfori cu becuri: de la turnuri la stâlpii din margine și în zigzag pe deasupra drumului. Întoarce materialele (trei rânduri care pâlpâie pe rând) și locurile becurilor."""
    M = [O.lumina_proprie(f"bec{i}", NEON["cald"], 2.3) for i in range(3)]; me = [L.ball_mesh(f"bec{i}", .092, m, 14) for i, m in enumerate(M)]; sf, du = L.mat("sfoara_n", (.03, .025, .09), .8, 0), L.ball_mesh("dulie", .055, L.mat("dulie", (.05, .04, .12), .4, .3), 10); P, k = [], 0
    st = L.mat("stalp", (.09, .05, .30), .45, .4); v = np.array
    for s in (-1, 1):
        for y in (-1.5, 4.2, 9.6): L.obj(c, "stalp", L.tube([(s * 4.35, y, 0), (s * 4.35, y, 5.55)], .075, st, "stalp", 12)); L.obj(c, "varf_s", L.ball_mesh("varf_s", .15, lampion("galben" if s > 0 else "rosu"), 20), (s * 4.35, y, 5.66))
    W = []
    for s in (-1, 1): W += [(v([s * 4.35, y0, 5.5]), v([s * 4.35, y1, z1]), .62) for y0, y1, z1 in ((-1.5, 4.2, 5.5), (4.2, 9.6, 5.5), (9.6, POARTA - .4, 6.35))]
    W += [(v([-s * 4.35, a, 5.5]), v([s * 4.35, b, 5.5]), .95) for s, a, b in ((1, -1.5, 4.2), (-1, 4.2, 9.6), (1, 9.6, 9.6), (-1, 4.2, 4.2))] + [(v([-4.1, POARTA - .6, 6.6]), v([4.1, POARTA - .6, 6.6]), .75)]
    for a, b, jos in W:
        Q = _sfoara(a, b, jos); L.obj(c, "sfoara", L.tube([tuple(q) for q in Q], .018, sf, "sfoara_n", 6)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        for t in np.arange(.30, l[-1] - .15, .58): p = v([np.interp(t, l, Q[:, j]) for j in range(3)]); o = L.obj(c, "bec", me[k % 3], tuple(p - v([0, 0, .13]))); o.visible_shadow = False; L.obj(c, "dulie", du, tuple(p - v([0, 0, .035]))); P.append((*(p - v([0, 0, .13])), .092, k % 3)); k += 1
    return M, np.array(P)


def margini(c):
    """Beculețe pe cârnații din marginea drumului, din pas în pas: duc privirea de la castel spre Blup."""
    M = [O.lumina_proprie(f"led{i}", NEON[("aqua", "roz", "cald")[i]], 2.2) for i in range(3)]; me = [L.ball_mesh(f"led{i}", .062, m, 12) for i, m in enumerate(M)]; P = []
    for s in (-1, 1):
        for j in range(54): y = -8.0 + j * .47; o = L.obj(c, "led", me[j % 3], (s * 3.12, y, .545)); o.visible_shadow = False; P.append((s * 3.12, y, .545, .062, j % 3))
    return M, np.array(P)


# ---------------------------------------------------------------- publicul
LOCURI = tuple((x, y, k, z) for x, y, k, z in A.LOCURI)
PUBLIC = ("iepure", "pisica", "caine", "elefant", "iepure", "vaca", "pisica", "caine", "vaca", "iepure")
BETE = ("aqua", "roz", "galben", "aqua", "roz", "galben", "roz", "aqua", "galben", "roz")


def public(c):
    """Animale de jeleu pe trepte: fiecare fel în două poze (cuminte, vesel), aceleași plase puse de mai multe ori, plus un bețișor luminos ținut sus.
    Întoarce [(rădăcina, părțile cuminți, părțile vesele, bețișorul)]."""
    import animale as AN
    import blup as B
    urechi = dict(ur=(.10, .10, 0.0)); poze = (dict(open=.35, smile=1.0, armL=.15, armR=.92, brow=.3), dict(open=1.0, smile=1.0, happy=1.0, armL=.95, armR=.95)); M = {}
    for fel in dict.fromkeys(PUBLIC):
        g = []
        for q in poze:
            b = AN.Animal(c, fel, "public_" + fel, labe=True); p = B.Pose(**q)
            for k, v in urechi.items(): setattr(p, k, v)
            b.pose(p, .05); g.append([*b.parts.values(), *b.eyes, *(o for o, _ in b.mic)])
        M[fel] = g
    bt = {n: L.tube([(0, 0, -.16), (0, 0, .62)], .055, neon("bat_" + n, NEON[n], .9), "bat_" + n, 12) for n in set(BETE)}; out = []
    for i, (x, y, k, z) in enumerate(LOCURI):
        r = bpy.data.objects.new(f"public{i}", None); c.objects.link(r); gr = []
        for g in M[PUBLIC[i]]:
            h = []
            for o in g: q = o.copy(); c.objects.link(q); q.parent = r; q.matrix_parent_inverse = o.matrix_parent_inverse.copy(); q.matrix_basis = o.matrix_basis.copy(); h.append(q)
            gr.append(h)
        b = L.obj(c, "bat", bt[BETE[i]], (1.33, -.30, 1.42)); b.parent = r; b.visible_shadow = False; r.location = (x, y, z + .27); r.scale = (k,) * 3; r.rotation_euler = (0, 0, math.atan2(x, 8.0 + y) * -.9); out.append((r, *gr, b))
    for g in M.values():
        for h in g:
            for o in h: o.hide_render = True; o.parent.location = (0, 0, -60)
    return out


# ---------------------------------------------------------------- zidurile
def conturul(i, plus=.10):
    """Gaura din zidul i, în planul zidului."""
    import blup as B
    return B.contur(ZIDURI[i][0], plus) + np.array([0, BAZA])


def spuma():
    m = L.mat("spuma", SPUMA, .85, 0, .10, .05); q = m.node_tree.nodes["Principled BSDF"]; q.inputs["Emission Color"].default_value = (*SPUMA, 1); q.inputs["Emission Strength"].default_value = .16; return m


def rupta(G, seed=8):
    """Buretele rupt de pe marginea găurii: o bandă deschisă la culoare, cu grosimea neregulată, pe toată adâncimea zidului."""
    g = np.random.default_rng(seed); n = len(G); a = np.linspace(0, 2 * math.pi, n, endpoint=False); w = sum(g.uniform(.3, 1) * np.sin(k * a + g.uniform(0, 6.28)) for k in (23, 37, 52, 71)) / 2.2; P = G - np.c_[np.roll(G[:, 1], -1) - np.roll(G[:, 1], 1), np.roll(G[:, 0], 1) - np.roll(G[:, 0], -1)] / (np.linalg.norm(np.roll(G, -1, 0) - np.roll(G, 1, 0), axis=1)[:, None] + 1e-9) * (.020 + .016 * w)[:, None]; V, k = [], 9
    for y in np.linspace(-GROS / 2 - .012, GROS / 2 + .012, k): b = .030 * (1 - abs(2 * (y + GROS / 2) / GROS - 1) ** 3); V += [(x + (q[0] - x) * b * 8, y, z + (q[1] - z) * b * 8) for (x, z), q in zip(G, P)]
    import blup as BL
    return O.retea("rupt", np.array(V), BL.grid_faces(k, n, True), spuma())


def zid(c, i, G=None, nume=None, margine=.09, libere=None, rupt=False):
    """Un zid de burete pe role. G = conturul găurii (None = plin); `libere` = conturul pe unde nu se pun buline, ca zidul plin și cel spart să aibă aceleași buline. Întoarce (rădăcina, materialul neonului, punctele neonului)."""
    _, cul, ne_ = ZIDURI[i]; nume = nume or f"zid_n{i}"; e = bpy.data.objects.new(nume, None); c.objects.link(e); o = [L.obj(c, "zid", A.placa(nume, [A.dreptunghi(-LAT / 2, LAT / 2, .10, INALT, .30)] + ([G] if G is not None else []), GROS, burete(cul), margine, 3))]; m = None
    if G is not None:
        m = neon("neon_" + nume, NEON[ne_])
        for s in (-1, 1): q = L.obj(c, "neon", L.tube([(x, s * (GROS / 2 + .035), z) for x, z in G], .062, m, "neon", 12, True)); q.visible_shadow = False; o.append(q)
        if rupt: o.append(L.obj(c, "rupt", rupta(G)))
    d = A.placa("bulina_n", [np.array([(.17 * math.cos(t), .17 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)])], .10, burete(cul, 1.9), .045); r = 0
    for z in np.arange(.55, INALT - .2, .62):
        r += 1
        for x in np.arange(-LAT / 2 + .42 + (.35 if r % 2 else 0), LAT / 2 - .3, .70):
            H = G if G is not None else libere
            if H is None or (np.linalg.norm(H - np.array([x, z]), axis=1).min() > .38 and not A._inauntru(H, x, z)): o.append(L.obj(c, "bulina", d, (x, -GROS / 2, z)))
    rl = A.strung([(0, -.16), (.10, -.16), (.14, -.10), (.14, .10), (.10, .16), (0, .16)], L.mat("rola", (.03, .05, .20), .4, .5), "rola", 24)
    for x in (-2.2, -.75, .75, 2.2): o.append(L.obj(c, "rola", rl, (x, 0, .13), (0, math.pi / 2, 0)))
    for q in o: q.parent = e
    return e, m, (np.array([(x, -(GROS / 2 + .035), z) for x, z in G]) if G is not None else None)


def semne(c, contururi):
    """Semnele de deasupra porții: trei contururi de neon, stinse; fiecare se aprinde după ce Blup trece de zidul lui. Întoarce [(material, puncte, culoare)]."""
    Y = POARTA - .20; o = []
    for i, G in enumerate(contururi):
        P = (G - (G.max(0) + G.min(0)) / 2) * .38; x = (i - 1) * 1.75; m = neon(f"semn_n{i}", NEON[ZIDURI[i][2]], 0.0); L.obj(c, "semn_f", A.placa(f"semn_f{i}", [P * 1.42], .10, L.mat("semn_f", (.018, .014, .10), .5, .3), .03), (x, Y + .06, 4.93)); q = L.obj(c, "semn_n", L.tube([(a, 0, b) for a, b in P], .045, m, "semn_n", 10, True), (x, Y - .05, 4.93)); q.visible_shadow = False; o.append((m, np.array([(x + a, Y - .05, 4.93 + b) for a, b in P]), NEON[ZIDURI[i][2]]))
    return o


# ---------------------------------------------------------------- totul la un loc
def lumini(sc, c, castel_):
    """Luna din spate, lumina de scenă din față, două reflectoare colorate pe castel, plus neonul zidului de lângă Blup (mutat la fiecare cadru)."""
    r = dict(luna=L.light(sc, c, "SUN", .85, (-6.5, 13, 9.5), (0, 0, 0), col=(.58, .66, 1.0), angle=.10)); r["scena"] = L.light(sc, c, "AREA", 1150, (0, -9.5, 8.6), (0, 4.5, 1.1), 5.0, (1.0, .88, .80)); r["scena"].visible_glossy = False
    for n, x, col in (("st", -5.6, (1.0, .28, .52)), ("dr", 5.6, (.22, .62, 1.0))): r[n] = L.light(sc, c, "AREA", 1500, (x, POARTA - 6.0, 1.2), (x * .55, POARTA + .8, 4.6), 2.4, col); r[n].visible_glossy = False
    r["pod"] = L.light(sc, c, "AREA", 620, (0, 9.0, 8.5), (0, 8.5, 0), 6.0, (.62, .52, 1.0)); r["pod"].visible_glossy = False
    k = bpy.data.collections.new("doar_castel")
    for o in castel_: k.objects.link(o)
    for q in ("st", "dr"): r[q].light_linking.receiver_collection = k
    n = L.light(sc, c, "AREA", 0, (0, 0, -30), (0, -1, -30), 2.0, (1, 1, 1)); n.visible_glossy = False; r["neon"] = n; return r


def construieste(sc, dens=1.0, G4=None):
    """G4 = conturul găurii pe care o face Blup. Întoarce tot ce se mișcă."""
    c = sc.collection; rng = np.random.default_rng(14); cer(sc)
    for n, col, a in (("sol", (.030, .115, .12), (.9, 0)), ("iarba", (.030, .20, .13), (.5, .1, 0, .1, .45)), ("frunze", (.035, .20, .17), (.42, .15, 0, .1, .42)), ("frunze2", (.06, .24, .20), (.42, .15, 0, .1, .40)), ("scoarta", (.10, .05, .10), (.8, 0)), ("deal", (.045, .10, .30), (.9, 0)), ("deal2", (.085, .10, .38), (.9, 0))): L.mat(n, col, *a)  # aceleași nume ca ziua, alte culori: arena.py le găsește făcute
    so = A.natura(c, rng, dens); so.hide_render = True; e = bpy.data.materials["nor"].node_tree.nodes; q = next(n for n in e if n.type == "VALTORGB").color_ramp.elements; q[0].color = (.13, .07, .40, 1); q[1].color = (.86, .42, .62, 1)
    r = dict(luna=luna(c), stele=stele(c), fascicule=reflectoare(c)); A.drum(c, [burete(n, 1.0, v) for n, v in (("d1", (.030, .035, .30)), ("d2", (.075, .035, .42)), ("d3", (.42, .030, .30)), ("d4", (.010, .19, .36)))], [L.mat("carnat_a", (.20, .045, .60), .30, .55, .10, .06), L.mat("carnat_b", (.035, .070, .50), .30, .55, .10, .06)], (.012, .012, .10))
    ina = set(c.objects); A.castel(c, False); ca = [o for o in c.objects if o not in ina]; A.tribune(c); r["ghirlande"] = ghirlande(c); r["margini"] = margini(c); r["baloane"] = A.baloane(c, lampion); r["public"] = public(c); K = [conturul(i) for i in range(3)]; r["semne"] = semne(c, K); r["ziduri"] = [zid(c, i, K[i]) for i in range(3)] + [zid(c, 3, None, "zid_plin", libere=G4)]
    if G4 is not None: r["ziduri"].append(zid(c, 3, G4, "zid_spart", .045, None, True))
    r["lumini"] = lumini(sc, c, ca); return r


# ---------------------------------------------------------------- strălucirea
def se_vad(sc, P, tol=.22):
    """Care puncte se văd din cameră: o rază până la fiecare, prin tot ce nu se randează. Culoarea pixelului nu ajunge: pe fruntea roz a lui Blup „se vedea” și neonul din spatele lui."""
    dep = bpy.context.evaluated_depsgraph_get(); C = sc.camera.matrix_world.translation; o_ = np.ones(len(P), bool)
    for i, p in enumerate(P):
        d = Vector(p) - C; rest = d.length - tol; d.normalize(); o = C.copy()
        for _ in range(16):
            if rest <= 0: break
            ok, loc, _, _, ob, _ = sc.ray_cast(dep, o, d, distance=rest)
            if not ok: break
            q = ob.original
            if not (q.hide_render or not q.visible_camera): o_[i] = False; break
            rest -= (loc - o).length + .004; o = loc + d * .004
    return o_


def aura(sc, path, grupe):
    """Lumina care se revarsă în jurul neoanelor și al becurilor, pusă peste cadrul randat: grupe = [(puncte (n, 3), raza, culoare, tărie, lățimea aurei în pixeli la 1080)].
    Un punct luminează doar dacă se vede din cameră: acoperit de cineva, nu."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255; h, w = im.shape[:2]; cam = sc.camera; Mi = np.array(cam.matrix_world.inverted()); ln = cam.data.lens / 36 * h; q = 4 if h > 1000 else 2; hh, ww = h // q + 1, w // q + 1; T = np.zeros((hh, ww, 3), np.float32); u = w / 1080 / q
    for P, rz, col, tarie, lat in grupe:
        if tarie < .02 or not len(P): continue
        P = np.asarray(P, float); W = P @ Mi[:3, :3].T + Mi[:3, 3]; ln_ = -W[:, 2] * np.array([[.30], [.53]]) * 36 / cam.data.lens; k = (W[:, 2] < -.4) & (np.abs(W[:, 0]) < ln_[0]) & (np.abs(W[:, 1]) < ln_[1]); W, P = W[k], P[k]
        if not len(W): continue
        W = W[se_vad(sc, P)]
        if not len(W): continue
        x, y, r = w / 2 + W[:, 0] / -W[:, 2] * ln, h / 2 - W[:, 1] / -W[:, 2] * ln, rz / -W[:, 2] * ln; k = (x > 1) & (x < w - 2) & (y > 1) & (y < h - 2); x, y, r = x[k].astype(int), y[k].astype(int), r[k]
        if not len(x): continue
        c = np.array(col) / max(col); G = np.zeros((hh, ww), np.float32); np.add.at(G, (y // q, x // q), np.minimum(1.0, r / (6 * w / 1080)))
        s = lat * u; B1, B2 = gaussian_filter(G, s), gaussian_filter(G, s * 3.2); n1, n2 = 2 * math.pi * s * s, 2 * math.pi * (3.2 * s) ** 2; T += (np.clip(1 - np.exp(-(B1 * n1 * .16 + B2 * n2 * .012)), 0, 1) * tarie)[..., None] * c
    T = np.clip(T, 0, .80); T = np.asarray(Image.fromarray((T * 255).astype(np.uint8)).resize((ww * q, hh * q), Image.BICUBIC)).astype(np.float32)[:h, :w] / 255; im = 1 - (1 - im) * (1 - T); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(path)
