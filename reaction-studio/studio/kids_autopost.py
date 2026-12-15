"""O rulare a automatizării: un episod nou „Alege umbra” cu Blup (EN + RO) → postat pe fiecare canal configurat.
Rulează la fiecare 3–4 ore din GitHub Actions (.github/workflows/blup-autopost.yml). Platformele fără secrete sunt
sărite (nu e o eroare). Istoricul postărilor: state/kids_posts.json."""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import traceback
from pathlib import Path

from . import kids_match
from .publish import meta, tiktok, youtube

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "state" / "kids_posts.json"
TAGS = {"en": ["find the shadow", "shadow game", "kids games", "learning for kids", "toddler learning", "preschool", "Blup"],
        "ro": ["alege umbra", "umbre", "copii", "desene pentru copii", "jocuri pentru copii", "învățăm", "Blup"]}


def ensure_assets():
    """Ilustrațiile 3D la 512 px (din originalele de 256 px) — se fac o dată, dacă lipsesc."""
    src = ROOT / "remotion" / "public" / "kids" / "obj"
    dst = ROOT / "remotion" / "public" / "kids" / "obj512"
    dst.mkdir(exist_ok=True)
    for p in src.glob("*.png"):
        q = dst / p.name
        if not q.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vf", "scale=512:512:flags=lanczos,unsharp=5:5:0.5", str(q)], check=True)


def set_secret(name: str, value: str):
    """TikTok poate schimba token-ul de reîmprospătare: îl salvăm înapoi ca secret GitHub (doar dacă există GH_PAT)."""
    if os.environ.get("GH_PAT") and os.environ.get("GITHUB_REPOSITORY") and value != os.environ.get(name):
        subprocess.run(["gh", "secret", "set", name, "--body", value, "--repo", os.environ["GITHUB_REPOSITORY"]],
                       env={**os.environ, "GH_TOKEN": os.environ["GH_PAT"]}, check=False, capture_output=True)


def run(dry: bool = False) -> int:
    ensure_assets()
    eps = kids_match.make(("en", "ro"))
    log = json.loads(POSTS.read_text()) if POSTS.exists() else []
    ok = fail = 0
    for m in eps:
        lang, video = m["lang"], Path(m["file"])
        L = lang.upper()
        jobs = []
        if youtube.configured(f"YT_{L}"):
            jobs.append(("youtube", lambda: youtube.upload(f"YT_{L}", video, m["title"], m["caption"], lang, TAGS[lang])))
        if meta.configured_ig(f"IG_{L}"):
            jobs.append(("instagram", lambda: meta.instagram_reel(f"IG_{L}", video, m["caption"])))
        if meta.configured_fb(f"FB_{L}"):
            jobs.append(("facebook", lambda: meta.facebook_reel(f"FB_{L}", video, m["caption"])))
        if tiktok.configured(f"TT_{L}"):
            def tt(L=L):
                pid, new_refresh = tiktok.upload(f"TT_{L}", video, m["caption"])
                set_secret(f"TT_{L}_REFRESH_TOKEN", new_refresh)
                return pid
            jobs.append(("tiktok", tt))
        if not jobs:
            print(f"[{lang}] niciun canal configurat încă — video gata: {video}")
        for name, fn in jobs:
            rec = {"time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "lang": lang, "platform": name,
                   "video": video.name, "objects": m["objects"]}
            try:
                rec["id"] = "dry-run" if dry else fn()
                rec["ok"] = True
                ok += 1
                print(f"[{lang}] {name}: postat ({rec['id']})")
            except Exception as e:  # noqa: BLE001 — o platformă căzută nu le oprește pe celelalte
                rec["ok"] = False
                rec["error"] = f"{type(e).__name__}: {str(e)[:300]}"
                fail += 1
                print(f"[{lang}] {name}: EROARE {rec['error']}")
                traceback.print_exc()
            log.append(rec)
    POSTS.parent.mkdir(parents=True, exist_ok=True)
    POSTS.write_text(json.dumps(log[-500:], ensure_ascii=False, indent=1))
    return 1 if fail and not ok else 0


if __name__ == "__main__":
    sys.exit(run(dry="--dry" in sys.argv))
