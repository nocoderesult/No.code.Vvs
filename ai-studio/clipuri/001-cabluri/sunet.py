"""Muzica și efectele clipului 001, sintetizate din zero (numpy): nimic luat de undeva, deci nicio licență de plătit.
120 BPM, 24 s, 48 kHz stereo; toate momentele sunt în cadre (30 pe secundă), aceleași ca în montaj.

    python sunet.py sunet.wav            # mixul brut
Volumul final (-14 LUFS) se pune la îmbinare, în fa_clipul.sh."""
import sys, wave
import numpy as np

SR, FPS, CADRE = 48000, 30, 720
N = CADRE * SR // FPS
rng = np.random.default_rng(7)
S = {k: np.zeros((N + SR * 3, 2)) for k in ("tobe", "bas", "acord", "lead", "sfx")}   # benzi separate, cu loc pentru cozi
at = lambda f: int(round(f * SR / FPS))
midi = lambda m: 440 * 2 ** ((m - 69) / 12)


def pune(banda, f, x, vol=1.0, pan=0.0):
    x = np.asarray(x, float); i = at(f)
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    S[banda][i:i + len(x)] += x[: len(S[banda]) - i] * vol


def capete(x, a=.003, b=.006):                         # capete line, fără pocnituri
    x = np.array(x, float); na, nb = max(1, int(a * SR)), max(1, int(b * SR)); x[:na] *= np.linspace(0, 1, na); x[-nb:] *= np.linspace(1, 0, nb); return x


T = lambda d: np.arange(int(d * SR)) / SR
def filtru(x, jos=None, sus=None):                      # trece-bandă blândă, în frecvență
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(f)
    if jos: g *= 1 / (1 + (jos / np.maximum(f, 1)) ** 4) ** .5
    if sus: g *= 1 / (1 + (f / sus) ** 4) ** .5
    return np.fft.irfft(X * g, len(x))
zg = lambda d: rng.standard_normal(int(d * SR))


# ---------------------------------------------------------------- instrumente
def toba(v=1): t = T(.34); return capete(np.sin(2 * np.pi * (46 * t + 105 / 28 * (1 - np.exp(-28 * t)))) * np.exp(-t * 9.5) + .35 * filtru(zg(.34), 1500, 6000) * np.exp(-t * 260), .0008) * v
def palma(): t = T(.24); e = sum(np.exp(-np.maximum(t - d, 0) * k) * (t >= d) for d, k in ((0, 190), (.011, 190), (.023, 24))); return capete(filtru(zg(.24), 900, 5200) * e, .001) * .5
def fus(d=.05): t = T(d * 3); return capete(filtru(zg(d * 3), 7500, 15000) * np.exp(-t / d * 1.6), .001)
def ciupit(m, d=.42, lum=1.0):                          # acord ciupit: armonicele înalte se sting primele
    t, f = T(d), midi(m); return capete(sum(np.sin(2 * np.pi * f * h * (1 + det) * t + p) / h * np.exp(-t * (3.2 + 1.9 * h / lum)) for h in range(1, 13) if f * h < 12000 for det, p in ((-.0022, 0), (.0022, 1.3))) * .5)
def bas(m, d=.24): t, f = T(d), midi(m); return capete((np.sin(2 * np.pi * f * t) + .55 * sum(np.sin(2 * np.pi * f * h * t) / h * np.exp(-t * 5 * h) for h in range(2, 9))) * np.exp(-t * 2.2), .004, .02)
def clopot(m, d=.7, k=2.0): t, f = T(d), midi(m); return capete(np.sin(2 * np.pi * f * t + 1.6 * np.exp(-t * 7) * np.sin(2 * np.pi * f * k * t)) * np.exp(-t * 5.2) + .3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9))
def perna(ms, d):                                       # pernă moale, stereo
    t = T(d); e = np.minimum(1, t / .08) * np.minimum(1, (d - t) / .12); return np.stack([sum(np.sin(2 * np.pi * midi(m) * h * (1 + s * .0018) * t + h * m) / h ** 1.6 for m in ms for h in range(1, 6)) * e for s in (-1, 1)], 1) / len(ms)
