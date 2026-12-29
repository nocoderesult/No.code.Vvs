"""0–119: „Reclama ta e crudă.” literele din carne stau în tigaie; ia foc; „O gătim?” apare rumenit."""
import json, math, os
import cv2, numpy as np
import baza as B, felie as F, litere as L
from pregatire_foc import SC, X0, Y0

W, H = B.W, B.H
POZE = os.environ.get("POZE", "poze")
CX, CY, A, BE = (433.16 - X0) * SC, (1169.12 - Y0) * SC, 498.44 * SC, 174.34 * SC
R0 = CY + BE  # marginea din față a tigăii, jos
FOC0, GATIT = 42, 60


contrast = B.grad


def flacara(im, n=0):
    """cât e foc în fiecare pixel și focul cu miezul puțin mai cald (altfel e alb ars)"""
    r, b, l = im[..., 0], im[..., 2], im.mean(2); k = B.ss(r, 0.30, 0.85) * B.ss(r - b + np.clip(l - 0.7, 0, 1) * 2.2, 0.10, 0.42)
    a = (B.ss(im.min(2), 0.10, 1.0) * k)[..., None]; return k, im * (1 + a * np.array([0.10, -0.16, -0.55], np.float32))


class Foc:
    def __init__(s):
        crud, fript = cv2.imread(f"{POZE}/crud.jpg"), cv2.imread(f"{POZE}/fript.jpg")
        s.fata = None; x, y = B.grila(); s.x, s.y = x, y
        s.in_ = np.clip(1 - ((x - CX) / A) ** 2 - ((y - CY) / BE) ** 2, 0, 1)
        arcf = CY + (BE - 7) * np.sqrt(np.clip(1 - ((x - CX) / (A - 9)) ** 2, 0, 1)); s.fata = B.ss(arcf - y, -1.2, 1.2)
        s.baza_l = R0 - 20
        s.c = F.Felie("CRUDĂ", 51, 0.036, 895, 58, s.baza_l, gros=28, fuga=(505, 1800))  # până la 953 px: în dreapta stau butoanele aplicației
        t = s.c.textura(crud, 300, 250, 0.60, exp=2.2, sat=1.08); s.t_crud = np.where(t > 0.42, 0.42 + (t - 0.42) * 0.42, t)
        t = s.c.textura(fript, 285, 1300, 0.86, exp=0.95, sat=1.05); s.t_fript = np.where(t > 0.55, 0.55 + (t - 0.55) * 0.5, t)
        s.n = B.zgomot(W, H, 90, 5); s.n2 = B.zgomot(W, H, 26, 8)
        s.rand, s.rh = B.bloc("RECLAMA TA E", 980, lat=78, spatiu=0.008); s.yr = CY - BE - 28; s.prand = L.drum(s.rand, 50, s.yr); s.arand = B.acopera(s.prand); s.urand = cv2.GaussianBlur(s.arand, (0, 0), 26)
        s.g = F.Felie("O GĂTIM?", 50, 0.028, 892, 58, 1388, gros=30, fuga=(505, 560))
        t = s.g.textura(fript, 250, 1290, 0.88, exp=1.0, sat=1.08); s.t_g = F.limpede(t)
        # traseul tigăii prin foc
        E = json.load(open(f"{B.LUCRU}/foc_elipse.json")); I = json.load(open(f"{B.LUCRU}/foc_a.json")); q = np.array([E[str(i)][:5] for i in I])
        n = np.arange(-6, 7); g = np.exp(-(n / 3.2) ** 2 / 2); g /= g.sum(); jos = lambda v, g=g: np.convolve(np.pad(v, 6, mode="edge"), g, "valid")
        g1 = np.exp(-(n / 0.8) ** 2 / 2); g1 /= g1.sum()
        cx, rim, a = jos(q[:, 0], g1), jos(q[:, 1] + q[:, 3], g1), jos(q[:, 2], g); s.tr = []
        cxj, rj = jos(cx), jos(rim)
        for k in range(len(I)):
            z = A / a[k] if 0 else SC * 498.44 / max(470, min(515, a[k])); ox = 540 + 0.45 * (cx[k] - cxj[k]) * z; oy = R0 + 0.62 * (rim[k] - rj[k]) * z
            x0 = min(max(cx[k] - ox / z, 0), 1080 - W / z); y0 = min(rim[k] - oy / z, 1920 + 34 - H / z); s.tr.append((z, x0, y0, (cx[k] - x0) * z - CX, (rim[k] - y0) * z - R0))

    # ---- partea liniștită ----
    def crud(s, f):
        n = min(int(f), 45); raw = B.lin8(B.film("calm")[n]); x, y = s.x, s.y
        pl = contrast(raw); lum = B.ss(x, 560, 1080) * (1 - B.ss(y, 820, 1000)); pl = pl * (1 - 0.62 * lum[..., None]) * 0.92
        c = s.c; o = pl * (1 - 0.70 * c.umbra[..., None])
        fata = s.t_crud * (1 - 0.62 * c.jos[..., None]) * (1 - 0.30 * c.dr[..., None]) + (0.34 * c.sus**1.5 + 0.12 * c.stg)[..., None] * np.array([1, 0.72, 0.66], np.float32)
        lat = np.array([0.150, 0.007, 0.010], np.float32) * (0.25 + 1.05 * (1 - c.adanc))[..., None]
        # la primul cadru literele tocmai au aterizat: se turtesc puțin și revin
        t = f / B.FPS; sy = 1 - 0.115 * math.exp(-t * 9) * math.cos(t * 24); sx = 1 + 0.030 * math.exp(-t * 9) * math.cos(t * 24)
        am, ac, fa, la = c.m, c.corp, fata, lat
        if abs(sy - 1) > 0.0015:
            M = np.float64([[sx, 0, 540 * (1 - sx)], [0, sy, s.baza_l * (1 - sy)]]); am, ac = B.deformeaza(am, M), B.deformeaza(ac, M); fa, la = B.deformeaza(fa, M), B.deformeaza(la, M)
        o = B.pune(o, la, ac * s.fata); o = B.pune(o, fa, am * s.fata)
        # fumul filmat trece și prin fața literelor
        l = raw.mean(2); med = cv2.resize(cv2.medianBlur(cv2.resize((np.clip(l, 0, 0.25) * 1020).astype(np.uint8), (270, 480), interpolation=cv2.INTER_AREA), 15), (W, H)).astype(np.float32) / 1020
        fum = np.clip(med - 0.034, 0, 1) * B.ss(s.in_, 0, 0.25) * ac * s.fata; o = o * (1 - 0.35 * np.clip(fum * 4, 0, 0.5))[..., None] + fum[..., None] * np.array([0.92, 0.96, 1.0], np.float32) * 0.62
        ar = s.arand if f >= 9 else B.acopera(s.prand, B.scara(1, 1 + 0.10 * math.exp(-t * 10) * math.cos(t * 22), 540, s.yr))
        o *= 1 - 0.50 * s.urand[..., None]; o = B.pune(o, B.CREM, ar); s.stropi(o, f); return o

    def stropi(s, o, f, f0=0, n=46, seed=5, culoare=(1.0, 0.72, 0.42)):
        """picături de ulei aruncate de la baza literelor"""
        r = np.random.default_rng(seed); t = (f - f0) / B.FPS; st = np.zeros((H // 2, W // 2, 3), np.float32)
        if t > 0.95: return
        for _ in range(n):
            x0, vx, vy, m = r.uniform(70, 1010), r.normal(0, 190), -r.uniform(330, 1150), r.uniform(1.4, 4.2); viata = r.uniform(0.25, 0.7)
            t = (f - f0) / B.FPS + (r.uniform(-0.10, 0.13) if f0 == 0 else -r.uniform(0, 0.25))
            if not 0 < t < viata: continue
            P = lambda q: (x0 + vx * q, s.baza_l - 14 + vy * q + 1500 * q * q); (xa, ya), (xb, yb) = P(max(0, t - 0.012)), P(t + 0.012)
            if not (0 < xb < W and 0 < yb < H): continue
            cv2.line(st, (int(xa * 4), int(ya * 4)), (int(xb * 4), int(yb * 4)), tuple(float(c * 1.2 * (1 - (t / viata) ** 2)) for c in culoare), max(1, int(round(m * 0.55))), cv2.LINE_AA, 3)
        o += cv2.resize(cv2.GaussianBlur(st, (0, 0), 0.6), (W, H), interpolation=cv2.INTER_LINEAR)

    # ---- focul ----
    def arde(s, f):
        k = min(f - 40, len(s.tr) - 1); z, x0, y0, dx, dy = s.tr[k]; im = B.film("foc_a")[k]
        M = np.float64([[z / 1.25, 0, -x0 * z], [0, z / 1.25, -y0 * z]]); im = B.lin8(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)); kf, foc = flacara(im, k)
        kb = np.clip(kf + 0.7 * B.moale(kf, 60), 0, 1); im = contrast(foc, 0.8) * (0.50 + 0.46 * kb)[..., None]; o = im.copy(); c = s.c; p = B.cl((f - 45) / 13)
        lum = foc * kf[..., None]; LM = B.moale(lum, 90, 12) * 1.5 + B.moale(lum, 260, 24) * 1.4
        T = np.float64([[1, 0, dx], [0, 1, dy]]); mu = lambda q: B.deformeaza(q, T)
        # rândul de sus arde de jos în sus
        ar = mu(s.arand); q = B.cl((f - 47) / 10); yf = s.yr + dy + 40 - (s.rh + 110) * q; d = (yf - s.y) + 26 * s.n + 9 * s.n2; ramas = ar * B.ss(d, -3, 3) if q > 0 else ar; jar = ar * np.exp(-np.clip(d, 0, None) / 9) * B.ss(d, -4, 2) if q > 0 else 0 * ar
        o = B.pune(o, B.CREM * (0.55 + 0.55 * LM), ramas * (1 - 0.55 * kf)); o += (jar * 2.6)[..., None] * np.array([1.0, 0.34, 0.05], np.float32)
        # literele din tigaie: crude → rumenite, cu un tiv de jar unde a ajuns căldura
        yf = s.baza_l + 30 - (c.inalt + 190) * B.aseaza(p, 1.6); d = s.y - yf + 30 * s.n + 12 * s.n2; gata = B.ss(d, -12, 12)[..., None]; tiv = np.exp(-(d / 13) ** 2) * (0.55 + 0.45 * np.clip(s.n2 + 0.6, 0, 1.5))
        L2 = B.deformeaza(LM, np.float64([[1, 0, -dx], [0, 1, -dy]])); fata = s.t_crud * (1 - gata) + s.t_fript * 0.92 * gata; fata = fata * (0.46 + 0.50 * np.clip(L2, 0, 1.4)) * (1 - 0.50 * c.jos[..., None])
        fata += (c.margine * (0.15 + 0.85 * np.clip(L2[..., 0], 0, 1.3)))[..., None] * np.array([1.0, 0.42, 0.08], np.float32) * 0.9 + (tiv * 1.9 * (0 < p < 1))[..., None] * np.array([1.0, 0.30, 0.04], np.float32); fata = fata * (1 - gata + gata * np.array([1.10, 0.86, 0.62], np.float32))
        lat = np.array([0.10, 0.018, 0.006], np.float32) * (0.35 + 1.1 * np.clip(L2, 0, 1.4)) * (0.4 + (1 - c.adanc))[..., None]
        ft = mu(s.fata); am, ac = mu(c.m) * ft, mu(c.corp) * ft; o = B.pune(o, mu(lat), ac); o = B.pune(o, mu(fata), am)
        # limbi de foc prin față, mai dese la bază
        jos = B.ss(s.y, s.baza_l + dy - c.inalt * 1.05, s.baza_l + dy - 10); w = ac * kf * (0.05 + 0.36 * jos**1.6) * (0.75 + 0.25 * np.clip(s.n, -1, 1)); o = o * (1 - 0.5 * w[..., None]) + im * w[..., None] * 0.8
        s.stropi(o, f, 42, 60, 9, (1.0, 0.55, 0.16)); return o

    # ---- „O gătim?” ----
    def gatim(s, f):
        n = f - GATIT; im = B.film("foc_b")[min(n, 82)]; t = n / B.FPS; z = 1.06 + 0.05 * t; ox = 540 - 500 * z; oy = 930 - 985 * z
        im = B.lin8(cv2.warpAffine(im, np.float64([[z / 1.25, 0, ox], [0, z / 1.25, oy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)); kf, foc = flacara(im, n); im = contrast(foc, 0.9)
        x, y = s.x, s.y; kb = np.clip(kf + 0.55 * B.moale(kf, 40), 0, 1); im = im * (1 - 0.50 * B.ss(y, 1000, 1330))[..., None] * (0.36 + 0.64 * kb)[..., None]
        lum = foc * kf[..., None]; LM = B.moale(lum, 110, 12) * 1.3 + B.moale(lum, 320, 24) * 1.6
        # focul din spatele literelor
        fl = B.lin8(B.film("fl84")[(n + 8) % 130]); fl = cv2.resize(fl, (1240, 2204), interpolation=cv2.INTER_LINEAR)[1100:2204, 80:1160]; sp = np.zeros((H, W, 3), np.float32); sp[330:330 + 1104] = fl; sp *= np.array([1.5, 1.15, 0.8], np.float32); sp *= (B.ss(y, 640, 1000) * (1 - B.ss(y, 1270, 1425)))[..., None]
        g = s.g; o = im * (1 - 0.86 * g.umbra[..., None]); o = (o + sp * 0.9 * B.cl(n / 6)) * (1 - 0.80 * F.halou(g))[..., None]
        fata = F.incins(s.t_g * (1.02 + 0.62 * np.clip(LM, 0, 1.3)) * (1 - 0.36 * g.jos[..., None])); fata += (0.55 * g.sus**1.3 * (0.5 + np.clip(LM[..., 0], 0, 1.2)))[..., None] * np.array([1.0, 0.62, 0.22], np.float32) + (g.margine * 0.85)[..., None] * np.array([1.0, 0.60, 0.20], np.float32)
        lat = np.array([0.090, 0.022, 0.006], np.float32) * (0.35 + 0.9 * np.clip(LM, 0, 1.4)) * (0.4 + (1 - g.adanc))[..., None]
        am, ac = g.m, g.corp
        if n < 12:  # trântit pe tăietură: vine din față, cu mișcare neclară
            def M(q): k = 1 + 0.55 * math.exp(-q * 0.62) * math.cos(q * 0.42); return np.float64([[k, 0, 505 * (1 - k)], [0, k, 1290 * (1 - k)]])
            N = 14 if n < 3 else 5 if n < 6 else 1; R = np.zeros((H, W, 3), np.float32); Al = np.zeros((H, W), np.float32); src = lat * (ac * (1 - am))[..., None] + fata * am[..., None]
            for i in range(N): m = M(n + (i / N) * 0.55); R += B.deformeaza(src, m) / N; Al += B.deformeaza(ac, m) / N
            o = o * (1 - Al[..., None]) + R
        else: o = B.pune(o, lat, ac); o = B.pune(o, fata, am)
        # câteva limbi prin față, la baza literelor, și scântei
        f2 = B.lin8(B.film("fl85")[(n + 30) % 130]); f2 = cv2.resize(f2, (1400, 2489), interpolation=cv2.INTER_LINEAR)[1689:2489, 160:1240]; q = np.zeros((H, W, 3), np.float32); q[680:1480] = f2; q *= np.array([1.45, 1.05, 0.7], np.float32)
        ma = B.ss(y, 1160, 1320) * (1 - B.ss(y, 1335, 1470)) ** 1.5; o = o + q * (ma * 0.42 * B.cl(n / 8))[..., None]
        sc = cv2.resize(B.lin8(B.film("scantei")[(n * 2 + 10) % 200]), (W, H), interpolation=cv2.INTER_LINEAR); o = o + sc * 1.6 * math.exp(-n / 40)
        return o

    def __call__(s, f):
        if f < FOC0: o = s.crud(f); z = 1.0 + 0.045 * f / 42; cut = [(0, 0.55)]
        elif f < GATIT: o = s.arde(f); q = (f - FOC0) / (GATIT - FOC0); z = 1.03 + 0.05 * q + 0.22 * q**5; cut = [(42, 0.55)]
        else: o = s.gatim(f); z = 1.0 + 0.03 * math.exp(-(f - 60) / 5); cut = [(60, 1.25)]
        dx, dy, r = B.scutura(f, cut); o = B.camera(o, z, dx, dy, r, 540, 1000)
        if 57 <= f < 63: q = [0.15, 0.4, 0.7, 0.7, 0.35, 0.12][f - 57]; o = o * (1 + 0.55 * q) + B.moale(np.clip(o - 0.25, 0, 2), 170, 24) * 1.5 * q * np.array([1.0, 0.74, 0.42], np.float32)
        return B.finisaj(o, f, bloom=0.14)
