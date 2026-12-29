"""300–479: burgerul sare în aer și se face la loc din cuvinte: TAI, CULOARE, SOS. Chifla cade peste ele („O servești caldă.”),
apoi se ridică din nou și straturile se desfac în aer („Vrei rețeta?”). Tot ce e jos și chifla sunt din filmare; straturile sunt din inele.py."""
import math
import cv2, numpy as np
import baza as B, castravete, felie as F, inele as N, ingrediente as I, lichid as K, litere as L

W, H = B.W, B.H
CX, CY = 637, 1000          # mijlocul burgerului și planul de sub chiflă, în filmare
ORD = ("capac", "tai", "culoare", "sos")
CADE = {"tai": 315, "culoare": 330, "sos": 345}
TRANT, RIDICA, GATA = 360, 420, 480
v3 = I.v3


def topit(m, R=40, neted=2.8, val=None):
    """aceeași idee ca la ketchup, dar cașcaval topit"""
    n = I.relief(K._M(m), R, neted)
    if val is not None: x, y = n[0] + val[0], n[1] + val[1]; k = 1 / np.sqrt(x * x + y * y + n[2] ** 2 + 1e-6); n = (x * k, y * k, n[2] * k)
    l = I.lumina(n)[..., None]; o = v3(1.0, 0.50, 0.030) * (0.40 + 0.70 * l) + v3(0.30, 0.06, 0.0) * (1 - l) ** 2 * 0.6; return o + (0.85 * I.oglinda(n, -0.80, -0.10, -0.97, -0.52, 0.07))[..., None] * v3(1, 0.97, 0.88) + (0.16 * I.oglinda(n, 0.30, 0.78, -0.2, 0.75, 0.10))[..., None] * v3(1, 0.72, 0.35)


def intinde(p, e=130, din=300):
    """filmarea se termină înaintea cadrului: ultimii pixeli din dreapta se întind lin, ca lemnul să nu se vadă oglindit"""
    h, w = p.shape[:2]; t = np.arange(din + e, dtype=np.float32) / (din + e - 1); a = (din + e) / din; x = w - din + (din - 1) * (a * t + (1 - a) * t * t); return np.hstack([p[:, :w - din], cv2.remap(p, np.tile(x, (h, 1)), np.repeat(np.arange(h, dtype=np.float32)[:, None], din + e, 1), cv2.INTER_LINEAR)])


def rotunjeste(p, im, xr):
    """colțul rămas în dreapta, unde se termină chifla scoasă: fundalul de alături îl acoperă pe o curbă, până la chifla de jos"""
    y = np.arange(1085, 1150, dtype=np.float32); u = y - 1085; lim = xr - 25 + 0.37 * u + 0.012 * u * u; b = min(1171, xr + 52); c = im[1085:1150, b:b + 16].mean(1)
    c = np.stack([np.convolve(np.pad(c[:, i], 7, mode="edge"), np.ones(15) / 15, "valid") for i in range(3)], 1); x = np.arange(p.shape[1], dtype=np.float32)[None]
    a = (B.ss(x - lim[:, None], -1.5, 2.5) * (1 - B.ss(x, b - 18, b)) * (1 - B.ss(y, 1116, 1148))[:, None])[..., None]; p[1085:1150] = p[1085:1150] * (1 - a) + c[:, None] * a