def vajait(d, f0, f1, urca=.5):                         # fâșâit care trece printre frecvențe
    n = int(d * SR); x = zg(d); out = np.zeros(n); K = 24; w = np.hanning(2 * n // K + 2)
    for k in range(K + 1):
        c = k * n // K; a, b = max(0, c - n // K), min(n, c + n // K); fc = f0 * (f1 / f0) ** (k / K); seg = filtru(x[a:b], fc * .7, fc * 1.45); ww = w[a - (c - n // K):][: b - a]; out[a:b] += seg * ww[: len(seg)]
    t = np.linspace(0, 1, n); return capete(out * np.where(t < urca, (t / urca) ** 1.6, ((1 - t) / (1 - urca)) ** 1.2), .004, .02) * 2.2
def poc(m=76): t, f = T(.13), midi(m); return capete(np.sin(2 * np.pi * (f * t + f * .9 / 60 * (1 - np.exp(-60 * t)))) * np.exp(-t * 30), .001)
def clic(): t = T(.05); return capete(np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 170) + .5 * filtru(zg(.05), 2500, 9000) * np.exp(-t * 320), .0006)
def lovitura():                                         # impactul de la dezvăluire
    t = T(1.1); return capete(np.sin(2 * np.pi * (38 * t + 80 / 11 * (1 - np.exp(-11 * t)))) * np.exp(-t * 4.2) + .55 * filtru(zg(1.1), 300, 7000) * np.exp(-t * 7.5), .001)


# ---------------------------------------------------------------- muzica: Am7 | Fmaj7 | C | G, câte o măsură
AC = [(57, 60, 64, 67), (53, 57, 60, 64), (55, 60, 64, 67), (55, 59, 62, 67)]; RAD = [33, 29, 36, 31]
LEAD = [[(0, 76), (.75, 79), (1.5, 81), (2.5, 79), (3.25, 76)], [(0, 77), (.75, 76), (1.5, 72), (2.5, 76), (3, 77), (3.5, 79)], [(0, 79), (.75, 76), (1.5, 72), (2.5, 74), (3.25, 76)], [(0, 74), (.75, 79), (1.5, 83), (2.25, 81), (3, 79), (3.5, 74)]]
LOV = []                                                # cadrele tobei mari, pentru „respirația” celorlalte
def ritm(m, b, tare=1.0, tobe=True, palme=True, fusuri=True, basul=True, acord=True, lead=0.0):
    f = m * 60 + b * 15; i = m % 4
    if tobe: pune("tobe", f, toba(), .95 * tare); LOV.append(f)
    if palme and b % 2 == 1: pune("tobe", f, palma(), .62 * tare, .05)
    if fusuri:
        for q, v in ((.5, .30), (.25, .10), (.75, .12)): pune("tobe", f + 15 * q, fus(.05 if q == .5 else .022), v * tare, .25 if q == .5 else -.2)
    if basul:
        for q, o, v in ((0, 0, .5), (.5, 12, .62), (.75, 0, .42)): pune("bas", f + 15 * q, bas(RAD[i] + o, .2), v * tare)
    if acord:
        for q, v in (((0, .5), (.75, .34)) if b % 2 == 0 else ((.5, .46),)):
            for j, n in enumerate(AC[i]): pune("acord", f + 15 * q + j * .12, ciupit(n + 12, .4), v * .30 * tare, (j - 1.5) * .35)
    if lead:
        for q, n in LEAD[i]:
            if b <= q < b + 1: pune("lead", m * 60 + q * 15, clopot(n, .6), .30 * lead, .12)

for m in (0, 1):
    for b in range(4): ritm(m, b, lead=.9 if m == 0 else .7)
