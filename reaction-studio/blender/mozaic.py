"""Blup mare din șase coperte: o singură imagine, tăiată în trei coloane și două rânduri, cât grila profilului de Instagram.

Grila arată din fiecare copertă (1080×1920) doar mijlocul, 3:4 (rândurile 240–1680). Imaginea are deci 3240×3360: rândul de sus
ia rândurile 0–1920, cel de jos 1440–3360, iar în grilă cele șase bucăți se lipesc exact. Compoziția e făcută pentru tăietură:
ochii încap în coloana din mijloc, gura e în bucata de sub ei, iar în fiecare bucată e cel puțin un Blup mic, cu față, ca să fie
frumoasă și singură.

  python mozaic.py OUT.png [--w 810 --spp 8]        # imaginea întreagă
  python mozaic.py taie OUT.png DIR                  # cele șase coperte + cum arată în grilă"""
from __future__ import annotations

import argparse
import math
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
D = math.radians
LAT, INALT, COL, RAND, MARG = 3240, 3360, 1080, 1440, 240   # imaginea; coloana și rândul din grilă; cât e ascuns sus și jos
VAZ = 3.92       # câte unități se văd pe lățime, la Blup
MIJ = .800       # înălțimea la care se despart rândurile: între ochi și gură
CAM = (0.0, -12.0, 1.55)
RB = .150        # raza bilelor
# minii: culoare, poziție, mărime, rotire (față, lateral, în jur), poza
PETIC, TOPIRE = (2040, 1330, 2700, 2330), 90  # zona de pe șoldul drept refăcută fără luciu și cât se topesc marginile ei
MINI = (
    dict(c=(.90, .012, .018), p=(-1.36, -.98, .24), k=.33, r=(0, -8, 14), q=dict(open=.9, armL=1.0, armR=.9, look=(.20, .15))),          # roșu, stânga jos
    dict(c=(1.0, .20, .008), p=(1.36, -.96, .24), k=.34, r=(0, 7, -12), q=dict(open=.7, armL=.6, armR=1.0, look=(-.20, .2))),              # portocaliu, dreapta jos
    dict(c=(1.0, .60, .008), p=(-.30, .02, 1.835), k=.240, r=(0, -9, 8), q=dict(open=.8, armL=1.0, armR=.6, look=(.2, -.1))),              # galben, pe creștet
    dict(c=(.30, .78, .02), p=(-.97, -2.66, -.09), k=.29, r=(0, 6, 8), q=dict(open=.55, armL=.7, armR=1.0, look=(.15, .25))),             # verde crud, în față, în stânga
    dict(c=(.01, .50, .86), p=(.28, .04, 1.850), k=.230, r=(0, 10, -8), q=dict(open=.55, armL=.5, armR=1.0, look=(-.2, -.15))),            # albastru deschis, pe creștet
    dict(c=(.32, .05, .84), p=(-1.43, -.26, 1.225), k=.265, r=(0, -4, 12), q=dict(open=1.0, armL=1.0, armR=1.0, look=(.15, .1))),          # mov, în palma stângă
    dict(c=(.005, .50, .30), p=(1.43, -.26, 1.225), k=.265, r=(0, 5, -12), q=dict(open=.7, armL=1.0, armR=.7, look=(-.2, .1))),            # verde marin, în palma dreaptă
    dict(c=(.92, .84, .74), p=(.02, -2.20, -.13), k=.28, r=(0, 0, 0), q=dict(open=.75, armL=.9, armR=.9, look=(0, .45))),                  # alb, în față, se uită în sus
    dict(c=(.004, .11, .74), p=(1.00, -2.70, -.09), k=.29, r=(0, -7, -8), q=dict(open=.9, armL=1.0, armR=.6, look=(-.15, .3))),            # albastru, în față, în dreapta
)


