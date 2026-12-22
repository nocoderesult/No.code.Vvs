"""Rezultatele postărilor: vizualizări, aprecieri, comentarii, distribuiri, salvări și (pe YouTube) cât din clip s-a
văzut, citite prin API-urile oficiale cu aceleași autorizări ca postarea. Se rulează la începutul fiecărei rulări a
automatizării; fiecare postare din ultimele 8 zile primește o măsurătoare nouă, iar prima măsurătoare după 48 h
devine „at48”, rezultatul pe care îl folosește învățarea (studio/kids_learn.py). Starea: state/kids_metrics.json.

O platformă fără permisiunea de citire (autorizare veche, fără scope-ul de statistici) e sărită și apare în raport
(„needs_scope”), ca strategul să-ți ceară reautorizarea doar pentru ea.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import traceback
from pathlib import Path

import requests

from . import kids_guard as guard
from .publish import meta as meta_pub
from .publish import tiktok as tt_pub
from .publish import youtube as yt_pub

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "state" / "kids_posts.json"
METRICS = ROOT / "state" / "kids_metrics.json"
FOLLOWERS = ROOT / "state" / "kids_followers.json"  # {„instagram:ro”: [[ora, câți], …]}: creșterea fiecărui cont
G = meta_pub.G
KEEP_DAYS = 8


def _now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def _load(p: Path, default):
    try:
        return json.loads(p.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default


# —— YouTube: statisticile publice + raportul Analytics (procent vizionat, distribuiri, abonați câștigați) ——
def _youtube(prefix: str, ids: list[str]) -> dict[str, dict]:
    tok = yt_pub._token(prefix)
    h = {"Authorization": f"Bearer {tok}"}
    out: dict[str, dict] = {}
    for i in range(0, len(ids), 50):
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", params={"part": "statistics,status", "id": ",".join(ids[i:i + 50])}, headers=h, timeout=60)
        r.raise_for_status()
        for it in r.json().get("items", []):
            s = it.get("statistics", {})
            out[it["id"]] = {"views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)), "comments": int(s.get("commentCount", 0)),
                             "public": it.get("status", {}).get("privacyStatus") == "public"}
    try:  # Analytics are întârziere de 1–2 zile; lipsa lui nu oprește nimic
        start = (_now() - dt.timedelta(days=KEEP_DAYS + 2)).date().isoformat()
        r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=h, timeout=60, params={
            "ids": "channel==MINE", "startDate": start, "endDate": _now().date().isoformat(), "dimensions": "video",
            "metrics": "views,averageViewPercentage,shares,subscribersGained", "filters": "video==" + ",".join(ids[:200]), "maxResults": 200})
        if r.ok:
            cols = [c["name"] for c in r.json().get("columnHeaders", [])]
            for row in r.json().get("rows", []) or []:
                d = dict(zip(cols, row))
                o = out.setdefault(d["video"], {})
                o["avg_pct"] = float(d.get("averageViewPercentage") or 0)
                o["shares"] = int(d.get("shares") or 0)
                o["subs"] = int(d.get("subscribersGained") or 0)
    except Exception:  # noqa: BLE001
        pass
    return out


# —— Instagram: metricile Reels (views a înlocuit plays / video_views). Primul set aduce și cât la sută trec mai departe în
# primele 3 secunde (reels_skip_rate) și redistribuirile (reposts): cele mai bune semne despre cârlig și despre clip ——
IG_METRICS = ["views,reach,likes,comments,shares,saved,ig_reels_avg_watch_time,reels_skip_rate,reposts",
              "views,reach,likes,comments,shares,saved,ig_reels_avg_watch_time", "views,likes,comments,shares,saved", "reach,likes,comments,shares,saved"]
IG_RENUNTA = 3  # un set refuzat la atâtea postări la rând nu mai e cerut în rularea asta (limita Meta de apeluri pe oră)


def _instagram(prefix: str, ids: list[str]) -> dict[str, dict]:
    tok = os.environ[f"{prefix}_TOKEN"]
    out: dict[str, dict] = {}
    refuz, lipsa = dict.fromkeys(IG_METRICS, 0), ""
    cu_sondaj = {str(p.get("id")) for p in _load(POSTS, []) if p.get("sondaj") in ("da", "neverificat")}
    for mid in ids:
        for ms in IG_METRICS:
            if refuz[ms] >= IG_RENUNTA:
                continue
            r = requests.get(f"{G}/{mid}/insights", params={"metric": ms, "access_token": tok}, timeout=60)
            if r.ok:
                d = {x["name"]: (x.get("values") or [{}])[0].get("value", x.get("total_value", {}).get("value", 0)) for x in r.json().get("data", [])}
                out[mid] = {"views": int(d.get("views") or d.get("reach") or 0), "likes": int(d.get("likes") or 0), "comments": int(d.get("comments") or 0),
                            "shares": int(d.get("shares") or 0), "saves": int(d.get("saved") or 0)}
                if d.get("ig_reels_avg_watch_time"):
                    out[mid]["avg_watch_ms"] = float(d["ig_reels_avg_watch_time"])
                if d.get("reach"):
                    out[mid]["reach"] = int(d["reach"])
                if d.get("reposts"):
                    out[mid]["reposts"] = int(d["reposts"])
                if d.get("reels_skip_rate") is not None and out[mid]["views"]:  # la 0 vizualizări, 0% nu spune nimic
                    sk = float(d["reels_skip_rate"])
                    out[mid]["skip_rate"] = round(sk * 100 if 0 < sk <= 1 else sk, 1)  # mereu în procente
                refuz[ms] = 0
                break
            if "does not exist" in r.text:  # postarea a fost ștearsă sau înlocuită de mână: doar ea rămâne fără cifre
                lipsa = r.text[:300]
                break
            refuz[ms] += 1
            if r.status_code in (401, 403) or "permission" in r.text.lower():
                raise PermissionError(r.text[:300])
        if mid in cu_sondaj and mid in out:  # sondajul de sub clip: câți au votat și ce
            try:
                v = meta_pub.voturi(mid, tok)
            except (RuntimeError, requests.RequestException):  # fără voturi, celelalte cifre rămân bune
                v = None
            if v:
                out[mid]["votes"], out[mid]["poll"] = v["total"], v["parti"]
    if lipsa and not out:  # Meta răspunde la fel și când token-ul nu mai are dreptul să vadă contul
        raise PermissionError(lipsa)
    return out


# —— Facebook Reels pe Pagină ——
def _facebook(prefix: str, ids: list[str]) -> dict[str, dict]:
    tok = os.environ[f"{prefix}_TOKEN"]
    out: dict[str, dict] = {}
    for vid in ids:
        o: dict = {}
        r = requests.get(f"{G}/{vid}/video_insights", params={"metric": "blue_reels_play_count,post_video_avg_time_watched,post_video_social_actions",
                                                               "access_token": tok}, timeout=60)
        if r.status_code in (401, 403):
            raise PermissionError(r.text[:300])
        if r.ok:
            for x in r.json().get("data", []):
                v = (x.get("values") or [{}])[0].get("value", 0)
                if x["name"] == "blue_reels_play_count":
                    o["views"] = int(v or 0)
                elif x["name"] == "post_video_avg_time_watched":
                    o["avg_watch_ms"] = float(v or 0)
                elif x["name"] == "post_video_social_actions" and isinstance(v, dict):
                    o["shares"], o["comments"] = int(v.get("share", 0)), int(v.get("comment", 0))
        r = requests.get(f"{G}/{vid}", params={"fields": "likes.summary(true).limit(0)", "access_token": tok}, timeout=60)
        if r.ok:
            o["likes"] = int(r.json().get("likes", {}).get("summary", {}).get("total_count", 0))
        if o:
            out[vid] = o
    return out


# —— TikTok: doar postările publice (după auditul aplicației) au id de video și statistici ——
def _tiktok(prefix: str, ids: list[str]) -> dict[str, dict]:
    tok, new_refresh = tt_pub._token(prefix)
    os.environ[f"{prefix}_REFRESH_TOKEN"] = new_refresh  # îl salvează autopost la final (set_secret)
    h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
    out: dict[str, dict] = {}
    for i in range(0, len(ids), 20):
        r = requests.post(f"{tt_pub.API}/video/query/", params={"fields": "id,view_count,like_count,comment_count,share_count"}, headers=h,
                          json={"filters": {"video_ids": ids[i:i + 20]}}, timeout=60)
        if r.status_code in (401, 403) or "scope" in r.text.lower():
            raise PermissionError(r.text[:300])
        r.raise_for_status()
        for v in r.json().get("data", {}).get("videos", []):
            out[str(v["id"])] = {"views": int(v.get("view_count", 0)), "likes": int(v.get("like_count", 0)),
                                 "comments": int(v.get("comment_count", 0)), "shares": int(v.get("share_count", 0))}
    return out


FETCH = {"youtube": (_youtube, "YT", yt_pub.configured), "instagram": (_instagram, "IG", meta_pub.configured_ig),
         "facebook": (_facebook, "FB", meta_pub.configured_fb), "tiktok": (_tiktok, "TT", tt_pub.configured)}


def due(now: dt.datetime | None = None) -> bool:
    """Rularea de la fiecare oră măsoară doar când e nevoie: la cel mult 3 ore o dată și imediat ce o postare trece de
    6 h / 48 h (vârstele din care învață automatizarea). Așa istoricul nu crește cu câte o măsurătoare pe oră."""
    now = now or _now()
    metrics = _load(METRICS, {})
    last = max((s["t"] for r in metrics.values() for s in r.get("snaps", [])), default=None)
    if not last or now - dt.datetime.fromisoformat(last) >= dt.timedelta(hours=3):
        return True
    for p in _load(POSTS, []):
        vid = p.get("video_id") or (p.get("id") if p.get("platform") != "tiktok" else None)
        if not p.get("ok") or not vid or vid == "dry-run" or p.get("private"):
            continue
        age_h = (now - dt.datetime.fromisoformat(p["time"])).total_seconds() / 3600
        rec = metrics.get(f"{p['platform']}:{vid}", {})
        if (6 <= age_h < 48 and "at6" not in rec) or (48 <= age_h < KEEP_DAYS * 24 and "at48" not in rec):
            return True
    return False


def note_followers(counts: dict[str, int], now: dt.datetime) -> str:
    """Trece în istoric urmăritorii de acum: o linie nouă doar când numărul s-a schimbat sau a trecut o zi."""
    hist = _load(FOLLOWERS, {})
    for k, n in counts.items():
        h = hist.setdefault(k, [])
        if not h or h[-1][1] != n or now - dt.datetime.fromisoformat(h[-1][0]) >= dt.timedelta(hours=20):
            hist[k] = (h + [[now.isoformat(timespec="minutes"), n]])[-1000:]
    FOLLOWERS.parent.mkdir(parents=True, exist_ok=True)
    FOLLOWERS.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return " · ".join(f"{k} {n}" for k, n in counts.items())


def refresh() -> dict:
    """Măsoară postările din ultimele 8 zile. Întoarce un rezumat pentru jurnal."""
    posts = _load(POSTS, [])
    metrics = _load(METRICS, {})
    now = _now()
    # TikTok: id-ul public al postării apare după moderare → îl aflăm acum, pentru postările care nu-l au încă
    for p in posts:
        if p.get("platform") == "tiktok" and p.get("ok") and p.get("publish_id") and not p.get("video_id"):
            prefix = f"TT_{p['lang'].upper()}"
            age_h = (now - dt.datetime.fromisoformat(p["time"])).total_seconds() / 3600
            if tt_pub.configured(prefix) and age_h < KEEP_DAYS * 24:
                try:
                    vid, new_refresh = tt_pub.post_id(prefix, p["publish_id"])
                    os.environ[f"{prefix}_REFRESH_TOKEN"] = new_refresh
                    if vid:
                        p["video_id"] = vid
                except Exception:  # noqa: BLE001
                    pass
    if posts:
        POSTS.write_text(json.dumps(posts, ensure_ascii=False, indent=1))
    todo: dict[tuple[str, str], list[dict]] = {}
    for p in posts:
        vid = p.get("video_id") or (p.get("id") if p.get("platform") != "tiktok" else None)
        if not p.get("ok") or not vid or vid == "dry-run" or p.get("private"):
            continue  # postările private (înainte de audit) nu spun nimic despre public
        age_h = (now - dt.datetime.fromisoformat(p["time"])).total_seconds() / 3600
        key = f"{p['platform']}:{vid}"
        rec = metrics.setdefault(key, {"platform": p["platform"], "lang": p["lang"], "episode": p.get("episode"), "posted": p["time"], "snaps": []})
        if age_h < 2 or age_h > KEEP_DAYS * 24:
            continue
        todo.setdefault((p["platform"], p["lang"]), []).append({"vid": str(vid), "age_h": age_h, "key": key})
    summary: dict = {}
    locked: set[tuple[str, str]] = set()
    for (plat, lang), items in todo.items():
        fn, pre, ok = FETCH[plat]
        prefix = f"{pre}_{lang.upper()}"
        if not ok(prefix):
            continue
        try:
            got = fn(prefix, [x["vid"] for x in items])
        except PermissionError as e:
            summary[f"{plat}:{lang}"] = f"needs_scope: {str(e)[:160]}"
            continue
        except Exception as e:  # noqa: BLE001
            summary[f"{plat}:{lang}"] = f"eroare: {type(e).__name__}: {str(e)[:160]}"
            traceback.print_exc()
            continue
        n = 0
        for x in items:
            m = got.get(x["vid"])
            if not m:
                continue
            rec = metrics[x["key"]]
            if m.pop("public", True) is False:
                rec["private"] = True  # blocat ca privat de platformă: scos din învățare
                locked.add((plat, lang))
            snap = {"t": now.isoformat(timespec="seconds"), "age_h": round(x["age_h"], 1), **m}
            rec["snaps"] = (rec["snaps"] + [snap])[-40:]
            if "at6" not in rec and x["age_h"] >= 6:  # semnalul timpuriu: din el învață automatizarea în primele zile
                rec["at6"] = snap
            if "at48" not in rec and x["age_h"] >= 48:
                rec["at48"] = snap
            n += 1
        summary[f"{plat}:{lang}"] = f"{n}/{len(items)} măsurate"
    for plat, lang in locked:  # YouTube a blocat clipurile ca private (proiect neauditat): oprim canalul până la audit
        if guard._state().get(f"{plat}:{lang}", {}).get("reason") != "unaudited":
            summary[f"{plat}:{lang}"] += " — " + guard.record_error(plat, lang, "unaudited: clipuri blocate ca private")
    METRICS.parent.mkdir(parents=True, exist_ok=True)
    METRICS.write_text(json.dumps(metrics, ensure_ascii=False, indent=1))
    try:  # ținta e numărul de urmăritori: îl notăm la fiecare măsurare
        from . import kids_accounts
        summary["urmăritori"] = note_followers(kids_accounts.all_followers(), now)
    except Exception as e:  # noqa: BLE001 — fără el, măsurarea postărilor rămâne bună
        summary["urmăritori"] = f"eroare: {type(e).__name__}"
    return summary


if __name__ == "__main__":
    print(json.dumps(refresh(), ensure_ascii=False, indent=1))
