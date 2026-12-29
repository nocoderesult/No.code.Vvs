"""Steagul din vârful burgerului: scobitoare de lemn, pânză neagră, S&T în auriul mărcii."""
import functools, math, os
import cv2, numpy as np, skia
from fontTools.ttLib import TTFont
import baza as B, litere as L

FONT = os.environ.get("FONT_MARCA", os.path.join(os.path.dirname(__file__), "../../../skill/reclama/motor/fonturi/bodoni-titlu.woff2"))
LAT, INALT, BAT = 300, 168, 432   # pânza și lungimea scobitorii
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) ** 2.2
AUR = [hexa(c) for c in ("#f4e9cf", "#cdb68a", "#8a7048")]


@functools.lru_cache(1)
def panza():
    """pânza întinsă, de două ori mai mare: (culoare, luciul literelor)"""
    q = 2; w, h = LAT * q, INALT * q; f = TTFont(FONT); gs, cm, u = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm; p = skia.Path(); x = 0
    for c in "S&T": g = L._Pen(gs); gs[cm[ord(c)]].draw(g); p.addPath(g.p, x, 0); x += gs[cm[ord(c)]].width * 0.985
    b = p.getBounds(); k = 0.60 * h / b.height(); k = min(k, 0.74 * w / b.width()); m = B.acopera(p, B.mat(k, 0, w / 2 - k * b.centerX(), 0, k, h / 2 - k * b.centerY(), 0, 0, 1), w, h)
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; g = np.where(y < 0.5, AUR[0] + (AUR[1] - AUR[0]) * B.ss(y, 0.12, 0.5), AUR[1] + (AUR[2] - AUR[1]) * B.ss(y, 0.5, 0.92)) * np.ones((1, w, 1), np.float32)
    fir = B.zgomot(w, h, 3, 4, 2); o = np.array([0.0062, 0.0066, 0.0080], np.float32) * (1 + 0.35 * fir)[..., None]; r = np.zeros((h, w), np.float32); cv2.rectangle(r, (11 * q, 10 * q), (w - 11 * q, h - 10 * q), 1.0, int(1.6 * q), cv2.LINE_AA); a = np.maximum(m, 0.85 * r)[..., None]; return o * (1 - a) + g * 1.12 * a, a[..., 0]


def deseneaza(f, sclipire=-1.0):
    """steagul în mărimea lui: imagine RGBA (transparența înmulțită), cu vârful scobitorii jos, la (80, 60 + BAT)"""
    W, H = 80 + LAT + 60, 60 + BAT + 10; o = np.zeros((H, W, 4), np.float32); c, a = panza(); q = 2
    if sclipire >= 0: h, w = a.shape; x = np.arange(w)[None] + 0.5 * np.arange(h)[:, None]; c = c + (a * np.exp(-((x - (sclipire * (w + h) - 60)) / 46) ** 2) * 1.6)[..., None] * np.array([1, 0.93, 0.78], np.float32)
    x, y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); u = (x - 80) / LAT; al = lambda u: 15 * np.clip(u, 0, 1) ** 0.8 * np.sin(5.2 * u - 0.30 * f) + 7 * np.clip(u, 0, 1) * np.sin(9.5 * u - 0.47 * f + 1.0); d = al(u); pa = (al(u + 0.01) - al(u - 0.01)) / (0.02 * LAT); uu = u * (1 + 0.03 * np.sin(4 * u - 0.3 * f)); mx, my = uu * LAT * q, (y - 60 - d) * q
    P = cv2.remap(np.dstack([c, np.ones(c.shape[:2], np.float32)]), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); lum = np.clip(1 + 2.3 * pa, 0.35, 1.9)[..., None]; P[..., :3] *= lum; P[..., :3] += (0.030 * np.clip(2.6 * pa, 0, 1))[..., None] * P[..., 3:]; o += P
    r = np.clip(1 - np.abs(x - 80 + 0.0) / 5.2, 0, 1); s = np.clip((5.2 - np.abs(x - 80)) * 1.2, 0, 1) * (y > 34) * (y < 60 + BAT); n = np.clip((x - 80) / 5.2, -1, 1); le = np.array([0.62, 0.36, 0.14], np.float32) * (0.42 + 0.75 * np.clip(-0.62 * n + 0.62 * np.sqrt(1 - n * n), 0, 1))[..., None]; o = o * (1 - s[..., None]); o[..., :3] += le * s[..., None]; o[..., 3] += s
    b = np.clip((13 - np.hypot(x - 80, y - 32)) * 1.0, 0, 1); nx, ny = (x - 80) / 13, (y - 32) / 13; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); au = AUR[1] * (0.25 + 1.1 * np.clip(-0.42 * nx - 0.72 * ny + 0.55 * nz, 0, 1))[..., None] + (0.9 * np.exp(-((nx + 0.35) ** 2 + (ny + 0.45) ** 2) / 0.03))[..., None]; o = o * (1 - b[..., None]); o[..., :3] += au * b[..., None]; o[..., 3] += b; return o
