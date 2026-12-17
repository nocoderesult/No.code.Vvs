"""Meta Graph API: Instagram Reels (cont Business/Creator legat de o Pagină) și Facebook Reels pe Pagină.
Același token de Pagină servește ambele. Încărcare resumabilă (nu e nevoie de link public la video)."""
from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

import requests

V = os.environ.get("GRAPH_VERSION") or "v23.0"  # GitHub dă variabila goală când nu e setată: fără „or”, adresele de încărcare ieșeau „…//id”
G = f"https://graph.facebook.com/{V}"


def configured_ig(prefix: str) -> bool:
    return bool(os.environ.get(f"{prefix}_USER_ID") and os.environ.get(f"{prefix}_TOKEN"))


def configured_fb(prefix: str) -> bool:
    return bool(os.environ.get(f"{prefix}_PAGE_ID") and os.environ.get(f"{prefix}_TOKEN"))


def ig_ready(video: Path) -> Path:
    """Copia pentru Instagram, după specificația Reels a API-ului: H.264 fără B-frames și cu GOP închis, AAC 48 kHz
    128 kbps, moov la început și FĂRĂ edit lists. Fișierul randat are edit lists (B-frames + întârzierea AAC), iar
    serverul de încărcare Instagram îl respinge cu ProcessingFailedError; Facebook și YouTube îl primesc pe cel original."""
    out = video.with_name(video.stem + "-ig.mp4")
    if not out.exists() or out.stat().st_mtime < video.stat().st_mtime:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        "-bf", "0", "-g", "60", "-keyint_min", "30", "-sc_threshold", "0", "-pix_fmt", "yuv420p",
                        "-profile:v", "high", "-level:v", "4.1", "-r", "30", "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
                        "-ac", "2", "-movflags", "+faststart", "-use_editlist", "0", str(out)], check=True)
    return out


def instagram_reel(prefix: str, video: Path, caption: str) -> str:
    uid, tok = os.environ[f"{prefix}_USER_ID"], os.environ[f"{prefix}_TOKEN"]
    video = ig_ready(video)
    r = requests.post(f"{G}/{uid}/media", data={"media_type": "REELS", "upload_type": "resumable", "caption": caption[:2200],
                                                "share_to_feed": "true", "thumb_offset": os.environ.get("COVER_MS", "1000"),
                                                "access_token": tok}, timeout=60)
    r.raise_for_status()
    cid = r.json()["id"]
    size = video.stat().st_size
    with open(video, "rb") as f:
        up = requests.post(f"https://rupload.facebook.com/ig-api-upload/{V}/{cid}",
                           headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size)}, data=f, timeout=1800)
    if not up.ok:  # starea containerului spune de obicei motivul exact (codul 2207xxx)
        st = requests.get(f"{G}/{cid}", params={"fields": "status_code,status", "access_token": tok}, timeout=60)
        raise RuntimeError(f"Instagram a refuzat încărcarea ({up.status_code}): {up.text[:300]} | container: {st.text[:300]}")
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
