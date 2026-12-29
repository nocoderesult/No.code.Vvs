"""240–299: „Îi pui sos.” un jet de ketchup scrie literele deasupra burgerului, apoi ele curg pe chiflă."""
import math
import cv2, numpy as np
import baza as B, felie as F, lichid as K, litere as L

W, H = B.W, B.H
OX, OY = 81, 40     # colțul cadrului în filmarea pregătită
SCRIS = [(241, 248), (249, 255), (256, 262), (266, 270)]  # când se scrie S, O, S și punctul, pe bătaie


class Sos:
    def __init__(s):
        s.x, s.y = B.grila(); lat = min(range(60, 150, 2), key=lambda q: abs(B.bloc("SOS.", 990, lat=q, spatiu=0.05)[1] - 455)); s.L, s.h = F.bucati("SOS.", 990, 46, 884, lat=lat, spatiu=0.05, gros=1, raza=46); print("SOS: lat", lat, "înălțime", round(s.h))
        s.lit = []
        for b in s.L:
            m = np.zeros((H, W), np.float32); x0, y0 = b.x0, b.y0; m[y0:y0 + b.h, max(0, x0):min(W, x0 + b.w)] = b.m[:, max(0, -x0):b.w - max(0, x0 + b.w - W)]; ys, xs = np.nonzero(b.m > 0.5); s.lit.append((m, K.linie(b.c, x0 + xs.min(), y0 + ys.min(), xs.max() - xs.min(), ys.max() - ys.min())))
        X = [s.L[i].cx for i in range(4)]; l = [b.lat for b in s.L]; y = 884; P = K.Picurare
        s.pic = [P(X[1] - 0.29 * l[1], y - 26, 271, 118, 17, 284, 8.5), P(X[1] + 0.02 * l[1], y - 14, 271, 88, 13, None, 9.5), P(X[1] + 0.31 * l[1], y - 30, 271, 134, 16, 290, 10)]  # curge doar O, din trei locuri deodată, după ce cuvântul e gata: o picătură singură ar părea semn de literă („Ș”, „Q”)
        s.cad = ((s.pic[0], 1000), (s.pic[2], 985))  # cele două picături care se rup și locul în care ajung pe chiflă
        q, h = B.bloc("ÎI PUI", 420, lat=80, spatiu=0.02); s.p1 = L.drum(q, 330, 884 - s.h - 50); s.a1 = B.acopera(s.p1); s.u1 = cv2.GaussianBlur(s.a1, (0, 0), 22)

    def forma(s, f):
        """masca ketchupului la momentul f, la mărime întreagă, doar în partea de sus (0..1300)"""
        m = np.zeros((1300, W), np.float32); cap = None
        for (lit, li), (a, b) in zip(s.lit, SCRIS):
            if f < a: break
            u = B.cl((f - a + 1) / (b - a)); u = u * u * (3 - 2 * u) * 0.5 + 0.5 * u; n = max(1, int(round(u * (len(li) - 1)))); d = np.zeros((1300, W), np.float32); gros = 92 if len(li) and lit is not s.lit[3][0] else 70
            if u < 1: cv2.polylines(d, [np.round(li[:n + 1] * 16).astype(np.int32)], False, 1.0, int(gros * 2), cv2.LINE_AA, 4); cap = li[n]; m = np.maximum(m, lit[:1300] * d)
            else: m = np.maximum(m, lit[:1300]); cap = li[-1]
            if u < 1: cv2.circle(m, (int(cap[0]), int(cap[1])), 34, 1.0, -1, cv2.LINE_AA)
        for p in s.pic: p.deseneaza(m, f)
        for p, yb in s.cad: m[yb:, int(p.x) - 40:int(p.x) + 40] *= 0 if f > p.rupe else 1
        # jetul: vine de sus, șerpuiește puțin, se rupe după ultimul punct
        if cap is not None and f < 273:
            sus = -30 if f < 270 else -30 + 420 * (f - 269); y = np.arange(max(-30, sus), cap[1], 6.0)
            j = next((i for i, (a, b) in enumerate(SCRIS) if f < b), 3); tinta = cap[0] if f >= SCRIS[j][0] else B.amesteca(cap[0], s.lit[j][1][0][0], B.cl((f - SCRIS[j - 1][1] + 1) / max(1, SCRIS[j][0] - SCRIS[j - 1][1])))
            for v in y: r = 13.5 + 2.0 * math.sin(v * 0.021 - f * 1.3); k = 1 - v / max(1.0, cap[1]); cv2.circle(m, (int((tinta + 16 * k * math.sin(v * 0.008 + f * 0.55)) * 16), int(v * 16)), int(r * 16), 1.0, -1, cv2.LINE_AA, 4)
        return K.neteda(np.maximum(m, s.pete(f)), 5.0)

    def pete(s, f):
        """picăturile care au ajuns pe chiflă se turtesc și încep să curgă"""
        m = np.zeros((1300, W), np.float32)
        for p, yb in s.cad:
            cad = math.sqrt(max(0.0, yb - (p.y + p.lung + 6)) / 2300) * B.FPS; t = f - p.rupe - cad
            if t < 0: continue
            k = B.arc(t / B.FPS + 0.02, 3.0, 9); cv2.ellipse(m, (int(p.x * 16), int((yb + 4) * 16)), (int(33 * (0.6 + 0.4 * k) * 16), int(13 * 16)), -14 if p.x < 400 else 0, 0, 360, 1.0, -1, cv2.LINE_AA, 4); cv2.line(m, (int(p.x + 6), yb + 4), (int(p.x + 6), int(yb + 10 + min(46, 5.0 * t))), 1.0, 15, cv2.LINE_AA)
        return m

    def simplu(s, f):
        im = B.film("sos")[min(64, max(0, int(round((f - 240) * 1.0)) + 2))][OY:OY + H, OX:OX + W]; o = np.zeros((H, W, 3), np.float32); o[:im.shape[0]] = B.lin8(im)
        o = B.grad(o * 1.22, 0.9); l = o.mean(2, keepdims=True); o = np.clip(l + (o - l) * 1.10, 0, None) * (1 - 0.35 * (1 - B.ss(s.y, 700, 1100)))[..., None]; o *= 1 - 0.45 * s.u1[..., None]
        m = s.forma(f)
        if m.max() > 0:
            y1 = 1300; um = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 4, y1 // 4), interpolation=cv2.INTER_AREA), (0, 0), 8), (W, y1)); o[:y1] *= 1 - 0.40 * np.roll(um, 20, 0)[..., None]; c = K.luciu(m, 40, 2.8); o[:y1] += (c - o[:y1]) * m[..., None]
            rosu = cv2.GaussianBlur(cv2.resize(m, (W // 8, y1 // 8), interpolation=cv2.INTER_AREA), (0, 0), 16); lum = np.zeros((H // 8, W // 8), np.float32); lum[:y1 // 8] = rosu; lum = cv2.resize(cv2.GaussianBlur(np.roll(lum, 26, 0), (0, 0), 16), (W, H)); o *= 1 + lum[..., None] * np.array([0.9, 0.05, 0.02], np.float32) * B.ss(s.y, 950, 1150)[..., None]
        B.pune(o, B.CREM, s.a1); return o  # scrisul stă în fața jetului

    def __call__(s, f):
        o = s.simplu(f); lov = [(248, 0.2), (255, 0.25), (262, 0.25), (270, 0.5)]; dx, dy, r = B.scutura(f, lov, amp=10); z = 1.0 + 0.0011 * (f - 240); return B.finisaj(B.camera(o, z, dx, dy, r, 540, 1150), f, bloom=0.10)
