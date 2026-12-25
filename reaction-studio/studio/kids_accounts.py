"""Cui aparține fiecare set de secrete: canalul YouTube, Pagina Facebook, contul Instagram și contul TikTok.

La autorizare se poate alege din greșeală alt cont, de exemplu canalul personal în loc de canalul Blup. Paza de aici
verifică, înainte de orice randare, că fiecare canal pe care s-ar posta are „Blup” în nume sau în handle (alt cuvânt
se poate pune în variabila EXPECT_NAME). Dacă un canal nu trece verificarea, nu se postează nimic pe el: rămâne
oprit, fără pauză, până când autorizarea e refăcută cu contul corect.

  python -m studio.kids_accounts    # tabelul cu conturile (cod 1 dacă vreunul e greșit sau nu răspunde)
                                    # + câți urmăritori au, câți le-au deschis profilul + de unde vin vizualizările pe YouTube
                                    # + dacă numele, textul și linkul de pe profil sunt cele din brand/README.md
                                    # + starea de acum a postărilor din ultimele 48 h

Se afișează doar numele conturilor Blup (titlul canalului, @handle, numele Paginii). Token-urile nu apar niciodată,
iar numele unui cont greșit (poate fi unul personal) nu e scris nici el, pentru că jurnalele repo-ului sunt publice.
"""
from __future__ import annotations

import os
import subprocess
import sys

import requests

from .publish import meta, tiktok, youtube

LANGS = ("EN", "RO")
# platformă → (prefixul secretelor, funcția care spune dacă secretele există)
PLATFORMS = {"youtube": ("YT", youtube.configured), "instagram": ("IG", meta.configured_ig),
             "facebook": ("FB", meta.configured_fb), "tiktok": ("TT", tiktok.configured)}
_cache: dict[tuple[str, str], dict] = {}


class WrongAccount(RuntimeError):
    """Secretele sunt valide, dar aparțin altui cont decât celui Blup (sau contului Google îi lipsește canalul)."""


def expected() -> str:
    return (os.environ.get("EXPECT_NAME") or "blup").strip().lower()


def _get(url: str, *, params: dict | None = None, headers: dict | None = None) -> dict:
    """GET care, la eroare, raportează doar codul și mesajul platformei (niciodată adresa, care poate conține token-ul)."""
    try:
        r = requests.get(url, params=params, headers=headers, timeout=60)
    except requests.RequestException as e:
        raise RuntimeError(f"rețea: {type(e).__name__}") from None
    try:
        body = r.json()
    except ValueError:
        body = {}
    if r.status_code >= 400:
        err = body.get("error") if isinstance(body, dict) else None
        msg = err.get("message", "") if isinstance(err, dict) else str(err or r.text[:160])
        raise RuntimeError(f"HTTP {r.status_code}: {msg[:200]}")
    return body


def identity(plat: str, L: str) -> dict:
    """{"name", "handle", "id"} al contului în care ar posta automatizarea pe platforma plat, în limba L."""
    key = (plat, L)
    if key in _cache:
        return _cache[key]
    if plat == "youtube":
        tok = youtube._token(f"YT_{L}")
        items = _get("https://www.googleapis.com/youtube/v3/channels", params={"part": "snippet", "mine": "true"},
                     headers={"Authorization": f"Bearer {tok}"}).get("items") or []
        if not items:
            raise WrongAccount("contul Google autorizat nu are niciun canal YouTube")
        sn = items[0].get("snippet", {})
        who = {"name": sn.get("title", ""), "handle": sn.get("customUrl", ""), "id": items[0].get("id", "")}
    elif plat == "instagram":
        uid, tok = os.environ[f"IG_{L}_USER_ID"], os.environ[f"IG_{L}_TOKEN"]
        j = _get(f"{meta.G}/{uid}", params={"fields": "username,name", "access_token": tok})
        who = {"name": j.get("name") or j.get("username", ""), "handle": "@" + j.get("username", ""), "id": uid}
    elif plat == "facebook":
        pid, tok = os.environ[f"FB_{L}_PAGE_ID"], os.environ[f"FB_{L}_TOKEN"]
        j = _get(f"{meta.G}/{pid}", params={"fields": "name,username", "access_token": tok})
        who = {"name": j.get("name", ""), "handle": "@" + j["username"] if j.get("username") else "", "id": pid}
    elif plat == "tiktok":
        tok, new_refresh = tiktok._token(f"TT_{L}")
        os.environ[f"TT_{L}_REFRESH_TOKEN"] = new_refresh  # TikTok îl poate schimba; îl salvează cine ne-a chemat
        u = _get(f"{tiktok.API}/user/info/", params={"fields": "open_id,display_name"},
                 headers={"Authorization": f"Bearer {tok}"}).get("data", {}).get("user", {})
        who = {"name": u.get("display_name", ""), "handle": "", "id": u.get("open_id", "")}
    else:
        raise ValueError(plat)
    _cache[key] = who
    return who


