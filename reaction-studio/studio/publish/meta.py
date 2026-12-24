"""Meta Graph API: Instagram Reels (cont Business/Creator legat de o Pagină) și Facebook Reels pe Pagină.
Același token de Pagină servește ambele. Încărcare resumabilă (nu e nevoie de link public la video)."""
from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path

import requests

V = os.environ.get("GRAPH_VERSION") or "v23.0"  # GitHub dă variabila goală când nu e setată: fără „or”, adresele de încărcare ieșeau „…//id”
G = f"https://graph.facebook.com/{V}"
# Sondajul de sub Reel („caption add-on”) e documentat pentru v27.0; restul postării rămâne pe versiunea de mai sus.
G_SONDAJ = f"https://graph.facebook.com/{max(V, 'v27.0', key=lambda v: float(v[1:]))}"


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


def _sondaj(raspunsuri) -> dict:
    """Sondajul de sub Reel: 2–4 răspunsuri de cel mult 25 de caractere, deschis fără termen. Întrebarea e chiar textul postării.
    developers.facebook.com/documentation/instagram-platform/content-publishing/caption-add-ons"""
    a = dict(zip(("option_a", "option_b", "option_c", "option_d"), raspunsuri, strict=False))
    return {"poll_attachment": json.dumps(a, ensure_ascii=False, separators=(",", ":")), "is_poll_duration_extended": "true"}


def _loc(coperta: str | None, in_grila: bool) -> dict:
    """Coperta (o imagine JPEG de la o adresă publică; are întâietate față de momentul din clip) și locul: cu share_to_feed=false,
    clipul apare doar în fila Reels, nu și în grila profilului."""
    return {**({"cover_url": coperta} if coperta else {}), **({} if in_grila else {"share_to_feed": "false"})}


def _ig_container(uid: str, tok: str, caption: str, sondaj=None, **extra) -> dict:
    """Containerul clipului. Dacă Instagram nu primește sondajul, clipul merge mai departe fără el („sondaj”: „refuzat”)."""
    d = {"media_type": "REELS", "caption": caption[:2200], "thumb_offset": os.environ.get("COVER_MS", "1000"), "access_token": tok, **extra}
    if sondaj:
        r = requests.post(f"{G_SONDAJ}/{uid}/media", data={**d, **_sondaj(sondaj)}, timeout=60)
        if r.ok and r.json().get("id"):
            return {**r.json(), "sondaj": "da"}
        print(f"Instagram: sondajul n-a fost primit ({r.status_code}, cod {_subcod(r)}); clipul se postează fără el")
    r = requests.post(f"{G}/{uid}/media", data=d, timeout=60)
    r.raise_for_status()
    return {**r.json(), "sondaj": "refuzat" if sondaj else None}


def _subcod(r) -> int | None:
    """Codul exact al refuzului (2207101–2207107 la sondaje)."""
    try:
        e = r.json().get("error") or {}
        return e.get("error_subcode") or e.get("code")
    except (ValueError, AttributeError):
        return None


def voturi(media_id: str, tok: str) -> dict | None:
    """Sondajul unei postări: {"total": voturi, "parti": {răspuns: procent}}; None dacă postarea n-are sondaj."""
    r = requests.get(f"{G_SONDAJ}/{media_id}/poll_attachment", params={"access_token": tok}, timeout=60)
    if not r.ok:  # fără adresă în mesaj: ea conține token-ul
        raise RuntimeError(f"sondajul nu se poate citi ({r.status_code}, cod {_subcod(r)})")
    j = r.json()
    p = j["poll_attachment"] if "poll_attachment" in j else j  # documentația le arată sub „poll_attachment”; null = fără sondaj
    if not isinstance(p, dict) or not p.get("option_a"):
        return None
    lit = [x for x in "abcd" if p.get(f"option_{x}")]
    return {"total": int(p.get("total_votes") or 0), "parti": {p[f"option_{x}"]: round(100 * float(p.get(f"option_{x}_votes_percentage") or 0)) for x in lit}}


def proba_sondaj(prefix: str) -> str:
    """Primește contul sondaje? Cere un container bun și unul cu un răspuns prea lung. Containerele nu se publică și expiră în 24 h."""
    uid, tok = os.environ[f"{prefix}_USER_ID"], os.environ[f"{prefix}_TOKEN"]
    cere = lambda rasp: requests.post(f"{G_SONDAJ}/{uid}/media", timeout=60, data={  # noqa: E731
        "media_type": "REELS", "upload_type": "resumable", "caption": "?", "access_token": tok, **_sondaj(rasp)})
    bun, rau = cere(("Da", "Nu")), cere(("Da", "N" * 26))
    if bun.ok and not rau.ok and _subcod(rau) == 2207103:
        return "primit (containerul de probă nu se publică)"
    return f"nesigur: cel bun → {bun.status_code}, cod {_subcod(bun)}; cel greșit → {rau.status_code}, cod {_subcod(rau)}"


