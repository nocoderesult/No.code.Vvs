"""TikTok Content Posting API (Direct Post). Atenție: o aplicație TikTok neaprobată (fără audit) poate posta doar
privat (SELF_ONLY); după audit, public. Token-ul de reîmprospătare se poate schimba la fiecare folosire — scriptul
întoarce noul token, iar fluxul GitHub îl salvează înapoi ca secret (dacă există GH_PAT)."""
from __future__ import annotations

import math
import os
import time
from pathlib import Path

import requests

API = "https://open.tiktokapis.com/v2"


def configured(prefix: str) -> bool:
    return all(os.environ.get(f"{prefix}_{k}") for k in ("CLIENT_KEY", "CLIENT_SECRET", "REFRESH_TOKEN"))


def _token(prefix: str) -> tuple[str, str]:
    r = requests.post(f"{API}/oauth/token/", headers={"Content-Type": "application/x-www-form-urlencoded"}, data={
        "client_key": os.environ[f"{prefix}_CLIENT_KEY"], "client_secret": os.environ[f"{prefix}_CLIENT_SECRET"],
        "grant_type": "refresh_token", "refresh_token": os.environ[f"{prefix}_REFRESH_TOKEN"]}, timeout=60)
    r.raise_for_status()
    j = r.json()
    return j["access_token"], j.get("refresh_token", os.environ[f"{prefix}_REFRESH_TOKEN"])


def upload(prefix: str, video: Path, caption: str) -> tuple[str, str]:
    tok, new_refresh = _token(prefix)
    h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"}
    info = requests.post(f"{API}/post/publish/creator_info/query/", headers=h, timeout=60).json().get("data", {})
    allowed = info.get("privacy_level_options") or ["SELF_ONLY"]
    privacy = "PUBLIC_TO_EVERYONE" if "PUBLIC_TO_EVERYONE" in allowed else allowed[0]
    size = video.stat().st_size
    chunk = size if size <= 64 * 1024 * 1024 else 10 * 1024 * 1024
    total = math.ceil(size / chunk)
    init = requests.post(f"{API}/post/publish/video/init/", headers=h, json={
        "post_info": {"title": caption[:2200], "privacy_level": privacy, "disable_comment": False, "disable_duet": False, "disable_stitch": False,
                      "video_cover_timestamp_ms": int(os.environ.get("COVER_MS", "1000"))},
        "source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk, "total_chunk_count": total}}, timeout=60)
    init.raise_for_status()
    d = init.json()["data"]
    with open(video, "rb") as f:
        for i in range(total):
            part = f.read(chunk if i < total - 1 else size - chunk * (total - 1))
            a = i * chunk
            up = requests.put(d["upload_url"], headers={"Content-Type": "video/mp4", "Content-Range": f"bytes {a}-{a + len(part) - 1}/{size}"},
                              data=part, timeout=1800)
            up.raise_for_status()
    post_id = None
    for _ in range(60):
        st = requests.post(f"{API}/post/publish/status/fetch/", headers=h, json={"publish_id": d["publish_id"]}, timeout=60).json()
        s = st.get("data", {}).get("status")
        if s in ("PUBLISH_COMPLETE", "SEND_TO_USER_INBOX"):
            ids = st.get("data", {}).get("publicaly_available_post_id") or []  # (sic) așa se numește câmpul în API
            post_id = str(ids[0]) if ids else None
            break
        if s == "FAILED":
            raise RuntimeError(f"TikTok: {st}")
        time.sleep(10)
    return {"id": d["publish_id"], "privacy": privacy, "video_id": post_id}, new_refresh


def post_id(prefix: str, publish_id: str) -> tuple[str | None, str]:
    """Id-ul public al unei postări (apare după moderare; postările private nu au)."""
    tok, new_refresh = _token(prefix)
    h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"}
    st = requests.post(f"{API}/post/publish/status/fetch/", headers=h, json={"publish_id": publish_id}, timeout=60).json()
    ids = st.get("data", {}).get("publicaly_available_post_id") or []
    return (str(ids[0]) if ids else None), new_refresh