def label(who: dict) -> str:
    return f"„{who['name']}” {who.get('handle', '')}".strip()


def check(plat: str, L: str) -> dict:
    """Identitatea contului, dacă e al lui Blup; altfel WrongAccount (iar pe canalul ăsta nu se postează)."""
    who = identity(plat, L)
    if expected() not in f"{who['name']} {who.get('handle', '')}".lower():
        # numele contului greșit nu-l scriem: jurnalele și istoricul sunt publice, iar poate fi un cont personal
        raise WrongAccount(f"secretele {plat} {L} duc la un cont care nu e Blup (numele nu conține „{expected()}”): "
                           f"refă autorizarea {plat} {L} cu reaction-studio/scripts/blup-setup.sh și alege contul Blup {L}")
    return who


PAGE_FIELDS = ("is_published", "followers_count", "fan_count", "verification_status", "category", "link")


def page_info(L: str) -> str:
    """Pagina Facebook, pentru diagnoză (nu oprește nimic): e publicată, câți urmăritori are, are restricții de țară
    sau de vârstă? Un câmp fără permisiune apare cu „?”, fără să le strice pe celelalte."""
    pid, tok = os.environ[f"FB_{L}_PAGE_ID"], os.environ[f"FB_{L}_TOKEN"]
    out = []
    for f in PAGE_FIELDS:
        try:
            out.append(f"{f}={_get(f'{meta.G}/{pid}', params={'fields': f, 'access_token': tok}).get(f)}")
        except Exception as e:  # noqa: BLE001
            out.append(f"{f}=? ({str(e)[:80]})")
    try:
        st = _get(f"{meta.G}/{pid}/settings", params={"access_token": tok}).get("data") or []
        lim = [f"{x.get('setting')}={x.get('value')}" for x in st if "RESTRICT" in str(x.get("setting", "")).upper()]
        out.append("restricții: " + (", ".join(lim) if lim else "niciuna"))
    except Exception as e:  # noqa: BLE001
        out.append(f"restricții=? ({str(e)[:80]})")
    return " · ".join(out)


def followers(plat: str, L: str) -> int | None:
    """Câți urmăritori are contul acum (abonați, pe YouTube). None: platforma nu spune numărul."""
    if plat == "youtube":
        tok = youtube._token(f"YT_{L}")
        items = _get("https://www.googleapis.com/youtube/v3/channels", params={"part": "statistics", "mine": "true"},
                     headers={"Authorization": f"Bearer {tok}"}).get("items") or []
        st = items[0].get("statistics", {}) if items else {}
        n = None if st.get("hiddenSubscriberCount") else st.get("subscriberCount")
    elif plat == "instagram":
        n = _get(f"{meta.G}/{os.environ[f'IG_{L}_USER_ID']}", params={"fields": "followers_count", "access_token": os.environ[f"IG_{L}_TOKEN"]}).get("followers_count")
    elif plat == "facebook":
        n = _get(f"{meta.G}/{os.environ[f'FB_{L}_PAGE_ID']}", params={"fields": "followers_count", "access_token": os.environ[f"FB_{L}_TOKEN"]}).get("followers_count")
    else:
        return None  # TikTok cere un scope în plus (user.info.stats)
    return None if n is None else int(n)


