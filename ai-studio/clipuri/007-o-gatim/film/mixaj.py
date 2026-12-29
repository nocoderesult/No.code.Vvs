"""Sunetul clipului. Cât timp imaginea e gri, sunetul e și el înfundat; când cade burgerul se deschide, iar la 10,0 s intră basul întreg.
    python3 mixaj.py MELODIE.mp3 FOLDER_SUNETE IESIRE.wav CADRE [DOAR_EFECTELE.wav]        (melodia și numerele sunetelor: SURSE.md)"""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt, sosfiltfilt

SR = 48000
CADRE = int(sys.argv[4]) if len(sys.argv) > 4 else 615
N = round(CADRE / 30 * SR)
zar = np.random.default_rng(7)
db = lambda v: 10 ** (np.asarray(v, float) / 20)
s = lambda f: f / 30  # secunda cadrului f


def citeste(f, de=0.0, dur=None):
    c = ["ffmpeg", "-v", "error", "-ss", f"{de:.4f}", "-i", str(f), *(["-t", f"{dur:.4f}"] if dur else []), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


def filtru(x, jos=None, sus=None, ordin=2, dus=False):
    w, tip = ([jos, sus], "band") if jos and sus else (jos, "high") if jos else (sus, "low")
    return (sosfiltfilt if dus else sosfilt)(butter(ordin, w, tip, fs=SR, output="sos"), x, axis=0)


def linie(P, n=N, pas=1 / SR):
    t, v = zip(*P); return db(np.interp(np.arange(n) * pas, t, v))[:, None]


varf = lambda x, v: x * (db(v) / (np.abs(x).max() + 1e-9))


def viteza(x, r):
    q = np.arange(0, len(x) - 1, r); return np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)


def capete(x, a=0.002, z=0.03):
    a, z = min(len(x) // 2, max(1, int(a * SR))), min(len(x) // 2, max(1, int(z * SR))); x = x.copy(); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-z:] *= np.linspace(1, 0, z)[:, None] ** 1.5; return x


fx = np.zeros((N + 6 * SR, 2))


def pune(t, x, pan=0.0):
    i = round(t * SR)
    if i < 0: x, i = x[-i:], 0
    if i >= len(fx): return
    g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 2**0.5; fx[i : i + len(x)] += x[: len(fx) - i] * g


SF = Path(sys.argv[2])


def ia(nume, de=0.0, dur=None, r=1.0, jos=None, sus=None, a=0.002, z=0.05):
    x = citeste(SF / f"{nume}.wav", de, dur)
    if r != 1: x = viteza(x, r)
    if jos or sus: x = filtru(x, jos, sus)
    return capete(x, a, z)


def atac(x):
    e = np.abs(x).max(1); return int(np.argmax(e > 0.45 * e.max()))


def lovit(t, x, v, pan=0.0):  # lovitura cade exact la t
    x = varf(x, v); pune(t - atac(x) / SR, x, pan)


def pat(nume, dur, de=0.3, cr=0.4, **k):
    """un sunet continuu, repetat fără să se audă îmbinarea"""
    x = filtru(citeste(SF / f"{nume}.wav", de, k.pop("lung", 20)), **k) if k else citeste(SF / f"{nume}.wav", de, 20); c = int(cr * SR); w = np.ones(len(x)); w[:c], w[-c:] = np.sin(np.linspace(0, np.pi / 2, c)), np.cos(np.linspace(0, np.pi / 2, c)); o = np.zeros((int(dur * SR) + len(x), 2))
    for i in range(0, int(dur * SR), len(x) - c): o[i : i + len(x)] += x * w[:, None]
    o = o[: len(fx)]; o /= np.sqrt((o[: 5 * SR] ** 2).mean()); q = np.zeros_like(fx); q[: len(o)] = o; return q


# ---- sunete făcute din cod
T = lambda d: np.arange(int(d * SR)) / SR


def lama(d=0.55, f0=2650):
    """lama: zgomot care urcă repede, apoi metalul care sună"""
    t = T(d); o = sum(a * np.sin(2 * np.pi * f0 * k * t * (1 + 0.0006 * i)) * np.exp(-t * (7 + 3.2 * i)) for i, (k, a) in enumerate(((1, 0.5), (1.527, 0.62), (2.143, 0.5), (2.918, 0.42), (3.61, 0.3), (4.27, 0.18)))); o *= np.minimum(1, t / 0.004)
    z = zar.normal(0, 1, (len(t), 2)); q = filtru(z, 2500, 11000) * (np.exp(-((t - 0.045) / 0.032) ** 2))[:, None]; return o[:, None] * 0.55 + q * 0.42


def jet(d):
    """ketchupul stors din sticlă: aer și lichid care bolborosește"""
    n = int(d * SR); z = zar.normal(0, 1, (n, 1)); t = np.arange(n) / SR; tr = np.interp(t, np.arange(0, d + 0.05, 0.028), zar.uniform(0.15, 1.0, len(np.arange(0, d + 0.05, 0.028)))) ** 1.6
    o = filtru(z, 260, 900) * 1.0 + filtru(z, 1100, 2600) * 0.55; f = 150 + 70 * np.sin(2 * np.pi * 5.5 * t) + 60 * tr; o = o + 0.55 * np.sin(2 * np.pi * np.cumsum(f) / SR)[:, None] * tr[:, None]; e = np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.06); return np.repeat(o * (tr * e)[:, None], 2, 1)


