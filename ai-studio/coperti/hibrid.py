"""hibrid.py [litere]  →  coperta „HIBRIDĂ”: șapte fâșii, șapte meserii; poza e reală, litera e făcută de noi (1080×1440)"""
import os, sys, pathlib
from cbaza import *
K = 2; FW, FH = 1080, 1440; LH, LY, GR, LA, GAP = 440, 404, 400, 70, 6; HF = FOTO + "hibrid/"; NOI = ATELIER + "/cei20/coperti-noi/"; h = FH * K
Yk = np.arange(h, dtype=np.float32)[:, None]
adv = [cuv(c, None, LH, lat=LA, gros=GR)[1] for c in "HIBRIDĂ"]; _s = (FW - 6 * GAP - 7 * 4) / sum(adv); LAT = [int(round(a * _s)) + 4 for a in adv]; LAT[-1] += FW - 6 * GAP - sum(LAT); X0 = [sum(LAT[:i]) + i * GAP for i in range(7)]
def fb(pas, n, sm, w, cad=.5): return fbm(pas * K, n, sm, cad, w, h)
def alb(w, sm): return np.random.default_rng(sm).standard_normal((h, w)).astype(np.float32)
def litera(i, w):
    """conturul literei, centrat pe fâșie; dă și masca"""
    p, a, _ = cuv("HIBRIDĂ"[i], None, LH * K, lat=LA, gros=GR); m = skia.Matrix(); m.setScale(_s, 1); q = skia.Path(); p.transform(m, q); b = q.getBounds(); p = trans(q, w / 2 - (b.left() + b.right()) / 2, LY * K); return p, LT.masca(p, w, h)
def foto(f, s, x, y, X, Y, w, u=0, bord=cv2.BORDER_REFLECT):
    """punctul (x, y) din poză ajunge în (X, Y) pe fâșie; s = scara, u = rotire în grade"""
    P = cv2.imread(f); k = 1.0
    while s * k < .5: P = cv2.pyrDown(P); k *= 2
    s *= k; x /= k; y /= k; c_, s_ = s * np.cos(np.deg2rad(u)), s * np.sin(np.deg2rad(u)); return lin(cv2.warpAffine(P, np.float32([[c_, -s_, X - c_ * x + s_ * y], [s_, c_, Y - s_ * x - c_ * y]]), (w, h), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=bord))
def strat(im): b = im.astype(np.float32) / 255; b[..., :3] = b[..., :3] ** 2.2; return b[..., :3], b[..., 3]
def panza(w): a = np.zeros((h, w, 4), np.uint8); c = skia.Surface(a).getCanvas(); return a, c
V = lambda *a, **k: skia.Paint(AntiAlias=True, Color=skia.Color(*[int(np.clip(q, 0, 255)) for q in a]), **k)

