"""Deschiderea și trecerile clipului lung de Crăciun („Crăciunul lui Blup”, pe lat, pentru YouTube). Două planuri:
  0–72     Blup, cu căciulă de Moș, sare în fața bradului: „Crăciun fericit!”; la sfârșit sare cu burta pe ecran (totul e roz)
  100–113  trecerea dintre filme, pe fond transparent (PNG cu alfa): iese de jos și sare pe ecran, la fel
  200      poza pentru copertă

  python salut.py cadre - DIR 0:72:6|100,105|tot [--w 1920 --h 1080 --spp 12 --lang x|ro|en --voci DIR]"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import amestec as R  # noqa: E402
from amestec import NOU  # noqa: E402
from tobogan import FPS, D, spune  # noqa: E402
from tobogan import frames as cadrele  # noqa: E402

FINAL, TREC, TREC1, COPERTA = 72, 100, 113, 200
VOCI = ("salut",)
SAY = (("craciun", 13),)
SARE = 60  # își ia avânt spre ecran
CAM = ((.15, -9.6, 2.15), (.15, 0, 1.74), 74)
CAM_COPERTA = ((.55, -8.2, 1.75), (.20, 0, 1.72), 74)
K0 = 1.0
ne = lambda x: float(np.clip(x, 0, 1)) ** 2 * (3 - 2 * float(np.clip(x, 0, 1)))  # noqa: E731


def turtire(x, c=6, a=.26):
    if x < 0: return 1.0
    if x < c: return 1 - a * math.sin(math.pi * x / c) ** .8 + .07 * ne((x - c + 2.2) / 2.2)
    return 1 + .07 * math.exp(-(x - c) / 6.0) * math.cos((x - c) * .80)


def spre_ecran(u):
    """Zborul spre ecran, u = 0…1: poziția burții față de cameră. La u = 1 burta acoperă tot cadrul."""
    (cx, cy, cz), (tx, ty, tz), l = CAM; n = np.array([tx - cx, ty - cy, tz - cz]); n /= np.linalg.norm(n); return np.array([cx, cy, cz]), n


def salut(t):
    """Unde e Blup și cum arată la cadrul t."""
    q = dict(NOU); q.update(x=.15, y=-.35, z=0.0, k=K0, open=.6, smile=1.0, brow=.6, armL=.9, armR=.9, blush=1.0, pupil=1.12); t = float(t)
    if t >= COPERTA - 5: q.update(x=1.02, y=-.9, open=1.05, width=1.05, armL=1.0, armR=1.0, ry=D(5), rz=D(-6), air=.4, sz=1.04, z=.16, brow=.9, pupil=1.18, lx=-.10); return q
    if t >= TREC:  # trecerea: iese de jos, apoi pe ecran
        x = t - TREC; a = np.array([.15, -4.6, .30]); u = ne(x / 6.5); a[2] = -1.75 + 2.35 * math.sin(math.pi / 2 * u); q["x"], q["y"], q["z"] = a; q["sz"] = 1 + .10 * math.sin(math.pi * u); q["air"] = 1.0; q["open"] = .75
        return burta(q, a, ne((x - 5.5) / 7.5) if x > 5.5 else 0.0)
    if t < 5: u = t / 5; q["z"] = 2.1 * (1 - u * u); q["air"] = float(np.clip(q["z"] / .4, 0, 1)); q["sz"] = 1.04; return q
    x = t - 5; h = lambda a, b, z: 4 * z * ((t - a) / (b - a)) * (1 - (t - a) / (b - a)) if a < t < b else 0.0  # noqa: E731
    q["z"] = h(15, 25, .42) + h(45, 55, .50); q["air"] = float(np.clip(q["z"] / .3, 0, 1)); q["sz"] = turtire(x) - .10 * ne((t - 11.5) / 2.5) * ne((16 - t) / 1.2) if t < 25 else turtire(t - 25, 5, .15) - .10 * ne((t - 41.5) / 2.5) * ne((46 - t) / 1.2) if t < 55 else turtire(t - 55, 5, .12)
    val = ne((t - 25) / 3) * ne((45 - t) / 3); jos = .37 * ne((t - 4.5) / 2.5) * ne((13 - t) / 3.5); q["armL"] = .93 - jos + val * .16 * math.sin(t * .8); q["armR"] = .93 - jos + val * .16 * math.sin(t * .8 + math.pi); q["ry"] = D(5) * val * math.sin(t * .4); q["open"] = .5 if t < 11 else .30
    q["happy"] = ne((t - 40) / 3) * ne((56 - t) / 2); q["open"] = max(q["open"], .8 * q["happy"]); q["lid"] = float(np.clip(1.3 - abs(t - 27) / 1.6, 0, 1))
    if t >= SARE - 3:  # se ghemuiește și sare pe ecran
        g = ne((t - SARE + 3) / 3) * (1 - ne((t - SARE) / 2)); q["sz"] *= 1 - .24 * g; q["open"] = .75; q["happy"] = 0.0
        if t > SARE: u = (t - SARE) / (FINAL - 2 - SARE); q["air"] = 1.0; return burta(q, np.array([q["x"], q["y"], 0.0]), ne(u ** .85))
    return q


def burta(q, a, u):
    """Din locul `a`, zboară cu burta spre cameră; u = 1: burta acoperă tot ecranul."""
    if u <= 0: return q
    (cx, cy, cz), (tx, ty, tz), _ = CAM; n = np.array([tx - cx, ty - cy, tz - cz]); n /= np.linalg.norm(n); k = K0 * (1 + .55 * u); z = np.array([cx, cy, cz]) + n * 1.55 - np.array([0, 0, .42 * k]); p = a + (z - a) * u + np.array([0, 0, .55 * math.sin(math.pi * u)])
    q["x"], q["y"], q["z"] = p; q["k"] = k; q["rx"] = -D(26) * ne((u - .25) / .6); q["armL"] = q["armR"] = 1.0; q["open"] = .75; q["sz"] = 1 + .05 * math.sin(math.pi * u); return q


def shots(): return [dict(n="salut", a=0, b=FINAL)]


def frames(ce): return [*range(FINAL), *range(TREC, TREC1), COPERTA] if ce == "tot" else cadrele(ce)


def simulate(): return dict(p=np.zeros((1, 1, 3), np.float32))


def talk(tracks):
    out = {}
    for k, f in SAY:
        if k in tracks: spune(out, tracks[k], f)
    return out


def caciula(L, B, c):
    """Căciula de Moș: con roșu, moale, căzut într-o parte, cu blăniță și moț. Stă pe creștet, prinsă de corp."""
    P = np.array([(0, 0, .69), (-.01, .22, .66), (.02, .46, .56), (.10, .70, .43), (.26, .88, .31), (.50, .93, .22), (.74, .82, .15), (.90, .62, .10)]); n, k = 36, 48; s = np.linspace(0, len(P) - 1, n); X, Z, Rz = (np.interp(s, np.arange(len(P)), P[:, j]) for j in range(3)); w = np.ones(5) / 5
    X, Z, Rz = (np.convolve(np.pad(v, 2, mode="edge"), w, "valid") for v in (X, Z, Rz)); T = np.gradient(np.stack([X, Z], 1), axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; V = []
    for i in range(n):
        for j in range(k): a = 2 * math.pi * j / k; V.append((X[i] + T[i, 1] * Rz[i] * math.cos(a), Rz[i] * math.sin(a) * .95, Z[i] - T[i, 0] * Rz[i] * math.cos(a)))
    ros = L.mat("caciula", (.80, .010, .020), .75, 0, .2, .05); alb = L.mat("blanita", (.95, .94, .92), .85, 0, .25, .07); me = L.mesh("caciula", V, [tuple(int(v) for v in f) for f in B.grid_faces(n, k, True)[:, ::-1]], ros); e = L.bpy.data.objects.new("caciula", None); c.objects.link(e); o = [L.obj(c, "caciula_con", me)]
    bor = [(.70 * math.cos(2 * math.pi * i / 13), .66 * math.sin(2 * math.pi * i / 13), .02 * math.sin(i * 2.4), .165 + .012 * math.sin(i * 1.7)) for i in range(13)]; o.append(L.obj(c, "caciula_blana", L.cloud("caciula_blana", bor, alb, .035)))
    o.append(L.obj(c, "caciula_mot", L.cloud("caciula_mot", [(0, 0, 0, .15), (.08, .02, .05, .10), (-.07, -.03, .05, .10), (.02, -.08, -.03, .10), (-.03, .07, -.05, .10)], alb, .03), (.93, 0, .53)))
    for q in o: q.parent = e
    return e, o


class Scene(R.Scene):
    def __init__(s, w, h, spp, dens=1.0, full=True, look="Khronos PBR Neutral", blur=True):
        import blup as B
        import bpy
        import lume as L
        import odaie as O
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.O, s.bpy, s.M, s.V = B, L, O, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; O.BRAD = (2.15, 1.72); O.build(sc); s.lum = O.lumini_; s.b = B.Blup(c); s.b.colour("roz"); L.setup(sc, w, h, spp, look); s.jig = {}; s.blur = blur; sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .25
        s.brad = O.brad(c); s.brad.scale = (.80,) * 3; s.bec, s.becuri, s.fir = O.luminite(c, s.brad); s.ninge = O.ninsoare(c); s.stea = O.stea(c); s.stea.parent = s.brad; s.stea.location = (0, 0, O.VARF + .27); rng = np.random.default_rng(8); K = [("rosu", "simplu"), ("auriu", "simplu"), ("turcoaz", "buline"), ("alb", "dungi"), ("mov", "simplu"), ("portocaliu", "buline"), ("roz", "simplu")]
        for i in range(38): t = (i + .5) / 38; z = .95 + (O.VARF - 1.6) * t ** .85; g = O.Glob(c, rng.uniform(.105, .155), *K[i % 7]); g.e.parent = s.brad; a = 2.39996 * i; g.e.location = (O.raza(z) * .98 * math.cos(a), O.raza(z) * .98 * math.sin(a), z)
        s.cac, s.cac_o = caciula(L, B, c); s.key = L.key(sc, c, [*s.b.parts.values(), *s.b.eyes, *s.cac_o]); s.key.data.energy = 170; s.lum[2].data.energy = 110; sc.world.node_tree.nodes["Background"].inputs[1].default_value = O.AMBIENT * .95
        s.ai_lui = {*s.b.parts.values(), *s.b.eyes, *s.cac_o}; s.lipsa = [o for o in sc.objects if o.type == "MESH" and o not in s.ai_lui]

    def transparent(s, da: bool):
        """Doar Blup și căciula, pe fond transparent (trecerea dintre filme), sau scena întreagă."""
        for o in s.lipsa: o.hide_render = da
        s.sc.render.film_transparent = da; s.sc.render.image_settings.color_mode = "RGBA" if da else "RGB"

    def frame(s, f, balls=None, say=None, h=.02):
        s.transparent(TREC <= f < TREC1); q = salut(f); p = s.pose(q, 0, 0, say.get(f) if say else None); s.b.pose(p, h); r = s.b.root; r.rotation_mode = "ZYX"; r.animation_data_clear(); e = s.cac; e.rotation_mode = "ZYX"; e.animation_data_clear(); v = 0.0 if TREC <= f else salut(f + .5)["z"] - salut(f - .5)["z"]
        for d in ((-.25, .25, 0) if s.blur else (0,)):
            k = salut(max(f + d, TREC) if TREC <= f < TREC1 else f + d); r.location = (k["x"], k["y"], k["z"]); r.rotation_euler = (k["rx"], k["ry"], k["rz"]); r.scale = (k["k"],) * 3; M = s.M.Translation(r.location) @ s.M.Rotation(k["rz"], 4, "Z") @ s.M.Rotation(k["ry"], 4, "Y") @ s.M.Rotation(k["rx"], 4, "X") @ s.M.Scale(k["k"], 4)
            sz = k["sz"]; e.location = M @ s.V((.02, .03, 1.60 * sz + .02)); e.rotation_euler = (k["rx"] - D(5), k["ry"] + D(7), k["rz"]); u = 1 / math.sqrt(max(.5, sz)); e.scale = (k["k"] * u, k["k"] * u, k["k"] * (1 + float(np.clip(-v * .35, -.10, .16))))
            if s.blur: [x.keyframe_insert(w, frame=f + d) for x in (r, e) for w in ("location", "rotation_euler", "scale")]
        w = 1.0 if (f // 12) % 2 == 0 else .55
        for m, x in zip(s.bec, (2.6 * w, 2.6 * (1.55 - w))): m.node_tree.nodes["EM"].inputs[1].default_value = x
        s.O.fulgi(s.ninge, f / FPS); loc, tgt, lens = CAM_COPERTA if f == COPERTA else CAM; s.L.camera(s.sc, loc, tgt, lens, (q["x"], q["y"] - .8, 1.4), 1.6); c = s.V((q["x"], q["y"] - .6, max(1.0, q["z"] + 1.1))); s.L.aim(s.key, c + s.V((-1.8, -4.5, 2.2)), c); s.sc.frame_set(f)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ce"); ap.add_argument("sim"); ap.add_argument("out"); ap.add_argument("cadre"); ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080); ap.add_argument("--spp", type=int, default=12); ap.add_argument("--lang", default="x"); ap.add_argument("--voci"); ap.add_argument("--fin", type=float, default=.02); ap.add_argument("--clar", action="store_true"); A = ap.parse_args()
    out = Path(A.out).resolve(); out.mkdir(parents=True, exist_ok=True); say = None
    if A.lang != "x": say = talk({k: v for n in VOCI for k, v in json.loads((Path(A.voci) / A.lang / f"{n}.json").read_text()).items()})
    S_ = Scene(A.w, A.h, A.spp, blur=not A.clar)
    for f in frames(A.cadre):
        p = out / f"{A.lang}_{f:04d}.png"
        if p.exists(): continue
        t = time.time(); S_.frame(f, None, say, A.fin); t1 = time.time(); S_.render(p); print(f"cadru {f} {A.lang}: poza {t1 - t:.1f} s, randare {time.time() - t1:.1f} s", flush=True)
