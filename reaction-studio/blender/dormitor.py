"""Dormitorul lui Blup, noaptea: pat cu tăblia ca un nor, pilotă din petice care se lasă și se umflă, perne, veioză-ciupercă,
fereastră cu lună și ninsoare, perete cu steluțe care strălucesc, raft cu jucării, ghirlandă de beculețe, covor împletit.
Totul e construit din cod. Axa Y negativă vine spre cameră."""
from __future__ import annotations

import math

import numpy as np

import blup as B
import lume as L
import odaie as O

try:
    import bpy
except ImportError:
    bpy = None

F = np.float32
XB, Y0, Y1, ZS = 1.95, -2.55, 2.72, 1.15  # salteaua: jumătatea lățimii, piciorul, capul, fața
SUS = .90  # până unde ajunge pilota trasă
TH = .11  # grosimea pilotei
FER = (-2.30, .92, 3.30, 5.60)  # fereastra: centrul x, jumătate de lățime, jos, sus
NOPT = (-2.62, 1.95)  # noptiera
LAMPA = (-2.72, 2.02, 1.42)  # piciorul veiozei
PET = .62  # latura unui petic
PETICE = ((1.0, .42, .36), (.97, .90, .74), (.36, .78, .66), (1.0, .74, .26), (.42, .68, .96), (.72, .56, .95), (1.0, .60, .70))


# ---------------------------------------------------------------- peretele cu steluțe
def stea5(r, k=.48, n=5):
    """O stea plată, cu vârfuri rotunjite."""
    a = np.linspace(0, 2 * math.pi, 10 * 8, endpoint=False); q = np.abs(((a * n / math.pi) % 2) - 1); R = r * (k + (1 - k) * q ** 1.35); return [(R[i] * math.sin(a[i]), 0, R[i] * math.cos(a[i])) for i in range(len(a))]


def nor(cercuri, jos=-.10, n=120):
    """Conturul unui nor plat: reuniunea unor cercuri (x, z, r), tăiată drept jos."""
    o = []
    for q in np.linspace(0, 2 * math.pi, n, endpoint=False):
        d = np.array([math.sin(q), math.cos(q)]); r = 0.0
        for x, z, R in cercuri:
            b = d @ (x, z); e = b * b - (x * x + z * z - R * R)
            if e > 0: r = max(r, b + math.sqrt(e))
        if d[1] < 0: r = min(r, jos / d[1])
        o.append((r * d[0], 0, r * d[1]))
    return o


def perete(c):
    """Perete albastru-închis, lambriu alb, decupat la fereastră; steluțele sunt lipite pe el și luminează singure."""
    m = L.mat("zugraveala", (.062, .105, .42), .82, 0); x, w, z0, z1 = FER; V, Fc = [], []
    for a, b, p, q in ((-10, x - w, 0, 13), (x + w, 10, 0, 13), (x - w, x + w, 0, z0), (x - w, x + w, z1, 13)): n = len(V); V += [(a, O.YW, p), (b, O.YW, p), (b, O.YW, q), (a, O.YW, q)]; Fc.append((n, n + 1, n + 2, n + 3))
    L.obj(c, "perete", L.mesh("perete", V, Fc, m, smooth=False)); alb = L.mat("lambriu", (.80, .80, .88), .42, .35); L.obj(c, "placa", L.rbox(20, .08, 1.72, alb, .02), (0, O.YW - .04, .86)); L.obj(c, "brau", L.rbox(20, .20, .13, alb, .05), (0, O.YW - .10, 1.76)); pn = L.rbox(1.18, .07, 1.02, alb, .05)
    for i in range(-6, 7): L.obj(c, "panou", pn, (i * 1.44 + .3, O.YW - .10, 1.0))
    rng = np.random.default_rng(3); g = [O.lumina_proprie(f"steluta{i}", col, 1.0) for i, col in enumerate(((1.0, .80, .34), (1.0, .88, .56), (.72, .84, 1.0)))]; P = []; me = {}
    for _ in range(4000):
        px, pz = rng.uniform(-4.6, 4.6), rng.uniform(2.1, 8.6); r = float(rng.choice([.035, .05, .07, .115], p=[.42, .30, .20, .08]))
        if abs(px - x) < w + .55 and z0 - .45 < pz < z1 + .75: continue
        if any(math.hypot(px - a, pz - b) < .23 + 2.2 * (r + q) for a, b, q in P): continue
        P.append((px, pz, r)); i = int(rng.integers(3)); k = (i, r)
        if k not in me: v = stea5(r); me[k] = L.mesh("steluta", v, [tuple(range(len(v)))[::-1]], g[i], smooth=False)
        L.obj(c, "steluta", me[k], (px, O.YW - .012, pz), (0, float(rng.uniform(-.5, .5)), 0))
    return g


