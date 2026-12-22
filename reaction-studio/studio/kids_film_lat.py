"""Clipurile lungi pe lat (1920×1080) pentru YouTube, făcute din filmele randate în Blender (blender/lat.py): fiecare film cu
muzica, efectele și vocea lui, la aceeași tărie, un titlu pe un rând la început, iar între filme sare Blup cu burta pe ecran
și în roz se deschide o stea aurie, prin care se vede filmul următor (blender/salut.py). Întâi, „Crăciunul lui Blup”.

  python -m studio.kids_film_lat DIR OUT [ro,en]            # DIR/{film}/film_{ro,en}.mp4 + DIR/salut/*.png → OUT/{nume}-{limba}.mp4
  python -m studio.kids_film_lat coperta DIR OUT [ro,en]    # DIR/salut/x_0200.png → OUT/{nume}-{limba}.jpg (1280×720)
  python -m studio.kids_film_lat verifica OUT [ro,en]"""
from __future__ import annotations

import importlib
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_carlige as C
from . import kids_film_brad as B
from . import kids_film_make as K
from . import kids_film_sound as S
from . import kids_scris as T
from .kids_music import n, render

NUME, FILME, FPS, W, H = "craciunul-lui-blup", ("brad", "cadou", "jucarie", "revelion"), 24, 1920, 1080
SALUT, TREC, ACOPERA, DESCHIDE, INCHIDE, ROZ = 72, 100, 12, 9, 16, 4  # deschiderea; primul cadru al trecerii; câte cadre acoperă ea; cât se deschide steaua; cât se închide la sfârșit; rozul de la sfârșit
URARE = {"ro": "CRĂCIUN FERICIT!", "en": "MERRY CHRISTMAS!"}
CERNEALA = [(214, 22, 34), (16, 132, 66), (240, 150, 0)]
CENTRU = {"brad": (1365, 450), "cadou": (1305, 225), "jucarie": (1278, 294), "revelion": (1452, 306)}  # steaua se deschide din steaua din vârful bradului, nu de pe fața lui Blup (o stea roz cu față e a altcuiva)
VORBE_Y = 962  # vorbele stau jos, pe podea, sub Blup
SUS = {"brad": (104, 147, 258)}  # aici Blup stă jos în cadru, cu steaua sus: scrisul merge pe perete, nu peste fața lui
PANA = {"brad": 112, "cadou": 112, "jucarie": 112, "revelion": 68}  # până când stă titlul filmului


def M(film: str): return importlib.import_module(f"studio.kids_film_{film}")


def inceputuri() -> dict[str, int]:
    """Cadrul din clipul întreg în care începe fiecare film."""
    o, t = {}, SALUT
    for f in FILME: o[f] = t; t += M(f).N
    return o


def total() -> int: return SALUT + sum(M(f).N for f in FILME) + ROZ


# ---------------------------------------------------------------- sunetul
def colind(path: Path):
    """Trei secunde din „We Wish You a Merry Christmas” (colind englezesc din secolul al XVI-lea, din domeniul public), 144 BPM:
    o bătaie = 10 cadre, prima cade exact când aterizează Blup. Se termină pe treapta care cheamă „Jingle Bells” de după."""
    E = []; GL, GT, TU, PZ, XY, CL, HP, BR = 0, 1, 2, 3, 4, 5, 6, 7; add = lambda t, ch, x, v, d: E.append((max(0, t), ch, x, v, d)); drum = lambda t, k, v, d=.2: E.append((max(0, t), 9, k, v, d)); o = .5  # noqa: E731
    for t, x, d in ((-.5, "G4", .45), (0, "C5", .9), (1, "C5", .45), (1.5, "D5", .45), (2, "C5", .45), (2.5, "B4", .45), (3, "A4", .9), (4, "A4", 1.6)):
        add(t + o, GL, n(x) + 12, 108, d); add(t + o, XY, n(x) + 12, 80, d * .6); add(t + o, CL, n(x), 76, d * .9); add(t + o, BR, n(x) - 12, 48, d * .8)
    for t, c, lo in ((0, ("E4", "G4", "C5"), "C2"), (3, ("F4", "A4", "C5"), "F2"), (5, ("F4", "G4", "B4"), "G2")):
        add(t + o, TU, n(lo), 106, .6); drum(t + o, 36, 104)
        for i in ((1, 2) if t != 5 else (0,)):
            for j, x in enumerate(c): add(t + i + o + j * .012, GT, n(x), 74, .35); add(t + i + o, PZ, n(x), 58, .3)
            drum(t + i + o, 39, 62)
    for i in range(12): drum(o + i * .5, 54, 66 if i % 2 == 0 else 44, .1)  # zurgălăii
    for j, x in enumerate(("G4", "B4", "D5", "G5")): add(5 + o + j * .12, HP, n(x), 84, .6)
    render(E, path, {GL: 9, GT: 24, TU: 58, PZ: 45, XY: 13, CL: 71, HP: 46, BR: 61}, bpm=144, gain=.62, tail=.5)


