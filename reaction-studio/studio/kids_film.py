"""Clipurile lui Blup făcute în Blender (blender/, studio/kids_film_make.py): se randează o singură dată, în paralel, pe
GitHub (.github/workflows/blup-film.yml), iar clipul gata stă ca fișier public în release-ul „blup-filme” al repo-ului.
Postarea lui trece prin aceeași automatizare și aceleași reguli ca orice episod (formatul „film”): fiecare film iese o
singură dată pe fiecare cont. Un film nou, nepostat, vine înaintea formatelor obișnuite.

  python -m studio.kids_film verifica     # fișierele există, au durata și mărimea așteptate"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from . import kids_match, kids_texts

OUT = kids_match.OUT
STATE = kids_match.STATE
SERIES = "film"
BASE = "https://github.com/nocoderesult/No.code.Vvs/releases/download/blup-filme"

# fiecare film: fișierul pe limbă (cu amprenta lui, ca să postăm exact clipul verificat), ce se vede în el și textele
FILMS: dict[str, dict] = {
    "toboganul-culorilor": {
        "sha256": {"ro": "", "en": ""},
        "objects": ["roșu", "galben", "albastru", "curcubeu"],
        "secunde": 19.5,
        "cover_ms": 16500,  # coperta din grila Instagram: Blup curcubeu, cu brațele sus
        "texte": {
            "ro": dict(
                title="Toboganul culorilor 🌈 Învățăm culorile cu Blup: roșu, galben, albastru #shorts",
                yt=["Un, doi, trei și Blup alunecă drept în piscina cu bile! De fiecare dată iese în altă culoare.",
                    "Cum vă jucați: numărați împreună cu Blup, iar cât stă ascuns în bile, întreabă-l pe cel mic ce culoare crede "
                    "că urmează. Apoi spuneți-o tare: roșu, galben, albastru. La final vine curcubeul, cu toate culorile.",
                    kids_texts.WHY["ro"]],
                ig=["Un, doi, trei… și Blup iese din bile în altă culoare! 🌈",
                    "Cum vă jucați: cât stă ascuns, cel mic ghicește culoarea, apoi o spuneți tare împreună: roșu, galben, albastru.",
                    "Care e culoarea preferată a celui mic acum?"],
                tags_ig=["#culori", "#invatamculorile", "#deseneanimate", "#gradinita", "#blup"],
                tags_yt=["#culori", "#invatamculorile", "#deseneanimate"],
                yt_tags=["învățăm culorile", "invatam culorile", "culori pentru copii", "culorile pentru copii", "desene animate pentru copii",
                         "tobogan", "piscina cu bile", "învățăm să numărăm", "Blup"]),
            "en": dict(
                title="Color Slide 🌈 Learn Colors with Blup: Red, Yellow, Blue #shorts",
                yt=["One, two, three, and Blup slides right into the ball pit! Every time, out pops a brand new color.",
                    "How to play: count along with Blup. While Blup is hiding in the balls, ask your little one which color is coming "
                    "next, then say it out loud: red, yellow, blue. At the end there's a rainbow with all the colors.",
                    kids_texts.WHY["en"]],
                ig=["One, two, three… and Blup pops out in a new color! 🌈",
                    "How to play: while Blup is hiding, your little one guesses the color, then you say it out loud together: red, "
                    "yellow, blue.",
                    "What's your little one's favorite color right now?"],
                tags_ig=["#learncolors", "#colorsforkids", "#toddlerlearning", "#kidslearning", "#blup"],
                tags_yt=["#learncolors", "#colorsforkids", "#toddlerlearning"],
                yt_tags=["learn colors", "colors for kids", "learn colors for toddlers", "color slide", "ball pit", "learn to count",
                         "toddler learning", "preschool", "Blup"]),
        },
    },
}


# Un film nou e în lucru: până la ora asta rulările programate nu mai scot formatele obișnuite, ca filmul să iasă primul
# (locul zilei și pauza dintre postări rămân libere pentru el). Dacă nu e gata până atunci, totul merge ca înainte.
ASTEAPTA_PANA = "2026-12-22T04:00:00+00:00"


def hold(posts: list[dict], now: dt.datetime | None = None) -> bool:
    """Așteptăm filmul nou? Nu mai așteptăm după ora fixată sau după ce un film e gata de postat."""
    now = now or dt.datetime.now(dt.timezone.utc)
    if not ASTEAPTA_PANA or now >= dt.datetime.fromisoformat(ASTEAPTA_PANA):
        return False
    return not any(ready(f, lg) for f in FILMS for lg in ("ro", "en"))


def texts(film: str, lang: str) -> dict:
    """Titlul și descrierile. Muzica e a noastră (studio/kids_film_sound.py), deci fără rând de credit."""
    return kids_texts.pack(**FILMS[film]["texte"][lang], credit="")


def ready(film: str, lang: str) -> bool:
    return bool(FILMS[film]["sha256"].get(lang))


def pending(plan: dict[str, list[str]], posts: list[dict]) -> dict[str, tuple[str, list[str]]]:
    """Pentru fiecare limbă care postează acum: primul film încă nepostat și canalele pe care lipsește."""
    done = {(p.get("lang"), p.get("platform"), (p.get("choices") or {}).get("film")) for p in posts if p.get("ok") and p.get("id") != "dry-run"}
    out: dict[str, tuple[str, list[str]]] = {}
    for lang, plats in plan.items():
        for film in FILMS:
            miss = [pl for pl in plats if (lang, pl, film) not in done]
            if ready(film, lang) and miss:
                out[lang] = (film, miss)
                break
    return out


def fetch(film: str, lang: str) -> Path:
    """Descarcă filmul și îi verifică amprenta: se postează doar fișierul verificat cadru cu cadru."""
    p = OUT / f"{film}-{lang}.mp4"
    want = FILMS[film]["sha256"][lang]
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != want:
        subprocess.run(["curl", "-fsSL", "--retry", "4", "-o", str(p), f"{BASE}/{film}-{lang}.mp4"], check=True)
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    if got != want:
        raise RuntimeError(f"{p.name}: fișierul nu e cel verificat ({got[:12]}, așteptat {want[:12]})")
    return p


def make(todo: dict[str, tuple[str, list[str]]]) -> list[dict]:
    """Episoadele de postat (aceeași formă ca la celelalte formate), trecute și în istoric."""
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"used": [], "episodes": []}
    res = []
    for lang, (film, _) in todo.items():
        num = kids_match.episode_number(lang, "film", SERIES)
        ep = f"film-{film}"
        res.append({"file": str(fetch(film, lang)), "lang": lang, "episode": ep, **texts(film, lang), "objects": FILMS[film]["objects"],
                    "music": "proprie", "cover_ms": FILMS[film].get("cover_ms"), "choices": {"format": "film", "film": film}, "number": num})
        old = next((e for e in hist["episodes"] if e["id"] == ep), None)
        if old:
            old["langs"] = sorted({*old.get("langs", []), lang})
        else:
            hist["episodes"].append({"id": ep, "format": "film", "series": SERIES, "film": film, "langs": [lang], "objects": FILMS[film]["objects"],
                                     "choices": {"format": "film", "film": film}, "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    for film_ in FILMS:
        for lang_ in ("ro", "en"):
            if ready(film_, lang_):
                f_ = fetch(film_, lang_)
                print(film_, lang_, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate:format=duration,size",
                                                    "-of", "csv=p=0", str(f_)], capture_output=True, text=True).stdout.split())
            else:
                print(film_, lang_, "nu e gata")
    sys.exit(0)
