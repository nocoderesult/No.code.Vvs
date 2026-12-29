"""inchis.py → caruselul „3 lucruri care îți alungă clienții” (5 imagini, 1080×1440)
Semnul de pe ușă e o poză adevărată; vopseaua veche o ștergem, iar cuvintele le scriem noi pe același lemn."""
import os, sys
from cbaza import *
FH = 1440; NOI = ATELIER + "/cei20/coperti-noi/"; AURIU = [.74, .57, .32]
P0 = lin(cv2.imread(FOTO + "hibrid/1793031_mare.jpg")); ox, oy = 275, 433; Q = np.float32([(107, 393), (1180, 487), (1195, 843), (102, 795)]) + np.float32([ox, oy])  # fața semnului
ax, ay, ah, aw = ox + 30, oy + 330, 590, 1240; A0 = P0[ay:ay + ah, ax:ax + aw].copy(); PW, PH = 1075, 382
T = cv2.getPerspectiveTransform(np.float32([(0, 0), (PW, 0), (PW, PH), (0, PH)]), Q - np.float32([ax, ay])); fata = np.zeros((ah, aw), np.uint8); cv2.fillPoly(fata, [np.int32(Q - [ax, ay])], 255, cv2.LINE_AA); fata = bl(fata.astype(np.float32) / 255, 1)
# literele vechi: mai întunecate decât panoul din jurul lor
lum = A0.mean(2); er = cv2.erode((fata > .9).astype(np.uint8), np.ones((9, 9))); jur = cv2.morphologyEx(cv2.GaussianBlur(lum, (0, 0), 3), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (121, 121))); vechi = ((lum < jur * .60) & (er > 0)).astype(np.uint8); nn, lb, st, _ = cv2.connectedComponentsWithStats(vechi); vechi = np.isin(lb, [i for i in range(1, nn) if st[i, 4] > 1800 and st[i, 3] > 90]).astype(np.uint8)
gura = np.zeros((ah, aw), np.uint8)
for x, y in ((372, 432), (962, 486)): cv2.circle(gura, (x + ox - ax, y + oy - ay), 52, 1, -1)  # găurile de care atârnă rămân
vechi = vechi * (1 - gura); mare = cv2.dilate(vechi, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))); cur = ((er > 0) & (mare == 0) & (gura == 0)).astype(np.float32)
def camp(m, s): return bl(A0 * m[..., None], s) / np.maximum(bl(m, s), 1e-4)[..., None]
neted = camp(cur, 26); neted = np.where((bl(cur, 26) > .02)[..., None], neted, camp(cur, 70)); CERN = camp(cv2.erode(vechi, np.ones((7, 7))).astype(np.float32), 70)
fib = zg(3.2, 5, aw, ah, 1.3) * .5 + zg(60, 6, aw, ah, 2.2) * .8 + zg(9, 7, aw, ah) * .3; GOL = mix(A0, neted * (1 + .035 * fib)[..., None], bl(mare.astype(np.float32), 4) * fata)
def vopsea(randuri, sm=21):
    """randuri: (text, lățime, înălțime, y, lat, gros) pe panoul drept, apoi puse în perspectivă, cu margini de pensulă"""
    m = np.zeros((PH, PW), np.float32)
    for text, w, h, y0, lat, gros in randuri: p, lw, _ = cuv(text, w, h, lat=lat, gros=gros, sp=.075); m = np.maximum(m, pune(p, (PW - lw) / 2, y0, None, PW, PH))
    m = muta(m, 1.5 * fbm(46, 3, sm, w=PW, h=PH), 1.5 * fbm(46, 3, sm + 1, w=PW, h=PH), cv2.BORDER_CONSTANT)
    im = np.zeros((PH, PW, 4), np.uint8); c = skia.Surface(im).getCanvas(); f = skia.Font(skia.Typeface.MakeFromFile(NOI + "bodoni.ttf"), 34); c.drawString("S&T", PW - 20 - f.measureText("S&T"), PH - 11, f, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True)); semn = cv2.warpPerspective(im[..., 3].astype(np.float32) / 255, T, (aw, ah), flags=cv2.INTER_AREA)  # cine a scris semnul îl semnează în colț
    d = sdf(cv2.warpPerspective(m, T, (aw, ah), flags=cv2.INTER_AREA)) + .9 * zg(5, 31, aw, ah) + .8 * zg(16, 32, aw, ah); c = ss(d, -1.1, 1.1) * np.clip(1 - .55 * ss(zg(70, 41, aw, ah, 2.4) + .6 * zg(7, 42, aw, ah), 2.5, 3.3), 0, 1); return np.maximum(c, .85 * semn) * fata
