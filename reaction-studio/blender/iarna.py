"""Parcul de iarnă („Nu lăsa turnul să cadă!”): zăpadă în soare cald, doi brazi cu ace și zăpadă pe crengi, care încadrează cerul,
căsuțe de lemn cu acoperișuri albe, om de zăpadă cu fular, sanie, gard, dealuri și munți. Personajele stau pe zăpadă, la z = 0, în
jurul originii; axa Y negativă vine spre cameră. Tot aici: fulgul mare, bulgării și norii de zăpadă care țâșnesc la o căzătură."""
from __future__ import annotations

import math

import numpy as np

import lume as L
import odaie as O
import piata as P
from livada import leaga, neted, strung

try:
    import bpy
except ImportError:  # planul filmului se citește și fără Blender
    bpy = None

F = np.float32
ALB = (.800, .815, .845)  # albedo-ul zăpezii: sub 0,8, altfel soarele o arde în alb curat și nu se mai văd urmele și umbrele


# ---------------------------------------------------------------- materiale
def zapada(nume="zapada_p", col=ALB, lum=.045, grunji=.35):
    """Zăpadă: albă-albăstruie, mată, cu grunji mărunți și puțină lumină proprie în umbră."""
    m = bpy.data.materials.get(nume)
    if m: return m
    m = L.mat(nume, col, .62, .0, .18, .16); N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.70, .84, 1.0, 1); b.inputs["Emission Strength"].default_value = lum
    if grunji:
        tc = N.new("ShaderNodeNewGeometry"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 9.0; no.inputs["Detail"].default_value = 3.0; K.new(tc.outputs["Position"], no.inputs["Vector"]); bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = grunji; bu.inputs["Distance"].default_value = .030; K.new(no.outputs[0], bu.inputs["Height"]); K.new(bu.outputs[0], b.inputs["Normal"])
    return m


def _pat(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- pământul
def inalt(x, y):
    """Înălțimea zăpezii: netedă unde se joacă ei, cu valuri moi în jur."""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(np.clip(np.abs(x) - 3.2, 0, None), np.clip(y - 3.0, 0, None) + np.clip(-3.6 - y, 0, None)); k = _pat(r / 2.6)
    v = .20 * np.sin(x * .83 + 1.1) * np.cos(y * .61 - .4) + .13 * np.sin(x * 1.7 - y * .9 + 2.0) + .07 * np.sin(x * 2.9 + y * 2.3)
    return k * (v + .20 + .020 * np.clip(y, 0, 30)) + (1 - k) * (.012 * np.sin(x * 2.1 + .7) * np.cos(y * 1.8))


def camp(c):
    nx, ny = 230, 250; X = np.sign(np.linspace(-1, 1, nx)) * np.abs(np.linspace(-1, 1, nx)) ** 1.35 * 26; Y = -7.5 + 44 * np.linspace(0, 1, ny) ** 1.55; XX, YY = np.meshgrid(X, Y, indexing="ij"); V = np.stack([XX, YY, inalt(XX, YY)], -1).reshape(-1, 3)
    L.obj(c, "sol", L.mesh("sol_z", V, [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], zapada()))
    L.obj(c, "sol", L.mesh("sol_d", [(-160, 34, .55), (160, 34, .55), (160, 170, .55), (-160, 170, .55)], [(0, 1, 2, 3)], zapada("zapada_dep", (.66, .74, .88), .06, 0)))  # doar în depărtare: un disc întreg acoperea tot parcul


def dealuri(c):
    m, m2 = zapada("zapada_dep", (.66, .74, .88), .06, 0), zapada("zapada_dep2", (.56, .68, .90), .08, 0)
    for x, y, r, h, mm in ((-20, 36, 19, 5.2, m), (19, 38, 21, 6.0, m), (-2, 50, 30, 6.4, m2), (-44, 52, 28, 9.0, m2), (44, 54, 28, 9.6, m2)): L.obj(c, "deal", L.ball_mesh("deal_z" + mm.name[-1], 1, mm, 64), (x, y, -.4), (0, 0, 0), (r, r * .5, h))


def munti(c, seed=5):
    """Lanț de munți: vârfuri albe, stâncă albastră dedesubt."""
    g = np.random.default_rng(seed); nx, ny = 330, 70; X = np.linspace(-95, 95, nx); Y = np.linspace(82, 122, ny); XX, YY = np.meshgrid(X, Y, indexing="ij"); Z = np.zeros_like(XX)
    for x0, y0, w, h in ((-52, 104, 26, 30), (-31, 100, 20, 24), (-13, 104, 21, 31), (6, 101, 17, 23), (23, 104, 23, 33), (43, 101, 21, 26), (64, 105, 26, 32), (-74, 104, 24, 25)):
        fi = np.arctan2(YY - y0, XX - x0); d = np.hypot((XX - x0) / w, (YY - y0) / (w * .8)) * (1 + .13 * np.sin(5 * fi + g.uniform(0, 6)) + .07 * np.sin(9 * fi + g.uniform(0, 6))); Z = np.maximum(Z, h * np.clip(1 - d, 0, 1) ** 1.12)
    Z += (np.abs(np.sin(XX * .55 + YY * .31)) + np.abs(np.sin(XX * .93 - YY * .52 + 1.3))) * .055 * Z; s = Z + 2.6 * np.sin(XX * .9 + .6 * np.sin(YY * .4)) + 1.5 * np.sin(XX * 2.1 + 1.0); A = _pat((s - 11.0) / 3.0)
    m = bpy.data.materials.new("munte"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .85; at = N.new("ShaderNodeAttribute"); at.attribute_name = "v"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(at.outputs["Fac"], mx.inputs[0]); mx.inputs[6].default_value = (.12, .24, .52, 1); mx.inputs[7].default_value = (.80, .84, .92, 1); K.new(mx.outputs[2], b.inputs["Base Color"]); K.new(mx.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .22
    L.obj(c, "munte", L.mesh("munte", np.stack([XX, YY, Z - 1.0], -1).reshape(-1, 3), [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], m, A.ravel()))


# ---------------------------------------------------------------- brazii
def brad_neted(nume, S=5, seed=0, n=84):
    """Brad de jucărie, înalt de 1: fuste cu poale în valuri și zăpadă groasă pe fiecare."""
    if nume in bpy.data.meshes: return bpy.data.meshes[nume]
    g = np.random.default_rng(seed); a = np.linspace(0, 2 * math.pi, n, endpoint=False); Pa = []; fata = lambda k: [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
    for i in range(S):
        u = i / S; R = .335 * (1 - u) ** .92 + .045; zs = .12 + .80 * u + .30 * (1 - u) ** .8 * .92; H_ = .30 * (1 - u) ** .7 + .085; k = 11 - i; f0 = g.uniform(0, 6.28); lob = .5 + .5 * np.cos(k * a + f0); T = np.linspace(0, 1, 13); rows = []
        for t in T: rows.append(np.stack([R * (t ** .88) * (1 + (.09 * lob - .03) * t ** 3) * np.cos(a), R * (t ** .88) * (1 + (.09 * lob - .03) * t ** 3) * np.sin(a), np.clip(zs - H_ * t ** 1.12 - .10 * H_ * lob * t ** 3, .03, 9)], 1))
        q = rows[-1]; rows += [q * (.93, .93, 1) + (0, 0, .012), q * (.45, .45, 1) + (0, 0, .30 * H_)]; Pa.append((np.vstack(rows), [w[::-1] for w in fata(len(rows))], 0))
        cap = .60 + .15 * np.cos(k * a + f0 + .5) + .07 * np.sin(3 * a + g.uniform(0, 6)); rows = []; gr = .030 * (1 - .35 * u)  # zăpada de pe fustă
        for t in np.linspace(0, 1, 11):
            tt = t * cap; e = gr * np.sqrt(np.clip(1 - t ** 5, 0, 1)); r = R * (tt ** .88) * (1 + (.09 * lob - .03) * tt ** 3); rows.append(np.stack([(r + .75 * e) * np.cos(a), (r + .75 * e) * np.sin(a), zs - H_ * tt ** 1.12 - .10 * H_ * lob * tt ** 3 + .85 * e], 1))
        rows[0] = np.stack([.001 * np.cos(a), .001 * np.sin(a), np.full(n, zs + gr * 1.05)], 1); Pa.append((np.vstack(rows), [w[::-1] for w in fata(len(rows))], 1))
    v, f = strung([(.045, 0), (.040, .16)], 16); Pa.append((v, f, 2)); return leaga(nume, Pa, [L.mat("ace_brad", (.020, .20, .085), .7, .05, .05, .05, vary=.0), zapada("zapada_b", (.76, .81, .89), .06, 0), L.mat("scoarta_brad", (.20, .085, .032), .8, 0)])


_VIU = {}


def brad_viu(c, x, y, s, rz):
    """Brad cu ace adevărate (ca în filmele de Crăciun, fără ghiveci și globuri), cu perne de zăpadă pe crengi."""
    if not _VIU or "umbra_brad" not in bpy.data.objects:
        v0 = set(bpy.data.objects); e = O.brad(c); parti = [o for o in bpy.data.objects if o not in v0 and o is not e]; zap = zapada("zapada_b", (.76, .81, .89), .06, 0); g = np.random.default_rng(3); pe = []
        for o in list(parti):
            if o.data.name.startswith("ghiveci"): parti.remove(o); bpy.data.objects.remove(o); continue
            if not o.data.name.startswith("cetina") or g.uniform() > .36: continue  # nu pe fiecare creangă: altfel bradul pare făcut din vată
            i = int(o.data.name[6]); nm = f"perna_z{i}_{int(g.integers(2))}"; me = bpy.data.meshes.get(nm)
            if me is None:
                q = np.random.default_rng(i * 7 + int(nm[-1])); lg = [1.80, 1.45, 1.12, .82, .55, .34][i]; t = np.linspace(.42, .97, max(4, int(lg * 7))); me = L.cloud(nm, [(lg * u, .10 * lg ** .5 * math.sin(9 * u + i) * (1 - u) + q.uniform(-.02, .02), .055 - .10 * u ** 1.5 * lg + .13 * u ** 4 * lg, (.056 - .026 * u) * lg ** .30 * q.uniform(.75, 1.25)) for u in t], zap, .022)
            z = L.obj(c, "crg_z", me, tuple(o.location), tuple(o.rotation_euler), tuple(o.scale)); z.rotation_mode = "ZYX"; z.parent = e; pe.append(z)
        _VIU.clear(); _VIU["e"], _VIU["parti"] = e, parti + pe
    else:
        e = bpy.data.objects.new("brad", None); c.objects.link(e)
        for o in _VIU["parti"]: q = o.copy(); c.objects.link(q); q.parent = e
    e.location = (x, y, float(inalt(x, y)) - .25 * s); e.rotation_euler = (0, 0, rz); e.scale = (s,) * 3; return e


def brazi(c):
    """Doi brazi mari, în față, și rânduri de brazi de jucărie în spate."""
    brad_viu(c, -5.05, 4.5, 1.55, .4); brad_viu(c, 5.25, 5.6, 1.75, 2.1); g = np.random.default_rng(8)
    for x, y, s, k in ((-5.9, 9.4, 4.6, 0), (6.2, 10.5, 5.0, 1), (-1.35, 16.5, 4.0, 2), (1.65, 13.5, 3.5, 0), (-9.5, 16, 5.8, 1), (10, 18, 6.2, 2), (.4, 24, 4.4, 1), (-6.4, 23, 5.4, 0), (6.8, 25, 5.6, 2), (-1.9, 27, 4.8, 2), (3.9, 30, 5.0, 1), (-13, 28, 7.0, 0), (14, 29, 7.0, 1), (-10, 33, 6, 2), (10, 35, 6, 0), (-4, 36, 5.2, 1), (1.4, 38, 5.2, 0)): L.obj(c, "brad_n", brad_neted(f"brad_n{k}", 5, k), (x, y, float(inalt(x, y)) - .10 if y < 35 else .5), (0, 0, g.uniform(0, 6.28)), (s * .92, s * .92, s))
    for i, (x, y, s) in enumerate(((-7.4, -7.3, 6.2), (-5.2, -7.4, 5.0), (-3.2, -7.6, 5.4))): L.obj(c, "brad_u", brad_neted("brad_n0", 5, 0), (x, y, 0), (0, 0, i), (s * .9, s * .9, s))  # nu se văd: umbrele lor cad în față, pe zăpadă


# ---------------------------------------------------------------- casele
def casa(c, x, y, rz, wall, roof, s):
    """Căsuță din „lume”, cu zăpadă groasă pe acoperiș, pe horn și lumină caldă în geamuri."""
    v0 = set(bpy.data.objects); L.house(c, x, y, rz, wall, roof, s); e = next(o for o in bpy.data.objects if o not in v0 and o.type == "EMPTY"); e.location.z = float(inalt(x, y)) - .1; zap = zapada("zapada_b", (.76, .81, .89), .06, 0)
    nu, nv = 60, 64; U = np.linspace(-1, 1, nu); W = np.linspace(-1, 1, nv); V = []
    for u in U:
        for w in W:
            poala = 1.0 + .035 * math.sin(7.3 * u + 2 * np.sign(w)) + .025 * math.sin(17 * u + 1.0 + w); yy = w * 2.86 * poala; zz = 3.34 + (1 - abs(w) * poala) * 2.66; xx = u * (3.28 - .18 * (1 - abs(w))); g = .40 * (1 - abs(u) ** 14) ** .5 * (1 - abs(w) ** 14) ** .5; V.append((xx, yy * (1 + .02 * g), zz + g + .10 * math.exp(-(w / .12) ** 2) - .05 + .05 * math.sin(3.1 * u + 1.7 * w)))
    o = L.obj(c, "acop_z", L.mesh(f"acop_z{x:.0f}", V, [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)], zap)); o.parent = e; so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .22; so.offset = -1
    o = L.obj(c, "horn_z", L.cloud("horn_z", [(-.14, 0, 0, .24), (.16, .05, .02, .22), (0, -.12, .06, .20)], zap, .05), (1.5, .6, 6.16)); o.parent = e; g = bpy.data.materials.get("geam"); b = g.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (1.0, .66, .22, 1); b.inputs["Emission Color"].default_value = (1.0, .60, .16, 1); b.inputs["Emission Strength"].default_value = .75
    for wx in (-1.5, 1.5): o = L.obj(c, "pervaz_z", L.cloud("pervaz_z", [(t, 0, 0, .13) for t in np.linspace(-.5, .5, 7)], zap, .05), (wx, -2.20, 1.58)); o.parent = e
    return e


# ---------------------------------------------------------------- omul de zăpadă, sania, gardul
def om(c, x, y, rz, s=1.0):
    """Om de zăpadă: căciulă turcoaz cu moț, fular portocaliu, nas de morcov."""
    e = bpy.data.objects.new("om", None); c.objects.link(e); e.location = (x, y, float(inalt(x, y)) - .06); e.rotation_euler = (0, 0, rz); e.scale = (s,) * 3; z = zapada("zapada_om", (.78, .82, .89), .05, .25); car = L.mat("carbune", (.012, .012, .016), .5, .2); po = L.mat("fular", (1.0, .30, .03), .8, 0, .1, .04); tu = L.mat("caciula_t", (.012, .40, .44), .8, 0, .1, .04)

    def pune(me, loc, rot=(0, 0, 0), k=1.0): o = L.obj(c, "om_p", me, loc, rot, k); o.parent = e; return o
    for r, h in ((.72, .58), (.53, 1.45), (.40, 2.13)): pune(L.ball_mesh(f"om{r}", r, z, 48), (0, 0, h))
    for sx in (-1, 1): pune(L.ball_mesh("ochi_om", .052, car, 20), (sx * .135, -.372, 2.22)); br = L.tube([(sx * .45, 0, 1.55), (sx * .82, -.06, 1.78), (sx * 1.12, -.10, 1.98)], .035, L.mat("scoarta", L.C["trunchi"], .8, 0), f"brat_om{sx}", 8); pune(br, (0, 0, 0)); pune(L.ball_mesh("manusa", .13, po, 24), (sx * 1.16, -.10, 2.02), (0, 0, 0), (1, .8, 1.15))
    v, f = strung(neted([(.0, .0), (.075, .012), (.062, .10), (.036, .24), (.0, .33)], 5), 20); mc = L.mesh("morcov", v, f, L.mat("morcov", (1.0, .26, .010), .5, .2)); pune(mc, (0, -.36, 2.10), (math.radians(94), 0, 0))
    for i in range(6): t = math.radians(-58 + 23.2 * i); pune(L.ball_mesh("zambet_om", .026, car, 14), (.20 * math.sin(t), -.355 + .02 * abs(math.sin(t)), 2.075 - .135 * math.cos(t)))
    for h in (1.30, 1.55, 1.74): pune(L.ball_mesh("nasture_om", .045, car, 16), (0, -.53 + .12 * abs(h - 1.45), h))
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False); pune(L.tube([(.37 * math.cos(q), .37 * math.sin(q), 1.86 + .03 * math.sin(q)) for q in a], .10, po, "fular", 14, True), (0, 0, 0)); pune(L.rbox(.19, .07, .62, po, .03), (.22, -.44, 1.56), (.10, .16, 0))
    v, f = strung(neted([(.42, .0), (.445, .05), (.44, .11), (.40, .13), (.385, .24), (.30, .40), (.14, .50), (.0, .52)], 6), 48); pune(L.mesh("caciula_om", v, f, tu), (0, .02, 2.34), (-.10, .10, 0)); pune(L.ball_mesh("mot_om", .12, zapada("zapada_b"), 24), (.055, .08, 2.90)); return e


def sanie(c, x, y, rz, s=1.0):
    """Sanie de lemn cu tălpi roșii și șnur."""
    e = bpy.data.objects.new("sanie", None); c.objects.link(e); e.location = (x, y, float(inalt(x, y)) + .02); e.rotation_euler = (0, 0, rz); e.scale = (s,) * 3; le = P.lemn(bpy, "lemn_sanie", (.62, .34, .12), (.88, .58, .27)); ro = L.mat("talpa", (.78, .035, .030), .35, .6)

    def pune(me, loc=(0, 0, 0), rot=(0, 0, 0)): o = L.obj(c, "sanie_p", me, loc, rot); o.parent = e
    for sy in (-1, 1): pune(L.tube(neted([(-.85, sy * .30, .06), (-.3, sy * .30, .04), (.4, sy * .30, .04), (.86, sy * .30, .10), (1.08, sy * .30, .34), (.98, sy * .30, .56), (.80, sy * .30, .52)], 7), .045, ro, f"talpa{sy}", 12)); [pune(L.rbox(.07, .07, .34, le, .02), (q, sy * .30, .22)) for q in (-.55, .10, .65)]
    for i in range(4): pune(L.rbox(1.62, .155, .055, le, .02), (-.02, -.27 + .18 * i, .42))
    pune(L.cloud("sanie_z", [(-.45, 0, 0, .20), (-.15, .06, .02, .22), (.18, -.04, 0, .19)], zapada("zapada_b"), .045), (0, 0, .47), (0, 0, 0)); return e


def gard(c, y=7.0):
    """Gard de lemn cu pălărioare de zăpadă."""
    le = P.lemn(bpy, "lemn_gard", (.46, .22, .075), (.70, .40, .15)); z = zapada("zapada_b"); st = L.rbox(.24, .10, 1.25, le, .04); cap = L.ball_mesh("cap_gard", 1, z, 20); rail = L.rbox(1.62, .07, .14, le, .03); rz = L.cloud("rail_z", [(t, 0, 0, .075) for t in np.linspace(-.72, .72, 16)], z, .035); g = np.random.default_rng(2)
    for i in range(-8, 9):
        x = i * 1.6 + .5; h = float(inalt(x, y)); L.obj(c, "gard", st, (x, y, h + .52), (g.uniform(-.03, .03), g.uniform(-.05, .05), 0)); L.obj(c, "gard", cap, (x, y, h + 1.17), (0, 0, g.uniform(0, 6)), (.19, .13, .11 * g.uniform(.8, 1.3)))
        for q in (.36, .82): zz = .5 * (h + float(inalt(x + 1.6, y))) + q; L.obj(c, "gard", rail, (x + .8, y + .02, zz)); L.obj(c, "gard", rz, (x + .8, y + .02, zz + .085))


# ---------------------------------------------------------------- lucruri care se mișcă
def fulg(c, R=.30):
    """Fulgul mare, cu șase brațe și crenguțe: alb, cu margine albastră în spate, ca să se vadă și pe cer, și pe munții albi."""
    m = L.mat("fulg_mare", (.93, .97, 1.0), .25, .8, .1, .05); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.86, .95, 1.0, 1); b.inputs["Emission Strength"].default_value = .75
    m2 = L.mat("fulg_margine", (.010, .20, .86), .35, .5, .0, .05); b = m2.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.010, .22, .92, 1); b.inputs["Emission Strength"].default_value = .35; e = bpy.data.objects.new("fulg", None); c.objects.link(e); q_ = R / .30
    for mt, plus, y, nm in ((m, 0.0, 0.0, "a"), (m2, .024 * q_, .030 * q_, "m")):
        for i in range(6):
            a = math.pi / 3 * i + math.pi / 2; d = np.array((math.cos(a), 0, math.sin(a))); n = np.array((-math.sin(a), 0, math.cos(a))); o = [L.tube([d * 0.0, d * R * .5, d * R], .030 * q_ + plus, mt, f"fulg_{nm}{i}", 10)]
            for t, l in ((.42, .30), (.70, .22)): o += [L.tube([d * R * t, d * R * t + (d * .62 + n * s * .78) * R * l], .024 * q_ + plus, mt, f"fulg_{nm}r{i}", 8) for s in (-1, 1)]
            for v in ([d * R] + [d * R * t + (d * .62 + n * s * .78) * R * l for t, l in ((.42, .30), (.70, .22)) for s in (-1, 1)]): q = L.obj(c, "fulg_v", L.ball_mesh(f"fulg_v{nm}", (.028 * q_ + plus), mt, 12), tuple(v + np.array((0, y, 0)))); q.parent = e
            for me in o: q = L.obj(c, "fulg_p", me, (0, y, 0)); q.parent = e
        q = L.obj(c, "fulg_p", L.ball_mesh(f"fulg_m{nm}", .055 * q_ + plus, mt, 16), (0, y, 0)); q.parent = e
    return e


def sclipici(c, n=34, seed=11):
    """Steluțe de lumină pe zăpadă, care sclipesc pe rând."""
    m = O.lumina_proprie("sclipici", (1.0, .97, .86), 2.6); a = np.linspace(0, 2 * math.pi, 8, endpoint=False) + math.pi / 2; r = np.where(np.arange(8) % 2 == 0, 1.0, .13); V = [(0, 0, 0)] + [(q * math.cos(w), 0, q * math.sin(w)) for q, w in zip(r, a)]; me = L.mesh("steluta", V, [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)], m, smooth=False); g = np.random.default_rng(seed); o = []
    while len(o) < n:
        x, y = g.uniform(-4.2, 4.2), g.uniform(-3.8, 8)
        if abs(x) < 1.4 and abs(y) < 1.4: continue
        q = L.obj(c, "steluta", me, (x, y, float(inalt(x, y)) + .05)); q.visible_shadow = False; o.append((q, g.uniform(0, 1), g.uniform(.055, .12) * (1 + .06 * y), int(g.integers(3, 6))))
    return o


