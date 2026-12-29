"""Arena din „Zidul cu forme”: un drum din covorașe-puzzle, castelul gonflabil din care ies zidurile de burete, oițele din „Numără
oițele” pe două trepte, stegulețe, baloane, copaci, dealuri și nori. Axa Y negativă vine spre cameră."""
from __future__ import annotations

import math

import numpy as np

import lume as L

try:
    import bpy
except ImportError:  # planul filmului se citește și fără Blender
    bpy = None

LAT, INALT, GROS, BAZA = 5.5, 3.36, .52, .30  # zidul: lățime, înălțime, grosime; cât de sus stă talpa găurii față de drum
POARTA = 17.0  # cât de departe e castelul
CUL = {"galben": (1.0, .60, .010), "albastru": (.012, .20, .90), "verde": (.10, .58, .05), "mov": (.30, .07, .78), "portocaliu": (1.0, .235, .004), "turcoaz": (.010, .46, .50), "aqua": (.10, .66, .66), "crem": (1.0, .86, .62), "alb": (.94, .93, .90), "rosu": (.86, .018, .020)}
# zidurile, în ordine: forma, culoarea, rama; al patrulea are doar o gaură mică și rotundă, pentru cel mic
MIC, KM = (1.42, 0.0), .56
ZIDURI = (("patrat", "galben", "albastru"), ("triunghi", "albastru", "galben"), ("inima", "verde", "alb"), ("cerc", "portocaliu", "alb"))


def col(n, k=1.0): return tuple(min(1.0, k * c) for c in CUL[n])


def burete(n): return L.mat("burete_" + n, col(n), .72, .06, .06, .05)


def folie(n): return L.mat("folie_" + n, col(n), .30, .55, .10, .06)  # vinilul lucios al castelului


def strung(P, m, nume="strung", n=56):
    """Corp de strung în jurul axei Z, din profilul (rază, înălțime)."""
    P = np.asarray(P, float); a = np.linspace(0, 2 * math.pi, n, endpoint=False); V = [(r * math.cos(t), r * math.sin(t), z) for r, z in P for t in a]; k = len(P)
    return L.mesh(nume, V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)], m)


def perna_rotunda(R, h, m, nume="perna_rotunda", b=.10, n=56):
    """Un inel gonflat al turnului: burtă ușor bombată, cusături strânse sus și jos."""
    t = np.linspace(-math.pi / 2, math.pi / 2, 15); r0 = min(h * .5, .34); P = [(0, 0)] + [(R - r0 + r0 * math.cos(x) + b * math.cos(x) ** 2, h / 2 + (h / 2) * math.sin(x)) for x in t] + [(0, h)]; return strung(P, m, nume, n)


def carnat(l, r, m, nume="carnat", n=28):
    """Un cârnat gonflat pe axa Y (marginea drumului), strâns la capete."""
    t = np.linspace(0, 1, 17); R = r * np.clip(1 - np.abs(2 * t - 1) ** 5, 0, 1) ** .42; a = np.linspace(0, 2 * math.pi, n, endpoint=False); V = [(q * math.cos(x), y * l, q * math.sin(x)) for q, y in zip(R, t) for x in a]
    return L.mesh(nume, V, [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(16) for j in range(n)], m)


def _micsorat(P, b):
    """Conturul tras în interior cu b, colț cu colț, cum îl trage și Blender."""
    P = np.asarray(P, float); u = np.roll(P, -1, 0) - P; u /= np.linalg.norm(u, axis=1)[:, None] + 1e-12; s = np.sign((P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)).sum()); n = s * np.stack([-u[:, 1], u[:, 0]], 1); q = np.roll(n, 1, 0); return P + b * (n + q) / np.maximum(1 + (n * q).sum(1), .2)[:, None]


def _se_taie(P):
    """Se încrucișează două laturi care nu sunt vecine?"""
    a, b = P, np.roll(P, -1, 0); n = len(P); c = lambda o, p, q: (p[..., 0] - o[..., 0]) * (q[..., 1] - o[..., 1]) - (p[..., 1] - o[..., 1]) * (q[..., 0] - o[..., 0]); A, B, C, D_ = a[:, None], b[:, None], a[None], b[None]
    x = (c(A, B, C) * c(A, B, D_) < 0) & (c(C, D_, A) * c(C, D_, B) < 0); i, j = np.nonzero(x); d = np.abs(i - j); return bool((np.minimum(d, n - d) > 1).any())


