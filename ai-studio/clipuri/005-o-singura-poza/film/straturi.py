"""Dintr-o singură poză cu un burger: șase straturi cu volum, partea ascunsă a fiecăruia, masa fără burger; plus cadrele focului.
    python3 straturi.py POZA.jpg FOLDER_FLĂCĂRI MODELE LUCRU        cere numpy, scipy, opencv-python-headless, onnxruntime și ffmpeg

MODELE: decupaj.onnx (BiRefNet lite), adancime.onnx (Depth Anything V2 Small), sam_enc.onnx + sam_dec.onnx (SAM ViT-B), lama.onnx (LaMa); linkurile în ../SURSE.md.
Punctele și contururile de mai jos sunt pentru poza din SURSE.md, la scara 1536. La altă poză se pun altele; restul rămâne."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
from scipy.interpolate import PchipInterpolator

h = 1536  # scara de lucru; decupajul fin se face la 3072
UNU = np.ones((3, 3), np.uint8)
# numele stratului → părțile găsite de SAM: 1 chifla, 2 bacon, 3 salata, 4 cașcaval, 5 carne, 6 murături, 7 chifla de jos, 8 sosul de pe ea
PARTI = {"chifla": [1], "bacon": [2], "salata": [3, 4], "carne": [5], "muraturi": [6], "jos": [7, 8]}
# focul: numele, filmarea Mixkit, secunda de pornire, mărimea, câte cadre
FOC = [
    ("spate", 52285, 0, "540:960", 330, ""),
    ("sus", 52292, 0.8, "540:960", 300, ""),
    ("inel", 52312, 0, "960:540", 330, ""),
    ("izb", 52304, 0, "960:540", 260, ""),
    ("abur", 50951, 0, "960:540", 330, ",format=gray"),
    ("ceata", 1962, 0, "960:540", 260, ",format=gray"),
]


def sesiune(nume):
    o = ort.SessionOptions()
    o.intra_op_num_threads = 4
    return ort.InferenceSession(str(MODELE / f"{nume}.onnx"), o)


def dilata(m, n): return cv2.dilate(m.astype(np.uint8), UNU, iterations=n) > 0
def eroda(m, n): return cv2.erode(m.astype(np.uint8), UNU, iterations=n) > 0
def moale(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def puncte(k, *p): return [(a * k, b * k) for a, b in p]


# ---- 1. burgerul, despărțit de fundal, și cât de departe e fiecare punct
def decupaj():
    M, S = np.array([0.485, 0.456, 0.406], np.float32), np.array([0.229, 0.224, 0.225], np.float32)
    pre = lambda im, n: ((cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 255 - M) / S).transpose(2, 0, 1)[None]
    a = sesiune("decupaj").run(None, {"input_image": pre(POZA, 1024)})[0][0, 0]
    if a.min() < -0.01 or a.max() > 1.01: a = 1 / (1 + np.exp(-a))
    s, n = sesiune("adancime"), 14 * 74
    d = [s.run(None, {"pixel_values": pre(q, n)})[0][0] for q in (POZA, cv2.flip(POZA, 1))]
    return cv2.resize(a, (h, h), interpolation=cv2.INTER_CUBIC).clip(0, 1), cv2.resize((d[0] + d[1][:, ::-1]) / 2, (h, h), interpolation=cv2.INTER_CUBIC)


# ---- 2. cui aparține fiecare pixel: SAM, din câteva puncte puse cu mâna pe fiecare strat
class Sam:
    def __init__(s): s.e, s.d, s.c = sesiune("sam_enc"), sesiune("sam_dec"), {}

    def masca(s, cr, plus, minus=()):
        x0, y0, n = cr
        if cr not in s.c:
            x = cv2.resize(POZA[y0:y0 + n, x0:x0 + n], (1024, 1024), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)
            x = ((x - np.array([123.675, 116.28, 103.53], np.float32)) / np.array([58.395, 57.12, 57.375], np.float32)).transpose(2, 0, 1)[None]
            s.c[cr] = s.e.run(None, {s.e.get_inputs()[0].name: x})
        q = ((np.array([*plus, *minus], np.float32) - np.array([x0, y0], np.float32)) * 1024 / n).astype(np.float32)
        r = s.d.run(None, {"input_points": q[None, None], "input_labels": np.array([[[1] * len(plus) + [0] * len(minus)]], np.int64), "image_embeddings": s.c[cr][0], "image_positional_embeddings": s.c[cr][1]})
        L = np.full(POZA.shape[:2], -20, np.float32)
        L[y0:y0 + n, x0:x0 + n] = cv2.resize(r[1][0, 0, int(np.argmax(r[0][0, 0]))], (n, n), interpolation=cv2.INTER_CUBIC)
        return L


def parti(tot):
    S, z = Sam(), lambda *p: puncte(2, *p)
    BUN, SUB = z((700, 300), (400, 420), (1100, 330), (230, 520)), z((1200, 500))
    BAC, SAL = z((690, 590), (850, 500), (430, 690), (270, 640), (530, 690), (1080, 600)), z((90, 700), (220, 750), (640, 800), (730, 840), (1250, 700), (1020, 790))
    CAS, CAR = z((950, 640), (790, 760), (1130, 720), (1110, 950)), z((400, 900), (800, 910), (1000, 900), (900, 990), (540, 880))
    MUR, JOS = z((420, 1040), (600, 1070), (880, 1060), (1080, 1070), (200, 985)), z((500, 1220), (800, 1280), (1200, 1200), (300, 1200))
    SOS = z((640, 1230), (1010, 1230), (150, 1120), (760, 1130))
    # plus = puncte din strat, minus = puncte din vecini
    CERE = [(BUN + SUB, BAC + SAL), (BAC, BUN + SAL + CAS[:1] + SUB), (SAL, BAC + CAR + CAS), (CAS, SAL + BAC + CAR[:2]), (CAR, SAL + MUR + CAS), (MUR, CAR + SOS + JOS), (JOS + SOS, MUR + CAR), (SOS, JOS + MUR)]
    Q = np.stack([moale(S.masca((0, 0, 3072), a, b)[::2, ::2], 1.6) for a, b in CERE])
    # bucățile mici: firimiturile de pe masă nu sunt burger, glazura din dreapta e a cărnii
    fr = S.masca((0, 0, 3072), z((90, 1370), (320, 1360), (140, 1290)), z((500, 1250), (300, 1240), (700, 1480)))
    fd = S.masca((1200, 1200, 1872), z((1180, 1340), (1170, 1400)), z((900, 1250), (1000, 1420)))
    gl = S.masca((1800, 1300, 1272), z((1270, 1000), (1290, 960), (1200, 870)), z((1080, 1180), (1330, 1150), (1100, 900), (1250, 760)))
    Q[4] = np.maximum(Q[4], moale(cv2.resize(gl, (h, h)), 1.6) + 1.5)
    yy, xx = np.mgrid[:h, :h]
    fir = dilata((cv2.resize(np.maximum(fr, fd), (h, h)) > 0) & (Q[6] < 6) & (yy > 1255), 1)
    bur = (tot > 0.5) & ~(fir & ((xx < 440) | (xx > 1060)))
    bur |= (Q[6] > 0) & (yy > 700) & (yy < 1385) & (xx > 100) & (xx < 1320) & ~fir
    # fiecare strat are voie numai la înălțimea lui
    Q[0] = np.where(yy < 430, np.maximum(Q[0], 25), Q[0])
    for i, afara in {1: (yy < 430) | (yy > 790), 2: (yy > 900) | (yy < 600), 3: (xx < 690) | ((yy < 560) & (xx < 1050)) | (yy > 1060), 4: (yy < 700) | (yy > 1110), 5: (yy < 930) | (yy > 1180), 6: yy < 1000, 7: (yy < 940) | ((xx > 1180) & (yy < 1040))}.items():
        Q[i][afara] = -20
    E = np.where((Q.max(0) > -0.5) & bur, Q.argmax(0) + 1, 0).astype(np.uint8)
    for k in range(1, 9):  # petecele se dau vecinilor
        n, l, st, _ = cv2.connectedComponentsWithStats((E == k).astype(np.uint8), connectivity=4)
        for i in range(1, n):
            if st[i, 4] < 900: E[l == i] = 0
    gol = (E == 0) & bur
    _, lab = cv2.distanceTransformWithLabels((E == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(E > 0)
    m = np.zeros(lab.max() + 1, np.uint8)
    m[lab[ys, xs]] = E[ys, xs]
    intreg = np.where(gol, m[lab], E)
    # două corecturi: o fărâmă de cașcaval e pe carne; marginea din dreapta a cărnii nu se taie drept
    E = intreg.copy()
    E[(E == 4) & (xx > 800) & (xx < 885) & (yy > 815) & (yy < 905)] = 5
    yb = 1090 + 9 * np.sin(xx / 17.0) + 6 * np.sin(xx / 7.3 + 1)
    E[(E == 5) & (xx > 1150) & (yy > yb) & (yy > 1070)] = 7
    E[(E == 7) & (xx > 1205) & (yy < yb) & (yy > 1050)] = 5
    return intreg, E


# ---- 3. ce nu se vede în poză: LaMa completează, iar culoarea se întinde până la margine
def lama(im, gol):
    r = LAMA.run(None, {"image": (im * (1 - gol[..., None]))[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32), "mask": gol[None, None].astype(np.float32)})[0][0].transpose(1, 2, 0)[:, :, ::-1]
    return (r / 255 if r.max() > 2 else r).clip(0, 1)


def intinde(a, m, niv=9):
    a = a if a.ndim == 3 else a[..., None]
    plin = lambda z: z if z.ndim == 3 else z[..., None]
    mic = lambda z: cv2.resize(moale(z, 1.0), (z.shape[1] // 2, z.shape[0] // 2), interpolation=cv2.INTER_AREA)
    L = [(a * m[..., None].astype(np.float32), m.astype(np.float32))]
    for _ in range(niv):
        if min(L[-1][1].shape) < 4: break
        L.append((plin(mic(L[-1][0])), mic(L[-1][1])))
    r = L[-1][0] / np.maximum(L[-1][1], 1e-5)[..., None]
    for c, w in L[-2::-1]:
        r, k = plin(cv2.resize(r, (w.shape[1], w.shape[0]), interpolation=cv2.INTER_LINEAR)), np.minimum(w, 1)[..., None]
        r = np.where(k > 1e-4, c / np.maximum(w, 1e-4)[..., None] * k + r * (1 - k), r)
    return r


def umple(im, stiut, vreau, n=512, pas=224):
    im, st = im.copy(), stiut.copy()
    ys, xs = np.where(vreau & ~st)
    if not len(ys): return im
    for y0 in range(max(0, ys.min() - 120), max(1, ys.max() - 100), pas):
        for x0 in range(max(0, xs.min() - 140), max(1, xs.max() - 60), pas):
            y1, x1 = min(max(0, y0), h - n), min(max(0, x0), h - n)
            s = np.s_[y1:y1 + n, x1:x1 + n]
            v = vreau[s] & ~st[s]
            if v.sum() < 40 or st[s].sum() < 1500: continue
            r, c = lama(im[s], (~st[s]).astype(np.float32)), np.zeros((n, n), bool)
            c[60:-60, 60:-60] = True
            q = v & (c | (x1 == 0) | (x1 == h - n) | (y1 == 0) | (y1 == h - n))
            im[s] = np.where(q[..., None], r, im[s])
            st[s] |= q
    v = (vreau & ~st)[..., None]
    return intinde(im, st) * v + im * ~v if v.any() else im


def contururi(V):
    """conturul întreg al fiecărui strat, cu partea acoperită de cel de deasupra"""
    def poli(*q):
        m = np.zeros((h, h), np.uint8)
        cv2.fillPoly(m, [np.array(q, np.int32)], 1)
        return m > 0
    def linie(val, *q):  # curbă lină prin puncte, puțin neregulată, ca mâncarea
        q = np.array(q, float)
        t = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        s = np.linspace(0, t[-1], 400)
        c = np.c_[PchipInterpolator(t, q[:, 0])(s), PchipInterpolator(t, q[:, 1])(s)]
        c[:, 1] += val * (np.sin(c[:, 0] / 23.0) + 0.6 * np.sin(c[:, 0] / 9.7 + 1) + 0.5 * np.sin(c[:, 0] / 51.0 + 2))
        return c
    t, u = np.linspace(0, 2 * np.pi, 600), -0.1062
    el = np.c_[723 + 590 * np.cos(t) * np.cos(u) - 86 * np.sin(t) * np.sin(u), 562 + 590 * np.cos(t) * np.sin(u) + 86 * np.sin(t) * np.cos(u)]
    X = {
        "chifla": poli(*el) | poli((137, 625), (312, 585), (700, 500), (1010, 460), (1160, 540), (1160, 580), (700, 640), (240, 640)),
        "bacon": poli(*linie(5, (250, 640), (330, 560), (480, 480), (700, 438), (900, 418), (1020, 425), (1110, 470), (1165, 545)), (1160, 640), (1000, 650), (700, 700), (400, 690), (240, 690)),
        "salata": poli(*linie(6, (60, 650), (180, 628), (330, 622), (560, 628), (800, 606), (1000, 592), (1150, 610), (1260, 632)), (1240, 760), (1000, 790), (700, 800), (500, 800), (300, 770), (120, 760)),
        "carne": poli(*linie(3, (218, 880), (262, 808), (335, 772), (450, 754), (600, 744), (800, 738), (1000, 744), (1130, 762), (1212, 800), (1246, 868)), (1225, 960), (1100, 1060), (900, 1085), (700, 1075), (400, 1040), (260, 985)),
        "muraturi": poli(*linie(3, (190, 925), (300, 948), (450, 975), (620, 990), (820, 1000), (1000, 1000), (1130, 990), (1235, 1030)), (1180, 1075), (960, 1110), (700, 1120), (400, 1120), (200, 1090), (165, 1010)),
        "jos": poli(*linie(0, (108, 1090), (200, 1062), (400, 1052), (700, 1050), (1000, 1056), (1200, 1062), (1310, 1092)), (1300, 1170), (1000, 1240), (600, 1240), (200, 1190)),
    }
    return {n: X[n] | V[n] for n in PARTI}


def ghidat(g, m, r=9, e=2e-4):
    """marginea decupajului se lipește de muchia adevărată din poză"""
    b = lambda z: cv2.boxFilter(z, -1, (2 * r + 1, 2 * r + 1))
    mg, mm = b(g), b(m)
    a = (b(g * m) - mg * mm) / (b(g * g) - mg * mg + e)
    return b(a) * g + b(mm - a * mg)


def strat(n, vis, ext, E, d):
    mic = cv2.resize(P, (h, h), interpolation=cv2.INTER_AREA)
    gri = cv2.cvtColor(P, cv2.COLOR_BGR2GRAY)
    mare = lambda z, i=cv2.INTER_LINEAR: cv2.resize(z.astype(np.float32), (3072, 3072), interpolation=i)
    im = mare(umple(mic, eroda(vis, 2), dilata(ext, 1)), cv2.INTER_CUBIC)
    vm = moale(mare(vis), 2.2) > 0.5
    a = np.clip((ghidat(gri, vm.astype(np.float32)) - 0.5) * 2.6 + 0.5, 0, 1)
    a = np.where(eroda(vm, 9), 1, a) * dilata(vm, 7)
    ex = np.clip((moale(mare(ext), 3.0) - 0.5) * 2.2 + 0.5, 0, 1)
    A = np.maximum(a, np.where(moale(mare(ext & ~vis), 2) > 0.02, ex, 0))
    k = moale(eroda(a > 0.96, 2).astype(np.float32), 1.5)[..., None]
    col, plin = P * k + im * (1 - k), A > 0.9
    col = np.where(((A > 0.02) & ~plin)[..., None], intinde(col, eroda(plin, 1)), col)
    if n == "bacon": col = fara_verde(col)
    ys, xs = np.where(A > 0.02)
    x0, x1, y0, y1 = max(0, xs.min() - 24), min(3072, xs.max() + 24), max(0, ys.min() - 24), min(3072, ys.max() + 24)
    x0, y0 = x0 - x0 % 2, y0 - y0 % 2
    x1, y1 = x1 - (x1 - x0) % 4, y1 - (y1 - y0) % 4
    s = np.s_[y0:y1, x0:x1]
    rgba = (np.dstack([col[s], A[s]]).clip(0, 1) * 255 + 0.5).astype(np.uint8)
    cv2.imwrite(str(STR / f"{n}.webp"), rgba, [cv2.IMWRITE_WEBP_QUALITY, 96])
    # relieful: panta mare din adâncime, granulația din luminozitate; canalul albastru ține partea care se vedea în poză
    X0, Y0, w, H = x0 // 2, y0 // 2, (x1 - x0) // 2, (y1 - y0) // 2
    q = moale(intinde(d, eroda(vis, 5))[..., 0], 2.5)[Y0:Y0 + H, X0:X0 + w]
    der = lambda z: (cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8)
    gx, gy = der(moale(q, 4) * 200)
    L = np.log(cv2.cvtColor(cv2.resize(rgba[..., :3].astype(np.float32) / 255, (w, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) + 0.06)
    dx, dy = der(moale(L, 1.0) - moale(L, 9))
    N = np.dstack([-gx - dx * 5, gy + dy * 5, np.ones_like(gx)])
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    vz = moale(dilata(np.isin(E, PARTI[n]), 4).astype(np.float32), 1.2)[Y0:Y0 + H, X0:X0 + w]
    cv2.imwrite(str(STR / f"{n}_n.png"), (np.dstack([vz, N[..., 1] * 0.5 + 0.5, N[..., 0] * 0.5 + 0.5]).clip(0, 1) * 255 + 0.5).astype(np.uint8))
    gw, gh = max(24, round(w / 11)), max(16, round(H / 11))
    g = cv2.resize(moale(q, 5), (gw + 1, gh + 1), interpolation=cv2.INTER_AREA)
    if n == "chifla":  # miezul din dreapta iese mult mai departe decât marginea glazurată: fără limită, plasa 3D scoate acolo un cioc
        g = moale(np.maximum(g, 3.2).astype(np.float32), 1.0)
    if n == "salata":  # la capătul din dreapta frunza e subțire: fără netezire, plasa 3D se pliază și iese un vârf negru
        c = np.clip((np.arange(gw + 1) - 106) / 8, 0, 1)[None]
        g = g * (1 - c) + moale(g.astype(np.float32), 3.2) * c
    return dict(x=int(X0), y=int(Y0), w=int(w), h=int(H), gw=gw, gh=gh, z=[round(float(v), 4) for v in ((g - 4.2) * 0.2).ravel()])


def fara_verde(col):
    """bucata de salată care se vedea printre feliile de bacon devine umbră caldă"""
    b, g, r = (col[..., i] * 255 for i in range(3))
    m = dilata(cv2.morphologyEx(((g > r * 0.93) & (g > 30)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), 6)
    w = moale(m.astype(np.float32), 4)[..., None]
    umbra = (0.3 * r + 0.55 * g + 0.15 * b)[..., None] / 255 * np.array([0.16, 0.36, 0.72], np.float32) * 0.62
    return col * (1 - w) + umbra * w


# ---- 4. masa și peretele fără burger, prelungite cât cere cadrul vertical
def fundal(E):
    SX, DX, SU, JO = 400, 300, 900, 800
    W, H = h + SX + DX, h + SU + JO
    O, st, poza = np.zeros((H, W, 3), np.float32), np.zeros((H, W), bool), np.s_[SU:SU + h, SX:SX + h]
    O[poza] = cv2.resize(P, (h, h), interpolation=cv2.INTER_AREA)
    bol = np.zeros((h, h), np.uint8)  # bolul cu cartofi din dreapta pleacă și el
    cv2.fillPoly(bol, [np.array([(1200, 725), (1235, 640), (1536, 600), (1536, 1240), (1330, 1225), (1262, 1090), (1235, 860)], np.int32)], 1)
    st[poza] = ~dilata(E > 0, 7) & (bol == 0)
    for x, y, n in [(SX, SU, 1536), (0, SU + h - 1024, 1024), (W - 1024, SU + h - 1024, 1024), (0, SU + h - 300, 1024), (612, SU + h - 300, 1024), (W - 1024, SU + h - 300, 1024)]:
        s, k = np.s_[y:y + n, x:x + n], ~st[y:y + n, x:x + n]
        la = lambda z: cv2.resize(z, (512, 512), interpolation=cv2.INTER_AREA)
        r = cv2.resize(lama(la(O[s]), (la(k.astype(np.float32)) > 0.02).astype(np.float32)), (n, n), interpolation=cv2.INTER_CUBIC)
        O[s] = np.where(k[..., None], r, O[s])
        st[s] = True
    # peretele, sus și în lateral: doar un fond moale, fără forme inventate
    q = cv2.resize(cv2.copyMakeBorder(moale(O[poza], 30), SU, JO, SX, DX, cv2.BORDER_REPLICATE), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    v = cv2.resize(moale(q, 26), (W, H), interpolation=cv2.INTER_CUBIC)
    O = np.where(st[..., None], O, v)
    b = np.zeros((H, W), np.float32)
    b[SU + 18:SU + 930, SX + 18:SX + h - 18] = b[SU + 930:] = 1
    b = cv2.resize(moale(cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA), 22), (W, H))[..., None]
    b = np.maximum(b, np.clip((np.mgrid[:H, :W][0][..., None] - (SU + 900)) / 60.0, 0, 1))
    cv2.imwrite(str(STR / "fundal.jpg"), ((O * b + v * (1 - b)).clip(0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])


def cadre(f):
    nume, nr, de, dim, n, fel = f
    (L := LUCRU / "foc" / nume).mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(de), "-i", str(FLACARI / f"{nr}.mp4"), "-vf", f"scale={dim}:flags=area{fel}", "-frames:v", str(n), "-q:v", "3", str(L / "%04d.jpg")], check=True)


if __name__ == "__main__":
    FLACARI, MODELE, LUCRU = map(Path, sys.argv[2:5])
    (STR := LUCRU / "str").mkdir(parents=True, exist_ok=True)
    POZA = cv2.resize(cv2.imread(sys.argv[1]), (3072, 3072), interpolation=cv2.INTER_AREA)
    P, LAMA = POZA.astype(np.float32) / 255, sesiune("lama")
    with ThreadPoolExecutor(3) as p: list(p.map(cadre, FOC))
    tot, d = decupaj()
    intreg, E = parti(tot)
    V = {n: np.isin(E, k) for n, k in PARTI.items()}
    X = contururi(V)
    json.dump({n: strat(n, V[n], X[n], E, d) for n in PARTI}, open(STR / "relief.json", "w"))
    fundal(intreg)
    cv2.imwrite(str(STR / "poza.jpg"), cv2.resize(POZA, (h, h), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 95])
    # liniile aurii care decupează straturile pe ecran
    C = {}
    for n, v in V.items():
        c, _ = cv2.findContours(cv2.morphologyEx(v.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        C[n] = [cv2.approxPolyDP(q, 1.6, True)[:, 0].tolist() for q in c if cv2.contourArea(q) > 1500]
    json.dump(C, open(STR / "contur.json", "w"))
    print("gata:", STR)
