"""Montajul filmelor din Blender: imaginea randată (fără sunet) + muzica, efectele și vocea + ce e scris mare pe ecran
(pentru cine se uită fără sunet). Aici stă „Toboganul culorilor” și montajul comun; „Ce culoare iese?” are sunetul și
scrisul lui în kids_film_amestec.py.

  python -m studio.kids_film_make DIR_FILM bile.npz OUT [ro,en] [tobogan|amestec|brad]   # DIR_FILM: film_ro.mp4, film_en.mp4"""
from __future__ import annotations

import importlib
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import kids_film_sound as S

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "remotion" / "public"
FPS, N = 24, 468
W, H = 1080, 1920
NUME, SETURI, music = "toboganul-culorilor", ("culori",), S.music  # numele fișierului, seturile de replici, muzica

SAY = {"red": 92, "yellow": 188, "blue": 300, "rainbow": 388, "again": 446}  # cadrul în care începe fiecare cuvânt (blender/tobogan.py, „vt”)
WORDS = {"ro": {"red": "ROȘU", "yellow": "GALBEN", "blue": "ALBASTRU", "rainbow": "CURCUBEU"},
         "en": {"red": "RED", "yellow": "YELLOW", "blue": "BLUE", "rainbow": "RAINBOW"}}
UNTIL = {"red": 128, "yellow": 224, "blue": 321, "rainbow": 416}
INK = {"red": (214, 22, 34), "yellow": (240, 150, 0), "blue": (22, 78, 214), "roz": (233, 48, 118)}
RAIN = [(226, 30, 44), (246, 122, 10), (240, 170, 0), (30, 160, 60), (26, 96, 226), (128, 56, 206)]