def all_followers() -> dict[str, int]:
    """{„instagram:ro”: 12, …} pentru toate conturile conectate; un cont care nu răspunde lipsește, fără să le oprească pe
    celelalte."""
    out: dict[str, int] = {}
    for plat, (pre, ok) in PLATFORMS.items():
        for L in LANGS:
            if not ok(f"{pre}_{L}"):
                continue
            try:
                n = followers(plat, L)
            except Exception:  # noqa: BLE001
                continue
            if n is not None:
                out[f"{plat}:{L.lower()}"] = n
    return out


def vizite_profil(L: str, zile: int) -> int | None:
    """De câte ori a fost deschis profilul de Instagram în ultimele zile (Meta le numără cu până la 48 h întârziere). Un Reel nu spune câți
    urmăritori a adus, așa că de aici se vede unde se pierd: între clip și profil sau între profil și „Urmărește”."""
    import time
    acum = int(time.time())
    d = _get(f"{meta.G}/{os.environ[f'IG_{L}_USER_ID']}/insights", params={"metric": "profile_views", "period": "day", "metric_type": "total_value",
             "since": acum - zile * 86400, "until": acum, "access_token": os.environ[f"IG_{L}_TOKEN"]}).get("data") or [{}]
    return (d[0].get("total_value") or {}).get("value")


def vazute(masuri: dict, lang: str, zile: int, acum) -> int:
    """Vizualizările strânse pe Instagram în ultimele zile, din măsurătorile păstrate (`kids_metrics.METRICS`)."""
    import datetime as dt
    de_la, tot = acum - dt.timedelta(days=zile), 0
    for m in masuri.values():
        if m.get("platform") == "instagram" and m.get("lang") == lang:
            v = sorted((dt.datetime.fromisoformat(s["t"]), s["views"]) for s in m.get("snaps", []) if s.get("views") is not None)
            tot += v[-1][1] - max([x for t, x in v if t <= de_la], default=0) if v else 0
    return tot


def vizite(L: str) -> str:
    """„21 în 7 zile (1,9 la mia de vizualizări)”: cifra cu care se vede dacă un clip îi face pe oameni să ajungă pe profil."""
    import datetime as dt
    import json

    from . import kids_metrics
    masuri = json.loads(kids_metrics.METRICS.read_text(encoding="utf-8")) if kids_metrics.METRICS.exists() else {}
    out = []
    for z in (2, 7):
        n, v = vizite_profil(L, z), vazute(masuri, L.lower(), z, dt.datetime.now(dt.timezone.utc))
        out.append(f"{n} în {z} zile" + (f" ({1000 * n / v:.1f} la mia de vizualizări)".replace(".", ",") if n is not None and v else ""))
    return " · ".join(out)


def profil_dorit(L: str) -> dict:
    """Numele, textul și linkul care trebuie să fie pe Instagram în limba L, citite din `brand/README.md`."""
    import re
    from pathlib import Path
    t = (Path(__file__).resolve().parent.parent / "brand" / "README.md").read_text(encoding="utf-8").split(f"\n### {L}\n")[1]
    ig = t.split("- **Instagram**")[1]
    return {"name": re.search(r"\*\*Nume\*\*[^`]*`([^`]+)`", t)[1], "biography": "\n".join(x.strip() for x in ig.split("```")[1].strip().splitlines()),
            "website": re.search(r"link: `([^`]+)`", ig)[1]}


def profil(L: str) -> str:
    """Profilul de Instagram de acum față de cel dorit: un clip bun nu aduce urmăritori dacă profilul promite altceva (25 dec.: contul EN
    avea încă textul jocului cu umbre). Pe Facebook și YouTube se compară numele. Prin API nu se pot schimba: le schimbă proprietarul."""
    vrem = profil_dorit(L)
    j = _get(f"{meta.G}/{os.environ[f'IG_{L}_USER_ID']}", params={"fields": "name,biography,website", "access_token": os.environ[f"IG_{L}_TOKEN"]})
    curat = lambda x: "\n".join(r.strip() for r in (x or "").strip().splitlines())  # noqa: E731
    adresa = lambda x: (x or "").split("://")[-1].removeprefix("www.").rstrip("/").lower()  # noqa: E731
    out = [] if curat(j.get("name")) == vrem["name"] else [f"numele e „{j.get('name', '')}”, nu „{vrem['name']}”"]
    if curat(j.get("biography")) != vrem["biography"]:
        out.append("textul nu e cel din brand/README.md")
    if adresa(j.get("website")) != adresa(vrem["website"]):
        out.append("linkul lipsește" if not j.get("website") else "linkul duce în altă parte")
    for plat, pre in (("youtube", "YT"), ("facebook", "FB")):
        if PLATFORMS[plat][1](f"{pre}_{L}") and (nume := identity(plat, L)["name"]) != vrem["name"]:
            out.append(f"pe {plat} numele e „{nume}”")
    return "la zi" if not out else "; ".join(out)


