"""Holul casei lui Blup, iarna: ușă rotunjită cu un geam mare, mat, prin care se vede doar umbra celui de afară. Perete verde cu
steluțe, lambriu, podea de lemn, covor împletit, cuier cu fulare, cizmulițe, ghirlande de brad cu beculețe, fereastră rotundă cu
ninsoare, lampă de perete. Axa Y negativă vine spre cameră; peretele cu ușa e la y = YW.

Umbra din geam e chiar forma celui de afară, turtită pe geam (docs/GRESELI.md, 1.16: ce trebuie ghicit stă la vedere)."""
from __future__ import annotations

import math

import numpy as np

try:  # fără Blender rămân doar numerele de mai jos: sunetul și planul randării au nevoie numai de ele
    import bpy
    import lume as L
    import odaie as O
except ImportError:
    bpy = L = O = None

F = np.float32
YW = 3.4  # peretele, ca în odaie (podeaua și tapetul vin de acolo)
UX, UW, UH = 1.15, 1.40, 2.42  # ușa: mijlocul, jumătate de lățime, până unde e dreaptă (deasupra, arc cu raza UW)
GW, G0 = 1.13, .56  # geamul: jumătate de lățime, marginea de jos (sus, arc concentric cu al ușii); fără șipci, ca umbra să fie întreagă
YG = YW + .02  # planul umbrei, în grosimea ușii: ce trece de geam e acoperit de ramă
RX, RZ, RR = -2.35, 4.30, .78  # fereastra rotundă


def arc(cx, z0, w, h, n=40):
    """Conturul unei uși rotunjite, de la stânga jos, peste arc, la dreapta jos."""
    a = np.linspace(math.pi, 0, n); return [(cx - w, z0)] + [(cx + w * math.cos(u), h + w * math.sin(u)) for u in a] + [(cx + w, z0)]


