"""O singură dată: planul liniștit al tigăii (aliniat și încetinit) și traseul tigăii prin foc."""
import json, cv2, numpy as np
import baza as B

SC, X0, Y0 = 1.29, 17.0, 402.0  # decuparea: tigaia umple lățimea, fără să iasă din filmare
N = 46


def main():
    m = B.film("calm_hd"); U = json.load(open(f"{B.LUCRU}/calm_urma.json")); I = [18, 20, 22, 25, 27, 30]; A = []
    for k, i in enumerate(I):
        M = np.array(U[str(i)]); R, t = M[:, :2], M[:, 2] / 0.5
        # ieșire → coordonatele de referință (la 1080) → cadrul i (la 1350)
        Q = np.eye(3); Q[:2, :2] = np.eye(2) / SC; Q[:2, 2] = [X0, Y0]
        P = np.eye(3); P[:2, :2] = R; P[:2, 2] = t + np.array([0, 880]) - R @ np.array([0, 880]); D = np.diag([1.25, 1.25, 1.0]); T = D @ P @ Q
        A.append(cv2.warpPerspective(m[k], T, (B.W, B.H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT_101))
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g = [cv2.cvtColor(cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for a in A]
    F = [(dis.calc(g[k], g[k + 1], None), dis.calc(g[k + 1], g[k], None)) for k in range(len(A) - 1)]
    F = [tuple(cv2.GaussianBlur(cv2.resize(f, (B.W, B.H)) * 2, (0, 0), 6) for f in q) for q in F]
    o = np.lib.format.open_memmap(f"{B.LUCRU}/calm.npy", "w+", np.uint8, (N, B.H, B.W, 3)); x, y = B.grila()
    for n in range(N):
        u = n / (N - 1) * (len(A) - 1) * 0.999; k = int(u); t = u - k; fa, fb = F[k]
        a = cv2.remap(A[k], x - fa[..., 0] * t, y - fa[..., 1] * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        b = cv2.remap(A[k + 1], x - fb[..., 0] * (1 - t), y - fb[..., 1] * (1 - t), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        o[n] = np.clip(a * (1 - t) + b * t + 0.5, 0, 255).astype(np.uint8)
    o.flush(); print("calm", o.shape)


if __name__ == "__main__":
    main()
