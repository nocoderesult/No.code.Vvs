"""Benzi de cadre pentru revizuirea clipurilor: câte un rând pe clip, 10 cadre pe toată durata, cu timpul pe fiecare."""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio.util import FONT_BOLD
lib = json.load(open('data/pets/library.json'))
ids = sys.argv[2:]
out = sys.argv[1]
f = ImageFont.truetype(FONT_BOLD, 15)
TW, TH, N = 92, 164, 10
rows = []
for uid in ids:
    it = lib[uid]
    p = it['path']
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                               capture_output=True, text=True).stdout or 0)
    row = Image.new('RGB', (TW * N, TH + 22), (15, 15, 18))
    d = ImageDraw.Draw(row)
    d.text((4, 2), f"{uid[-8:]} {it.get('author','')} {dur:.0f}s rel {it.get('rel','?')} | {(it.get('title') or '')[:70]}", font=f, fill=(255, 220, 60))
    for k in range(N):
        t = dur * (k + 0.5) / N
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', p, '-frames:v', '1', '-vf',
                              f'scale={TW}:{TH}:force_original_aspect_ratio=decrease,pad={TW}:{TH}:(ow-iw)/2:(oh-ih)/2',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) == TW * TH * 3:
            row.paste(Image.frombytes('RGB', (TW, TH), raw), (k * TW, 22))
        d.text((k * TW + 3, TH + 4), f"{t:.1f}", font=f, fill=(255, 255, 255))
    rows.append(row)
sheet = Image.new('RGB', (TW * N, sum(r.size[1] for r in rows)), (0, 0, 0))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.size[1]
sheet.save(out, quality=85)
print(out)