def placa(name, C, y0, y1, m, gol=None, netezit=.05, seg=3):
    """O formă plată cu grosime, între y0 și y1, cu muchii rotunjite; „gol” = conturul decupat din ea."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = max((y1 - y0) / 2 - netezit, .001); cu.bevel_depth = netezit; cu.bevel_resolution = seg
    for P in (C, gol):
        if P is None: continue
        s = cu.splines.new("POLY"); s.points.add(len(P) - 1); s.use_cyclic_u = True
        for q, (x, z) in zip(s.points, P): q.co = (x, z, 0, 1)
    cu.materials.append(m); return cu


def pune(coll, name, C, y0, y1, m, gol=None, parinte=None, **k):
    o = bpy.data.objects.new(name, placa(name, C, y0, y1, m, gol, **k)); coll.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, (y0 + y1) / 2, 0)
    if parinte is not None: o.parent = parinte
    return o


def cerc(cx, cz, r, n=64): return [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def perete(coll, gol=None):
    """Tapetul cu steluțe din odaie, cu ușa și fereastra rotundă (sau alt gol) decupate."""
    fer, O.FER = O.FER, (60.0, .1, 1.0, 2.0); O.perete(coll, (.035, .30, .245), (.10, .46, .38)); O.FER = fer
    tap = bpy.data.materials["tapet"]
    for o in list(coll.objects):
        if o.name.split(".")[0] in ("perete", "placa", "brau", "plinta", "panou"): bpy.data.objects.remove(o)
    zero = bpy.data.objects.new("zero", None); coll.objects.link(zero); X0, X1, Z1 = -10, 10, 13
    for n in tap.node_tree.nodes:
        if n.type == "TEX_COORD": n.object = zero  # steluțele se socotesc în lume: peretele e o curbă ridicată în picioare, axele ei sunt altele
    cu = placa("perete", [(X0, 0), (X0, Z1), (X1, Z1), (X1, 0)] + arc(UX, 0, UW + .10, UH)[::-1], YW, YW + .30, tap, gol or cerc(RX, RZ, RR), .001); o = bpy.data.objects.new("perete", cu); coll.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, YW + .15, 0)
    alb = L.mat("lambriu", (.90, .85, .74), .42, .35)
    for a, b in ((X0, UX - UW - .30), (UX + UW + .30, X1)):
        m, w = (a + b) / 2, b - a
        L.obj(coll, "placa", L.rbox(w, .08, 1.62, alb, .02), (m, YW - .04, .81)); L.obj(coll, "brau", L.rbox(w, .20, .13, alb, .05), (m, YW - .10, 1.66)); L.obj(coll, "plinta", L.rbox(w, .20, .26, alb, .05), (m, YW - .10, .13))
        for i in range(int(w / 1.2) + 1): x = (b - .72 - i * 1.2) if b < 0 else (a + .72 + i * 1.2); L.obj(coll, "panou", L.rbox(.86, .07, .98, alb, .04), (x, YW - .09, .93))


def usa(coll):
    """Tocul, foaia cu geam (se rotește pe balamaua din dreapta), clanța, luminița din spatele geamului."""
    toc = L.mat("toc_usa", (.92, .87, .76), .35, .6); lemn = L.mat("lemn_usa", (.78, .055, .035), .32, .8); aur = L.mat("alama", (1.0, .52, .09), .22, .9); r = {}
    pune(coll, "toc", arc(UX, 0, UW + .30, UH), YW - .16, YW + .32, toc, arc(UX, -.4, UW, UH), netezit=.06)
    b = bpy.data.objects.new("balama", None); coll.objects.link(b); b.location = (UX + UW, YW + .06, 0); r["foaie"] = b; dx = -(UX + UW)
    def f(C): return [(x + dx, z) for x, z in C]
    pune(coll, "foaie", f(arc(UX, .04, UW - .03, UH)), -.09, .09, lemn, f(arc(UX, G0, GW, UH)), b, netezit=.04)
    pune(coll, "rama", f(arc(UX, G0 - .10, GW + .10, UH)), -.13, .13, toc, f(arc(UX, G0, GW, UH)), b, netezit=.04)
    r["geam"] = pune(coll, "geam", f(arc(UX, G0, GW + .02, UH)), .0, .03, geam_mat(), None, b, netezit=.005)
    r["gheata"] = pune(coll, "gheata", f(arc(UX, G0, GW + .02, UH)), YG - .05 - YW - .06, YG - .045 - YW - .06, gheata(), None, b, netezit=.001)
    pervaz = L.cloud("omat_geam", [(x, 0, 0, .085 + .035 * math.sin(5 * x + 1)) for x in np.linspace(-GW + .1, GW - .1, 15)], L.mat("omat", (.90, .95, 1.0), .8, .1), .025); L.obj(coll, "omat_geam", pervaz, (UX + dx, YG - .10 - YW - .06, G0 + .02), (0, 0, 0), (1, .5, .8)).parent = b
    L.obj(coll, "sild", L.rbox(.16, .05, .42, aur, .05), (UX - UW + .17 + dx, -.12, 1.30)).parent = b; L.obj(coll, "clanta", L.ball_mesh("clanta_a", .12, aur, 28), (UX - UW + .17 + dx, -.26, 1.34)).parent = b
    L.obj(coll, "prag", L.rbox(2 * UW + .5, .75, .08, L.mat("prag", (.36, .16, .06), .5, .3), .03), (UX, YW + .10, .03))
    L.obj(coll, "pres", L.rbox(2.1, 1.05, .07, L.mat("pres", (.42, .10, .30), .95, 0), .035), (UX, YW - .95, .035))
    return r


def _margine(N, K):
    """Cât e până la marginea geamului (formă de arc), în spațiul foii de ușă."""
    def m(op, a, b=None, c=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: K.new(x, n.inputs[i])
        return n.outputs[0]
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Object"], sp.inputs[0]); x, z = m("ABSOLUTE", m("ADD", sp.outputs[0], UW)), sp.outputs[1]
    return m, m("MINIMUM", m("SUBTRACT", GW, m("SQRT", m("ADD", m("MULTIPLY", x, x), m("POWER", m("MAXIMUM", m("SUBTRACT", z, UH), 0.0), 2.0)))), m("SUBTRACT", z, G0)), z, tc


def geam_mat():
    """Lumina serii prin geamul mat: rece, mai deschisă sus. Nodul TARIE scade cât ușa e deschisă."""
    gm = O.lumina_proprie("geam_mat", (.60, .82, 1.0), 1.0); N, K = gm.node_tree.nodes, gm.node_tree.links; m, e, z, _ = _margine(N, K); ra = N.new("ShaderNodeValToRGB"); q = ra.color_ramp.elements
    q[0].position = 0; q[0].color = (.40, .66, 1.0, 1); q[1].position = 1; q[1].color = (.80, .92, 1.0, 1); K.new(m("DIVIDE", m("SUBTRACT", z, G0), UH + GW - G0), ra.inputs[0]); K.new(ra.outputs[0], N["EM"].inputs[0]); N["EM"].inputs[1].default_value = 1.05; return gm


def gheata():
    """Flori de gheață pe marginea geamului, peste umbră; la mijloc, nimic."""
    gm = O.lumina_proprie("flori_gheata", (.86, .95, 1.0), 1.10); N, K = gm.node_tree.nodes, gm.node_tree.links; m, e, z, tc = _margine(N, K); out = [n for n in N if n.type == "OUTPUT_MATERIAL"][0]; em = N["EM"].outputs[0]
    v = N.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 9; K.new(tc.outputs["Object"], v.inputs["Vector"]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 3.2; no.inputs["Detail"].default_value = 3; K.new(tc.outputs["Object"], no.inputs["Vector"])
    g = m("ADD", m("ADD", .17, m("MULTIPLY", m("SUBTRACT", no.outputs[0], .5), .34)), m("MULTIPLY", v.outputs[0], -.45)); a = N.new("ShaderNodeMapRange"); a.interpolation_type = "SMOOTHSTEP"; K.new(m("SUBTRACT", g, e), a.inputs["Value"]); a.inputs["From Min"].default_value = -.045; a.inputs["From Max"].default_value = .05
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); K.new(a.outputs[0], mx.inputs[0]); K.new(tr.outputs[0], mx.inputs[1]); K.new(em, mx.inputs[2]); K.new(mx.outputs[0], out.inputs[0]); return gm


def ninge_pe_geam(coll, r, n=44, seed=4):
    """Fulgi care cad domol dincolo de geamul mat: pete deschise, puse chiar pe el (prin el nu se vede afară)."""
    me = bpy.data.meshes.new("fulgi_geam"); me.materials.append(O.lumina_proprie("fulg_geam", (.95, .985, 1.0), 1.22)); o = bpy.data.objects.new("fulgi_geam", me); coll.objects.link(o); o.parent = r["foaie"]; q = np.random.default_rng(seed)
    r["ninge"] = o; r["fulg"] = np.stack([q.uniform(-GW, GW, n), (np.arange(n) + q.uniform(0, 1, n)) / n, q.uniform(.020, .050, n), q.uniform(0, 1, n), q.integers(2, 5, n)], 1)


def ninge(r, t, T):
    """Fulgii la momentul t dintr-un film de T cadre: fiecare străbate geamul de un număr întreg de ori, ca reluarea să nu se vadă."""
    from blup import set_mesh
    a = np.linspace(0, 2 * math.pi, 14, endpoint=False); V, K, m = [], [], 0; H = UH + GW - G0 + .2
    for x0, z0, k, f, v in r["fulg"]:
        k = k * (.75 + .125 * v); z = G0 - .1 + H * (1 - (z0 + v * t / T) % 1); x = x0 + .09 * math.sin(2 * math.pi * (2 * v * t / T + f)); e = min(GW - math.hypot(x, max(0.0, z - UH)), z - G0)
        if e < k + .03: continue
        V.append(np.stack([x - UW + k * np.cos(a), np.full(14, -.045), z + k * np.sin(a)], 1)); K += [(m, m + j, m + j + 1) for j in range(1, 13)]; m += 14
    set_mesh(r["ninge"].data, np.concatenate(V).astype(F), np.array(K, np.int32))


def afara(coll):
    """Curtea: prispa cu zăpadă, dealuri, brazi și cerul de seară din odaie."""
    fer, O.FER = O.FER, (UX, 1, 1, 2); O.cer_de_seara(coll); O.FER = fer
    zp = O.lumina_proprie("zapada_prispa", (.66, .79, 1.0), .80); L.obj(coll, "curte", L.mesh("curte", [(-12, YW + .3, -.02), (12, YW + .3, -.02), (12, 24, .3), (-12, 24, .3)], [(0, 1, 2, 3)], zp))
    fr = L.cloud("troian_prag", [(x, 0, 0, .20 + .07 * math.sin(3.1 * x)) for x in np.linspace(-1.5, 1.5, 11)], zp, .04); L.obj(coll, "troian", fr, (UX, YW + 1.9, .0), (0, 0, 0), (1.5, 1.2, .8))


def _cetina(coll, P, nume, rng, des=120, l=.20, pas=2, bec=.062):
    """Cetină deasă de-a lungul drumului P, cu beculețe calde: fiecare e obiectul lui, ca să clipească blând."""
    V, C, B = [], [], []
    for i in range(len(P) - 1): q = O.ace(P[i], P[i + 1], des, rng, l=l, w=.015, a0=70, a1=46); V.append(q[0]); C.append(q[1])
    V, C = np.vstack(V), np.concatenate(C); L.obj(coll, nume, O.retea(nume, V, np.arange(len(V)).reshape(-1, 3), O.mat_brad(), C))
    for k, i in enumerate(range(1, len(P) - 1, pas)):
        c = ((1.0, .60, .12), (1.0, .10, .07), (.10, .62, 1.0), (1.0, .28, .62))[k % 4]; mt = bombat(O.lumina_proprie(f"bec_{k % 4}", c, 1.25), [.45 * x + .55 for x in c], [.80 * x for x in c]); d = rng.uniform(-.07, .07, 3); o = L.obj(coll, "beculet", L.ball_mesh(f"beculet{k % 4}", 1.0, mt, 16), (P[i][0] + d[0], P[i][1] - .18, P[i][2] + d[2]), (0, 0, 0), bec); o["k"] = k; B.append(o)
    return B


def ghirlanda(coll):
    """Una peste toc, două prinse sus pe perete."""
    rng = np.random.default_rng(3); B = _cetina(coll, [(UX + (UW + .30) * math.cos(a), YW - .26, UH + (UW + .30) * math.sin(a)) for a in np.linspace(math.pi * 1.10, -math.pi * .10, 30)], "cetina_usa", rng)
    for x0, x1 in ((-5.2, -.9), (-.9, 3.4)):
        U = np.linspace(0, 1, 26); B += _cetina(coll, [(x0 + (x1 - x0) * u, YW - .16, 7.10 - 1.10 * 4 * u * (1 - u)) for u in U], "cetina_sus", rng, 150, .24, 2, .085)
    return B


def cizme(coll):
    """Două cizmulițe roșii lângă ușă."""
    m, t = L.mat("cizma", (.86, .045, .04), .25, .9), L.mat("talpa", (.95, .88, .74), .6, .2)
    for i, (x, rz) in enumerate(((3.12, .25), (3.58, -.10))):
        e = bpy.data.objects.new("cizma", None); coll.objects.link(e); e.location = (x, YW - .52, 0); e.rotation_euler = (0, 0, rz)
        a = L.cloud("cizma_a", [(0, 0, .62, .17), (0, 0, .48, .175), (0, 0, .34, .18), (0, -.03, .22, .19), (0, -.17, .17, .17), (0, -.30, .15, .155)], m, .025); L.obj(coll, "cizma_a", a).parent = e
        L.obj(coll, "cizma_t", L.rbox(.36, .62, .07, t, .03), (0, -.13, .035)).parent = e; L.obj(coll, "cizma_g", L.torus(.165, .045, t, "cizma_g"), (0, 0, .74)).parent = e


def cuier(coll):
    lemn = L.mat("cuier", (.46, .20, .07), .45, .4); aur = L.mat("alama", (1.0, .52, .09), .22, .9); x0, z = 3.45, 3.45; L.obj(coll, "scandura", L.rbox(1.9, .12, .30, lemn, .05), (x0 + .5, YW - .07, z))
    for i in range(3): L.obj(coll, "carlig", L.tube([(x0 - .1 + i * .62, YW - .12, z), (x0 - .1 + i * .62, YW - .34, z - .02), (x0 - .1 + i * .62, YW - .40, z + .12)], .035, aur))
    for i, c in enumerate(((1.0, .42, .02), (.30, .06, .62))):  # fulare moi, atârnate
        x = x0 - .1 + i * .62; V, Fc = [], []; nu, nv = 14, 40; mt = L.mat(f"fular{i}", c, .9, 0)
        for s in (0, 1):
            n0 = len(V)
            for a in range(nu):
                for b in range(nv): u, t = a / (nu - 1) - .5, b / (nv - 1); V.append((x + u * (.30 + .06 * t) + (.10 if s else -.10) * t, YW - .30 - .07 * math.cos(u * 9) - .05 * s - .03 * math.sin(t * 5 + i), z + .02 - t * (1.75 - .35 * s) + .02 * math.sin(u * 6)))
            Fc += [(n0 + a * nv + b, n0 + (a + 1) * nv + b, n0 + (a + 1) * nv + b + 1, n0 + a * nv + b + 1) for a in range(nu - 1) for b in range(nv - 1)]
        o = L.obj(coll, "fular", L.mesh("fular", V, Fc, mt)); m = o.modifiers.new("g", "SOLIDIFY"); m.thickness = .05


def rotunda(coll):
    toc = L.mat("toc_usa", (.92, .87, .76), .35, .6); pune(coll, "rama_r", cerc(RX, RZ, RR + .16), YW - .14, YW + .30, toc, cerc(RX, RZ, RR), netezit=.05)
    for a in (0, math.pi / 2): L.obj(coll, "cerc", L.rbox(2 * RR, .08, .08, toc, .025), (RX, YW + .08, RZ), (0, a, 0))


def lampa(coll, x=-1.16, z=2.95):
    aur = L.mat("alama", (1.0, .52, .09), .22, .9); L.obj(coll, "brat_l", L.tube([(x, YW, z - .25), (x, YW - .30, z - .30), (x, YW - .38, z - .05)], .04, aur)); L.obj(coll, "bec", L.ball_mesh("bec", .20, bombat(O.lumina_proprie("bec_cald", (1.0, .70, .30), 1.35), (1.0, .93, .70), (1.0, .50, .12)), 32), (x, YW - .38, z + .15)); L.obj(coll, "bec_c", L.ball_mesh("bec_c", 1.0, aur, 24), (x, YW - .38, z - .03), (0, 0, 0), (.13, .13, .07))


def inima(cx, cz, s, n=96):
    """Inimă cu colțurile rotunjite: cu ele ascuțite, muchia teșită scoate țepi."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); P = np.stack([np.sin(a) ** 3, (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16], 1)
    for _ in range(9): P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    return [(cx + s * x, cz + s * z) for x, z in P]


