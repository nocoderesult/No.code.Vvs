# 10–21 s: lovitura cea mare, straturile, rețeta, focul, RUN. Rulat din mixaj.py, cu uneltele lui.
def intins(d=0.55, f0=240, f1=760):
    """cașcaval topit care se întinde: un scârțâit moale care urcă și tremură"""
    t = T(d); f = f0 + (f1 - f0) * (t / d) ** 1.7 + 26 * np.sin(2 * np.pi * 17 * t); o = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 11 * t + 1))); return np.repeat(filtru((o * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.03))[:, None], 200, 2400), 2, 1)


def pocnet(f=1100, d=0.10):
    """un fir care se rupe"""
    t = T(d); z = zar.normal(0, 1, len(t)); return np.repeat(((np.sin(2 * np.pi * np.cumsum(f * (1 - 0.45 * np.minimum(1, t / 0.05))) / SR) * np.exp(-t * 60) + 0.35 * z * np.exp(-t * 420)) * np.minimum(1, t / 0.0008))[:, None], 2, 1)


def vibreaza(d=0.95, f=196):
    """scobitoarea înfiptă: o bătaie în lemn, apoi vibrația ei, tot mai încet"""
    t = T(d); a = np.exp(-t * 5.2); m = 0.55 + 0.45 * np.cos(2 * np.pi * np.cumsum(17.5 - 6 * t) / SR); o = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)) * a * m; return np.repeat((np.tanh(1.4 * o) * np.minimum(1, t / 0.001))[:, None], 2, 1)


def susan(d, n, seed):
    """semințe care cad pe lemn"""
    r = np.random.default_rng(seed); o = np.zeros((int((d + 0.05) * SR), 2)); k = np.arange(int(0.02 * SR)) / SR
    for q in np.sort(r.beta(1.6, 2.4, n)) * d: i = int(q * SR); g = r.uniform(0.2, 1.0) ** 2; p = r.uniform(0.15, 0.85); x = np.sin(2 * np.pi * r.uniform(2600, 6200) * k) * np.exp(-k * r.uniform(350, 700)) * g; o[i : i + len(k)] += np.stack([x * (1 - p), x * p], 1)
    return o


FIRE = 371 + 23 * np.random.default_rng(8).random(55).reshape(11, 5)[:, 3]  # cadrele la care se rupe fiecare fir (aceleași numere ca în sc_turn.py)


def invers(x): return x[::-1].copy()


def cade(f, v, d=0.36, r=1.0, pan=0.0): x = varf(ia("wh9", 0.02, 0.36, r, jos=180, a=0.12, z=0.012), v); pune(s(f) - len(x) / SR, x, pan)