def maini():
    """Brațele celui mare: ridicate în lateral, cu palma în sus și degetele răsfirate, ca să țină câte un prieten."""
    from cadou import hermite
    o = []
    for l in (1, -1):
        a, h = np.array([l * .93, -.04, .80]), np.array([l * 1.43, -.24, 1.22]); T = np.array([l * .30, -.06, .95]); T /= np.linalg.norm(T)
        P = hermite(a, np.array([l * .95, -.30, .05]) * .62, h, T * .55, 18); g = []
        for x, l_, r in ((-.95, .30, .070), (-.36, .33, .074), (.26, .33, .074), (.88, .30, .070)):  # patru degete, în evantai, puțin spre față, sub cel mic
            d = np.array([math.sin(x + l * .12), -.42, math.cos(x + l * .12) * .92]); d /= np.linalg.norm(d); g.append((h + d * .05, h + d * l_, r * 1.12, r))
        o.append((l, P, np.linspace(.135, .160, 18), g))
    return o


def acopera(p, m):
    """Bila p ar sta, văzută de la cameră, peste fața acestui mic?"""
    c = np.array(CAM); f = np.array(m["p"]) + m["k"] * np.array([0, -.95, .98])
    if p[1] > f[1]: return False
    u = c + (p - c) * (f[1] - c[1]) / (p[1] - c[1]); r = RB * (f[1] - c[1]) / (p[1] - c[1]); d = u - f
    return math.hypot(d[0] / 1.15, d[2] / .95) < m["k"] * .60 + r * .92


def bile(corpuri, seed=3):
    """Bilele: trei straturi pe o rețea de triunghiuri, mișcate puțin la întâmplare, mai înalte lângă Blup; cele care ar intra în cineva lipsesc."""
    r = np.random.default_rng(seed); O = []
    for strat, (dz, pas) in enumerate(((0.0, .292), (-.20, .30), (-.40, .30))):
        for j, y in enumerate(np.arange(-7.4, 1.75, pas * .866)):
            for x in np.arange(-3.6, 3.6, pas) + (pas / 2 if (j + strat) % 2 else 0):
                p = np.array([x, y, dz + .085]) + r.normal(0, (.028, .028, .045)); d = math.hypot(p[0], p[1] / .93); p[2] += .15 * math.exp(-((d - 1.18) / .28) ** 2)
                if all(f(p) > RB * .80 for f in corpuri) and not any(acopera(p, m) for m in MINI): O.append((p, int(r.integers(6))))
    return O


