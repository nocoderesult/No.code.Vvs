"""Unde sunt fețele pe ecran, la fiecare cadru al unui film, ca scrisul să nu treacă niciodată peste ele (docs/GRESELI.md, 6.1).

  python fete.py oite [PAS] → fete/oite.json: {"n": 384, "pas": 2, "fete": {"0": [[stânga, sus, dreapta, jos], …], …}}, în pixeli de 1080×1920

Se rulează o dată la fiecare film nou și din nou când se schimbă mișcarea sau camera (2–4 minute, fără randare).
`kids_carlige.peste_fete` compară apoi fiecare vorbă și fiecare titlu cu lista asta. „acoperite” = cadrele în care corpul sau
brațul unui personaj trece peste ochii ori gura altuia (2.67); ce e voit se scrie în `ACOPERITA_VOIT` din `studio/kids_carlige.py`, după ce bucata a fost privită mărit.
„mici” = cadrele în care un lucru mic (o firimitură, un puf) trece prin fața unei fețe (1.7), iar „cioturi” = cadrele în care un braț
scurt stă întins, jos, spre alt personaj (2.104)."""
from __future__ import annotations

import importlib
import json
import math
import sys
from pathlib import Path

import numpy as np

AICI = Path(__file__).resolve().parent
LAT_MIN = 60  # o față mai îngustă de atât (px) e prea mică pentru ca scrisul să strice ceva
MIC = .55     # un obiect mai mic de atât, pe orice latură, e „o firimitură”, nu decor
JOS = (-40, 18)  # grade față de orizontală: brațul scurt întins așa, lângă cineva, arată ca un ciot


