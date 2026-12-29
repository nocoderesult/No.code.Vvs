from cbaza import *
P0 = cv2.imread(FOTO + "frizer_mare.jpg"); k0 = 4000 / 1400; X0, Y0, LAT = 214, -118, 540  # fereastra din poză (în coordonate de 1400 px lățime)
z = 1080 / LAT; M = np.array([[z / k0, 0, -X0 * z], [0, z / k0, -Y0 * z]], np.float32)
P = lin(P0); F = cv2.warpAffine(P, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT); G = F.mean(2)
def T(x, y): return ((x - X0) * z, (y - Y0) * z)
# pieptenele și pămătuful ies din cadru: umplu cu pielea neagră din aceeași poză
r = np.zeros((H, W), np.uint8); cv2.fillPoly(r, [np.array([T(*q) for q in ((-60, 700), (-60, -80), (395, -80), (400, 5), (500, 110), (500, 150), (225, 470), (120, 640))], np.int32)], 255); cv2.fillPoly(r, [np.array([T(*q) for q in ((715, 200), (760, 90), (900, -80), (1000, -80), (1000, 420), (760, 330))], np.int32)], 255); cv2.rectangle(r, (0, 0), (W, int(-Y0 * z) + 6), 255, -1); cv2.fillPoly(r, [np.array([T(*q) for q in ((540, -80), (800, -80), (800, 60), (660, 112), (560, 70))], np.int32)], 255)
rm = bl(r.astype(np.float32) / 255, 9)
x0, y0 = map(int, T(596, 128)); x1, y1 = map(int, T(716, 246)); pt = F[y0:y1, x0:x1]; nis = pt / np.maximum(bl(pt, 26), 1e-4); n = nis.shape
# granulația pielii, întinsă prin oglindire, pe o lumină lină
tl = np.ones((H, W, 3), np.float32); rp = np.random.default_rng(12); ph, pw = n[0], n[1]
for i_ in range(420):  # petice mici, întoarse la întâmplare, ca să nu se vadă modelul
    q_ = nis; q_ = q_[::-1] if rp.random() < .5 else q_; q_ = q_[:, ::-1] if rp.random() < .5 else q_; q_ = np.rot90(q_) if rp.random() < .5 else q_; h_, w_ = q_.shape[:2]; X_, Y_ = int(rp.integers(-w_ // 2, W - w_ // 2)), int(rp.integers(-h_ // 2, H - h_ // 2)); yy_, xx_ = np.mgrid[0:h_, 0:w_].astype(np.float32); e_ = np.minimum(np.minimum(xx_, w_ - 1 - xx_), np.minimum(yy_, h_ - 1 - yy_)); k_ = ss(e_, 2, 34)[..., None]; u0, v0 = max(0, X_), max(0, Y_); u1, v1 = min(W, X_ + w_), min(H, Y_ + h_); sl_ = (slice(v0 - Y_, v1 - Y_), slice(u0 - X_, u1 - X_)); tl[v0:v1, u0:u1] = tl[v0:v1, u0:u1] * (1 - k_[sl_]) + q_[sl_] * k_[sl_]
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
lum = np.median(pt.reshape(-1, 3), 0) * (1.0 + .55 * np.exp(-(((x - 620) / 520) ** 2 + ((y - 520) / 420) ** 2)))[..., None]; F = mix(F, tl * lum, rm); F = F * 1.75
# plăcuța mașinii: S&T în loc de marca ei
cx, cy = T(503.5, 506.5); UG = 41.0; u = np.deg2rad(UG); c, s = np.cos(u), np.sin(u); X = (x - cx) * c + (y - cy) * s; Y = -(x - cx) * s + (y - cy) * c; bw, bh = 45.5 * z, 32.5 * z; q = np.maximum(np.abs(X) / bw, np.abs(Y) / bh); rr = 9.5 * z; dd = np.hypot(np.maximum(np.abs(X) - (bw - rr), 0), np.maximum(np.abs(Y) - (bh - rr), 0)) - rr; pl = ss(-dd, -1, 1.2); mg = ss(-dd, -1, 1.2) * (1 - ss(-dd, 5.0, 7.0)); neg = np.array([.0062, .0058, .0056], np.float32) * (1 + .7 * np.clip(-Y / bh, -1, 1))[..., None]; F = mix(F, neg, pl); F = mix(F, np.array([.30, .215, .125], np.float32) * (1 + .5 * np.clip(-Y / bh, -1, 1))[..., None], mg)
tf = skia.Typeface.MakeFromFile("bodoni.ttf"); im = np.zeros((H, W, 4), np.uint8); cv = skia.Surface(im).getCanvas(); f = skia.Font(tf, 33 * z); tw = f.measureText("S&T"); cv.translate(cx, cy); cv.rotate(UG); cv.drawString("S&T", -tw / 2, 11.4 * z, f, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True)); mm = im[..., 3].astype(np.float32) / 255; F = mix(F, np.array([.78, .60, .34], np.float32) * (1 + .25 * np.clip(-Y / bh, -1, 1))[..., None], mm)
# literele din păr
p, lw, lh = cuv("NETUNSĂ", w=970, h=352, lat=50, gros=280, sp=.066); TX, TY = (W - lw) / 2, 486; m = pune(p, TX, TY); d0 = sdf(m); nn, lb, stt, _ = cv2.connectedComponentsWithStats((m > .5).astype(np.uint8)); ordi = [i for i in sorted(range(1, nn), key=lambda i: stt[i, 0]) if stt[i, 3] > 120]; g_ = np.zeros((H, W), np.float32); plus = dict(zip(ordi, (0, 3.0, 3.2, 1.2, 0, 3.2, 3.0))); dl_ = cv2.distanceTransformWithLabels(1 - (m > .5).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_CCOMP)[1]; et = {dl_[tuple(np.argwhere(lb == i)[0])]: plus.get(i, 2.4) for i in range(1, nn)}; g_ = np.vectorize(lambda q: et.get(q, 0.))(dl_).astype(np.float32); d = d0 + bl(g_, 1.5); m = np.clip(d + .5, 0, 1); print("litere", lw, lh, len(ordi))
rg = np.random.default_rng(4); flux = 1.1 * fbm(190, 2, 5) + .7 * fbm(60, 2, 6)
PAL = np.array([[30, 17, 10], [58, 33, 19], [98, 60, 34], [142, 94, 54], [196, 148, 96], [232, 194, 142]], np.float32)
S2 = 2; im = np.zeros((H * S2, W * S2, 4), np.uint8); cv = skia.Surface(im).getCanvas(); cv.scale(S2, S2)
cv.drawPath(skia.Path(p).makeTransform(skia.Matrix.Translate(TX, TY)) if hasattr(p, "makeTransform") else p, skia.Paint(Color=skia.Color(24, 14, 9, 0), AntiAlias=True))
def fir(X, Y, L, a, w, col, al=255, umb=True):
    k = rg.normal(0, .55) * L; dx, dy = np.cos(a) * L / 2, np.sin(a) * L / 2; nx, ny = -np.sin(a) * k / 2, np.cos(a) * k / 2; q = skia.Path(); q.moveTo(X - dx, Y - dy); q.quadTo(X + nx, Y + ny, X + dx, Y + dy)
    if umb: h = skia.Path(q); h.offset(1.2, 2.2); cv.drawPath(h, skia.Paint(Color=skia.Color(0, 0, 0, int(al * .42)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w + 1.0, StrokeCap=skia.Paint.kRound_Cap))
    cv.drawPath(q, skia.Paint(Color=skia.Color(*[int(min(255, v)) for v in col], al), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap))
    if w > 1.15 and L > 16:  # luciul de pe mijlocul firului
        g = skia.Path(); t0, t1 = .32, .62; B = lambda t: ((1 - t) ** 2 * (X - dx) + 2 * t * (1 - t) * (X + nx) + t * t * (X + dx), (1 - t) ** 2 * (Y - dy) + 2 * t * (1 - t) * (Y + ny) + t * t * (Y + dy)); g.moveTo(*B(t0)); g.quadTo(*B((t0 + t1) / 2), *B(t1)); cv.drawPath(g, skia.Paint(Color=skia.Color(*[int(min(255, v * 1.55 + 26)) for v in col], int(al * .8)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w * .5, StrokeCap=skia.Paint.kRound_Cap))
ys, xs = np.nonzero(d > 1.5); N = 18000; ok = 0
def dl(X, Y): X, Y = int(X), int(Y); return d[Y, X] if 0 <= X < W and 0 <= Y < H else -99
while ok < N:
    i = rg.integers(len(xs)); X, Y = xs[i] + rg.random(), ys[i] + rg.random(); L = float(np.clip(rg.lognormal(3.02, .40), 8, 46)); dm = d[int(Y) % H, int(X) % W]; L = min(L, 6.5 + 2.6 * dm) if rg.random() < .8 else L; a = flux[int(Y), int(X)] + rg.normal(0, .75); dx, dy = np.cos(a) * L / 2, np.sin(a) * L / 2; lim = .4 if rg.random() > .02 else -12
    if min(dl(X - dx, Y - dy), dl(X + dx, Y + dy)) < lim: continue
    t = ok / N; adanc = .34 + .80 * t ** .9; c0 = PAL[min(5, int(rg.choice(6, p=[.03, .09, .21, .29, .25, .13])))] * rg.uniform(.85, 1.15); fir(X, Y, L, a, rg.uniform(1.0, 2.0), c0 * adanc); ok += 1
# fire căzute pe lângă litere și lângă cuțit
bx, by = T(646, 338)
for i in range(470):
    if i < 290: j = rg.integers(len(xs)); X, Y = xs[j] + rg.normal(0, 26), ys[j] + rg.normal(14, 30)
    else: X, Y = bx + rg.normal(0, 95), by + rg.normal(-10, 70)
    if dl(X, Y) > 0: continue
    fir(X, Y, rg.uniform(6, 24), rg.uniform(0, 3.2), rg.uniform(.9, 1.6), PAL[rg.integers(1, 6)] * rg.uniform(.55, .95))
b = im.astype(np.float32) / 255; b[..., :3] = b[..., :3] ** 2.2 * b[..., 3:]; b = cv2.resize(b, (W, H), interpolation=cv2.INTER_AREA); A = b[..., 3]; C = b[..., :3] / np.maximum(A[..., None], 1e-4)
um = np.roll(bl(m, 15), (16, 8), (0, 1)); F = F * (1 - .8 * um)[..., None]
bomb = 1 - np.exp(-np.clip(d, 0, None) / 16); C = C * (.80 + .62 * bomb)[..., None] * (1.12 - .24 * np.clip((y - TY) / lh, 0, 1))[..., None] * 1.5
F = mix(F, C, A)
F, hs = rand_sus(F, "RECLAMA TA E", 296, lat=100, w=800)
F = sfarsit(F, vin=.45, gr=.007); scrie(F, "frizer"); print("gata", hs)
