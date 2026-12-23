"""Scena de spectacol a lui Blup, seara: raze indigo pe perete, cortină turcoaz, arcadă crem cu becuri aurii, podium rotund pe podea
lucioasă, tabelă care coboară pe funii și arată cifra (un tub de neon), stele de hârtie, stegulețe, baloane. Totul e construit din cod.
Podiumul are fața de sus la z = 0, podeaua e la −.36. Axa Y negativă vine spre cameră."""
from __future__ import annotations

import math

import numpy as np

import arena as A
import blup as B
import lume as L
import odaie as O

try:
    import bpy
except ImportError:
    bpy = None

JOS = -.36  # podeaua
ARC = (1.98, 2.15, 2.40)  # arcada: raza, y, de unde începe bolta
TAB = (0.0, 1.05, 3.34, 1.62, 1.22)  # tabela: x, y, z din mijloc, lățimea, înălțimea
AUR, CALD = (1.0, .50, .06), (1.0, .60, .20)


def _arc(x, z, rx, rz, a, b, k=26): t = np.radians(np.linspace(a, b, k)); return list(zip(x + rx * np.cos(t), z + rz * np.sin(t)))


CIFRE = {"0": _arc(.30, .50, .26, .47, 90, 450, 48), "1": [(.10, .76), (.34, .97), (.34, .03)], "2": _arc(.30, .69, .26, .28, 165, -35) + [(.05, .04), (.57, .04)], "3": _arc(.27, .74, .24, .23, 150, -75) + _arc(.27, .28, .27, .25, 75, -150),
         "4": [(.43, .03), (.43, .97), (.04, .33), (.58, .33)], "5": [(.52, .96), (.13, .96), (.09, .55)] + _arc(.29, .325, .26, .295, 128, -150), "6": [(.47, .95), (.28, .80), (.13, .60), (.05, .40)] + _arc(.30, .30, .25, .27, 170, 520, 40), "7": [(.04, .96), (.57, .96), (.24, .03)],
         "8": _arc(.30, .735, .215, .225, -90, 270, 30) + _arc(.30, .27, .26, .24, 90, -270, 32)[1:], "9": [(.13, .05), (.32, .20), (.47, .40), (.55, .60)] + _arc(.30, .70, .25, .27, -10, 340, 40)}


def cifra(ch, n=60):
    """Drumul unei cifre rotunjite, într-o cutie de .6 pe 1."""
    P = np.array(CIFRE[ch], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.unique(np.r_[np.linspace(0, d[-1], n), d if len(P) < 8 else d[:1]]); return np.stack([np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])], 1)


def bec(r=.075): return L.ball_mesh(f"bec_{r}", r, O.lumina_proprie("bec", CALD, 2.6), 18)


# ---------------------------------------------------------------- peretele, cortina, podeaua
def raze(c, y=3.35, n=22):
    """Peretele: raze late, din spatele lui Blup spre margini, în două feluri de indigo."""
    m = [L.mat("raza_a", (.060, .022, .235), .62, .1), L.mat("raza_b", (.125, .050, .430), .62, .1)]; R = [.02, 1.2, 2.6, 4.2, 6.5, 10]
    for i in range(n):
        a = np.linspace(2 * math.pi * i / n, 2 * math.pi * (i + 1) / n, 5) + math.pi / n; V = [(r * math.cos(q), 0, r * math.sin(q)) for r in R for q in a]; L.obj(c, "raza", O.retea("raza", V, B.grid_faces(len(R), 5)[:, ::-1], m[i % 2]), (0, y, 1.35))


