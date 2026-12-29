"""cumam.py cadre K N | cadru F  →  „Cum am gătit-o”: linia aurie trece peste fiecare scenă; în stânga filmarea, în dreapta reclama"""
import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
AISTUDIO = str(pathlib.Path(__file__).resolve().parents[3])
import sys, math, cv2, numpy as np, skia, pathlib, functools
sys.path.insert(0, AISTUDIO + "/coperti")
from cbaza import cuv, trans, ss
A = pathlib.Path(ATELIER + "/cei20/cumam"); C7 = pathlib.Path(ATELIER + "/008/cadre"); W, H = 1080, 1920
SC = [("titlu", 255, 45), ("foc", 60, 60), ("taie", 120, 60), ("culoare", 180, 60), ("sos", 240, 60), ("final", 540, 80)]; N = sum(s[2] for s in SC)
# mișcările liniei: (pleacă, ajunge, de unde, unde); ajunge pe bătaie
M = {"titlu": [(35, 44, 540, -80)], "foc": [(6, 15, 1160, 540), (25, 32, 540, -80)], "taie": [(9, 15, 1160, 540), (24, 30, 540, -80)], "culoare": [(14, 21, 1160, 540), (29, 36, 540, -80)], "sos": [(7, 15, 1160, 540), (25, 32, 540, -80)]}
def loc(n, t):
    if n == "final": return -80.0
    x = 540.0 if n == "titlu" else 1160.0
    if n == "titlu" and t < 35: return 540 + 9 * math.sin(t / 45 * 2 * math.pi)
    for a, b, x0, x1 in M[n]:
        if t >= b: x = x1 + (x1 - x0) * .035 * math.exp(-(t - b) / 2.2) * math.cos((t - b) * .9) if 0 < x1 < W else x1
        elif t > a: u = (t - a) / (b - a); u = u * u * (3 - 2 * u) if x1 > 0 else u ** 1.6; x = x0 + (x1 - x0) * u
    return x
def scena(i):
    for n, f0, l in SC:
        if i < l: return n, f0 + i, i
        i -= l
@functools.lru_cache(8)
def gata(n, f):
    p = A / f"gata0/{f:04d}.jpg" if n == "titlu" else A / f"gata/{f:04d}.jpg"; return cv2.imread(str(p if p.exists() else C7 / f"{f:04d}.jpg")).astype(np.float32)
