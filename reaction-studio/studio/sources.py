"""Căutarea de clipuri: YouTube (yt-dlp), TikTok / Instagram / Facebook (Apify), linkuri, folder inbox."""
from __future__ import annotations

import hashlib
import json
import shutil
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from .util import ROOT, Library, data_dir, env, log, run, ytdlp_cmd

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}

# reclame și postări triste/comemorative nu intră într-un video amuzant
SKIP_WORDS = ["#ad ", "#ad\n", "#sponsored", "#partner", "paid partnership", "use code", "link in bio", "giveaway",
              "rip ", "r.i.p", "rest in peace", "passed away", "crossed the rainbow", "rainbow bridge", "in heaven",
              "miss you", "🕯", "broken heart", "funeral", "cancer", "surgery", "euthan"]


def _uid(prefix: str, key: str) -> str:
    return f"{prefix}_{hashlib.sha1(key.encode()).hexdigest()[:10]}"


def _platform(url: str) -> str:
    host = urlparse(url).netloc.lower()
    for name in ("youtube", "youtu.be", "tiktok", "instagram", "facebook", "fb.watch", "reddit", "x.com", "twitter"):
        if name in host:
            return {"youtu.be": "youtube", "fb.watch": "facebook", "x.com": "twitter"}.get(name, name)
    return "web"


def _dig(obj, path: str):
    cur = obj
    for part in path.split("."):
        if isinstance(cur, list):
            cur = cur[int(part)] if part.isdigit() and int(part) < len(cur) else None
        elif isinstance(cur, dict):
            cur = cur.get(part)
        else:
            return None
        if cur is None:
            return None
    return cur


def _first(obj, *paths):
    for p in paths:
        v = _dig(obj, p)
        if v not in (None, "", [], {}):
            return v
    return None


# ------------------------------------------------------------------ YouTube
def youtube(query: str, limit: int, cfg: dict) -> list[dict]:
    s = cfg.get("search", {})
    prefix = "ytsearchdate" if s.get("youtube_recent", False) else "ytsearch"
    r = run(ytdlp_cmd() + ["--flat-playlist", "-J", "--no-warnings", f"{prefix}{limit}:{query}"], timeout=180)
    if r.returncode != 0:
        log(f"  YouTube: căutarea „{query}” a eșuat: {r.stderr.strip()[-200:]}")
        return []
    out = []
    for e in json.loads(r.stdout).get("entries", []):
        if not e or not e.get("id"):
            continue
        url = e.get("url") or f"https://www.youtube.com/watch?v={e['id']}"
        if "/shorts/" not in url and (e.get("duration") or 999) <= 60:
            url = f"https://www.youtube.com/shorts/{e['id']}"
        out.append({
            "id": f"yt_{e['id']}", "platform": "youtube", "url": url, "title": e.get("title") or "",
            "author": e.get("channel") or e.get("uploader") or "", "duration": e.get("duration"),
            "channel_url": e.get("channel_url") or "",
            "views": e.get("view_count"), "query": query,
        })
    return out


# ------------------------------------------------------------------ conturi TikTok (fără Apify, merge și din cloud)
def tiktok_account(handle: str, limit: int, cfg: dict) -> list[dict]:
    handle = handle.lstrip("@")
    r = run(ytdlp_cmd() + ["--flat-playlist", "-J", "--no-warnings", "--playlist-end", str(limit),
                           f"https://www.tiktok.com/@{handle}"], timeout=180)
    try:
        data = json.loads(r.stdout)
    except json.JSONDecodeError:
        log(f"  TikTok @{handle}: nu am putut citi contul ({(r.stderr or '').strip()[-160:]})")
        return []
    out = []
    for e in data.get("entries") or []:
        if not e or not e.get("id"):
            continue
        out.append({
            "id": f"tt_{e['id']}", "platform": "tiktok", "url": e.get("url") or f"https://www.tiktok.com/@{handle}/video/{e['id']}",
            "title": (e.get("title") or e.get("description") or "")[:300], "author": f"@{handle}",
            "duration": e.get("duration"), "views": e.get("view_count"), "query": f"@{handle}",
        })
    return out


# ------------------------------------------------------------------ Apify (TikTok / Instagram / Facebook)
APIFY = {
    "tiktok": {
        "actor": "clockworks~tiktok-hashtag-scraper",
        "input": lambda tags, q, n: {"hashtags": tags, "resultsPerPage": n, "shouldDownloadVideos": True},
        "id": ("id",), "url": ("webVideoUrl", "url"), "video": ("mediaUrls.0", "videoMeta.downloadAddr"),
        "title": ("text",), "author": ("authorMeta.name", "authorMeta.nickName"),
        "duration": ("videoMeta.duration",), "views": ("playCount",),
    },
    "instagram": {
        "actor": "apify~instagram-hashtag-scraper",
        "input": lambda tags, q, n: {"hashtags": tags, "resultsType": "reels", "resultsLimit": n},
        "id": ("shortCode", "id"), "url": ("url",), "video": ("videoUrl",),
        "title": ("caption",), "author": ("ownerUsername",),
        "duration": ("videoDuration",), "views": ("videoPlayCount", "videoViewCount"),
    },
    "facebook": {
        "actor": "apify~facebook-video-search-scraper",
        "input": lambda tags, q, n: {"searchTerm": q, "resultsLimit": n},
        "id": ("id", "videoId", "postId"), "url": ("url", "videoUrl", "permalink", "link"),
        "video": ("playableUrl", "videoUrlHd", "videoUrlSd", "hdUrl", "sdUrl", "downloadUrl"),
        "title": ("title", "text", "description", "message"), "author": ("ownerName", "owner.name", "author.name", "pageName"),
        "duration": ("duration", "lengthInSeconds", "durationSec"), "views": ("viewCount", "views", "playCount"),
    },
}


