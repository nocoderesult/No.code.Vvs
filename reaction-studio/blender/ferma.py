"""Ferma („Pisica face MUUU?!”): șura roșie cu alb și cu podul plin de fân, silozul, moara de vânt, gardul de lemn, balotul pe care stă pisica,
căpița în care se ascunde câinele, bidonul de lapte, floarea-soarelui (fără față), baloturi pe câmp, copaci, dealuri și fluturi.
Personajele stau pe iarbă, la z = 0. Axa Y negativă vine spre cameră. Totul e construit din cod."""
from __future__ import annotations

import math

import numpy as np

import livada as V
import lume as L
import piata as P

try:
    import bpy
except ImportError:  # planul filmului se citește și fără Blender
    bpy = None

F = np.float32
BALOT, CAPITA, GARD = (1.74, -.30, .50), (-1.80, -.28, .86), 1.42  # (x, y, înălțimea) la cele două; gardul, pe y
PAIE = (.93, .58, .115)
ROSU, ALB, TIGLA = (.60, .018, .020), (.93, .90, .84), (.115, .19, .36)


# ---------------------------------------------------------------- materiale
def scanduri(nume, col, lat=.42, dung=.62, rough=.62):
    """Scânduri verticale late de „lat”: dungă închisă între ele, fiecare puțin altfel la culoare."""
    m = bpy.data.materials.get(nume)
    if m: return m
    m = bpy.data.materials.new(nume); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = .12

    def M(op, *a):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, x in enumerate(a):
            if hasattr(x, "links") or hasattr(x, "node"): K.new(x, q.inputs[i])
            else: q.inputs[i].default_value = x
        return q.outputs[0]
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Object"], sp.inputs[0]); u = M("DIVIDE", M("ADD", sp.outputs[0], M("MULTIPLY", sp.outputs[1], 1.0)), lat); fr = M("FRACT", u); i = M("FLOOR", u)
    wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"; K.new(i, wn.inputs["W"]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 3.2; no.inputs["Detail"].default_value = 3; mp = N.new("ShaderNodeVectorMath"); mp.operation = "MULTIPLY"; mp.inputs[1].default_value = (3.0, 3.0, .35); K.new(tc.outputs["Object"], mp.inputs[0]); K.new(mp.outputs[0], no.inputs["Vector"])
    marg = M("SUBTRACT", .5, M("ABSOLUTE", M("SUBTRACT", fr, .5))); sm = N.new("ShaderNodeMapRange"); sm.interpolation_type = "SMOOTHSTEP"; sm.inputs["From Min"].default_value = .02; sm.inputs["From Max"].default_value = .075; sm.inputs["To Min"].default_value = 1 - dung; K.new(marg, sm.inputs["Value"])
    v = M("MULTIPLY", sm.outputs[0], M("ADD", .84, M("ADD", M("MULTIPLY", wn.outputs["Value"], .20), M("MULTIPLY", no.outputs["Fac"], .14)))); hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Color"].default_value = (*col, 1); K.new(v, hs.inputs["Value"]); K.new(hs.outputs[0], p.inputs["Base Color"]); return m


def tigla(nume, col, rand=.34):
    """Rânduri de șindrilă, văzute de departe: dungi pe panta acoperișului (axa X a plăcii)."""
    m = bpy.data.materials.get(nume)
    if m: return m
    m = scanduri(nume, col, rand, .45, .55); return m


def paie_mat(): return L.mat("paie_f", PAIE, .62, .05, .12, .03, vary=.34)


# ---------------------------------------------------------------- paie
def fir(rng, c, d, lung, lat, cad=.10, n=3):
    """Un pai: panglică subțire, curbată, din punctul c pe direcția d."""
    d = np.asarray(d, float); d /= np.linalg.norm(d) + 1e-9; s = np.cross(d, rng.normal(size=3)); s /= np.linalg.norm(s) + 1e-9; o = []
    for i in range(n): t = i / (n - 1) - .5; q = np.asarray(c, float) + d * lung * t + np.array((0, 0, -cad * lung * 4 * t * t)); w = lat * (1 - .45 * abs(2 * t)); o += [q - s * w, q + s * w]
    return o, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]


def snop(nume, fire, m):
    """Toate firele într-o plasă, fiecare cu nuanța lui."""
    X, Fc, A = [], [], []
    for (v, f), a in fire: k = len(X); X += list(v); Fc += [tuple(i + k for i in q) for q in f]; A += [a] * len(v)
    return L.mesh(nume, X, Fc, m, A)


