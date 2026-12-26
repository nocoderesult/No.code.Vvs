"""Pregătește folderul de lucru: cadrele filmărilor, blocul de timp, emblema ștearsă, cadrele reclamei.
    python3 pregateste.py FOLDER_FILMĂRI RECLAMA.mp4 LUCRU        cere numpy, scipy, pillow și ffmpeg"""
import json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, grey_closing

INALT = "crop=ih*9/16:ih:(iw-ih*9/16)*{}:0,scale=608:1080:flags=lanczos"
# numele, filmarea, secunda de pornire, cât, decupajul. Filmările au 60 de cadre pe secundă: toate cadrele puse la 30 fac încetinitorul.
BUC = [
    ("far", "far", 0, 5.2, "scale=1920:1012"),
    ("v1", "rotire", 0.7, 2.6, INALT.format(0.34)),
    ("v2", "usa", 1.7, 2.6, INALT.format(0.78)),
    ("v3", "lateral", 6, 2.6, INALT.format(0.36)),
    ("v4", "ploaie", 4, 2.6, INALT.format(0.44)),
    ("v5", "rotire", 3.2, 2.6, INALT.format(0.42)),
    ("felie", "rotire", 0.6, 5.2, "crop=iw*.72:ih*.96:iw*.02:ih*.02,scale=740:522:flags=lanczos"),
]
# emblema de pe capacul roții: unde e la fiecare al n-lea cadru, măsurat pe planșe
EMBLEMA = {
    "felie": (13, 97, range(0, 97, 8), [420, 411, 402, 387, 371, 353, 334, 316, 291, 264, 236, 204, 169], [136, 156, 183, 214, 245, 279, 314, 347, 385, 424, 462, 500, 536]),
    "v4": (17, 156, [0, 77, 155], [567, 576, 585], [775, 780, 785]),
    "v1": (26, 80, range(0, 85, 12), [377, 345, 300, 247, 191, 122, 32, -65], [324, 401, 490, 592, 689, 807, 920, 1038]),
}


def scoate(b):
    n, film, de, cat, vf = b
    d = L / n
    d.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(de), "-t", str(cat), "-i", str(F / f"{film}.mp4"), "-vf", vf, "-q:v", "3", str(d / "%04d.jpg")], check=True)


def sterge(a):
    """închidere morfologică într-un disc care urmărește capacul: litera dispare, metalul rămâne"""
    f, cx, cy, r = a
    im = np.asarray(Image.open(f).convert("RGB")).astype(np.float32)
    h, w = im.shape[:2]
    x0, x1, y0, y1 = (int(v) for v in (max(0, cx - 3 * r), min(w, cx + 3 * r), max(0, cy - 3 * r), min(h, cy + 3 * r)))
    if x1 - x0 < 8 or y1 - y0 < 8: return
    c, k = im[y0:y1, x0:x1], int(r * 0.95) | 1
    z = np.stack([grey_closing(c[..., j], size=(k, k)) for j in range(3)], -1)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    q = np.clip((z - c).mean(-1) - 14, 0, None) * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * (r * 0.8) ** 2))
    if q.sum() > 60: cx, cy = (q * xx).sum() / q.sum(), (q * yy).sum() / q.sum()
    z = np.stack([gaussian_filter(z[..., j], r * 0.22) for j in range(3)], -1)
    m = np.clip((r * 1.25 - np.hypot(xx - cx, yy - cy)) / (r * 0.35), 0, 1)[..., None]
    im[y0:y1, x0:x1] = c * (1 - m) + z * m
    Image.fromarray(im.clip(0, 255).astype("uint8")).save(f, quality=95, subsampling=0)


if __name__ == "__main__":
    F, R, L = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    with ThreadPoolExecutor(4) as p: list(p.map(scoate, BUC))
    # fețele laterale ale blocului: o coloană (sau un rând) din fiecare cadru, unul lângă altul
    A = [np.asarray(Image.open(f).convert("RGB")).astype(np.float32) for f in sorted((L / "felie").glob("*.jpg"))]
    Image.fromarray(np.stack([a[:, -10:].mean(1) for a in A], 1).astype(np.uint8)).save(L / "latura.png")
    Image.fromarray(np.stack([a[:10].mean(0) for a in A], 0).astype(np.uint8)).save(L / "capac.png")
    J = []
    for d, (r, n, la, x, y) in EMBLEMA.items():
        X, Y = PchipInterpolator(list(la), x), PchipInterpolator(list(la), y)
        J += [(str(L / d / f"{i + 1:04d}.jpg"), float(X(i)), float(Y(i)), r) for i in range(n)]
    with ProcessPoolExecutor() as p: list(p.map(sterge, J))
    (L / "reclama").mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", R, "-q:v", "2", str(L / "reclama" / "%04d.jpg")], check=True)
    P = json.loads(Path(__file__).with_name("reclama.json").read_text())
    n = {d.name: len(os.listdir(d)) for d in L.iterdir() if d.is_dir()}
    # „reclama”: secunda din reclamă care cade pe începutul scenei E
    (L / "film.json").write_text(json.dumps({"n": n, "reclama": P["scene"][0]["batai"] * 60 / 154.16}))
    print(n)
