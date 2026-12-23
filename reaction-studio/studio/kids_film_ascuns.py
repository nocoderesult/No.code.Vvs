"""„Îl găsești pe Blup?” (blender/ascuns.py): muzica, sunetele și ce e scris pe ecran. Fiecare rundă are aceleași 8 bătăi: cade
între fructe, se caută pe vârfuri în minor, iar surpriza vine mereu pe bătaia a șasea, în major și cu un ton mai sus decât înainte.
Chicotitul se aude din partea în care stă ascuns, iar fructele se aud căzând la loc după aceeași săritură ca în imagine.

  python -m studio.kids_film_make DIR_FILM - OUT ro,en ascuns"""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import kids_film_brad as B
from . import kids_film_cadou as C
from . import kids_film_make as K
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_film_contrarii import glas, lipeste, tunde
from .kids_film_stranut import limita
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import ascuns as F  # noqa: E402  (așezarea și momentele: aceleași ca în imagine)

NUME, SETURI = "il-gasesti-pe-blup", ("ascuns",)
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = {k: f for k, f in F.SAY}
SCRIS = {"ro": ("Îl găsești pe Blup?",), "en": ("Can you find Blup?",)}
SIACUM = {"ro": ("Și acum?",), "en": ("And now?",)}
CUVINTE = {"ro": ("CĂPȘUNĂ", "PORTOCALĂ", "PEPENE", "AICI!"), "en": ("STRAWBERRY", "ORANGE", "WATERMELON", "HERE!")}
CUL = ((222, 22, 40), (238, 104, 0), (24, 138, 48), (233, 48, 118))
ROZ, MOV = (233, 48, 118), (70, 22, 74)
RU, BOL = F.RUNDE, F.BOL
GASIT = (*(q["re"] for q in RU), BOL["re"])  # când se umple fiecare cerculeț
FG, PZ, MR, GT, TU, GL, ST, BR, CL, CE, HP, TI, SP, FL = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14
PROG = {FG: 70, PZ: 45, MR: 12, GT: 24, TU: 58, GL: 9, ST: 44, BR: 61, CL: 71, CE: 8, HP: 46, TI: 47, SP: 114, FL: 74}