@functools.lru_cache(1)
def semne():
    """mânerul și cele două etichete, desenate o dată"""
    def nou(w, h): a = np.zeros((h, w, 4), np.uint8); return a, skia.Surface(a).getCanvas()
    aur, crem, neg = skia.Color(225, 192, 132), skia.Color(242, 237, 226), skia.Color(9, 12, 17)
    a, c = nou(120, 120); P = lambda **k: skia.Paint(AntiAlias=True, **k); c.drawCircle(60, 60, 46, P(Color=neg)); c.drawCircle(60, 60, 44, P(Color=aur, Style=skia.Paint.kStroke_Style, StrokeWidth=5))
    for s in (-1, 1): p = skia.Path(); p.moveTo(60 + s * 12, 46); p.lineTo(60 + s * 26, 60); p.lineTo(60 + s * 12, 74); c.drawPath(p, P(Color=aur, Style=skia.Paint.kStroke_Style, StrokeWidth=6, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
    E = []
    for t, k in (("FILMAREA", crem), ("RECLAMA", aur)):
        p, l, h = cuv(t, None, 38, lat=100, gros=800); w = int(l + 64); b, c = nou(w, 92); c.drawRoundRect(skia.Rect.MakeWH(w, 92), 46, 46, P(Color=skia.Color(5, 6, 8, 214))); c.drawPath(trans(p, 32, 27), P(Color=k)); E.append(b)
    return a, E[0], E[1]
@functools.lru_cache(1)
def titlu():
    a = np.zeros((H, W, 4), np.uint8); c = skia.Surface(a).getCanvas(); y = 470
    for t in ("CUM AM", "GĂTIT-O"): p, l, h = cuv(t, 404, None, lat=58, gros=900); c.drawPath(trans(p, 72, y), skia.Paint(Color=skia.Color(242, 237, 226), AntiAlias=True)); y += h + 74
    k = a[..., 3].astype(np.float32) / 255; return k, cv2.GaussianBlur(k, (0, 0), 24)
def pe(im, s, x, y, k=1.0):
    """lipește un semn cu centrul în x, y (și între pixeli)"""
    h, w = s.shape[:2]; x0, y0 = x - w / 2, y - h / 2; X, Y = int(math.floor(x0)), int(math.floor(y0)); q = cv2.warpAffine(s, np.float32([[1, 0, x0 - X], [0, 1, y0 - Y]]), (w + 1, h + 1)).astype(np.float32) / 255
    a, b, c, d = max(0, Y), min(H, Y + h + 1), max(0, X), min(W, X + w + 1)
    if a >= b or c >= d: return
    q = q[a - Y:b - Y, c - X:d - X]; al = q[..., 3:] * k; im[a:b, c:d] = im[a:b, c:d] * (1 - al) + q[..., 2::-1] * 255 * al
XX = np.arange(W, dtype=np.float32) + .5
def cadru(i):
    n, f, t = scena(i); L = [loc(n, t + d) for d in np.linspace(-.3, .3, 13)]; x = loc(n, t)
    if min(L) >= W + 60: o = cv2.imread(str(A / f"brut/{f:04d}.jpg")).astype(np.float32)
    elif max(L) <= -60: o = gata(n, f).copy()
    else:
        r = cv2.imread(str(A / f"brut/{f:04d}.jpg")).astype(np.float32); g = gata(n, f); m = np.mean([np.clip(XX - l + .5, 0, 1) for l in L], 0)[None, :, None]; o = r * (1 - m) + g * m
        v0 = loc(n, t + .5) - loc(n, t - .5); iute = min(1.0, abs(v0) / 45)
        um = np.mean([np.exp(-((XX - l) / 20) ** 2) for l in L], 0)[None, :, None]; o *= 1 - .38 * (1 - .85 * iute) * um
        if iute > .05: d = (XX - x) * (1 if v0 < 0 else -1); lum = np.where(d > 0, np.exp(-d / (26 + 1.15 * abs(v0))), np.exp(d / 16)); o = o + np.float32([92, 158, 214]) * (.62 * iute * lum)[None, :, None] * (1 - o / 330)
        b = np.mean([np.clip(3.6 - np.abs(XX - l), 0, 1) for l in L], 0)[None, :, None]; o = o * (1 - b) + np.float32([132, 192, 225]) * b
    if n == "titlu": k, um = titlu(); s = 1 + .05 * math.exp(-t / 2.5); T = np.float32([[s, 0, 274 * (1 - s)], [0, s, 610 * (1 - s)]]); k, um = [cv2.warpAffine(q, T, (W, H)) * np.clip((x - XX) / 6, 0, 1)[None] for q in (k, um)]; o *= 1 - .5 * np.clip(um * 1.3, 0, 1)[..., None]; o = o * (1 - k[..., None]) + np.float32([226, 237, 242]) * k[..., None]
    if n != "final" and -60 < x < W + 60:
        man, e1, e2 = semne(); y = 1022 if n == "titlu" else 1545; v = abs(loc(n, t + .5) - loc(n, t - .5));
        k = float(np.clip(1 - (abs(x - 540) - 40) / 90, 0, 1))
        if k > 0 and v < 60: pe(o, e1, x - 66 - e1.shape[1] / 2, 1545, k); pe(o, e2, x + 66 + e2.shape[1] / 2, 1545, k)
        if v > 6: w = int(v * .6) | 1; z = cv2.copyMakeBorder(man, 0, 0, w, w, cv2.BORDER_CONSTANT).astype(np.float32); z[..., :3] *= z[..., 3:] / 255; z = cv2.blur(z, (w, 1)); z[..., :3] /= np.maximum(z[..., 3:] / 255, 1e-3); man = np.clip(z, 0, 255).astype(np.uint8)
        pe(o, man, x, y)
    return np.clip(o + .5, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    if sys.argv[1] == "cadre":
        (A / "cadre").mkdir(exist_ok=True)
        for i in ([i for i in range(N) if abs(loc(scena(i)[0], scena(i)[2] + .5) - loc(scena(i)[0], scena(i)[2] - .5)) > 2] if len(sys.argv) > 4 else range(N))[int(sys.argv[2])::int(sys.argv[3])]: cv2.imwrite(str(A / f"cadre/{i:04d}.jpg"), cadru(i), [1, 96])
        print("gata", N)
    else:
        R = [cv2.resize(cadru(int(i)), (270, 480), interpolation=cv2.INTER_AREA) for i in sys.argv[2:]]; c = 7; R += [np.zeros_like(R[0])] * (-len(R) % c); cv2.imwrite(str(A / "vezi.jpg"), np.vstack([np.hstack(R[k:k + c]) for k in range(0, len(R), c)]), [1, 88])
