"""Haine de iarnă cu față: căciula, fularul, geaca, puloverul, cizmele, șosetele și mănușile („Când îl îmbraci de iarnă”).

Fiecare haină e un `blup.Blup` cu altă siluetă, altă țesătură și câteva piese cusute pe ea (moț, manșete, nasturi, talpă). Are deci aceiași
ochi, aceeași gură și aceleași mișcări ca el. Perechile (cizme, șosete, mănuși) sunt câte două, în oglindă: `parte` = −1 sau 1.
Mânecile se ridică din poză: `p.maneci` = (stânga, dreapta), 0 = atârnă, 1 = sus.
Desenate de noi: fără pălărie roșie cu moț alb (Moș Crăciun), fără mănuși albe, fără geacă albă din colaci (docs/GRESELI.md, 1.4)."""
from __future__ import annotations

import math

import bpy
import numpy as np

import blup as B

F = np.float32
CREM = (.93, .86, .72)
# profilul (rază, înălțime); ochii (x, z, cât de mari) și gura (z); culoarea; țesătura; cât de turtită pe adâncime
FEL = dict(
    caciula=dict(prof=((0, 0), (.80, 0), (1.06, .04), (1.13, .22), (1.12, .52), (1.07, .80), (.98, 1.08), (.82, 1.33), (.57, 1.52), (.29, 1.61), (0, 1.635)), x=.31, z=1.04, ok=.92, gura=.66, cul=(.33, .68, .03), tip="tricot"),
    fular=dict(prof=((0, 0), (.80, 0), (1.00, .05), (1.08, .22), (1.09, .50), (1.07, .78), (1.02, 1.04), (.90, 1.24), (.70, 1.33), (.40, 1.30), (0, 1.28)), x=.31, z=.93, ok=.88, gura=.54, cul=(1.0, .30, .015), tip="tricot"),
    geaca=dict(prof=((0, 0), (.78, 0), (.98, .05), (1.06, .22), (1.08, .50), (1.07, .80), (1.03, 1.12), (.92, 1.40), (.72, 1.60), (.40, 1.68), (0, 1.69)), x=.31, z=1.16, ok=.92, gura=.74, cul=(.86, .030, .028), tip="puf"),
    pulover=dict(prof=((0, 0), (.80, 0), (.97, .04), (1.03, .20), (1.03, .50), (1.02, .80), (.98, 1.12), (.88, 1.40), (.66, 1.60), (.36, 1.68), (0, 1.69)), x=.31, z=1.18, ok=.94, gura=.76, cul=(.30, .085, .74), tip="tricot"),
    cizma=dict(prof=((0, 0), (.62, 0), (.80, .05), (.87, .22), (.87, .55), (.87, .90), (.88, 1.25), (.89, 1.55), (.86, 1.70), (.50, 1.74), (0, 1.74)), x=.28, z=1.33, ok=.86, gura=.93, obr=.30, cul=(.006, .13, .74), tip="cauciuc"),
    soseta=dict(prof=((0, 0), (.58, 0), (.72, .05), (.78, .22), (.78, .55), (.78, .90), (.79, 1.25), (.80, 1.55), (.76, 1.70), (.45, 1.74), (0, 1.74)), x=.26, z=1.33, ok=.80, gura=.95, obr=0, cul=(.006, .56, .58), tip="tricot"),
    manusa=dict(prof=((0, 0), (.60, 0), (.71, .04), (.74, .20), (.76, .46), (.86, .80), (.92, 1.20), (.90, 1.58), (.74, 1.92), (.42, 2.13), (0, 2.20)), x=.28, z=1.40, ok=.88, gura=.98, obr=.34, cul=(.035, .30, .95), tip="tricot", yk=.80),
)
# îmbrăcate pe cel mic: aceeași haină, croită pe corpul lui (în coordonatele lui, deci se turtește și se apleacă odată cu el); fața e mică, pe burtă
FEL.update(
    pulover_p=dict(FEL["pulover"], prof=((0, 0), (.84, 0), (1.06, .05), (1.155, .20), (1.175, .40), (1.15, .57), (1.04, .66), (.55, .68), (0, .68)), x=.17, z=.43, ok=.44, gura=.22, obr=0),
    geaca_p=dict(FEL["geaca"], prof=((0, .0), (.95, .0), (1.22, .03), (1.36, .11), (1.40, .20), (1.36, .30), (1.265, .355), (1.33, .42), (1.355, .50), (1.31, .60), (1.12, .68), (.55, .69), (0, .69)), x=.27, z=.435, ok=.46, gura=.14, obr=0),
    # miezul fularului stă adânc în corp: unul lat se vedea prin gura deschisă, ca niște dinți uriași (docs/GRESELI.md, 2.109)
    fular_p=dict(FEL["fular"], prof=((0, .52), (.36, .52), (.46, .54), (.50, .59), (.46, .64), (.36, .66), (0, .66)), x=.2, z=.7, ok=.4, gura=.6, obr=0),
)
assert all(r <= .55 or z <= .70 for k, d in FEL.items() if k.endswith("_p") for r, z in d["prof"]), "miezul unei haine purtate ajunge în dreptul gurii (docs/GRESELI.md, 2.109)"
TAB = {}