def apify_run(actor: str, payload: dict, timeout: int = 300) -> list[dict]:
    url = f"https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items?timeout={timeout}&clean=true"
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    token = env("APIFY_TOKEN")
    if token:  # în cloud, proxy-ul poate adăuga singur tokenul
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=timeout + 30) as r:
        return json.loads(r.read().decode())


def apify(platform: str, query: str, limit: int, cfg: dict) -> list[dict]:
    spec = APIFY[platform]
    actor = cfg.get("apify", {}).get(f"{platform}_actor", spec["actor"])
    tags = [w.strip("#").replace(" ", "").lower() for w in [query] if w.strip()]
    try:
        items = apify_run(actor, spec["input"](tags, query, limit))
    except Exception as e:  # noqa: BLE001
        log(f"  Apify/{platform}: „{query}” a eșuat: {e}")
        return []
    out = []
    for it in items if isinstance(items, list) else []:
        url = _first(it, *spec["url"])
        vid = _first(it, *spec["video"])
        if not (url or vid):
            continue
        key = str(_first(it, *spec["id"]) or url or vid)
        title = _first(it, *spec["title"]) or ""
        out.append({
            "id": _uid(platform[:2], key), "platform": platform, "url": url or vid, "video_url": vid,
            "title": str(title)[:300], "author": str(_first(it, *spec["author"]) or ""),
            "duration": _first(it, *spec["duration"]), "views": _first(it, *spec["views"]), "query": query,
        })
    return out


# ------------------------------------------------------------------ linkuri și inbox
def from_links(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text().splitlines():
        url = line.split("#", 1)[0].strip()
        if url.startswith("http"):
            out.append({"id": _uid("ln", url), "platform": _platform(url), "url": url, "title": "", "author": "",
                        "query": "link"})
    return out


def from_inbox(folder: Path, cfg: dict) -> list[dict]:
    out = []
    raw = data_dir(cfg, "raw")
    for f in sorted(folder.glob("*")):
        if f.suffix.lower() not in VIDEO_EXT:
            continue
        uid = _uid("in", f.name + str(f.stat().st_size))
        dest = raw / f"{uid}{f.suffix.lower()}"
        if not dest.exists():
            shutil.copy2(f, dest)
        out.append({"id": uid, "platform": "inbox", "url": "", "title": f.stem, "author": "",
                    "path": str(dest.relative_to(ROOT)), "status": "downloaded", "query": "inbox"})
    return out


# ------------------------------------------------------------------ orchestrare
def find(cfg: dict, queries: list[str] | None = None, sources: list[str] | None = None, limit: int | None = None) -> int:
    s = cfg.get("search", {})
    src_cfg = cfg.get("sources", {})
    queries = queries or s.get("queries", [])
    limit = limit or s.get("per_query", 10)
    sources = sources or [k for k, v in src_cfg.items() if v is True]
    lib = Library(cfg)
    found = []
    for src in sources:
        if src == "youtube":
            for q in queries:
                found += youtube(q, limit, cfg)
        elif src == "tiktok_accounts":
            for h in s.get("tiktok_accounts", []):
                found += tiktok_account(h, s.get("per_account", 6), cfg)
        elif src in APIFY:
            if not env("APIFY_TOKEN") and not cfg.get("apify", {}).get("proxy_token", False):
                log(f"  {src}: lipsește APIFY_TOKEN — sar peste (vezi README, secțiunea Apify).")
                continue
            for q in s.get("hashtags", queries):
                found += apify(src, q, limit, cfg)
        elif src == "links":
            found += from_links(ROOT / src_cfg.get("links_file", "inbox/links.txt"))
        elif src == "inbox":
            found += from_inbox(ROOT / src_cfg.get("inbox_dir", "inbox"), cfg)
    mn, mx = s.get("min_duration", 3), s.get("max_duration", 90)
    allow_long = s.get("allow_compilations", False)
    skip = [w.lower() for w in SKIP_WORDS + s.get("skip_words", [])]
    added = 0
    for it in found:
        text = (it.get("title") or "").lower()
        if any(w in text for w in skip):
            continue
        d = it.get("duration")
        if isinstance(d, (int, float)) and (d < mn or (d > mx and not allow_long)):
            continue
        if lib.add(it):
            added += 1
    lib.save()
    log(f"Găsite {len(found)} rezultate, {added} noi în bibliotecă.")
    return added