# ---- 10,0: chifla zboară, camera se dă înapoi
lovit(s(300), ia("im6", 0, None, 0.86), -2.5); lovit(s(300), ia("im5", 0, 1.6, 0.9, z=0.9), -3); lovit(s(300), bufnet(0.6, 42, 190, 22), -2); lovit(s(300), ia("foc6", 0, None, 0.85), -8); lovit(s(300) + 0.02, ia("ud6", 0.2, 1.1, 1.0, z=0.3), -10, 0.15); lovit(s(300) + 0.10, ia("wh7", 1.0, 1.0, 1.15, jos=120, z=0.4), -10, -0.1); pune(s(309), varf(susan(1.1, 34, 1), -17))
# ---- 10,5 TAI; 11,0 CULOARE; 11,5 SOS: fiecare strat cade pe bătaie
cade(315, -13, r=1.15, pan=-0.2); lovit(s(315), ia("croc5", LOVITURI[1] - 0.03, 0.30, 0.86, z=0.14), -4, -0.1); lovit(s(315), ia("im8", 0, None, 0.70), -6); lovit(s(315), bufnet(0.36, 52, 170, 34), -4); lovit(s(315) + 0.02, ia("ud2", 0.62, 0.34, 0.95, z=0.15), -10, 0.2)
cade(330, -13, r=1.0, pan=0.2); lovit(s(330), ia("im13", 0, 0.9, 1.05, z=0.4), -3.5); lovit(s(330), bufnet(0.42, 46, 150, 28), -3); lovit(s(330), ia("ud3", 0, None, 0.74), -7); pune(s(330), varf(capete(filtru(citeste(SF / "frige2.wav", 1.0, 0.75), jos=500), 0.01, 0.55), -11), 0.1)
cade(345, -13, r=1.1, pan=-0.1); lovit(s(345), pleosc(0.34), -3); lovit(s(345), ia("ud3", 0, None, 0.92), -5); lovit(s(345), bufnet(0.36, 50, 160, 32), -4); lovit(s(345) + 0.02, ia("ud1", 1.95, 0.45, 1.05, z=0.2), -11, -0.2)
for i, (q, p) in enumerate(((350, 0.35), (353.5, -0.3), (357, 0.1))): lovit(s(q), picatura(640 + 170 * i), -17, p)
# ---- 12,0: chifla se trântește, iese CALDĂ; firele se întind și se rup
cade(360, -9, r=0.85); lovit(s(360), ia("im16", 0, None, 0.80), -5); lovit(s(360), ia("im6", 0, None, 0.95), -4); lovit(s(360), bufnet(0.5, 44, 170, 24), -2.5); lovit(s(360), pleosc(0.3), -8); pune(s(362), varf(susan(0.8, 30, 2), -15)); pune(s(361.5), varf(intins(0.34, 230, 700), -17), 0.05); lovit(s(366), ia("ab1", 0.2, 1.1, 1.0, z=0.5), -16)
for i, q in enumerate(sorted(FIRE)): lovit(s(q), pocnet(820 + 95 * i), -14, -0.7 + 1.4 * i / max(1, len(FIRE) - 1))
# ---- 14,0: capacul sare, straturile se despart, cad literele de chiflă
x = varf(invers(ia("foc6", 0.05, 0.42, 1.0, z=0.2)), -11); pune(s(419.6) - len(x) / SR, x)
lovit(s(420), ia("im6", 0, None, 1.12), -5); lovit(s(420), ia("im13", 0, 0.7, 1.2, z=0.3), -4); lovit(s(420), ia("po1", 0, None, 0.42), -7); lovit(s(420) + 0.08, ia("wh7", 1.0, 0.9, 1.3, jos=150, z=0.3), -9, 0.15); pune(s(428), varf(susan(1.2, 30, 3), -17))
for i in range(3): lovit(s(421.5 + 2.2 * i), ia("po2", 0, 0.14, 0.62 * 2 ** (i * 4 / 12), z=0.08), -10, -0.25 + 0.25 * i)
for i in range(7): q = s(425 + 1.6 * i); lovit(q, bufnet(0.13, 120 + 11 * i, 330 + 20 * i, 55), -10, -0.6 + 0.2 * i); lovit(q, ia("ud3", 0, 0.16, 1.18 + 0.05 * i, sus=2600, z=0.08), -13, -0.6 + 0.2 * i)
# ---- 16,0: înapoi la foc
x = varf(ia("ri1", 1.62, 0.96, 1.6, a=0.15, z=0.01), -12); pune(s(480) - len(x) / SR, x)
lovit(s(480), ia("foc8", 0.55, 2.6, 1.2, z=1.0), -4); lovit(s(480), ia("foc1", 0, 2.4, 1.05, z=0.8), -6); lovit(s(480), ia("im6", 0, None, 0.95), -5); lovit(s(480), ia("im13", 0, 1.0, 0.9, z=0.5), -3)
fx += pat("foc5", s(560), de=0.4, cr=0.9, lung=5.2, jos=70) * linie([(0, -90), (s(479.9), -90), (s(480.5), -17), (s(494), -20), (s(496), -17), (s(520), -21), (s(533), -25), (s(536), -80), (99, -120)], len(fx)); fx += pat("frige1", s(560), jos=700) * linie([(0, -90), (s(479.9), -90), (s(481), -23), (s(530), -25), (s(536), -80), (99, -120)], len(fx))
lovit(s(495), ia("im6", 0, None, 0.88), -4); lovit(s(495), ia("im5", 0, 1.0, 1.0, z=0.6), -5); lovit(s(495), ia("foc6", 0, None, 0.90), -6); lovit(s(495), bufnet(0.45, 44, 160, 26), -4)
# ---- 18,0 COMENTEAZĂ; 18,5 RUN; 19,0 chifla; 19,5 steagul
x = varf(ia("wh2", 0.35, 0.80, 1.7, jos=200, a=0.15, z=0.01), -14); pune(s(539.7) - len(x) / SR, x)
lovit(s(540), ia("im6", 0, None, 1.0), -4); lovit(s(540), ia("im13", 0, 0.8, 1.1, z=0.4), -4); lovit(s(540), bufnet(0.4, 50, 180, 30), -4)
cade(555, -9, r=0.85, pan=0.1); lovit(s(555), ia("im6", 0, None, 0.80), -3.5); lovit(s(555), ia("im8", 0, None, 0.60), -5); lovit(s(555), pleosc(0.34), -5); lovit(s(555), ia("ud3", 0, None, 0.80), -6); lovit(s(555), bufnet(0.6, 40, 160, 22), -2)
for i, (q, p) in enumerate(((560, 0.4), (563, -0.35), (566, 0.15))): lovit(s(q), picatura(600 + 150 * i), -17, p)
cade(570, -9, r=1.0); lovit(s(570), ia("im16", 0, None, 0.85), -4.5); lovit(s(570), ia("im13", 0, 0.8, 1.15, z=0.4), -4); lovit(s(570), ia("ud3", 0, None, 0.95, sus=3500), -8); lovit(s(570), bufnet(0.45, 46, 170, 26), -3.5); pune(s(572), varf(susan(1.2, 44, 4), -14))
x = varf(ia("wh4", 0.05, 0.27, 1.15, a=0.03, z=0.015), -8); pune(s(585) - len(x) / SR, x, 0.1); lovit(s(585), ia("im8", 0, None, 0.95), -2.5); lovit(s(585), ia("im6", 0, None, 1.1), -7); lovit(s(585), bufnet(0.7, 44, 170, 20), -3); pune(s(585) + 0.004, varf(vibreaza(), -9), 0.05); lovit(s(595), ia("sc2", 0, None, 0.92), -15, 0.2)
fx += pat("frige2", s(640), jos=900) * linie([(0, -90), (s(570), -90), (s(574), -30), (s(588), -27), (s(612), -29), (s(629), -44), (99, -120)], len(fx)); lovit(s(602), ia("ab1", 0.15, 1.2, 0.9, z=0.6), -21)
# ---- 20,7: camera coboară înapoi la tigaie, iar clipul o ia de la capăt
cade(630, -9, d=0.4, r=0.92); pune(s(619), varf(ia("wh5", 1.15, 1.05, 2.6, jos=200, a=0.12, z=0.02), -13))
# melodia: respiră înaintea fiecărei lovituri mari și se oprește odată cu steagul
AUTO = [(412, 0), (414, -10), (419.6, -12), (420, 0), (462, 0), (471, -7), (479.4, -16), (479.9, -16), (480, 0), (531.5, 0), (533, -70), (539.8, -70), (540, 0)]
SFARSIT = s(585) + 0.21
