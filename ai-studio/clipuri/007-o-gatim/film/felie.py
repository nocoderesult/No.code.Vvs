"""Litere tăiate dintr-o felie groasă: fața e o poză adevărată (carne crudă sau friptă), marginea are grosime."""
import cv2, numpy as np
import baza as B, litere as L


class Felie:
    def __init__(s, text, lat, spatiu, w, x, y, gros=24, fuga=(540, 1500), h=B.H, raza=6):
        q, s.inalt = B.bloc(text, w, lat=lat, spatiu=spatiu); s.x, s.y, s.w, s.h = x, y, w, h
        p = B.rotunjit(L.drum(q, x, y), raza); s.m = B.acopera(p, None, B.W, h)
        lat_, ad = np.zeros((h, B.W), np.float32), np.zeros((h, B.W), np.float32)
        for i in range(gros, 0, -1):  # corpul literei, din spate spre față, spre un punct de fugă
            k = 1 - 0.00135 * i; mi = B.deformeaza(s.m, np.float64([[k, 0, fuga[0] * (1 - k)], [0, k, fuga[1] * (1 - k)]]), B.W, h)
            ad = np.where(mi > 0.5, i / gros, ad); lat_ = np.maximum(lat_, mi)
        s.corp, s.adanc = np.maximum(lat_, s.m), ad
        d = cv2.GaussianBlur(s.m, (0, 0), 3.2); gx, gy = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3) / 8
        n = max(np.abs(gy).max(), 1e-6); s.sus, s.jos, s.stg, s.dr = np.clip(gy, 0, None) / n, np.clip(-gy, 0, None) / n, np.clip(gx, 0, None) / n, np.clip(-gx, 0, None) / n
        s.margine = np.clip(cv2.GaussianBlur(s.m, (0, 0), 1.2) - cv2.erode(s.m, np.ones((5, 5), np.uint8)), 0, 1) * s.m
        s.umbra = cv2.GaussianBlur(np.roll(s.corp, 22, 0), (0, 0), 24)
        ys = np.flatnonzero(s.corp.any(1)); s.y0, s.y1 = int(ys[0]), int(ys[-1]) + 1

    def textura(s, poza, x0, y0, scara, exp=1.0, sat=1.0):
        """bucata de poză (BGR 8 biți) care acoperă literele, în lumină liniară"""
        h = s.y1 - s.y0; w = B.W; M = np.float64([[1 / scara, 0, x0 - s.x / scara], [0, 1 / scara, y0]])
        k = max(1, int(round(1 / scara))); src = cv2.GaussianBlur(poza, (0, 0), 0.45 / scara) if scara < 0.8 else poza
        t = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101); t = B.lin8(t) * exp
        if sat != 1: g = t.mean(2, keepdims=True); t = np.clip(g + (t - g) * sat, 0, None)
        o = np.zeros((s.h, w, 3), np.float32); o[s.y0:s.y1] = t; return o


def halou(g, r=15, moale=9):
    """umbra strânsă din jurul literelor: le desparte de flacără"""
    if not hasattr(g, "_halou"): g._halou = cv2.GaussianBlur(cv2.dilate(g.corp, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), (0, 0), moale)
    return g._halou


def incins(t):
    """friptura încinsă: portocaliul urcă spre galben deschis, ca literele să se vadă pe foc"""
    l = t.mean(2, keepdims=True); return t * np.array([1.02, 1.22, 1.30], np.float32) + np.array([0.10, 0.075, 0.028], np.float32) * (0.4 + l)


def limpede(t, k=0.42, val=1.25):
    """aceeași textură, mai luminoasă și cu mai puțin contrast: litera se citește dintr-o privire, grătarul rămâne"""
    m = (t.max(2) > 0).astype(np.float32); s = 46; b = cv2.GaussianBlur(t, (0, 0), s) / np.maximum(cv2.GaussianBlur(m, (0, 0), s), 1e-3)[..., None]; o = (t * (1 - k) + b * k) * val; l = o.mean(2, keepdims=True); o = np.clip(l + (o - l) * 1.35, 0, None) * np.array([1.10, 0.90, 0.66], np.float32); return np.where(o > 0.62, 0.62 + (o - 0.62) * 0.45, o) * m[..., None]


