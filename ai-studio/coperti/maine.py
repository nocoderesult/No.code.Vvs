import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
from cbaza import *
C = cv2.imread("brut/clopot.png"); Mk = np.load("brut/clopot_m.npy"); hc, wc = C.shape[:2]; X, Y = np.meshgrid(np.arange(wc, dtype=np.float32), np.arange(hc, dtype=np.float32)); L = lin(C)
# metalul (clopot + farfurie), separat de mână și mânecă
arc = 981 + 157 * np.sqrt(np.clip(1 - ((X - 1030) / 640) ** 2, 0, 1)); met = ss(arc - Y, -3, 3) * (np.abs(X - 1030) < 645)
# chipul oglindit în metal dispare: acolo pun reflexia din stânga, întoarsă
og = L[:, np.clip(2 * 1030 - np.arange(wc), 0, wc - 1)]; f = ss(X, 1195, 1255) * (1 - ss(X, 1478, 1530)) * ss(Y, 600, 660) * (1 - ss(Y, 1052, 1066)); L = mix(L, og, f * met)
g = L @ np.float32([.30, .55, .15]); g = g / np.percentile(g[met > .9], 98.5); om = np.clip(g, 0, 1.25) ** 2.15 * (.62 + .38 * ss(Y, 480, 980)); otel = om[..., None] * mix(np.float32([.80, .92, 1.08]), np.float32([1.05, .97, .84]), ss(g, .45, 1.0)) * 1.02 + .010
S0 = L @ np.float32([.30, .55, .15]); aur_ = np.clip((L[..., 0] - L[..., 2] * 1.25) / .10, 0, 1) * ss(Y, 1800, 1830)
rest = mix(S0[..., None], L, .86) * np.float32([1.02, .93, .86]) * (.60 - .25 * ss(Y, 1150, 1700) * (1 - aur_))[..., None] * mix(np.float32([1, 1, 1]), np.float32([1.9, 1.5, 1.0]), aur_); um = np.exp(-np.clip(Y - arc, 0, 900) / 95) * (Y > arc); rest = rest * (1 - .62 * um)[..., None]
F0 = mix(rest, otel, met)
# S&T gravat pe clopot
tf = skia.Typeface.MakeFromFile("bodoni.ttf"); im = np.zeros((hc, wc, 4), np.uint8); c = skia.Surface(im).getCanvas(); ft = skia.Font(tf, 215); tw = ft.measureText("S&T"); c.drawString("S&T", 1030 - tw / 2, 838, ft, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True)); a = im[..., 3].astype(np.float32) / 255; a = bl(a, .8); lm = np.clip(np.roll(a, (3, 3), (0, 1)) - a, 0, 1); lu = np.clip(np.roll(a, (-3, -3), (0, 1)) - a, 0, 1)
F0 = F0 * (1 - .86 * a)[..., None] + (a * .055)[..., None] * np.float32([1.0, .74, .38]); F0 = F0 * (1 - .4 * lu)[..., None] + (lm * .42)[..., None] * np.float32([1.0, .95, .85])
# așezarea în cadru
k = .628; tx, ty = 540 - 1030 * k, 792 - 338 * k; M = np.float32([[k, 0, tx], [0, k, ty]]); w = lambda q, b=cv2.BORDER_REPLICATE: cv2.warpAffine(q, M, (W, H), flags=cv2.INTER_AREA, borderMode=b); Mk = np.clip(Mk, 0, 1); Mk[:, -3:] = Mk[:, -6:-5]; ma = np.clip((bl(w(Mk), .7) - .30) / .62, 0, 1); ma[: int(ty) + 2] = 0; P = w(F0); er = cv2.erode(ma, np.ones((5, 5))); P = P * (.30 + .70 * bl(er, 1.5))[..., None]
y, x = np.mgrid[0:H, 0:W].astype(np.float32); bal = np.exp(-(((x - 540) / 470) ** 2 + ((y - 900) / 520) ** 2)); bg = np.float32([.0042, .0052, .0072]) + bal[..., None] * np.float32([.016, .021, .028]) * (1 + .10 * fbm(320, 4, 3, .6))[..., None]
F = bg
# cuvântul din abur
A = np.load(ATELIER + "/008/lucru/fum62.npy", mmap_mode="r"); print("abur", A.shape, A.dtype)
p, lw, lh = cuv("MÂINE?", w=930, h=262, lat=70, gros=560, sp=.07); m = pune(p, 540 - lw / 2, 452); n1, n2, n3 = fbm(170, 4, 5, .55), fbm(150, 4, 6, .55), fbm(46, 4, 7, .6); baza = muta(m, 3.0 * n3, 3.0 * fbm(46, 4, 8, .6), cv2.BORDER_CONSTANT); ab = np.zeros((H, W), np.float32); tot = 0
for i in range(26):  # fuioarele care urcă din litere
    t = i / 25; q = muta(bl(m, 1.2 + 15 * t ** 1.3), (10 + 95 * t) * t * n1 + 26 * t * n3, 150 * t + 34 * t * n2, cv2.BORDER_CONSTANT); ab = np.maximum(ab, q * (.66 * (1 - t) ** 2.0 + .05 * (1 - t))) if i > 1 else ab
tex = .50 + .56 * ss(.62 * n3 + .5 * n1 + .35 * fbm(15, 3, 9), -2.6, 1.0); dens = 1 - (1 - np.clip(bl(baza, 3.4) ** 1.25 * tex * .95, 0, .97)) * (1 - np.clip(bl(ab, 3.0) * (.10 + 1.25 * ss(n3, -1.9, 1.9)), 0, .9))
cul = np.float32([.80, .815, .84]) * (.80 + .16 * n2 + .22 * np.clip((y - 440) / 280, 0, 1))[..., None]; F = mix(F, cul, dens)
P = P * (1 - .72 * ss(x + .45 * (y - 1500), 800, 1010) * ss(y, 1380, 1480))[..., None]; F = mix(F, P, ma)
F, hs = rand_sus(F, "CE GĂTIM", 294, lat=100, w=560, um=.3)
F = sfarsit(F, vin=.42, gr=.006); scrie(F, "maine"); print("gata", lw, lh, hs)
