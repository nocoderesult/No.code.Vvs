"""„10 prieteni cu Blup” — parada personajelor 3D (remotion/src/kids/ParadeShow.tsx).

E formatul cu care a crescut cel mai repede contul studiat pe 18 dec. (docs/KNOWHOW.md): liste de 10 personaje drăguțe,
3D, foarte colorate, pe o cărare, fiecare cu numele lui pe o tăbliță de lemn (fructele: 154 de mii de aprecieri,
animalele de la fermă: 44 de mii). La noi Blup e gazda: le spune numele, ei își fac sunetul, copilul îi numără și îi
„colecționează”, iar la final răspunde la „Care ți-a plăcut cel mai mult?”.

Desenele: studio/kids_art.py (generate gratuit, pe GitHub) → studio/kids_cutout.py → remotion/public/kids/3d/art.json.
Vocile: studio/kids_parade_voice.py (parade.json) + banca de obiecte (tracks.json).

  python -m studio.kids_parade                 # EN + RO, categoria care urmează
  python -m studio.kids_parade en ferma        # doar EN, la fermă
"""
from __future__ import annotations

import datetime as dt
import json
import random

from . import kids_match
from .kids_parade_voice import CATS, NEW

PUB = kids_match.PUB
OUT = kids_match.OUT
STATE = kids_match.STATE
ART = PUB / "kids" / "3d" / "art.json"
SERIES = "parada"
FIRST = {"ferma": ["cow", "pig", "dog"], "livada": ["apple", "banana", "strawberry"], "jungla": ["lion", "elephant", "monkey"],
         "mare": ["octopus", "turtle", "dolphin"], "legume": ["carrot", "tomato", "broccoli"],
         "vehicule": ["fire-engine", "bus", "locomotive"], "pasari": ["owl", "parrot", "penguin"]}
MUSIC = {"ferma": "fluffing-a-duck.mp3", "livada": "merry-go.mp3", "jungla": "monkeys-spinning-monkeys.mp3",
         "mare": "carefree.mp3", "legume": "happy-bee.mp3", "vehicule": "pixel-peeker-polka---faster.mp3",
         "pasari": "merry-go.mp3"}
