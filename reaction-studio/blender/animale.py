"""Animale de jeleu: aceiași ochi, aceeași gură și aceleași mișcări ca la Blup, cu urechi, coadă sau trompă topite în corp.

Fiecare animal e un `blup.Blup` cu trei lucruri în plus: formele lui (`Pose.plus` înainte de ochi, `Pose.dupa` peste gură), petele
(atributul „pata”: burta, botul) și părțile mici de deasupra (nasul, mustățile). Urechile și trompa se mișcă din poză:
`p.ur` = (cât se lasă în lături cea din stânga, cea din dreapta, cât rămân în urmă față/spate), `p.trompa` = cât e ridicată (0–1).
Desenate de noi: nicio culoare, haină sau formă luată de la un personaj cunoscut (docs/GRESELI.md, 1.4)."""
from __future__ import annotations

import math

import bpy
import numpy as np

import blup as B

F = np.float32
CUL = dict(pisica=(1.0, .30, .035), iepure=(.86, .80, .84), elefant=(.17, .30, .80), pinguin=(.012, .075, .36), caine=(1.0, .60, .27), vaca=(.92, .86, .82))
PATA = dict(pisica=(1.0, .80, .58), iepure=(1.0, .93, .93), elefant=(.45, .60, 1.0), pinguin=(.97, .95, .98), caine=(.33, .095, .018), vaca=(.085, .028, .020))
LABA = dict(caine=(.33, .095, .018), vaca=(.085, .028, .020))  # lăbuțele câinelui și copitele vacii: altă culoare decât corpul, ca gesturile să se vadă. Mai închise de atât, peste bot, par murdărie
ROZ = dict(caine=(1.0, .87, .70), vaca=(1.0, .37, .38))  # a treia culoare: rozul din ureche; la câine, botul și burta mai deschise; la vacă, botul
FATA = dict(elefant=dict(x=.40, z=1.42, gura=.64), vaca=dict(x=.37, z=1.34, gura=.67, spr=.55))  # unde stau ochii și gura când nu e loc ca la Blup


def lant(P, r, plat=1.0, mijloc=0.0):
    """Lanț de capsule, turtit pe adâncime în jurul planului y = mijloc."""
    P = np.asarray(P, F).copy(); P[:, 1] = mijloc + (P[:, 1] - mijloc) * plat

    def d(X, Y, Z): return B.sd_brat(X, mijloc + (Y - mijloc) * plat, Z, P, r) / (1 if plat <= 1 else plat ** .5)
    return d


def curba(P, n=14):
    """Catmull-Rom printre punctele P."""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        for u in np.linspace(0, 1, n, endpoint=i == len(Q) - 3): a, b, c, d = Q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


def raze(r, n): return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r)


def _mare(P, k): return P[0] + (P - P[0]) * k if k != 1 else P  # urechea întinsă, când ascultă


def ureche_pisica(l, a, s, k=1.0): return _mare(np.array([(l * .50, .02, 1.50), (l * (.66 + .30 * a), .04 + .10 * s, 1.92 - .10 * a), (l * (.80 + .55 * a), .06 + .24 * s, 2.26 - .34 * a)]), k)


def ureche_iepure(l, a, s): return np.array([(l * .30, .02, 1.70), (l * (.37 + .22 * a), .03 + .12 * s, 2.18 - .04 * abs(a)), (l * (.41 + .72 * a), .04 + .30 * s, 2.62 - .34 * abs(a)), (l * (.40 + 1.12 * a), .02 + .52 * s, 2.96 - .98 * abs(a))])  # a > 0 în afară, a < 0 peste cap


def ureche_caine(l, a, s, k=1.0):
    """Ureche lungă, căzută pe lângă obraz (a = 0); la mirare se ridică în lături ca o aripă (a = 1)."""
    J = np.array([(l * .44, .04, 1.72), (l * .82, .02 + .06 * s, 1.73), (l * 1.07, -.08 + .16 * s, 1.40), (l * 1.13, -.16 + .26 * s, .94)]); U = np.array([(l * .46, .04, 1.70), (l * .86, .06, 1.98), (l * 1.26, .08, 2.08), (l * 1.62, .08, 1.94)])
    return _mare(J * (1 - a) + U * a, k)


