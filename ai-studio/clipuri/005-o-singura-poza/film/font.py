"""Literele mari: contururile fontului Anton, în formatul citit de three.js.
    npm pack @fontsource/anton@6.0.1 && tar xf fontsource-anton-6.0.1.tgz
    python3 font.py package/files anton.json        cere fonttools și brotli"""
import json, sys
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

SEMNE = "ABCDEFGHIJKLMNOPQRSTUVWXYZĂÂÎȘȚabcdefghijklmnopqrstuvwxyzăâîșț0123456789 .,!?:;-–&„”+"
G = {}
for f in ("anton-latin-400-normal.woff2", "anton-latin-ext-400-normal.woff2"):
    t = TTFont(Path(sys.argv[1]) / f)
    nume, contur, lat = t.getBestCmap(), t.getGlyphSet(), t["hmtx"]
    for ch in SEMNE:
        if ch in G or ord(ch) not in nume: continue
        pen, o = DecomposingRecordingPen(contur), []
        contur[nume[ord(ch)]].draw(pen)
        for op, a in pen.value:
            if op in ("moveTo", "lineTo"): o.append(f"{op[0]} {a[0][0]:g} {a[0][1]:g}")
            elif op == "curveTo": o.append("b " + " ".join(f"{x:g} {y:g}" for x, y in (a[2], a[0], a[1])))
            elif op == "qCurveTo":
                q, mij = list(a), lambda p, r: ((p[0] + r[0]) / 2, (p[1] + r[1]) / 2)
                if q[-1] is None:  # contur fără niciun punct pe linie: pornește de la jumătatea dintre două
                    q[-1] = mij(q[-2], q[0])
                    o.append(f"m {q[-1][0]:g} {q[-1][1]:g}")
                for i, c in enumerate(q[:-1]):
                    e = q[-1] if i == len(q) - 2 else mij(c, q[i + 1])
                    o.append(f"q {e[0]:g} {e[1]:g} {c[0]:g} {c[1]:g}")
        w = lat[nume[ord(ch)]][0]
        G[ch] = dict(ha=w, x_min=0, x_max=w, o=" ".join(o))
sus, jos, em = t["hhea"].ascent, t["hhea"].descent, t["head"].unitsPerEm
F = dict(glyphs=G, familyName="anton", ascender=sus, descender=jos, underlinePosition=-100, underlineThickness=50, boundingBox=dict(xMin=0, yMin=jos, xMax=1000, yMax=sus), resolution=em)
json.dump(F | dict(original_font_information={}, cssFontWeight="normal", cssFontStyle="normal"), open(sys.argv[2], "w"), ensure_ascii=False, separators=(",", ":"))
print(len(G), "semne; lipsesc:", "".join(c for c in SEMNE if c not in G) or "niciunul")