def placa(nume, contururi, gros, m, b=.05, res=2):
    """O placă plană (x, z) cu margini rotunjite, tăiată după contururi: primul e marginea, celelalte sunt găuri."""
    if _se_taie(_micsorat(contururi[0], b)): raise ValueError(f"placa „{nume}”: micșorat cu rotunjirea ({b}), conturul se taie singur și lasă pene negre; depărtează colțurile sau micșorează rotunjirea")
    cu = bpy.data.curves.new(nume, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.bevel_depth = b; cu.extrude = max(.001, gros / 2 - b); cu.offset = -b; cu.bevel_resolution = res; cu.materials.append(m)
    for P in contururi:
        sp = cu.splines.new("POLY"); sp.points.add(len(P) - 1); sp.points.foreach_set("co", np.c_[np.asarray(P, float), np.zeros(len(P)), np.ones(len(P))].astype(np.float32).ravel()); sp.use_cyclic_u = True
    o = bpy.data.objects.new(nume, cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); me.name = nume
    if not me.materials: me.materials.append(m)
    V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); me.vertices.foreach_set("co", np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1).ravel()); me.update()
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); return me


def dreptunghi(x0, x1, z0, z1, r, n=8):
    P = []
    for cx, cz, a in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)): P += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cz + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return np.array(P)


def gaura(i, plus=.10):
    """Conturul găurii din zidul i, în planul zidului."""
    import blup as B
    f = ZIDURI[i][0]; return B.contur(f, plus) * (KM if i == 3 else 1.0) + np.array([MIC[0] if i == 3 else 0.0, BAZA])


def zid(c, i):
    """Un zid de burete pe role: placă groasă, ramă bombată în jurul găurii, buline."""
    f, cul, rama = ZIDURI[i]; e = bpy.data.objects.new(f"zid{i}", None); c.objects.link(e); G = gaura(i); o = [L.obj(c, "zid", placa(f"zid{i}", [dreptunghi(-LAT / 2, LAT / 2, .10, INALT, .30), G], GROS, burete(cul), .09, 3))]
    for s in (-1, 1): o.append(L.obj(c, "rama", L.tube([(x, s * GROS / 2, z) for x, z in G], .105, burete(rama), "rama", 12, True)))
    d = placa("bulina", [np.array([(.20 * math.cos(t), .20 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)])], .10, burete(rama), .045); r = 0
    for z in np.arange(.55, INALT - .2, .62):
        r += 1
        for x in np.arange(-LAT / 2 + .42 + (.35 if r % 2 else 0), LAT / 2 - .3, .70):
            q = np.linalg.norm(G - np.array([x, z]), axis=1).min(); ins = _inauntru(G, x, z)
            if q > .40 and not ins: o.append(L.obj(c, "bulina", d, (x, -GROS / 2, z)))
    rl = strung([(0, -.16), (.10, -.16), (.14, -.10), (.14, .10), (.10, .16), (0, .16)], L.mat("rola", (.03, .05, .20), .4, .5), "rola", 24)
    for x in (-2.2, -.75, .75, 2.2): o.append(L.obj(c, "rola", rl, (x, 0, .13), (0, math.pi / 2, 0)))
    for q in o: q.parent = e
    return e


def _inauntru(P, x, z):
    a, b = P, np.roll(P, -1, 0); c = (a[:, 1] > z) != (b[:, 1] > z); return bool((c & (x < (b[:, 0] - a[:, 0]) * (z - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-12) + a[:, 0])).sum() % 2)


def covoras(m):
    """Un covoraș-puzzle: dinții de pe dreapta și de sus intră în golurile vecinului."""
    l, d, n, g = 1.4, .085, 3, .006; t = l / n; P = []  # primul dinte stă la .39 din pas: mai aproape de colț, lăcașurile a două laturi vecine s-ar tăia
    def latura(p, u, v, gol):  # u = încotro mergem, v = încotro stau dinții; gol: dintele vecinului intră aici, deci lăcașul e cu un fir mai mare
        for i in range(n):
            e = g if gol else -g; a, b = p + u * (t * (i + .39) - e), p + u * (t * (i + .61) + e); w = v * (d + (g if gol else -g)); P.extend([a, a + w - u * .02, b + w + u * .02, b])
    X, Y = np.array([1.0, 0]), np.array([0, 1.0]); a, b = g, l - g; P.append((a, a)); latura(np.array([0, a]), X, Y, True); P.append((b, a)); latura(np.array([b, 0]), Y, X, False); P.append((b, b)); latura(np.array([l, b]), -X, Y, False); P.append((a, b)); latura(np.array([a, l]), -Y, X, True)
    q = np.array(P); me = placa("covoras_" + m.name, [q], .14, m, .022); V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); me.vertices.foreach_set("co", np.stack([V[:, 0], V[:, 2], -V[:, 1] - .07], 1).ravel()); me.update(); return me