def capita(c, rng, x, y, H, R=.98, n=3600):
    """Căpița de fân: o movilă moale, cu paiele care cad în jurul ei. Vârful e desfăcut: de acolo iese câinele."""
    m = paie_mat(); th = np.linspace(0, 2 * math.pi, 44, endpoint=False); u = np.linspace(0, 1, 16); prof = np.stack([R * (1 - .30 * u ** 1.5) * np.sqrt(np.clip(1 - (u * .93) ** 2.6, 0, 1)), H * u], 1); prof = np.vstack([prof, (0, H * .97)])
    W = []; r_ = 1 + .05 * np.sin(3 * th + 1) + .035 * np.sin(5 * th + 2.2)
    for a, z in prof: W.append(np.stack([a * r_ * np.cos(th), a * r_ * np.sin(th), np.full(44, z)], 1))
    k = len(prof); mov = L.mesh("movila", np.vstack(W), [(i * 44 + j, i * 44 + (j + 1) % 44, (i + 1) * 44 + (j + 1) % 44, (i + 1) * 44 + j) for i in range(k - 1) for j in range(44)], L.mat("paie_umbra", (.62, .33, .055), .9, 0)); e = L.obj(c, "capita", mov, (x, y, 0)); fire = []
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi); q = rng.uniform(0, 1) ** .8; i = min(int(q * 15), 14); g = q * 15 - i; p = prof[i] * (1 - g) + prof[i + 1] * g; t = prof[i + 1] - prof[i]; f = 1 + .05 * math.sin(3 * a + 1) + .035 * math.sin(5 * a + 2.2); o = np.array((p[0] * f * math.cos(a), p[0] * f * math.sin(a), p[1])); nr = np.array((math.cos(a), math.sin(a), .35)); jos = -np.array((t[0] * math.cos(a), t[0] * math.sin(a), t[1])); jos /= np.linalg.norm(jos) + 1e-9; tg = np.array((-math.sin(a), math.cos(a), 0))
        d = jos * rng.uniform(.3, 1.0) + tg * rng.normal(0, .75) + nr * rng.uniform(-.05, .30); fire.append((fir(rng, o + nr * rng.uniform(.0, .055), d, rng.uniform(.18, .44), rng.uniform(.007, .013), .12), rng.uniform(0, .6)))
    f = L.obj(c, "capita", snop("capita_fire", fire, m), (0, 0, 0)); f.parent = e; return e


def balot(c, rng, x, y, H, lx=1.62, ly=1.02, rz=.05, n=2300):
    """Balot de paie, legat cu două sfori roșii."""
    m = paie_mat(); e = bpy.data.objects.new("balot", None); c.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, rz); o = L.obj(c, "balot_p", L.rbox(lx, ly, H, L.mat("paie_umbra", (.62, .33, .055), .9, 0), .07, "balot", 4), (0, 0, H / 2)); o.parent = e; fire = []
    for _ in range(n):
        s = rng.uniform(); u, v = rng.uniform(-.5, .5, 2)
        if s < .46: q, nr, ax = (u * lx, v * ly, H), (0, 0, 1), ((1, 0, 0), (0, 1, 0))
        elif s < .80: q, nr, ax = (u * lx, -ly / 2, (v + .5) * H), (0, -1, 0), ((1, 0, 0), (0, 0, 1))
        else: g = 1 if s < .9 else -1; q, nr, ax = (g * lx / 2, u * ly, (v + .5) * H), (g, 0, 0), ((0, 1, 0), (0, 0, 1))
        a = rng.normal(0, .42); d = np.array(ax[0]) * math.cos(a) + np.array(ax[1]) * math.sin(a) + np.array(nr) * rng.uniform(-.02, .16); fire.append((fir(rng, np.array(q) + np.array(nr) * rng.uniform(.004, .035), d, rng.uniform(.14, .36), rng.uniform(.006, .012), .04), rng.uniform(0, .6)))
    f = L.obj(c, "balot_p", snop("balot_fire", fire, m)); f.parent = e; sf = L.mat("sfoara_b", (.80, .05, .04), .6, .1)
    for s in (-.27, .27):
        a, b, z0, z1, r = s * lx, ly / 2 + .035, -.02, H + .035, .05; pct = [(a, -b, z0), (a, -b, z1 - r), (a, -b + r * .3, z1 - r * .3), (a, -b + r, z1), (a, b - r, z1), (a, b, z1 - r), (a, b, z0)]; o = L.obj(c, "balot_p", L.tube(pct, .017, sf, "sfoara_b", 8)); o.parent = e
    return e


