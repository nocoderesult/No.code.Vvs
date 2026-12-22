"""Blup mare din șase coperte: pe profilul de Instagram, coperțile a șase postări la rând (două rânduri de câte trei) fac
împreună o singură imagine cu Blup (desenată de blender/mozaic.py, tăiată în brand/mozaic/1.jpg … 6.jpg, în ordinea postării:
prima ajunge jos în dreapta, a șasea sus în stânga).

Ca imaginea să rămână întreagă, după prima bucată orice altă postare iese doar în fila Reels, nu și în grila profilului
(`share_to_feed=false`): altfel fiecare postare nouă ar împinge bucățile cu câte un loc. Bucăți sunt doar filmele care merg tot
anul (cele de sărbători ies în Reels). Ce s-a postat stă în state/kids_posts.json: `choices.bucata` și `grila`."""
from __future__ import annotations

BUCATI = 6
COPERTA = "https://raw.githubusercontent.com/nocoderesult/No.code.Vvs/main/reaction-studio/brand/mozaic/{}.jpg"
# postări de probă dinaintea primei bucăți, ieșite doar în Reels: așa vedem pe viu că Instagram respectă cererea (câmpul
# is_shared_to_feed al postării), înainte ca imaginea să depindă de asta
PROBE = {("en", "cadourile-abia-maine")}


def puse(posts: list[dict], lang: str) -> int:
    """Câte bucăți sunt deja pe profilul limbii."""
    return len({p["choices"]["bucata"] for p in posts if p.get("ok") and p.get("id") != "dry-run" and p.get("lang") == lang
                and p.get("platform") == "instagram" and (p.get("choices") or {}).get("bucata")})


def loc(posts: list[dict], lang: str, film: str | None = None, vesnic: bool = False) -> tuple[int | None, bool]:
    """(ce bucată primește postarea asta ca imagine de copertă, apare și în grila profilului?)."""
    n = puse(posts, lang)
    if vesnic and n < BUCATI:
        return n + 1, True
    return None, n == 0 and (lang, film) not in PROBE


def coperta(bucata: int) -> str:
    return COPERTA.format(bucata)
