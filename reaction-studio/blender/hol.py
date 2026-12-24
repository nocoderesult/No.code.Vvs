"""Holul casei lui Blup, iarna: ușă rotunjită cu geam mat, prin care se vede doar umbra celui de afară. Perete verde cu
steluțe, lambriu, podea de lemn, covor împletit, cuier cu fulare, ghirlandă de brad cu beculețe, fereastră rotundă cu
ninsoare, lampă de perete. Axa Y negativă vine spre cameră; peretele cu ușa e la y = YW.

Umbra din geam e chiar forma celui de afară, turtită pe geam (docs/GRESELI.md, 1.16: ce trebuie ghicit stă la vedere)."""
from __future__ import annotations

import math

import numpy as np

import lume as L
import odaie as O

try:
    import bpy
except ImportError:
    bpy = None

F = np.float32
YW = 3.4  # peretele, ca în odaie (podeaua și tapetul vin de acolo)
UX, UW, UH = .62, 1.30, 2.55  # ușa: mijlocul, jumătate de lățime, până unde e dreaptă (deasupra, arc cu raza UW)
GW, G0 = .92, .98  # geamul: jumătate de lățime, marginea de jos (sus, arc concentric cu al ușii)
RX, RZ, RR = -2.55, 4.15, .80  # fereastra rotundă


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


def perete(coll):
    """Tapetul cu steluțe din odaie, cu ușa și fereastra rotundă decupate."""
    fer, O.FER = O.FER, (60.0, .1, 1.0, 2.0); O.perete(coll, (.035, .30, .245), (.10, .46, .38)); O.FER = fer
    tap = bpy.data.materials["tapet"]
    for o in list(coll.objects):
        if o.name.split(".")[0] in ("perete", "placa", "brau", "plinta", "panou"): bpy.data.objects.remove(o)
    zero = bpy.data.objects.new("zero", None); coll.objects.link(zero); X0, X1, Z1 = -10, 10, 13
    for n in tap.node_tree.nodes:
        if n.type == "TEX_COORD": n.object = zero  # steluțele se socotesc în lume: peretele e o curbă ridicată în picioare, axele ei sunt altele
    cu = placa("perete", [(X0, 0), (X0, Z1), (X1, Z1), (X1, 0)] + arc(UX, 0, UW + .10, UH)[::-1], YW, YW + .30, tap, cerc(RX, RZ, RR), .001); o = bpy.data.objects.new("perete", cu); coll.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, YW + .15, 0)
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
    gm = O.lumina_proprie("geam_mat", (.60, .82, 1.0), 1.0); N, K = gm.node_tree.nodes, gm.node_tree.links  # geamul: lumină rece, mai albă spre mijloc, cu flori de gheață pe margini
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Object"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = G0; mr.inputs["From Max"].default_value = UH + GW; K.new(sp.outputs[1], mr.inputs["Value"])
    ra = N.new("ShaderNodeValToRGB"); q = ra.color_ramp.elements; q[0].position = 0; q[0].color = (.52, .74, 1.0, 1); q[1].position = 1; q[1].color = (.80, .92, 1.0, 1); K.new(mr.outputs[0], ra.inputs[0]); K.new(ra.outputs[0], N["EM"].inputs[0]); N["EM"].inputs[1].default_value = 1.05
    r["geam"] = pune(coll, "geam", f(arc(UX, G0, GW + .02, UH)), .0, .03, gm, None, b, netezit=.005)
    for z in (1.72, 2.46): L.obj(coll, "sipca", L.rbox(2 * GW, .10, .07, toc, .025), (UX + dx, -.07, z)).parent = b
    L.obj(coll, "sipca", L.rbox(.07, .10, UH + GW - G0, toc, .025), (UX + dx, -.07, (G0 + UH + GW) / 2)).parent = b
    L.obj(coll, "sild", L.rbox(.16, .05, .42, aur, .05), (UX - UW + .17 + dx, -.12, 1.30)).parent = b; L.obj(coll, "clanta", L.ball_mesh("clanta_a", .12, aur, 28), (UX - UW + .17 + dx, -.26, 1.34)).parent = b
    L.obj(coll, "prag", L.rbox(2 * UW + .5, .75, .08, L.mat("prag", (.36, .16, .06), .5, .3), .03), (UX, YW + .10, .03))
    L.obj(coll, "pres", L.rbox(2.1, 1.05, .07, L.mat("pres", (.42, .10, .30), .95, 0), .035), (UX, YW - .95, .035))
    return r


