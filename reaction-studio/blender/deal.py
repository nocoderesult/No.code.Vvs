"""Dealul de noapte: patul lui Blup pe un vârf de deal, deasupra norilor, cu o lună uriașă care răsare chiar în spatele lui.
Gard alb, iarbă cu flori, licurici, veioza-ciupercă pe noptieră. Pe lună apar cifrele: ea ține numărătoarea.
Totul e construit din cod. Axa Y negativă vine spre cameră; patul e cel din dormitor.py."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

import blup as B
import dormitor as W
import lume as L

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

F = np.float32
CAM = ((0, -10.4, 5.3), (0, .5, 2.35), 38)
LUNA = (540, 452, 348)  # pe ecran (1080×1920): centrul x, y și raza
FONT = Path(__file__).resolve().parent.parent / "remotion" / "public" / "fonts" / "scris-900.ttf"
CULMEA = 6.1  # unde se termină vârful dealului


def pe_ecran(px, py, dist, cam=CAM):
    """Punctul din lume care se vede la (px, py) pe un cadru de 1080×1920, la distanța „dist” de-a lungul axei camerei."""
    c, t, l = (np.asarray(q, float) for q in cam); f = t - c; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1.0)); r /= np.linalg.norm(r); u = np.cross(r, f); k = 36 / float(l) / 1920; return c + (f + r * (px - 540) * k + u * (960 - py) * k) * dist


def px(n, dist, cam=CAM): return n * 36 / cam[2] / 1920 * dist  # n pixeli, în unități, la distanța dată


def spre_camera(o, cam=CAM): o.rotation_euler = (Vector(cam[0]) - Vector(cam[1])).to_track_quat("Z", "Y").to_euler()


def lumineaza(nume, cul=(1, 1, 1), k=1.0, atr=None, cul2=None, alfa=None):
    """Material care luminează singur. atr = amestecul dintre „cul” și „cul2” pe fiecare punct; alfa = cât de plin e."""
    m = bpy.data.materials.new(nume); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); e = N.new("ShaderNodeEmission"); e.name = "EM"; e.inputs[0].default_value = (*cul, 1); e.inputs[1].default_value = k; out = N["Material Output"].inputs[0]; m.cycles.emission_sampling = "NONE"
    if atr:
        a = N.new("ShaderNodeAttribute"); a.attribute_name = atr; q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; K.new(a.outputs["Fac"], q.inputs[0]); q.inputs[6].default_value = (*cul, 1); q.inputs[7].default_value = (*cul2, 1); K.new(q.outputs[2], e.inputs[0])
    if alfa:
        a = N.new("ShaderNodeAttribute"); a.attribute_name = alfa; t = N.new("ShaderNodeBsdfTransparent"); q = N.new("ShaderNodeMixShader"); K.new(a.outputs["Fac"], q.inputs[0]); K.new(t.outputs[0], q.inputs[1]); K.new(e.outputs[0], q.inputs[2]); K.new(q.outputs[0], out)
    else: K.new(e.outputs[0], out)
    return m


def disc(nume, m, fel, nr=48, na=128):
    """Un disc cu raza 1, cu valoarea „fel(x, y, r)” pe fiecare punct."""
    r = np.linspace(0, 1, nr) ** .8; a = np.linspace(0, 2 * math.pi, na, endpoint=False); x, y = np.outer(r, np.cos(a)), np.outer(r, np.sin(a)); v = np.stack([x, y, 0 * x], -1).reshape(-1, 3); f = B.grid_faces(nr, na, True); me = bpy.data.meshes.new(nume); B.set_mesh(me, v, f[:, ::-1], {"v": fel(x, y, np.repeat(r[:, None], na, 1)).astype(F).ravel()}); me.materials.append(m); return me


# ---------------------------------------------------------------- cerul
def cer(sc):
    """Albastru adânc sus, lila spre orizont, aura lunii."""
    w = bpy.data.worlds.new("noapte"); sc.world = w; w.use_nodes = True; N, K = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Generated"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.34; mr.inputs["From Max"].default_value = .22; K.new(sp.outputs["Z"], mr.inputs["Value"]); r = N.new("ShaderNodeValToRGB"); K.new(mr.outputs[0], r.inputs[0]); q = r.color_ramp.elements
    q[0].position = 0; q[0].color = (.155, .125, .62, 1); q[1].position = 1; q[1].color = (.004, .010, .115, 1); z = q.new(.45); z.color = (.036, .052, .41, 1); z = q.new(.72); z.color = (.010, .022, .22, 1)
    d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; K.new(tc.outputs["Generated"], d.inputs[0]); m = Vector(pe_ecran(*LUNA[:2], 1.0)) - Vector(CAM[0]); d.inputs[1].default_value = m.normalized(); h = N.new("ShaderNodeMapRange"); h.interpolation_type = "SMOOTHERSTEP"; h.inputs["From Min"].default_value = math.cos(math.radians(17.5)); h.inputs["From Max"].default_value = math.cos(math.radians(8.6)); K.new(d.outputs["Value"], h.inputs["Value"]); pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.7; K.new(h.outputs[0], pw.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "ADD"; K.new(pw.outputs[0], mx.inputs[0]); K.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.21, .18, .40, 1)
    lp = N.new("ShaderNodeLightPath"); al = N.new("ShaderNodeMix"); al.data_type = "RGBA"; K.new(lp.outputs["Is Camera Ray"], al.inputs[0]); al.inputs[6].default_value = (.215, .235, .44, 1); K.new(mx.outputs[2], al.inputs[7]); K.new(al.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0; return bg  # personajele primesc o lumină albăstruie egală, nu cerul întunecat


CRATERE = ((-.46, .34, .19), (.40, .52, .13), (.58, -.02, .17), (-.62, -.20, .12), (-.12, .74, .10), (.12, -.50, .20), (-.30, -.56, .11), (.72, .30, .07), (-.80, .12, .06), (.34, .80, .06))


def luna(c):
    def fel(x, y, r):
        k = np.ones_like(x) * .96 - .16 * np.clip((r - .55) / .45, 0, 1) ** 2
        for a, b, w in CRATERE: d = np.hypot(x - a, y - b) / w; k = k - .34 * np.clip(1 - d, 0, 1) ** .35 * (d < 1) + .10 * np.exp(-((d - 1.05) / .13) ** 2)
        return k
    D0 = 60; o = L.obj(c, "luna", disc("luna", lumineaza("luna", (.93, .60, .36), 1.0, "v", (1.0, .925, .70)), fel, 90, 200), pe_ecran(*LUNA[:2], D0), sc=px(LUNA[2], D0)); spre_camera(o); return o


def cifre(c, n=5):
    """Cifrele de pe lună: groase, rotunjite, puse chiar în fața ei, ca oițele să treacă prin fața lor."""
    m = lumineaza("cifra", (.95, .13, .30), 1.0); D0 = 58; o = []; f = bpy.data.fonts.load(str(FONT)); f0 = pe_ecran(LUNA[0], LUNA[1] - 70, D0)
    for i in range(n):
        t = bpy.data.curves.new(f"cifra{i + 1}", "FONT"); t.body = str(i + 1); t.font = f; t.align_x, t.align_y = "CENTER", "CENTER"; t.size = 1.0; t.extrude = .004; t.materials.append(m); q = L.obj(c, "cifra", t, f0); spre_camera(q); o.append(q)
    return o


def stele(c, n=150):
    """Stele mici, pe trei rânduri de licărire, numai unde nu e luna."""
    M = [lumineaza(f"stea{i}", (.86, .90, 1.0), 1.0) for i in range(3)]; rng = np.random.default_rng(3); D0 = 72; me = [L.ball_mesh(f"stea{i}", 1, m, 8) for i, m in enumerate(M)]; k = 0
    while k < n:
        x, y = rng.uniform(-20, 1100), rng.uniform(-20, 980) ** 1.0
        if math.hypot(x - LUNA[0], y - LUNA[1]) < LUNA[2] * 1.16: continue
        L.obj(c, "stea", me[k % 3], pe_ecran(x, y, D0), sc=px(rng.choice([1.6, 2.3, 3.1, 4.4], p=[.34, .32, .22, .12]), D0)); k += 1
    return M


def nori(c):
    """Marea de nori de sub deal: pufoși, luminați de lună, alunecă încet."""
    m = bpy.data.materials.new("nor_noapte"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); em = N.new("ShaderNodeEmission"); K.new(em.outputs[0], N["Material Output"].inputs[0]); m.cycles.emission_sampling = "NONE"
    g = N.new("ShaderNodeNewGeometry"); d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = Vector((0, .42, .91)); K.new(g.outputs["Normal"], d.inputs[0]); r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "EASE"; K.new(d.outputs["Value"], r.inputs[0]); e = r.color_ramp.elements
    e[0].position = .02; e[0].color = (.155, .180, .70, 1); e[1].position = .96; e[1].color = (.93, .84, .98, 1); q = e.new(.45); q.color = (.36, .39, .93, 1); K.new(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = .95
    A = [L.cloud("nor_a", [(0, 0, .1, .62), (.75, 0, .02, .48), (-.75, .05, 0, .50), (.25, 0, .48, .52), (-.32, 0, .38, .42), (1.35, 0, -.05, .30), (-1.35, 0, -.05, .32)], m), L.cloud("nor_b", [(0, 0, .1, .52), (.6, 0, .28, .50), (-.62, 0, 0, .40), (1.2, 0, 0, .36), (-1.05, 0, .06, .30), (.1, 0, .42, .36)], m)]; o = []
    for i, (x, y, dist, s) in enumerate(((60, 700, 30, 190), (1010, 690, 32, 205), (300, 770, 27, 150), (800, 760, 28, 165), (-60, 600, 40, 150), (1130, 585, 42, 160), (180, 640, 44, 95), (905, 640, 46, 90))): q = L.obj(c, "nor", A[i % 2], pe_ecran(x, y, dist), (0, 0, 0), px(s, dist)); o.append((q, q.location.x, .5 if i % 2 else -.5))
    return o


# ---------------------------------------------------------------- dealul
def inalt(x, y):
    """Înălțimea dealului: drept în mijloc, se rotunjește și coboară la margini."""
    a = np.maximum(0, np.asarray(y, float) - (CULMEA - .055 * np.asarray(x, float) ** 2 * .35)) / 1.5; b = np.maximum(0, np.abs(x) - 5.6) / 2.2; return -1.5 * (a * a + b * b)


def deal(c, liber):
    n, k = 90, 110; X, Y = np.meshgrid(np.linspace(-11, 11, n), np.linspace(-7.5, 10.5, k), indexing="ij"); v = np.stack([X, Y, inalt(X, Y) - .004], -1).reshape(-1, 3); me = bpy.data.meshes.new("deal"); B.set_mesh(me, v, B.grid_faces(n, k)); me.materials.append(L.mat("sol", (.07, .30, .07), .9, 0)); L.obj(c, "deal", me)
    rng = np.random.default_rng(7); L.PR = -1.0; n0 = len(c.objects); L.grass(c, rng, 1.0, ((-6.4, 6.4, -6.2, 6.8, .30),), liber); L.flowers(c, rng, (-6.2, 6.2, -6.0, 6.2), 150, liber); L.PR = 2.55
    for o in list(c.objects)[n0:]: o.location.z += float(inalt(o.location.x, o.location.y))
    L.fence(c)
    for o in c.objects:
        if o.name.startswith(("uluca", "sipca")): o.location.y += GARD - 8.6


GARD = 4.35


def licurici(c, n=16):
    m = lumineaza("licurici", (1.0, .80, .22), 5.0); h = lumineaza("licurici_aura", (1.0, .72, .20), 1.4, alfa="v"); a = disc("licurici_aura", h, lambda x, y, r: .42 * np.clip(1 - r, 0, 1) ** 2.2, 10, 24); me = L.ball_mesh("licurici", 1, m, 10); rng = np.random.default_rng(21); o = []
    for i in range(n):
        s = (-1, 1)[i % 2]; p = np.array([rng.uniform(-3.4, 3.4), rng.uniform(3.3, 5.0), rng.uniform(1.2, 3.9)]) if i % 3 == 0 else np.array([s * rng.uniform(2.75, 4.0), rng.uniform(-1.6, 2.6), rng.uniform(.5, 2.6)])  # în spatele patului sau pe margini: niciunul nu trece peste o față
        e = bpy.data.objects.new("licurici", None); c.objects.link(e); q = L.obj(c, "licurici", me, sc=.026); q.parent = e; w = L.obj(c, "licurici", a, sc=.21); w.parent = e; spre_camera(w); o.append((e, p, rng.uniform(0, 6.28, 4), rng.integers(1, 4, 3), rng.uniform(.18, .55, 3), int(rng.integers(3, 7))))
    return o


def zboara(lic, f, total):
    """Licuricii: plutesc pe drumuri care se închid exact cât ține filmul și se aprind pe rând."""
    t = 2 * math.pi * f / total
    for e, p, z, k, a, b in lic:
        e.location = p + a * np.array([math.sin(k[0] * t + z[0]), math.sin(k[1] * t + z[1]), math.sin(k[2] * t + z[2])]); e.scale = (.25 + .95 * (.5 + .5 * math.sin(b * t + z[3])) ** 1.5,) * 3


def lumini(sc, c):
    """Luna din spate (albastru rece, dă marginea de lumină), veioza (portocaliu), o lumină mare și moale din față."""
    r = L.light(sc, c, "SUN", 4.0, (-1.6, 12.0, 6.4), (0, 0, 1.2), col=(.66, .76, 1.0), angle=.10)
    a = L.light(sc, c, "AREA", 500, (-3.4, -8.4, 8.2), (0, .2, 1.4), 4.4, (.98, .90, .94)); a.data.shape = "DISK"
    d = L.light(sc, c, "AREA", 74, (W.LAMPA[0] + .1, W.LAMPA[1] - .35, W.LAMPA[2] + .95), (W.LAMPA[0] + 1.6, W.LAMPA[1] - 1.0, 1.0), .7, (1.0, .52, .18)); d.data.shape = "DISK"; d.visible_glossy = False; return dict(luna=r, fata=a, lampa=d)


def liber(x, y): return abs(x) < 2.35 and -3.05 < y < 3.3 or (-3.4 < x < -2.0 and .6 < y < 2.6)


def construieste(sc):
    """Tot dealul, fără personaje. Întoarce ce se mișcă."""
    c = sc.collection; r = dict(cer=cer(sc), luna=luna(c), cifre=cifre(c), stele=stele(c), nori=nori(c)); deal(c, liber); r["licurici"] = licurici(c); W.pat(c); r["veioza"] = W.noptiera(c); W.jucarii(c); r["lum"] = lumini(sc, c)
    for o in list(c.objects):  # jucăriile de pe covor rămân acasă; pe tăbliță stau norii, luna și stelele pictate
        if o.name.split(".")[0] in ("turn", "inel", "varf", "cub", "cub_stea"): bpy.data.objects.remove(o)
    ms = L.mat("cearsaf", (.84, .86, .96), .78, 0, .10, .06); me = bpy.data.meshes.new("saltea"); me.materials.append(ms); r["saltea"] = L.obj(c, "saltea", me); me = bpy.data.meshes.new("pilota"); me.materials.append(W.mat_petice()); r["pilota"] = L.obj(c, "pilota", me)
    pa = L.mat("perna_alba", (.90, .89, .95), .75, 0, .15, .10); r["perne"] = []
    for s, bd in ((-1, (1.0, .56, .10)), (1, (.98, .36, .44))): r["perne"].append((perna(c, 1.86, 1.16, .52, pa, L.mat("bord" + str(s), bd, .5, .2)), s))
    r["pernute"] = [perna(c, 1.62, 1.12, .64, L.mat("perna_miere", (1.0, .52, .06), .72, 0, .15, .08), L.mat("bord_m", (.98, .30, .30), .5, .2)), perna(c, 1.05, .90, .62, L.mat("perna_menta", (.10, .66, .58), .72, 0, .15, .08), L.mat("bord_t", (.96, .90, .74), .5, .2))]; return r


def perna(c, *a):
    e = bpy.data.objects.new("perna", None); c.objects.link(e); e.rotation_mode = "ZYX"
    for q in W.perna(*a): o = L.obj(c, "perna_p", q); o.parent = e
    return e
