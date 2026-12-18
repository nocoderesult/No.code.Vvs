"""Studiul conturilor care cresc repede, prin API-urile oficiale (nu prin scraping):

- Instagram: Business Discovery (Graph API) — datele publice ale altui cont Business/Creator, văzute din contul
  nostru Business: descrierea, urmăritorii, postările cu textul lor, ora postării, like-uri, comentarii și adresa
  clipului (pentru analiza cadrelor). Merge doar pentru conturi Business/Creator.
- Instagram: Hashtag Search (top_media) — postările de top de la un hashtag (fără numele contului).
- YouTube: Data API v3 (căutare, statistici de canal și de clip, titluri, descrieri, etichete, plus ultimele
  clipuri ale celor mai mari canale găsite, pentru ritmul și orele de postare), cu autorizarea „youtube.readonly”.

Rulează pe GitHub Actions (acolo sunt token-urile): .github/workflows/blup-studiu.yml. Rezultatul (JSON + câteva
clipuri, pentru analiza cadrelor) se criptează cu cheia publică a strategului înainte să devină artifact, fiindcă
repo-ul e public: clipurile altor creatori nu ajung la nimeni altcineva. În jurnale (publice) se scriu doar cifre,
iar numele conturilor sunt mascate.

  python -m studio.kids_study cheie DIR            # perechea de chei; afișează cheia publică pentru workflow
  python -m studio.kids_study deschide ART CHEIE OUT  # decriptează artifactul descărcat (ART = dosarul lui)
  IG_STUDY=cont1,cont2 IG_TAGS=tag1,tag2 YT_STUDY="interogare 1|interogare 2" python -m studio.kids_study
"""
from __future__ import annotations

import base64
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

import requests

from .publish.meta import G

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("STUDY_OUT") or ROOT / "data" / "study")

MEDIA_FULL = ("id,caption,timestamp,like_count,comments_count,media_type,media_product_type,media_url,thumbnail_url,"
              "permalink")
MEDIA_MIN = "id,caption,timestamp,like_count,comments_count,media_type,media_url,permalink"
PROFILE = "username,name,biography,website,followers_count,follows_count,media_count,profile_picture_url"


def _bd(username: str, media: str, after: str | None = None) -> requests.Response:
    uid, tok = os.environ["IG_EN_USER_ID"], os.environ["IG_EN_TOKEN"]
    edge = f"media.after({after}).limit(50){{{media}}}" if after else f"media.limit(50){{{media}}}"
    head = "" if after else PROFILE + ","
    return requests.get(f"{G}/{uid}", params={"fields": f"business_discovery.username({username}){{{head}{edge}}}",
                                              "access_token": tok}, timeout=60)


def _err(r: requests.Response) -> str:
    try:
        return r.json().get("error", {}).get("message", r.text[:200])
    except ValueError:
        return r.text[:200]


def ig_discovery(username: str, pages: int = 3) -> dict:
    """Profilul public + până la pages×50 postări (cele mai noi întâi)."""
    media = MEDIA_FULL
    r = _bd(username, media)
    if r.status_code != 200:  # unele câmpuri nu există la toate versiunile: reîncerc cu setul minim
        media = MEDIA_MIN
        r = _bd(username, media)
    if r.status_code != 200:
        return {"username": username, "error": _err(r)}
    bd = r.json()["business_discovery"]
    items = bd.get("media", {}).get("data", [])
    after = bd.get("media", {}).get("paging", {}).get("cursors", {}).get("after")
    for _ in range(pages - 1):
        if not after:
            break
        r = _bd(username, media, after)
        if r.status_code != 200:
            break
        m = r.json()["business_discovery"].get("media", {})
        items += m.get("data", [])
        after = m.get("paging", {}).get("cursors", {}).get("after")
    bd["media"] = items
    return bd


def ig_hashtags(tags: list[str]) -> dict:
    """Postările de top de la fiecare hashtag (Instagram nu dă numele contului aici, doar textul și cifrele)."""
    uid, tok = os.environ["IG_EN_USER_ID"], os.environ["IG_EN_TOKEN"]
    out: dict = {}
    for t in tags:
        r = requests.get(f"{G}/ig_hashtag_search", params={"user_id": uid, "q": t, "access_token": tok}, timeout=60)
        if r.status_code != 200 or not r.json().get("data"):
            out[t] = {"error": _err(r) if r.status_code != 200 else "negăsit"}
            continue
        hid = r.json()["data"][0]["id"]
        got: list = []
        url, params = f"{G}/{hid}/top_media", {"user_id": uid, "fields": MEDIA_MIN, "limit": 50, "access_token": tok}
        for _ in range(2):
            r = requests.get(url, params=params, timeout=60)
            if r.status_code != 200:
                if not got:
                    got = [{"error": _err(r)}]
                break
            got += r.json().get("data", [])
            url, params = r.json().get("paging", {}).get("next"), None
            if not url:
                break
        out[t] = {"id": hid, "top": got}
    return out


