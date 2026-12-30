"""Bilanțul canalelor Blup, în Markdown: strategul îl pune în raportul zilnic, iar oricine îl poate rula.

- urmăritorii fiecărui cont și cu câți au crescut (ținta noastră);
- filmele: vizualizări, aprecieri și distribuiri la mia de vizualizări, câți trec mai departe, pe felul primului rând din text;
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
from statistics import median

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


MARE = {"instagram": 300, "facebook": 50}  # de la câte vizualizări un clip a fost arătat și altora, nu doar de probă


def films() -> list[str]:
    """Filmele, ultima măsurătoare a fiecărei postări: ce aduce aprecieri și distribuiri la mia de vizualizări, cu ce fel de titlu
    (și prim rând), dacă e o reluare și dacă a apărut în grila profilului sau doar în fila Reels."""
    from . import kids_film, kids_lectii
    posts = {f"{p.get('platform')}:{p.get('video_id') or p.get('id')}": p for p in _load("kids_posts.json", [])}
    rows = []
    for k, r in _load("kids_metrics.json", {}).items():
        film = str(r.get("episode", "")).removeprefix("film-")
        if not str(r.get("episode", "")).startswith("film-") or film not in kids_film.FILMS or not r.get("snaps") or r.get("private"):
            continue
        m, p = r["snaps"][-1], posts.get(k, {})
        ch = p.get("choices") or {}
        if m.get("views", 0) >= 20:
            mie = lambda *k, m=m: 1000 * sum(m.get(x) or 0 for x in k) / m["views"]  # noqa: E731
            rows.append({"film": film, "cont": f"{r['platform']} {r['lang'].upper()}", "titlu": ch.get("ecran") if ch.get("ecran") in kids_film.TIPURI else "fără titlu",
                         "reluare": bool(ch.get("reluare")), "lectie": bool(ch.get("lectie")), "ceas": bool(ch.get("ceas")), "reels": p.get("grila") is False, "ore": m["age_h"], "viz": m["views"], "la6": (r.get("at6") or {}).get("views"),
                         "apr": mie("likes"), "duse": mie("shares", "reposts", "saves"), "skip": m.get("skip_rate"),
                         "s": (m.get("avg_watch_ms") or 0) / 1000, "pus": str(r.get("posted") or ""), "votes": m.get("votes"), "poll": m.get("poll") or {}})
    if not rows:
        return ["(niciun film cu minim 20 de vizualizări încă)"]
    out = ["| Film | Cont | Titlul | Ore | Vizualizări | Aprecieri la mie | Distribuiri + salvări la mie | Pleacă în 3 s | Privit în medie |", "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: -r["viz"]):
        skip = "–" if r["skip"] is None else f"{r['skip']:.0f}%"
        nota = r["titlu"] + (", reluare" if r["reluare"] else "") + (", doar în Reels" if r["reels"] else "")
        out.append(f"| {r['film']} | {r['cont']} | {nota} | {r['ore']:.0f} | {r['viz']} | {r['apr']:.1f} | {r['duse']:.1f} | {skip} | {r['s']:.1f} s |")
    for r in rows:  # sondajele de sub clip: câți au votat și ce cred oamenii
        if r["votes"]:
            cum = ", ".join(f"{k} {v}%" for k, v in sorted(r["poll"].items(), key=lambda x: -x[1]))
            out.append(f"- sondajul „{r['film']}” ({r['cont']}): {r['votes']} voturi, {1000 * r['votes'] / r['viz']:.1f} la mia de vizualizări ({cum})")
    ig = [r for r in rows if r["cont"].startswith("instagram")]
    for t in (*kids_film.TIPURI, "fără titlu"):
        g = [r for r in ig if r["titlu"] == t]
        if g:
            v, sk = sum(r["viz"] for r in g), [r["skip"] for r in g if r["skip"] is not None]
            out.append(f"- titlul „{t}” (Instagram, {len(g)} postări, {v} vizualizări): {sum(r['apr'] * r['viz'] for r in g) / v:.1f} aprecieri și "
                       f"{sum(r['duse'] * r['viz'] for r in g) / v:.1f} distribuiri + salvări la mie" + (f", {median(sk):.0f}% pleacă în 3 s (mediana)" if sk else ""))
    pr = kids_film.proba_titlului(list(posts.values()), _load("kids_metrics.json", {}))
    if any(pr.values()):
        out.append("- proba titlului (Instagram, la 6 ore, câți trec mai departe în 3 s): " + "; ".join(
            f"{'fără titlu' if k == kids_film.CURAT else k} " + (f"{median(v):.0f}% (mediana a {len(v)})" if v else "încă nemăsurat") for k, v in pr.items())
            + f". Se alege după {kids_film.PROBA_CATE} de fiecare fel")
    # schimbările care ar putea costa vizualizări (postările care nu apar în grila profilului, reluările) numele lecției pus la început și ceasul de ghicit, la aceeași vârstă
    for nume, camp in (("doar în fila Reels", "reels"), ("reluările", "reluare"), ("cu numele lecției", "lectie"), ("cu ceasul de ghicit", "ceas")):
        da, nu = [r["la6"] for r in ig if r[camp] and r["la6"] is not None], [r["la6"] for r in ig if not r[camp] and r["la6"] is not None]
        if da and nu:
            out.append(f"- {nume}: {median(da):.0f} vizualizări la 6 ore (mediana a {len(da)} postări), față de {median(nu):.0f} la celelalte {len(nu)}")
    # cât de repede vine primul răspuns al lecției: tiparul găsit pe 28 dec., despărțit de postările care îl verifică
    for cand, dupa in (("postările din care l-am găsit", False), ("de la probă încoace", True)):
        g: dict[str, list[float]] = {}
        for r in ig:
            if r["skip"] is not None and r["ore"] >= 5 and not r["reluare"] and (r["pus"] >= kids_lectii.PROBA_RASPUNS) == dupa:
                g.setdefault(kids_lectii.cand_raspunde(r["film"]), []).append(r["skip"])
        if g:
            out.append(f"- primul răspuns al lecției ({cand}), câți pleacă în 3 s: " + "; ".join(
                f"{k} {median(g[k]):.0f}% (mediana a {len(g[k])})" for k in ("până în 2 s", "la 2–3,4 s", "mai târziu sau deloc") if k in g))
    return [*out, *copii(posts), *automate(posts)]


AUTOMAT_DIN = "2026-12-30T15"  # de atunci robotul face „Cine face MUUU?”; „Cine se ascunde?” iese doar dacă episodul nou cade


def automate(posts: dict[str, dict]) -> list[str]:
    """„Cine face MUUU?” (studio/kids_cine_face.py), episodul pe care robotul îl face singur, față de filmele ieșite de la primul lui episod încoace:
    vizualizările la 6 ore și câți pleacă în primele 3 secunde. Hotărăști după patru măsurate pe un cont."""
    cazut = {p.get("episode") for p in posts.values() if (p.get("choices") or {}).get("format") == "ascunde" and str(p.get("time")) >= AUTOMAT_DIN}
    out = [f"- **ATENȚIE**: episodul automat a căzut, iar robotul a postat varianta veche de {len(cazut)} ori ({', '.join(sorted(map(str, cazut)))}); caută „Episodul automat a căzut” în rulările de pe GitHub"] if cazut else []
    g: dict[tuple[str, bool], list[tuple]] = {}
    ale = [(posts.get(k, {}), r) for k, r in _load("kids_metrics.json", {}).items() if (r.get("at6") or {}).get("views") is not None and not r.get("private")]
    din = min((str(r.get("posted")) for p, r in ale if (p.get("choices") or {}).get("format") == "cineface"), default=None)
    if not din:
        return out
    for p, r in ale:
        fel = (p.get("choices") or {}).get("format")
        if fel in ("cineface", "film") and str(r.get("posted")) >= din and not (p.get("choices") or {}).get("reluare"):
            g.setdefault((r["platform"], fel == "cineface"), []).append((r["at6"]["views"], r["at6"].get("skip_rate")))
    for plat in ("instagram", "facebook"):
        a, f = g.get((plat, True), []), g.get((plat, False), [])
        if a:
            spune = lambda x: f"{median([v for v, _ in x]):.0f} vizualizări la 6 ore (mediana a {len(x)})" + (f", {median(s):.0f}% pleacă în 3 s" if (s := [s for _, s in x if s is not None]) else "")  # noqa: E731
            out.append(f"- „Cine face MUUU?” pe {plat}: {spune(a)}" + (f"; filmele de atunci încoace: {spune(f)}" if f else ""))
    return out


def copii(posts: dict[str, dict]) -> list[str]:
    """Același film pe contul RO și pe cel EN, după prima zi: cât adună cel ieșit primul și cât al doilea. Pe Facebook, Meta scrie că
    arată mai puțin clipurile duble; la noi, a doua limbă a avut aproape mereu sub 10 vizualizări (docs/KNOWHOW.md, 28 dec.)."""
    per: dict[tuple[str, str], dict[str, tuple]] = {}
    for k, r in sorted(_load("kids_metrics.json", {}).items(), key=lambda x: str(x[1].get("posted") or "")):
        ep, ch = str(r.get("episode", "")), (posts.get(k, {}).get("choices") or {})
        if ep.startswith("film-") and r.get("platform") in MARE and r.get("snaps") and not r.get("private") and not ch.get("reluare") and r["snaps"][-1]["age_h"] >= 20:
            per.setdefault((r["platform"], ep), {}).setdefault(r["lang"], (str(r.get("posted") or ""), r["snaps"][-1].get("views", 0)))
    out = []
    for plat, prag in MARE.items():
        z = [[v for _, v in sorted(x.values(), key=lambda q: q[0])] for (p, _), x in per.items() if p == plat and len(x) == 2]
        if z:
            a, b = zip(*z)
            out.append(f"- același film pe ambele conturi ({plat}, {len(z)}): ieșit primul {median(a):.0f} vizualizări, al doilea {median(b):.0f} (medianele); "
                       f"peste {prag} ajung {sum(v > prag for v in a)}, respectiv {sum(v > prag for v in b)}")
    return out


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
    parts = [f"## Bilanț {now:%Y-%m-%d %H:%M} UTC", "", "### Urmăritorii", *followers(now), "", "### Canalele", *channels(now), "", "### Filmele", *films(), "", "### Ce a mers și ce nu (la 48 h)",
             *best_worst(), "", "### Învățarea (scor față de postările vecine ale aceluiași canal)", "```", kids_learn.report(), "```"]
    return "\n".join(parts)


if __name__ == "__main__":
    print(main())
