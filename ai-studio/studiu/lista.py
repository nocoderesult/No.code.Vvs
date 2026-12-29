"""Lista completă de postări a unor conturi publice de Instagram, prin API-ul oficial Meta (Business Discovery).

Doar citire: nu postează, nu comentează, nu schimbă nimic. Cere un cont propriu Professional (IG_USER_ID, IG_TOKEN).
Rulează pe GitHub Actions, unde stau token-urile. Repo-ul e public, deci numele conturilor studiate și rezultatul nu
apar în jurnal: rezultatul pleacă criptat (vezi fluxul care îl pornește).

  STUDIU_CONTURI=cont1,cont2 IG_USER_ID=… IG_TOKEN=… python lista.py DOSAR_REZULTAT

Cu STUDIU_POSTARI=100 se opresc la ultimele 100 de postări de la fiecare cont (două cereri pe cont); fără el, le ia pe toate.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import requests

G = f"https://graph.facebook.com/{os.environ.get('GRAPH_VERSION') or 'v23.0'}"
PROFIL = "username,name,biography,website,followers_count,follows_count,media_count"
CAMPURI = ["id", "caption", "timestamp", "like_count", "comments_count", "media_type", "media_product_type", "media_url",
           "thumbnail_url", "permalink", "view_count", "children{media_type,media_url}"]
CERERI_MAX, PRAG = 60, 60  # cel mult 60 de cereri cu totul; mă opresc la 60% din limită, ca să rămână loc pentru postarea automată
stare = {"cereri": 0, "consum": 0}


def consum(r: requests.Response) -> int:
    v = [0]
    for h in ("x-app-usage", "x-business-use-case-usage"):
        try:
            d = json.loads(r.headers.get(h) or "{}")
        except ValueError:
            continue
        for x in ([d] if h == "x-app-usage" else [u for lst in d.values() for u in lst]):
            v += [x.get(k, 0) for k in ("call_count", "total_cputime", "total_time") if isinstance(x.get(k, 0), (int, float))]
    return int(max(v))


def cere(campuri: str) -> tuple[dict, str]:
    if stare["cereri"] >= CERERI_MAX or stare["consum"] >= PRAG:
        return {}, "oprit la prag"
    for i in range(3):
        stare["cereri"] += 1
        try:
            r = requests.get(f"{G}/{os.environ['IG_USER_ID']}", params={"fields": campuri, "access_token": os.environ["IG_TOKEN"]}, timeout=90)
        except requests.RequestException:
            time.sleep(5 * (i + 1))
            continue
        stare["consum"] = max(stare["consum"], consum(r))
        try:
            j = r.json()
        except ValueError:
            j = {}
        if r.status_code == 200:
            return j.get("business_discovery", {}), ""
        e = j.get("error", {})
        if e.get("code") in (4, 17, 32, 613, 80002):  # limită atinsă: nu insist, e aceeași cu a postării automate
            return {}, "limită"
        if e.get("code") in (1, 2) and i < 2 and "reduce" not in str(e.get("message")).lower():
            time.sleep(8 * (i + 1))
            continue
        return {}, str(e.get("message") or r.status_code)
    return {}, "rețea"


def cont(u: str, cel_mult: int = 0) -> dict:
    campuri, limita, posts, dupa, prof = list(CAMPURI), 50, [], None, {}
    while True:
        ed = f"media{f'.after({dupa})' if dupa else ''}.limit({limita}){{{','.join(campuri)}}}"
        d, err = cere(f"business_discovery.username({u}){{{'' if prof else PROFIL + ','}{ed}}}")
        if err:
            low = err.lower()
            scos = next((c for c in campuri[::-1] if c.split("{")[0] in low and ("field" in low or "(#100)" in low or "edge" in low)), None)
            if scos:  # câmp pe care versiunea asta nu-l dă altor conturi
                campuri.remove(scos)
                continue
            if "reduce" in low and limita > 12:
                limita //= 2
                continue
            return {**prof, "username": prof.get("username", u), "media": posts, "oprit": err, "campuri": campuri}
        prof = prof or {k: v for k, v in d.items() if k != "media"}
        m = d.get("media", {})
        posts += m.get("data", [])
        if cel_mult and len(posts) >= cel_mult:
            return {**prof, "media": posts[:cel_mult], "campuri": campuri}
        dupa = m.get("paging", {}).get("cursors", {}).get("after")
        if not dupa or not m.get("data"):
            return {**prof, "media": posts, "campuri": campuri}
        time.sleep(1)


def main() -> int:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for i, u in enumerate([x.strip().lstrip("@") for x in os.environ["STUDIU_CONTURI"].split(",") if x.strip()], 1):
        p = cont(u, int(os.environ.get("STUDIU_POSTARI") or 0))
        (out / f"cont{i}.json").write_text(json.dumps(p, ensure_ascii=False))
        n = p["media"]
        print(f"contul {i}: {len(n)} din {p.get('media_count', '?')} postări, {sum(x.get('media_type') == 'VIDEO' for x in n)} video, "
              f"{sum(bool(x.get('media_url')) for x in n if x.get('media_type') == 'VIDEO')} cu adresă, vizualizări: "
              f"{'da' if any('view_count' in x for x in n) else 'nu'}{', oprit înainte de final' if p.get('oprit') else ''}", flush=True)
    print(f"cereri {stare['cereri']}, consum maxim {stare['consum']}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
