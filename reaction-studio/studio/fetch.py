"""Descărcarea clipurilor găsite (yt-dlp sau link direct de la Apify)."""
from __future__ import annotations

import shutil
import urllib.request
from pathlib import Path

from .util import ROOT, Library, data_dir, env, log, probe, run, ytdlp_cmd

BOT_HINT = ("YouTube/Instagram blochează serverele din cloud („nu ești robot”). Soluții: rulează pe calculatorul "
            "tău, dă un fișier de cookies (config: fetch.cookies_file) sau folosește sursele Apify.")


def _direct(url: str, dest: Path) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        if "api.apify.com" in url and env("APIFY_TOKEN"):
            req.add_header("Authorization", f"Bearer {env('APIFY_TOKEN')}")
        with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
            shutil.copyfileobj(r, f)
        return dest.stat().st_size > 50_000
    except Exception as e:  # noqa: BLE001
        log(f"    descărcare directă eșuată: {e}")
        dest.unlink(missing_ok=True)
        return False


def _ytdlp(url: str, raw: Path, uid: str, cfg: dict) -> Path | None:
    f = cfg.get("fetch", {})
    cmd = ytdlp_cmd() + [
        "--no-playlist", "--no-warnings", "--restrict-filenames",
        "-f", "bv*[height<=1920][ext=mp4]+ba[ext=m4a]/b[ext=mp4][height<=1920]/bv*+ba/b",
        "--merge-output-format", "mp4", "--max-filesize", f"{f.get('max_filesize_mb', 300)}M",
        "-o", str(raw / f"{uid}.%(ext)s"),
    ]
    cookies = f.get("cookies_file") or env("RS_COOKIES")
    if cookies and Path(ROOT / cookies).exists():
        cmd += ["--cookies", str(ROOT / cookies)]
    elif f.get("cookies_from_browser"):
        cmd += ["--cookies-from-browser", f["cookies_from_browser"]]
    r = run(cmd + [url], timeout=900)
    hits = sorted(raw.glob(f"{uid}.*"))
    hits = [h for h in hits if h.suffix in (".mp4", ".webm", ".mkv", ".mov")]
    if r.returncode != 0 or not hits:
        err = (r.stderr or "").strip().splitlines()
        msg = err[-1] if err else "eroare necunoscută"
        log(f"    yt-dlp: {msg[:220]}")
        if "not a bot" in msg or "login" in msg.lower() or "cookies" in msg.lower():
            log(f"    → {BOT_HINT}")
        return None
    return hits[0]


def fetch(cfg: dict, limit: int | None = None, ids: list[str] | None = None) -> int:
    lib = Library(cfg)
    raw = data_dir(cfg, "raw")
    todo = [lib.items[i] for i in ids] if ids else (
        lib.by_status("found") + [it for it in lib.by_status("failed") if it.get("tries", 0) < 2])
    # întâi clipurile care au mers mult peste media contului lor (publicul le-a validat), apoi după vizualizări
    todo.sort(key=lambda it: (-(it.get("rel") or 0), -(it.get("views") or 0)))
    limit = limit or cfg.get("fetch", {}).get("per_run", 12)
    ok = 0
    for it in todo[:limit]:
        log(f"  ↓ {it['platform']}: {it.get('title', '')[:60] or it['url']}")
        dest = None
        if it.get("video_url"):
            p = raw / f"{it['id']}.mp4"
            if _direct(it["video_url"], p):
                dest = p
        if dest is None and it.get("url"):
            dest = _ytdlp(it["url"], raw, it["id"], cfg)
        if dest is None:
            it["status"] = "failed"
            it["tries"] = it.get("tries", 0) + 1
            continue
        info = probe(dest)
        it.update(status="downloaded", path=str(dest.relative_to(ROOT)), duration=info["duration"])
        ok += 1
        lib.save()
    lib.save()
    log(f"Descărcate: {ok}/{min(len(todo), limit)}")
    return ok


def add_file_or_url(cfg: dict, target: str) -> str:
    from .sources import _platform, _uid
    lib = Library(cfg)
    p = Path(target)
    if p.exists():
        raw = data_dir(cfg, "raw")
        uid = _uid("in", p.name + str(p.stat().st_size))
        dest = raw / f"{uid}{p.suffix.lower()}"
        if not dest.exists():
            shutil.copy2(p, dest)
        lib.items[uid] = {"id": uid, "platform": "inbox", "url": "", "title": p.stem, "author": "",
                          "path": str(dest.relative_to(ROOT)), "status": "downloaded",
                          "duration": probe(dest)["duration"], "query": "manual"}
    else:
        uid = _uid("ln", target)
        lib.items.setdefault(uid, {"id": uid, "platform": _platform(target), "url": target, "title": "",
                                   "author": "", "status": "found", "query": "manual"})
    lib.save()
    return uid
