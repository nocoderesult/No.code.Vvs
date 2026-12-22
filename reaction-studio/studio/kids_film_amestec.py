"""„Ce culoare iese?” (blender/amestec.py): muzica proprie, efectele și ce e scris pe ecran: bila + bila = ? apoi numele
culorii. Montajul propriu-zis e cel comun:

  python -m studio.kids_film_make DIR_FILM - OUT ro,en amestec"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from . import kids_film_make as K
from . import kids_film_sound as S
from .kids_music import n, render

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "blender"))
NUME, SETURI, N, FPS = "ce-culoare-iese", ("culori", "amestec"), 480, 24
SAY = {"red": 25, "andyellow": 66, "ask": 89, "orange": 135, "yb": 170, "guess": 236, "green": 267, "br": 328, "purple": 363, "oops": 453}  # la fel ca în blender/amestec.py
# rundele: (bila 1, bila 2, semnul întrebării, POC, sfârșit, culoarea 1, culoarea 2, rezultatul)
RUNDE = [(12, 60, 84, 132, 167, "rosu", "galben", "portocaliu", "orange"), (171, 185, 228, 264, 299, "galben", "albastru", "verde", "green"), (312, 318, 326, 360, 395, "albastru", "rosu", "mov", "purple")]
WORDS = {"ro": {"orange": "PORTOCALIU", "green": "VERDE", "purple": "MOV"}, "en": {"orange": "ORANGE", "green": "GREEN", "purple": "PURPLE"}}
INK = {"rosu": (214, 22, 34), "galben": (255, 205, 24), "albastru": (24, 84, 224), "portocaliu": (240, 104, 8), "verde": (22, 150, 48), "mov": (120, 48, 204), "alb": (222, 230, 244), "bleu": (112, 186, 250), "galbui": (255, 226, 120), "roz": (244, 74, 142)}


# ---------------------------------------------------------------- muzica
def music(path: Path):
    """120 BPM. Fiecare rundă: gustare pe vârfuri (pizzicato, xilofon), vârtej care urcă, apoi POC și toată formația.
    Rundele urcă câte un ton; la sughiț rămâne doar un fagot șiret, iar ultima măsură cheamă începutul."""
    E = []; GL, GT, TU, PZ, XY, BR, CL, FG = 0, 1, 2, 3, 4, 5, 6, 7
    add = lambda t, ch, note, vel, d: E.append((max(0, t), ch, note, vel, d))
    drum = lambda t, k, v, d=.2: E.append((max(0, t), 9, k, v, d))
    M = {"C": ("C4", "E4", "G4"), "F": ("C4", "F4", "A4"), "G": ("B3", "D4", "G4"), "Am": ("C4", "E4", "A4")}
    BUC = [[("G4", 0, .5), ("C5", .5, .5), ("E5", 1, .75), ("D5", 1.75, .25), ("C5", 2, .5), ("G4", 2.5, .4)], [("E5", 0, .5), ("D5", .5, .5), ("C5", 1, .5), ("G4", 1.5, .5), ("A4", 2, .5), ("C5", 2.5, .4)], [("C5", 0, .5), ("E5", .5, .5), ("G5", 1, .75), ("E5", 1.75, .25), ("D5", 2, .5), ("C5", 2.5, .4)]]

    def varf(t0, t1, up, mel=True):
        """Pe vârfuri: „mmm, ce bun!”."""
        t = t0; i = 0
        while t < t1 - .01:
            add(t, TU, n(("C3", "G2")[i % 2]) + up, 78, .3); drum(t, 76 if i % 2 else 77, 52); drum(t + .5, 70, 44)
            for x in M["C" if i % 4 < 2 else "F"]: add(t + .5, PZ, n(x) + up, 62, .22)
            if mel: a, b = (("E5", "G5"), ("E5", "C5"), ("D5", "F5"), ("E5", "C5"))[i % 4]; add(t, XY, n(a) + up, 74, .2); add(t + .5, XY, n(b) + up, 68, .2); add(t, CL, n(a) - 12 + up, 52, .3)
            t += 1; i += 1

    def hap(t, up): drum(t, 36, 112); drum(t, 47, 96); add(t, TU, n("C2") + up, 112, .35); drum(t, 55, 60, .4)

    def vartej(t0, t1, up):
        """Vârtejul: note care se rotesc tot mai repede și urcă."""
        t = t0; i = 0; L = t1 - t0
        while t < t1 - .06:
            k = (t - t0) / L; sc = ["C4", "E4", "G4", "B4", "G4", "E4"]; add(t, XY, n(sc[i % 6]) + up + int(k * 7), int(50 + 46 * k), .16); add(t, PZ, n(sc[(i + 2) % 6]) + up + int(k * 7), int(42 + 40 * k), .16)
            if k > .45: drum(t, 38, int(26 + 70 * (k - .45) / .55), .08)
            t += .5 if k < .3 else (.25 if k < .8 else .125); i += 1
        for q in np.arange(t0, t1 - .1, .5): add(q, FG, n("G2") + up + int((q - t0) / L * 5), 74, .35); drum(q, 36, 70)

    def poc(t0, up, mel, big=False):
        drum(t0, 49, 118, 1.4); drum(t0, 36, 120)
        for q in range(3):
            c = M[("C", "F", "G")[q]]; b = t0 + q
            for j, x in enumerate(c): add(b + .5 + j * .015, GT, n(x) + 12 + up, 80, .35); add(b + .5, PZ, n(x) + up, 58, .3)
            add(b, TU, n(("C2", "F2", "G2")[q]) + up, 110, .6); drum(b, 36, 104); drum(b + .5, 39, 96); drum(b, 42, 58); drum(b + .5, 54, 60); drum(b + .25, 70, 40); drum(b + .75, 70, 38)
        for x, s, d in mel:
            add(t0 + s, GL, n(x) + 12 + up, 112, d); add(t0 + s, XY, n(x) + 12 + up, 86, d * .6); add(t0 + s, CL, n(x) + up, 72, d * .85)
            if big: add(t0 + s, BR, n(x) + up, 76, d * .8); add(t0 + s, BR, n(x) - 12 + up, 68, d * .8)
        for i, x in enumerate(["C5", "E5", "G5", "C6", "E6"]): add(t0 + i * .07, GL, n(x) + up, 92, .4)

    # runda 1: 0–14 bătăi
    for i, x in enumerate(["G5", "E5", "C5", "G4"]): add(i * .25, XY, n(x) + 12, 88 - 4 * i, .2)
    drum(0, 55, 84, .6); hap(1, 0); varf(2, 4, 0); add(4, XY, n("G5"), 84, .2); add(4.25, XY, n("C6"), 88, .2); hap(5, 0); varf(5.5, 6.5, 0, False); vartej(6.5, 10.85, 0); poc(11, 0, BUC[0])
    # runda 2: 14–25
    varf(14, 17, 2); add(17, XY, n("G5") + 2, 84, .2); add(17.35, XY, n("B5") + 2, 88, .2); hap(18, 2); hap(18.5, 4); vartej(19, 21.85, 2); poc(22, 2, BUC[1])
    # runda 3: 25–33
    for i, x in enumerate(["C6", "A5", "F5", "D5"]): add(25 + i * .22, XY, n(x) + 4, 84, .2); add(25.4 + i * .2, CL, n(x) - 8, 60, .2)
    hap(26, 4); hap(26.5, 5); vartej(27, 29.85, 4); poc(30, 4, BUC[2], True)
    # sughițul: 33–40
    for t, x in ((33, "C3"), (33.5, "G2"), (34.5, "E3"), (35.5, "G3"), (36.25, "A3"), (36.5, "B3"), (36.75, "C4")): add(t, FG, n(x), 88, .3); drum(t, 77, 50)
    for t in (34, 35, 36): add(t, XY, n("C6"), 90, .12); drum(t, 76, 96); drum(t + .5, 70, 50)
    drum(37.08, 47, 112); drum(37.08, 55, 90, .6); add(37.08, TU, n("G1"), 118, .4)
    for t, c in ((38, "F"), (38.5, "G"), (39, "G")):
        for j, x in enumerate(M[c]): add(t + j * .015, GT, n(x) + 12, 74, .35); add(t, PZ, n(x), 62, .3)
        drum(t, 39, 78)
    for t, x in ((38, "A5"), (38.5, "B5"), (39, "D6"), (39.5, "B5")): add(t, GL, n(x), 100, .4); add(t, CL, n(x) - 12, 60, .35)
    add(38, TU, n("F2"), 100, .5); add(39, TU, n("G2"), 104, .8); drum(39.5, 76, 90)
    render(E, path, {GL: 9, GT: 24, TU: 58, PZ: 45, XY: 13, BR: 61, CL: 71, FG: 70}, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- efecte
def gulp() -> np.ndarray:
    """Înghițitura: „glup!”, un ton care cade și se închide."""
    a = S.bloop(520, 150, .13); b = S.bloop(180, 320, .10); x = np.zeros(int(S.SR * .30)); x[:len(a)] += a; k = int(S.SR * .13); x[k:k + len(b)] += b * .8; return x


def hic() -> np.ndarray:
    """Sughiț: aer scurt, apoi un „hâc” care sare în sus."""
    t = np.arange(int(S.SR * .13)) / S.SR; f = 330 * (3.2 ** (t / .13)); ph = 2 * np.pi * np.cumsum(f) / S.SR; v = (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * np.minimum(1, t / .006) * np.minimum(1, (.13 - t) / .02); return np.concatenate([S.swish(.05, 1200, 6000, 3) * .35, v * .55])


def rag() -> np.ndarray:
    """Râgâitul de jeleu: „bluuup”, bule groase care se sparg."""
    d = .42; t = np.arange(int(S.SR * d)) / S.SR; f = 92 + 60 * np.sin(np.pi * t / d) + 14 * np.sin(2 * np.pi * 23 * t); ph = 2 * np.pi * np.cumsum(f) / S.SR; x = sum(np.sin(k * ph) / k ** .8 for k in range(1, 9)) * (.62 + .38 * np.sign(np.sin(2 * np.pi * 21 * t))) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .07)
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [140, 1500], "band", fs=S.SR, output="sos"), x) * .34


def fierbe(dur: float, seed: int) -> np.ndarray:
    """Vârtejul din burtă: bule din ce în ce mai dese."""
    rng = np.random.default_rng(seed); x = np.zeros(int(S.SR * (dur + .3))); t = 0.0
    while t < dur:
        k = t / dur; f = rng.uniform(240, 460) * (1 + 1.1 * k); b = S.bloop(f, f * rng.uniform(1.3, 2.0), rng.uniform(.05, .11)) * (.35 + .65 * k) * rng.uniform(.5, 1); i = int(t * S.SR); x[i:i + len(b)] += b[:len(x) - i]; t += rng.uniform(.5, 1.2) * (.16 - .115 * k)
    return x


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    import subprocess
    L = int(S.SR * N / FPS); M = np.zeros((L, 2)); F = np.zeros((L, 2)); V = np.zeros(L); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(frame / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        if dst.ndim == 1: dst[k:k + m] += x[:m]
        else: x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "magic": "kids/m/magic.wav", "tada": "kids/tada.wav"}.items()}
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mu), "-ar", str(S.SR), "-ac", "2", "-f", "f32le", "-"], check=True, capture_output=True).stdout
    put(M, np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float), 0); M *= 10 ** (-19.5 / 20) / (np.sqrt((M ** 2).mean()) + 1e-9)
    # bilele: aruncarea, zborul, „ham”, înghițitura
    put(F, S.whistle(1900, 760, .46, 8, 1.2), 0, .20)
    for a, b, pan in ((48, 60, .72), (203, 216, .32), (207, 222, .70), (300, 312, .22), (305, 318, .80)): put(F, S.swish(.22, 500, 4200, a), a - 2, .34, pan); put(F, S.whistle(620, 1350, (b - a) / FPS * .5, 9, .8), a, .13, pan); put(F, S.whistle(1350, 640, (b - a) / FPS * .5, 9, 1.2), (a + b) / 2, .14, pan)
    for a in (12, 60, 216, 222, 312, 318): put(F, S.thump(.22), a, .62); put(F, fx["pop"], a, .30); put(F, gulp(), a + 2, .72)
    for a in (16, 64, 224, 320): put(F, S.boing(200, .4, .9), a, .22)
    # vârtejurile și tremuratul de dinainte
    for i, (a, b) in enumerate(((74, 131), (228, 263), (324, 359))):
        x = fierbe((b - a) / FPS, 5 + i); put(F, x, a, .40); put(F, S.swish((b - a) / FPS + .1, 260, 2600, 20 + i) * np.linspace(.2, 1, int(S.SR * ((b - a) / FPS + .1))), a, .30); put(F, S.whistle(300, 980, .62, 16, 1.4), b - 15, .17)
    # POC!
    for i, a in enumerate((132, 264, 360)):
        put(F, S.bloop(180, 1250, .16), a - 1, .95); put(F, fx["pop"], a - .3, .95); put(F, S.thump(.4), a, .9); put(F, S.boing(150, .6, 1.6), a + 1, .34); put(F, fx["sparkle"], a + 2, .30); put(F, fx["magic"], a + 1, .16)
        rng = np.random.default_rng(40 + i)
        for _ in range(12): put(F, S.bloop(rng.uniform(500, 1100), rng.uniform(900, 2100), .05), a + rng.uniform(3, 15), rng.uniform(.06, .16), rng.uniform(.15, .85))
    for a in (145, 156, 277, 288): put(F, S.boing(230, .22, .6), a, .12)
    put(F, S.whistle(520, 1500, .22, 8, .8), 377, .18); put(F, S.swish(.4, 500, 5200, 8), 377, .32); put(F, S.thump(.35), 386, .75); put(F, S.boing(170, .4, 1.0), 387, .26); put(F, fx["tada"], 364, .05)
    # sughițurile, umflatul obrajilor, „bluuup!” și bila care zboară
    for i, a in enumerate((408, 420, 432)): put(F, hic(), a, .80); put(F, fx["sparkle"], a + 1, .15); put(F, S.bloop(300 + 60 * i, 700 + 90 * i, .10), a + 1, .40)
    put(F, fierbe(.42, 9), 433, .45); put(F, S.whistle(240, 620, .40, 18, 1.2), 434, .15); put(F, rag(), 443.5, 1.25); put(F, fx["pop"], 445, .85); put(F, S.whistle(560, 2100, .55, 7, .6), 446, .20)
    put(F, S.swish(.4, 700, 5200, 10), 445, .30)

    # vocea
    def clip(k): return S.load(P / "kids" / "v" / lang / f"{'c' if k == 'red' else 'a'}_{k}.mp3")

    def fade(x, a=.006, b=.02): x = x.copy(); i, j = int(a * S.SR), int(b * S.SR); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
    for k, f in SAY.items(): put(V, fade(clip(k)), f)
    act = np.abs(V) > .02; V *= 10 ** (-15.0 / 20) / (np.sqrt((V[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    M *= 1 - .50 * e; F *= 1 - .50 * e; X = M + F + np.stack([V, V], 1); k = int(.03 * S.SR); X[-k:] *= np.linspace(1, 0, k)[:, None]; X = np.tanh(X * 1.05) / 1.05; S.save(out, X); return {"muzica": M.mean(1), "efecte": F.mean(1), "voce": V}


def clear(parts: dict, tracks: dict) -> dict:
    """Cu câți dB stă vocea peste muzică + efecte, în banda vorbirii (300–4000 Hz), la fiecare replică."""
    from scipy.signal import butter, sosfiltfilt
    b = butter(4, [300, 4000], "band", fs=S.SR, output="sos"); v = sosfiltfilt(b, parts["voce"]); r = sosfiltfilt(b, parts["muzica"] + parts["efecte"]); o = {}
    for k, f in SAY.items(): a = int(f / FPS * S.SR); q = slice(a, a + int(tracks[k]["duration"] * S.SR)); m = np.abs(v[q]) > .15 * np.abs(v[q]).max(); o[k] = round(float(10 * np.log10((v[q][m] ** 2).mean() / ((r[q][m] ** 2).mean() + 1e-12))), 1)
    return o


# ---------------------------------------------------------------- ce se vede scris
@lru_cache(None)
def bomboana(c: str, d: int) -> Image.Image:
    """O bilă lucioasă ca cele din boluri, cu margine albă groasă, ca un abțibild."""
    s = 2; R = d * s // 2; m = int(R * 1.55); y, x = np.mgrid[-m:m, -m:m] / R; r = np.sqrt(x * x + y * y); z = np.sqrt(np.clip(1 - r * r, 0, 1)); ink = np.array(INK[c]) / 255; lum = np.clip(.52 + .66 * (-.42 * x - .55 * y + .72 * z), .30, 1.22); col = ink * lum[..., None]
    fr = np.clip((r - .80) / .2, 0, 1)[..., None] * (y > .1)[..., None]; col = col + fr * .16 * (ink + .3); hl = np.exp(-(((x + .36) / .20) ** 2 + ((y + .44) / .14) ** 2)); col = col + (1 - col) * np.clip(hl * 1.25, 0, 1)[..., None] * .95; h2 = np.exp(-(((x - .42) / .10) ** 2 + ((y - .46) / .07) ** 2)); col = col + (1 - col) * (h2 * .35)[..., None]
    aa = lambda q: np.clip((q - r) * R / 1.5 + .5, 0, 1); al, ring = aa(1.0), aa(1.115); rgb = np.where(al[..., None] > 0, col * al[..., None] + (1 - al[..., None]), 1.0); A = np.dstack([np.clip(rgb, 0, 1), ring]); im = Image.fromarray((A * 255).astype(np.uint8), "RGBA"); sh = Image.new("RGBA", im.size, (18, 26, 60, 0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(R * .09)).point(lambda v: int(v * .42)))
    o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.alpha_composite(sh, (0, int(R * .10))); o.alpha_composite(im); return o.resize((im.width // s, im.height // s), Image.LANCZOS)


def pune(im, g, cx, cy, k=1.0, rot=0.0):
    if k < .03: return
    q = g.resize((max(1, int(g.width * k)), max(1, int(g.height * k))), Image.LANCZOS); q = q.rotate(rot, Image.BICUBIC) if rot else q; im.alpha_composite(q, (int(round(cx - q.width / 2)), int(round(cy - q.height / 2))))


def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    for a, b, q, p, e, c1, c2, c3, w in RUNDE:
        if not a <= f < e: continue
        im = im.convert("RGBA"); t = f / FPS; out = float(np.clip((e - f) / FPS / .16, 0, 1)); sp = lambda f0: K.spring((f - f0 + 1) / FPS) if f >= f0 else 0.0; cy = 356; X = (150, 345, 540, 735, 930); D = 176;  # la 356 px totul încape și în coperta 3:4 din grila Instagram
        wob = lambda i: 5 * np.sin(t * 5.2 + i)
        sw = 1 + (.05 * np.sin(t * 22) * np.clip((f - (p - 20)) / 18, 0, 1) if f < p else 0)
        pune(im, bomboana(c1, D), X[0], cy + wob(0), sp(a) * out); pune(im, bomboana(c2, D), X[2], cy + wob(2), sp(b) * out)
        for ch, x, f0, i in (("+", X[1], (a + b) // 2 if b - a > 20 else a + 5, 1), ("=", X[3], q, 3)): pune(im, K.letter(ch, 170, (96, 62, 168))[0], x, cy - 6 + wob(i), sp(f0) * out)
        if f < p: pune(im, K.letter("?", 215, (233, 48, 118))[0], X[4], cy - 8 + wob(4), sp(q + 5) * sw, 9 * np.sin(t * 6.5))
        else:
            pune(im, bomboana(c3, int(D * 1.14)), X[4], cy + wob(4), sp(p) * out); tx = WORDS[lang][w]; K.draw(im, tx, [INK[c3]], 540, 566, min(205, int(1500 / len(tx))), (f - p + 1) / FPS, (e - f) / FPS)
    return im


if __name__ == "__main__":
    lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = {k: v for q in SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lg / f"{q}.json").read_text()).items()}; o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / "muzica.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / "muzica.wav", o / f"mix_{lg}.wav"), tr))