def bombat(m, centru, margine):
    """Un beculeț strălucește, dar rămâne o bilă: deschis la mijloc, cu toată culoarea pe margine. Cu o singură culoare pare o pată plată."""
    N, K = m.node_tree.nodes, m.node_tree.links
    if "BOMBAT" in N: return m
    lw = N.new("ShaderNodeLayerWeight"); lw.name = "BOMBAT"; lw.inputs[0].default_value = .40; ra = N.new("ShaderNodeValToRGB"); q = ra.color_ramp.elements; q[0].position, q[0].color = .0, (*centru, 1); q[1].position, q[1].color = .80, (*margine, 1); K.new(lw.outputs["Facing"], ra.inputs[0]); K.new(ra.outputs[0], N["EM"].inputs[0]); return m


def cutie(cx, cz, w, h, r=.06, n=5): return [(cx + l * (w / 2 - r) + r * math.cos(a), cz + v * (h / 2 - r) + r * math.sin(a)) for l, v, a0 in ((1, 1, 0), (-1, 1, .5), (-1, -1, 1), (1, -1, 1.5)) for a in np.linspace(a0 * math.pi, (a0 + .5) * math.pi, n)]


def tablouri(coll):
    """Peretele de deasupra ușii: două tablouri și un ceas cu pendul care bate pe ritmul muzicii. Pendulul se întoarce, ca scena să-l miște."""
    toc = L.mat("rama_tablou", (.80, .46, .14), .35, .7); alb = L.mat("toc_usa", (.92, .87, .76), .35, .6); aur = L.mat("alama", (1.0, .52, .09), .22, .9)

    def tablou(x, z, w, h, fond, rot): e = bpy.data.objects.new("tablou", None); coll.objects.link(e); e.location = (x, YW, z); e.rotation_euler = (0, math.radians(rot), 0); pune(coll, "tablou_r", cutie(0, 0, w, h, .08), -.13, .0, toc, cutie(0, 0, w - .22, h - .22, .04), e, netezit=.035); pune(coll, "tablou_f", cutie(0, 0, w - .18, h - .18, .04), -.03, .0, L.mat("tablou_" + fond[0], fond[1], .6, .2), None, e, netezit=.004); return e
    a = tablou(-.58, 5.28, 1.02, 1.16, ("galben", (1.0, .80, .42)), -5); pune(coll, "tablou_i", inima(0, .03, .31), -.075, -.03, L.mat("tablou_inima", (.90, .045, .10), .35, .8), None, a, netezit=.012)
    b = tablou(1.02, 5.36, 1.72, 1.06, ("cer", (.38, .72, 1.0)), 2); W, H = .72, .40
    for k, (c, h, f, p, q) in enumerate((((.22, .62, .20), -.02, 2.2, .4, .10), ((.09, .42, .10), -.16, 3.0, 2.2, .08))): X = np.linspace(-W, W, 30); pune(coll, f"tablou_d{k}", [(-W, -H)] + [(x, h + q * math.sin(f * x + p)) for x in X] + [(W, -H)], -.05 - .02 * k, -.03, L.mat(f"tablou_deal{k}", c, .7, .1), None, b, netezit=.004)
    pune(coll, "tablou_s", cerc(.40, .20, .13, 32), -.055, -.03, L.mat("tablou_soare", (1.0, .62, .04), .5, .3), None, b, netezit=.006)
    c = bpy.data.objects.new("ceas", None); coll.objects.link(c); c.location = (2.58, YW, 5.22); lemn = L.mat("ceas_lemn", (.50, .17, .055), .35, .7)
    pune(coll, "ceas_c", [(-.42, -.52), (-.42, .34), (0, .74), (.42, .34), (.42, -.52)], -.30, .0, lemn, None, c, netezit=.05); L.obj(coll, "ceas_a", L.tube([(-.60, -.33, .28), (0, -.33, .86), (.60, -.33, .28)], .065, L.mat("ceas_acoperis", (.10, .42, .36), .4, .6))).parent = c
    pune(coll, "ceas_f", cerc(0, .06, .30), -.35, -.28, alb, None, c, netezit=.02); L.obj(coll, "ceas_i", L.torus(.30, .045, aur, "ceas_i"), (0, -.33, .06), (math.pi / 2, 0, 0)).parent = c; neg = L.mat("ceas_ac", (.16, .03, .05), .4, .5)
    for u, l, g in ((math.radians(-60), .15, .028), (0, .22, .022)): L.obj(coll, "ceas_ac", L.tube([(0, -.375, .06), (l * math.sin(-u), -.375, .06 + l * math.cos(u))], g, neg)).parent = c
    d = bpy.data.objects.new("pendul", None); coll.objects.link(d); d.parent = c; d.location = (0, -.12, -.44); L.obj(coll, "pendul_t", L.tube([(0, 0, 0), (0, 0, -.52)], .022, aur)).parent = d; L.obj(coll, "pendul_b", L.ball_mesh("pendul_b", 1.0, aur, 28), (0, 0, -.60), (0, 0, 0), (.135, .05, .135)).parent = d
    return [d]