def balot_rotund(c, x, y, rz, s=1.0):
    me = bpy.data.meshes.get("balot_r")
    if me is None:
        prof = [(0, -.60)] + [(r, -.60 - .022 * (i % 2)) for i, r in enumerate(np.linspace(.10, .74, 9))] + [(.80, -.55), (.82, -.30), (.81, 0), (.82, .30), (.80, .55)] + [(r, .60 + .022 * (i % 2)) for i, r in enumerate(np.linspace(.74, .10, 9))] + [(0, .60)]; v, f = V.strung(prof, 48); me = L.mesh("balot_r", v, f, L.mat("paie_r", (.86, .52, .11), .85, 0, vary=.10), np.random.default_rng(4).uniform(0, .6, len(v)))
    return L.obj(c, "balot_r", me, (x, y, .81 * s), (math.radians(90), 0, rz), s)


# ---------------------------------------------------------------- clădiri
def sura(c, x, y, rz, s=1.0):
    """Șura: frontonul în două pante, uși mari cu X, podul cu fân, giruetă. (morișca de vânt, foile ușii)"""
    e = bpy.data.objects.new("sura", None); c.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, rz); e.scale = (s,) * 3; W, D, Q = 3.5, 9.0, ((3.5, 3.9), (2.72, 5.85), (0.0, 7.05))
    ros, alb, tg, neg = scanduri("sura_rosu", ROSU, .44), L.mat("sura_alb", ALB, .55, .2), tigla("sura_tigla", TIGLA), L.mat("sura_intuneric", (.050, .018, .012), .95, 0)

    def pune(me, loc=(0, 0, 0), rot=(0, 0, 0), k=1.0): o = L.obj(c, "sura_p", me, loc, rot, k); o.parent = e; return o
    ct = [(-W, 0), (W, 0), Q[0], Q[1], Q[2], (-Q[1][0], Q[1][1]), (-W, Q[0][1])]; n = len(ct); X = [(a, 0, z) for a, z in ct] + [(a, D, z) for a, z in ct]; pune(L.mesh("sura_zid", X, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1)), *((i + n, i, (i + 1) % n, (i + 1) % n + n) for i in range(n))], ros, smooth=False))

    def bara(a, b, lat=.20, gr=.14, y0=-.07):  # scândură albă de la a la b, pe fronton
        a, b = np.array(a, float), np.array(b, float); d = b - a; return pune(L.rbox(float(np.hypot(*d)) + lat * .55, gr, lat, alb, .03), ((a[0] + b[0]) / 2, y0, (a[1] + b[1]) / 2), (0, -math.atan2(d[1], d[0]), 0))
    for g in (-1, 1): bara((g * (W - .09), .1), (g * (W - .09), Q[0][1])); bara((g * (W - .02), Q[0][1] - .05), (g * (Q[1][0] + .02), Q[1][1] - .04)); bara((g * Q[1][0], Q[1][1] - .06), (0, Q[2][1] - .08))
    bara((-W + .1, 3.86), (W - .1, 3.86), .18)
    for g in (-1, 1):  # acoperișul: câte două plăci pe fiecare parte, trecute puțin peste fronton
        for (x0, z0), (x1, z1), pl in (((W + .30, 3.9 - .72), (Q[1][0] - .02, Q[1][1] + .10), .06), ((Q[1][0] + .16, Q[1][1] - .01), (-.02, Q[2][1] + .13), .10)):
            lg = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z1 - z0, x0 - x1); pune(L.rbox(lg, D + 1.0, .17, tg, .05), (g * (x0 + x1) / 2, D / 2 - .02, (z0 + z1) / 2 + pl), (0, g * a, 0)); pune(L.rbox(lg, .07, .21, alb, .02), (g * (x0 + x1) / 2, -.55, (z0 + z1) / 2 + pl), (0, g * a, 0))
    usi = []; uf = scanduri("sura_usa", tuple(k * .86 for k in ROSU), .30)
    for g in (-1, 1):  # ușile, cu ramă și X
        b = bpy.data.objects.new("usa_s", None); c.objects.link(b); b.parent = e; b.location = (g * 1.55, -.10, 0); usi.append(b); w, h = 1.50, 2.95

        def pu(me, loc, rot=(0, 0, 0), b=b, g=g): o = L.obj(c, "sura_p", me, (-g * w / 2 + loc[0], loc[1], loc[2]), rot); o.parent = b
        pu(L.rbox(w, .08, h, uf, .02), (0, 0, h / 2 + .03)); lx = math.hypot(w - .2, h - .2); ax = math.atan2(h - .2, w - .2)
        for z in (.12, h - .06): pu(L.rbox(w, .10, .17, alb, .02), (0, -.05, z))
        for q in (-1, 1): pu(L.rbox(.17, .10, h, alb, .02), (q * (w / 2 - .085), -.055, h / 2 + .03)); pu(L.rbox(lx, .09, .15, alb, .02), (0, -.045 - .004 * q, h / 2 + .03), (0, q * ax, 0))
    pune(L.rbox(3.5, .16, .22, alb, .03), (0, -.10, 3.13))
    for g in (-1, 1): pune(L.rbox(.20, .15, 3.1, alb, .03), (g * 1.70, -.09, 1.55))
    pune(L.rbox(1.45, .10, 1.30, neg, .02), (0, -.05, 5.02))  # podul: întuneric cald, cu fânul care iese
    for g in (-1, 1): pune(L.rbox(.17, .16, 1.55, alb, .02), (g * .78, -.10, 5.02)); pune(L.rbox(1.73, .16, .17, alb, .02), (0, -.10, 5.02 + g * .70))
    rng = np.random.default_rng(3); pm = L.mat("paie_umbra", (.62, .33, .055), .9, 0); pune(L.cloud("fan_pod", [(-.38, 0, 0, .30), (.10, -.04, .06, .34), (.48, 0, -.02, .27)], pm, .05), (0, -.12, 4.62)); fire = []
    for _ in range(420): a = rng.uniform(-.72, .72); fire.append((fir(rng, (a, -.36 + rng.uniform(-.06, .10), 4.62 + .30 * math.sqrt(max(0, 1 - (a / .78) ** 2)) * rng.uniform(-.3, 1.05)), (rng.normal(0, .7), -.35, -rng.uniform(.2, 1.1)), rng.uniform(.25, .60), .017, .16), rng.uniform(0, .6)))
    pune(snop("fan_pod_f", fire, paie_mat()))
    for g in (-1, 1):  # ferestruici cu cruce
        pune(L.rbox(.86, .10, .86, L.mat("sura_geam", (.95, .70, .30), .3, .5), .03), (g * 2.60, -.04, 2.20))
        for q in (-1, 1): pune(L.rbox(.13, .14, 1.02, alb, .02), (g * 2.60 + q * .46, -.09, 2.20)); pune(L.rbox(1.05, .14, .13, alb, .02), (g * 2.60, -.09, 2.20 + q * .46))
        pune(L.rbox(.07, .12, .92, alb, .01), (g * 2.60, -.08, 2.20)); pune(L.rbox(.92, .12, .07, alb, .01), (g * 2.60, -.08, 2.20))
    au = L.mat("alama_g", (1.0, .60, .10), .3, .8); pune(L.tube([(0, .3, 7.0), (0, .3, 8.35)], .045, au, "ax_g", 10)); g = bpy.data.objects.new("girueta", None); c.objects.link(g); g.parent = e; g.location = (0, .3, 8.1)
    for me, lo, ro in ((L.tube([(-.75, 0, 0), (.62, 0, 0)], .040, au, "sageata", 10), (0, 0, 0), (0, 0, 0)), (L.mesh("varf_g", [(.55, 0, .17), (.55, 0, -.17), (.95, 0, 0), (.55, .05, 0), (.55, -.05, 0)], [(0, 3, 2), (3, 1, 2), (1, 4, 2), (4, 0, 2), (0, 4, 1, 3)], au, smooth=False), (0, 0, 0), (0, 0, 0)), (L.rbox(.34, .05, .34, au, .02), (-.70, 0, 0), (0, math.radians(45), 0)), (L.ball_mesh("bila_g", .11, au, 16), (0, 0, .26), (0, 0, 0))): o = L.obj(c, "sura_p", me, lo, ro); o.parent = g
    return g, usi


