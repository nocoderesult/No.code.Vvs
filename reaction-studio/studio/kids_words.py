"""„Cine se ascunde?” — Primele cuvinte cu Blup (v2). Prima versiune („un cuvânt pe secundă”) era o enumerare prea
rapidă și fără sens pentru un copil mic. Acum fiecare animal e un mic joc: se ascunde după tufiș și își face sunetul,
Blup întreabă „Cine face așa?”, pauză (copilul ghicește), animalul iese, Blup spune cuvântul, „Spune cu mine!” /
„Acum tu!”, pauză (copilul repetă), Blup confirmă, bravo. 4 animale, ritm calm (docs/KNOWHOW.md).
Vocile sunt pregătite dinainte (studio/kids_words_voice.py, studio/kids_voice.py), deci randarea merge și pe GitHub Actions.

  python -m studio.kids_words            # EN + RO
  python -m studio.kids_words en         # doar EN
"""
from __future__ import annotations

import datetime as dt
import json
import random

import numpy as np
from PIL import Image

from . import kids_match
from .kids_words_voice import WORDS

PUB = kids_match.PUB
OUT = kids_match.OUT
STATE = kids_match.STATE

SERIES = "ascunde"  # seria „Cine se ascunde?” (numărul episodului se numără doar în seria asta)
# animalele cu un sunet pe care îl recunoaște orice copil mic și pe care nu-l face și altul („Raaar” doar la leu)
POOL = ["cow", "dog", "cat", "duck", "pig", "horse", "frog", "chicken", "lion", "elephant"]
FIRST = ["cow", "dog", "cat", "duck", "pig"]  # primul animal e cârligul: sunetele cele mai cunoscute
ROUNDS = 4
MUSIC = "carefree.mp3"  # 96 BPM, liniștită: formatul e calm, muzica stă jos sub voce și în pauze
TEXT = {"en": {"header": "WHO'S HIDING?", "outro": "GREAT JOB!"},
        "ro": {"header": "CINE SE ASCUNDE?", "outro": "BRAVO!"}}
YT_TITLE = {"en": "Who's Hiding? Animal Sounds for Toddlers {emo} | First Words with Blup · Ep. {ep} #shorts",
            "ro": "Cine se ascunde? Sunetele animalelor pentru copii {emo} | Primele cuvinte cu Blup · Ep. {ep} #shorts"}
# pentru părinți: ce e jocul + cum îl folosesc; fără cereri de like/share/comentariu (docs/KNOWHOW.md)
CAPTION = {
    "en": "😍 Which animal is your favorite? {emo}\nWho's hiding in the bush? 🌿 Listen to the sound, guess the animal, "
          "then say the word with Blup!\nSay each word together with your little one 💗 A new Blup game every day.",
    "ro": "😍 Care animal îți place cel mai mult? {emo}\nCine se ascunde în tufiș? 🌿 Ascultă sunetul, ghicește animalul "
          "și spune cuvântul cu Blup!\nSpuneți cuvintele împreună cu cel mic 💗 Un joc nou cu Blup în fiecare zi.",
}
HASHTAGS = {
    "en": ["#animalsounds", "#kidslearning", "#firstwords", "#toddlerlearning", "#learningforkids", "#kidsvideos", "#blup"],
    "ro": ["#sunetelanimalelor", "#primelecuvinte", "#copii", "#animale", "#invatam", "#prescolari", "#blup"],
}


def color_of(slug: str) -> str:
    """Culoarea dominantă a ilustrației (pentru animalele care nu sunt în bancă)."""
    im = np.asarray(Image.open(PUB / "kids" / "obj512" / f"{slug}.png").convert("RGBA").resize((64, 64)), dtype=float)
    a = im[:, :, 3] > 160
    r, g, b = (im[:, :, :3][a].mean(axis=0) if a.any() else (255, 217, 59))
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"


# fundalurile, pe rând (fără roz: Blup e roz; fără verde: tufișul e verde); se sare peste cele apropiate de animal
BGS = ["#7FCBF0", "#B9A4F0", "#F5CE46", "#89AADC", "#FFB36B", "#82C7C5"]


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


def pick(hist: dict, rng: random.Random, n: int = ROUNDS) -> list[str]:
    """Animalele episodului: altele decât în episodul trecut al seriei (cât se poate), primul dintre cele mai cunoscute."""
    last = next((e.get("objects", []) for e in reversed(hist.get("episodes", [])) if e.get("series") == SERIES), [])
    fresh = [s for s in POOL if s not in last]
    first = rng.choice([s for s in FIRST if s in fresh] or FIRST)
    rest = [s for s in (fresh if len(fresh) >= n else POOL) if s != first]
    rng.shuffle(rest)
    return [first] + rest[: n - 1]