def lumini(sc, coll):
    """Cald din stânga-față, rece dinspre ușă, un pic de cald din dreapta."""
    w = bpy.data.worlds.new("hol"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1.0, .80, .66, 1); bg.inputs[1].default_value = .62
    a = L.light(sc, coll, "AREA", 820, (-4.8, -7.4, 7.2), (.4, .6, 1.3), 3.6, (1, .87, .70)); a.data.shape = "DISK"
    b = L.light(sc, coll, "AREA", 170, (4.6, -4.2, 3.2), (.4, .6, 1.0), 3.0, (1, .74, .50)); b.data.shape = "DISK"; b.visible_glossy = False
    c = L.light(sc, coll, "AREA", 20, (-1.16, YW - .62, 3.18), (-1.16, YW, 2.95), .7, (1, .62, .26)); c.data.shape = "DISK"; c.visible_glossy = False
    d = L.light(sc, coll, "AREA", 70, (UX, YW - .20, 2.0), (UX - .1, 0, .2), 2.0, (.50, .76, 1.0)); d.data.shape = "DISK"; d.visible_glossy = False  # lumina rece din geam, pe podea și pe spatele lor
    return a, b, c, d


# scara: mijlocul, jumătate de lățime, câte trepte, cât de înaltă și cât de adâncă e una; golul din perete prin care duce sus
SX, SW, SN, SI, SA = -1.80, 1.02, 6, .47, .60
SG, SZ = .90, 3.86  # jumătate din lățimea golului, până unde e drept


