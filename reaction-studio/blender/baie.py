"""Baia lui Blup, construită din cod: cadă albă cu picioare aurii, apă albastră cu valuri, spumă, baloane de săpun, perete de
faianță, geam rotund cu ninsoare, raft cu sticluțe, prosop, covoraș. Axa Y negativă vine spre cameră."""
from __future__ import annotations

import math

import numpy as np

import blup as B
import lume as L
import odaie as O

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

F = np.float32
A0, B0, NE = 2.30, 1.22, 2.35  # marginea căzii: jumătate din lungime și din adâncime, cât de „pătrat” e ovalul
ZR = 1.525  # vârful marginii
FUND = .47  # fundul căzii
YW = 2.55  # peretele din spate
GEAM = (-1.42, 4.72, .74)  # geamul rotund: x, z, raza
ALBASTRU = (.004, .235, .80)
AUR = (1.0, .52, .09)


# ---------------------------------------------------------------- cada
def oval(a, k=1.0, off=0.0):
    """Punctul de pe marginea căzii la unghiul a: k = cât din oval, off = cât în afară."""
    c, s = np.cos(a), np.sin(a); x, y = A0 * np.sign(c) * np.abs(c) ** (2 / NE), B0 * np.sign(s) * np.abs(s) ** (2 / NE)
    nx, ny = np.sign(c) * np.abs(c) ** (2 - 2 / NE) / A0, np.sign(s) * np.abs(s) ** (2 - 2 / NE) / B0; l = np.hypot(nx, ny) + 1e-9; return x * k + nx / l * off, y * k + ny / l * off


def kin(z): return np.interp(z, (.45, .50, .62, .85, 1.10, 1.36, 1.50), (.45, .70, .84, .90, .93, .945, .955))  # interiorul căzii la înălțimea z


def in_cada(X, Y, Z, strans=1.0, peste=.42, umple=0.0):
    """Ce e sub margine încape în cadă; ce e deasupra se revarsă moale peste ea, ca o brioșă. umple: cât se lățește jos, până la capete."""
    if umple: jo = np.clip((1.75 - Z) / .7, 0, 1); X = X * (1 + umple * jo * jo * (3 - 2 * jo))
    zr = np.minimum(Z, 1.5); k = kin(zr) - .035; r = (np.abs(X / (A0 * k)) ** NE + np.abs(Y / (B0 * k)) ** NE) ** (1 / NE); m = .74; s = np.where(r > m, m + (1 - m) * (1 - np.exp(-(r - m) / (1 - m))), r) / np.maximum(r, 1e-6)
    w = np.clip((ZR - .02 + peste - Z) / peste, 0, 1); w = w * w * (3 - 2 * w) * strans; q = 1 - w * (1 - s); return X * q, Y * q