# ---------------------------------------------------------------- patul
def pat(c):
    lemn = L.mat("lemn_pat", (.86, .60, .36), .38, .45); alb = L.mat("nor_tablie", (.90, .88, .94), .70, .10, .18, .12); b = alb.node_tree.nodes["Principled BSDF"]; b.inputs["Sheen Weight"].default_value = .35
    # tăblia: un nor moale, tapițat
    n = L.cloud("tablie", [(-1.62, 0, .42, .72), (-.86, 0, .92, .86), (.10, 0, 1.20, .96), (1.02, 0, .86, .84), (1.72, 0, .40, .66), (0, 0, .25, 1.0), (-1.0, 0, .15, .80), (1.0, 0, .15, .80), (-2.05, 0, .02, .42), (2.10, 0, .02, .40)], alb, .05); L.obj(c, "tablie", n, (0, Y1 + .24, ZS + .22), (0, 0, 0), (1, .30, 1))
    L.obj(c, "spate", L.rbox(2 * XB + .30, .20, 1.40, lemn, .08), (0, Y1 + .30, .75))
    for s in (-1, 1): L.obj(c, "lonjeron", L.rbox(.16, Y1 - Y0 + .30, .46, lemn, .07), (s * (XB + .13), (Y0 + Y1) / 2, .66)); L.obj(c, "picior", L.rbox(.26, .26, 1.24, lemn, .10), (s * (XB + .16), Y0 - .20, .62)); L.obj(c, "bumb", L.ball_mesh("bumb", .185, L.mat("bumb", (1.0, .56, .05), .28, .8), 32), (s * (XB + .16), Y0 - .20, 1.36))
    L.obj(c, "tablita", L.rbox(2 * XB + .10, .10, .62, L.mat("noptiera", (.05, .52, .52), .36, .6), .04), (0, Y0 - .19, .70))
    for z in (1.02, .40): L.obj(c, "tablita", L.rbox(2 * XB + .12, .17, .15, lemn, .06), (0, Y0 - .20, z))


def pat_grila(nu, nv, xb, jos, r0=.17):
    """O pânză peste pat: lungimea arcului de-a lungul lățimii. Întoarce x, coborârea la margine și cât e atârnat (0–1)."""
    X1 = xb - r0; S = X1 + r0 * math.pi / 2 + jos; s = np.linspace(-S, S, nu); a = np.clip((np.abs(s) - X1) / r0, 0, math.pi / 2); d = np.maximum(0, np.abs(s) - X1 - r0 * math.pi / 2); x = np.sign(s) * (np.minimum(np.abs(s), X1) + r0 * np.sin(a)); return s, x, -r0 * (1 - np.cos(a)) - d, np.clip(d / .30, 0, 1)


def adancituri(X, Y, G):
    """Cât se lasă salteaua sub fiecare săritor: G = (x, y, adâncime, rază)."""
    z = np.zeros(np.shape(X))
    for x, y, a, w in G:
        if abs(a) > 1e-4: z = z + a * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * w * w))
    return z


def cocoase(X, Y, C):
    """Cine e ascuns sub pilotă: C = (x, y, înălțime, rază)."""
    z = np.zeros(np.shape(X))
    for x, y, h, r in C:
        if h > .01: z = z + (h / (1 + (np.sqrt((X - x) ** 2 + (Y - y) ** 2) / r) ** 4)) ** 5
    return z ** .2


NU, NV = 176, 156
FATA = B.grid_faces(NU, NV)