class Scene:
    def __init__(s, w, h, spp, vox=.02, dens=1.0):
        import amestec as R
        import blup as B
        import bpy
        import lume as L
        import ploaie as P
        import stranut as N
        from mathutils import Matrix, Vector
        bpy.ops.wm.read_factory_settings(use_empty=True); s.B, s.L, s.bpy, s.M, s.V = B, L, bpy, Matrix, Vector; s.sc = sc = bpy.context.scene; c = sc.collection; rng = np.random.default_rng(7); L.sky(sc)
        for e, k in zip(sorted(next(n for n in sc.world.node_tree.nodes if n.type == "VALTORGB").color_ramp.elements, key=lambda e: e.position), ((.42, .76, 1.0, 1), (.10, .46, .98, 1), (.04, .28, .88, 1))): e.color = k  # privim drept spre orizont: cerul e albastru de jos
        iarba = L.mat("sol", (.11, .33, .03), .9, 0); L.obj(c, "sol", L.mesh("sol", [(-130, 1.9, 0), (130, 1.9, 0), (130, 130, 0), (-130, 130, 0)], [(0, 1, 2, 3)], iarba), (0, 0, -.02)); L.obj(c, "fund", L.mesh("fund", [(-9, -14, 0), (9, -14, 0), (9, 2.6, 0), (-9, 2.6, 0)], [(0, 1, 2, 3)], L.mat("fund", (.03, .10, .42), .8, 0)), (0, 0, -.62)); L.hills(c); L.clouds(c); L.light(sc, c, "SUN", 4.3, (-5, -8, 9.5), (0, 0, 0), col=(1, .93, .82), angle=.06)
        for o in c.objects:
            if o.name.startswith("deal"): o.scale.z *= .34; o.location.z = -.9
        n0 = set(c.objects); L.grass(c, rng, dens, ((-4.6, 4.6, 2.2, 6.0, .36), (-9, 9, 6.0, 14.0, .80)), lambda x, y: False); L.flowers(c, rng, (-3.6, 3.6, 2.5, 7.0), 90, lambda x, y: False)
        L.trees(c, rng); cop, tru, tuf = (sorted((o for o in c.objects if o.name.startswith(n)), key=lambda o: o.name) for n in ("copac", "trunchi", "tufis"))
        LOC = ((-4.05, 12.0, .92), (4.35, 12.6, .98), (-7.6, 20, 1.3), (7.9, 21, 1.35)); far = (0, 0, -90)
        for i, (a, b) in enumerate(zip(cop, tru)): x, y, k = LOC[i] if i < len(LOC) else (*far[:2], 1.0); z = 3.3 * k if i < len(LOC) else -90; a.location = b.location = (x, y, z); a.scale = b.scale = (k,) * 3
        for i, o in enumerate(tuf): x, y, k = ((-2.75, 7.2, .62), (2.9, 7.4, .66), (-3.9, 6.6, .8), (4.1, 6.8, .8))[i] if i < 4 else (0, -200, .1); o.location = (x, y, 0); o.scale = (k,) * 3
        L.house(c, -3.9, 30, .30, "crem", "mov", .50); L.house(c, 4.5, 32, -.35, "roz", "turcoaz", .50); L.fence(c)
        for i, o in enumerate(o for o in c.objects if o.name.startswith("nor") and o.type == "MESH"): x, y, z, k = ((-7.2, 50, 6.4, 1.9), (8.0, 52, 8.2, 2.2), (-3.0, 58, 10.6, 1.5), (4.4, 58, 3.0, 1.3), (-9.6, 58, 12.2, 1.7), (0, 0, -90, 1), (0, 0, -90, 1))[i % 7]; o.location = (x, y, z); o.scale = (k,) * 3
        # piscina: marginea din spate, ca în filmul cu norul
        alb, tq, tq2 = L.mat("vinil_alb", (.93, .95, .97), .26, .9, .10, .04), L.mat("vinil_turcoaz", (.012, .52, .58), .24, .9, .10, .04), L.mat("vinil_bleu", (.10, .62, .86), .24, .9, .10, .04)
        for z, m, f in ((.10, (tq, alb), 0.0), (.42, (alb, tq2), .5)):
            n = 14
            for i in range(n): a0, a1 = [math.pi * (i + e + f * 0) / n for e in (0, 1)]; L.obj(c, "colac", L.torus(4.3, .20, m[i % 2], f"colac{i}", 16, 20, 1.0, a0, a1), (0, -2.05, z))
        # Blup cel mare și cei mici
        s.b = B.Blup(c); s.b.colour("roz"); b0 = np.array([0, 0, -.10]); s.b.root.location = b0
        s.b.pose(B.Pose(open=1.02, width=1.06, smile=1.0, brow=.35, blush=1.0, brat=maini(), lipire=.10, look=(0.0, .02), pupil=1.08), vox); toti = [s.b]
        f = [lambda p: float(B.sd_body(np.array([p[0]]), np.array([p[1]]), np.array([p[2] - b0[2]]))[0])]
        for i, m in enumerate(MINI):
            b = B.Blup(c, f"mic{i}"); b.colour(m["c"]); b.pose(B.Pose(**{"blush": 1.0, "brow": .2, **m["q"]}), .030); r = b.root; r.rotation_mode = "ZYX"; r.location = m["p"]; r.rotation_euler = tuple(D(a) for a in m["r"]); r.scale = (m["k"],) * 3; toti.append(b)
            f.append(lambda p, m=m: float(B.sd_body(*(np.array([v]) for v in (np.asarray(p) - m["p"]) / m["k"]))[0]) * m["k"])
        mb = {k: L.mat("bila_" + k, v, .16, 1.0, .20, .05) for k, v in R.CUL.items()}; me = L.ball_mesh("bila", RB, None, 44); me.materials.append(mb["rosu"]); K = list(mb)
        for p, q in bile(f): o = L.obj(c, "bila", me, p); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mb[K[q % len(K)]]
        s.B, s.arc = B, None; N.Scene.curcubeu(s, c); s.arc.location = (0, 56, -3.6); s.arc.scale = (.36, 1, .36); s.arcm.inputs[1].default_value = .85
        L.setup(sc, w, h, spp); s.key = L.key(sc, c, [o for b in toti for o in (*b.parts.values(), *b.eyes)], 330); s.key.data.size = 3.0; L.aim(s.key, (-2.3, -5.6, 3.7), (0, -.4, 1.0))
        L.camera(sc, CAM, (0, 0, MIJ), 1.0, (0, -1.0, 1.1), 3.2); dist = math.dist(CAM, (0, 0, MIJ)); sc.camera.data.lens = 36 * dist / (VAZ * INALT / LAT)

    def mat_simplu(s):
        """Pielea lui Blup fără luciu: pe șoldul drept se oglindeau gardul și cerul, ca niște pete."""
        b = next(n for n in s.b.mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Coat Weight"].default_value = 0; b.inputs["Roughness"].default_value = .60; b.inputs["Specular IOR Level"].default_value = .12

    def zona(s, x0, y0, x1, y1): r = s.sc.render; r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / LAT, x1 / LAT, 1 - y1 / INALT, 1 - y0 / INALT

    def render(s, path): import lume; lume.altfel(s.sc); s.sc.render.filepath = str(path); s.bpy.ops.render.render(write_still=True)


def petic(mare: Path, p: Path):
    """Pune peste imaginea mare zona randată a doua oară, cu marginile topite (rezultatul rămâne în `mare`)."""
    from PIL import Image, ImageDraw, ImageFilter
    a, b = Image.open(mare).convert("RGB"), Image.open(p).convert("RGB"); assert a.size == b.size; m = Image.new("L", a.size, 0); x0, y0, x1, y1 = PETIC; k = TOPIRE
    ImageDraw.Draw(m).rounded_rectangle((x0 + 1.5 * k, y0 + 1.5 * k, x1 - k * 1.5, y1 - k * 1.5), k, fill=255); a.paste(b, (0, 0), m.filter(ImageFilter.GaussianBlur(k / 2))); a.save(mare)


def taie(png: Path, out: Path):
    """Cele șase coperte, numerotate în ordinea postării (1 = jos în dreapta … 6 = sus în stânga), și grila așa cum o vede lumea."""
    from PIL import Image
    im = Image.open(png).convert("RGB"); assert im.size == (LAT, INALT), im.size; out.mkdir(parents=True, exist_ok=True); G = Image.new("RGB", (3 * COL // 3 + 4, 2 * RAND // 3 + 2), "white"); n = 0
    for r in (1, 0):
        for c in (2, 1, 0): n += 1; q = im.crop((c * COL, r * RAND, (c + 1) * COL, r * RAND + 1920)); q.save(out / f"{n}.jpg", quality=95, subsampling=0); G.paste(q.crop((0, MARG, COL, MARG + RAND)).resize((COL // 3, RAND // 3), Image.LANCZOS), (c * (COL // 3 + 2), r * (RAND // 3 + 2)))
    G.save(out / "grila.jpg", quality=93); print(G.size, sorted(p.name for p in out.iterdir()))


if __name__ == "__main__":
    if sys.argv[1] == "taie": taie(Path(sys.argv[2]), Path(sys.argv[3])); sys.exit()
    if sys.argv[1] == "petic": petic(Path(sys.argv[2]), Path(sys.argv[3])); sys.exit()
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--w", type=int, default=LAT); ap.add_argument("--spp", type=int, default=24); ap.add_argument("--vox", type=float, default=.02); ap.add_argument("--petic", action="store_true"); a = ap.parse_args()
    sc = Scene(a.w, round(a.w * INALT / LAT), a.spp, a.vox)
    if a.petic: sc.mat_simplu(); sc.zona(*PETIC)
    sc.render(Path(a.out).resolve())
