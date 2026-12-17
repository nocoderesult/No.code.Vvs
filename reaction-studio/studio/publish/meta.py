"""Meta Graph API: Instagram Reels (cont Business/Creator legat de o Pagină) și Facebook Reels pe Pagină.
Același token de Pagină servește ambele. Încărcare resumabilă (nu e nevoie de link public la video)."""
from __future__ import annotations

import os
import time
from pathlib import Path

import requests

V = os.environ.get("GRAPH_VERSION") or "v23.0"  # GitHub dă variabila goală când nu e setată: fără „or”, adresele de încărcare ieșeau „…//id”
G = f"https://graph.facebook.com/{V}"


def configured_ig(prefix: str) -> bool:
    return bool(os.environ.get(f"{prefix}_USER_ID") and os.environ.get(f"{prefix}_TOKEN"))


def configured_fb(prefix: str) -> bool:
    return bool(os.environ.get(f"{prefix}_PAGE_ID") and os.environ.get(f"{prefix}_TOKEN"))


def instagram_reel(prefix: str, video: Path, caption: str) -> str:
    uid, tok = os.environ[f"{prefix}_USER_ID"], os.environ[f"{prefix}_TOKEN"]
    r = requests.post(f"{G}/{uid}/media", data={"media_type": "REELS", "upload_type": "resumable", "caption": caption[:2200],
                                                "share_to_feed": "true", "thumb_offset": os.environ.get("COVER_MS", "1000"),
                                                "access_token": tok}, timeout=60)
    r.raise_for_status()
    cid = r.json()["id"]
    size = video.stat().st_size
    with open(video, "rb") as f:
        up = requests.post(f"https://rupload.facebook.com/ig-api-upload/{V}/{cid}",
                           headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size)}, data=f, timeout=1800)
    up.raise_for_status()
    for _ in range(90):
        st = requests.get(f"{G}/{cid}", params={"fields": "status_code,status", "access_token": tok}, timeout=60).json()
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError(f"Instagram a respins clipul: {st}")
        time.sleep(10)
    pub = requests.post(f"{G}/{uid}/media_publish", data={"creation_id": cid, "access_token": tok}, timeout=60)
    pub.raise_for_status()
    return pub.json()["id"]


def facebook_reel(prefix: str, video: Path, description: str) -> str:
    pid, tok = os.environ[f"{prefix}_PAGE_ID"], os.environ[f"{prefix}_TOKEN"]
    s = requests.post(f"{G}/{pid}/video_reels", data={"upload_phase": "start", "access_token": tok}, timeout=60)
    s.raise_for_status()
    vid = s.json()["video_id"]
    size = video.stat().st_size
    with open(video, "rb") as f:
        up = requests.post(f"https://rupload.facebook.com/video-upload/{V}/{vid}",
                           headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size)}, data=f, timeout=1800)
    up.raise_for_status()
    fin = requests.post(f"{G}/{pid}/video_reels", data={"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
                                                        "description": description[:2200], "access_token": tok}, timeout=60)
    fin.raise_for_status()
    return vid
