"""„Nu vreau la baie!” (blender/cada.py): vocile, muzica, sunetele. Cel mic are glasul lui Blup, mai subțire; la fiecare „Mai!”
glasul coboară o treaptă, până la uriaș. Cântecelul supărat de la început (na-na-na) se întoarce la tubă când se supără uriașul;
tema balonului de săpun la fel. De sub spumă nu se aude decât „blub”.

  python -m studio.kids_film_cada voci [ro,en]   (setul „cada”, din replicile din setul „baie”)
  python -m studio.kids_film_make DIR_FILM - OUT ro,en cada"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_film_brad as B
from . import kids_film_cadou as C
from . import kids_film_make as K
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_film_ascuns import poc, portelan
from .kids_film_contrarii import glas, tunde, urias
from .kids_film_oite import puf
from .kids_film_stranut import haa, limita
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import cada as F  # noqa: E402  (momentele: aceleași ca în imagine)

NUME, SETURI = "nu-vreau-la-baie", ("cada",)
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = {k: f for k, _, f in F.SAY}

# ---------------------------------------------------------------- vocile
# replica: (din care se face, al câtelea cuvânt sau None, tonul, cât de repede, uriaș sau nu)
VOCI = {"nubaie": ("nubaie", None, 1.26, 1.04, False), "place": ("place", None, 1.24, .92, False), "maivreau": ("maivreau", None, 1.23, .94, False), "mai1": ("maimai", 0, 1.18, 1.0, False), "mai2": ("maimai", 1, 1.02, .96, False), "mai3": ("maimai", 2, .86, .90, False),
        "mai4": ("maimai", 2, .70, .52, True), "iesi": ("iesi", None, 1.0, 1.0, False), "nuies": ("nuies", None, .70, .92, True), "vii": ("vii", None, 1.0, 1.0, False)}


def bucati(x: np.ndarray, m: int) -> list[tuple[int, int]]:
    """Împarte „Mai! Mai! Mai!” în m bucăți, la cele mai liniștite clipe dintre ele (nu după cuvintele auzite: la EN erau greșite)."""
    h = S.SR // 100; e = np.convolve(np.abs(x), np.ones(1323) / 1323, "same")[::h]; k = np.flatnonzero(e > .06 * e.max()); a, b = int(k[0]), int(k[-1]) + 1; L = 14; best = (9e9, ())
    for p in range(a + L, b - (m - 1) * L):
        for q in range(p + L, b - L) if m == 3 else (b,):
            c = sum(e[u] / min(e[s:u].max(), e[u:v].max()) for s, u, v in ((a, p, q), (p, q, b)) if u < b); best = min(best, (c, (p, q)))
    c = [0, *(q * h for q in best[1]), len(x)]; return list(zip(c, c[1:]))


def voci(langs=("ro", "en")):
    """Scrie setul „cada”: fișierele z_*.mp3 și cada.json, cu gura potrivită după noul timp."""
    from . import kids_voice, voice
    voice.WHISPER_MODEL = "large-v3-turbo"; D_ = K.PUB / "kids" / "v"
    for lang in langs:
        baza = json.loads((D_ / lang / "baie.json").read_text()); out = {}
        for k, (src, cuv, ton, timp, mare) in VOCI.items():
            t0 = baza[src]; x = S.load(D_ / lang / f"w_{src}.mp3"); a, b = bucati(x, 3)[cuv] if cuv is not None else (0, len(x)); y0 = x[a:b].copy(); m = min(len(y0) // 4, int(.012 * S.SR)); y0[:m] *= np.linspace(0, 1, m); y0[-m:] *= np.linspace(1, 0, m); g = glas(y0, ton, timp)
            e = np.convolve(np.abs(g), np.ones(441) / 441, "same"); of = max(0, int(np.flatnonzero(e > (.02 if mare else .008) * e.max())[0]) - 220) / S.SR; y = urias(y0, ton, timp, .16, .30) if mare else tunde(g, .008); y = y / np.abs(y).max() * .89; harta = lambda t, a=a, timp=timp, of=of: round(max(0.0, (t - a / S.SR) / timp - of), 3)  # noqa: E731
            f = D_ / lang / f"z_{k}.mp3"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(S.SR), "-ac", "1", "-i", "-", "-b:a", "96k", str(f)], input=y.astype(np.float32).tobytes(), check=True)
            r = np.interp(np.arange(int(len(y) / S.SR * voice.SR)) / voice.SR, np.arange(len(y)) / S.SR, y).astype(np.float32); auz = " ".join(q["text"] for q in voice._whisper_words(r, lang)); cv = [q for i, q in enumerate(t0["words"]) if cuv is None or i == cuv]; text = " ".join(q["text"] for q in cv); vz = t0["visemes"]
            if cuv is not None: d = (b - a) / S.SR; st = a / S.SR + (0 if cuv == 0 else .06); cv = [{**cv[0], "start": st, "end": b / S.SR - .05}]; vz = [{"t": st + d * u, "v": v} for u, v in (((0, "MBP"), (.16, "AI"), (.55, "E"), (.86, "X")) if lang == "ro" else ((0, "MBP"), (.16, "O"), (.60, "L"), (.88, "X")))]
            out[k] = {**t0, "text": text, "audio": f"kids/v/{lang}/z_{k}.mp3", "duration": round(len(y) / S.SR, 3), "words": [{**q, "start": harta(q["start"]), "end": harta(q["end"])} for q in cv], "visemes": [{**q, "t": harta(q["t"])} for q in vz], "amp": voice._amp(r), "heard": auz, "match": 1.0 if voice._norm(auz) == voice._norm(text) else 0.0}
            print(f"  {lang} {k}: „{text}” → auzit „{auz}” {out[k]['duration']} s", flush=True)
        (D_ / lang / "cada.json").write_text(json.dumps(out, ensure_ascii=False)); _ = kids_voice


# ---------------------------------------------------------------- muzica
PZ, TU, FG, CE, GL, MR, HP, BR, ST, XY, CL, TM, VB = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13
PROG = {PZ: 45, TU: 58, FG: 70, CE: 8, GL: 9, MR: 12, HP: 46, BR: 61, ST: 48, XY: 13, CL: 71, TM: 47, VB: 11}
NANA = ((0, "G"), (6, "G"), (12, "E"), (18, "A"), (24, "G"), (30, "E"))  # cântecelul supărat
BALON = ("C5", "E5", "G5", "B5", "D6", "B5", "G5", "E5", "F5", "A5", "C6", "E6")


def music(path: Path):
    """120 BPM; pozițiile sunt în cadre (12 = o bătaie)."""
    E = []

    def add(f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))
    # „Nu vreau la baie!”: trei lovituri de picior, cântecelul supărat pe deasupra
    for f, b, g in ((0, "C2", 1.0), (12, "G2", .9), (24, "C2", 1.0)): add(f, TU, b, 100 * g, .35); add(f, TM, b, 86 * g, .5, 12); [add(f, PZ, x, 74 * g, .2) for x in ("C4", "E4", "G4")]; drum(f, 36, 92 * g)
    for f, x in NANA: add(f, CL, x + "4", 60, .40); add(f, XY, x + "5", 54, .2)
    add(33, FG, "C3", 70, .3); add(36, FG, "B2", 74, .8)  # „hmpf”
    # Blup pune ceva la cale: vârfuri de degete
    for f, x, v in ((42, "C3", 60), (45, "E3", 60), (48, "G3", 66), (51, "A#3", 72)): add(f, PZ, x, v, .22); add(f, FG, x, v - 12, .22)
    add(47, GL, "E6", 60, .6)
    # balonul plutește
    for i, x in enumerate(BALON): f = 60 + 2.7 * i; add(f, CE, x, 72 - i, .9); add(f, HP, x, 44, .8, -12)
    for x in ("C4", "G4", "E4"): add(60, ST, x, 34, 1.7)
    for x in ("G3", "D4", "F4"): add(80, ST, x, 34, 1.3)
    for i in range(4): add(90 + 1.5 * i, CE, ("B5", "C6")[i % 2], 50 - 6 * i, .2)
    # chicotit, apoi își pierde echilibrul
    for i, x in enumerate(("E5", "G5", "E5", "G5", "A5", "G5")): add(99 + 2 * i, XY, x, 84, .15); add(99 + 2 * i, MR, x, 66, .15, -12)
    for i, x in enumerate(("F#4", "G4", "F#4", "G4", "G#4")): add(108 + 1.5 * i, PZ, x, 62 + 5 * i, .12)
    for i, x in enumerate(("C6", "A5", "F5", "D5", "B4", "G4", "E4")): add(113.5 + i, HP, x, 66, .3)
    # liniște; doi ochi ies din spumă
    for f, x in ((135, "E3"), (139, "G3")): add(f, PZ, x, 70, .25); add(f, FG, x, 58, .25)
    # „Îmi place!”: petrecere în cadă
    drum(144, 49, 84, 1.2)
    for i, (b, *a) in enumerate((("C2", "E4", "G4", "C5"), ("C2", "E4", "G4", "C5"), ("F2", "F4", "A4", "C5"), ("G2", "F4", "G4", "B4"))):
        f = 144 + 12 * i; add(f, TU, b, 96, .3); add(f + 6, TU, b, 74, .25, 7); drum(f, 36, 100); drum(f + 6, 39, 74); [drum(f + d, 70, 30, .1) for d in (3, 9)]; [add(f + 6, PZ, x, 70, .18) for x in a]; [add(f, BR, x, 52, .2) for x in a if i % 2 == 0]
    for f, x in ((144, "G5"), (147, "G5"), (150, "E5"), (156, "G5"), (162, "C6"), (168, "A5"), (171, "A5"), (174, "C6"), (180, "B5"), (186, "G5")): add(f, MR, x, 92, .35); add(f, GL, x, 66, .35); add(f, CL, x, 50, .35, -12)
    # „Mai! Mai! Mai! MAI!”: fiecare treaptă mai sus la suflători și mai jos la tubă
    for i, (b, a) in enumerate((("C2", ("C4", "E4", "G4")), ("B1", ("D4", "F#4", "A4")), ("A1", ("E4", "G#4", "B4")), ("G1", ("G4", "B4", "D5", "F5", "G5")))):
        f = F.MAI[i]; v = 74 + 13 * i; add(f, TU, b, v + 16, .45 + .1 * i); add(f, TM, b, v + 10, .6, 12); drum(f, 36, 90 + 9 * i); [add(f, BR, x, v - (14 if i < 3 else 30), .35 if i < 3 else .6) for x in a]; [add(f, ST, x, v - (30 if i < 3 else 46), .5 if i < 3 else 1.2) for x in a]
        if i < 3: [drum(f + 6 + 1.5 * j, 38, 22 + 10 * i + 8 * j, .08) for j in range(4)]
    drum(228, 49, 112, 1.6)
    for i, x in enumerate(("G4", "B4", "D5", "F5", "G5", "B5", "D6", "F6", "D6", "B5", "G5", "F5", "D5", "B4")): add(231 + 1.4 * i, HP, x, 50, .3)
    add(252, TU, "C2", 112, .4); add(252, TM, "C3", 100, .6); drum(252, 36, 112)
    # „Gata! Ieși!”: marș mic
    for f, b in ((258, "G2"), (264, "C2"), (270, "G2")): add(f, TU, b, 82, .25); drum(f, 38, 44, .1); [add(f + 3, PZ, x, 56, .15) for x in ("E4", "G4")]
    # „NU VREAU SĂ IES!”: același cântecel, la tubă și trombon
    for f, x in NANA: g = {"G": "G2", "E": "E2", "A": "A2"}[x]; add(276 + f, BR, g, 96, .42); add(276 + f, TU, g, 104, .42, -12); add(276 + f, FG, g, 80, .42)
    for f in (276, 288, 300): add(f, TM, "C3", 116, .7); drum(f, 36, 118); drum(f, 41, 84, .4)
    add(309, FG, "C2", 84, .3, 12); add(312, FG, "B1", 80, .5, 12)
    # același balon, mai mare
    for f, x, v in ((306, "C3", 58), (308.5, "E3", 60), (311, "G3", 64), (313.5, "A#3", 70)): add(f, PZ, x, v, .22)
    add(309, GL, "E6", 58, .6)
    for i, x in enumerate(BALON[:7]): f = 317 + 2.4 * i; add(f, VB, x, 78 - i, .8, -12); add(f, HP, x, 48, .8, -12); add(f, CE, x, 40, .5)
    for x in ("G2", "D3", "F3"): add(317, ST, x, 38, 1.5)
    # uriașul râde: aceleași note, la fagot și tubă, tot mai repede; valul
    for i, x in enumerate(("E2", "G2", "E2", "G2", "A2", "G2", "A2", "C3")): f = 340 + 2 * i; add(f, TU, x, 90, .15); add(f, FG, x, 90, .15, 12); add(f, XY, x, 60, .12, 24)
    for i in range(12): add(346 + 1.2 * i, TM, "G2", 40 + 6 * i, .15)
    for i, x in enumerate(("G3", "B3", "D4", "F4", "G4", "B4", "D5", "F5", "G5", "B5")): add(350 + i, HP, x, 56 + 4 * i, .4)
    drum(358, 49, 92, 1.5)
    for i, x in enumerate(("E6", "C6", "G5", "E5", "C5", "G4", "E4")): add(363 + 1.7 * i, HP, x, 58 - 4 * i, .6)
    for f, x in ((376, "C4"), (382, "E4"), (388, "G4")): add(f, PZ, x, 62, .22); add(f + 3, GL, x, 40, .4, 24)
    for i, x in enumerate(("G2", "G#2", "A2", "A#2", "B2")): add(394 + 2.7 * i, FG, x, 64 + 7 * i, .2); add(394 + 2.7 * i, PZ, x, 60 + 7 * i, .2, 12)
    for i in range(12): drum(396 + i, 38, 10 + 5 * i, .08)
    render(E, path, PROG, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- sunetele
def plesc(seed=1, dur=.75, mare=1.0) -> np.ndarray:
    """Plonjon: corpul care lovește apa, apa care sare, stropii care cad înapoi."""
    r = np.random.default_rng(seed); m = int(dur * S.SR); t = np.arange(m) / S.SR; z = r.standard_normal(m); a, b = R.trece_banda(z, 160, 1300), R.trece_banda(z, 1300, 7500); x = a / np.abs(a).max() * np.exp(-t / (.07 * mare)) + .55 * b / np.abs(b).max() * np.minimum(1, t / .02) * np.exp(-t / (.13 * mare)); y = S.thump(min(dur, .45)) * .7; x[:len(y)] += y; y = S.bloop(150, 520, .20) * .7; x[:len(y)] += y[:m]
    for _ in range(int(16 * mare)): y = S.bloop(r.uniform(500, 1300), r.uniform(1300, 3000), r.uniform(.03, .07)) * r.uniform(.05, .22); k = int(r.uniform(.08, dur - .10) * S.SR); x[k:k + len(y)] += y[:m - k]
    return x / np.abs(x).max() * .9


def blub(seed=1, f=150) -> np.ndarray:
    """O bulă care urcă prin apă, auzită de sub apă."""
    r = np.random.default_rng(seed); return R.trece_banda(S.bloop(f * r.uniform(.85, 1.2), f * r.uniform(2.1, 2.9), r.uniform(.09, .14)), 60, 900)


def chit(ton=1.0) -> np.ndarray:
    """Rățușca de cauciuc: „chiț-chiuț”."""
    o = np.zeros(int(.26 * S.SR))
    for d, a, b, l in ((0, 980, 1650, .10), (.12, 1500, 900, .11)): t = np.arange(int(l * S.SR)) / S.SR; f = ton * a * (b / a) ** (t / l) * (1 + .02 * np.sin(2 * np.pi * 55 * t)); p = 2 * np.pi * np.cumsum(f) / S.SR; x = (np.sin(p) + .45 * np.sin(2 * p) + .30 * np.sin(3 * p)) * np.sin(np.pi * t / l) ** .5; k = int(d * S.SR); o[k:k + len(x)] += x
    return o * .4


def umflat(ton=1.0, seed=1) -> np.ndarray:
    """Jeleul soarbe apă și se întinde: „glu-glu-glu”, apoi cauciuc."""
    o = np.zeros(int(.46 * S.SR))
    for i in range(3): x = S.bloop(150 * ton * (1 + .22 * i), 400 * ton * (1 + .30 * i), .10); k = int(.055 * i * S.SR); o[k:k + len(x)] += x * .8
    x = C.scartiit(210 * ton, 420 * ton, .24, seed); k = int(.12 * S.SR); o[k:k + len(x)] += x * .7; return o


def valuri(urca=.38, scurge=.80, seed=3) -> np.ndarray:
    """Valul: crește, acoperă tot, se scurge gâlgâind."""
    r = np.random.default_rng(seed); m = int((urca + scurge) * S.SR); t = np.arange(m) / S.SR; z = r.standard_normal(m); k = np.where(t < urca, (t / urca) ** 1.6, np.exp(-(t - urca) / (scurge * .34))); a, b, c = (R.trece_banda(z, *q) for q in ((60, 420), (420, 1900), (1900, 8000))); a, b, c = (q / np.abs(q).max() for q in (a, b, c)); u = np.clip(t / urca, 0, 1); x = k * (a + b * (.35 + .65 * u) + .55 * c * np.where(t < urca, u ** 2, np.exp(-(t - urca) / .16)))
    for i in range(9): y = blub(40 + i, 190 + 24 * i) * .30; q = int((urca + .12 + .075 * i) * S.SR); x[q:q + len(y)] += y[:max(0, m - q)]
    return x / np.abs(x).max() * .9


def sufla(dur=.40, seed=2) -> np.ndarray:
    """Suflă peste spuma din palmă."""
    r = np.random.default_rng(seed); m = int(dur * S.SR); t = np.arange(m) / S.SR; x = R.trece_banda(r.standard_normal(m), 700, 4200); return x / np.abs(x).max() * np.minimum(1, t / .05) * np.minimum(1, (dur - t) / .14) * .5


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(max(0, frame) / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}; hihi = tunde(S.load(P / "kids" / "v" / "ro" / "f_hihi.mp3"), .03); hihi = hihi / np.abs(hihi).max(); st, dr = .36, .60  # unde stau pe scenă cel mic și Blup
    x = R.citeste(mu); act = np.convolve(np.abs(x).max(1), np.ones(4410) / 4410, "same") > .02; put(Mz, x * 10 ** (-18.0 / 20) / (np.sqrt((x[act] ** 2).mean()) + 1e-9), 0)
    # supărarea: tălpile de jeleu pe margine, porțelanul care sună
    put(X, S.boing(150, .30, 1.2), 0, .18, st)
    for i, f in enumerate((12, 24)): put(X, S.swish(.24, 400, 2600, 4 + i), f - 7, .14, st); put(X, S.thump(.35), f, .55, st); put(X, portelan(700 + 60 * i, .4), f, .16, st); put(X, S.boing(130, .26, .8), f + 1, .12, st); put(X, blub(i, 180), f + 2, .20, dr)
    put(X, C.scartiit(520, 330, .14, 2), 35, .14, st); put(X, haa(.16, .7, .5), 36, .13, st)  # „hmpf”
    # Blup face cu ochiul și suflă
    put(X, B.clinchet(2100, .4), 47, .12, dr); put(X, C.fosnet(.20, 5, 900, 5200, 40), 50, .10, .48); put(X, haa(.22, .8, 1.3), 50.5, .10, dr); put(X, sufla(.36), 55.5, .42, .5)
    for i in range(9): put(X, S.bloop(520 + 90 * i, 1300 + 140 * i, .07), 56.5 + 1.05 * i, .15, .5 - .02 * i)
    put(X, S.whistle(620, 980, 1.05, 4.5, .8), 62, .045, .42); put(X, S.bloop(900, 1500, .09), 60.5, .20, st)  # un ochi se deschide
    put(X, S.bloop(760, 1100, .12), 87, .24, st); [put(X, C.scartiit(900 + 60 * i, 980 + 60 * i, .07, i), 89 + 2.4 * i, .05, st) for i in range(3)]
    put(X, poc(620, .10, 3), F.POC, .62, st); put(X, fx["pop"], F.POC, .55, st); put(X, C.fosnet(.10, 9, 3000, 9000, 60), F.POC + .5, .10, st)
    put(X, glas(hihi, 1.24, 1.10), F.POC + 4, .46, st); put(X, glas(hihi, 1.0, 1.05), F.POC + 7, .16, dr)
    for i in range(4): put(X, S.swish(.16, 500, 3200, 20 + i), 103 + 3 * i, .17, st)
    put(X, S.whistle(1500, 420, .34, 6, 1.0), 112.5, .13, st)
    # PLEOSC
    put(X, plesc(1, .85, 1.25), F.PLOP, .74, st); put(X, S.swish(.4, 300, 2400, 30), F.PLOP + 1, .14, .5)
    for i, f in enumerate((124, 126.2, 128, 130.4, 132)): put(X, blub(10 + i, 130 + 14 * i), f, .52, st)
    put(X, S.bloop(420, 1000, .10), 133.5, .30, st); [put(X, S.bloop(900 + 200 * i, 1400 + 240 * i, .05), f, .14, st + .04 * i) for i, f in enumerate((135.2, 139.4))]; put(X, C.scartiit(300, 210, .10, 4), 142, .10, st)
    # „Îmi place!”
    put(X, plesc(2, .40, .7), F.SUS - .6, .46, st); put(X, S.whistle(520, 1500, .30, 5, .7), F.SUS, .05, st); put(X, fx["pop"], F.SUS, .42, st); put(X, plesc(3, .70, 1.05), F.JOS, .60, st); put(X, S.whistle(1500, 620, .30, 0, 1.2), 152, .05, .4)
    put(X, chit(1.0), 163, .42, st); put(X, S.boing(260, .22, 1.0), 163, .10, st); [put(X, plesc(4 + i, .30, .5), f, .20, st) for i, f in enumerate((168, 180))]; put(X, chit(1.12), 173, .16, st)
    # crește
    for i, m in enumerate(F.MAI): put(X, umflat((1.25, 1.0, .82, .62)[i], i), m + (6 if i < 3 else 22), .34 + .04 * i, .42 + .02 * i); put(X, S.thump(.45), m + 1, .30 + .14 * i); put(X, chit(1.1 - .06 * i), m + 9.5, .10, .45); [put(X, B.clinchet(1700 + 210 * j + 90 * i, .22), m + 7 + 1.6 * j, .05 * i, .72) for j in range(3 if i == 2 else 0)]
    put(X, C.scartiit(260, 640, .34, 6), 219, .16, .75); put(X, poc(210, .20, 7), 228, .80, .72); put(X, fx["pop"], 228, .50, .72); put(X, plesc(8, .32, .6), 228, .26, .7); put(X, S.whistle(520, 1750, .46, 7, .75), 229, .07, .62); put(X, S.whistle(1700, 380, .46, 6, 1.2), 240, .12, .38)
    put(X, S.thump(.5), F.RUG, .85, .32); put(X, S.boing(104, .42, 1.1), F.RUG + 1, .28, .32); put(X, puf(3), 259, .40, .32); put(X, S.bloop(500, 260, .10), 259, .16, .32)
    put(X, S.thump(.3), 264, .34, .32); put(X, S.boing(170, .22, 1.0), 264.5, .10, .32)
    # „NU VREAU SĂ IES!”: se zguduie baia
    for i, (f, g) in enumerate(((276, 1.0), (288, 1.0), (300, .6))): put(X, S.thump(.6), f, .85 * g); put(X, portelan(330, .6), f, .22 * g); [put(X, B.clinchet(1500 + 330 * j, .26), f + 1.2 + 1.7 * j, .10 * g, .70 + .03 * j) for j in range(4)]; put(X, plesc(20 + i, .4, .6), f, .22 * g); put(X, chit(1.15), f + 9, .15 * g, .52)
    put(X, S.swish(1.1, 220, 1500, 41), 277, .22, .3); put(X, glas(haa(.22, .6, .45), .7), 308, .20, .55); put(X, C.scartiit(260, 170, .18, 8), 307, .14, .55)
    # al doilea balon
    put(X, B.clinchet(2100, .4), 309, .12, .34); put(X, haa(.22, .8, 1.3), 312, .10, .34); put(X, sufla(.36, 5), 316.5, .42, .38); [put(X, S.bloop(420 + 70 * i, 1000 + 100 * i, .08), 317.5 + 1.3 * i, .15, .4) for i in range(6)]
    put(X, S.whistle(420, 700, .62, 4.5, .8), 320, .05, .46); put(X, S.bloop(560, 820, .14), 332, .24, .54); put(X, poc(330, .14, 5), F.POC2, .75, .54); put(X, fx["pop"], F.POC2, .60, .54)
    # râsul uriașului scoate apa din el; valul
    r = urias(hihi, .60, .86, .16, .5); put(X, r / np.abs(r).max(), F.HO[0] - 1, .62, .54)
    for i, h in enumerate(F.HO): put(X, S.thump(.4), h, .40 + .10 * i); put(X, plesc(30 + i, .45, .7 + .2 * i), h, .20 + .07 * i, (.3, .7, .35, .5)[i])
    put(X, valuri(), 351.5, .72); put(X, S.thump(.7), 359, .42)
    for i, (f, q) in enumerate(((373, .3), (379, .66), (386.5, .42), (393, .6))): put(X, S.bloop(900 + 110 * i, 2100 + 160 * i, .05), f, .13, q)  # pic, pic
    put(X, chit(1.0), 364.5, .34, .62); put(X, chit(1.12), 369, .26, .42); put(X, S.bloop(260, 620, .12), 375, .10, .2); put(X, S.bloop(330, 220, .12), 393, .14, st); put(X, C.scartiit(240, 420, .34, 9), 398, .13, st); put(X, haa(.24, .8, 1.35), 402, .14, st)  # se umflă de supărare

    # vocile
    G = dict(nubaie=1.0, place=1.0, maivreau=.95, mai1=.95, mai2=1.0, mai3=1.05, mai4=1.18, iesi=1.0, nuies=1.18, vii=.95)
    if lang == "en": G.update(place=1.14, maivreau=1.20, mai2=1.05, mai3=1.22, mai4=1.42)  # „More!” se stinge mai repede decât „Mai!”
    for k, f in SAY.items():
        x = tunde(S.load(P / tracks[k]["audio"]), .02); x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f + (.7 if f else .3), G[k], {"iesi": .42, "vii": .56, "mai4": .5, "nuies": .53}.get(k, .44))
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * (.70 if lang == "ro" else .80)
    Mz *= 1 - e; X *= 1 - 1.05 * e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, SAY)


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    if sys.argv[1] == "voci": voci(tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("ro", "en"))
    else: lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = json.loads((K.PUB / "kids" / "v" / lg / "cada.json").read_text()); o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"), tr))
