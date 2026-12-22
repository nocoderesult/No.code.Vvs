"""Colțul de pictură al lui Blup, într-o zi cu soare: pernă mare pe jos, pânză stropită, planșe prinse pe sfoară, șevalet, raft cu
borcane de pensule, scăunel, găleți cu vopsea în prim-plan, geam cu soare și ninsoare. Totul e construit din cod.
Pe șevalet stă planul celui mic: Blup cu mustață, ochelari și nas roșu. Axa Y negativă vine spre cameră."""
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

F = np.float32
FER = (-2.28, .92, 2.75, 5.85)  # fereastra: centrul x, jumătate de lățime, jos, sus
PERNA = (0.0, .06, 1.44, .46)  # perna: x, y, raza, înălțimea
ZB = .30  # cât de sus stă Blup pe pernă
SCAUN = (1.86, .95, .80)  # scăunelul: x, y, înălțimea
GALETI = {"albastru": (-1.34, -1.92, .40), "verde": (1.40, -1.86, .40)}  # x, y, raza
CUL = {"albastru": (.004, .11, .86), "galben": (1.0, .60, .006), "rosu": (.86, .010, .014), "verde": (.03, .52, .10), "portocaliu": (1.0, .24, .02), "mov": (.36, .08, .78), "turcoaz": (.01, .50, .52)}


def vopsea(n): return L.mat("vopsea_" + n, CUL[n], .14, 1.0, .08, .05)


# ---------------------------------------------------------------- pe jos
def panza(c, seed=8):
    """Pânza de protecție: crem, puțin încrețită, cu stropi grași de vopsea."""
    nx, ny = 70, 60; x, y = np.linspace(-3.5, 3.7, nx), np.linspace(-5.4, 1.9, ny); X, Y = np.meshgrid(x, y, indexing="ij"); ma = .10 * np.sin(3.1 * Y + 1) + .06 * np.sin(7.3 * Y); mb = .12 * np.sin(2.3 * X) + .05 * np.sin(6.1 * X + 2)
    kx, ky = np.clip((np.abs(X - .1) - 2.9) / .7, 0, 1), np.clip((np.abs(Y + 1.75) - 3.0) / .65, 0, 1); Z = .012 + .012 * np.sin(2.2 * X + 1.3 * np.sin(1.7 * Y)) * np.sin(1.9 * Y + .8 * np.sin(2.1 * X)) + .03 * np.maximum(kx, ky) * (.5 + .5 * np.sin(5 * (X + Y))); V = np.stack([X + ma * kx * np.sign(X), Y + mb * ky * np.sign(Y + 1.75), np.maximum(Z, .004)], -1).reshape(-1, 3)
    L.obj(c, "panza", O.retea("panza", V, B.grid_faces(nx, ny), L.mat("panza", (.86, .82, .72), .92, 0))); rng = np.random.default_rng(seed); P = []
    for _ in range(900):
        px, py, r = rng.uniform(-3.0, 3.2), rng.uniform(-4.9, 1.2), float(rng.choice([.05, .09, .15, .23], p=[.40, .30, .20, .10]))
        if math.hypot(px - PERNA[0], py - PERNA[1]) < PERNA[2] + .10 + r or any(math.hypot(px - a, py - b) < 1.7 * (r + q) + .05 for a, b, q in P): continue
        if any(math.hypot(px - a, py - b) < q + r * .3 for a, b, q in GALETI.values()): continue
        P.append((px, py, r)); a = np.linspace(0, 2 * math.pi, 72, endpoint=False); k = 1 + .10 * np.sin(3 * a + rng.uniform(0, 6)) + .06 * np.sin(5 * a + rng.uniform(0, 6))
        for a0 in rng.uniform(0, 6.28, int(rng.integers(2, 5))): k = k + rng.uniform(.10, .32) * np.exp(-((np.angle(np.exp(1j * (a - a0)))) / rng.uniform(.20, .32)) ** 2)
        rr = [0, .45, .80, .94, 1.0]; zz = [.020, .019, .015, .008, 0]; W = [(0, 0, zz[0])] + [(q * r * kk * math.cos(b), q * r * kk * math.sin(b), z) for q, z in zip(rr[1:], zz[1:]) for b, kk in zip(a, k)]; n = 72
        Fc = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(3) for i in range(n)]
        L.obj(c, "strop", L.mesh("strop", W, Fc, vopsea(("albastru", "galben", "rosu", "verde", "portocaliu", "mov", "turcoaz")[int(rng.integers(7))])), (px, py, .024))
        if len(P) > 46: break


