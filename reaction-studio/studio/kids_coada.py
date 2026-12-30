"""Coada: ce film iese, când și pe ce limbă, după regulile de acum. Data spusă proprietarului se citește de aici, nu din memorie
(docs/GRESELI.md, 13.9). Nu postează și nu schimbă nimic. Întâi spune ce e gata doar la noi, pe ramură: robotul postează ce e pe main (10.22).

  python -m studio.kids_coada [zile]   (implicit 6; postările și cifrele se citesc din ramura main, unde le scrie automatizarea)"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from . import kids_cine_face as C
from . import kids_film as F
from . import kids_guard as G

ROOT, UTC, CANALE = Path(__file__).resolve().parent.parent, dt.timezone.utc, ["youtube", "instagram", "facebook"]
POSTAREA = ("filme", "studio", "rules", "brand/coperte", "remotion/src", "remotion/public/kids")  # de aici se face o postare
AUTOMAT = "„Cine face…?” (episodul automat, cu alte animale)"
ZILE = ("luni", "marți", "miercuri", "joi", "vineri", "sâmbătă", "duminică")


def stare(nume: str):
    """Fișierul de stare din main; dacă nu se poate citi de acolo, cel de aici."""
    p = subprocess.run(["git", "show", f"origin/main:{ROOT.name}/state/{nume}.json"], capture_output=True, text=True, cwd=ROOT)
    return json.loads(p.stdout or (ROOT / "state" / f"{nume}.json").read_text())


def nepublicat() -> list[str]:
    """Fișierele de care ține o postare, schimbate la noi și încă neajunse pe main. O reparație uitată aici iese tot stricată."""
    g = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    baza = g("merge-base", "origin/main", "HEAD")
    return g("diff", "--name-only", "--relative", baza, "--", *POSTAREA).splitlines() if baza else []


def coada(zile: int = 6, acum: dt.datetime | None = None) -> list[tuple[dt.datetime, str, str | None, str | None, bool]]:
    """[(ora UTC, limba, filmul, episodul automat sau None, felul titlului sau „curat”, a ieșit deja pe celălalt cont?)], presupunând că fiecare oră
    bună iese la timp. A doua copie a unui film aproape nu mai e arătată (docs/KNOWHOW.md, 28 dec.)."""
    P, M, acum, o = list(stare("kids_posts")), stare("kids_metrics"), acum or dt.datetime.now(UTC), []
    pauza = dt.timedelta(hours=float(G.rules()["min_gap_h"]))
    ore = sorted((acum.replace(hour=h, minute=2, second=0, microsecond=0) + dt.timedelta(days=z), lg) for lg in ("ro", "en") for h in G.best_hours(lg, G.daily_cap("instagram", lg, P, acum)) for z in range(zile + 1))
    for t, lg in ore:
        if not acum <= t < acum + dt.timedelta(days=zile): continue
        t = max([t, *(G._t(p["time"]) + pauza for p in P if p.get("ok") and p.get("lang") == lg and p.get("platform") == "instagram" and p.get("id") != "dry-run")])  # paza nu lasă două postări mai apropiate
        r = F.pending({lg: CANALE}, P, t).get(lg)
        if not r:  # fără film nou, robotul face singur un episod cu alte animale, cel mult două pe zi pe un cont
            loc = C.are_loc(P, lg, t); o.append((t, lg, AUTOMAT if loc else None, None, False))
            if loc: P.append(dict(ok=True, id="x", lang=lg, platform="instagram", episode=f"auto{len(P)}", time=t.isoformat(), choices=dict(format="cineface")))
            continue
        tip = F.alege_tip(r[0], lg, P, M); cu = F.cu_titlu(r[0], lg, P, M); o.append((t, lg, r[0], tip if cu else F.CURAT, bool(F._postate(P, "en" if lg == "ro" else "ro", r[0]))))
        P += [dict(ok=True, id="x", lang=lg, platform=p, time=t.isoformat(), choices=dict(film=r[0], ecran=tip if cu else F.CURAT, rand=tip)) for p in r[1]]
    return sorted(o, key=lambda x: x[0])


if __name__ == "__main__":
    if L := nepublicat(): print(f"NEPUBLICAT: {len(L)} fișiere de care ține postarea sunt doar pe ramură, nu și pe main: {', '.join(L[:6])}{' …' if len(L) > 6 else ''}\n")
    for t, lg, film, fel, copie in coada(int(sys.argv[1]) if len(sys.argv) > 1 else 6):
        r = t.astimezone(ZoneInfo("Europe/Bucharest")); print(f"{ZILE[r.weekday()]:9} {r:%d.%m %H:%M} (ora României)  {lg}  {film or '— nimic nou'}{f'  [{fel}]' if fel else ''}{'  (a doua copie: a ieșit pe celălalt cont)' if copie else ''}")
