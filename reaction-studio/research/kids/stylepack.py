"""Style pack măsurat din clipuri de referință (metoda taste-distillation): culoare pe zone de luminozitate
(mediană + MAD), contrast = abaterea standard a L*, procent de fundal, paletă (k-means în Lab), ritmul tăieturilor
cu prag adaptiv, plus primele 2 secunde (cârligul). Folosire: python stylepack.py <gen> <video...>"""
import cv2, json, sys, subprocess, numpy as np
from pathlib import Path
from sklearn.cluster import KMeans

ZONES = [0, 15, 35, 55, 75, 100]
W = 270

def lab(f):
    x = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)
    return x[..., 0] * 100 / 255, x[..., 1] - 128, x[..., 2] - 128

def scan(path):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    prev_g = prev_h = None
    scores, samples, i = [], [], 0
    step = max(1, int(round(fps / 2)))
    while True:
        ok, f = cap.read()
        if not ok:
            break
        h = int(f.shape[0] * W / f.shape[1])
        s = cv2.resize(f, (W, h), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(cv2.resize(s, (64, int(64 * h / W))), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1, 2], None, [16, 4, 4], [0, 180, 0, 256, 0, 256])
        hist = cv2.normalize(hist, hist).flatten()
        if prev_g is not None:
            d1 = float(np.mean(np.abs(g - prev_g)))
            d2 = float(cv2.compareHist(prev_h, hist, cv2.HISTCMP_BHATTACHARYYA))
            scores.append(0.5 * min(1, d1 * 4) + 0.5 * d2)
        else:
            scores.append(0.0)
        prev_g, prev_h = g, hist
        if i % step == 0:
            samples.append(s)
        i += 1
    cap.release()
    return fps, i, np.array(scores), samples

def cuts_at(scores, thr, gap):
    c = []
    for k in range(1, len(scores) - 1):
        if scores[k] >= thr and scores[k] >= scores[k - 1] and scores[k] >= scores[k + 1]:
            if not c or k - c[-1] > gap:
                c.append(k)
    return c

def cadence(scores, fps, n):
    mins = n / fps / 60
    gap = int(fps * 0.25)
    sets = {t: cuts_at(scores, t, gap) for t in [0.6, 0.5, 0.42, 0.35, 0.3, 0.25, 0.2, 0.15]}
    ok = [t for t, c in sets.items() if len(c) / max(mins, 1e-6) <= 100]
    sens = min(ok)
    ref = sets[sens]
    pick = sens
    for t in sorted(ok, reverse=True):
        got = sum(1 for r in ref if any(abs(r - x) <= 2 for x in sets[t]))
        if not ref or got / len(ref) >= 0.9:
            pick = t
            break
    c = sets[pick]
    bounds = [0] + c + [n]
    shots = [(b - a) / fps for a, b in zip(bounds, bounds[1:]) if b > a]
    return pick, [round(x / fps, 3) for x in c], shots

def static_text_mask(samples):
    # textul ars în imagine: muchii care persistă în cadrul median temporal
    med = np.median(np.stack(samples[: min(len(samples), 60)]), axis=0).astype(np.uint8)
    e = cv2.Canny(cv2.cvtColor(med, cv2.COLOR_BGR2GRAY), 80, 200)
    m = cv2.dilate(e, np.ones((7, 7), np.uint8)) > 0
    # benzile negre (letterbox): rânduri/coloane care nu se aprind niciodată
    mx = np.max(np.stack([cv2.cvtColor(s, cv2.COLOR_BGR2GRAY) for s in samples]), axis=0)
    rows = mx.max(axis=1) < 12
    cols = mx.max(axis=0) < 12
    m[rows, :] = True
    m[:, cols] = True
    return m

