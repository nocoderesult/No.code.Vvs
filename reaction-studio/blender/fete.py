"""Unde sunt fețele pe ecran, la fiecare cadru al unui film, ca scrisul să nu treacă niciodată peste ele (docs/GRESELI.md, 6.1).

  python fete.py oite [PAS] → fete/oite.json: {"n": 384, "pas": 2, "fete": {"0": [[stânga, sus, dreapta, jos], …], …}}, în pixeli de 1080×1920

Se rulează o dată la fiecare film nou și din nou când se schimbă mișcarea sau camera (2–4 minute, fără randare).
`kids_carlige.peste_fete` compară apoi fiecare vorbă și fiecare titlu cu lista asta."""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

AICI = Path(__file__).resolve().parent
LAT_MIN = 60  # o față mai îngustă de atât (px) e prea mică pentru ca scrisul să strice ceva


def fete(modul: str, pas: int = 2) -> dict:
    import bpy
    import blup
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    B, init = [], blup.Blup.__init__

    def nou(s, *a, **k): init(s, *a, **k); B.append(s)
    blup.Blup.__init__ = nou
    T = importlib.import_module(modul); n = max(s["b"] for s in T.shots()); bile = T.simulate(); S = T.Scene(270, 480, 1); sc = S.sc; O = {}; rob = getattr(S, "rob", None)  # robotul nu e un Blup: fața lui e ecranul din cap

    def liber(ochi: Vector, tinta: Vector, ale_lui: set) -> bool:
        """Se vede punctul din cameră? Trece prin ce nu se randează și prin părțile personajului însuși."""
        dep = bpy.context.evaluated_depsgraph_get(); d = tinta - ochi; rest = d.length - .30; d.normalize(); o = ochi.copy()
        for _ in range(14):
            if rest <= 0: return True
            ok, loc, _, _, ob, _ = sc.ray_cast(dep, o, d, distance=rest)
            if not ok: return True
            ob = ob.original
            if not (ob in ale_lui or ob.hide_render or not ob.visible_camera): return False
            rest -= (loc - o).length + .004; o = loc + d * .004
        return True

    for f in range(0, n, pas):
        S.frame(f, bile, None, .07); bpy.context.view_layer.update(); cam = sc.camera; C = cam.matrix_world.translation; dr = cam.matrix_world.to_3x3() @ Vector((1, 0, 0)); L = []
        px = lambda p: (lambda q: (q.x * 1080, (1 - q.y) * 1920, q.z))(world_to_camera_view(sc, cam, p))  # noqa: E731
        for b in B:
            if b.root.hide_render or b.parts["corp"].hide_render or all(e.hide_render for e in b.eyes): continue
            M = b.root.matrix_world; R = M.to_3x3(); s = sum(M.to_scale()) / 3; E = [e.matrix_world.translation.copy() for e in b.eyes]; m = (E[0] + E[1]) / 2; g = m + R @ Vector((0, 0, -.445)); fata = R @ Vector((0, -1, 0)); v = C - m
            if s < .02 or fata.dot(v) <= .12 * fata.length * v.length: continue  # e cu spatele
            ale = {b.root, *b.parts.values(), *b.eyes}; ale |= {o for o in sc.objects if o.parent in ale}
            if not any(liber(C, p, ale) for p in (*E, g)): continue
            x, y, z = px(m); u = px(m + dr); k = abs(u[0] - x) * s
            if z <= 0: continue
            P = [(*px(p)[:2], r * k) for p, r in ((E[0], .24), (E[1], .24), (g, .20))]; c = [min(a - r for a, _, r in P), min(b_ - r for _, b_, r in P), max(a + r for a, _, r in P), max(b_ + r for _, b_, r in P)]
            if c[2] - c[0] < LAT_MIN or c[2] < 0 or c[0] > 1080 or c[3] < 0 or c[1] > 1920: continue
            L.append([round(q) for q in c])
        if rob and rob.root.matrix_world.translation.z > -20:
            M = rob.cap.matrix_world; m = M @ Vector((0, -.36, .285)); v = C - m
            if (M.to_3x3() @ Vector((0, -1, 0))).dot(v) > .12 * v.length and liber(C, m, set(rob.o)):
                P = [px(M @ Vector((x, -.33, z))) for x in (-.35, .35) for z in (.12, .45)]; c = [min(q[0] for q in P), min(q[1] for q in P), max(q[0] for q in P), max(q[1] for q in P)]
                if P[0][2] > 0 and c[2] - c[0] >= LAT_MIN and c[2] > 0 and c[0] < 1080 and c[3] > 0 and c[1] < 1920: L.append([round(q) for q in c])
        O[str(f)] = L
    return {"n": n, "pas": pas, "fete": O}


if __name__ == "__main__":
    d = fete(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2); p = AICI / "fete" / f"{sys.argv[1]}.json"; p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(d, separators=(",", ":"))); print(p.name, sum(map(len, d["fete"].values())), "fețe în", len(d["fete"]), "cadre")
