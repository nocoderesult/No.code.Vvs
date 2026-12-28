"""Straturile desfăcute: ce se vede doar când burgerul se desface, refăcut din bucăți adevărate din aceeași poză.
    python3 desfacut.py MODELE LUCRU        după straturi.py; citește LUCRU/str și scrie acolo chifla_d, carne_d, salata_d și jos_d (.webp și _n.png)

Chifla primește miezul de dedesubt, carnea crusta de sus, cu urme de grătar, și marginea de jos, salata o frunză în plus, o foaie întreagă
de cașcaval și o scurgere groasă, iar chifla de jos o felie de cașcaval pe miezul prăjit.
Straturile vechi rămân neatinse: burgerul strâns e chiar cel din poză, iar filmul trece la cele de aici doar când straturile se despart.
Coordonatele sunt pentru poza din SURSE.md, ca în straturi.py."""
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator

import straturi as T
from straturi import dilata, eroda, intinde, moale

LUM = np.array([0.114, 0.587, 0.299], np.float32)


def trep(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


def hsv(z): return [cv2.cvtColor((z.clip(0, 1) * 255 + 0.5).astype(np.uint8), cv2.COLOR_BGR2HSV)[..., i] for i in range(3)]


def citeste(n):
    a, N = cv2.imread(str(STR / f"{n}.webp"), -1).astype(np.float32) / 255, cv2.imread(str(STR / f"{n}_n.png")).astype(np.float32) / 255
    H, W = a.shape[:2]
    y, x = np.mgrid[:H, :W].astype(np.float32)
    return a[..., :3], a[..., 3], cv2.resize(N[..., 0], (W, H)) > 0.5, N[..., :0:-1] * 2 - 1, y, x


def scrie(n, rgb, A, panta):
    H, W = A.shape
    cv2.imwrite(str(STR / f"{n}_d.webp"), (np.dstack([rgb, A]).clip(0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 96])
    der = lambda z: (cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8)
    L = np.log(np.maximum(cv2.resize(rgb.clip(0, 1).astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_AREA) @ LUM, 0) + 0.06)
    dx, dy = der(moale(L, 1.0) - moale(L, 9))
    N = np.dstack([panta[..., 0] - dx * 5, panta[..., 1] + dy * 5, np.ones_like(L)])
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    cv2.imwrite(str(STR / f"{n}_d_n.png"), (np.dstack([np.ones_like(L), N[..., 1] * 0.5 + 0.5, N[..., 0] * 0.5 + 0.5]).clip(0, 1) * 255 + 0.5).astype(np.uint8))


def cusut(surse, H, W, p, o, sem):
    """image quilting: bucăți din surse, alese să se potrivească la margine și lipite pe cusătura cu diferența cea mai mică"""
    R, out, pas = np.random.default_rng(sem), np.zeros((H + p, W + p, 3), np.float32), p - o
    def taie(e):
        c = e.copy()
        for i in range(1, len(c)): c[i] += np.minimum(np.minimum(np.r_[np.inf, c[i - 1, :-1]], c[i - 1]), np.r_[c[i - 1, 1:], np.inf])
        m, j = np.zeros_like(e), int(c[-1].argmin())
        for i in range(len(c) - 1, -1, -1):
            m[i, j + 1:], m[i, j] = 1, 0.5
            if i: j = max(0, j - 1) + int(c[i - 1, max(0, j - 1):j + 2].argmin())
        return m
    for y in range(0, H, pas):
        for x in range(0, W, pas):
            t, m, bune = out[y:y + p, x:x + p], np.zeros((p, p), np.float32), []
            if x: m[:, :o] = 1
            if y: m[:o] = 1
            for k, s in enumerate(surse):
                e = np.nan_to_num(np.maximum(cv2.matchTemplate(s, t, cv2.TM_SQDIFF, mask=np.dstack([m] * 3)), 0), nan=1e9) if m.any() else R.random((s.shape[0] - p + 1, s.shape[1] - p + 1)).astype(np.float32)
                for _ in range(3):
                    v, u = divmod(int(e.argmin()), e.shape[1])
                    bune.append((float(e[v, u]), k, v, u))
                    e[max(0, v - 30):v + 30, max(0, u - 30):u + 30] = np.inf
            bune.sort()
            c = [b for b in bune if b[0] <= bune[0][0] * 1.25 + 1e-6]
            _, k, v, u = c[R.integers(len(c))]
            q, w = surse[k][v:v + p, u:u + p], np.ones((p, p), np.float32)
            if x: w[:, :o] = np.minimum(w[:, :o], taie(((q - t)[:, :o] ** 2).sum(2)))
            if y: w[:o] = np.minimum(w[:o], taie(((q - t)[:o] ** 2).sum(2).T).T)
            w = (moale(w, 1.6) if x or y else w)[..., None]
            out[y:y + p, x:x + p] = t * (1 - w) + q * w
    return out[:H, :W]


def rotit(q, grade, k):  # întoarsă puțin și la altă scară, fără colțurile goale; fără oglindiri, care fac „ochi”
    H, W = q.shape[:2]
    r = cv2.warpAffine(q, cv2.getRotationMatrix2D((W / 2, H / 2), grade, k), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    e = int(abs(np.sin(np.radians(grade))) * min(H, W) * 0.55)
    return r[e:H - e or None, e:W - e or None]


def variante(z, p): return [q for q in z + [rotit(q, g, k) for q in z for g, k in ((14, 1.0), (-14, 1.12), (0, 0.85))] if min(q.shape[:2]) >= p]


def zgomot(H, W, s, sem, sy=0):
    z = moale(np.random.default_rng(sem).standard_normal((H, W)).astype(np.float32), s) if not sy else cv2.resize(cv2.GaussianBlur(np.random.default_rng(sem).standard_normal((H // 4, W // 4)).astype(np.float32), (0, 0), s / 4, sigmaY=sy / 4), (W, H), interpolation=cv2.INTER_CUBIC)
    return z / z.std()


def chifla():
    rgb, A, vz, N, yy, xx = citeste("chifla")
    H, W = A.shape
    asc = (A > 0.5) & ~vz
    miez = vz & (xx > 1860) & (yy > 690 + (xx - 1860) * 0.03) & ((rgb @ LUM) > 0.30)
    miez = eroda(cv2.morphologyEx(miez.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0, 4)
    bob = lambda z: z / (moale(z, 16) + 0.03)
    s = bob(rgb)[735:850, 2030:2300]
    tex = cusut(variante([s], 64), H - 560, W, 64, 26, 5)
    tex = np.vstack([np.ones((560, W, 3), np.float32), tex])
    # culoarea miezului: cremoasă în dreapta, unde bate lumina, tot mai umbrită spre stânga și sub glazură
    dv = cv2.distanceTransform((~(vz & ~miez)).astype(np.uint8), cv2.DIST_L2, 5)
    df = cv2.distanceTransform((A > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    dm = cv2.distanceTransform((~miez).astype(np.uint8), cv2.DIST_L2, 5)
    u = trep(60, 2150, xx)
    c = np.array([0.17, 0.33, 0.50], np.float32) * (1 - u)[..., None] + np.array([0.36, 0.61, 0.80], np.float32) * u[..., None]
    c = c * (0.42 + 0.58 * trep(0, 85, dv))[..., None] * (1 + 0.05 * zgomot(H, W, 24, 2))[..., None]
    k = trep(0, 190, dm)[..., None]
    c = intinde(rgb, miez) * (1 - k) + c * k
    c = c * tex ** 0.85
    r = (1 - trep(3, 30, df + 5 * zgomot(H, W, 9, 3)))[..., None] * 0.7
    c = c * (1 - r) + np.array([0.08, 0.22, 0.43], np.float32) * (0.45 + 0.75 * u)[..., None] * r
    w = moale(dilata(asc, 2).astype(np.float32), 3)[..., None]
    scrie("chifla", rgb * (1 - w) + c * w, A, moale(N, 9))


def carne():
    rgb, A, vz, N, yy, xx = citeste("carne")
    H, W = A.shape
    m = (A > 0.9).astype(np.float32)
    Lb = moale((rgb @ LUM) * m, 34) / np.maximum(moale(m, 34), 1e-3)
    eg = (rgb / (Lb[..., None] + 0.035) * 0.30).clip(0, 1.2)  # aceeași lumină peste tot, ca bucățile să se potrivească
    c = cusut(variante([eg[385:640, 905:1255], eg[330:545, 110:560], eg[470:640, 1290:1560], eg[300:470, 1480:1720]], 112), 600, W, 112, 44, 11)
    g = (c @ LUM)[..., None]
    c = cv2.resize((g + (c - g) * 0.80) * np.array([1.05, 1.09, 0.93], np.float32), (W, 470), interpolation=cv2.INTER_AREA)
    sus = np.where((A > 0.5).any(0), (A > 0.5).argmax(0), H).astype(np.float32)
    sus = cv2.GaussianBlur(sus[None], (0, 0), 14)[0][None]
    q = cv2.remap(c, xx, np.clip(yy - sus * 0.6 - 6, 0, 469).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    u = (yy - sus) / 210
    q = q * ((0.62 + 0.55 * trep(0, 0.5, u) - 0.12 * trep(0.7, 1.4, u)) * (0.62 + 0.38 * trep(40, 420, xx)))[..., None]
    z, g = zgomot(H, W, 26, 4), np.zeros((H, W), np.float32)
    for x0 in range(230, 1900, 235):  # urmele grătarului, puțin strâmbe
        g = np.maximum(g, 1 - trep(17, 38, np.abs(xx - (x0 + (yy - sus) * 0.62) + z * 9) / (1 + u.clip(0, 1) * 0.25)))
    g *= trep(-0.02, 0.1, u) * (1 - trep(0.75, 1.25, u + z * 0.08))
    q = q * (1 - 0.72 * g[..., None]) * (1 - g[..., None] * np.array([0.25, 0.12, 0], np.float32))
    w = (1 - trep(0.085, 0.17, Lb)) * (1 - trep(330, 470, yy + 6 * zgomot(H, W, 18, 1))) * (1 - trep(1650, 1790, xx - (yy - 150) * 0.05))
    w = moale(w.astype(np.float32), 7)[..., None]
    out = rgb * (1 - w) + q * w
    # dedesubt: aceeași crustă, în umbră, cu o margine neregulată în locul celei drepte
    vz &= A > 0.5
    fund = np.where(vz.any(0), H - 1 - vz[::-1].argmax(0), 0).astype(np.float32)
    fund = cv2.GaussianBlur(fund[None], (0, 0), 22)[0]
    val = lambda s, sem: (lambda z: z / z.std())(cv2.GaussianBlur(np.random.default_rng(sem).standard_normal((1, W)).astype(np.float32), (0, 0), s)[0])
    fund += 32 + 3 * val(5, 31) + 6 * val(17, 32) + 6 * val(60, 33)
    sub = cv2.remap(c, xx, np.clip(yy - 470, 0, 469).astype(np.float32), cv2.INTER_LINEAR) * (0.62 - 0.40 * trep(-70, 0, yy - fund[None]))[..., None]
    loc = trep(290, 340, xx) * (1 - trep(1690, 1760, xx))
    w = (moale(dilata((A > 0.3) & ~vz & (yy > 520), 5).astype(np.float32), 5) * loc)[..., None]
    taie = 1 - loc * trep(-1.5, 1.5, yy - fund[None])
    scrie("carne", out * (1 - w) + sub * w, A * taie, moale(N, 9))


def salata():
    rgb, A, vz, N, yy, xx = citeste("salata")
    H, W = A.shape
    vz &= A > 0.5
    asc = (A > 0.5) & ~vz
    nu, sa, va = hsv(rgb)
    cas = ((nu >= 8) & (nu <= 26) & (sa > 95) & (va > 120) | ((nu <= 30) & (va > 225) & (xx > 1500))) & vz & (yy < 640) & (xx > 1380)
    cas = cv2.morphologyEx(cv2.morphologyEx(cas.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)) > 0
    # 1. salata de sub cașcaval, completată doar din frunzele luminate: altfel petecul iese negru
    L, h = moale(rgb @ LUM, 5), T.h
    mic = lambda z: cv2.resize(z.astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    im, st, vr = np.zeros((h, h, 3), np.float32), np.zeros((h, h), bool), np.zeros((h, h), bool)
    s = np.s_[500:500 + H // 2, 60:60 + W // 2]
    im[s], st[s], vr[s] = mic(rgb), mic(vz & ~dilata(cas, 12) & (L > 0.19)) > 0.98, mic(A > 0.5) > 0.02
    st = eroda(st, 3)
    verde = cv2.resize(T.umple(im, st, dilata(vr, 30) & ~eroda(st, 1))[s], (W, H), interpolation=cv2.INTER_CUBIC)
    w = np.maximum(asc.astype(np.float32), dilata(asc, 40) * (1 - trep(0.10, 0.19, L)) * (xx < 1700))
    w = np.maximum(w, ((xx > 205) & (xx < 330) & (yy > 158) & (yy < 258)).astype(np.float32))
    w = moale(dilata(w > 0.5, 2).astype(np.float32), 5)[..., None]
    baza = rgb * (1 - w) + (verde * np.array([0.80, 1.06, 0.86], np.float32) * (1 + 0.10 * zgomot(H, W, 13, 7) + 0.13 * zgomot(H, W, 34, 8))[..., None]).clip(0, 1) * w
    # frunza din mijloc, în oglindă, în locul petecului neted din stânga
    mx, my = (2247 - xx).astype(np.float32), (yy + 85).astype(np.float32)
    frunza = (A > 0.5) & ~dilata(cas | (nu < 24) & (sa > 120) & (va > 110), 3) & (xx > 1163) & (xx < 1556) & (yy > 290)
    Mf = np.clip((moale(cv2.remap(frunza.astype(np.float32), mx, my, cv2.INTER_LINEAR), 1.5) - 0.5) * 2.2 + 0.5, 0, 1)
    loc = (xx > 700) & (xx < 1092) & (yy > 215)
    baza = baza * (1 - Mf[..., None] * loc[..., None]) + cv2.remap(rgb, mx, my, cv2.INTER_CUBIC) * Mf[..., None] * loc[..., None]
    A = np.where(loc & (yy > 330) & (xx < 1040), np.minimum(A, np.maximum(Mf, (xx > 1010) * vz)), np.maximum(A, Mf * loc))
    # 2. cașcavalul din dreapta, întors în oglindă, întins și înclinat, pus și în stânga
    x0, x1, X = 1400, 2025, 560
    a, Xc = np.radians(-5.5), X + (x1 - x0) / 2 + 18
    dx, dy = (xx - Xc) / 1.13, (yy - 330) / 0.86
    mx = ((x0 + x1) / 2 - (np.cos(a) * dx + np.sin(a) * dy) + 5 * np.sin(yy / 37)).astype(np.float32)
    my = (300 + (-np.sin(a) * dx + np.cos(a) * dy) + 4 * np.sin(xx / 29)).astype(np.float32)
    Pt = cv2.remap(rgb, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    Mt = eroda((cv2.remap(moale((cas & (yy < 600) & (xx >= x0) & (xx <= x1)).astype(np.float32), 1.2), mx, my, cv2.INTER_LINEAR) > 0.5) & (yy < 640) & (xx < 1400), 2)
    # 3. foaia de cașcaval de sus, de la marginea stratului până la bucățile adevărate
    sus = np.where((A > 0.5).any(0), (A > 0.5).argmax(0), H).astype(np.float32)
    sus = cv2.GaussianBlur(sus[None], (0, 0), 6)[0][None]
    xs, lim = np.arange(W, dtype=np.float32), np.full(W, -1, np.float32)
    i = (xs >= 470) & (xs < X + 90)
    lim[i] = (sus[0] + trep(470, 620, xs) * 150 + 8 * np.sin(xs / 19))[i]
    i = Mt.any(0) & (xs >= X + 40)
    lim[i] = np.maximum(lim[i], (Mt.argmax(0) + 26.0)[i])
    i = (xs > X + 470) & (xs < 1600)
    lim[i] = np.maximum(lim[i], (sus[0] + 190 + 10 * np.sin(xs / 31) + 46 * np.exp(-(((xs - 1330) / 40) ** 2)))[i])
    lim = cv2.GaussianBlur(lim[None], (0, 0), 7)[0][None]
    foaie = ((yy < lim) & (xx > 478) & (xx < 1640) & (yy > sus - 1) & (A > 0.3) & ~(vz & (xx > 1180) & (yy > sus + 175))) | (asc & (xx >= 1500) & (xx < 2335)) | cas & (xx > 1380)
    Ms = (cv2.morphologyEx((foaie | Mt).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)) > 0) & ~((xx > 2060) & (yy > 330))
    # culoarea foii vine din cașcavalul luminat; umbrele maro de la marginile bucăților nu se întind
    q, bun = rgb.copy(), lambda z: (z.max(2) > 0.66) & ((hsv(z)[0] >= 15) | (z.max(2) > 0.93) | (yy > 430))
    q[Mt] = Pt[Mt]
    st = (eroda(cas, 3) & bun(rgb) & ~Mt) | (eroda(Mt, 3) & bun(Pt)) | cas & (yy > 470) & (xx > 1380)
    foi = intinde(q, eroda(st, 5))
    val, u = zgomot(H, W, 68, 9, 32), ((yy - sus) / 150).clip(0, 1)
    p = cv2.Sobel(val, cv2.CV_32F, 0, 1, ksize=5) * 0.9 + cv2.Sobel(val, cv2.CV_32F, 1, 0, ksize=5) * 0.35
    p /= p.std()
    foi = foi * (0.84 + 0.20 * trep(0, 0.5, u) + 0.085 * np.tanh(p))[..., None]
    foi += (np.array([0.80, 0.95, 1.0], np.float32) - foi) * (trep(1.25, 2.3, p) * trep(0.12, 0.4, u) * 0.62)[..., None]
    k = moale(eroda(st, 9).astype(np.float32), 4)[..., None]
    foi = (q * k + foi * (1 - k)) * np.array([0.70, 0.76, 0.89], np.float32)  # lumina reclamei e tare: un cașcaval deschis ar ieși galben-lămâie
    ms = np.clip((moale(moale(Ms.astype(np.float32), 3.2), 1.6) - 0.5) * 2.2 + 0.5, 0, 1)
    baza = baza * (1 - 0.55 * np.roll(moale(Ms.astype(np.float32), 11), 16, 0) * (1 - ms) * (1 - trep(1960, 2060, xx)))[..., None]
    out, Ad = baza * (1 - ms[..., None]) + foi * ms[..., None], np.maximum(A, ms * (xx > 470))
    # 4. scurgerea din dreapta: un fir gros, cu luciu, în locul celui subțire din poză
    r0, r1, y = 2020, 2330, np.arange(H, dtype=np.float32)
    c = Ad[:, r0:r1] > 0.5
    n = c.sum(1)
    ok = (y > 500) & (y < 970) & (n > 0)
    mij = cv2.GaussianBlur(np.interp(y, y[ok], (c * np.arange(r1 - r0)).sum(1)[ok] / n[ok] + r0).astype(np.float32)[None], (0, 0), 40)[0]
    gros = PchipInterpolator([500, 560, 640, 740, 840, 900, 940, 972], [44, 34, 25, 21.5, 24, 30, 31, 22])(y.clip(500, 972)) * np.sqrt(1 - ((y - 944) / 33).clip(0, 1) ** 2)
    nx = (xx - mij[:, None]) / np.maximum(gros[:, None], 0.5).astype(np.float32)
    f = np.array([0.10, 0.55, 0.93], np.float32) * (0.42 + 0.64 * np.clip(np.sqrt(np.clip(1 - nx**2, 0, 1)) * 0.90 - nx * 0.34, 0, 1))[..., None]
    f = f * (1 - np.abs(nx).clip(0, 1)[..., None] ** 4 * np.array([0.6, 0.34, 0.10], np.float32))
    und = np.interp(y, np.linspace(0, H, 28), np.random.default_rng(7).random(28))[:, None]
    luc = np.exp(-(((nx + 0.36) / 0.13) ** 2)) * (0.25 + 0.75 * und) + 0.8 * np.exp(-(((nx + 0.30) / 0.22) ** 2) - ((yy - 925) / 15) ** 2)
    f = f + (np.array([0.82, 0.96, 1.0], np.float32) - f) * (luc.clip(0, 1) * 0.85)[..., None]
    t = trep(520, 575, yy) * (xx > r0) * (xx < r1)
    Ad = Ad * (1 - t) + np.clip((1 - np.abs(nx)) * gros[:, None] / 1.6, 0, 1) * (yy < 978) * t
    out = out * (1 - t[..., None]) + f * t[..., None]
    N = moale(N, 9)
    N[..., 0] = np.maximum(-0.8, np.minimum(0.8, N[..., 0] + (nx.clip(-1, 1) * 0.75 * t)[::2, ::2]))
    scrie("salata", out, Ad, N)


def jos():
    """chifla de jos: în locul petecului de deasupra, o felie de cașcaval topit, cu margine groasă, așezată pe miezul prăjit"""
    rgb, A, vz, N, yy, xx = citeste("jos")
    H, W = A.shape
    vz &= A > 0.5
    asc, xs = (yy < 420) & ~vz, np.arange(W, dtype=np.float32)
    nu, sa, va = hsv(rgb)
    cas = vz & (nu >= 8) & (nu <= 24) & (sa > 90) & (va > 135) & ((xx < 330) & (yy < 330) | (xx > 990) & (xx < 2140) & (yy < 470))
    cas = eroda(cv2.morphologyEx(cas.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)) > 0, 4)
    # marginea din spate e un arc, cea din față merge puțin în urma cojii prăjite
    u = ((xs - 1355) / 1120).clip(-1, 1)
    spate = (75 + (xs - 235) / 2240 * 53 - 80 * np.sqrt(1 - u**2) + 1.6 * np.sin(xs / 83) + 1.2 * np.sin(xs / 31 + 1))[None]
    fata = (PchipInterpolator([200, 285, 400, 600, 800, 930, 1010, 1100, 2150], [96, 110, 124, 146, 172, 194, 262, 420, 420])(xs.clip(200, 2150)) + 3 * np.sin(xs / 33) + 2 * np.sin(xs / 14))[None]
    felie = ((yy > spate) & (yy < fata) & (xx > 215) & (xx < 2150)).astype(np.float32)
    ms = np.clip((moale(moale(felie, 3.2), 1.6) - 0.5) * 2.2 + 0.5, 0, 1)
    k = ((yy - spate) / 190).clip(0, 1)
    val = moale(zgomot(H, W, 110, 19, 26), 4)
    p = cv2.Sobel(val, cv2.CV_32F, 0, 1, ksize=5) * 0.9 + cv2.Sobel(val, cv2.CV_32F, 1, 0, ksize=5) * 0.35
    p /= p.std()
    c = moale(intinde(rgb, cas), 6) * (0.52 + 0.40 * trep(0, 0.8, k) + 0.10 * np.tanh(p) + 0.34 * np.exp(-(((yy - spate - 9) / 5) ** 2)))[..., None] * np.array([0.72, 0.82, 0.96], np.float32)
    c += (np.array([0.80, 0.95, 1.0], np.float32) - c) * (trep(0.95, 1.9, p) * trep(0.10, 0.4, k) * 0.7)[..., None]
    # grosimea feliei: muchia prinde lumină, iar fața de sub ea e mai închisă
    d = (fata - yy) * (xx < 985) + 99 * (xx >= 985)
    c *= (1 - 0.34 * (1 - trep(9, 15, d)) + 0.16 * np.exp(-(((d - 19) / 5) ** 2)))[..., None]
    # miezul prăjit dintre coajă și felie, cu umbra feliei pe el
    coaja = np.where(vz[:420].any(0), vz[:420].argmax(0), 0).astype(np.float32)
    dc, por = coaja[None] - yy, moale(np.random.default_rng(23).standard_normal((H, W)).astype(np.float32), 1.6)
    miez = np.array([0.10, 0.25, 0.46], np.float32) * (0.40 + 0.75 * trep(-4, 26, dc) + 0.10 * por / por.std())[..., None]
    miez *= (1 - 0.6 * np.exp(-((yy - fata).clip(0) / 9)))[..., None]
    baza = np.where((xx < 1010)[..., None], miez, rgb)
    q = baza * (1 - ms[..., None]) + c * ms[..., None]
    w = moale(dilata(asc, 3).astype(np.float32), 3)[..., None]
    sus = np.clip((1 - w[..., 0]) * 2, 0, 1)[::2, ::2, None]
    panta = moale(N, 9) * sus + np.dstack([np.zeros_like(N[..., 0]) - 0.10 * np.tanh(p)[::2, ::2], np.full_like(N[..., 0], 0.42)]) * (1 - sus)
    scrie("jos", rgb * (1 - w) + q * w, np.maximum(A, ms * asc), panta)


if __name__ == "__main__":
    T.MODELE, STR = Path(sys.argv[1]), Path(sys.argv[2]) / "str"
    T.LAMA = T.sesiune("lama")
    chifla(), carne(), salata(), jos()
    print("gata:", STR)
