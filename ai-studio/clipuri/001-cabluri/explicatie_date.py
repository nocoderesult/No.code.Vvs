"""Pixelii pentru explicație: din cadrele filmate în tool (original, pensula roșie, rezultatul greșit) scoate o grilă de culori reale."""
import json, sys
import numpy as np
from PIL import Image

CADRE, OUT = sys.argv[1], sys.argv[2]
X0, Y0, PAS, COL, RND = 0, 254, 16, 22, 28   # zona din poză (lângă turn), mărimea unui pătrat, coloane, rânduri
P = json.load(open(f"{CADRE}/A/plan.json"))
def cadru(plan, i=-1): return np.asarray(Image.open(f"{CADRE}/A/" + [c["f"] for c in P["cadre"] if c["plan"] == plan][i]).convert("RGB"), np.float32)
ox, oy = round(P["panza"][0]) + X0, round(P["panza"][1]) + Y0
z = lambda a: a[oy:oy + RND * PAS, ox:ox + COL * PAS].reshape(RND, PAS, COL, PAS, 3)
o, m, g = z(cadru("gol")), z(cadru("gresit")), z(cadru("gresit_gata"))
rosu = ((m[..., 0] - m[..., 1]) - (o[..., 0] - o[..., 1]) > 40).mean((1, 3))     # cât din pătrat e acoperit de pensulă
med = lambda a: a.mean((1, 3)).round().astype(int).tolist()
json.dump({"col": COL, "rnd": RND, "original": med(o), "gresit": med(g), "acoperit": (rosu > .5).astype(int).tolist(), "zona": [X0, Y0, PAS]}, open(OUT, "w"))
if len(sys.argv) > 3:   # previzualizare: original | gaura | rezultat
    k = 22; W = Image.new("RGB", (COL * k * 3 + 20, RND * k))
    for i, a in enumerate((med(o), [[c if not q else [20, 24, 40] for c, q in zip(r, s)] for r, s in zip(med(o), (rosu > .5))], med(g))):
        for y, r in enumerate(a):
            for x, c in enumerate(r): W.paste(tuple(c), (i * (COL * k + 10) + x * k, y * k, i * (COL * k + 10) + x * k + k - 2, y * k + k - 2))
    W.save(sys.argv[3])
