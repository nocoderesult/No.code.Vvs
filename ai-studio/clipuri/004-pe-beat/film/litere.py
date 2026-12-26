"""Scrisul roșu: ia conturul literelor din font și află pe unde ar merge markerul, trăsătură cu trăsătură.
python litere.py FONT.woff2 [FONT-ext.woff2] IESIRE.json   (cere fonttools, brotli, scikit-image, numpy, pillow)"""
import json, math, sys
import numpy as np
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, label
from skimage.morphology import skeletonize

RANDURI = {"intrebare": ["Nu știi", "să montezi?"], "asteptare": ["Tu cât mai", "aștepți?"], "run": ["RUN"]}
F = [TTFont(f) for f in sys.argv[1:-1]]
UPM = F[0]["head"].unitsPerEm
K = 0.5  # pixeli pe unitate de font


def contur(ch):
    f = next(f for f in F if ord(ch) in f.getBestCmap())
    gs = f.getGlyphSet()
    p = DecomposingRecordingPen(gs)
    g = gs[f.getBestCmap()[ord(ch)]]
    g.draw(p)
    poli, c, u = [], [], None
    for op, a in p.value:
        if op == "moveTo":
            c = [a[0]]
        elif op == "lineTo":
            c.append(a[0])
        elif op == "qCurveTo":
            q = list(a)
            if q[-1] is None:
                q = q[:-1]
            pct = [c[-1]]
            for i in range(len(q) - 1):
                m = ((q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2) if i < len(q) - 2 else q[-1]
                pct = c[-1]
                for t in np.linspace(0, 1, 7)[1:]:
                    c.append(tuple((1 - t) ** 2 * pct[k] + 2 * t * (1 - t) * q[i][k] + t * t * m[k] for k in (0, 1)))
        elif op == "curveTo":
            a0 = c[-1]
            for t in np.linspace(0, 1, 9)[1:]:
                c.append(tuple((1 - t) ** 3 * a0[k] + 3 * t * (1 - t) ** 2 * a[0][k] + 3 * t * t * (1 - t) * a[1][k] + t**3 * a[2][k] for k in (0, 1)))
        elif op in ("closePath", "endPath"):
            poli.append(c)
    return poli, g.width


def semn_arie(p):
    return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))


