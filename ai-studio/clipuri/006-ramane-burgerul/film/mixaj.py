"""Sunetul clipului. Cât stă afișul lipit, melodia se aude ca dintr-un radio mic; cu fiecare abțibild scos se deschide, iar la burger intră basul întreg.
    python3 mixaj.py MELODIE.mp3 FOLDER_SUNETE IESIRE.wav [DOAR_EFECTELE.wav]        (melodia și numerele sunetelor: SURSE.md)"""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly

SR, B, BATAI = 48000, 60 / 105, 43.4
N = round(BATAI * B * SR)
zar = np.random.default_rng(6)
db = lambda v: 10 ** (np.asarray(v, float) / 20)
s = lambda n: n * B  # secunda bătăii n, ca în film.js


def citeste(f, de=0.0, dur=None):
    c = ["ffmpeg", "-v", "error", "-ss", f"{de:.4f}", "-i", str(f), *(["-t", f"{dur:.4f}"] if dur else []), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


def filtru(x, jos=None, sus=None, ordin=2, dus=False):
    w, tip = ([jos, sus], "band") if jos and sus else (jos, "high") if jos else (sus, "low")
    return (sosfiltfilt if dus else sosfilt)(butter(ordin, w, tip, fs=SR, output="sos"), x, axis=0)


def linie(P, n=N, pas=1 / SR):  # volum în decibeli, din puncte (secundă, dB)
    t, v = zip(*P)
    return db(np.interp(np.arange(n) * pas, t, v))[:, None]


varf = lambda x, v: x * (db(v) / (np.abs(x).max() + 1e-9))


def viteza(x, r):  # sub 1 mai grav, peste 1 mai subțire
    q = np.arange(0, len(x) - 1, r)
    return np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)


def capete(x, a=0.002, z=0.03):
    a, z = max(1, int(a * SR)), max(1, int(z * SR))
    x = x.copy()
    x[:a] *= np.linspace(0, 1, a)[:, None]
    x[-z:] *= np.linspace(1, 0, z)[:, None] ** 1.5
    return x


fx = np.zeros((N + 4 * SR, 2))


