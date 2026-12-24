"""Blup mare din șase coperte: pe profilul de Instagram, coperțile a șase postări la rând (două rânduri de câte trei) fac
împreună o singură imagine cu Blup (desenată de blender/mozaic.py, tăiată în brand/mozaic/1.jpg … 6.jpg, în ordinea postării:
prima ajunge jos în dreapta, a șasea sus în stânga).

Coperțile le pune proprietarul, de mână, din aplicație, pe primele șase postări de pe profil (cererea lui din 22 dec.: API-ul nu
poate schimba coperta unei postări deja ieșite). Ca imaginea să rămână întreagă, orice postare nouă iese doar în fila Reels, nu și
în grila profilului (`share_to_feed=false`): altfel ar împinge bucățile cu câte un loc. La fiecare rulare, înainte de postare,
`verifica` se uită pe profil dacă bucățile sunt la locul lor (state/kids_mozaic.json). Pe contul pe care nu e încă nicio bucată,
postările ies ca de obicei, și pe profil: „doar în fila Reels” adună mai puține vizualizări (kids_report, ultimul rând al filmelor).

Cu DE_MANA = False, postarea automată pune ea bucățile, pe următoarele șase filme care merg tot anul (cele de sărbători ies în
Reels); ce s-a postat stă în state/kids_posts.json: `choices.bucata` și `grila`."""
from __future__ import annotations

import datetime as dt
import io
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUCATI = 6
DE_MANA = True
INTREG = [6, 5, 4, 3, 2, 1]  # bucățile de pe profil, citite de la stânga sus
LOCURI = 15  # câte locuri ale profilului se citesc: trei postări noi deodată (un rând plin) coboară imaginea, dar o lasă întreagă
COPERTA = "https://raw.githubusercontent.com/nocoderesult/No.code.Vvs/main/reaction-studio/brand/mozaic/{}.jpg"
STARE = ROOT / "state" / "kids_mozaic.json"
# când bucățile le pune postarea automată: postări de probă dinaintea primei bucăți, ieșite doar în Reels (vedem pe viu că
# Instagram respectă cererea, prin câmpul is_shared_to_feed, înainte ca imaginea să depindă de asta)
PROBE = {("en", "cadourile-abia-maine")}


def puse(posts: list[dict], lang: str) -> int:
    """Câte bucăți a pus postarea automată pe profilul limbii."""
    return len({p["choices"]["bucata"] for p in posts if p.get("ok") and p.get("id") != "dry-run" and p.get("lang") == lang
                and p.get("platform") == "instagram" and (p.get("choices") or {}).get("bucata")})


def loc(posts: list[dict], lang: str, film: str | None = None, vesnic: bool = False, de_mana: bool = DE_MANA) -> tuple[int | None, bool]:
    """(ce bucată primește postarea asta ca imagine de copertă, apare și în grila profilului?)."""
    if de_mana:  # cât timp pe profilul limbii nu e nicio bucată, postările ies ca de obicei: și pe profil, nu doar în fila Reels
        st = (json.loads(STARE.read_text()) if STARE.exists() else {}).get(lang)
        return None, bool(st) and not st.get("a_fost") and not any(st.get("locuri") or [])
    n = puse(posts, lang)
    if vesnic and n < BUCATI:
        return n + 1, True
    return None, n == 0 and (lang, film) not in PROBE


def coperta(bucata: int) -> str:
    return COPERTA.format(bucata)


def recunoaste(jpg: bytes) -> int | None:
    """Care dintre cele șase bucăți e imaginea asta? None dacă e alta. Compară doar pătratul din mijloc: profilul poate întoarce
    coperta micșorată sau tăiată sus și jos."""
    import numpy as np
    from PIL import Image

    def mic(f):
        im = Image.open(f).convert("RGB")
        (w, h), a = im.size, min(im.size)
        return np.asarray(im.crop(((w - a) // 2, (h - a) // 2, (w + a) // 2, (h + a) // 2)).resize((24, 24), Image.BOX), float)

    a = mic(io.BytesIO(jpg))
    d = {n: float(abs(a - mic(ROOT / "brand" / "mozaic" / f"{n}.jpg")).mean()) for n in range(1, BUCATI + 1)}
    n = min(d, key=d.get)
    return n if d[n] < 14 else None


def rand(locuri: list[int | None]) -> int | None:
    """Câte rânduri de postări sunt deasupra lui Blup cel mare; None dacă imaginea nu e întreagă."""
    return next((i // 3 for i in range(0, len(locuri), 3) if locuri[i:i + BUCATI] == INTREG), None)


def pe_profil(lang: str) -> list[int | None]:
    """Ce bucată e acum pe fiecare dintre primele locuri ale profilului, de la stânga sus (doar citește)."""
    import requests

    from .publish import meta
    L = lang.upper()
    r = requests.get(f"{meta.G}/{os.environ[f'IG_{L}_USER_ID']}/media", timeout=60, params={
        "fields": "id,is_shared_to_feed,thumbnail_url,media_url", "limit": 40, "access_token": os.environ[f"IG_{L}_TOKEN"]})
    r.raise_for_status()
    grila = [m for m in r.json().get("data", []) if m.get("is_shared_to_feed") is not False][:LOCURI]
    return [recunoaste(requests.get(m.get("thumbnail_url") or m["media_url"], timeout=60).content) for m in grila]


def verifica() -> dict:
    """Sunt bucățile la locul lor? Scrie starea în state/kids_mozaic.json; o eroare nu oprește nimic."""
    st = json.loads(STARE.read_text()) if STARE.exists() else {}
    for lang in ("ro", "en"):
        if not (os.environ.get(f"IG_{lang.upper()}_USER_ID") and os.environ.get(f"IG_{lang.upper()}_TOKEN")):
            continue
        try:
            x = pe_profil(lang)
        except Exception as e:  # noqa: BLE001
            print(f"[{lang}] Blup cel mare: profilul nu s-a putut citi ({type(e).__name__})")
            continue
        k, e = rand(x), rand(x) is not None
        st[lang] = {"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "locuri": x, "intreg": e, "randuri_deasupra": k,
                    "a_fost": bool(e or (st.get(lang) or {}).get("intreg") or (st.get(lang) or {}).get("a_fost"))}
        pas = next((i for i, n in enumerate(x) if n == INTREG[0]), None)
        print(f"[{lang}] Blup cel mare pe profil: " + (("întreg" + (f", cu {k} rând{'uri' if k > 1 else ''} de postări deasupra" if k else "")) if e else
              f"{sum(n is not None for n in x)} din {BUCATI} bucăți, pe locuri {x}") + (" ← ERA ÎNTREG, ceva l-a mișcat" if st[lang]["a_fost"] and not e else "")
              + (f"; mai trebuie {'o postare' if -pas % 3 == 1 else '2 postări'} în grilă ca să fie iar întreg" if not e and pas and pas % 3 and x[pas:pas + BUCATI] == INTREG else ""))
    if st:
        STARE.parent.mkdir(parents=True, exist_ok=True)
        STARE.write_text(json.dumps(st, ensure_ascii=False, indent=1))
    return st
