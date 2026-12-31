"""Muzica, zgomotele și glasurile animalelor pentru „Cine face MUUU?” (studio/kids_cine_face.py). Se rulează doar aici, când se schimbă
ceva: pe GitHub ajung fișierele gata făcute, fiindcă momentele episodului sunt mereu aceleași.

- Muzica e scrisă pe imagine: fiecare țopăit are nota lui, la glasul din tufiș muzica aproape tace, cele trei bătăi ale ceasului urcă
  (mi, sol, la), iar răspunsul cade pe „do”. Fiecare rundă e mai sus decât cea dinainte (Do, Re, Mi, apoi Fa pentru păcăleală), iar
  finalul se oprește pe acordul care cere „do”-ul din primul cadru, ca reluarea să nu se simtă.
- Glasurile: până acum toate animalele vorbeau cu vocea lui Blup. Acum fiecare are glasul lui: vaca muge gros, câinele latră, rața vorbește pe nas,
  leul răcnește, pisica și găina sunt subțiri. Cuvântul rămâne același și se înțelege (verificat cu Whisper).

  python -m studio.kids_cine_face_muzica pat      # remotion/public/kids/music/cine_face.mp3
  python -m studio.kids_cine_face_muzica glasuri  # remotion/public/kids/v/{ro,en}/an_*.mp3 și animale.json"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from . import kids_ceas
from . import kids_cine_face as C
from . import kids_film_cadou as H
from . import kids_film_revelion as R
from . import kids_film_sound as S
from .kids_film_contrarii import glas, tunde
from .kids_film_stranut import limita
from .kids_film_sunete import _val, latrat, muu
from .kids_film_turn import vant
from .kids_music import n, render

PUB, BAT, FPS = C.PUB, C.BAT, C.FPS
TREAPTA = (0, 2, 4, 5)  # cu câte semitonuri urcă fiecare rundă față de Do
OPT = BAT / 2  # o optime: ritmul țopăielilor

MR, XY, GL, PZ, BS, GT, CL, FG, TU, TR, WH, HP = 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12
PROG = {MR: 12, XY: 13, GL: 9, PZ: 45, BS: 32, GT: 24, CL: 71, FG: 70, TU: 58, TR: 44, WH: 78, HP: 46}


def muzica(path: Path):
    """Pozițiile sunt în cadre (15 = o bătaie)."""
    E = []; rs = C.runde()

    def add(f, ch, x, v, d, u=0): E.append((max(0, f / BAT), ch, (n(x) if isinstance(x, str) else int(x)) + u, int(min(127, max(1, v))), d))

    def drum(f, k, v, d=.2): E.append((max(0, f / BAT), 9, k, int(min(127, max(1, v))), d))

    def acord(f, ch, note, v, d, u=0):
        for x in note: add(f, ch, x, v, d, u)

    def asculta(rv, u, tainic):
        """Glasul din tufiș, apoi cele trei bătăi: coardele tremură încet, pizzicato urcă odată cu ceasul."""
        for x, v in (("G3", 34), ("B3", 30), ("F4", 30)): add(rv - 3 * BAT - 6, TR, x, v, 3.35, u)
        if tainic: add(rv - 3 * BAT - 6, TR, "Ab4", 30, 3.35, u)  # ceva nu se potrivește
        for i, (jos, sus) in enumerate((("G3", "E4"), ("G3", "G4"), ("G3", "A4"))):
            f = rv - (3 - i) * BAT; add(f, PZ, sus, 60 + 9 * i, .3, u); add(f, PZ, jos, 46 + 6 * i, .3, u); add(f, BS, "G2", 58 + 8 * i, .4, u); add(f + OPT, PZ, ("D4", "F4", "B4")[i], 40 + 10 * i, .25, u)
            if tainic: add(f, FG, ("G2", "F#2", "F2")[i], 66, .55, u)
        for i in range(4): add(rv - OPT + i * OPT / 4, HP, ("G4", "B4", "D5", "F5")[i], 44 + 8 * i, .3, u)  # se ridică spre răspuns

    def raspuns(rv, u, ultimul):
        """Răspunsul cade pe „do”, apoi o bucată veselă de patru bătăi, rară, ca numele animalului să se audă deasupra."""
        acord(rv, PZ, ("C4", "E4", "G4", "C5"), 84, .5, u); add(rv, BS, "C2", 92, .7, u); add(rv, TU, "C2", 62, .45, u); acord(rv, GT, ("C4", "E4", "G4"), 62, .6, u); drum(rv, 36, 84); drum(rv, 39, 58); drum(rv, 81, 46, .6)
        for i, x in enumerate(("C6", "E6", "G6", "C7")): add(rv + 2 * i, GL, x, 58 - 6 * i, .5, u)
        for b, ac, bas in ((1, ("C4", "E4", "G4"), "G2"), (2, ("C4", "F4", "A4"), "F2"), (3, ("B3", "F4", "G4"), "G2")):
            f = rv + b * BAT; add(f, BS, bas, 72, .4, u); acord(f + OPT, GT, ac, 50, .25, u); drum(f, 37 if b % 2 else 36, 48 if b % 2 else 62); drum(f + OPT, 70, 40)
        acord(rv + OPT, GT, ("C4", "E4", "G4"), 46, .25, u); drum(rv + OPT, 70, 40)
        if not ultimul:
            for b, x, v in ((2.5, "E5", 52), (3, "G5", 58), (3.5, "D5", 50)): add(rv + b * BAT, XY, x, v, .3, u)

    def mers(f0, u, spre=None, capra=False):
        """Cinci note în sus, una la fiecare atingere a pământului. La „capra” Blup e în aer la primele două, deci ele sună ușor și fără bas."""
        for i, x in enumerate(spre or ("G4", "A4", "B4", "C5", "D5")):
            f = f0 + (i + 1) * OPT; aer = capra and i < 2; add(f, MR, x, 58 if aer else 66 + 3 * i, .3, u)
            if aer: continue
            add(f, PZ, n(x) - 12, 52, .25, u); drum(f, 70, 34)
            if i % 2 == 0: add(f, BS, ("G2", "D2", "G2")[i // 2], 66, .35, u)
        add(f0, BS, "G2", 60, .35, u)

    for k, (r, u) in enumerate(zip(rs, TREAPTA)):
        mic = k == len(rs) - 1
        if k: mers(r["s"], u, capra=True)
        asculta(r["rv"], u, mic); raspuns(r["rv"], u, mic)
    # păcăleala: după „Eu!” râd toți, iar xilofonul râde cu ei; tuba face „um-pa”
    f = rs[-1]["rv"] + 3 * BAT; u = TREAPTA[-1]
    for i, x in enumerate(("G5", "G5", "G5", "E5", "A5", "A5")): add(f + i * OPT, XY, x, 74 if i % 3 == 0 else 60, .22, u); add(f + i * OPT, GL, n(x) + 12, 34, .3, u)
    for i, x in enumerate(("C2", "G2", "C2")): add(f + i * BAT, TU, x, 70, .35, u); acord(f + i * BAT + OPT, GT, ("C4", "E4", "G4") if i != 1 else ("B3", "F4", "G4"), 54, .22, u); drum(f + i * BAT, 36, 58); drum(f + i * BAT + OPT, 39, 40)
    # finalul: merg spre ultimul tufiș, sar pe rând înapoi (patru note în jos), apoi totul stă pe acordul care cere „do”
    e = C.SFARSIT; mers(e, 0, ("C5", "D5", "E5", "F5", "G5"))
    for i, x in enumerate(("E5", "D5", "B4", "G4")): add(e + C.INAPOI + i * OPT, MR, x, 74 - 4 * i, .3); add(e + C.INAPOI + i * OPT, PZ, n(x) - 12, 60 - 3 * i, .25); add(e + C.INAPOI + i * OPT, FG, n(x) - 24, 44, .3)
    for x, v in (("G3", 32), ("B3", 28), ("F4", 28)): add(e + C.INAPOI + 3 * OPT, TR, x, v, (C.TOTAL - e - C.INAPOI - 3 * OPT) / BAT)
    render(E, path, PROG, bpm=120, gain=.7, tail=.3)


def fluier(dur: float) -> np.ndarray:
    """Fluierul din desenele animate: urcă o octavă cât se ridică Blup și coboară pe nota pe care aterizează (sol, sol de sus, si)."""
    u = np.arange(int(S.SR * dur)) / (S.SR * dur); h = np.sin(np.pi * u); jos = np.where(u < .5, 392.0, 493.9); f = jos * (784.0 / jos) ** h * (1 + .010 * np.sin(2 * np.pi * 6.5 * u * dur)); ph = 2 * np.pi * np.cumsum(f) / S.SR
    return (np.sin(ph) + .16 * np.sin(2 * ph) + .05 * np.sin(3 * ph)) * np.minimum(1, u / .05) * np.minimum(1, (1 - u) / .08) * (.55 + .45 * h)


def pat() -> Path:
    """Muzica, zgomotele, ceasul și râsul, într-un singur fișier, aliniat pe primul cadru."""
    L = round(C.TOTAL / FPS * S.SR); X = np.zeros((L, 2)); M = np.zeros((L, 2)); rs = C.runde(); rng = np.random.default_rng(5)

    def put(dst, x, frame, g=1.0, pan=.5):
        k = int(round((frame % C.TOTAL) / FPS * S.SR)); x = np.asarray(x) * g; x = x if x.ndim == 2 else np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1)
        while len(x): m = min(len(x), L - k); dst[k:k + m] += x[:m]; x = x[m:]; k = 0

    with tempfile.TemporaryDirectory() as d:
        w = Path(d) / "muzica.wav"; muzica(w); m = R.citeste(w)
    act = np.convolve(np.abs(m).max(1), np.ones(4410) / 4410, "same") > .02; put(M, m, 0, 10 ** (-21.5 / 20) / (np.sqrt((m[act] ** 2).mean()) + 1e-9))

    def mers(f0, capra=False):
        if capra:  # sare peste prietenul abia găsit: arcul, fluieratul care urcă și coboară cu el, și căderea, exact pe optimea a treia
            put(X, S.boing(215, .30, 1.1), f0, .095, .36); put(X, fluier(3 * OPT / C.FPS), f0, .085, .44); put(X, vant(.62, 1.0, 9), f0 + 2, .060, .46); put(X, S.thump(.20), f0 + 3 * OPT, .20, .50); put(X, S.boing(300, .16, .8), f0 + 3 * OPT, .045, .50)
        for i in range(3 if capra else 0, 5): put(X, S.boing(250 + 14 * i, .15, .9), f0 + i * OPT, .050, .42); put(X, S.thump(.13), f0 + (i + 1) * OPT, .13, .42); put(X, S.boing(420 + 30 * (i % 3), .10, .8), f0 + (i + .55) * OPT, .018, .32)

    put(X, S.boing(240, .20, .8), 2, .045, .40); put(X, S.thump(.13), 13, .11, .40)  # Blup tresare la primul glas și cade la loc
    for k, r in enumerate(rs):
        mic = k == len(rs) - 1; ton = 2 ** (TREAPTA[k] / 12)
        if k: mers(r["s"], capra=True)
        put(X, H.fosnet(.42, 10 + k, 1300, 7600, 45), r["snd"] - 2, .055, .60)  # tufișul se mișcă la glas
        for i in range(3):
            f = r["rv"] - (3 - i) * BAT; put(X, kids_ceas._toc((659.3, 784.0, 880.0)[i] * ton), f, .20); put(X, H.fosnet(.16, 30 + 5 * k + i, 1500, 7000, 50), f, .035 + .012 * i, (.50, .72, .62)[i])
            put(X, S.bloop(420 + 90 * i, 760 + 160 * i, .08), f - 1, .024, (.50, .72, .62)[i])  # capul care iese din tufiș, în stânga, în dreapta, la mijloc
        put(X, H.fosnet(.50, 50 + k, 1100, 8600, 85), r["rv"], .15, .60); put(X, S.boing(330 if mic else 205, .30, 1.0), r["rv"], .12, .58); put(X, S.bloop(300, 1200 if mic else 900, .14), r["rv"], .09, .58)
        put(X, S.boing(260, .22, .8), r["rv"] + 1, .045, .36); put(X, S.thump(.14), r["rv"] + 9, .13, .36)  # Blup tresare și sare înapoi
        put(X, S.thump(.12 if mic else .22), r["rv"] + 10, .16 if mic else .27, .58); put(X, S.boing(300 if mic else 170, .20, .5), r["rv"] + 10, .05, .58)
    # râd: cel mic și Blup
    hi = tunde(S.load(PUB / "kids/v/ro/f_hihi.mp3"), .03); f = rs[-1]["rv"] + 3 * BAT + 2
    put(X, _val(glas(hi, 1.30, 1.05)), f, .085, .62); put(X, _val(glas(hi, .98, 1.0)), f + 9, .062, .38)
    # finalul: țopăielile și cele patru sărituri în tufiș
    e = C.SFARSIT; mers(e)
    for i in range(4):
        f = e + C.INAPOI + i * OPT; put(X, S.boing(330 - 38 * i, .20, 1.0), f - 10, .07, .50); put(X, H.fosnet(.26, 70 + i, 1200, 8000, 70), f - 1, .10, .60); put(X, S.thump(.12), f, .10, .60)
    put(X, H.fosnet(.7, 90, 1300, 7000, 26), e + C.INAPOI + 4 * OPT, .03, .60); X += rng.standard_normal(X.shape) * 1e-6
    x = limita(M + X, .80); out = PUB / C.MUZICA; out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(S.SR), "-ac", "2", "-i", "-", "-c:a", "libmp3lame", "-b:a", "256k", str(out)], input=x.astype(np.float32).tobytes(), check=True); return out


# ---------------------------------------------------------------- glasurile
def glasuri(langs=("ro", "en")):
    from . import voice
    ro = json.loads((PUB / "kids/v/ro/tracks.json").read_text())

    def ia(t, dela=0.0, pana=None): return tunde(S.load(PUB / t["audio"])[int(dela * S.SR):None if pana is None else int(pana * S.SR)], .03)

    def pe_nas(x): return .45 * x / np.abs(x).max() + .9 * np.tanh(3.2 * R.trece_banda(x / np.abs(x).max(), 750, 3300)) * .5

    def racnet(x, seed=4):
        """Răcnetul leului: vocea groasă, zgrunțuroasă."""
        t = np.arange(len(x)) / S.SR; r = np.random.default_rng(seed); z = np.interp(t, np.arange(0, t[-1] + .02, .016), r.uniform(.35, 1, int(t[-1] / .016) + 3)[:len(np.arange(0, t[-1] + .02, .016))]); return np.tanh(2.2 * x / np.abs(x).max()) * (.45 + .75 * z)

    for lang in langs:
        v = PUB / "kids" / "v" / lang; T = json.loads((v / "tracks.json").read_text()); U = json.loads((v / "usa.json").read_text()); o = {}
        g = lambda a: T[f"s_{a}"]  # noqa: E731
        w = g("dog")["words"]; ham = [ia(g("dog"), max(0, q["start"] - .02), q["end"] + .10) for q in w]
        def caine():
            y = np.zeros(int(.92 * S.SR))
            for i, h in enumerate(ham): x = _val(glas(h, .80, 1.05)) * .8; k = int((.0, .46)[i] * S.SR); x = x[:len(y) - k]; y[k:k + len(x)] += x; b = _val(latrat(3 + i, .92 + .05 * i)) * .45; b = b[:len(y) - k]; y[k:k + len(b)] += b
            return y
        mu = _val(muu(1.02, 112, 1)); z = _val(glas(ia(ro["s_cow"]), .42, .86))[:len(mu)]; mu[:len(z)] += .62 * z
        cot = g("chicken"); q = cot["words"][-1] if lang == "ro" else cot["words"][0]
        surse = {"cow": mu, "dog": caine(), "cat": glas(ia(g("cat")), 1.24, .92), "duck": pe_nas(glas(ia(g("duck")), 1.16, 1.28 if lang == "ro" else 1.0)), "pig": glas(ia(g("pig")), .92, 1.20 if lang == "ro" else 1.05),
                 "horse": glas(ia(g("horse")), 1.08, 1.30 if lang == "ro" else .95), "chicken": glas(ia(cot, max(0, q["start"] - .02)), 1.30, 1.0), "lion": racnet(glas(ia(g("lion")), .66, .74 if lang == "ro" else .92)), "elephant": glas(ia(g("elephant")), .84, 1.0),
                 "eu": glas(ia(U["eu"]), 1.26, 1.0)}
        for a, x in surse.items():
            x = np.asarray(x, np.float64); x = x / np.abs(x).max() * .86; k = int(.02 * S.SR); x[-k:] *= np.linspace(1, 0, k); f = v / f"an_{a}.mp3"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(S.SR), "-ac", "1", "-i", "-", "-c:a", "libmp3lame", "-b:a", "160k", str(f)], input=x.astype(np.float32).tobytes(), check=True)
            o[a] = {"audio": f"kids/v/{lang}/an_{a}.mp3", "duration": round(len(x) / S.SR, 3), "text": (C.GLAS[a][lang == "en"] if a in C.GLAS else C.EU[lang == "en"].rstrip("!")), "lang": lang, "amp": voice._amp(x)}
        (v / "animale.json").write_text(json.dumps(o, ensure_ascii=False)); print(lang, {a: t["duration"] for a, t in o.items()})


if __name__ == "__main__":
    ce = sys.argv[1] if len(sys.argv) > 1 else "pat"
    if ce == "glasuri": glasuri(tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else ("ro", "en"))
    else: print(pat())
