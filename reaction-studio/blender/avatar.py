"""Poza de profil a conturilor: fața lui Blup din filme, mare, cu gura până la urechi, pe un fond viu, ca să se recunoască și la
44 de pixeli, în cerculețul de lângă comentarii.

  python avatar.py OUT.png [--w 1080 --spp 24 --fond galben|turcoaz|bleu]"""
from __future__ import annotations

import argparse
import math
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
VAZ, MIJ, CAM = 2.50, 1.03, (0.0, -11.0, 1.55)  # câte unități se văd; mijlocul imaginii; camera
FOND = {"galben": ((255, 222, 60), (255, 176, 0)), "turcoaz": ((96, 232, 226), (0, 158, 178)), "bleu": ((120, 212, 255), (22, 118, 240))}  # mijloc, margine


def fond(w: int, cul: str):
    """Raze largi, abia văzute, pe o culoare care se închide spre margini."""
    from PIL import Image
    y, x = (np.mgrid[0:w, 0:w] - w / 2 + .5) / (w / 2); r, a = np.hypot(x, y + .1), np.arctan2(y + .1, x); m, e = (np.array(c, float) for c in FOND[cul]); k = np.clip(r / 1.25, 0, 1)[..., None] ** 1.3
    raza = np.clip(.5 + 3.2 * np.cos(a * 9 + .35) * np.clip(r, .05, 1), 0, 1)[..., None]; return Image.fromarray(np.clip(m * (1 - k) + e * k + raza * 13, 0, 255).astype(np.uint8), "RGB")


def render(out: Path, w: int, spp: int, cul: str, vox=.014, fire=4):
    import blup as B
    import bpy
    import lume as L
    from PIL import Image, ImageFilter
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; c = sc.collection; L.sky(sc, .55); L.light(sc, c, "SUN", 3.6, (-5, -8, 9.5), (0, 0, 0), col=(1, .90, .80), angle=.12)
    b = B.Blup(c); b.colour("roz"); b.pose(B.Pose(open=1.10, width=1.14, smile=1.0, brow=.45, blush=1.0, armL=.12, armR=.12, look=(0, .02), pupil=1.12), vox)
    m = next(n for n in b.mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); m.inputs["Coat Weight"].default_value = .0; m.inputs["Roughness"].default_value = .42; m.inputs["Specular IOR Level"].default_value = .22  # fără pete de cer pe obraz
    k = L.key(sc, c, [*b.parts.values(), *b.eyes], 330); k.data.size = 3.0; L.aim(k, (-2.3, -5.6, 3.7), (0, -.4, 1.0)); k2 = L.key(sc, c, [*b.parts.values(), *b.eyes], 120); k2.data.color = (1, .80, .74); k2.data.size = 4.0; L.aim(k2, (4.2, -4.6, 1.2), (.5, -.3, .9))  # umple umbra din dreapta
    L.setup(sc, w, w, spp, threads=fire); L.camera(sc, CAM, (0, 0, MIJ)); sc.camera.data.lens = 36 * math.dist(CAM, (0, 0, MIJ)) / VAZ
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; p = out.with_suffix(".fara.png"); sc.render.filepath = str(p); bpy.ops.render.render(write_still=True)
    im = Image.open(p).convert("RGBA"); u = Image.new("RGBA", im.size, (90, 30, 60, 0)); u.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(w / 36)).point(lambda v: int(v * .34))); o = fond(w, cul).convert("RGBA")
    o.alpha_composite(u, (0, 0)); o.alpha_composite(im); o.convert("RGB").save(out); p.unlink(); print(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--spp", type=int, default=24); ap.add_argument("--fond", default="galben", choices=list(FOND)); ap.add_argument("--vox", type=float, default=.014); a = ap.parse_args()
    render(Path(a.out).resolve(), a.w, a.spp, a.fond, a.vox)