def post_status(rec: dict) -> str:
    """Starea unei postări, citită direct de la platformă (verificarea de după postare)."""
    plat, L, pid = rec["platform"], rec["lang"].upper(), str(rec["id"])
    if plat == "youtube":
        tok = youtube._token(f"YT_{L}")
        items = _get("https://www.googleapis.com/youtube/v3/videos", params={"part": "status", "id": pid},
                     headers={"Authorization": f"Bearer {tok}"}).get("items") or []
        if not items:
            return "✗ nu mai există (șters sau respins)"
        st = items[0].get("status", {})
        why = st.get("rejectionReason") or st.get("failureReason") or ""
        return f"{st.get('uploadStatus')} · {st.get('privacyStatus')}" + (f" · {why}" if why else "")
    if plat == "facebook":
        j = _get(f"{meta.G}/{pid}", params={"fields": "status,published,permalink_url", "access_token": os.environ[f"FB_{L}_TOKEN"]})
        st = j.get("status", {})
        phases = " ".join(f"{k.split('_')[0]}={v.get('status')}" for k, v in st.items() if isinstance(v, dict) and v.get("status"))
        return f"{st.get('video_status')} · publicat={j.get('published')} · {phases}".strip()
    if plat == "instagram":
        j = _get(f"{meta.G}/{pid}", params={"fields": "permalink,media_type,is_shared_to_feed", "access_token": os.environ[f"IG_{L}_TOKEN"]})
        g = j.get("is_shared_to_feed")  # în grila profilului sau doar în fila Reels
        return f"ok · {j.get('permalink', '')}" + ("" if g is None else " · în grilă" if g else " · doar în Reels")
    return "—"


def recent_posts(hours: float = 48) -> list[tuple[str, str, str, str]]:
    """Postările reușite din ultimele ore, cu starea lor de acum de la fiecare platformă."""
    import datetime as dt
    import json
    from pathlib import Path
    f = Path(__file__).resolve().parent.parent / "state" / "kids_posts.json"
    posts = json.loads(f.read_text()) if f.exists() else []
    now = dt.datetime.now(dt.timezone.utc)
    rows = []
    for rec in posts:
        if not rec.get("ok") or rec.get("id") in (None, "dry-run") or rec.get("platform") == "tiktok":
            continue
        if (now - dt.datetime.fromisoformat(rec["time"])).total_seconds() > hours * 3600:
            continue
        pre = PLATFORMS[rec["platform"]][0]
        if not PLATFORMS[rec["platform"]][1](f"{pre}_{rec['lang'].upper()}"):
            continue
        try:
            st = post_status(rec)
        except Exception as e:  # noqa: BLE001
            st = f"✗ {str(e) if isinstance(e, RuntimeError) else type(e).__name__}"[:200]
        rows.append((rec["time"][:16].replace("T", " "), f"{rec['platform']} {rec['lang']}", str(rec["id"]), st))
    return rows


LABELS = (("views", "vizualizări"), ("likes", "like-uri"), ("comments", "comentarii"), ("shares", "distribuiri"),
          ("saves", "salvări"), ("reposts", "redistribuiri"), ("subs", "abonați noi"), ("votes", "voturi la sondaj"))