s = 940 / 1130; M = np.float32([[s, 0, 540 - s * (ox + 642)], [0, s, 770 - s * (oy + 625)]]); qe = (np.float32([(78, 362), (1198, 468), (1219, 876), (68, 832)]) + np.float32([ox, oy])) @ M[:, :2].T + M[:, 2]; SM = np.zeros((FH, W), np.uint8); cv2.fillPoly(SM, [np.int32(qe)], 255, cv2.LINE_AA); SM = bl(SM.astype(np.float32) / 255, 1.6)
yy, xx = np.mgrid[0:FH, 0:W].astype(np.float32)
def rand(im, text, cy, lh=None, w=None, col=CREM, gros=900): p, l, q = cuv(text, w, lh, lat=100, gros=gros); a = pune(p, (W - l) / 2, cy, None, W, FH); return mix(im * (1 - .6 * np.clip(bl(a, 18) * 1.2, 0, 1))[..., None], np.float32(col), a)
def imagine(nr, sus, randuri, jos1, jos2, cald=0., lhs=58.5, lj=(44, 44)):
    P = P0.copy(); P[ay:ay + ah, ax:ax + aw] = mix(GOL, CERN * (1 + .05 * fib)[..., None], vopsea(randuri, 21 + 2 * nr)); F = cv2.warpAffine(P, M, (W, FH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); L = F.mean(2, keepdims=True)
    B = mix(L * np.float32([1.02, .98, .92]), F, .45) * .34; S = mix(L * np.float32([1.10, 1.0, .84]), F * np.float32([1.12, .97, .88]), .22) * 1.62
    if cald:  # lumina din magazin e aprinsă
        lum2 = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 800) / 430) ** 2)); B = mix(B, L * np.float32([2.1, 1.18, .46]) * 1.25 + lum2[..., None] * np.float32([.115, .058, .018]), cald); S = mix(S, S * np.float32([1.12, 1.0, .80]) * 1.06, cald)
    B = B * (1 - .55 * ss(np.hypot((xx - 540) / 700, (yy - 700) / 620), .35, 1.1))[..., None]; S = S * (.86 + .22 * np.exp(-(((xx - 500) / 420) ** 2 + ((yy - 700) / 190) ** 2)))[..., None]; F = mix(B, S, SM); F = F * (.10 + .90 * ss(yy, 150, 380))[..., None] * (1 - ss(yy, 1010, 1190))[..., None]
    F = rand(F, sus, 168, lh=lhs); F = rand(F, jos1, 1212, lh=lj[0]); F = rand(F, jos2, 1296, lh=lj[1], col=AURIU); g = np.random.default_rng(5).standard_normal((FH, W, 1)).astype(np.float32); F = F + g * .005 * np.sqrt(np.clip(F, 0, None) + .0015); cv2.imwrite(f"inchis/{nr}.png", ecr(F)); cv2.imwrite(f"inchis/{nr}.jpg", ecr(F), [1, 94])
os.makedirs("inchis", exist_ok=True)
D = [("CONTUL TĂU PARE", [("ÎNCHIS", 905, 214, 118, 72, 640)], "3 LUCRURI CARE", "ÎȚI ALUNGĂ CLIENȚII", 0, 58.5, (44, 44)),
     ("1. ULTIMA POSTARE E", [("DIN VARĂ", 905, 214, 118, 60, 640)], "O POSTARE PE SĂPTĂMÂNĂ.", "ARATĂ CE FACI AZI.", 0, 50, (39, 34)),
     ("2. RECENZIA PROASTĂ E", [("FĂRĂ RĂSPUNS", 930, 196, 128, 50, 620)], "RĂSPUNDE SCURT ȘI CALM.", "LA TOATE RECENZIILE.", 0, 50, (39, 34)),
     ("3. CÂT COSTĂ?", [("NU SPUNEM", 905, 214, 118, 58, 640)], "SCRIE DE LA CÂT PORNEȘTI.", "OMUL VREA SĂ ȘTIE DINAINTE.", 0, 50, (39, 34)),
     ("REPARĂ-LE ȘI PARE", [("DESCHIS", 905, 214, 118, 66, 640)], "SCRIE-NE NUMELE FIRMEI.", "ÎȚI SPUNEM GRATIS CE SĂ REPARI.", 1, 58.5, (39, 34))]
if __name__ == "__main__":
    for k in ([int(v) for v in sys.argv[1].split(",")] if len(sys.argv) > 1 else range(1, 6)):
        a, r, b, c, z, h, lj = D[k - 1]; imagine(k, a, r, b, c, float(z), h, lj); print(k, "lățimi", [round(cuv(t, None, q, lat=100, gros=900)[1]) for t, q in ((a, h), (b, lj[0]), (c, lj[1]))])
