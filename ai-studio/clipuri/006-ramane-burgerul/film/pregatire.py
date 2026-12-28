"""Din poza burgerului (vezi ../SURSE.md): decupajul lui, cât de departe e fiecare punct și fundalul prelungit până la 9:16.
    python3 pregatire.py POZA.jpg MODELE IESIRE        cere numpy, opencv-python-headless și onnxruntime

MODELE: decupaj.onnx (BiRefNet lite) și adancime.onnx (Depth Anything V2 Small).
Ies: scena.jpg (poza cu fundalul prelungit), adancime.png, decupaj.png, taiat.webp (burgerul singur) și masuri.json."""
import json, sys
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

SUS, LAT, JOS = 2100, 420, 900  # cât se prelungește fundalul, în pixelii pozei
K = 0.9  # scena se micșorează cât să încapă într-o textură de 8192


def sesiune(f):
    o = ort.SessionOptions()
    o.intra_op_num_threads = 4
    return ort.InferenceSession(str(f), o)


def intrare(im, n):
    M, S = np.array([0.485, 0.456, 0.406], np.float32), np.array([0.229, 0.224, 0.225], np.float32)
    return ((cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 255 - M) / S).transpose(2, 0, 1)[None]


def ghidat(I, p, r, e):  # filtru ghidat: marginea decupajului se lipește de marginea din poză
    b = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1))
    mI, mp = b(I), b(p)
    a = (b(I * p) - mI * mp) / (b(I * I) - mI * mI + e)
    return b(a) * I + b(mp - a * mI)


def decupaj(poza, mod):
    H, W = poza.shape[:2]
    s = sesiune(mod / "decupaj.onnx")

    def bucata(x0, y0, x1, y1):
        a = s.run(None, {"input_image": intrare(poza[y0:y1, x0:x1], 1024)})[0][0, 0]
        if a.min() < -0.01 or a.max() > 1.01: a = 1 / (1 + np.exp(-a))
        return cv2.resize(a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC).clip(0, 1)

    tot = bucata(0, 0, W, H)
    ys, xs = np.where(tot > 0.5)
    m = 260
    x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + m), max(0, ys.min() - m), min(H, ys.max() + m)
    fin = np.zeros((H, W), np.float32)
    fin[y0:y1, x0:x1] = bucata(x0, y0, x1, y1)  # a doua trecere, doar pe burger: de două ori mai multe amănunte
    g = cv2.cvtColor(poza, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    k = 0.5
    gm, fm = (cv2.resize(z, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for z in (g, fin))
    a = cv2.resize(ghidat(gm, fm, 9, 2e-4), (W, H), interpolation=cv2.INTER_CUBIC)
    a = ((a - 0.12) / 0.76).clip(0, 1)
    n, l, st, _ = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8))  # doar bucata cea mare
    mare = cv2.dilate((l == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8), np.ones((25, 25), np.uint8))
    return a * mare


def adancime(poza, mod):
    s, n = sesiune(mod / "adancime.onnx"), 14 * 74
    d = [s.run(None, {"pixel_values": intrare(q, n)})[0][0] for q in (poza, cv2.flip(poza, 1))]
    d = (d[0] + d[1][:, ::-1]) / 2
    return (d - d.min()) / (d.max() - d.min())


