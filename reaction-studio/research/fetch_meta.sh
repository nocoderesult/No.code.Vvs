h=$1
timeout 150 yt-dlp --flat-playlist -J --playlist-end 60 "https://www.tiktok.com/@$h" 2>/dev/null > "meta_$h.json" || true
python3 -c "
import json,sys
try:
  d=json.load(open('meta_$h.json')); n=len([e for e in d.get('entries',[]) if e]); print('$h', n)
except Exception: print('$h', 0)"
