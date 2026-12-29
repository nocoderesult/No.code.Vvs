from cbaza import *
# stânga = filmarea brută, dreapta = clipul gata; același cadru, aceeași încadrare
R, G = cv2.imread("brut/sos_288.png").astype(np.float32), cv2.imread("brut/gs_288.png").astype(np.float32)
# rândul mic din clip dispare: fondul negru se întinde peste el
y0, y1, x0, x1 = 214, 418, 300, 800; a, b = cv2.GaussianBlur(G[y0 - 10:y0 - 1, x0:x1].mean(0, keepdims=True), (0, 0), 30), cv2.GaussianBlur(G[y1 + 1:y1 + 3, x0:x1].mean(0, keepdims=True), (0, 0), 30); b = np.minimum(b, a * 1.15); t = np.linspace(0, 1, y1 - y0)[:, None, None]; r = np.random.default_rng(1); G[y0:y1, x0:x1] = a * (1 - t) + b * t + r.standard_normal((y1 - y0, x1 - x0, 1)) * 1.6
y, x = np.mgrid[0:H, 0:W].astype(np.float32); SX = 540; k = ss(x, SX - .8, SX + .8)
F = mix(lin(np.clip(R, 0, 255)) * .92, lin(np.clip(G, 0, 255)), k)
lm = np.exp(-((x - SX) / 16) ** 2) * (x < SX + 40); F = F * (1 - .35 * lm)[..., None]
im = np.zeros((H, W, 4), np.uint8); c = skia.Surface(im).getCanvas(); aur = skia.Color(225, 192, 132)
c.drawRect(skia.Rect.MakeLTRB(SX - 3, 432, SX + 3, H), skia.Paint(Color=aur, AntiAlias=True)); cy = 1022; c.drawCircle(SX, cy, 47, skia.Paint(Color=skia.Color(9, 12, 17), AntiAlias=True)); c.drawCircle(SX, cy, 45, skia.Paint(Color=aur, AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5))
for s in (-1, 1):
    p = skia.Path(); p.moveTo(SX + s * 12, cy - 14); p.lineTo(SX + s * 26, cy); p.lineTo(SX + s * 12, cy + 14); c.drawPath(p, skia.Paint(Color=aur, AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
b = im.astype(np.float32) / 255; F = F * (1 - .45 * bl(b[..., 3], 12))[..., None]; F = mix(F, b[..., :3] ** 2.2, b[..., 3])
F, h = rand_sus(F, "CUM AM", 470, lat=58, w=404, um=.35, x=72); F, h2 = rand_sus(F, "GĂTIT-O", 470 + h + 74, lat=58, w=404, um=.35, x=72); h = (h, h2)
scrie(sfarsit(F, vin=.30, gr=.004), "cum"); print(h)
