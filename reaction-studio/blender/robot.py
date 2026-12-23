"""Robotul de jucărie: cutiuță crem cu mâneci de furtun, ochi mari cu pleoape (se poate uita la cameră și poate clipi),
trei beculețe pe piept și o antenă pe arc. Construit din cod; Y negativă vine spre cameră, originea e la tălpi."""
from __future__ import annotations

import math

import numpy as np

import blup as B
import lume as L

try:
    import bpy
except ImportError:
    bpy = None

CREM, PORT, ALB, NOAPTE = (.93, .87, .74), (1.0, .215, .012), (.018, .13, .66), (.006, .010, .045)
OCHI = ((-.172, -.262, .275), (.172, -.262, .275)); RO = .150  # ochii, în capul robotului
UMAR = (.475, 0.0, .52)  # umărul drept, în trunchi
STA = dict(x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0, k=1.0, sz=1.0, tx=0.0, ty=0.0, tz=0.0, hx=0.0, hy=0.0, hz=0.0, hsus=0.0, lx=0.0, lz=0.0, lid=0.0, lidlow=0.0, pupil=1.0,
           aL=(-.66, -.10, .12), aR=(.66, -.10, .12), clL=.5, clR=.5, b0=.2, b1=.2, b2=.2, gura=.15, ant=.2, antx=0.0, anty=0.0)


def strung(pr, m, name="strung", n=40):
    """Corp de strung: profilul (rază, înălțime) rotit în jurul axei Z."""
    V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in pr for i in range(n)]
    return L.mesh(name, V, [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(pr) - 1) for i in range(n)], m)


def cilindru(r, h, m, t=.02, name="cil"): return strung([(.001, 0), (r - t, 0), (r - t * .3, t * .3), (r, t), (r, h - t), (r - t * .3, h - t * .3), (r - t, h), (.001, h)], m, name)


def bec(name, col):
    """Beculeț de plastic care se poate aprinde (EMIS)."""
    m = L.mat(name, tuple(c * .62 for c in col), .22, .9); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = 0; m.cycles.emission_sampling = "NONE"; return m


