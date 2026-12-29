"""120–179: „Tai ce e în plus.” litere tăiate din castravete, pe tocător; la primele două lovituri cad cuvintele, apoi toate sar."""
import math
import cv2, numpy as np
import baza as B, castravete as K1, felie as F

W, H = B.W, B.H
LOV = [120, 135, 150, 165]            # cadrele loviturilor (bătăile muzicii)
SRC = [7, 21, 34, 47, 60]             # cadrele filmării în care cuțitul atinge tocătorul
K, YF = 0.90, 118                     # mărimea filmării și locul ei în cadru


def sursa(f):
    """cadrul din filmare: la lovitură stă pe loc cât diferența de ritm, apoi merge cadru cu cadru"""
    j = max(0, min(3, (f - 120) // 15)); u = f - LOV[j]; rest = 15 - (SRC[j + 1] - SRC[j]); return SRC[j] + max(0, u - rest)


class Taie:
    def __init__(s):
        x, y = B.grila(); s.x, s.y = x, y; C = B.film("cutit"); fuga = (540, 330)
        r1, s.h1 = F.bucati("TAI CE E", 878, 64, 1122, lat=53, spatiu=0.035, gros=30, fuga=fuga); r2, s.h2 = F.bucati("ÎN PLUS.", 890, 58, 1462, lat=53, spatiu=0.035, gros=34, fuga=fuga)
        s.L = r1 + r2; g = np.random.default_rng(4); s.gros1 = 2 * float(np.percentile(np.concatenate([b.dist[b.dist > 0] for b in s.L]), 98)); print('grosimea liniei', s.gros1)
        for i, b in enumerate(s.L):
            b.f0 = LOV[0] if i < 3 else LOV[1]; b.amp, b.rot, b.vf = g.uniform(15, 30), g.uniform(-1, 1), g.uniform(0, 1)
            fata, lat = K1.fata(b, 50 + 7 * i, 0.5 * s.gros1)
            b.coace(fata, lat)
        # două felii mari, foarte aproape de cameră, neclare: dau adâncime
        s.prim = np.zeros((H, W, 4), np.float32)
        for k, tx, ty, rx, ry, un, px, py, m in ((173, 431, 964, 206, 250, -20, 30, 2010, 1.9), (68, 422, 1125, 236, 262, -28, 1075, 2015, 1.7)):
            a = np.zeros((2049, 1080), np.uint8); cv2.ellipse(a, (tx, ty), (rx, ry), un, 0, 360, 255, -1, cv2.LINE_AA); q = np.dstack([B.lin8(np.ascontiguousarray(C[k])), a.astype(np.float32) / 255]); q[..., :3] *= q[..., 3:]
            q = cv2.warpAffine(q, np.float64([[m, 0, px - m * tx], [0, m, py - m * ty]]), (W, H), flags=cv2.INTER_LINEAR); q = cv2.GaussianBlur(q, (0, 0), 15); s.prim = s.prim * (1 - q[..., 3:]) + q
        s.prim[..., :3] *= np.array([1.05, 1.05, 0.9], np.float32) * 1.25
        # picături aruncate de cuțit
        s.pic = [(k, g.uniform(470, 760), 838 + g.normal(0, 10), g.normal(-60, 330), -g.uniform(250, 900), g.uniform(1.2, 3.6), g.uniform(0.18, 0.5), g.uniform(0, 0.05)) for k in LOV for _ in range(34)]  # pleacă pe rând: toate odată ar părea un rând de scris

    def cadru(s, f):
        """filmarea, mutată în cadrul vertical: fundalul urcă în întuneric, tocătorul continuă în față, neclar"""
        n = sursa(f); im = B.film("taie")[n]; h = int(round(1440 * K)); im = cv2.resize(im, (W, h), interpolation=cv2.INTER_AREA); o = np.zeros((H, W, 3), np.float32); lin = B.lin8(im); o[YF:YF + h] = lin
        sus = cv2.GaussianBlur(lin[0:60][::-1], (0, 0), 9); sus = np.repeat(lin[4:5], YF, 0) * 0.6 + 0.4 * cv2.resize(sus, (W, YF)); o[:YF] = cv2.GaussianBlur(sus, (0, 0), 5)
        y1 = YF + h; m = H - y1; jos = cv2.resize(lin[h - m // 2 - 2:h - 2][::-1], (W, m), interpolation=cv2.INTER_LINEAR); o[y1:] = jos; z = cv2.GaussianBlur(o[y1 - 260:], (0, 0), 13); k = B.ss(s.y[y1 - 260:], y1 - 230, y1 + 10)[..., None]; o[y1 - 260:] = o[y1 - 260:] * (1 - k) + z * k
        o = B.grad(o * 1.55, 0.75) * np.array([0.93, 1.0, 1.02], np.float32)
        o *= (0.30 + 0.70 * B.ss(s.y, 10, 330))[..., None]  # brațele ies din întuneric
        return o * (1 - 0.62 * B.ss(s.y, 850, 1010) * (1 - 0.25 * B.ss(s.x, 1080, 0)))[..., None] * (1 - 0.72 * B.ss(s.y, 1470, 1830))[..., None]

    def poz(s, b, f):
        """unde e litera la momentul f (poate fi fracționar)"""
        dx = dy = r = 0.0; sx = sy = 1.0; f0 = b.f0 - 0.8 * b.vf
        if f < f0: u = f0 - f; return dict(dx=6 * b.rot * u, dy=-(46 * u + 9.5 * u * u), r=b.rot * 2.6 * u, sx=0.985, sy=1.05)
        t = f - f0; e = math.exp(-t / 2.6); sy = 1 - 0.17 * e * math.cos(t * 1.05); sx = 1 + 0.085 * e * math.cos(t * 1.05)
        for F0 in LOV:
            if F0 <= b.f0: continue
            t = f - F0
            if 0 <= t < 8: u = t / 8; dy -= b.amp * 4 * u * (1 - u); r += b.rot * 3.2 * math.sin(math.pi * u); sy *= 1 + 0.03 * math.sin(math.pi * u)
            elif 8 <= t < 12: u = (t - 8) / 4; dy -= b.amp * 0.22 * 4 * u * (1 - u); sy *= 1 - 0.035 * math.sin(math.pi * u)
        return dict(dx=dx, dy=dy, r=r, sx=sx, sy=sy)

    def simplu(s, f):
        o = s.cadru(f); Q = []
        for b in s.L:
            if f < b.f0 - 7: continue
            a, c = s.poz(b, f - 0.05), s.poz(b, f + 0.5); viteza = abs(a["dy"] - c["dy"]) + 3 * abs(a["r"] - c["r"]); n = int(min(14, max(1, viteza / 3.5))); Q.append((b, [F.misca(b, **s.poz(b, f + 0.5 * i / n)) for i in range(n)], s.poz(b, f)))
        # umbra pe tocător, calculată mic: fiecare literă culcată spre privitor, mai ștearsă când e în aer
        q = 4; u1, u2 = np.zeros((H // q, W // q), np.float32), np.zeros((H // q, W // q), np.float32)
        for b, Ms, p in Q:
            h = max(0.0, -p["dy"]); M = Ms[0]; R = np.array([[1, -0.34, 0.34 * b.baza], [0, -0.30, 1.30 * b.baza], [0, 0, 1]]); T = R @ np.vstack([M, [0, 0, 1]]) @ np.array([[1, 0, b.x0], [0, 1, b.y0], [0, 0, 1.0]]); T[:2] /= q
            a = cv2.warpAffine(b.corp, T[:2], (W // q, H // q), flags=cv2.INTER_AREA); u1 = np.maximum(u1, a / (1 + h / 60))
            if h < 40: cv2.ellipse(u2, (int((b.cx + 8) / q), int((b.baza + 5) / q)), (int(b.lat * 0.56 / q), 4), 0, 0, 360, 1 - h / 40, -1)
        u = 1 - (1 - 0.66 * cv2.GaussianBlur(u1, (0, 0), 3.2)) * (1 - 0.80 * cv2.GaussianBlur(u2, (0, 0), 1.6)); o *= 1 - cv2.resize(u, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        for b, Ms, p in Q: F.pune_bucata(o, b, Ms)
        d = 0.35 * (f - 120); k = B.deformeaza(s.prim, np.float64([[1, 0, -d], [0, 1, 0.4 * d]])); o = o * (1 - k[..., 3:]) + k[..., :3]
        st = np.zeros((H // 2, W // 2, 3), np.float32)
        for k, x0, y0, vx, vy, m, v, i in s.pic:
            t = (f - k) / B.FPS + 0.01 - i
            if not 0.012 < t < v: continue
            P = lambda q: (x0 + vx * q, y0 + vy * q + 1900 * q * q); (xa, ya), (xb, yb) = P(max(0, t - 0.006)), P(t + 0.006); c = 0.6 * (1 - (t / v) ** 2)
            if 0 < xb < W and 0 < yb < H: cv2.line(st, (int(xa * 4), int(ya * 4)), (int(xb * 4), int(yb * 4)), (0.92 * c, 1.0 * c, 0.55 * c), max(1, int(round(m * 0.6))), cv2.LINE_AA, 3)
        return o + cv2.resize(cv2.GaussianBlur(st, (0, 0), 0.6), (W, H), interpolation=cv2.INTER_LINEAR) * 1.3

    def __call__(s, f):
        o = s.simplu(f); dx, dy, r = B.scutura(f, [(120, 1.0), (135, 0.8), (150, 0.9), (165, 1.25)], amp=13); j = max(0, (f - 120) // 15); z = 1.0 + 0.010 * j + 0.0006 * (f - 120) + 0.035 * math.exp(-(f - LOV[min(j, 3)]) / 3.2)
        return B.finisaj(B.camera(o, z, dx, dy, r, 540, 960), f, bloom=0.10)
