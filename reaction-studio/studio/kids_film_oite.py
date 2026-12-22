"""„Când îl adormi pe cel mic, dar adormi tu primul” (blender/oite.py): vocile, muzica, sunetele. Cutia muzicală cântă „Steluță,
steluță”, câte o măsură pentru fiecare oiță; pe la patru îi slăbește arcul odată cu Blup și se oprește. Rămân greierii și
sforăitul. La „Încă o dată!” cântecul se întoarce de două ori mai repede.

  python -m studio.kids_film_oite voci          (glasul somnoros și glasul celui mic, din replicile care există deja)
  python -m studio.kids_film_make DIR_FILM - OUT ro,en oite"""
from __future__ import annotations

import json
import math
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
from .kids_film_ascuns import poc
from .kids_film_contrarii import glas, tunde
from .kids_film_pat import greieri
from .kids_film_stranut import haa, limita
from .kids_music import n, render

sys.path.insert(0, str(K.ROOT / "blender"))
import oite as F  # noqa: E402  (momentele și locurile: aceleași ca în imagine)

NUME, SETURI = "numara-oile", ("oite",)
W, H, FPS, N = 1080, 1920, 24, F.FINAL
SAY = {k: f for k, _, f in F.SAY}

# ---------------------------------------------------------------- vocile
# din ce replică vine; harta timpului (secunda din replică → secunda din filmul nostru: vocalele se lungesc, consoanele nu);
# viteza benzii (secunda → viteza; sub 1 = mai gros și mai rar); al celui mic e același glas, cu un corp mai mic
BLUP = {
    "ro": {"1": ("n_1", ((0, 0), (.08, .08), (.36, .48), (.50, .62)), ((0, 1), (.62, .97))),
           "2": ("n_2", ((0, 0), (.13, .13), (.20, .36), (.27, .70), (.33, .92), (.49, 1.08)), ((0, 1), (.45, .99), (1.15, .86))),
           "3": ("n_3", ((0, 0), (.11, .12), (.18, .44), (.24, .74), (.44, 1.20), (.62, 1.38)), ((0, .97), (.6, .95), (1.5, .80))),
           "4": ("n_4", ((0, 0), (.06, .06), (.12, .20), (.20, .38), (.31, .51), (.36, .62), (.41, .92), (.47, 1.14), (.66, 1.33)), ((0, .98), (.6, .94), (1.7, .76)))},
    "en": {"1": ("n_1", ((0, 0), (.36, .40), (.50, .56)), ((0, 1), (.62, .97))),
           "2": ("n_2", ((0, 0), (.16, .16), (.26, .48), (.44, .90), (.60, 1.08)), ((0, 1), (.45, .99), (1.15, .86))),
           "3": ("n_3", ((0, 0), (.20, .21), (.26, .52), (.38, .92), (.52, 1.22), (.66, 1.38)), ((0, .97), (.6, .95), (1.5, .80))),
           "4": ("n_4", ((0, 0), (.20, .20), (.25, .56), (.33, 1.06), (.46, 1.52), (.62, 1.72)), ((0, .96), (.7, .92), (2.2, .70)))}}
MIC = {"5": ("n_5", 1.27, 1.0), "iar": ("c_again", 1.24, 1.05)}


def intinde(x: np.ndarray, harta) -> np.ndarray:
    """Lungește vorbele după o hartă a timpului, fără să schimbe tonul (bucăți suprapuse, potrivite după undă)."""
    a, b = np.array([p[0] for p in harta], float) * S.SR, np.array([p[1] for p in harta], float) * S.SR; w, d = 1764, 420; h = w // 2; win = .5 - .5 * np.cos(2 * np.pi * np.arange(w) / w); L = int(b[-1]); y = np.zeros(L + 2 * w); z = np.r_[np.zeros(w), x, np.zeros(3 * w)]; prev = None
    for k in range(0, L + h, h):
        p = int(np.interp(k, b, a)) + w - h
        if prev is not None:
            tinta = z[prev + h:prev + h + w]; q0 = max(0, p - d); c = np.lib.stride_tricks.sliding_window_view(z[q0:p + d + w], w); s = c @ tinta / (np.sqrt((c ** 2).sum(1)) + 1e-6); p = q0 + int(np.argmax(s))
        y[k:k + w] += z[p:p + w] * win; prev = p
    return y[h:h + L]


