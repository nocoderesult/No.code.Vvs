"""Sunetul clipului „Toboganul culorilor”: muzică proprie pe tactul imaginii (120 BPM, FluidSynth), bilele din piscină
sintetizate după fizica lor adevărată, efecte și vocea lui Blup. Totul original, fără licențe de plătit.

  python -m studio.kids_film_sound muzica.wav                       # doar muzica
  (mixul întreg: studio/kids_film_make.py)"""
from __future__ import annotations

import json
import sys
import wave
from pathlib import Path

import numpy as np

from .kids_music import n, render

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "remotion" / "public"
SR, FPS, FRAMES = 44100, 24, 468
B = 12  # cadre pe bătaie


def load(p: Path) -> np.ndarray:
    """Orice fișier audio → mono 44,1 kHz (float)."""
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def save(p: Path, x: np.ndarray):
    x = np.clip(x, -1, 1); x = np.stack([x, x], 1) if x.ndim == 1 else x
    with wave.open(str(p), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())


# ---------------------------------------------------------------- muzica
def music(path: Path):
    """Trei bătăi de numărătoare, apoi rundele de câte 2 măsuri: alunecarea (coboară, apoi pe vârfuri) și ieșirea din bile
    (toată formația, câte o treaptă mai sus la fiecare culoare). La curcubeu: alămuri și clopoței; finalul se leagă de început."""
    E = []
    GL, GT, TU, PZ, XY, BR, CL, ST = 0, 1, 2, 3, 4, 5, 6, 7
    add = lambda t, ch, note, vel, d: E.append((max(0, t), ch, note, vel, d))
    drum = lambda t, k, v, d=.2: E.append((max(0, t), 9, k, v, d))
    # numărătoarea: urcă pe treptele acordului de dominantă
    for i, ch in enumerate((("G4", "B4", "D5"), ("A4", "C5", "E5"), ("B4", "D5", "G5"))):
        for q in ch: add(i, PZ, n(q), 104, .5); add(i, XY, n(q) + 12, 74, .3)
        drum(i, 76, 116); drum(i, 39, 80); drum(i + .5, 77, 60); add(i, TU, n("G2"), 92, .4)
    for q, v in ((2.5, 60), (2.75, 74), (3.0, 88), (3.17, 96)): drum(q, 38, v)
    M = {"C": ("C4", "E4", "G4"), "F": ("C4", "F4", "A4"), "G": ("B3", "D4", "G4"), "Am": ("C4", "E4", "A4")}
    # melodia „pop”: 4 bătăi vesele, ușor de fredonat
    MEL = [("G4", 0, .5), ("E4", .5, .5), ("G4", 1, .5), ("C5", 1.5, 1.0), ("B4", 2.5, .5), ("C5", 3, .9)]
    MEL2 = [("C5", 0, .5), ("E5", .5, .5), ("D5", 1, .5), ("C5", 1.5, .5), ("A4", 2, .5), ("B4", 2.5, .5), ("C5", 3, .9)]

    def band(t0, up, mel, big=False):
        """Măsura de bucurie: tobe, tubă, chitară pe contratimp, melodie."""
        drum(t0, 49, 104, 1.2); drum(t0, 36, 118)
        for q in range(4):
            c = M["C"] if q < 2 else (M["F"] if q == 2 else M["G"]); b = t0 + q
            for j, x in enumerate(c): add(b + .5 + j * .015, GT, n(x) + 12 + up, 78, .35); add(b + .5, PZ, n(x) + up, 56, .3)
            add(b, TU, {0: n("C2"), 1: n("G2"), 2: n("F2"), 3: n("G2")}[q] + up, 108, .6)
            drum(b, 36 if q % 2 == 0 else 39, 104 if q % 2 == 0 else 96); drum(b, 42, 58); drum(b + .5, 42, 44); drum(b + .25, 70, 40); drum(b + .5, 54, 58); drum(b + .75, 70, 36)
        for x, s, d in mel:
            add(t0 + s, GL, n(x) + 12 + up, 112, d); add(t0 + s, XY, n(x) + 12 + up, 84, d * .6); add(t0 + s, CL, n(x) + up, 70, d * .85)
            if big: add(t0 + s, BR, n(x) + up, 74, d * .8); add(t0 + s, BR, n(x) + up - 12, 66, d * .8)

    def slide(t0, up, dive):
        """Alunecarea: fuge în jos pe xilofon, apoi 2 bătăi pe vârfuri până la ieșire."""
        run = ["C6", "B5", "A5", "G5", "F5", "E5", "D5", "C5", "B4", "A4", "G4", "F4"]; L = dive - t0
        for i, x in enumerate(run): add(t0 + L * i / len(run), XY, n(x) + up, 88 - 2 * i, .2); add(t0 + L * i / len(run), PZ, n(x) - 12 + up, 62, .2)
        for q in np.arange(0, L - .1, .5): drum(t0 + q, 70, 62); drum(t0 + q, 36, 86)
        drum(dive, 55, 112, .8); drum(dive, 47, 100); add(dive, TU, n("G1") + up, 112, .5)
        # pe vârfuri: două câte două, tot mai tare
        t = np.ceil(dive * 2) / 2 + .5; k = 0
        while t < t0 + 4 - .01:
            add(t, PZ, n(["G3", "B3", "D4", "F4", "G4", "B4"][min(k, 5)]) + up, 74 + 5 * k, .2); add(t, CL, n(["G3", "B3", "D4", "F4", "G4", "B4"][min(k, 5)]) + up, 44 + 6 * k, .22); drum(t, 77 if k % 2 else 76, 54 + 6 * k); k += 1; t += .5

    slide(3.33, 0, 4.9); band(7, 0, MEL); slide(11, 2, 12.6); band(15, 2, MEL2); slide(19, 4, 20.6); band(23, 4, MEL)
    # săritura: ruladă care crește, tăcere scurtă în aer, prăbușire
    for i in range(9): drum(27 + i * .25, 38, 40 + i * 6, .1)
    for i, x in enumerate(["G4", "A4", "B4", "C5", "D5", "E5", "F#5", "G5"]): add(27.4 + i * .14, XY, n(x) + 5, 80 + 3 * i, .2); add(27.4 + i * .14, ST, n(x) - 7, 60 + 5 * i, .3)
    drum(29.05, 49, 122, 1.6); drum(29.05, 36, 124); drum(29.05, 47, 116); add(29.05, TU, n("G1") + 5, 118, .8)
    for i, t in enumerate((29.75, 30.0, 30.25, 30.5, 30.75)): add(t, PZ, n("G3") + 5 + 2 * i, 70 + 7 * i, .2); drum(t, 38, 46 + 11 * i, .1)
    # curcubeul: tot, cu alămuri și un arpegiu care urcă
    band(31, 5, MEL2, True)
    for i, x in enumerate(["C5", "E5", "G5", "C6", "E6", "G6", "C7"]): add(31 + i * .11, GL, n(x) + 5, 96, .5)
    for x in M["C"]: add(31, ST, n(x) + 5, 78, 2.0); add(31, ST, n(x) + 17, 62, 2.0)
    for x in M["F"]: add(33, ST, n(x) + 5, 76, 1.0)
    for x in M["G"]: add(34, ST, n(x) + 5, 78, 1.0)
    # se scutură: tril; „încă o dată”: cadența care cheamă începutul
    for i in range(9): add(35 + i * .125, XY, n("G5") + (2 if i % 2 else 0), 78 - 4 * i, .1); drum(35 + i * .125, 54, 58 - 3 * i, .1)
    for t, c in ((36.5, "F"), (37, "C"), (37.5, "F")):
        for j, x in enumerate(M[c]): add(t + j * .015, GT, n(x) + 12, 72, .35); add(t, PZ, n(x), 60, .3)
    for t, x in ((37, "C2"), (38, "G2")): add(t, TU, n(x), 104, .6); drum(t, 36, 100)
    for t, x in ((37, "E5"), (37.5, "F5"), (38, "G5"), (38.5, "D5")): add(t, GL, n(x) + 12, 104, .45); add(t, CL, n(x), 62, .4)
    for x in M["G"]: add(38, GT, n(x) + 12, 82, .7); add(38, PZ, n(x), 70, .5)
    drum(38, 39, 96); drum(38.5, 76, 90)
    render(E, path, {GL: 9, GT: 24, TU: 58, PZ: 45, XY: 13, BR: 61, CL: 71, ST: 48}, bpm=120, gain=.62, tail=.6)


