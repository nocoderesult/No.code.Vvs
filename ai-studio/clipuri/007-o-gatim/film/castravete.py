"""Fața unei litere tăiate din castravete: coajă, inel, miez curat și semințe așezate pe mijlocul liniei."""
import math
import cv2, numpy as np
from numba import njit
import baza as B


@njit(cache=True)
def subtiaza(a):
    """subțierea Zhang-Suen: lasă doar linia din mijlocul literei"""
    a = a.copy(); h, w = a.shape; schimbat = True
    while schimbat:
        schimbat = False
        for pas in (0, 1):
            sterg = []
            for y in range(1, h - 1):
                for x in range(1, w - 1):
                    if not a[y, x]: continue
                    p = (a[y - 1, x], a[y - 1, x + 1], a[y, x + 1], a[y + 1, x + 1], a[y + 1, x], a[y + 1, x - 1], a[y, x - 1], a[y - 1, x - 1]); n = 0; t = 0
                    for i in range(8):
                        n += p[i]; t += p[i] == 0 and p[(i + 1) % 8] == 1
                    if 2 <= n <= 6 and t == 1 and ((pas == 0 and p[0] * p[2] * p[4] == 0 and p[2] * p[4] * p[6] == 0) or (pas == 1 and p[0] * p[2] * p[6] == 0 and p[0] * p[4] * p[6] == 0)): sterg.append((y, x))
            for y, x in sterg: a[y, x] = 0; schimbat = True
    return a


def samanta(st, cx, cy, u, lung, lat):
    """o sămânță: lacrimă plină, mai deschisă, cu margine transparentă; st = (umbră, plin, luciu) la dublu"""
    t = np.linspace(0, 2 * np.pi, 28); x = lung * np.cos(t); y = lat * np.sin(t) * (1 - 0.42 * np.cos(t)); c, s = math.cos(u), math.sin(u); P = np.stack([cx + x * c - y * s, cy + x * s + y * c], -1) * 2
    m = lambda k, d=(0, 0): ((P - P.mean(0)) * k + P.mean(0) + np.array(d) * 2)
    for im, k, d in ((st[0], 1.42, (0, 0.5)), (st[1], 1.0, (0, 0)), (st[2], 0.45, (-1.6, -2.2))): cv2.fillPoly(im, [np.round(m(k, d) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)


VERDE = ((0.030, 0.062, 0.004), (0.33, 0.47, 0.030), (0.70, 0.76, 0.300), (0.50, 0.60, 0.105), (0.80, 0.82, 0.43))
ROSIE = ((0.36, 0.006, 0.004), (0.62, 0.030, 0.012), (0.78, 0.120, 0.050), (0.80, 0.180, 0.020), (0.92, 0.66, 0.26))


def fata(b, seed, raza, culori=VERDE):
    """b = felie.Bucata; raza = jumătatea grosimii liniei; întoarce (fața, laturile)"""
    r = np.random.default_rng(seed); d = b.dist; sk = subtiaza((b.m > 0.5).astype(np.uint8)); ys, xs = np.nonzero(sk & (d > raza * 0.72)); st = [np.zeros((b.h * 2, b.w * 2), np.uint8) for _ in range(3)]; luate = []
    for i in np.argsort(ys * 1.0 + 0.001 * xs):
        x, y = xs[i], ys[i]
        if any((x - a) ** 2 + (y - c) ** 2 < 19.5**2 for a, c in luate): continue
        v = (xs - x) ** 2 + (ys - y) ** 2 < 18**2; q = np.stack([xs[v] - xs[v].mean(), ys[v] - ys[v].mean()]); w, e = np.linalg.eigh(q @ q.T); tx, ty = e[:, 1]
        if ty < 0: tx, ty = -tx, -ty
        if w[0] > 0.35 * w[1]: continue  # colț sau intersecție: fără semințe
        luate.append((x, y)); u = math.atan2(ty, tx)
        for o in (-1, 1): k = raza * 0.30 * r.uniform(0.9, 1.15); samanta(st, x - ty * k * o + r.normal(0, 0.8), y + tx * k * o + r.normal(0, 0.8), u - o * r.uniform(0.42, 0.62), raza * 0.26 * r.uniform(0.9, 1.1), raza * 0.115)
    um, pl, lu = [cv2.resize(cv2.GaussianBlur(z, (0, 0), 1.1), (b.w, b.h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255 for z in st]
    n = B.zgomot(b.w, b.h, 46, seed + 1)[..., None]; fin = B.zgomot(b.w, b.h, 5, seed + 2, 2)[..., None]; D = d[..., None] / raza
    coaja, inel, carne, gel, sam = [np.array(c, np.float32) for c in culori]
    o = coaja + (inel - coaja) * B.ss(D, 0.05, 0.17); o = o + (carne - o) * B.ss(D, 0.14, 0.46); g = B.ss(D + 0.10 * n, 0.56, 0.84); o = o + (gel - o) * g * 0.72
    o = o * (1 + 0.045 * n + 0.028 * fin); o = o * (1 - 0.34 * um * (1 - pl)); o = o + (sam - o) * pl * 0.80 + 0.22 * lu
    o = o * (1 - 0.34 * b.jos[..., None]) * (1 - 0.14 * b.dr[..., None]) + (0.34 * b.sus**2.2 + 0.10 * b.stg**2)[..., None] * np.array([0.95, 1.0, 0.75], np.float32)
    # laturile: sus lumina cade direct pe coajă, în lateral e umbră
    top = np.zeros_like(b.m)
    for k in range(4, 34, 4): top = np.maximum(top, np.roll(b.m, -k, 0))
    top = cv2.GaussianBlur(top, (0, 0), 1.5) * (1 - b.m); a = 1 - b.adanc; z = np.array([0.020, 0.042, 0.004], np.float32) * (0.5 + a)[..., None] * (1 - top[..., None]) + np.array([0.060, 0.125, 0.012], np.float32) * (0.45 + 0.9 * a)[..., None] * top[..., None]
    n2 = B.zgomot(b.w, b.h, 30, seed + 3, 3); z = z * (1 + 0.22 * n2[..., None]); luciu = np.exp(-((b.adanc - 0.42 - 0.05 * n2) / 0.11) ** 2) * top * B.ss(n2, -0.9, 0.7); return o, np.clip(z, 0, None) + (0.34 * luciu)[..., None] * np.array([0.88, 1.0, 0.82], np.float32)