def brat_p(s, k, l=.62):
    """Brațul celui îmbrăcat: umărul stă mai jos decât al lui Blup, ca mâneca să iasă din haină, nu din obraz. k = cât e ridicat."""
    a = math.radians(-30 + 105 * k); sh = np.array([s * .80, -.05, .44]); d = np.array([s * math.cos(a), -.08, math.sin(a)]); return np.array([sh, sh + d * (.10 + l * .5), sh + d * (.20 + l)])


def _tab(fel):
    if fel not in TAB: TAB[fel] = B._table(np.array(FEL[fel]["prof"], F))
    return TAB[fel]


# ---------------------------------------------------------------- piese: puncte în corpul în repaus, triunghiuri
def strung(P, n=72, coaste=0, amp=0.0, yk=.93, z0=0.0):
    """Suprafață de rotație dintr-un profil (rază, înălțime); „coaste” = câte dungi în relief, ca la manșeta tricotată."""
    P = np.asarray(P, float); a = np.linspace(0, 2 * math.pi, n, endpoint=False); r = P[:, 0:1] + (amp * np.cos(coaste * a)[None] if coaste else 0) * (P[:, 0:1] > .02)
    return np.stack([r * np.sin(a), -r * np.cos(a) * yk, np.repeat(P[:, 1:2] + z0, n, 1)], -1).reshape(-1, 3), B.grid_faces(len(P), n, True)


def inel(R, z, r, h=None, n=96, coaste=0, amp=0.0, yk=.93, m=14):
    """Bandă rotunjită în jurul corpului: raza R, la înălțimea z, grosimea r, înălțimea h."""
    h = h or r; t = np.linspace(0, 2 * math.pi, m + 1); return strung(np.stack([R + r * np.cos(t), z + h * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .6], 1), n, coaste, amp, yk)


def capac(R, z, yk=.93, n=48):  # evantai de triunghiuri: cu inele, cele din mijloc n-aveau suprafață și rămânea o pată neagră
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); v = np.vstack([[(0, 0, z)], np.stack([R * np.sin(a), -R * np.cos(a) * yk, np.full(n, z)], 1)]); i = np.arange(n); return v, np.stack([np.zeros(n, int), i + 1, (i + 1) % n + 1], 1)


def bila(c, r, zgura=0.0, nu=26, nv=40):
    a, b = np.linspace(0, math.pi, nu), np.linspace(0, 2 * math.pi, nv, endpoint=False); A, C = np.meshgrid(a, b, indexing="ij"); k = 1 + zgura * (np.sin(9 * C + 3 * np.sin(4 * A)) * np.sin(8 * A) + .6 * np.sin(17 * C + 2) * np.sin(15 * A + 1)); r = np.broadcast_to(r, 3)
    return np.stack([c[0] + r[0] * k * np.sin(A) * np.cos(C), c[1] + r[1] * k * np.sin(A) * np.sin(C), c[2] + r[2] * k * np.cos(A)], -1).reshape(-1, 3), B.grid_faces(nu, nv, True)


