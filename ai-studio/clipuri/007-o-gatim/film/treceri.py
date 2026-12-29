"""Trecerile dintre scene: tăietura cu cuțitul și perdeaua de ketchup."""
import math
import cv2, numpy as np
import baza as B, lichid as K

W, H = B.W, B.H


def taietura(a, b, t, unghi=-21.0, cx=540, cy=1010):
    """a = cadrul tăiat în două, b = ce era dedesubt; t = cadre de la lovitură"""
    if t < 0: return a
    x, y = B.grila(); u = math.radians(unghi); n = np.array([math.sin(u), -math.cos(u)]); l = np.array([math.cos(u), math.sin(u)]); d = (x - cx) * n[0] + (y - cy) * n[1]; q = (x - cx) * l[0] + (y - cy) * l[1]
    off = 9 * (1 - math.exp(-t / 1.2)) + 1500 * (max(0.0, t - 4.0) / 10) ** 2.5; al = 0.42 * off; o = b if off > 0.5 else a.copy(); rot = 0.012 * off * 0.5
    if off > 0.5:
        o = b.copy(); um = np.zeros((H, W), np.float32); P = []
        for s in (1, -1):  # jumătatea de sus pleacă în sus-stânga, cea de jos în jos-dreapta
            c, sn = math.cos(math.radians(-s * rot)), math.sin(math.radians(-s * rot)); tx, ty = s * (n[0] * off - l[0] * al), s * (n[1] * off - l[1] * al); M = np.float64([[c, -sn, cx - c * cx + sn * cy + tx], [sn, c, cy - sn * cx - c * cy + ty]])
            m = B.ss(d * s, -0.8, 0.8); P.append((cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101), cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if 0 else cv2.BORDER_CONSTANT), cv2.warpAffine(np.exp(-(d / 2.6) ** 2) * (d * s > -1), M, (W, H), flags=cv2.INTER_LINEAR)))
            um = np.maximum(um, P[-1][1])
        um = B.moale(np.roll(um, 26, 0), 34, 8); o = o * (1 - 0.70 * um[..., None])
        for im, m, muchie in P: o = o * (1 - m[..., None]) + im * m[..., None]; o = o + (muchie * 0.9)[..., None] * np.array([1.0, 0.97, 0.90], np.float32)
    if t < 5:  # sclipirea lamei, care trece fulgerător de la stânga la dreapta
        cap = -900 + 1500 * (t + 0.6); g = np.exp(-(d / (5.5 * math.exp(-t / 2.2) + 0.7)) ** 2) * B.ss(cap - q, 0, 260) * math.exp(-t / 1.7) * (1 - B.ss(np.abs(q), 520, 760)); o = o + (g * 6 + B.moale(g, 26, 4) * 2.6)[..., None] * np.array([1.0, 0.98, 0.94], np.float32)
    return o


def perdea(a, b, f, f0):
    """ketchupul cade peste scena a; când se scurge, dedesubt e scena b (schimbarea se face cât ecranul e acoperit)"""
    r = K.perdea(f, f0); o = a if f < f0 + 9 else b
    if r is None: return o
    m, c = r; um = np.clip(np.roll(m, 18, 0) - m, 0, 1); o = o * (1 - 0.45 * cv2.GaussianBlur(um, (0, 0), 12)[..., None]); return o * (1 - m[..., None]) + c * m[..., None]


def inapoi(a, b, p):
    """camera se smucește în jos: a iese pe sus, b intră de jos și se oprește exact unde începe clipul"""
    e = lambda p: B.ss(np.float32(p), 0.0, 1.0); y = H * float(e(p)); v = int(abs(float(e(p + 0.049)) - float(e(p - 0.049))) * H * 1.0) | 1; t = np.vstack([a, b, b[-1:].repeat(8, 0)])
    if v > 2: t = cv2.blur(t, (1, v), borderType=cv2.BORDER_REPLICATE)
    return cv2.warpAffine(t, np.float64([[1, 0, 0], [0, 1, -y]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
