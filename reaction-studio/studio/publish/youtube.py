"""YouTube Data API v3: încărcare resumabilă, marcat „made for kids” (obligatoriu pentru conținut pentru copii)."""
from __future__ import annotations

import json
import os
from pathlib import Path

import requests


def _token(prefix: str) -> str:
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ[f"{prefix}_CLIENT_ID"], "client_secret": os.environ[f"{prefix}_CLIENT_SECRET"],
        "refresh_token": os.environ[f"{prefix}_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=60)
    r.raise_for_status()
    return r.json()["access_token"]


def configured(prefix: str) -> bool:
    return all(os.environ.get(f"{prefix}_{k}") for k in ("CLIENT_ID", "CLIENT_SECRET", "REFRESH_TOKEN"))


def metadate(prefix: str, title: str, description: str, lang: str, tags: list[str]) -> dict:
    """Ce spunem despre clip. Din 16 nov. 2026 YouTube nu mai presupune că un clip e fără reclamă plătită: se declară la fiecare încărcare
    (https://developers.google.com/youtube/v3/revision_history). La noi nu e niciodată."""
    return {
        "snippet": {"title": title[:100], "description": description[:4900], "tags": tags[:30], "categoryId": "27",
                    "defaultLanguage": lang, "defaultAudioLanguage": lang},
        "status": {"privacyStatus": os.environ.get(f"{prefix}_PRIVACY", "public"), "selfDeclaredMadeForKids": True, "embeddable": True},
        "paidProductPlacementDetails": {"hasPaidProductPlacement": False},
    }


def upload(prefix: str, video: Path, title: str, description: str, lang: str, tags: list[str]) -> dict:
    """Întoarce {"id", "privacy"}: proiectele neauditate primesc „private” chiar dacă cerem „public”."""
    tok = _token(prefix)
    meta, size = metadate(prefix, title, description, lang, tags), video.stat().st_size
    for m in (meta, {k: v for k, v in meta.items() if k != "paidProductPlacementDetails"}):  # dacă YouTube refuză declarația, clipul pleacă fără ea
        r = requests.post(f"https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part={','.join(m)}",
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                                   "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                          data=json.dumps(m), timeout=60)
        if r.status_code not in (400, 403):
            break
    r.raise_for_status()
    with open(video, "rb") as f:
        up = requests.put(r.headers["Location"], headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"}, data=f, timeout=1800)
    up.raise_for_status()
    j = up.json()
    return {"id": j["id"], "privacy": j.get("status", {}).get("privacyStatus", "")}


def thumbnail(prefix: str, video_id: str, image: Path) -> None:
    """Coperta proprie a clipului (JPG sub 2 MB). YouTube o acceptă doar pe canalele verificate cu telefonul; altfel
    răspunde 403 și clipul rămâne cu una dintre copertele alese de YouTube din cadrele lui."""
    tok = _token(prefix)
    with open(image, "rb") as f:
        r = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}&uploadType=media",
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"}, data=f, timeout=120)
    r.raise_for_status()