def picatura(f=780, d=0.16):
    t = T(d); return np.repeat((np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * (t / 0.05) ** 1.4 * (t < 0.05) + 1.5 * (t >= 0.05))) / SR) * np.exp(-t * 32) * np.minimum(1, t / 0.0015))[:, None], 2, 1)


def pleosc(d=0.22):
    t = T(d); z = zar.normal(0, 1, (len(t), 2)); return filtru(z, 180, 2400) * (np.exp(-t * 26) * np.minimum(1, t / 0.002))[:, None] + 0.8 * (np.sin(2 * np.pi * np.cumsum(70 + 150 * np.exp(-t * 34)) / SR) * np.exp(-t * 20))[:, None]


def bufnet(d=0.42, f0=48, f1=150, k=30):
    t = T(d); return np.repeat((np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.exp(-t * k)) / SR) * np.exp(-t * 8.5) * np.minimum(1, t / 0.0015))[:, None], 2, 1)


# ==== 0–4 s: tigaia
fx += pat("frige1", s(130), jos=700) * linie([(0, -27), (s(38), -29), (s(41), -19), (s(60), -22), (s(112), -29), (s(120), -60), (99, -120)], len(fx))
lovit(0.012, ia("ud3", 0, None, 0.85), -7); lovit(0.012, ia("im8", 0, None, 0.62), -8); lovit(0.012, bufnet(), -6)
lovit(s(42), ia("foc8", 0.55, 3.0, 1.12, z=1.2), -4); lovit(s(42), ia("foc1", 0, 2.4, 1.0, z=0.8), -6)
fx += pat("foc5", s(125), de=0.4, cr=0.9, lung=5.2, jos=70) * linie([(0, -90), (s(41), -90), (s(44), -22), (s(58), -19), (s(62), -17), (s(80), -22), (s(114), -25), (s(120), -70), (99, -120)], len(fx))
pune(s(60) - 0.40, varf(ia("foc13", 0.15, 0.55, 1.1, a=0.3, z=0.04), -10)); lovit(s(60), ia("im6", 0, None, 0.95), -5); lovit(s(60), ia("im13", 0, 1.0, 0.9, z=0.5), -3); lovit(s(60), ia("foc6", 0, None, 0.92), -7)
lovit(s(119), ia("wh10", 0.1, None, 1.3, jos=200), -15)
# ==== 4–6 s: cuțitul, pe fiecare bătaie; literele cad odată cu el
LOVITURI = (0.87, 4.66, 7.95, 5.64)  # secundele loviturilor curate din înregistrare
for i, (f, de, pan) in enumerate(((120, 0, -0.15), (135, 1, 0.1), (150, 2, -0.05), (165, 3, 0.1))):
    lovit(s(f), ia("croc5", LOVITURI[de] - 0.03, 0.30, 0.96 + 0.03 * i, z=0.12), -3.5, pan); lovit(s(f), ia("im8", 0, None, 0.78 + 0.05 * i), -6, pan); lovit(s(f), bufnet(0.3, 55, 190, 40), -7)
    if i < 3: lovit(s(f) + 0.012, ia("ud2", 0.62, 0.2, 1.1, z=0.1), -14, -pan)
