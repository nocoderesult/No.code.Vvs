"""Ceasul de ghicit: după întrebare, copilul are trei bătăi de muzică ca să răspundă („3, 2, 1”), apoi vine răspunsul.

- Un cadran alb cu un inel roz care se golește și cu cifra la mijloc. Fiecare cifră cade pe o bătaie (12 cadre, la 120 pe minut) și se
  aude: un „toc” de lemn, din ce în ce mai sus. Dispare exact când vine răspunsul, deci promite ceva ce se întâmplă imediat.
- Se pune la postare, peste filmul gata (kids_carlige.deasupra și kids_carlige.compune), ca titlul: nu cere altă randare. Dacă sunetul
  nu se poate pune, clipul iese cu sunetul lui.
- Unde „?” e deja scris în film, ceasul stă chiar peste el: acolo apare apoi răspunsul.
- De ce: ghidul Instagram cere o întrebare la început și răspunsul câteva secunde mai târziu, iar la cei 50 de creatori un cadou care se
  deschide cu numărătoare inversă a strâns de peste 19 ori mediana contului (docs/KNOWHOW.md)."""
from __future__ import annotations

import subprocess
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import kids_scris as T

BATAIE = 12          # cadre: 120 de bătăi pe minut, la 24 de cadre pe secundă
R = 88               # raza cadranului, în pixeli
ROZ, PAL, CERNEALA = (255, 48, 132), (255, 208, 226), (70, 22, 74)
SR = 44100
TARIE = (.085, .22)  # vârful unui „toc”: cel mai încet (când e liniște) și cel mai tare (peste ciocănituri)
VARF = .80           # peste atât nu trece sunetul (ca la montaj: kids_film_make.egal)


def _la_fel(*L: tuple) -> dict:
    return {"ro": L, "en": L}


# film → limba → ferestrele: (cadrul primei bătăi, cadrul în care vine răspunsul, x, y[, din ce cadru se vede]). Mijlocul cadranului e la (x, y)
CEAS: dict[str, dict[str, tuple[tuple[int, ...], ...]]] = {
    "nu-i-lasa-sa-se-imbratiseze": _la_fel((324, 362, 540, 376)),  # „Care e Blup?”, deasupra tuturor
    "cine-e-la-usa": _la_fel((12, 44, 250, 745, 0), (84, 122, 250, 560), (156, 190, 250, 560), (264, 298, 250, 560), (396, 432, 250, 560)),  # după fiecare ciocănit
    "pisica-face-muu": _la_fel((360, 396, 540, 400)),  # „Și Blup?”
    "care-e-contrariul": {"ro": ((48, 84, 825, 504), (180, 219, 789, 364), (312, 345, 789, 364), (420, 456, 748, 364)),  # peste „?”
                          "en": ((48, 84, 804, 504), (180, 219, 791, 364), (312, 345, 740, 364), (420, 456, 794, 364))},
    "il-gasesti-pe-blup": _la_fel((36, 72, 540, 472), (132, 168, 540, 472), (228, 264, 540, 472), (312, 348, 540, 472)),  # unde apare apoi numele fructului
}
CEAS["zidul-cu-forme-2"] = {"en": ((60, 91, 540, 345), (132, 163, 540, 345), (312, 346, 540, 345))}  # deasupra zidului care vine: gaura lui rămâne la vedere
CEAS["cand-il-imbraci-de-iarna"] = {"ro": ((252, 288, 745, 585),)}  # „Ce lipsește?”: în geamul ușii, după ce se termină întrebarea
TON = {"pisica-face-muu": 7}  # cu câte semitonuri e gama filmului față de do
MUTE = {("pisica-face-muu", 360), ("zidul-cu-forme-2", 312)}  # bătăi care se văd, dar nu se aud: aici abia se termină „Blup?” (sau „this?”), iar sfârșitul s-ar pierde sub „toc”


def are(film: str) -> bool:
    return film in CEAS