def sclipeste(O_, t, total):
    for q, f, s, k in O_: u = max(0.0, math.sin(2 * math.pi * (k * t / total + f))) ** 7; q.scale = (max(s * u, 1e-4),) * 3; q.rotation_euler = (0, .5 * math.sin(2 * math.pi * (t / total + f)), 0)


CURCUBEU = ((.90, .02, .03), (1.0, .26, .01), (1.0, .72, .02), (.08, .72, .10), (.02, .28, .92), (.42, .10, .92))  # de afară înăuntru


def curcubeu(c, y=72.0, z0=-1.0, R=31.0, lat=5.4):
    """Curcubeul de pe cer, străveziu. „REV” (0…1) = cât s-a desenat, de la stânga la dreapta; „PUT” = cât de tare se vede."""
    nu, nv = 150, 30; A = np.linspace(math.pi * .985, math.pi * .015, nu); W = np.linspace(0, 1, nv); V = [((R - lat * w) * math.cos(a), y, z0 + (R - lat * w) * math.sin(a)) for a in A for w in W]; me = L.mesh("curcubeu", V, [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)], None)
    for n, v in (("arc_l", np.repeat(np.linspace(0, 1, nu), nv)), ("arc_w", np.tile(W, nu))): at = me.attributes.new(n, "FLOAT", "POINT"); at.data.foreach_set("value", v.astype(F))
    m = bpy.data.materials.new("curcubeu"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); aw, al = N.new("ShaderNodeAttribute"), N.new("ShaderNodeAttribute"); aw.attribute_name, al.attribute_name = "arc_w", "arc_l"; ra = N.new("ShaderNodeValToRGB"); e = ra.color_ramp.elements; n = len(CURCUBEU)
    while len(e) < n: e.new(.5)
    for i, col in enumerate(CURCUBEU): e[i].position = (i + .5) / n; e[i].color = (*col, 1)
    K.new(aw.outputs["Fac"], ra.inputs[0]); em = N.new("ShaderNodeEmission"); em.inputs[1].default_value = 1.05; K.new(ra.outputs[0], em.inputs[0]); tr_ = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")

    def m_(op, *a):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, x in enumerate(a):
            if hasattr(x, "node"): K.new(x, q.inputs[i])
            else: q.inputs[i].default_value = x
        return q.outputs[0]

    def lin(x, a, b): q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Min"].default_value = a; q.inputs["From Max"].default_value = b; K.new(x, q.inputs["Value"]); return q.outputs[0]
    rev, put = N.new("ShaderNodeValue"), N.new("ShaderNodeValue"); rev.name, put.name = "REV", "PUT"; w = aw.outputs["Fac"]; marg = m_("MULTIPLY", lin(w, 0.0, .13), lin(w, 1.0, .87)); des = lin(m_("SUBTRACT", m_("MULTIPLY", rev.outputs[0], 1.12), al.outputs["Fac"]), 0.0, .10); K.new(m_("MULTIPLY", m_("MULTIPLY", marg, des), m_("MULTIPLY", put.outputs[0], .74)), mx.inputs[0]); K.new(tr_.outputs[0], mx.inputs[1]); K.new(em.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], N["Material Output"].inputs[0])
    me.materials.append(m); o = L.obj(c, "curcubeu", me); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; o.hide_render = True; return o, rev.outputs[0], put.outputs[0]