def trasaturi(poli):
    X = [q[0] for p in poli for q in p]
    Y = [q[1] for p in poli for q in p]
    m = 24
    x0, y0 = min(X), min(Y)
    w, h = int((max(X) - x0) * K) + 2 * m, int((max(Y) - y0) * K) + 2 * m
    im = np.zeros((h, w), int)
    for p in poli:  # umplere cu regula „nonzero”
        t = Image.new("L", (w, h))
        ImageDraw.Draw(t).polygon([((a - x0) * K + m, h - ((b - y0) * K + m)) for a, b in p], fill=1)
        im += np.array(t).astype(int) * (1 if semn_arie(p) > 0 else -1)
    M = im != 0
    D = distance_transform_edt(M)
    out = []
    lab, n = label(M, np.ones((3, 3)))
    for i in range(1, n + 1):
        B = lab == i
        if B.sum() < 30:
            continue
        S = skeletonize(B)
        pt = set(map(tuple, np.argwhere(S)))
        vec = lambda p: [(p[0] + a, p[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (p[0] + a, p[1] + b) in pt]
        nod = {p for p in pt if len(vec(p)) != 2}
        gros = float(np.median(D[S])) if pt else 5
        seg, vaz = [], set()
        for s in nod or {next(iter(pt))}:
            for v in vec(s):
                if (s, v) in vaz:
                    continue
                d = [s, v]
                vaz.add((s, v))
                while d[-1] not in nod:
                    u = [q for q in vec(d[-1]) if q != d[-2] and q not in d[-4:]]
                    if not u:
                        break
                    d.append(u[0])
                    if len(d) > 4000 or d[-1] == s:
                        break
                vaz.add((d[-1], d[-2]))
                seg.append(d)
        # nodurile vecine sunt același nod; bucățile scurte de la margini se taie
        gr = {}
        for p in nod:
            gr[p] = next((q for q in gr.values() if abs(q[0] - p[0]) + abs(q[1] - p[1]) <= 4), p)
        lung = lambda d: sum(math.dist(d[k], d[k + 1]) for k in range(len(d) - 1))
        grad = {}
        for d in seg:
            for c in (d[0], d[-1]):
                grad[gr.get(c, c)] = grad.get(gr.get(c, c), 0) + 1
        seg = [d for d in seg if lung(d) > 3 and not (lung(d) < gros * 1.5 and len(seg) > 1 and (len(vec(d[0])) <= 1 or len(vec(d[-1])) <= 1))]
        # leagă bucățile care continuă drept una pe alta
        dirr = lambda d, cap: np.subtract(d[0], d[min(14, len(d) - 1)]) if cap == 0 else np.subtract(d[-1], d[max(-15, -len(d))])
        schimb = True
        while schimb:
            schimb = False
            best = None
            for a in range(len(seg)):
                for b in range(a + 1, len(seg)):
                    for ca in (0, 1):
                        for cb in (0, 1):
                            pa, pb = seg[a][-ca], seg[b][-cb]
                            if math.dist(pa, pb) > max(6, gros * 0.9):
                                continue
                            u, v = dirr(seg[a], ca), dirr(seg[b], cb)
                            c = float(np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-6))
                            if c < -0.55 and (best is None or c < best[0]):
                                best = (c, a, b, ca, cb)
            if best:
                _, a, b, ca, cb = best
                A = seg[a] if ca == 1 else seg[a][::-1]
                Bb = seg[b] if cb == 0 else seg[b][::-1]
                seg = [s for k, s in enumerate(seg) if k not in (a, b)] + [A + Bb]
                schimb = True
        tr = []
        for d in seg or [[tuple(np.argwhere(B).mean(0).astype(int))] * 2]:
            d = np.array(d, float)
            q = [((c - m) / K + x0, (h - r - m) / K + y0) for r, c in d]
            # mâna pornește de sus sau din stânga
            a, b = q[0], q[-1]
            if (a[1] - b[1]) * 1.2 - (a[0] - b[0]) < 0:
                q = q[::-1]
            pas = max(1, len(q) // max(2, int(len(q) / 9)))
            q = q[::pas] + ([q[-1]] if (len(q) - 1) % pas else [])
            tr.append(([[round(a), round(b)] for a, b in q], round(max(D[int(r), int(c)] for r, c in d) / K, 1)))
        yc = float(np.argwhere(B).mean(0)[0])
        out.append((B.sum(), float(np.argwhere(B)[:, 1].min()), sorted(tr, key=lambda z: min(p[0] for p in z[0]) * 0.6 - max(p[1] for p in z[0]) * 0.8)))
    mare = max(o[0] for o in out)
    out.sort(key=lambda z: (z[0] < 0.35 * mare, z[1]))  # corpul literei, apoi punctele și virgulele
    return [dict(p=p, r=r) for _, _, tr in out for p, r in tr]


def unduit(poli, sem):
    r = np.random.default_rng(sem)
    f = r.uniform(0, 7, 6)
    return [[(x + 5.5 * math.sin(y / 61 + f[0]) + 3.5 * math.sin(x / 37 + f[1]), y + 5.5 * math.sin(x / 57 + f[2]) + 3.5 * math.sin(y / 33 + f[3])) for x, y in p] for p in poli]


svg = lambda poli: "".join("M" + "L".join(f"{x:.0f} {-y:.0f}" for x, y in p) + "Z" for p in poli)
cache, iesire = {}, dict(upm=UPM, litere={}, randuri=RANDURI)
for t in [r for v in RANDURI.values() for r in v]:
    for ch in t:
        if ch in iesire["litere"]:
            continue
        if ch == " ":
            iesire["litere"][ch] = dict(l=round(contur(ch)[1]))
            continue
        poli, l = contur(ch)
        iesire["litere"][ch] = dict(l=round(l), d=[svg(unduit(poli, s)) for s in (1, 2, 3)], t=trasaturi(poli))
json.dump(iesire, open(sys.argv[-1], "w"), ensure_ascii=False, separators=(",", ":"))
print(len(iesire["litere"]), "litere;", {k: len(v.get("t", [])) for k, v in iesire["litere"].items()})
