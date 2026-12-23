"""Explicația animată (Manim), 4 secunde, 1080x1920, 30 fps: AI-ul nu știe ce era sub pensulă, umple golul cu ce vede în jur.
Culorile sunt cele reale, din pozele de dinainte și de după (explicatie_date.py). Animația e o schemă: modelul umple tot golul dintr-o dată.

    DATE=explicatie.json FONT=Unbounded-900.ttf manim -r 1080,1920 --fps 30 --format mp4 explicatie.py Explicatie
"""
import json, os
from collections import deque
import numpy as np
from manim import *

config.pixel_width, config.pixel_height, config.frame_rate = 1080, 1920, 30
config.frame_width, config.frame_height = 9, 16
CERNEALA, LIME, ROSU = "#0B0F1A", "#C6FF3D", "#FF2E2E"
config.background_color = CERNEALA
D = json.load(open(os.environ["DATE"]))
NC, NR, N = D["col"], D["rnd"], 120                       # N = cadre
LAT = 38 / 120                                             # un pătrat pe ecran: 38 px (120 px = o unitate)
SUS, STG = 8 - 170 / 120, -NC * LAT / 2                    # colțul grilei: 170 px de sus, centrată
rgb = lambda c: np.array(c, float) / 255
O = {(r, c): rgb(D["original"][r][c]) for r in range(NR) for c in range(NC)}
G = {(r, c): rgb(D["gresit"][r][c]) for r in range(NR) for c in range(NC)}
GOL = {(r, c) for r in range(NR) for c in range(NC) if D["acoperit"][r][c]}
loc = lambda r, c: np.array([STG + (c + .5) * LAT, SUS - (r + .5) * LAT, 0])
ease = lambda u: 1 - (1 - min(1, max(0, u))) ** 3

# din ce vecin cunoscut vine fiecare pătrat gol (cel mai scurt drum) și cât de departe e
dist, din = {k: 0 for k in O if k not in GOL}, {}
q = deque(sorted(dist, key=lambda k: (-k[0], k[1])))
while q:
    r, c = q.popleft()
    for a, b in ((r + 1, c), (r, c - 1), (r, c + 1), (r - 1, c), (r + 1, c - 1), (r + 1, c + 1), (r - 1, c - 1), (r - 1, c + 1)):
        if (a, b) in O and (a, b) not in dist: dist[(a, b)] = dist[(r, c)] + 1; din[(a, b)] = (r, c); q.append((a, b))
DMAX = max(dist.values())


class Explicatie(Scene):
    def construct(self):
        fund = VGroup(*[Square(LAT * .92, stroke_width=0, fill_color="#161C2E", fill_opacity=1).move_to(loc(*k)) for k in GOL])
        P = {k: Square(LAT, stroke_width=0, fill_color=rgb_to_color(O[k]), fill_opacity=1).move_to(loc(*k)) for k in O}
        zid = VGroup(*[P[k] for k in O if k not in GOL]); plin = VGroup(*[P[k] for k in sorted(GOL, key=lambda k: dist[k])])
        with register_font(os.environ["FONT"]): semn = Text("?", font="Unbounded", weight=HEAVY, color=LIME).set(height=3.0).move_to(loc(8, NC / 2 - .5))
        x = lambda px, py: np.array([STG + (px - D["zona"][0]) / D["zona"][2] * LAT, SUS - (py - D["zona"][1]) / D["zona"][2] * LAT, 0])
        # conturul adevărat al vârfului, măsurat pe poză: acoperișul, tija și bila de pe ea
        contur = VGroup(DashedLine(x(14, 590), x(63, 507), dash_length=.17), DashedLine(x(96, 590), x(66, 507), dash_length=.17), Line(x(65, 505), x(65, 466)), Circle(radius=3.4 / D["zona"][2] * LAT).move_to(x(65.7, 482.5))).set_stroke(ROSU, 13)
        contur_plin = contur.copy(); semn_baza = semn.copy()
        stare = {}

        def pune(k, poz, lat, culoare, op):
            nou = (tuple(np.round(poz, 3)), round(lat, 3), tuple(np.round(culoare, 3)), round(op, 2))
            if stare.get(k) == nou: return
            stare[k] = nou; s = P[k]; s.width = max(lat, .001); s.move_to(poz); s.set_fill(rgb_to_color(np.clip(culoare, 0, 1)), op)

        def cadru(f):
            strans = LAT * (1 - .08 * ease(f / 8))          # poza se desface în pătrățele
            for k in O:
                r, c = k
                if k not in GOL: pune(k, loc(r, c), strans, O[k], 1); continue
                # 8–30: pensula roșie trece peste, apoi pătratele cad (golul)
                val = f - 9 - (c * .45 + r * .18)
                if f < 58:
                    rosu = ease(val / 5); cade = ease((val - 9) / 6)
                    pune(k, loc(r, c) + DOWN * .25 * cade, strans * (1 - cade), O[k] * (1 - .55 * rosu) + rgb((255, 60, 60)) * .55 * rosu, 1 if cade < 1 else 0)
                else:
                    # 60–104: fiecare pătrat vine din vecinul lui, de la margine spre mijloc
                    u = ease((f - 60 - (dist[k] - 1) * 40 / DMAX) / 7)
                    if u <= 0: pune(k, loc(r, c), .001, G[k], 0); continue
                    p = din[k]; cp = G[p] if p in GOL else O[p]
                    pune(k, loc(*p) * (1 - u) + loc(r, c) * u, strans * (.55 + .45 * u), cp * (1 - u) + G[k] * u, 1)
            # semnul de întrebare: apare în gol, tremură, dispare când începe umplerea
            a = ease((f - 27) / 6) * (1 - ease((f - 59) / 5))
            semn.become(semn_baza.copy().scale(.6 + .4 * a + .03 * np.sin(f * .5)).rotate(.06 * np.sin(f * .32)).set_opacity(a if a > .02 else 0))
            # vârful adevărat, desenat punctat peste rezultat
            b = ease((f - 101) / 8); contur.become(contur_plin.copy())
            contur.set_stroke(opacity=0 if b < .02 else b * (1 if f < 110 else .8 + .2 * np.cos((f - 110) * .9)))

        t = ValueTracker(0); mot = Mobject(); mot.add_updater(lambda m: cadru(int(round(t.get_value()))))
        self.add(mot, fund, zid, plin, semn, contur); cadru(0)          # mot primul: tot ce e după el se redesenează la fiecare cadru
        self.play(t.animate(rate_func=linear, run_time=N / 30).set_value(N))