def s_cafea(w):
    p, m0 = litera(0, w); cx, cy = w / 2, (LY + LH / 2 + 4) * K; ex, ey, ea, eb, eu = 1597.3, 2127.6, 1277.0, 1316.7, 98.5; s = 2 * 292 * K / min(ea, eb); F = foto(FOTO + "cafea_mare.jpg", s, ex, ey, cx, cy, w)
    x = np.arange(w, dtype=np.float32)[None]; y = Yk; a = np.deg2rad(eu); u = (x - cx) * np.cos(a) + (y - cy) * np.sin(a); v = -(x - cx) * np.sin(a) + (y - cy) * np.cos(a); rx, ry = ea * s / 2, eb * s / 2; dm = (1 - np.hypot(u / rx, v / ry)) * min(rx, ry) / K
    lum = F.mean(2, keepdims=True); F = np.where(lum < .16, lum * np.float32([.90, .96, 1.10]), lum * np.float32([1.0, .955, .90])) * .86
    al = ss(dm, -1, 1.6); F = mix(F, F * .2 + np.float32([.0170, .0064, .0025]) * (1 + .6 * np.clip(-(y - cy) / (300 * K), -1, 1))[..., None], al)
    def bule(q, n, r0, r1, sm):
        r = np.random.default_rng(sm); im, c = panza(w); ys, xs = np.nonzero(r.random(q.shape) < np.clip(q * n / max(q.sum(), 1), 0, 1))
        for i in r.permutation(len(xs)):
            R = (r0 + (r1 - r0) * r.random() ** 3) * K; X, Y_ = xs[i] + r.random(), ys[i] + r.random(); c.drawCircle(X, Y_, R, V(96, 56, 28, 110)); g = V(196, 142, 92, 150, Style=skia.Paint.kStroke_Style, StrokeWidth=max(.9, R * .2)); c.drawCircle(X, Y_, R, g); R > 1.6 * K and c.drawCircle(X + R * .3, Y_ - R * .4, R * .16, V(226, 190, 150, 150))
        return strat(im)
    gr = np.clip(9 + 4 * fb(110, 2, 3, w), 4, 24); ring = ss(dm, .3, 2.4) * (1 - ss(dm, gr * .5, gr * 1.6)); F = mix(F, np.float32([.200, .082, .026]) * (1 + .18 * fb(8, 3, 8, w))[..., None], ring * .95); C, A = bule(ring, 520, .5, 2.6, 5); F = mix(F, C, A * .7)
    m = muta(m0, K * (1.8 * fb(120, 2, 21, w) + .35 * fb(24, 2, 22, w)), K * (1.8 * fb(120, 2, 23, w) + .35 * fb(24, 2, 24, w))); m = ss(bl(m, 1.9 * K), .36, .64); d = bl(sdf(m), .8 * K) / K; dn = d + .6 * fb(30, 3, 31, w)
    halo = np.exp(-np.clip(-dn, 0, None) / np.clip(6 + 2 * fb(60, 2, 41, w), 3, 12)) * (dn < 1); F = mix(F, np.float32([.120, .046, .015]), np.clip(halo, 0, 1) * .85 * al)
    t = dn + .8 * fb(50, 2, 51, w); col = mix(np.float32([.270, .112, .034]), np.float32([.600, .375, .195]), ss(t, 0, 4)); col = mix(col, np.float32([.905, .815, .670]), ss(t, 2.4, 8)); vart = fb(120, 2, 61, w); val = .5 + .5 * np.sin(vart * 4.2 + Yk / K / 26); col = mix(col, np.float32([.760, .575, .385]), (ss(val, .72, 1.0) * .34 * ss(t, 4, 10))); col = col * (1 + .022 * fb(3.0, 2, 62, w))[..., None]; hh = bl(7 * (1 - np.exp(-np.clip(d, 0, None) / 8)) + .10 * fb(9, 2, 71, w), 1.4 * K); gx, gy = cv2.Sobel(hh, cv2.CV_32F, 1, 0, ksize=3) / 8 * K, cv2.Sobel(hh, cv2.CV_32F, 0, 1, ksize=3) / 8 * K; nz = 1 / np.sqrt(1 + gx * gx + gy * gy); l = np.array([.38, -.66, .75]); l /= np.linalg.norm(l); col = col * (.40 + .60 * np.clip((-gx * l[0] - gy * l[1] + l[2]) * nz, 0, 1.35) / l[2])[..., None]
    F = mix(F, col, ss(dn, -1.4, 1.5) * al); C, A = bule(ss(t, -1, 2) * (1 - ss(t, 4, 8)), 260, .45, 1.6, 9); F = mix(F, C, A * .5 * al); C, A = bule(ss(t, 5, 9), 150, .35, 1.1, 19); return mix(F, C, A * .35 * al)

