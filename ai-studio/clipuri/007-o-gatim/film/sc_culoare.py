"""168–239: „Îi dai culoare.” totul e gri și șters; burgerul se întoarce în aer, lasă în urmă cuvântul, cade pe plită și de acolo pornește culoarea."""
import math
import cv2, numpy as np
import baza as B, felie as F, ingrediente as I, litere as L

W, H = B.W, B.H
Y0, BATE = 226, 195
AX, AY = 527, Y0 + 1000  # locul în care aterizează burgerul


class Culoare:
    def __init__(s):
        s.x, s.y = B.grila(); s.L, s.h = F.bucati("CULOARE.", 940, 70, 806, lat=55, spatiu=0.030, gros=26, fuga=(540, 1150), raza=9); R = 0.5 * 2 * float(np.percentile(np.concatenate([b.dist[b.dist > 0] for b in s.L]), 98))
        for i, (b, f) in enumerate(zip(s.L, (lambda b: I.rosie(b, R), I.cascaval, lambda b: I.verde(b, R), I.ceapa, I.chifla, I.carne, I.ketchup, I.cascaval))): b.coace(*f(b)); b.i = i
        q, h = B.bloc("ÎI DAI", 500, lat=80, spatiu=0.02); s.p1 = L.drum(q, 290, 812 - s.h - 62); s.y1 = 812 - s.h - 62; s.dist = np.hypot(s.x - AX, (s.y - AY)); s.n = B.zgomot(W, H, 150, 9); g = np.random.default_rng(3)
        s.sc = [(AX + g.uniform(-230, 230), AY + g.uniform(-15, 40), g.normal(0, 420), -g.uniform(200, 1250), g.uniform(1.4, 3.8), g.uniform(0.15, 0.46)) for _ in range(170)]

    def cadru(s, k):
        """filmarea la locul ei; sus și jos se pierde în întuneric"""
        im = B.lin8(B.film("culoare")[k]); o = np.zeros((H, W, 3), np.float32); o[Y0:Y0 + 1440] = im; sus = cv2.resize(im[:Y0][::-1], (W, Y0)); o[:Y0] = sus; m = H - Y0 - 1440; o[Y0 + 1440:] = im[1440 - m:][::-1]
        z = B.moale(o, 34, 4); k = np.maximum(1 - B.ss(s.y, Y0 - 5, Y0 + 150), B.ss(s.y, Y0 + 1380, Y0 + 1440))[..., None]; return (o * (1 - k) + z * k) * (0.05 + 0.95 * B.ss(s.y, 70, 470))[..., None]

    def poz(s, b, f):
        dy = r = 0.0; k = 1.0
        for F0, A in ((195, 44), (210, 26), (225, 12)):
            t = f - F0 - (0.55 * b.i if F0 == 210 else 0.12 * abs(b.i - 3.5))
            if 0 <= t < 9: u = t / 9; dy -= A * 4 * u * (1 - u); r += (1 if b.i % 2 else -1) * 3.0 * math.sin(math.pi * u) * A / 44
            elif 9 <= t < 13: u = (t - 9) / 4; dy -= A * 0.2 * 4 * u * (1 - u)
        return k, dy, r

    def M(s, b, f):
        k, dy, r = s.poz(b, f); k *= 1 + 0.035 * B.ss(f, 195, 201); M = F.misca(b, dy=dy, r=r, py=b.baza - 0.4 * s.h); Z = np.array([[k, 0, 540 * (1 - k)], [0, k, 700 * (1 - k)], [0, 0, 1.0]]); return (Z @ np.vstack([M, [0, 0, 1]]))[:2]

    def simplu(s, f):
        k = min(71, max(0, f - 168)); o = s.cadru(k); sus = B.ss(s.y, Y0 - 4, Y0 + 240);  # sus, mâna și burgerul intră în umbră: acolo se termină filmarea
        m = np.zeros((H, W), np.float32); m[Y0:Y0 + 1440] = B.film("culoare_m")[k].astype(np.float32) / 255; m0 = m; m = m * sus
        o = o * (1 - 0.55 * (1 - B.ss(s.y, 560, 980)) * (1 - m))[..., None]; Q = []
        if f >= 183:  # literele apar cât le acoperă burgerul; el pleacă și ele rămân
            for b in s.L:
                if b.c == "." and f < 188: continue
                a, c = s.M(b, f), s.M(b, f + 0.5); v = np.abs(a @ np.array([b.cx + 90, b.baza, 1.0]) - c @ np.array([b.cx + 90, b.baza, 1.0])).max(); n = int(min(12, max(1, v / 4))); Q.append((b, [s.M(b, f + 0.5 * i / n) for i in range(n)]))
            um = np.zeros((H // 4, W // 4), np.float32)
            for b, Ms in Q: T = np.vstack([Ms[0], [0, 0, 1]]) @ np.array([[1, 0, b.x0], [0, 1, b.y0 + 26], [0, 0, 1.0]]); um = np.maximum(um, cv2.warpAffine(b.corp, T[:2] / 4, (W // 4, H // 4), flags=cv2.INTER_AREA))
            o = o * (1 - 0.62 * cv2.resize(cv2.GaussianBlur(um, (0, 0), 7), (W, H))[..., None])
            for b, Ms in Q: F.pune_bucata(o, b, Ms)
        dy = sum(-a * 4 * ((f - q) / 9) * (1 - (f - q) / 9) for q, a in ((180, 22), (195, 30), (210, 10)) if 0 <= f - q < 9); ar = B.acopera(s.p1, B.muta(0, dy)); o = o * (1 - 0.45 * cv2.GaussianBlur(ar, (0, 0), 22)[..., None]); B.pune(o, B.CREM, ar * (1 - m0 * (1 - B.ss(f, 196, 199))))
        # mâna, spatula și burgerul trec prin față
        pl = np.zeros_like(o); pl[Y0:Y0 + 1440] = B.lin8(B.film("culoare")[k]); pl *= (0.05 + 0.95 * B.ss(s.y, 70, 470))[..., None]; m = m * (1 - B.ss(f, 196, 199)); o = o + (pl - o) * m[..., None]; s.scris = ar * (1 - m0 * (1 - B.ss(f, 196, 199))); return o  # după aterizare literele sar în față

    def __call__(s, f):
        o = s.simplu(f); t = f - BATE; l = (o @ np.array([0.30, 0.59, 0.11], np.float32))[..., None]; gri = 0.036 + 0.40 * np.clip(l + (o - l) * 0.08, 0, 3) ** 0.72 * np.array([0.98, 1.0, 1.03], np.float32)
        if t >= 0:
            viu = B.grad(o * 1.32, 1.0); lv = viu.mean(2, keepdims=True); viu = np.clip(lv + (viu - lv) * 1.16, 0, None); R = 40 + 175 * t - 1.5 * t * t; d = s.dist + 46 * s.n - R; k = 1 - B.ss(d, -70, 40); creasta = np.exp(-((d + 12) / 46) ** 2) * math.exp(-t / 16)
            if t < 16:  # fierbințeala din fața valului îndoaie imaginea
                q = 20 * creasta / np.maximum(s.dist, 1); mx, my = s.x - (s.x - AX) * q, s.y - (s.y - AY) * q; viu, gri = [cv2.remap(z, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101) for z in (viu, gri)]
            o = gri + (viu - gri) * k[..., None] + (creasta * 0.85)[..., None] * np.array([1.0, 0.52, 0.16], np.float32); st = np.zeros((H // 2, W // 2, 3), np.float32)
            for x0, y0, vx, vy, m, v in s.sc:
                q = t / B.FPS + 0.008
                if not 0 < q < v: continue
                P = lambda q: (x0 + vx * q, y0 + vy * q + 1500 * q * q); (xa, ya), (xb, yb) = P(max(0, q - 0.014)), P(q + 0.014); c = 1.7 * (1 - (q / v) ** 2)
                if 0 < xb < W and 0 < yb < H: cv2.line(st, (int(xa * 4), int(ya * 4)), (int(xb * 4), int(yb * 4)), (c, 0.60 * c, 0.20 * c), max(1, int(round(m * 0.5))), cv2.LINE_AA, 3)
            o = o + cv2.resize(st, (W, H), interpolation=cv2.INTER_LINEAR) + B.moale(cv2.resize(st, (W, H)), 14, 4) * 1.2
        else: o = gri; k = np.zeros((H, W), np.float32)
        a = s.scris * (1 - k); o = o + (B.CREM - o) * a[..., None]  # scrisul nu e filmare: rămâne curat și cât totul e gri
        o = o * (1 - 0.90 * B.ss(s.y, 1500, 1800))[..., None]
        dx, dy, r = B.scutura(f, [(180, 0.45), (195, 1.5), (210, 0.5), (225, 0.4)]); z = 1.010 + 0.0005 * (f - 168) + (0.045 * math.exp(-t / 3.5) if t >= 0 else 0); return B.finisaj(B.camera(o, z, dx, dy, r, 540, 1000), f, bloom=0.12, granul=1.0 if t >= 0 else 0.7)