def cada(c):
    """Cadă de sticlă, cu marginea și fundul de porțelan și labe aurii: prin ea se vede apa cum scade și cum se umple jeleul."""
    alb = L.mat("email", (.92, .90, .87), .20, .8); aur = L.mat("aur_baie", AUR, .24, .9); aur.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .55; a = np.linspace(0, 2 * math.pi, 144, endpoint=False)

    def coaja(nume, R, m): V = np.vstack([np.stack([*oval(a, k, o), np.full(144, z)], -1) for k, o, z in R]); me = bpy.data.meshes.new(nume); B.set_mesh(me, V, B.grid_faces(len(R), 144, True)); me.materials.append(m); return L.obj(c, nume, me)
    r = .098; coaja("margine", [(1.0, .02 + r * math.cos(q), 1.432 + r * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 25)], alb); coaja("fund", [(.02, 0, .255), (.50, 0, .255), (.64, 0, .275), (.72, 0, .32), (.745, 0, .38), (.74, 0, .435), (.70, 0, .465), (.55, 0, .46), (.02, 0, .455)], alb); coaja("sticla_cada", PROFIL, mat_sticla())
    lum = O.lumina_proprie("reflex", (1, 1, 1), 1.0); N, K = lum.node_tree.nodes, lum.node_tree.links; out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); s0 = out.inputs[0].links[0].from_socket; tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .62; K.new(tr.outputs[0], mx.inputs[1]); K.new(s0, mx.inputs[2]); K.new(mx.outputs[0], out.inputs[0])
    for a0, la, z0, z1 in ((-2.13, .055, .66, 1.24), (-2.005, .020, .74, 1.20), (-1.02, .030, .80, 1.22)):  # reflexe pe sticlă
        V = []; nu, nv = 22, 7
        for i in range(nu):
            z = z0 + (z1 - z0) * i / (nu - 1); w = la * math.sqrt(max(.02, 1 - (2 * i / (nu - 1) - 1) ** 4)); k = float(np.interp(z, [q[2] for q in PROFIL], [q[0] for q in PROFIL]))
            for j in range(nv): x, y = oval(a0 + w * (2 * j / (nv - 1) - 1), k, .012); V.append((float(x), float(y), z))
        L.obj(c, "reflex", L.mesh("reflex", V, [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv - 1)], lum))
    for sx in (-1, 1):
        for sy in (-1, 1):  # labele aurii
            P = [(sx * 1.18, sy * .56, .40), (sx * 1.40, sy * .70, .44), (sx * 1.58, sy * .82, .38), (sx * 1.62, sy * .84, .24), (sx * 1.66, sy * .88, .13)]; q = np.array([[np.interp(t, np.arange(5), [p[k] for p in P]) for k in range(3)] for t in np.linspace(0, 4, 22)]); L.obj(c, "laba", L.tube(q, .085, aur, "laba", 14)); L.obj(c, "laba", L.ball_mesh("laba_b", .145, aur, 28), (sx * 1.68, sy * .90, .145))
    return alb, aur


PROFIL = [(.70, 0, .42), (.775, 0, .47), (.845, 0, .58), (.89, 0, .72), (.922, 0, .88), (.945, 0, 1.06), (.962, 0, 1.24), (.975, 0, 1.40)]  # peretele de sticlă


def mat_sticla():
    """Sticlă de jucărie: limpede la mijloc, albăstruie și lucioasă pe margini."""
    m = bpy.data.materials.new("sticla_cada"); N, K = B.nodes(m); b = N["Principled BSDF"]; out = N["Material Output"]; b.inputs["Base Color"].default_value = (.72, .92, 1.0, 1); b.inputs["Roughness"].default_value = .05; b.inputs["Coat Weight"].default_value = 1; b.inputs["Emission Color"].default_value = (.70, .92, 1.0, 1); b.inputs["Emission Strength"].default_value = .22
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = .25; mr.inputs["From Max"].default_value = .95; mr.inputs["To Min"].default_value = .05; mr.inputs["To Max"].default_value = .72; K.new(lw.outputs["Facing"], mr.inputs["Value"])
    tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.93, .985, 1.0, 1); mx = N.new("ShaderNodeMixShader"); K.new(mr.outputs[0], mx.inputs[0]); K.new(tr.outputs[0], mx.inputs[1]); K.new(b.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], out.inputs[0]); return m


# ---------------------------------------------------------------- apa
NR, NA, NZ = 40, 132, 16
_u = np.linspace(1, 0, NR) ** .85; _a = np.linspace(0, 2 * math.pi, NA, endpoint=False)
FATA_APA = B.grid_faces(NZ + NR, NA, True)


def apa(z, val):
    """Toată apa din cadă, până la nivelul z: peretele de lângă sticlă, apoi fața ei. val(x, y) = cât se ridică valul."""
    V = []; k1 = float(kin(z)) + .004; X, Y = oval(_a, k1); w = val(X, Y)
    for i in range(NZ): u = i / NZ; zi = FUND + (z - FUND) * u; x, y = oval(_a, float(kin(zi)) + .004); V.append(np.stack([x, y, zi + w * u ** 3], -1))
    for u in _u: x, y = X * u, Y * u; V.append(np.stack([x, y, z + val(x, y)], -1))
    return np.concatenate(V)


