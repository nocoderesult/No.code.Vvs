"""Pasul 4: istoric mai lung (până la 150 de clipuri) pentru conturile TikTok valide → peste 3000 de clipuri TikTok."""
import json, glob, time, subprocess, concurrent.futures as cf
from pathlib import Path
OUT = Path(__file__).parent
LOG = open(OUT / "collect.log", "a", buffering=1)
hs = [Path(f).stem for f in glob.glob(str(OUT / "tiktok" / "*.json")) if Path(f).stem != "justinbieber"]
def one(h):
    try:
        r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", "--playlist-end", "150", f"https://www.tiktok.com/@{h}"], capture_output=True, text=True, timeout=400)
        d = json.loads(r.stdout) if r.stdout.strip() else {}
    except Exception:
        d = {}
    es = [e for e in d.get("entries", []) if e]
    old = len([e for e in json.load(open(OUT / "tiktok" / f"{h}.json")).get("entries", []) if e])
    if len(es) > old:
        json.dump(d, open(OUT / "tiktok" / f"{h}.json", "w"), ensure_ascii=False)
    print(time.strftime("%H:%M:%S"), "tiktok150", h, old, "->", max(len(es), old), file=LOG)
    return max(len(es), old)
with cf.ThreadPoolExecutor(6) as ex:
    tot = sum(ex.map(one, hs))
print(time.strftime("%H:%M:%S"), "TIKTOK150 TOTAL", tot, "from", len(hs), file=LOG)