def furtun(P, r, inele=11, n=16):
    """Mânecă de furtun cu inele, pe drumul P."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N0 = np.cross(T[0], [0, 1.0, .13]); N0 /= np.linalg.norm(N0); a = np.linspace(0, 2 * math.pi, n, endpoint=False); V = []; k = len(P)
    for i in range(k): N0 = N0 - T[i] * (N0 @ T[i]); N0 /= np.linalg.norm(N0) + 1e-9; Q = np.cross(T[i], N0); q = r * (1 + .20 * math.cos(2 * math.pi * inele * i / (k - 1))); V.append(P[i] + q * (np.cos(a)[:, None] * N0 + np.sin(a)[:, None] * Q))
    return np.vstack(V), B.grid_faces(k, n, True)


def hermite(p0, t0, p1, t1, n=70): p0, t0, p1, t1 = (np.asarray(q, float) for q in (p0, t0, p1, t1)); u = np.linspace(0, 1, n)[:, None]; return (2 * u ** 3 - 3 * u ** 2 + 1) * p0 + (u ** 3 - 2 * u ** 2 + u) * t0 + (-2 * u ** 3 + 3 * u ** 2) * p1 + (u ** 3 - u ** 2) * t1


class Robot:
    def __init__(s, coll):
        s.o = []; cr, po, al, no = L.mat("rob_crem", CREM, .22, 1.0), L.mat("rob_port", PORT, .24, 1.0), L.mat("rob_alb", ALB, .42, .5), L.mat("rob_noapte", NOAPTE, .10, 1.0); s.becuri = [bec("rob_b0", (1.0, .06, .04)), bec("rob_b1", (1.0, .62, .05)), bec("rob_b2", (.05, .75, 1.0))]; s.mg = bec("rob_gura", (1.0, .62, .12)); s.ma = bec("rob_ant", (1.0, .30, .04)); w = L.mat("rob_ochi", (.96, .95, .92), .10, 1.0); ng = L.mat("rob_pupila", (.004, .004, .006), .08, 1.0); lc = L.mat("rob_luciu", (1, 1, 1), .1, 1.0); b = lc.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, 1, 1, 1); b.inputs["Emission Strength"].default_value = 1.0; lc.cycles.emission_sampling = "NONE"

        def gol(nume, par=None, loc=(0, 0, 0)): e = bpy.data.objects.new(nume, None); coll.objects.link(e); e.location = loc; e.parent = par; e.rotation_mode = "XYZ"; return e

        def pune(par, me, loc=(0, 0, 0), rot=(0, 0, 0), k=1.0): o = L.obj(coll, "rob", me, loc, rot, k); o.parent = par; s.o.append(o); return o
        s.root = gol("robot"); s.root.rotation_mode = "ZYX"; s.tr = gol("rob_trunchi", s.root, (0, 0, .32)); s.cap = gol("rob_cap", s.tr, (0, 0, .78))
        # picioarele și tălpile
        for g in (-1, 1): pune(s.root, L.rbox(.33, .46, .17, po, .075, seg=5), (g * .215, -.05, .085)); pune(s.root, strung([(.10 + .014 * math.cos(q * 6.4), .12 + .028 * q) for q in range(11)], al), (g * .205, 0, 0))
        # trunchiul: cutiuță cu muchii moi, brâu, panou cu trei beculețe
        pune(s.tr, L.rbox(.90, .66, .74, cr, .17, seg=6), (0, 0, .37)); pune(s.tr, L.rbox(.925, .685, .11, po, .05, seg=4), (0, 0, .115)); pune(s.tr, L.rbox(.60, .06, .31, no, .028, seg=4), (0, -.325, .445))
        for i, m in enumerate(s.becuri): pune(s.tr, L.torus(.070, .016, cr, "ramă", 28, 8), ((i - 1) * .18, -.356, .445), (math.pi / 2, 0, 0)); pune(s.tr, L.ball_mesh("bec_r", .064, m, 24), ((i - 1) * .18, -.350, .445), (0, 0, 0), (1, .62, 1))
        for g in (-1, 1): pune(s.tr, cilindru(.115, .07, po, .022), (g * .435, 0, UMAR[2]), (0, g * math.pi / 2, 0))
        pune(s.tr, strung([(.15 + .018 * math.cos(q * 6.3), .72 + .022 * q) for q in range(7)], al))
        # capul: ecran închis la culoare, doi ochi mari cu pleoape, grilă în loc de gură, urechi, antenă pe arc
        pune(s.cap, L.rbox(.84, .60, .56, cr, .17, seg=6), (0, 0, .28)); pune(s.cap, L.rbox(.70, .07, .33, no, .032, seg=5), (0, -.288, .285)); pune(s.cap, L.rbox(.25, .05, .060, no, .024, seg=3), (0, -.293, .068)); s.g = [pune(s.cap, L.rbox(.030, .03, .040, s.mg, .010, seg=2), (x, -.313, .068)) for x in (-.075, -.025, .025, .075)]
        for g in (-1, 1): pune(s.cap, cilindru(.135, .075, po, .028), (g * .405, 0, .285), (0, g * math.pi / 2, 0)); pune(s.cap, cilindru(.060, .045, al, .015), (g * .470, 0, .285), (0, g * math.pi / 2, 0))
        h = [(r, z) for r, z in ((RO * 1.055 * math.cos(q), RO * 1.055 * math.sin(q)) for q in np.linspace(0, math.pi / 2 - 1e-3, 14))]; h = [(h[0][0] - .010, 0.0)] + h; pl = strung(h, po, "pleoapa", 36); s.oc = []
        for x, y, z in OCHI: e = gol("ochi", s.cap, (x, y, z)); pune(e, L.ball_mesh("rob_glob", RO, w, 40)); s.oc.append((pune(e, s.pupila(ng)), pune(e, L.ball_mesh("rob_luc", 1, lc, 14)), pune(e, pl), pune(e, pl)))
        s.an = gol("rob_antena", s.cap, (0, 0, .55)); q = np.linspace(0, 1, 90); pune(s.an, L.tube(np.c_[.040 * np.cos(q * 2 * math.pi * 5), .040 * np.sin(q * 2 * math.pi * 5), .17 * q], .011, L.mat("rob_arc", (.75, .76, .80), .2, .5), "arc", 8)); s.bila = pune(s.an, L.ball_mesh("rob_bila", .078, s.ma, 28), (0, 0, .225)); pune(s.cap, cilindru(.085, .035, po, .012), (0, 0, .545))
        # mânecile (refăcute la fiecare cadru) și cleștii
        s.man = []
        for g in (-1, 1): me = bpy.data.meshes.new("maneca"); me.materials.append(al); o = pune(s.tr, me); c = gol("cleste", s.tr); pune(c, cilindru(.082, .085, po, .020), (0, 0, -.02)); d = [pune(c, L.torus(.090, .036, po, "deget", 26, 10, 1.0, a0, a0 + math.radians(118)), (0, 0, .135), (math.pi / 2, 0, 0)) for a0 in (math.radians(-62) - .10, math.radians(124) + .10)]; s.man.append((o, c, d))

    def pupila(s, m): me = bpy.data.meshes.new("pupila"); me.materials.append(m); return me

    def pose(s, q):
        """q: ca STA; mâinile (aL, aR) sunt puncte în trunchi."""
        q = {**STA, **q}; r = s.root; r.location = (q["x"], q["y"], q["z"]); r.rotation_euler = (q["rx"], q["ry"], q["rz"]); v = 1 / math.sqrt(q["sz"]); r.scale = (q["k"] * v, q["k"] * v, q["k"] * q["sz"]); s.tr.rotation_euler = (q["tx"], q["ty"], q["tz"]); s.cap.rotation_euler = (q["hx"], q["hy"], q["hz"]); s.cap.location = (0, 0, .78 + q["hsus"]); s.an.rotation_euler = (q["antx"], q["anty"], 0)
        for (p, l, su, jo) in s.oc:
            d = np.array([.62 * q["lx"], -1.0, .62 * q["lz"]]); d /= np.linalg.norm(d); t = np.linspace(1e-3, .56 * q["pupil"], 9); n = 30; V = [(RO * 1.012 * math.sin(i) * math.cos(j), -RO * 1.012 * math.cos(i), RO * 1.012 * math.sin(i) * math.sin(j)) for i in t for j in np.linspace(0, 2 * math.pi, n, endpoint=False)]; B.set_mesh(p.data, np.array(V, np.float32), B.grid_faces(len(t), n, True), None); p.rotation_euler = (-math.asin(d[2]), 0, math.atan2(d[0], -d[1])); e = d + np.array([-.20, 0, .24]) * q["pupil"] ** .5; e /= np.linalg.norm(e); l.location = e * RO * 1.01; l.scale = (.024,) * 3; l.hide_render = q["lid"] > .55
            su.rotation_euler = (math.radians(-58 + 150 * q["lid"]), 0, 0); jo.rotation_euler = (math.radians(180 + 60 - 95 * q["lidlow"]), 0, 0)
        for (o, c, d), g, a, cl in zip(s.man, (-1, 1), (q["aL"], q["aR"]), (q["clL"], q["clR"])):
            u = np.array([g * UMAR[0], UMAR[1], UMAR[2]]); a = np.asarray(a, float); D_ = float(np.linalg.norm(a - u)); t1 = a - (u + np.array([g * .22, 0, 0])); t1 = t1 / (np.linalg.norm(t1) + 1e-9); P = hermite(u, np.array([g * 1.0, 0, 0]) * max(.45, D_ * .9), a, t1 * max(.35, D_ * .8)); V, F = furtun(P, .062); B.set_mesh(o.data, V, F, None); T = P[-1] - P[-3]; T /= np.linalg.norm(T)
            X = np.cross([0, -1.0, 0], T); X = X / (np.linalg.norm(X) + 1e-9); Y = np.cross(T, X); from mathutils import Matrix; c.matrix_local = Matrix([[*map(float, r_), float(p_)] for r_, p_ in zip(np.stack([X, Y, T], 1), a)] + [[0, 0, 0, 1]])  # noqa: E702
            for i, w in enumerate(d): w.rotation_euler = (math.pi / 2, (1 if i else -1) * .55 * cl, 0)
        for m, v in zip((*s.becuri, s.mg, s.ma), (q["b0"], q["b1"], q["b2"], q["gura"], q["ant"])): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
