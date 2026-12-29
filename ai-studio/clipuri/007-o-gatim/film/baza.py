"""Unelte comune: mărimi, culoare, mișcare, litere în cadru, finisaj.

Totul se calculează în lumină liniară (RGB, float32) și fiecare cadru depinde doar de numărul lui,
deci se poate randa în bucăți, pe mai multe nuclee, cu același rezultat.
"""
import functools, math, os
import cv2, numpy as np, skia
import litere as L

W, H, FPS, BAT = 1080, 1920, 30, 15  # 120 de bătăi pe minut = 15 cadre pe bătaie
LUCRU = os.environ.get("LUCRU", "lucru")
cv2.setNumThreads(1)

CREM = np.array([0.905, 0.862, 0.780], np.float32)
GALBEN = np.array([1.0, 0.557, 0.028], np.float32)
ROSU = np.array([0.560, 0.012, 0.010], np.float32)
NOAPTE = np.array([0.0042, 0.0046, 0.0062], np.float32)

_LIN = ((np.arange(256) / 255.0) ** 2.2).astype(np.float32)
_ECR = np.clip((np.arange(4097) / 4096.0) ** (1 / 2.2) * 255 + 0.5, 0, 255).astype(np.uint8)


def lin8(im):
    """cadru BGR pe 8 biți → RGB liniar"""
    return _LIN[im[..., ::-1]]


def ecr8(x):
    """RGB liniar → BGR pe 8 biți"""
    return _ECR[(np.clip(x, 0, 1) * 4096).astype(np.uint16)][..., ::-1]


def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def aseaza(t, p=4):  # intră repede, se așază lin
    return 1 - (1 - cl(t)) ** p


def pleaca(t, p=3):
    return cl(t) ** p


def arc(t, f=2.6, d=5.5):
    """0 → 1 cu o singură depășire, t în secunde"""
    return 0.0 if t <= 0 else 1 - math.exp(-d * t) * math.cos(2 * math.pi * f * t)


def amesteca(a, b, k):
    return a + (b - a) * k


@functools.lru_cache(8)
def grila(h=H, w=W):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x, y


def zgomot(w, h, pas, seed, octave=4):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a, s = 1.0, 0.0
    for k in range(octave):
        p = max(2.0, pas / 2**k); n = r.standard_normal((int(h / p) + 4, int(w / p) + 4)).astype(np.float32); q = int(p)
        o += a * cv2.resize(n, (w + q * 3, h + q * 3), interpolation=cv2.INTER_CUBIC)[q:q + h, q:q + w]; s += a * a; a *= 0.55
    return o / math.sqrt(s)


# ---- litere ----
def mat(*v):
    return skia.Matrix.MakeAll(*[float(x) for x in v])


def muta(x, y):
    return mat(1, 0, x, 0, 1, y, 0, 0, 1)


def scara(sx, sy=None, x=0, y=0):
    sy = sx if sy is None else sy
    return mat(sx, 0, x - sx * x, 0, sy, y - sy * y, 0, 0, 1)


def rot(g, x=0, y=0):
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    return mat(c, -s, x - c * x + s * y, s, c, y - s * x - c * y, 0, 0, 1)


def rot3(ax=0.0, ay=0.0, x=0, y=0, d=1800.0, z=0.0):
    """întoarcere în spațiu în jurul punctului (x, y): ax pe orizontală, ay pe verticală (grade)"""
    a, b = math.radians(ax), math.radians(ay); ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    # punctul (X, Y, 0) → rotit, apoi proiectat cu distanța d
    r = np.array([[cb, sa * sb, 0], [0, ca, 0], [-sb, sa * cb, 0]]); X = np.array([[d, 0, 0], [0, d, 0], [0, 0, 0]], float)
    M = np.array([[d * r[0, 0], d * r[0, 1], 0], [d * r[1, 0], d * r[1, 1], 0], [r[2, 0], r[2, 1], d + z]]) if z == 0 else np.array([[d * r[0, 0], d * r[0, 1], 0], [d * r[1, 0], d * r[1, 1], 0], [r[2, 0], r[2, 1], d + z]])
    T1 = np.array([[1, 0, x], [0, 1, y], [0, 0, 1.0]]); T0 = np.array([[1, 0, -x], [0, 1, -y], [0, 0, 1.0]]); Q = T1 @ M @ T0; Q /= Q[2, 2]
    return mat(*Q.ravel())