# ---------------------------------------------------------------- bilele de plastic
def clack(rng, big: float) -> np.ndarray:
    """O bilă goală de plastic: un „toc” scurt, cu corp gol dedesubt."""
    m = int(SR * .09); t = np.arange(m) / SR; f = rng.uniform(620, 1250) * (1 - .25 * big); x = np.sin(2 * np.pi * f * t) * np.exp(-t / rng.uniform(.008, .016)) + .55 * np.sin(2 * np.pi * f * .46 * t) * np.exp(-t / .022) + .22 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t / .005)
    c = rng.standard_normal(m) * np.exp(-t / .0016) * .30; return x + c


def balls_sound(npz: Path, seed: int = 3) -> np.ndarray:
    """Zgomotul bilelor după ciocnirile din fizică: unde viteza unei bile se schimbă brusc, sună un „toc”."""
    Z = np.load(npz); P, V = Z["p"], Z["v"]; rng = np.random.default_rng(seed); out = np.zeros((int(SR * (FRAMES / FPS + 1)), 2)); g = 17.0
    for f in range(40, FRAMES - 1):
        if f + 1 in (132, 228, 324): continue
        dv = V[f + 1] - V[f]; dv[:, 2] += g / FPS; e = np.linalg.norm(dv, axis=1); hit = np.where(e > 1.6)[0]
        if len(hit) > 26: hit = rng.choice(hit, 26, replace=False)
        for i in hit:
            a = min(1.0, (e[i] - 1.2) / 9) ** 1.1 * rng.uniform(.5, 1.0); k = int((f + rng.uniform(0, 1)) / FPS * SR); x = clack(rng, a) * a; pan = float(np.clip(.5 + P[f, i, 0] / 6, .12, .88)); out[k:k + len(x), 0] += x * (1 - pan); out[k:k + len(x), 1] += x * pan
    return out * .20