def numbers(hours: float = 72) -> list[tuple[str, str, str, str]]:
    """Primele cifre ale postărilor recente, citite acum de la platforme: ce prinde și ce nu, fără să aștepte 48 h."""
    import datetime as dt
    import json
    from pathlib import Path

    from . import kids_guard as guard
    from . import kids_metrics
    f = Path(__file__).resolve().parent.parent / "state" / "kids_posts.json"
    posts = json.loads(f.read_text()) if f.exists() else []
    now = dt.datetime.now(dt.timezone.utc)
    groups: dict[tuple[str, str], list[dict]] = {}
    for rec in posts:
        vid = rec.get("video_id") or (rec.get("id") if rec.get("platform") != "tiktok" else None)
        if not rec.get("ok") or not vid or vid == "dry-run":
            continue
        if (now - dt.datetime.fromisoformat(rec["time"])).total_seconds() > hours * 3600:
            continue
        groups.setdefault((rec["platform"], rec["lang"]), []).append({**rec, "vid": str(vid)})
    rows = []
    for (plat, lang), recs in groups.items():
        fn, pre, ok = kids_metrics.FETCH[plat]
        prefix = f"{pre}_{lang.upper()}"
        if not ok(prefix):
            continue
        err = ""
        try:
            got = fn(prefix, [r["vid"] for r in recs])
        except Exception as e:  # noqa: BLE001 — o platformă fără permisiunea de statistici nu le oprește pe celelalte
            got, err = {}, guard.redact(str(e) if isinstance(e, (RuntimeError, PermissionError)) else type(e).__name__)[:160]
        for r in recs:
            age = (now - dt.datetime.fromisoformat(r["time"])).total_seconds() / 3600
            m = got.get(r["vid"])
            if not m:
                txt = f"✗ {err}" if err else "încă fără cifre"
            else:
                parts = [f"{m[k]} {name}" for k, name in LABELS if k in m]
                if m.get("avg_watch_ms"):
                    parts.append(f"vizionare medie {m['avg_watch_ms'] / 1000:.1f} s")
                if m.get("skip_rate") is not None:
                    parts.append(f"trec mai departe în primele 3 s: {m['skip_rate']:.0f}%")
                if m.get("avg_pct"):
                    parts.append(f"văzut în medie {m['avg_pct']:.0f}%")
                if m.get("public") is False:
                    parts.append("✗ PRIVAT")
                txt = " · ".join(parts)
            rows.append((r["time"][:16].replace("T", " "), f"{plat} {lang}", f"{age:.1f} h", txt))
    rows.sort()
    return rows


def save_rotated(before: dict):
    """TikTok poate schimba token-ul de reîmprospătare la fiecare folosire: îl punem înapoi în secrete (cu GH_PAT)."""
    repo, pat = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GH_PAT")
    for L, old in before.items():
        name = f"TT_{L}_REFRESH_TOKEN"
        new = os.environ.get(name)
        if new and new != old:
            if pat and repo:
                subprocess.run(["gh", "secret", "set", name, "--body", new, "--repo", repo],
                               env={**os.environ, "GH_TOKEN": pat}, check=False, capture_output=True)
            else:
                print(f"atenție: TikTok {L} a dat un token nou, dar fără GH_PAT nu-l pot salva în secrete")


def poll_seen(lang: str) -> bool:
    """A ieșit deja un clip cu sondaj pe contul de Instagram al limbii?"""
    import json
    from pathlib import Path
    f = Path(__file__).resolve().parent.parent / "state" / "kids_posts.json"
    return f.exists() and any(p.get("sondaj") == "da" and p.get("lang") == lang for p in json.loads(f.read_text()))


def bucati_puse(lang: str) -> int:
    """Câte bucăți din Blup cel mare (șase coperte) sunt deja pe profilul de Instagram al limbii."""
    import json
    from pathlib import Path

    from . import kids_mozaic
    f = Path(__file__).resolve().parent.parent / "state" / "kids_posts.json"
    return kids_mozaic.puse(json.loads(f.read_text()), lang) if f.exists() else 0


def _raport(h: dict, start: str, **q) -> list[dict]:
    """Un raport YouTube Analytics ca listă de rânduri {coloană: valoare}; gol când YouTube n-are încă date (întârzie 1–2 zile)."""
    import datetime as dt
    j = _get("https://youtubeanalytics.googleapis.com/v2/reports", headers=h,
             params={"ids": "channel==MINE", "startDate": start, "endDate": dt.date.today().isoformat(), **q})
    cols = [c["name"] for c in j.get("columnHeaders", [])]
    return [dict(zip(cols, r)) for r in j.get("rows") or []]


