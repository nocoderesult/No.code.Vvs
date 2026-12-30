"""Învățarea din rezultate: după fiecare postare, sistemul vede ce a mers și ce nu și alege mai des ce a mers.

Fiecare episod e descris de câteva alegeri (dimensiuni): formatul („Găsește umbra” / „Cine se ascunde?”), categoria
rundei-surpriză, muzica, numărul de runde, cât de des greșește Blup, șablonul de titlu și cel de descriere. Pentru fiecare variantă se adună scorurile episoadelor în
care a fost folosită, iar la episodul următor se alege prin Thompson sampling: variantele bune ies mai des, cele slabe
tot mai rar, dar niciuna nu dispare de tot din prima (explorare), ca sistemul să se adapteze dacă publicul se schimbă.
O variantă clar slabă (destule date, scor sigur sub medie) e „retrasă”: nu mai e aleasă, iar strategul o înlocuiește.

Scorul unei postări, față de postările vecine în timp ale aceluiași canal (aceeași platformă și limbă):
  log(vizualizări la 48 h) − mediana canalului  +  10 × (implicare − mediana)  +  (procent vizionat − mediana) / 50
  +  0,7 × (log(timpul mediu de vizionare) − mediana)  −  (cât la sută trec mai departe în 3 s − mediana) / 40
unde implicarea = (aprecieri + 2 comentarii + 3 distribuiri și redistribuiri + 2 salvări + 10 abonați noi) / vizualizări.
Ultimele două (Instagram; pe Facebook doar timpul) au fiecare cel mult ±0,5: la conturi mici, unde toate clipurile au
100–200 de vizualizări, cât se uită oamenii spune mai devreme decât vizualizările dacă un clip e bun.
Scorul episodului = media scorurilor postărilor lui. Totul se recalculează din istoric la fiecare rulare (nimic ascuns).

  python -m studio.kids_learn          # raportul: ce merge și ce nu, pe fiecare dimensiune
"""
from __future__ import annotations

import json
import math
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
HIST = STATE / "kids_history.json"
POSTS = STATE / "kids_posts.json"
METRICS = STATE / "kids_metrics.json"

DIMS: dict[str, list] = {
    # formatul episodului: „Găsește umbra”, „Cine se ascunde?” (primele cuvinte) sau „10 prieteni cu Blup” (parada de
    # personaje 3D); celelalte dimensiuni sunt doar ale formatului „umbre”
    "format": ["umbre", "ascunde", "parada", "cineface"],
    "wild": ["mâncare", "jucării", "obiecte", "natură", "muzică"],
    "music": ["happy-bee.mp3", "pixel-peeker-polka---faster.mp3", "monkeys-spinning-monkeys.mp3", "merry-go.mp3", "fluffing-a-duck.mp3"],
    "rounds": [4, 5, 6],
    "fails": ["clasic", "mai_multe", "mai_putine"],
    "title": ["t0", "t1", "t2", "t3"],
    "caption": ["c0", "c1", "c2", "c3"],
    # know-how (docs/KNOWHOW.md): cârligul (clasic / „găsește toate cele N” / „înaintea lui Blup”) și teaserul de la
    # final cu episodul următor („Data viitoare… a cui e umbra asta?”)
    "hook": ["h0", "h1", "h2"],
    "teaser": ["nu", "da"],
}
WATCH_MIN_VIEWS = 20  # sub atâtea vizualizări, timpul mediu și „trec mai departe” sunt întâmplare
EXPLORE = 0.12  # cât de des încearcă o variantă la întâmplare, indiferent de scoruri
RETIRE_MIN_N = 6  # o variantă e retrasă doar după destule episoade...
RETIRE_BELOW = -0.35  # ...și doar dacă e sigur sub medie (media + 2 erori standard sub prag)