def perna(c):
    """Perna mare de pe jos: turcoaz, cu șnur alb pe margine, lăsată sub Blup."""
    x, y, R, h = PERNA; n, k = 120, 46; V = []
    for j in range(k):
        t = -math.pi / 2 + math.pi * j / (k - 1); r = R * max(0.0, math.cos(t)) ** .36; z = h / 2 + h / 2 * math.copysign(abs(math.sin(t)) ** .80, math.sin(t))
        for i in range(n): a = 2 * math.pi * i / n; cr = 1 + .012 * math.sin(14 * a) * math.cos(t); lasat = .17 * math.exp(-(max(0, r - .55) / .42) ** 2) * (t > 0); V.append((x + r * cr * math.cos(a), y + r * cr * math.sin(a), max(.03, z - lasat)))
    L.obj(c, "perna", O.retea("perna", V, B.grid_faces(k, n, True), L.mat("perna_mare", (.012, .47, .50), .82, .06, .10, .06))); s = L.tube([(x + 1.0 * R * math.cos(a), y + R * math.sin(a), h / 2) for a in np.linspace(0, 2 * math.pi, 120, endpoint=False)], .040, L.mat("snur_alb", (.93, .90, .82), .8, 0), "snur", 10, True); L.obj(c, "snur", s)


def galeata(c, n, x, y, r):
    """Găleată de vopsea, deschisă: tablă, etichetă crem cu o pată de culoare (fără litere), vopsea lucioasă până aproape de buză."""
    h = r * 1.42; tb = L.mat("tabla", (.80, .82, .86), .26, .5); tb.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .80; P = [(0, .01), (r * .96, .01), (r, .03), (r, h - .05), (r * 1.05, h - .03), (r * 1.05, h + .015), (r * .97, h + .02), (r * .93, h - .02), (r * .92, h - .16)]
    L.obj(c, "galeata", A.strung(P, tb, "galeata", 64), (x, y, .02)); L.obj(c, "eticheta", A.strung([(r * 1.006, h * .20), (r * 1.012, h * .22), (r * 1.012, h * .76), (r * 1.006, h * .78)], L.mat("eticheta", (.93, .90, .80), .6, .2), "eticheta", 64), (x, y, .02))
    a = np.linspace(.004, 1, 9); V = [(q * r * .93 * math.cos(b), q * r * .93 * math.sin(b), .012 * math.cos(3 * b + q * 5) * q * (1 - q)) for q in a for b in np.linspace(0, 2 * math.pi, 48, endpoint=False)]; L.obj(c, "vopsea_g", O.retea("vopsea_g", V, B.grid_faces(9, 48, True), vopsea(n)), (x, y, h - .06))
    b = np.linspace(0, 2 * math.pi, 48, endpoint=False); q = 1 + .10 * np.sin(3 * b + .4) + .07 * np.sin(5 * b + 1); V = []
    for u in np.linspace(.01, 1, 9):  # inele pe tablă, nu un evantai: altfel pata ar intra în găleată la mijloc
        l = .30 * h * u * q * np.cos(b); V += list(np.stack([r * 1.018 * np.sin(l / r), -r * 1.018 * np.cos(l / r), h * .48 + h * .19 * u * q * np.sin(b)], 1))
    L.obj(c, "pata", O.retea("pata", V, B.grid_faces(9, 48, True)[:, ::-1], vopsea(n)), (x, y, .02))
    for s, d in ((-.55, .30), (.35, .42), (.05, .20)): L.obj(c, "picur", L.tube([(r * 1.055 * math.sin(s), -r * 1.055 * math.cos(s), h + .01), (r * 1.06 * math.sin(s), -r * 1.06 * math.cos(s), h - d * h * .5), (r * 1.05 * math.sin(s), -r * 1.05 * math.cos(s), h - d * h)], .032, vopsea(n), "picur", 10), (x, y, .02))


def creion(c, n, x, y, rz, l=.95, r=.085):
    """Un creion cerat, gros, culcat pe pânză."""
    e = [L.obj(c, "creion", A.strung([(0, 0), (r * .92, 0), (r, .02), (r, l * .82), (r * .80, l * .83), (r * .34, l), (0, l + .01)], vopsea_mata(n), "creion", 28)), L.obj(c, "creion", A.strung([(r * 1.03, l * .10), (r * 1.05, l * .11), (r * 1.05, l * .74), (r * 1.03, l * .75)], L.mat("ambalaj_" + n, tuple(min(1, .35 + .65 * q) for q in CUL[n]), .7, .1), "creion", 28))]
    for o in e: o.location = (x, y, r + .035); o.rotation_euler = (math.pi / 2, 0, rz)