for q in (3.5, 3.75): pune("tobe", 60 + q * 15, palma(), .4)
# măsura 3: se oprește tot cât „gândește” tool-ul, apoi dezvăluirea pe bătaia a doua
for k in range(8): pune("lead", 120 + k * 1.875, clopot([69, 76, 81, 76][k % 4], .12), .15 + .012 * k, (-1) ** k * .4)
pune("sfx", 120, vajait(.5, 500, 5200, .93), .30)
for b in (1, 2, 3): ritm(2, b, tobe=b > 1, palme=b == 3, basul=b > 1, lead=.9)
# măsura 4: surpriza cu turnul; muzica se îneacă, rămân două note joase
ritm(3, 0, tobe=False, palme=False, fusuri=False, basul=False, acord=False)
t = T(.5); pune("lead", 180, capete(sum(np.sin(2 * np.pi * np.cumsum(midi(n) * 2 ** (-t * 3.4)) / SR) for n in (69, 72, 76)) * np.exp(-t * 3) * .33), .55)
for f, n in ((198, 45), (212, 44)): pune("bas", f, bas(n, .42), 1.0); pune("tobe", f, toba(), .75); LOV.append(f); [pune("acord", f, ciupit(n + 12 + k, .55, .7), .22, p) for k, p in ((0, -.3), (3, 0), (7, .3))]
for q in range(4, 8): pune("tobe", 180 + q * 7.5, clic(), .22, .3 - .6 * (q % 2))
pune("acord", 196, perna((45, 52, 57), 1.5), .34); pune("sfx", 224, vajait(.53, 400, 3200, .95), .22)
# măsurile 5–6: explicația, ritm subțire ca de ceas
for m in (4, 5):
    for b in range(4):
        f = m * 60 + b * 15; i = m % 4
        for q in range(2): pune("tobe", f + q * 7.5, clic(), .10 + .05 * (q == 0), -.35 + .7 * q)
        if b in (0, 2): pune("tobe", f, toba(), .62); LOV.append(f); pune("bas", f, bas(RAD[i] + (12 if b else 0), .5), .62)
        pune("acord", f + 7.5, sum(ciupit(n + 12, .4, .8) for n in AC[i]), .09)
    pune("acord", m * 60, perna([n for n in AC[m % 4]], 2.05), .46)
# măsura 7: Undo; măsura 8: o notă la fiecare cablu; măsura 9: crește
for b in range(4): ritm(6, b, .8, tobe=b != 1, palme=b == 3, acord=b != 1, lead=0)
for b in range(4): ritm(7, b, .85, lead=0)
for b in range(4): ritm(8, b, .9, lead=0, palme=b < 3)
for k in range(8): pune("tobe", 510 + k * 2.6, palma(), .16 + .045 * k, 0)
# măsurile 10–12: rezultatul, toată formația
for m in (9, 10, 11):
    for b in range(4): ritm(m, b, 1.0, tobe=not (m == 11 and b == 3), lead=1.0)
for q in (3, 3.33, 3.66): pune("tobe", 660 + q * 15, palma(), .42 + .1 * (q - 3))

# ---------------------------------------------------------------- efectele, pe ce se vede
def pensula(f0, f1, vol, ture):                         # foșnetul pensulei, mai tare la mijlocul fiecărei treceri
    d = (f1 - f0) / FPS; t = T(d); x = filtru(zg(d), 1400, 5200) * (.35 + .65 * np.abs(np.sin(np.pi * ture * t / d))) ; pune("sfx", f0, np.stack([x * (.5 + .4 * np.sin(np.pi * ture * t / d)), x * (.5 - .4 * np.sin(np.pi * ture * t / d))], 1) * capete(np.ones(len(t)), .02, .05)[:, None], vol)
