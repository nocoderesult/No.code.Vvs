from cbaza import *
P = cv2.imread(FOTO + "suv_mare.jpg"); k = P.shape[1] / 320; X0, Y0, S = int(55 * k), int(225 * k), .631578947  # coordonatele „v” = cele măsurate pe planșă
z = .765; CX, TOP = 540, 338; tx = CX - 766 * z  # cadru = z·v + (tx, TOP)
M = np.array([[S * z, 0, tx - X0 * S * z], [0, S * z, TOP - Y0 * S * z]], np.float32); F8 = cv2.warpAffine(P, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
v = lambda x, y: (x * z + tx, y * z + TOP)
# mărcile mașinii dispar
g = np.zeros((H, W), np.uint8)
for a, b, c, d in ((688, 520, 890, 646), (300, 898, 524, 940), (395, 340, 500, 474), (815, 420, 925, 474), (1040, 410, 1105, 470), (560, 776, 985, 800)): p, q = v(a, b), v(c, d); cv2.rectangle(g, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), 255, -1)
F8 = cv2.inpaint(F8, g, 5, cv2.INPAINT_TELEA); F8 = cv2.fastNlMeansDenoisingColored(F8, None, 6, 9, 5, 15); F = lin(F8); y, x = np.mgrid[0:H, 0:W].astype(np.float32); vx, vy = (x - tx) / z, (y - TOP) / z
# violetul din spate → oțel rece; roșul rămâne
lum = F @ np.float32([.30, .55, .15]); ros = np.clip((F[..., 0] - 1.15 * np.maximum(F[..., 1], F[..., 2])) / (F[..., 0] + 1e-3), 0, 1); ros = ss(ros, .12, .55)
def pol(q, s=2.0): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array([v(*p) for p in q], np.int32)], 255, cv2.LINE_AA); return bl(m.astype(np.float32) / 255, s)
st = pol([(290, 415), (222, 408), (150, 590), (175, 870), (250, 870), (262, 690), (300, 640)], 5); dr = pol([(1236, 398), (1310, 385), (1385, 520), (1355, 860), (1282, 860), (1262, 690), (1232, 640)], 5); lp = pol([(628, 205), (892, 205), (892, 312), (628, 312)], 4); far = np.clip(st + dr + lp, 0, 1); F = mix(F, np.stack([F[..., 0], np.minimum(F[..., 1], F[..., 0] * .80), np.minimum(F[..., 2], F[..., 0] * .58)], 2), far); ros = np.maximum(ros, far); F = mix(lum[..., None] * np.float32([.80, .93, 1.16]), F * np.float32([1.0, .78, .55]), ros)
def pol(q, s=2.0): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array([v(*p) for p in q], np.int32)], 255, cv2.LINE_AA); return bl(m.astype(np.float32) / 255, s)
corp = pol([(300, 222), (400, 205), (600, 196), (765, 192), (930, 194), (1130, 204), (1215, 216), (1245, 262), (1300, 392), (1240, 408), (1250, 640), (1275, 680), (1290, 850), (1345, 850), (1365, 590), (1405, 660), (1440, 900), (1440, 1075), (1270, 1078), (290, 1090), (120, 1075), (100, 900), (115, 700), (165, 590), (185, 850), (240, 862), (250, 690), (282, 640), (290, 425), (222, 418), (262, 300)], 2.2)
geam = pol([(300, 330), (330, 262), (640, 262), (660, 312), (870, 312), (890, 262), (1205, 262), (1232, 330), (1222, 560), (1172, 602), (980, 646), (765, 660), (560, 648), (358, 612), (302, 560)], 10); lampa = pol([(634, 216), (886, 216), (886, 256), (852, 310), (674, 310), (634, 256)], 3); nr = pol([(520, 676), (1014, 676), (1022, 760), (985, 822), (552, 822), (510, 760)], 8)
sus = np.clip(1 - (vy - 640) / 430, .0, 1) ** 1.25  # praful se strânge pe geam și pe hayon, mai puțin jos
# praful
praf = np.float32([.345, .300, .240]); pete = fbm(200, 3, 11, .5); fin = fbm(24, 4, 12, .6); gr1 = np.random.default_rng(2).standard_normal((H, W)).astype(np.float32); gr1 = .6 * gr1 + 2.4 * bl(gr1, 1)
alfa = np.clip(.62 + .30 * geam + .05 * pete + .035 * fin, .2, .975) * corp * (1 - lampa) * (1 - .93 * nr) * np.clip(.10 + .90 * sus + .10 * pete * (sus > .02), 0, 1)
rel = np.clip(lum / np.maximum(bl(lum, 14), 1e-4), .5, 1.9); cp = praf * ((1 + .035 * pete + .045 * fin + .085 * gr1) * rel ** .35)[..., None]
r = np.random.default_rng(8); im = np.zeros((H, W, 4), np.uint8); c = skia.Surface(im).getCanvas()  # stropi de ploaie uscați
for i in range(520):
    X, Y = r.uniform(130, 950), r.uniform(500, 1150); q = 1.4 + 6.5 * r.random() ** 3; o = skia.Rect.MakeLTRB(X - q, Y - q * 1.1, X + q, Y + q * 1.1); c.drawOval(o, skia.Paint(Color=skia.Color(255, 0, 0, int(r.uniform(50, 140))), AntiAlias=True)); c.drawOval(o, skia.Paint(Color=skia.Color(0, 255, 0, 190), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(.8, q * .22)))
    if q > 4.6: c.drawLine(X, Y, X + r.normal(0, 2), Y + r.uniform(20, 90), skia.Paint(Color=skia.Color(255, 0, 0, 46), AntiAlias=True, StrokeWidth=q * .8, StrokeCap=skia.Paint.kRound_Cap))
