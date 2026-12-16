"""Pasul 2: tab-ul /videos al canalelor de top (are vizualizări) → outlieri față de media fiecărui canal."""
import json, glob, re, subprocess, time, concurrent.futures as cf
from pathlib import Path
OUT = Path(__file__).parent
YT = ["yt-dlp", "--js-runtimes", "node", "--flat-playlist", "-J", "--no-warnings"]
LOG = open(OUT / "collect.log", "a", buffering=1)
(OUT / "yt_videos").mkdir(exist_ok=True)
chans = []
for f in sorted(glob.glob(str(OUT / "yt_channels" / "*.json"))):
    d = json.load(open(f))
    chans.append((Path(f).stem, d["channel"], d["url"], d.get("langs", [])))
def one(c):
    stem, name, url, langs = c
    try:
        r = subprocess.run(YT + ["--playlist-end", "60", url.rstrip("/") + "/videos"], capture_output=True, text=True, timeout=240)
        d = json.loads(r.stdout) if r.stdout.strip() else {}
    except Exception:
        d = {}
    es = [e for e in d.get("entries", []) if e]
    json.dump({"channel": name, "url": url, "langs": langs, "entries": es}, open(OUT / "yt_videos" / f"{stem}.json", "w"), ensure_ascii=False)
    print(time.strftime("%H:%M:%S"), "yt videos", name, len(es), file=LOG)
    return len(es)
with cf.ThreadPoolExecutor(6) as ex:
    tot = sum(ex.map(one, chans))
print(time.strftime("%H:%M:%S"), "YT CHANNEL VIDEOS TOTAL", tot, "from", len(chans), file=LOG)