def np3(m):
    return np.array([[m[0], m[1], m[2]], [m[3], m[4], m[5]], [m[6], m[7], m[8]]], np.float64)


def acopera(p, Ms=None, w=W, h=H):
    """cât acoperă conturul fiecare pixel (0..1); mai multe matrice = media lor, adică mișcare neclară adevărată"""
    Ms = [None] if Ms is None else Ms if isinstance(Ms, (list, tuple)) else [Ms]
    tot = np.zeros((h, w), np.float32) if len(Ms) > 1 else None
    for M in Ms:
        a = np.zeros((h, w), np.uint8); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeA8(w, h), a, w); c = s.getCanvas()
        if M is not None: c.concat(M)
        c.drawPath(p, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True)); del c, s
        if tot is None: return a.astype(np.float32) * (1 / 255.0)
        tot += a
    return tot * (1 / (255.0 * len(Ms)))


def _puncte(p):
    """contururile, cu curbele desfăcute în puncte dese"""
    it, o, c = skia.Path.Iter(p, True), [], []
    while True:
        v, q = it.next(); q = np.array([(z.x(), z.y()) for z in q])
        if v == skia.Path.kDone_Verb: break
        if v == skia.Path.kMove_Verb: c = [q[0]]; o.append(c); continue
        if v == skia.Path.kClose_Verb: continue
        n = 1 if v == skia.Path.kLine_Verb else max(4, int(np.abs(np.diff(q, axis=0)).sum() / 2)); t = np.arange(1, n + 1)[:, None] / n
        c += list(q[0] * (1 - t) + q[1] * t if len(q) == 2 else q[0] * (1 - t) ** 2 + q[1] * 2 * t * (1 - t) + q[2] * t**2 if len(q) == 3 else q[0] * (1 - t) ** 3 + 3 * q[1] * t * (1 - t) ** 2 + 3 * q[2] * t**2 * (1 - t) + q[3] * t**3)
    return [c for c in o if len(c) > 3]


def rotunjit(p, r=6.0):
    """colțurile ies rotunde, restul literei rămâne exact ca în font. O literă prea subțire pentru r primește cât încape."""
    from shapely.geometry import Polygon  # efectul de colțuri din skia strâmbă capetele literelor C și S: „CALDĂ” se citea „GALDĂ”

    g = None
    for c in _puncte(p): q = Polygon(c).buffer(0); g = q if g is None else g.symmetric_difference(q)
    if g is None: return p
    buc = lambda x: list(getattr(x, "geoms", [x])); gol = lambda x: sum(len(a.interiors) for a in buc(x)); o = g
    for _ in range(16):
        i = g.buffer(-r, quad_segs=24); q = i.buffer(r, quad_segs=24)
        if not i.is_empty and len(buc(i)) == len(buc(q)) == len(buc(g)) and gol(i) == gol(q) == gol(g) and g.difference(q.buffer(0.7 * r)).area < 2e-4 * g.area: o = q; break  # nu se rupe și nu pierde niciun braț
        r *= 0.92
    z = skia.Path(); z.setFillType(skia.PathFillType.kEvenOdd)
    for a in buc(o):
        for l in (a.exterior, *a.interiors): z.addPoly([skia.Point(float(x), float(y)) for x, y in l.coords[:-1]], True)
    return z


def bloc(text, w, lat=50, gros=900, spatiu=0.0, h=None):
    """cuvântul întins exact pe lățimea w; dă și înălțimea lui. Conturul are linia de bază la 0 și începe la x = 0"""
    h = h or 100.0; x = L.cuvant(text, lat=lat, gros=gros, h=h, spatiu=spatiu)[1]; h = h * w / x
    q, x = L.cuvant(text, lat=lat, gros=gros, h=h, spatiu=spatiu); return q, h


def pune(o, c, a):
    """așază culoarea c (vector sau imagine) cu acoperirea a peste o (pe loc)"""
    a = a[..., None] if a.ndim == 2 else a
    o *= 1 - a; o += c * a; return o


def deformeaza(im, M, w=W, h=H, bord=cv2.BORDER_CONSTANT, calit=cv2.INTER_LINEAR):
    M = np.asarray(M, np.float64)
    if M.shape == (2, 3): return cv2.warpAffine(im, M, (w, h), flags=calit, borderMode=bord)
    return cv2.warpPerspective(im, M, (w, h), flags=calit, borderMode=bord)