class Stropi:
    """bucăți care zboară: semințe de susan și picături, cu mișcare și profunzime adevărate"""

    def __init__(s, seed, t0, n, fel, x, y, vx, vy, vz, r, g=2300, viata=34):
        q = np.random.default_rng(seed); s.t0, s.fel, s.g, s.viata = t0, fel, g, viata; s.p = [(q.uniform(-x, x) + 540, y + q.uniform(-20, 20), q.normal(0, vx), -abs(q.normal(vy, vy * 0.45)), q.uniform(-0.2 * vz, vz), q.uniform(*r), q.uniform(0, 6.28), q.normal(0, 9)) for _ in range(n)]

    def unde(s, p, f):
        t = (f - s.t0) / B.FPS; fr = (1 - math.exp(-1.1 * t)) / 1.1; z = p[4] * fr; k = 1400 / max(260.0, 1400 - z); return 540 + (p[0] - 540 + p[2] * fr) * k, 900 + (p[1] - 900 + p[3] * fr + 0.5 * s.g * t * t) * k, k, p[6] + p[7] * t

    def deseneaza(s, o, f):
        if not s.t0 <= f < s.t0 + s.viata: return
        st = {}
        for p in s.p:
            x, y, k, u = s.unde(p, f + 0.5); x0, y0, _, _ = s.unde(p, f)
            if not (-160 < x < W + 160 and -160 < y < H + 160): continue
            r = p[5] * k; bl = 0 if k < 1.55 else 1 if k < 2.5 else 2; q = (1, 2, 4)[bl]
            if bl not in st: st[bl] = [np.zeros((H // q, W // q), np.float32), np.zeros((H // q, W // q), np.float32)]
            a, l = st[bl]; P = lambda x, y: (int(x / q * 16), int(y / q * 16))
            if s.fel == "susan":
                d = math.hypot(x - x0, y - y0); lung = r * 1.75 + 0.35 * d; ung = math.degrees(math.atan2(y - y0, x - x0)) if d > 1.2 * r else math.degrees(u); lat = r * (0.55 + 0.35 * abs(math.sin(u * 1.7))); cv2.ellipse(a, P(x, y), (int(lung / q * 16), int(lat / q * 16)), ung, 0, 360, min(1.0, 1.9 * r / (r + 0.35 * d)), -1, cv2.LINE_AA, 4); cv2.ellipse(l, P(x - 0.2 * r, y - 0.25 * r), (int(lung * 0.6 / q * 16), int(lat * 0.5 / q * 16)), ung, 0, 360, 1.0, -1, cv2.LINE_AA, 4)
            else: cv2.line(a, P(x0 + 0.5 * (x - x0), y0 + 0.5 * (y - y0)), P(x, y), 1.0, max(1, int(2 * r / q)), cv2.LINE_AA, 4)
        for bl in sorted(st):
            a, l = st[bl]; q = (1, 2, 4)[bl]
            if s.fel == "susan": c = v3(0.74, 0.53, 0.25) + (v3(1.0, 0.86, 0.56) - v3(0.74, 0.53, 0.25)) * cv2.GaussianBlur(l, (0, 0), 1.2)[..., None]
            else: c = {"sos": lambda m: K.luciu(m, 14 / q + 3, 1.4), "apa": lambda m: np.ones(m.shape + (3,), np.float32) * v3(0.62, 0.75, 0.42), "topit": lambda m: topit(m, 16 / q + 3, 1.6)}[s.fel](a)
            if bl: a = cv2.GaussianBlur(a, (0, 0), 2.6 if bl == 1 else 5.0); c = cv2.GaussianBlur(c, (0, 0), 3)
            if q > 1: a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR); c = cv2.resize(c, (W, H), interpolation=cv2.INTER_LINEAR)
            a = np.clip(a, 0, 1)[..., None] * (0.55 if s.fel == "apa" else 1.0); o *= 1 - a; o += c * a


class Turn:
    def __init__(s):
        s.xr = np.load(f"{B.LUCRU}/turn_x.npy")
        s.x, s.y = B.grila(); s.R = {n: N.Inel.citeste(n) for n in ORD}; q, h = B.bloc("O SERVEȘTI", 610, lat=80, spatiu=0.02); s.a1 = B.acopera(L.drum(q, 235, 0 + 330)); s.u1 = cv2.GaussianBlur(s.a1, (0, 0), 22)
        lat = min(range(56, 150, 2), key=lambda k: abs(B.bloc("CALDĂ.", 930, lat=k, spatiu=0.04)[1] - 222)); s.T, s.th = F.bucati("CALDĂ.", 930, 75, 640, lat, 0.04, 1, (540, 0), 30); r = np.random.default_rng(8); s.fire = []
        for b in s.T:
            for k in ((-0.28, 0.30) if b.c != "." else (0.0,)): x = b.cx + k * b.lat + r.uniform(-8, 8); s.fire.append((x, 540 + (x - 540) * 0.52 + r.uniform(-14, 14), r.uniform(15, 24), r.uniform(371, 394), r.uniform(26, 84), b))
        s.V, s.vh = F.bucati("REȚETA?", 940, 70, 640, min(range(50, 150, 2), key=lambda k: abs(B.bloc("REȚETA?", 940, lat=k, spatiu=0.03)[1] - 236)), 0.03, 26, (540, 1150), 12)
        for i, b in enumerate(s.V): b.coace(*I.coaja(b)); b.i = i
        q, h = B.bloc("VREI", 330, lat=80, spatiu=0.02); s.a2 = B.acopera(L.drum(q, 375, 640 - s.vh - 62)); s.u2 = cv2.GaussianBlur(s.a2, (0, 0), 22); s.fum = B.film("fum62"); S = Stropi
        s.st = [S(1, 300, 95, "susan", 250, 760, 620, 900, 1900, (3.4, 6.2)), S(2, 300, 34, "sos", 270, 960, 700, 700, 1700, (6, 17)), S(3, 315, 46, "apa", 330, 1300, 620, 520, 900, (2, 5), viata=20), S(4, 330, 26, "susan", 300, 1180, 560, 480, 900, (3, 5), viata=22), S(5, 345, 34, "sos", 330, 1040, 640, 620, 1300, (5, 14), viata=26), S(6, 360, 60, "susan", 300, 760, 640, 720, 1500, (3.4, 6.0), viata=28), S(7, 360, 20, "topit", 260, 660, 560, 640, 1200, (5, 11), viata=26), S(8, 420, 50, "susan", 280, 720, 560, 760, 1300, (3.4, 6.0), viata=30)]

    # ---- unde e fiecare
    def camera(s, f):
        k = 1 - (1 - B.cl((f - 299) / 13)) ** 4; z = 1.1134 + (0.872 - 1.1134) * k; ax = 588 + (548 - 588) * k; ay = 1792 + (1766 - 1792) * k
        if f >= 314: z += 0.0005 * (min(f, 360) - 314)
        if f >= 360: z += 0.050 * math.exp(-(f - 360) / 5.0) + 0.0002 * (min(f, 420) - 360)
        if f >= 420: k = 1 - (1 - B.cl((f - 420) / 16)) ** 4; z += (0.852 - 0.907) * k + 0.0005 * (f - 420); ay += 14 * k
        return z, ax, ay

    def apasa(s, f, n):
        """cât e turtit stratul n: căderea lui, a celor de peste el și a chiflei"""
        o = 0.0
        for m, t in list(CADE.items()) + [("chifla", TRANT)]:
            if f >= t and (m == "chifla" or ORD.index(m) >= ORD.index(n)): a = 0.21 if m == n else 0.17 if m == "chifla" else 0.085; u = f - t; o += a * math.exp(-u / 3.6) * math.cos(2 * math.pi * u / 10.5)
        if f >= RIDICA: u = f - RIDICA; o -= 0.10 * math.exp(-u / 4.0) * math.cos(2 * math.pi * u / 11)
        return 1 - o

    def stare(s, f):
        """[(nume, înălțime, unghi, turtire, acoperit)] de jos în sus"""
        P = []; Y = 0.0; g = 84 * B.arc((f - RIDICA) / B.FPS, 1.5, 6.0) if f > RIDICA else 0.0
        for i, n in enumerate(ORD):
            r = s.R[n]; t0 = CADE.get(n, 0); tu = s.apasa(f, n) if n != "capac" else 1.0; th = 0.0074 * (f - 388); y = Y
            if n != "capac":
                t = f - t0
                if t < -9: break
                if t < 0: y += -t * 150 + 7 * t * t; th += -1.05 + 0.20 * t
                else: th -= 1.05 * math.exp(-t / 5.2)
                if f >= RIDICA: u = f - RIDICA; D = {"tai": 2 * math.pi / 7 * 3, "culoare": -2 * math.pi / 3 * 1, "sos": 2 * math.pi / 6 * 3}[n]; th += (D - 0.50) * (1 - math.exp(-u / 9.0)); y += g * i + 5 * B.cl(u / 20) * math.sin(0.13 * f + 1.9 * i)
            urm = ORD[i + 1] if i < 3 else None; d = (CADE[urm] - f) if urm else (TRANT - f if f <= TRANT else 0); cov = 1.0 if d <= 0 else math.exp(-d * 1.1)
            if f >= RIDICA: cov = 0.55 * math.exp(-(f - RIDICA) / 3.0) + (0.20 if urm else 0.0)
            P.append((n, y, th, tu, cov)); Y += r.H * tu
        s.sus = Y; return P

    def chifla(s, f):
        """(cât e ridicată, rotire, scară pe x, scară pe y)"""
        if f < 350: t = f - 299; return 2500 * (1 - math.exp(-t / 6.0)) - 200 * (1 - math.exp(-t / 1.0)) if t > 0 else 0.0, -11 * (1 - math.exp(-t / 5)), 1 + 0.10 * (1 - math.exp(-t / 4)), 1 + 0.10 * (1 - math.exp(-t / 4))
        if f < TRANT: t = TRANT - f; return 100 * t + 8 * t * t, 1.1 * t, 1.0, 1.0 + 0.012 * t
        if f < RIDICA: u = f - TRANT; a = 0.15 * math.exp(-u / 3.8) * math.cos(2 * math.pi * u / 10.5); return 0.0, 0.0, 1 + 0.45 * a, 1 - a
        t = f - 419; return 2500 * (1 - math.exp(-t / 6.5)) - 250 * (1 - math.exp(-t / 1.0)), 10 * (1 - math.exp(-t / 5)), 1.0, 1.0 + 0.08 * math.exp(-t / 3)

    # ---- filmarea
    def filmare(s, f):
        """(fundalul fără chiflă, chifla decupată), în pixelii filmării"""
        k = min(184, max(0, f - 299)); im = B.lin8(B.film("turn")[k]); m = B.film("turn_c")[k].astype(np.float32) / 255; n = (m > 0.05).astype(np.uint8); g = cv2.dilate(n, np.ones((19, 47), np.uint8)); g[1085:] = 0; xr = int(s.xr[k]) + 4; mare = cv2.dilate(n, np.ones((51, 81), np.uint8)); g[:, xr:] = mare[:, xr:]; g[:1085, xr - 26:] = mare[:1085, xr - 26:]; lim = xr - 22 - 44 * np.clip((1100 - np.arange(1648, dtype=np.float32)) / 60, 0, 1.4) ** 2; dr = np.arange(1188, dtype=np.float32)[None] - lim[:, None]; rest = cv2.dilate(n, np.ones((9, 9), np.uint8)); g[1085:1128] |= rest[1085:1128] * (dr[1085:1128] > 0).astype(np.uint8); p = im.copy(); ys = np.flatnonzero(g.any(1)); A, C, x0, x1 = [], [], [], []
        for y in ys: l = np.flatnonzero(g[y]); a, b = max(16, l[0]), min(1171, l[-1]); x0.append(a); x1.append(b); C.append(im[y, b + 1:b + 17].mean(0)); A.append(im[y, a - 16:a].mean(0) if y < 1085 else C[-1])
        A, C = np.stack([np.convolve(np.pad(np.array(A)[:, i], 7, mode="edge"), np.ones(15) / 15, "valid") for i in range(3)], 1), np.stack([np.convolve(np.pad(np.array(C)[:, i], 7, mode="edge"), np.ones(15) / 15, "valid") for i in range(3)], 1)
        A[ys >= 1085] = C[ys >= 1085]
        for j, y in enumerate(ys): t = np.linspace(0, 1, x1[j] - x0[j] + 1)[:, None]; p[y, x0[j]:x1[j] + 1] = A[j] * (1 - t) + C[j] * t
        q = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 3)[..., None]; q[g > 0] = 1; p = im * (1 - q) + p * q; umb = (B.ss(np.arange(1648, dtype=np.float32), 1018, 1040)[:, None] * cv2.GaussianBlur(m, (0, 0), 2) * (1 - B.ss(dr, -8, 8)))[..., None]; p = p * (1 - umb) + im * umb * 0.30; rotunjeste(p, im, xr); sus = cv2.resize(cv2.GaussianBlur(p[:60], (0, 0), 20).mean(0, keepdims=True), (1188, 700)); return intinde(np.vstack([sus, p])), np.dstack([im * m[..., None], m])

    def cadru(s, f):
        z, ax, ay = s.camera(f); pl, ch = s.filmare(f); X = lambda a: z * (a - CX) + ax; Yy = lambda b: z * (b - 1440) + ay; o = cv2.warpAffine(pl, np.float64([[z, 0, ax - z * CX], [0, z, ay - z * (1440 + 700)]]), (W, H), flags=cv2.INTER_CUBIC if z > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101) * 1.22
        o = np.clip(o, 0, None); g = None
        if f < 316: e = 1.05 * math.exp(-(f - 300) / 2.8); d = ((s.x - 540) / 620) ** 2 + ((s.y - 1080) / 700) ** 2; o = o + (e * np.exp(-1.6 * d))[..., None] * v3(1.0, 0.60, 0.22) + 0.10 * e * v3(1, 0.8, 0.55)
        # textul din spatele chiflei
        P = s.stare(f); sin = lambda y: 0.285 - 0.00015 * y; c = 0.965
        if TRANT <= f < RIDICA + 12: s.calda(o, f, Yy, X)
        if f >= RIDICA + 2: s.reteta(o, f)
        if f >= 318: s.abur(o, f, Yy(CY - s.sus * c))
        for i, (n, y, th, tu, cov) in enumerate(P):
            r = s.R[n]; mis = f < CADE.get(n, 0) + 7 and n != "capac" or RIDICA <= f < RIDICA + 12 and n != "capac"
            if mis:
                S = []; nn = 6
                for j in range(nn): Q = [q for q in s.stare(f + 0.5 * j / nn) if q[0] == n]; q = Q[0] if Q else P[i]; S.append((X(CX), Yy(CY - q[1] * c), z, q[2], tu))
                r.pune(o, S, 1, sin(y), cov, 0.35, 1.0, True)
            else: r.pune(o, [(X(CX), Yy(CY - y * c), z, th, tu)], 2, sin(y), cov, 0.35 if i else 0.0, 1.0)
        s.stare(f); up, rt, kx, ky = s.chifla(f); jos = s.sus * c if f >= 345 else 14 * c
        if up < 2150:
            nn = 1 if TRANT + 6 < f < RIDICA else 8; G = 0
            for j in range(nn):
                up, rt, kx, ky = s.chifla(f + 0.5 * j / nn); a = math.radians(rt); co, si = math.cos(a), math.sin(a); M = np.array([[co * kx, -si * ky], [si * kx, co * ky]]) * z; T = np.array([X(CX), Yy(1092 - jos - up)]) - M @ np.array([CX, 1092.0]); G = G + cv2.warpAffine(ch, np.hstack([M, T[:, None]]), (W, H), flags=cv2.INTER_LINEAR)
            G /= nn; o = o * (1 - G[..., 3:]) + G[..., :3] * 1.22
        for p in s.st: p.deseneaza(o, f)
        return o

    # ---- textele
    def calda(s, o, f, Yy, X):
        t = (f - TRANT) / B.FPS; dy = 470 * (1 - B.arc(t + 0.012, 1.7, 9.5)); y1 = 1000; m = np.zeros((y1, W), np.float32); imp = 0.0
        if f >= RIDICA: imp = s.chifla(f)[0] * s.camera(f)[0]
        for i, b in enumerate(s.T):
            d = dy; e = max(0.0, imp - 30); r = (1 if i % 2 else -1) * min(28, 0.05 * e); M = F.misca(b, dx=(b.cx - 540) * 0.0006 * e, dy=d - e * (1.0 - 0.03 * i), r=r, py=b.baza - 0.4 * s.th); Q = np.hstack([M[:, :2], (M @ np.array([b.x0, b.y0, 1.0]))[:, None]]); m = np.maximum(m, cv2.warpAffine(b.m, Q, (W, y1), flags=cv2.INTER_LINEAR))
        if f < RIDICA:
            ych = Yy(690 - s.sus * 0.965) + 70
            for x0, x1, gr, tr, coada, b in s.fire:
                ya = 640 + dy - 26; l = ych - ya
                if l < 10: continue
                w = gr * math.exp(-max(0.0, f - 361) / 7.5); n = 44; rupt = f - tr; R = B.cl(rupt / 6)
                for k in range(n + 1):
                    u = k / n; q = gr * (0.5 + 0.5 * abs(2 * u - 1) ** 2.2) * min(1.0, w / gr * 1.6) + 1.7
                    if rupt > 0:
                        lim = (coada + 0.8 * min(rupt, 26)) / l if b.c not in "C." else -0.02; j = 0.5 * (1 - R) + lim * R
                        if u > j and u < 1 - 0.5 * (1 - R): continue
                        if u <= j: q = max(q, gr * (0.80 - 0.45 * u / max(j, 1e-3)) * R); q = max(q, gr * 0.52 * R) if u > 0.80 * j else q
                    cv2.circle(m, (int((x0 + (x1 - x0) * u ** 1.3 * (1 if rupt <= 0 else 1 - R)) * 16), int((ya + l * u) * 16)), int(max(1.2, q) * 16), 1.0, -1, cv2.LINE_AA, 4)
        m = K.neteda(m, 4.0); um = cv2.GaussianBlur(cv2.resize(m, (W // 4, y1 // 4), interpolation=cv2.INTER_AREA), (0, 0), 8); o[:y1] *= 1 - 0.45 * np.roll(cv2.resize(um, (W, y1)), 16, 0)[..., None]; c = topit(m); o[:y1] += (c - o[:y1]) * m[..., None]
        if f < RIDICA + 6: k = 1 + 0.35 * (1 - B.aseaza((f - TRANT + 1) / 6)); M = np.float64([[k, 0, 540 * (1 - k)], [0, k, 300 * (1 - k) - max(0.0, imp - 330)]]); a = cv2.warpAffine(s.a1, M, (W, H)) if k != 1 or imp > 330 else s.a1; o *= 1 - 0.40 * s.u1[..., None]; B.pune(o, B.CREM, a)

    def reteta(s, o, f):
        for b in s.V:
            t = f - (RIDICA + 5 + 1.6 * b.i)
            if t < -7: continue
            def poz(f_):
                t = f_ - (RIDICA + 5 + 1.6 * b.i)
                if t < 0: return -t * 120, 2.0 * t * (1 if b.i % 2 else -1), 1.0
                k = math.exp(-t / 3.2) * math.cos(2 * math.pi * t / 9); y = 30 * abs(math.sin(math.pi * B.cl(t / 9))) * (1 if t < 9 else 0); return y, 2.2 * (1 if b.i % 2 else -1) * math.sin(math.pi * B.cl(t / 9)), 1 - 0.16 * k
            Ms = []
            for j in range(5 if t < 1 else 1): dy, r, sy = poz(f + 0.1 * j); Ms.append(F.misca(b, dy=-dy, r=r, sx=1 + (1 - sy) * 0.5, sy=sy))
            F.pune_bucata(o, b, Ms)
        if f >= RIDICA + 3: k = 1 + 0.35 * (1 - B.aseaza((f - RIDICA - 2) / 6)); M = np.float64([[k, 0, 540 * (1 - k)], [0, k, 330 * (1 - k)]]); o *= 1 - 0.35 * s.u2[..., None]; B.pune(o, B.CREM, cv2.warpAffine(s.a2, M, (W, H)))

    def abur(s, o, f, y):
        a = B.cl((f - 330) / 30) * (0.34 if f < TRANT else 0.55 if f < RIDICA else 0.55 * math.exp(-(f - RIDICA) / 14)); im = B.lin8(s.fum[(f - 318) % 150]); im = cv2.resize(im, (1500, 844), interpolation=cv2.INTER_LINEAR); x0 = 210; y1 = int(y + 170); y0 = y1 - 844; p = im[max(0, -y0):, x0:x0 + W]; r = np.linspace(0, 1, p.shape[0], dtype=np.float32)[:, None, None]; p = p * B.ss(r, 0.0, 0.25) * (1 - B.ss(r, 0.42, 0.98)); yy = max(0, y0); o[yy:yy + p.shape[0]] += p[:H - yy] * a * v3(1, 0.96, 0.90)

    def simplu(s, f):
        o = s.cadru(f); o = B.grad(o, 0.9); l = o.mean(2, keepdims=True); o = np.clip(l + (o - l) * 1.10, 0, None) * (1 - 0.35 * (1 - B.ss(s.y, 700, 1100)) * (1 - B.cl((f - 300) / 20)))[..., None]; return o

    def __call__(s, f):
        o = s.simplu(f); dx, dy, r = B.scutura(f, [(300, 1.5), (315, 0.7), (330, 0.8), (345, 0.7), (360, 1.5), (420, 0.8)], amp=15)
        k = {300: 0.10, 301: 0.075, 302: 0.05, 303: 0.03, 360: 0.05, 361: 0.03}.get(f)
        if k: o = sum(cv2.warpAffine(o, np.float64([[q, 0, 540 * (1 - q)], [0, q, 1080 * (1 - q)]]), (W, H), borderMode=cv2.BORDER_REFLECT_101) for q in np.linspace(1, 1 + k, 7)) / 7
        return B.finisaj(B.camera(o, 1.0, dx, dy, r, 540, 1200), f, bloom=0.12)