def cutii(film: str, lang: str) -> list[tuple[int, int, float, float, float, float]]:
    """Când și unde stă ceasul: (de la, până la, x0, y0, x1, y1)."""
    return [(w[4] if len(w) > 4 else w[0], w[1], w[2] - R, w[3] - R, w[2] + R, w[3] + R) for w in CEAS.get(film, {}).get(lang, ())]


@lru_cache(None)
def _fond(s: int = 3) -> Image.Image:
    """Cadranul gol: umbra, discul alb și urma palidă a inelului. În jur, 40 px de aer."""
    w = 2 * (R + 40) * s; c = w / 2; z = Image.new("RGBA", (w, w), (0, 0, 0, 0)); m = Image.new("L", (w, w), 0); ImageDraw.Draw(m).ellipse((c - R * s, c - R * s, c + R * s, c + R * s), fill=255)
    T._strat(z, m.filter(ImageFilter.GaussianBlur(13 * s)), (8, 2, 24), .72, 8 * s); d = ImageDraw.Draw(z); d.ellipse((c - R * s, c - R * s, c + R * s, c + R * s), fill=(255, 255, 255, 255))
    a, b = (R - 7) * s, (R - 25) * s; d.ellipse((c - a, c - a, c + a, c + a), fill=(*PAL, 255)); d.ellipse((c - b, c - b, c + b, c + b), fill=(255, 255, 255, 255)); return z