def measure(paths):
    allL, allA, allB, per, shots_all, first2 = [], [], [], [], [], []
    stills = []
    for p in paths:
        fps, n, scores, samples = scan(p)
        if n < 10 or not samples:
            continue
        thr, cuts, shots = cadence(scores, fps, n)
        mask = static_text_mask(samples)
        Ls, As, Bs = [], [], []
        for s in samples:
            L, A, B = lab(s)
            keep = ~mask
            Ls.append(L[keep]); As.append(A[keep]); Bs.append(B[keep])
        L = np.concatenate(Ls); A = np.concatenate(As); B = np.concatenate(Bs)
        allL.append(L); allA.append(A); allB.append(B)
        dur = n / fps
        per.append({"file": Path(p).name, "dur": round(dur, 2), "fps": round(fps, 2), "threshold": thr, "cuts": len(cuts),
                    "cuts_per_min": round(len(cuts) / (dur / 60), 1), "median_shot": round(float(np.median(shots)), 2),
                    "cuts_first_2s": sum(1 for c in cuts if c <= 2.0), "masked_text_pct": round(float(mask.mean() * 100), 1)})
        shots_all += shots
        first2.append(float(np.mean(scores[: int(fps * 2)])) if n > fps * 2 else 0)
        # cadre pentru stills: mijlocul celor mai lungi 2 planuri
        bounds = [0] + [int(c * fps) for c in cuts] + [n]
        segs = sorted(zip(bounds, bounds[1:]), key=lambda ab: -(ab[1] - ab[0]))[:2]
        for a, b in segs:
            stills.append((p, (a + b) / 2 / fps))
    L = np.concatenate(allL); A = np.concatenate(allA); B = np.concatenate(allB)
    C = np.hypot(A, B)
    zones = []
    for lo, hi in zip(ZONES, ZONES[1:]):
        m = (L >= lo) & (L < hi)
        if m.sum() < 100:
            zones.append({"L": [lo, hi], "share": round(float(m.mean() * 100), 1)})
            continue
        a, b = A[m], B[m]
        zones.append({"L": [lo, hi], "share": round(float(m.mean() * 100), 1),
                      "a_med": round(float(np.median(a)), 2), "a_mad": round(float(np.median(np.abs(a - np.median(a)))), 2),
                      "b_med": round(float(np.median(b)), 2), "b_mad": round(float(np.median(np.abs(b - np.median(b)))), 2),
                      "chroma_med": round(float(np.median(C[m])), 2)})
    grade = {"zones": zones, "contrast_Lstd": round(float(L.std()), 2), "L_median": round(float(np.median(L)), 2),
             "background_pct_L_below_10": round(float((L < 10).mean() * 100), 2), "chroma_median": round(float(np.median(C)), 2),
             "chroma_p90": round(float(np.percentile(C, 90)), 2)}
    idx = np.random.default_rng(0).choice(len(L), size=min(60000, len(L)), replace=False)
    X = np.stack([L[idx], A[idx], B[idx]], 1)
    km = KMeans(n_clusters=10, n_init=4, random_state=0).fit(X)
    w = np.bincount(km.labels_, minlength=10) / len(idx)
    pal = []
    for k in np.argsort(-w):
        l, a, b = km.cluster_centers_[k]
        px = np.uint8([[[l * 255 / 100, a + 128, b + 128]]])
        bgr = cv2.cvtColor(px, cv2.COLOR_LAB2BGR)[0, 0]
        pal.append({"hex": "#%02X%02X%02X" % (bgr[2], bgr[1], bgr[0]), "share": round(float(w[k] * 100), 1), "L": round(float(l), 1)})
    sh = np.array(shots_all)
    cad = {"per_clip": per, "median_shot_s": round(float(np.median(sh)), 2), "p25_shot_s": round(float(np.percentile(sh, 25)), 2),
           "p75_shot_s": round(float(np.percentile(sh, 75)), 2), "cuts_per_min_median": float(np.median([c["cuts_per_min"] for c in per])),
           "cuts_first_2s_mean": round(float(np.mean([c["cuts_first_2s"] for c in per])), 2),
           "shot_hist_s": {f"{a}-{b}": int(((sh >= a) & (sh < b)).sum()) for a, b in [(0, 0.5), (0.5, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 999)]}}
    return grade, cad, pal, stills

def write_lut(grade, path, size=33):
    # LUT 33³: împinge cromatica fiecărei zone L* spre mediana măsurată (offset, nu afin)
    zc = [((z["L"][0] + z["L"][1]) / 2, z.get("a_med", 0), z.get("b_med", 0)) for z in grade["zones"]]
    xs = np.array([c[0] for c in zc]); ao = np.array([c[1] for c in zc]); bo = np.array([c[2] for c in zc])
    lines = [f"LUT_3D_SIZE {size}"]
    g = np.linspace(0, 1, size)
    for bl in g:
        for gr in g:
            for r in g:
                px = np.uint8([[[bl * 255, gr * 255, r * 255]]])
                l, a, b = cv2.cvtColor(px, cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)
                Lv = l * 100 / 255
                a2 = a + 0.5 * np.interp(Lv, xs, ao)
                b2 = b + 0.5 * np.interp(Lv, xs, bo)
                o = cv2.cvtColor(np.uint8([[[l, np.clip(a2, 0, 255), np.clip(b2, 0, 255)]]]), cv2.COLOR_LAB2BGR)[0, 0] / 255
                lines.append(f"{o[2]:.5f} {o[1]:.5f} {o[0]:.5f}")
    Path(path).write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    gen, vids = sys.argv[1], sys.argv[2:]
    out = Path(__file__).parent / "stylepack" / gen
    (out / "stills").mkdir(parents=True, exist_ok=True)
    grade, cad, pal, stills = measure(vids)
    json.dump(grade, open(out / "grade.json", "w"), indent=1)
    json.dump(cad, open(out / "cadence.json", "w"), indent=1)
    json.dump(pal, open(out / "palette.json", "w"), indent=1)
    for k, (p, t) in enumerate(stills[:16]):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(p), "-frames:v", "1", str(out / "stills" / f"s{k:02d}.jpg")])
    write_lut(grade, out / "look.cube")
    json.dump({"genre": gen, "references": [Path(v).name for v in vids], "files": ["grade.json", "cadence.json", "palette.json", "look.cube", "stills/"]},
              open(out / "pack.json", "w"), indent=1)
    print(json.dumps({"grade": grade, "cadence": {k: v for k, v in cad.items() if k != "per_clip"}, "palette": pal}, indent=1))
