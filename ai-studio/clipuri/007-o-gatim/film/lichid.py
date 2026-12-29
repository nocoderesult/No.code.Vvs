"""Ketchup: orice formă primește grosime și luciu; literele se scriu cu jetul, curg și picură."""
import math
import cv2, numpy as np
import baza as B, ingrediente as I

v3 = I.v3


class _M:
    def __init__(s, m): s.m = m; s.h, s.w = m.shape


def luciu(m, R=34, neted=2.6, val=None, c=(0.50, 0.006, 0.004)):
    """m = forma (0..1) → culoarea ketchupului; val = înclinări în plus (dx, dy), pentru curgere"""
    n = I.relief(_M(m), R, neted)
    if val is not None: x, y = n[0] + val[0], n[1] + val[1]; k = 1 / np.sqrt(x * x + y * y + n[2] ** 2 + 1e-6); n = (x * k, y * k, n[2] * k)
    o = np.array(c, np.float32) * (0.30 + 0.80 * I.lumina(n))[..., None]; o = o + (1.25 * I.oglinda(n, -0.80, -0.10, -0.97, -0.55, 0.05))[..., None] * v3(1, 0.97, 0.95) + (0.24 * I.oglinda(n, 0.30, 0.78, -0.2, 0.75, 0.08))[..., None] * v3(1, 0.62, 0.50)
    return o + (0.10 * (1 - n[2]) ** 2)[..., None] * v3(1, 0.05, 0.03)


def neteda(m, s=6.0, prag=0.5, ascutit=5.0):
    """rotunjește îmbinările, ca la un lichid (tensiune la suprafață)"""
    return np.clip((cv2.GaussianBlur(m, (0, 0), s) - prag) * ascutit + 0.5, 0, 1)


TRASEU = {  # mijlocul liniei fiecărei litere, în pătratul ei
    "S": [(0.90, 0.30), (0.80, 0.14), (0.50, 0.09), (0.20, 0.15), (0.11, 0.29), (0.22, 0.42), (0.50, 0.50), (0.78, 0.58), (0.89, 0.71), (0.80, 0.86), (0.50, 0.91), (0.20, 0.86), (0.10, 0.70)],
    "O": [(0.50, 0.09), (0.20, 0.15), (0.11, 0.32), (0.11, 0.68), (0.20, 0.86), (0.50, 0.91), (0.80, 0.86), (0.89, 0.68), (0.89, 0.32), (0.80, 0.15), (0.50, 0.09)],
    ".": [(0.5, 0.45), (0.5, 0.55)]}


def linie(c, x0, y0, w, h, n=90):
    p = np.array(TRASEU[c], float) * [w, h] + [x0, y0]
    for _ in range(3): p = np.vstack([p[:1], np.stack([0.75 * p[:-1] + 0.25 * p[1:], 0.25 * p[:-1] + 0.75 * p[1:]], 1).reshape(-1, 2), p[-1:]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, p[:, k]) for k in (0, 1)], 1)


class Picurare:
    """un firicel care se alungește, apoi lasă o picătură să cadă"""

    def __init__(s, x, y, t0, lung, r, rupe=None, ritm=15.0): s.x, s.y, s.t0, s.lung, s.r, s.rupe, s.ritm = x, y, t0, lung, r, rupe, ritm

    def deseneaza(s, m, f, pas=1.0):
        t = f - s.t0
        if t <= 0: return
        L = s.lung * (1 - math.exp(-((t / s.ritm) ** 1.5))); q = int(4); P = lambda x, y: (int(x * 16 * pas), int(y * 16 * pas)); n = 18
        if s.rupe and f > s.rupe: L -= 26 * B.cl((f - s.rupe) / 5)
        for i in range(n + 1): u = i / n; r = s.r * (1.25 - 1.0 * u + 0.42 * u * u) if u < 0.8 else s.r * (0.72 + 0.66 * B.ss(u, 0.8, 1.0)); cv2.circle(m, P(s.x + 1.5 * math.sin(u * 5 + s.x), s.y + L * u), int(max(1.0, r * B.cl(t / 4)) * 16 * pas), 1.0, -1, cv2.LINE_AA, 4)
        if s.rupe and f > s.rupe: u = (f - s.rupe) / B.FPS; y = s.y + s.lung + 6 + 2300 * u * u; cv2.ellipse(m, (P(s.x, y), (2 * s.r * 1.25 * 16 * pas / 16, 2 * s.r * (1.25 + 2.2 * u) * pas), 0), 1.0, -1, cv2.LINE_AA) if 0 else cv2.circle(m, P(s.x, y), int(s.r * 1.35 * 16 * pas), 1.0, -1, cv2.LINE_AA, 4)


def perdea(f, f0, seed=2, viteza=250.0):
    """perdea de ketchup care cade peste tot ecranul: (forma, culoarea); marginea de jos cade prima, cu degete"""
    q = 2; w, h = B.W // q, B.H // q; r = np.random.default_rng(seed); x = np.arange(w, dtype=np.float32) * q; t = f - f0; d = np.zeros(w, np.float32)
    for i in range(13): c, l, a = (i + r.uniform(0.2, 0.8)) * B.W / 13, r.uniform(26, 52), r.uniform(120, 520); d += a * np.exp(-((x - c) / l) ** 2)
    jos = viteza * t + d * B.cl(t / 5) - 60; e = np.zeros(w, np.float32)
    for i in range(9): c, l, a = (i + r.uniform(0.2, 0.8)) * B.W / 9, r.uniform(40, 90), r.uniform(60, 330); e += a * np.exp(-((x - c) / l) ** 2)
    sus = viteza * 1.10 * (t - 8.6) - e * B.cl((t - 8) / 4) - 40; y = (np.arange(h, dtype=np.float32) * q)[:, None]; m = B.ss(jos[None] - y, -3, 3) * B.ss(y - sus[None], -3, 3); m = neteda(np.pad(m, 40, mode="edge"), 7)[40:-40, 40:-40]
    if m.max() < 0.02: return None
    z = B.zgomot(w + 60, 2 * h, 74, seed + 5, 2); z = cv2.resize(z[:, :], (w + 60, 8 * h), interpolation=cv2.INTER_LINEAR); o = int((viteza * 0.9 * t) / q) % (6 * h); z = z[6 * h - o:7 * h - o, 30:30 + w]; z = cv2.GaussianBlur(z, (0, 0), 9)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3); c = luciu(m, 34, 3.0, (-gx * 2.3 - 0.06, -gy * 3.0 - 0.16))
    alb = np.clip(c.min(-1), 0, None); c = c - (0.80 * alb)[..., None]; k = cv2.GaussianBlur(r.normal(0, 1, (1, w)).astype(np.float32), (0, 0), 9); k2 = cv2.GaussianBlur(r.normal(0, 1, (1, w)).astype(np.float32), (0, 0), 34); k = k / k.std() * 0.10 + k2 / k2.std() * 0.16; c = c * np.clip(0.86 + k, 0.42, 1.3)[..., None]  # luciu stins și dungi adânci, de lichid gros
    v = int(viteza * 0.62 / q) | 1; am = cv2.blur(m, (1, v)); c = cv2.blur(c * m[..., None], (1, v)) / np.maximum(am, 1e-3)[..., None]; m = cv2.blur(m, (1, v // 3 | 1))  # cade repede: se vede întins, ca la o filmare
    return cv2.resize(m, (B.W, B.H), interpolation=cv2.INTER_LINEAR), cv2.resize(c, (B.W, B.H), interpolation=cv2.INTER_CUBIC)