def mat_apa(nume="apa", cul=ALBASTRU, lum=.16, plin=1.0):
    """Apă de desen animat: albastră, lucioasă. plin < 1: se vede puțin prin ea (corpul din apă, ca printr-o sticlă albastră)."""
    m = bpy.data.materials.new(nume); N, K = B.nodes(m); b = N["Principled BSDF"]; out = N["Material Output"]; lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .30
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*cul, 1); mx.inputs[7].default_value = (.10, .60, 1.0, 1); K.new(lw.outputs["Facing"], mx.inputs[0]); K.new(mx.outputs[2], b.inputs["Base Color"]); K.new(mx.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = lum; b.inputs["Roughness"].default_value = .07; b.inputs["Coat Weight"].default_value = .6; b.inputs["Coat Roughness"].default_value = .03
    if plin < 1:
        mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = .15; mr.inputs["From Max"].default_value = .85; mr.inputs["To Min"].default_value = plin; mr.inputs["To Max"].default_value = min(1.0, plin + .35); K.new(lw.outputs["Facing"], mr.inputs["Value"]); tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.42, .78, 1.0, 1); ms = N.new("ShaderNodeMixShader"); K.new(mr.outputs[0], ms.inputs[0]); K.new(tr.outputs[0], ms.inputs[1]); K.new(b.outputs[0], ms.inputs[2]); K.new(ms.outputs[0], out.inputs[0])
    return m


# ---------------------------------------------------------------- spuma și baloanele
def topite(nume, bile, m, h=.03, k=.035, baza=None):
    """Bile lipite puțin una de alta (spumă). baza = sub ce înălțime se taie."""
    q = np.array(bile, F); lo, hi = (q[:, :3] - q[:, 3:4]).min(0) - 3 * h, (q[:, :3] + q[:, 3:4]).max(0) + 3 * h; ax = [np.arange(a, b, h, dtype=F) for a, b in zip(lo, hi)]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); d = np.full(X.shape, 9.0, F)
    for x, y, z, r in q: d = B.smin(d, np.sqrt((X - x) ** 2 + (Y - y) ** 2 + (Z - z) ** 2) - r, k)
    if baza is not None: d = np.maximum(d, baza - Z)
    v, f = B.polygonise(d, np.array([a[0] for a in ax], F), h, 1); me = bpy.data.meshes.new(nume); B.set_mesh(me, v, f); me.materials.append(m); return me


def mat_spuma():
    m = L.mat("spuma", (.93, .945, .98), .42, .35, .35, .07); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.88, .93, 1.0, 1); b.inputs["Emission Strength"].default_value = .24; return m


def smoc_spuma(seed, m, R=.30, n=30, r=(.055, .15), h=.026, nalt=.62):
    """O movilă de spumă: bile mari jos, mici deasupra și pe margini."""
    g = np.random.default_rng(seed); o = [(0, 0, 0, .55 * R)]
    for i in range(n):
        a, u = g.uniform(0, 6.283), math.sqrt(g.uniform(0, 1)); x, y = R * u * math.cos(a), R * u * math.sin(a); z = nalt * R * math.sqrt(max(0.0, 1 - u * u)) * g.uniform(.55, 1.05); o.append((x, y, z, g.uniform(*r) * (1.15 - .55 * u) * R / .30))
    return topite(f"smoc_sp{seed}", o, m, h * R / .30, .03, -.10)


def mat_balon():
    """Balon de săpun: aproape nevăzut la mijloc, cu margini care schimbă culoarea și o fereastră de lumină."""
    m = bpy.data.materials.new("balon"); N, K = B.nodes(m); N.remove(N["Principled BSDF"]); out = N["Material Output"]; lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; tc = N.new("ShaderNodeTexCoord")
    no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.3; no.inputs["Detail"].default_value = 1; no.inputs["Distortion"].default_value = 1.2; K.new(tc.outputs["Object"], no.inputs["Vector"]); ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 1.5; K.new(lw.outputs["Facing"], ad.inputs[0]); K.new(no.outputs["Fac"], ad.inputs[2]); fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; K.new(ad.outputs[0], fr.inputs[0])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = 0, (1.0, .30, .62, 1); e[1].position, e[1].color = 1, (1.0, .30, .62, 1)
    for p, q in ((.25, (1.0, .80, .30, 1)), (.5, (.35, 1.0, .72, 1)), (.75, (.30, .62, 1.0, 1))): e.new(p).color = q
    K.new(fr.outputs[0], r.inputs[0]); em = N.new("ShaderNodeEmission"); em.inputs[1].default_value = 1.0; K.new(r.outputs[0], em.inputs[0]); tr = N.new("ShaderNodeBsdfTransparent"); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = .38; mr.inputs["From Max"].default_value = .93; mr.inputs["To Min"].default_value = .05; mr.inputs["To Max"].default_value = .80; K.new(lw.outputs["Facing"], mr.inputs["Value"])
    mx = N.new("ShaderNodeMixShader"); K.new(mr.outputs[0], mx.inputs[0]); K.new(tr.outputs[0], mx.inputs[1]); K.new(em.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], out.inputs[0]); m.cycles.emission_sampling = "NONE"; return m