def drum(c, mat=None, margini=None, sub=(.004, .20, .24)):
    """mat = cele patru feluri de covoraș, margini = cele două feluri de cârnat (fără ele, culorile de zi)."""
    ms = [covoras(m) for m in (mat or [burete(n) for n in ("turcoaz", "aqua", "galben", "mov")])]; k = 0
    for j in range(-6, 14):
        for i in range(-2, 2):
            m = ms[(i + j) % 2] if (i * 5 + j * 3) % 7 else ms[2 + (j // 2) % 2]; L.obj(c, "covoras", m, (i * 1.4, j * 1.4, 0)); k += 1
    L.obj(c, "podea", L.rbox(5.7, 28.2, .1, L.mat("sub_covoras", sub, .9, 0), .02), (0, 5.6, -.062)); ca = [carnat(1.42, .30, m) for m in (margini or [folie(n) for n in ("rosu", "alb")])]
    for s in (-1, 1):
        for j in range(-6, 14): L.obj(c, "margine", ca[j % 2], (s * 3.12, j * 1.4, .24))


def castel(c, cu_semne=True):
    Y = POARTA + .6; T = [perna_rotunda(1.32, 1.12, folie(n)) for n in ("galben", "portocaliu", "albastru")]; con = strung([(0, 0), (1.62, 0), (1.72, .10), (1.60, .24), (1.05, 1.05), (.55, 1.95), (.16, 2.75), (0, 2.86)], folie("mov"), "acoperis"); bi = L.ball_mesh("varf", .20, folie("galben"), 20)
    for s in (-1, 1):
        for i in range(6): L.obj(c, "turn", T[(i + (s > 0)) % 3], (s * 4.35, Y, i * 1.06))
        L.obj(c, "acoperis", con, (s * 4.35, Y, 6.42)); L.obj(c, "varf", bi, (s * 4.35, Y, 9.35))
    for i, (z, n) in enumerate(((4.15, "mov"), (4.95, "galben"))): L.obj(c, "grinda", L.rbox(7.0, 1.5, .86, folie(n), .34, "grinda", 6), (0, Y, z))
    for i in range(5): L.obj(c, "creneluri", L.rbox(.86, 1.2, .78, folie(("albastru", "portocaliu")[i % 2]), .28, "crenel", 5), (-2.5 + i * 1.25, Y, 5.72))
    # cele patru forme, deasupra porții
    import blup as B
    semne = []
    for i, (f, cul, _) in enumerate(ZIDURI if cu_semne else ()): P = B.contur(f); P = (P - (P.max(0) + P.min(0)) / 2) * .30; semne.append(L.obj(c, "semn", placa("semn_" + f, [P], .16, folie(("rosu", "albastru", "rosu", "turcoaz")[i]), .05), (-2.25 + i * 1.5, Y - .80, 4.93)))
    # interiorul: întuneric moale, violet, cu fâșii care atârnă în poartă
    L.obj(c, "interior", L.rbox(7.4, .2, 5.0, L.mat("interior", (.035, .012, .12), .9, 0), .05), (0, Y + 3.4, 2.4))
    for s in (-1, 1): L.obj(c, "interior", L.rbox(.2, 4.0, 5.0, L.mat("interior", (.035, .012, .12), .9, 0), .05), (s * 3.2, Y + 1.8, 2.4))
    return semne


def stegulete(c):
    """Sfori cu stegulețe între turnuri și stâlpii din margine; întoarce stegulețele, ca să fluture."""
    t = np.array([(-.24, 0), (.24, 0), (0, -.50)]); q = [placa("steag_" + n, [t], .035, burete(n), .012, 1) for n in ("rosu", "galben", "albastru", "verde", "portocaliu", "alb")]; o = []; sf = L.mat("sfoara", (.90, .86, .78), .8, 0)
    for a, b, jos in (((-4.1, POARTA - .6, 6.6), (4.1, POARTA - .6, 6.6), .85), ((-4.4, POARTA - .7, 6.2), (-5.0, 1.0, 5.6), 1.5), ((4.4, POARTA - .7, 6.2), (5.0, 1.0, 5.6), 1.5)):
        a, b = np.array(a), np.array(b); u = np.linspace(0, 1, 40); P = a + (b - a) * u[:, None] - np.array([0, 0, 1]) * (4 * jos * u * (1 - u))[:, None]; L.obj(c, "sfoara", L.tube(P, .025, sf, "sfoara", 6)); l = np.linalg.norm(b - a); n = int(l / .78); d = (b - a) / l
        for i in range(n): w = (i + .5) / n; p = a + (b - a) * w - np.array([0, 0, 4 * jos * w * (1 - w)]); rz = math.atan2(d[1], d[0]); o.append((L.obj(c, "steag", q[len(o) % 6], tuple(p), (0, 0, rz if abs(d[0]) > .5 else rz * .35), 1.0), i))
    return o


def baloane(c, mat=None):
    """Baloane legate de turnuri și de margine; întoarce [(obiect, poziția, faza)]. mat(nume) = din ce sunt (fără el, folie)."""
    P = [(0, -1.0), (.10, -1.0), (.16, -.93), (.05, -.88)] + [(math.cos(t) ** .92 * 1.0 if math.cos(t) > 0 else 0, math.sin(t) * 1.0 + .16 * max(0, -math.sin(t)) * 0) for t in np.linspace(-1.45, math.pi / 2, 20)]; o = []; sf = L.mat("sfoara", (.90, .86, .78), .8, 0)
    for i, (x, y, z, r, n) in enumerate(((-5.9, 15.2, 6.1, .62, "rosu"), (-6.6, 15.6, 7.0, .66, "galben"), (-5.5, 15.4, 7.3, .60, "albastru"), (5.9, 15.2, 6.2, .64, "albastru"), (6.6, 15.6, 7.1, .62, "verde"), (5.4, 15.5, 7.4, .60, "portocaliu"), (-4.9, 6.0, 3.1, .42, "verde"), (5.0, 7.0, 3.3, .42, "rosu"))):
        e = L.obj(c, "balon", strung(P, (mat or folie)(n), "balon_" + n, 32), (x, y, z), (0, 0, 0), (r, r, r * 1.18)); o.append((e, (x, y, z), i * 1.7)); L.obj(c, "sfoara", L.tube([(x, y, z - r * 1.15), (x * .99, y, z - r * 1.15 - 1.0), (x * .97, y, .2)], .014, sf, "sfoara_b", 5))
    return o


LOCURI = ((-4.10, 10.2, .66, .0), (4.12, 10.4, .64, .0), (-4.15, 12.3, .66, .0), (4.12, 12.5, .68, .0), (-4.10, 14.4, .66, .0), (4.14, 14.6, .64, .0), (-5.40, 13.2, .66, .85), (5.42, 13.4, .66, .85), (-5.40, 15.2, .64, .85), (5.42, 15.4, .66, .85))  # oițele: x, y, mărimea, cât de sus e treapta
FETE = ((.95, .55, .42), (.50, .30, .85), (.95, .62, .10), (.12, .52, .60), (.95, .40, .25))


def tribune(c):
    for s in (-1, 1):
        L.obj(c, "treapta", L.rbox(1.5, 8.4, .5, burete("mov"), .14, "treapta", 4), (s * 4.30, 11.9, .02)); L.obj(c, "treapta", L.rbox(1.5, 6.4, 1.35, burete("albastru"), .16, "treapta2", 4), (s * 5.70, 13.6, .42))


def oite(c):
    """Publicul: aceeași oiță în două poze (cuminte, veselă), pusă de zece ori cu alte culori. Întoarce [(rădăcina, cuminte, vesel)]."""
    import blup as B
    import oite as T
    lv, lf = T.lana(.06); uv, uf = T.urechi(.045); cv, cf = T.copite(.045); ml = L.mat("lana_public", (.95, .92, .86), .95, 0, .22, .07); poze = (B.Pose(open=.35, smile=1.0, armL=.1, armR=.1, spr=0.0, brow=.3), B.Pose(open=1.0, smile=1.0, happy=1.0, armL=.9, armR=.9, spr=0.0)); modele = []
    for p in poze: b = B.Blup(c, "public"); b.pose(p, .045); modele.append(b)
    jel = []
    for i, k in enumerate(FETE): m = modele[0].mat.copy(); m.name = f"fata_oaie{i}"; m.node_tree.nodes["CUL"].outputs[0].default_value = (*k, 1); jel.append(m)
    me = [(n, V, f) for n, V, f in (("lana", lv, lf), ("urechi", uv, uf), ("copite", cv, cf))]; dm = {}
    for n, V, f in me: d = bpy.data.meshes.new("public_" + n); d.materials.append(ml if n == "lana" else jel[0]); B.set_mesh(d, V, f, {"rp": V}); dm[n] = d
    out = []
    for i, (x, y, k, z) in enumerate(LOCURI):
        r = bpy.data.objects.new(f"oaie_public{i}", None); c.objects.link(r); grupe = []
        for b in modele:
            g = []
            for o in (*b.parts.values(), *b.eyes):
                q = o.copy(); c.objects.link(q); q.parent = r; q.matrix_parent_inverse = o.matrix_parent_inverse.copy(); q.matrix_basis = o.matrix_basis.copy(); g.append(q)
                if q.data.materials and q.data.materials[0] and "jeleu" in q.data.materials[0].name: q.material_slots[0].link = "OBJECT"; q.material_slots[0].material = jel[i % 5]
            grupe.append(g)
        for n, d in dm.items():
            q = L.obj(c, n, d); q.parent = r
            if n != "lana": q.material_slots[0].link = "OBJECT"; q.material_slots[0].material = jel[i % 5]
        r.location = (x, y, z + .27); r.scale = (k,) * 3; r.rotation_euler = (0, 0, math.atan2(x, 8.0 + y) * -.9); out.append((r, *grupe))
    for b in modele:
        for o in (*b.parts.values(), *b.eyes): o.hide_render = True
    return out


def natura(c, rng, dens):
    """Iarba, copacii, tufele, dealurile, norii, soarele."""
    n = 64; V = [(r * math.cos(2 * math.pi * i / n), 20 + r * math.sin(2 * math.pi * i / n), 0) for r in (.01, 12, 40, 150) for i in range(n)]; L.obj(c, "sol", L.mesh("sol", V, [(a * n + i, (a + 1) * n + i, (a + 1) * n + (i + 1) % n, a * n + (i + 1) % n) for a in range(3) for i in range(n)], L.mat("sol", (.13, .38, .035), .9, 0)), (0, 0, -.02))
    L.PIT = (999.0, 999.0); L.grass(c, rng, dens, ((-6.4, 6.4, -3.0, 9.0, .36), (-11, 11, 9.0, 19, .55)), lambda x, y: abs(x) < 3.35 or (3.7 < abs(x) < 6.8 and 7.4 < y < 17.0)); L.flowers(c, rng, (-7, 7, -2, 12), 90, lambda x, y: abs(x) < 3.6 or (3.7 < abs(x) < 6.8 and 7.4 < y < 17.0))
    m, m2 = L.mat("frunze", (.20, .56, .035), .42, .15, vary=.42), L.mat("frunze2", (.36, .62, .05), .42, .15, vary=.40); tr = L.mat("scoarta", L.C["trunchi"], .8, 0); K = [L.leafy("coroana0", [(0, 0, 0, 1.45), (1.0, .2, -.35, 1.0), (-1.0, -.1, -.3, 1.05), (.1, -.5, .75, .95)], 3600, m, .24, 1), L.leafy("coroana1", [(0, 0, 0, 1.5), (.2, 0, 1.05, 1.1), (-.35, .2, -.75, 1.1)], 3600, m2, .24, 2)]
    tk = L.tube([(0, 0, -3.4), (.05, .02, -2.2), (0, 0, -1.0), (0, 0, .2)], .24, tr, "trunchi", 14)
    for i, (x, y, s) in enumerate(((-8.2, 15.5, 1.35), (8.4, 16.0, 1.4), (-10.5, 20.5, 1.7), (10.8, 21, 1.7), (-7.0, 24, 1.8), (7.4, 25, 1.9), (0, 28, 2.0), (-14, 27, 2.1), (14, 28, 2.1))): L.obj(c, "copac", K[i % 2], (x, y, 3.0 * s), (0, 0, 2.1 * i), s); L.obj(c, "trunchi", tk, (x, y, 3.0 * s), (0, 0, 0), s)
    L.hills(c); L.clouds(c, ((-15, 58, 13.5, 4.6), (13, 60, 15.5, 5.2), (-2, 70, 20, 4.6), (27, 66, 12.5, 4.6), (-30, 66, 17, 5.0)))
    return L.light(bpy.context.scene, c, "SUN", 4.0, (-5, -7.5, 9.0), (0, 0, 0), col=(1, .93, .82))


def construieste(sc, dens=1.0):
    c = sc.collection; rng = np.random.default_rng(14); L.sky(sc); r = dict(soare=natura(c, rng, dens)); drum(c); r["semne"] = castel(c); tribune(c); r["steaguri"] = stegulete(c); r["baloane"] = baloane(c); r["oite"] = oite(c); r["ziduri"] = [zid(c, i) for i in range(4)]; return r