def cortina(c):
    """Două draperii de catifea turcoaz, strânse în lături cu șnur auriu, și volanul de sus."""
    m = L.mat("catifea", (.006, .235, .285), .80, .0, .0, .1); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = .8; b.inputs["Sheen Roughness"].default_value = .4; b.inputs["Sheen Tint"].default_value = (.35, .85, .95, 1); au = L.mat("snur_aur", AUR, .34, .7)
    for s in (-1, 1):
        nu, nv = 150, 46; u, v = np.linspace(0, 1, nu), np.linspace(0, 1, nv); U, V_ = np.meshgrid(u, v, indexing="ij"); z = JOS + V_ * 6.6; st = np.exp(-((z - 1.25) / .75) ** 2); jos = np.clip((1.25 - z) / 1.6, 0, 1)  # strânsă la z = 1.25
        lat = 1.75 * (1 - .62 * st) + .25 * jos * (1 - st); x = 1.72 + .85 * st + .25 * jos + U * lat; ph = 2 * math.pi * 7.5 * U + .5 * np.sin(3 * z); y = 2.62 - (.085 + .05 * (1 - st)) * np.sin(ph) - .06 * np.sin(2.3 * ph + 1) - .10 * st
        L.obj(c, "cortina", O.retea("cortina", np.stack([s * x, y, z], -1).reshape(-1, 3), B.grid_faces(nu, nv)[:, ::(1 if s > 0 else -1)], m)); a = np.linspace(0, 2 * math.pi, 40, endpoint=False); L.obj(c, "snur", L.tube([(s * (2.90 + .42 * math.cos(q)), 2.48 + .20 * math.sin(q), 1.25 + .07 * math.cos(q)) for q in a], .055, au, "snur_c", 10, True))
    nu, nv = 260, 14; u, v = np.linspace(-1, 1, nu), np.linspace(0, 1, nv); U, V_ = np.meshgrid(u, v, indexing="ij"); t = np.abs(np.sin(u * math.pi * 3))[:, None]; z = 6.0 - V_ * (.62 + .50 * t); y = 1.92 - .05 * np.sin(U * 62) * (.3 + V_) - .16 * t * np.sin(V_ * math.pi * .8); L.obj(c, "volan", O.retea("volan", np.stack([U * 4.2, y, z], -1).reshape(-1, 3), B.grid_faces(nu, nv), m))
    L.obj(c, "franj", L.tube([(q * 4.2, 1.90 - .10 * abs(math.sin(q * math.pi * 3)), 6.0 - (.62 + .50 * abs(math.sin(q * math.pi * 3)))) for q in np.linspace(-1, 1, 200)], .05, au, "franj", 8))


def mat_in_oglinda(nume, col, vazut, tarie, *a):
    """Un material care, văzut direct, arată ca de obicei, dar în oglindiri are o singură culoare: scena luminată inegal lăsa pete palide pe obrajii lui Blup."""
    m = L.mat(nume, col, *a); N, K = m.node_tree.nodes, m.node_tree.links; o = next(n for n in N if n.type == "OUTPUT_MATERIAL"); e, x, p = (N.new(f"ShaderNode{k}") for k in ("Emission", "MixShader", "LightPath")); e.inputs[0].default_value = (*vazut, 1); e.inputs[1].default_value = tarie
    K.new(p.outputs["Is Glossy Ray"], x.inputs[0]); K.new(N["Principled BSDF"].outputs[0], x.inputs[1]); K.new(e.outputs[0], x.inputs[2]); K.new(x.outputs[0], o.inputs["Surface"]); return m


def podea(c):
    """Podea lucioasă, cu raze late, și podiumul rotund: margine crem, bandă coral, becuri de jur împrejur."""
    m = [L.mat("podea_a", (.050, .020, .185), .16, .5), L.mat("podea_b", (.105, .042, .330), .16, .5)]; n = 28; R = [.02, 2.4, 5, 9, 16]
    for i in range(n): a = np.linspace(2 * math.pi * i / n, 2 * math.pi * (i + 1) / n, 5); V = [(r * math.cos(q), r * math.sin(q), 0) for r in R for q in a]; L.obj(c, "podea", O.retea("podea", V, B.grid_faces(len(R), 5), m[i % 2]), (0, -.35, JOS))
    r = 2.05; cr, co, au = mat_in_oglinda("crem_podium", (.90, .82, .64), (.60, .20, .30), .42, .34, .5, .05, .05), L.mat("coral_scena", (.90, .115, .075), .36, .6, .05, .05), L.mat("snur_aur", AUR, .34, .7)
    L.obj(c, "podium", A.strung([(0, 0), (r - .10, 0), (r - .02, -.015), (r + .02, -.05), (r - .01, -.085)], cr, "podium", 120), (0, -.35, 0)); L.obj(c, "podium", A.strung([(r - .03, -.075), (r - .04, -.12), (r - .04, -.29), (r + .02, -.32), (r + .05, -.36)], co, "podium_b", 120), (0, -.35, 0)); L.obj(c, "podium", L.torus(r - .035, .022, au, "podium_i", 120, 8), (0, -.35, -.10)); q = L.torus(1.62, .020, au, "podium_c", 120, 8); L.obj(c, "podium", q, (0, -.35, .002), (0, 0, 0), (1, 1, .35)); P = []
    for i in range(44): a = 2 * math.pi * (i + .5) / 44; p = ((r - .02) * math.cos(a), -.35 + (r - .02) * math.sin(a), -.205); L.obj(c, "bec", bec(.055), p); P.append((*p, .055))
    return P