@lru_cache(256)
def cadran(cifra: str, plin: float, marit: float = 1.0, s: int = 3) -> Image.Image:
    """Ceasul cu cifra lui; „plin” = cât a mai rămas din inel (1 = tot), golit în sensul acelor de ceas; „marit” = cât e de mare cifra."""
    z = _fond(s).copy(); d = ImageDraw.Draw(z); c = z.width / 2; a, g = (R - 7) * s, 18 * s
    if plin > .004:
        u0 = -90 + 360 * (1 - plin); d.arc((c - a, c - a, c + a, c + a), u0, 270, fill=(*ROZ, 255), width=g); q = a - g / 2
        for u in (u0, 270): x, y = c + q * np.cos(np.radians(u)), c + q * np.sin(np.radians(u)); d.ellipse((x - g / 2, y - g / 2, x + g / 2, y + g / 2), fill=(*ROZ, 255))  # capete rotunde
    m = int(112 * marit * s); T.scrie(d, cifra, c - T.lat(cifra, m) / 2, c + m * T.CAP / 2, m, (*CERNEALA, 255)); return z.resize((z.width // s, z.height // s), Image.LANCZOS)


def pune(im: Image.Image, film: str, lang: str, f: int) -> Image.Image:
    """Ceasul la cadrul f al clipului. Unde nu e nimic de pus, întoarce chiar imaginea primită."""
    return pune_la(im, CEAS.get(film, {}).get(lang, ()), f)


def pune_la(im: Image.Image, ferestre: tuple, f: int, bataie: int = BATAIE) -> Image.Image:
    """Ceasul din ferestrele date, scrise ca în CEAS; „bataie” = câte cadre ține o cifră (15 la clipurile cu 30 de cadre pe secundă)."""
    for w in ferestre:
        f0, f1, x, y = w[:4]; din = w[4] if len(w) > 4 else f0
        if not din <= f < f1: continue
        i = min(2, max(0, f - f0) // bataie); u = f - f0 - i * bataie; plin = min(1.0, (f1 - f) / (f1 - f0)); k = 1.0; marit = 1 + ((.17, .09, .03)[u] if 0 <= u < 3 and (i or f0 != din) else 0); alfa = 1.0
        if f0 == din and f - f0 < 5: k = (.45, .88, 1.13, 1.05, .985)[f - f0]  # apare
        elif 0 <= u < 3: k = (1.07, 1.035, 1.01)[u]  # tresare la fiecare bătaie
        if f1 - f <= 3: k, alfa = ((1.32, .28), (1.18, .62), (1.07, 1.0))[f1 - f - 1]  # se deschide și lasă loc răspunsului
        z = cadran(str(3 - i), round(plin, 3), marit); rot = 7 * (-1) ** i * np.exp(-max(0, u) / 3.0) * (f >= f0); im = im.convert("RGBA")
        if abs(rot) > .3: z = z.rotate(rot, Image.BICUBIC)
        if abs(k - 1) > .001: z = z.resize((max(1, round(z.width * k)), max(1, round(z.height * k))), Image.LANCZOS)
        if alfa < 1: z = z.copy(); z.putalpha(z.split()[3].point(lambda v, a=alfa: int(v * a)))
        T.lipeste(im, z, x, y); return im
    return im


# ---------------------------------------------------------------- „toc, toc, toc”
def tocuri(film: str, lang: str) -> list[tuple[int, int]]:
    """Cadrele în care se aude ceasul și a câta bătaie e (0, 1, 2)."""
    return [(w[0] + BATAIE * i, i) for w in CEAS.get(film, {}).get(lang, ()) for i in range(3) if w[0] + BATAIE * i < w[1] and (film, w[0] + BATAIE * i) not in MUTE]


def _toc(hz: float) -> np.ndarray:
    """O lovitură de lemn: nota, o armonică înaltă care se stinge repede și foarte puțin zgomot la început."""
    t = np.arange(int(.20 * SR)) / SR; y = np.sin(2 * np.pi * hz * t) * np.exp(-t / .050) + .40 * np.sin(2 * np.pi * 3.93 * hz * t) * np.exp(-t / .014) + .10 * np.random.default_rng(3).standard_normal(len(t)) * np.exp(-t / .003)
    y *= np.minimum(1, t / .0012); return y / np.abs(y).max()


def sunet(src: Path, film: str, lang: str, dst: Path) -> Path:
    """Sunetul filmului cu bătăile ceasului în el (dst, m4a). Fiecare „toc” e cu vreo 4 dB sub ce se aude atunci, iar sub el muzica scade o
    clipă: se distinge, dar nu acoperă vocea, iar tăria clipului rămâne aceeași."""
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-map", "0:a", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).reshape(-1, 2).astype(np.float64); y = x.copy(); st = 2 ** (TON.get(film, 0) / 12)
    if TON.get(film, 0) > 5: st /= 2
    for f, i in tocuri(film, lang):
        q = _toc((659.3, 784.0, 880.0)[i] * st); a = round(f / T.FPS * SR); n = min(len(q), len(y) - a); m = int(.06 * SR)
        if n < m: continue
        q *= np.clip(.63 * np.sqrt((x[a:a + m] ** 2).mean()) / np.sqrt((q[:m] ** 2).mean()), *TARIE)
        e = np.exp(-np.arange(n) / SR / .045) * np.minimum(1, np.arange(n) / (.002 * SR)); y[a:a + n] = x[a:a + n] * (1 - .22 * e)[:, None] + q[:n, None]
        g = int(.006 * SR); b0, b1 = max(0, a - g), min(len(y), a + n + g); w = np.abs(y[b0:b1]).max()  # dacă aici ar trece de vârf, toată bucata scade puțin, cu marginile line
        if w > VARF: v = np.minimum(1, np.minimum(np.arange(1, b1 - b0 + 1), np.arange(b1 - b0, 0, -1)) / g); y[b0:b1] *= (1 - (1 - VARF / w) * v)[:, None]
    wav = dst.with_suffix(".wav")
    with wave.open(str(wav), "wb") as h: h.setnchannels(2); h.setsampwidth(2); h.setframerate(SR); h.writeframes((y * 32767).round().astype("<i2").tobytes())
    # „fast”: codorul obișnuit al ffmpeg strică primele 12 ms când sunetul începe brusc (vârf peste 0 dB, docs/GRESELI.md 5.16)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-c:a", "aac", "-aac_coder", "fast", "-b:a", "192k", str(dst)], check=True); wav.unlink(); return dst