def treapta(i):
    """Locul de pe treapta i (0 = prima de jos): (x, y, z)."""
    return SX, YW - SA * (SN - i) + SA * .5, SI * (i + 1)


def scara(coll):
    """Scara care duce sus: trepte de lemn cu traversă dungată, contratrepte crem, balustradă cu brad și beculețe, coridorul luminat din capăt."""
    lemn = L.mat("lemn_scara", (.46, .20, .07), .38, .6); crem = L.mat("lambriu", (.90, .85, .74), .42, .35); toc = L.mat("toc_usa", (.92, .87, .76), .35, .6); rosu, dunga = L.mat("traversa", (.66, .035, .055), .95, 0), L.mat("traversa_d", (.98, .74, .30), .95, 0)
    for i in range(SN):
        y0, z = YW - SA * (SN - i), SI * (i + 1); ad = SA * (SN - i)
        L.obj(coll, "contra", L.rbox(2 * SW, ad, SI - .05, crem, .015), (SX, y0 + ad / 2 + .02, z - SI / 2 - .03)); L.obj(coll, "scandura", L.rbox(2 * SW + .14, SA + .09, .075, lemn, .03), (SX, y0 + SA / 2 - .02, z - .0375))
        for m, w, g in ((dunga, 1.56, .012), (rosu, 1.36, .020)): L.obj(coll, "traversa", L.rbox(w, SA + .115, .03, m, .012), (SX, y0 + SA / 2 - .025, z + g)); L.obj(coll, "traversa", L.rbox(w, .03, SI - .02, m, .012), (SX, y0 - .008 - g * .6, z - SI / 2 - .015))
    pune(coll, "toc_sus", arc(SX, SI * SN, SG + .17, SZ), YW - .12, YW + .30, toc, arc(SX, SI * SN - .4, SG, SZ), netezit=.05)
    zid, cor = L.mat("coridor", (.93, .52, .30), .9, 0), YW + 2.0; L.obj(coll, "coridor", L.rbox(2.5, .1, 2.6, zid, .02), (SX, cor, SI * SN + 1.2)); L.obj(coll, "scandura", L.rbox(2.4, 1.7, .08, lemn, .02), (SX, YW + 1.12, SI * SN - .04))
    for sx in (-1, 1): L.obj(coll, "coridor", L.rbox(.1, 1.7, 2.6, zid, .02), (SX + sx * 1.18, YW + 1.17, SI * SN + 1.2))
    L.obj(coll, "coridor", L.rbox(2.4, 1.7, .1, zid, .02), (SX, YW + 1.17, SI * SN + 2.45)); rama = L.mat("rama_tablou", (.80, .46, .14), .35, .7); pune(coll, "tablou_sus", cutie(SX + .10, SI * SN + 1.25, .74, .74, .07), cor - .16, cor - .05, rama, cutie(SX + .10, SI * SN + 1.25, .56, .56, .04), netezit=.03); pune(coll, "tablou_sus_f", cutie(SX + .10, SI * SN + 1.25, .60, .60, .04), cor - .08, cor - .05, L.mat("tablou_sus_f", (.24, .62, .86), .6, .2), None, netezit=.004)
    pune(coll, "tablou_sus_s", cerc(SX + .10, SI * SN + 1.25, .17, 32), cor - .12, cor - .07, L.mat("tablou_soare", (1.0, .62, .04), .5, .3), None, netezit=.01)
    # balustrada din dreapta: stâlpul cu bilă, fusteii, mâna curentă
    x = SX + SW + .02; P = [(x, treapta(i)[1], treapta(i)[2] + .92) for i in range(SN)]; P = [(x, P[0][1] - SA * .62, P[0][2] - SI * .62)] + P + [(x, YW - .02, P[-1][2] + .18)]; L.obj(coll, "mana_curenta", L.tube(P, .062, lemn, "mana_curenta", 14))
    for i in range(SN):
        for q in (-.16, .16): y, z = treapta(i)[1] + q * SA / .5 * .5, treapta(i)[2]; L.obj(coll, "fustei", L.tube([(x, y, z), (x, y, z + .90 + q * SI / SA * .62)], .034, toc, "fustei", 10))
    y = YW - SA * SN - .10; L.obj(coll, "stalp", L.rbox(.17, .17, 1.22, lemn, .035), (x, y, .61)); L.obj(coll, "stalp_b", L.ball_mesh("stalp_b", .145, L.mat("alama", (1.0, .52, .09), .22, .9), 32), (x, y, 1.34))
    a = L.light(bpy.context.scene, coll, "AREA", 46, (SX, YW + 1.0, SI * SN + 2.30), (SX, YW + 1.2, SI * SN), 1.0, (1, .80, .52)); a.data.shape = "DISK"; a.visible_glossy = False
    return P


def construieste(sc, cu_scara=False):
    c = sc.collection; O.podea(c); perete(c, arc(SX, SI * SN, SG, SZ) if cu_scara else None); r = usa(c); afara(c); cuier(c); r["mana"] = scara(c) if cu_scara else (rotunda(c), lampa(c)); r["pendul"] = tablouri(c); r["bec"] = ghirlanda(c); cizme(c); O.covor(c, .1, -.55, ((.36, .20, .52), (.80, .70, .60), (.50, .32, .62), (.80, .70, .60), (.42, .24, .56))); r["lumini"] = lumini(sc, c)
    fer, O.FER = O.FER, (RX, 1, 1, 2); r["fulgi"] = [] if cu_scara else O.ninsoare(c, 60); O.FER = (UX, 1, 1, 2); r["fulgi"] += O.ninsoare(c, 50); O.FER = fer
    if cu_scara: ninge_pe_geam(c, r)
    return r