def arcada(c):
    """Arcada: două țevi groase, crem și coral, cu becuri aurii pe față."""
    R, y, z0 = ARC; t = np.linspace(0, math.pi, 60); D_ = lambda r: [(r, y, z) for z in np.linspace(JOS, z0, 24)[:-1]] + [(r * math.cos(a), y, z0 + r * math.sin(a)) for a in t] + [(-r, y, z) for z in np.linspace(z0, JOS, 24)[1:]]  # noqa: E731
    L.obj(c, "arcada", L.tube(D_(R), .185, L.mat("crem_scena", (.90, .82, .64), .34, .5, .05, .05), "arcada", 20)); L.obj(c, "arcada", L.tube(D_(R + .27), .11, L.mat("coral_scena", (.90, .115, .075), .36, .6, .05, .05), "arcada_c", 16)); P = np.array(D_(R)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; o = []
    for q in np.linspace(.25, d[-1] - .25, 37): p = [float(np.interp(q, d, P[:, k])) for k in range(3)]; p[1] -= .19; L.obj(c, "bec", bec(.088), p); L.obj(c, "dulie", L.ball_mesh("dulie", .10, L.mat("snur_aur", AUR, .34, .7), 16), (p[0], p[1] + .055, p[2])); o.append((*p, .088))
    return o


class Tabela:
    """Tabela cu cifra de neon. `pune(jos, cifra, k)`: cât a coborât (1 = la locul ei), ce arată („” = stins), cât de umflată e cifra."""

    def __init__(s, c):
        x, y, z, w, h = TAB; s.e = bpy.data.objects.new("tabela", None); c.objects.link(s.e); s.loc = (x, y, z); aur, neg, cr = L.mat("snur_aur", AUR, .34, .7), L.mat("tabela_fund", (.022, .008, .085), .30, .6), L.mat("coral_scena", (.90, .115, .075), .36, .6, .05, .05); P = []

        def pun(n, me, loc=(0, 0, 0), rot=(0, 0, 0)): o = L.obj(c, n, me, loc, rot); o.parent = s.e; return o
        pun("tabela", L.rbox(w + .20, .16, h + .20, cr, .10, "tabela", 5), (0, .05, 0)); pun("tabela", L.rbox(w - .14, .10, h - .14, neg, .06, "tabela_f", 4), (0, -.02, 0)); K = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; pts = []
        for i in range(4):
            a, b = np.array(K[i]) * ((w + .02) / 2, (h + .02) / 2), np.array(K[(i + 1) % 4]) * ((w + .02) / 2, (h + .02) / 2); n = 6 if i % 2 == 0 else 5
            pts += [a + (b - a) * j / n for j in range(n)]
        for a, b in pts: pun("bec", bec(.055), (a, -.055, b)); P.append((a, -.055, b, .055))
        for sx in (-.55, .55): pun("funie", L.tube([(sx, .05, h / 2 + .06), (sx, .05, h / 2 + 4.6)], .032, aur, "funie", 8)); pun("inel", L.torus(.075, .024, aur, "inel_t", 28, 8), (sx, .05, h / 2 + .13), (math.pi / 2, 0, 0))
        s.bec = np.array(P); s.neon = O.lumina_proprie("neon", (1.0, .70, .16), 2.4); s.sters = L.mat("neon_stins", (.10, .045, .22), .3, .6); s.c = {}; H = .82; s.pct = {}
        for t in [str(i) for i in range(1, 11)]:
            g = bpy.data.objects.new("cifra_" + t, None); c.objects.link(g); g.parent = s.e; g.location = (0, -.13, 0); q = []; lat = .60 if len(t) == 1 else .56; k = H if len(t) == 1 else H * .90
            for j, ch in enumerate(t):
                U = cifra(ch); ox = (j - (len(t) - 1) / 2) * lat * 1.02 + (.05 if ch == "1" and len(t) > 1 else 0); W = [((a - (.30 if ch != "1" else .24) + ox) * k, 0, (b - .5) * k) for a, b in U]; o = L.obj(c, "neon", L.tube(W, .062, s.neon, "neon_" + ch, 14, ch == "0")); o.parent = g; q += W
            s.c[t] = g; s.pct[t] = np.array(q)
        s.pune(1, "", 1)

    def pune(s, jos, ce, k=1.0, leg=0.0):
        """Întoarce punctele care strălucesc: [(puncte, raze, culoare)]."""
        x, y, z = s.loc; s.e.location = (x, y, z + (1 - jos) * 2.6); s.e.rotation_euler = (0, leg, 0); R = np.array([[math.cos(leg), 0, math.sin(leg)], [0, 1, 0], [-math.sin(leg), 0, math.cos(leg)]]); e = np.array(s.e.location); G = [(s.bec[:, :3] @ R.T + e, s.bec[:, 3], np.array(CALD))]
        for t, g in s.c.items():
            v = t == ce; g.scale = (k,) * 3
            for o in g.children: o.hide_render = not v
            if v: G.append((s.pct[t][::3] * k @ R.T + e + np.array((0, -.13, 0)), np.full(len(s.pct[t][::3]), .062), np.array((1.0, .70, .16))))
        return G


def stele(c):
    """Stele de hârtie, atârnate pe fire; întoarce obiectele, ca să se legene."""
    a = np.linspace(math.pi / 2, math.pi / 2 + 2 * math.pi, 11)[:-1]; P = np.array([((1 if i % 2 == 0 else .50) * math.cos(q), (1 if i % 2 == 0 else .50) * math.sin(q)) for i, q in enumerate(a)]); o = []; me = {n: A.placa("stea_" + n, [P], .16, L.mat("stea_" + n, q, .40, .5, .05, .05), .05, 2) for n, q in (("aur", (1.0, .47, .035)), ("roz", (1.0, .16, .34)), ("alb", (.92, .88, .80)))}; f = L.mat("fir_stea", (.80, .72, .60), .7, 0)
    for i, (x, y, z, r, n) in enumerate(((-1.42, 2.6, 3.60, .17, "aur"), (1.36, 2.7, 3.72, .16, "alb"), (-1.05, 2.8, 4.45, .14, "roz"), (1.12, 2.8, 4.60, .15, "aur"), (-1.62, 2.7, 2.55, .13, "alb"), (1.60, 2.6, 2.62, .14, "roz"))):
        e = bpy.data.objects.new("agatat", None); c.objects.link(e); e.location = (x, y, 6.4); q = L.obj(c, "stea", me[n], (0, 0, z - 6.4), (0, 0, 0), r); q.parent = e; q = L.obj(c, "fir", L.tube([(0, 0, z - 6.4 + r), (0, 0, 0)], .008, f, "fir", 5)); q.parent = e; o.append((e, i * 1.3))
    return o


def baloane(c):
    """Baloane legate la picioarele arcadei."""
    P = [(0, -1.0), (.10, -1.0), (.16, -.93), (.05, -.88)] + [(max(0.0, math.cos(t)) ** .92, math.sin(t)) for t in np.linspace(-1.45, math.pi / 2, 20)]; K = {"coral": (.95, .13, .08), "galben": (1.0, .52, .02), "turcoaz": (.01, .48, .52), "crem": (.92, .82, .66), "mov": (.34, .10, .80)}; o = []; sf = L.mat("sfoara_s", (.86, .80, .70), .8, 0)
    for i, (x, y, z, r, n) in enumerate(((-1.72, .95, 1.55, .30, "galben"), (-2.02, 1.25, 2.02, .33, "coral"), (-1.55, 1.45, 2.10, .26, "crem"), (1.76, .95, 1.50, .31, "turcoaz"), (2.04, 1.25, 1.98, .32, "galben"), (1.58, 1.45, 2.12, .25, "mov"))):
        e = L.obj(c, "balon", A.strung(P, L.mat("balon_s_" + n, K[n], .16, .9, .12, .06), "balon_s_" + n, 32), (x, y, z), (0, 0, 0), (r, r, r * 1.18)); L.obj(c, "sfoara", L.tube([(x, y, z - r * 1.16), (x * 1.0, y, z - r * 1.16 - .5), (math.copysign(1.80, x), 1.5, JOS + .1)], .010, sf, "sfoara_s", 5)); o.append((e, (x, y, z), i * 1.7))
    return o


def pana(col=(.03, .30, .95), varf=(.30, .75, 1.0)):
    """O pană mare, de recuzită: cotor crem, zeci de fire care se apleacă spre vârf, două despicături și puf la bază. Stă în planul xy, cu
    vârful spre +y și fața spre +z; are lungimea 1."""
    g = np.random.default_rng(8); V, F, at = [], [], []; n = 46
    cot = lambda u: np.array((.10 * u * u, -.5 + u, .05 * math.sin(math.pi * u)))  # noqa: E731  cotorul, ușor îndoit
    for l in (-1, 1):
        for i in range(n):
            u = .13 + .85 * i / (n - 1); lg = .20 * math.sin(math.pi * min(1, .12 + .92 * u) ** .8) ** .75 * (1 if l > 0 else .82) + .015
            if (l, i) in ((1, 15), (1, 16), (-1, 27), (-1, 28)): lg *= .70  # despicăturile
            puf = u < .24; a = math.radians((62 if puf else 44) + g.normal(0, 9 if puf else 2.2)); lg *= g.uniform(.8, 1.15) if puf else g.uniform(.94, 1.04); d = np.array((l * math.sin(a), math.cos(a), 0)); e = np.array((0, 1.0, 0)); b0 = cot(u); m = 7; q = len(V)
            for j in range(m):
                s = j / (m - 1); c = b0 + d * lg * s + e * lg * .42 * s * s + np.array((0, 0, .035 * math.sin(math.pi * s * .8) + (.03 * g.normal() * s if puf else 0))); w = .0135 * (1 - s ** 3) + .0018; t_ = np.array((-d[1], d[0], 0)); V += [c - t_ * w, c + t_ * w]; at += [s, s]
                if j: k = q + 2 * j; F += [(k - 2, k - 1, k + 1), (k - 2, k + 1, k)]
    m = L.mat("pana_mare", col, .55, .1, .25, .05); N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; a = N.new("ShaderNodeAttribute"); a.attribute_name = "v"; x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; K.new(a.outputs["Fac"], x.inputs[0]); x.inputs[6].default_value = (*col, 1); x.inputs[7].default_value = (*varf, 1); K.new(x.outputs[2], b.inputs["Base Color"]); K.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .16
    return O.retea("pana_mare", np.array(V), F, m, np.array(at)), L.tube([tuple(cot(u) + np.array((0, 0, .008))) for u in np.linspace(-.10, .92, 16)], .0135, L.mat("pana_cotor", (.92, .84, .66), .4, .3), "pana_cotor", 8)


def lumini(sc, c):
    """Seară: cer de sală întunecat, o lumină mare de sus pe podium, câte una colorată din fiecare parte pe perete și pe cortină."""
    w = bpy.data.worlds.new("sala"); sc.world = w; w.use_nodes = True; g = w.node_tree.nodes["Background"]; g.inputs[0].default_value = (.20, .13, .42, 1); g.inputs[1].default_value = .42
    a = L.light(sc, c, "AREA", 330, (0, -1.6, 6.8), (0, -.2, 0), 2.6, (1.0, .90, .78)); a.data.shape = "DISK"; a.visible_glossy = False
    for x, col, e in ((-4.2, (.30, .45, 1.0), 260), (4.2, (1.0, .32, .55), 230)): q = L.light(sc, c, "AREA", e, (x, -1.8, 4.6), (x * .12, 3.0, 2.4), 2.2, col); q.visible_glossy = False
    return a


def construieste(sc):
    """Întoarce dict(tabela, stele, baloane, becuri = [(x, y, z, raza)])."""
    c = sc.collection; raze(c); cortina(c); P = podea(c); P += arcada(c); r = dict(tabela=Tabela(c), stele=stele(c), baloane=baloane(c), becuri=np.array(P)); r["lum"] = lumini(sc, c); return r