def siloz(c, x, y, s=1.0):
    al, tg = L.mat("siloz", (.80, .80, .78), .45, .4), L.mat("siloz_cap", TIGLA, .5, .3); v, f = V.strung([(0, 0), (1.25, 0)] + [(1.25 + .035 * (i % 2), .35 * i + .05) for i in range(22)] + [(1.25, 7.7), (0, 7.7)], 48); L.obj(c, "siloz", L.mesh("siloz", v, f, al), (x, y, 0), (0, 0, 0), s)
    v, f = V.strung([(1.36, 7.62), (1.36, 7.78)] + [(1.36 * math.cos(a), 7.78 + 1.05 * math.sin(a)) for a in np.linspace(.05, math.pi / 2, 12)], 48); L.obj(c, "siloz", L.mesh("siloz_cap", v, f, tg), (x, y, 0), (0, 0, 0), s)


def moara(c, x, y, rz=-.16, s=1.0):
    """Moara de vânt: întoarce rădăcina aripilor, ca să se poată învârti."""
    e = bpy.data.objects.new("moara", None); c.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, rz); e.scale = (s,) * 3; crem, ros = L.mat("moara_zid", (.95, .84, .66), .8, 0), L.mat("moara_cap", (.78, .16, .06), .55, .2)

    def pune(me, loc=(0, 0, 0), rot=(0, 0, 0), k=1.0, par=e): o = L.obj(c, "moara_p", me, loc, rot, k); o.parent = par; return o
    v, f = V.strung([(0, 0), (1.75, 0), (1.70, .25), (1.05, 5.6), (1.18, 5.62), (1.18, 5.85), (0, 5.85)], 8); pune(L.mesh("moara_turn", v, f, crem, smooth=False)); v, f = V.strung(V.neted([(1.28, 5.80), (1.26, 6.1), (1.0, 6.75), (.55, 7.25), (.0, 7.42)], 6), 28); pune(L.mesh("moara_cap", v, f, ros))
    pune(L.rbox(.85, .16, 1.55, ros, .10), (0, -1.60, .80), (-.12, 0, 0)); pune(L.rbox(.52, .14, .62, L.mat("sura_geam", (.95, .70, .30), .3, .5), .06), (0, -1.33, 3.1), (-.12, 0, 0)); a = bpy.data.objects.new("aripi", None); c.objects.link(a); a.parent = e; a.location = (0, -1.55, 6.25); pune(L.tube([(0, .8, 0), (0, -.12, 0)], .13, ros, "ax_m", 14), par=a)
    le = L.mat("moara_lemn", (.46, .22, .08), .7, 0); pz = L.mat("moara_panza", (1.0, .93, .78), .8, 0)
    for i in range(4):
        b = bpy.data.objects.new("aripa", None); c.objects.link(b); b.parent = a; b.rotation_euler = (0, i * math.pi / 2, 0); pune(L.tube([(0, 0, 0), (0, 0, 4.0)], .065, le, "grinda", 10), par=b); pune(L.rbox(.80, .03, 2.75, pz, .01), (.43, .02, 2.45), par=b)
        for z in np.linspace(1.12, 3.78, 7): pune(L.rbox(.92, .05, .055, le, .01), (.42, -.02, float(z)), par=b)
        for q in (.02, .85): pune(L.rbox(.055, .05, 2.80, le, .01), (q, -.02, 2.45), par=b)
    return a