def pune(t, x, pan=0.0):
    i = round(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 2**0.5
    fx[i : i + len(x)] += x[: len(fx) - i] * g


# ---- sunetele adevărate
SF = Path(sys.argv[2])


def ia(nume, de=0.0, dur=None, r=1.0, jos=None, sus=None, a=0.002, z=0.05):
    x = citeste(SF / f"{nume}.wav", de, dur)
    if r != 1:
        x = viteza(x, r)
    if jos or sus:
        x = filtru(x, jos, sus)
    return capete(x, a, z)


def atac(x):  # clipa în care sunetul chiar lovește
    e = np.abs(x).max(1)
    return int(np.argmax(e > 0.45 * e.max()))


def lovit(t, x, v, pan=0.0):  # lovitura cade exact la t
    x = varf(x, v)
    pune(t - atac(x) / SR, x, pan)


# ---- sunetul de dezlipire: clei care cedează în salturi mărunte, tot mai repede
def dezlipire(dur, r0=70, r1=230, jos=900, sus=9000, corp=0.35, coada=0.05):
    n = int((dur + coada) * SR)
    t = np.arange(n) / SR
    u = np.clip(t / dur, 0, 1)
    rata = (r0 + (r1 - r0) * u**0.8) * (1 + 0.35 * filtru(zar.normal(0, 1, (n, 1)), sus=14)[:, 0] / 0.02 * 0.02)
    faza = np.cumsum(rata * (1 + zar.normal(0, 0.9, n))) / SR
    lov = np.flatnonzero(np.diff(np.floor(np.maximum.accumulate(faza)), prepend=0) > 0)
    imp = np.zeros(n)
    imp[lov] = zar.gamma(1.4, 0.7, len(lov))
    tau = np.exp(-np.arange(int(0.012 * SR)) / (0.0019 * SR))
    env = np.convolve(imp, tau)[:n]
    z = zar.normal(0, 1, (n, 2)) * 0.75 + zar.normal(0, 1, (n, 1)) * 0.66
    x = filtru(z, jos, sus) * env[:, None] + corp * filtru(z, 260, 900) * filtru(env[:, None], sus=60)
    v = np.minimum(u * 12, 1) * (0.35 + 0.65 * u**0.7) * np.clip((dur + coada - t) / coada, 0, 1)
    return x * v[:, None]


def palma(t, v, r=1.0, pan=0.0):  # hârtie trântită pe perete
    lovit(t, ia("386", 0.12, 0.35, r, jos=140), v, pan)
    lovit(t, ia("im13", 0, 0.5, 1.25 * r, sus=240), v - 6, pan * 0.4)
    lovit(t, ia("2996", 0.08, 0.35, 1.15 * r, jos=1600), v - 3, -pan)
    lovit(t, ia("ha6", 0, None, 0.8 * r, jos=500), v - 4, pan)


def zboara(t, v, r=1.0, pan=0.0):  # foaia desprinsă pleacă
    lovit(t + 0.05, ia("ha6", 0, None, r), v, pan)
    x = ia("wh9", 0.08, 0.5, 1.3 * r, jos=300, z=0.2)
    pune(t - 0.06, varf(x, v - 5), pan)


# ce se vede, unde se aude (bătăile sunt cele din film.js)
palma(0.05, -4, 0.95, 0.35)
palma(s(1), -4.5, 1.0, -0.35)
palma(s(2), -5.5, 1.18, 0.3)
for nume, de, tine, r0, r1, v, pan in [
    ("stea", 4, 1, 60, 210, -4, 0.35),
    ("azi", 5.05, 0.95, 80, 250, -5, -0.35),
    ("nou", 6, 1, 110, 300, -6, 0.3),
    ("titlu", 7, 1, 60, 220, -3.5, 0.0),
    ("slogan", 7.6, 0.9, 90, 260, -6, 0.15),
    ("comenzi", 8.2, 0.8, 90, 280, -5, 0.05),
    ("flacari", 10.2, 0.8, 55, 230, -2.5, -0.1),
]:
    d = tine * B
    pune(s(de) + 0.02, varf(dezlipire(d - 0.02, r0, r1), v), pan)
    zboara(s(de) + d, v - 5, 1 + (r1 - 230) / 600, pan)
# afișul mare: mai grav, mai lung, cu o pagină de ziar adevărată peste
d, P = 2.45 * B, s(11.5)
pune(P + 0.02, varf(dezlipire(d - 0.02, 38, 170, 420, 7500, 0.7), -1), -0.05)
x = ia("1097", 8.35, 1.0, 0.9, a=0.25, z=0.25)
pune(P + d - 0.62, varf(x, -5))
zboara(P + d, -7, 0.75, -0.3)
# burgerul: lovitura joasă și carnea care sfârâie
lovit(s(14), ia("im13", 0, 1.1, 0.8, z=0.5), -12)
lovit(s(14), ia("im15", 0.6, 2.2, 1.0, sus=160, z=1.4), -19)
sf = citeste(SF / "frige1.wav", 0.5, 21)
sf = filtru(sf, jos=350)
lung = np.zeros((len(fx), 2))
pas, cr = len(sf) - SR // 2, SR // 2
rampa = np.ones(len(sf))
rampa[:cr], rampa[-cr:] = np.sin(np.linspace(0, np.pi / 2, cr)), np.cos(np.linspace(0, np.pi / 2, cr))
for i in range(0, len(lung), pas):
    m = min(len(sf), len(lung) - i)
    lung[i : i + m] += sf[:m] * rampa[:m, None]
lung /= np.sqrt((lung[: 20 * SR] ** 2).mean())
fx += lung * linie(
    [(0, -90), (s(12.4), -90), (s(13.6), -44), (s(13.97), -36), (s(14), -25), (s(14.8), -31), (s(17.6), -35), (s(18), -29), (s(21.95), -30), (s(22.1), -37), (s(25.5), -40), (s(26.4), -66),
     (s(33.9), -90), (s(34), -27), (s(35), -33), (s(37), -38), (s(38.5), -48), (s(43), -52), (s(44), -90)], len(fx),
)  # fmt: skip
# reclama se strânge, afișul e trântit lângă ea, apoi scapă și cade
lovit(s(25.6), ia("wh3", 0.25, 0.7, 1.15, jos=160, a=0.12, z=0.16), -13, 0.2)
palma(s(26), -4.5, 0.95, -0.4)
pune(s(29.05), varf(ia("ha1", 0.1, 0.4, 1.0, z=0.1), -11), -0.4)
lovit(s(29.05) + 0.06, ia("ha6", 0, None, 1.2), -13, -0.5)
pune(s(29.05) + 0.24, varf(ia("ha2", 0.15, 0.5, 0.9, z=0.2), -10), -0.45)
lovit(s(30.6), ia("386", 0.1, 0.45, 0.8, sus=2600), -15, -0.4)
lovit(s(30), ia("wh3", 0.25, 0.7, 1.0, jos=160, a=0.12, z=0.16), -13, 0.0)
# mesajul scris, apoi trimis
t0, t1 = s(32), s(34) - 0.2
for i, c in enumerate("Fă-mi o reclamă din poza asta"):
    if c != " " and i % 2 == 0:
        k = ia("cl3" if i % 4 else "cl1", 0, 0.05, 1.5 + 0.5 * zar.random(), jos=900, z=0.02)
        lovit(t0 + (t1 - t0) * (i + 1) / 29, k, -17 + 4 * zar.random(), 0.25 * zar.normal())
lovit(s(34), ia("cl3", 0, 0.3, 0.9), -9)
lovit(s(34) + 0.01, ia("im13", 0, 1.0, 0.95, sus=300, z=0.5), -11)
# R, U, N
for i, (k, v) in enumerate(((37.5, -10), (37.75, -9), (38, -6))):
    lovit(s(k), ia("im13", 0, 0.45, 1.5 + 0.12 * i, sus=900, z=0.25), v)
    lovit(s(k), ia("cl3", 0, 0.12, 0.8 + 0.08 * i, jos=500), v - 6)

# ---- melodia: începe la bătaia 18 a ei, ca basul să intre când rămâne burgerul
mel = citeste(sys.argv[1], 18 * B - 0.003, N / SR + 0.5)[:N]
mono = mel.mean(1, keepdims=True) * np.ones((1, 2))
radio = np.tanh(filtru(mono, 480, 3400, 3) * 5) / 5 * 1.35
mic = filtru(mono * 0.6 + mel * 0.4, 260, 6500)
larg = filtru(mel, jos=130)
g = lambda P: linie([(s(q), v) for q, v in P])
M = (
    radio * g([(0, 7), (5, 7), (6.6, -4), (7, -90)])
    + mic * g([(0, -90), (4.9, -90), (6, 3), (8.8, 4), (9.6, -4), (10, -90)])
    + larg * g([(0, -90), (8.7, -90), (9.6, 4), (12, 4), (13.7, 3), (13.9, -6), (13.965, -30), (14, -90)])
    + mel * g([(0, -90), (13.985, -90), (14, 0), (99, 0)])
)
M *= linie([(0, 0), (N / SR - 0.18, 0), (N / SR, -60)])
fx = fx[:N] * linie([(0, 0), (N / SR - 0.1, 0), (N / SR, -60)])


def lufs(x):
    q = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    q = q[q.rindex("Integrated") :]
    return float(q.split("I:")[1].split()[0]), float(q.split("Peak:")[1].split()[0])


def limita(x, prag=-1.6):  # vârfurile sunt lăsate în jos înainte să apară, măsurate și între mostre
    p = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[: 4 * len(x)].reshape(-1, 4).max(1)
    g = np.minimum(1, db(prag) / np.maximum(p, 1e-9))
    h = int(0.004 * SR)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d

    g = minimum_filter1d(g, 2 * h + 1)
    k, e = np.exp(-1 / (0.09 * SR)), np.empty_like(g)
    v = 1.0
    for i in range(len(g)):  # coboară pe loc, urcă încet
        v = g[i] if g[i] < v else 1 - (1 - v) * k if 1 - (1 - v) * k < g[i] else g[i]
        e[i] = v
    return x * uniform_filter1d(e, h)[:, None]


def gata(x, f, tinta=-14.0):
    y = x
    G = 0.0
    for _ in range(4):
        y = limita(x * db(G))
        G += tinta - lufs(y)[0]
    y = limita(x * db(G))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", f], input=y.astype(np.float32).tobytes(), check=True)
    print(f, "%.1f LUFS, vârf %.1f dBTP, urcat cu %.1f dB" % (*lufs(y), G))
    return G


G = gata(M + fx, sys.argv[3])
if len(sys.argv) > 4:
    np.save(sys.argv[4], (fx * db(G)).astype(np.float32))
    np.save(sys.argv[4].replace(".npy", "_mel.npy"), (M * db(G)).astype(np.float32))
