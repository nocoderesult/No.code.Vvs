"""Coada: ce film iese, când și pe ce limbă, după regulile de acum. Data spusă proprietarului se citește de aici, nu din memorie
(docs/GRESELI.md, 13.9). Nu postează și nu schimbă nimic.

  python -m studio.kids_coada [zile]   (implicit 6; postările și cifrele se citesc din ramura main, unde le scrie automatizarea)"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from . import kids_film as F
from . import kids_guard as G

ROOT, UTC, CANALE = Path(__file__).resolve().parent.parent, dt.timezone.utc, ["youtube", "instagram", "facebook"]
ZILE = ("luni", "marți", "miercuri", "joi", "vineri", "sâmbătă", "duminică")


def stare(nume: str):
    """Fișierul de stare din main; dacă nu se poate citi de acolo, cel de aici."""
    p = subprocess.run(["git", "show", f"origin/main:{ROOT.name}/state/{nume}.json"], capture_output=True, text=True, cwd=ROOT)
    return json.loads(p.stdout or (ROOT / "state" / f"{nume}.json").read_text())


def coada(zile: int = 6, acum: dt.datetime | None = None) -> list[tuple[dt.datetime, str, str | None, str | None]]:
    """[(ora UTC, limba, filmul sau None, felul titlului sau „curat”)], presupunând că fiecare oră bună iese la timp."""
    P, M, acum, o = list(stare("kids_posts")), stare("kids_metrics"), acum or dt.datetime.now(UTC), []
    ore = sorted((acum.replace(hour=h, minute=2, second=0, microsecond=0) + dt.timedelta(days=z), lg) for lg in ("ro", "en") for h in G.best_hours(lg, G.daily_cap("instagram", lg, P, acum)) for z in range(zile + 1))
    for t, lg in ore:
        if not acum <= t < acum + dt.timedelta(days=zile): continue
        r = F.pending({lg: CANALE}, P, t).get(lg)
        if not r: o.append((t, lg, None, None)); continue
        tip = F.alege_tip(r[0], lg, P, M); cu = F.cu_titlu(r[0], lg, P, M); o.append((t, lg, r[0], tip if cu else F.CURAT))
        P += [dict(ok=True, id="x", lang=lg, platform=p, time=t.isoformat(), choices=dict(film=r[0], ecran=tip if cu else F.CURAT, rand=tip)) for p in r[1]]
    return o


if __name__ == "__main__":
    for t, lg, film, fel in coada(int(sys.argv[1]) if len(sys.argv) > 1 else 6):
        r = t.astimezone(ZoneInfo("Europe/Bucharest")); print(f"{ZILE[r.weekday()]:9} {r:%d.%m %H:%M} (ora României)  {lg}  {film or '— nimic nou'}{f'  [{fel}]' if fel else ''}")
