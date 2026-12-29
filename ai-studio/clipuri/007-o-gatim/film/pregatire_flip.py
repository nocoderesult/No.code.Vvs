"""Scena „Îi dai culoare”: cadrele filmării (încetinite curat, urmărind burgerul) și decupajul mână + spatulă + burger, gata la mărimea clipului."""
import os, sys
import cv2, numpy as np
from scipy.interpolate import PchipInterpolator

L = os.environ["LUCRU"]; cv2.setNumThreads(1)
F0, F1 = 168, 239
CADRE = lambda f: 113.17 + (f - 168) * 11 / 18 if f < 171 else f - 56 if f <= 195 else 139 + (f - 195) * 0.5  # aterizează la 195
X0 = PchipInterpolator([145, 171, 179, 183, 187, 191, 195, 203, 235, 260], [0.470, 0.474, 0.464, 0.434, 0.378, 0.304, 0.248, 0.235, 0.226, 0.222])
W, H = 1080, 1440


def masca(k):
    a = np.load(f"{L}/flip_hd.npy", mmap_mode="r")[k - 104]; b = cv2.resize(np.load(f"{L}/flip_m.npy", mmap_mode="r")[k - 84], (2560, 1440), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    m = np.clip((np.load(f"{L}/mana_{k}.npy").astype(np.float32) - 128) / 16 / 3 + 0.5, 0, 1) if os.path.exists(f"{L}/mana_{k}.npy") else np.zeros((1440, 2560), np.float32)
    r, g, bl = a[..., 2].astype(np.float32), a[..., 1].astype(np.float32), a[..., 0].astype(np.float32); mt = np.clip((r - 118) / 40, 0, 1) * np.clip((r - bl - 95) / 40, 0, 1) * np.clip((g - 48) / 30, 0, 1)
    ap = cv2.dilate((np.maximum(m, b) > 0.5).astype(np.uint8), np.ones((61, 61), np.uint8)); mt[560:] = 0; mt = cv2.GaussianBlur(cv2.morphologyEx(mt * ap, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), (0, 0), 1.5)
    o = np.maximum(np.maximum(m, b), mt); return cv2.GaussianBlur(cv2.morphologyEx(o, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), (0, 0), 1.2)


def intre(a, b, t, *alte):
    """cadru între două cadre, prin flux optic în ambele sensuri"""
    q = lambda x: cv2.cvtColor(cv2.resize(x, (640, 360), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f1, f2 = d.calc(q(a), q(b), None), d.calc(q(b), q(a), None)
    f1, f2 = [cv2.resize(v, (2560, 1440), interpolation=cv2.INTER_LINEAR) * 4 for v in (f1, f2)]; y, x = np.mgrid[0:1440, 0:2560].astype(np.float32)
    w = lambda im, v, k: cv2.remap(im, x - v[..., 0] * k, y - v[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return [np.clip(w(p.astype(np.float32), f1, t) * (1 - t) + w(r.astype(np.float32), f2, 1 - t) * t, 0, 255) for p, r in ((a, b),) + alte]


if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2]); n = F1 - F0 + 1
    for nume, forma in (("culoare", (n, H, W, 3)), ("culoare_m", (n, H, W))):
        if not os.path.exists(f"{L}/{nume}.npy"): np.lib.format.open_memmap(f"{L}/{nume}.npy", "w+", np.uint8, forma).flush()
    P, M = [np.lib.format.open_memmap(f"{L}/{v}.npy", "r+") for v in ("culoare", "culoare_m")]; A = np.load(f"{L}/flip_hd.npy", mmap_mode="r")
    for f in range(a, b):
        s = CADRE(f); k = int(np.floor(s + 1e-6)); t = s - k; im, m = np.ascontiguousarray(A[k - 104]), masca(k)
        if t > 0.02: im, m = intre(im, np.ascontiguousarray(A[k - 103]), t, (m, masca(k + 1)))
        T = np.float64([[1, 0, -float(X0(f)) * 2560], [0, 1, 0]]); P[f - F0] = cv2.warpAffine(im.astype(np.float32), T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 255).astype(np.uint8); M[f - F0] = (cv2.warpAffine(m, T, (W, H), flags=cv2.INTER_LINEAR) * 255).clip(0, 255).astype(np.uint8)
    P.flush(); M.flush(); print(a, b, "gata", flush=True)