pensula(0, 120, .085, 8)
for f in (0, 30): pune("sfx", f, poc(57 if f else 52), .5); pune("sfx", f, clic(), .35)
pune("sfx", 58, vajait(.62, 900, 3600, .4), .26)                                     # fereastra se depărtează
for f in (135, 540): pune("sfx", f, lovitura(), .72); [pune("sfx", f + j * 2.2, clopot(n, .9), .17, (-1) ** j * .5) for j, n in enumerate((81, 84, 88, 93))]
pune("sfx", 181, vajait(.55, 2600, 700, .55), .30)                                   # camera fuge la turn
pune("sfx", 205, poc(74), .42)
pune("sfx", 240, vajait(.28, 4200, 1500, .2), .20); pensula(248, 262, .13, 1)
for k in range(16): pune("sfx", 256 + k * 1.15, poc(84 - k * 1.6), .13, -.6 + k * .08)  # pătrățelele cad
pune("sfx", 267, poc(64), .4); pune("sfx", 268, clopot(76, .5), .16)
for k in range(30): pune("sfx", 300 + k * 1.45, poc(60 + k * .8), .105, (-1) ** k * .5)  # golul se umple
pune("sfx", 341, vajait(.3, 1200, 4200, .5), .18); [pune("bas", 345 + j * 5, bas(41 - j, .18), .5) for j in range(2)]
pune("sfx", 376, clic(), .8); pune("sfx", 379, vajait(.42, 5200, 700, .85)[::-1], .34)  # Undo: totul se întoarce
for k in range(9): pune("sfx", 393 + k * 1.9, clic(), .22 + .01 * k); pune("sfx", 393 + k * 1.9, poc(84 - k * 2.2), .12)
for k, n in enumerate((69, 72, 74, 76, 79, 81, 84, 86)): f = 412.5 + k * 7.5; pune("sfx", f, vajait(.2, 1800 + 220 * k, 4200 + 260 * k, .7), .15, -.3); pune("lead", f + 6, clopot(n, .5), .36); pune("sfx", f + 6, poc(n), .26)
pensula(480, 531, .12, 6); pune("sfx", 484, vajait(1.55, 500, 6200, .96), .26)
pune("sfx", 570, poc(50), .5); pune("sfx", 570, clic(), .4)
pune("sfx", 603, vajait(1.35, 900, 3800, .5), .24); pune("sfx", 630, clopot(88, .6), .18)
pune("sfx", 663, vajait(1.2, 3800, 900, .5), .22)

# ---------------------------------------------------------------- mixul
resp = np.ones(N + SR * 3)                               # basul și acordurile „respiră” sub toba mare
for f in LOV:
    i = at(f); n = int(.24 * SR); resp[i:i + n] = np.minimum(resp[i:i + n], .34 + .66 * np.linspace(0, 1, n) ** 1.3)
muz = S["tobe"] * .92 + (S["bas"] * .62 + S["acord"] * .95 + S["lead"] * .85) * resp[:, None]
tot = muz * .8 + S["sfx"] * .9
ir_t = T(1.1); ir = np.stack([filtru(zg(1.1), 350, 6500) * np.exp(-ir_t * 5.5) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0))
ud = S["acord"] * .8 + S["lead"] * 1.0 + S["sfx"] * .35 + S["tobe"] * .06; L = len(ud) + len(ir)
tot += np.stack([np.fft.irfft(np.fft.rfft(ud[:, c], L) * np.fft.rfft(ir[:, c], L), L)[: len(tot)] for c in (0, 1)], 1) * .16
bucla = tot[:N].copy(); bucla[: len(tot) - N] += tot[N:]  # cozile trec peste capăt: clipul se leagă de la sine
bucla /= np.percentile(np.abs(bucla), 99.8) * 1.15; bucla = np.tanh(bucla * 1.15) * .82
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(bucla, -1, 1) * 32767).astype("<i2").tobytes())
r = lambda a, b: 20 * np.log10(np.sqrt((bucla[at(a):at(b)] ** 2).mean()) + 1e-9)
print("vârf", round(float(np.abs(bucla).max()), 3), "| volum pe măsuri (dB):", *[round(float(r(m * 60, m * 60 + 60)), 1) for m in range(12)], "| primele 0,5 s:", round(float(r(0, 15)), 1))
