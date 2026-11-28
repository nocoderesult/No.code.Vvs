"""Personaj animat desenat din cod (fără costuri, fără AI).

Generează un „pachet de personaj”: câte un clip MP4 (1080x1920, 30 fps, cu efect sonor)
pentru fiecare emoție, plus un `idle` (privește în sus, pentru layout-ul split).
Toată randarea e Pillow + numpy; ffmpeg doar codează cadrele.
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import sfx as sfxlib
from .util import FONT_BOLD, log

W, H = 1080, 1920
FPS = 30
SS = 2  # supersampling pentru margini netede
BASE_ZOOM = 1.22  # încadrare „de la piept în sus”, ca la reacțiile clasice

# ---------------------------------------------------------------- aspect
DEFAULT_LOOK = {
    "name": "Nea Costel",
    "badge": "ȘEF",
    "skin": [244, 194, 158],
    "skin_shade": [222, 160, 128],
    "outline": [43, 29, 22],
    "hair": [72, 50, 36],
    "helmet": [250, 250, 246],
    "helmet_shade": [196, 206, 214],
    "shirt": [46, 86, 146],
    "shirt_dark": [26, 52, 98],
    "vest": [255, 108, 18],
    "vest_shade": [226, 82, 8],
    "reflect": [222, 228, 232],
    "bg_top": [176, 208, 228],
    "bg_bottom": [236, 241, 244],
    # variante: headwear = hardhat | none ; outfit = hivis | vet ; background = crane | clinic | plain
    "headwear": "hardhat",
    "outfit": "hivis",
    "background": "crane",
    "glasses": False,
    "mustache": True,
    "stubble": True,
    "helmet_logo": "NC",
    "badge_color": [200, 40, 30],
    "coat": [248, 250, 251],
    "coat_shade": [212, 221, 228],
    "scrubs": [38, 166, 154],
    "scrubs_dark": [22, 118, 110],
}

# ---------------------------------------------------------------- emoții
# Fiecare emoție: durată, efecte sonore (nume, secunda) și cadre-cheie cu parametrii feței.
NEUTRAL = dict(
    wide=1.0, lid=0.12, lid_low=0.0, px=0.0, py=0.0, psize=1.0, eye_style="normal",
    brow_raise=0.0, brow_tilt=0.0, brow_l=0.0,
    m_open=0.0, m_curve=0.08, m_width=1.0, m_style="normal", m_shift=0.0,
    blush=0.0, red=0.0, sweat=0.0, steam=0.0,
    head_angle=0.0, head_dx=0.0, head_dy=0.0, zoom=1.0, shake=0.0,
    headshake=0.0, nod=0.0, laugh=0.0, pencil=0.0,
    prop="none", prop_in=0.0, mark="none", mark_in=0.0,
)

EMOTIONS: dict[str, dict] = {
    "shock": {
        "label": "șocat (ochi mari, gura O, zoom brusc)",
        "use": "accidente bruște, căderi, explozii, ceva periculos",
        "sfx": [("boom", 0.04)],
        "keys": [
            (0.00, dict(py=-0.2)),
            (0.10, dict(wide=1.32, lid=0.0, psize=0.55, brow_raise=34, brow_tilt=0.15, m_style="o",
                        m_open=0.75, m_width=0.8, head_dy=-14, zoom=1.15, shake=1.0,
                        mark="excl", mark_in=1.0), "out"),
            (0.55, dict(shake=0.0, zoom=1.12)),
            (3.00, dict(zoom=1.17, m_open=0.55, wide=1.26)),
        ],
    },
    "worried": {
        "label": "îngrijorat (transpiră, se uită stânga-dreapta)",
        "use": "situații periculoase care încă nu s-au terminat, risc evident",
        "sfx": [("gulp", 0.35)],
        "keys": [
            (0.00, dict()),
            (0.25, dict(brow_tilt=0.65, brow_raise=12, px=0.75, py=0.1, lid=0.04, m_style="wavy",
                        m_curve=-0.35, m_width=0.85, sweat=0.01, head_angle=-4, zoom=1.03)),
            (1.10, dict(px=0.75, sweat=0.35)),
            (1.35, dict(px=-0.65)),
            (2.00, dict(px=-0.65)),
            (2.25, dict(px=0.75)),
            (3.00, dict(zoom=1.07, sweat=1.0)),
        ],
    },
    "notes": {
        "label": "notează (creion în gură, clipboard, privire de șef)",
        "use": "muncă făcută prost, improvizații, «o să trec asta în raport»",
        "sfx": [("scribble", 0.9), ("hmm", 0.15)],
        "keys": [
            (0.00, dict(lid=0.38, px=0.7, py=0.1, brow_tilt=-0.15, brow_l=12, m_curve=-0.12,
                        prop="clipboard", prop_in=1.0, pencil=1.0, head_angle=3)),
            (0.80, dict(px=0.7, py=0.1)),
            (1.00, dict(px=-0.1, py=0.75, lid=0.5, head_dy=8, head_angle=0)),
            (1.80, dict(px=-0.1, py=0.75)),
            (2.05, dict(px=0.7, py=0.1, lid=0.38, head_dy=0, head_angle=3)),
            (3.00, dict()),
        ],
    },
    "disappointed": {
        "label": "dezamăgit (clatină din cap, colțurile gurii în jos)",
        "use": "eșec previzibil, «știam că așa se termină», final de video",
        "sfx": [("sad_trombone", 0.25)],
        "keys": [
            (0.00, dict()),
            (0.35, dict(lid=0.52, brow_tilt=0.4, brow_raise=-4, py=0.35, m_curve=-0.6, m_width=0.9,
                        head_dy=10, headshake=1.0)),
            (2.40, dict(headshake=1.0)),
            (2.90, dict(headshake=0.0)),
            (3.00, dict()),
        ],
    },
    "facepalm": {
        "label": "facepalm (palma pe față)",
        "use": "prostie evidentă, greșeală de începător, «de ce?!»",
        "sfx": [("slap", 0.40)],
        "keys": [
            (0.00, dict(brow_raise=6)),
            (0.15, dict(prop="facepalm", prop_in=0.0)),
            (0.42, dict(prop_in=1.0, lid=1.0, brow_tilt=0.35, m_curve=-0.55, head_dy=16, head_angle=-4), "back"),
            (3.00, dict(head_angle=-6, head_dy=20)),
        ],
    },
    "laugh": {
        "label": "râde (ochi închiși, gura larg deschisă)",
        "use": "momente amuzante fără răniți, căderi comice, animale",
        "sfx": [("laugh", 0.15)],
        "keys": [
            (0.00, dict()),
            (0.15, dict(eye_style="happy", m_open=0.85, m_curve=0.9, m_width=1.15, brow_raise=18,
                        blush=0.8, laugh=1.0, head_angle=-4)),
            (3.00, dict(laugh=1.0)),
        ],
    },
    "approve": {
        "label": "impresionat (zâmbet, deget mare în sus)",
        "use": "îndemânare, trucuri reușite, muncitori pricepuți",
        "sfx": [("ding", 0.38)],
        "keys": [
            (0.00, dict()),
            (0.20, dict(brow_raise=20, wide=1.1, m_open=0.3, m_curve=0.85, blush=0.35, nod=1.0,
                        prop="thumbs", prop_in=0.0, mark="stars")),
            (0.42, dict(prop_in=1.0, mark_in=1.0), "back"),
            (3.00, dict(nod=0.6)),
        ],
    },
    "cringe": {
        "label": "strâmbă din față (dinți strânși, ochi strânși)",
        "use": "durere, lovituri, «au, asta a durut»",
        "sfx": [("crunch", 0.08)],
        "keys": [
            (0.00, dict()),
            (0.12, dict(eye_style="squeeze", m_style="grimace", m_open=0.35, m_width=1.15,
                        brow_tilt=0.5, brow_raise=-6, head_angle=8, head_dx=-18, zoom=0.97, shake=0.5), "out"),
            (0.60, dict(shake=0.0)),
            (3.00, dict(head_angle=10)),
        ],
    },
    "angry": {
        "label": "furios (se înroșește, scoate abur)",
        "use": "nerespectarea regulilor, distrugeri, «cine a făcut asta?!»",
        "sfx": [("steam", 0.3)],
        "keys": [
            (0.00, dict()),
            (0.25, dict(brow_tilt=-0.75, brow_raise=-10, lid=0.22, psize=0.8, m_curve=-0.6, m_width=0.8,
                        m_open=0.1, red=0.55, steam=1.0, shake=0.25)),
            (1.40, dict(red=0.9, m_open=0.55, m_curve=-0.7)),
            (3.00, dict(red=1.0)),
        ],
    },
    "confused": {
        "label": "confuz (o sprânceană ridicată, capul înclinat, «?»)",
        "use": "situații absurde, «ce face ăsta?», logică imposibilă",
        "sfx": [("boing", 0.3)],
        "keys": [
            (0.00, dict()),
            (0.28, dict(brow_l=30, brow_tilt=0.1, px=-0.35, py=-0.5, m_curve=-0.25, m_shift=22,
                        head_angle=9, mark="question", mark_in=0.0)),
            (0.50, dict(mark_in=1.0), "back"),
            (3.00, dict(head_angle=11)),
        ],
    },
    "aww": {
        "label": "se topește (ochi-inimioare, roșește)",
        "use": "animale drăguțe, pui, momente tandre",
        "sfx": [("sparkle", 0.2)],
        "keys": [
            (0.00, dict()),
            (0.22, dict(eye_style="heart", m_open=0.3, m_curve=0.9, m_width=1.0, blush=1.0, brow_tilt=0.5,
                        brow_raise=14, head_angle=-6, headshake=0.35, mark="hearts", mark_in=1.0), "out"),
            (3.00, dict(head_angle=-8)),
        ],
    },
    "smile": {
        "label": "zâmbește mulțumit",
        "use": "momente simpatice, final liniștit; și poza de profil",
        "sfx": [],
        "keys": [
            (0.00, dict()),
            (0.25, dict(m_open=0.22, m_curve=0.85, brow_raise=8, blush=0.35, nod=0.4)),
            (3.00, dict()),
        ],
        "blinks": [1.6],
    },
    "idle": {
        "label": "privește (pentru layout split / pip)",
        "use": "intern: așteptarea dinaintea reacției",
        "sfx": [],
        "duration": 6.0,
        "keys": [
            (0.00, dict(px=-0.15, py=-0.6, brow_raise=4, m_curve=0.0)),
            (2.20, dict(px=0.15, py=-0.6)),
            (4.00, dict(px=-0.05, py=-0.55, brow_tilt=0.1)),
            (6.00, dict(px=-0.15, py=-0.6)),
        ],
        "blinks": [1.3, 3.4, 5.2],
    },
}
REACTIONS = [k for k in EMOTIONS if k != "idle"]

STRING_KEYS = {"eye_style", "m_style", "prop", "mark"}


# ---------------------------------------------------------------- utilitare
def ease(x: float, kind: str = "inout") -> float:
    x = min(max(x, 0.0), 1.0)
    if kind == "out":
        return 1 - (1 - x) ** 3
    if kind == "back":
        c1, c3 = 1.70158, 2.70158
        return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
    if kind == "linear":
        return x
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def state_at(emotion: dict, t: float) -> dict:
    keys = emotion["keys"]
    full = []
    cur = dict(NEUTRAL)
    for k in keys:
        cur = {**cur, **k[1]}
        full.append((k[0], dict(cur), k[2] if len(k) > 2 else "inout"))
    if t <= full[0][0]:
        return dict(full[0][1])
    for (t0, s0, _), (t1, s1, kind) in zip(full, full[1:]):
        if t0 <= t <= t1:
            f = ease((t - t0) / max(t1 - t0, 1e-6), kind)
            out = {}
            for key, v0 in s0.items():
                v1 = s1[key]
                if key in STRING_KEYS:
                    out[key] = v1 if t >= t1 - 1e-6 or v0 == "none" and v1 != "none" else v0
                    if key in ("prop", "mark") and v1 != "none":
                        out[key] = v1
                else:
                    out[key] = v0 + (v1 - v0) * f
            return out
    return dict(full[-1][1])


def catmull(points, n=12, closed=True):
    pts = list(points)
    out = []
    m = len(pts)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = pts[(i - 1) % m] if closed or i > 0 else pts[0]
        p1 = pts[i]
        p2 = pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if closed or i + 2 < m else pts[-1]
        for s in range(n):
            u = s / n
            u2, u3 = u * u, u * u * u
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * u + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * u2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * u3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * u + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * u2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * u3)
            out.append((x, y))
    if not closed:
        out.append(pts[-1])
    return out


def quad(p0, c, p1, n=24):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1]) for u in (i / n for i in range(n + 1))]


def rot(p, center, ang_deg):
    a = math.radians(ang_deg)
    x, y = p[0] - center[0], p[1] - center[1]
    return (center[0] + x * math.cos(a) - y * math.sin(a), center[1] + x * math.sin(a) + y * math.cos(a))


def thick_line(d: ImageDraw.ImageDraw, pts, width, fill):
    d.line(pts, fill=fill, width=int(width), joint="curve")
    r = width / 2
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)


def heart_pts(cx: float, cy: float, size: float, n: int = 40):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * size / 32, cy - y * size / 32))
    return pts


def paw(d: ImageDraw.ImageDraw, x: float, y: float, r: float, fill, ang: float = 0):
    c = (x, y)
    d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.9], fill=fill)
    for dx, dy, rr in ((-0.95, -1.0, 0.36), (-0.35, -1.45, 0.38), (0.35, -1.45, 0.38), (0.95, -1.0, 0.36)):
        px, py = rot((x + dx * r, y + dy * r), c, ang)
        d.ellipse([px - rr * r, py - rr * r * 1.15, px + rr * r, py + rr * r * 1.15], fill=fill)


def outline_of(mask: Image.Image, px: int) -> Image.Image:
    size = px * 2 + 1
    grown = mask.filter(ImageFilter.MaxFilter(size if size % 2 else size + 1))
    return Image.fromarray(np.clip(np.asarray(grown, np.int16) - np.asarray(mask, np.int16), 0, 255).astype(np.uint8))


def font(size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(FONT_BOLD, size)
    except OSError:
        return ImageFont.load_default(size)


# ---------------------------------------------------------------- personaj
class Character:
    # capul se desenează pe o pânză separată, ca să se poată roti în jurul gâtului
    HEAD_W, HEAD_H = 760, 900
    HEAD_PIVOT = (380, 812)           # punct de pivot în coordonatele capului
    FRAME_PIVOT = (540, 1132)         # unde stă pivotul în cadru
    FACE_C = (380, 520)
    FACE_R = (215, 250)

    def __init__(self, look: dict | None = None):
        self.c = {**DEFAULT_LOOK, **(look or {})}
        self.c = {k: tuple(v) if isinstance(v, list) else v for k, v in self.c.items()}
        self.sleeve = self.c["coat"] if self.c.get("outfit") == "vet" else self.c["shirt"]
        self.bg = self._background()
        self.body = self._body()
        self.head_base, self.helmet, self.face_mask = self._head_base()
        red = Image.new("RGBA", self.head_base.size, (230, 40, 30, 255))
        self.red_layer = red
        self.head_origin = (self.FRAME_PIVOT[0] - self.HEAD_PIVOT[0], self.FRAME_PIVOT[1] - self.HEAD_PIVOT[1])

    # -- fundal static
    def _background(self) -> Image.Image:
        top, bot = np.array(self.c["bg_top"], float), np.array(self.c["bg_bottom"], float)
        g = np.linspace(0, 1, H)[:, None, None]
        arr = (top * (1 - g) + bot * g).repeat(W, axis=1)
        yy, xx = np.mgrid[0:H, 0:W]
        vign = 1 - 0.18 * (((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2) * 2.2
        arr = np.clip(arr * vign[..., None], 0, 255).astype(np.uint8)
        img = Image.fromarray(arr, "RGB").convert("RGBA")
        kind = self.c.get("background", "crane")
        if kind == "clinic":
            return self._bg_clinic(img)
        if kind != "crane":
            return img
        # silueta unei macarale, discret
        sil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(sil)
        col = tuple(int(v * 0.86) for v in self.c["bg_top"]) + (140,)
        mx = 905
        d.rectangle([mx - 22, 260, mx + 22, 1500], fill=col)
        for y in range(280, 1500, 70):
            d.line([(mx - 22, y), (mx + 22, y + 70)], fill=col, width=6)
        d.rectangle([150, 250, 1080, 285], fill=col)
        d.polygon([(mx - 22, 250), (mx, 150), (mx + 22, 250)], fill=col)
        d.line([(mx, 155), (300, 252)], fill=col, width=5)
        d.line([(mx, 155), (1060, 252)], fill=col, width=5)
        d.line([(380, 285), (380, 560)], fill=col, width=4)
        d.rectangle([355, 560, 405, 600], fill=col)
        sil = sil.filter(ImageFilter.GaussianBlur(3))
        img.alpha_composite(sil)
        return img

    def _bg_clinic(self, img: Image.Image) -> Image.Image:
        """Perete de cabinet veterinar: urme de lăbuțe și o cruce discretă."""
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        col = tuple(int(v * 0.88) for v in self.c["bg_top"]) + (120,)
        rnd = np.random.default_rng(3)
        for i in range(26):
            x, y = rnd.uniform(40, W - 40), rnd.uniform(120, 1500)
            if 260 < x < 820 and 300 < y < 1300:
                continue
            paw(d, x, y, rnd.uniform(22, 40), col, rnd.uniform(-40, 40))
        cx, cy, a = 900, 330, 46
        d.rounded_rectangle([cx - a / 3, cy - a, cx + a / 3, cy + a], radius=8, fill=col)
        d.rounded_rectangle([cx - a, cy - a / 3, cx + a, cy + a / 3], radius=8, fill=col)
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
        return img

    # -- trunchi static
    def _body(self) -> Image.Image:
        if self.c.get("outfit") == "vet":
            return self._body_vet()
        return self._body_hivis()

    def _neck(self, d, S):
        s = SS
        neck = [(462, 1000), (618, 1000), (630, 1215), (450, 1215)]
        d.polygon(S(neck), fill=self.c["skin"])
        d.polygon(S([(462, 1000), (618, 1000), (622, 1090), (458, 1090)]), fill=self.c["skin_shade"])
        d.line(S([(462, 1000), (450, 1215)]), fill=self.c["outline"], width=5 * s)
        d.line(S([(618, 1000), (630, 1215)]), fill=self.c["outline"], width=5 * s)

    def _body_vet(self) -> Image.Image:
        """Medic veterinar: bluză de uniformă, halat alb, stetoscop, ecuson cu lăbuță."""
        s = SS
        size = (W * s, H * s)
        o = self.c["outline"]
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        S = lambda pts: [(x * s, y * s) for x, y in pts]
        d = ImageDraw.Draw(layer)
        self._neck(d, S)
        torso = catmull([(-40, 1960), (10, 1500), (70, 1330), (200, 1235), (420, 1175), (540, 1165),
                         (660, 1175), (880, 1235), (1010, 1330), (1070, 1500), (1120, 1960)], n=10, closed=False)
        tmask = Image.new("L", size, 0)
        ImageDraw.Draw(tmask).polygon(S(torso), fill=255)
        layer.paste(Image.new("RGBA", size, self.c["scrubs"] + (255,)), (0, 0), tmask)
        # decolteu în V
        d.polygon(S([(470, 1178), (610, 1178), (540, 1300)]), fill=self.c["skin"], outline=o, width=5 * s)
        d.line(S([(470, 1178), (540, 1300), (610, 1178)]), fill=self.c["scrubs_dark"], width=10 * s)
        # halatul
        cmask = Image.new("L", size, 0)
        cd = ImageDraw.Draw(cmask)
        cd.polygon(S(torso), fill=255)
        cd.polygon(S([(452, 1140), (628, 1140), (720, 1960), (360, 1960)]), fill=0)
        coat = Image.new("RGBA", size, self.c["coat"] + (255,))
        cv = ImageDraw.Draw(coat)
        cv.polygon(S([(-40, 1960), (10, 1500), (70, 1330), (130, 1280), (110, 1500), (90, 1960)]), fill=self.c["coat_shade"])
        cv.polygon(S([(1120, 1960), (1070, 1500), (1010, 1330), (950, 1280), (970, 1500), (990, 1960)]),
                   fill=self.c["coat_shade"])
        layer.paste(coat, (0, 0), cmask)
        layer.paste(Image.new("RGBA", size, o + (255,)), (0, 0), outline_of(cmask, 5 * s))
        # reverele
        for side in (-1, 1):
            pts = [(540 + side * 88, 1150), (540 + side * 230, 1200), (540 + side * 160, 1330), (540 + side * 135, 1480)]
            d.polygon(S(pts), fill=self.c["coat_shade"], outline=o, width=5 * s)
        # buzunar cu pixuri
        d.rectangle(S([(196, 1470), (346, 1580)]), fill=self.c["coat"], outline=o, width=4 * s)
        for x, col in ((225, (40, 90, 210)), (258, (220, 50, 50)), (291, (40, 40, 40))):
            d.rounded_rectangle(S([(x - 7, 1400), (x + 7, 1480)]), radius=5 * s, fill=col, outline=o, width=3 * s)
        # ecuson
        bx, by = 720, 1440
        d.rounded_rectangle(S([(bx, by), (bx + 150, by + 66)]), radius=12 * s, fill=(255, 255, 255), outline=o, width=4 * s)
        paw(d, (bx + 32) * s, (by + 34) * s, 22 * s, tuple(self.c["scrubs"]) + (255,), 0)
        f = font(34 * s)
        badge = str(self.c.get("badge", ""))[:6]
        d.text(((bx + 60) * s, (by + 14) * s), badge, font=f, fill=tuple(self.c["badge_color"]))
        # stetoscop
        tube = (52, 56, 64)
        for side in (-1, 1):
            pts = catmull([(540 + side * 70, 1150), (540 + side * 105, 1290), (540 + side * 70, 1430),
                           (540 + side * 10, 1500)], n=10, closed=False)
            thick_line(d, S(pts), 16 * s, o)
            thick_line(d, S(pts), 10 * s, tube)
        thick_line(d, S([(540, 1500), (556, 1590)]), 16 * s, o)
        thick_line(d, S([(540, 1500), (556, 1590)]), 10 * s, tube)
        d.ellipse(S([(520, 1580), (592, 1652)]), fill=(205, 212, 220), outline=o, width=5 * s)
        d.ellipse(S([(538, 1598), (574, 1634)]), fill=(150, 160, 172))
        layer.paste(Image.new("RGBA", size, o + (255,)), (0, 0), outline_of(tmask, 5 * s))
        return layer.resize((W, H), Image.LANCZOS)

    # -- cămașă în carouri + vestă reflectorizantă
    def _body_hivis(self) -> Image.Image:
        s = SS
        size = (W * s, H * s)
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        S = lambda pts: [(x * s, y * s) for x, y in pts]

        shirt_pts = catmull([(-40, 1960), (10, 1500), (70, 1330), (200, 1235), (420, 1175), (540, 1165),
                             (660, 1175), (880, 1235), (1010, 1330), (1070, 1500), (1120, 1960)], n=10, closed=False)
        shirt_mask = Image.new("L", size, 0)
        ImageDraw.Draw(shirt_mask).polygon(S(shirt_pts), fill=255)

        # gâtul
        d = ImageDraw.Draw(layer)
        neck = [(462, 1000), (618, 1000), (630, 1215), (450, 1215)]
        d.polygon(S(neck), fill=self.c["skin"])
        d.polygon(S([(462, 1000), (618, 1000), (622, 1090), (458, 1090)]), fill=self.c["skin_shade"])
        d.line(S([(462, 1000), (450, 1215)]), fill=self.c["outline"], width=5 * s)
        d.line(S([(618, 1000), (630, 1215)]), fill=self.c["outline"], width=5 * s)

        # carouri
        plaid = Image.new("RGBA", size, self.c["shirt"] + (255,))
        pd = ImageDraw.Draw(plaid, "RGBA")
        dark = self.c["shirt_dark"]
        for x in range(-40, W + 80, 92):
            pd.rectangle([x * s, 0, (x + 34) * s, H * s], fill=dark + (150,))
            pd.rectangle([(x + 58) * s, 0, (x + 62) * s, H * s], fill=(235, 235, 240, 90))
        for y in range(1100, H + 80, 92):
            pd.rectangle([0, y * s, W * s, (y + 34) * s], fill=dark + (150,))
            pd.rectangle([0, (y + 58) * s, W * s, (y + 62) * s], fill=(235, 235, 240, 90))
        layer.paste(plaid, (0, 0), shirt_mask)

        # guler
        for side in (-1, 1):
            cx = 540
            pts = [(cx + side * 40, 1168), (cx + side * 135, 1178), (cx + side * 120, 1290), (cx + side * 8, 1235)]
            d.polygon(S(pts), fill=(222, 232, 245), outline=self.c["outline"], width=4 * s)

        # vesta: forma umerilor minus deschiderea din mijloc
        vest_outer = catmull([(110, 1960), (120, 1480), (165, 1310), (270, 1225), (430, 1180), (540, 1172),
                              (650, 1180), (810, 1225), (915, 1310), (960, 1480), (970, 1960)], n=10, closed=False)
        vest_mask = Image.new("L", size, 0)
        vd = ImageDraw.Draw(vest_mask)
        vd.polygon(S(vest_outer), fill=255)
        gap = [(452, 1150), (628, 1150), (668, 1960), (412, 1960)]
        vd.polygon(S(gap), fill=0)
        vest = Image.new("RGBA", size, self.c["vest"] + (255,))
        vv = ImageDraw.Draw(vest, "RGBA")
        refl, edge = self.c["reflect"], (150, 156, 162)
        for y0 in (1575, 1735):
            vv.rectangle([0, y0 * s, W * s, (y0 + 52) * s], fill=refl + (255,))
            vv.line([(0, y0 * s), (W * s, y0 * s)], fill=edge, width=3 * s)
            vv.line([(0, (y0 + 52) * s), (W * s, (y0 + 52) * s)], fill=edge, width=3 * s)
        for x0 in (282, 746):
            vv.rectangle([x0 * s, 1200 * s, (x0 + 52) * s, 1575 * s], fill=refl + (255,))
            vv.line([(x0 * s, 1200 * s), (x0 * s, 1575 * s)], fill=edge, width=3 * s)
            vv.line([((x0 + 52) * s, 1200 * s), ((x0 + 52) * s, 1575 * s)], fill=edge, width=3 * s)
        # umbra spre margini
        vv.polygon(S([(110, 1960), (120, 1480), (165, 1310), (200, 1290), (180, 1500), (170, 1960)]),
                   fill=self.c["vest_shade"] + (255,))
        vv.polygon(S([(970, 1960), (960, 1480), (915, 1310), (880, 1290), (900, 1500), (910, 1960)]),
                   fill=self.c["vest_shade"] + (255,))
        layer.paste(vest, (0, 0), vest_mask)
        ol = outline_of(vest_mask, 5 * s)
        layer.paste(Image.new("RGBA", size, self.c["outline"] + (255,)), (0, 0), ol)

        # ecuson + pix în buzunar
        bx, by = 150, 1380
        d.rounded_rectangle(S([(bx, by), (bx + 124, by + 64)]), radius=10 * s, fill=(250, 250, 250),
                            outline=self.c["outline"], width=4 * s)
        f = font(40 * s)
        badge = str(self.c.get("badge", ""))[:8]
        tw = d.textlength(badge, font=f)
        d.text(((bx + 62) * s - tw / 2, (by + 10) * s), badge, font=f, fill=tuple(self.c["badge_color"]))
        d.rounded_rectangle(S([(812, 1335), (828, 1440)]), radius=6 * s, fill=(30, 70, 200),
                            outline=self.c["outline"], width=3 * s)
        d.rectangle(S([(806, 1336), (834, 1350)]), fill=(200, 200, 205), outline=self.c["outline"], width=2 * s)

        ol = outline_of(shirt_mask, 5 * s)
        layer.paste(Image.new("RGBA", size, self.c["outline"] + (255,)), (0, 0), ol)
        return layer.resize((W, H), Image.LANCZOS)

    # -- baza capului (urechi, față, barbă nerasă, perciuni, cască)
    def _head_base(self):
        s = SS
        size = (self.HEAD_W * s, self.HEAD_H * s)
        img = Image.new("RGBA", size, (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        o = self.c["outline"]
        cx, cy = self.FACE_C
        rx, ry = self.FACE_R
        E = lambda x0, y0, x1, y1: [x0 * s, y0 * s, x1 * s, y1 * s]

        for side in (-1, 1):
            ex = cx + side * 212
            d.ellipse(E(ex - 34, 470, ex + 34, 580), fill=self.c["skin"], outline=o, width=5 * s)
            d.ellipse(E(ex - 16, 495, ex + 14, 555), fill=self.c["skin_shade"])

        face_pts = []
        for i in range(120):
            a = 2 * math.pi * i / 120
            x, y = math.cos(a), math.sin(a)
            wide = 1.0 + 0.07 * max(0.0, y)   # falcă puțin mai lată
            face_pts.append((cx + rx * x * wide, cy + ry * y))
        face_mask = Image.new("L", size, 0)
        ImageDraw.Draw(face_mask).polygon([(x * s, y * s) for x, y in face_pts], fill=255)
        img.paste(Image.new("RGBA", size, self.c["skin"] + (255,)), (0, 0), face_mask)

        # barbă nerasă pe falcă
        if self.c.get("stubble", True):
            st = Image.new("L", size, 0)
            ImageDraw.Draw(st).ellipse(E(cx - 205, 590, cx + 205, 800), fill=70)
            st = st.filter(ImageFilter.GaussianBlur(18 * s))
            st = Image.fromarray(np.minimum(np.asarray(st), np.asarray(face_mask)))
            img.paste(Image.new("RGBA", size, (95, 100, 120, 255)), (0, 0), st)

        # perciuni (doar sub cască)
        for side in ((-1, 1) if self.c.get("headwear") == "hardhat" else ()):
            x0 = cx + side * 200
            pts = [(x0, 330), (x0 - side * 34, 330), (x0 - side * 30, 470), (x0 - side * 6, 480)]
            d.polygon([(x * s, y * s) for x, y in pts], fill=self.c["hair"])

        ol = outline_of(face_mask, 5 * s)
        img.paste(Image.new("RGBA", size, o + (255,)), (0, 0), ol)

        # casca sau părul (strat separat, peste trăsături)
        img_face = img
        img = Image.new("RGBA", size, (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        if self.c.get("headwear") != "hardhat":
            self._hair(img, d)
            return img_face, img, face_mask
        hel, sh = self.c["helmet"], self.c["helmet_shade"]
        dome = Image.new("L", size, 0)
        ImageDraw.Draw(dome).pieslice(E(cx - 242, 120, cx + 242, 520), 180, 360, fill=255)
        img.paste(Image.new("RGBA", size, hel + (255,)), (0, 0), dome)
        d.pieslice(E(cx - 242, 120, cx + 242, 520), 285, 360, fill=sh)
        d.rounded_rectangle(E(cx - 20, 124, cx + 20, 322), radius=16 * s, fill=sh, outline=o, width=4 * s)
        d.ellipse(E(cx - 170, 165, cx - 90, 215), fill=(255, 255, 255))
        img.paste(Image.new("RGBA", size, o + (255,)), (0, 0), outline_of(dome, 5 * s))
        d.ellipse(E(cx - 292, 292, cx + 292, 352), fill=hel, outline=o, width=5 * s)
        d.ellipse(E(cx - 240, 300, cx + 240, 334), fill=sh)
        d.ellipse(E(cx - 52, 222, cx + 52, 282), fill=(255, 120, 30), outline=o, width=4 * s)
        f = font(34 * s)
        logo = str(self.c.get("helmet_logo", ""))[:3]
        tw = d.textlength(logo, font=f)
        d.text((cx * s - tw / 2, 230 * s), logo, font=f, fill=(255, 255, 255))
        return img_face, img, face_mask

    def _hair(self, img: Image.Image, d: ImageDraw.ImageDraw):
        """Păr scurt cu un mic tupeu, linia părului deasupra sprâncenelor."""
        s = SS
        o = self.c["outline"]
        hair = self.c["hair"]
        outer = [(168, 480), (156, 380), (176, 280), (232, 205), (318, 160), (360, 128), (430, 124), (498, 150),
                 (560, 205), (600, 290), (606, 390), (594, 480)]
        line = [(574, 480), (552, 400), (512, 330), (460, 304), (380, 306), (300, 312), (244, 340), (206, 400), (188, 480)]
        pts = catmull(outer, 8, closed=False) + catmull(line, 8, closed=False)
        d.polygon([(x * s, y * s) for x, y in pts], fill=hair, outline=o, width=5 * s)
        light = tuple(min(255, int(v * 1.45)) for v in hair)
        for a, b, c in (((300, 200), (380, 160), (460, 168)), ((250, 260), (330, 220), (420, 215)),
                        ((470, 230), (530, 250), (565, 300))):
            thick_line(d, [(x * s, y * s) for x, y in quad(a, b, c, 12)], 7 * s, light)

    # -- trăsăturile feței pentru un cadru
    def _head(self, st: dict, t: float) -> Image.Image:
        s = SS
        img = self.head_base.copy()
        o = self.c["outline"]
        cx, cy = self.FACE_C
        P = lambda pts: [(x * s, y * s) for x, y in pts]

        if st["red"] > 0.01:
            img = Image.composite(Image.blend(img, self.red_layer, 0.55 * min(st["red"], 1.0)), img, self.face_mask)

        over = Image.new("RGBA", img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(over, "RGBA")
        if st["blush"] > 0.01:
            a = int(110 * st["blush"])
            for side in (-1, 1):
                bx = cx + side * 135
                od.ellipse([(bx - 55) * s, 585 * s, (bx + 55) * s, 640 * s], fill=(255, 105, 110, a))
        img.alpha_composite(over)
        d = ImageDraw.Draw(img)

        # ochi
        eye_y = 485
        lid = min(max(st["lid"], 0.0), 1.0)
        for side in (-1, 1):
            ex = cx + side * 95
            if st["eye_style"] == "happy":
                pts = quad((ex - 48, eye_y + 12), (ex, eye_y - 46), (ex + 48, eye_y + 12))
                thick_line(d, P(pts), 13 * s, o)
                continue
            if st["eye_style"] == "heart":
                k = 1 + 0.13 * math.sin(t * 11)
                pts = heart_pts(ex, eye_y + 4, 58 * k)
                d.polygon(P(pts), fill=(232, 40, 70), outline=o, width=5 * s)
                d.ellipse([(ex - 30 * k) * s, (eye_y - 24 * k) * s, (ex - 14 * k) * s, (eye_y - 8 * k) * s],
                          fill=(255, 200, 210))
                continue
            if st["eye_style"] == "squeeze":
                inner = ex - side * 40
                pts = [(ex + side * 42, eye_y - 26), (inner, eye_y), (ex + side * 42, eye_y + 22)]
                thick_line(d, P(pts), 13 * s, o)
                continue
            rx, ry = 50 * st["wide"], 58 * st["wide"]
            box = [(ex - rx) * s, (eye_y - ry) * s, (ex + rx) * s, (eye_y + ry) * s]
            ox, oy = int(box[0]) - 4, int(box[1]) - 4
            lw, lh = int(box[2] - box[0]) + 9, int(box[3] - box[1]) + 9
            L = lambda x, y: (x * s - ox, y * s - oy)
            m = Image.new("L", (lw, lh), 0)
            ImageDraw.Draw(m).ellipse([box[0] - ox, box[1] - oy, box[2] - ox, box[3] - oy], fill=255)
            eye = Image.new("RGBA", (lw, lh), (255, 255, 255, 255))
            ed = ImageDraw.Draw(eye)
            pr = 23 * st["psize"]
            px = ex + st["px"] * (rx - pr - 6)
            py = eye_y + st["py"] * (ry - pr - 8)
            ed.ellipse([*L(px - pr, py - pr), *L(px + pr, py + pr)], fill=(38, 26, 20, 255))
            hr = max(4, pr * 0.3)
            ed.ellipse([*L(px - pr * 0.45 - hr, py - pr * 0.45 - hr), *L(px - pr * 0.45 + hr, py - pr * 0.45 + hr)],
                       fill=(255, 255, 255, 255))
            if lid > 0.01:
                top = eye_y - ry
                ly = top + 2 * ry * lid
                ed.rectangle([*L(ex - rx - 4, top - 4), *L(ex + rx + 4, ly)], fill=self.c["skin"] + (255,))
            low = st["lid_low"]
            if low > 0.01:
                bot = eye_y + ry
                ed.rectangle([*L(ex - rx - 4, bot - 2 * ry * low), *L(ex + rx + 4, bot + 4)], fill=self.c["skin"] + (255,))
            img.paste(eye, (ox, oy), m)
            d.ellipse(box, outline=o, width=5 * s)
            if lid > 0.01:
                ly = eye_y - ry + 2 * ry * lid
                half = rx * math.sqrt(max(0.0, 1 - ((ly - eye_y) / ry) ** 2)) if lid < 0.999 else rx * 0.9
                d.line([((ex - half) * s, ly * s), ((ex + half) * s, ly * s)], fill=o, width=6 * s)
            # unghiul ochiului care se închide de tot
            if lid >= 0.98:
                pts = quad((ex - 44, eye_y + 4), (ex, eye_y + 22), (ex + 44, eye_y + 4))
                thick_line(d, P(pts), 10 * s, o)

        # sprâncene
        for side in (-1, 1):
            bx = cx + side * 95
            by = 408 - st["brow_raise"] - (st["brow_l"] if side == -1 else 0)
            tilt = st["brow_tilt"] * 22  # + = capetele interioare urcă
            inner = (bx - side * 52, by - tilt)
            outer = (bx + side * 52, by + tilt * 0.6)
            mid = ((inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2 - 14)
            thick_line(d, P(quad(inner, mid, outer, 16)), 24 * s, self.c["hair"])

        # gura
        mx = cx + st["m_shift"]
        my = 688 if self.c.get("mustache", True) else 668
        hw = 78 * st["m_width"]
        op = max(st["m_open"], 0.0)
        cur = st["m_curve"]
        L = (mx - hw, my - cur * 30)
        R = (mx + hw, my - cur * 30 + st["m_shift"] * -0.4)
        if st["m_style"] == "o":
            rr = 30 + 26 * op
            d.ellipse([(mx - rr * 0.85) * s, (my - 18) * s, (mx + rr * 0.85) * s, (my - 18 + 2 * rr * 1.2) * s],
                      fill=(70, 18, 24), outline=o, width=6 * s)
            d.ellipse([(mx - rr * 0.5) * s, (my - 18 + 2 * rr * 0.75) * s, (mx + rr * 0.5) * s,
                       (my - 18 + 2 * rr * 1.12) * s], fill=(222, 92, 104))
        elif st["m_style"] == "grimace":
            hh = 26 + 30 * op
            box = [(mx - hw) * s, (my - hh / 2) * s, (mx + hw) * s, (my + hh / 2) * s]
            d.rounded_rectangle(box, radius=int(16 * s), fill=(255, 255, 255), outline=o, width=6 * s)
            d.line([((mx - hw + 6) * s, my * s), ((mx + hw - 6) * s, my * s)], fill=o, width=4 * s)
            for k in range(1, 7):
                x = mx - hw + 2 * hw * k / 7
                d.line([(x * s, (my - hh / 2) * s), (x * s, (my + hh / 2) * s)], fill=o, width=3 * s)
        elif op < 0.06:
            ctrl = (mx, my + cur * 42)
            pts = quad(L, ctrl, R, 30)
            if st["m_style"] == "wavy":
                pts = [(x, y + 6 * math.sin((x - L[0]) / (2 * hw) * math.pi * 4 + t * 9)) for x, y in pts]
            thick_line(d, P(pts), 11 * s, o)
        else:
            upper = quad(L, (mx, my - op * 22 + max(cur, 0) * 8), R, 30)
            lower = quad(R, (mx, my + op * 120 + max(cur, 0) * 50 - max(-cur, 0) * 10), L, 30)
            poly = P(upper + lower)
            xs, ys = [p[0] for p in poly], [p[1] for p in poly]
            ox, oy = int(min(xs)) - 4, int(min(ys)) - 4
            lw, lh = int(max(xs)) - ox + 5, int(max(ys)) - oy + 5
            mm = Image.new("L", (lw, lh), 0)
            ImageDraw.Draw(mm).polygon([(x - ox, y - oy) for x, y in poly], fill=255)
            inside = Image.new("RGBA", (lw, lh), (70, 18, 24, 255))
            idr = ImageDraw.Draw(inside)
            ty = my + op * 70 + max(cur, 0) * 30
            idr.ellipse([(mx - hw * 0.55) * s - ox, (ty - 10) * s - oy, (mx + hw * 0.55) * s - ox, (ty + 70) * s - oy],
                        fill=(222, 92, 104, 255))
            if cur > 0.3:
                idr.rectangle([(mx - hw) * s - ox, (my - 60) * s - oy, (mx + hw) * s - ox, (my - op * 22 + 30) * s - oy],
                              fill=(255, 255, 255, 255))
            img.paste(inside, (ox, oy), mm)
            d.polygon(poly, outline=o, width=6 * s)

        # mustață (se ridică puțin când gura e deschisă)
        mdy = -op * 10
        for side in ((-1, 1) if self.c.get("mustache", True) else ()):
            pts = [(cx, 600 + mdy), (cx + side * 52, 590 + mdy), (cx + side * 104, 612 + mdy),
                   (cx + side * 128, 650 + mdy), (cx + side * 96, 646 + mdy), (cx + side * 54, 640 + mdy),
                   (cx, 646 + mdy)]
            d.polygon(P(catmull(pts, 8)), fill=self.c["hair"], outline=o, width=4 * s)
        # nas
        d.ellipse([(cx - 40) * s, 528 * s, (cx + 40) * s, 600 * s], fill=self.c["skin_shade"], outline=o, width=5 * s)
        d.ellipse([(cx - 20) * s, 540 * s, (cx - 2) * s, 556 * s], fill=(255, 225, 205))
        if self.c.get("glasses"):
            for side in (-1, 1):
                gx = cx + side * 95
                d.ellipse([(gx - 76) * s, 412 * s, (gx + 76) * s, 560 * s], outline=o, width=9 * s)
                d.line([((gx - 40) * s, 450 * s), ((gx - 10) * s, 425 * s)], fill=(255, 255, 255), width=6 * s)
            d.line([((cx - 19) * s, 478 * s), ((cx + 19) * s, 478 * s)], fill=o, width=9 * s)
            for side in (-1, 1):
                d.line([((cx + side * 171) * s, 470 * s), ((cx + side * 214) * s, 462 * s)], fill=o, width=9 * s)
        img.alpha_composite(self.helmet)
        d = ImageDraw.Draw(img)

        # creion în gură
        if st["pencil"] > 0.01:
            a = -28 + 6 * math.sin(t * 7)
            base = (mx + hw * 0.55, my + 6)
            tip = rot((base[0] + 215, base[1]), base, -a)
            back = rot((base[0] - 25, base[1]), base, -a)
            thick_line(d, P([back, tip]), 34 * s, o)
            thick_line(d, P([back, tip]), 26 * s, (250, 200, 40))
            er2 = rot((base[0] + 185, base[1]), base, -a)
            thick_line(d, P([er2, tip]), 26 * s, (240, 130, 150))
            d.line(P([back, tip]), fill=(215, 160, 20), width=4 * s)

        # picătură de sudoare
        if st["sweat"] > 0.001:
            sy = 380 + 200 * st["sweat"]
            sx = cx + 178
            d.polygon(P([(sx, sy - 58), (sx - 28, sy), (sx + 28, sy)]), fill=(150, 210, 255), outline=o, width=3 * s)
            d.ellipse([(sx - 28) * s, (sy - 26) * s, (sx + 28) * s, (sy + 30) * s], fill=(150, 210, 255), outline=o, width=4 * s)
            d.polygon(P([(sx - 25, sy - 4), (sx, sy - 54), (sx + 25, sy - 4)]), fill=(150, 210, 255))
            d.ellipse([(sx - 12) * s, (sy - 8) * s, (sx) * s, (sy + 6) * s], fill=(255, 255, 255))

        # abur din urechi
        if st["steam"] > 0.01:
            ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
            sd = ImageDraw.Draw(ov)
            for side in (-1, 1):
                for k in range(3):
                    ph = (t * 1.6 + k / 3) % 1.0
                    r = 14 + 34 * ph
                    x = cx + side * (250 + 70 * ph)
                    y = 500 - 150 * ph
                    a = int(220 * (1 - ph) * st["steam"])
                    sd.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=(255, 255, 255, a))
            img.alpha_composite(ov)
        return img.resize((self.HEAD_W, self.HEAD_H), Image.LANCZOS)

    # -- mâini și recuzită (în coordonatele cadrului)
    def _props(self, frame: Image.Image, st: dict, t: float):
        prop = st["prop"]
        if prop == "none":
            return
        s = SS
        k = st["prop_in"]
        o = self.c["outline"]
        if prop == "clipboard":
            box = (40, 1250, 700, 1920)
            lay = Image.new("RGBA", ((box[2] - box[0]) * s, (box[3] - box[1]) * s), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            T = lambda pts: [((x - box[0]) * s, (y - box[1]) * s) for x, y in pts]
            c = (320, 1490 + (1 - k) * 400)
            ang = -10 + 1.5 * math.sin(t * 2)
            corners = [rot(p, c, ang) for p in [(c[0] - 190, c[1] - 260), (c[0] + 190, c[1] - 260),
                                                 (c[0] + 190, c[1] + 260), (c[0] - 190, c[1] + 260)]]
            d.polygon(T(corners), fill=(40, 120, 205), outline=o, width=5 * s)
            paper = [rot(p, c, ang) for p in [(c[0] - 160, c[1] - 215), (c[0] + 160, c[1] - 215),
                                               (c[0] + 160, c[1] + 240), (c[0] - 160, c[1] + 240)]]
            d.polygon(T(paper), fill=(252, 252, 248))
            for i in range(7):
                y = c[1] - 150 + i * 52
                ln = [rot((c[0] - 130, y), c, ang), rot((c[0] + 130 - (i % 3) * 40, y), c, ang)]
                d.line(T(ln), fill=(150, 170, 200), width=4 * s)
            # bife cu roșu
            for i in (1, 3, 4):
                y = c[1] - 150 + i * 52 - 10
                ln = [rot((c[0] - 150, y - 12), c, ang), rot((c[0] - 120, y + 12), c, ang)]
                d.line(T(ln), fill=(220, 40, 40), width=5 * s)
            clip = [rot(p, c, ang) for p in [(c[0] - 70, c[1] - 285), (c[0] + 70, c[1] - 285),
                                              (c[0] + 70, c[1] - 225), (c[0] - 70, c[1] - 225)]]
            d.polygon(T(clip), fill=(190, 196, 204), outline=o, width=4 * s)
            # mâna care îl ține
            hc = rot((c[0] + 175, c[1] + 120), c, ang)
            sleeve = [(hc[0] + 40, hc[1] + 60), (hc[0] - 50, hc[1] + 50), (hc[0] - 120, 1960), (hc[0] + 120, 1960)]
            d.polygon(T(sleeve), fill=self.sleeve, outline=o, width=5 * s)
            d.ellipse(T([(hc[0] - 55, hc[1] - 55), (hc[0] + 55, hc[1] + 60)]), fill=self.c["skin"], outline=o, width=5 * s)
            d.rounded_rectangle(T([(hc[0] - 70, hc[1] - 40), (hc[0] - 10, hc[1] - 5)]), radius=14 * s,
                                fill=self.c["skin"], outline=o, width=4 * s)
            frame.alpha_composite(lay.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), (box[0], box[1]))
        elif prop == "facepalm":
            box = (260, 560, 1080, 1920)
            lay = Image.new("RGBA", ((box[2] - box[0]) * s, (box[3] - box[1]) * s), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            T = lambda pts: [((x - box[0]) * s, (y - box[1]) * s) for x, y in pts]
            dy = (1 - k) * 1000 + 4 * math.sin(t * 3)
            pc = (575, 800 + dy)
            sleeve = [(pc[0] + 20, pc[1] + 95), (pc[0] + 140, pc[1] + 70), (930, 1960), (770, 1960)]
            d.polygon(T(sleeve), fill=self.sleeve, outline=o, width=5 * s)
            d.polygon(T([(pc[0] + 30, pc[1] + 110), (pc[0] + 140, pc[1] + 85), (pc[0] + 150, pc[1] + 125),
                         (pc[0] + 40, pc[1] + 150)]), fill=(222, 232, 245), outline=o, width=4 * s)
            for i in range(4):
                fx = pc[0] - 120 + i * 62
                pts = [(fx, pc[1] - 10), (fx - 22, pc[1] - 160 + abs(i - 1.5) * 18)]
                thick_line(d, T(pts), 66 * s, o)
                thick_line(d, T(pts), 56 * s, self.c["skin"])
            d.rounded_rectangle(T([(pc[0] - 150, pc[1] - 40), (pc[0] + 110, pc[1] + 120)]), radius=60 * s,
                                fill=self.c["skin"], outline=o, width=5 * s)
            thumb = [(pc[0] + 90, pc[1] + 40), (pc[0] + 175, pc[1] - 40)]
            thick_line(d, T(thumb), 66 * s, o)
            thick_line(d, T(thumb), 56 * s, self.c["skin"])
            frame.alpha_composite(lay.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), (box[0], box[1]))
        elif prop == "thumbs":
            box = (580, 1050, 1080, 1920)
            lay = Image.new("RGBA", ((box[2] - box[0]) * s, (box[3] - box[1]) * s), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            T = lambda pts: [((x - box[0]) * s, (y - box[1]) * s) for x, y in pts]
            dy = (1 - k) * 700 + 8 * math.sin(t * 6)
            fc = (830, 1380 + dy)
            sleeve = [(fc[0] - 80, fc[1] + 70), (fc[0] + 80, fc[1] + 70), (fc[0] + 170, 1960), (fc[0] - 120, 1960)]
            d.polygon(T(sleeve), fill=self.sleeve, outline=o, width=5 * s)
            thumb = [(fc[0] - 40, fc[1] - 40), (fc[0] - 40, fc[1] - 150)]
            thick_line(d, T(thumb), 66 * s, o)
            thick_line(d, T(thumb), 56 * s, self.c["skin"])
            d.rounded_rectangle(T([(fc[0] - 90, fc[1] - 70), (fc[0] + 90, fc[1] + 80)]), radius=40 * s,
                                fill=self.c["skin"], outline=o, width=5 * s)
            for i in range(1, 4):
                y = fc[1] - 70 + i * 37
                d.line(T([(fc[0] + 20, y), (fc[0] + 88, y)]), fill=o, width=4 * s)
            frame.alpha_composite(lay.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), (box[0], box[1]))

    def _mark(self, frame: Image.Image, st: dict, t: float):
        mk = st["mark"]
        if mk == "none":
            return
        k = max(0.0, min(st["mark_in"], 1.4))
        if k <= 0.01:
            return
        d = ImageDraw.Draw(frame)
        if mk == "excl":
            f = font(int(190 * k))
            for i, x in enumerate((700, 790)):
                y = 330 + 10 * math.sin(t * 14 + i)
                d.text((x, y), "!", font=f, fill=(230, 40, 40), stroke_width=10, stroke_fill=(255, 255, 255))
        elif mk == "question":
            f = font(int(210 * k))
            y = 300 + 12 * math.sin(t * 3)
            d.text((760, y), "?", font=f, fill=(40, 90, 220), stroke_width=10, stroke_fill=(255, 255, 255))
        elif mk == "hearts":
            for i in range(7):
                ph = (t * 0.45 + i / 7) % 1.0
                x = 160 + (i * 137) % 760 + 30 * math.sin(t * 3 + i)
                y = 1250 - 900 * ph
                r = (26 + 10 * (i % 3)) * min(k, 1.0)
                a = int(255 * min(1.0, (1 - ph) * 1.6))
                ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
                ImageDraw.Draw(ov).polygon(heart_pts(x, y, r), fill=(240, 60, 90, a))
                frame.alpha_composite(ov)
        elif mk == "stars":
            for i, (x, y) in enumerate([(220, 420), (870, 360), (930, 620), (160, 700)]):
                r = (22 + 14 * math.sin(t * 8 + i * 1.7)) * min(k, 1.0)
                pts = []
                for j in range(10):
                    a = math.pi / 5 * j - math.pi / 2
                    rr = r if j % 2 == 0 else r * 0.42
                    pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
                d.polygon(pts, fill=(255, 210, 40), outline=(160, 110, 0))

    # -- un cadru complet
    def frame(self, emotion: str, t: float, blinks=None) -> Image.Image:
        emo = EMOTIONS[emotion]
        st = state_at(emo, t)
        # clipit
        bl = blinks if blinks is not None else emo.get("blinks", [1.9])
        for b in bl:
            if b - 0.07 <= t <= b + 0.09 and st["eye_style"] == "normal":
                ph = (t - (b - 0.07)) / 0.16
                st["lid"] = max(st["lid"], 1 - abs(ph * 2 - 1))
        # mișcare vie
        st["head_angle"] += 1.3 * math.sin(2 * math.pi * t / 2.8)
        st["head_dy"] += 3 * math.sin(2 * math.pi * t / 1.9)
        if st["headshake"] > 0:
            st["head_angle"] += 7 * st["headshake"] * math.sin(2 * math.pi * t * 1.4)
        if st["nod"] > 0:
            st["head_dy"] += 12 * st["nod"] * abs(math.sin(2 * math.pi * t * 1.3))
        if st["laugh"] > 0:
            st["head_dy"] -= 16 * st["laugh"] * abs(math.sin(2 * math.pi * t * 3.2))
            st["head_angle"] += 3 * st["laugh"] * math.sin(2 * math.pi * t * 1.6)
        sx = sy = 0.0
        if st["shake"] > 0:
            sx = st["shake"] * 14 * math.sin(t * 83)
            sy = st["shake"] * 10 * math.sin(t * 61 + 1)

        frame = self.bg.copy()
        breath = 4 * math.sin(2 * math.pi * t / 3.2)
        body_dy = int(round(breath + (st["laugh"] * 6 * abs(math.sin(2 * math.pi * t * 3.2)))))
        frame.alpha_composite(self.body, (0, body_dy) if body_dy >= 0 else (0, 0),
                              (0, 0) if body_dy >= 0 else (0, -body_dy))
        head = self._head(st, t)
        head = head.rotate(st["head_angle"], resample=Image.BICUBIC, center=self.HEAD_PIVOT, expand=False)
        hx = int(round(self.head_origin[0] + st["head_dx"]))
        hy = int(round(self.head_origin[1] + st["head_dy"] + body_dy * 0.6))
        frame.alpha_composite(head, (max(hx, 0), hy), (max(-hx, 0), 0))
        self._props(frame, st, t)
        self._mark(frame, st, t)

        z = st["zoom"] * BASE_ZOOM
        if abs(z - 1) > 1e-3 or sx or sy:
            fc = (540 + sx, 830 + sy)
            cw, ch = W / z, H / z
            x0 = min(max(fc[0] - cw * (fc[0] / W), 0), W - cw)
            y0 = min(max(fc[1] - ch * (fc[1] / H), 0), H - ch)
            if z < 1:
                small = frame.resize((int(W * z), int(H * z)), Image.LANCZOS)
                frame = self.bg.copy()
                frame.alpha_composite(small, (int((W - W * z) / 2 + sx), int((H - H * z) / 2 + sy)))
            else:
                frame = frame.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
        return frame.convert("RGB")


# ---------------------------------------------------------------- construirea pachetului
def encode(frames_iter, out: Path, audio: Path | None, duration: float):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-"]
    if audio:
        cmd += ["-i", str(audio)]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-shortest"]
    cmd += ["-t", f"{duration:.3f}", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fr in frames_iter:
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg a eșuat pentru {out}")


def build_pack(pack_dir: Path, look: dict | None = None, only: list[str] | None = None) -> Path:
    pack_dir = Path(pack_dir)
    (pack_dir / "reactions").mkdir(parents=True, exist_ok=True)
    (pack_dir / "sfx").mkdir(parents=True, exist_ok=True)
    meta_path = pack_dir / "character.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    look = {**DEFAULT_LOOK, **meta.get("look", {}), **(look or {})}
    ch = Character(look)
    sfxlib.write_library(pack_dir / "sfx")
    names = only or list(EMOTIONS)
    stills = {}
    for name in names:
        emo = EMOTIONS[name]
        dur = emo.get("duration", 3.0)
        n = int(round(dur * FPS))
        log(f"  randez „{name}” ({n} cadre)…")
        audio = None
        if emo["sfx"]:
            audio = pack_dir / "sfx" / f"_mix_{name}.wav"
            sfxlib.mix_track([(pack_dir / "sfx" / f"{nm}.wav", at) for nm, at in emo["sfx"]], dur, audio)
        key_t = min(1.2, dur - 0.1)
        frames = []

        def gen():
            for i in range(n):
                fr = ch.frame(name, i / FPS)
                if abs(i / FPS - key_t) < 0.5 / FPS:
                    frames.append(fr)
                yield fr

        encode(gen(), pack_dir / "reactions" / f"{name}.mp4", audio, dur)
        if frames:
            stills[name] = frames[0]
        if audio:
            audio.unlink(missing_ok=True)

    # previzualizare cu toate emoțiile
    if stills:
        cols = 4
        tw, th = 270, 480
        rows = math.ceil(len(stills) / cols)
        sheet = Image.new("RGB", (cols * tw, rows * (th + 40)), (24, 24, 28))
        dd = ImageDraw.Draw(sheet)
        for i, (nm, im) in enumerate(stills.items()):
            x, y = (i % cols) * tw, (i // cols) * (th + 40)
            sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
            dd.text((x + 10, y + th + 6), nm, font=font(26), fill=(240, 240, 240))
        sheet.save(pack_dir / "preview.jpg", quality=88)

    meta.update({
        "name": look.get("name", "Personaj"),
        "kind": meta.get("kind", "procedural"),
        "size": [W, H], "fps": FPS,
        "bg_color": list(look["bg_bottom"]),
        "face_center": [540, 830],
        "look": {k: list(v) if isinstance(v, tuple) else v for k, v in look.items()},
        "reactions": {k: {"file": f"reactions/{k}.mp4", "label": v["label"], "use": v["use"],
                          "duration": v.get("duration", 3.0)}
                      for k, v in EMOTIONS.items() if (pack_dir / "reactions" / f"{k}.mp4").exists()},
    })
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    return pack_dir


def avatar(out: Path, look: dict | None = None, emotion: str = "smile", t: float = 1.2):
    """Poza de profil: fața personajului, încadrată pentru cercul de pe Instagram."""
    fr = Character(look).frame(emotion, t)
    fr.crop((50, 290, 1030, 1270)).resize((1080, 1080), Image.LANCZOS).save(out)
    return out


def still(emotion: str, t: float, out: Path, look: dict | None = None):
    Character(look).frame(emotion, t).save(out)


def ensure_tools():
    if not shutil.which("ffmpeg"):
        raise SystemExit("Lipsește ffmpeg. Instalează-l (macOS: brew install ffmpeg; Ubuntu: sudo apt install ffmpeg).")