def voci(langs=("ro", "en"), doar=()):
    """Scrie setul „oite”: fișierele e_*.mp3 și oite.json, cu gura potrivită după noul timp."""
    from . import kids_voice, voice
    voice.WHISPER_MODEL = "large-v3-turbo"; D_ = K.PUB / "kids" / "v"
    for lang in langs:
        vechi = {**json.loads((D_ / lang / "culori.json").read_text()), **json.loads((D_ / lang / "numere.json").read_text())}; g = D_ / lang / "oite.json"; out = json.loads(g.read_text()) if doar and g.exists() else {}
        for k in doar or (*BLUP[lang], *MIC):
            src = (BLUP[lang].get(k) or MIC[k])[0]; t0 = vechi["again" if k == "iar" else k]; x = S.load(D_ / lang / f"{src}.mp3")
            if k in MIC: _, ton, timp = MIC[k]; y = glas(x, ton, timp); harta = lambda t: t / timp  # noqa: E731
            else:
                _, hr, v = BLUP[lang][k]; y0 = intinde(x, hr); L = int(len(y0) * 1.5); tt = np.arange(L) / S.SR; vit = np.interp(tt, [p[0] for p in v], [p[1] for p in v]) * (1 + .010 * np.sin(2 * np.pi * 3.1 * tt)); pos = np.cumsum(vit) / S.SR; L = int(np.searchsorted(pos, len(y0) / S.SR - .002)); pos, tt = pos[:L], tt[:L]; y = np.interp(pos, np.arange(len(y0)) / S.SR, y0)
                harta = lambda t, hr=hr, pos=pos, tt=tt: float(np.interp(np.interp(t, [p[0] for p in hr], [p[1] for p in hr]), pos, tt))  # noqa: E731
                if k in "234": u = np.arange(L) / L; r = np.random.default_rng(int(k)); e = np.convolve(np.abs(y), np.ones(1323) / 1323, "same"); y = y * (1 - (.10, .22, .55)["234".index(k)] * u ** 1.4) + .20 * e * R.trece_banda(r.standard_normal(L), 900, 5200)  # aer în glas, ca la cineva care abia mai vorbește
            y = y / np.abs(y).max() * .89; f = D_ / lang / f"e_{k}.mp3"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(S.SR), "-ac", "1", "-i", "-", "-b:a", "96k", str(f)], input=y.astype(np.float32).tobytes(), check=True)
            z = voice._whisper_words(np.interp(np.arange(int(len(y) / S.SR * voice.SR)) / voice.SR, np.arange(len(y)) / S.SR, y).astype(np.float32), lang); auz = " ".join(q["text"] for q in z); cif = "".join(c for c in auz if c.isdigit()); auz = t0["text"] if k in "12345" and cif == k else auz; am = voice._amp(np.interp(np.arange(int(len(y) / S.SR * voice.SR)) / voice.SR, np.arange(len(y)) / S.SR, y))
            out[k] = {**t0, "audio": f"kids/v/{lang}/e_{k}.mp3", "duration": round(len(y) / S.SR, 3), "words": [{**q, "start": round(harta(q["start"]), 3), "end": round(harta(q["end"]), 3)} for q in t0["words"]], "visemes": [{**q, "t": round(harta(q["t"]), 3)} for q in t0["visemes"]], "amp": am, "heard": auz, "match": 1.0 if voice._norm(auz) == voice._norm(t0["text"]) else 0.0}
            print(f"  {lang} {k}: „{t0['text']}” → auzit „{auz}” {out[k]['duration']} s", flush=True)
        g.write_text(json.dumps(out, ensure_ascii=False))