def s_par(w):
    p, m = litera(1, w); k0 = 4000 / 1400; P0 = lin(cv2.imread(FOTO + "frizer_mare.jpg")); pt = P0[int(128 * k0):int(246 * k0), int(596 * k0):int(716 * k0)]; nis = pt / np.maximum(bl(pt, 26), 1e-4); tl = np.ones((h, w, 3), np.float32); r = np.random.default_rng(12)
    for _ in range(150):
        q = nis[::-1] if r.random() < .5 else nis; q = q[:, ::-1] if r.random() < .5 else q; hh, ww = q.shape[:2]; X, Y_ = int(r.integers(-ww // 2, w - ww // 2)), int(r.integers(-hh // 2, h - hh // 2)); yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); e = ss(np.minimum(np.minimum(xx, ww - 1 - xx), np.minimum(yy, hh - 1 - yy)), 2, 50)[..., None]; a, b, c, d = max(0, X), max(0, Y_), min(w, X + ww), min(h, Y_ + hh); sl = (slice(b - Y_, d - Y_), slice(a - X, c - X)); tl[b:d, a:c] = tl[b:d, a:c] * (1 - e[sl]) + q[sl] * e[sl]
    F = tl * np.median(pt.reshape(-1, 3), 0) * 2.0
    # mașina de tuns: din aceeași poză, întoarsă drept, sub literă
    s, cx, cy = .405, w / 2 + 1 * K, 1052 * K; G = foto(FOTO + "frizer_mare.jpg", s, 503.5 * k0, 506.5 * k0, cx, cy, w, -41); ms = ss(Yk, 880 * K, 896 * K); F = mix(F, G * 2.1, np.repeat(ms, w, 1))
    X, Y_ = np.arange(w, dtype=np.float32)[None] - cx, Yk - cy; z = s * k0; bw, bh, rr = 45.5 * z, 32.5 * z, 9.5 * z; dd = np.hypot(np.maximum(np.abs(X) - (bw - rr), 0), np.maximum(np.abs(Y_) - (bh - rr), 0)) - rr; F = mix(F, np.float32([.0062, .0058, .0056]), ss(-dd, -1, 1.2)); F = mix(F, np.float32([.30, .215, .125]), ss(-dd, -1, 1.2) * (1 - ss(-dd, 3.5, 5.0)))
    im, c = panza(w); f = skia.Font(skia.Typeface.MakeFromFile(NOI + "bodoni.ttf"), 33 * z); c.drawString("S&T", cx - f.measureText("S&T") / 2, cy + 11.4 * z, f, V(255, 255, 255)); F = mix(F, np.float32([.78, .60, .34]), im[..., 3].astype(np.float32) / 255)
    d = sdf(m) / K; rg = np.random.default_rng(4); flux = 1.1 * fb(190, 2, 5, w) + .7 * fb(60, 2, 6, w); PAL = np.float32([[30, 17, 10], [58, 33, 19], [98, 60, 34], [142, 94, 54], [196, 148, 96], [232, 194, 142]]); im, c = panza(w); c.scale(K, K); ys, xs = np.nonzero(d > 1.5); dl = lambda X, Y_: d[int(Y_ * K), int(X * K)] if 0 <= X * K < w and 0 <= Y_ * K < h else -99
    def fir(X, Y_, L, a, gw, col):
        k = rg.normal(0, .55) * L; dx, dy = np.cos(a) * L / 2, np.sin(a) * L / 2; nx, ny = -np.sin(a) * k / 2, np.cos(a) * k / 2; q = skia.Path(); q.moveTo(X - dx, Y_ - dy); q.quadTo(X + nx, Y_ + ny, X + dx, Y_ + dy); st = dict(Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap); u = skia.Path(q); u.offset(1.2, 2.2); c.drawPath(u, V(0, 0, 0, 107, StrokeWidth=gw + 1, **st)); c.drawPath(q, V(*col, 255, StrokeWidth=gw, **st))
        if gw > 1.15 and L > 16: B = lambda t: ((1 - t) ** 2 * (X - dx) + 2 * t * (1 - t) * (X + nx) + t * t * (X + dx), (1 - t) ** 2 * (Y_ - dy) + 2 * t * (1 - t) * (Y_ + ny) + t * t * (Y_ + dy)); g = skia.Path(); g.moveTo(*B(.32)); g.quadTo(*B(.47), *B(.62)); c.drawPath(g, V(*(np.array(col) * 1.55 + 26), 204, StrokeWidth=gw * .5, **st))
    ok = 0; N = 4200
    while ok < N:
        i = rg.integers(len(xs)); X, Y_ = xs[i] / K, ys[i] / K; L = float(np.clip(rg.lognormal(3.02, .40), 8, 46)); q = d[ys[i], xs[i]]; L = min(L, 6.5 + 2.6 * q) if rg.random() < .8 else L; a = flux[ys[i], xs[i]] + rg.normal(0, .75); dx, dy = np.cos(a) * L / 2, np.sin(a) * L / 2; lim = .4 if rg.random() > .012 else -9
        if min(dl(X - dx, Y_ - dy), dl(X + dx, Y_ + dy)) < lim: continue
        fir(X, Y_, L, a, rg.uniform(1.0, 2.0), PAL[min(5, int(rg.choice(6, p=[.03, .09, .21, .29, .25, .13])))] * rg.uniform(.85, 1.15) * (.34 + .80 * (ok / N) ** .9)); ok += 1
    for i in range(110):
        j = rg.integers(len(xs)); X, Y_ = xs[j] / K + rg.normal(0, 18), ys[j] / K + rg.normal(16, 26)
        if dl(X, Y_) <= 0: fir(X, Y_, rg.uniform(5, 18), rg.uniform(0, 3.2), rg.uniform(.9, 1.5), PAL[rg.integers(1, 6)] * rg.uniform(.55, .95))
    C, A = strat(im); F = F * (1 - .8 * np.roll(bl(m, 12 * K), (12 * K, 6 * K), (0, 1)))[..., None]; bomb = 1 - np.exp(-np.clip(d, 0, None) / 14); return mix(F, C * (.80 + .62 * bomb)[..., None] * 1.65, A)

def s_praf(w):
    P = FOTO + "suv_mare.jpg"; k = 3671 / 320; bx, by, S = int(55 * k), int(225 * k), .631578947; z1, z2 = 1.16, .82
    def cad(z, vx, vy, X, Y_):  # coordonatele „v” din masina.py
        return foto(P, S * z * K, vx / S + bx, vy / S + by, X, Y_, w)
    p, m = litera(2, w); T = cad(z1, 765, 455, w / 2, (LY + LH / 2) * K); vy = (Yk / K - (LY + LH / 2)) / z1 + 455; x = np.arange(w, dtype=np.float32)[None]
    lum = T @ np.float32([.30, .55, .15]); ros = ss(np.clip((T[..., 0] - 1.15 * np.maximum(T[..., 1], T[..., 2])) / (T[..., 0] + 1e-3), 0, 1), .12, .55); miez = ss(lum, .35, .9) * ss(vy, 190, 215); T = mix(mix(lum[..., None] * np.float32([.80, .93, 1.16]) * .55, T * np.float32([.62, .16, .10]), ros), np.float32([.95, .42, .24]) * (.4 + .5 * lum)[..., None], miez)
    g = ss(vy, 268, 300) * (1 - ss(vy, 640, 664)); geam = np.repeat(g, w, 1); T = mix(T, np.float32([.0052, .0060, .0074]), geam * .92)
    pete, fin = fb(170, 3, 11, w), fb(20, 4, 12, w, .6); gr = alb(w, 2); gr = .6 * gr + 2.4 * bl(gr, 1); al = np.clip(.93 + .05 * pete + .03 * fin, .2, .985) * np.clip(geam + .55 * ss(vy, 640, 680), 0, 1); praf = np.float32([.345, .300, .240]) * (1 + .035 * pete + .045 * fin + .085 * gr)[..., None]
    r = np.random.default_rng(8); im, c = panza(w); c.scale(K, K)
    for i in range(90): X, Y_ = r.uniform(0, w / K), r.uniform(330, 880); q = 1.2 + 5 * r.random() ** 3; o = skia.Rect.MakeLTRB(X - q, Y_ - q * 1.1, X + q, Y_ + q * 1.1); c.drawOval(o, V(255, 0, 0, r.uniform(50, 140))); c.drawOval(o, V(0, 255, 0, 190, Style=skia.Paint.kStroke_Style, StrokeWidth=max(.8, q * .22)))
    b = im.astype(np.float32) / 255; al = al * (1 - .42 * b[..., 0] * b[..., 3]); praf = praf * (1 + .28 * b[..., 1] * b[..., 3])[..., None]
    m = ss(bl(m, 2.2 * K), .36, .64); m = muta(m, 1.3 * K * fb(80, 3, 41, w), 1.3 * K * fb(80, 3, 42, w)); d = sdf(m) / K + .6 * fb(8, 2, 53, w); inn = ss(d, -.9, 1.4); dung = fb(5, 2, 51, w); urme = np.clip(.012 + .014 * dung + .08 * np.exp(-np.clip(d, 0, None) / 3), 0, .34); cr = np.exp(-((d + 3.2) / 2.6) ** 2) * np.clip(.75 + .5 * fb(13, 3, 54, w), .1, 1.5); al = mix(np.clip(al + .25 * cr * geam, 0, 1), urme, inn); praf = praf * (1 + .36 * cr)[..., None] * (1 - .30 * np.exp(-((d + .5) / 1.3) ** 2))[..., None]
    lm = (.12 + 1.02 * np.exp(-((Yk / K - 610) / 285) ** 2)) * np.exp(-((x - w * .5) / (w * .95)) ** 2); T = mix(T, praf * lm[..., None] * np.float32([1.0, .965, .90]) + np.exp(-((vy - 250) / 60) ** 2)[..., None] * np.float32([.10, .008, .003]), al)
    # stopul, din aceeași poză
    J = cad(z2, 1306, 385, w / 2, 886 * K)[:, ::-1]; lj = J @ np.float32([.30, .55, .15]); rj = ss(np.clip((J[..., 0] - 1.15 * np.maximum(J[..., 1], J[..., 2])) / (J[..., 0] + 1e-3), 0, 1), .10, .45); miez = ss(lj, .30, .85) * np.repeat(1 - ss(np.abs(x - w * .58), w * .40, w * .55), h, 0); J = mix(mix(lj[..., None] * np.float32([.10, .11, .13]), np.stack([J[..., 0], np.minimum(J[..., 1], J[..., 0] * .30), np.minimum(J[..., 2], J[..., 0] * .16)], 2), rj), np.float32([1.0, .56, .34]) * (.55 + .55 * lj)[..., None], miez); return mix(T * (1 - .35 * (1 - ss(vy, 262, 285)))[..., None], J * .80, np.repeat(ss(Yk, 868 * K, 890 * K), w, 1)) * (1 - .75 * np.exp(-((Yk / K - 876) / 9) ** 2))[..., None]

def s_creta(w):
    p, m = litera(3, w); s = .60 * K; D = foto(NOI + "sala_fara.png", s, 538, 1220.5, w / 2, 1096 * K, w); R0 = foto(NOI + "sala_fara.png", .75 * K, 300, 560, w / 2, 560 * K, w); F = mix(R0 * 1.15, D * 1.35, np.repeat(ss(Yk, 840 * K, 880 * K), w, 1)); lum = F.mean(2)
    m = muta(m, 2.2 * K * fb(100, 3, 21, w), 2.2 * K * fb(100, 3, 22, w), cv2.BORDER_CONSTANT); d = sdf(m) / K; fir = alb(w, 3); gros, med, mar = fb(4.2, 2, 23, w), fb(20, 3, 24, w), fb(90, 3, 25, w); mu = d + 1.2 * gros + 1.2 * med + .6 * mar; dens = ss(mu, -1.5, 4.2) * np.clip(.90 + .10 * med + .13 * mar + .07 * gros, .25, 1); halo = np.clip(np.exp(np.clip(d, -200, 0) / 11) * .17 + np.exp(np.clip(d, -400, 0) / 45) * .04, 0, .4) * np.clip(1 + .75 * med + .55 * mar, 0, 2.4) * (1 - ss(d, -2, 3))
    r = np.random.default_rng(9); im, c = panza(w); ys, xs = np.nonzero(m > .5)
    for i in range(620): j = r.integers(len(xs)); sg = (9 if i < 400 else 26) * K; c.drawCircle(xs[j] + r.normal(0, sg), ys[j] + r.normal(3, sg), (.55 + 1.7 * r.random() ** 4) * K, V(255, 255, 255, r.uniform(60, 215)))
    gr = im[..., 3].astype(np.float32) / 255; poros = ss(np.clip(lum / np.maximum(bl(lum, 3.2 * K), 1e-4), .45, 1.7) + .10 * fir, .60, .98); A = np.clip(dens * (.82 + .18 * poros) + halo * (.35 + .65 * poros), 0, .985); hh = bl(np.clip(mu, 0, 11), 2.0 * K) + .38 * bl(gros, .9 * K) + .8 * bl(med, 1.4 * K); gx, gy = cv2.Sobel(hh, cv2.CV_32F, 1, 0, ksize=3) / 8 * K, cv2.Sobel(hh, cv2.CV_32F, 0, 1, ksize=3) / 8 * K; luc = np.clip(.86 - .30 * gy - .26 * gx + .05 * fir, .35, 1.25)
    F = F * (1 - .45 * np.roll(bl((d > 0).astype(np.float32), 4 * K), (6 * K, 3 * K), (0, 1)))[..., None]; praf = np.float32([.83, .82, .79]) * (luc * 1.06)[..., None]; F = mix(F, praf, A); return mix(F, praf, gr * .85)

def s_neon(w):
    p, m = litera(4, w); F = foto(HF + "12998765_mare.jpg", .235 * K, 900, 700, w / 2, 640 * K, w); lum = F.mean(2, keepdims=True); F = mix(lum * np.float32([1, .97, .95]), F, .25); b = p.getBounds(); g = 8.6 * K; L, R, T_, B = b.left() + g * .6, b.right() - g * .6, b.top() + g * .6, b.bottom() - g * .6
    im, c = panza(w); st = dict(Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join); q = skia.Path(); q.addRoundRect(skia.Rect.MakeLTRB(L, T_, R, B), 9 * K, 9 * K); c.drawPath(q, V(255, 255, 255, StrokeWidth=g, **st)); tub = im[..., 3].astype(np.float32) / 255
    im, c = panza(w); c.drawPath(q, V(255, 255, 255, StrokeWidth=g * .42, **st)); mz = im[..., 3].astype(np.float32) / 255
    gl = sum(a * bl(tub, s * K) for a, s in ((.9, 5), (1.3, 16), (1.9, 42), (2.6, 95))); amb = np.float32([1.0, .40, .085]); F = F * (.25 + 26 * gl[..., None] * amb) * (1 - .55 * np.roll(bl(tub, 3 * K), 9 * K, 0))[..., None] + (gl ** 1.2)[..., None] * amb * .055
    # paharul adevărat, sub neon
    G = foto(HF + "35521826_mare.jpg", .175 * K, 1100, 2030, w / 2, 1120 * K, w, 0, cv2.BORDER_CONSTANT); lg = G.mean(2, keepdims=True); G = mix(lg * np.float32([1, .9, .8]) * .55, G, ss(G[..., 0] - G[..., 2], .02, .12)) * 1.25; F = mix(F, G, np.repeat(ss(Yk, 872 * K, 960 * K), w, 1)); F = F * (1 - ss(Yk, 1196 * K, 1250 * K))[..., None]
    F = mix(F, np.float32([1.0, .50, .15]) * (.62 + .10 * fb(60, 2, 3, w))[..., None], bl(m, 1.2 * K) * .80); rec = F * 0 + np.float32([1.0, .60, .24]); F = mix(F, rec, tub * .96); F = mix(F, np.float32([1.0, .93, .74]), np.clip(bl(mz, .8 * K) * 1.1, 0, 1)); im, c = panza(w)  # clemele care țin tubul
    for y in (T_ + 60 * K, B - 60 * K):
        for x in (L, R): c.drawRoundRect(skia.Rect.MakeXYWH(x - g * .78, y - 4 * K, g * 1.56, 8 * K), 2 * K, 2 * K, V(18, 15, 13, 235))
    C, A = strat(im); return mix(F, C, A)

def taie_flori():
    """trandafirii decupați o dată din pozele adevărate"""
    f = pathlib.Path("trandafiri.npz")
    if f.exists(): d = np.load(f); return [d[k] for k in d.files]
    O = []
    for n, x, y, rx, ry in (("12901919", 1060, 920, 440, 470), ("12901920", 330, 1330, 400, 330), ("12901920", 1640, 1090, 480, 400), ("12901920", 1060, 800, 250, 230)):
        a = cv2.imread(HF + n + "_mare.jpg"); q = 1.25; X0_, Y0_, X1_, Y1_ = [int(v) for v in (max(0, x - rx * q), max(0, y - ry * q), min(a.shape[1], x + rx * q), min(a.shape[0], y + ry * q))]; c = a[Y0_:Y1_, X0_:X1_]; k = 420 / max(c.shape[:2]); c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); g = np.full(c.shape[:2], cv2.GC_BGD, np.uint8); C = (int((x - X0_) * k), int((y - Y0_) * k)); cv2.ellipse(g, C, (int(rx * k), int(ry * k)), 0, 0, 360, cv2.GC_PR_FGD, -1); cv2.ellipse(g, C, (int(rx * k * .72), int(ry * k * .72)), 0, 0, 360, cv2.GC_FGD, -1); cv2.grabCut(c, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); s = ((g == 1) | (g == 3)).astype(np.uint8); nn, lb, st, _ = cv2.connectedComponentsWithStats(s); s = (lb == 1 + np.argmax(st[1:, 4])).astype(np.float32); s = ss(bl(s, 2.2), .35, .75); L = lin(c); lm = L.mean(2, keepdims=True); L = mix(lm * np.float32([1.05, .985, .875]), L, .22); L = np.clip(L / np.percentile(lm[s > .9], 96), 0, 1.1) ** 1.18; O.append(np.dstack([L, s]))
    np.savez_compressed(f, *O); return O
def s_flori(w):
    p, m = litera(5, w); F = foto(HF + "9638442_mare.jpg", .125 * K, 1270, 2700, w / 2, 1096 * K, w, 0, cv2.BORDER_CONSTANT); F = F * np.float32([1.10, 1.0, .92]) * 1.7; F = mix(F * .12, F, np.repeat(ss(Yk, 846 * K, 884 * K), w, 1)); F = F * (1 - ss(Yk, 1150 * K, 1206 * K))[..., None]; d = sdf(m) / K; r = np.random.default_rng(6); O = taie_flori(); pus = []
    def lipeste(F, o, X, Y_, D, u, lum):
        s = D * K / max(o.shape[:2]); n = int(D * K * 1.5) | 1; c_, s_ = s * np.cos(u), s * np.sin(u); a, b = o.shape[1] / 2, o.shape[0] / 2; q = o
        while s < .5: q = cv2.pyrDown(q); s *= 2; c_ *= 2; s_ *= 2; a /= 2; b /= 2
        q = cv2.warpAffine(q, np.float32([[c_, -s_, n / 2 - c_ * a + s_ * b], [s_, c_, n / 2 - s_ * a - c_ * b]]), (n, n), flags=cv2.INTER_AREA); x0, y0 = int(X * K - n / 2), int(Y_ * K - n / 2); a, b, c, e = max(0, x0), max(0, y0), min(w, x0 + n), min(h, y0 + n)
        if a >= c or b >= e: return F
        q = q[b - y0:e - y0, a - x0:c - x0]; al = q[..., 3:]; um = bl(np.pad(q[..., 3], 24), 5 * K)[24:-24, 24:-24]; um = np.roll(um, (3 * K, 2 * K), (0, 1)); F[b:e, a:c] = F[b:e, a:c] * (1 - .62 * um[..., None]) * (1 - al) + q[..., :3] * lum * al; return F
    ys, xs = np.nonzero(d > 0); n = 0
    for D, dmin, sp, N in ((36, 4, .50, 60), (56, 13, .60, 44), (44, 10, .62, 60), (26, 4, .56, 130)):
        for _ in range(9000):
            if n >= N: break
            i = r.integers(len(xs)); X, Y_ = xs[i] / K, ys[i] / K; q = d[ys[i], xs[i]]; Dm = D * r.uniform(.88, 1.14)
            if q < dmin or q > dmin + 12: continue
            if any((X - a) ** 2 + (Y_ - b) ** 2 < (sp * (Dm + c) / 2 * 1.05) ** 2 for a, b, c, t in pus if t == D or D < 56 and t == 56): continue
            pus.append((X, Y_, Dm, D)); n += 1; F = lipeste(F, O[int(r.choice(4, p=[.42, .2, .22, .16]))], X, Y_, Dm, r.uniform(0, 6.28), np.float32([1.05, .985, .885]) * r.uniform(.84, 1.06) * (.70 if D == 36 else 1))
        n = 0
    return F

def sdf_fin(m, z=4):
    """distanța până la margine, măsurată la z ori mărimea: fără mărgele pe muchiile oblice"""
    ys = np.nonzero(m.max(1) > 0)[0]; a, b = max(0, ys[0] - 60), min(m.shape[0], ys[-1] + 60); q = cv2.resize(m[a:b], None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); o = np.full(m.shape, -60., np.float32); o[a:b] = cv2.resize(bl(sdf(q), z * .8), (m.shape[1], b - a), interpolation=cv2.INTER_AREA) / z; return o
def aur(m, w, r0=11, sm=0):
    """metal S&T: teșitura literei oglindește un studio cu două lumini"""
    d = bl(sdf_fin(m), .7 * K) / K; t = np.clip(d / r0, 0, 1); hh = r0 * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)); hh = bl(hh, 1.0 * K) * K; gx, gy = cv2.Sobel(hh, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(hh, cv2.CV_32F, 0, 1, ksize=3) / 8; gx = gx + .0035 * fb(150, 2, 91 + sm, w); gy = gy + .0035 * fb(150, 2, 92 + sm, w); nz = 1 / np.sqrt(1 + gx * gx + gy * gy); nx, ny = -gx * nz, -gy * nz; rx, ry = 2 * nz * nx, 2 * nz * ny; v = -ry + .22 * rx + .30 * np.sin((Yk / K - LY) / LH * 3.3 - .35) + .10 * np.sin(Yk / K / 41 + np.arange(w, dtype=np.float32)[None] / K / 70)
    env = .10 + .95 * np.exp(-((v - .62) / .24) ** 2) + .42 * ss(v, -.12, .22) * (1 - ss(v, .22, .52)) + .30 * np.exp(-((v + .72) / .20) ** 2) + .55 * np.exp(-((rx + .85) / .16) ** 2); c0, c1, c2 = np.float32([.105, .058, .020]), np.float32([.610, .420, .190]), np.float32([1.0, .915, .720]); C = mix(c0, c1, ss(env, .05, .52)); C = mix(C, c2, ss(env, .55, 1.15)); return C * (.55 + .6 * np.clip(env, 0, 1.2))[..., None], ss(d, -.6, .6)
def s_aur(w):
    p, m = litera(6, w); x = np.arange(w, dtype=np.float32)[None]; F = np.zeros((h, w, 3), np.float32) + np.float32([.0060, .0066, .0078]) * (.6 + 2.2 * np.exp(-((Yk / K - 640) / 330) ** 2) * np.exp(-((x - w / 2) / (w * .8)) ** 2))[..., None]; C, A = aur(m, w); F = F * (1 - .7 * np.roll(bl(m, 10 * K), (10 * K, 5 * K), (0, 1)))[..., None]; F = mix(F, C, A)
    f = skia.Font(skia.Typeface.MakeFromFile(NOI + "bodoni.ttf"), 100); f.setSize(100 * (w - 44 * K) / f.measureText("S&T")); im, c = panza(w); tw = f.measureText("S&T"); c.drawString("S&T", w / 2 - tw / 2, 1088 * K, f, V(255, 255, 255)); a = im[..., 3].astype(np.float32) / 255; q = np.clip((1088 - Yk / K) / 52, 0, 1); return mix(F, mix(np.float32([.42, .27, .10]), np.float32([.92, .80, .58]), np.repeat(q, w, 1)), a)

FAS = [s_cafea, s_par, s_praf, s_creta, s_neon, s_flori, s_aur]
def fasie(i):
    F = np.clip(FAS[i](LAT[i] * K), 0, 4); return cv2.resize(F.astype(np.float32), (LAT[i], FH), interpolation=cv2.INTER_AREA)
def coperta():
    im = np.zeros((FH, FW, 3), np.float32); y = np.arange(FH, dtype=np.float32)[:, None, None]
    for i in range(7): a = np.load(f"f/{i}.npy"); im[:, X0[i]:X0[i] + a.shape[1]] = a
    im[:, X0[0]:X0[0] + LAT[0]] *= .50 + .50 * np.exp(-((y - 624) / 330) ** 4); im = im * (.05 + .95 * ss(y, 232, 372)) * (1 - ss(y, 1118, 1222))
    def rand(im, text, cy, lh=None, w=None, lat=100, gros=900, col=CREM, x=None):
        p, l, q = cuv(text, w, lh, lat=lat, gros=gros); a = pune(p, (FW - l) / 2 if x is None else x, cy, None, FW, FH); return mix(im * (1 - .6 * np.clip(bl(a, 16) * 1.2, 0, 1))[..., None], np.float32(col), a), q
    im, q = rand(im, "AGENȚIE DE MARKETING", 168, w=880); im, _ = rand(im, "FILMĂM CE AI.", 1276, lh=37, gros=800); im, _ = rand(im, "CREĂM CE LIPSEȘTE.", 1343, lh=37, gros=800, col=np.float32([.74, .57, .32])); print("titlu", q)
    g = np.random.default_rng(5).standard_normal((FH, FW, 1)).astype(np.float32); im = im + g * .006 * np.sqrt(np.clip(im, 0, None) + .0015); cv2.imwrite("1.png", ecr(im)); cv2.imwrite("1.jpg", ecr(im), [1, 94])
if __name__ == "__main__" and sys.argv[1:] == ["coperta"]: coperta()
elif __name__ == "__main__":
    pathlib.Path("f").mkdir(exist_ok=True)
    for i in ([int(q) for q in sys.argv[1].split(",")] if len(sys.argv) > 1 else range(7)): np.save(f"f/{i}.npy", fasie(i)); print(i, LAT[i], flush=True)