TITLE = {
    "ferma": {"en": ["FARM ANIMALS"], "ro": ["ANIMALE", "DE LA FERMĂ"]},
    "livada": {"en": ["FRUITS"], "ro": ["FRUCTE"]},
    "jungla": {"en": ["WILD ANIMALS"], "ro": ["ANIMALE", "SĂLBATICE"]},
    "mare": {"en": ["SEA ANIMALS"], "ro": ["ANIMALE", "DIN MARE"]},
    "legume": {"en": ["VEGETABLES"], "ro": ["LEGUME"]},
    "vehicule": {"en": ["VEHICLES"], "ro": ["MIJLOACE", "DE TRANSPORT"]},
    "pasari": {"en": ["BIRDS"], "ro": ["PĂSĂRI"]},
}
# titlul de YouTube: ce caută părinții („farm animals for kids”, „animale de la fermă pentru copii”) + Blup
YT_TITLE = {
    "ferma": {"en": "10 Farm Animals for Kids {emo} | Names & Sounds with Blup · Ep. {ep} #shorts",
              "ro": "10 animale de la fermă pentru copii {emo} | Nume și sunete cu Blup · Ep. {ep} #shorts"},
    "livada": {"en": "10 Fruits for Kids {emo} | Learn Fruit Names with Blup · Ep. {ep} #shorts",
               "ro": "10 fructe pentru copii {emo} | Învățăm fructele cu Blup · Ep. {ep} #shorts"},
    "jungla": {"en": "10 Wild Animals for Kids {emo} | Names & Sounds with Blup · Ep. {ep} #shorts",
               "ro": "10 animale sălbatice pentru copii {emo} | Nume și sunete cu Blup · Ep. {ep} #shorts"},
    "mare": {"en": "10 Sea Animals for Kids {emo} | Learn Ocean Animals with Blup · Ep. {ep} #shorts",
             "ro": "10 animale din mare pentru copii {emo} | Învățăm animalele mării cu Blup · Ep. {ep} #shorts"},
    "legume": {"en": "10 Vegetables for Kids {emo} | Learn Vegetable Names with Blup · Ep. {ep} #shorts",
               "ro": "10 legume pentru copii {emo} | Învățăm legumele cu Blup · Ep. {ep} #shorts"},
    "vehicule": {"en": "10 Vehicles for Kids {emo} | Names & Sounds with Blup · Ep. {ep} #shorts",
                 "ro": "10 mijloace de transport pentru copii {emo} | Nume și sunete cu Blup · Ep. {ep} #shorts"},
    "pasari": {"en": "10 Birds for Kids {emo} | Learn Bird Names with Blup · Ep. {ep} #shorts",
               "ro": "10 păsări pentru copii {emo} | Învățăm păsările cu Blup · Ep. {ep} #shorts"},
}
# o întrebare la început (descrierile cu întrebare au avut de 2,6 ori mai multe aprecieri la contul studiat), apoi ce face
# copilul în clip; fără cereri de like/share (Meta le scade distribuția)
CAPTION = {
    "ferma": {"en": "😍 Which farm animal is your favorite? {emo}\nMeet 10 farm friends with Blup: say each name and make each "
                    "sound together with your little one 🐮 Can you count all 10?\nA new Blup video every day 💗",
              "ro": "😍 Care animal de la fermă îți place cel mai mult? {emo}\nCunoaște 10 prieteni de la fermă cu Blup: spuneți "
                    "împreună numele și sunetul fiecăruia 🐮 Îi numărați pe toți 10?\nUn clip nou cu Blup în fiecare zi 💗"},
    "livada": {"en": "😍 Which fruit is your favorite? {emo}\nMeet 10 yummy fruits with Blup and say each name together with "
                     "your little one 🍓 Can you count all 10?\nA new Blup video every day 💗",
               "ro": "😍 Care fruct îți place cel mai mult? {emo}\nCunoaște 10 fructe gustoase cu Blup și spuneți împreună numele "
                     "fiecăruia 🍓 Le numărați pe toate 10?\nUn clip nou cu Blup în fiecare zi 💗"},
    "jungla": {"en": "😍 Which wild animal is your favorite? {emo}\nMeet 10 wild animals with Blup: say each name and make each "
                     "sound together with your little one 🦁 Can you count all 10?\nA new Blup video every day 💗",
               "ro": "😍 Care animal sălbatic îți place cel mai mult? {emo}\nCunoaște 10 animale sălbatice cu Blup: spuneți "
                     "împreună numele și sunetul fiecăruia 🦁 Le numărați pe toate 10?\nUn clip nou cu Blup în fiecare zi 💗"},
    "mare": {"en": "😍 Which sea animal is your favorite? {emo}\nMeet 10 sea animals with Blup and say each name together with "
                   "your little one 🐙 Can you count all 10?\nA new Blup video every day 💗",
             "ro": "😍 Care animal din mare îți place cel mai mult? {emo}\nCunoaște 10 animale din mare cu Blup și spuneți "
                   "împreună numele fiecăruia 🐙 Le numărați pe toate 10?\nUn clip nou cu Blup în fiecare zi 💗"},
    "legume": {"en": "😍 Which vegetable is your favorite? {emo}\nMeet 10 yummy vegetables with Blup and say each name together "
                     "with your little one 🥕 Can you count all 10?\nA new Blup video every day 💗",
               "ro": "😍 Care legumă îți place cel mai mult? {emo}\nCunoaște 10 legume gustoase cu Blup și spuneți împreună numele "
                     "fiecăreia 🥕 Le numărați pe toate 10?\nUn clip nou cu Blup în fiecare zi 💗"},
    "vehicule": {"en": "😍 Which vehicle is your favorite? {emo}\nMeet 10 vehicles with Blup: say each name and make each sound "
                       "together with your little one 🚒 Can you count all 10?\nA new Blup video every day 💗",
                 "ro": "😍 Care mijloc de transport îți place cel mai mult? {emo}\nCunoaște 10 mijloace de transport cu Blup: "
                       "spuneți împreună numele și sunetul fiecăruia 🚒 Le numărați pe toate 10?\nUn clip nou cu Blup în fiecare zi 💗"},
    "pasari": {"en": "😍 Which bird is your favorite? {emo}\nMeet 10 pretty birds with Blup and say each name together with "
                     "your little one 🦉 Can you count all 10?\nA new Blup video every day 💗",
               "ro": "😍 Care pasăre îți place cel mai mult? {emo}\nCunoaște 10 păsări frumoase cu Blup și spuneți împreună numele "
                     "fiecăreia 🦉 Le numărați pe toate 10?\nUn clip nou cu Blup în fiecare zi 💗"},
}
HASHTAGS = {
    "ferma": {"en": ["#farmanimals", "#kidslearning", "#animalsounds", "#toddlerlearning", "#preschool", "#kidsvideos", "#blup"],
              "ro": ["#animaledelaferma", "#copii", "#sunetelanimalelor", "#invatam", "#prescolari", "#animale", "#blup"]},
    "livada": {"en": ["#fruits", "#kidslearning", "#fruitnames", "#toddlerlearning", "#preschool", "#kidsvideos", "#blup"],
               "ro": ["#fructe", "#copii", "#invatam", "#prescolari", "#desenepentrucopii", "#fructepentrucopii", "#blup"]},
    "jungla": {"en": ["#wildanimals", "#kidslearning", "#animalsounds", "#toddlerlearning", "#preschool", "#kidsvideos", "#blup"],
               "ro": ["#animalesalbatice", "#copii", "#sunetelanimalelor", "#invatam", "#prescolari", "#animale", "#blup"]},
    "mare": {"en": ["#seaanimals", "#kidslearning", "#oceananimals", "#toddlerlearning", "#preschool", "#kidsvideos", "#blup"],
             "ro": ["#animalemarine", "#copii", "#invatam", "#prescolari", "#animale", "#desenepentrucopii", "#blup"]},
    "legume": {"en": ["#vegetables", "#kidslearning", "#healthyeating", "#toddlerlearning", "#preschool", "#kidsvideos", "#blup"],
               "ro": ["#legume", "#copii", "#invatam", "#prescolari", "#desenepentrucopii", "#mancaresanatoasa", "#blup"]},
    "vehicule": {"en": ["#vehicles", "#kidslearning", "#firetruck", "#toddlerlearning", "#preschool", "#kidsvideos", "#blup"],
                 "ro": ["#mijloacedetransport", "#copii", "#masini", "#invatam", "#prescolari", "#desenepentrucopii", "#blup"]},
    "pasari": {"en": ["#birds", "#kidslearning", "#birdsforkids", "#toddlerlearning", "#preschool", "#kidsvideos", "#blup"],
               "ro": ["#pasari", "#copii", "#invatam", "#prescolari", "#animale", "#desenepentrucopii", "#blup"]},
}
TAGS = {"en": ["farm animals", "animals for kids", "animal sounds", "fruits for kids", "toddler learning", "preschool", "Blup"],
        "ro": ["animale de la fermă", "animale pentru copii", "sunetele animalelor", "fructe pentru copii", "învățăm", "Blup"]}
