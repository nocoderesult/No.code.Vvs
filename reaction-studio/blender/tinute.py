"""Lucrurile ținute în mână sau aruncate (baghetă, minge, umbrelă): unde intră într-un corp, peste ce față trec și când ies din cadru.

  python tinute.py MODUL [de_la până_la]     (din blender/; câteva secunde, fără randare)

Modulul scenei spune ce e de urmărit prin `tinute(t)` → [(nume, puncte din scenă, raza, cine îl ține sau None)]. Dacă unele corpuri se ascund, are și
`vizibil(j, t)`. O trecere de cel mult PESTE_MAX cadre peste o față e o mișcare, nu o greșeală. Atingerile voite se scriu în `ATINGE` = ((de la, până la), …)."""
import importlib
import sys

import numpy as np

PESTE_MAX = 4
MARGINE = (56, 60)  # cât taie telefoanele înalte din stânga și din dreapta; sus și jos
FATA = (("ochiul stâng", (-.315, -.95, 1.245), .26), ("ochiul drept", (.315, -.95, 1.245), .26), ("gura", (0, -.98, .80), .28))


def grupe(L):
    o = []
    for t in sorted(set(L)):
        if o and t == o[-1][1] + 1: o[-1][1] = t
        else: o.append([t, t])
    return o


def _ecran(P, cm):
    c, tg = np.array(cm[0]), np.array(cm[1]); f = tg - c; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); d = np.asarray(P) - c; z = d @ f; k = 2133 / z * (cm[2] / 40); return np.array([540 + k * (d @ r), 960 - k * (d @ np.cross(r, f))]), z, k


def verifica(M, f0=0, f1=None):
    """→ (intră în corp, trece peste față, iese din cadru), fiecare {ce: [cadre]}."""
    from trezi import lume_din, rot
    intra, peste, afara = {}, {}, {}; viz = getattr(M, "vizibil", lambda j, t: True)
    for t in range(f0, f1 or M.FINAL):
        cm = M.cam(t); Q = [(j, M.corp(j, t)) for j in range(len(M.K)) if viz(j, t)]
        for nume, P, raza, cine in M.tinute(t):
            for x in P:
                xy, z, k = _ecran(x, cm)
                if not (MARGINE[0] < xy[0] < 1080 - MARGINE[0] and MARGINE[1] < xy[1] < 1920 - MARGINE[1]): afara.setdefault(nume, []).append(t)
                for j, q in Q:
                    v = rot(q).T @ (x - np.array((q["x"], q["y"], q["z"]))) / q["k"]; e = (v[0] / 1.05) ** 2 + (v[1] / .95) ** 2 + ((v[2] - .95) / 1.0) ** 2
                    if e < (.55 if j == cine else .80): intra.setdefault((nume, j), []).append(t)
                    for n, w, r in FATA:
                        a, za, ka = _ecran(lume_din(q, np.array(w, float)), cm)
                        if z < za and np.hypot(*(a - xy)) < k * raza + ka * r * q["k"] * .75: peste.setdefault((nume, j, n), []).append(t)
    return intra, peste, afara


def probleme(M, f0=0, f1=None):
    voit = getattr(M, "ATINGE", ()); intra, peste, afara = verifica(M, f0, f1); o = []
    for (n, j), L in sorted(intra.items()): o += [f"{n} intră în corpul {j}: {a}–{b}" for a, b in grupe(L) if not any(c <= a and b <= d for c, d in voit)]
    for (n, j, x), L in sorted(peste.items()): o += [f"{n} trece peste {x} al corpului {j}: {a}–{b}" for a, b in grupe(L) if b - a + 1 > PESTE_MAX]
    for n, L in sorted(afara.items()): o += [f"{n} iese din cadru: {a}–{b}" for a, b in grupe(L) if b - a + 1 > PESTE_MAX]
    return o


if __name__ == "__main__":
    M_ = importlib.import_module(sys.argv[1]); O = probleme(M_, *(int(x) for x in sys.argv[2:4])); print(*(O or ["nimic nu intră în corpuri și nimic nu stă peste fețe"]), sep="\n")