def _download(items: list[dict], dest: Path) -> list[str]:
    got = []
    dest.mkdir(parents=True, exist_ok=True)
    for m in items:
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


def _videos(items: list[dict]) -> list[dict]:
    return [m for m in items if m.get("media_type") == "VIDEO" and m.get("media_url")]


def ig_download(prof: dict, dest: Path, top: int = 8, recent: int = 4) -> list[str]:
    """Clipurile cu cele mai multe like-uri + cele mai noi, ca să vedem cadrele, ritmul și sunetul."""
    vids = _videos(prof.get("media", []))
    best = sorted(vids, key=lambda m: -(m.get("like_count") or 0))[:top]
    return _download(best + [m for m in vids[:recent] if m not in best], dest)


def _yt_token() -> str:
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_EN_CLIENT_ID"], "client_secret": os.environ["YT_EN_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_EN_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=60)
    r.raise_for_status()
    return r.json()["access_token"]


def _video_rows(api: str, h: dict, ids: list[str]) -> dict:
    out = {}
    for i in range(0, len(ids), 50):
        v = requests.get(f"{api}/videos", headers=h, params={"part": "snippet,statistics,contentDetails,status",
                                                              "id": ",".join(ids[i:i + 50])}, timeout=60).json()
        for it in v.get("items", []):
            s = it["snippet"]
            out[it["id"]] = {"title": s.get("title"), "description": (s.get("description") or "")[:1500],
                             "tags": s.get("tags", []), "published": s.get("publishedAt"),
                             "channel": s.get("channelId"), "channel_title": s.get("channelTitle"),
                             "lang": s.get("defaultAudioLanguage") or s.get("defaultLanguage"),
                             "duration": it.get("contentDetails", {}).get("duration"),
                             "kids": it.get("status", {}).get("madeForKids"),
                             "thumb": (s.get("thumbnails", {}).get("high") or {}).get("url"),
                             **{k: int(x) for k, x in it.get("statistics", {}).items() if str(x).isdigit()}}
    return out


def yt_study(queries: list[str], per_query: int = 25, top_channels: int = 10) -> dict:
    """Pentru fiecare căutare: Shorts-urile cu cele mai multe vizualizări (ultimul an), cu statistici; apoi canalele
    lor și ultimele 50 de clipuri ale celor mai mari (ritmul și orele de postare)."""
    h = {"Authorization": f"Bearer {_yt_token()}"}
    api = "https://www.googleapis.com/youtube/v3"
    out: dict = {"queries": {}, "videos": {}, "channels": {}, "uploads": {}}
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
        out["videos"].update(_video_rows(api, h, [i for i in ids if i not in out["videos"]]))
    chans = sorted({v["channel"] for v in out["videos"].values()})
    for i in range(0, len(chans), 50):
        c = requests.get(f"{api}/channels", headers=h, params={"part": "snippet,statistics,contentDetails",
                                                               "id": ",".join(chans[i:i + 50])}, timeout=60).json()
        for it in c.get("items", []):
            out["channels"][it["id"]] = {"title": it["snippet"].get("title"), "description": it["snippet"].get("description", "")[:800],
                                         "country": it["snippet"].get("country"), "created": it["snippet"].get("publishedAt"),
                                         "uploads": it.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads"),
                                         **{k: int(x) for k, x in it.get("statistics", {}).items() if str(x).isdigit()}}
    # canalele cu cele mai multe vizualizări în topuri: ultimele lor 50 de clipuri
    hits: dict = {}
    for v in out["videos"].values():
        hits[v["channel"]] = hits.get(v["channel"], 0) + v.get("viewCount", 0)
    best = sorted(out["channels"], key=lambda c: -hits.get(c, 0))[:top_channels]
    for cid in best:
        pl = out["channels"][cid].get("uploads")
        if not pl:
            continue
        r = requests.get(f"{api}/playlistItems", headers=h, params={"part": "contentDetails", "playlistId": pl,
                                                                    "maxResults": 50}, timeout=60)
        if r.status_code != 200:
            continue
        ids = [it["contentDetails"]["videoId"] for it in r.json().get("items", [])]
        rows = _video_rows(api, h, ids)
        out["uploads"][cid] = [{"id": k, **{x: v.get(x) for x in ("title", "published", "duration", "viewCount",
                                                                    "likeCount", "commentCount", "kids")}}
                               for k, v in rows.items()]
    return out


