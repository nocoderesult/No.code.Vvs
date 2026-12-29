"""sunetul: melodia din 007 de la intrarea basului, efectele fiecărei scene la locul lor și un vâjâit la fiecare trecere a liniei"""
import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
AISTUDIO = str(pathlib.Path(__file__).resolve().parents[3])
import subprocess, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; S = ATELIER + "/"; A = S + "cei20/cumam/"; SC = [(255, 45), (60, 60), (120, 60), (180, 60), (240, 60), (540, 80)]; N = sum(l for _, l in SC) * SR // 30; db = lambda v: 10 ** (np.asarray(v, float) / 20); zar = np.random.default_rng(5)
def cit(f, de=0, dur=None): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{de:.5f}", "-i", f, *(["-t", f"{dur:.5f}"] if dur else []), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
fx7 = cit(S + "008/sunet/fx.wav"); fx = np.zeros((N, 2)); p = 0; c = int(.012 * SR)
for f0, l in SC:  # efectele fiecărei scene, cu capete de 12 ms ca să nu pocnească
    a, n = f0 * SR // 30, l * SR // 30; x = fx7[a:a + n].copy(); x[:c] *= np.linspace(0, 1, c)[:, None]; x[-c:] *= np.linspace(1, 0, c)[:, None]; fx[p:p + n] += x; p += n
def vaj(d, sus):
    """trecerea liniei: aer care urcă și se închide exact când linia ajunge"""
    n = int(d * SR); t = np.arange(n) / n; z = zar.normal(0, 1, (n, 2)); o = np.zeros((n, 2)); K = 24
    for k in range(K):
        f = 500 * 2 ** (k / K * 3.6); g = np.exp(-((np.log2(500 * 2 ** (3.4 * (t if sus else 1 - t))) - np.log2(f)) / .55) ** 2); o += sosfilt(butter(2, [f / 1.12, f * 1.12], "band", fs=SR, output="sos"), z, axis=0) * g[:, None]
    e = (t ** 2.2) * np.minimum(1, (1 - t) / .08); o *= e[:, None]; return o / np.abs(o).max()
def tic():
    t = np.arange(int(.07 * SR)) / SR; return ((np.sin(2 * np.pi * 2350 * t) * .6 + np.sin(2 * np.pi * 3610 * t) * .4) * np.exp(-t * 95) * np.minimum(1, t / .0006))[:, None].repeat(2, 1)
def pune(f, x, v, capat=False):
    i = int(f / 30 * SR) - (len(x) if capat else 0); i = max(0, i); x = x[:N - i] * db(v); fx[i:i + len(x)] += x
o = 0
for (a, b), l in (((None, 44), 45), ((15, 32), 60), ((15, 30), 60), ((21, 36), 60), ((15, 32), 60)):
    if a: pune(o + a, vaj(.30, True), -15, True); pune(o + a, tic(), -17)
    pune(o + b, vaj(.26, False), -15, True); o += l
mel = cit(S + "008/muzica/201.mp3", 29.995 + 10.0, N / SR + .1)[:N]; s = lambda f: f / 30; F = o  # F = cadrul la care începe finalul
def linie(P): t, v = zip(*P); return db(np.interp(np.arange(N) / SR, t, v))[:, None]
STOP = s(F + 45) + .21; M = mel * linie([(0, 6), (s(F) - .24, 6), (s(F) - .20, -70), (s(F) - .01, -70), (s(F), 6.5), (STOP - .05, 6.5), (STOP, -70), (99, -90)])
exec(open(AISTUDIO + "/clipuri/007-o-gatim/film/mixaj.py").read().split("def lufs(x):")[1].split("tinta = -14.0")[0].join(["from scipy.signal import resample_poly\nfrom scipy.ndimage import minimum_filter1d, uniform_filter1d\ndef lufs(x):", ""]))
fx *= linie([(0, 0), (N / SR - .02, 0), (N / SR, -40)]); x = M + fx * db(1.5); k = 0.0
for _ in range(4): y = limita(x * db(k)); L, P = lufs(y); k += -14.0 - L
y = limita(x * db(k)); L, P = lufs(y); y *= db(min(0, -1.05 - P)); print(f"tărie {L:.1f} LUFS, vârf {P:.1f} dBTP, {len(y) / SR:.2f} s")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", A + "sunet.wav"], input=y.astype(np.float32).tobytes(), check=True)