# ---------------------------------------------------------------- efecte sintetizate
def whistle(f0: float, f1: float, dur: float, wob: float = 7.0, curve: float = 1.0) -> np.ndarray:
    """Fluier de tobogan: alunecă de la f0 la f1."""
    t = np.arange(int(SR * dur)) / SR; k = (t / dur) ** curve; f = f0 * (f1 / f0) ** k * (1 + .012 * np.sin(2 * np.pi * wob * t)); ph = 2 * np.pi * np.cumsum(f) / SR; env = np.minimum(1, t / .02) * np.minimum(1, (dur - t) / .05); return (np.sin(ph) + .16 * np.sin(2 * ph) + .05 * np.sin(3 * ph)) * env * .5


def boing(f: float = 170, dur: float = .42, depth: float = .9) -> np.ndarray:
    """Arc de jeleu: ton care vibrează tot mai repede și se stinge."""
    t = np.arange(int(SR * dur)) / SR; fr = f * (1 + depth * t / dur) * (1 + .22 * np.sin(2 * np.pi * (13 + 10 * t / dur) * t)); ph = 2 * np.pi * np.cumsum(fr) / SR; return (np.sin(ph) + .35 * np.sin(2 * ph) + .12 * np.sin(3 * ph)) * np.minimum(1, t / .004) * np.exp(-t / (dur * .38)) * .6


def bloop(f0: float = 260, f1: float = 900, dur: float = .16) -> np.ndarray:
    """„Plop!”: bula care iese la suprafață."""
    t = np.arange(int(SR * dur)) / SR; f = f0 * (f1 / f0) ** (t / dur) ** 1.6; ph = 2 * np.pi * np.cumsum(f) / SR; return np.sin(ph) * np.minimum(1, t / .004) * np.minimum(1, (dur - t) / .03) * np.exp(-t / .14) * .9


def thump(dur: float = .5) -> np.ndarray:
    """Căderea în bile: lovitură joasă, moale."""
    t = np.arange(int(SR * dur)) / SR; ph = 2 * np.pi * np.cumsum(120 * np.exp(-t / .07) + 42) / SR; return np.sin(ph) * np.exp(-t / .13) * .9


def swish(dur: float, lo: float, hi: float, seed: int = 1) -> np.ndarray:
    """Aer în mișcare: zgomot filtrat care urcă și coboară. Frecvențele se pot da în orice ordine."""
    from scipy.signal import butter, sosfilt
    lo, hi = sorted((lo, hi))
    rng = np.random.default_rng(seed); m = int(SR * dur); x = sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), rng.standard_normal(m)); t = np.linspace(0, 1, m); return x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * t) ** 1.5 * .6


if __name__ == "__main__":
    music(Path(sys.argv[1])); print(json.dumps({"muzica": sys.argv[1]}))
