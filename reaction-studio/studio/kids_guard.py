"""Paza conturilor: postăm doar cum permit regulile platformelor, ca să nu luăm flag sau ban.

- regulile vin din rules/platforms.json (le actualizează strategul din sursele oficiale);
- conturile noi pornesc cu puține postări pe zi și cresc treptat (ramp), cu o pauză minimă între postări;
- automatizarea rulează la fiecare oră, dar postează doar la cele mai bune ore ale publicului fiecărei limbi
  (slots_utc, câte o postare pe oră bună, în fereastra slot_window_h), câte permite limita zilei locale a publicului;
- textul e potrivit pe fiecare platformă (câte hashtag-uri, ce lungime);
- o eroare de la platformă (limită, spam, politică, token) oprește doar acel canal, pentru un timp care crește dacă
  eroarea se repetă; restul canalelor merg mai departe. Starea: state/kids_guard.json.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import random
import re
import time
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules" / "platforms.json"
GUARD = ROOT / "state" / "kids_guard.json"


def rules() -> dict:
    return json.loads(RULES.read_text())


def _now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def _t(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s)


def _state() -> dict:
    try:
        return json.loads(GUARD.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _save(st: dict):
    GUARD.parent.mkdir(parents=True, exist_ok=True)
    GUARD.write_text(json.dumps(st, ensure_ascii=False, indent=1))


def daily_cap(platform: str, lang: str, posts: list[dict], now: dt.datetime | None = None) -> int:
    """Câte postări pe zi are voie canalul acum, după vârsta lui (zile de la prima postare reușită)."""
    now = now or _now()
    mine = [p for p in posts if p.get("ok") and p.get("platform") == platform and p.get("lang") == lang and p.get("id") != "dry-run"]
    age_d = (now - min(_t(p["time"]) for p in mine)).days if mine else 0
    cap = 1
    for days, n in rules()["ramp"]["steps"]:
        if age_d >= days:
            cap = n
    return cap


def best_hours(lang: str, cap: int) -> list[int]:
    """Primele `cap` ore bune (UTC) ale limbii, din slots_utc, la cel puțin min_gap_h una de alta (pe cerc, 24 h)."""
    R = rules()
    gap = R["min_gap_h"]
    out: list[int] = []
    for h in R["slots_utc"].get(lang, list(range(24))):
        if len(out) >= cap:
            break
        if all(min(abs(h - x), 24 - abs(h - x)) >= gap for x in out):
            out.append(int(h))
    return out


def due_slot(lang: str, cap: int, now: dt.datetime) -> dt.datetime | None:
    """Ora bună (UTC) în a cărei fereastră suntem acum, sau None. Fereastra (slot_window_h, 3 h) acoperă întârzierile
    rulărilor programate de GitHub, care pornesc uneori cu una–două ore mai târziu decât scrie în cron."""
    win = dt.timedelta(hours=float(rules().get("slot_window_h", 3)))
    for h in best_hours(lang, cap):
        s = now.replace(hour=h, minute=0, second=0, microsecond=0)
        if s > now:
            s -= dt.timedelta(days=1)
        if now - s < win:
            return s
    return None


def local_day(t: dt.datetime, lang: str) -> dt.date:
    """Ziua calendaristică a publicului limbii (RO: București, EN: New York): limita zilnică se numără pe ea."""
    return t.astimezone(ZoneInfo(rules().get("day_tz", {}).get(lang, "UTC"))).date()


def _fereastra(b: dict, now: dt.datetime) -> bool:
    """E deschisă acum fereastra cu postări în plus (rules: boost)? Una legată de un format (ex. „cuvinte”) se folosește doar de
    rulările pornite cu acel format."""
    return bool(b.get("from") and b.get("until") and _t(b["from"]) <= now < _t(b["until"]) and b.get("format") in (None, os.environ.get("FORMAT") or "umbre"))


def la_rand(now: dt.datetime | None = None) -> int:
    """Câte minute stau între postările aceluiași cont, când o singură rulare le face pe toate cele cerute („câte 3 pe fiecare cont, la
    5 min distanță”; rules: boost.la_rand_min). 0 = ca de obicei, o postare pe cont la o rulare."""
    b = rules().get("boost") or {}
    return int(b.get("la_rand_min") or 0) if _fereastra(b, now or _now()) else 0


def allowed(platform: str, lang: str, posts: list[dict], forced: bool = False, now: dt.datetime | None = None) -> tuple[bool, str]:
    """Are voie canalul (platformă + limbă) să posteze în rularea asta? Întoarce (da/nu, motivul)."""
    now = now or _now()
    R = rules()
    st = _state().get(f"{platform}:{lang}", {})
    if st.get("paused_until") and _t(st["paused_until"]) > now and not (forced and st.get("reason") == "unaudited"):
        # pornirea manuală (Run workflow) reîncearcă doar canalele oprite pentru lipsa auditului, nu pe cele cu probleme reale
        return False, f"în pauză până la {st['paused_until']} ({st.get('reason', '')})"
    mine = [p for p in posts if p.get("ok") and p.get("platform") == platform and p.get("lang") == lang and p.get("id") != "dry-run"]
    b = R.get("boost") or {}
    if _fereastra(b, now) and lang in b.get("extra", {}):
        # o seară cu postări în plus, cerută anume (rules: boost): până la extra[lang] postări între from și until,
        # la cel puțin boost.min_gap_h una de alta, oricare ar fi ora; după ce le face, revin regulile obișnuite
        done = [p for p in mine if _t(p["time"]) >= _t(b["from"])]
        if len(done) < int(b["extra"][lang]):
            if mine:
                gap = (now - max(_t(p["time"]) for p in mine)).total_seconds() / 3600
                if gap < float(b.get("min_gap_h", R["min_gap_h"])):
                    return False, f"postări în plus: ultima acum {gap:.1f} h (minim {b.get('min_gap_h', R['min_gap_h'])} h)"
            return True, f"postare în plus {len(done) + 1}/{b['extra'][lang]}"
    in_boost = lambda t: bool(b.get("from") and b.get("until") and _t(b["from"]) <= t < _t(b["until"]))  # noqa: E731
    # o postare în plus de după miezul nopții se socotește la ziua în care a început seara cu postări în plus,
    # ca să nu ia din postările de la orele bune ale zilei următoare
    today = [p for p in mine if local_day(_t(b["from"]) if in_boost(_t(p["time"])) else _t(p["time"]), lang) == local_day(now, lang)]
    cap = daily_cap(platform, lang, posts, now)
    if len(today) >= cap:
        return False, f"limita zilei atinsă ({len(today)}/{cap} azi, ora publicului {lang.upper()})"
    if mine:
        gap = (now - max(_t(p["time"]) for p in mine)).total_seconds() / 3600
        if gap < R["min_gap_h"]:
            return False, f"ultima postare acum {gap:.1f} h (minim {R['min_gap_h']} h)"
    if not forced:
        slot = due_slot(lang, cap, now)
        if slot is None:
            return False, f"acum nu e o oră bună pentru {lang.upper()} (orele bune, UTC: {best_hours(lang, cap)})"
        if any(_t(p["time"]) >= slot - dt.timedelta(hours=1) for p in mine):
            return False, f"ora bună de la {slot:%H}:00 UTC a avut deja postarea ei"
    return True, "ok"


def caption_for(platform: str, meta: dict) -> str:
    """Descrierea potrivită pentru platformă: hashtag-uri câte permite, lungimea maximă. YouTube are textul lui
    (`body_yt`, `hashtags_yt`: fără întrebarea pentru comentarii, care acolo sunt oprite la clipurile pentru copii);
    episoadele vechi, fără ele, folosesc textul comun (studio/kids_texts.py)."""
    P = rules()["platforms"][platform]
    yt = platform == "youtube"
    tags = ((meta.get("hashtags_yt") if yt else None) or meta.get("hashtags", []))[: P["max_hashtags"]]
    body = (meta.get("body_yt") if yt else None) or meta.get("body") or meta.get("caption", "")
    text = f"{body}\n\n{' '.join(tags)}\n\n{meta.get('credit', '')}".strip()
    if len(text) > P["caption_max"]:
        text = text[: P["caption_max"] - 1].rstrip() + "…"
    return text


def title_for(meta: dict) -> str:
    return meta["title"][: rules()["platforms"]["youtube"]["title_max"]]


_SECRET_PARAM = re.compile(r"(access_token|refresh_token|client_secret|code)=[^&\s\"'<>]+", re.I)
_SECRET_SHAPE = re.compile(r"(EAA[A-Za-z0-9]{20,}|ya29\.[\w.-]{20,}|1//[\w-]{20,}|(?:act|rft)\.[\w.!*-]{20,}|github_pat_\w{20,})")


def redact(text: str) -> str:
    """Scoate din mesajele de eroare tot ce seamănă cu un token: istoricul (state/) ajunge în repo-ul public."""
    out = _SECRET_PARAM.sub(lambda m: m.group(1) + "=***", text)
    for k, v in os.environ.items():
        if v and len(v) >= 12 and any(s in k for s in ("TOKEN", "SECRET", "PAT", "KEY")):
            out = out.replace(v, "***")
    return _SECRET_SHAPE.sub("***", out)


def classify(err: str) -> str:
    e = err.lower()
    if "unaudited" in e:
        return "unaudited"
    if any(k in e for k in ("spam", "blocked", "suspicious", "temporarily restricted")):
        return "spam"
    if any(k in e for k in ("policy", "violat", "community", "restricted", "not allowed")):
        return "policy"
    if any(k in e for k in ("quotaexceeded", "quota", "uploadlimitexceeded")):
        return "quota"
    if any(k in e for k in ("429", "rate limit", "rate_limit", "too many", "limit reached", "spam_risk")):
        return "rate_limit"
    if any(k in e for k in ("401", "invalid_grant", "oauth", "token", "permission", "scope", "403")):
        return "auth"
    return "other"


def record_error(platform: str, lang: str, err: str) -> str:
    """Pune canalul pe pauză; dacă aceeași problemă se repetă, pauza se dublează (până la 30 de zile)."""
    err = redact(err)
    kind = classify(err)
    st = _state()
    key = f"{platform}:{lang}"
    cur = st.get(key, {})
    streak = cur.get("streak", 0) + 1 if cur.get("reason") == kind else 1
    hours = min(rules()["backoff_h"].get(kind, 6) * 2 ** (streak - 1), 720)
    st[key] = {"paused_until": (_now() + dt.timedelta(hours=hours)).isoformat(timespec="seconds"), "reason": kind,
               "streak": streak, "last_error": err[:300]}
    _save(st)
    return f"{kind}: pauză {hours} h"


def record_ok(platform: str, lang: str):
    st = _state()
    key = f"{platform}:{lang}"
    if key in st:
        st[key] = {"streak": 0, "reason": "", "last_ok": _now().isoformat(timespec="seconds")}
        _save(st)


def jitter(max_min: float):
    """Ora exactă variază puțin de la o zi la alta (nu postăm ca un ceas)."""
    if max_min > 0:
        time.sleep(random.uniform(0, max_min * 60))


def lint(text: str) -> list[str]:
    """Cuvinte de evitat în textele pentru copii (îndemnuri comerciale, momeală de click)."""
    low = text.lower()
    return [w for w in rules().get("interzis_in_text", []) if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low)]