def ureche_vaca(l, a, s, k=1.0): return _mare(np.array([(l * .62, .06, 1.66), (l * .98, .08 + .06 * s, 1.72 + .10 * a), (l * 1.30, .08 + .14 * s, 1.62 + .34 * a), (l * 1.52, .06 + .20 * s, 1.44 + .62 * a)]), k)


def trompa(u, leg=0.0, jos=0.0, aer=0.0):
    """De la mijlocul feței în jos și în lături; la 1 se ridică sus, ca un trâmbițat. Nu trece peste gură și nici peste ochi. „jos” = se odihnește, cu
    vârful aproape de podea: când în fața lui stă cineva, vârful nu mai iese printre urechile lui. „aer” = în zbor, trasă pe lângă obraz."""
    J = np.array([(0, -.86, 1.06), (.10, -1.26, .98), (.40, -1.52, .84), (.78, -1.55, .82), (1.06, -1.46, 1.00), (1.10, -1.38, 1.26)])
    S = np.array([(0, -.86, 1.06), (.14, -1.28, 1.02), (.52, -1.52, .98), (.92, -1.50, 1.16), (1.18, -1.36, 1.52), (1.28, -1.22, 1.94)])
    C = np.array([(0, -.86, 1.06), (.11, -1.27, .95), (.42, -1.50, .74), (.80, -1.48, .62), (1.08, -1.32, .62), (1.26, -1.14, .74)])
    A = np.array([(0, -.86, 1.06), (.26, -1.08, .98), (.70, -1.02, 1.00), (1.06, -.78, 1.26), (1.26, -.52, 1.64), (1.30, -.36, 2.06)])
    J = J * (1 - jos) + C * jos; P = (J * (1 - u) + S * u) * (1 - aer) + A * aer; w = np.linspace(0, 1, 6) ** 1.6; P[:, 0] += leg * .22 * w; P[:, 2] += leg * .10 * w; return curba(P, 6)


def coada_pisica(p):
    """Coada pisicii: dreaptă în sus (u), culcată (m) sau îndoită, legănată cu k."""
    k, m, u = getattr(p, "coada", 0.0), getattr(p, "coada_jos", 0.0), getattr(p, "coada_sus", 0.0); return curba(u * np.array([(.55, .62, .22), (1.08, .70, .36), (1.27, .66, .92), (1.16 + .07 * k, .60, 1.48), (1.22 + .22 * k, .58, 1.98)]) + (1 - u) * np.array([(.55, .62, .22), (1.10, .72, .22), (1.44 + .06 * k, .66, .56), (1.40 + .16 * k, .60, 1.02), (1.52 + .34 * k, .58, 1.42)]) * (1 - m) + (1 - u) * m * np.array([(.55, .62, .20), (.98, .74, .18), (1.34, .70, .24 + .03 * k), (1.62, .54, .34 + .08 * k), (1.70, .34, .56 + .12 * k)]), 6)


