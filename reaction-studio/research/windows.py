"""Benzi de verificare pentru ferestrele alese: 12 cadre între start și end, cu timpul exact."""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio.util import FONT_BOLD
lib = json.load(open('data/pets/library.json'))
spec = json.load(open(sys.argv[1]))
out = sys.argv[2]
f = ImageFont.truetype(FONT_BOLD, 14)
TW, TH, N = 80, 142, 12
rows = []
for i, (suf, a, b) in enumerate(spec):
    k = [x for x in lib if x.endswith(suf)][0]
    p = lib[k]['path']
    row = Image.new('RGB', (TW * N, TH + 20), (15, 15, 18))
    d = ImageDraw.Draw(row)
    d.text((4, 2), f"{i}: {suf} {lib[k]['author']} [{a}-{b}]", font=f, fill=(255, 220, 60))
    for j in range(N):
        t = a + (b - a) * j / (N - 1)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', p, '-frames:v', '1', '-vf',
                              f'scale={TW}:{TH}:force_original_aspect_ratio=decrease,pad={TW}:{TH}:(ow-iw)/2:(oh-ih)/2',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) == TW * TH * 3:
            row.paste(Image.frombytes('RGB', (TW, TH), raw), (j * TW, 20))
        d.text((j * TW + 2, 22), f"{t:.1f}", font=f, fill=(255, 255, 0))
    rows.append(row)
sheet = Image.new('RGB', (TW * N, sum(r.size[1] for r in rows)))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.size[1]
sheet.save(out, quality=85)