def prelungeste(poza, a):
    """Fundalul e un perete întunecat și o masă. În părți se răsfrânge textura de lângă margine, iar unde ar apărea și burgerul rămâne doar culoarea ei, netedă.
    Sus și jos, unde poza e deja neclară, marginea se continuă drept, cu grăuntele pozei."""
    H, W = poza.shape[:2]
    f = poza.astype(np.float32)
    L = 90  # cât de lată e fâșia din care se ia culoarea marginii

    def fasie(z, ax):  # culoarea medie de lângă margine, netezită de-a lungul ei
        return cv2.GaussianBlur(z.mean(axis=ax, keepdims=True), (601, 1) if ax == 0 else (1, 601), 130, borderType=cv2.BORDER_REPLICATE)

    h, w = SUS + H + JOS, LAT + W + LAT
    # burgerul și lucirea lui caldă de pe masă nu au voie să apară de două ori
    cald = cv2.GaussianBlur(f, (0, 0), 9)
    langa = np.maximum(a > 0.05, cald[..., 2] - cald[..., 0] > 6).astype(np.float32)
    langa = cv2.GaussianBlur(cv2.dilate(langa, np.ones((101, 51), np.uint8)), (0, 0), 18)
    lat = np.zeros((H, w, 3), np.float32)
    lat[:, LAT:LAT + W] = f
    zg = np.random.default_rng(6)
    col = f[200:900, 200:900]
    gr = float((col - cv2.GaussianBlur(col, (0, 0), 3)).std())
    for loc, z, m in ((slice(0, LAT), f[:, :LAT], langa[:, :LAT]), (slice(LAT + W, w), f[:, -LAT:], langa[:, -LAT:])):
        k = m[:, ::-1, None]
        lat[:, loc] = z[:, ::-1] * (1 - k) + (fasie(z[:, :L] if loc.start == 0 else z[:, -L:], 1) + zg.normal(0, gr, (H, LAT, 1))) * k
    sus, jos = fasie(lat[:L], 0), fasie(lat[-L:], 0)
    y = np.arange(h, dtype=np.float32)
    ks, kj = ((SUS + L - y) / L).clip(0, 1), ((y - (SUS + H - 1 - 4 * L)) / (4 * L)).clip(0, 1)
    ks, kj = (ks * ks * (3 - 2 * ks))[:, None, None], (kj * kj * (3 - 2 * kj))[:, None, None]
    tot = np.zeros((h, w, 3), np.float32)
    tot[SUS:SUS + H] = lat
    tot = tot * (1 - ks) * (1 - kj) + sus * ks + jos * kj
    return (tot + zg.normal(0, gr, (h, w, 1)).astype(np.float32) * np.maximum(ks, kj)).clip(0, 255).astype(np.uint8)


def scrie(poza, a, ies):
    """scena.jpg, burgerul tăiat și unde cade el; toate măsurile sunt în pixelii scenei"""
    H, W = poza.shape[:2]
    ys, xs = np.where(a > 0.5)
    cutie = [xs.min(), ys.min(), xs.max(), ys.max()]
    sc = cv2.resize(prelungeste(poza, a), None, fx=K, fy=K, interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(ies / "scena.jpg"), sc, [cv2.IMWRITE_JPEG_QUALITY, 95])
    m = 120
    x0, y0, x1, y1 = max(0, cutie[0] - m), max(0, cutie[1] - m), min(W, cutie[2] + m), min(H, cutie[3] + m)
    t = np.dstack([poza[y0:y1, x0:x1], (a[y0:y1, x0:x1] * 255).astype(np.uint8)])
    cv2.imwrite(str(ies / "taiat.webp"), cv2.resize(t, None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 95])
    la = lambda q: [round(float(v + (LAT, SUS)[i % 2]) * K, 2) for i, v in enumerate(q)]
    json.dump({"scena": [sc.shape[1], sc.shape[0]], "cutie": la(cutie), "taiat": la([x0, y0, x1, y1])}, open(ies / "masuri.json", "w"))
    return sc


if __name__ == "__main__":
    poza, mod, ies = cv2.imread(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    ies.mkdir(parents=True, exist_ok=True)
    a, d = decupaj(poza, mod), adancime(poza, mod)
    cv2.imwrite(str(ies / "decupaj.png"), (a * 255).astype(np.uint8))
    H, W = poza.shape[:2]
    q = 4  # harta de adâncime e netedă, îi ajunge un sfert
    d = cv2.copyMakeBorder(cv2.resize(d.astype(np.float32), (W // q, H // q), interpolation=cv2.INTER_CUBIC), SUS // q, JOS // q, LAT // q, LAT // q, cv2.BORDER_REPLICATE)
    cv2.imwrite(str(ies / "adancime.png"), (cv2.GaussianBlur(d, (0, 0), 4).clip(0, 1) * 255).astype(np.uint8))
    print(scrie(poza, a, ies).shape, open(ies / "masuri.json").read())