def pilota(ye=SUS, C=(), G=(), t=0.0, fald=0.0, U=(), T=()):
    """Pilota ca o pânză peste pat: „ye” = marginea de sus (trasă sau strânsă la picioare), cocoașe, adâncituri, falduri; U = valuri
    rotunde care pleacă de unde a căzut ceva (x, y, înălțime, rază, lățime), T = locuri spre care pânza e trasă (x, y, cât, rază)."""
    s, x, dz, at = pat_grila(NU, NV, XB + .07, .52); v = np.linspace(0, 1, NV); LUNG = SUS - Y0 - .06; k = float(np.clip((ye - Y0 - .06) / LUNG, .05, 1.0)); X = np.repeat(x[:, None], NV, 1); Y = (Y0 + .06) + (ye - Y0 - .06) * np.repeat(v[None], NU, 0); S, Vv, A = np.repeat(s[:, None], NV, 1), np.repeat(v[None], NU, 0), np.repeat(at[:, None], NV, 1)
    cu, cv = S / PET, Vv * LUNG / PET; puf = .050 * (np.abs(np.sin(math.pi * cu)) * np.abs(np.sin(math.pi * cv)) + 1e-6) ** .38
    xc = np.clip(X, -XB, XB); z = ZS + TH + puf * (1 - .5 * A) + cocoase(xc, Y, C) + adancituri(xc, Y, G) * (1 - .4 * A)
    for x_, y_, a, r0, l in U: z = z + a * np.exp(-((np.sqrt((xc - x_) ** 2 + (Y - y_) ** 2) - r0) / l) ** 2) * (1 - .6 * A) * np.clip((1 - Vv) * 9, 0, 1)
    st = 1 - k; z = z + (.10 + .62 * st) * st * (.5 - .5 * np.cos(2 * math.pi * 4.3 * Vv + .7 * np.sin(2.1 * X + 1.3) + .5)) * np.clip(Vv * 6, 0, 1) + fald * np.sin(Vv * math.pi) * (.5 + .5 * np.cos(X * .9))
    margine = np.clip((Vv - .885) / .02, 0, 1); z = z + .035 * margine * (3 - 2 * margine) * margine; e = np.clip((Vv - .975) / .025, 0, 1); z = z - (TH + .03) * (1 - np.sqrt(np.clip(1 - e * e, 0, 1)))  # întoarcerea albă de sus, cu muchia rotunjită
    e = np.clip(1 - Vv / .05, 0, 1); z = z - .30 * e * e; z = z + dz[:, None]; X = X + np.sign(X) * A * (.05 + .045 * np.sin(Vv * 21 + 1.2 * np.sign(X)))
    for x_, y_, a, w in T: dx, dy = X - x_, Y - y_; g = a / w * np.exp(-(dx * dx + dy * dy) / (2 * w * w)) * (1 - .8 * A) * np.clip(Vv * 8, 0, 1) * np.clip((1 - Vv) * 9, 0, 1); X, Y = X - dx * g, Y - dy * g
    return np.stack([X, Y, z], -1).reshape(-1, 3), np.stack([cu, cv, Vv], -1).reshape(-1, 3)


MU, MV = 84, 96
FATA_S = B.grid_faces(MU, MV)


def saltea(G=()):
    s, x, dz, at = pat_grila(MU, MV, XB, .42, .22); y = np.linspace(Y0, Y1, MV); X = np.repeat(x[:, None], MV, 1); Y = np.repeat(y[None], MU, 0); z = ZS + adancituri(X, Y, G) * (1 - .5 * at[:, None]) + .012 * np.sin(3.1 * X + 1.7 * np.sin(1.3 * Y)) + dz[:, None]; return np.stack([X, Y, z], -1).reshape(-1, 3)