def sunet(lang: str, out: Path) -> Path:
    """Toate bucățile la −14 LUFS, puse cap la cap, cu efectele trecerilor peste."""
    N = total(); L = int(S.SR * N / FPS); X = np.zeros((L, 2)); out.mkdir(parents=True, exist_ok=True)

    def put(dst, x, frame, g=1.0):
        k = int(round(frame / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x, x], 1); m = min(len(x), len(dst) - k)
        if m > 0: dst[k:k + m] += x[:m]

    def citeste(p, af=""): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), *(["-af", af] if af else []), "-ar", str(S.SR), "-ac", "2", "-f", "f32le", "-"], check=True, capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
    fx = {k: S.load(K.PUB / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav", "tada": "kids/tada.wav"}.items()}
    # deschiderea: colindul, căderea, săriturile, urarea
    mu = out / f"colind_{lang}.wav"; colind(mu); D = np.zeros((int(S.SR * SALUT / FPS), 2)); c = citeste(mu)[:len(D)]; D[:len(c)] += c; D *= 10 ** (-19.0 / 20) / (np.sqrt((D ** 2).mean()) + 1e-9)
    put(D, S.whistle(1500, 520, .2, 8, 1.2), 0, .16); put(D, S.thump(), 5, .8); put(D, S.boing(200, .4, .9), 5, .32); put(D, S.boing(260, .34, 1.0), 15, .26); put(D, S.boing(280, .36, 1.1), 45, .28); put(D, S.boing(150, .3, .5), 57, .3); put(D, S.whistle(480, 1500, .34, 9, .8), 60, .18); put(D, S.swish(.42, 260, 3400, 3), 60, .5)
    for i in (5, 25, 35, 55): put(D, B.zurgalai(i), i, .30)
    t = json.loads((K.PUB / "kids" / "v" / lang / "salut.json").read_text())["craciun"]; v = S.load(K.PUB / "kids" / "v" / lang / "k_craciun.mp3"); act = np.abs(v) > .02; v = v * 10 ** (-14.0 / 20) / (np.sqrt((v[act] ** 2).mean()) + 1e-9); a = int(13 / FPS * S.SR); D[a:a + int(t["duration"] * S.SR)] *= .55; put(D, v, 13)
    k = int(.04 * S.SR); D[-k:] *= np.linspace(1, 0, k)[:, None]; S.save(out / f"salut_{lang}.wav", np.tanh(D * 1.05) / 1.05); put(X, citeste(out / f"salut_{lang}.wav", K.egal(out / f"salut_{lang}.wav")), 0)
    # filmele
    for film, t0 in inceputuri().items():
        m = M(film); tr = {k: v for q in m.SETURI for k, v in json.loads((K.PUB / "kids" / "v" / lang / f"{q}.json").read_text()).items()}; mu = out / f"muzica_{film}_{lang}.wav"
        if not mu.exists(): m.music(mu)
        w = out / f"mix_{film}_{lang}.wav"; m.mix(tr, lang, Path("-"), mu, w); x = citeste(w, K.egal(w))[:int(S.SR * m.N / FPS)]; k = int(.35 * S.SR)
        if film != FILME[-1]: x[-k:] *= np.linspace(1, .25, k)[:, None]  # muzica se dă la o parte când apare Blup
        put(X, x, t0)
        # steaua se deschide: plop și scântei; dinainte: Blup iese de jos, își ia avânt, lipăie pe ecran
        put(X, fx["pop"], t0, .55); put(X, S.bloop(260, 1050, .15), t0, .40); put(X, fx["sparkle"], t0 + 2, .22)
        if film != FILME[0]: put(X, S.bloop(230, 900, .16), t0 - 12, .45); put(X, S.boing(240, .4, 1.1), t0 - 11, .34); put(X, S.swish(.40, 280, 3600, 5), t0 - 7, .55); put(X, S.thump(.3), t0 - 2, .55)
    e = total() - ROZ; put(X, S.whistle(1250, 260, INCHIDE / FPS, 8, 1.4), e - INCHIDE, .20); put(X, fx["pop"], e - 1, .6); put(X, S.bloop(700, 220, .16), e - 1, .45)
    p = out / f"sunet_{lang}.wav"; S.save(p, X * .8); return p


# ---------------------------------------------------------------- imaginea
@lru_cache(None)
def _polar(cx: int, cy: int):
    y, x = np.mgrid[0:H // 2, 0:W // 2]; x, y = x * 2 - cx, y * 2 - cy; return np.hypot(x, y).astype(np.float32), np.arctan2(y, x).astype(np.float32)


def roz_cu_stea(roz: Image.Image, R: float, cx: int, cy: int, rot: float) -> Image.Image:
    """Tot ecranul roz, cu o fereastră în formă de stea dolofană, cu ramă aurie: prin ea se vede filmul. R = raza vârfurilor."""
    r, a = _polar(cx, cy); s = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); T = np.arcsin(.97 * np.cos(5 * (a + rot + np.pi / 2))) / np.arcsin(.97); q = R * (.79 + .21 * T); d = (r - q) * .86  # noqa: E731
    g = min(34.0, 14 + R * .10); plin = s(d / 3 + .5); t = np.asarray(roz.resize((W // 2, H // 2), Image.BILINEAR), np.float32)[..., :3]; rama = (1 - s((d - g) / 3))[..., None]; lum = (s((d - g * .22) / 4) * (1 - s((d - g * .48) / 4)))[..., None]; umbra = (1 - s((d - g) / 46))[..., None]
    c = t * (1 - .13 * umbra); c = c + (np.array([255, 190, 40], np.float32) - c) * rama; c = c + (np.array([255, 240, 170], np.float32) - c) * .85 * lum * rama
    return Image.fromarray(np.dstack([np.clip(c, 0, 255), plin * 255]).astype(np.uint8), "RGBA").resize((W, H), Image.BICUBIC)


@lru_cache(None)
def _scanteie(cul: tuple) -> Image.Image:
    """O steluță cu patru colțuri, moale."""
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; r = np.hypot(x, y); q = np.clip(1.15 - (np.abs(x) ** .5 + np.abs(y) ** .5) ** 2 * 1.05, 0, 1) ** .6 + .35 * np.exp(-(r / .30) ** 2); return Image.fromarray(np.dstack([np.full((128, 128, 3), cul, np.float32), np.clip(q, 0, 1) * 255]).astype(np.uint8), "RGBA")


def scantei(im: Image.Image, t: int, cx: int, cy: int):
    """Steluțe aurii care țâșnesc din stea când se deschide (18 cadre)."""
    rng = np.random.default_rng(5)
    for i in range(22):
        a = 2 * np.pi * (i + rng.uniform(-.3, .3)) / 22; v, m, cul = rng.uniform(560, 1250), rng.uniform(34, 92), ((255, 214, 90), (255, 255, 255), (255, 170, 60))[i % 3]; u = (t + 1) / 18
        if u >= 1: continue
        k = 1 - (1 - u) ** 2.2; z = int(m * np.sin(np.pi * min(1, u * 1.15 + .12)) ** .7) if u * 1.15 + .12 < 1 else 0
        if z > 4: q = _scanteie(cul).resize((z, z), Image.LANCZOS); im.alpha_composite(q, (int(cx + np.cos(a) * v * k - z / 2), int(cy + np.sin(a) * v * k * .72 + 260 * u * u - z / 2))) if 0 <= cx + np.cos(a) * v * k - z / 2 < W and 0 <= cy + np.sin(a) * v * k * .72 + 260 * u * u - z / 2 < H else None


def titlu(im: Image.Image, film: str, f: int, lang: str):
    """Replica filmului, pe un singur rând, sus: coboară după ce s-a deschis steaua și pleacă după ce ai citit-o."""
    if not 6 <= f < PANA[film]: return
    e = float(K.spring((f - 5) / FPS)); y = -190 + 206 * min(e, 1.08); y -= 220 * max(0, (f - PANA[film] + 7) / 7) ** 2
    z = B.eticheta((" ".join(M(film).SCRIS[lang]),), "", (233, 48, 118), W, 1480); im.alpha_composite(z.crop((0, max(0, -int(y)), W, z.height)), (0, max(0, int(y)))) if y > -z.height else None


@lru_cache(None)
def vorbele(film: str, lang: str) -> tuple:
    """Aceleași vorbe ca în filmul pe înalt (kids_carlige.py), dar jos, ca o subtitrare; niciuna peste trecerea dintre filme."""
    k = next(q for q, x in C.FILM.items() if x["modul"] == film); N = M(film).N - (ACOPERA if film != FILME[-1] else INCHIDE)
    return tuple((a, min(b, N), t, fel, *((SUS[film][2],) if film in SUS and SUS[film][0] <= a < SUS[film][1] else ())) for a, b, t, fel, *_ in C.vorbe(k, lang) if a < N - 6)


@lru_cache(None)
def urarea(lang: str) -> Image.Image:
    """Urarea de la început, pe un rând: primul cuvânt alb, al doilea galben (roșul se pierdea pe perdelele roșii)."""
    a, b = URARE[lang].split(" "); m = T.incape(URARE[lang], 1560, 150); L = T.lat(URARE[lang], m); u = T.ceata(int(L) + 40, int(m * T.CAP) + 60, .5); za, zb = T.linie(a, m, "alb"), T.linie(b, m, "galben")
    im = Image.new("RGBA", (max(int(L) + 160, u.width), max(za.height, zb.height, u.height) + 40), (0, 0, 0, 0)); x, y = im.width / 2, im.height / 2
    T.lipeste(im, u, x, y); T.lipeste(im, za, x - L / 2 + T.lat(a, m) / 2, y); T.lipeste(im, zb, x + L / 2 - T.lat(b, m) / 2, y); return im


def cadru(g: int, film: str, f: int, im: Image.Image, lang: str, trec: list, roz: Image.Image) -> Image.Image:
    """Cadrul g din clip: imaginea filmului + titlul + trecerile."""
    im = im.convert("RGBA")
    if film == "salut":
        if 6 <= g < 64: z = urarea(lang); k = {6: 1.16, 7: 1.07, 8: 1.02}.get(g, 1 + .018 * float(np.exp(-((g - 9) % 12) / 2.6))); T.lipeste(im, z if abs(k - 1) < .002 else z.resize((round(z.width * k), round(z.height * k)), Image.LANCZOS), W / 2, 142)
        return im
    N = M(film).N; ultim = film == FILME[-1]; titlu(im, film, f, lang); T.pune_vorba(im, vorbele(film, lang), f, VORBE_Y, W / 2)
    if f < DESCHIDE: im.alpha_composite(roz_cu_stea(roz, 190 + 2750 * ((f + 1) / DESCHIDE) ** 1.9, *CENTRU[film], -.45 + .07 * f))
    if f < 18: scantei(im, f, *CENTRU[film])
    if not ultim and f >= N - ACOPERA: im.alpha_composite(trec[f - N + ACOPERA])
    if ultim and f >= N - INCHIDE: u = (f - N + INCHIDE + 1) / INCHIDE; im.alpha_composite(roz_cu_stea(roz, 60 + 2850 * (1 - u) ** 1.9, *CENTRU[film], .5 * u))
    return im


def citeste_film(p: Path):
    d = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(p), "-vf", f"scale={W}:{H}:flags=lanczos:in_color_matrix=bt709:in_range=tv", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    while True:
        b = d.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield Image.frombytes("RGB", (W, H), b)
    d.wait()


def salutul(d: Path, lang: str):
    for f in range(SALUT): p = d / "salut" / f"{lang}_{f:04d}.png"; yield Image.open(p if p.exists() else d / "salut" / f"x_{f:04d}.png").convert("RGB")


def make(d: Path, out: Path, lang: str) -> Path:
    wav = sunet(lang, out); dst = out / f"{NUME}-{lang}.mp4"; trec = [Image.open(d / "salut" / f"x_{TREC + i:04d}.png").convert("RGBA").resize((W, H)) for i in range(ACOPERA)]; roz = Image.open(d / "salut" / f"x_{TREC + ACOPERA:04d}.png").convert("RGB").resize((W, H)); g = 0
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "8M", "-bufsize", "14M", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-af", K.egal(wav).replace("limit=0.80", "limit=0.70"), "-ar", "44100", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(dst)], stdin=subprocess.PIPE)
    for film in ("salut", *FILME):
        for f, im in enumerate(salutul(d, lang) if film == "salut" else citeste_film(d / film / f"film_{lang}.mp4")): enc.stdin.write(cadru(g, film, f, im, lang, trec, roz).convert("RGB").tobytes()); g += 1
        assert g == (SALUT if film == "salut" else inceputuri()[film] + M(film).N), f"{film}: {g} cadre"
    for _ in range(ROZ): enc.stdin.write(roz.tobytes()); g += 1
    enc.stdin.close(); enc.wait(); print(lang, g, "cadre →", dst); return dst


def coperta(d: Path, out: Path, lang: str) -> Path:
    """Coperta pentru YouTube, 1280×720: fața lui Blup, mare, și trei cuvinte pe care le citește oricine, și pe telefon."""
    im = Image.open(d / "salut" / "x_0200.png").convert("RGBA").resize((W, H), Image.LANCZOS)
    for x, y, c in ((330, 235, CERNEALA[0]), (470, 560, CERNEALA[1]), (330, 870, CERNEALA[2])): K.draw(im, "HO!", [c], x, y, 330, 9.0, 9.0, 0, W)
    p = out / f"{NUME}-{lang}.jpg"; im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(p, quality=92, subsampling=0, optimize=True); print(p, p.stat().st_size // 1024, "KB"); return p


def verifica(out: Path, langs: list[str]) -> int:
    """Datele tehnice, tăria, cadre negre, repetate sau sărituri (în afara trecerilor) și foile de privit cu ochiul."""
    from . import kids_film_check as C
    voie, rau = set(range(60, SALUT + DESCHIDE + 9)), 0
    for film, t0 in inceputuri().items(): m = M(film); voie |= {t0 + c for c in C.taieturi(film)} | {t0 + c for q in ("CLIPIRI", "GOALE") for c in getattr(m, q, ())} | set(range(t0 - ACOPERA, t0 + DESCHIDE + 9))
    voie |= set(range(total() - ROZ - INCHIDE, total()))
    for lg in langs:  # vorbele de jos apar și dispar dintr-un cadru în altul
        ok = voie | {t0 + c for film, t0 in inceputuri().items() for x, y, *_ in vorbele(film, lg) for c in (x, y)}
        v = out / f"{NUME}-{lg}.mp4"; print(v.name); p = C.tehnic(v, total(), f"{W},{H}") + C.cadre(v, sorted(ok), out / "ver", lg, tuple(voie), (192, 108), "scale=320:-1,tile=8x4", 5); rau += len(p)
        for x in p: print("  ✗", x)
    print(f"{rau} PROBLEME" if rau else "FĂRĂ PROBLEME: mai rămân de privit foile din", out / "ver"); return 1 if rau else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "verifica": sys.exit(verifica(Path(a[1]), (a[2] if len(a) > 2 else "ro,en").split(",")))
    f_, a = (coperta, a[1:]) if a[0] == "coperta" else (make, a)
    for lg in (a[2] if len(a) > 2 else "ro,en").split(","): f_(Path(a[0]), Path(a[1]), lg)
