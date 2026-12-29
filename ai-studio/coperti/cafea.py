import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
from cbaza import *
P = lin(cv2.imread(FOTO + "cafea_mare.jpg")); ex, ey, ea, eb, eu = 1597.3, 2127.6, 1277.0, 1316.7, 98.5
s = 800 / min(ea, eb); CX, CY = 540, 1080; M = np.array([[s, 0, CX - s * ex], [0, s, CY - s * ey]], np.float32); F = cv2.warpAffine(P, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
rx, ry = ea * s / 2, eb * s / 2; y, x = np.mgrid[0:H, 0:W].astype(np.float32); a = np.deg2rad(eu); u = (x - CX) * np.cos(a) + (y - CY) * np.sin(a); v = -(x - CX) * np.sin(a) + (y - CY) * np.cos(a); R = np.hypot(u / rx, v / ry); dm = (1 - R) * min(rx, ry)
lum = F.mean(2, keepdims=True); F = np.where(lum < .16, lum * np.array([.90, .96, 1.10], np.float32), lum * np.array([1.0, .955, .90], np.float32)) * .95
cafea = np.array([.0150, .0056, .0022], np.float32) * (1 + .75 * np.clip(-(y - CY) / 400, -1, 1))[..., None]; al = ss(dm, -1.5, 2.5); F = mix(F, F * .2 + cafea, al)
# lumina ferestrei, foarte moale, pe cafea (sus-dreapta)
ref = np.exp(-(((x - 700) / 210) ** 2 + ((y - 790) / 60) ** 2)); F = F + (ref * al * .010)[..., None] * np.array([1, .9, .8], np.float32)
def bule(m, n, r0, r1, sm, vis=1.0):
    r = np.random.default_rng(sm); im = np.zeros((H * 2, W * 2, 4), np.uint8); c = skia.Surface(im).getCanvas(); c.scale(2, 2); ys, xs = np.nonzero(r.random(m.shape) < np.clip(m * n / max(m.sum(), 1), 0, 1))
    for i in r.permutation(len(xs)):
        q = r0 + (r1 - r0) * r.random() ** 3; X, Y = xs[i] + r.random(), ys[i] + r.random(); c.drawCircle(X, Y, q, skia.Paint(Color=skia.Color(96, 56, 28, 110), AntiAlias=True)); c.drawCircle(X, Y, q, skia.Paint(Color=skia.Color(196, 142, 92, 150), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(.45, q * .2))); q > 1.6 and c.drawCircle(X + q * .3, Y - q * .4, q * .16, skia.Paint(Color=skia.Color(226, 190, 150, 150), AntiAlias=True))
    b = im.astype(np.float32) / 255; b[..., :3] = b[..., :3] ** 2.2 * b[..., 3:]; b = cv2.resize(b, (W, H), interpolation=cv2.INTER_AREA); A = b[..., 3]; return b[..., :3] / np.maximum(A[..., None], 1e-4), A * vis
# inelul de cremă
gr = np.clip(11 + 5 * fbm(150, 2, 3), 4, 30); ring = ss(dm, .3, 3) * (1 - ss(dm, gr * .5, gr * 1.6)); F = mix(F, np.array([.200, .082, .026], np.float32) * (1 + .18 * fbm(10, 3, 8))[..., None], ring * .95); C, A = bule(ring, 2600, .5, 3.0, 5); F = mix(F, C, A * .7)
# literele din spumă
p, lw, lh = cuv("DOARME", w=690, h=306, lat=50, gros=480, sp=.05); m0 = pune(p, CX - lw / 2, CY - lh / 2); w1 = 2.4 * fbm(170, 2, 21); w2 = 2.4 * fbm(170, 2, 23); m0 = muta(m0, w1 + .35 * fbm(30, 2, 22), w2 + .35 * fbm(30, 2, 24)); m0 = ss(bl(m0, 2.2), .36, .64); d = bl(sdf(m0), .8) - 1.2
dn = d + .7 * fbm(34, 3, 31); print("litere", lw, lh)
halo = np.exp(-np.clip(-dn, 0, None) / np.clip(7 + 2.5 * fbm(70, 2, 41), 3, 14)) * (dn < 1); F = mix(F, np.array([.120, .046, .015], np.float32), np.clip(halo, 0, 1) * .85 * al)
cov = ss(dn, -1.6, 1.8); mar = np.array([.270, .112, .034], np.float32); bej = np.array([.600, .375, .195], np.float32); alb = np.array([.905, .815, .670], np.float32); t = dn + 1.0 * fbm(60, 2, 51); col = mix(mar, bej, ss(t, 0, 5)); col = mix(col, alb, ss(t, 3, 12)); marb = fbm(90, 3, 61, .5); col = col * (1 + .03 * marb)[..., None]
hh = 8 * (1 - np.exp(-np.clip(d, 0, None) / 10)) + .10 * fbm(11, 2, 71); hh = bl(hh, 1.6); gx = cv2.Sobel(hh, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(hh, cv2.CV_32F, 0, 1, ksize=3) / 8; nz = 1 / np.sqrt(1 + gx * gx + gy * gy); l = np.array([.38, -.66, .75]); l /= np.linalg.norm(l); nd = (-gx * l[0] - gy * l[1] + l[2]) * nz; col = col * (.40 + .60 * np.clip(nd, 0, 1.35) / l[2])[..., None]
hv = np.array([.26, -.46, 1.5]); hv /= np.linalg.norm(hv); sp = np.clip((-gx * hv[0] - gy * hv[1] + hv[2]) * nz, 0, 1) ** 120; col = col + (.09 * sp * ss(t, 2, 8))[..., None]
F = mix(F, col, cov * al); mb = ss(t, -1, 2) * (1 - ss(t, 5, 10)); C, A = bule(mb, 700, .45, 1.6, 9); F = mix(F, C, A * .4 * al); C, A = bule(np.clip(halo * (dn < -2), 0, 1) ** 1.2, 420, .4, 1.7, 13); F = mix(F, C * .6, A * .45 * al)
# S&T auriu pe farfurie, sub ceașcă, pe curbura ei
import skia as sk
tf = sk.Typeface.MakeFromFile(ATELIER + "/cei20/coperti-noi/bodoni.ttf") if os.path.exists("bodoni.ttf") else None
if tf:
    im = np.zeros((H, W, 4), np.uint8); c = sk.Surface(im).getCanvas(); f = sk.Font(tf, 74); tw = f.measureText("S&T"); c.drawString("S&T", CX - tw / 2, 1652, f, sk.Paint(Color=sk.ColorWHITE, AntiAlias=True)); mm = bl(im[..., 3].astype(np.float32) / 255, .5); F = mix(F, np.array([.42, .27, .10], np.float32) * (.55 + .75 * F.mean(2, keepdims=True)), mm * .95)
F, hs = rand_sus(F, "RECLAMA TA", 312, lat=100, w=700)
F = sfarsit(F, vin=.5, gr=.008); scrie(F, "cafea"); print("gata", hs)