# desenele parăzii sunt generate cu un model AI deschis (nu Fluent Emoji): o spunem deschis, ca la conturile din nișă
CREDITS = {
    "ro": "Ilustrații: personaje 3D făcute cu un model AI deschis (DreamShaper XL). Muzică: Kevin MacLeod (incompetech.com), licență CC BY 4.0.",
    "en": "Illustrations: 3D characters made with an open AI model (DreamShaper XL). Music: Kevin MacLeod (incompetech.com), licensed under CC BY 4.0.",
}
EMOJI = {"sheep": "🐑", "goat": "🐐", "orange": "🍊", "hippopotamus": "🦛", "chicken": "🐔", "fish": "🐟", "starfish": "⭐",
         "seahorse": "🌊", "jellyfish": "🪼", "potato": "🥔", "cucumber": "🥒", "pepper": "🫑", "pumpkin": "🎃", "peas": "🟢",
         "eggplant": "🟣", "eagle": "🦅", "swan": "🦢", "peacock": "🦚", "toucan": "🐦", "hummingbird": "🌸", "ostrich": "🪶"}  # vânăta: nu 🍆 (are alt sens pe rețele)


def _tracks(lang: str) -> dict:
    v = PUB / "kids" / "v" / lang
    tracks = json.loads((v / "tracks.json").read_text())
    par = v / "parade.json"
    return {**tracks, **(json.loads(par.read_text()) if par.exists() else {})}