def timeline(p: dict) -> dict:
    """Momentele fiecărei runde, exact ca wordsPlan din remotion/src/kids/WordsShow.tsx (pentru verificări și cadre de test)."""
    fps, wipe, p1, p2 = 30, 8, 26, 36
    sec = lambda t: round(t["duration"] * fps)  # noqa: E731
    listen_at = 3 + sec(p["lines"]["hook"]) + 2
    t, rs = 0, []
    for i, it in enumerate(p["items"]):
        r0 = t
        s_at = listen_at + sec(p["lines"]["listen"]) + 3 if i == 0 else r0 + wipe + 6
        a_at = s_at + sec(it["sound"]) + 3
        susp = a_at + sec(p["lines"]["ask"])
        rv = susp + p1
        n_at = rv + 4
        c_at = n_at + sec(it["name"]) + 3
        pause = c_at + sec(p["lines"]["say"] if i == 0 else p["lines"]["turn"])
        k_at = pause + p2
        cheer = k_at + sec(it["name"]) + 1
        ex = cheer + 14
        end = ex + 12
        rs.append({"r0": r0, "sAt": s_at, "aAt": a_at, "susp": susp, "rv": rv, "nAt": n_at, "cAt": c_at, "pause": pause,
                   "kAt": k_at, "cheer": cheer, "ex": ex, "end": end})
        t = end
    return {"rounds": rs, "outro": t, "total": t + max(100, sec(p["lines"]["outro"]) + 58)}


def props(lang: str, slugs: list[str], ep: int, music: str = MUSIC) -> dict:
    v = PUB / "kids" / "v" / lang
    words = json.loads((v / "words.json").read_text())
    tracks = json.loads((v / "tracks.json").read_text())
    extra = json.loads((v / "extra.json").read_text())
    match = json.loads((v / "match.json").read_text())
    bank = {o["slug"]: o for o in json.loads((PUB / "kids" / "obj" / "bank.json").read_text())}
    beats = json.loads((PUB / "kids" / "music" / "beats.json").read_text())[music]
    colors = [bank[s]["color"] if s in bank and bank[s].get("color") else color_of(s) for s in slugs]
    items = []
    for s, color, bg in zip(slugs, colors, backgrounds(colors)):
        snd = tracks[f"s_{s}"]
        items.append({"img": f"kids/obj512/{s}.png", "word": WORDS[s][0 if lang == "en" else 1].upper(), "name": words[f"w_{s}"],
                      "sound": snd, "soundText": snd["text"].upper(), "color": color, "bg": bg})
    return {"lang": lang, "items": items, "music": {"src": f"kids/music/{music}", "period": beats["period"], "offset": beats["offset"]},
            "lines": {"hook": words["w__hook"], "listen": extra["listen"], "ask": words["w__ask"], "say": words["w__say"],
                      "turn": words["w__turn"], "outro": match["outro"]},
            "text": {**TEXT[lang], "badge": str(ep)}}


def texts(lang: str, slugs: list[str], ep: int, music: str = MUSIC) -> dict:
    emo = "".join(kids_match.emoji({"slug": s, "cat": "animale"}) for s in slugs[:3])
    names = [WORDS[s][0 if lang == "en" else 1] for s in slugs]
    inside = {"en": "In this episode: ", "ro": "În episod: "}[lang] + " · ".join(
        f"{n} {kids_match.emoji({'slug': s, 'cat': 'animale'})}" for n, s in zip(names, slugs))
    credit = kids_match.CREDITS[lang].replace(
        "Kevin MacLeod", f"„{kids_match.TRACK_TITLE[music]}” Kevin MacLeod" if lang == "ro" else f"\"{kids_match.TRACK_TITLE[music]}\" Kevin MacLeod")
    body = f"{CAPTION[lang].format(emo=emo)}\n{inside}"
    tags = HASHTAGS[lang]
    return {"title": YT_TITLE[lang].format(emo=emo, ep=ep), "body": body, "hashtags": tags, "credit": credit,
            "caption": f"{body}\n\n{' '.join(tags)}\n\n{credit}"}


def make(langs=("en", "ro"), slugs: list[str] | None = None, seed: int | None = None) -> list[dict]:
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"used": [], "episodes": []}
    seed = seed if seed is not None else int(dt.datetime.now().timestamp())
    slugs = slugs or pick(hist, random.Random(seed))
    ep = f"cuvinte-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    job = PUB / "render" / ep
    res = []
    for lang in langs:
        num = kids_match.episode_number(lang, "cuvinte", SERIES)
        p = props(lang, slugs, num)
        out = OUT / f"{ep}-{lang}.mp4"
        kids_match.render(p, out, job, comp="WordsShow")
        meta = {"file": str(out), "lang": lang, "episode": ep, **texts(lang, slugs, num), "objects": slugs, "music": MUSIC,
                "choices": {"format": "ascunde"}, "number": num}
        out.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        res.append(meta)
    hist["episodes"].append({"id": ep, "seed": seed, "format": "cuvinte", "series": SERIES, "objects": slugs,
                             "choices": {"format": "ascunde"}, "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    import sys
    for m in make(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro")):
        print(m["lang"], m["file"], m["title"])