class Bucata:
    """o singură literă groasă, într-o imagine mică a ei, ca să poată sări, cădea și fi tăiată"""

    def __init__(s, l, x, y, gros, fuga, raza, jur=70):
        b = l["p"].getBounds(); s.c, s.baza = l["c"], y; xl = x + l["x"]; s.x0, s.y0 = int(xl + b.left()) - jur, int(y + b.top()) - jur
        s.w, s.h = int(b.width()) + 2 * jur, int(b.height() + 0) + 2 * jur; s.cx = xl + (b.left() + b.right()) / 2; s.lat = b.width()
        p = B.rotunjit(L.drum([dict(p=l["p"], x=0)], xl - s.x0, y - s.y0), raza); s.m = B.acopera(p, None, s.w, s.h); fx, fy = fuga[0] - s.x0, fuga[1] - s.y0
        lat, ad = np.zeros_like(s.m), np.zeros_like(s.m)
        for i in range(gros, 0, -1):
            k = 1 - 0.00135 * i; mi = B.deformeaza(s.m, np.float64([[k, 0, fx * (1 - k)], [0, k, fy * (1 - k)]]), s.w, s.h); ad = np.where(mi > 0.5, i / gros, ad); lat = np.maximum(lat, mi)
        s.corp, s.adanc = np.maximum(lat, s.m), ad; d = cv2.GaussianBlur(s.m, (0, 0), 3.2); gx, gy = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=3) / 8; n = max(np.abs(gy).max(), 1e-6)
        s.sus, s.jos, s.stg, s.dr = np.clip(gy, 0, None) / n, np.clip(-gy, 0, None) / n, np.clip(gx, 0, None) / n, np.clip(-gx, 0, None) / n
        s.dist = cv2.distanceTransform((s.m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)

    def coace(s, fata, lat):
        """culorile finale: fața peste corp, cu transparența deja înmulțită"""
        c = lat * (s.corp * (1 - s.m))[..., None] + fata * s.m[..., None]; s.rgba = np.dstack([c, s.corp + s.m - s.corp * s.m]).astype(np.float32); return s


def bucati(text, w, x, y, lat, spatiu=0.03, gros=24, fuga=(540, 400), raza=6):
    q, h = B.bloc(text, w, lat=lat, spatiu=spatiu); return [Bucata(l, x, y, gros, fuga, raza) for l in q if l["c"] != " "], h


def misca(b, dx=0.0, dy=0.0, r=0.0, sx=1.0, sy=1.0, py=None):
    """matricea unei litere: se întinde și se rotește în jurul bazei ei, apoi se mută"""
    py = b.baza if py is None else py; c, n = np.cos(np.radians(r)), np.sin(np.radians(r)); A = np.array([[c * sx, -n * sy], [n * sx, c * sy]]); t = np.array([b.cx + dx, py + dy]) - A @ np.array([b.cx, py]); return np.hstack([A, t[:, None]])


def pune_bucata(o, b, Ms, lum=1.0):
    """desenează litera în cadru; mai multe matrice = mișcare neclară"""
    Ms = Ms if isinstance(Ms, list) else [Ms]; H, W = o.shape[:2]; col = np.array([[b.x0, b.y0, 1], [b.x0 + b.w, b.y0, 1], [b.x0, b.y0 + b.h, 1], [b.x0 + b.w, b.y0 + b.h, 1]], float).T
    P = np.hstack([M @ col for M in Ms]); xa, ya = np.floor(P.min(1)).astype(int) - 2; xb, yb = np.ceil(P.max(1)).astype(int) + 2; xa, ya, xb, yb = max(0, xa), max(0, ya), min(W, xb), min(H, yb)
    if xb <= xa or yb <= ya: return o
    R = 0
    for M in Ms: Q = np.hstack([M[:, :2], (M @ np.array([b.x0, b.y0, 1.0]) - [xa, ya])[:, None]]); R = R + cv2.warpAffine(b.rgba, Q, (xb - xa, yb - ya), flags=cv2.INTER_LINEAR)
    R = R / len(Ms); z = o[ya:yb, xa:xb]; z *= 1 - R[..., 3:]; z += R[..., :3] * lum; return o