# ---------------------------------------------------------------- muzica
def music(path: Path):
    """120 BPM, pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))

    def gasit(re, up, tare=0):
        """„Te-am găsit!”: cu-cu-ul întors pe dos, cu toată fanfara."""
        drum(re, 49, 104 + 10 * tare, 1.4); drum(re, 36, 122); add(re, TI, "C2", 104, .5, up); add(re, TU, "C2", 108, .45, up); add(re + 12, TU, "G2", 92, .4, up); drum(re + 12, 36, 92)
        for x in ("C4", "E4", "G4", "C5"): add(re, BR, x, 96 + 8 * tare, .34, up)
        for f, x, d in ((0, "G5", .42), (6, "E5", .42), (12, "G5", .2), (15, "A5", .2), (18, "C6", .55)): add(re + f, CL, x, 90, d, up); add(re + f, GL, x, 58, d, up + 12); add(re + f, SP, x, 84, d, up)
        for f in (6, 9, 18, 21): [add(re + f + .25 * j, GT, x, 64 if f % 12 == 6 else 48, .24, up + 12) for j, x in enumerate(("C4", "E4", "G4"))]
        for f in range(0, 24, 3): drum(re + f, 70, 50 if f % 6 == 0 else 34)
        for f in (6, 18): drum(re + f, 39, 74)
    for k, q in enumerate(RU):
        im, re, la, up = q["im"], q["re"], q["la"], 2 * k
        # cade între fructe: bum, apoi marimba se rostogolește odată cu ele
        drum(im, 49, 84, 1.2); drum(im, 36, 120); drum(im, 41, 104); add(im, TI, "A2", 108, .6, up); add(im, TU, "A1", 100, .4, up)
        for i, x in enumerate(("E6", "C6", "A5", "E5", "D#5", "C5", "A4")): add(im + 3 + 2.1 * i, MR, x, 76 - 5 * i, .2, up); drum(im + 3 + 2.1 * i, 60 if i % 2 else 61, 52 - 4 * i)
        # căutarea: pe vârfuri, în minor; cu-cu-ul fluierului întreabă „unde ești?”
        for i, x in enumerate(("A2", "E2", "A2", "E2")): f = im + 12 + 12 * i; add(f, PZ, x, 78, .25, up); add(f, FG, x, 58, .3, up); drum(f, 76 if i % 2 == 0 else 77, 58)
        for f, x in ((18, "C4"), (21, "B3"), (24, "C4"), (30, "E4"), (36, "D#4"), (42, "E4"), (48, "F4"), (51, "E4"), (54, "F4"), (57, "G#4")): add(im + f, PZ, x, 62 + f // 3, .2, up + 12); add(im + f, FG, x, 40 + f // 4, .2, up)
        for f, a, b in (((14, "G5", "E5"),) if k else ()) + ((44, "A5", "F5"),): add(im + f, FL, a, 72, .42, up); add(im + f + 6, FL, b, 66, .8, up)
        for x in ("A4", "C5", "E5"): add(im + 36, ST, x, 40, 1.0, up); add(im + 48, ST, x, 66, .98, up + 1)
        for i in range(9): drum(re - 9 + i, 38, 18 + 8 * i, .08); add(re - 9 + i, TI, "E2", 34 + 7 * i, .1, up)
        gasit(re, up)
        # sare la taraba următoare: harpa urcă, tobele îl prind
        for i, x in enumerate(("G4", "B4", "D5", "F5", "G5", "B5", "D6", "F6")): add(la + 1.3 * i, HP, x, 56 + 5 * i, .4, up)
        for i in range(10): drum(la + 1 + i, 38, 16 + 6 * i, .08)
    # bolul: numai cutia muzicală și ceasul… apoi nimic
    for f, x in ((300, "C6"), (303, "G5"), (306, "D#5"), (312, "C5"), (318, "D5"), (321, "D#5"), (324, "G5"), (330, "D5"), (336, "C5")): add(f, CE, x, 74 - (f - 300) // 3, .6)
    drum(300, 81, 70, .8); drum(300, 36, 84)
    for i, (f, x) in enumerate(((300, "C3"), (312, "G2"), (324, "C3"), (336, "G2"))): add(f, PZ, x, 70 - 8 * i, .25); drum(f, 76 if i % 2 == 0 else 77, 54 - 8 * i)
    for f in (339, 343): add(f, TI, "C2", 44, .3)
    for i, x in ((0, "C6"), (2.5, "E6"), (9, "G6")): add(BOL["ochi"] + i, PZ, x, 100, .2); add(BOL["ochi"] + i, GL, x, 74, .3)
    gasit(BOL["re"], 0, 1); add(384, TU, "C2", 96, .4); drum(384, 36, 104)
    for f, x, d in ((384, "E6", .22), (387, "D6", .22), (390, "C6", .45)): add(f, CL, x, 92, d); add(f, GL, x, 58, d, 12); add(f, SP, x, 86, d)
    for f in range(384, 396, 3): drum(f, 70, 46)
    drum(390, 39, 76)
    # săritura cea mare, peste reluare: totul urcă, stă o clipă sus și cade în prima rundă
    la = BOL["la"]; drum(la, 49, 96, 1.4); drum(la, 36, 112)
    for i, x in enumerate(("C5", "E5", "G5", "A5", "C6", "D6", "E6", "G6", "A6", "C7")): add(la + 1.3 * i, HP, x, 54 + 4 * i, .5)
    for f, x, d in ((la, "A5", .45), (la + 6, "C6", .45), (la + 12, "B5", .22), (la + 15, "C6", .22), (la + 18, "D6", .9)): add(f, CL, x, 86, d); add(f, GL, x, 48, d, 12)
    for f, x in ((la, "F2"), (la + 12, "G2"), (la + 24, "G2")): add(f, TU, x, 92, .4); drum(f, 36, 88)
    for f, c in ((la + 6, ("C4", "F4", "A4")), (la + 18, ("B3", "D4", "G4")), (la + 30, ("B3", "D4", "F4"))): [add(f + .25 * j, GT, x, 60, .3, 12) for j, x in enumerate(c)]; drum(f, 39, 64)
    for x in ("G4", "B4", "D5", "F5"): add(la + 24, ST, x, 58, .98); add(0, ST, x, 66, .95)
    for i in range(12): drum(la + 24 + i, 38, 12 + 3 * i, .08); drum(i, 38, 44 + 5 * i, .08); add(i, TI, "G2", 40 + 6 * i, .1)
    add(0, GL, "G6", 60, .5); drum(0, 81, 60, .6)
    render(E, path, PROG, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- sunetele
def poc(f: float, dur=.10, seed=0) -> np.ndarray:
    """Un fruct care cade la loc: „poc” moale, cu miez."""
    m = int(S.SR * dur); t = np.arange(m) / S.SR; r = np.random.default_rng(seed); ph = 2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t / .012))) / S.SR; z = R.trece_banda(r.standard_normal(m), 300, 2600); return np.sin(ph) * np.exp(-t / .030) * np.minimum(1, t / .0015) + .30 * z / np.abs(z).max() * np.exp(-t / .010)


def cad_la_loc(L: int) -> np.ndarray:
    """Toate fructele din lăzi, din aceleași sărituri ca în imagine."""
    o = np.zeros((L + S.SR, 2)); rng = np.random.default_rng(4); ton = {"capsuna": 330, "portocala": 250, "pepene": 135}
    for i, q in enumerate(RU):
        for t0, (cx, cy), amp in F.lovituri(i):
            for j, u in enumerate(F.FR[i]):
                d = math.hypot(u["x"] - cx, u["y"] - cy); h = amp * math.exp(-d / 2.4)
                if h < .07: continue
                f = t0 + 1.5 * d + 48 * math.sqrt(2 * h / 30); x = poc(ton[q["n"]] * rng.uniform(.88, 1.16), .10 if i < 2 else .16, j) * min(1.0, h / .9) ** .8; k = int(f / FPS * S.SR); p = float(np.clip(.5 + (u["x"] - F.PAS * i) / 7, .15, .85)); o[k:k + len(x), 0] += x * (1 - p); o[k:k + len(x), 1] += x * p
    return o[:L]


def portelan(f=1180.0, dur=.5) -> np.ndarray:
    """Bolul așezat pe masă: „clonc”, de porțelan."""
    t = np.arange(int(S.SR * dur)) / S.SR; return sum(g * np.sin(2 * np.pi * f * k * t) * np.exp(-t / d) for k, g, d in ((1, .6, .09), (1.83, .4, .06), (2.71, .25, .035), (.42, .5, .05))) * np.minimum(1, t / .0008)


def pasare(seed: int) -> np.ndarray:
    """O vrăbiuță din piață: trei ciripituri."""
    r = np.random.default_rng(seed); o = np.zeros(int(.5 * S.SR))
    for i in range(3): x = S.whistle(r.uniform(3600, 4300), r.uniform(4600, 5400), .055, 0, .7); k = int((.02 + .12 * i) * S.SR); o[k:k + len(x)] += x
    return o


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(frame / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "magic": "kids/m/magic.wav", "tada": "kids/tada.wav"}.items()}
    put(Mz, R.citeste(mu), 0); Mz *= 10 ** (-18.5 / 20) / (np.sqrt((Mz ** 2).mean()) + 1e-9); X += cad_la_loc(L) * .42
    put(X, S.whistle(1500, 420, .48, 5, 1.1), 0, .15)
    for i, q in enumerate(RU):
        im, hi, re, la = q["im"], q["hi"], q["re"], q["la"]; p = float(np.clip(.5 + (F.EL[i]["x"] - F.PAS * i) / 4.2, .2, .8))
        # plonjonul: frunze și un buf moale
        put(X, S.thump(.5), im, .85); put(X, C.fosnet(.55, 3 + i, 900, 7000, 70), im - .5, .30); put(X, S.boing(120 - 14 * i, .4, .6), im + 1, .22); put(X, S.swish(.35, 300, 3200, 5 + i), im, .20)
        # se dă de gol: foșnește și saltă; apoi trage cu ochiul
        for j in range(4): put(X, C.fosnet(.10, 20 + 5 * i + j, 1500, 7000, 90), hi + 2.6 * j, .13, p); put(X, S.boing(300 + 30 * j, .12, .6), hi + 2.6 * j, .07, p)
        for f, h in (((hi + 11, 900), (re - 4, 1100)), ((re - 10, 900), (re - 8.6, 1100)), ((hi, 760), (re - 4, 1000), (re - 3, 1200)))[i]: put(X, S.bloop(h * .5, h * 1.25, .08), f, .40, p)
        put(X, S.bloop(700, 1000, .05), (hi + 15, re - 4, hi + 5)[i], .14, p)
        # iese!
        put(X, fx["pop"], re - .3, .75); put(X, S.bloop(240, 1300, .15), re - .5, .42, p); put(X, S.swish(.4, 400, 5600, 30 + i), re, .28); put(X, S.thump(.35), re + 9, .50); put(X, S.boing(185 + 18 * i, .5, 1.6), re + 9, .16); put(X, fx["sparkle"], re + 2, .12)
        put(X, S.boing(230 + 18 * i, .24, 1.2), re + 21, .12)
        # se lasă pe vine și sare: în aer se face iar roz
        put(X, C.scartiit(260, 420, .16, i + 3), la - 5, .07); put(X, S.whistle(420, 1500, .42, 0, .8), la, .15); put(X, S.swish(.5, 300, 6000, 40 + i), la - 1, .38); put(X, fx["magic"], la + 1, .10)
    # bolul: ajunge, se clatină; căpșuna din vârf tremură; liniște
    v, hi, oc, gu, re, la = (BOL[k] for k in ("vine", "hi", "ochi", "gura", "re", "la"))
    for f, g in ((v + 3, .50), (v + 6.2, .30), (v + 8.6, .18), (v + 10.5, .10)): put(X, portelan(1180 + 40 * g), f, g)
    for j in range(5): put(X, C.fosnet(.09, 50 + j, 1800, 8000, 90), hi + 2.6 * j, .11, .52); put(X, poc(420 + 30 * j, .07, j), hi + 1 + 2.6 * j, .12, .52)
    for f, h in ((oc, 900), (oc + 2, 1150), (gu, 700)): put(X, S.bloop(h * .5, h * 1.3, .10), f, .55)
    for f in (oc + 5, oc + 8): put(X, S.bloop(760, 1000, .045), f, .15)
    put(X, fx["pop"], re, .85); put(X, S.thump(.45), re + 1, .85); put(X, S.boing(150, .6, 1.8), re + 1, .30); put(X, fx["tada"], re + 1, .11); put(X, fx["sparkle"], re + 3, .26); put(X, portelan(1320, .3), re + 5, .16)
    for j, u in enumerate((3, 4.2, 5.1, 6.4, 7.2, 8.3)): put(X, poc((330, 250, 340, 250, 330, 330)[j], .10, 60 + j), re + 6 + u, .20, .35 + .06 * j)
    # sare: fructele zboară, iar el pleacă la căpșuni
    put(X, C.scartiit(240, 460, .2, 9), la - 6, .08); put(X, S.whistle(360, 1700, .8, 3, .7), la, .15); put(X, S.swish(.8, 300, 6500, 60), la - 1, .42); put(X, fx["magic"], la + 2, .10)
    for j in range(9): put(X, S.bloop(500 + 70 * j, 1100 + 90 * j, .06), la + 1 + .9 * j, .15, .3 + .05 * j)
    for f, g in ((58, .05), (128, .05), (225, .06), (312, .07)): put(X, pasare(int(f)), f, g, .25 if int(f) % 2 else .78)

    # vocea; chicotitul se aude de unde stă ascuns, înfundat de fructe
    def clip(k): f = P / "kids" / "v" / (lang if k != "hihi" else "ro") / f"f_{k}.mp3"; return tunde(S.load(f), .02)

    def zi(x, f, g=1.0, pan=.5):
        x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.02 * S.SR); x = x.copy(); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f, g, pan)
    for k, f in SAY.items(): zi(clip(k), f, 1.10 if k == "aici" else 1.0)
    h = clip("hihi")
    for (f, d, ton, p), g in zip(((RU[0]["hi"], .62, 1.0, .72), (RU[1]["hi"], .62, 1.05, .24), (RU[2]["hi"], .95, .97, .30), (hi, .62, 1.0, .5)), (.46, .46, .50, .40)): x = glas(h, ton)[:int(d * S.SR)]; m = R.trece_banda(x, 240, 2100); zi(.75 * m / (np.abs(m).max() + 1e-9) + .25 * x / np.abs(x).max(), f, g, p)
    zi(h[:int(.95 * S.SR)], 381, .62)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    t = np.arange(L) / S.SR * FPS; ies = sum(((t > q["re"]) & (t < q["re"] + 26)).astype(float) for q in RU); e = e * (.66 + .16 * ies)[:, None]  # numele fructului se spune chiar peste aterizare: acolo îi facem mai mult loc
    Mz *= 1 - e; X *= 1 - e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, SAY)


# ---------------------------------------------------------------- ce se vede scris
@lru_cache(None)
def disc(fel: str, inel: tuple, s=3) -> Image.Image:
    """Cerculețul alb: „?” cât nu e găsit, apoi Blup în costumul lui. La dublul mărimii de pe ecran."""
    r = 66; w = (2 * r + 60) * s; c = w / 2; z = Image.new("RGBA", (w, w), (0, 0, 0, 0)); m = Image.new("L", (w, w), 0); ImageDraw.Draw(m).ellipse((c - r * s, c - r * s + 7 * s, c + r * s, c + r * s + 7 * s), fill=120); q = Image.new("RGBA", (w, w), (30, 16, 60, 0)); q.putalpha(m.filter(ImageFilter.GaussianBlur(6 * s))); z.alpha_composite(q); D = ImageDraw.Draw(z)
    D.ellipse((c - r * s, c - r * s, c + r * s, c + r * s), fill=(*inel, 255)); t = 8 * s; D.ellipse((c - r * s + t, c - r * s + t, c + r * s - t, c + r * s - t), fill=(255, 255, 255, 255))
    if fel == "?": D.text((c, c + 5 * s), "?", font=K.font(100 * s, False), fill=(*inel, 255), anchor="mm")
    return z.resize((w * 2 // s, w * 2 // s), Image.LANCZOS)


@lru_cache(None)
def iconita(fel: str) -> Image.Image:
    z = Image.open(K.PUB / "kids" / "ascuns" / f"{fel}.png").convert("RGBA"); return z.crop(z.getbbox())


def gasite(im: Image.Image, f: int):
    """Rândul de jos: patru cerculețe; al patrulea rămâne „?” până la sfârșit, de asta te uiți până la capăt."""
    for i, (n_, re) in enumerate(zip(("capsuna", "portocala", "pepene", "bol"), GASIT)):
        k = K.spring((f - 46 - 2 * i) / FPS) * float(np.clip((BOL["la"] + 8 + 2 * i - f) / 5, 0, 1))
        if k < .04: continue
        acum = f < re and (i == 0 or f >= GASIT[i - 1] + 24); x, y, rot = 540 + (i - 1.5) * 158, 1540, 0.0
        if acum: k *= 1 + .07 * math.sin(f / 12 * 2 * math.pi); rot = 7 * math.sin(f / 12 * math.pi)
        z = disc("?" if f < re else "plin", (ROZ if acum else (188, 170, 204)) if f < re else CUL[i]); w = int(z.width / 2 * k)
        if f >= re and f - re < 9: u = (f - re) / 9; r = int(66 * (1 + 1.0 * u)); t = Image.new("RGBA", (r * 2 + 24,) * 2, (0, 0, 0, 0)); ImageDraw.Draw(t).ellipse((12, 12, r * 2 + 12, r * 2 + 12), outline=(*CUL[i], int(230 * (1 - u))), width=max(2, int(13 * (1 - u)))); lipeste(im, t, x, y)
        lipeste(im, z.resize((w, w), Image.LANCZOS).rotate(rot, Image.BICUBIC), x, y)
        if f >= re: q = iconita(n_); s = 122 / max(q.size) * k * (.45 + .55 * K.spring((f - re + 1) / FPS)) * (1 + .35 * math.exp(-(f - re) / 3.5)); lipeste(im, q.resize((max(1, int(q.width * s)), max(1, int(q.height * s))), Image.LANCZOS), x, y)


def eticheta(im: Image.Image, L: tuple, y: int, a: float, accent="", k=1.0):
    """Eticheta albă, cu cât se vede din ea (a)."""
    if a <= .02: return
    z = B.eticheta(L, accent, ROZ)
    if a < 1: z = z.copy(); z.putalpha(z.split()[3].point(lambda v: int(v * a)))
    if k != 1: q = z.resize((int(z.width * k), int(z.height * k)), Image.LANCZOS); lipeste(im, q, 540, y + z.height / 2)
    else: im.alpha_composite(z, (0, y))


@lru_cache(None)
def marime(t: str, lat=900, sus=196) -> int:
    while sum(K.letter(c, sus, (0, 0, 0))[1] for c in t) + sus * .045 * (len(t) - 1) > lat: sus -= 4
    return sus


def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    im = im.convert("RGBA"); gasite(im, f)
    # titlul stă cât ține prima căutare; e la fel în ultimele și în primele cadre, ca reluarea să nu se vadă
    a = 1.0 if f < RU[0]["re"] - 5 else float(np.clip((RU[0]["re"] - f) / 5, 0, 1))
    if f >= N - 10: a = float(np.clip((f - N + 11) / 6, 0, 1))
    eticheta(im, SCRIS[lang], 262, a, "Blup")
    v, oc = BOL["vine"], BOL["ochi"]
    if v + 5 <= f < oc + 2: e = K.spring((f - v - 4) / FPS); eticheta(im, SIACUM[lang], 262, float(np.clip((oc + 2 - f) / 4, 0, 1)), k=max(.05, e) * (1 + .03 * math.sin(f / 12 * 2 * math.pi)))
    for i, (t, re) in enumerate(zip(CUVINTE[lang], GASIT)):
        b = RU[i]["la"] + 4 if i < 3 else BOL["la"] + 4
        if re + 1 <= f < b: K.draw(im, t, [CUL[i]], 540, 452 if i < 3 else 374, marime(t), (f - re) / FPS, (b - f) / FPS)
    return im


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / "muzica.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / "muzica.wav", o / f"mix_{lg}.wav"), tr))