def _load(p: Path, default):
    try:
        return json.loads(p.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def post_scores() -> dict[str, list[float]]:
    """Scorul fiecărei postări, grupat pe episod: la 48 h când există, altfel semnalul timpuriu de la 6 h (ca învățarea
    să pornească din prima zi, nu abia după două). Fiecare scor e calculat față de postările vecine măsurate la
    aceeași vârstă, deci cele două feluri de scor sunt comparabile."""
    out = _scores("at6")
    out.update(_scores("at48"))  # unde există, scorul de la 48 h e mai sigur și îl înlocuiește pe cel timpuriu
    return out


def _scores(key: str) -> dict[str, list[float]]:
    """Scorul postărilor măsurate la vârsta `key` (at6 / at48). Comparăm cu vecinii în timp de pe același canal
    (cele mai apropiate ~14 postări), ca o creștere generală a contului să nu fie pusă pe seama alegerilor recente."""
    metrics = _load(METRICS, {})
    by_chan: dict[str, list[tuple[str, str, dict]]] = {}
    for rec in metrics.values():
        m = rec.get(key)
        if not m or not rec.get("episode") or rec.get("private"):
            continue
        by_chan.setdefault(f"{rec['platform']}:{rec['lang']}", []).append((rec.get("posted", ""), rec["episode"], m))
    out: dict[str, list[float]] = {}
    for rows in by_chan.values():
        if len(rows) < 3:  # prea puține postări pe canal ca să știm ce e „normal” acolo
            continue
        rows.sort(key=lambda r: r[0])
        v = [math.log1p(m.get("views", 0)) for _, _, m in rows]
        e = [_eng(m) for _, _, m in rows]
        pct = [m.get("avg_pct") for _, _, m in rows]
        ok = [m.get("views", 0) >= WATCH_MIN_VIEWS for _, _, m in rows]
        sec = [math.log(m["avg_watch_ms"] / 1000) if o and m.get("avg_watch_ms", 0) > 200 else None for o, (_, _, m) in zip(ok, rows)]
        skip = [m.get("skip_rate") if o else None for o, (_, _, m) in zip(ok, rows)]
        for i, (_, ep, m) in enumerate(rows):
            nb = [j for j in range(max(0, i - 7), min(len(rows), i + 8)) if j != i]
            mv = statistics.median(v[j] for j in nb)
            me = statistics.median(e[j] for j in nb)
            s = (v[i] - mv) + 10 * (e[i] - me)
            pn = [pct[j] for j in nb if pct[j] is not None]
            if pct[i] is not None and pn:
                s += (pct[i] - statistics.median(pn)) / 50
            for q, k in ((sec, 0.7), (skip, -1 / 40)):
                qn = [q[j] for j in nb if q[j] is not None]
                if q[i] is not None and len(qn) >= 2:
                    s += max(-0.5, min(0.5, k * (q[i] - statistics.median(qn))))
            out.setdefault(ep, []).append(s)
    return out


def _eng(m: dict) -> float:
    """Implicarea pe vizualizare. Un abonat nou (YouTube: subscribersGained) e scopul (10k urmăritori), deci cântărește
    cât 10 aprecieri; distribuirile și salvările arată că videoclipul e util părinților."""
    views = max(1, m.get("views", 0))
    return (m.get("likes", 0) + 2 * m.get("comments", 0) + 3 * (m.get("shares", 0) + m.get("reposts", 0)) + 2 * m.get("saves", 0)
            + 10 * m.get("subs", 0)) / views


def attention() -> dict[str, dict]:
    """Cât se uită oamenii la fiecare format, pe Instagram: mediana timpului de vizionare și cât la sută trec mai departe
    în primele 3 secunde (la 48 h, altfel la 6 h). Aici se vede dacă un cârlig sau un format nou chiar ține privirea."""
    fmt = {e["id"]: (e.get("choices") or {}).get("format") or e.get("format") or "?" for e in _load(HIST, {"episodes": []}).get("episodes", [])}
    raw: dict[str, dict[str, list[float]]] = {}
    for rec in _load(METRICS, {}).values():
        m = rec.get("at48") or rec.get("at6")
        if rec.get("platform") != "instagram" or not m or m.get("views", 0) < WATCH_MIN_VIEWS:
            continue
        r = raw.setdefault({"match": "umbre"}.get(f := fmt.get(rec.get("episode"), "?"), f), {"views": [], "sec": [], "skip": []})
        r["views"].append(m["views"])
        if m.get("avg_watch_ms"):
            r["sec"].append(m["avg_watch_ms"] / 1000)
        if m.get("skip_rate") is not None:
            r["skip"].append(m["skip_rate"])
    return {f: {"n": len(r["views"]), **{k: round(statistics.median(v), 1) for k, v in r.items() if v}} for f, r in raw.items()}


def arm_stats() -> dict[str, dict[str, dict]]:
    """Pentru fiecare dimensiune și variantă: câte episoade măsurate, media scorului, eroarea standard."""
    hist = _load(HIST, {"episodes": []})
    scores = post_scores()
    raw: dict[str, dict[str, list[float]]] = {d: {str(a): [] for a in opts} for d, opts in DIMS.items()}
    for ep in hist.get("episodes", []):
        ch, sc = ep.get("choices"), scores.get(ep["id"])
        if not ch or not sc:
            continue
        r = sum(sc) / len(sc)
        for d in DIMS:
            v = ch.get(d)
            if d == "format" and v is None and ep.get("format") == "match":
                v = "umbre"  # episoadele „Găsește umbra” de dinaintea dimensiunii „format”
            if v is not None:
                raw[d].setdefault(str(v), []).append(r)
    out: dict[str, dict[str, dict]] = {}
    for d, arms in raw.items():
        out[d] = {}
        for a, rs in arms.items():
            n = len(rs)
            mean = sum(rs) / (n + 1)  # +1: „trage” spre 0 până se adună date (prior neutru)
            var = statistics.pvariance(rs) if n >= 2 else 1.0
            se = math.sqrt(max(var, 0.25) / (n + 1))
            out[d][a] = {"n": n, "mean": round(mean, 4), "se": round(se, 4), "retired": n >= RETIRE_MIN_N and mean + 2 * se < RETIRE_BELOW}
    return out


def choose(rng: random.Random | None = None) -> dict:
    """Alegerile episodului următor (Thompson sampling pe fiecare dimensiune, cu puțină explorare la întâmplare)."""
    rng = rng or random.Random()
    stats = arm_stats()
    ch: dict = {}
    for d, opts in DIMS.items():
        live = [a for a in opts if not stats[d].get(str(a), {}).get("retired")] or opts
        if rng.random() < EXPLORE:
            ch[d] = rng.choice(live)
            continue
        best, best_v = live[0], -1e9
        for a in live:
            st = stats[d].get(str(a), {"mean": 0.0, "se": 1.0})
            v = rng.gauss(st["mean"], st["se"])
            if v > best_v:
                best, best_v = a, v
        ch[d] = best
    return ch


def ensure_types(ch: dict) -> dict:
    """Alegerile ca valori simple (JSON), cu tipul din DIMS (ex. rounds rămâne număr)."""
    out = {}
    for d, v in ch.items():
        opts = DIMS.get(d, [])
        out[d] = next((o for o in opts if str(o) == str(v)), v)
    return out


def report() -> str:
    stats = arm_stats()
    scores = post_scores()
    lines = [f"Episoade măsurate la 48 h: {len(scores)}"]
    for d, arms in stats.items():
        lines.append(f"\n{d}:")
        for a, st in sorted(arms.items(), key=lambda kv: -kv[1]["mean"]):
            flag = "  ← RETRASĂ (slabă)" if st["retired"] else ""
            lines.append(f"  {a:34s} n={st['n']:3d}  scor={st['mean']:+.3f} ± {st['se']:.3f}{flag}")
    lines.append("\nCât se uită oamenii pe Instagram, pe format (mediane):")
    for f, r in sorted(attention().items(), key=lambda kv: -kv[1].get("sec", 0)):
        lines.append(f"  {f:12s} n={r['n']:3d}  {r['views']:.0f} vizualizări, {r.get('sec', 0):.1f} s în medie"
                     + (f", {r['skip']:.0f}% trec mai departe în 3 s" if "skip" in r else ""))
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
    print("\nurmătoarea alegere (exemplu):", choose())
