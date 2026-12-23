"""Împarte randarea unui clip din Blender pe mai multe calculatoare (.github/workflows/blup-film.yml).

  python randare.py plan DIR              # fizica + lista cadrelor, împărțită în părți (randare.json)
  python randare.py cadre DIR_PLAN OUT I  # randează partea I
  python randare.py lipeste DIR_TOT OUT   # cadrele → un video fără sunet pentru fiecare limbă"""
from __future__ import annotations

import importlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

AICI = Path(__file__).resolve().parent
VOCI = AICI.parent / "remotion" / "public" / "kids" / "v"


def film(c: dict):
    """Modulul filmului din randare.json: tobogan.py, amestec.py…"""
    return importlib.import_module(c.get("film", "tobogan"))


def voci(T, lg: str) -> dict:
    o = {}
    for n in T.VOCI:
        f = VOCI / lg / f"{n}.json"; o.update(json.loads(f.read_text()) if f.exists() else {})
    return o


def plan(d: Path):
    import numpy as np
    c = json.loads((AICI / "randare.json").read_text()); T = film(c); d.mkdir(parents=True, exist_ok=True); np.savez_compressed(d / "bile.npz", **T.simulate()); F = T.frames(c["cadre"]); L = [("x", f) for f in F]
    say = {}
    for lang in c.get("limbi", []):
        say[lang] = T.talk(voci(T, lang))
    # cadrele cu gura care vorbește: câte unul pentru fiecare limbă; restul sunt comune
    vb = sorted({f for s in say.values() for f in s if f in set(F)}); L = [("x", f) for f in F if f not in vb] + [(lg, f) for f in vb for lg in say]; L.sort(key=lambda q: (q[1], q[0]))
    n = len(c["variante"]) if c.get("variante") else min(c["parti"], len(L)); (d / "plan.json").write_text(json.dumps({"c": c, "parti": [L[i::n] for i in range(n)], "vorba": vb})); (d / "parti.json").write_text(json.dumps(list(range(n)))); print(len(L), "cadre în", n, "părți;", len(vb), "cu vorbă")


def cadre(d: Path, out: Path, i: int):
    import faulthandler
    import time

    import numpy as np
    P = json.loads((d / "plan.json").read_text()); c = P["c"]; T = film(c)
    if c.get("variante"): return proba(d, out, i)
    faulthandler.enable()  # dacă Blender cade, jurnalul spune la ce linie
    B = dict(np.load(d / "bile.npz")); out.mkdir(parents=True, exist_ok=True); say = {lg: T.talk(voci(T, lg)) for lg in c.get("limbi", [])}; S = T.Scene(c["w"], c["h"], c["spp"], c.get("dens", 1.0))
    for lg, f in P["parti"][i]: t = time.time(); S.frame(f, B, say.get(lg), c.get("fin", .02)); S.render(out / f"{lg}_{f:04d}.png"); print(f"{lg} {f}: {time.time() - t:.1f} s", flush=True)


def varianta(S, v: str):
    """Setări de încercat pe rând (randare.json: „variante”), ca să știm ce costă timp: fiecare parte ia alta."""
    import bpy
    sc = S.sc; cy = sc.cycles
    for x in v.split("+"):
        if x == "clar": sc.render.use_motion_blur = False
        elif x == "burley":
            for m in bpy.data.materials:
                for nd in (m.node_tree.nodes if m.use_nodes else []):
                    if nd.type == "BSDF_PRINCIPLED": nd.subsurface_method = "BURLEY"
        elif x == "faraarbore": cy.use_light_tree = False
        elif x.startswith("prag"): cy.adaptive_threshold = float(x[4:])
        elif x == "sarituri": cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 3, 1, 1
        elif x == "gi": cy.use_fast_gi = True; cy.fast_gi_method = "REPLACE"; cy.ao_bounces_render = 1
        elif x.startswith("spp"): cy.samples = int(x[3:])
        elif x == "faradof": sc.camera.data.dof.use_dof = False
        elif x == "fararoua": sc.render.use_persistent_data = False
        elif x.startswith("fire"): sc.render.threads = int(x[4:])
        elif x.startswith("lat"): w = int(x[3:]); sc.render.resolution_x, sc.render.resolution_y = w, w * 16 // 9


def proba(d: Path, out: Path, i: int):
    import time

    import numpy as np
    c = json.loads((AICI / "randare.json").read_text()); T = film(c); B = dict(np.load(d / "bile.npz")); v = c["variante"][i]; out.mkdir(parents=True, exist_ok=True); S = T.Scene(c["w"], c["h"], c["spp"], c.get("dens", 1.0)); F = T.frames(c["cadre"]); S.frame(F[0], B, None, c.get("fin", .02)); varianta(S, v); S.render(out / "cald.png"); (out / "cald.png").unlink()
    for f in F: S.frame(f, B, None, c.get("fin", .02)); varianta(S, v); t = time.time(); S.render(out / f"{v}_{f:04d}.png"); print(f"PROBA {v} {f}: {time.time() - t:.1f} s", flush=True)


def lipeste(tot: Path, out: Path):
    P = json.loads(next(tot.rglob("plan.json")).read_text()); out.mkdir(parents=True, exist_ok=True)
    if P["c"].get("variante"): return print("probă de setări: fără film")
    A = {p.stem: p for p in tot.rglob("*_[0-9][0-9][0-9][0-9].png")}; F = sorted({f for q in P["parti"] for _, f in q}); lipsa = []
    for lg in P["c"].get("limbi") or ["x"]:
        t = out / f"_{lg}"; t.mkdir(exist_ok=True)
        for k, f in enumerate(F):
            s = A.get(f"{lg}_{f:04d}") or A.get(f"x_{f:04d}")
            if s: shutil.copy(s, t / f"{k:04d}.png")
            else: lipsa.append((lg, f))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(P["c"].get("fps", 24)), "-i", str(t / "%04d.png"), "-c:v", "libx264", "-preset", "slow", "-crf", "9", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", str(out / f"film_{lg}.mp4")], check=True); shutil.rmtree(t)
    print("cadre lipsă:", lipsa or "niciunul"); sys.exit(1 if lipsa else 0)


if __name__ == "__main__":
    a = sys.argv; {"plan": lambda: plan(Path(a[2])), "cadre": lambda: cadre(Path(a[2]), Path(a[3]), int(a[4])), "lipeste": lambda: lipeste(Path(a[2]), Path(a[3]))}[a[1]]()
