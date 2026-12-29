"""Litere din ingredientele burgerului. Fiecare funcție primește o felie.Bucata și întoarce (fața, laturile), în lumină liniară."""
import math, os
import cv2, numpy as np
import baza as B, castravete

POZE = os.environ.get("POZE", "poze")
v3 = lambda *a: np.array(a, np.float32)


def relief(b, R, neted=1.6):
    """cât de bombată e litera (R = raza marginii) → înclinarea suprafeței în fiecare punct"""
    d = cv2.distanceTransform((b.m > 0.5).astype(np.uint8), cv2.DIST_L2, 5); t = np.clip(d / R, 0, 1); h = cv2.GaussianBlur(R * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)), (0, 0), neted)
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8; n = 1 / np.sqrt(gx * gx + gy * gy + 1); return -gx * n, -gy * n, n


def lumina(n, l=(-0.42, -0.72, 0.55)):
    l = np.array(l) / np.linalg.norm(l); return np.clip(n[0] * l[0] + n[1] * l[1] + n[2] * l[2], 0, 1)


def oglinda(n, x0, x1, y0, y1, m=0.10):
    """reflexia unei lămpi dreptunghiulare (coordonatele direcției reflectate)"""
    rx, ry = 2 * n[2] * n[0], 2 * n[2] * n[1]; return B.ss(rx, x0 - m, x0 + m) * (1 - B.ss(rx, x1 - m, x1 + m)) * B.ss(ry, y0 - m, y0 + m) * (1 - B.ss(ry, y1 - m, y1 + m)) * (n[2] > 0.15)


def laturi(b, c, seed=0, jos=v3(1.0, 0.46, 0.16)):
    """corpul literei: aceeași culoare, în umbră; dedesubt îl atinge lumina caldă a plitei"""
    dn = np.zeros_like(b.m)
    for k in range(4, 34, 4): dn = np.maximum(dn, np.roll(b.m, k, 0))
    dn = cv2.GaussianBlur(dn, (0, 0), 1.5) * (1 - b.m); a = (1 - b.adanc)[..., None]; return c * (0.10 + 0.38 * a) * (1 + 0.9 * dn[..., None] * jos)


def _seminte(b, r, n, raza, minim, loc=None):
    p = []; ys, xs = np.nonzero(b.dist > minim)
    for i in r.permutation(len(ys)):
        if len(p) >= n: break
        if all((xs[i] - a) ** 2 + (ys[i] - c) ** 2 > raza**2 for a, c in p): p.append((xs[i], ys[i]))
    return p


def rosie(b, raza, seed=71):
    """felie de roșie: coajă lucioasă, miez, semințe"""
    o, _ = castravete.fata(b, seed, raza, castravete.ROSIE); n = relief(b, 12, 1.8); return o * (0.62 + 0.48 * lumina(n)[..., None]) + (0.45 * oglinda(n, -0.8, -0.1, -0.95, -0.4, 0.14))[..., None] * v3(1, 0.9, 0.85), laturi(b, v3(0.62, 0.020, 0.008))


def cascaval(b, seed=2):
    n = relief(b, 9, 1.4); r = np.random.default_rng(seed); o = v3(1.0, 0.545, 0.050) * (0.50 + 0.58 * lumina(n)[..., None]) * (1 + 0.03 * B.zgomot(b.w, b.h, 60, seed)[..., None]); g = np.zeros((b.h * 2, b.w * 2), np.float32); u = g.copy(); l = g.copy()
    for x, y in _seminte(b, r, 7, 40, 11):
        q = min(r.uniform(9, 17), b.dist[y, x] - 4); P = (int(x * 2), int(y * 2)); A = (int(q * 2), int(q * 2 * 0.92)); cv2.ellipse(l, (P[0] + 2, P[1] + 4), A, 0, 0, 360, 1, -1, cv2.LINE_AA); cv2.ellipse(g, P, A, 0, 0, 360, 1, -1, cv2.LINE_AA); cv2.ellipse(u, (P[0] + 3, P[1] + 7), (int(A[0] * 0.92), int(A[1] * 0.86)), 0, 0, 360, 1, -1, cv2.LINE_AA)
    g, u, l = [cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.6), (b.w, b.h), interpolation=cv2.INTER_AREA)[..., None] for q in (g, u, l)]
    o = o + 0.25 * np.clip(l - g, 0, 1); o = o * (1 - g) + g * (v3(0.42, 0.150, 0.006) * (1 - u) + v3(0.80, 0.37, 0.022) * u); return o + (0.12 * b.sus**2)[..., None], laturi(b, v3(0.9, 0.46, 0.03))


