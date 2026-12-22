"""Bilanțul canalelor Blup, în Markdown: strategul îl pune în raportul zilnic, iar oricine îl poate rula.

- urmăritorii fiecărui cont și cu câți au crescut (ținta noastră);
- starea fiecărui canal: postări în 24 h și 7 zile, erori, postări private, pauze (și de ce);
- pe fiecare canal, cele mai bune și cele mai slabe postări măsurate la 48 h, cu alegerile și obiectele lor
  (de aici pornesc ipotezele „de ce a mers / de ce nu a mers”);
- raportul învățării: scorul fiecărei variante și ce e retras.

  python -m studio.kids_report
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from . import kids_learn

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
CHANNELS = [(p, lang) for lang in ("en", "ro") for p in ("youtube", "instagram", "facebook", "tiktok")]


def _load(name: str, default):
    try:
        return json.loads((STATE / name).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _t(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s)


def channels(now: dt.datetime) -> list[str]:
    posts = [p for p in _load("kids_posts.json", []) if p.get("id") != "dry-run"]
    guard = _load("kids_guard.json", {})
    out = ["| Canal | Postări 24 h | Postări 7 zile | Private | Erori 7 zile | Stare |", "|---|---|---|---|---|---|"]
    for plat, lang in CHANNELS:
        mine = [p for p in posts if p.get("platform") == plat and p.get("lang") == lang]
        wk = [p for p in mine if now - _t(p["time"]) < dt.timedelta(days=7)]
        ok24 = sum(1 for p in wk if p.get("ok") and now - _t(p["time"]) < dt.timedelta(hours=24))
        ok7 = sum(1 for p in wk if p.get("ok"))
        priv = sum(1 for p in wk if p.get("private"))
        errs = [p for p in wk if not p.get("ok")]
        g = guard.get(f"{plat}:{lang}", {})
        if not mine:
            state = "neconectat sau fără postări"
        elif g.get("paused_until") and _t(g["paused_until"]) > now:
            state = f"PAUZĂ până la {g['paused_until'][:16]} ({g.get('reason')}: {g.get('last_error', '')[:80]})"
        else:
            state = "postează normal"
        last_err = f" — ultima: {errs[-1].get('error', '')[:70]}" if errs else ""
        out.append(f"| {plat} {lang.upper()} | {ok24} | {ok7} | {priv} | {len(errs)}{last_err} | {state} |")
    return out


def followers(now: dt.datetime) -> list[str]:
    """Ținta: urmăritorii. Câți are fiecare cont și cu câți a crescut într-o zi și într-o săptămână."""
    hist = _load("kids_followers.json", {})
    if not hist:
        return ["(încă nenumărați: prima numărătoare vine la următoarea măsurare)"]
    out, tot = ["| Cont | Acum | În 24 h | În 7 zile |", "|---|---|---|---|"], [0, 0, 0]
    for k, h in sorted(hist.items()):
        inainte = lambda ore, h=h: next((n for t, n in reversed(h) if now - _t(t) >= dt.timedelta(hours=ore)), h[0][1])  # noqa: E731
        v = (h[-1][1], h[-1][1] - inainte(24), h[-1][1] - inainte(168))
        tot = [a + b for a, b in zip(tot, v)]
        out.append(f"| {k.replace(':', ' ').replace(' en', ' EN').replace(' ro', ' RO')} | {v[0]} | {v[1]:+d} | {v[2]:+d} |")
    return [*out, f"| **total** | **{tot[0]}** | **{tot[1]:+d}** | **{tot[2]:+d}** |"]


def best_worst(n: int = 2) -> list[str]:
    metrics = _load("kids_metrics.json", {})
    hist = {e["id"]: e for e in _load("kids_history.json", {"episodes": []}).get("episodes", [])}
    out: list[str] = []
    for plat, lang in CHANNELS:
        rows = [r for r in metrics.values() if r.get("platform") == plat and r.get("lang") == lang and r.get("at48") and not r.get("private")]
        if len(rows) < 2:
            continue
        rows.sort(key=lambda r: r["at48"].get("views", 0), reverse=True)
        out.append(f"\n**{plat} {lang.upper()}** ({len(rows)} postări măsurate la 48 h)")
        for tag, sel in (("cele mai bune", rows[:n]), ("cele mai slabe", rows[-n:])):
            for r in sel:
                m, ep = r["at48"], hist.get(r.get("episode"), {})
                pct = f", vizionat {m['avg_pct']:.0f}%" if m.get("avg_pct") is not None else ""
                pct += f", {m['avg_watch_ms'] / 1000:.1f} s în medie" if m.get("avg_watch_ms") else ""
                pct += f", {m['skip_rate']:.0f}% trec mai departe în 3 s" if m.get("skip_rate") is not None else ""
                eng = kids_learn._eng(m)
                out.append(f"- {tag}: {m.get('views', 0)} vizualizări{pct}, implicare {eng:.3f} | {r.get('posted', '')[:16]} | "
                           f"alegeri {json.dumps(ep.get('choices', {}), ensure_ascii=False)} | obiecte {', '.join(ep.get('objects', []))}")
    return out or ["\n(încă nu sunt destule postări măsurate la 48 h: minim 2 pe canal)"]


def main() -> str:
    now = dt.datetime.now(dt.timezone.utc)
    parts = [f"## Bilanț {now:%Y-%m-%d %H:%M} UTC", "", "### Urmăritorii", *followers(now), "", "### Canalele", *channels(now), "", "### Ce a mers și ce nu (la 48 h)",
             *best_worst(), "", "### Învățarea (scor față de postările vecine ale aceluiași canal)", "```", kids_learn.report(), "```"]
    return "\n".join(parts)


if __name__ == "__main__":
    print(main())
