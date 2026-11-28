"""Analiza clipurilor: tăieturi de scenă, mișcare și sunet → cel mai bun moment din fiecare scenă.

Merge și pe compilații lungi („100 construction fails”): fiecare scenă devine un clip separat.
Pentru fiecare video face și o foaie de contact (JPG) pe care Claude o poate privi ca să aleagă reacția.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .character import font
from .util import ROOT, Library, data_dir, log, probe, run

AN_FPS = 10


def _cuts(path: Path, thr: float) -> list[float]:
    r = run(["ffmpeg", "-v", "info", "-i", str(path), "-an", "-vf",
             f"scale=160:-2,select='gt(scene,{thr})',showinfo", "-f", "null", "-"], timeout=1800)
    cuts = []
    for line in r.stderr.splitlines():
        if "showinfo" in line and "pts_time:" in line:
            try:
                cuts.append(float(line.split("pts_time:")[1].split()[0]))
            except ValueError:
                pass
    return cuts


def _motion(path: Path) -> np.ndarray:
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-an", "-vf",
                        f"fps={AN_FPS},scale=96:96,format=gray", "-f", "rawvideo", "-"], capture_output=True, timeout=1800)
    fr = np.frombuffer(p.stdout, np.uint8)
    n = len(fr) // (96 * 96)
    if n < 2:
        return np.zeros(1)
    fr = fr[: n * 96 * 96].reshape(n, 96, 96).astype(np.float32)
    m = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    return np.concatenate([[m[0]], m])


def _loudness(path: Path, n: int) -> np.ndarray:
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                       capture_output=True, timeout=1800)
    a = np.frombuffer(p.stdout, "<i2").astype(np.float32) / 32768
    if len(a) == 0:
        return np.zeros(n)
    hop = 8000 // AN_FPS
    k = len(a) // hop
    rms = np.sqrt((a[: k * hop].reshape(k, hop) ** 2).mean(axis=1) + 1e-9)
    out = np.zeros(n)
    out[: min(n, k)] = rms[: min(n, k)]
    return out


def _z(x: np.ndarray) -> np.ndarray:
    sd = x.std()
    return (x - np.median(x)) / (sd if sd > 1e-6 else 1.0)


def _smooth(x: np.ndarray, k: int = 3) -> np.ndarray:
    if len(x) < k:
        return x
    return np.convolve(x, np.ones(k) / k, mode="same")


def analyze(path: Path, cfg: dict) -> dict:
    sc = cfg.get("scan", {})
    info = probe(path)
    dur = info["duration"]
    cuts = [c for c in _cuts(path, sc.get("scene_threshold", 0.27)) if 0.4 < c < dur - 0.4]
    motion = _motion(path)
    n = len(motion)
    loud = _loudness(path, n)
    sig = _smooth(_z(motion) + 0.6 * _z(loud), 3)

    bounds = [0.0] + cuts + [dur]
    shots = []
    min_len, clip_max = sc.get("min_shot", 1.2), sc.get("clip_max", 4.5)
    for a, b in zip(bounds, bounds[1:]):
        if b - a < min_len:
            continue
        # primele/ultimele 0,2 s ale scenei conțin chiar tăietura → nu contează la vârf/activitate
        i0, i1 = int(a * AN_FPS) + 2, max(int(b * AN_FPS) - 1, int(a * AN_FPS) + 3)
        seg, mot = sig[i0:i1], motion[i0:i1]
        if len(seg) == 0:
            continue
        pk = int(np.argmax(seg))
        peak = i0 / AN_FPS + pk / AN_FPS
        spike = float(seg.max() - np.median(seg))
        activity = float(mot.mean())
        # fereastra: build-up înainte de vârf, puțin după
        pre, post = clip_max * 0.72, clip_max * 0.28
        start = max(a, peak - pre)
        end = min(b, peak + post)
        if end - start < min(clip_max, b - a) - 0.05:
            if start == a:
                end = min(b, a + clip_max)
            else:
                start = max(a, b - clip_max)
        shots.append({
            "start": round(start, 2), "end": round(end, 2), "peak": round(peak, 2),
            "shot": [round(a, 2), round(b, 2)], "spike": round(spike, 3), "activity": round(activity, 2),
            "score": round(float(seg.max()) + 0.5 * spike, 3),
        })
    # scenele foarte statice (ecrane cu text, oameni care vorbesc) primesc scor mic
    if shots:
        acts = np.array([s["activity"] for s in shots])
        thr = max(1.5, float(np.median(acts)) * 0.45) if len(shots) > 2 else 1.5
        for s in shots:
            if s["activity"] < thr:
                s["score"] = round(s["score"] - 3, 3)
                s["static"] = True
    shots.sort(key=lambda s: -s["score"])
    return {"duration": dur, "w": info["w"], "h": info["h"], "has_audio": info["has_audio"], "shots": shots}


def contact_sheet(path: Path, shots: list[dict], out: Path, max_rows: int = 24):
    rows = shots[:max_rows]
    tw, th = 180, 320
    pad = 40
    sheet = Image.new("RGB", (tw * 3 + 260, max(1, len(rows)) * (th + pad)), (18, 18, 22))
    d = ImageDraw.Draw(sheet)
    f = font(22)
    tmp = out.with_suffix(".frame.jpg")
    for r, s in enumerate(rows):
        y = r * (th + pad)
        times = [s["start"], s["peak"], max(s["start"], s["end"] - 0.15)]
        for c, t in enumerate(times):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1",
                            "-vf", f"scale={tw}:{th}:force_original_aspect_ratio=decrease,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2",
                            str(tmp)], capture_output=True)
            if tmp.exists():
                sheet.paste(Image.open(tmp).convert("RGB"), (c * tw, y))
        d.text((3 * tw + 12, y + 10), f"#{r}", font=font(40), fill=(255, 210, 60))
        d.text((3 * tw + 12, y + 70), f"{s['start']:.1f}–{s['end']:.1f}s", font=f, fill=(235, 235, 235))
        d.text((3 * tw + 12, y + 104), f"vârf {s['peak']:.1f}s", font=f, fill=(235, 235, 235))
        d.text((3 * tw + 12, y + 138), f"scor {s['score']:.2f}", font=f, fill=(160, 220, 160))
        if s.get("static"):
            d.text((3 * tw + 12, y + 172), "static", font=f, fill=(240, 120, 120))
        d.text((8, y + th + 6), "început · vârf · final", font=font(18), fill=(150, 150, 150))
    tmp.unlink(missing_ok=True)
    sheet.save(out, quality=85)


def scan(cfg: dict, ids: list[str] | None = None, force: bool = False) -> int:
    lib = Library(cfg)
    outdir = data_dir(cfg, "scan")
    todo = [lib.items[i] for i in ids] if ids else lib.by_status("downloaded") + (lib.by_status("scanned") if force else [])
    n = 0
    for it in todo:
        path = ROOT / it["path"]
        if not path.exists():
            it["status"] = "failed"
            continue
        log(f"  analizez {it['id']} ({it.get('title', '')[:50]})")
        res = analyze(path, cfg)
        (outdir / f"{it['id']}.json").write_text(json.dumps(res, indent=1))
        contact_sheet(path, res["shots"], outdir / f"{it['id']}.jpg")
        it.update(status="scanned", shots=res["shots"], duration=res["duration"], has_audio=res["has_audio"],
                  sheet=str((outdir / f"{it['id']}.jpg").relative_to(ROOT)))
        n += 1
        lib.save()
    lib.save()
    log(f"Analizate: {n}")
    return n