b = im.astype(np.float32) / 255; alfa = alfa * (1 - .42 * b[..., 0] * b[..., 3]); cp = cp * (1 + .28 * b[..., 1] * b[..., 3])[..., None]
# cuvântul șters cu degetul pe geam
lw, lh = 716, 236; pt, _, _ = cuv("MURDARĂ", w=lw, h=lh, lat=66, gros=440, sp=.070); m = pune(pt, CX - lw / 2, 592); m = ss(bl(m, 2.6), .36, .64); bend = 13 * (1 - ((x - CX) / 400) ** 2); m = muta(m, 1.6 * fbm(90, 3, 41), 1.6 * fbm(90, 3, 42) - bend); d = sdf(m) + .7 * fbm(9, 2, 53); dung = fbm(5, 2, 51) * .5 + zg(4, 52, W, H, 70)
inn = ss(d, -1.0, 1.6); urme = np.clip(.010 + .016 * dung + .09 * np.exp(-np.clip(d, 0, None) / 3.2), .0, .36); cr = np.exp(-((d + 3.6) / 2.9) ** 2) * np.clip(.75 + .5 * fbm(14, 3, 54), .1, 1.5); alfa = mix(np.clip(alfa + .25 * cr * geam, 0, 1), urme, inn); cp = cp * (1 + .36 * cr)[..., None] * (1 - .30 * np.exp(-((d + .5) / 1.4) ** 2))[..., None]
# lumina: una moale din față-sus, plus roșul stopurilor și al lămpii de sus
def pata(a, b, s): p = v(a, b); return np.exp(-(((x - p[0]) ** 2 + (y - p[1]) ** 2) / (2 * s * s)))
lum1 = .10 + 1.0 * np.exp(-(((x - CX) / 400) ** 2 + ((y - 690) / 225) ** 2)); lr = 1.1 * pata(262, 580, 78) + 1.1 * pata(1262, 580, 78) + .75 * pata(222, 760, 70) + .75 * pata(1318, 760, 70) + .62 * pata(760, 262, 74); lm = lum1[..., None] * np.float32([1.0, .965, .90]) + lr[..., None] * np.float32([1.25, .16, .06]) + (.22 * pata(765, 690, 150))[..., None]
geamc = F * .80 + np.float32([.0022, .0026, .0034]); refl = np.clip(np.sin((x * .9 + y * .35) / 210 + 1.2), 0, 1) ** 6 * .020; geamc = geamc + (refl * inn)[..., None] * np.float32([.8, .93, 1.15])
I = mix(geamc, cp * lm, np.clip(alfa, 0, 1))
# numărul: plăcuța neagră cu S&T auriu
A = np.array(v(552, 688)); B = np.array(v(980, 688)); C_ = np.array(v(980, 778)); D_ = np.array(v(552, 778)); pw, ph = 1040, 214; T = cv2.getPerspectiveTransform(np.float32([(0, 0), (pw, 0), (pw, ph), (0, ph)]), np.float32([A, B, C_, D_])); im = np.zeros((ph, pw, 4), np.uint8); c = skia.Surface(im).getCanvas(); R = skia.Rect.MakeXYWH(4, 4, pw - 8, ph - 8); c.drawRoundRect(R, 26, 26, skia.Paint(Color=skia.Color(17, 18, 21), AntiAlias=True)); c.drawRoundRect(skia.Rect.MakeXYWH(14, 14, pw - 28, ph - 28), 18, 18, skia.Paint(Color=skia.Color(196, 164, 106), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7)); tf = skia.Typeface.MakeFromFile("bodoni.ttf"); f = skia.Font(tf, 196); tw = f.measureText("S&T"); c.drawString("S&T", pw / 2 - tw / 2, 172, f, skia.Paint(Color=skia.Color(240, 212, 150), AntiAlias=True))
q = cv2.warpPerspective(im.astype(np.float32) / 255, T, (W, H), flags=cv2.INTER_AREA); pa = ss(q[..., 3], .3, .8); pc = q[..., :3] ** 2.2; pl = (.75 + .75 * np.exp(-((vy - 690) / 40) ** 2)); I = mix(I, pc * pl[..., None] * 1.25 + .0015, pa)
fund = 1 - np.clip(corp + pol([(290, 425), (165, 590), (185, 862), (245, 862), (300, 640)], 3) + pol([(1240, 408), (1370, 520), (1345, 850), (1290, 850), (1235, 640)], 3), 0, 1); I = I * (1 - fund * (.30 + .40 * ss(-vy, -900, -250)))[..., None]
I, hs = rand_sus(I, "RECLAMA TA E", 300, lat=100, w=800, um=.88)
I = sfarsit(I, vin=.45, gr=.006); scrie(I, "masina"); print("gata", hs)
