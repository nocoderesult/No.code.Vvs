"""randare.py FOLDER start sfârșit pas rest  → cadrele f cu f % pas == rest (așa se împarte pe procese)"""
import os, sys, time
import cv2
import baza as B, film

cv2.setNumThreads(1)  # patru procese, câte unul pe nucleu
d, a, b, pas, rest = sys.argv[1], *map(int, sys.argv[2:6]); os.makedirs(d, exist_ok=True); t = time.time(); n = 0
for f in range(a, b):
    if (f // 5) % pas != rest: continue
    cv2.imwrite(f"{d}/{f:04d}.jpg", B.ecr8(film.cadru(f)), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); n += 1
print(rest, n, "cadre în", round(time.time() - t), "s", flush=True)