def forme(fel, p):
    a, b, s = getattr(p, "ur", (0, 0, 0)); K = getattr(p, "ur_k", (1.0, 1.0)); plus, dupa, loc = [], [], None; mare = max(K) - 1
    if fel == "pisica":
        for l, q, e in ((-1, a, K[0]), (1, b, K[1])): P = curba(ureche_pisica(l, q, s, e), 5); plus.append((lant(P, raze((.30, .20, .05), len(P)) * e ** .5, 1.5, .03), .10))
        P = coada_pisica(p); plus.append((lant(P, raze((.15, .14, .13, .125, .13), len(P))), .10)); loc = ((-1.2 - 1.2 * mare, 2.2), (-1.35, 1.12), (0, 2.62 + 1.1 * mare))
    if fel == "iepure":
        for l, q in ((-1, a), (1, b)): P = curba(ureche_iepure(l, q, s), 5); plus.append((lant(P, raze((.13, .19, .21, .12), len(P)), 1.6, .03), .09))
        loc = ((-1.9, 1.9), (-1.35, 1.12), (0, 3.26))
    if fel == "elefant":
        for l, q in ((-1, a), (1, b)):
            c, sn = math.cos(l * (.30 + .9 * q + .4 * s)), math.sin(l * (.30 + .9 * q + .4 * s))

            def ur(X, Y, Z, l=l, c=c, sn=sn): x, y = X - l * .84, Y - .10; u, v = c * x + sn * y, -sn * x + c * y; return B.sd_ell(u - l * .52, v, Z - 1.24 + .10 * np.abs(u), (.66, .15, .72))
            plus.append((ur, .10))
        P = trompa(getattr(p, "trompa", 0.0), getattr(p, "leg", 0.0), getattr(p, "tr_jos", 0.0), getattr(p, "tr_aer", 0.0)); dupa.append((lant(P, raze((.27, .23, .20, .175, .165, .19), len(P))), .10)); loc = ((-2.3, 2.3), (-2.0, 1.12), (0, 2.4))
    if fel == "caine":
        for l, q, e in ((-1, a, K[0]), (1, b, K[1])): P = curba(ureche_caine(l, q, s, e), 5); plus.append((lant(P, raze((.14, .185, .235, .215), len(P)) * e ** .5, 1.55, 0.0), .09))
        k = getattr(p, "coada", 0.0); P = curba(np.array([(.42, .66, .26), (.86, .86, .52), (1.10 + .10 * k, .86, .92), (1.06 + .34 * k, .82, 1.28)]), 6); plus.append((lant(P, raze((.17, .15, .13, .10), len(P))), .10)); loc = ((-1.95 - 1.3 * mare, 1.95 + 1.3 * mare), (-1.35, 1.25), (0, 2.42 + .5 * mare))
    if fel == "vaca":
        for l, q, e in ((-1, a, K[0]), (1, b, K[1])): P = curba(ureche_vaca(l, q, s, e), 5); plus.append((lant(P, raze((.12, .18, .19, .07), len(P)) * e ** .5, 1.5, .07), .07))
        plus.append((lambda X, Y, Z: B.sd_ell(X, Y + .74, Z - .86, (.60, .34, .36)), .16))  # botul, puțin ieșit în față
        for x, y, z, r in ((-.17, -.40, 1.98, .85), (.00, -.52, 1.90, 1.1), (.19, -.36, 2.03, .85)): P = curba(np.array([(x * .5, .10, 1.84), (x * .8 + .03, -.14, 2.09), (x * 1.3 + .06, y, z)]), 5); plus.append((lant(P, r * raze((.17, .15, .045), len(P))), .10))  # moțul: trei șuvițe topite una în alta
        k = getattr(p, "coada", 0.0); P = curba(np.array([(.50, .70, .60), (.98, .92, .82), (1.34 + .10 * k, .90, .58), (1.46 + .30 * k, .84, .20)]), 6); plus.append((lant(P, raze((.09, .075, .07, .13), len(P))), .07)); loc = ((-1.85 - 1.0 * mare, 1.85 + 1.0 * mare), (-1.42, 1.25), (0, 2.42 + .5 * mare))
    return plus, dupa, loc


