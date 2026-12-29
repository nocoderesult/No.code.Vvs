"""extra.py SCENA a b → cadre curate din clipul 007 (fără trecerea dintre scene), pentru „Cum am gătit-o”"""
import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
import sys, cv2, numpy as np, film, baza as B
n, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); s = film.scena(n)
for f in range(a, b): cv2.imwrite(ATELIER + f"/cei20/cumam/gata/{f:04d}.jpg", B.ecr8(s(f)), [1, 95]); print(f, flush=True)
