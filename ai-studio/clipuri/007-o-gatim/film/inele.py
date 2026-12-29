"""Straturile burgerului făcute din cuvinte: discuri groase, cu litere săpate sau ieșite pe margine.

Marginea e un cilindru cu relief. Din fiecare pixel pleacă o rază care merge până atinge relieful, deci literele
au adâncime adevărată: se văd din lateral, își fac umbră și ies din contur când strâmtul se rotește.
Mărimile sunt în pixeli de scenă; fâșiile sunt desenate de Q ori mai fin.
"""
import math, os
import cv2, numba as nb, numpy as np
import baza as B, felie as F, ingrediente as I, lichid as K, castravete

Q = 2.0
v3 = I.v3
GOL = -1000.0
MIJ = 5.0  # firicelele care atârnă sub un strat sunt rotunde în jurul acestei adâncimi


@nb.njit(fastmath=True, cache=True, nogil=True)
def _raza(out, x0, y0, SS, cx, cy, Z, s, c, R, H, low, q, th0, h, J, C, G, KK, O, top, L, moale, cov, um):
    """out = petic RGBA (transparența înmulțită); restul: vezi Inel.pune"""
    hp, wp = out.shape[0], out.shape[1]; Hs, Ws = h.shape; T = top.shape[0]; hm = -1e9
    for i in range(Hs):
        for j in range(0, Ws):
            if h[i, j] > hm: hm = h[i, j]
    Rm = R + hm; inv = 1.0 / (SS * SS); lx, ly, lz = L; ku = R * q

    def ia(a, v, u):
        v = min(max(v, 0.0), Hs - 1.001); i = int(v); fv = v - i; j0 = math.floor(u); fu = u - j0; j = int(j0) % Ws; k = j + 1 if j + 1 < Ws else 0
        return (a[i, j] * (1 - fu) + a[i, k] * fu) * (1 - fv) + (a[i + 1, j] * (1 - fu) + a[i + 1, k] * fu) * fv

    for iy in nb.prange(hp):
        for ix in range(wp):
            r0 = g0 = b0 = a0 = 0.0
            for jy in range(SS):
                for jx in range(SS):
                    X = (x0 + ix + (jx + 0.5) / SS - cx) / Z
                    if X * X >= Rm * Rm: continue
                    sy = (y0 + iy + (jy + 0.5) / SS - cy) / Z; Zb = math.sqrt(Rm * Rm - X * X); lt = (H + sy * c) / s; ls = (Zb - sy * s) / c; l = min(lt, ls); hit = 0; Zp = sy * s + l * c; Y = -sy * c + l * s
                    if lt <= ls:
                        rad = math.sqrt(X * X + Zp * Zp)
                        if rad <= R + ia(h, 0.0, (math.atan2(X, Zp) + th0) * ku): hit = 2
                    if hit == 0:
                        pas = 0.0
                        for k in range(900):
                            if Y < -low or Zp < -0.05 * R: break
                            if Y <= H:
                                rad = math.sqrt(X * X + Zp * Zp); uu = (math.atan2(X, Zp) + th0) * ku; hh = ia(h, (H - Y) * q, uu); gap = rad - R - hh; subtire = (H - Y) * q > J[int(math.floor(uu)) % Ws]
                                if gap <= 0 and not (subtire and gap < 1.1 * (MIJ - hh)): hit = 1; break
                                if subtire and rad < R - 24: break
                                pas = min(2.2, max(0.6, 0.45 * abs(gap)))
                            else: pas = 0.8
                            l -= pas; Zp = sy * s + l * c; Y = -sy * c + l * s
                        if hit == 1 and pas > 0:
                            a, b = l, l + pas
                            for k in range(5):
                                m = 0.5 * (a + b); Zp = sy * s + m * c; Y = -sy * c + m * s; rad = math.sqrt(X * X + Zp * Zp)
                                if rad - R - ia(h, (H - Y) * q, (math.atan2(X, Zp) + th0) * ku) <= 0: a = m
                                else: b = m
                            Zp = sy * s + a * c; Y = -sy * c + a * s
                    if hit == 0: continue
                    if hit == 2:
                        ca, sa = math.cos(th0), math.sin(th0); tx = ((X * ca + Zp * sa) / R * 0.5 + 0.5) * (T - 1); ty = ((Zp * ca - X * sa) / R * 0.5 + 0.5) * (T - 1); i = min(T - 2, max(0, int(ty))); j = min(T - 2, max(0, int(tx))); fy = min(1.0, max(0.0, ty - i)); fx = min(1.0, max(0.0, tx - j))
                        k = (0.34 + 1.12 * ly * 1.35) * (1 - 0.80 * cov); rr = math.sqrt(X * X + Zp * Zp) / R; k *= 1 - 0.25 * cov * rr; k *= 1.0 - 0.28 * (X / R)
                        p = [0.0, 0.0, 0.0]
                        for z in range(3): p[z] = ((top[i, j, z] * (1 - fx) + top[i, j + 1, z] * fx) * (1 - fy) + (top[i + 1, j, z] * (1 - fx) + top[i + 1, j + 1, z] * fx) * fy) * k
                        r0 += p[0]; g0 += p[1]; b0 += p[2]; a0 += 1; continue
                    rad = math.sqrt(X * X + Zp * Zp); th = math.atan2(X, Zp) + th0; u = th * ku; v = (H - Y) * q; h0 = ia(h, v, u); e = 1.2
                    hu = ia(h, v, u + e) - ia(h, v, u - e); hv = ia(h, v + e, u) - ia(h, v - e, u); hu = min(6.0, max(-6.0, hu * q / (2 * e))); hv = min(6.0, max(-6.0, hv * q / (2 * e)))
                    kk = ia(KK, v, u); hu *= 1 - 0.85 * kk; hv *= 1 - 0.85 * kk; ex, ez = X / rad, Zp / rad; nx = ex - hu * ez; nz = ez + hu * ex; ny = hv; n = 1 / math.sqrt(nx * nx + ny * ny + nz * nz); nx *= n; ny *= n; nz *= n
                    # umbra pe care și-o face relieful
                    ler = lx * ex + lz * ez; let = lx * ez - lz * ex; ub = 1.0
                    if ler > 0.06:
                        for k in range(1, 13):
                            p = 1.1 * k; du = let / ler * p * q; dv = -ly / ler * p * q; d = ia(h, v + dv, u + du) - h0 - p
                            if d > 0: ub = min(ub, max(0.0, 1 - d * 0.55))
                    dif = (nx * lx + ny * ly + nz * lz + moale) / (1 + moale); dif = max(0.0, dif) * (0.25 + 0.75 * ub if moale > 0.1 else ub); amb = (0.20 + 0.13 * ny) * ia(O, v, u); ct = max(0.0, nx * 0.82 + ny * 0.28 - nz * 0.35)
                    lum = 1.32 * dif * (0.55 + 0.45 * ia(O, v, u)) + amb; lum *= 1 - 0.72 * cov * math.exp(-(H - Y) / (8.0 + 16.0 * cov)); lum *= 1 - um * math.exp(-max(0.0, Y) / 9.0)
                    nv = ny * s + nz * c; rx = 2 * nv * nx; ry = -(2 * nv * ny - s); gl = ia(G, v, u); sp = 0.0
                    if gl > 0.01 and nv > 0:
                        def t(x, a, b):
                            x = min(1.0, max(0.0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
                        w1 = t(rx, -0.88, -0.70) * (1 - t(rx, -0.12, 0.06)) * t(ry, -1.02, -0.90) * (1 - t(ry, -0.58, -0.42)); w2 = t(rx, -0.99, -0.90) * (1 - t(rx, -0.72, -0.58)) * t(ry, -0.62, -0.40) * (1 - t(ry, 0.45, 0.70)); w3 = t(rx, 0.80, 0.92) * (1 - t(rx, 0.96, 1.0)) * t(ry, -0.5, -0.2) * (1 - t(ry, 0.3, 0.6)); sp = gl * (0.95 * w1 + 0.20 * w2 + 0.08 * w3 + 0.05 * (1 - nv) ** 3) * (0.35 + 0.65 * ub)
                    r0 += ia(C[0], v, u) * (lum + 0.10 * ct * 0.8) + sp; g0 += ia(C[1], v, u) * (lum + 0.10 * ct * 0.9) + sp * 0.97; b0 += ia(C[2], v, u) * (lum + 0.10 * ct * 1.2) + sp * 0.92; a0 += 1
            out[iy, ix, 0] = r0 * inv; out[iy, ix, 1] = g0 * inv; out[iy, ix, 2] = b0 * inv; out[iy, ix, 3] = a0 * inv


def rotund(z, m=260):
    """fâșie care se închide în cerc: ultimii m pixeli se topesc în primii"""
    w = z.shape[1] - m; o = z[:, :w].copy(); k = np.linspace(0, 1, m, dtype=np.float32); k = k * k * (3 - 2 * k); k = k[None] if z.ndim == 2 else k[None, :, None]; o[:, :m] = z[:, w:w + m] * (1 - k) + z[:, :m] * k; return o


def zg(w, h, pas, seed, octave=4, intins=1.0):
    z = B.zgomot(w + 260, max(8, int(h / intins)), pas, seed, octave); return rotund(cv2.resize(z, (w + 260, h), interpolation=cv2.INTER_CUBIC) if intins != 1 else z)


class Inel:
    def __init__(s, nume, R, H, low, moale, h, C, G, KK, O, top, J=None):
        s.nume, s.R, s.H, s.low, s.moale = nume, float(R), float(H), float(low), float(moale); s.h, s.G, s.K, s.O = [np.ascontiguousarray(a.astype(np.float32)) for a in (h, G, KK, O)]; s.C = np.ascontiguousarray(C.astype(np.float32)) if C.shape[0] == 3 else np.ascontiguousarray(C.astype(np.float32).transpose(2, 0, 1)); s.top = np.ascontiguousarray(top.astype(np.float32)); s.J = np.full(s.h.shape[1], 1e6, np.float32) if J is None else np.asarray(J, np.float32)

    def salveaza(s): np.savez(f"{B.LUCRU}/inel_{s.nume}.npz", p=[s.R, s.H, s.low, s.moale], h=s.h, G=s.G, K=s.K, O=s.O, C=s.C.astype(np.float16), top=s.top.astype(np.float16), J=s.J)

    @classmethod
    def citeste(cls, nume):
        z = np.load(f"{B.LUCRU}/inel_{nume}.npz"); p = z["p"]; return cls(nume, p[0], p[1], p[2], p[3], z["h"], z["C"].astype(np.float32), z["G"], z["K"], z["O"], z["top"].astype(np.float32), z["J"])

    def pune(s, o, stari, SS=2, sin=0.28, cov=0.0, um=0.35, lum=1.0, neclar=False):
        """stari = [(cx, cy, scară, unghi, turtire)], mai multe = mișcare neclară; (cx, cy) = mijlocul bazei, în cadru"""
        H, W = o.shape[:2]; c = math.sqrt(1 - sin * sin); m = 0; hm = float(s.h.max()); xa = min(a[0] - (s.R + hm) * a[2] for a in stari); xb = max(a[0] + (s.R + hm) * a[2] for a in stari); ya = min(a[1] - ((s.H * a[4]) * c + (s.R + hm) * sin) * a[2] for a in stari); yb = max(a[1] + (s.low * c + (s.R + hm) * sin) * a[2] for a in stari)
        xa, xb, ya, yb = max(0, int(xa) - 2), min(W, int(xb) + 3), max(0, int(ya) - 2), min(H, int(yb) + 3)
        if xb <= xa or yb <= ya: return o
        L = np.array([-0.60, 0.52, 0.61]); L = tuple(L / np.linalg.norm(L)); P = np.zeros((yb - ya, xb - xa, 4), np.float32); q = np.empty_like(P)
        for cx, cy, z, th, tu in stari:
            # turtirea: înălțimea se strânge, fâșia rămâne aceeași
            _raza(q, xa, ya, SS, cx, cy, z, sin, c, s.R * (1 + 0.35 * (1 - tu)), s.H * tu, s.low * tu, Q, th, s.h if tu == 1 else _strange(s.h, tu), s.J * tu, s.C if tu == 1 else np.stack([_strange(k, tu) for k in s.C]), s.G if tu == 1 else _strange(s.G, tu), s.K if tu == 1 else _strange(s.K, tu), s.O if tu == 1 else _strange(s.O, tu), s.top, L, s.moale, cov, um); P += q
        P /= len(stari)
        if neclar and len(stari) > 1:  # umple golurile dintre copii, ca mișcarea să fie continuă
            q = int(abs(stari[-1][1] - stari[0][1]) / (len(stari) - 1) + 1); u = int(abs(stari[-1][3] - stari[0][3]) * s.R * stari[0][2] / (len(stari) - 1) + 1)
            if q > 2: P = cv2.blur(P, (1, q))
            if u > 2: P = cv2.blur(P, (min(u, 21), 1))
        z = o[ya:yb, xa:xb]; z *= 1 - P[..., 3:]; z += P[..., :3] * lum; return o


def _strange(a, tu):
    return cv2.resize(a, (a.shape[1], max(8, int(round(a.shape[0] * tu)))), interpolation=cv2.INTER_LINEAR)


# ---- fâșiile ----
def _gol(R, H, low):
    Ws = int(round(2 * math.pi * R * Q)); Hs = int(round((H + low) * Q)); y = (np.arange(Hs, dtype=np.float32) / Q)[:, None] * np.ones((1, Ws), np.float32); return Ws, Hs, y  # y = distanța de la marginea de sus, în pixeli de scenă


def _margine(y, H, ro, jos=None):
    """rotunjirea muchiilor de sus și de jos"""
    H = H if jos is None else jos; a = np.clip(1 - y / ro, 0, 1); b = np.clip(1 - (H - y) / ro, 0, 1); h = -ro * (1 - np.sqrt(np.clip(1 - a * a, 0, 1))) - ro * (1 - np.sqrt(np.clip(1 - b * b, 0, 1))); return np.where(y > H, GOL, h)


def _litere(text, n, w, baza, Ws, lat, spatiu=0.04, raza=9, faza=0.0):
    """textul repetat de n ori în jurul cercului; întoarce [(felie.Bucata, x în fâșie)]"""
    o = []
    for k in range(n): o += F.bucati(text, w * Q, 400, baza * Q, lat, spatiu, 1, (400, 0), raza)[0] if k == 0 else []
    return [(b, int(round(((k + faza) / n) * Ws - w * Q / 2 - 400 + b.x0))) for k in range(n) for b in o]


def _lipeste(dest, b, x, src, m=None, mod="max"):
    Hs, Ws = dest.shape[:2]; y0, y1 = max(0, b.y0), min(Hs, b.y0 + b.h); X = (x + np.arange(b.w)) % Ws; s = src[y0 - b.y0:y1 - b.y0]
    if mod == "max": dest[y0:y1, X] = np.maximum(dest[y0:y1, X], s)
    else: a = m[y0 - b.y0:y1 - b.y0]; a = a if dest.ndim == 2 else a[..., None]; dest[y0:y1, X] = dest[y0:y1, X] * (1 - a) + s * a


def _ocluzie(h, R=7.0, k=0.075):
    a = np.maximum(h, -60); p = cv2.copyMakeBorder(a, 0, 0, 80, 80, cv2.BORDER_WRAP); return np.clip(1 - k * np.clip(cv2.GaussianBlur(p, (0, 0), R * Q)[:, 80:-80] - a, 0, None), 0.18, 1)


def _disc(T=720):
    y, x = np.mgrid[0:T, 0:T].astype(np.float32); x, y = x / (T - 1) * 2 - 1, y / (T - 1) * 2 - 1; return x, y, np.hypot(x, y), np.arctan2(x, y)


def tai():
    """felie groasă de castravete: literele sunt tăiate în coajă și se vede miezul"""
    R, H, low = 388, 148, 0; Ws, Hs, y = _gol(R, H, low); n = zg(Ws, Hs, 90, 1, 4, 7.0); f = zg(Ws, Hs, 13, 2, 3, 2.0); d = zg(Ws, Hs, 34, 3, 3); h = _margine(y, H, 16) + 1.1 * n + 0.35 * f
    r = np.random.default_rng(4); neg = np.zeros((Hs, Ws), np.float32)
    for _ in range(420): cv2.circle(neg, (int(r.uniform(20, Ws - 20)), int(r.uniform(10, Hs - 10))), int(r.uniform(3, 6)), 1.0, -1, cv2.LINE_AA)
    neg = cv2.GaussianBlur(neg, (0, 0), 2.0); h += 2.4 * neg
    c = v3(0.022, 0.070, 0.007) + (v3(0.105, 0.235, 0.022) - v3(0.022, 0.070, 0.007)) * B.ss(n, -0.2, 1.7)[..., None]; c = c * (1 + 0.16 * f + 0.10 * d)[..., None] + v3(0.10, 0.16, 0.03) * neg[..., None] * 0.6; G = 0.40 * B.ss(d, -0.9, 1.2) + 0.10
    m = np.zeros((Hs, Ws), np.float32); D = m.copy()
    lat = min(range(60, 150, 2), key=lambda q: abs(B.bloc("TAI", 232, lat=q, spatiu=0.05)[1] - 100)); hl = B.bloc("TAI", 232, lat=lat, spatiu=0.05)[1]
    for b, x in _litere("TAI", 7, 232, H / 2 + hl / 2, Ws, lat, 0.05, 7): _lipeste(m, b, x, b.m); _lipeste(D, b, x, b.dist)
    x = int(Ws / 14)
    for k in range(7): cv2.circle(m, (x + int(k * Ws / 7), int(H / 2 * Q)), int(8.5 * Q), 1.0, -1, cv2.LINE_AA)
    D = np.maximum(D, cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)); ad = B.ss(D, 0.0, 5.0 * Q); carne = v3(0.72, 0.80, 0.36) + (v3(0.50, 0.62, 0.13) - v3(0.72, 0.80, 0.36)) * B.ss(d + 0.4 * f, -0.4, 1.6)[..., None]; perete = v3(0.30, 0.48, 0.055)
    ci = perete + (carne - perete) * ad[..., None]; c = c * (1 - m[..., None]) + ci * m[..., None]; h = h * (1 - m) + (-9.5 * ad + 0.5 * f + 0.6 * d) * m; G = G * (1 - m) + 0.42 * m
    X, Yy, r0, a = _disc(); T = r0.shape[0]; z = B.zgomot(T, T, 46, 5); t = v3(0.66, 0.74, 0.30) * np.ones((T, T, 1), np.float32); t = t + (v3(0.52, 0.62, 0.12) - t) * (B.ss(0.62 - r0 + 0.03 * z, -0.06, 0.06) * 0.75)[..., None]; st = [np.zeros((T * 2, T * 2), np.uint8) for _ in range(3)]
    for i in range(78): u = i / 78 * 2 * math.pi + r.normal(0, 0.03); rr = r.uniform(0.24, 0.55); castravete.samanta(st, (0.5 + 0.5 * rr * math.sin(u)) * T, (0.5 + 0.5 * rr * math.cos(u)) * T, math.pi / 2 - u + r.normal(0, 0.15), 14.5, 6.0)
    um, pl, lu = [cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.2), (T, T), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255 for q in st]; t = t * (1 - 0.35 * um * (1 - pl)); t = t + (v3(0.86, 0.86, 0.50) - t) * pl * 0.85 + 0.25 * lu; t = t * (1 + 0.05 * z)[..., None]
    t = t + (v3(0.30, 0.46, 0.05) - t) * B.ss(r0, 0.90, 0.97)[..., None]; t = t + (v3(0.03, 0.09, 0.008) - t) * B.ss(r0, 0.965, 0.985)[..., None]; return Inel("tai", R, H, low, 0.12, h, c, G, np.zeros_like(h), _ocluzie(h), t)