# ---------------------------------------------------------------- sunetul
def mix(tracks: dict, lang: str, npz: Path, music: Path, out: Path):
    L = int(S.SR * N / FPS); M = np.zeros((L, 2)); F = np.zeros((L, 2)); V = np.zeros(L)

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(frame / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        if dst.ndim == 1: dst[k:k + m] += x[:m]
        else:
            x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(PUB / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "magic": "kids/m/magic.wav", "blup": "kids/blup.wav", "tada": "kids/tada.wav"}.items()}
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(music), "-ar", str(S.SR), "-ac", "2", "-f", "f32le", "-"], check=True, capture_output=True).stdout
    put(M, np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float), 0, 1.0); M *= 10 ** (-19.5 / 20) / (np.sqrt((M ** 2).mean()) + 1e-9)
    B = S.balls_sound(npz)[:L]; F[:len(B)] += B * 1.5
    # sus pe tobogan: hopuri pe bătaie, ghemuit, zbor
    for f, fr in ((2, 150), (14, 165), (26, 185)): put(F, S.boing(fr, .34), f, .34)
    put(F, S.boing(230, .5, 1.6), 36, .42); put(F, S.swish(.5, 500, 5200, 2), 36, .34)
    # alunecările: fluier care coboară + aer; căderile: lovitură moale
    for a, b, hi in ((40, 57, 1500), (132, 149, 1700), (228, 245, 1900)):
        put(F, S.whistle(hi, hi * .42, (b - a) / FPS, 8, 1.3), a, .20); put(F, S.swish((b - a) / FPS + .25, 350, 3600, a), a, .42); put(F, S.thump(), b, .85); put(F, S.swish(.35, 200, 1800, b), b - 1, .5)
    # ieșirile din bile: plop, bulă, sclipire pe numele culorii
    for a in (84, 180, 276, 372): put(F, S.bloop(240, 980, .17), a - 1, .62); put(F, fx["pop"], a, .5); put(F, S.boing(210, .5, 1.1), a + 7, .32)
    for k in ("red", "yellow", "blue"): put(F, fx["sparkle"], SAY[k] - 1, .26)
    # la pândă: ochii se mută stânga-dreapta; pleoapele
    for f, fr in ((166, 620), (171, 740)): put(F, S.bloop(fr, fr * 1.25, .09), f, .30)
    for f in (103, 121, 291): put(F, S.bloop(900, 640, .05), f, .16)
    for f, fr in ((112, 520), (207, 420), (213, 470), (219, 420)): put(F, S.boing(fr, .2, .5), f, .10)
    # bila din gură
    put(F, S.bloop(420, 190, .10), 295, .55); put(F, S.swish(.3, 700, 4200, 9), 296, .40)
    # săritura: arc mare, fluier în sus, apoi căderea
    put(F, S.boing(130, .7, 2.2), 328, .58); put(F, S.whistle(620, 1650, .42, 9, .7), 329, .20); put(F, S.whistle(1650, 380, .44, 9, 1.4), 339, .24); put(F, S.thump(.7), 349, 1.25); put(F, S.swish(.6, 150, 2400, 5), 348, .8)
    # curcubeul: clopoței, rotirea, aterizarea
    put(F, fx["magic"], 372, .30); put(F, S.swish(.6, 900, 6500, 6), 373, .34); put(F, S.boing(170, .5, 1.0), 387, .34); put(F, fx["sparkle"], 387, .24); put(F, fx["tada"], 392, .06)
    # se scutură și redevine roz; ultimul hop
    for i in range(7): put(F, S.boing(260 + 26 * (i % 2), .13, .4), 420 + 2 * i, .20 - .02 * i)
    put(F, S.swish(.5, 700, 5200, 8), 425, .22); put(F, fx["magic"][::1], 429, .16); put(F, S.boing(190, .42, 1.3), 443, .38)
    # vocea
    def clip(k): return S.load(PUB / tracks[k]["file"]) if "file" in tracks[k] else S.load(PUB / "kids" / "v" / lang / f"c_{k}.mp3")
    def fade(x, a=.006, b=.02):
        x = x.copy(); i, j = int(a * S.SR), int(b * S.SR); x[:i] *= np.linspace(0, 1, i); x[-j:] *= np.linspace(1, 0, j); return x
    c = clip("count"); w = tracks["count"]["words"]
    for i in range(3):
        t0 = max(0, w[i]["start"] - .04); t1 = (w[i + 1]["start"] - .02) if i < 2 else tracks["count"]["duration"]; put(V, fade(c[int(t0 * S.SR):int(t1 * S.SR)]), i * 12 + 1)
    for k, f in SAY.items(): put(V, fade(clip(k)), f)
    put(V, fade(clip("whee")), 42, .92); put(V, fade(clip("whee")), 231, .80); put(V, fade(clip("wow")), 331, .85)
    act = np.abs(V) > .02; V *= 10 ** (-15.0 / 20) / (np.sqrt((V[act] ** 2).mean()) + 1e-9)
    # muzica și efectele se dau puțin la o parte când vorbește Blup
    e = np.convolve((np.abs(V) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None]
    M *= 1 - .42 * e; F *= 1 - .30 * e; X = M + F + np.stack([V, V], 1); k = int(.05 * S.SR); X[-k:] *= np.linspace(1, 0, k)[:, None]; X = np.tanh(X * 1.05) / 1.05; S.save(out, X); return {"muzica": M.mean(1), "efecte": F.mean(1), "voce": V}


def clear(parts: dict, tracks: dict) -> dict:
    """Cu câți dB stă vocea peste muzică + efecte, în banda vorbirii (300–4000 Hz), la fiecare cuvânt."""
    from scipy.signal import butter, sosfiltfilt
    b = butter(4, [300, 4000], "band", fs=S.SR, output="sos"); v = sosfiltfilt(b, parts["voce"]); r = sosfiltfilt(b, parts["muzica"] + parts["efecte"]); at = {"count": 1, "whee": 42, **SAY}; o = {}
    for k, f in at.items():
        a = int(f / FPS * S.SR); d = 1.5 if k == "count" else tracks[k]["duration"]; q = slice(a, a + int(d * S.SR)); m = np.abs(v[q]) > .15 * np.abs(v[q]).max(); o[k] = round(float(10 * np.log10((v[q][m] ** 2).mean() / ((r[q][m] ** 2).mean() + 1e-12))), 1)
    return o


# ---------------------------------------------------------------- literele
@lru_cache(None)
def font(size: int, ext: bool):
    from io import BytesIO

    from fontTools.ttLib import TTFont
    f = TTFont(PUB / "fonts" / f"baloo2-800-latin{'-ext' if ext else ''}.woff2"); f.flavor = None; b = BytesIO(); f.save(b); b.seek(0); return ImageFont.truetype(b, size)


@lru_cache(None)
def letter(ch: str, size: int, ink: tuple):
    """O literă albă, groasă, cu margine colorată și grosime în jos, ca de plastic. Întoarce (imagine, lățimea de rând)."""
    f = font(size, ord(ch) > 255); pad = size // 2; w = int(f.getlength(ch)); im = Image.new("L", (w + 2 * pad, int(size * 1.7) + 2 * pad), 0); ImageDraw.Draw(im).text((pad, pad), ch, font=f, fill=255); s = max(3, int(size * .085))
    fat = im.filter(ImageFilter.GaussianBlur(s * .62)).point(lambda v: min(255, int(max(0, v - 14) * 9))); dark = tuple(int(c * .62) for c in ink); out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (18, 26, 60, 0)); sh.putalpha(fat.filter(ImageFilter.GaussianBlur(size * .07)).point(lambda v: int(v * .42))); out.alpha_composite(sh, (0, int(size * .10)))
    for i in range(int(size * .085), 0, -1): q = Image.new("RGBA", im.size, (*dark, 0)); q.putalpha(fat); t = Image.new("RGBA", im.size, (0, 0, 0, 0)); t.paste(q, (0, i)); out.alpha_composite(t)
    q = Image.new("RGBA", im.size, (*ink, 0)); q.putalpha(fat); out.alpha_composite(q)
    g = np.linspace(0, 1, im.size[1])[:, None]; face = np.zeros((im.size[1], im.size[0], 4), np.uint8); face[..., :3] = (np.array([255, 255, 255]) * (1 - g[..., None] * .10) + np.array(ink) * g[..., None] * .10).astype(np.uint8); face[..., 3] = np.array(im); out.alpha_composite(Image.fromarray(face)); return out, w