def umbra_elefant(u, e, h=.030):
    """Umbra elefantului văzut dintr-o parte, cu trompa spre stânga: așa îl știu copiii din cărți. u = cât e trompa de sus, e = urechea care bate.
    Urechea se vede ca la un teatru de umbre: o dungă subțire de lumină în jurul ei. Trupul iese din geam: e prea mare."""
    J = np.array([(-.45, 0, 1.45), (-.84, 0, 1.18), (-1.00, 0, .80), (-1.16, 0, .56), (-1.42, 0, .62)]); S = np.array([(-.45, 0, 1.45), (-.92, 0, 1.30), (-1.24, 0, 1.46), (-1.35, 0, 1.86), (-1.13, 0, 2.24)]); P = curba(J * (1 - u) + S * u, 7)
    ax = [np.arange(a, b, h, dtype=F) for a, b in ((-1.75, 2.6), (-.12, .12), (-.06, 2.62))]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); el = lambda c, r, X=X: (np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Z - c[1]) / r[1]) ** 2) - 1) * min(r)  # noqa: E731
    d = B.smin(el((-.10, 1.56), (.60, .56)), el((1.25, 1.16), (1.15, 1.02)), .22); d = B.smin(d, el((-.30, 1.14), (.27, .17)), .12); c, s = math.cos(.16), math.sin(.16)
    for x in (.62, 1.75): d = B.smin(d, B.sd_brat(X, np.zeros_like(Y), Z, np.array([(x, 0, .72), (x - .04, 0, .22)], F), np.array([.30, .27])), .10)
    d = B.smin(d, B.sd_brat(X, np.zeros_like(Y), Z, P.astype(F), raze((.27, .22, .175, .15, .165), len(P))), .10); q, w = X - .02, Z - 1.98; a, b = c * q + s * w, -s * q + c * w; r = (.52 * (1 - .28 * e), .70); ur = (np.sqrt(((a - r[0] * .92) / r[0]) ** 2 + ((b + .42) / r[1]) ** 2) - 1) * min(r); d = np.minimum(d, ur); d = np.maximum(d, .030 - np.abs(ur + .012))
    v, f = B.polygonise(np.maximum(d, np.abs(Y) - .06), np.array([g[0] for g in ax], F), h); return v, f


def moale(d, k=.05): u = np.clip(.5 - d / (2 * k), 0, 1); return u * u * (3 - 2 * u)


def elipsa(x, z, c, r): return (np.sqrt(((x - c[0]) / r[0]) ** 2 + ((z - c[1]) / r[1]) ** 2) - 1) * min(r)