def cilindru(P, r, n=20, coaste=0, amp=0.0):
    """Bandă rotundă pe drumul P (manșeta unei mâneci), cu raza r[i]."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N0 = np.cross(T, (0, 1, 0)); N0 /= np.linalg.norm(N0, axis=1)[:, None]; K = np.cross(T, N0); a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    q = (np.asarray(r, float)[:, None] + (amp * np.cos(coaste * a)[None] if coaste else 0))[..., None]; return (P[:, None] + q * (np.cos(a)[None, :, None] * N0[:, None] + np.sin(a)[None, :, None] * K[:, None])).reshape(-1, 3), B.grid_faces(len(P), n, True)


def uneste(L):
    V, Fc, n = [], [], 0
    for v, f in L: V.append(v); Fc.append(np.asarray(f) + n); n += len(v)
    return np.vstack(V), np.vstack(Fc)


def curba(P, n=8):
    """Drum neted prin puncte (Catmull-Rom)."""
    q = np.asarray(P, float); q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); o = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack([*o, q[-2:-1]])


def maneca(s, k, puf=False):
    """Drumul unei mâneci: umărul, cotul, manșeta. k = cât e ridicată."""
    a = math.radians(-66 + 118 * k); sh = np.array([s * .84, .0, 1.16]); d = np.array([s * math.cos(a), -.10, math.sin(a)]); return np.array([sh, sh + d * .36, sh + d * (.78 if puf else .86)])


# ---------------------------------------------------------------- țesătura
def _m(N, L, op, *a):
    n = N.new("ShaderNodeMath"); n.operation = op
    for i, x in enumerate(a):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]


def _moale(N, L, x, w=.012):
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs["From Min"].default_value = -w; r.inputs["From Max"].default_value = w; L.new(x, r.inputs["Value"]); return r.outputs[0]


def _unde(N, L):
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "rp"; s = N.new("ShaderNodeSeparateXYZ"); L.new(at.outputs["Vector"], s.inputs[0]); x, y, z = s.outputs; return x, y, z, _m(N, L, "ARCTAN2", x, _m(N, L, "MULTIPLY", y, -1.0))


def tesatura(mat, fel, tip):
    """Jeleul devine lână, nailon sau cauciuc: lumina nu mai intră în el, apar ochiurile tricotate, dungile și petele de altă culoare."""
    N, L = mat.node_tree.nodes, mat.node_tree.links; b = N["Principled BSDF"]; b.inputs["Subsurface Weight"].links[0].from_node.inputs[1].default_value = dict(tricot=.10, puf=.12, cauciuc=.05)[tip]
    for k, v in dict(tricot={"Roughness": .88, "Coat Weight": 0.0, "Sheen Weight": .45, "Specular IOR Level": .25}, puf={"Roughness": .42, "Coat Weight": .25, "Coat Roughness": .25}, cauciuc={"Roughness": .20, "Coat Weight": .9})[tip].items(): b.inputs[k].default_value = v
    b.inputs["Emission Strength"].default_value = .10; x, y, z, a = _unde(N, L); masca = []; purtat = fel.endswith("_p"); fel = fel.removesuffix("_p")
    if fel == "soseta":
        t = _m(N, L, "ADD", z, _m(N, L, "MULTIPLY", _m(N, L, "MINIMUM", _m(N, L, "ADD", y, .55), 0.0), .9)); u = _m(N, L, "SUBTRACT", _m(N, L, "PINGPONG", _m(N, L, "ADD", t, 3.02), .17), .085); masca.append((_moale(N, L, u), (.94, .90, .82)))
        varf = _m(N, L, "MAXIMUM", _m(N, L, "SUBTRACT", -1.10, y), _m(N, L, "SUBTRACT", y, _m(N, L, "ADD", .30, _m(N, L, "MULTIPLY", z, .9)))); masca.append((_moale(N, L, varf), (1.0, .25, .05)))
    if fel == "fular" and purtat: masca.append((_moale(N, L, _m(N, L, "SUBTRACT", _m(N, L, "PINGPONG", _m(N, L, "ADD", a, 28 * math.pi / 9), math.pi / 9), math.pi / 18), .03), CREM))  # sub gură, o dungă portocalie
    elif fel == "fular": tura = _m(N, L, "MULTIPLY", _moale(N, L, _m(N, L, "SUBTRACT", z, .665), .01), math.pi / 11); masca.append((_moale(N, L, _m(N, L, "SUBTRACT", _m(N, L, "PINGPONG", _m(N, L, "ADD", _m(N, L, "ADD", a, tura), 10.0), math.pi / 9), math.pi / 18), .03), CREM))
    if fel == "pulover":
        zig = _m(N, L, "ADD", _m(N, L, "MULTIPLY", _m(N, L, "PINGPONG", _m(N, L, "ADD", a, 10.0), math.pi / 11), .30 if purtat else .42), .22 if purtat else .33)
        for q in ((0.0, .09) if purtat else (0.0, .115)): masca.append((_moale(N, L, _m(N, L, "SUBTRACT", .023 if purtat else .030, _m(N, L, "ABSOLUTE", _m(N, L, "SUBTRACT", z, _m(N, L, "ADD", zig, q - .06))))), (.95, .90, .84)))
    if fel == "manusa":  # un fulg mare, pe dosul palmei nu încape: rămân două dungi albe deasupra manșetei
        for q in (.47, .56): masca.append((_moale(N, L, _m(N, L, "SUBTRACT", .026, _m(N, L, "ABSOLUTE", _m(N, L, "SUBTRACT", z, q)))), (.95, .92, .86)))
    sus = N["CUL"].outputs[0]; dst = [q.to_socket for q in sus.links]
    for m, c in masca: k = N.new("ShaderNodeMix"); k.data_type = "RGBA"; k.inputs[7].default_value = (*c, 1); L.new(m, k.inputs[0]); L.new(sus, k.inputs[6]); sus = k.outputs[2]
    for q in dst: L.new(sus, q)
    if tip == "tricot":  # ochiurile: coloane drepte, cu rânduri în V
        c = _m(N, L, "ABSOLUTE", _m(N, L, "SINE", _m(N, L, "MULTIPLY", a, 21.0))); h = _m(N, L, "ADD", _m(N, L, "MULTIPLY", c, .55), _m(N, L, "MULTIPLY", _m(N, L, "SINE", _m(N, L, "ADD", _m(N, L, "MULTIPLY", z, 82.0), _m(N, L, "MULTIPLY", c, 2.6))), .30))
        gu = N.new("ShaderNodeAttribute"); gu.attribute_name = "gura"; h = _m(N, L, "MULTIPLY", h, _moale(N, L, _m(N, L, "SUBTRACT", gu.outputs["Fac"], .03), .02)); u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .55; u.inputs["Distance"].default_value = .022; L.new(h, u.inputs["Height"]); L.new(u.outputs[0], b.inputs["Normal"])


def lana(name, cul): m = B.simple(name, cul, .9, 0, .12, .03); m.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = .5; return m


# ---------------------------------------------------------------- hainele
class Haina(B.Blup):
    def __init__(s, coll, fel, name=None, parte=1):
        s.fel, s.parte, s.d = fel, parte, FEL[fel]; nm = name or fel
        with s: super().__init__(coll, nm); s.mic = []; s._piese(coll, nm)
        tesatura(s.mat, fel, s.d["tip"]); s.colour(s.d["cul"])

    def __enter__(s):
        s._v = dict(B.EYE), B.MOUTH_Z, B.TAB, B.ALT, B.YK; d = s.d; r = _R; B.EYE.update(x=d["x"], z=d["z"], r=tuple(q * d["ok"] for q in r)); B.MOUTH_Z = d["gura"]; B.YK = d.get("yk", .93); B.TAB = _tab(s.fel); B.ALT = 1.0

    def __exit__(s, *_): B.EYE.update(s._v[0]); B.MOUTH_Z, B.TAB, B.ALT, B.YK = s._v[1:]

    def _ob(s, coll, n, mat, vf): me = bpy.data.meshes.new(n); me.materials.append(mat); o = bpy.data.objects.new(n, me); o.parent = s.root; coll.objects.link(o); s.mic.append((o, vf))  # vf: (puncte, triunghiuri) sau o funcție de poză

    def _piese(s, coll, nm):
        fel, yk, inch = s.fel, B.YK, lambda n, c: B.simple(nm + n, c, .9)
        if fel == "pulover_p": m2 = lana(nm + "margine", (.95, .90, .84)); s._ob(coll, nm + "guler", m2, uneste([inel(1.035, .66, .075, .10, 150, 44, .016, yk), inel(1.075, .085, .07, .10, 180, 48, .014, yk)])); s._ob(coll, nm + "manseta", m2, lambda p: s._mansete(p, .205, 16))
        if fel == "geaca_p":
            cu, gb = B.simple(nm + "guler", (.36, .008, .012), .55, .15, .08), B.simple(nm + "fermoar", (1.0, .56, .02), .25, .8); s._ob(coll, nm + "guler", cu, uneste([inel(1.04, .665, .10, .11, yk=yk), inel(1.18, .045, .12, .065, yk=yk)])); s._ob(coll, nm + "manseta", cu, lambda p: s._mansete(p, .215, 0))
            fz = lambda z: float(B.front(0, z)[0][1])  # cât de în față e stofa la înălțimea z
            s._ob(coll, nm + "fermoar", gb, uneste([bila((0, fz(z) - .008, z), (.050, .040, .034), nu=10, nv=16) for z in np.arange(.05, .66, .052)] + [bila((0, fz(.50) - .055, .50), (.058, .040, .105), nu=12, nv=18)]))
        if fel == "fular_p": s._coada(coll, nm, ((.56, -1.12, .68), (.68, -1.28, .60), (.74, -1.38, .43), (.76, -1.38, .20), (.78, -1.35, .02)), (.86, .51, 0.0), .21)
        if fel == "caciula":
            cr = lana(nm + "crem", CREM); s._ob(coll, nm + "banda", cr, inel(1.12, .24, .10, .25, 180, 45, .022, yk)); s._ob(coll, nm + "mot", cr, bila((0, .02, 1.80), .37, .055, 40, 64))
        if fel == "fular": s._ob(coll, nm + "gol", inch("gol", (.52, .10, .008)), capac(.36, 1.395, yk)); s._coada(coll, nm); s._coada(coll, nm, ((-.78, -.60, 1.18), (-.98, -.74, 1.00), (-1.05, -.80, .74), (-1.07, -.82, .46), (-1.08, -.83, .30)), (.72, -.69, 0.0), .24, "st")
        if fel == "geaca":
            cu, gb = B.simple(nm + "guler", (.36, .008, .012), .55, .15, .08), B.simple(nm + "fermoar", (1.0, .56, .02), .25, .8)
            s._ob(coll, nm + "guler", cu, uneste([inel(.60, 1.74, .13, .20, yk=yk), inel(1.08, .085, .10, .085, yk=yk)])); s._ob(coll, nm + "gol", inch("gol", (.055, .003, .006)), capac(.58, 1.80, yk))
            s._ob(coll, nm + "fermoar", gb, uneste([bila((0, -1.235 * yk + .10 * abs(z - .30), z), (.050, .045, .040), nu=10, nv=16) for z in np.arange(.05, .50, .062)] + [bila((0, -1.235 * yk - .03, .40), (.055, .035, .10), nu=12, nv=18)] + [bila((0, float(np.interp(z, (1.30, 1.40, 1.50, 1.60), (-.914, -.866, -.807, -.704))) - .012, z), (.046, .042, .038), nu=10, nv=16) for z in np.arange(1.33, 1.62, .058)] + [bila((0, -.945, 1.27), (.050, .032, .085), nu=12, nv=18)])); s._ob(coll, nm + "manseta", cu, lambda p: s._mansete(p, .215, 0))
            s._ob(coll, nm + "buzunar", cu, uneste([cilindru(np.array([(q * math.sin(t) * 1.225, -math.cos(t) * 1.225 * yk, z) for t, z in ((.52, .20), (.55, .29), (.60, .38), (.66, .47))]), (.022, .032, .032, .022), 12) for q in (-1, 1)]))
        if fel == "pulover":
            m2 = lana(nm + "margine", (.95, .90, .84)); s._ob(coll, nm + "guler", m2, uneste([inel(.50, 1.72, .10, .19, 120, 30, .016, yk), inel(1.01, .11, .055, .125, 180, 48, .014, yk)])); s._ob(coll, nm + "gol", inch("gol", (.05, .012, .12)), capac(.50, 1.74, yk)); s._ob(coll, nm + "manseta", m2, lambda p: s._mansete(p, .225, 16))
        if fel == "cizma":
            cr = B.simple(nm + "crem", (.95, .84, .60), .35, .5); s._ob(coll, nm + "buza", cr, inel(.88, 1.83, .085, .10, yk=yk)); s._ob(coll, nm + "tub", s.mat, inel(.86, 1.74, .05, .12, yk=yk)); s._ob(coll, nm + "gol", inch("gol", (.004, .012, .06)), capac(.84, 1.80, yk)); s._ob(coll, nm + "talpa", cr, s._talpa())
        if fel == "soseta": s._ob(coll, nm + "banda", lana(nm + "banda", (1.0, .25, .05)), inel(.79, 1.80, .060, .20, 140, 34, .018, yk)); s._ob(coll, nm + "gol", inch("gol", (.012, .06, .07)), capac(.75, 1.86, yk))
        if fel == "manusa": s._ob(coll, nm + "banda", lana(nm + "banda", (.95, .92, .86)), inel(.73, .20, .11, .21, 140, 32, .018, yk))

    def _mansete(s, p, r, coaste):
        L = []
        for sd, k in zip((-1, 1), getattr(p, "maneci", (.18, .18))):
            P = maneca(sd, k, s.fel == "geaca") if s.fel[-2:] != "_p" else brat_p(sd, k, MANECA[s.fel]); d = (P[2] - P[1]) / np.linalg.norm(P[2] - P[1]); q = np.array([P[2] + d * t for t in (.02, .05, .20, .235, .235, .17)]); L.append(cilindru(q, (r * .93, r * 1.10, r * 1.10, r * .98, r * .62, r * .02), 48, coaste, .012 if coaste else 0))
        return uneste(L)

    def _talpa(s):
        h = .025; ax = [np.arange(a, b, h, dtype=F) for a, b in ((-1.15, 1.15), (-2.05, 1.05), (-.10, .22))]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); el = lambda c, r: (np.sqrt((X / r[0]) ** 2 + ((Y - c) / r[1]) ** 2) - 1) * min(r)
        d = B.smin(el(0, (.90, .84)), el(-.86, (.87, .98)), .12); d = B.smax(d, np.abs(Z - .045) - .06, .05); return B.polygonise(d, np.array([a[0] for a in ax], F), h)

    def _coada(s, coll, nm, pe=((.80, -.62, 1.16), (.96, -.80, .98), (1.02, -.87, .66), (1.03, -.88, .30), (1.11, -.98, .085), (1.34, -1.27, .06)), lat=(.66, .75, 0.0), l=.27, k0=""):
        """Un capăt al fularului: atârnă într-o parte, cu dungi și franjuri. „pe” = drumul lui, „lat” = încotro e lățimea, l = jumătate din ea."""
        P = curba(pe, 9); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; X = np.array(lat); K = np.cross(X, T); K /= np.linalg.norm(K, axis=1)[:, None]
        a = np.linspace(0, 2 * math.pi, 24, endpoint=False); c, q = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .35 * l, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6 * .060; V = P[:, None] + c[None, :, None] * X[None, None] + q[None, :, None] * K[:, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        nm += k0; o1, o2 = lana(nm + "o", s.d["cul"]), lana(nm + "c", CREM); f = B.grid_faces(len(P), 24, True); dunga = (L[f.min(1) // 24] / .24).astype(int) % 2
        for m, k in ((o1, 0), (o2, 1)): s._ob(coll, nm + f"coada{k}", m, (V.reshape(-1, 3), f[dunga == k]))
        cap = P[-1]; d = T[-1]; s._ob(coll, nm + "franjuri", o2, uneste([cilindru(np.array([cap + X * u + d * t + np.array([0, 0, -.018 - .02 * t]) for t in (-.02, .08, .20, .215)]), (.030, .032, .026, .004), 10) for u in np.linspace(-l * .85, l * .85, 8)]))

    def pose(s, p, h=.026):
        fel, sd = s.fel, s.parte; p.brate = 0.0; p.blush = 0.0; p.obr = (s.d["gura"] - .80, s.d.get("obr", .62)); p.brow += (s.d["z"] - 1.245) * 10; plus = []
        if fel in ("geaca", "fular"): p.spr = .001  # sprâncenele ar intra în guler, iar pe umărul abrupt al fularului s-ar rupe
        if fel in ("cizma", "soseta"): r, c = ((.80, .94, .38), (0, -.86, .32)) if fel == "cizma" else ((.72, .88, .37), (0, -.78, .31)); plus.append((lambda X, Y, Z: B.smax(B.sd_ell(X - c[0], Y - c[1], Z - c[2], r), -(Z + .0), .05), .20)); p.loc = ((-1.1, 1.1), (-2.0, 1.1), (-.08, 1.95))
        if fel == "manusa": P = np.array([(sd * .56, -.02, .62), (sd * 1.02, -.06, 1.00), (sd * 1.20, -.10, 1.50)], F); plus.append((lambda X, Y, Z: B.sd_brat(X, Y, Z, P, np.array([.30, .30, .275], F)), .13)); p.loc = ((-1.62, 1.62), (-1.1, 1.1), (-.08, 2.32))
        if fel in ("geaca", "pulover"):
            for q, k in zip((-1, 1), getattr(p, "maneci", (.18, .18))):
                P = maneca(q, k, fel == "geaca").astype(F)
                if fel == "pulover": plus.append((lambda X, Y, Z, P=P: B.sd_brat(X, Y, Z, P, np.array([.27, .245, .215], F)), .12))
                else: plus.append((lambda X, Y, Z, P=P: _pufuri(X, Y, Z, P), .05))
            p.loc = ((-2.1, 2.1), (-1.25, 1.2), (-.08, 2.35))
        if fel == "geaca": plus.append((_colaci, .045)); p.loc = ((-2.1, 2.1), (-1.40, 1.30), (-.08, 2.35))
        if fel == "fular": plus.append((_ture, .05)); p.loc = ((-1.45, 1.45), (-1.40, 1.35), (-.08, 1.6))
        if fel in MANECA:
            for q, k in zip((-1, 1), getattr(p, "maneci", (.18, .18))):
                P = brat_p(q, k, MANECA[fel]).astype(F)
                if fel == "pulover_p": plus.append((lambda X, Y, Z, P=P: B.sd_brat(X, Y, Z, P, np.array([.235, .215, .195], F)), .10))
                else: plus.append((lambda X, Y, Z, P=P: _pufuri(X, Y, Z, P, ((.12, .29), (.56, .30), (1.0, .27))), .045))
            p.loc = ((-2.1, 2.1), (-1.45, 1.40), (-.08, 1.95))
            p.fata = (p.fata[0], p.fata[1], 0.0)  # pe el, haina are doar ochi: o gură atât de mică nu se citește
        if fel == "fular_p": plus.append((_tura_p, .04)); p.loc = ((-1.45, 1.45), (-1.40, 1.35), (-.08, 1.6)); p.fata = (0.0, 0.0, 0.0)
        p.plus = plus
        with s: super().pose(p, h)
        for o, vf in s.mic: v, f = vf(p) if callable(vf) else vf; B.set_mesh(o.data, B.deform(v, p), f)


_R = tuple(B.EYE["r"])
MANECA = dict(pulover_p=.40, geaca_p=.52)  # cât de lungă e mâneca pe el


def _pufuri(X, Y, Z, P, unde=((.08, .33), (.54, .315), (1.0, .285))):
    """Mâneca de geacă: trei pernuțe una după alta."""
    d = np.full(X.shape, 9.0, F)
    for t, r in unde: q = P[0] + (P[2] - P[0]) * t; d = np.minimum(d, np.sqrt((X - q[0]) ** 2 + (Y - q[1]) ** 2 + (Z - q[2]) ** 2) - r)
    return d


def _fata(X, Y, Z, z, rz, rx=.66): return np.exp(-((X / rx) ** 2 + ((Z - z) / rz) ** 2) ** 2) * (Y < 0)  # 1 în dreptul feței: acolo stofa rămâne netedă


def _colaci(X, Y, Z):
    """Pernuțele de pe trupul gecii: inele groase, care se topesc în stofă în dreptul feței."""
    r = np.sqrt(X * X + (Y / B.YK) ** 2); d = np.full(X.shape, 9.0, F)
    for z, R in ((.30, 1.02), (.66, 1.03), (1.02, 1.00), (1.38, .84)): d = np.minimum(d, np.sqrt((r - R) ** 2 + (Z - z) ** 2) - .205)
    return d + .40 * _fata(X, Y, Z, .98, .50)


def _ture(X, Y, Z):
    """Cele două ture ale fularului, una peste alta, puțin strâmbe."""
    r = np.sqrt(X * X + (Y / B.YK) ** 2); d = np.full(X.shape, 9.0, F)
    for z, R, q, sx, sy in ((.34, .86, .345, .04, .05), (.98, .80, .320, -.07, -.06)): d = np.minimum(d, np.sqrt((r - R) ** 2 + (Z - z - sx * X - sy * Y) ** 2) - q)
    return d + .34 * _fata(X, Y, Z, .84, .50)


def _tura_p(X, Y, Z):
    """Fularul pe el: o tură groasă, mai jos în față, ca gura să se deschidă toată deasupra lui."""
    r = np.sqrt(X * X + (Y / B.YK) ** 2); return np.sqrt((r - 1.12) ** 2 * .9 + (Z - .815 - .19 * Y) ** 2) - .17


class Mic(B.Blup):
    """Cel mic, cu fața puțin mai sus: rămâne loc de haine sub gură."""
    FATA = dict(x=.305, z=1.37, ok=.94, gura=.95)

    def __init__(s, coll, name="micul"):
        with s: super().__init__(coll, name)
        s.colour("galben")

    def __enter__(s): s._v = dict(B.EYE), B.MOUTH_Z; d = s.FATA; B.EYE.update(x=d["x"], z=d["z"], r=tuple(q * d["ok"] for q in _R)); B.MOUTH_Z = d["gura"]

    def __exit__(s, *_): B.EYE.update(s._v[0]); B.MOUTH_Z = s._v[1]

    def pose(s, p, h=.02):
        p.brow += 1.0; p.obr = (.14, .92)
        with s: super().pose(p, h)