def balon_mesh(m):
    """Sfera subțire și două pete de lumină lipite de ea (sus-stânga, jos-dreapta)."""
    me = L.ball_mesh("balon", 1, m, 48); lum = O.lumina_proprie("sclipire", (1.0, 1.0, 1.0), 1.15); V, Fc = [], []
    for (az, el), (w, h) in (((-38, 34), (17, 11)), ((40, -36), (8, 5))):
        n0 = len(V); nu, nv = 9, 7
        for i in range(nu):
            for j in range(nv): a, e = math.radians(az + w * (i / (nu - 1) - .5) * 2 * math.sqrt(max(.05, 1 - (2 * j / (nv - 1) - 1) ** 2 * .75))), math.radians(el + h * (2 * j / (nv - 1) - 1)); V.append((1.012 * math.sin(a) * math.cos(e), -1.012 * math.cos(a) * math.cos(e), 1.012 * math.sin(e)))
        Fc += [(n0 + i * nv + j, n0 + (i + 1) * nv + j, n0 + (i + 1) * nv + j + 1, n0 + i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]
    return me, L.mesh("sclipire", V, Fc, lum)


# ---------------------------------------------------------------- pereții, podeaua
def faianta(c):
    """Plăci rotunjite, fiecare cu nuanța ei, un rând de brâu, apoi peretele zugrăvit cu cerculețe ca niște baloane."""
    m = L.mat("faianta", (.055, .43, .47), .20, .9, 0, .1, .16); me = L.rbox(.445, .07, .445, m, .035, "placa", 3); fuga = L.mat("fuga", (.60, .76, .74), .8, 0); L.obj(c, "fuga", L.rbox(16, .05, 3.40, fuga, .01), (0, YW + .02, 1.70))
    for i in range(-14, 15):
        for j in range(7): L.obj(c, "placa", me, (i * .47, YW - .035, .22 + j * .47))
    cr = L.mat("brau_crem", (.92, .80, .60), .25, .8); co = L.mat("brau_coral", (1.0, .22, .13), .25, .9); L.obj(c, "brau", L.rbox(16, .13, .10, cr, .04), (0, YW - .06, 3.42)); L.obj(c, "brau", L.rbox(16, .13, .10, cr, .04), (0, YW - .06, 3.80)); bl = L.rbox(.20, .08, .20, co, .035, "romb"); bz = L.mesh("brau_fond", [(-8, 0, 3.4), (8, 0, 3.4), (8, 0, 3.82), (-8, 0, 3.82)], [(0, 1, 2, 3)], L.mat("brau_fond", (.96, .88, .72), .3, .6)); L.obj(c, "brau_fond", bz, (0, YW - .02, 0))
    for i in range(-16, 17): L.obj(c, "romb", bl, (i * .44, YW - .04, 3.61), (0, math.pi / 4, 0))
    zu = L.mat("zugraveala_baie", (.030, .175, .40), .85, 0); x, z, r = GEAM; n = 96; a = np.linspace(0, 2 * math.pi, n, endpoint=False); q = [(x + r * math.cos(t), YW, z + r * math.sin(t)) for t in a]; ex = []
    for t in a:  # marginea dreptunghiului, în aceleași direcții
        d = (math.cos(t), math.sin(t)); s = min((8 - x * np.sign(d[0])) / max(abs(d[0]), 1e-6), ((12 - z) if d[1] > 0 else (z - 3.8)) / max(abs(d[1]), 1e-6)); ex.append((x + d[0] * s, YW, z + d[1] * s))
    L.obj(c, "zugraveala", L.mesh("zugraveala", q + ex, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], zu, smooth=False)); g = np.random.default_rng(8); P = []; ms = [L.mat("cerc_a", (.075, .30, .56), .8, 0), L.mat("cerc_b", (.14, .42, .66), .8, 0)]
    for _ in range(3000):
        px, pz, rr = g.uniform(-4.4, 4.4), g.uniform(4.0, 8.8), float(g.choice([.05, .09, .15, .23], p=[.35, .32, .22, .11]))
        if math.hypot(px - x, pz - z) < r + .30 + rr or any(math.hypot(px - u, pz - w) < 1.45 * (rr + v) + .09 for u, w, v in P): continue
        P.append((px, pz, rr)); L.obj(c, "cerc", L.torus(rr, .013 + .035 * rr, ms[len(P) % 2], "cerc", 48, 8), (px, YW - .004, pz), (math.pi / 2, 0, 0))