def gard(c, rng, y=GARD, x0=-6.9, x1=6.9, pas=1.24):
    """Gard de lemn cu două șipci, puțin strâmb, ca unul adevărat."""
    le = P.lemn(bpy, "lemn_gard", (.64, .34, .13), (.90, .60, .29)); st, si = L.rbox(.17, .17, 1.10, le, .05), L.rbox(pas + .14, .065, .155, le, .035)
    for x in np.arange(x0, x1, pas):
        L.obj(c, "gard", st, (x, y, .50), (rng.uniform(-.03, .03), rng.uniform(-.04, .04), rng.uniform(-.1, .1)))
        for z in (.34, .76): L.obj(c, "gard", si, (x + pas / 2, y - .10, z + rng.uniform(-.02, .02)), (0, rng.uniform(-.035, .035), 0))


def bidon(c, x, y, s=1.0):
    """Bidon de lapte din metal, cu capac și toarte."""
    m = L.mat("metal_bidon", (.78, .80, .83), .24, .6); m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .75; v, f = V.strung(V.neted([(.0, 0), (.27, .0), (.30, .06), (.30, .55), (.27, .68), (.16, .80), (.155, .90), (.20, .92), (.21, .98), (.12, 1.03), (.0, 1.04)], 5), 40); L.obj(c, "bidon", L.mesh("bidon", v, f, m), (x, y, 0), (0, 0, .3), s)
    for g in (-1, 1): L.obj(c, "bidon", L.tube([(g * .17, 0, .84), (g * .30, 0, .84), (g * .34, 0, .74), (g * .30, 0, .60)], .022, m, "toarta", 8), (x, y, 0), (0, 0, .3), s)


