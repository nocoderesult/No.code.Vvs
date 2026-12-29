"""sala_fara.py → sala_fara.png: discul de la sală, fără scrisul lui (pentru litera R din „HIBRIDĂ”)"""
from cbaza import *
F8 = cv2.imread("disc_cadru.png"); F = lin(F8); CX, CY, RX, RY = 538.0, 1220.5, 341.0, 356.5; y, x = np.mgrid[0:H, 0:W].astype(np.float32)
# scrisul de pe disc dispare: inelul se reface din porțiunile curate, în coordonate polare
NT, NR = 2880, 420; th = (np.arange(NT) / NT * 2 * np.pi).astype(np.float32); ro = np.linspace(0, 1.04, NR).astype(np.float32); mx = (CX + ro[None] * RX * np.cos(th)[:, None]).astype(np.float32); my = (CY + ro[None] * RY * np.sin(th)[:, None]).astype(np.float32); Pm = cv2.remap(F, mx, my, cv2.INTER_LINEAR)
g = lambda a: int(round((a % 360) / 360 * NT)); zone = [(-86, -18), (-157, -119), (97, 163), (22, 62)]; lf = np.stack([cv2.GaussianBlur(np.vstack([Pm[..., c]] * 3), (1, 0), sigmaX=.01, sigmaY=34)[NT:2 * NT] if False else Pm[..., c] for c in range(3)], 2)
Q = Pm.copy(); src = Pm[g(166):g(202)]; n = len(src); sl = src.mean(0, keepdims=True); tex = src - cv2.GaussianBlur(src, (0, 0), 16); og = np.concatenate([tex, tex[::-1]])
for a, b in zone:
    i0, i1 = g(a), g(b); i1 = i1 if i1 > i0 else i1 + NT; m0 = Pm[[(i0 - q) % NT for q in range(2, 26)]].mean(0); m1 = Pm[[(i1 + q) % NT for q in range(2, 26)]].mean(0); L = i1 - i0; t = np.linspace(0, 1, L)[:, None, None]; baza = m0[None] * (1 - t) + m1[None] * t; rr = (np.arange(L) + 77 * (i0 % 9)) % len(og); nou = baza + og[rr]; k = np.minimum(np.minimum(np.arange(L), np.arange(L)[::-1]) / 14, 1)[:, None, None]; idx = np.arange(i0, i1) % NT; Q[idx] = Pm[idx] * (1 - k) + nou * k
dx, dy = (x - CX) / RX, (y - CY) / RY; rh = np.hypot(dx, dy); tt = np.mod(np.arctan2(dy, dx), 2 * np.pi); inel = ss(rh, .485, .505) * (1 - ss(rh, .790, .806)); Q2 = np.vstack([Q, Q[:4]]); Fi = cv2.remap(Q2, (rh / 1.04 * (NR - 1)).astype(np.float32), (tt / (2 * np.pi) * NT).astype(np.float32), cv2.INTER_LINEAR); F = mix(F, Fi, inel)
# lumina: un spot rece-cald de sus, marginile cad în noapte
lum = F.mean(2); F = mix(lum[..., None] * np.float32([.96, 1.0, 1.07]), F, .35); disc = 1 - ss(rh, .985, 1.01); bal = np.exp(-(((x - 520) / 560) ** 2 + ((y - 720) / 640) ** 2)); F = np.clip(F, 0, None) ** 1.22 * 1.55; F = F * (.16 + 1.25 * bal)[..., None]; F = F * (1 + .55 * disc)[..., None]
# S&T auriu + 0 KG, tipărite pe disc (ușor roase)
def tip(txt, font, h_, cy, col, roade, sp=0):
    f = skia.Font(skia.Typeface.MakeFromFile(font), 100); b = skia.Rect(); f.measureText(txt, skia.TextEncoding.kUTF8, b); k = h_ / b.height(); f.setSize(100 * k); w_ = f.measureText(txt, skia.TextEncoding.kUTF8, b); im = np.zeros((H, W, 4), np.uint8); c = skia.Surface(im).getCanvas(); c.drawString(txt, CX - b.width() / 2 - b.left(), cy + h_ / 2 - b.bottom(), f, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True)); a = im[..., 3].astype(np.float32) / 255; uz = ss(fbm(5, 3, roade) + .7 * fbm(40, 3, roade + 1), -2.0, -1.0); return a * (.72 + .28 * uz) * (.55 + .45 * uz), col
rel = np.clip(lum / np.maximum(bl(lum, 6), 1e-4), .6, 1.5); Lz = (.42 + .75 * bal)
a, c = tip("S&T", "bodoni.ttf", 66, CY - 222 - 6, np.float32([.80, .60, .31]), 71); F = mix(F, c * (Lz * rel ** .6)[..., None] * 1.05, a)
p, lw0, lh0 = cuv("0 KG", h=52, lat=100, gros=800, sp=.04); m0 = pune(p, CX - lw0 / 2, CY + 222 + 8 - 26); uz = ss(fbm(5, 3, 81) + .7 * fbm(40, 3, 82), -2.0, -1.0); F = mix(F, np.float32([.60, .57, .50]) * (Lz * rel ** .6)[..., None], m0 * (.5 + .5 * uz))

scrie(F,"sala_fara")