def podea(c):
    """Dale crem și piersică, în tablă de șah, cu colțurile rotunjite."""
    ms = [L.mat("dala_a", (.90, .74, .55), .28, .6, 0, .1, .06), L.mat("dala_b", (.90, .42, .28), .28, .6, 0, .1, .08)]; me = [L.rbox(.76, .76, .08, m, .03, "dala", 2) for m in ms]; L.obj(c, "sub", L.rbox(16, 16, .05, L.mat("fuga2", (.62, .45, .33), .85, 0), .01), (0, -4, -.055))
    for i in range(-7, 8):
        for j in range(-13, 4): L.obj(c, "dala", me[(i + j) % 2], (i * .78, j * .78, -.04))


def geam(c):
    """Geam rotund de lemn, cu noapte și ninsoare afară."""
    x, z, r = GEAM; m = L.mat("rama_geam", (.93, .80, .58), .35, .6); L.obj(c, "rama", L.torus(r + .03, .115, m, "rama", 80, 16), (x, YW - .02, z), (math.pi / 2, 0, 0)); L.obj(c, "cruce", L.rbox(2 * r, .06, .055, m, .02), (x, YW + .02, z)); L.obj(c, "cruce", L.rbox(.055, .075, 2 * r, m, .02), (x, YW + .02, z)); L.obj(c, "pervaz", L.tube([(x - .55, YW - .10, z - r - .10), (x + .55, YW - .10, z - r - .10)], .075, m, "pervaz", 16))
    O.FER = (x, r, z - r, z + r); O.cer_de_seara(c)
    for o in list(c.objects):
        if o.name.startswith("luna"): o.location = (x - 3.0, 21, z + 5.6); o.scale = (.9,) * 3
        elif o.name.split(".")[0] in ("deal_alb", "casa_mica", "acop_alb", "geam_mic", "brad_alb"): o.location.z += 3.2 + .10 * (o.location.y - YW)
    f = O.ninsoare(c, 70); [setattr(o, "name", "fulg_b") for o, *_ in f]; return f


def fulgi(Q, t):
    x, z, r = GEAM
    for o, px, y, z0, v, ph in Q: e = 1 + (y - YW) * .16; o.location = (x + (px - x) * .75 + .16 * math.sin(t * 1.3 + ph), y, z + (1.15 - (z0 + v * t * .6) % 2.3) * e)