def proba_loc(prefix: str, coperta: str) -> str:
    """Primește încărcarea directă o copertă a noastră și cererea „doar în Reels”? Containere goale, care nu se publică."""
    uid, tok = os.environ[f"{prefix}_USER_ID"], os.environ[f"{prefix}_TOKEN"]
    out = []
    for nume, x in (("copertă", _loc(coperta, True)), ("doar în Reels", _loc(None, False)), ("copertă greșită", _loc("https://example.com/nu-exista.jpg", True))):
        r = requests.post(f"{G}/{uid}/media", timeout=60, data={"media_type": "REELS", "upload_type": "resumable", "caption": "?", "access_token": tok, **x})
        out.append(f"{nume}: " + ("primit" if r.ok else f"refuzat ({r.status_code}, cod {_subcod(r)})"))
    return "; ".join(out) + " (containerele de probă nu se publică)"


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


def _ig_resumable(uid: str, tok: str, video: Path, caption: str, sondaj=None, **loc) -> dict:
    """Încărcarea directă (resumable). `cover_url` e documentat pentru ea; `share_to_feed` nu, de aceea după publicare citim dacă a
    fost respectat (câmpul is_shared_to_feed)."""
    c = _ig_container(uid, tok, caption, sondaj, upload_type="resumable", **loc)
    cid, size = c["id"], video.stat().st_size
    with open(video, "rb") as f:
        up = requests.post(c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{V}/{cid}",
                           headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size),
                                    "Content-Type": "application/octet-stream"}, data=f, timeout=1800)
    if not up.ok:  # starea containerului spune uneori motivul exact (codul 2207xxx)
        st = requests.get(f"{G}/{cid}", params={"fields": "status_code,status", "access_token": tok}, timeout=60)
        raise RuntimeError(f"Instagram a refuzat încărcarea directă ({up.status_code}): {up.text[:600]} | container: {st.text[:200]}")
    _ig_wait(cid, tok)
    return c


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


def _ig_urca(uid: str, tok: str, video: Path, caption: str, sondaj=None, **loc) -> dict:
    """Întâi încărcarea directă; dacă serverul de încărcare Instagram o refuză, clipul e luat de Instagram de la o
    adresă publică temporară (video_url), metoda clasică a API-ului."""
    try:
        return _ig_resumable(uid, tok, video, caption, sondaj, **loc)
    except Exception as e:  # noqa: BLE001
        if not (os.environ.get("GITHUB_TOKEN") and os.environ.get("GITHUB_REPOSITORY")):
            raise
        print(f"Instagram: încărcarea directă n-a mers ({str(e)[:800]}); încerc prin video_url")  # motivul întreg: încă nu știm de ce răspunde mereu 500
        url, cleanup = _public_copy(video)
        try:
            c = _ig_container(uid, tok, caption, sondaj, video_url=url, **loc)
            _ig_wait(c["id"], tok)
        finally:
            cleanup()
        return c


def instagram_reel(prefix: str, video: Path, caption: str, sondaj=None, coperta: str | None = None, in_grila: bool = True, doar_cu_coperta: bool = False) -> dict:
    """Încarcă și publică un Reel. `sondaj` = răspunsurile sondajului de sub clip. `coperta` = adresa imaginii de copertă;
    `in_grila` = apare și în grila profilului, nu doar în fila Reels; `doar_cu_coperta` = fără copertă n-are voie în grilă
    (bucățile lui Blup cel mare).
    Întoarce {"id", "sondaj", "coperta", "grila"}: sondajul „da” (se vede sub clip), „refuzat” sau None (n-am cerut); coperta True
    dacă a fost primită; grila: ce spune Instagram despre postare (None dacă nu se poate citi)."""
    uid, tok = os.environ[f"{prefix}_USER_ID"], os.environ[f"{prefix}_TOKEN"]
    video, c = ig_ready(video), None
    if coperta:  # o copertă pe care Instagram n-o ia nu are voie să oprească postarea: clipul iese fără ea
        try:
            c = {**_ig_urca(uid, tok, video, caption, sondaj, **_loc(coperta, in_grila)), "coperta": True}
        except Exception as e:  # noqa: BLE001
            in_grila = in_grila and not doar_cu_coperta
            print(f"Instagram: coperta n-a fost primită ({str(e)[:160]}); clipul iese fără ea" + ("" if in_grila else ", doar în Reels"))
    if c is None:
        c = _ig_urca(uid, tok, video, caption, sondaj, **_loc(None, in_grila))
    stare = c.get("sondaj")
    pub = requests.post(f"{G_SONDAJ if stare == 'da' else G}/{uid}/media_publish", data={"creation_id": c["id"], "access_token": tok}, timeout=60)
    pub.raise_for_status()
    mid = pub.json()["id"]
    if stare == "da":  # clipul e deja postat: verificarea sondajului nu are voie să strice nimic
        try:
            stare = "refuzat" if "FAILURE" in str(pub.json().get("caption_add_on_attachment_status")) or not voturi(mid, tok) else "da"
        except Exception:  # noqa: BLE001
            stare = "neverificat"
    try:  # la fel: doar citim unde a apărut
        grila = requests.get(f"{G}/{mid}", params={"fields": "is_shared_to_feed", "access_token": tok}, timeout=60).json().get("is_shared_to_feed")
    except Exception:  # noqa: BLE001
        grila = None
    return {"id": mid, "sondaj": stare, "coperta": bool(c.get("coperta")), "grila": grila}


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
