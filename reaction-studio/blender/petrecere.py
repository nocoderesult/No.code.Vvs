"""Petrecerea din grădină („Când se oprește muzica”): ringul din pătrate colorate care se aprind din interior, casetofonul uriaș cu
boxe care pulsează, role care se învârt și un buton roșu pe care stă cel mic, două oițe pe boxe, arcada de baloane, note muzicale,
iar în spate copaci, dealuri și nori. Ringul are fața de sus la z = 0, iarba e la −.16. Axa Y negativă vine spre cameră."""
from __future__ import annotations

import math

import numpy as np

import arena as A
import lume as L

try:
    import bpy
except ImportError:  # planul filmului se citește și fără Blender
    bpy = None

JOS = -.16
LAT, LUNG = 1.5, 1.8  # un pătrat, cu tot cu rostul dintre ele: lățimea și adâncimea (văzut din față, așa pare pătrat)
CUL = {"rosu": (.86, .020, .022), "albastru": (.004, .16, .82), "galben": (1.0, .58, .006), "verde": (.035, .52, .050), "mov": (.30, .055, .78), "portocaliu": (1.0, .215, .006), "turcoaz": (.008, .47, .50), "crem": (.93, .87, .74)}
# rândurile, din spate spre cameră; în fața lui Blup: albastru la stânga, galben la dreapta, iar pătratul cu buline e în fața celui galben
RANDURI = (1.6, -.2, -2.0, -3.8)  # al lui Blup (y = 0) iese cu .4 în fața lui: se vede pe ce culoare stă
COLOANE = (-2.25, -.75, .75, 2.25)
PATRATE = (("portocaliu", "verde", "mov", "rosu"), ("rosu", "albastru", "galben", "turcoaz"), ("verde", "mov", "buline", "portocaliu"), ("galben", "turcoaz", "rosu", "albastru"))
BULINE = ("rosu", "albastru", "verde", "portocaliu", "mov", "turcoaz")
CY, CF, CH, CL = 2.85, 2.375, 2.15, 3.90  # casetofonul: y, fața lui, înălțimea, lățimea
BUTON = (0.0, CY - .02, CH)  # butonul roșu, sus, la mijloc
BH = .23  # cât iese butonul din guler
BOXE = (-1.17, 1.17)
OITE = ((-1.36, CY, .45), (1.36, CY, .45))  # oițele de pe casetofon: x, y, mărimea