# ---------------------------------------------------------------- muzica
CM, CE, GL, HP, ST, CO, PZ, FG, MR, TU, BR = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11
PROG = {CM: 10, CE: 8, GL: 9, HP: 46, ST: 48, CO: 52, PZ: 45, FG: 70, MR: 12, TU: 58, BR: 61}
TEMA = ("C5", "C5", "G5", "G5", "A5", "A5", "G5", None, "F5", "F5", "E5", "E5", "D5", "D5", "C5", None)
AC = (("C3", "E4", "G4", "C5"), ("F3", "A4", "C5", "F4"), ("F3", "A4", "C5", "F4"), ("G3", "B4", "D5", "F4"))  # câte un acord pe oiță
ARC = 6.4  # secunda din film în care începe să slăbească arcul cutiei muzicale


def music(path: Path):
    """120 BPM, pozițiile sunt în cadre (12 = o bătaie). Prima parte (până adoarme Blup) trece prin „banda” care încetinește."""
    E1, E2 = [], []

    def add(E, f, ch, x, v, d, up=0): E.append((max(0, f / 12), ch, (n(x) if isinstance(x, str) else int(x)) + up, int(min(127, max(1, v))), d))

    def drum(E, f, k, v, d=.2): E.append((max(0, f / 12), 9, k, int(min(127, max(1, v))), d))
    # partea întâi: leagănul. O măsură pe oiță, din ce în ce mai puține instrumente
    for x in ("G3", "D4", "G4", "B4"): add(E1, 0, ST, x, 46, 1.0)
    for i, x in enumerate(("G4", "B4", "D5", "G5", "B5", "D6")): add(E1, 2 * i, HP, x, 44 + 5 * i, .5)
    for i, x in enumerate(TEMA):
        f = 12 + 12 * i
        if x is None: continue
        add(E1, f, CM, x, 100 - 2 * i, 1.0); add(E1, f, CE, x, 66 - 2 * i, .8)
        if i < 8: add(E1, f, GL, x, 34, .5, 12)
    for i, (b, *a) in enumerate(AC):
        f = F.LA[i]; g = (1, .92, .74, .52)[i]; add(E1, f, HP, b, 78 * g, 3.4); [add(E1, f, ST, x, 48 * g, 3.8) for x in (b, *a)]; [add(E1, f, CO, x, 40 * g, 3.8) for x in a[:2]]; add(E1, f, PZ, b, 70 * g, .3)
        for j, k in enumerate((1, 2, 0, 1, 2, 0, 1)): add(E1, f + 6 + 6 * j, HP, a[k], (46 - 2 * j) * g, .7)
        if i < 2: [drum(E1, f + d, 70, (20, 14)[d % 24 > 0], .1) for d in range(12, 48, 12)]
    for x in ("C3", "G3", "E4"): add(E1, 180, ST, x, 26, 1.6)
    # liniște: doar două întrebări ciupite, cât se uită cel mic la noi
    for f, x, v in ((222, "E5", 58), (228, "G5", 66)): add(E2, f, PZ, x, v, .3); add(E2, f, CM, x, v - 14, .5)
    # „Cinci!”: cifra apare pe lună
    for j, x in enumerate(("G5", "B5", "D6", "G6")): add(E2, F.CINCI + 1 + 1.5 * j, GL, x, 70 + 5 * j, .6); add(E2, F.CINCI + 1 + 1.5 * j, HP, x, 60, .6)
    for x in ("G3", "D4", "B4"): add(E2, F.CINCI + 1, ST, x, 44, 1.3)
    # oițele adorm una câte una: scara coboară
    for i, x in enumerate(("G5", "F5", "E5", "D5", "C5")): add(E2, 260 + 6 * i, CM, x, 74 - 5 * i, .9); add(E2, 260 + 6 * i, MR, x, 40 - 3 * i, .3, -12)
    # cel mic pune ceva la cale: vârfuri de degete, tot mai dese
    for f, x, v in ((294, "C4", 60), (300, "B3", 60), (306, "C4", 66), (312, "C#4", 70), (315, "D4", 74), (318, "D#4", 80), (321, "E4", 88)): add(E2, f, PZ, x, v, .22); add(E2, f, FG, x, v - 14, .22, -12)
    for i in range(14): drum(E2, 310 + i, 38, 8 + 4 * i, .08)
    # tresar toți; cântecul se întoarce de două ori mai repede, cu toată banda
    T = F.TRES; drum(E2, T, 49, 92, 1.4); drum(E2, T, 36, 116); [add(E2, T, BR, x, 92, .35) for x in ("C4", "E4", "G4", "C5")]; add(E2, T, TU, "C2", 108, .4)
    for i, x in enumerate(("C5", "C5", "G5", "G5", "A5", "A5", "G5")):
        f = 336 + 6 * i; add(E2, f, MR, x, 92, .3); add(E2, f, GL, x, 76, .3, 12); add(E2, f, PZ, x, 84, .25)
        if i % 2 == 0: add(E2, f, TU, ("C2", "G2", "F2", "G2")[i // 2], 96, .25); drum(E2, f, 36, 84)
        else: [add(E2, f, PZ, y, 62, .2) for y in ("E4", "G4")]; drum(E2, f, 39, 54)
    for i, x in enumerate(("G4", "A4", "B4", "D5", "G5")): add(E2, 372 + 2.4 * i, HP, x, 50 + 5 * i, .5)
    a, b = path.with_name(path.stem + "_a.wav"), path.with_name(path.stem + "_b.wav"); render(E1, a, PROG, bpm=120, gain=.62, tail=1.5); render(E2, b, PROG, bpm=120, gain=.62, tail=.6); L = int(S.SR * N / FPS); y = np.zeros((L, 2)); x = R.citeste(a); x = np.concatenate([x, np.zeros((int(4 * S.SR), 2))])
    x = R.banda(x, (0, 1), (ARC, 1), (ARC + .8, .93), (ARC + 1.7, .74), (ARC + 2.3, .45), (ARC + 2.6, .25)); t = np.arange(len(x)) / S.SR; x *= np.interp(t, (0, ARC + 1.5, ARC + 2.5), (1, .85, 0))[:, None]; y[:min(L, len(x))] += x[:L]; z = R.citeste(b)[:L]; y[:len(z)] += z; S.save(path, y)


# ---------------------------------------------------------------- sunetele
def beee(ton=1.0, dur=.46, moale=False) -> np.ndarray:
    """Behăitul unei oițe mici: „Beee” cu glasul lui Blup, tremurat ca la miei. Același în ambele limbi."""
    x = S.load(K.PUB / "kids" / "v" / "ro" / "s_sheep.mp3")[int(.05 * S.SR):int(.72 * S.SR)]; x = glas(x, ton * 1.12, .67 / dur); t = np.arange(len(x)) / S.SR; k = np.clip((t - .07) / .05, 0, 1); f = 9.5 + 1.5 * t / dur; w = np.sin(2 * np.pi * np.cumsum(f) / S.SR); v = 1 + .045 * k * w; p = np.clip(np.cumsum(v) - v[0], 0, len(x) - 2); x = np.interp(p, np.arange(len(x)), x) * (1 - .34 * k * (1 + w)) * np.clip((t[-1] - t) / .09, 0, 1)
    if moale: x = R.trece_banda(x, 260, 2400)
    return x / np.abs(x).max() * .8


def puf(seed=1) -> np.ndarray:
    """Lâna care se turtește pe pilotă."""
    r = np.random.default_rng(seed); m = int(.22 * S.SR); t = np.arange(m) / S.SR; return R.trece_banda(r.standard_normal(m), 260, 2300) * np.exp(-t / .055) * np.minimum(1, t / .006) * .9


def mix(tracks: dict, lang: str, npz: Path, mu: Path, out: Path):
    L = int(S.SR * N / FPS); Mz = np.zeros((L, 2)); X = np.zeros((L, 2)); V = np.zeros((L, 2)); P = K.PUB; t = np.arange(L) / S.SR * FPS

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(max(0, frame) / FPS * S.SR); x = np.asarray(x) * g; m = min(len(x), L - k)
        if m <= 0: return
        x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); dst[k:k + m] += x[:m]
    pan = lambda x: float(np.clip(.5 + x / 6.0, .16, .84))  # noqa: E731
    fx = {k: S.load(P / p) for k, p in {"pop": "sfx/pop.wav", "sparkle": "sfx/sparkle.wav"}.items()}
    put(Mz, R.citeste(mu), 0); viu = (t < 150) | (t > F.TRES); Mz *= 10 ** (-18.0 / 20) / (np.sqrt((Mz[viu] ** 2).mean()) + 1e-9)
    # noaptea: greieri toată bucla, mai tare când tace muzica; o bufniță departe nu, ca să nu sperie pe nimeni
    put(X, greieri(L) * np.interp(t, (0, 150, 190, F.TRES - 1, F.TRES, 372, 384), (.35, .5, 1, 1, .1, .2, .35)), 0, .020)
    SUS = (1.0, 1.12, 1.26, 1.335, 1.5)  # behăitul urcă pe gamă, câte o treaptă de oiță
    for i, e in enumerate(F.LA):
        m, s0 = F.OITE[i], e - F.SALT; p = pan(m["H"][0]); tare = (1, 1, .85, .8, .55)[i]
        if s0 < 0: s0 += N
        put(X, S.boing(150 + 12 * i, .34, 1.1), s0 - 1, .16 * tare, .78); put(X, S.swish(.62, 260, 2500, 20 + i), s0, .20 * tare, .66); put(X, S.whistle(520 + 40 * i, 1080 + 60 * i, .34, 5, .8), s0 + 2, .050 * tare, .62)
        if i: put(X, beee(SUS[i]), e - 17, .30 * tare, .5)
        if i == 2: put(X, S.swish(.5, 500, 3600, 41), e - 26, .16)
        put(X, S.whistle(1100 + 50 * i, 430, .34, 0, 1.3), e - 9, .055 * tare); put(X, S.thump(.42), e, .56 * (tare + .1), p); put(X, puf(i), e, .34, p); put(X, S.boing(118 + 9 * i, .36, .9), e + 1, .17 * tare, p); put(X, C.scartiit(300, 480, .09, i), e + 2, .032)
        if i < 4: put(X, S.bloop(360 + 60 * i, 1200 + 120 * i, .12), e + 1, .26 * tare); put(X, fx["pop"], e + .6, .26 * tare)
    put(X, beee(SUS[0], .52), .5, .52, .42)  # primul sunet al filmului: „Beee!”
    # căscatul, care se ia
    put(X, R.cascat(1.05), 83, .62, .56); [put(X, glas(R.cascat(.8), 1.55 + .12 * j), f, .10, q) for j, (f, q) in enumerate(((104, .5), (112, .28), (123, .72)))]
    put(X, R.sforait(.30, 9), 132, .22, .56); put(X, S.bloop(240, 620, .10), 138.5, .22, .56); put(X, haa(.16, .9, 1.3), 139, .10, .56)  # îi cade capul, tresare
    # doarme: trage aer pe nas, suflă ușor
    put(X, S.whistle(700, 190, .42, 0, 1.1), F.DORM - 2, .060, .56); put(X, puf(30), F.DORM + 5, .30, .56)
    for j in range(6):
        f = F.DORM + F.RESP * (j + .5)
        if f + 13 < F.TRES: put(X, R.sforait(.54, 3 + j), f, .30 if j < 3 else .36, .56)
        if f + 16 + 11 < F.TRES: put(X, S.whistle(980, 640, .44, 3, .9), f + 15, .030, .56)
    for f in (191, 200): put(X, C.scartiit(520, 860, .10, f), f, .12, .34); put(X, S.bloop(330, 640, .09), f, .26, .34)  # îl împinge: „hei!”
    put(X, S.bloop(700, 1300, .08), 221, .16, .34); put(X, S.bloop(760, 1500, .08), 233, .16, .34)  # clipește spre noi
    put(X, fx["pop"], F.CINCI + 1.4, .40); put(X, fx["sparkle"], F.CINCI + 2, .20)
    for i in range(5): put(X, glas(beee(SUS[4 - i] * .84, .62, True), 1.0), 259 + 6 * i, .13, pan(F.OITE[i]["H"][0])); put(X, puf(50 + i), 264 + 6 * i, .16, pan(F.OITE[i]["H"][0]))
    put(X, S.bloop(500, 1500, .13), 309, .26, .42)  # îi vine ideea
    # tresar, zboară toate înapoi peste pat
    T = F.TRES; put(X, S.boing(120, .5, 1.7), T, .34); put(X, haa(.22, .9, 1.5), T + .5, .30, .56); put(X, S.swish(.35, 400, 5200, 60), T, .26); [put(X, beee(1.15 * k, .34), T + 2 + d, .22, q) for k, d, q in ((1.0, 0, .25), (1.26, 1.5, .5), (1.5, 3, .75))]
    for i in range(5):
        f0 = F.PLEC[i]; p = pan(F.OITE[i]["H"][0]); put(X, S.boing(170 + 22 * i, .28, 1.2), f0, .17, p); put(X, S.swish(.6, 350, 4200, 70 + i), f0, .20, p); put(X, S.whistle(480 + 60 * i, 1500 + 90 * i, .40, 6, .8), f0 + 1, .055, p); put(X, poc(150 + 10 * i, .14, i), f0 + 28, .20, .84)
    put(X, S.thump(.35), 345, .26, .56)

    # vocea: Blup numără, cel mic termină
    def zi(k, f, g=1.0, q=.5):
        x = tunde(S.load(P / tracks[k]["audio"]), .02); x = x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9); a, b = int(.005 * S.SR), int(.03 * S.SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(V, x, f + 1.2, g, q)
    for k, f in SAY.items(): zi(k, f, {"1": 1.0, "2": .92, "3": .86, "4": .74, "5": .92, "iar": 1.12}[k], .44 if k in ("5", "iar") else .54)
    Vm = V.mean(1); act = np.abs(Vm) > .15 * np.abs(Vm).max(); V *= 10 ** (-13.8 / 20) / (np.sqrt((Vm[act] ** 2).mean()) + 1e-9)
    e = np.convolve((np.abs(V).max(1) > .015).astype(float), np.ones(int(.12 * S.SR)) / int(.12 * S.SR), "same"); e = np.convolve(np.clip(e * 3, 0, 1), np.ones(int(.08 * S.SR)) / int(.08 * S.SR), "same")[:, None] * .66
    Mz *= 1 - e; X *= 1 - e; S.save(out, limita(Mz + X + V)); return {"muzica": Mz.mean(1), "efecte": X.mean(1), "voce": V.mean(1)}


def clear(parts: dict, tracks: dict) -> dict: return B.clear(parts, tracks, SAY)


# ---------------------------------------------------------------- ce se vede scris
def overlay(im: Image.Image, f: int, lang: str) -> Image.Image: return im  # cifra e pe lună, în 3D; titlul și vorbele vin din kids_carlige.py


if __name__ == "__main__":
    if sys.argv[1] == "voci": voci(tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("ro", "en"), tuple(sys.argv[3].split(",")) if len(sys.argv) > 3 else ())
    else: lg = sys.argv[2] if len(sys.argv) > 2 else "ro"; tr = json.loads((K.PUB / "kids" / "v" / lg / "oite.json").read_text()); o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True); music(o / f"muzica_{lg}.wav"); print(lg, clear(mix(tr, lg, Path("-"), o / f"muzica_{lg}.wav", o / f"mix_{lg}.wav"), tr))