def pete(fel, v, p):
    """(cât din culoarea a doua, cât roz în ureche) pentru fiecare punct al corpului în repaus."""
    x, y, z = v[:, 0], v[:, 1], v[:, 2]; fata = y < -.10; a, b, s = getattr(p, "ur", (0, 0, 0)); K = getattr(p, "ur_k", (1.0, 1.0)); pata, roz = np.zeros(len(v), F), np.zeros(len(v), F)
    if fel == "pisica":
        pata = moale(np.minimum(elipsa(x, z, (0, .84), (.50, .27)), elipsa(x, z, (0, .18), (.62, .40)))) * fata
        for l, q, e in ((-1, a, K[0]), (1, b, K[1])): P = curba(ureche_pisica(l, q, s, e), 5); P = P[2:] + (0, -.10, .02); roz = np.maximum(roz, moale(B.sd_brat(x, np.full_like(y, 0), z, P * (1, 0, 1), raze((.15, .11, .01), len(P)) * e ** .5), .035) * (y < -.02) * (z > 1.60))
    if fel == "iepure":
        pata = moale(np.minimum(elipsa(x, z, (0, .84), (.46, .27)), elipsa(x, z, (0, .18), (.60, .40)))) * fata
        for l, q in ((-1, a), (1, b)): P = curba(ureche_iepure(l, q, s), 5)[3:]; roz = np.maximum(roz, moale(B.sd_brat(x, np.full_like(y, 0), z, P * (1, 0, 1), raze((.05, .115, .13, .05), len(P))), .025) * (y < P[0, 1]) * (z > 1.95))
    if fel == "elefant":
        pata = moale(elipsa(x, z, (0, .20), (.62, .36))) * fata
        for l, q in ((-1, a), (1, b)):  # numai pe fața urechii, oricum ar bate ea: un braț ridicat prin dreptul ei rămâne albastru
            t = l * (.30 + .9 * q + .4 * s); X, Y = x - l * .84, y - .10; u, w = math.cos(t) * X + math.sin(t) * Y, -math.sin(t) * X + math.cos(t) * Y; zu = z - 1.24 + .10 * np.abs(u)
            roz = np.maximum(roz, moale(elipsa(u, zu, (l * .60, 0), (.42, .50)), .035) * moale(np.abs(B.sd_ell(u - l * .52, w, zu, (.66, .15, .72))) - .055, .03) * (w < -.02))
    if fel == "caine":
        roz = moale(np.minimum(elipsa(x, z, (0, .83), (.52, .30)), elipsa(x, z, (0, .16), (.64, .40)))) * fata
        for l, q, e in ((-1, a, K[0]), (1, b, K[1])): P = curba(ureche_caine(l, q, s, e), 5)[2:]; pata = np.maximum(pata, moale(B.sd_brat(x, y / 1.3, z, P * (1, 1 / 1.3, 1), raze((.20, .26, .28, .24), len(P)) * e ** .5) - .01, .03) * (np.abs(x) > .50))
        pata = np.maximum(pata, moale(elipsa(x, z, (.34, 1.30), (.375, .43)) + .03 * np.sin(4 * x + 6 * z), .03) * fata * (1 - roz))
    if fel == "vaca":
        roz = moale(elipsa(x, z, (0, .85), (.60, .36)), .045) * fata; val = .05 * np.sin(5.2 * x + 1.3) * np.sin(4.1 * z + .6) + .03 * np.sin(8.3 * z - 3 * x)
        for c, r in (((.50, -.50, 1.50), (.47, .60, .47)), ((-1.02, -.10, .56), (.46, .62, .44)), ((-.52, .40, 1.66), (.40, .52, .34)), ((.86, -.30, .16), (.44, .52, .24)), ((.30, .95, .9), (.55, .5, .5))): pata = np.maximum(pata, moale(B.sd_ell(x - c[0], y - c[1], z - c[2], r) + val, .035))
        for l, q, e in ((-1, a, K[0]), (1, b, K[1])):
            P = curba(ureche_vaca(l, q, s, e), 5); u = moale(B.sd_brat(x, y, z, P[1:], raze((.24, .30, .27, .16), len(P) - 1) * e ** .5), .03) * np.clip((np.abs(x) - .62) / .06, 0, 1); pata = np.maximum(pata, u); Q = P[4:-1]; roz = np.maximum(roz, moale(B.sd_brat(x, np.zeros_like(y), z, Q * (1, 0, 1), raze((.05, .11, .10, .03), len(Q)) * e), .025) * (y < .02) * (np.abs(x) > .86))
        pata = np.maximum(pata, moale(B.sd_ell(x, y + .16, z - 2.04, (.40, .52, .22)), .03) * (z > 1.84)); pata = np.maximum(pata, moale(np.sqrt((x - 1.46) ** 2 + (y - .84) ** 2 + (z - .20) ** 2) - .24, .03) * (x > 1.15)); pata = pata * (1 - roz)
    if fel == "pinguin":
        pata = moale(np.minimum(np.minimum(elipsa(x, z, (-.30, 1.24), (.42, .46)), elipsa(x, z, (.30, 1.24), (.42, .46))), elipsa(x, z, (0, .52), (.66, .66)))) * fata
    return pata.astype(F), roz.astype(F)


def lungi(p): return [] if not p.brat else (p.brat if isinstance(p.brat, list) else [p.brat])


def pe_brat(v, p):
    """1 pe corp, 0 pe un braț lung: laba dusă la gură rămâne de culoarea blănii, nu ia culoarea botului (docs/GRESELI.md, 2.93)."""
    m = np.ones(len(v), F)
    for w in lungi(p): m = np.minimum(m, np.clip((B.sd_brat(v[:, 0], v[:, 1], v[:, 2], *w[1:]) - .016) / .030, 0, 1))
    return m