def ceapa(b, seed=3):
    d = b.dist + 1.3 * B.zgomot(b.w, b.h, 50, seed); p = 15.0; t = (d / p) % 1.0; n = relief(b, 14, 1.6); linie = np.exp(-((np.minimum(t, 1 - t)) / 0.115) ** 2)[..., None]; k = np.exp(-d / 26)[..., None]
    alb = v3(0.80, 0.60, 0.72); mov = v3(0.30, 0.012, 0.125); o = alb + (mov - alb) * np.clip(0.18 + 0.75 * k * B.ss(np.abs(t - 0.5), 0.1, 0.5)[..., None], 0, 1); o = o + (mov * 0.8 - o) * linie * (0.55 + 0.45 * k); o = o + (v3(0.36, 0.010, 0.13) - o) * (1 - B.ss(d, 3, 8))[..., None]
    o = o * (0.50 + 0.62 * lumina(n)[..., None]); return o + (0.40 * oglinda(n, -0.8, -0.1, -0.9, -0.35, 0.16))[..., None], laturi(b, v3(0.42, 0.03, 0.20))


def chifla(b, seed=4):
    n = relief(b, 34, 2.4); r = np.random.default_rng(seed); z = B.zgomot(b.w, b.h, 40, seed)[..., None]; D = np.clip(b.dist / 34, 0, 1)[..., None]; o = v3(0.40, 0.115, 0.018) + (v3(0.86, 0.42, 0.115) - v3(0.40, 0.115, 0.018)) * D**0.8; o = o * (1 + 0.10 * z) * (0.42 + 0.78 * lumina(n)[..., None])
    o = o + (0.30 * oglinda(n, -0.8, 0.0, -0.95, -0.35, 0.22))[..., None] * v3(1, 0.85, 0.62); st = [np.zeros((b.h * 2, b.w * 2), np.uint8) for _ in range(3)]
    for x, y in _seminte(b, r, 60, 21, 8): castravete.samanta(st, x, y, r.uniform(0, math.pi), 6.6 * r.uniform(0.9, 1.15), 3.6)
    um, pl, lu = [cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.0), (b.w, b.h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255 for q in st]; um = np.roll(um, (3, 2), (0, 1)); o = o * (1 - 0.50 * um * (1 - pl)); o = o + (v3(0.90, 0.73, 0.42) * (0.55 + 0.6 * lumina(n)[..., None]) - o) * pl + 0.25 * lu; return o, laturi(b, v3(0.62, 0.24, 0.05))


def carne(b, seed=5):
    n = relief(b, 16, 2.0); p = cv2.imread(f"{POZE}/fript.jpg"); T = np.float64([[1.25, 0, 620], [0, 1.25, 1330]]); t = B.lin8(cv2.warpAffine(p, T, (b.w, b.h), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101)); t = t / np.median(t[b.m > 0.5].mean(-1))
    t = t.mean(-1, keepdims=True) * 0.6 + t * 0.4; crusta = v3(0.60, 0.235, 0.080) * (0.62 + 0.38 * np.clip(t, 0, 2.2) ** 0.85); d = b.dist[..., None]; crusta = crusta * (0.62 + 0.38 * B.ss(d, 1, 12))
    x, y = np.meshgrid(np.arange(b.w), np.arange(b.h)); g = np.sin((x * 0.55 + y) * 2 * np.pi / 74 + 0.9); gratar = B.ss(g, 0.80, 0.96)[..., None]; crusta = crusta * (1 - 0.42 * gratar * B.ss(d, 5, 11))  # urmele grătarului; marginea rămâne curată, ca litera să se citească
    return crusta * (0.45 + 0.95 * lumina(n)[..., None]) + (0.20 * oglinda(n, -0.8, 0, -0.95, -0.4, 0.2))[..., None] * v3(1, 0.85, 0.65), laturi(b, v3(0.12, 0.036, 0.010))


def ketchup(b, seed=6):
    n = relief(b, 34, 2.6); dl = lumina(n)[..., None]; o = v3(0.50, 0.006, 0.004) * (0.32 + 0.80 * dl); o = o + (1.15 * oglinda(n, -0.80, -0.10, -0.97, -0.55, 0.05))[..., None] + (0.22 * oglinda(n, 0.30, 0.75, -0.2, 0.75, 0.08))[..., None] * v3(1, 0.7, 0.6); return o, laturi(b, v3(0.42, 0.006, 0.004))


def verde(b, raza, seed=50):
    o, z = castravete.fata(b, seed, raza); return o, laturi(b, v3(0.10, 0.24, 0.020))


def coaja(b, sc=2.28, x0=395, y0=130):
    """chiflă adevărată: coaja filmată de aproape, cu semințele ei, bombată pe forma literei"""
    p = cv2.imread(f"{POZE}/chifla.jpg"); T = np.float64([[sc, 0, x0 + (b.x0 - 0) * sc], [0, sc, y0 + (b.y0 - 330) * sc]]); t = B.lin8(cv2.warpAffine(cv2.GaussianBlur(p, (0, 0), 0.4 * sc), T, (b.w, b.h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101)); n = relief(b, 30, 3.0)
    D = np.clip(b.dist / 26, 0, 1)[..., None]; o = np.clip(t, 0, 1) ** 0.86 * v3(1.85, 2.25, 1.75) * (0.50 + 0.95 * lumina(n)[..., None]) * (0.62 + 0.38 * D**0.7); return o + (0.34 * oglinda(n, -0.8, 0.0, -0.95, -0.38, 0.16))[..., None] * v3(1, 0.88, 0.70), laturi(b, v3(0.92, 0.46, 0.13))