def camera(im, s=1.0, dx=0.0, dy=0.0, r=0.0, cx=W / 2, cy=H / 2):
    """mișcarea finală a cadrului; marginile se continuă prin oglindire, deci nu apare negru la scuturat"""
    if s == 1 and dx == 0 and dy == 0 and r == 0: return im
    c, n = math.cos(math.radians(r)) * s, math.sin(math.radians(r)) * s
    return cv2.warpAffine(im, np.float64([[c, -n, cx - c * cx + n * cy + dx], [n, c, cy - n * cx - c * cy + dy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)


def scutura(f, lovituri, amp=16.0, stinge=5.0, seed=3):
    """tremur care se stinge după fiecare lovitură: (dx, dy, rotire)"""
    x = y = r = 0.0
    for k, (f0, p) in enumerate(lovituri):
        t = f - f0
        if 0 <= t < 24:
            e = p * math.exp(-t / stinge); q = seed + k * 7.1
            x += amp * e * math.sin(t * 2.35 + q); y += amp * 1.25 * e * math.cos(t * 1.9 + q * 1.7); r += 0.45 * e * math.sin(t * 1.55 + q * 0.6)
    return x, y, r


def grad(o, c=1.0):
    """culoarea filmului: contrast mai mare la mijloc, lumini calde, umbre reci"""
    g = np.clip(o, 0, 5) ** (1 / 2.2); l = g.mean(2, keepdims=True)
    g = g + c * 0.16 * (g - 0.38) * (1 - np.abs(2 * np.clip(l, 0, 1) - 1) ** 2) - c * 0.030; g = np.clip(g, 0, None)
    return (g * (1 + c * np.array([0.030, 0, -0.035], np.float32) * ss(l, 0.25, 0.8) + c * np.array([-0.05, -0.01, 0.06], np.float32) * (1 - ss(l, 0.0, 0.35)))) ** 2.2


def mic(im, k):
    return cv2.resize(im, (im.shape[1] // k, im.shape[0] // k), interpolation=cv2.INTER_AREA)


def moale(im, sigma, k=8):
    """estompare largă, ieftină"""
    h, w = im.shape[:2]; return cv2.resize(cv2.GaussianBlur(mic(im, k), (0, 0), sigma / k), (w, h), interpolation=cv2.INTER_LINEAR)


# ---- finisajul comun ----
@functools.lru_cache(1)
def _granulatie():
    r = np.random.default_rng(11); g = r.standard_normal((H + 256, W + 256)).astype(np.float32); g = 0.72 * g + 0.75 * cv2.GaussianBlur(g, (0, 0), 0.9) * 1.6
    return g / g.std()


@functools.lru_cache(1)
def _vinieta():
    x, y = grila(); d = ((x / W - 0.5) / 0.78) ** 2 + ((y / H - 0.47) / 0.72) ** 2
    return (1 - 0.42 * ss(d, 0.35, 1.25))[..., None]


def finisaj(o, f, bloom=0.10, vin=1.0, granul=1.0, contrast=0.0):
    o = np.clip(o, 0, 6)
    if bloom:
        m = mic(o, 6); m = np.clip(m - 0.62, 0, 3); g = cv2.GaussianBlur(m, (0, 0), 5) * 0.65 + cv2.GaussianBlur(m, (0, 0), 17) * 0.5
        o = o + bloom * cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * np.array([1.0, 0.86, 0.70], np.float32)
    if vin: o = o * (1 - vin * (1 - _vinieta()))
    # umăr moale: ce trece de alb se adună lin, nu se taie
    o = np.where(o > 0.72, 0.72 + 0.28 * (1 - np.exp(-(o - 0.72) / 0.28 * 0.85)), o)
    if granul:
        r = np.random.default_rng(900 + f); y, x = int(r.integers(0, 256)), int(r.integers(0, 256)); g = _granulatie()[y:y + H, x:x + W, None]
        o = np.clip(o, 0, 1); o = o + g * granul * (0.0011 + 0.021 * o * (1 - o * 0.8))
    return o


@functools.lru_cache(64)
def film(nume):
    return np.load(f"{LUCRU}/{nume}.npy", mmap_mode="r")