def youtube_surse(L: str, zile: int = 14) -> list[str]:
    """De unde vin vizualizările canalului: starea lui (verificat prin telefon? pentru copii?), apoi clipuri lungi și Shorts separat,
    sursa vizualizărilor (căutare, clipuri recomandate, Shorts…) și clipurile privite. Doar numere și ID-uri: jurnalul e public."""
    import datetime as dt
    h = {"Authorization": f"Bearer {youtube._token(f'YT_{L}')}"}
    start = (dt.date.today() - dt.timedelta(days=zile)).isoformat()
    out = []
    st = ((_get("https://www.googleapis.com/youtube/v3/channels", params={"part": "status", "mine": "true"}, headers=h).get("items") or [{}])[0]).get("status", {})
    lung = {"allowed": "da", "eligible": "nu (se poate verifica)", "disallowed": "nu"}.get(st.get("longUploadsStatus"), "?")
    out.append(f"canal {st.get('privacyStatus', '?')} · verificat prin telefon: {lung} · pentru copii: {st.get('madeForKids', '?')}")
    for nume, q in (("fel", {"dimensions": "creatorContentType", "metrics": "views"}),
                    ("sursa", {"dimensions": "insightTrafficSourceType", "metrics": "views,estimatedMinutesWatched", "sort": "-views"}),
                    ("clip", {"dimensions": "video", "metrics": "views,averageViewDuration,averageViewPercentage", "sort": "-views", "maxResults": 6})):
        try:
            r = _raport(h, start, **q)
        except RuntimeError as e:
            out.append(f"{nume}: {str(e)[:140]}")
            continue
        out.append(f"{nume}: " + (" | ".join(" ".join(f"{v:g}" if isinstance(v, float) else str(v) for v in x.values()) for x in r) or "încă fără date"))
        if nume == "clip":
            for x in r[:3]:
                try:
                    s = _raport(h, start, dimensions="insightTrafficSourceType", metrics="views", filters=f"video=={x['video']}", sort="-views")
                    out.append(f"  {x['video']}: " + (" | ".join(f"{y['insightTrafficSourceType']} {y['views']}" for y in s) or "—"))
                except RuntimeError as e:
                    out.append(f"  {x['video']}: {str(e)[:120]}")
    return out