def _detaliu(w, h, sc=1.25):
    p = cv2.imread(f"{I.POZE}/fript.jpg"); t = cv2.warpAffine(p, np.float64([[sc, 0, 620], [0, sc, 1330]]), (w, h), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101); t = B.lin8(t); return t / np.median(t.mean(-1))


def culoare():
    """carnea: crustă adevărată, cu literele făcute din ingrediente"""
    R, H, low = 398, 156, 0; Ws, Hs, y = _gol(R, H, low); a = zg(Ws, Hs, 120, 11, 3); b_ = zg(Ws, Hs, 34, 12, 3); c_ = zg(Ws, Hs, 11, 13, 2); t = rotund(_detaliu(Ws + 260, Hs)); l = np.clip(t.mean(-1), 0, 3)
    buc = np.abs(b_); h = _margine(y, H, 46) + 4.0 * a + 4.2 * (0.7 - buc) + 0.9 * c_ + 0.9 * (cv2.GaussianBlur(l, (0, 0), 2.4) - 1); c = v3(0.205, 0.070, 0.024) * (0.35 + 0.65 * l**0.85)[..., None] * (1 + 0.22 * a)[..., None]; c = c * (0.40 + 0.60 * B.ss(0.95 - buc, 0.0, 0.7))[..., None]; c = c + v3(0.10, 0.026, 0.008) * B.ss(c_ - 0.3 * a, 0.3, 1.5)[..., None]; G = np.clip(0.10 + 0.32 * B.ss(c_ + 0.5 * a, 0.2, 1.4), 0, 1)
    KK = np.zeros((Hs, Ws), np.float32); lat = min(range(56, 150, 2), key=lambda q: abs(B.bloc("CULOARE", 560, lat=q, spatiu=0.035)[1] - 106)); hl = B.bloc("CULOARE", 560, lat=lat, spatiu=0.035)[1]; Z = _litere("CULOARE", 3, 560, H / 2 + hl / 2, Ws, lat, 0.035, 8); Rz = float(np.percentile(np.concatenate([b.dist[b.dist > 0] for b, _ in Z[:7]]), 98)); mat = (lambda b: I.rosie(b, Rz), I.cascaval, lambda b: I.verde(b, Rz), I.ceapa, I.chifla, lambda b: _mustar(b), I.ketchup); fete = [f(Z[i][0])[0] for i, f in enumerate(mat)]
    for i, (b, x) in enumerate(Z):
        e = 0.5 * B.ss(b.m, 0.0, 1.0) + 0.5 * B.ss(b.m, 0.3, 0.7); _lipeste(c, b, x, fete[i % 7] * 0.90, e, "peste"); p = 15.0 * (0.55 * B.ss(b.dist, 0.0, 2.5) + 0.45 * np.sqrt(np.clip(1 - (1 - np.clip(b.dist / (7 * Q), 0, 1)) ** 2, 0, 1))); y0, y1 = max(0, b.y0), min(Hs, b.y0 + b.h); X = (x + np.arange(b.w)) % Ws; mm = b.m[y0 - b.y0:y1 - b.y0]; h[y0:y1, X] = h[y0:y1, X] * (1 - mm) + (p[y0 - b.y0:y1 - b.y0] + 1.0) * mm; _lipeste(KK, b, x, b.m); _lipeste(G, b, x, np.full_like(b.m, 0.30), b.m, "peste")
    for k in range(3):  # bobițe de muștar între cuvinte
        x = int((k + 0.5) / 3 * Ws); m = np.zeros((Hs, 200), np.float32); cv2.circle(m, (100, int(H / 2 * Q)), int(12 * Q), 1.0, -1, cv2.LINE_AA); d = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5); X = (x - 100 + np.arange(200)) % Ws; h[:, X] = h[:, X] * (1 - m) + (13 * np.sqrt(np.clip(1 - (1 - np.clip(d / (12 * Q), 0, 1)) ** 2, 0, 1))) * m; c[:, X] = c[:, X] * (1 - m[..., None]) + v3(1.0, 0.50, 0.035) * m[..., None]; G[:, X] = G[:, X] * (1 - m) + 0.8 * m
    X, Yy, r0, an = _disc(); T = r0.shape[0]; t = _detaliu(T, T, 1.4); l = np.clip(t.mean(-1), 0, 3); z = B.zgomot(T, T, 60, 15); t = v3(0.175, 0.060, 0.021) * (0.30 + 0.70 * l**0.85)[..., None] * (1 + 0.2 * z)[..., None]; g = B.ss(np.sin((X * 0.5 + Yy) * 26), 0.55, 0.9); t = t * (1 - 0.66 * g)[..., None] + (0.10 * B.ss(z, 0.6, 1.8))[..., None] * v3(1, 0.8, 0.6); return Inel("culoare", R, H, low, 0.05, h, c, G, KK, _ocluzie(h), t)


