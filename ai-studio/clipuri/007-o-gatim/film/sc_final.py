"""480–539: „Sau o gătim noi?”, înapoi la foc. 540–629: burgerul se închide peste RUN și primește steagul S&T."""
import math, os
import cv2, numpy as np
import baza as B, felie as F, inele as N, ingrediente as I, lichid as K, litere as L, steag
from sc_foc import contrast, flacara
from sc_turn import CX, CY, Stropi

W, H = B.W, B.H
v3 = I.v3


class Noi:
    def __init__(s):
        s.x, s.y = B.grila(); p = cv2.imread(f"{I.POZE}/fript.jpg"); s.r = [F.Felie("SAU O GĂTIM", 50, 0.028, 892, 58, 1104, gros=26, fuga=(505, 560)), F.Felie("NOI?", 84, 0.035, 850, 79, 1450, gros=36, fuga=(505, 560), raza=9)]; print("noi: înălțimi", [round(g.inalt) for g in s.r])
        for g, (a, b, k) in zip(s.r, ((290, 1375, 0.92), (400, 1300, 1.12))): t = g.textura(p, a, b, k, exp=0.88, sat=1.12); g.t = F.limpede(t)

    def cadru(s, f):
        n = f - 480; im = B.film("foc_c")[min(58, n)][:, ::-1]; t = n / B.FPS; z = 1.05 + 0.05 * t; ox = 540 - 580 * z; oy = 740 - 985 * z; im = B.lin8(cv2.warpAffine(np.ascontiguousarray(im), np.float64([[z / 1.25, 0, ox], [0, z / 1.25, oy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)); kf, foc = flacara(im, n); im = contrast(foc, 0.9)
        y = s.y; kb = np.clip(kf + 0.55 * B.moale(kf, 40), 0, 1); im = im * ((1 - 0.62 * B.ss(y, 800, 1120)) * (1 - 0.93 * B.ss(y, 1430, 1690)))[..., None] * (0.36 + 0.64 * kb)[..., None]; lum = foc * kf[..., None]; LM = B.moale(lum, 110, 12) * 1.3 + B.moale(lum, 320, 24) * 1.6
        fl = B.lin8(B.film("fl84")[(n + 60) % 130]); fl = cv2.resize(fl, (1240, 2204), interpolation=cv2.INTER_LINEAR)[1000:2204, 80:1160]; sp = np.zeros((H, W, 3), np.float32); sp[380:380 + 1204] = fl; sp *= v3(1.5, 1.15, 0.8); sp *= (B.ss(y, 640, 1000) * (1 - B.ss(y, 1420, 1560)))[..., None]; o = im + sp * 0.75 * B.cl(n / 5) * (1 + 0.5 * math.exp(-max(0, n - 30) / 5) * (n >= 30))
        for j, (g, n0) in enumerate(zip(s.r, (0, 15))):
            q = n - n0
            if q < 0: continue
            o = o * (1 - 0.88 * B.cl((q + 1) / 3) * g.umbra[..., None]) * (1 - 0.80 * B.cl((q + 1) / 3) * F.halou(g))[..., None]; fata = F.incins(g.t * ((1.10 if j == 0 else 1.02) + 0.62 * np.clip(LM, 0, 1.3)) * (1 - 0.36 * g.jos[..., None])); fata += (0.55 * g.sus**1.3 * (0.6 + np.clip(LM[..., 0], 0, 1.2)))[..., None] * v3(1.0, 0.62, 0.22) + (g.margine * 0.85)[..., None] * v3(1.0, 0.60, 0.20); lat = v3(0.090, 0.022, 0.006) * (0.35 + 0.9 * np.clip(LM, 0, 1.4)) * (0.4 + (1 - g.adanc))[..., None]; am, ac = g.m, g.corp; cy = g.y - g.inalt / 2
            if q < 12:
                M = lambda e: (lambda k: np.float64([[k, 0, 505 * (1 - k)], [0, k, cy * (1 - k)]]))(1 + (0.55 if j == 0 else 0.8) * math.exp(-e * 0.62) * math.cos(e * 0.42)); NN = 14 if q < 3 else 5 if q < 6 else 1; R = np.zeros((H, W, 3), np.float32); Al = np.zeros((H, W), np.float32); src = lat * (ac * (1 - am))[..., None] + fata * am[..., None]
                for i in range(NN): m = M(q + (i / NN) * 0.55); R += B.deformeaza(src, m) / NN; Al += B.deformeaza(ac, m) / NN
                o = o * (1 - Al[..., None]) + R
            else: o = B.pune(o, lat, ac); o = B.pune(o, fata, am)
        f2 = B.lin8(B.film("fl85")[(n + 75) % 130]); f2 = cv2.resize(f2, (1400, 2489), interpolation=cv2.INTER_LINEAR)[1689:2489, 160:1240]; q = np.zeros((H, W, 3), np.float32); q[740:1540] = f2; q *= v3(1.45, 1.05, 0.7); ma = B.ss(y, 1220, 1390) * (1 - B.ss(y, 1400, 1530)) ** 1.5; o = o + q * (ma * 0.42 * B.cl((n - 15) / 6))[..., None]
        sc = cv2.resize(B.lin8(B.film("scantei")[(n * 2 + 60) % 200]), (W, H), interpolation=cv2.INTER_LINEAR); return o + sc * 1.6 * (math.exp(-n / 40) + 0.6 * math.exp(-max(0, n - 15) / 14) * (n >= 15))

    def __call__(s, f):
        o = s.cadru(f); dx, dy, r = B.scutura(f, [(480, 1.1), (495, 1.3)]); o = B.camera(o, 1.0 + 0.03 * math.exp(-(f - 480) / 5) + 0.035 * math.exp(-(f - 495) / 5) * (f >= 495), dx, dy, r, 540, 1000)
        q = {480: 0.6, 481: 0.35, 482: 0.15, 538: 0.25, 539: 0.55}.get(f)
        if q: o = o * (1 + 0.5 * q) + B.moale(np.clip(o - 0.25, 0, 2), 170, 24) * 1.5 * q * v3(1.0, 0.74, 0.42)
        return B.finisaj(o, f, bloom=0.14)


class Final:
    T0, CAZUT, INCHIS, STEAG, SFARSIT = 540, 555, 570, 585, 630

    def __init__(s):
        import film
        s.x, s.y = B.grila(); s.t = film.scena("turn"); s.run = N.Inel.citeste("run"); s.capac = s.t.R["capac"]; lat = 80; s.L, s.h = F.bucati("COMENTEAZĂ", 900, 90, 418, lat, 0.02, 1, (540, 0), 5); print("COMENTEAZĂ: înălțime", round(s.h))
        for i, b in enumerate(s.L): b.coace(np.ones(b.m.shape + (3,), np.float32) * B.CREM, 0 * b.m[..., None] + B.CREM); b.i = i
        s.umb = np.zeros((H, W), np.float32)
        for b in s.L: s.umb[b.y0:b.y0 + b.h, max(0, b.x0):b.x0 + b.w] = np.maximum(s.umb[b.y0:b.y0 + b.h, max(0, b.x0):b.x0 + b.w], b.m[:, max(0, -b.x0):][:, :W - max(0, b.x0)])
        s.umb = cv2.GaussianBlur(s.umb, (0, 0), 24); S = Stropi
        s.st = [S(21, 555, 40, "sos", 330, 1230, 660, 640, 1500, (5, 15), viata=28), S(22, 555, 16, "topit", 300, 1230, 560, 520, 1100, (5, 11), viata=24), S(23, 570, 66, "susan", 300, 900, 640, 760, 1600, (3.4, 6.2), viata=30), S(24, 585, 16, "susan", 40, 850, 260, 520, 500, (3.4, 5.6), viata=24)]

    def camera(s, f):
        z = 0.915 + 0.0006 * (f - 540) + 0.040 * math.exp(-(f - 540) / 5.0)
        for t, a in ((s.CAZUT, 0.022), (s.INCHIS, 0.030)):
            if f >= t: z += a * math.exp(-(f - t) / 5.0)
        return z, 546, 1790

    def strat(s, f):
        t = f - s.CAZUT; th = 0.0032 * (f - 600); y = 14.0
        if t < 0: y += -t * 150 + 7 * t * t; th += -1.05 + 0.20 * t
        else: th -= 1.05 * math.exp(-t / 5.2)
        a = 0.0
        for t0, k in ((s.CAZUT, 0.15), (s.INCHIS, 0.11), (s.STEAG, 0.025)):
            if f >= t0: u = f - t0; a += k * math.exp(-u / 3.6) * math.cos(2 * math.pi * u / 10.5)
        return y, th, 1 - a

    def chifla(s, f):
        t = s.INCHIS - f
        if t > 0: return 100 * t + 8 * t * t, 1.1 * t, 1.0, 1 + 0.012 * t
        a = 0.0
        for t0, k in ((s.INCHIS, 0.15), (s.STEAG, 0.05)):
            if f >= t0: u = f - t0; a += k * math.exp(-u / 3.8) * math.cos(2 * math.pi * u / 10.5)
        return 0.0, 0.0, 1 + 0.45 * a, 1 - a

    def cadru(s, f):
        z, ax, ay = s.camera(f); pl, ch = s.t.filmare(f - 540 + 360); X = lambda a: z * (a - CX) + ax; Y = lambda b: z * (b - 1440) + ay; c = 0.965
        o = np.clip(cv2.warpAffine(pl, np.float64([[z, 0, ax - z * CX], [0, z, ay - z * 2140]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101) * 1.22, 0, None)
        if f >= 562: s.t.abur(o, min(f - 180, 419), Y(CY - 300))
        y, th, tu = s.strat(f); cov = 1.0 if f >= s.CAZUT else math.exp((f - s.CAZUT) * 1.1); s.capac.pune(o, [(X(CX), Y(CY), z, 0.0074 * (f - 540), 1.0)], 2, 0.285, cov, 0.0)
        if y < 1900:
            cb = 1.0 if f >= s.INCHIS else math.exp((f - s.INCHIS) * 1.1)
            if f < s.CAZUT + 7: S = [(lambda q: (X(CX), Y(CY - q[0] * c), z, q[1], q[2]))(s.strat(f + 0.5 * j / 6)) for j in range(6)]; S = [(a, b, d, e, tu) for a, b, d, e, _ in S]; s.run.pune(o, S, 1, 0.262, cb, 0.35, 1.0, True)
            else: s.run.pune(o, [(X(CX), Y(CY - y * c), z, th, tu)], 2, 0.262, cb, 0.35)
        jos = (14 + 300 * tu) * c; up = s.chifla(f)[0]
        if up < 2300:
            nn = 1 if f > s.INCHIS + 5 else 8; G = 0
            for j in range(nn): up, rt, kx, ky = s.chifla(f + 0.5 * j / nn); a = math.radians(rt); co, si = math.cos(a), math.sin(a); M = np.array([[co * kx, -si * ky], [si * kx, co * ky]]) * z; T = np.array([X(CX), Y(1092 - jos - up)]) - M @ np.array([CX, 1092.0]); G = G + cv2.warpAffine(ch, np.hstack([M, T[:, None]]), (W, H), flags=cv2.INTER_LINEAR)
            G /= nn; o = o * (1 - G[..., 3:]) + G[..., :3] * 1.22; s.steag(o, f, X(CX + 28), Y(1092 - jos - (1092 - 722) * ky), z)
        for p in s.st: p.deseneaza(o, f)
        return o

    def steag(s, o, f, x, y, z):
        t = f - s.STEAG
        if t < -7: return
        def M(q):
            t = q - s.STEAG; r = 5 + (9.0 * math.exp(-t / 7.0) * math.sin(1.05 * t) if t > 0 else 0); sus = -t * 135 if t < 0 else 0; k = 0.92; a = math.radians(r); co, si = k * math.cos(a), k * math.sin(a); p = np.array([80, 60 + steag.BAT - 100 + 0.0]); R = np.array([[co, -si], [si, co]]); return np.hstack([R, (np.array([x, y - sus]) - R @ p)[:, None]])
        im = steag.deseneaza(f, B.cl((f - 594) / 16) if 594 <= f <= 610 else -1.0); im[60 + steag.BAT - 100 + 6:] *= 0; nn = 24 if t < 1 else 1; G = sum(cv2.warpAffine(im, M(f + 0.5 * j / nn), (W, H), flags=cv2.INTER_LINEAR) for j in range(nn)) / nn
        if t >= 0: r = np.exp(-(((s.x - x - 8) / 26) ** 2 + ((s.y - y - 5) / 9) ** 2)); o *= 1 - 0.55 * r[..., None]
        o *= 1 - G[..., 3:]; o += G[..., :3]

    def text(s, o, f):
        n = f - 540; o *= 1 - 0.40 * B.cl((n + 1) / 3) * s.umb[..., None]
        for b in s.L:
            def poz(q):
                t = q - 540 - 0.25 * b.i; k = 1 + 0.85 * math.exp(-max(0, t) * 0.62) * math.cos(max(0, t) * 0.42) * (t > -3); dy = r = 0.0
                for t0, a in ((s.CAZUT, 20), (s.INCHIS, 26), (s.STEAG, 10)):
                    e = q - t0 - 0.35 * abs(b.i - 4.5)
                    if 0 <= e < 10: dy -= a * 4 * (e / 10) * (1 - e / 10); r += (1 if b.i % 2 else -1) * 0.10 * a * math.sin(math.pi * e / 10)
                M = F.misca(b, dy=dy, r=r, py=b.baza - 0.5 * s.h); Z = np.array([[k, 0, 540 * (1 - k)], [0, k, 370 * (1 - k)], [0, 0, 1.0]]); return (Z @ np.vstack([M, [0, 0, 1]]))[:2]
            nn = 10 if n < 4 else 1; F.pune_bucata(o, b, [poz(f + 0.5 * j / nn) for j in range(nn)])

    def __call__(s, f):
        o = s.cadru(f); o = B.grad(o, 0.9); l = o.mean(2, keepdims=True); o = np.clip(l + (o - l) * 1.10, 0, None); s.text(o, f); dx, dy, r = B.scutura(f, [(540, 0.9), (555, 1.2), (570, 1.3), (585, 0.5)], amp=15); k = {540: 0.05, 541: 0.03, 570: 0.04, 571: 0.02}.get(f)
        if k: o = sum(cv2.warpAffine(o, np.float64([[q, 0, 540 * (1 - q)], [0, q, 1080 * (1 - q)]]), (W, H), borderMode=cv2.BORDER_REFLECT_101) for q in np.linspace(1, 1 + k, 7)) / 7
        q = {540: 0.5, 541: 0.25, 542: 0.1}.get(f)
        if q: o = o * (1 + 0.4 * q) + 0.10 * q * v3(1, 0.72, 0.4)
        return B.finisaj(B.camera(o, 1.0, dx, dy, r, 540, 1200), f, bloom=0.12)
