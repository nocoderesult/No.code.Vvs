"""chifla de sus, decupată cadru cu cadru din filmare (masca pe 8 biți, cu margine curată)"""
import os
BAZA = os.path.dirname(os.path.abspath(os.environ["LUCRU"])) + "/"  # aici stau filme/, lucru/, sam/ și probe/
import sys, numpy as np, cv2
from samv import Sam
L = BAZA + 'lucru/'; A = np.load(L + 'turn.npy', mmap_mode='r'); pas, rest = map(int, sys.argv[1:3]); H, W = A.shape[1:3]; s = Sam(2)
M = np.lib.format.open_memmap(L + 'turn_m.npy', 'r+'); F = range(A.shape[0])
for f in F:
    if f % pas != rest: continue
    s.vede(np.ascontiguousarray(A[f])); lg, sc = s.cauta([(640, 850), (330, 960), (980, 960), (640, 1050)], [(620, 1150), (640, 1300)]); m = (lg > 0.3).astype(np.uint8)
    n, et, st, _ = cv2.connectedComponentsWithStats(m); m = (et == 1 + np.argmax(st[1:, 4])).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    M[f] = np.clip((cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.2) - 0.56) * 3.2 * 255 + 128, 0, 255).astype(np.uint8)
    if f % 20 == rest: print(f, round(sc, 2), flush=True)
M.flush(); print('gata', rest, flush=True)