def labe(v, p):
    """Capătul fiecărui braț, scurt sau lung. Fără culoarea lui, o labă peste corpul de aceeași culoare nu se vede (docs/GRESELI.md, 2.93)."""
    o = np.zeros(len(v), F); L = {w[0]: w for w in lungi(p)}
    for s, a, ff in ((-1, p.armL, p.armF[0]), (1, p.armR, p.armF[1])):
        if s in L: P = np.asarray(L[s][1], float); a, b, r = P[-4], P[-1], .44
        else:
            e = p.brate[(s + 1) // 2] if isinstance(p.brate, (tuple, list)) else p.brate
            if e < .5: continue
            a, b = B.arm_pts(s, a, ff); r = .24
        t = (b - a) / (np.linalg.norm(b - a) + 1e-9); d = v - b; o = np.maximum(o, moale(np.maximum(-(d @ t) - .015, np.sqrt((d * d).sum(1)) - r), .028))
    return o


def cu_pata(mat, cul, roz=(1.0, .20, .32), laba=None):
    """A doua culoare, unde spune atributul „pata”; urechea roz, unde spune „roz”; lăbuțele, unde spune „laba”."""
    N, L = mat.node_tree.nodes, mat.node_tree.links; sus = N["CUL"].outputs[0]; dst = [q.to_socket for q in sus.links]
    for nume, c in (("pata", cul), ("roz", roz), ("laba", laba)):
        if c is None: continue
        at = N.new("ShaderNodeAttribute"); at.attribute_name = nume; m = N.new("ShaderNodeMix"); m.data_type = "RGBA"; m.name = "M_" + nume; m.inputs[7].default_value = (*c, 1); L.new(at.outputs["Fac"], m.inputs[0]); L.new(sus, m.inputs[6]); sus = m.outputs[2]
    for q in dst: L.new(sus, q)


class Animal(B.Blup):
    def __init__(s, coll, fel, name=None, labe=False):
        s.fel, s.labe = fel, labe and fel in LABA; s.loc_fata = FATA.get(fel, {}); nm = name or fel
        with s: super().__init__(coll, nm)
        cu_pata(s.mat, PATA[fel], ROZ.get(fel, (1.0, .20, .32)), LABA.get(fel) if labe else None); s.colour(CUL[fel]); nas = dict(pisica=(1.0, .16, .22), iepure=(1.0, .22, .32), pinguin=(1.0, .30, .01), caine=(.045, .016, .014)).get(fel); s.mic = []
        if nas: s.mic.append(s._ob(coll, nm + "nas", B.simple(nm + "nas", nas, .28, .7, .4, .05), s._nas()))
        if fel == "pisica": s.mic.append(s._ob(coll, nm + "mustati", B.simple(nm + "mustati", (.16, .03, .02), .5), s._mustati()))
        if fel == "vaca": s.mic += [s._ob(coll, nm + "coarne", B.simple(nm + "coarne", (1.0, .80, .52), .34, .4, .15, .05), s._coarne()), s._ob(coll, nm + "nari", B.simple(nm + "nari", (.42, .045, .07), .45, .2), s._nari())]

    def __enter__(s): s._v = dict(B.EYE), B.MOUTH_Z; B.EYE.update(x=s.loc_fata.get("x", B.EYE["x"]), z=s.loc_fata.get("z", B.EYE["z"])); B.MOUTH_Z = s.loc_fata.get("gura", B.MOUTH_Z)
    def __exit__(s, *_): B.EYE.update(s._v[0]); B.MOUTH_Z = s._v[1]

    def _ob(s, coll, n, mat, vf): me = bpy.data.meshes.new(n); me.materials.append(mat); o = bpy.data.objects.new(n, me); o.parent = s.root; coll.objects.link(o); return o, vf

    def _nas(s):
        """Nasul: o pernuță rotunjită, mai lată sus (la pinguin, un cioc scurt)."""
        q, n = B.front(0, 1.00); h = .016; r = dict(pinguin=(.15, .24, .085), caine=(.155, .10, .105)).get(s.fel, (.105, .07, .07)); ax = [np.arange(-.34, .34, h, dtype=F)] * 3; X, Y, Z = np.meshgrid(*ax, indexing="ij"); k = 1 - .9 * np.clip(-Z / r[2], 0, 1) * .45
        d = B.sd_ell(X / k, Y, Z, r); v, f = B.polygonise(d, np.array([a[0] for a in ax], F), h); return v + q + n * .012, f

    def _coarne(s):
        """Două cornițe scurte, curbate spre interior, din care se vede numai ce iese din cap."""
        h = .02; ax = [np.arange(a, b, h, dtype=F) for a, b in ((-.75, .75), (-.25, .30), (1.62, 2.50))]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); d = np.full(X.shape, 9.0, F)
        for l in (-1, 1): P = curba(np.array([(l * .40, .04, 1.70), (l * .56, .03, 1.93), (l * .60, .01, 2.10), (l * .52, -.03, 2.26)]), 6); d = np.minimum(d, B.sd_brat(X, Y, Z, P.astype(F), raze((.15, .135, .105, .05), len(P))))
        return B.polygonise(d, np.array([a[0] for a in ax], F), h)

    def _nari(s):
        """Nările, pe botul ieșit în față."""
        h = .014; ax = [np.arange(a, b, h, dtype=F) for a, b in ((-.36, .36), (-1.24, -.80), (.86, 1.20))]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); d = np.full(X.shape, 9.0, F)
        for l in (-1, 1): d = np.minimum(d, B.sd_ell(X - l * .20, Y + 1.035, Z - 1.035, (.062, .035, .048)))
        return B.polygonise(d, np.array([a[0] for a in ax], F), h)

    def _mustati(s):
        V, Fc, off = [], [], 0
        for l in (-1, 1):
            for dz, ung in ((.03, .17), (-.08, -.10)):
                q, n = B.front(l * .50, .90 + dz); d = np.array([l * .96, -.12, ung]); u = np.linspace(0, 1, 12)[:, None]; C = q + n * .010 + d / np.linalg.norm(d) * .64 * u + np.array([0, .10, -.08]) * u * u  # drepte, abia curbate: ies din obraz, nu merg pe el
                T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, (0, 1, 0)); A /= np.linalg.norm(A, axis=1)[:, None]; K = np.cross(T, A); a = np.linspace(0, 2 * math.pi, 8, endpoint=False); r = np.interp(np.linspace(0, 1, 12), (0, 1), (.016, .007))[:, None, None]
                W = C[:, None] + r * (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * K[:, None]); V.append(W.reshape(-1, 3)); Fc.append(B.grid_faces(12, 8, True) + off); off += 96
        return np.vstack(V), np.vstack(Fc)

    def pose(s, p, h=.02):
        p.plus, p.dupa, p.loc = forme(s.fel, p); p.brow += (s.loc_fata.get("z", B.EYE["z"]) - B.EYE["z"]) * 10 * s.loc_fata.get("spr", 1.0)  # sprâncenele urcă odată cu ochii
        with s: super().pose(p, h)
        for k in ("corp", "ple"):
            me = s.parts[k].data; n = len(me.vertices)
            if not n: continue
            w = np.empty(n * 3, F); me.attributes["rp"].data.foreach_get("vector", w); w = w.reshape(-1, 3)
            pt, rz = pete(s.fel, w, p) if k == "corp" else (pete(s.fel, w * (1, 0, 1) + (0, -.5, 0), p)[0], np.zeros(n, F))
            if k == "corp" and p.brat: m = pe_brat(w, p); pt, rz = pt * m, rz * m
            for nume, x in (("pata", pt.astype(F)), ("roz", rz.astype(F)), *([("laba", labe(w, p) if k == "corp" else np.zeros(n, F))] if s.labe else [])): (me.attributes.get(nume) or me.attributes.new(nume, "FLOAT", "POINT")).data.foreach_set("value", x)
        for o, (v, f) in s.mic: B.set_mesh(o.data, B.deform(v, p), f)