def main() -> int:
    tt_before = {L: os.environ.get(f"TT_{L}_REFRESH_TOKEN") for L in LANGS}
    rows: list[tuple[str, str, str, str]] = []
    bad = 0
    seen: dict[tuple[str, str], str] = {}
    for plat, (pre, ok) in PLATFORMS.items():
        for L in LANGS:
            if not ok(f"{pre}_{L}"):
                rows.append((plat, L, "—", "neconectat"))
                continue
            try:
                who = check(plat, L)
                twin = seen.get((plat, who["id"]))
                if twin:
                    bad += 1
                    rows.append((plat, L, label(who), f"✗ același cont ca la {twin}: fiecare limbă are contul ei"))
                else:
                    seen[(plat, who["id"])] = L
                    rows.append((plat, L, label(who), "✓"))
            except WrongAccount as e:
                bad += 1
                rows.append((plat, L, "", f"✗ {e}"))
            except Exception as e:  # noqa: BLE001 — un cont care nu răspunde nu le oprește pe celelalte
                bad += 1
                msg = str(e) if isinstance(e, RuntimeError) else type(e).__name__
                rows.append((plat, L, "", f"✗ nu răspunde ({msg[:200]})"))
    save_rotated(tt_before)
    for r in rows:
        print(f"{r[0]:<10} {r[1]}  {r[2]:<46} {r[3]}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("### Conturile Blup conectate\n\n| Platformă | Limba | Cont | Stare |\n|---|---|---|---|\n")
            f.writelines(f"| {a} | {b} | {c.replace('|', '/')} | {d.replace('|', '/')} |\n" for a, b, c, d in rows)
    print("Toate conturile conectate sunt ale lui Blup." if not bad else f"{bad} problemă(e) — vezi mai sus.")
    pages = [(L, page_info(L)) for L in LANGS if meta.configured_fb(f"FB_{L}")]
    if pages:
        print("\nPaginile Facebook:")
        for L, info in pages:
            print(f"facebook {L}: {info}")
        if summary:
            with open(summary, "a", encoding="utf-8") as f:
                f.write("\n### Paginile Facebook\n\n| Limba | Pagina |\n|---|---|\n")
                f.writelines(f"| {L} | {info.replace('|', '/')} |\n" for L, info in pages)
    for L in LANGS:  # până la primul sondaj ieșit pe cont: îl primește API-ul? (fără să publice nimic)
        if meta.configured_ig(f"IG_{L}") and not poll_seen(L.lower()):
            try:
                print(f"\nSondajul de sub Reel, {L}: {meta.proba_sondaj(f'IG_{L}')}")
            except Exception as e:  # noqa: BLE001 — proba nu oprește verificarea conturilor
                print(f"\nSondajul de sub Reel, {L}: proba n-a mers ({type(e).__name__})")
    from . import kids_mozaic
    for L in LANGS:  # când bucățile le pune postarea automată, până la prima: primește API-ul coperta noastră și cererea „doar în Reels”?
        if meta.configured_ig(f"IG_{L}") and not kids_mozaic.DE_MANA and not bucati_puse(L.lower()):
            try:
                print(f"\nCoperta și grila, {L}: {meta.proba_loc(f'IG_{L}', kids_mozaic.coperta(1))}")
            except Exception as e:  # noqa: BLE001 — proba nu oprește verificarea conturilor
                print(f"\nCoperta și grila, {L}: proba n-a mers ({type(e).__name__})")
    fol = all_followers()
    if fol:
        txt = " · ".join(f"{k.replace(':', ' ')}: {n}" for k, n in fol.items())
        print(f"\nUrmăritori acum: {txt} · în total {sum(fol.values())}")
        if summary:
            with open(summary, "a", encoding="utf-8") as f:
                f.write(f"\n### Urmăritori\n\n{txt} · în total {sum(fol.values())}\n")
    for L in LANGS:
        if meta.configured_ig(f"IG_{L}"):
            try:
                v = vizite(L)
            except Exception as e:  # noqa: BLE001 — cifra lipsă nu oprește verificarea conturilor
                v = f"? ({str(e)[:120] if isinstance(e, RuntimeError) else type(e).__name__})"
            print(f"Vizite pe profilul de Instagram {L}: {v}")
            try:
                v = profil(L)
            except Exception as e:  # noqa: BLE001
                v = f"? ({str(e)[:120] if isinstance(e, RuntimeError) else type(e).__name__})"
            print(f"Profilul de Instagram {L}: {v}")
    for L in LANGS:
        if youtube.configured(f"YT_{L}"):
            try:
                print(f"\nYouTube {L}, de unde vin vizualizările:\n  " + "\n  ".join(youtube_surse(L)))
            except Exception as e:  # noqa: BLE001 — raportul lipsă nu oprește verificarea conturilor
                print(f"\nYouTube {L}: fără raport ({str(e)[:120] if isinstance(e, RuntimeError) else type(e).__name__})")
    posts = recent_posts()
    if posts:
        print("\nPostările din ultimele 48 h, starea de acum:")
        for r in posts:
            print(f"{r[0]}  {r[1]:<13} {r[2]:<20} {r[3]}")
        if summary:
            with open(summary, "a", encoding="utf-8") as f:
                f.write("\n### Postările din ultimele 48 h\n\n| Ora (UTC) | Canal | ID | Starea de acum |\n|---|---|---|---|\n")
                f.writelines(f"| {a} | {b} | {c} | {d.replace('|', '/')} |\n" for a, b, c, d in posts)
    nums = numbers()
    if nums:
        print("\nPrimele cifre (citite acum de la platforme):")
        for r in nums:
            print(f"{r[0]}  {r[1]:<13} {r[2]:>7}  {r[3]}")
        if summary:
            with open(summary, "a", encoding="utf-8") as f:
                f.write("\n### Primele cifre\n\n| Postat (UTC) | Canal | Vârsta | Cifre |\n|---|---|---|---|\n")
                f.writelines(f"| {a} | {b} | {c} | {d.replace('|', '/')} |\n" for a, b, c, d in nums)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
