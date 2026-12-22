"""Filmele lui Blup pe lat (1920×1080), pentru clipurile lungi de pe YouTube, adică pentru televizor. Aceleași scene, aceeași
mișcare; doar camera e mai aproape și cadrul mai larg (lume.LAT). Mai multe filme într-o singură rulare
(.github/workflows/blup-lat.yml), după lat.json:

  {"filme": {"brad": {"cadre": "0:444:1"}, …}, "lat": [1.42, 0], "w": 1920, "h": 1080, "spp": 10, "fin": 0.02, "pe_parte": 34,
   "limbi": ["ro", "en"], "fps": 24}

  python lat.py plan DIR                    # fizica și cadrele fiecărui film, împărțite în părți
  python lat.py cadre DIR_PLAN OUT I        # randează partea I
  python lat.py lipeste DIR_TOT OUT FILM    # cadrele unui film → film_ro.mp4, film_en.mp4 (fără sunet)
  python lat.py proba FILM CADRE OUT [W H SPP]   # câteva cadre, local"""
from __future__ import annotations

import importlib
import json
import math
import sys
from pathlib import Path

import randare as R

AICI = Path(__file__).resolve().parent


def film(nume: str, lat):
    """Modulul filmului, cu camera pusă pe lat (are nevoie de bpy; la „plan” nu e instalat)."""
    import lume
    lume.LAT = tuple(lat); return importlib.import_module(nume)


def plan(d: Path):
    import numpy as np
    c = json.loads((AICI / "lat.json").read_text()); d.mkdir(parents=True, exist_ok=True); parti = []; vorba = {}
    for nume, q in c["filme"].items():
        T = importlib.import_module(nume); np.savez_compressed(d / f"bile_{nume}.npz", **T.simulate()); F = T.frames(q["cadre"]); say = {lg: T.talk(R.voci(T, lg)) for lg in c["limbi"]}
        vb = sorted({f for s in say.values() for f in s if f in set(F)}); vorba[nume] = vb; L = [("x", f) for f in F if f not in vb] + [(lg, f) for f in vb for lg in say]; L.sort(key=lambda z: (z[1], z[0]))
        n = max(1, math.ceil(len(L) / c["pe_parte"])); parti += [dict(film=nume, cadre=L[i::n]) for i in range(n)]; print(nume, len(L), "cadre în", n, "părți")
    (d / "plan.json").write_text(json.dumps(dict(c=c, parti=parti, vorba=vorba))); (d / "parti.json").write_text(json.dumps([dict(i=i, film=p["film"]) for i, p in enumerate(parti)])); (d / "filme.json").write_text(json.dumps(list(c["filme"])))
    assert len(parti) <= 256, "GitHub acceptă cel mult 256 de părți într-o rulare"


def cadre(d: Path, out: Path, i: int):
    import time

    import numpy as np
    P = json.loads((d / "plan.json").read_text()); c, p = P["c"], P["parti"][i]; q = c["filme"][p["film"]]; T = film(p["film"], q.get("lat", c["lat"])); B = dict(np.load(d / f"bile_{p['film']}.npz")); o = out / p["film"]; o.mkdir(parents=True, exist_ok=True)
    say = {lg: T.talk(R.voci(T, lg)) for lg in c["limbi"]}; S = T.Scene(c["w"], c["h"], c["spp"], c.get("dens", 1.0))
    for lg, f in p["cadre"]: t = time.time(); S.frame(f, B, say.get(lg), c.get("fin", .02)); S.render(o / f"{lg}_{f:04d}.png"); print(f"{p['film']} {lg} {f}: {time.time() - t:.1f} s", flush=True)


def lipeste(tot: Path, out: Path, nume: str):
    import shutil
    import subprocess
    P = json.loads(next(tot.rglob("plan.json")).read_text()); c = P["c"]; out.mkdir(parents=True, exist_ok=True); A = {p.stem: p for p in tot.rglob(f"{nume}/*_[0-9][0-9][0-9][0-9].png")}; F = sorted({f for q in P["parti"] if q["film"] == nume for _, f in q["cadre"]}); lipsa = []
    for lg in c["limbi"]:
        t = out / f"_{lg}"; t.mkdir(exist_ok=True)
        for k, f in enumerate(F):
            s = A.get(f"{lg}_{f:04d}") or A.get(f"x_{f:04d}")
            if s: shutil.copy(s, t / f"{k:04d}.png")
            else: lipsa.append((lg, f))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(c.get("fps", 24)), "-i", str(t / "%04d.png"), "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", str(out / f"film_{lg}.mp4")], check=True); shutil.rmtree(t)
    print(nume, len(F), "cadre; lipsă:", lipsa or "niciunul"); sys.exit(1 if lipsa else 0)


def proba(nume: str, ce: str, out: Path, w=640, h=360, spp=3):
    c = json.loads((AICI / "lat.json").read_text()); T = film(nume, c["filme"].get(nume, {}).get("lat", c["lat"])); out.mkdir(parents=True, exist_ok=True); B = T.simulate(); S = T.Scene(int(w), int(h), int(spp))
    for f in T.frames(ce): S.frame(f, B, None, .04); S.render(out / f"x_{f:04d}.png"); print(nume, f, flush=True)


if __name__ == "__main__":
    a = sys.argv; {"plan": lambda: plan(Path(a[2])), "cadre": lambda: cadre(Path(a[2]), Path(a[3]), int(a[4])), "lipeste": lambda: lipeste(Path(a[2]), Path(a[3]), a[4]), "proba": lambda: proba(a[2], a[3], Path(a[4]), *a[5:8])}[a[1]]()
