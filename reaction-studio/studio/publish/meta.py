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


def _fps(video: Path) -> str:
    """Cadența clipului, dacă Instagram o acceptă (23–60), altfel 30."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", str(video)],
                       capture_output=True, text=True).stdout.strip().strip(",")
    try:
        a, b = (r.split("/") + ["1"])[:2]
        return r if 23 <= int(a) / int(b) <= 60 else "30"
    except (ValueError, ZeroDivisionError):
        return "30"


def ig_ready(video: Path) -> Path:
    """Copia pentru Instagram, după specificația Reels a API-ului: H.264 fără B-frames și cu GOP închis, AAC 48 kHz
    128 kbps, moov la început și FĂRĂ edit lists. Fișierul randat are edit lists (B-frames + întârzierea AAC), iar
    serverul de încărcare Instagram îl respinge cu ProcessingFailedError; Facebook și YouTube îl primesc pe cel original."""
    out = video.with_name(video.stem + "-ig.mp4")
    if not out.exists() or out.stat().st_mtime < video.stat().st_mtime:
        fps = _fps(video)  # Reels primește 23–60 cadre pe secundă: un film de 24 rămâne la 24 (la 30 ar repeta cadre și ar sacada)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        "-bf", "0", "-g", "60", "-keyint_min", "30", "-sc_threshold", "0", "-pix_fmt", "yuv420p",
                        "-profile:v", "high", "-level:v", "4.1", "-r", fps, "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
                        "-ac", "2", "-movflags", "+faststart", "-use_editlist", "0", str(out)], check=True)
    return out


def _ig_container(uid: str, tok: str, caption: str, **extra) -> dict:
    r = requests.post(f"{G}/{uid}/media", data={"media_type": "REELS", "caption": caption[:2200],
                                                "thumb_offset": os.environ.get("COVER_MS", "1000"), "access_token": tok, **extra},
                      timeout=60)
    r.raise_for_status()
    return r.json()


def _ig_wait(cid: str, tok: str):
    """Așteaptă până Instagram termină de procesat containerul (FINISHED); ERROR/EXPIRED → excepție cu motivul."""
    for _ in range(90):
        st = requests.get(f"{G}/{cid}", params={"fields": "status_code,status", "access_token": tok}, timeout=60).json()
        if st.get("status_code") in ("FINISHED", "PUBLISHED"):
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram a respins clipul: {st}")
        time.sleep(10)
    raise RuntimeError("Instagram: procesarea clipului durează de peste 15 minute")


def _ig_resumable(uid: str, tok: str, video: Path, caption: str) -> str:
    """Încărcarea directă (resumable). Doar parametrii documentați pentru ea (share_to_feed nu e printre ei)."""
    c = _ig_container(uid, tok, caption, upload_type="resumable")
    cid, size = c["id"], video.stat().st_size
    with open(video, "rb") as f:
        up = requests.post(c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{V}/{cid}",
                           headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size),
                                    "Content-Type": "application/octet-stream"}, data=f, timeout=1800)
    if not up.ok:  # starea containerului spune uneori motivul exact (codul 2207xxx)
        st = requests.get(f"{G}/{cid}", params={"fields": "status_code,status", "access_token": tok}, timeout=60)
        raise RuntimeError(f"Instagram a refuzat încărcarea directă ({up.status_code}): {up.text[:300]} | container: {st.text[:200]}")
    _ig_wait(cid, tok)
    return cid


def _public_copy(video: Path):
    """Pune clipul la o adresă publică temporară pentru video_url: un fișier în release-ul „blup-media” al repo-ului
    (cu GITHUB_TOKEN din GitHub Actions). Întoarce (adresa directă, funcția care îl șterge după ce Instagram l-a luat)."""
    repo, gtok = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
    h = {"Authorization": f"Bearer {gtok}", "Accept": "application/vnd.github+json"}
    api = f"https://api.github.com/repos/{repo}"
    r = requests.get(f"{api}/releases/tags/blup-media", headers=h, timeout=60)
    if r.status_code == 404:
        r = requests.post(f"{api}/releases", headers=h, timeout=60, json={
            "tag_name": "blup-media", "name": "Blup: clipuri în curs de postare", "prerelease": True,
            "body": "Fișiere temporare: Instagram ia de aici clipul (video_url), apoi automatizarea îl șterge."})
    r.raise_for_status()
    rel = r.json()
    with open(video, "rb") as f:
        a = requests.post(f"https://uploads.github.com/repos/{repo}/releases/{rel['id']}/assets",
                          params={"name": f"{video.stem}-{int(time.time())}.mp4"},
                          headers={**h, "Content-Type": "video/mp4"}, data=f, timeout=1800)
    a.raise_for_status()
    asset = a.json()
    # adresa finală (semnată, valabilă cam o oră), ca Instagram să n-aibă de urmat redirecționări
    loc = requests.get(asset["browser_download_url"], allow_redirects=False, timeout=60).headers.get("Location")

    def cleanup():
        requests.delete(f"{api}/releases/assets/{asset['id']}", headers=h, timeout=60)
    return loc or asset["browser_download_url"], cleanup


def instagram_reel(prefix: str, video: Path, caption: str) -> str:
    """Întâi încărcarea directă; dacă serverul de încărcare Instagram o refuză, clipul e luat de Instagram de la o
    adresă publică temporară (video_url), metoda clasică a API-ului."""
    uid, tok = os.environ[f"{prefix}_USER_ID"], os.environ[f"{prefix}_TOKEN"]
    video = ig_ready(video)
    try:
        cid = _ig_resumable(uid, tok, video, caption)
    except Exception as e:  # noqa: BLE001
        if not (os.environ.get("GITHUB_TOKEN") and os.environ.get("GITHUB_REPOSITORY")):
            raise
        print(f"Instagram: încărcarea directă n-a mers ({str(e)[:160]}); încerc prin video_url")
        url, cleanup = _public_copy(video)
        try:
            cid = _ig_container(uid, tok, caption, video_url=url)["id"]
            _ig_wait(cid, tok)
        finally:
            cleanup()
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