def cer_cald(sc, k=.42):
    """Cerul se vede la fel, dar luminează mai puțin: soarele rămâne cald pe zăpadă, iar umbrele albastre se văd."""
    N, K = sc.world.node_tree.nodes, sc.world.node_tree.links; bg = N["Background"]; s = bg.inputs[1].default_value; lp = N.new("ShaderNodeLightPath"); mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = s * k; mr.inputs["To Max"].default_value = s; K.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"]); K.new(mr.outputs[0], bg.inputs[1])


def natura(c, dens=1.0):
    camp(c); dealuri(c); munti(c); L.clouds(c, ((-15, 112, 30, 6.4), (15, 116, 38, 7.6), (-3, 120, 47, 7.2), (31, 118, 28, 6.0), (-36, 118, 40, 7.6)))
    return L.light(bpy.context.scene, c, "SUN", 6.4, (-7.5, -4.6, 6.4), (0, 0, 0), col=(1, .86, .64))


def construieste(sc, dens=1.0):
    c = sc.collection; L.sky(sc, .85); cer_cald(sc); r = dict(soare=natura(c, dens)); brazi(c); casa(c, -3.35, 13.0, .46, "crem", "coral", .66); casa(c, 4.0, 15.5, -.50, "alb", "albastru", .74); r["om"] = om(c, 2.55, 2.35, -.32, .88); r["sanie"] = sanie(c, -2.45, 2.35, .34, .95); gard(c); r["sclipici"] = sclipici(c); r["fulg"] = fulg(c); r["curcubeu"] = curcubeu(c); return r


def camera_goala(): return dict(x=0.0)
