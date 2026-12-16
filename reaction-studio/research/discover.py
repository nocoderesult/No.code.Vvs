"""Găsește creatori noi: cele mai vizionate YouTube Shorts cu animale amuzante → aceiași creatori pe TikTok."""
import json, re, subprocess, sys, unicodedata, concurrent.futures as cf
YT = ["yt-dlp", "--js-runtimes", "node", "--flat-playlist", "-J", "--no-warnings"]
QUERIES = ["funny dog shorts", "funny cat shorts", "dramatic husky shorts", "cat zoomies funny shorts", "dog fails shorts",
           "funny golden retriever shorts", "cat being a jerk shorts", "funny puppy shorts", "funny parrot shorts",
           "dog vs cat funny shorts", "funny pets caught on camera shorts", "dog talking back funny shorts"]
def yt(q):
    r = subprocess.run(YT + [f"ytsearch40:{q}"], capture_output=True, text=True, timeout=240)
    try:
        return [e for e in json.loads(r.stdout).get("entries", []) if e]
    except Exception:
        return []
chans = {}
with cf.ThreadPoolExecutor(6) as ex:
    for es in ex.map(yt, QUERIES):
        for e in es:
            name = e.get("channel") or e.get("uploader") or ""
            if not name:
                continue
            c = chans.setdefault(name, {"views": 0, "n": 0, "handle": (e.get("uploader_id") or e.get("channel_url") or "")})
            c["views"] += e.get("view_count") or 0
            c["n"] += 1
top = sorted(chans.items(), key=lambda kv: -kv[1]["views"])[:60]
def cands(name, handle):
    out = set()
    h = handle.rsplit("/", 1)[-1].lstrip("@") if handle else ""
    if h and not h.startswith("UC"):
        out.add(h.lower())
    n = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    out.add(re.sub(r"[^a-z0-9._]", "", n))
    return [x for x in out if 3 <= len(x) <= 24]
def tiktok(h):
    r = subprocess.run(["yt-dlp", "--flat-playlist", "-J", "--playlist-end", "40", f"https://www.tiktok.com/@{h}"],
                       capture_output=True, text=True, timeout=150)
    try:
        d = json.loads(r.stdout)
        es = [e for e in d.get("entries", []) if e]
        if len(es) >= 8:
            json.dump(d, open(f"meta_{h}.json", "w"))
            return h, len(es)
    except Exception:
        pass
    return h, 0
todo = sorted({c for name, c0 in top for c in cands(name, c0["handle"])})
found = []
with cf.ThreadPoolExecutor(8) as ex:
    for h, n in ex.map(tiktok, todo):
        if n:
            found.append(h)
print("youtube channels:", len(chans), "| tiktok handles tried:", len(todo), "| found:", found)
json.dump({"youtube_top": top, "tiktok_found": found}, open("discover.json", "w"), ensure_ascii=False, indent=1)