def _bank() -> dict:
    return {o["slug"]: o for o in json.loads((PUB / "kids" / "obj" / "bank.json").read_text())}


def _name(slug: str, lang: str, bank: dict) -> str:
    if slug in NEW:
        return NEW[slug][lang][0]
    o = bank[slug]
    return o["en"] if lang == "en" else o.get("ro_show", o["ro"])


def emoji(slug: str, bank: dict) -> str:
    if slug in EMOJI:
        return EMOJI[slug]
    return kids_match.emoji(bank[slug]) if slug in bank else "⭐"


# Categoriile ale căror personaje (și fundal) sunt desenate de noi în cod, în stilul lui Blup
# (remotion/src/kids/friends): nu mai folosesc imaginile generate. Culoarea e cea a abțibildului de sus.
VEC = {"ferma"}
# Întrebarea de dinainte de nume („Cine vine?” la animale, „Ce e asta?” la lucruri): copilul ghicește, apoi Blup spune
# „E o vacă!”. Cheile vocilor: p_q_who / p_q_what (studio/kids_parade_voice.py, FIXED).
ASK = {"ferma": "who", "jungla": "who", "mare": "who", "pasari": "who", "livada": "what", "legume": "what", "vehicule": "what"}
VEC_COLOR = {"cow": "#FFC3D1", "pig": "#FFB6C9", "sheep": "#F4DDC2", "horse": "#D99A5B", "chicken": "#E8A060",
             "duck": "#FFB25E", "goat": "#D9C3A5", "dog": "#EFB66B", "cat": "#F6A24C", "rabbit": "#FFC3D5"}


def missing(cat: str, langs=("en", "ro")) -> list[str]:
    """Ce lipsește ca să poată ieși un episod din categorie (desene, voci). Gol = gata."""
    art = json.loads(ART.read_text()) if ART.exists() else {}
    out = []
    if cat not in VEC:
        out = [f"desen {cat}/{a}" for a, _ in CATS[cat]["items"] if f"{cat}/{a}" not in art]
        if f"bg/{cat}" not in art:
            out.append(f"fundal {cat}")
    for lang in langs:
        tr = _tracks(lang)
        need = [f"p_intro_{cat}", "p_fav", "p_bye", f"p_q_{ASK.get(cat, 'what')}"] + [f"n_{s}" for _, s in CATS[cat]["items"]]
        out += [f"voce {lang} {k}" for k in need if k not in tr or not (PUB / tr[k]["audio"]).exists()]
    return out


def ready() -> list[str]:
    return [c for c in CATS if c in MUSIC and not missing(c)]


# Pe pauză din 18 dec. 2026: desenele AI (DreamShaper) arată a „AI slop” (fiecare personaj în alt stil, plastic lucios,
# fundaluri încărcate, imagini fixe care doar alunecă). Postarea automată nu mai alege parada până nu e refăcută într-un
# stil desenat și animat de noi; o rulare manuală cu FORMAT=parada o poate face în continuare, pentru probe.
PAUSED = True

REPEAT_DAYS = 7  # aceeași categorie (aceiași 10 prieteni) cel mult o dată pe săptămână: altfel clipurile seamănă prea mult


def _mine(e: dict, langs) -> bool:
    """Episodul contează pentru limbile cerute? Conturile EN și RO au public diferit, deci o categorie folosită pe RO
    rămâne nouă pentru EN. Episoadele vechi, fără limbă, contează pentru toate."""
    return e.get("series") == SERIES and (not langs or not e.get("langs") or bool(set(langs) & set(e["langs"])))


def available(hist: dict, now: dt.datetime | None = None, langs=None) -> list[str]:
    """Categoriile gata care n-au mai fost folosite (pe limbile date) în ultimele REPEAT_DAYS zile."""
    now = now or dt.datetime.now(dt.timezone.utc)
    last: dict[str, dt.datetime] = {}
    for e in hist.get("episodes", []):
        if _mine(e, langs) and e.get("cat") and e.get("time"):
            t = dt.datetime.fromisoformat(e["time"])
            last[e["cat"]] = max(last.get(e["cat"], t), t)
    return [c for c in ready() if c not in last or (now - last[c]).total_seconds() >= REPEAT_DAYS * 86400]


