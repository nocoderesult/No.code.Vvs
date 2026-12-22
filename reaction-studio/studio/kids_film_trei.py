"""„Trei oițe și gata”: proba de pe Higgsfield (10 secunde, 480×848, pornită din cadrul nostru din blender/oite.py), adusă la
calitatea filmelor. Camera stă pe loc, deci tot ce nu se mișcă vine din cadrul randat de noi la 1080×1920, iar ce se mișcă vine
din clip, mărit și clarificat. Muzica, vocile și sunetele sunt ale noastre: cutia muzicală cântă „Steluță, steluță” după oițe,
îi slăbește arcul odată cu Blup și se oprește cu o notă înainte de final; reluarea o aduce.

  python -m studio.kids_film_trei CLIP.mp4 CADRU.png DIR     (scrie DIR/film_ro.mp4 și DIR/film_en.mp4, fără sunet)
  python -m studio.kids_film_make DIR - OUT ro,en trei       (adaugă sunetul; vorbele: studio/kids_carlige.py, „trei-oite”)"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

NUME, SETURI = "trei-oite", ("oite",)  # vocile sunt cele din „numara-oile” (studio/kids_film_oite.py, „voci”)
W, H, FPS, N = 1080, 1920, 24, 240
LA, DORM, PLEOAPE = (24, 69, 106), 138, 230  # aterizările, somnul lui Blup, când se închide ecranul ca doi ochi
TAIETURI = tuple(range(PLEOAPE, N))  # un singur plan; doar pleoapele de la final schimbă toată imaginea
SAY = {"1": 23, "2": 69, "3": 106, "iar": 199}


# ---------------------------------------------------------------- imaginea
def pleoape(y: np.ndarray, f: int) -> np.ndarray:
    """La final se închid și „ochii” ecranului; când se deschid, povestea e iar la început."""
    if f < PLEOAPE: return y
    import cv2
    u = (f - PLEOAPE + 1) / (N - PLEOAPE); k = u * u * (3 - 2 * u); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = 1150 * (1 - k); d = np.abs(yy - 960) - r * np.sqrt(np.clip(1 - ((xx - 540) / 1250) ** 2, 0, 1)); m = np.clip(d / 46 + .5, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
    return y * (1 - m) + np.array((58, 20, 24), np.float32) * m  # bleumarinul nopții (BGR)


def _pregateste(clip: Path, cadru: Path, tmp: Path):
    import cv2
    tmp.mkdir(parents=True, exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), str(tmp / "%04d.png")], check=True); mare = cv2.imread(str(cadru)).astype(np.float32); return mare, cv2.imread(str(tmp / "0001.png")).astype(np.float32)


def _cadru(a):
    import cv2
    from scipy import ndimage as ni
    cv2.setNumThreads(1); i, tmp, cadru, out = a; mare, R = cv2.imread(str(cadru)).astype(np.float32), cv2.imread(str(tmp / "0001.png")).astype(np.float32); h, w = R.shape[:2]; mic = cv2.resize(mare, (w, h), interpolation=cv2.INTER_AREA); E = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))  # noqa: E731
    citeste = lambda j: cv2.imread(str(tmp / f"{min(max(j, 0), N) + 1:04d}.png")).astype(np.float32)  # noqa: E731
    # culorile clipului, aduse la ale randării noastre: o dreaptă pe canal, după pixelii care nu s-au mișcat
    x = citeste(i); d = np.abs(x - R).mean(2); s = d <= np.percentile(d, 45); o = x.copy()
    for c in range(3): p, q = np.polyfit(x[..., c][s][::7], mic[..., c][s][::7], 1); o[..., c] = x[..., c] * p + q
    # ce se mișcă față de primul cadru (și în cadrele vecine, ca marginea să nu clipească)
    m = np.zeros((h, w), bool)
    for j in (i - 1, i, i + 1): m |= cv2.GaussianBlur(np.abs(citeste(j) - R).max(2), (0, 0), 1.3) > 13
    m = cv2.morphologyEx(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, E(3)), cv2.MORPH_CLOSE, E(17)); m = ni.binary_fill_holes(m); L, n = ni.label(m)
    if n: z = ni.sum(m, L, range(1, n + 1)); m = np.isin(L, 1 + np.flatnonzero(z > 90))
    m = cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8), E(9)).astype(np.float32), (0, 0), 2.6); m = np.clip(cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * 1.25 - .1, 0, 1)
    # mărirea: Lanczos + două măști de claritate, fără halouri (valorile rămân între cele ale vecinilor)
    y = cv2.resize(o, (W, H), interpolation=cv2.INTER_LANCZOS4); k = np.ones((5, 5), np.uint8); q = y + .85 * (y - cv2.GaussianBlur(y, (0, 0), 1.6)) + .35 * (y - cv2.GaussianBlur(y, (0, 0), 4.5)); y = np.clip(q, cv2.erode(y, k) - 5, cv2.dilate(y, k) + 5)
    cv2.imwrite(str(out / f"{i:04d}.png"), np.clip(pleoape(y * m + mare * (1 - m), i) + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


def imagine(clip: Path, cadru: Path, out: Path):
    from multiprocessing import Pool
    tmp, hd = out / "clip", out / "hd"; _pregateste(clip, cadru, tmp); hd.mkdir(exist_ok=True)
    with Pool(4) as p: p.map(_cadru, [(i, tmp, cadru, hd) for i in range(N)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(hd / "%04d.png"), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "11", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(out / "film_ro.mp4")], check=True); shutil.copy(out / "film_ro.mp4", out / "film_en.mp4")


def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


# ---------------------------------------------------------------- muzica
def music(path: Path):
    """Pozițiile sunt în cadre (12 = o bătaie la 120): notele cad pe oițele din imagine, deci melodia respiră odată cu ele."""
    from . import kids_film_revelion as R
    from . import kids_film_sound as S
    from .kids_film_oite import CE, CM, CO, FG, GL, HP, MR, PROG, PZ, ST
    from .kids_music import n, render
    E1, E2 = [], []

    def add(E, f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))
    for x in ("G3", "D4", "G4", "B4"): add(E1, 0, ST, x, 48, 1.9)
    for i, x in enumerate(("G4", "B4", "D5", "G5", "B5", "D6")): add(E1, 3.2 * i, HP, x, 46 + 5 * i, .6)
    for i, (f, x) in enumerate(((24, "C5"), (35, "C5"), (47, "G5"), (58, "G5"), (69, "A5"), (81, "A5"), (93, "G5"), (106, "F5"), (118, "F5"), (131, "E5"), (145, "E5"), (162, "D5"), (182, "D5"))):
        add(E1, f, CM, x, 100 - 2.4 * i, 1.0); add(E1, f, CE, x, 66 - 2 * i, .8)
        if i < 7: add(E1, f, GL, x, 34, .5, 12)
    for i, (f, l, (b, *a)) in enumerate(((24, 45, ("C3", "E4", "G4", "C5")), (69, 37, ("F3", "A4", "C5", "F4")), (106, 44, ("F3", "A4", "C5", "F4")), (150, 40, ("G3", "B4", "D5", "F4")))):
        g, u = (1, .92, .74, .46)[i], l / 12; add(E1, f, HP, b, 78 * g, 3.2); [add(E1, f, ST, x, 48 * g, u * .97) for x in (b, *a)]; [add(E1, f, CO, x, 40 * g, u * .97) for x in a[:2]]; add(E1, f, PZ, b, 70 * g, .3)
        for j, k in enumerate((1, 2, 0, 1, 2, 0)): add(E1, f + (j + 1) * l / 7, HP, a[k], (46 - 2 * j) * g, .7)
    # cel mic are o idee; după „Încă o dată!” harfa urcă înapoi spre început
    for f, x, v in ((187, "E5", 58), (193, "G5", 66)): add(E2, f, PZ, x, v, .3); add(E2, f, CM, x, v - 12, .5)
    for i in range(4): add(E2, 204 + 5 * i, FG, ("C4", "D4", "E4", "F4")[i], 46 + 6 * i, .2, -12)
    for i, x in enumerate(("D4", "G4", "A4", "B4", "D5", "G5")): add(E2, 224 + 2.5 * i, HP, x, 48 + 5 * i, .5); add(E2, 224 + 2.5 * i, MR, x, 30 + 4 * i, .2)
    a, b = path.with_name(path.stem + "_a.wav"), path.with_name(path.stem + "_b.wav"); render(E1, a, PROG, bpm=120, gain=.62, tail=1.5); render(E2, b, PROG, bpm=120, gain=.62, tail=.6); L = int(S.SR * N / FPS); y = np.zeros((L, 2)); x = R.citeste(a); x = np.concatenate([x, np.zeros((int(4 * S.SR), 2))])
    x = R.banda(x, (0, 1), (5.9, 1), (6.7, .94), (7.6, .78), (8.2, .5), (8.6, .25)); t = np.arange(len(x)) / S.SR; x *= np.interp(t, (0, 7.2, 8.4), (1, .85, 0))[:, None]; y[:min(L, len(x))] += x[:L]; z = R.citeste(b)[:L]; y[:len(z)] += z; S.save(path, y)


# ---------------------------------------------------------------- sunetele
def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    from . import kids_film_cadou as C
    from . import kids_film_make as K
    from . import kids_film_revelion as R
    from . import kids_film_sound as S
    from .kids_film_contrarii import glas, tunde
    from .kids_film_oite import beee, puf
    from .kids_film_pat import greieri
    from .kids_film_stranut import haa, limita
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB; t = np.arange(L) / S.SR * FPS

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(max(0, frame) / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    pop = S.load(P / "sfx/pop.wav"); put(Mz, R.citeste(mu), 0); viu = t < 130; Mz *= 10 ** (-18.0 / 20) / (np.sqrt((Mz[viu] ** 2).mean()) + 1e-9)
    put(X, greieri(L) * np.interp(t, (0, 100, 150, 222, 238), (.35, .5, 1, 1, .4)), 0, .020)
    SUS = (1.0, 1.12, 1.26)  # behăitul urcă pe gamă, câte o treaptă de oiță
    for i, (e, s0, p) in enumerate(zip(LA, (-8, 38, 78), (.50, .34, .66))):
        tare = (1, 1, .85)[i]
        if s0 >= 0: put(X, S.boing(150 + 12 * i, .34, 1.1), s0 - 1, .16 * tare, .78); put(X, S.swish(.62, 260, 2500, 20 + i), s0, .20 * tare, .66); put(X, S.whistle(520 + 40 * i, 1080 + 60 * i, .34, 5, .8), s0 + 2, .050 * tare, .62); put(X, beee(SUS[i]), e - 20, .30 * tare, .5)
        put(X, S.whistle(1100 + 50 * i, 430, .34, 0, 1.3), e - 9, .055 * tare); put(X, S.thump(.42), e, .56 * (tare + .1), p); put(X, puf(i), e, .34, p); put(X, S.boing(118 + 9 * i, .36, .9), e + 1, .17 * tare, p); put(X, C.scartiit(300, 480, .09, i), e + 2, .032); put(X, S.bloop(360 + 60 * i, 1200 + 120 * i, .12), e + 1, .22 * tare); put(X, pop, e + .6, .20 * tare)
    put(X, beee(SUS[0], .52), .5, .52, .46)  # primul sunet al clipului: „Beee!”
    put(X, R.cascat(1.05), 54, .60, .56); put(X, glas(R.cascat(.8), 1.55), 88, .10, .46)  # căscatul, care se ia
    put(X, haa(.16, .9, 1.3), 112, .08, .56); put(X, S.whistle(700, 190, .42, 0, 1.1), DORM - 4, .060, .56); put(X, puf(30), DORM + 3, .30, .56)
    for j, f in enumerate((147, 183, 221)): put(X, R.sforait(.54, 3 + j), f, .36, .56); put(X, S.whistle(980, 640, .44, 3, .9), f + 15, .030, .56)
    put(X, S.bloop(700, 1300, .08), 151, .16, .34); put(X, S.bloop(760, 1500, .08), 163, .16, .34); put(X, S.bloop(500, 1500, .13), 191, .24, .36)  # clipește, se uită la noi, îi vine ideea
    put(X, S.swish(.42, 220, 1500, 8), PLEOAPE - 1, .20)

    def zi(k, f, g=1.0, q=.5, inchisa=False):
        x = tunde(S.load(P / tracks[k]["audio"]), .02)
        if inchisa: x = .30 * x + .85 * R.trece_banda(x, 70, 2100)  # „Trei…” spus cu gura aproape închisă, pe jumătate adormit
        x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f + 1.2, g, q)
    zi("1", SAY["1"], 1.0, .54); zi("2", SAY["2"], .95, .54); zi("3", SAY["3"], .86, .54, True); zi("iar", SAY["iar"], 1.12, .42)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .66
    Mz *= 1 - e; X *= 1 - e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict:
    from . import kids_film_brad as B
    return B.clear(parts, tracks, SAY)


if __name__ == "__main__": imagine(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
