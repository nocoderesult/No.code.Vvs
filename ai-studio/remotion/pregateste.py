"""Pune în public/ cadrele filmate, explicația și fontul, plus plan.json (ce cadru al paginii e la fiecare moment și lățimile literelor).
   python pregateste.py <folder cadre> <folder explicație>"""
import json, os, shutil, sys
from fontTools.ttLib import TTFont

AICI = os.path.dirname(os.path.abspath(__file__)); PUB = f"{AICI}/public"; CADRE, EXPL = sys.argv[1:3]
shutil.rmtree(PUB, ignore_errors=True); os.makedirs(f"{PUB}/m")
R = {}
for c in "AB":
    P = json.load(open(f"{CADRE}/{c}/plan.json")); os.makedirs(f"{PUB}/{c.lower()}"); pl = {}
    for i, x in enumerate(P["cadre"]):
        pl.setdefault(x["plan"], []).append(i); os.link(f"{CADRE}/{c}/{x['f']}", f"{PUB}/{c.lower()}/{x['f']}")
    R[c.lower()] = {"planuri": {k: [v[0], v[-1]] for k, v in pl.items()}, "panza": P["panza"], "pagina": P["pagina"], "butoane": {k: v for k, v in P["butoane"].items() if k in ("Undo", "slider", "Original")},
                    "glisor": [[x["px"], x["py"], x["val"]] for x in P["cadre"] if x["plan"] == "glisor"]}
for f in os.listdir(EXPL): os.link(f"{EXPL}/{f}", f"{PUB}/m/{f}")
W = {}
for s in ("latin-ext", "latin"):
    d = f"{AICI}/node_modules/@fontsource/unbounded/files/unbounded-{s}-900-normal.woff2"; shutil.copy(d, f"{PUB}/unbounded-{s}.woff2"); f = TTFont(d)
    for k, g in f.getBestCmap().items(): W[chr(k)] = f["hmtx"][g][0] / f["head"].unitsPerEm
R["latimi"] = {k: round(v, 4) for k, v in W.items() if k in " .,!?…-0123456789" or k.isalpha() and ord(k) < 0x250}
json.dump(R, open(f"{AICI}/src/plan.json", "w"), ensure_ascii=False)
print({k: (v["planuri"] if k != "latimi" else len(v)) for k, v in R.items()}, len(os.listdir(f"{PUB}/m")))
