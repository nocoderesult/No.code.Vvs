"""Scrisul de pe ecran, la fel în toate filmele: titlu mare pe două rânduri din primul cadru, apoi vorbele, una câte una.

- Titlul: litere late și foarte groase, un rând alb și unul aprins (roșu, luminos), aproape cât ecranul de lat, lipite unul de altul;
  intră puțin mai mare și se așază în opt cadre, apoi pleacă dintr-odată, când vine prima vorbă.
- Vorbele: una până la trei pe ecran, albe; cuvântul care contează e mai mare, colorat și luminos. Se schimbă odată cu vocea.
- Eticheta: scris negru pe alb, colțuri drepte, pentru întrebările care rămân mai mult timp.
- Ultima vorbă rămâne neterminată („De asta…”) și se leagă de titlu când clipul o ia de la capăt.

Aici sunt doar literele și mișcarea lor (PIL și numpy, ca să meargă și pe mașina care postează); ce scrie în fiecare film
stă în kids_carlige.py."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONT = Path(__file__).resolve().parent.parent / "remotion" / "public" / "fonts" / "scris-900.ttf"  # Anybody (OFL), doar literele folosite
W, H, FPS = 1080, 1920, 24
CAP = .675      # înălțimea literelor mari față de corp
STRANS = .012   # literele stau mai strâns decât le lasă fontul
MARGINE = 56    # cât taie Instagram din fiecare parte pe telefoanele înalte, unde mărește clipul până umple ecranul (măsurat pe un telefon de 1320×2868)
LAT = 900       # cât de lat e cel mult ce scriem pe ecran: rămâne aer până la marginea tăiată
CEATA = (12, 4, 32)
# fel: (culoarea din stânga, culoarea din dreapta, marginea luminată, lumina din jur, cât de tare)
FEL = {
    "alb": ((255, 255, 255), (255, 255, 255), (255, 255, 255), (255, 255, 255), .34),
    "rosu": ((240, 26, 36), (255, 46, 50), (255, 176, 166), (255, 16, 30), .95),
    "galben": ((255, 214, 10), (255, 240, 60), (255, 252, 190), (255, 206, 0), .72),
    "verde": ((40, 214, 60), (96, 255, 92), (210, 255, 200), (24, 226, 60), .85),
    "albastru": ((26, 110, 255), (74, 160, 255), (190, 222, 255), (30, 120, 255), .95),
    "portocaliu": ((255, 122, 0), (255, 158, 30), (255, 222, 170), (255, 120, 0), .85),
    "mov": ((160, 70, 255), (196, 116, 255), (232, 208, 255), (160, 70, 255), .95),
    "roz": ((255, 48, 132), (255, 96, 168), (255, 206, 226), (255, 40, 130), .95),
    "turcoaz": ((0, 200, 214), (60, 232, 232), (200, 255, 255), (0, 206, 220), .85),
    # pe cer de noapte, albastrul și movul obișnuite se pierd: aceleași culori, mult mai deschise
    "azur": ((84, 196, 255), (150, 226, 255), (238, 251, 255), (40, 150, 255), .95),
    "lila": ((206, 150, 255), (230, 190, 255), (250, 238, 255), (150, 70, 255), .95),
}
CURCUBEU = ("rosu", "portocaliu", "galben", "verde", "albastru", "mov")


@lru_cache(None)
def font(marime: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT), max(1, int(marime)), layout_engine=ImageFont.Layout.BASIC)


def avans(c: str, marime: int) -> float:
    return marime * .80 if c in "+=" else font(marime).getlength(c)


def lat(t: str, marime: int) -> float:
    return sum(avans(c, marime) for c in t) - STRANS * marime * (len(t) - 1)


def scrie(d: ImageDraw.ImageDraw, t: str, x: float, y: float, marime: int, cul):
    """Textul literă cu literă, cu baza la y; plusul și egalul din font sunt mici, așa că le desenăm noi. „cul” = culoarea sau o funcție de numărul literei."""
    f = font(marime)
    for i, c in enumerate(t):
        k = cul(i) if callable(cul) else cul
        if c in "+=":
            u, g, cx, cy = marime * .29, marime * .092, x + marime * .40, y - marime * CAP / 2
            for q in (((cx - u, cy - g, cx + u, cy + g), (cx - g, cy - u, cx + g, cy + u)) if c == "+" else ((cx - u, cy - 2.15 * g, cx + u, cy - .35 * g), (cx - u, cy + .35 * g, cx + u, cy + 2.15 * g))): d.rounded_rectangle(q, radius=marime * .02, fill=k)
        else: d.text((x, y), c, font=f, fill=k, anchor="ls")
        x += avans(c, marime) - STRANS * marime


def incape(t: str, latime: float, maxim: int) -> int:
    """Cea mai mare mărime (până la „maxim”) la care textul încape în lățimea dată."""
    return min(maxim, int(1000 * latime / lat(t, 1000)))


def _masca(t: str, marime: int, pad: int) -> Image.Image:
    m = Image.new("L", (int(np.ceil(lat(t, marime))) + 2 * pad, int(marime * CAP) + 2 * pad), 0); scrie(ImageDraw.Draw(m), t, pad, m.height - pad, marime, 255); return m


def _strat(im: Image.Image, masca: Image.Image, cul: tuple, k: float = 1.0, dy: int = 0):
    q = Image.new("RGBA", im.size, (*cul, 0)); q.putalpha(masca if k == 1 else masca.point(lambda v: min(255, int(v * k))))
    if dy: t = Image.new("RGBA", im.size, (0, 0, 0, 0)); t.paste(q, (0, dy)); q = t
    im.alpha_composite(q)


@lru_cache(None)
def linie(t: str, marime: int, fel: str = "alb", fata: str = "") -> Image.Image:
    """Un rând luminos. Literele stau la mijlocul imaginii (pe înălțimea celor mari); în jur e loc pentru lumină.
    „curcubeu” = fiecare literă în altă culoare."""
    pad = int(marime * 1.0); m = _masca(t, marime, pad); im = Image.new("RGBA", m.size, (0, 0, 0, 0)); a, b, margine, lumina, k = FEL["alb" if fel == "curcubeu" else fel]
    _strat(im, m.filter(ImageFilter.GaussianBlur(marime * .15)), (8, 2, 24), .80, int(marime * .03))
    for r, u in ((.36, .62), (.13, .50)): _strat(im, m.filter(ImageFilter.GaussianBlur(marime * r)), lumina, u * k)
    _strat(im, m.filter(ImageFilter.GaussianBlur(max(1, marime * .045))), (10, 0, 18), 1.15, int(marime * .022))  # o dungă întunecată între litere și lumină: se citesc și mici
    w = np.linspace(0, 1, m.width)[None, :, None]; h = np.linspace(-1, 1, m.height)[:, None, None]; c = np.array(a) * (1 - w) + np.array(b) * w
    if fel == "curcubeu":
        c = np.zeros((m.height, m.width, 3)); x0 = 0
        for i in range(len(t)): x1 = int(pad + lat(t[:i + 1], marime)) if i < len(t) - 1 else m.width; c[:, x0:x1] = FEL[CURCUBEU[i % 6]][1]; x0 = x1
    c = np.clip(c * (1 - .10 * np.clip(h * 2.2, -1, 1)) + 0, 0, 255); z = np.zeros((m.height, m.width, 4), np.uint8); z[..., :3] = c if fel != "alb" else 255; z[..., 3] = np.array(m); im.alpha_composite(Image.fromarray(z))
    if fel != "alb": s = max(1, round(marime * .012)); _strat(im, ImageChops.subtract(m, ImageChops.offset(m, s, s)), margine, .62)  # muchia luminată din stânga-sus
    return im


@lru_cache(None)
def ceata(w: int, h: int, k: float) -> Image.Image:
    """O umbră moale în spatele scrisului, ca să se citească și pe cer, și pe iarbă."""
    r = 62; m = Image.new("L", (w + 4 * r, h + 4 * r), 0); ImageDraw.Draw(m).rounded_rectangle((2 * r, 2 * r, w + 2 * r, h + 2 * r), radius=h // 2, fill=255); m = m.filter(ImageFilter.GaussianBlur(r)); o = Image.new("RGBA", m.size, (*CEATA, 0)); o.putalpha(m.point(lambda v: int(v * k))); return o


def lipeste(im: Image.Image, z: Image.Image, x: float, y: float):
    """Pune z cu mijlocul în (x, y), tăind ce iese din cadru."""
    a, b = int(round(x - z.width / 2)), int(round(y - z.height / 2)); u, v = max(0, -a), max(0, -b); q = z.crop((u, v, min(z.width, im.width - a), min(z.height, im.height - b)))
    if q.width > 0 and q.height > 0: im.alpha_composite(q, (a + u, b + v))


def masuri(sus: str, jos: str, aprins: int = 1, latime: int = LAT) -> tuple:
    """Titlul în cifre: mărimea literelor pe cele două rânduri, înălțimea lor, golul dintre rânduri, înălțimea și lățimea totală."""
    t = (sus, jos); mare = incape(t[aprins], latime, 188); mic = min(incape(t[1 - aprins], latime * .86, 150), max(72, int(mare * .80))); M = [0, 0]; M[aprins], M[1 - aprins] = mare, mic
    c = [int(m * CAP) for m in M]; gol = int(max(M) * (.13 + .17 * any(x in "ĂÂÎȘȚ" for x in jos) * any(x in "ĂÂÎ" for x in jos))); return M, c, gol, c[0] + gol + c[1], max(lat(t[i], M[i]) for i in (0, 1))


def masuri_vorba(t: str, fel: str = "alb", latime: int = LAT) -> tuple[int, float, float]:
    """Mărimea literelor unei vorbe, lățimea și înălțimea ei, în pixeli."""
    m = incape(t, latime, 100 if fel == "alb" else 124); return m, lat(t, m), m * CAP


@lru_cache(None)
def titlu(sus: str, jos: str, aprins: int = 1, cul: str = "rosu", umbra: float = .64, latime: int = LAT) -> Image.Image:
    """Cele două rânduri lipite: cel aprins pe toată lățimea, cel alb mai mic. „aprins” = care rând e colorat (0 sau 1);
    „umbra” = cât de întunecat e fondul din spate (mai mult unde sunt lucruri roșii)."""
    t = (sus, jos); M, c, gol, T, lung = masuri(sus, jos, aprins, latime); Z = [linie(t[i], M[i], cul if i == aprins else "alb") for i in (0, 1)]
    u = ceata(int(lung) + 40, T + 84, umbra)  # umbra încape toată: tăiată, se vedea ca o dungă pe cer
    im = Image.new("RGBA", (max(u.width, *(z.width + 40 for z in Z)), max(u.height, T + 2 * max(M) + 40)), (0, 0, 0, 0)); lipeste(im, u, im.width / 2, im.height / 2)
    y = im.height / 2 - T / 2
    for i in (aprins, 1 - aprins): lipeste(im, Z[i], im.width / 2, y + (c[0] / 2 if i == 0 else c[0] + gol + c[1] / 2))
    return im


def pune_titlu(im: Image.Image, z: Image.Image, f: int, y: float, pana: int = 48):
    """Titlul la cadrul f: 1,10 → 1 în opt cadre, apoi se îndepărtează foarte încet; la „pana” dispare."""
    if not 0 <= f < pana: return
    k = 1 + .085 * (1 - min(1, f / 8)) ** 2 - .022 * min(1, max(0, f - 8) / 40)
    lipeste(im, z if abs(k - 1) < .001 else z.resize((max(1, round(z.width * k)), max(1, round(z.height * k))), Image.LANCZOS), W / 2, y)


@lru_cache(None)
def vorba(t: str, fel: str = "alb", latime: int = LAT) -> Image.Image:
    """O vorbă (una până la trei cuvinte): albă și mai mică sau, dacă e cuvântul care contează, mai mare și colorată."""
    m = masuri_vorba(t, fel, latime)[0]; z = linie(t, m, fel); u = ceata(int(lat(t, m)) + 20, int(m * CAP) + 36, .46)
    im = Image.new("RGBA", (max(z.width + 40, u.width), max(z.height + 40, u.height)), (0, 0, 0, 0)); lipeste(im, u, im.width / 2, im.height / 2); lipeste(im, z, im.width / 2, im.height / 2); return im


def pune_vorba(im: Image.Image, V: list, f: int, y: float, x: float = W / 2):
    """V = [(de la cadrul, până la cadrul, text, fel[, y])]; fiecare vorbă apare dintr-odată, cu o mică săritură de trei cadre."""
    for a, b, t, fel, *alt in V:
        if a <= f < b:
            u = f - a; k = (1.10, 1.045, 1.012)[u] if u < 3 else 1.0; z = vorba(t, fel); lipeste(im, z if k == 1 else z.resize((round(z.width * k), round(z.height * k)), Image.LANCZOS), x, alt[0] if alt else y); return


@lru_cache(None)
def eticheta(randuri: tuple, accent: str = "", latime: int = 860, W_: int = W, maxim: int = 66) -> Image.Image:
    """Scris negru pe o plăcuță albă cu colțuri aproape drepte; cuvântul „accent” e roșu. Lată cât ecranul, ca să se lipească la (0, y)."""
    s = 2; L = [t.upper() for t in randuri]; ac = accent.upper(); m = min(incape(t, latime, maxim) for t in L); px, py, c = int(m * .34), int(m * .30), int(m * CAP); h = c + 2 * py; T = h * len(L) + 60
    im = Image.new("RGBA", (W_ * s, T * s), (0, 0, 0, 0)); fond = Image.new("L", im.size, 0); D = ImageDraw.Draw(fond)
    for i, t in enumerate(L): w = lat(t, m * s) / s; D.rounded_rectangle([(W_ / 2 - w / 2 - px) * s, (30 + i * h) * s, (W_ / 2 + w / 2 + px) * s, (30 + (i + 1) * h) * s], radius=int(m * .13) * s, fill=255)
    _strat(im, fond.filter(ImageFilter.GaussianBlur(10 * s)), (10, 4, 30), .50, 5 * s); _strat(im, fond, (255, 255, 255)); D = ImageDraw.Draw(im)
    for i, t in enumerate(L):
        j0 = t.find(ac) if ac else -1; scrie(D, t, W_ * s / 2 - lat(t, m * s) / 2, (30 + i * h + py + c) * s, m * s, lambda j, j0=j0: (222, 16, 36, 255) if 0 <= j0 <= j < j0 + len(ac) else (14, 10, 20, 255))
    return im.resize((W_, T), Image.LANCZOS)
