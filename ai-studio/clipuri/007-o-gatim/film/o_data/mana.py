import os
BAZA = os.path.dirname(os.path.abspath(os.environ["LUCRU"])) + "/"  # aici stau filme/, lucru/, sam/ și probe/
import sys, time, numpy as np, cv2
from samv import Sam
L = BAZA + 'lucru/'; A = np.load(L + 'flip_hd.npy', mmap_mode='r'); B = np.load(L + 'flip_m.npy', mmap_mode='r'); a, b = int(sys.argv[1]), int(sys.argv[2])
M = {105: (.417, .22, .575, .30), 109: (.4375, .28, .594, .45), 113: (.417, .30, .60, .47), 117: (.417, .19, .54, .34), 121: (.396, .22, .5625, .35), 125: (.375, .13, .49, .25), 129: (.333, .08, .45, .19), 133: (.21, .11, .30, .23), 137: (.10, .17, .145, .30), 139: (.083, .22, .12, .30), 143: (.07, .20, .10, .28), 147: (.0625, .11, .13, .2), 151: (.21, .08, .25, .13), 155: (.27, .11, .30, .15), 159: (.19, .15, .30, .19)}
k = sorted(M); s = Sam(2); H, W = 1440, 2560
for f in range(a, b):
    im = np.ascontiguousarray(A[f - 104]); p = [np.interp(f, k, [M[q][i] for q in k]) for i in range(4)]; h, fi = (p[0] * W, p[1] * H), (p[2] * W, p[3] * H)
    m = cv2.resize(B[f - 84], (W, H), interpolation=cv2.INTER_LINEAR); n, lab, st, c = cv2.connectedComponentsWithStats((cv2.erode(m, np.ones((25, 25), np.uint8)) > 128).astype(np.uint8)); neg = []
    t = time.time(); s.vede(im); lg, sc = s.cauta([h, fi]); np.save(L + f'mana_{f}.npy', np.clip(lg * 16 + 128, 0, 255).astype(np.uint8)); print(f, round(sc, 2), round(time.time() - t, 1), end=' | ', flush=True)