# ---------------------------------------------------------------- lucrurile din baie
def sticla(c, x, y, z, r, h, cul, cap, nume):
    m, k = L.mat("sticla_" + nume, cul, .16, 1.0, .25, .08), L.mat("capac_" + nume, cap, .28, .8); P = [(0, 0), (.86, 0), (1, .06), (1, .70), (.94, .82), (.55, .93), (.40, 1.0), (0, 1.0)]; n = 40; a = np.linspace(0, 2 * math.pi, n, endpoint=False); V = [(r * u * math.cos(t), r * u * math.sin(t), h * w) for u, w in P for t in a]
    me = bpy.data.meshes.new("sticla"); B.set_mesh(me, np.array(V), B.grid_faces(len(P), n, True)); me.materials.append(m); L.obj(c, "sticla", me, (x, y, z)); L.obj(c, "capac", L.rbox(r * .95, r * .95, h * .26, k, r * .2), (x, y, z + h * 1.11)); L.obj(c, "eticheta", L.ball_mesh("eticheta", r * .42, L.mat("eticheta", (.97, .93, .84), .5, .2), 24), (x, y - r * .86, z + h * .42), (0, 0, 0), (1, .35, 1))


def raft(c, aur):
    lemn = L.mat("raft_baie", (.86, .60, .36), .38, .45); x, z = 1.62, 4.18; L.obj(c, "raft", L.rbox(2.30, .56, .11, lemn, .045), (x, YW - .30, z))
    for s in (-1, 1): L.obj(c, "consola", L.tube([(x + s * .85, YW - .04, z - .34), (x + s * .85, YW - .16, z - .22), (x + s * .85, YW - .40, z - .06)], .035, aur, "consola", 10))
    y, t = YW - .32, z + .055; sticla(c, x - .84, y, t, .155, .62, (1.0, .20, .12), (.96, .90, .80), "coral"); sticla(c, x - .46, y + .04, t, .135, .46, (1.0, .60, .03), (.03, .42, .46), "miere"); sticla(c, x - .12, y - .02, t, .16, .72, (.34, .10, .72), (1.0, .60, .10), "mov")
    gh = L.mat("ghiveci_b", (.95, .42, .25), .6, .2); L.obj(c, "ghiveci", L.rbox(.40, .40, .36, gh, .10), (x + .55, y, t + .18)); L.obj(c, "planta", L.leafy("planta_b", [(0, 0, .10, .30), (.20, -.05, -.02, .22), (-.22, -.05, .0, .22), (.05, -.18, -.12, .20)], 620, L.mat("frunze_b", (.10, .50, .08), .4, .3, vary=.4), .10, 6), (x + .55, y - .03, t + .50))
    pr = [L.mat(f"prosop{i}", q, .95, 0) for i, q in enumerate(((1.0, .62, .10), (.94, .90, .82), (.95, .20, .24)))]
    for i, m in enumerate(pr): m.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = .5; L.obj(c, "prosop_r", L.rbox(.46, .40, .13, m, .06), (x + .99, y, t + .065 + .128 * i))


def prosop(c, aur, x0=1.18, x1=2.42, z0=1.78, z1=3.18, y=None):
    """Prosop pufos pe o bară aurie."""
    y = YW - .24 if y is None else y; L.obj(c, "bara", L.tube([(x0 - .22, y, z1), (x1 + .22, y, z1)], .035, aur, "bara", 12)); m = L.mat("prosop_mare", (1.0, .50, .045), .95, 0, .15, .05); m.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = .55; d = L.mat("prosop_dunga", (.97, .88, .70), .95, 0)
    for s in (-1, 1): L.obj(c, "bara_b", L.ball_mesh("bara_b", .065, aur, 20), ((x0 if s < 0 else x1) + s * .22, y, z1))
    nu, nv = 70, 46; V = []
    for i in range(nu):
        u = i / (nu - 1)
        for j in range(nv): t = j / (nv - 1); fo = .045 * (.25 + t) * math.sin(u * 2 * math.pi * 3.5 + .5 * math.sin(3 * t)); V.append((x0 + (x1 - x0) * (u + .02 * math.sin(5 * t) * (u - .5)), y - .075 + fo, z1 + .035 - (z1 - z0) * t))
    f = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]; me = L.mesh("prosop", V, f, m); me.materials.append(d)
    for p in me.polygons: p.material_index = 1 if (p.index % (nv - 1)) in (34, 35, 36, 39, 40) else 0
    o = L.obj(c, "prosop", me); q = o.modifiers.new("g", "SOLIDIFY"); q.thickness = .05