def palarie(c):
    """Pălăria de paie cu panglică roșie: centrul borului e în origine."""
    m = bpy.data.materials.new("paie_p"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = .6; tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.rings_direction = "Z"; wv.inputs["Scale"].default_value = 6.5; wv.inputs["Distortion"].default_value = .6; K.new(tc.outputs["Object"], wv.inputs["Vector"]); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].color, e[1].color = (.78, .40, .065, 1), (1.0, .72, .22, 1); K.new(wv.outputs["Fac"], r.inputs["Fac"]); K.new(r.outputs[0], p.inputs["Base Color"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .35; b.inputs["Distance"].default_value = .012; K.new(wv.outputs["Fac"], b.inputs["Height"]); K.new(b.outputs[0], p.inputs["Normal"])
    o = bpy.data.objects.new("palarie", None); c.objects.link(o); a = np.linspace(0, 2 * math.pi, 72, endpoint=False); prof = V.neted([(.0, .335), (.17, .335), (.30, .295), (.355, .17), (.375, .03), (.42, .0), (.60, .012), (.74, .055), (.765, .062), (.74, .035), (.60, -.012), (.40, -.022), (.352, .0), (.335, .16), (.28, .272), (.0, .305)], 5); W = []
    for r_, z in prof: W.append(np.stack([r_ * np.cos(a), r_ * np.sin(a), z + .035 * np.clip((r_ - .42) / .34, 0, 1) * np.sin(2 * a + .6)], 1))
    k = len(prof); q = L.obj(c, "palarie", L.mesh("palarie", np.vstack(W), [(i * 72 + j, i * 72 + (j + 1) % 72, (i + 1) * 72 + (j + 1) % 72, (i + 1) * 72 + j) for i in range(k - 1) for j in range(72)], m)); q.parent = o; v, f = V.strung([(.382, .035), (.392, .04), (.372, .125), (.360, .125)], 72); q = L.obj(c, "palarie", L.mesh("panglica_p", v, f, L.mat("panglica_p", (.80, .025, .03), .5, .3))); q.parent = o; return o


def natura(c, rng, dens=1.0):
    n = 64; X = [(r * math.cos(2 * math.pi * i / n), 20 + r * math.sin(2 * math.pi * i / n), 0) for r in (.01, 12, 40, 150) for i in range(n)]; L.obj(c, "sol", L.mesh("sol", X, [(a * n + i, (a + 1) * n + i, (a + 1) * n + (i + 1) % n, a * n + (i + 1) % n) for a in range(3) for i in range(n)], L.mat("sol", (.15, .42, .040), .9, 0)), (0, 0, -.01))
    L.hills(c); L.clouds(c, ((6.8, 58, 17.5, 4.4), (-11, 62, 24.5, 4.6), (1.0, 66, 28.5, 4.0), (17, 62, 24.0, 4.6), (-24, 66, 17, 4.8), (12.5, 70, 13.0, 3.6), (-3, 74, 38, 5.0))); L.PIT = (999.0, 999.0)
    L.grass(c, rng, dens, ((-3.9, 4.0, -3.1, 8.0, .30), (-2.7, 2.7, -5.3, -3.1, .30)), lambda x, y: (abs(x + .1) < .95 and -.75 < y < .95) or math.hypot(x - CAPITA[0], y - CAPITA[1]) < .85 or (abs(x - BALOT[0]) < .80 and abs(y - BALOT[1]) < .50)); L.flowers(c, rng, (-3.6, 3.6, 1.8, 8.0), 90, lambda x, y: False); L.flowers(c, rng, (-2.2, 2.4, -3.0, -1.5), 16, lambda x, y: False); L.flowers(c, np.random.default_rng(8), (-1.9, 1.9, -4.5, -3.1), 9, lambda x, y: False)
    return L.light(bpy.context.scene, c, "SUN", 4.0, (-5.5, -7.0, 9.0), (0, 0, 0), col=(1, .92, .79))


def copaci(c, rng):
    m, m2 = L.mat("frunze", (.17, .52, .035), .42, .15, vary=.42), L.mat("frunze2", (.32, .60, .05), .42, .15, vary=.40); tr = L.mat("scoarta", L.C["trunchi"], .8, 0); B0 = [(0, 0, 0, 1.40), (1.05, .1, -.30, 1.0), (-1.05, -.1, -.25, 1.05), (.15, -.45, .80, .95)]; B1 = [(0, 0, 0, 1.45), (.75, .2, .75, .95), (-.80, .1, .55, 1.0), (.1, -.3, -.55, 1.05)]; K = (L.leafy("coroana0", B0, 5200, m, .22, 1), L.leafy("coroana1", B1, 5200, m2, .22, 2)); tk = L.tube([(0, 0, -3.4), (.06, .02, -2.2), (0, 0, -1.0), (0, 0, .2)], .25, tr, "trunchi", 14)
    for i, (x, y, s, h) in enumerate(((4.55, 7.2, 1.0, 3.2), (-6.6, 9.0, 1.15, 3.6), (7.4, 13.5, 1.25, 3.7), (1.9, 19.0, 1.25, 3.4), (10.5, 20, 1.5, 4.2), (-10.5, 17, 1.6, 4.6), (7.0, 28, 1.5, 4.0), (1.2, 31, 1.6, 4.2), (13.5, 31, 1.8, 4.8), (-13, 27, 1.9, 5.4))): L.obj(c, "copac", K[i % 2], (x, y, h), (0, 0, 1.9 * i), s); L.obj(c, "trunchi", tk, (x, y, h), (0, 0, 0), (s, s, h / 3.3))


def construieste(sc, dens=1.0):
    c = sc.collection; rng = np.random.default_rng(31); L.sky(sc); r = dict(soare=natura(c, rng, dens)); copaci(c, rng); r["girueta"], r["usi"] = sura(c, -3.05, 12.6, .20, 1.0); siloz(c, -7.9, 17.5, 1.05); r["aripi"] = moara(c, 5.0, 24.0, -.16, 1.15); gard(c, rng)
    r["capita"] = capita(c, rng, *CAPITA); r["balot"] = balot(c, rng, *BALOT); bidon(c, 2.86, 1.98, 1.05)
    for x, y, rz, s in ((3.4, 9.4, .5, .95), (.95, 13.4, -.4, 1.0), (6.4, 16.5, .3, 1.05), (3.2, 20.5, .9, 1.1)): balot_rotund(c, x, y, rz, s)
    r["fs"] = [V.soare(c, x, y, h, rx, rz, s) for x, y, h, rx, rz, s in ((-2.55, 2.05, 2.15, -.12, .16, .98), (-3.25, 2.55, 2.75, -.10, .05, 1.08), (-1.92, 2.75, 2.50, -.14, .06, .92), (3.98, 2.60, 2.30, -.12, -.16, .98))]; r["fluturi"] = [V.fluture(c, q, f"fl{i}") for i, q in enumerate(((.98, .30, .50), (.12, .42, .95)))]
    fire = [(fir(rng, (rng.normal(0, 1.7), rng.uniform(-2.6, 1.2), .03 + rng.uniform(0, .05)), (*rng.normal(size=2), rng.uniform(-.1, .25)), rng.uniform(.16, .36), .010, .05), rng.uniform(0, .6)) for _ in range(260)]; L.obj(c, "paie_jos", snop("paie_jos", fire, paie_mat())); r["palarie"] = palarie(c)
    zb = [snop(f"zbor{i}", [(fir(rng, rng.normal(0, .035, 3), rng.normal(size=3), rng.uniform(.18, .34), .010, .14), rng.uniform(0, .6)) for _ in range(1 + i)], paie_mat()) for i in range(3)]
    for nume, col, lu, la in (("zbor_fr", (.16, .55, .035), .20, .075), ("zbor_pt", (1.0, .56, .010), .22, .060)): v, f = V.frunza(0, lu, la, .035, .02, 8, 5, r0=-lu / 2); zb.append(L.mesh(nume, v, f, L.mat(nume, col, .45, .2, .2, .03)))  # frunze și petale, luate de furtună
    r["zbor"] = [L.obj(c, "zbor", zb[(0, 3, 1, 4, 2)[i % 5]] if i >= 60 else zb[i % 3], (0, 0, -60)) for i in range(140)]; return r
