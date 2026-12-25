"""Cei mai buni creatori de animație de pe Instagram: cine crește acum, cu ce clipuri și ce fel de clip aduce urmăritori.

Strategul îl rulează în fiecare zi pe studiul deschis (`kids_study deschide …`) și îl compară cu citirea de ieri:
- urmăritorii câștigați pe zi, aprecierile câștigate și câți urmăritori vin la 1.000 de aprecieri, pe fel de conținut
  (lecții, clipuri în care privitorul pune degetul pe ecran, glume și povești);
- clipurile din ultimele zile care au sărit mult peste mediana contului lor, cu începutul textului: idei pentru noi.
Repo-ul e public: în state/kids_creators.json intră doar coduri și cifre. Numele apar doar pe ecranul strategului.

  python -m studio.kids_creators DIR_STUDIU [--scrie]     (--scrie păstrează citirea de azi pentru comparația de mâine)
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import statistics as st
import sys
from pathlib import Path

STATE = Path(__file__).resolve().parent.parent / "state" / "kids_creators.json"
LECTII = re.compile(r"\blearn|\bnames?\b|alphabet|\babc|\bcount(ing)?\b|\bnumbers?\b|\bcolou?rs?\b|\bshapes?\b|nursery|animal sounds|good (habits|manners)|"
                    r"aprende|números|colores|învăț|culori|\bcores\b|números", re.I)
DEGET = re.compile(r"#interactive|put your finger|save (him|her|them|pio)|protect (him|her|them|pio)|pune degetul", re.I)
FELURI = {"lectii": "lecții", "deget": "pui degetul pe ecran", "glume": "glume și povești"}


def cod(username: str) -> str:
    return hashlib.sha256(f"blup:{username.lower()}".encode()).hexdigest()[:12]


def _ora(m: dict) -> dt.datetime:
    return dt.datetime.fromisoformat(m["timestamp"].replace("+0000", "+00:00"))


def fel(media: list[dict]) -> str:
    """Felul contului, din textele postărilor lui: o treime de lecții (sau de „pune degetul”) ajunge. La lecții se cer cel puțin două cuvinte
    diferite: două conturi de glume treceau drept lecții pentru un „colors” sau „name” din semnătura fiecărei postări (25 decembrie)."""
    t = [m.get("caption") or "" for m in media] or [""]
    if sum(bool(DEGET.search(x)) for x in t) >= len(t) / 3:
        return "deget"
    cuvinte = {w.group(0).lower().rstrip("s") for x in t for w in LECTII.finditer(x)}
    return "lectii" if len(cuvinte) > 1 and sum(bool(LECTII.search(x)) for x in t) >= len(t) / 3 else "glume"


def citeste(d: Path) -> dict[str, dict]:
    """{nume: {urm, clipuri: {id: aprecieri}, media}} din fișierele ig_*.json ale studiului."""
    out = {}
    for f in sorted(d.glob("ig_*.json")):
        p = json.loads(f.read_text())
        if p.get("followers_count") is None:
            continue
        media = [m for m in p.get("media", []) if m.get("like_count") is not None and m.get("timestamp")]
        out[p["username"]] = {"urm": int(p["followers_count"]), "media": media, "clipuri": {m["id"]: int(m["like_count"]) for m in media}}
    return out


def crestere(azi: dict[str, dict], stare: dict, now: dt.datetime) -> list[dict]:
    """Ce a câștigat fiecare cont de la citirea dinainte (minim 3 ore), cel mai rapid întâi."""
    rows = []
    for u, a in azi.items():
        v = stare.get(cod(u))
        ore = (now - dt.datetime.fromisoformat(v["ora"])).total_seconds() / 3600 if v else 0
        if ore < 3:
            continue
        t0 = dt.datetime.fromisoformat(v["ora"])
        nou = {m["id"] for m in a["media"] if _ora(m) > t0}
        cu = [i for i in a["clipuri"] if i in v["clipuri"] or i in nou]
        apr = sum(max(0, a["clipuri"][i] - v["clipuri"].get(i, 0)) for i in cu)
        # o citire cu mai puține pagini decât cealaltă vede doar o parte din aprecieri: urmăritorii la mie ar ieși umflați
        intreg = len(cu) >= .7 * max(len(a["clipuri"]), len(v["clipuri"]))
        rows.append({"cont": u, "fel": fel(a["media"]), "urm": a["urm"], "pe_zi": (a["urm"] - v["urm"]) / ore * 24, "plus": a["urm"] - v["urm"], "apr": apr, "ore": ore, "intreg": intreg})
    return sorted(rows, key=lambda r: -r["pe_zi"])


def pe_feluri(rows: list[dict]) -> list[str]:
    out = []
    for k, nume in FELURI.items():
        g = [r for r in rows if r["fel"] == k and r["apr"] > 0 and r.get("intreg", True)]
        if g:
            mia = lambda x: 1000 * sum(r["plus"] for r in x) / max(1, sum(r["apr"] for r in x))  # noqa: E731
            rest = [r for r in g if r is not max(g, key=lambda r: r["plus"])]  # un singur cont poate strica tot totalul (23 dec.)
            out.append(f"{nume}: {len(g)} conturi, {sum(r['plus'] for r in g):+d} urmăritori la {sum(r['apr'] for r in g)} aprecieri noi; la mia de "
                       f"aprecieri: contul din mijloc {st.median(mia([r]) for r in g):.0f}, toate {mia(g):.0f}" + (f", fără cel mai mare {mia(rest):.0f}" if rest else ""))
    return out


def sarituri(azi: dict[str, dict], now: dt.datetime, zile: float = 4, de_ori: float = 3) -> list[tuple[float, str, dict]]:
    """Reels noi care au trecut mult peste mediana contului lor."""
    out = []
    for u, a in azi.items():
        R = [m for m in a["media"] if m.get("media_product_type") == "REELS"]
        vechi = [int(m["like_count"]) for m in R if (now - _ora(m)).days >= 1]
        if len(vechi) < 8:
            continue
        med = max(20.0, st.median(vechi))
        out += [(int(m["like_count"]) / med, u, m) for m in R if (now - _ora(m)).total_seconds() < zile * 86400 and int(m["like_count"]) >= de_ori * med]
    return sorted(out, key=lambda r: -int(r[2]["like_count"]))


def scrie(azi: dict[str, dict], stare: dict, now: dt.datetime) -> dict:
    for u, a in azi.items():
        v = stare.get(cod(u), {})
        stare[cod(u)] = {"ora": now.isoformat(timespec="minutes"), "fel": fel(a["media"]), "urm": a["urm"], "clipuri": a["clipuri"],
                         "istoric": (v.get("istoric", []) + [[f"{now:%Y-%m-%d}", a["urm"]]])[-120:]}
    return stare


def main(argv: list[str]) -> int:
    azi, now = citeste(Path(argv[1])), dt.datetime.now(dt.timezone.utc)
    stare = json.loads(STATE.read_text()) if STATE.exists() else {}
    rows = crestere(azi, stare, now)
    print(f"{len(azi)} conturi citite, {len(rows)} cu o citire dinainte, {sum(not r['intreg'] for r in rows)} citite altfel decât ieri (doar la creștere)"
          "\n\nCine crește cel mai repede:")
    for r in rows[:15]:
        print(f"  {r['pe_zi']:+8.0f} urmăritori/zi · {r['cont']} ({r['urm']}) · {FELURI[r['fel']]} · {r['apr']} aprecieri noi în {r['ore']:.0f} h")
    print("\nCe fel de clip aduce urmăritori:", *pe_feluri(rows), sep="\n  ")
    print("\nClipuri noi care au sărit peste mediana contului lor:")
    for x, u, m in sarituri(azi, now)[:20]:
        print(f"  {int(m['like_count']):8d} ❤ ({x:.0f}×) {u} · {m['timestamp'][5:16]} · {(m.get('caption') or '').replace(chr(10), ' / ')[:140]}")
    if "--scrie" in argv:
        STATE.write_text(json.dumps(scrie(azi, stare, now), ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"\ncitirea de azi e păstrată ({len(azi)} conturi, doar coduri și cifre)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv))