def afara(coll):
    """Curtea: prispa cu zăpadă, dealuri, brazi și cerul de seară din odaie."""
    fer, O.FER = O.FER, (UX, 1, 1, 2); O.cer_de_seara(coll); O.FER = fer
    zp = O.lumina_proprie("zapada_prispa", (.66, .79, 1.0), .80); L.obj(coll, "curte", L.mesh("curte", [(-12, YW + .3, -.02), (12, YW + .3, -.02), (12, 24, .3), (-12, 24, .3)], [(0, 1, 2, 3)], zp))
    fr = L.cloud("troian_prag", [(x, 0, 0, .20 + .07 * math.sin(3.1 * x)) for x in np.linspace(-1.5, 1.5, 11)], zp, .04); L.obj(coll, "troian", fr, (UX, YW + 1.9, .0), (0, 0, 0), (1.5, 1.2, .8))


def ghirlanda(coll):
    """Cetină peste toc, cu beculețe calde: fiecare e obiectul lui, ca să clipească blând."""
    A = np.linspace(math.pi * 1.10, -math.pi * .10, 30); P = [(UX + (UW + .30) * math.cos(a), YW - .26, UH + (UW + .30) * math.sin(a)) for a in A]; rng = np.random.default_rng(3); V, Fc, n = [], [], 0; m = O.mat_brad()
    for i in range(len(P) - 1):
        q = O.ace(P[i], P[i + 1], 120, rng, l=.20, w=.015, a0=70, a1=46); V.append(q[0]); Fc.append(q[1]); n += len(q[0])
    V, C = np.vstack(V), np.concatenate(Fc); me = O.retea("cetina_usa", V, np.arange(n).reshape(-1, 3), m, C); L.obj(coll, "cetina_usa", me); B = []
    for k, i in enumerate(range(1, len(P) - 1, 2)):
        c = ((1.0, .60, .12), (1.0, .10, .07), (.10, .62, 1.0), (1.0, .28, .62))[k % 4]; mt = O.lumina_proprie(f"bec_{k % 4}", c, 1.6); d = rng.uniform(-.07, .07, 3); B.append(L.obj(coll, "beculet", L.ball_mesh(f"beculet{k % 4}", .062, mt, 16), (P[i][0] + d[0], YW - .44, P[i][2] + d[2])))
    return B


def cuier(coll):
    lemn = L.mat("cuier", (.46, .20, .07), .45, .4); aur = L.mat("alama", (1.0, .52, .09), .22, .9); x0, z = 3.0, 3.55; L.obj(coll, "scandura", L.rbox(1.9, .12, .30, lemn, .05), (x0 + .5, YW - .07, z))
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


def lampa(coll):
    aur = L.mat("alama", (1.0, .52, .09), .22, .9); x, z = -1.32, 3.02; L.obj(coll, "brat_l", L.tube([(x, YW, z - .25), (x, YW - .30, z - .30), (x, YW - .38, z - .05)], .04, aur)); L.obj(coll, "bec", L.ball_mesh("bec", .20, O.lumina_proprie("bec_cald", (1.0, .70, .30), 2.2), 32), (x, YW - .38, z + .15))


def lumini(sc, coll):
    """Cald din stânga-față, rece dinspre ușă, un pic de cald din dreapta."""
    w = bpy.data.worlds.new("hol"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1.0, .80, .66, 1); bg.inputs[1].default_value = .62
    a = L.light(sc, coll, "AREA", 820, (-4.8, -7.4, 7.2), (.4, .6, 1.3), 3.6, (1, .87, .70)); a.data.shape = "DISK"
    b = L.light(sc, coll, "AREA", 170, (4.6, -4.2, 3.2), (.4, .6, 1.0), 3.0, (1, .74, .50)); b.data.shape = "DISK"; b.visible_glossy = False
    c = L.light(sc, coll, "AREA", 60, (-1.32, YW - .62, 3.25), (-1.32, YW, 3.0), .7, (1, .62, .26)); c.data.shape = "DISK"; c.visible_glossy = False
    return a, b, c


def construieste(sc):
    c = sc.collection; O.podea(c); perete(c); r = usa(c); afara(c); rotunda(c); cuier(c); lampa(c); r["bec"] = ghirlanda(c); O.covor(c, .1, -.75, ((.30, .035, .34), (.92, .82, .64), (.30, .035, .34), (.95, .46, .06), (.92, .82, .64))); r["lumini"] = lumini(sc, c)
    fer, O.FER = O.FER, (RX, 1, 1, 2); r["fulgi"] = O.ninsoare(c, 70); O.FER = fer; return r