def vopsea_mata(n): return L.mat("ceara_" + n, CUL[n], .55, .15, .1, .05)


def scaun(c):
    """Scăunelul: lemn deschis, fața coral, patru picioare puțin desfăcute, doi stropi."""
    x, y, h = SCAUN; lemn = L.mat("lemn_scaun", (.82, .58, .33), .42, .4); fata = L.mat("fata_scaun", (.98, .34, .20), .32, .7); L.obj(c, "scaun", L.rbox(1.12, .92, .12, fata, .05, "fata_scaun", 5), (x, y, h - .06)); L.obj(c, "scaun", L.rbox(.96, .76, .10, lemn, .03), (x, y, h - .16))
    for sx in (-1, 1):
        for sy in (-1, 1): L.obj(c, "picior", L.rbox(.12, .12, h - .10, lemn, .035), (x + sx * .47, y + sy * .36, (h - .10) / 2 + .02), (sy * .07, -sx * .09, 0))
        L.obj(c, "stinghie", L.rbox(.07, .72, .08, lemn, .025), (x + sx * .49, y, .30))
    L.obj(c, "stinghie", L.rbox(.98, .07, .08, lemn, .025), (x, y - .38, .36))
    for px, py, r, n in ((-.36, -.30, .07, "albastru"), (.40, -.26, .055, "galben"), (.30, .28, .08, "turcoaz")): L.obj(c, "strop", L.ball_mesh("strop_s", 1, vopsea(n), 24), (x + px, y + py, h), (0, 0, 0), (r, r * .8, .016))


def bereta(c, cul="mov"):
    """Bereta de pictor a celui mic: turtă moale, bordură, codiță. Întoarce goala de care e prinsă (originea e pe creștet)."""
    e = bpy.data.objects.new("bereta", None); c.objects.link(e); fetru = L.mat("fetru", CUL[cul], .85, .05, .08, .06); n, k = 72, 26; V = []
    for j in range(k):
        u = -math.pi / 2 + math.pi * j / (k - 1); r = .61 * max(0.0, math.cos(u)) ** .55; z = .16 + (.17 if u > 0 else .12) * math.copysign(abs(math.sin(u)) ** .85, math.sin(u))
        for i in range(n): a = 2 * math.pi * i / n; V.append((r * math.cos(a) * (1 + .03 * math.sin(3 * a + 1)) + .07, r * math.sin(a) * .95, z - .16 * max(0.0, math.cos(a)) * (r / .61) ** 2 + .012 * math.sin(5 * a) * (r / .61)))
    o = [L.obj(c, "bereta_t", O.retea("bereta_t", V, B.grid_faces(k, n, True), fetru)), L.obj(c, "bereta_b", L.torus(.44, .060, fetru, "bereta_b", 56, 12), (0, 0, .035)), L.obj(c, "bereta_c", L.tube([(.03, 0, .30), (.05, 0, .38), (.09, 0, .45)], .045, fetru, "bereta_c", 12))]
    for q in o: q.parent = e
    return e