def robinet(c, aur):
    """Robinet auriu cu gât de lebădă, prins de perete, cu două rozete."""
    x, z = -1.62, 2.18; a = np.linspace(0, math.pi, 22); P = [(x, YW - .06, z), (x, YW - .30, z), (x, YW - .42, z + .04), (x, YW - .47, z + .16), (x, YW - .47, z + .34)] + [(x, YW - .47 - .30 * (1 - math.cos(t)), z + .34 + .30 * math.sin(t)) for t in a[1:]] + [(x, YW - 1.07, z + .20)]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(P), axis=0), axis=1))]; q = np.linspace(0, s[-1], 60); L.obj(c, "robinet", L.tube(np.stack([np.interp(q, s, [p[k] for p in P]) for k in range(3)], -1), .068, aur, "robinet", 18)); L.obj(c, "robinet", L.tube([(x, YW - 1.07, z + .22), (x, YW - 1.07, z + .10)], .088, aur, "gura_r", 18)); L.obj(c, "rozeta", L.ball_mesh("rozeta", .17, aur, 32), (x, YW - .05, z), (0, 0, 0), (1, .35, 1))
    for d, cul in ((-.40, (.90, .03, .03)), (.40, (.02, .20, .85))):
        e = bpy.data.objects.new("roata", None); c.objects.link(e); e.location = (x + d, YW - .24, z + .05); p = [L.obj(c, "roata", L.ball_mesh("roata_m", .075, aur, 20)), L.obj(c, "roata", L.ball_mesh("roata_" + str(d), .055, L.mat("roata" + str(d), cul, .2, .9), 20), (0, -.045, 0))]
        for i in range(4): t = i * math.pi / 2 + .4; p.append(L.obj(c, "roata", L.tube([(0, 0, 0), (.15 * math.cos(t), 0, .15 * math.sin(t))], .036, aur, "spita", 10)))
        for o in p: o.parent = e
        L.obj(c, "roata", L.tube([(x + d, YW - .02, z + .05), (x + d, YW - .22, z + .05)], .045, aur, "ax", 12))


def rata(c, cul=(.42, .10, .84)):
    """Rățușca de cauciuc, mov (cel mic e deja galben): un gol cu toate piesele, cu fața la cameră."""
    e = bpy.data.objects.new("rata", None); c.objects.link(e); m = L.mat("rata", cul, .22, .9, .25, .06); ci = L.mat("cioc", (1.0, .34, .01), .25, .8); ne, al = L.mat("ochi_r", (.01, .005, .012), .1, 1), O.lumina_proprie("ochi_l", (1, 1, 1), 1.1)
    bod = topite("rata_c", [(0, .02, .16, .20), (0, .17, .20, .15), (0, .32, .30, .07), (0, -.09, .16, .15), (0, -.10, .44, .155)], m, .016, .10, .015); L.obj(c, "rata_p", bod).parent = e
    for s in (-1, 1):
        L.obj(c, "rata_p", L.ball_mesh("aripa", .10, m, 20), (s * .185, .06, .19), (0, 0, s * .25), (.42, 1.15, .75)).parent = e; L.obj(c, "rata_p", L.ball_mesh("ochi_r", .034, ne, 18), (s * .075, -.225, .475), (0, 0, 0), (1, .6, 1.25)).parent = e; L.obj(c, "rata_p", L.ball_mesh("ochi_l", .010, al, 8), (s * .075 - .009, -.248, .492)).parent = e
    for z, k in ((.415, 1.0), (.392, .82)): L.obj(c, "rata_p", L.ball_mesh("cioc", .066, ci, 20), (0, -.262, z), (0, 0, 0), (1.15 * k, 1.05 * k, .30)).parent = e
    return e


