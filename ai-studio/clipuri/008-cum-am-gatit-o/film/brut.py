"""brut.py K N → filmarea netratată, cu aceeași încadrare și aceeași mișcare de cameră ca în clipul 007 (cadrele clipului: 60–119 foc, 120–164 cuțit, 180–230 plită, 240–299 sos)"""
import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
import sys, math, cv2, numpy as np
import baza as B, sc_taie as TA, sc_culoare as CU, sc_sos as SO
W, H = 1080, 1920; D = ATELIER + "/cei20/cumam/brut/"; k0, n0 = int(sys.argv[1]), int(sys.argv[2])
def lin(y, a, b): t = np.clip((y - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
YY = np.arange(H, dtype=np.float32)
def umple(im, y0, h, blur, jos, umbra=None):
    """filmarea mai scurtă decât cadrul: marginile continuă ca în reclamă (oglindite, foarte neclare), iar sus cad în umbră"""
    im = im.astype(np.float32); o = np.zeros((H, W, 3), np.float32); o[y0:y0 + h] = im; m = H - y0 - h; y1 = y0 + h
    o[:y0] = cv2.resize(im[:y0][::-1], (W, y0)); o[y1:] = cv2.resize(im[h - m // jos - 2:h - 2][::-1], (W, m), interpolation=cv2.INTER_LINEAR)
    z = cv2.resize(cv2.GaussianBlur(cv2.resize(o, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), blur / 4), (W, H), interpolation=cv2.INTER_CUBIC)
    k = np.maximum(1 - lin(YY, y0 - 5, y0 + 150), lin(YY, y1 - (230 if jos == 2 else 60), y1 + 10))[:, None, None]; o = o * (1 - k) + z * k
    if umbra: o *= (.05 + .95 * lin(YY, *umbra))[:, None, None]
    return np.clip(o, 0, 255).astype(np.uint8)
def brut(f):
    if 60 <= f < 120:
        n = f - 60; im = B.film("foc_b")[min(n, 82)]; t = n / 30; z = 1.06 + 0.05 * t; o = cv2.warpAffine(np.ascontiguousarray(im), np.float64([[z / 1.25, 0, 540 - 500 * z], [0, z / 1.25, 930 - 985 * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        return o, (1.0, 0, 0, 0, 540, 1000)
    if 120 <= f < 180:
        h = int(round(1440 * TA.K)); o = umple(cv2.resize(np.ascontiguousarray(B.film("taie")[TA.sursa(f)]), (W, h), interpolation=cv2.INTER_AREA), TA.YF, h, 20, 2); dx, dy, r = B.scutura(f, [(120, 1.0), (135, 0.8), (150, 0.9), (165, 1.25)], amp=13); j = max(0, (f - 120) // 15)
        return o, (1.0 + 0.010 * j + 0.0006 * (f - 120) + 0.035 * math.exp(-(f - TA.LOV[min(j, 3)]) / 3.2), dx, dy, r, 540, 960)
    if 180 <= f < 240:
        o = umple(np.ascontiguousarray(B.film("culoare")[min(71, f - 168)]), CU.Y0, 1440, 40, 1, (70, 430)); t = f - CU.BATE; dx, dy, r = B.scutura(f, [(180, 0.45), (195, 1.5), (210, 0.5), (225, 0.4)])
        return o, (1.010 + 0.0005 * (f - 168) + (0.045 * math.exp(-t / 3.5) if t >= 0 else 0), dx, dy, r, 540, 1000)
    im = B.film("sos")[min(64, max(0, f - 240 + 2))][SO.OY:SO.OY + H, SO.OX:SO.OX + W]; o = np.zeros((H, W, 3), np.uint8); o[:im.shape[0]] = im
    if im.shape[0] < H: o[im.shape[0]:] = im[-1:]
    dx, dy, r = B.scutura(f, [(248, 0.2), (255, 0.25), (262, 0.25), (270, 0.5)], amp=10); return o, (1.0 + 0.0011 * (f - 240), dx, dy, r, 540, 1150)
if __name__ == "__main__":
    L = [*range(120, 240)][k0::n0]
    for f in L: o, c = brut(f); cv2.imwrite(D + f"{f:04d}.jpg", np.clip(B.camera(o.astype(np.float32), *c), 0, 255).astype(np.uint8), [1, 95])
    print("gata", len(L))