def burete(c):
    """Buretele uriaș care șterge ecranul: turcoaz, cu pori. Stă în planul camerei (x = dreapta, z = sus)."""
    m = L.mat("burete_mare", (.02, .50, .52), .85, .05, .10, .08); N, K = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 7.5; vo.inputs["Randomness"].default_value = 1.0; K.new(tc.outputs["Object"], vo.inputs["Vector"]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 3.2; K.new(tc.outputs["Object"], no.inputs["Vector"])
    ad = N.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = -.34; ad.inputs[2].default_value = .40; K.new(no.outputs["Fac"], ad.inputs[0]); df = N.new("ShaderNodeMath"); df.operation = "SUBTRACT"; K.new(vo.outputs["Distance"], df.inputs[0]); K.new(ad.outputs[0], df.inputs[1]); mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value = -.03; mr.inputs["From Max"].default_value = .05; K.new(df.outputs[0], mr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; K.new(mr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (.003, .17, .20, 1); v = b.inputs["Base Color"]
    if v.links: K.new(v.links[0].from_socket, mx.inputs[7])
    else: mx.inputs[7].default_value = v.default_value
    K.new(mx.outputs[2], v); bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .9; bu.inputs["Distance"].default_value = .05; K.new(mr.outputs[0], bu.inputs["Height"]); K.new(bu.outputs[0], b.inputs["Normal"]); return L.obj(c, "burete", L.rbox(1.92, .50, 2.75, m, .20, "burete", 8), (0, 0, -60))


# ---------------------------------------------------------------- desene de copil (făcute în cod, ca în creioane cerate)
class Plansa:
    def __init__(s, w, h, hartie=(250, 246, 234), seed=1):
        from PIL import Image, ImageDraw
        s.PI, s.ID = Image, ImageDraw; s.w, s.h, s.rng = w, h, np.random.default_rng(seed); s.a = np.ones((h, w, 3), F) * np.array(hartie, F) / 255; g = s.rng.standard_normal((h, w)); s.gran = np.clip(.82 + .30 * g, .25, 1.0)

    def _pune(s, m, col, tarie=1.0): k = (np.asarray(m, F) / 255 * s.gran * tarie)[..., None]; s.a = s.a * (1 - k) + np.array(col, F) / 255 * k

    def linie(s, P, col, g=10):
        im = s.PI.new("L", (s.w, s.h)); d = s.ID.Draw(im); P = np.asarray(P, float)
        for _ in range(3):
            q = P + s.rng.normal(0, g * .10, P.shape); d.line([tuple(p) for p in q], fill=255, width=max(1, int(g * .8)), joint="curve")
            for p in (q[0], q[-1]): d.ellipse((p[0] - g * .4, p[1] - g * .4, p[0] + g * .4, p[1] + g * .4), fill=255)
        s._pune(im, col)

    def plin(s, P, col, pas=9, ung=.7):
        """O suprafață hașurată cu creionul, cu marginea mai apăsată."""
        P = np.asarray(P, float); m = s.PI.new("L", (s.w, s.h)); s.ID.Draw(m).polygon([tuple(p) for p in P], fill=255); lin = s.PI.new("L", (s.w, s.h)); d = s.ID.Draw(lin); D = s.w + s.h; c, sn = math.cos(ung), math.sin(ung)
        for k in np.arange(-D, D, pas): d.line([(k * -sn - D * c, k * c - D * sn), (k * -sn + D * c, k * c + D * sn)], fill=255, width=int(pas * .72))
        mm = np.asarray(m, F) / 255; s._pune(mm * 255 * .62, col); s._pune(mm * np.asarray(lin, F), col, .75); s.linie(np.vstack([P, P[:1]]), tuple(int(v * .82) for v in col), max(5, pas * .8))

    def cerc(s, x, y, rx, ry=None, n=40): t = np.linspace(0, 2 * math.pi, n, endpoint=False); return np.stack([x + rx * np.cos(t), y + (ry or rx) * np.sin(t)], 1)

    def blob(s, x, y, k, col):
        """Blup, desenat de cel mic: o cupolă, doi ochi mari, un zâmbet."""
        t = np.linspace(math.pi, 2 * math.pi, 26); q = np.stack([x + k * np.cos(t), y + 1.45 * k * np.sin(t) * .92], 1); s.plin(np.vstack([q, [(x + k * 1.03, y + .34 * k), (x + .75 * k, y + .46 * k), (x - .75 * k, y + .46 * k), (x - k * 1.03, y + .34 * k)]]), col, max(5, k * .09))
        for d in (-1, 1): s._ochi(x + d * .33 * k, y - .52 * k, .20 * k)
        s.linie([(x + .34 * k * math.cos(a), y - .06 * k + .22 * k * math.sin(a)) for a in np.linspace(.25, math.pi - .25, 12)], (70, 14, 34), max(4, k * .07))

    def _ochi(s, x, y, r): s.plin(s.cerc(x, y, r, r * 1.2), (252, 252, 250), 4); s.plin(s.cerc(x + r * .1, y + r * .1, r * .52, r * .62), (34, 14, 28), 4)

    def imagine(s, nume):
        im = bpy.data.images.get(nume)
        if im: return im
        im = bpy.data.images.new(nume, s.w, s.h); a = np.ones((s.h, s.w, 4), F); a[..., :3] = np.clip(s.a, 0, 1)[::-1]; im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); return im


PL = dict(rosu=(226, 40, 44), galben=(250, 190, 24), albastru=(36, 96, 226), verde=(52, 164, 74), portocaliu=(246, 130, 34), mov=(136, 74, 204), roz=(250, 92, 140), turcoaz=(30, 170, 176), maro=(140, 92, 60))


def desen(nr):
    p = Plansa(400, 500, seed=20 + nr); w, h = 400, 500
    if nr == 0:  # casa cu soare
        p.plin([(0, 390), (w, 372), (w, h), (0, h)], PL["verde"], 12, .3); p.plin([(110, 250), (290, 250), (290, 402), (110, 402)], PL["portocaliu"], 10, .9); p.plin([(86, 252), (200, 150), (314, 252)], PL["rosu"], 10, .2); p.plin([(176, 318), (226, 318), (226, 402), (176, 402)], PL["mov"], 8, 1.5); p.plin(p.cerc(322, 82, 40), PL["galben"], 8)
        for a in np.linspace(0, 2 * math.pi, 9, endpoint=False): p.linie([(322 + 52 * math.cos(a), 82 + 52 * math.sin(a)), (322 + 76 * math.cos(a), 82 + 76 * math.sin(a))], PL["galben"], 9)
    if nr == 1:  # Blup și cel mic, de mână
        p.plin([(0, 420), (w, 412), (w, h), (0, h)], PL["turcoaz"], 12, .4); p.blob(150, 356, 96, PL["roz"]); p.blob(308, 386, 50, PL["galben"]); p.linie([(236, 372), (262, 384), (268, 384)], PL["roz"], 14)
        for x, y in ((66, 92), (196, 66), (322, 112)): p.linie([(x + 22 * math.cos(t), y - 18 * abs(math.sin(t)) + (24 if False else 0)) if False else (x + 13 * math.sin(t) ** 3 * 1.7, y - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 1.5) for t in np.linspace(0, 2 * math.pi, 30)], PL["rosu"], 9)
    if nr == 2:  # curcubeul
        for i, k in enumerate(("rosu", "portocaliu", "galben", "verde", "albastru", "mov")): r = 168 - 23 * i; p.linie([(200 + r * math.cos(t), 326 + 1.12 * r * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 40)], PL[k], 23)
        for x in (52, 350): p.plin(np.vstack([p.cerc(x - 20, 338, 34, 26), p.cerc(x + 24, 340, 32, 24)])[p_hull(np.vstack([p.cerc(x - 20, 338, 34, 26), p.cerc(x + 24, 340, 32, 24)]))], (196, 218, 246), 8)
        p.plin([(0, 420), (w, 410), (w, h), (0, h)], PL["verde"], 12, .2)
    if nr == 3:  # floarea
        p.linie([(200, 470), (206, 380), (198, 262)], PL["verde"], 16); p.plin([(204, 392), (268, 340), (296, 352), (262, 398)], PL["verde"], 8, .5); p.plin([(202, 420), (140, 372), (112, 388), (146, 428)], PL["verde"], 8, 2.4)
        for i in range(7): a = 2 * math.pi * i / 7 - .3; p.plin(p.cerc(200 + 76 * math.cos(a), 190 + 76 * math.sin(a), 40), PL[("rosu", "mov", "portocaliu", "albastru", "rosu", "turcoaz", "roz")[i]], 9, a)
        p.plin(p.cerc(200, 190, 44), PL["galben"], 8)
    if nr == 4:  # palme
        for x, y, k, a in ((130, 150, "rosu", -.25), (278, 190, "albastru", .2), (150, 350, "verde", .15), (290, 372, "portocaliu", -.2)):
            p.plin(p.cerc(x, y, 40, 44), PL[k], 7, .6)
            for d, l in ((-.95, 62), (-.45, 84), (0.05, 90), (.55, 80), (1.35, 62)): q = a + d - math.pi / 2; p.linie([(x + 26 * math.cos(q), y + 26 * math.sin(q)), (x + l * math.cos(q), y + l * math.sin(q))], PL[k], 25)
    if nr == 5:  # planul celui mic: Blup cu mustață, ochelari și nas roșu
        p = Plansa(460, 520, seed=31); p.blob(230, 356, 158, PL["roz"])
        for d in (-1, 1): p.linie(p.cerc(230 + d * 54, 272, 50, 58)[list(range(40)) + [0]], PL["verde"], 15); p.linie([(230 + d * 104, 266), (230 + d * 142, 258)], PL["verde"], 13); p.linie([(230 + d * a, b) for a, b in ((4, 344), (34, 352), (74, 350), (110, 330), (126, 304), (112, 294))], PL["albastru"], 22)
        p.plin(p.cerc(230, 322, 23), PL["rosu"], 6)
    return p


def p_hull(P):
    from scipy.spatial import ConvexHull
    return ConvexHull(P).vertices


def _hartie(nr):
    m = bpy.data.materials.get(f"plansa{nr}")
    if m: return m
    m = L.mat(f"plansa{nr}", (.95, .93, .88), .85, 0); N, K = m.node_tree.nodes, m.node_tree.links; t = N.new("ShaderNodeTexImage"); t.image = desen(nr).imagine(f"desen{nr}"); at = N.new("ShaderNodeAttribute"); at.attribute_name = "uvp"; K.new(at.outputs["Vector"], t.inputs[0]); K.new(t.outputs[0], N["Principled BSDF"].inputs["Base Color"]); return m


def foaie(c, nr, w, h, loc, rot=(0, 0, 0), curba=.05):
    """O planșă pe hârtie groasă, puțin arcuită (în planul x, z)."""
    n = 16; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing="ij"); V = np.stack([(u - .5) * w, -curba * (4 * u * (1 - u)) * (1 - .4 * v) - .02 * np.sin(5 * v), -(1 - v) * h], -1).reshape(-1, 3); me = bpy.data.meshes.new("foaie"); B.set_mesh(me, V, B.grid_faces(n, n), {"uvp": np.stack([u, v, 0 * u], -1).reshape(-1, 3)}); me.materials.append(_hartie(nr)); o = L.obj(c, "foaie", me, loc, rot); return o


def planse(c):
    """Sfoara cu planșe, prinse cu cârlige colorate; întoarce [(planșa, unghiul, faza)], ca să se legene."""
    a, b = np.array((-1.30, O.YW - .16, 5.55)), np.array((4.2, O.YW - .16, 5.85)); u = np.linspace(0, 1, 50); jos = .42; P = a + (b - a) * u[:, None] - np.array((0, 0, 4 * jos))[None] * (u * (1 - u))[:, None]; L.obj(c, "sfoara", L.tube(P, .018, L.mat("sfoara", (.90, .86, .78), .8, 0), "sfoara", 6)); o = []
    for i, (t, nr, k) in enumerate(((.115, 1, "rosu"), (.335, 0, "galben"), (.555, 4, "turcoaz"), (.775, 2, "mov"))):
        q = a + (b - a) * t - np.array((0, 0, 4 * jos * t * (1 - t))); rz = math.atan2(-4 * jos * (1 - 2 * t) + (b - a)[2], (b - a)[0]) * .6; f = foaie(c, nr, .90, 1.12, tuple(q + np.array((0, -.02, -.02))), (0, -rz, 0)); o.append((f, -rz, i * 1.9))
        for s in (-1, 1): L.obj(c, "carlig", L.rbox(.055, .06, .15, L.mat("carlig_" + k, CUL[k], .4, .5), .015), tuple(q + np.array((s * .30, -.035, .015 + s * .30 * math.tan(rz)))), (0, -rz, 0))
    return o


def sevalet(c):
    """Șevaletul din dreapta, cu planul pe el."""
    x, y = 2.06, 2.30; e = bpy.data.objects.new("sevalet", None); c.objects.link(e); lemn = L.mat("lemn_scaun", (.82, .58, .33), .42, .4); o = []
    for s in (-1, 1): o.append(L.obj(c, "sev", L.tube([(s * .72, -.06, .02), (s * .10, .06, 4.25)], .055, lemn, "sev", 12)))
    o.append(L.obj(c, "sev", L.tube([(0, 1.0, .02), (0, .10, 4.05)], .055, lemn, "sev", 12))); o.append(L.obj(c, "sev", L.rbox(1.62, .16, .09, lemn, .025), (0, -.10, 1.72))); o.append(L.obj(c, "sev", L.rbox(1.50, .07, 1.72, L.mat("rama_panza", (.94, .92, .86), .7, .1), .02), (0, -.02, 2.64), (-.03, 0, 0))); o.append(foaie(c, 5, 1.42, 1.62, (0, -.075, 3.45), (-.03, 0, 0), .004))
    for q in o: q.parent = e
    e.location = (x, y, 0); e.rotation_euler = (0, 0, -.30); return e


def raft(c):
    """Raftul de pe perete: cană cu pensule, borcan cu creioane, plantă, cuburi, un teanc de caiete."""
    lemn = L.mat("lemn_scaun", (.82, .58, .33), .42, .4); x0, y, z = .28, O.YW - .36, 2.86; L.obj(c, "raft", L.rbox(2.5, .58, .10, lemn, .035), (x0, y, z))
    for s in (-1, 1): L.obj(c, "consola", L.rbox(.08, .42, .22, lemn, .03), (x0 + s * .95, y + .06, z - .16))
    zt = z + .05; cana = L.mat("cana", (.95, .93, .88), .22, .8); L.obj(c, "cana", A.strung([(0, 0), (.17, 0), (.185, .02), (.185, .36), (.17, .375), (.15, .36), (.15, .05), (0, .04)], cana, "cana", 40), (x0 - .86, y - .02, zt)); L.obj(c, "dunga", A.strung([(.187, .14), (.190, .15), (.190, .22), (.187, .23)], vopsea_mata("rosu"), "dunga", 40), (x0 - .86, y - .02, zt)); rng = np.random.default_rng(6)
    for i, k in enumerate(("albastru", "galben", "rosu", "verde", "mov")): a = 2 * math.pi * i / 5 + .4; r1 = .30; p0 = np.array((x0 - .86 + .05 * math.cos(a), y - .02 + .05 * math.sin(a), zt + .06)); p1 = p0 + np.array((r1 * math.cos(a) * .62, r1 * math.sin(a) * .5, .74 + .10 * rng.random())); L.obj(c, "pens", L.tube([p0, p1], .026, vopsea_mata(k), "pens", 8)); L.obj(c, "pens", L.ball_mesh("smoc", 1, L.mat("smoc", (.52, .33, .18), .8, 0), 14), tuple(p1 + (p1 - p0) / np.linalg.norm(p1 - p0) * .07), (0, 0, 0), (.045, .045, .10))
    st = L.mat("sticla_b", (.62, .86, .84), .10, 1.0); L.obj(c, "borcan", A.strung([(0, 0), (.20, 0), (.21, .03), (.21, .30), (.18, .37), (.18, .42), (.165, .42), (.165, .36), (.19, .29), (.19, .04), (0, .035)], st, "borcan", 40), (x0 - .32, y, zt))
    for i, k in enumerate(("portocaliu", "turcoaz", "roz", "galben", "albastru", "verde")): a = 2 * math.pi * i / 6; p0 = np.array((x0 - .32 + .10 * math.cos(a), y + .10 * math.sin(a), zt + .06)); p1 = p0 + np.array((.10 * math.cos(a), .06 * math.sin(a), .56 + .07 * math.sin(3 * a))); cu = CUL.get(k, (1.0, .30, .45)); L.obj(c, "crei", L.tube([p0, p1], .034, L.mat("ceara_" + k, cu, .55, .15, .1, .05), "crei", 8)); L.obj(c, "crei", A.strung([(.034, 0), (.012, .075), (0, .085)], L.mat("ceara_" + k, cu, .55, .15, .1, .05), "varf_crei", 12), tuple(p1))
    for i, (w, h, k) in enumerate(((.62, .075, "turcoaz"), (.56, .065, "portocaliu"), (.60, .07, "mov"))): L.obj(c, "caiet", L.rbox(w, .44, h, L.mat("caiet_" + k, tuple(.12 + .8 * q for q in CUL[k]), .5, .3), .02), (x0 + .30 + .02 * i, y, zt + .038 + .072 * i), (0, 0, .06 * (i - 1)))
    L.obj(c, "cub", L.rbox(.24, .24, .24, L.mat("cub_g", (1.0, .66, .10), .4, .5), .035), (x0 + .28, y - .02, zt + .34), (0, 0, .4)); gh = L.mat("ghiveci_a", (.95, .42, .28), .5, .3); L.obj(c, "ghiveci", A.strung([(0, 0), (.13, 0), (.17, .24), (.19, .24), (.19, .30), (.16, .30), (.15, .26), (0, .25)], gh, "ghiveci", 36), (x0 + .92, y, zt)); vd = L.mat("frunza_a", (.10, .50, .16), .42, .4)
    for i in range(13): a = 2.4 * i; l = .24 + .20 * (i % 3) / 2; p = np.array((x0 + .92, y, zt + .27)); d = np.array((math.cos(a), .7 * math.sin(a), 0)); L.obj(c, "frunza", L.ball_mesh("frunza", 1, vd, 16), tuple(p + d * l * .55 + np.array((0, 0, .16 + .10 * (i % 4)))), (0, -.75 * math.cos(a), a), (l * .55, .075, .022))


# ---------------------------------------------------------------- geamul și lumina
def _rampa(m, cul):
    r = next(n for n in m.node_tree.nodes if n.type == "VALTORGB"); e = r.color_ramp.elements
    for k, col in zip(sorted(range(len(e)), key=lambda i: e[i].position), cul): e[k].color = (*col, 1)


def afara(c):
    """Aceleași dealuri și căsuțe ca în seara de Ajun, dar ziua, cu soare. Nimic de afară nu ține umbră soarelui."""
    O.FER = FER; inainte = set(c.objects); O.cer_de_seara(c); D = bpy.data.materials
    _rampa(D["seara"], ((.86, .95, 1.0), (.50, .78, 1.0), (.16, .48, .98)))
    for n, col, t in (("casa_seara", (.80, .22, .14), 1.0), ("geam_cald", (1.0, .86, .50), 1.0)):
        e = next(q for q in D[n].node_tree.nodes if q.type == "EMISSION"); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = t
    e = next(q for q in D["zapada"].node_tree.nodes if q.type == "EMISSION"); e.inputs[1].default_value = max(1.35, e.inputs[1].default_value * 1.5); O.fereastra(c); D["perdea"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.95, .88, .74, 1); fl = O.ninsoare(c, 60)
    for o in set(c.objects) - inainte:
        if o.name.startswith("luna"): o.hide_render = True
        if o.name.split(".")[0] in ("cer", "deal_alb", "casa_mica", "acop_alb", "geam_mic", "brad_alb", "fulg", "luna"): o.visible_shadow = False
    return fl


def raza(sc, c, de, spre, tarie, U=.105, V=.150, bara=.0085):
    """Soarele care intră printr-un geam din spatele camerei: un reflector cu desen de cercevea (2 pe 3 ochiuri). Desenul stă în
    lumină, nu pe perete, așa că trece firesc peste planșe, raft și șevalet, cu umbrele lor."""
    l = bpy.data.lights.new("raza", "SPOT"); l.energy = tarie; l.color = (1, .85, .60); l.spot_size = math.radians(26); l.spot_blend = .05; l.shadow_soft_size = .035; l.use_nodes = True; N, K = l.node_tree.nodes, l.node_tree.links; e = N["Emission"]
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Normal"], sp.inputs[0])

    def M(op, a, b=0.0):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, x in enumerate((a, b)):
            if hasattr(x, "node"): K.new(x, q.inputs[i])
            else: q.inputs[i].default_value = x
        return q.outputs[0]

    def treapta(x, a, b): q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Min"].default_value = a; q.inputs["From Max"].default_value = b; K.new(x, q.inputs["Value"]); return q.outputs[0]
    u, v = M("ABSOLUTE", M("DIVIDE", sp.outputs[0], sp.outputs[2])), M("ABSOLUTE", M("DIVIDE", sp.outputs[1], sp.outputs[2])); m = M("MULTIPLY", treapta(u, U, U - .002), treapta(v, V, V - .002)); m = M("MULTIPLY", m, treapta(u, bara - .001, bara + .001)); m = M("MULTIPLY", m, treapta(M("ABSOLUTE", M("SUBTRACT", v, V / 3)), bara - .001, bara + .001)); K.new(m, e.inputs["Strength"])
    from mathutils import Vector
    o = bpy.data.objects.new("raza", l); c.objects.link(o); o.location = de; o.rotation_euler = (Vector(spre) - Vector(de)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o


def lumini(sc, c):
    """Zi cu soare: cer deschis în toată camera, lumină mare și moale din față, iar pe perete desenul geamului din spatele camerei."""
    w = bpy.data.worlds.new("atelier"); sc.world = w; w.use_nodes = True; N, K = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Generated"], sp.inputs[0]); mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.6; K.new(sp.outputs["Z"], mr.inputs["Value"]); r = N.new("ShaderNodeValToRGB"); K.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    e[0].position = 0; e[0].color = (1.0, .84, .68, 1); e[1].position = 1; e[1].color = (.90, .95, 1.0, 1); K.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .60
    a = L.light(sc, c, "AREA", 700, (-3.6, -7.4, 7.4), (0, 0, 1.2), 4.2, (1, .95, .86)); a.data.shape = "DISK"
    s = raza(sc, c, (-9.5, -9.5, 9.6), (1.32, O.YW, 3.62), 15000, .060, .080, .0080)
    d = L.light(sc, c, "AREA", 150, (4.6, -3.4, 5.0), (.4, .6, 1.4), 2.6, (1, .82, .62)); d.data.shape = "DISK"; d.visible_glossy = False; return dict(fata=a, soare=s, dreapta=d, cer=bg)


def construieste(sc):
    """Tot colțul de pictură, fără personaje și pensulă. Întoarce ce se mișcă."""
    c = sc.collection; r = {}; O.podea(c); br = next(n for n in bpy.data.materials["scanduri"].node_tree.nodes if n.type == "TEX_BRICK")
    for k, v in (("Color1", (.72, .47, .25, 1)), ("Color2", (.62, .385, .19, 1)), ("Mortar", (.32, .17, .07, 1))): br.inputs[k].default_value = v
    r["fulgi"] = afara(c); O.perete(c, (.20, .52, .49), (.36, .68, .64)); panza(c); perna(c); scaun(c)
    for n, (x, y, q) in GALETI.items(): galeata(c, n, x, y, q)
    for n, x, y, rz in (("portocaliu", -2.15, -1.05, .9), ("mov", 2.62, -1.40, -.5), ("rosu", -.75, -3.05, 1.25)): creion(c, n, x, y, rz)
    r["planse"] = planse(c); sevalet(c); raft(c); r["lum"] = lumini(sc, c); return r