def pick(hist: dict, langs=None) -> str:
    """Categoria gata cea mai demult folosită (sau nefolosită încă) pe limbile date, ca episoadele să nu semene."""
    cats = available(hist, langs=langs) or ready()
    if not cats:
        raise RuntimeError("nicio categorie gata pentru paradă: " + "; ".join(missing("ferma")[:6]))
    last = {e.get("cat"): i for i, e in enumerate(hist.get("episodes", [])) if _mine(e, langs)}
    return min(cats, key=lambda c: (last.get(c, -1), list(CATS).index(c)))


def order(cat: str, rng: random.Random) -> list[tuple[str, str]]:
    """Ordinea prietenilor: primul e unul pe care îl recunoaște orice copil (cârligul), restul amestecați."""
    items = list(CATS[cat]["items"])
    first = rng.choice([it for it in items if it[0] in FIRST.get(cat, [])] or items[:1])
    rest = [it for it in items if it != first]
    rng.shuffle(rest)
    return [first] + rest


# fără sunet în paradă: zebra nu necheză ca un cal (sunetul din banca de obiecte e de cal)
SILENT = {"zebra"}


def props(lang: str, cat: str, items: list[tuple[str, str]]) -> dict:
    tr = _tracks(lang)
    art = json.loads(ART.read_text())
    bank = _bank()
    music = MUSIC[cat]
    beats = json.loads((PUB / "kids" / "music" / "beats.json").read_text())[music]
    out = []
    for a, s in items:
        snd = None if s in SILENT else tr.get(f"s_{s}")
        it = {"name": _name(s, lang, bank).upper(), "nameLine": tr[f"n_{s}"], "sound": snd,
              "soundText": snd["text"].upper() if snd else None}
        if cat in VEC:
            it.update({"img": "", "aspect": 1, "vec": f"{cat}/{a}", "color": VEC_COLOR.get(a, "#FFD93B")})
        else:
            im = art[f"{cat}/{a}"]
            it.update({"img": im["img"], "aspect": round(im["w"] / im["h"], 4), "color": im.get("color", "#FFD93B")})
        out.append(it)
    host = art.get("blup/blup")
    return {"lang": lang, "bg": art[f"bg/{cat}"]["img"] if f"bg/{cat}" in art else "",
            **({"scene": cat} if cat in VEC else {}),
            "host": {"img": host["img"], "aspect": round(host["w"] / host["h"], 4)} if host else {"img": "", "aspect": 1},
            "title": TITLE[cat][lang], "count": str(len(out)), "items": out,
            "music": {"src": f"kids/music/{music}", "period": beats["period"], "offset": beats["offset"]},
            "lines": {"intro": tr[f"p_intro_{cat}"], "fav": tr["p_fav"], "bye": tr["p_bye"],
                      "ask": tr.get(f"p_q_{ASK.get(cat, 'what')}")}}


def timeline(p: dict) -> dict:
    """Momentele paradei, exact ca paradePlan din ParadeShow.tsx (pentru verificări și cadre de test)."""
    fps, walk, gn, gs, hold, exit_, over, think_ = 30, 26, 3, 5, 10, 18, 6, 42
    ask_d, pause = 6, 30
    sec = lambda t: round(t["duration"] * fps)  # noqa: E731
    intro_at = 4
    scatter = intro_at + sec(p["lines"]["intro"]) + 5
    t, rs = scatter + 10, []
    ask = p["lines"].get("ask")
    for it in p["items"]:
        e0 = t
        arr = e0 + walk
        q_at = e0 + ask_d if ask else -1
        q_end = q_at + sec(ask) if ask else -1
        n_at = max(arr + 12, q_end + pause) if ask else arr + gn
        n_end = n_at + sec(it["nameLine"])
        s_at = n_end + gs if it.get("sound") else -1
        s_end = s_at + sec(it["sound"]) if it.get("sound") else n_end + 12
        x0 = s_end + hold
        rs.append({"e0": e0, "arr": arr, "qAt": q_at, "qEnd": q_end, "nAt": n_at, "nEnd": n_end, "sAt": s_at, "sEnd": s_end, "x0": x0, "x1": x0 + exit_})
        t = x0 - over
    o0 = rs[-1]["x1"] - 2 if rs else t
    fav_at = o0 + 24
    think = fav_at + sec(p["lines"]["fav"])
    bye_at = think + think_
    return {"introAt": intro_at, "scatter": scatter, "rounds": rs, "o0": o0, "favAt": fav_at, "think": think, "byeAt": bye_at,
            "total": bye_at + sec(p["lines"]["bye"]) + 30}


