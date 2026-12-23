"""Cutia și silueta fiecărui prieten desenat (remotion/src/kids/friends), pentru „Găsește umbra”.

Randează compoziția FriendsSil (siluetele negre pe alb, în poza de repaus) și scrie:
- remotion/src/kids/friends/fit.ts: cutia fiecărui prieten în unitățile desenului (x, y, lățime, înălțime), ca să
  încapă frumos și centrat într-un cartonaș, oricât de înalt ar fi (girafa, struțul) sau de lat (balena);
- remotion/public/kids/3d/friends_sil.png + friends_fit.json: siluetele, din care studio/kids_match.py face măștile
  cu care alege umbrele-momeală (clar diferite de cea bună, dar nu absurd de diferite).
Se rulează din nou doar când se desenează un prieten nou sau se schimbă forma unuia.

  python -m studio.kids_friends_fit
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_parade

ROOT = Path(__file__).resolve().parent.parent
REMOTION = ROOT / "remotion"
PUB = REMOTION / "public"
SIL_PNG = PUB / "kids" / "3d" / "friends_sil.png"
FIT_JSON = PUB / "kids" / "3d" / "friends_fit.json"
FIT_TS = REMOTION / "src" / "kids" / "friends" / "fit.ts"
CELL, COLS = 256, 10  # ca în FriendsSil.tsx
VIEW = (-480, -880, 960, 960)
PAD = 6  # unități de desen în jurul siluetei


def keys() -> list[str]:
    return [f"{c}/{a}" for c in kids_parade.VEC for a, _ in kids_parade.CATS[c]["items"]]


def build() -> dict:
    ks = keys()
    with tempfile.TemporaryDirectory() as tmp:
        pf = Path(tmp) / "props.json"
        pf.write_text(json.dumps({"keys": ks}))
        out = Path(tmp) / "sil.png"
        subprocess.run(["npx", "remotion", "still", "src/index.ts", "FriendsSil", str(out), f"--props={pf}", "--frame=0", "--log=error"],
                       cwd=REMOTION, check=True, timeout=900)
        im = Image.open(out).convert("L")
    rows = (len(ks) + COLS - 1) // COLS
    im = im.crop((0, 0, COLS * CELL, rows * CELL))
    a = np.asarray(im) < 128
    unit = VIEW[2] / CELL
    fit = {}
    for i, k in enumerate(ks):
        c = a[(i // COLS) * CELL:(i // COLS + 1) * CELL, (i % COLS) * CELL:(i % COLS + 1) * CELL]
        ys, xs = np.where(c)
        if not len(xs):
            raise SystemExit(f"silueta lui {k} e goală")
        if xs.min() == 0 or ys.min() == 0 or xs.max() == CELL - 1 or ys.max() == CELL - 1:
            raise SystemExit(f"silueta lui {k} iese din celulă: mărește VIEW în FriendsSil.tsx și aici")
        x0, y0 = VIEW[0] + xs.min() * unit - PAD, VIEW[1] + ys.min() * unit - PAD
        x1, y1 = VIEW[0] + (xs.max() + 1) * unit + PAD, VIEW[1] + (ys.max() + 1) * unit + PAD
        fit[k] = [round(x0), round(y0), round(x1 - x0), round(y1 - y0)]
    SIL_PNG.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.where(a, 0, 255).astype(np.uint8)).convert("1").save(SIL_PNG, optimize=True)
    FIT_JSON.write_text(json.dumps({"cell": CELL, "cols": COLS, "view": VIEW, "keys": ks, "fit": fit}, indent=0))
    body = ",\n".join(f'  "{k}": [{", ".join(map(str, v))}]' for k, v in fit.items())
    FIT_TS.write_text("// Generat de studio/kids_friends_fit.py (nu se editează de mână): cutia fiecărui prieten desenat, în unitățile\n"
                      "// desenului (x, y, lățime, înălțime), din silueta lui în poza de repaus.\n"
                      f"export const FIT: Record<string, [number, number, number, number]> = {{\n{body},\n}};\n")
    return fit


if __name__ == "__main__":
    f = build()
    for k, v in f.items():
        print(k, v)
