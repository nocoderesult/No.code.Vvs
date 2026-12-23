"""Decupează personajele 3D generate de studio/kids_art.py (fundal gri/alb → transparent) și pregătește fundalurile
pentru Remotion. Rezultatul intră în remotion/public/kids/3d/ plus un index (art.json) cu mărimea și culoarea fiecăruia.

  python -m studio.kids_cutout ALES.json        # {"ferma/cow": "/cale/cow__12.jpg", "bg/ferma": "/cale/ferma__9.jpg", ...}

Se rulează local, cu rembg (modelul isnet-general-use), o singură dată pe personaj: imaginile decupate rămân în proiect,
deci randarea pe GitHub Actions nu mai are nevoie de modele."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "remotion" / "public" / "kids" / "3d"
INDEX = DEST / "art.json"
MAX_H = 760  # cât e nevoie pentru un personaj de ~650 px pe ecran
BG_SIZE = (1080, 1920)

_session = None


def _rembg(im: Image.Image) -> Image.Image:
    global _session
    from rembg import new_session, remove

    if _session is None:
        _session = new_session("isnet-general-use")
    return remove(im, session=_session)


def _largest(alpha: np.ndarray) -> np.ndarray:
    """Păstrează doar personajul (cea mai mare pată), fără frunzele sau bucățile care plutesc pe lângă el."""
    from scipy import ndimage

    lab, n = ndimage.label(alpha > 40)
    if n <= 1:
        return alpha
    sizes = ndimage.sum(np.ones_like(alpha), lab, range(1, n + 1))
    main = 1 + int(np.argmax(sizes))
    keep = lab == main
    # bucățile lipite de personaj (de ex. o codiță subțire) rămân: se unesc după o mică dilatare
    grown = ndimage.binary_dilation(keep, iterations=6)
    for k in range(1, n + 1):
        if k != main and (grown & (lab == k)).any():
            keep |= lab == k
    keep = ndimage.binary_dilation(keep, iterations=2)
    return np.where(keep, alpha, 0).astype(np.uint8)


def color_of(rgba: Image.Image) -> str:
    a = np.asarray(rgba.resize((64, 64)), dtype=float)
    m = a[:, :, 3] > 160
    if not m.any():
        return "#FFD93B"
    px = a[:, :, :3][m]
    # culoarea „vie” a personajului, nu albul ochilor sau negrul pupilelor
    sat = px.max(axis=1) - px.min(axis=1)
    sel = px[sat >= np.percentile(sat, 60)] if len(px) > 20 else px
    r, g, b = sel.mean(axis=0)
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"


def cut(src: Path, dst: Path) -> dict:
    im = Image.open(src).convert("RGB")
    out = _rembg(im)
    a = np.asarray(out)
    alpha = _largest(a[:, :, 3])
    rgba = np.dstack([a[:, :, :3], alpha])
    ys, xs = np.nonzero(alpha > 24)
    pad = 6
    y0, y1 = max(0, ys.min() - pad), min(alpha.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(alpha.shape[1], xs.max() + pad + 1)
    res = Image.fromarray(rgba[y0:y1, x0:x1], "RGBA")
    if res.height > MAX_H:
        res = res.resize((round(res.width * MAX_H / res.height), MAX_H), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    res.save(dst, "WEBP", quality=92, method=6)  # cu transparență, de ~6 ori mai mică decât PNG
    return {"w": res.width, "h": res.height, "color": color_of(res)}


def background(src: Path, dst: Path) -> dict:
    im = Image.open(src).convert("RGB")
    W, H = BG_SIZE
    k = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    left, top = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((left, top, left + W, top + H)).filter(ImageFilter.UnsharpMask(radius=2, percent=40, threshold=2))
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, quality=90, optimize=True, progressive=True)
    return {"w": W, "h": H}


def main(pick_file: str) -> None:
    pick = json.loads(Path(pick_file).read_text())
    index = json.loads(INDEX.read_text()) if INDEX.exists() else {}
    for key, src in pick.items():
        src = Path(src)
        if key.startswith("bg/"):
            dst = DEST / f"{key}.jpg"
            info = background(src, dst)
        else:
            dst = DEST / f"{key}.webp"
            info = cut(src, dst)
        index[key] = {"img": str(dst.relative_to(DEST.parent.parent)), **info, "src": src.name}
        print(key, index[key], flush=True)
    INDEX.write_text(json.dumps(dict(sorted(index.items())), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