lovit(s(165), lama(), -6, 0.15); lovit(s(165) + 0.01, ia("ha6", 0, None, 0.9), -9, -0.2); pune(s(170), varf(ia("wh9", 0.05, 0.5, 1.25, jos=150, z=0.2), -9), 0.1)
# ==== 6–8 s: plita. Întâi înfundat, ca o filmare fără culoare; la cadrul 195 se deschide tot
pl = pat("frige2", s(260)); gri = filtru(pl, sus=520); fx += gri * linie([(0, -90), (s(168), -90), (s(172), -12), (s(194), -10), (s(195), -90), (99, -120)], len(fx)) + filtru(pl, jos=300) * linie([(0, -90), (s(194.8), -90), (s(195), -9), (s(199), -12), (s(224), -15), (s(231), -22), (s(236), -40), (s(242), -90), (99, -120)], len(fx))
lovit(s(180), ia("im13", 0, 0.7, 1.35, sus=700, z=0.3), -9); pune(s(175), varf(ia("wh5", 1.15, 1.25, 1.75, sus=1600, a=0.2, z=0.1), -13))
lovit(s(195), ia("ud3", 0, None, 0.78), -5); lovit(s(195), ia("im6", 0, None, 1.08), -5); lovit(s(195), bufnet(0.5, 46, 170, 26), -3); lovit(s(195) + 0.05, ia("ab1", 0.25, 1.0, 1.1, z=0.5), -13); lovit(s(196), ia("sc2", 0, None, 1.0), -14, 0.2); lovit(s(225), bufnet(0.3, 55, 150, 40), -11)
for i in range(8): lovit(s(210 + 0.55 * i) + 0.004 * i, ia("po2", 0, 0.12, 0.80 * 2 ** (i / 9), z=0.08), -13, -0.6 + 0.17 * i)
# ==== 8–10 s: ketchupul
pune(s(230.5), varf(filtru(jet(0.62), sus=1500), -9)); lovit(s(239), pleosc(0.3), -8)
for a, b, p in ((241, 248, -0.35), (249, 255, 0.0), (256, 262, 0.35)): pune(s(a), varf(jet(s(b - a)), -11), p); lovit(s(b), pleosc(0.14), -14, p)
pune(s(264.5), varf(jet(s(4.5)), -14), 0.5); lovit(s(269), pleosc(0.2), -9, 0.5)
lovit(s(287.2), pleosc(0.18), -11, -0.2); lovit(s(290), pleosc(0.18), -12, 0.1)
lovit(s(295.6), picatura(760), -9, 0.1)

try: exec(Path(__file__).with_name("mixaj_final.py").read_text())
except FileNotFoundError: pass

# ---- melodia: secunda 29,995 a ei e începutul clipului, ca basul să intre la 10,0 s
mel = citeste(sys.argv[1], 29.995, N / SR + 0.5)[:N]; g = lambda P: linie([(s(q), v) for q, v in P])
inf = filtru(filtru(mel, sus=480), sus=700); M = mel * g([(0, 6.0), (57, 6.0), (59.5, 2), (60, 6.5), (166, 6.5), (170, -4), (178, -20), (194.6, -20), (195, 6.5), (268, 6.5), (292.6, 6.0), (293.4, -70), (299.7, -70), (299.9, 0), *globals().get("AUTO", []), (999, 0)]) + inf * g([(0, -90), (165, -90), (171, 13), (194.6, 14), (195, -90), (999, -90)])
if "SFARSIT" in globals():  # se oprește pe lovitură; ultimul acord rămâne în sală
    n = round(SFARSIT * SR); M *= linie([(0, 0), (SFARSIT - 0.05, 0), (SFARSIT, -70), (999, -90)]); u = filtru(M[n - int(0.62 * SR) : n], jos=170); t = np.arange(int(1.6 * SR)) / SR; q = filtru(zar.normal(0, 1, (len(t), 2)), 170, 5200) * (np.exp(-t * 3.4) * np.minimum(1, t / 0.012))[:, None]
    c = np.stack([fftconvolve(u[:, k], q[:, k]) for k in (0, 1)], 1); c *= db(-15) / np.sqrt((c[len(u) : len(u) + SR // 4] ** 2).mean()); i = n - len(u); c[: len(u)] *= np.linspace(0, 1, len(u))[:, None] ** 3; e = min(N, i + len(c)); M[i:e] += c[: e - i]
fx = fx[:N] * linie([(0, 0), (N / SR - 0.02, 0), (N / SR, -40)])


def lufs(x):
    q = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); q = q[q.rindex("Integrated") :]
    return float(q.split("I:")[1].split()[0]), float(q.split("Peak:")[1].split()[0])


def limita(x, prag=-1.6):
    p = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[: 4 * len(x)].reshape(-1, 4).max(1); g = np.minimum(1, db(prag) / np.maximum(p, 1e-9)); h = int(0.004 * SR); g = minimum_filter1d(g, 2 * h + 1); g = uniform_filter1d(g, 2 * h + 1)
    lent = g.copy()  # revine încet, ca să nu pompeze
    k = np.exp(-1 / (0.06 * SR)); a = 1.0; y = np.empty_like(g)
    for i in range(len(g)): a = min(g[i], 1 - (1 - a) * k); y[i] = a
    return x * uniform_filter1d(y, 97)[:, None]


tinta = -14.0; x = M + fx * db(1.5); k = 0.0
for _ in range(4): y = limita(x * db(k)); L, P = lufs(y); k += tinta - L
y = limita(x * db(k)); L, P = lufs(y); y *= db(min(0, -1.05 - P)); print(f"tărie {L:.1f} LUFS, vârf {P:.1f} dBTP, lungime {len(y) / SR:.2f} s")


def scrie(f, x): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", f], input=x.astype(np.float32).tobytes(), check=True)


scrie(sys.argv[3], y)
if len(sys.argv) > 5: scrie(sys.argv[5], fx)
