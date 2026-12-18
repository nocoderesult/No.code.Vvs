"""Studiul conturilor care cresc repede, prin API-urile oficiale (nu prin scraping):

- Instagram: Business Discovery (Graph API) — datele publice ale altui cont Business/Creator, văzute din contul
  nostru Business: descrierea, urmăritorii, postările cu textul lor, ora postării, like-uri, comentarii și adresa
  clipului (pentru analiza cadrelor). Merge doar pentru conturi Business/Creator.
- YouTube: Data API v3 (căutare, statistici de canal și de clip, titluri, descrieri, etichete), cu autorizarea
  „youtube.readonly” a canalului nostru.

Rulează pe GitHub Actions (acolo sunt token-urile): .github/workflows/blup-studiu.yml. Rezultatul e un artifact
(JSON + câteva clipuri Instagram), pe care îl analizează strategul (docs/KNOWHOW.md, „Jurnal de studiu”).
În jurnale (publice) se scriu doar cifre, nu datele conturilor.

  IG_STUDY=cont1,cont2 YT_STUDY="interogare 1|interogare 2" python -m studio.kids_study
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import requests

from .publish.meta import G

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("STUDY_OUT") or ROOT / "data" / "study")

IG_FIELDS = ("username,name,biography,website,followers_count,follows_count,media_count,profile_picture_url,"
             "media.limit(50){id,caption,timestamp,like_count,comments_count,media_type,media_product_type,media_url,"
             "thumbnail_url,permalink}")


def ig_discovery(username: str, pages: int = 3) -> dict:
    """Profilul public + până la pages×50 postări (cele mai noi întâi)."""
    uid, tok = os.environ["IG_EN_USER_ID"], os.environ["IG_EN_TOKEN"]
    fields = f"business_discovery.username({username}){{{IG_FIELDS}}}"
    r = requests.get(f"{G}/{uid}", params={"fields": fields, "access_token": tok}, timeout=60)
    if r.status_code != 200:
        return {"username": username, "error": r.json().get("error", {}).get("message", r.text[:200])}
    bd = r.json()["business_discovery"]
    media = bd.get("media", {}).get("data", [])
    after = bd.get("media", {}).get("paging", {}).get("cursors", {}).get("after")
    for _ in range(pages - 1):
        if not after:
            break
        f2 = f"business_discovery.username({username}){{media.after({after}).limit(50){{{IG_FIELDS.split('{', 1)[1]}}}"
        r = requests.get(f"{G}/{uid}", params={"fields": f2, "access_token": tok}, timeout=60)
        if r.status_code != 200:
            break
        m = r.json()["business_discovery"].get("media", {})
        media += m.get("data", [])
        after = m.get("paging", {}).get("cursors", {}).get("after")
    bd["media"] = media
    return bd


def ig_download(prof: dict, dest: Path, top: int = 8, recent: int = 4) -> list[str]:
    """Clipurile cu cele mai multe like-uri + cele mai noi, ca să vedem cadrele, ritmul și sunetul."""
    vids = [m for m in prof.get("media", []) if m.get("media_type") == "VIDEO" and m.get("media_url")]
    best = sorted(vids, key=lambda m: -(m.get("like_count") or 0))[:top]
    pick = best + [m for m in vids[:recent] if m not in best]
    got = []
    dest.mkdir(parents=True, exist_ok=True)
    for m in pick:
        f = dest / f"{m['id']}.mp4"
        try:
            with requests.get(m["media_url"], timeout=120, stream=True) as r:
                r.raise_for_status()
                with open(f, "wb") as fh:
                    for chunk in r.iter_content(1 << 16):
                        fh.write(chunk)
            got.append(f.name)
        except requests.RequestException:
            f.unlink(missing_ok=True)
    return got


def _yt_token() -> str:
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_EN_CLIENT_ID"], "client_secret": os.environ["YT_EN_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_EN_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=60)
    r.raise_for_status()
    return r.json()["access_token"]


def yt_study(queries: list[str], per_query: int = 25) -> dict:
    """Pentru fiecare căutare: Shorts-urile cu cele mai multe vizualizări (ultimul an), cu statistici, plus canalele lor."""
    h = {"Authorization": f"Bearer {_yt_token()}"}
    api = "https://www.googleapis.com/youtube/v3"
    out: dict = {"queries": {}, "videos": {}, "channels": {}}
    import datetime as dt
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for q in queries:
        r = requests.get(f"{api}/search", headers=h, params={"part": "snippet", "q": q, "type": "video", "videoDuration": "short",
                                                             "order": "viewCount", "maxResults": per_query, "publishedAfter": since,
                                                             "safeSearch": "strict"}, timeout=60)
        if r.status_code != 200:
            out["queries"][q] = {"error": r.text[:300]}
            continue
        ids = [it["id"]["videoId"] for it in r.json().get("items", [])]
        out["queries"][q] = ids
        new = [i for i in ids if i not in out["videos"]]
        if new:
            v = requests.get(f"{api}/videos", headers=h, params={"part": "snippet,statistics,contentDetails,status",
                                                                  "id": ",".join(new)}, timeout=60).json()
            for it in v.get("items", []):
                s = it["snippet"]
                out["videos"][it["id"]] = {"title": s.get("title"), "description": (s.get("description") or "")[:1500],
                                           "tags": s.get("tags", []), "published": s.get("publishedAt"),
                                           "channel": s.get("channelId"), "channel_title": s.get("channelTitle"),
                                           "lang": s.get("defaultAudioLanguage") or s.get("defaultLanguage"),
                                           "duration": it.get("contentDetails", {}).get("duration"),
                                           "kids": it.get("status", {}).get("madeForKids"),
                                           "thumb": (s.get("thumbnails", {}).get("high") or {}).get("url"),
                                           **{k: int(x) for k, x in it.get("statistics", {}).items() if x.isdigit()}}
    chans = sorted({v["channel"] for v in out["videos"].values()})
    for i in range(0, len(chans), 50):
        c = requests.get(f"{api}/channels", headers=h, params={"part": "snippet,statistics", "id": ",".join(chans[i:i + 50])},
                         timeout=60).json()
        for it in c.get("items", []):
            out["channels"][it["id"]] = {"title": it["snippet"].get("title"), "description": it["snippet"].get("description", "")[:800],
                                         "country": it["snippet"].get("country"), "created": it["snippet"].get("publishedAt"),
                                         **{k: int(x) for k, x in it.get("statistics", {}).items() if str(x).isdigit()}}
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ig = [u.strip().lstrip("@") for u in os.environ.get("IG_STUDY", "").split(",") if u.strip()]
    yt = [q.strip() for q in os.environ.get("YT_STUDY", "").split("|") if q.strip()]
    n_vid = int(os.environ.get("STUDY_VIDEOS", "8"))
    for i, u in enumerate(ig):
        prof = ig_discovery(u)
        if "error" in prof:
            print(f"instagram #{i + 1}: eroare ({prof['error'][:120]})")
        else:
            prof["downloaded"] = ig_download(prof, OUT / "ig" / u, top=n_vid)
            print(f"instagram #{i + 1}: {len(prof.get('media', []))} postări, {len(prof['downloaded'])} clipuri descărcate")
        (OUT / f"ig_{u}.json").write_text(json.dumps(prof, ensure_ascii=False, indent=1))
    if yt:
        res = yt_study(yt)
        (OUT / "youtube.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        print(f"youtube: {len(yt)} căutări, {len(res['videos'])} clipuri, {len(res['channels'])} canale")
    return 0


if __name__ == "__main__":
    sys.exit(main())