def run() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ig = [u.strip().lstrip("@") for u in os.environ.get("IG_STUDY", "").split(",") if u.strip()]
    tags = [t.strip().lstrip("#") for t in os.environ.get("IG_TAGS", "").split(",") if t.strip()]
    yt = [q.strip() for q in os.environ.get("YT_STUDY", "").split("|") if q.strip()]
    n_vid = int(os.environ.get("STUDY_VIDEOS") or "8")
    for i, u in enumerate(ig):
        prof = ig_discovery(u)
        if "error" in prof:
            print(f"instagram #{i + 1}: eroare")
        else:
            prof["downloaded"] = ig_download(prof, OUT / "ig" / u, top=n_vid)
            print(f"instagram #{i + 1}: {len(prof.get('media', []))} postări, {len(prof['downloaded'])} clipuri descărcate")
        (OUT / f"ig_{u}.json").write_text(json.dumps(prof, ensure_ascii=False, indent=1))
    if tags:
        res = ig_hashtags(tags)
        allv = [m for t in res.values() for m in _videos(t.get("top", []))]
        uniq = list({m["id"]: m for m in allv}.values())
        best = sorted(uniq, key=lambda m: -(m.get("like_count") or 0))[:n_vid]
        res["_downloaded"] = _download(best, OUT / "tags")
        (OUT / "hashtags.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        ok = sum(1 for t in tags if "top" in res.get(t, {}))
        print(f"hashtaguri: {ok}/{len(tags)} găsite, {len(uniq)} clipuri, {len(res['_downloaded'])} descărcate")
    if yt:
        res = yt_study(yt)
        (OUT / "youtube.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        print(f"youtube: {len(yt)} căutări, {len(res['videos'])} clipuri, {len(res['channels'])} canale, "
              f"{len(res['uploads'])} canale cu ultimele postări")
    return 0


def keygen(d: Path) -> int:
    """Perechea de chei: privata rămâne la strateg, publica (base64, un rând) se dă workflow-ului."""
    d.mkdir(parents=True, exist_ok=True)
    priv, pub = d / "studiu_privat.pem", d / "studiu_public.pem"
    subprocess.run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072", "-out", str(priv)],
                   check=True, capture_output=True)
    os.chmod(priv, 0o600)
    subprocess.run(["openssl", "pkey", "-in", str(priv), "-pubout", "-out", str(pub)], check=True, capture_output=True)
    print(base64.b64encode(pub.read_bytes()).decode())
    return 0


def open_artifact(art: Path, priv: Path, out: Path) -> int:
    """Decriptează studiu.tgz.enc cu cheie.enc (RSA-OAEP) și îl despachetează în out (un dosar nou, gol)."""
    out.mkdir(parents=True, exist_ok=False)
    k = out.parent / (out.name + ".k")
    tgz = out.parent / (out.name + ".tgz")
    try:
        subprocess.run(["openssl", "pkeyutl", "-decrypt", "-inkey", str(priv), "-pkeyopt", "rsa_padding_mode:oaep",
                        "-pkeyopt", "rsa_oaep_md:sha256", "-in", str(art / "cheie.enc"), "-out", str(k)], check=True)
        subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-pass", f"file:{k}",
                        "-in", str(art / "studiu.tgz.enc"), "-out", str(tgz)], check=True)
        subprocess.run(["tar", "xzf", str(tgz), "-C", str(out), "--no-same-owner", "--no-same-permissions"], check=True)
    finally:
        k.unlink(missing_ok=True)
        tgz.unlink(missing_ok=True)
    print(f"deschis în {out}")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["cheie"] and len(argv) == 2:
        return keygen(Path(argv[1]))
    if argv[:1] == ["deschide"] and len(argv) == 4:
        return open_artifact(Path(argv[1]), Path(argv[2]), Path(argv[3]))
    if argv:
        print(__doc__)
        return 2
    return run()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