def _mustar(b):
    n = I.relief(b, 26, 2.2); return v3(0.95, 0.36, 0.012) * (0.42 + 0.72 * I.lumina(n))[..., None] + (0.75 * I.oglinda(n, -0.80, -0.10, -0.97, -0.50, 0.07))[..., None] * v3(1, 0.95, 0.85), None


def _topit(low, H, Ws, seed, a=(6, 26), n=22):
    """marginea de jos a unui strat moale: se lasă în valuri și în câțiva colți"""
    r = np.random.default_rng(seed); x = np.arange(Ws, dtype=np.float32); o = np.zeros(Ws, np.float32)
    for i in range(n): c, l, k = (i + r.uniform(0.15, 0.85)) * Ws / n, r.uniform(24, 60) * Q, r.uniform(*a); d = np.abs((x - c + Ws / 2) % Ws - Ws / 2); o = np.maximum(o, k * np.exp(-((d / l) ** 2)))
    return H + np.minimum(o, low - 3)


def _cu_sos(nume, text, n, w, cap, R, H, low, ro=22, bomba=14.0, rk=15, gauri=3, spatiu=0.06, sam=24, jos_=-0.02):
    """cașcaval gros, cu un cuvânt scris în ketchup; literele nu curg, fiindcă o picătură sub ele ar părea semn („Ș”, „Ų”)"""
    Ws, Hs, y = _gol(R, H, low); a = zg(Ws, Hs, 170, 21, 2); f = zg(Ws, Hs, 26, 22, 2); jos = _topit(low, H, Ws, sam - 1, (4, 15)); r = np.random.default_rng(sam)
    h = _margine(y, H, ro, jos[None]) + 2.6 * a + 0.35 * f; c = v3(1.0, 0.475, 0.030) * (1 + 0.05 * a + 0.02 * f)[..., None]; G = np.full((Hs, Ws), 0.34, np.float32)
    lat = min(range(60, 150, 2), key=lambda q: abs(B.bloc(text, w, lat=q, spatiu=spatiu)[1] - cap)); hl = B.bloc(text, w, lat=lat, spatiu=spatiu)[1]; m = np.zeros((Hs, Ws), np.float32); Z = _litere(text, n, w, H / 2 + jos_ * H + hl / 2, Ws, lat, spatiu, 16)
    gm = np.zeros((Hs, Ws), np.float32)
    for k in range(n):  # găuri de cașcaval între cuvinte
        for _ in range(gauri): x, yy, q = (k + 0.5) / n * Ws + r.uniform(-0.11, 0.11) * Ws / n, r.uniform(26, H - 26) * Q, r.uniform(7, 15) * Q; cv2.ellipse(gm, (int(x) % Ws, int(yy)), (int(q), int(q * 0.9)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    gd = cv2.distanceTransform((gm > 0.5).astype(np.uint8), cv2.DIST_L2, 5); h = h - 11 * B.ss(gd, 0, 7 * Q) * gm; c = c * (1 - 0.35 * B.ss(gd, 0, 5 * Q) * gm)[..., None]
    for b, x in Z: _lipeste(m, b, x, b.m)
    mp = cv2.copyMakeBorder(m, 0, 0, 80, 80, cv2.BORDER_WRAP); m = K.neteda(mp, 4.0)[:, 80:-80]; d = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5); rk = rk * Q; bomb = np.sqrt(np.clip(1 - (1 - np.clip(d / rk, 0, 1)) ** 2, 0, 1)); hk = cv2.GaussianBlur(3.0 + bomba * bomb, (0, 0), 2.0); h = np.where(h < -200, np.where(m > 0.5, hk + 2, GOL), h * (1 - m) + (hk + np.maximum(h, -20) * 0.5) * m); c = c * (1 - m[..., None]) + v3(0.56, 0.008, 0.005) * m[..., None]; G = G * (1 - m) + 1.25 * m
    T = 720; X, Yy, r0, an = _disc(T); z = B.zgomot(T, T, 120, 25, 2); t = v3(1.0, 0.50, 0.035) * (0.82 + 0.06 * z)[..., None]; k = 0.70 + 0.10 * np.sin(an * 5 + 1) + 0.06 * np.sin(an * 9); mm = np.clip((k - r0) * T / 6, 0, 1); lc = K.luciu(mm.astype(np.float32), 60, 5.0, (0.05 * z, 0.05 * np.roll(z, 90, 1))); t = t * (1 - 0.35 * cv2.GaussianBlur(mm.astype(np.float32), (0, 0), 14)[..., None]) * (1 - mm[..., None]) + lc * mm[..., None] * 0.9; return Inel(nume, R, H, low, 0.30, h, c, G, np.zeros_like(h), _ocluzie(h), t, jos * Q)


def sos(): return _cu_sos("sos", "SOS", 6, 292, 104, 393, 140, 74)


def run(): return _cu_sos("run", "RUN", 2, 600, 216, 396, 300, 96, ro=30, bomba=24.0, rk=26, gauri=9, spatiu=0.05, sam=57, jos_=0.02)


def capac():
    """felia subțire de cașcaval cu ketchup de deasupra cărnii filmate: acoperă locul de unde a plecat chifla"""
    R, H, low = 386, 18, 40; Ws, Hs, y = _gol(R, H, low); a = zg(Ws, Hs, 170, 31, 2); jos = _topit(low, H, Ws, 33, (4, 30), 9); h = _margine(y, H, 8, jos[None]) + 2.0 * a; c = v3(1.0, 0.46, 0.030) * (1 + 0.05 * a)[..., None]; G = np.full((Hs, Ws), 0.34, np.float32)
    T = 720; X, Yy, r0, an = _disc(T); z = B.zgomot(T, T, 90, 35, 2); k = 0.86 + 0.055 * np.sin(an * 7 + 2) + 0.03 * np.sin(an * 4 + 1); mm = np.clip((k - r0) * T / 6, 0, 1).astype(np.float32); lc = K.luciu(mm, 80, 6.0, (0.22 * z, 0.22 * np.roll(z, 90, 1) - 0.12)); t = v3(1.0, 0.48, 0.032) * np.ones((T, T, 1), np.float32) * 0.8; t = t * (1 - 0.30 * cv2.GaussianBlur(mm, (0, 0), 10)[..., None]) * (1 - mm[..., None]) + lc * mm[..., None]; return Inel("capac", R, H, low, 0.25, h, c, G, np.zeros_like(h), _ocluzie(h), t, jos * Q)


if __name__ == "__main__":
    import sys, time
    for n in sys.argv[1:]: t = time.time(); globals()[n]().salveaza(); print(n, round(time.time() - t, 1), "s", flush=True)