# ---------------------------------------------------------------- materiale
def _lucios(nume, emisie_din_obiect=True):
    """Plastic colorat care se aprinde din interior: culoarea și tăria vin de pe obiect („color”), mai tari la mijloc."""
    m = bpy.data.materials.new(nume); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .34; b.inputs["Coat Weight"].default_value = .30; b.inputs["Coat Roughness"].default_value = .12
    oi = N.new("ShaderNodeObjectInfo"); tc = N.new("ShaderNodeTexCoord"); ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; K.new(tc.outputs["Object"], ln.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = .10; mr.inputs["From Max"].default_value = 1.05; mr.inputs["To Min"].default_value = 1.18; mr.inputs["To Max"].default_value = .55; K.new(ln.outputs["Value"], mr.inputs["Value"])
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; K.new(mr.outputs[0], mu.inputs[0]); K.new(oi.outputs["Alpha"], mu.inputs[1]); K.new(mu.outputs[0], b.inputs["Emission Strength"]); m.cycles.emission_sampling = "NONE"; return m, oi.outputs["Color"], b


def mat_patrat():
    m, cul, b = _lucios("patrat"); K = m.node_tree.links; K.new(cul, b.inputs["Base Color"]); K.new(cul, b.inputs["Emission Color"]); return m


def locuri_buline(seed=4, n=17, r=.152):
    """Unde stau bulinele de pe pătratul special: [(x, y, raza, culoarea)], fără să se atingă."""
    g = np.random.default_rng(seed); o = []; k = 0
    while len(o) < n and k < 9000:
        k += 1; x, y = g.uniform(-.56, .56), g.uniform(-.70, .70); q = r * g.uniform(.72, 1.12)
        if all(math.hypot(x - a, y - c) > q + d + .055 for a, c, d, _ in o): o.append((x, y, q, BULINE[len(o) % 6]))
    return o


def mat_buline():
    """Pătratul crem cu buline de toate culorile (se vede din primul cadru: „la ce o fi bun?”)."""
    m, cul, b = _lucios("patrat_buline"); N, K = m.node_tree.nodes, m.node_tree.links; tc = N.new("ShaderNodeTexCoord"); mv = N.new("ShaderNodeVectorMath"); mv.operation = "MULTIPLY"; mv.inputs[1].default_value = (1, 1, 0); K.new(tc.outputs["Object"], mv.inputs[0]); c = cul
    for x, y, r, n in locuri_buline():
        d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (x, y, 0); K.new(mv.outputs[0], d.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = r + .008; mr.inputs["From Max"].default_value = r - .008; K.new(d.outputs["Value"], mr.inputs["Value"])
        q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; K.new(mr.outputs[0], q.inputs[0]); K.new(c, q.inputs[6]); q.inputs[7].default_value = (*CUL[n], 1); c = q.outputs[2]
    # cât se văd bulinele vine tot de pe obiect („pass_index”, în sutimi): în tăcere se sting și ele
    oi = N.new("ShaderNodeObjectInfo"); ip = N.new("ShaderNodeMath"); ip.operation = "DIVIDE"; ip.inputs[1].default_value = 100; ip.use_clamp = True; K.new(oi.outputs["Object Index"], ip.inputs[0]); q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; K.new(ip.outputs[0], q.inputs[0]); K.new(cul, q.inputs[6]); K.new(c, q.inputs[7]); c = q.outputs[2]
    K.new(c, b.inputs["Base Color"]); K.new(c, b.inputs["Emission Color"]); return m


def plastic(n, k=1.0): return L.mat(f"plastic_p_{n}_{k}", tuple(min(1, k * v) for v in CUL[n]), .30, .55, .06, .05)


# ---------------------------------------------------------------- ringul
def ring(c):
    """Rama crem și cele 16 pătrate; întoarce [(obiect, culoarea, x, y)]."""
    y0, y1 = RANDURI[-1] - LUNG / 2 - .12, RANDURI[0] + LUNG / 2 + .10; L.obj(c, "rama_ring", L.rbox(4 * LAT + .26, y1 - y0, .15, L.mat("crem_ring", (.86, .80, .68), .42, .35, .05, .05), .06, "rama_ring", 4), (0, (y0 + y1) / 2, -.085)); L.obj(c, "talpa_ring", L.rbox(4 * LAT + .10, y1 - y0 - .16, .12, plastic("mov", .55), .04, "talpa_ring"), (0, (y0 + y1) / 2, -.15))
    me, mb = L.rbox(LAT - .075, LUNG - .075, .07, mat_patrat(), .032, "patrat", 4), L.rbox(LAT - .075, LUNG - .075, .07, mat_buline(), .032, "patrat_b", 4); o = []
    for y, rand in zip(RANDURI, PATRATE):
        for x, n in zip(COLOANE, rand): q = L.obj(c, "patrat", mb if n == "buline" else me, (x, y, -.035)); q.color = (*CUL["crem" if n == "buline" else n], .3); q.pass_index = 100; o.append((q, n, x, y))
    return o


# ---------------------------------------------------------------- casetofonul
def _parte(e, c, n, me, loc=(0, 0, 0), rot=(0, 0, 0), sc=1.0): o = L.obj(c, n, me, loc, rot, sc); o.parent = e; return o


def casetofon(c):
    """Întoarce {corp, boxe: [membrane], role: [..], bare: [(obiect, i)], buton, antena}."""
    e = bpy.data.objects.new("casetofon", None); c.objects.link(e); e.location = (0, CY, 0); f = CF - CY; tu, cr, mo, ga, co, ne_ = plastic("turcoaz"), plastic("crem", .96), plastic("mov", .62), plastic("galben"), plastic("rosu", 1.0), L.mat("bezna_p", (.030, .012, .070), .5, .2); r = dict(corp=e, boxe=[], role=[], bare=[])
    _parte(e, c, "corp_c", L.rbox(CL, .95, CH, tu, .24, "corp_c", 7), (0, 0, CH / 2)); _parte(e, c, "fata_c", L.rbox(CL - .30, .10, CH - .30, cr, .16, "fata_c", 6), (0, f - .012, CH / 2))
    for x in BOXE:  # boxele: inel galben, inel coral, pâlnia care pulsează
        R = .74; q = (math.pi / 2, 0, 0); _parte(e, c, "inel_b", L.torus(R, .085, ga, "inel_b", 80, 18), (x, f - .075, .885), q); _parte(e, c, "gaura_b", A.strung([(0, 0), (R, 0), (R, .02), (0, .02)], ne_, "gaura_b", 60), (x, f - .055, .885), q)
        m = bpy.data.objects.new("membrana", None); c.objects.link(m); m.parent = e; m.location = (x, f - .06, .885)
        _parte(m, c, "palnie", A.strung([(.66, .035), (.62, .060), (.57, .058), (.54, .035), (.30, -.050), (.235, -.055)], mo, "palnie", 64), (0, 0, 0), q); _parte(m, c, "cupola", A.strung([(.25, -.060), (.245, -.010), (.21, .055), (.15, .098), (.075, .120), (0, .127)], co, "cupola", 48), (0, 0, 0), q); r["boxe"].append(m)
    # caseta: fereastra întunecată cu două role care se învârt
    _parte(e, c, "rama_k", L.rbox(1.62, .10, .56, mo, .10, "rama_k", 5), (0, f - .070, 1.80)); _parte(e, c, "geam_k", L.rbox(1.46, .06, .42, ne_, .08, "geam_k", 5), (0, f - .105, 1.80))
    for x in (-.40, .40):
        a = np.linspace(0, 2 * math.pi, 73)[:-1]; P = np.stack([(.150 + .030 * np.sign(np.cos(6 * a)) * np.abs(np.cos(6 * a)) ** .4) * g(a) for g in (np.cos, np.sin)], 1); o = _parte(e, c, "rola", A.placa("rola", [P], .05, plastic("galben"), .010, 1), (x, f - .150, 1.80)); r["role"].append(o); _parte(o, c, "ax", A.strung([(0, 0), (.055, 0), (.055, .03), (0, .03)], mo, "ax", 24), (0, -.025, 0), (math.pi / 2, 0, 0))
    _parte(e, c, "banda", L.tube([(-.40, f - .135, 1.625), (.40, f - .135, 1.625)], .012, plastic("portocaliu"), "banda", 8))
    # barele care sar pe ritm, de o parte și de alta a casetei
    nume = ("verde", "verde", "galben", "portocaliu", "rosu")
    for s in (-1, 1):
        for i in range(5):
            x = s * (.98 + .155 * i)
            if abs(x) > CL / 2 - .28: continue
            me = L.rbox(.105, .05, .44, plastic(nume[i]), .022, "bara", 3); V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); V[:, 2] += .22; me.vertices.foreach_set("co", V.ravel()); me.update(); r["bare"].append((_parte(e, c, "bara", me, (x, f - .075, 1.70)), i, s))
    # butonul roșu: guler galben, cupolă roșie care se afundă când sare cineva pe el
    _parte(e, c, "guler", A.strung([(0, 0), (.60, 0), (.60, .035), (.555, .075), (.50, .080), (.485, .060), (0, .055)], ga, "guler", 72), (0, BUTON[1] - CY, CH - .012)); t = np.linspace(0, math.pi / 2, 14); r["buton"] = _parte(e, c, "buton", A.strung([(.455, -.20), *[(.30 + .155 * math.cos(a), .07 + .155 * math.sin(a)) for a in t[:-1]], (.28, BH), (0, BH + .012)], plastic("rosu", 1.05), "buton", 72), (0, BUTON[1] - CY, CH))
    r["butoane"] = [_parte(e, c, "buton_mic", L.rbox(.17, .10, .085, plastic(n), .03, "buton_mic", 4), (x, f - .075, .30)) for x, n in ((-.24, "portocaliu"), (0.0, "verde"), (.24, "mov"))]
    # antena cu bilă, în dreapta
    ax = bpy.data.objects.new("antena", None); c.objects.link(ax); ax.parent = e; ax.location = (CL / 2 - .16, .24, CH - .06); _parte(ax, c, "tija", L.tube([(0, 0, 0), (0, 0, 1.30)], .024, plastic("crem"), "tija", 10)); _parte(ax, c, "bila_a", L.ball_mesh("bila_a", .092, plastic("portocaliu"), 24), (0, 0, 1.36)); r["antena"] = ax
    return r


# ---------------------------------------------------------------- arcada de baloane
def arcada(c, seed=8):
    """Arcadă de baloane în ciorchini, ca la petreceri; întoarce [(obiect, locul, raza, faza)]."""
    P = [(0, -1.09), (.055, -1.09), (.075, -1.05), (.03, -1.0)] + [(math.cos(t), math.sin(t) * (1.0 if math.sin(t) > 0 else 1.04)) for t in np.linspace(-1.50, math.pi / 2, 24)]
    me = [A.strung(P, L.mat(f"balon_p{i}", q, .22, .75, .14, .07), f"balon_p{i}", 40) for i, q in enumerate(((.010, .46, .50), (1.0, .56, .012), (.93, .165, .095), (.40, .17, .80), (.93, .87, .74), (.10, .66, .62)))]
    X, Y, Z0, R, H = 2.36, CY + .72, 2.55, 2.36, 2.12; a = np.linspace(math.pi, 0, 260); K = np.array([(-X, z) for z in np.linspace(JOS, Z0, 90)] + [(R * math.cos(q), Z0 + H * math.sin(q)) for q in a] + [(X, z) for z in np.linspace(Z0, JOS, 90)]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]
    g = np.random.default_rng(seed); o = []; n = 33; ult = -1
    for i in range(n):
        s = (i + .5) / n * d[-1]; x, z = np.interp(s, d, K[:, 0]), np.interp(s, d, K[:, 1]); u = np.array((np.interp(s + .05, d, K[:, 0]) - np.interp(s - .05, d, K[:, 0]), np.interp(s + .05, d, K[:, 1]) - np.interp(s - .05, d, K[:, 1]))); u /= np.linalg.norm(u); nv = np.array((-u[1], u[0])); f0 = g.uniform(0, 6.28)
        for j in range(4):  # patru baloane în jurul drumului, răsucite de la un ciorchine la altul
            b = f0 + j * math.pi / 2 + g.uniform(-.2, .2); r = g.uniform(.235, .345); k = .225; p = np.array((x + nv[0] * k * math.cos(b), Y + k * math.sin(b), z + nv[1] * k * math.cos(b))); q = int(g.integers(6)); q = (q + 1) % 6 if q == ult else q; ult = q; ax = np.array((nv[0] * math.cos(b), math.sin(b), nv[1] * math.cos(b)))
            e = L.obj(c, "balon_p", me[q], tuple(p), (0, 0, 0), (r, r, r * 1.08)); e.rotation_mode = "QUATERNION"; from_ = __import__("mathutils").Vector(tuple(ax)); e.rotation_quaternion = from_.to_track_quat("Z", "Y"); o.append((e, p, r, ax, s / d[-1]))
        for _ in range(2):  # baloane mici, printre cele mari
            b = g.uniform(0, 6.28); r = g.uniform(.105, .160); p = np.array((x + nv[0] * .50 * math.cos(b), Y - .10 - .32 * abs(math.sin(b)), z + nv[1] * .50 * math.cos(b))); ax = np.array((nv[0] * math.cos(b), -.6, nv[1] * math.cos(b))); ax /= np.linalg.norm(ax); e = L.obj(c, "balon_p", me[int(g.integers(6))], tuple(p), (0, 0, 0), (r, r, r * 1.08)); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = __import__("mathutils").Vector(tuple(ax)).to_track_quat("Z", "Y"); o.append((e, p, r, ax, s / d[-1]))
    return o


# ---------------------------------------------------------------- notele muzicale
def note(c, n=12):
    """Note muzicale 3D, colorate, care ies din spatele casetofonului; întoarce [(rădăcina, felul)]."""
    o = []; cul = ("mov", "portocaliu", "turcoaz", "rosu", "galben", "albastru")
    for i in range(n):
        m = plastic(cul[i % 6]); e = bpy.data.objects.new("nota", None); c.objects.link(e); cap = L.ball_mesh("cap_nota", .115, m, 24)
        def ov(x, z, e=e, cap=cap): return _parte(e, c, "cap_nota", cap, (x, 0, z), (0, -.38, 0), (1.18, .62, .86))
        if i % 3 != 2: ov(-.10, -.20); _parte(e, c, "coada_nota", L.tube([(.005, 0, -.18), (.005, 0, .27)], .026, m, "coada_nota", 10)); _parte(e, c, "steag_nota", L.tube([(.005, 0, .265), (.075, 0, .185), (.150, 0, .105), (.155, 0, .015)], .032, m, "steag_nota", 10))
        else: ov(-.23, -.22); ov(.15, -.16); _parte(e, c, "coada_nota", L.tube([(-.125, 0, -.20), (-.125, 0, .20)], .026, m, "coada_nota", 10)); _parte(e, c, "coada_nota", L.tube([(.255, 0, -.14), (.255, 0, .26)], .026, m, "coada_nota", 10)); _parte(e, c, "bara_nota", L.tube([(-.125, 0, .195), (.255, 0, .255)], .045, m, "bara_nota", 10))
        o.append(e)
    return o


# ---------------------------------------------------------------- grădina
def gradina(c, rng, dens=1.0):
    n = 64; V = [(r * math.cos(2 * math.pi * i / n), 20 + r * math.sin(2 * math.pi * i / n), 0) for r in (.01, 12, 40, 150) for i in range(n)]; L.obj(c, "sol", L.mesh("sol", V, [(a * n + i, (a + 1) * n + i, (a + 1) * n + (i + 1) % n, a * n + (i + 1) % n) for a in range(3) for i in range(n)], L.mat("sol", (.13, .38, .035), .9, 0)), (0, 0, JOS - .01))
    m, m2 = L.mat("frunze", (.20, .56, .035), .42, .15, vary=.42), L.mat("frunze2", (.36, .62, .05), .42, .15, vary=.40); tr = L.mat("scoarta", L.C["trunchi"], .8, 0); K = [L.leafy("coroana0", [(0, 0, 0, 1.45), (1.0, .2, -.35, 1.0), (-1.0, -.1, -.3, 1.05), (.1, -.5, .75, .95)], 3600, m, .24, 1), L.leafy("coroana1", [(0, 0, 0, 1.5), (.2, 0, 1.05, 1.1), (-.35, .2, -.75, 1.1)], 3600, m2, .24, 2)]; tk = L.tube([(0, 0, -3.4), (.05, .02, -2.2), (0, 0, -1.0), (0, 0, .2)], .24, tr, "trunchi", 14)
    for i, (x, y, s) in enumerate(((-3.6, 12.0, .95), (3.4, 13.0, 1.0), (-6.2, 14.5, 1.25), (6.4, 15.5, 1.3), (-1.4, 21, 1.25), (2.0, 24, 1.35), (-9.5, 19, 1.6), (9.5, 20, 1.6), (-4.6, 26, 1.6), (6.0, 28, 1.7))): L.obj(c, "copac", K[i % 2], (x, y, 2.6 * s + JOS), (0, 0, 2.1 * i), s); L.obj(c, "trunchi", tk, (x, y, 2.6 * s + JOS), (0, 0, 0), s)
    L.hills(c); L.clouds(c, ((-9.5, 58, 12.5, 4.2), (9.5, 60, 15.0, 4.6), (-1.5, 70, 21.0, 4.4), (21, 66, 11.0, 4.2), (-24, 66, 17, 4.8), (3.0, 64, 8.6, 3.2)))
    for x0 in (-6.4, 3.3): L.PIT = (999.0, 999.0); L.grass(c, rng, dens, ((x0, x0 + 3.1, -3.0, 9.0, .40),))
    for o in c.objects:
        if o.name.startswith("g.") or o.name == "g": o.location.z = JOS
    return L.light(bpy.context.scene, c, "SUN", 4.0, (-5, -7.5, 9.0), (0, 0, 0), col=(1, .93, .82))


def oite(c):
    """Două oițe din „Numără oile”, pe boxe: aceeași oaie în două poze (cuminte, cu ochii închiși de bucurie)."""
    v = A.LOCURI, A.FETE; A.LOCURI = tuple((x, y, k, CH) for x, y, k in OITE); A.FETE = ((1.0, .30, .02), (.42, .20, .90), (.95, .62, .10), (.12, .52, .60), (.95, .40, .25))
    try: return A.oite(c)
    finally: A.LOCURI, A.FETE = v


def construieste(sc, dens=1.0):
    c = sc.collection; rng = np.random.default_rng(17); L.sky(sc); r = dict(soare=gradina(c, rng, dens)); r["patrate"] = ring(c); r.update(casetofon(c)); r["arcada"] = arcada(c); r["note"] = note(c); r["oite"] = oite(c); return r
