"""„Primele cuvinte cu Blup” (formatul cerut de utilizator după un clip de referință): câte un cuvânt pe secundă, pe
bătaia muzicii. Cuvântul apare sus din litere colorate, animalul sare în scenă, Blup arată spre el și îl spune.
Vocile sunt pregătite dinainte (studio/kids_words_voice.py), deci randarea merge și pe GitHub Actions.

  python -m studio.kids_words            # EN + RO
  python -m studio.kids_words en         # doar EN
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_match
from .kids_words_voice import WORDS

PUB = kids_match.PUB
OUT = kids_match.OUT
STATE = kids_match.STATE

# ordinea: animalele pe care le știu primele cei mici, cu unicornul la final (momentul „magic”)
ANIMALS = ["dog", "cat", "duck", "cow", "pig", "horse", "frog", "chicken", "rabbit", "bear", "lion", "tiger",
           "elephant", "monkey", "penguin", "unicorn"]
MUSIC = "happy-bee.mp3"
TEXT = {"en": {"header": "FIRST WORDS: ANIMALS", "outro": "GREAT JOB!"},
        "ro": {"header": "PRIMELE CUVINTE: ANIMALE", "outro": "BRAVO!"}}
YT_TITLE = {"en": "First Words for Toddlers: Animals with Blup {emo} | Learn to Talk #shorts",
            "ro": "Primele cuvinte pentru copii: Animale cu Blup {emo} | Învățăm să vorbim #shorts"}
CAPTION = {
    "en": "Say it with Blup! {emo} One word every second: can your little one say them all? Which one is their favorite? 👇",
    "ro": "Spune cu Blup! {emo} Câte un cuvânt pe secundă: le poate spune pe toate cel mic? Care e animalul lui preferat? 👇",
}
HASHTAGS = {
    "en": ["#firstwords", "#toddlerlearning", "#learningforkids", "#animalsforkids", "#babywords", "#kidsvideos", "#blup"],
    "ro": ["#primelecuvinte", "#copii", "#animale", "#invatam", "#desenepentrucopii", "#prescolari", "#blup"],
}


def color_of(slug: str) -> str:
    """Culoarea dominantă a ilustrației (pentru animalele care nu sunt în bancă)."""
    im = np.asarray(Image.open(PUB / "kids" / "obj512" / f"{slug}.png").convert("RGBA").resize((64, 64)), dtype=float)
    a = im[:, :, 3] > 160
    r, g, b = (im[:, :, :3][a].mean(axis=0) if a.any() else (255, 217, 59))
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"


# fundalurile, pe rând (fără roz: Blup e roz); se sare peste cele prea apropiate de culoarea animalului
BGS = ["#7FCBF0", "#AFDD7E", "#B9A4F0", "#F5CE46", "#82C7C5", "#FFB36B", "#89AADC"]


def backgrounds(colors: list[str]) -> list[str]:
    out: list[str] = []
    k = 0
    for c in colors:
        h = kids_match.hue(c)
        far = lambda b: min(abs(kids_match.hue(b) - h), 360 - abs(kids_match.hue(b) - h)) >= 45  # noqa: E731
        for step in range(len(BGS)):
            b = BGS[(k + step) % len(BGS)]
            if b not in out[-2:] and far(b):
                k = (k + step + 1) % len(BGS)
                break
        else:
            b = kids_match.bg_for(c, out[-1] if out else None)
        out.append(b)
    return out


def props(lang: str, slugs: list[str], music: str = MUSIC) -> dict:
    tr = json.loads((PUB / "kids" / "v" / lang / "words.json").read_text())
    bank = {o["slug"]: o for o in json.loads((PUB / "kids" / "obj" / "bank.json").read_text())}
    beats = json.loads((PUB / "kids" / "music" / "beats.json").read_text())[music]
    colors = [bank[s]["color"] if s in bank and bank[s].get("color") else color_of(s) for s in slugs]
    items = []
    for s, color, bg in zip(slugs, colors, backgrounds(colors)):
        word = WORDS[s][0 if lang == "en" else 1]
        items.append({"img": f"kids/obj512/{s}.png", "word": word.upper(), "voice": tr[f"w_{s}"], "color": color, "bg": bg})
    return {"lang": lang, "items": items, "music": {"src": f"kids/music/{music}", "period": beats["period"], "offset": beats["offset"]},
            "cheer": tr["w__cheer"], "text": TEXT[lang], "beats": 2}


def texts(lang: str, slugs: list[str], music: str = MUSIC) -> dict:
    emo = "".join(kids_match.emoji({"slug": s, "cat": "animale"}) for s in slugs[:3])
    names = [WORDS[s][0 if lang == "en" else 1] for s in slugs]
    inside = {"en": "Words in this video: ", "ro": "Cuvintele din video: "}[lang] + ", ".join(names) + "."
    credit = kids_match.CREDITS[lang].replace(
        "Kevin MacLeod", f"„{kids_match.TRACK_TITLE[music]}” Kevin MacLeod" if lang == "ro" else f"\"{kids_match.TRACK_TITLE[music]}\" Kevin MacLeod")
    body = f"{CAPTION[lang].format(emo=emo)}\n{inside}"
    tags = HASHTAGS[lang]
    return {"title": YT_TITLE[lang].format(emo=emo), "body": body, "hashtags": tags, "credit": credit,
            "caption": f"{body}\n\n{' '.join(tags)}\n\n{credit}"}


def make(langs=("en", "ro"), slugs: list[str] | None = None) -> list[dict]:
    slugs = slugs or ANIMALS
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"used": [], "episodes": []}
    ep = f"cuvinte-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    job = PUB / "render" / ep
    res = []
    for lang in langs:
        p = props(lang, slugs)
        out = OUT / f"{ep}-{lang}.mp4"
        kids_match.render(p, out, job, comp="WordsShow")
        meta = {"file": str(out), "lang": lang, "episode": ep, **texts(lang, slugs), "objects": slugs, "music": MUSIC,
                "choices": {"format": "cuvinte"}}
        out.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        res.append(meta)
    hist["episodes"].append({"id": ep, "format": "cuvinte", "objects": slugs, "choices": {"format": "cuvinte"},
                             "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    import sys
    for m in make(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro")):
        print(m["lang"], m["file"], m["title"])
