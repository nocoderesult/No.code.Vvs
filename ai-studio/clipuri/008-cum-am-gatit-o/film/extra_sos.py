"""scena cu sos fără rândul „ÎI PUI” (pentru titlul „CUM AM GĂTIT-O”), cadrele 255–299; K N"""
import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
import sys, cv2, numpy as np, film, baza as B
k, n = int(sys.argv[1]), int(sys.argv[2]); s = film.scena("sos"); s.a1 = np.zeros_like(s.a1); s.u1 = np.zeros_like(s.u1)
for f in range(255, 300)[k::n]: cv2.imwrite(ATELIER + f"/cei20/cumam/gata0/{f:04d}.jpg", B.ecr8(s(f)), [1, 95]); print(f, flush=True)