def lucruri(c, aur):
    """Pe jos: scăunel cu prosoape, papucei; pe margine: săpun și burete; în stânga, perdeaua de duș."""
    lm = L.mat("scaunel", (.86, .60, .36), .38, .45); x, y = 2.06, -2.10; L.obj(c, "scaunel", L.rbox(.86, .66, .10, lm, .045), (x, y, .56))
    for sx in (-1, 1):
        for sy in (-1, 1): L.obj(c, "scaunel", L.tube([(x + sx * .30, y + sy * .20, .54), (x + sx * .36, y + sy * .25, .02)], .045, lm, "picior", 12))
    for i, q in enumerate(((.10, .55, .60), (.97, .90, .80), (1.0, .55, .08))): m = L.mat(f"prosop_s{i}", q, .95, 0); m.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = .5; L.obj(c, "prosop_s", L.rbox(.66 - .04 * i, .50 - .03 * i, .15, m, .07), (x, y, .685 + .147 * i), (0, 0, (.06, -.09, .05)[i]))
    pm = L.mat("papuc", (.40, .12, .80), .9, 0, .1, .04)
    for i, (px, py, a) in enumerate(((1.02, -2.62, .35), (1.36, -2.74, .10))): L.obj(c, "papuc", topite("papuc", [(0, .12, .06, .10), (0, 0, .055, .11), (0, -.10, .08, .115), (0, -.16, .09, .105)], pm, .018, .08, .0), (px, py, .005), (0, 0, a)); L.obj(c, "papuc", topite("papuc_m", [(0, 0, 0, .055), (.05, 0, .02, .04), (-.05, 0, .02, .04), (0, -.02, .05, .04)], L.mat("papuc_m", (.97, .92, .82), .9, 0), .012, .03), (px - .16 * math.sin(-a), py - .16 * math.cos(a), .20))
    pd = L.mat("perdea_dus", (.95, .84, .62), .75, .05, .25, .08); d2 = L.mat("perdea_dus2", (1.0, .30, .20), .75, .05, .25, .08); nu, nv = 120, 30; V = []
    for i in range(nu):
        for j in range(nv): u, t = i / (nu - 1), j / (nv - 1); V.append((-3.55 + 1.02 * u + .05 * t * math.sin(9 * u), 1.72 + (.085 + .05 * t) * math.sin(u * 2 * math.pi * 6), 7.2 - 6.95 * t))
    me = L.mesh("perdea_dus", V, [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)], pd); me.materials.append(d2)
    for p in me.polygons: p.material_index = (p.index // (nv - 1)) // 10 % 2
    L.obj(c, "perdea_dus", me)


def covoras(c):
    O.covor(c, -.35, -3.05, ((.03, .42, .46), (.95, .88, .74), (1.0, .60, .12), (.95, .88, .74), (.03, .42, .46)))


# ---------------------------------------------------------------- lumina
def lumini(sc, c):
    """Seară caldă în baie: lampă mare din stânga-față, albastru rece de la geam, o strălucire caldă din dreapta."""
    w = bpy.data.worlds.new("baie"); sc.world = w; w.use_nodes = True; N, K = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Generated"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.6; K.new(sp.outputs["Z"], mr.inputs["Value"]); r = N.new("ShaderNodeValToRGB"); K.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    e[0].position = 0; e[0].color = (1.0, .74, .56, 1); e[1].position = 1; e[1].color = (.88, .92, 1.0, 1); K.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .60
    a = L.light(sc, c, "AREA", 640, (-4.2, -7.0, 7.6), (0, 0, 1.4), 3.8, (1, .90, .76)); a.data.shape = "DISK"
    b = L.light(sc, c, "AREA", 120, (GEAM[0], YW - .5, GEAM[1]), (.2, -1.0, 1.2), 1.2, (.42, .62, 1.0)); b.data.shape = "DISK"; b.visible_glossy = False
    d = L.light(sc, c, "AREA", 190, (4.4, -3.6, 5.2), (.4, .6, 1.4), 2.4, (1, .70, .42)); d.data.shape = "DISK"; d.visible_glossy = False; return dict(fata=a, geam=b, dreapta=d, cer=bg)


def construieste(sc):
    """Toată baia, fără personaje, apă și spumă. Întoarce ce se mișcă."""
    c = sc.collection; r = {}; _, aur = cada(c); faianta(c); podea(c); r["fulgi"] = geam(c); raft(c, aur); prosop(c, aur); robinet(c, aur); lucruri(c, aur); covoras(c); r["rata"] = rata(c); r["lum"] = lumini(sc, c); r["aur"] = aur; return r