# „Data viitoare”: ce categorie urmează pe același cont (dă un motiv de urmărire, ca la seriile din studiu)
NEXT = {"ferma": {"en": "farm animals", "ro": "animalele de la fermă"}, "livada": {"en": "fruits", "ro": "fructele"},
        "jungla": {"en": "wild animals", "ro": "animalele sălbatice"}, "mare": {"en": "sea animals", "ro": "animalele din mare"},
        "legume": {"en": "vegetables", "ro": "legumele"}, "vehicule": {"en": "vehicles", "ro": "mijloacele de transport"},
        "pasari": {"en": "birds", "ro": "păsările"}}


def next_line(lang: str, nxt: str | None, bank: dict) -> str:
    if not nxt or nxt not in NEXT:
        return ""
    emo = "".join(emoji(s, bank) for s in [slug for a, slug in CATS[nxt]["items"] if a in FIRST.get(nxt, [])][:3])
    return {"en": "🔜 Next time with Blup: ", "ro": "🔜 Data viitoare cu Blup: "}[lang] + f"{NEXT[nxt][lang]} {emo}"


def upcoming(hist: dict, cat: str, langs) -> str | None:
    """Categoria care ar urma pe aceleași limbi după episodul ăsta (None dacă e una singură)."""
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    after = {"episodes": hist.get("episodes", []) + [{"series": SERIES, "cat": cat, "langs": list(langs), "time": now}]}
    try:
        nxt = pick(after, langs)
    except RuntimeError:
        return None
    return nxt if nxt != cat else None


def texts(lang: str, cat: str, slugs: list[str], ep: int, nxt: str | None = None) -> dict:
    bank = _bank()
    emo = "".join(emoji(s, bank) for s in slugs[:3])
    names = [_name(s, lang, bank) for s in slugs]
    inside = {"en": "In this video: ", "ro": "În clip: "}[lang] + " · ".join(f"{n} {emoji(s, bank)}" for n, s in zip(names, slugs))
    if nxt:
        inside += "\n" + next_line(lang, nxt, bank)
    music = MUSIC[cat]
    credit = CREDITS[lang].replace(
        "Kevin MacLeod", f"„{kids_match.TRACK_TITLE[music]}” Kevin MacLeod" if lang == "ro" else f"\"{kids_match.TRACK_TITLE[music]}\" Kevin MacLeod")
    body = f"{CAPTION[cat][lang].format(emo=emo)}\n{inside}"
    tags = HASHTAGS[cat][lang]
    return {"title": YT_TITLE[cat][lang].format(emo=emo, ep=ep), "body": body, "hashtags": tags, "credit": credit,
            "caption": f"{body}\n\n{' '.join(tags)}\n\n{credit}"}


def make(langs=("en", "ro"), cat: str | None = None, seed: int | None = None) -> list[dict]:
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"used": [], "episodes": []}
    seed = seed if seed is not None else int(dt.datetime.now().timestamp())
    cat = cat or pick(hist, langs)
    items = order(cat, random.Random(seed))
    slugs = [s for _, s in items]
    ep = f"parada-{cat}-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    job = PUB / "render" / ep
    res = []
    for lang in langs:
        num = kids_match.episode_number(lang, "parada", SERIES)
        p = props(lang, cat, items)
        out = OUT / f"{ep}-{lang}.mp4"
        kids_match.render(p, out, job, comp="ParadeShow")
        nxt = upcoming(hist, cat, (lang,))
        meta = {"file": str(out), "lang": lang, "episode": ep, **texts(lang, cat, slugs, num, nxt), "objects": slugs, "cat": cat,
                "music": MUSIC[cat], "choices": {"format": "parada"}, "number": num}
        out.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        res.append(meta)
    hist["episodes"].append({"id": ep, "seed": seed, "format": "parada", "series": SERIES, "cat": cat, "langs": list(langs),
                             "objects": slugs,
                             "choices": {"format": "parada"}, "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    import sys
    langs = tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro")
    for m in make(langs, sys.argv[2] if len(sys.argv) > 2 else None):
        print(m["lang"], m["file"], m["title"])