def spring(t: float) -> float:
    """0 → 1 cu o depășire scurtă."""
    return 0.0 if t <= 0 else 1 - np.exp(-6.5 * t) * np.cos(10.5 * t)


def draw(im: Image.Image, text: str, inks: list, cx: float, cy: float, size: int, age: float, left: float, hop=.055, lat=W):
    """Cuvântul, literă cu literă; „age” = secunde de la început, „left” = secunde până dispare."""
    L = [letter(c, size, inks[i % len(inks)]) for i, c in enumerate(text)]; gap = size * .045; tot = sum(w for _, w in L) + gap * (len(L) - 1); x = cx - tot / 2; out = float(np.clip(left / .16, 0, 1))
    for i, (g, w) in enumerate(L):
        k = float(spring(age - i * hop)) * out
        if k > .03:
            sw = 1 + .0 * i; a = 5.5 * np.sin(age * 5.2 + i * .9) * min(1, age); q = g.resize((max(1, int(g.width * k * sw)), max(1, int(g.height * k))), Image.LANCZOS).rotate(a, Image.BICUBIC, expand=False); y = cy - 6 * np.sin(age * 5.2 + i * .7); im.alpha_composite(q, (int(round(x + w / 2 - q.width / 2)), int(round(y - q.height / 2)))) if -q.width < x < lat else None
        x += w + gap


def overlay(im: Image.Image, f: int, lang: str) -> Image.Image:
    for i in range(3):  # 1, 2, 3 pe tobogan, pe bătaie
        a = i * 12
        if a <= f < a + 12: im = im.convert("RGBA"); draw(im, str(i + 1), [(INK["red"], INK["yellow"], INK["blue"])[i]], 540, 1420, 330, (f - a + 1) / FPS, (a + 12 - f) / FPS)
    for k, t in WORDS[lang].items():  # la 385 px cuvântul încape întreg și în coperta 3:4 din grila Instagram
        a, b = SAY[k] - 1, UNTIL[k]
        if a <= f < b: im = im.convert("RGBA"); draw(im, t, RAIN if k == "rainbow" else [INK[k]], 540, 385, min(230, int(1420 / len(t))), (f - a + 1) / FPS, (b - f) / FPS)
    return im


# ---------------------------------------------------------------- totul
def egal(wav: Path) -> str:
    """Filtrul care aduce sunetul la −14 LUFS, cu vârfurile sub −1 dB și după AAC (măsurat întâi, apoi o singură corecție liniară)."""
    m = json.loads(subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("{", 1)[1].join(["{", ""]))
    return f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=44100,alimiter=limit=0.80:attack=2:release=60:level=disabled"


def make(film: Path, npz: Path, out: Path, lang: str, M=None) -> Path:
    M = M or sys.modules[__name__]; out.mkdir(parents=True, exist_ok=True); tr = {k: v for n in M.SETURI for k, v in json.loads((PUB / "kids" / "v" / lang / f"{n}.json").read_text()).items()}; mu = out / f"muzica_{lang}.wav"
    if not mu.exists(): M.music(mu)
    wav = out / f"mix_{lang}.wav"; M.mix(tr, lang, npz, mu, wav); src = film / f"film_{lang}.mp4"; dst = out / f"{M.NUME}-{lang}.mp4"
    ln = egal(wav)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"scale={W}:{H}:flags=lanczos:in_color_matrix=bt709:in_range=tv", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "12M", "-bufsize", "18M", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-af", ln, "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(dst)], stdin=subprocess.PIPE)
    f = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        im = Image.frombytes("RGB", (W, H), b); p = film / "peste" / f"{lang}_{f:04d}.png"  # un cadru refăcut separat (altă replică) îl înlocuiește pe cel din film
        if p.exists(): im = Image.open(p).convert("RGB"); b = im.tobytes()
        o = M.overlay(im, f, lang); enc.stdin.write(o.convert("RGB").tobytes() if o is not im else b); f += 1
    enc.stdin.close(); enc.wait(); dec.wait(); print(lang, f, "cadre →", dst); return dst


if __name__ == "__main__":
    M_ = importlib.import_module(f"studio.kids_film_{sys.argv[5]}") if len(sys.argv) > 5 and sys.argv[5] != "tobogan" else None
    for lg in (sys.argv[4] if len(sys.argv) > 4 else "ro,en").split(","): make(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), lg, M_)
