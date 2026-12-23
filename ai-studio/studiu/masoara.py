"""Măsoară clipurile dintr-un dosar: durată, tăieturi, mișcare, sunet, plus foaia de cadre (8 din primele 4 secunde, 8 din rest).

  python masoara.py DOSAR_MP4 DOSAR_FOI REZULTAT.json [--procese 4]
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W, H, FPS = 108, 192, 10      # citirea mică, pentru cifre
FW, FH = 162, 288             # un cadru pe foaie


def cadre(f: Path, w: int, h: int, fps: float, extra: str = "") -> np.ndarray:
    vf = f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=decrease:flags=area,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2{extra}"
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-i", str(f), "-an", "-vf", vf, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)


def unul(f: Path, foi: Path) -> dict:
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True, text=True).stdout or "{}")
    if not p.get("streams"):
        return {"id": f.stem, "eroare": "nu se deschide"}
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    dur = float(p["format"]["duration"])
    out = {"id": f.stem, "durata": round(dur, 2), "w": v["width"], "h": v["height"], "sunet": any(s["codec_type"] == "audio" for s in p["streams"])}
    F = cadre(f, FW, FH, FPS)   # o singură citire: din ea ies și cifrele, și foaia
    if len(F) < 5:
        return {**out, "eroare": "prea scurt"}
    m = F[:, ::2, ::2].astype(np.float32).mean(3)
    d = np.abs(np.diff(m, axis=0)).mean((1, 2))
    # tăietură = imaginea se schimbă brusc peste tot, mult peste mișcarea din jur
    q = np.abs(np.diff(m, axis=0)).reshape(len(m) - 1, 144 // 12, 12, 81 // 9, 9).mean((2, 4))
    larg = (q > 14).mean((1, 2))
    med = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))])
    t = np.flatnonzero((larg > .55) & (d > 2.2 * np.maximum(med, 1.5)))
    t = [int(x) for i, x in enumerate(t) if i == 0 or x - t[i - 1] > 2]
    out |= {"taieturi": len(t), "taieturi_pe_10s": round(len(t) / dur * 10, 2), "prima_taietura": round((t[0] + 1) / FPS, 1) if t else None,
            "miscare": round(float(d.mean()), 2), "miscare_2s": round(float(d[:20].mean()), 2), "lumina": round(float(m.mean())), "lumina_0": round(float(m[0].mean()))}
    if out["sunet"]:
        e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        x = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
        out["lufs"] = float(x[-1]) if x else None
    n = len(F)
    t0 = [0, 5, 10, 15, 20, 25, 30, 40]
    rest = np.linspace(50, n - 1, 8).astype(int).tolist() if n > 60 else np.linspace(min(45, n - 1), n - 1, 8).astype(int).tolist()
    foaie = Image.new("RGB", (8 * (FW + 4), 2 * (FH + 4)), (70, 70, 70))
    for k, i in enumerate(t0 + rest):
        i = min(i, n - 1)
        im = Image.fromarray(F[i]); dr = ImageDraw.Draw(im); dr.rectangle((0, 0, 34, 12), fill=(0, 0, 0)); dr.text((2, 0), f"{i / FPS:.1f}s", fill=(255, 255, 0))
        foaie.paste(im, ((k % 8) * (FW + 4), (k // 8) * (FH + 4)))
    foaie.save(foi / f"{f.stem}.jpg", quality=82)
    return out


def main() -> int:
    d, foi, rez = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    k = int(sys.argv[sys.argv.index("--procese") + 1]) if "--procese" in sys.argv else 4
    foi.mkdir(parents=True, exist_ok=True)
    gata = json.loads(rez.read_text()) if rez.exists() else {}
    de = [f for f in sorted(d.glob("*.mp4")) if f.stem not in gata]
    with ThreadPoolExecutor(k) as ex:
        for i, r in enumerate(ex.map(lambda f: unul(f, foi), de), 1):
            gata[r["id"]] = r
            if i % 20 == 0:
                rez.write_text(json.dumps(gata))
    rez.write_text(json.dumps(gata))
    print(f"{len(de)} clipuri măsurate, {sum('eroare' in v for v in gata.values())} cu eroare")
    return 0


if __name__ == "__main__":
    sys.exit(main())