def mat_petice():
    """Petice de culori moi, fiecare cu modelul lui (simplu, buline, dungi, carouri), cusături și marginea albă de sus."""
    m = bpy.data.materials.new("petice"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .80; b.inputs["Sheen Weight"].default_value = .30; b.inputs["Subsurface Weight"].default_value = .10; b.inputs["Subsurface Scale"].default_value = .05; b.subsurface_method = "BURLEY"
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "uvp"; sp = N.new("ShaderNodeSeparateXYZ"); K.new(at.outputs["Vector"], sp.inputs[0])

    def M(op, *a):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, x in enumerate(a):
            if hasattr(x, "node"): K.new(x, q.inputs[i])
            else: q.inputs[i].default_value = x
        return q.outputs[0]

    def pas(x, a, c): q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Min"].default_value = a; q.inputs["From Max"].default_value = c; K.new(x, q.inputs["Value"]); return q.outputs[0]

    def mix(f, a, c):
        q = N.new("ShaderNodeMix"); q.data_type = "RGBA"; K.new(f, q.inputs[0])
        for x, i in ((a, 6), (c, 7)):
            if hasattr(x, "node"): K.new(x, q.inputs[i])
            else: q.inputs[i].default_value = (*x, 1)
        return q.outputs[2]
    U, V = sp.outputs["X"], sp.outputs["Y"]; iu, iv = M("FLOOR", U), M("FLOOR", V); fu, fv = M("SUBTRACT", U, iu), M("SUBTRACT", V, iv)
    # culoarea: vecinii nu se repetă (pas 1 pe rând, 3 pe coloană, din 7); modelul la întâmplare
    ix = M("DIVIDE", M("ADD", M("FLOORED_MODULO", M("ADD", M("ADD", iu, M("MULTIPLY", iv, 3)), 70), 7), .5), 7); r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; e = r.color_ramp.elements
    while len(e) < 7: e.new(.5)
    for i, col in enumerate(PETICE): e[i].position = i / 7; e[i].color = (*col, 1)
    K.new(ix, r.inputs[0]); col = r.outputs[0]; cb = N.new("ShaderNodeCombineXYZ"); K.new(iu, cb.inputs[0]); K.new(iv, cb.inputs[1]); wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "2D"; K.new(cb.outputs[0], wn.inputs["Vector"]); h = wn.outputs["Value"]
    g = lambda x, k: M("SUBTRACT", M("FRACT", M("MULTIPLY", x, k)), .5); bu, bv = g(fu, 3), g(fv, 3); bul = pas(M("SQRT", M("ADD", M("MULTIPLY", bu, bu), M("MULTIPLY", bv, bv))), .27, .21); du = pas(M("ABSOLUTE", g(fu, 4)), .27, .23); ca = M("MULTIPLY", M("ADD", pas(M("ABSOLUTE", g(fu, 3)), .27, .23), pas(M("ABSOLUTE", g(fv, 3)), .27, .23)), .5)  # noqa: E731
    model = M("ADD", M("ADD", M("MULTIPLY", bul, M("MULTIPLY", M("GREATER_THAN", h, .28), M("LESS_THAN", h, .56))), M("MULTIPLY", du, M("MULTIPLY", M("GREATER_THAN", h, .56), M("LESS_THAN", h, .78)))), M("MULTIPLY", ca, M("GREATER_THAN", h, .78)))
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .42; hs.inputs["Value"].default_value = 1.18; K.new(col, hs.inputs["Color"]); col = mix(model, col, hs.outputs[0])
    d = M("MINIMUM", M("MINIMUM", fu, M("SUBTRACT", 1, fu)), M("MINIMUM", fv, M("SUBTRACT", 1, fv))); hs2 = N.new("ShaderNodeHueSaturation"); hs2.inputs["Value"].default_value = .62; K.new(col, hs2.inputs["Color"]); col = mix(pas(d, .030, .008), col, hs2.outputs[0])
    lat = M("ABSOLUTE", M("SUBTRACT", M("FRACT", M("MULTIPLY", U, 2)), .5)); alb = mix(pas(lat, .20, .16), (.93, .92, .97), (.99, .70, .74)); col = mix(pas(sp.outputs["Z"], .880, .890), col, alb); K.new(col, b.inputs["Base Color"]); return m


def perna(w, d, h, m, bord, nume="perna"):
    """Pernă moale: umflată la mijloc, cu colțurile trase și un șnur pe margine."""
    n = 46; u = np.linspace(-1, 1, n); u = np.sign(u) * np.abs(u) ** .75; Uu, Vv = np.meshgrid(u, u, indexing="ij"); x = w / 2 * Uu * (1 - .10 * (1 - Vv ** 2) * Uu ** 2); y = d / 2 * Vv * (1 - .10 * (1 - Uu ** 2) * Vv ** 2); z = h / 2 * (np.clip(1 - np.abs(Uu) ** 3.2, 0, 1) * np.clip(1 - np.abs(Vv) ** 3.2, 0, 1)) ** .46
    V = np.vstack([np.stack([x, y, z], -1).reshape(-1, 3), np.stack([x, y, -z], -1).reshape(-1, 3)]); f = B.grid_faces(n, n); Fc = np.vstack([f, f[:, ::-1] + n * n]); me = bpy.data.meshes.new(nume); B.set_mesh(me, V, Fc); me.materials.append(m)
    e = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, n)] + [(i, n - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(n - 2, 0, -1)]; sn = L.tube([(x[i, j], y[i, j], 0) for i, j in e], .030, bord, "snur_perna", 8, closed=True); return me, sn


def pana_moale(m):
    """O pană: frunză îngustă, arcuită, cu nervură."""
    V, Fc = [], []; n = 14
    for i in range(n):
        t = i / (n - 1); w = .115 * math.sin(math.pi * min(1.0, t * 1.02 + .06)) ** .7 * (1 - .25 * t); y = (t - .5) * .56; z = .10 * (t - .5) ** 2 * 4
        V += [(-w, y - .05 * abs(w) * 6, z + .035), (-w * .5, y, z + .008), (0, y + .012, z), (w * .5, y, z + .008), (w, y - .05 * abs(w) * 6, z + .035)]
    for i in range(n - 1): Fc += [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for j in range(4)]
    return L.mesh("pana", V, Fc, m)


# ---------------------------------------------------------------- în jurul patului
def noptiera(c):
    """Noptieră cu sertarul de sus deschis (în el doarme cineva) și veioza-ciupercă."""
    m = L.mat("noptiera", (.05, .52, .52), .36, .6); i_ = L.mat("sertar", (.80, .52, .28), .5, .2); au = L.mat("bumb", (1.0, .56, .05), .28, .8); x, y = NOPT
    L.obj(c, "noptiera", L.rbox(1.10, 1.0, .10, m, .04), (x, y, 1.37)); L.obj(c, "noptiera", L.rbox(1.02, .92, .62, m, .05), (x, y, .36))
    for s in (-1, 1): L.obj(c, "noptiera", L.rbox(.07, .92, .70, m, .02), (x + s * .475, y, 1.0))
    L.obj(c, "noptiera", L.rbox(.95, .06, .70, m, .02), (x, y + .42, 1.0)); L.obj(c, "noptiera", L.rbox(.86, .06, .26, i_, .03), (x, y - .47, .36)); L.obj(c, "buton", L.ball_mesh("butonas", .055, au, 20), (x, y - .53, .36))
    # sertarul tras spre cameră
    yf = y - 1.12; L.obj(c, "sertar", L.rbox(.90, .07, .46, m, .035), (x, yf, .90)); L.obj(c, "buton", L.ball_mesh("butonas", .055, au, 20), (x, yf - .06, .92)); L.obj(c, "sertar", L.rbox(.84, 1.0, .05, i_, .015), (x, yf + .50, .72))
    for s in (-1, 1): L.obj(c, "sertar", L.rbox(.05, 1.0, .34, i_, .02), (x + s * .41, yf + .50, .88))
    # veioza
    al = L.mat("ciuperca_picior", (.95, .90, .82), .40, .4); X, Y, Z = LAMPA; pr = [(.001, 0), (.17, 0), (.19, .03), (.15, .10), (.105, .24), (.10, .40), (.13, .52), (.001, .53)]; n = 40; V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in pr for i in range(n)]
    L.obj(c, "ciuperca", L.mesh("ciuperca_p", V, [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(pr) - 1) for i in range(n)], al), (X, Y, Z))
    cap = bpy.data.materials.new("ciuperca_cap"); cap.use_nodes = True; N, K = cap.node_tree.nodes, cap.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .25; b.inputs["Coat Weight"].default_value = .6; vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 3.2; vo.inputs["Randomness"].default_value = .55; tc = N.new("ShaderNodeTexCoord"); K.new(tc.outputs["Object"], vo.inputs["Vector"])
    s = N.new("ShaderNodeMapRange"); s.interpolation_type = "SMOOTHSTEP"; s.inputs["From Min"].default_value = .30; s.inputs["From Max"].default_value = .26; K.new(vo.outputs["Distance"], s.inputs["Value"]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(s.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (1.0, .22, .08, 1); mx.inputs[7].default_value = (1.0, .86, .66, 1); K.new(mx.outputs[2], b.inputs["Base Color"]); K.new(mx.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.15; b.name = "BSDF"; cap.cycles.emission_sampling = "NONE"
    pr = [(.001, .36), (.20, .335), (.36, .25), (.445, .12), (.45, .04), (.40, -.01), (.30, .02), (.12, .05), (.001, .05)]; V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in pr for i in range(n)]; o = L.obj(c, "ciuperca", L.mesh("ciuperca_c", V, [(a * n + i, (a + 1) * n + i, (a + 1) * n + (i + 1) % n, a * n + (i + 1) % n) for a in range(len(pr) - 1) for i in range(n)], cap), (X, Y, Z + .50)); q = o.modifiers.new("s", "SUBSURF"); q.levels = q.render_levels = 1
    return cap


def raft(c):
    """Raft cu jucării, în dreapta: robotul, cărți, o minge, un cactus."""
    import robot as RB
    lemn = L.mat("lemn_pat", (.86, .60, .36), .38, .45); x, y = 2.55, O.YW - .42
    for z, lat in ((3.42, 2.3), (5.05, 1.9)):
        L.obj(c, "raft", L.rbox(lat, .72, .11, lemn, .04), (x, y, z))
        for s in (-1, 1): L.obj(c, "consola", L.rbox(.09, .50, .26, lemn, .035), (x + s * (lat / 2 - .28), y + .08, z - .18))
    r = RB.Robot(c); r.pose(dict(x=x - .48, y=y - .02, z=3.475, k=.78, rz=.16, lx=-.35, lz=-.2, aL=(-.66, -.10, .20), aR=(.70, -.14, .66), b0=1.2, b1=1.2, b2=1.2, gura=.6, ant=1.0)); px = x + .32
    for w, h, col, inc in ((.17, .78, (1.0, .30, .24), 0), (.13, .90, (.98, .70, .16), 0), (.20, .70, (.20, .62, .58), 0), (.14, .84, (.55, .38, .92), -.16)): L.obj(c, "carte", L.rbox(w, .52, h, L.mat("carte" + str(col), col, .5, .3), .025), (px + w / 2 + (.07 if inc else 0), y, 3.475 + h / 2), (0, inc, 0)); px += w + .015
    # sus: minge în dungi, cactus în ghiveci, o casă-lumină
    mg = L.mat("minge", (1.0, .30, .30), .25, .9); N, K = mg.node_tree.nodes, mg.node_tree.links; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Object"], sp.inputs[0]); at = N.new("ShaderNodeMath"); at.operation = "ARCTAN2"; K.new(sp.outputs["X"], at.inputs[0]); K.new(sp.outputs["Y"], at.inputs[1]); q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY_ADD"; q.inputs[1].default_value = 1 / (2 * math.pi); q.inputs[2].default_value = .5; K.new(at.outputs[0], q.inputs[0])
    rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"; e = rp.color_ramp.elements; cl = ((1.0, .24, .20), (.95, .93, .90), (.10, .55, .80), (.95, .93, .90), (1.0, .66, .10), (.95, .93, .90))
    while len(e) < 6: e.new(.5)
    for i, k in enumerate(cl): e[i].position = i / 6; e[i].color = (*k, 1)
    K.new(q.outputs[0], rp.inputs[0]); K.new(rp.outputs[0], N["Principled BSDF"].inputs["Base Color"]); L.obj(c, "minge", L.ball_mesh("minge", .36, mg, 48), (x - .48, y - .05, 5.105 + .36), (.5, .35, .4))
    gh = L.mat("ghiveci_c", (1.0, .50, .34), .5, .3); vd = L.mat("cactus", (.10, .48, .20), .55, .2); L.obj(c, "ghiveci", L.rbox(.42, .42, .30, gh, .07), (x + .36, y - .02, 5.105 + .15)); L.obj(c, "cactus", L.ball_mesh("cactus", 1, vd, 32), (x + .36, y - .02, 5.105 + .56), (0, 0, 0), (.17, .17, .34)); L.obj(c, "cactus", L.ball_mesh("cactus", 1, vd, 32), (x + .55, y - .02, 5.105 + .58), (0, .5, 0), (.075, .075, .15)); L.obj(c, "floare_c", L.ball_mesh("floare_c", .065, L.mat("floare_c", (1.0, .35, .55), .4, .3), 16), (x + .36, y - .02, 5.105 + .92))
    return r


def ghirlanda(c):
    """Fir cu beculețe calde, prins de perete în trei cuie."""
    m = O.lumina_proprie("beculet", (1.0, .66, .26), 2.6); me = L.ball_mesh("beculet", .062, m, 16); P = []
    for a, b, q in (((-4.6, 7.15), (-.75, 6.55), .55), ((-.75, 6.55), (2.1, 6.75), .50), ((2.1, 6.75), (5.0, 7.3), .5)):
        for t in np.linspace(0, 1, 30, endpoint=False): P.append((a[0] + (b[0] - a[0]) * t, O.YW - .10, a[1] + (b[1] - a[1]) * t - 4 * q * t * (1 - t)))
    L.obj(c, "fir", L.tube(P, .014, L.mat("fir_g", (.10, .10, .22), .6, 0), "fir_g", 6)); O_ = []
    for i in range(1, len(P), 4): O_.append(L.obj(c, "beculet", me, (P[i][0], P[i][1] - .02, P[i][2] - .075), (0, 0, 0), (1, 1, 1.25)))
    return m


def afara(c):
    """Prin geam: cer de noapte, lună plină, dealuri albe și căsuțe cu lumina aprinsă."""
    O.FER = FER; O.cer_de_seara(c)
    for o in list(c.objects):
        if o.name.startswith("luna"): o.location = (-4.60, 21, 5.35); o.scale = (.98,) * 3
    return O.ninsoare(c, 80)


def pe_perete(x, z, y):
    """Punctul de la adâncimea y care, văzut din lumina de pe hol, cade pe perete la (x, z)."""
    k = (y - HOL[1]) / (O.YW - HOL[1]); return HOL[0] + (x - HOL[0]) * k, HOL[2] + (z - HOL[2]) * k


def usa(sc, c):
    """Lumina din hol: un reflector mic, departe în spatele camerei, și trei „foi” care lasă să treacă doar deschizătura ușii.
    Umbra părintelui (un Blup mare, cu mâinile în șold și scufie de noapte) cade pe perete din lumina asta."""
    l = bpy.data.lights.new("hol", "SPOT"); l.energy = 0; l.color = (1.0, .78, .48); l.spot_size = math.radians(40); l.spot_blend = .1; l.shadow_soft_size = .035; o = bpy.data.objects.new("hol", l); c.objects.link(o); o.location = HOL; o.rotation_euler = (L.Vector((0, 1.5, 2.6)) - L.Vector(HOL)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; o.visible_glossy = False
    lp = l.copy(); w = bpy.data.objects.new("hol_perete", lp); c.objects.link(w); w.location, w.rotation_euler = o.location, o.rotation_euler; w.visible_camera = w.visible_glossy = False; pr = bpy.data.collections.new("hol_perete"); [pr.objects.link(q) for q in c.objects if q.name.split(".")[0] in ("perete", "lambriu", "panou")]; w.light_linking.receiver_collection = pr  # peretele e închis la culoare: primește mai mult, ca umbra să se citească
    neg = L.mat("neagra", (0, 0, 0), 1, 0); f = []
    for i in range(3): q = L.obj(c, "foaie_usa", L.mesh("foaie_usa", [(-14, 0, -14), (14, 0, -14), (14, 0, 14), (-14, 0, 14)], [(0, 1, 2, 3)], neg), (0, -21, 5)); f.append(q)
    f[2].location = (0, -21, pe_perete(0, 7.15, -21)[1] + 14)  # pragul de sus al ușii
    p = B.Pose(fata=(0, 0, 0)); p.brat = [(s, np.array([(s * .86, 0, 1.34), (s * 1.50, 0, 1.30), (s * 2.02, 0, .98), (s * 1.66, 0, .52), (s * .98, 0, .36)]), np.array([.15, .135, .14, .135, .19]), ()) for s in (-1, 1)]; v, fc = B.build_body(p, .04)[:2]; me = bpy.data.meshes.new("umbra"); B.set_mesh(me, v, fc); me.materials.append(neg); u = L.obj(c, "umbra", me, (0, 0, -60)); f.append(u)
    # scufia: un con moale, făcut din bile tot mai mici, care se lasă într-o parte, cu moț; borul și halatul
    P = np.array([(-.05, 1.78, .56), (-.02, 2.05, .47), (.10, 2.36, .37), (.36, 2.63, .27), (.72, 2.70, .19), (1.02, 2.52, .13), (1.16, 2.24, .08)]); bila = L.ball_mesh("mot", 1, neg, 24); parti = [((x, 0, z), (r, .1, r)) for x, z, r in (np.array([np.interp(v, np.arange(len(P)), P[:, k]) for k in range(3)]) for v in np.linspace(0, len(P) - 1, 34))] + [((1.18, 0, 2.06), (.22, .1, .22)), ((-.05, 0, 1.74), (.74, .2, .13))]
    for lo, sl in parti: q = L.obj(c, "umbra_p", bila, lo, (0, 0, 0), sl); q.parent = u; f.append(q)
    q = L.obj(c, "umbra_p", L.mesh("halat", [(-.98, 0, .55), (.98, 0, .55), (1.20, 0, -.4), (1.75, 0, -4), (-1.75, 0, -4), (-1.20, 0, -.4)], [(0, 1, 2, 3, 4, 5)], neg, smooth=False)); q.parent = u; f.append(q)
    for q in f: q.visible_camera = q.visible_glossy = q.visible_diffuse = False
    return (o, w), f[:3], u


HOL = (2.2, -26.0, 7.2)


def lumini(sc, c):
    """Noapte blândă: albastru de la geam, portocaliu de la veioză, o lumină mare și moale din față ca să se vadă culorile."""
    w = bpy.data.worlds.new("noapte"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.46, .52, 1.0, 1); bg.inputs[1].default_value = .42
    a = L.light(sc, c, "AREA", 430, (-3.6, -8.2, 7.6), (0, .2, 1.4), 4.2, (1.0, .90, .84)); a.data.shape = "DISK"
    b = L.light(sc, c, "AREA", 230, (FER[0] + .1, O.YW + .6, 4.7), (.3, -1.0, 1.2), 1.9, (.40, .56, 1.0)); b.data.shape = "SQUARE"
    d = L.light(sc, c, "AREA", 58, (LAMPA[0] + .1, LAMPA[1] - .35, LAMPA[2] + .95), (LAMPA[0] + 1.6, LAMPA[1] - 1.0, 1.0), .7, (1.0, .52, .18)); d.data.shape = "DISK"; d.visible_glossy = False
    e = L.light(sc, c, "AREA", 26, (LAMPA[0], O.YW - .55, 2.75), (LAMPA[0] + .1, O.YW, 2.9), .5, (1.0, .55, .20)); e.data.shape = "DISK"; e.visible_glossy = False
    return dict(fata=a, luna=b, lampa=d, halou=e, cer=bg)


def jucarii(c):
    """Pe covor: turnul din inele și două cuburi. Pe tăblița patului: nori, lună și stele pictate."""
    lm = L.mat("lemn_pat", (.86, .60, .36), .38, .45); x, y = -1.42, -3.86; z = .09; L.obj(c, "turn", L.rbox(.50, .50, .08, lm, .035), (x, y, z + .04)); z += .08
    for r, col in ((.180, (.32, .05, .84)), (.160, (.004, .11, .74)), (.140, (.30, .78, .02)), (.120, (1.0, .60, .008)), (.100, (1.0, .20, .008))): q = .070; L.obj(c, "inel", L.torus(r, q, L.mat(f"inel{r}", col, .22, .9), f"inel{r}"), (x, y, z + q)); z += 2 * q - .012
    L.obj(c, "varf", L.ball_mesh("varf", .092, L.mat("varf", (.90, .012, .018), .2, .9), 32), (x, y, z + .072)); z0 = .09
    for (px, py, r, a, col) in ((1.40, -4.02, .40, .35, (.10, .60, .62)), (1.78, -3.62, .34, -.3, (1.0, .62, .10))):
        L.obj(c, "cub", L.rbox(r, r, r, L.mat("cub" + str(col), col, .35, .6), .05), (px, py, z0 + r / 2), (0, 0, a)); v = stea5(r * .30); m = L.mat("cub_stea", (.98, .95, .88), .4, .4)
        for q in (0, math.pi / 2, -math.pi / 2): w = a + q; L.obj(c, "cub_stea", L.mesh("cub_stea", v, [tuple(range(len(v)))[::-1]], m, smooth=False), (px + math.sin(w) * (r / 2 + .004), py - math.cos(w) * (r / 2 + .004), z0 + r / 2), (0, 0, w))
    al = L.mat("pictat_alb", (.95, .95, 1.0), .45, .3); ga = L.mat("pictat_galben", (1.0, .66, .10), .4, .4); yf = Y0 - .19 - .055
    for px, k in ((-1.08, 1.0), (1.14, .88)): v = [(x * k, y, z * k) for x, y, z in nor(((-.27, -.01, .115), (-.10, .07, .135), (.09, .10, .165), (.26, .03, .125), (0, 0, .11)), -.11)]; L.obj(c, "nor_p", L.mesh("nor_p", v, [tuple(range(len(v)))[::-1]], al, smooth=False), (px, yf - .003, .70))
    a = np.linspace(math.radians(55), math.radians(305), 40); ext = [(.20 * math.cos(q), 0, .20 * math.sin(q)) for q in a]; b = np.linspace(math.radians(276.9), math.radians(83.1), 40); inn = [(.095 + .165 * math.cos(q), 0, .165 * math.sin(q)) for q in b]; n = 40; V = ext + inn; L.obj(c, "luna_p", L.mesh("luna_p", V, [(i, i + 1, 2 * n - 2 - i, 2 * n - 1 - i) for i in range(n - 1)], ga, smooth=False), (0, yf - .004, .71), (0, .5, 0))
    for px, pz, r in ((-.44, .80, .065), (.42, .62, .085), (-1.66, .60, .06), (1.70, .80, .07), (.60, .85, .045), (-.40, .57, .045)): v = stea5(r); L.obj(c, "stea_p", L.mesh("stea_p", v, [tuple(range(len(v)))[::-1]], ga, smooth=False), (px, yf - .004, pz))


def camera_goala(sc):
    """Toată camera, fără personaje. Întoarce ce se mișcă."""
    c = sc.collection; O.FER = FER; L.mat("perdea", (1.0, .60, .16), .75, .05, .25, .08); L.mat("snur", (.93, .92, .97), .3, .6); r = dict(stele=perete(c)); O.podea(c); r["fulgi"] = afara(c); O.fereastra(c); O.covor(c, 0, -4.35, ((.90, .30, .28), (.94, .86, .74), (.10, .50, .52), (1.0, .66, .20), (.94, .86, .74))); pat(c); r["veioza"] = noptiera(c); r["robot"] = raft(c); r["becuri"] = ghirlanda(c); r["lum"] = lumini(sc, c); r["hol"], r["foi"], r["umbra"] = usa(sc, c)
    ms = L.mat("cearsaf", (.84, .86, .96), .78, 0, .10, .06); me = bpy.data.meshes.new("saltea"); me.materials.append(ms); r["saltea"] = L.obj(c, "saltea", me); me = bpy.data.meshes.new("pilota"); me.materials.append(mat_petice()); r["pilota"] = L.obj(c, "pilota", me)
    pa = L.mat("perna_alba", (.90, .89, .95), .75, 0, .15, .10); r["perne"] = []
    for s, bd in ((-1, (1.0, .56, .10)), (1, (.98, .36, .44))):
        a, b = perna(1.86, 1.16, .52, pa, L.mat("bord" + str(s), bd, .5, .2)); e = bpy.data.objects.new("perna", None); c.objects.link(e); e.rotation_mode = "ZYX"
        for q in (a, b): o = L.obj(c, "perna_p", q); o.parent = e
        r["perne"].append((e, s))
    a, b = perna(1.62, 1.12, .64, L.mat("perna_miere", (1.0, .52, .06), .72, 0, .15, .08), L.mat("bord_m", (.98, .30, .30), .5, .2), "perna_m"); e = bpy.data.objects.new("perna_m", None); c.objects.link(e); r["pernuta"] = e
    for q in (a, b): o = L.obj(c, "perna_m", q); o.parent = e
    jucarii(c); return r
