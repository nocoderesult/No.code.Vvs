"""Unelte comune pentru copertele de probă ale contului (1080×1920, mijlocul 3:4 = ce se vede în grilă)"""
import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
AISTUDIO = str(pathlib.Path(__file__).resolve().parents[1])
import os, sys, functools
os.environ.setdefault("FONT_ANYBODY", ATELIER + "/008/font/anybody")
sys.path.insert(0, AISTUDIO + "/clipuri/007-o-gatim/film")
import numpy as np, cv2, skia, litere as LT
W, H = 1080, 1920
FOTO = ATELIER + "/cei20/foto/"
CREM = np.array([0.905, 0.862, 0.780], np.float32)
AUR = np.array([0.605, 0.468, 0.254], np.float32)
def lin(im): return (im[..., ::-1].astype(np.float32) / 255) ** 2.2
def ecr(x): return np.clip(np.clip(x, 0, 1) ** (1 / 2.2) * 255 + .5, 0, 255).astype(np.uint8)[..., ::-1]
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, k): k = k[..., None] if np.ndim(k) == 2 and max(np.ndim(a), np.ndim(b)) != 2 else k; return a + (b - a) * k
@functools.lru_cache(64)
def zg(pas, sm=0, w=W, h=H, py=None):
    """zgomot neted, medie 0, abatere 1; pas = mărimea petelor în pixeli"""
    r = np.random.default_rng(sm); py = py or pas; a = r.standard_normal((int(h / py) + 4, int(w / pas) + 4)).astype(np.float32); b = cv2.resize(a, (int(a.shape[1] * pas), int(a.shape[0] * py)), interpolation=cv2.INTER_CUBIC)[int(py):int(py) + h, int(pas):int(pas) + w]; return (b - b.mean()) / b.std()
def fbm(pas, n=5, sm=0, cad=.5, w=W, h=H):
    o = 0; k = 1; s = 0
    for i in range(n):
        p = pas / 2 ** i
        if p < 1.01: break
        o = o + k * zg(p, sm + 17 * i, w, h); s += k * k; k *= cad
    return o / s ** .5
def sdf(m):
    """distanța cu semn până la margine (plus = înăuntru), din mască 0..1"""
    b = (m > .5).astype(np.uint8); return cv2.distanceTransform(b, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - b, cv2.DIST_L2, 5) + (m - .5) * (np.abs(m - .5) < .49)
def bl(a, s): return cv2.GaussianBlur(a, (0, 0), s) if s > 0 else a
def muta(a, dx, dy, bord=cv2.BORDER_REFLECT):
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); return cv2.remap(a, x + dx.astype(np.float32), y + dy.astype(np.float32), cv2.INTER_LINEAR, borderMode=bord)
def cuv(text, w=None, h=None, lat=50, gros=900, sp=0.0):
    """w și h date împreună: literele se strâng/întind pe lățime ca să încapă exact"""
    i = 1.0
    if h is None: h = LT.potriveste(text, w, lat=lat, gros=gros, spatiu=sp)
    elif w is not None: n = LT.cuvant(text, lat=lat, gros=gros, h=h, spatiu=0)[1]; i = (w - sp * h * (len(text) - 1)) / n
    L, x = LT.cuvant(text, lat=lat, gros=gros, h=h, spatiu=sp, intinde=i); return LT.drum(L, 0, h), x, h  # colțul din stânga-sus al majusculelor la (0, 0)
def pune(p, x, y, m=None, w=W, h=H):
    q = skia.Path(p); M = skia.Matrix(); M.setTranslate(x, y)
    if m is not None: M = skia.Matrix.Concat(m, M)
    q.transform(M); return LT.masca(q, w, h)
def trans(p, x, y): q = skia.Path(); M = skia.Matrix(); M.setTranslate(x, y); skia.Path(p).transform(M, q); return q
def rand_sus(im, text, y, h=None, lat=100, w=None, um=.75, x=None):
    """rândul mic, crem, de deasupra cuvântului mare (ca în clipul 007)"""
    p, l, h = cuv(text, w, h, lat=lat, gros=900); m = pune(p, (W - l) / 2 if x is None else x, y); s = bl(m, 22); im = im * (1 - um * np.clip(s * 1.2, 0, 1)[..., None]); return mix(im, CREM, m), h
def sfarsit(im, vin=.55, gr=.012, sm=5):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((x - W / 2) / (W * .82), (y - H * .52) / (H * .66)); im = im * (1 - vin * ss(d, .45, 1.15))[..., None]
    g = np.random.default_rng(sm).standard_normal((H, W, 1)).astype(np.float32); im = np.clip(im, 0, None); return im + g * gr * np.sqrt(im + .0015)
def scrie(im, nume):
    b = ecr(im); cv2.imwrite(nume + ".png", b, [cv2.IMWRITE_PNG_COMPRESSION, 3]); c = b[240:1680]; cv2.imwrite(nume + "_g.jpg", c, [1, 92]); return b