def fete(modul: str, pas: int = 2, cadre=None) -> dict:
    """Toată lista sau, pentru o probă, doar câteva cadre."""
    import bpy
    import blup
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    B, init = [], blup.Blup.__init__

    def nou(s, *a, **k): init(s, *a, **k); B.append(s)
    blup.Blup.__init__ = nou; pozeaza = blup.Blup.pose

    def tine_minte(s, p, *a, **k): s.poza_lui = p; return pozeaza(s, p, *a, **k)
    blup.Blup.pose = tine_minte
    T = importlib.import_module(modul); n = max(s["b"] for s in T.shots()); bile = T.simulate(); S = T.Scene(270, 480, 1); sc = S.sc; O = {}; rob = getattr(S, "rob", None)  # robotul nu e un Blup: fața lui e ecranul din cap

    def ce_acopera(ochi: Vector, tinta: Vector, ale_lui: set):
        """Primul obiect dintre cameră și punct sau None. Trece prin ce nu se randează și prin părțile personajului însuși."""
        dep = bpy.context.evaluated_depsgraph_get(); d = tinta - ochi; rest = d.length - .30; d.normalize(); o = ochi.copy()
        for _ in range(14):
            if rest <= 0: return None
            ok, loc, _, _, ob, _ = sc.ray_cast(dep, o, d, distance=rest)
            if not ok: return None
            ob = ob.original
            if not (ob in ale_lui or ob.hide_render or not ob.visible_camera): return ob
            rest -= (loc - o).length + .004; o = loc + d * .004
        return None

    def liber(ochi: Vector, tinta: Vector, ale_lui: set) -> bool: return ce_acopera(ochi, tinta, ale_lui) is None

    def peste(CR: list, cam) -> int:
        """Câte bucăți de față (ochi, gură) sunt acoperite de corpul sau de brațul altui personaj: puncte din pielea lui, mai aproape de cameră."""
        M = np.array(cam.matrix_world.inverted()); fx = 1920 * cam.data.lens / 36 if cam.data.sensor_fit != "HORIZONTAL" else 1080 * cam.data.lens / 36; k = 0
        for a in B:
            if a.root.hide_render or a.parts["corp"].hide_render or a.root.matrix_world.translation.z < -20: continue
            me = a.parts["corp"].data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); W = M @ np.array(a.parts["corp"].matrix_world); v = v @ W[:3, :3].T + W[:3, 3]; v = v[v[:, 2] < -.1]; d = -v[:, 2]; X, Y = 540 + fx * v[:, 0] / d, 960 - fx * v[:, 1] / d
            k += sum(int((((X - x) ** 2 + (Y - y) ** 2 < (.80 * r) ** 2) & (d < z - .10 * s)).sum()) >= 2 for b, x, y, z, r, s in CR if b is not a)
        return k

    def cioturi(px, dr, C) -> int:
        """Câte brațe scurte stau întinse, jos, peste altcineva sau spre el."""
        V = [b for b in B if not (b.root.hide_render or b.parts["corp"].hide_render) and b.root.matrix_world.translation.z > -20]; k = 0; c = {}
        for b in V: M = b.root.matrix_world; s = sum(M.to_scale()) / 3; m = M @ Vector((0, 0, .95)); q = px(m); c[id(b)] = (q[0], q[1], abs(px(m + dr * s)[0] - q[0]), q[2])
        for a in V:
            p = getattr(a, "poza_lui", None)
            if p is None or getattr(p, "brat", None) or getattr(p, "brate", 1.0) < .5: continue
            ale = {a.root, *a.parts.values(), *a.eyes}
            for l, sus in ((-1, p.armL), (1, p.armR)):
                pu = [a.root.matrix_world @ Vector(tuple(map(float, x))) for x in blup.arm_pts(l, sus, 0.0)]; u, h = map(px, pu); x, y = h[0] - u[0], u[1] - h[1]
                if h[2] <= 0 or math.hypot(x, y) < 25 or not JOS[0] < math.degrees(math.atan2(y, abs(x))) < JOS[1]: continue  # vine spre cameră sau e ridicat
                k += any(q[3] > 0 and math.hypot(h[0] - q[0], h[1] - q[1]) < 1.25 * q[2] for i, q in c.items() if i != id(a)) and liber(C, pu[1], ale)
        return k

    Q, MI, CI = {}, {}, {}
    for f in cadre or range(0, n, pas):
        S.frame(f, bile, None, .07); bpy.context.view_layer.update(); cam = sc.camera; C = cam.matrix_world.translation; dr = cam.matrix_world.to_3x3() @ Vector((1, 0, 0)); L, CR = [], []
        px = lambda p: (lambda q: (q.x * 1080, (1 - q.y) * 1920, q.z))(world_to_camera_view(sc, cam, p))  # noqa: E731
        for b in B:
            if b.root.hide_render or b.parts["corp"].hide_render or all(e.hide_render for e in b.eyes): continue
            M = b.root.matrix_world; R = M.to_3x3(); s = sum(M.to_scale()) / 3; E = [e.matrix_world.translation.copy() for e in b.eyes]; m = (E[0] + E[1]) / 2; lf = getattr(b, "loc_fata", {}); g = m + R @ Vector((0, 0, lf.get("gura", .80) - lf.get("z", 1.245))); fata = R @ Vector((0, -1, 0)); v = C - m
            if s < .02 or fata.dot(v) <= .12 * fata.length * v.length: continue  # e cu spatele
            ale = {b.root, *b.parts.values(), *b.eyes}; ale |= {o for o in sc.objects if o.parent in ale}
            x, y, z = px(m); u = px(m + dr); k = abs(u[0] - x) * s
            if z <= 0: continue
            gura = getattr(getattr(b, "poza_lui", None), "fata", (1, 1, 1))[2] > .3; B_ = ((E[0], .24), (E[1], .24)) + (((g, .20),) if gura else ())  # o haină deja îmbrăcată are doar ochi
            CR += [(b, *px(p), r * k, s) for p, r in B_]
            if not any(liber(C, p, ale) for p, _ in B_): continue
            P = [(*px(p)[:2], r * k) for p, r in B_]; c = [min(a - r for a, _, r in P), min(b_ - r for _, b_, r in P), max(a + r for a, _, r in P), max(b_ + r for _, b_, r in P)]
            if c[2] - c[0] < LAT_MIN or c[2] < 0 or c[0] > 1080 or c[3] < 0 or c[1] > 1920: continue
            L.append([round(q) for q in c]); u = dr * s; w = Vector((0, 0, s))
            for t in (*(e + a * u + b_ * w for e in E for a, b_ in ((0, 0), (.16, 0), (-.16, 0), (0, .16), (0, -.14))), *((g, g + .16 * u, g - .16 * u) if gura else ())):
                o = ce_acopera(C, t, ale)
                if o is not None and max(o.dimensions) < MIC and not any(o in (*a.parts.values(), *a.eyes) for a in B): MI.setdefault(str(f), set()).add(o.name.split(".")[0])
        if rob and rob.root.matrix_world.translation.z > -20:
            M = rob.cap.matrix_world; m = M @ Vector((0, -.36, .285)); v = C - m
            if (M.to_3x3() @ Vector((0, -1, 0))).dot(v) > .12 * v.length and liber(C, m, set(rob.o)):
                P = [px(M @ Vector((x, -.33, z))) for x in (-.35, .35) for z in (.12, .45)]; c = [min(q[0] for q in P), min(q[1] for q in P), max(q[0] for q in P), max(q[1] for q in P)]
                if P[0][2] > 0 and c[2] - c[0] >= LAT_MIN and c[2] > 0 and c[0] < 1080 and c[3] > 0 and c[1] < 1920: L.append([round(q) for q in c])
        O[str(f)] = L; c = peste(CR, cam)
        if c: Q[str(f)] = c
        if (c := cioturi(px, dr, C)): CI[str(f)] = c
    return {"n": n, "pas": pas, "fete": O, "acoperite": Q, "mici": {k: sorted(v) for k, v in MI.items()}, "cioturi": CI}


if __name__ == "__main__":
    d = fete(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2); p = AICI / "fete" / f"{sys.argv[1]}.json"; p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(d, separators=(",", ":"))); print(p.name, sum(map(len, d["fete"].values())), "fețe în", len(d["fete"]), "cadre")
