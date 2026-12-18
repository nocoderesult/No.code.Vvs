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

from . import kids_match, kids_texts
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
# textele postării (titlul YouTube, descrierile pe platforme, hashtag-urile, etichetele): studio/kids_texts.py;
# descrierile nu mai au rând despre desene (cerut pe 18 dec.), doar creditul muzicii, pe care îl cere licența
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
    return kids_texts.face(slug, kids_match.emoji(bank[slug]) if slug in bank else "⭐")


# Categoriile ale căror personaje (și fundal) sunt desenate de noi în cod, în stilul lui Blup
# (remotion/src/kids/friends): nu mai folosesc imaginile generate. Culoarea e cea a abțibildului de sus.
# În ordinea în care le-am desenat: la egalitate (nefolosite încă), cele desenate mai devreme se postează primele.
VEC = ("ferma", "jungla", "pasari", "mare", "livada", "legume")
# Întrebarea de dinainte de nume („Cine vine?” la animale, „Ce e asta?” la lucruri): copilul ghicește, apoi Blup spune
# „E o vacă!”. Cheile vocilor: p_q_who / p_q_what (studio/kids_parade_voice.py, FIXED).
ASK = {"ferma": "who", "jungla": "who", "mare": "who", "pasari": "who", "livada": "what", "legume": "what", "vehicule": "what"}
VEC_COLOR = {"cow": "#FFC3D1", "pig": "#FFB6C9", "sheep": "#F4DDC2", "horse": "#D99A5B", "chicken": "#E8A060",
             "duck": "#FFB25E", "goat": "#D9C3A5", "dog": "#EFB66B", "cat": "#F6A24C", "rabbit": "#FFC3D5",
             "lion": "#FFD27A", "elephant": "#BFD0EA", "giraffe": "#FFD873", "zebra": "#E4E0EC", "monkey": "#D9A57A",
             "tiger": "#FFAE6B", "bear": "#C99A70", "hippo": "#CDBDEB", "panda": "#E6E1DC", "crocodile": "#9ED78A",
             "owl": "#DDB78E", "parrot": "#A6E08A", "penguin": "#BAC6DC", "flamingo": "#FFBDD2", "rooster": "#FFAE80",
             "eagle": "#D8B894", "swan": "#E6E9F4", "peacock": "#94CBF4", "toucan": "#FFD873", "ostrich": "#F6C8B8",
             "fish": "#FFE27A", "dolphin": "#B8DDF6", "octopus": "#E2C4F4", "crab": "#FFB898", "turtle": "#BFE6A0",
             "whale": "#A8CCF4", "starfish": "#FFCB94", "seahorse": "#FFE08C", "jellyfish": "#FFCDE6", "shark": "#C6D6E6",
             "apple": "#FFB3B8", "banana": "#FFF0A0", "orange": "#FFCB8A", "strawberry": "#FFB8C4", "grapes": "#D9C2F4",
             "watermelon": "#BFE6A8", "pineapple": "#FFE08C", "pear": "#DDEC9C", "cherries": "#FFB0BC", "lemon": "#FFF09A",
             "carrot": "#FFC48A", "tomato": "#FFB0A6", "broccoli": "#BFE6A0", "corn": "#FFEA94", "potato": "#EAD0A8",
             "cucumber": "#B6E2A4", "pepper": "#FFE08C", "eggplant": "#D6BCF0", "pumpkin": "#FFC88E", "peas": "#C8ECA4"}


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


# 18 dec. 2026: desenele AI (DreamShaper) arătau a „AI slop” (fiecare personaj în alt stil, plastic lucios, fundaluri
# încărcate, imagini fixe care doar alunecă), așa că parada a stat pe pauză până la personajele desenate de noi (VEC).
# Acum postarea automată folosește DOAR categoriile desenate de noi (postable); cele cu desene AI rămân pentru probe
# manuale (FORMAT=parada pe o categorie anume) și se mută în VEC pe rând, pe măsură ce le desenăm.
# PAUSED = True oprește de tot parada în postarea automată (de urgență).
PAUSED = False


def postable() -> list[str]:
    """Categoriile pe care le poate alege postarea automată: gata și desenate de noi."""
    return [c for c in ready() if c in VEC]


REPEAT_DAYS = 7  # aceeași categorie (aceiași 10 prieteni) cel mult o dată pe săptămână: altfel clipurile seamănă prea mult


def _mine(e: dict, langs) -> bool:
    """Episodul contează pentru limbile cerute? Conturile EN și RO au public diferit, deci o categorie folosită pe RO
    rămâne nouă pentru EN. Episoadele vechi, fără limbă, contează pentru toate."""
    return e.get("series") == SERIES and (not langs or not e.get("langs") or bool(set(langs) & set(e["langs"])))


def available(hist: dict, now: dt.datetime | None = None, langs=None) -> list[str]:
    """Categoriile desenate de noi, gata, care n-au mai fost folosite (pe limbile date) în ultimele REPEAT_DAYS zile."""
    now = now or dt.datetime.now(dt.timezone.utc)
    last: dict[str, dt.datetime] = {}
    for e in hist.get("episodes", []):
        if _mine(e, langs) and e.get("cat") and e.get("time"):
            t = dt.datetime.fromisoformat(e["time"])
            last[e["cat"]] = max(last.get(e["cat"], t), t)
    return [c for c in postable() if c not in last or (now - last[c]).total_seconds() >= REPEAT_DAYS * 86400]


def pick(hist: dict, langs=None) -> str:
    """Categoria desenată de noi cea mai demult folosită (sau nefolosită încă) pe limbile date, ca episoadele să nu
    semene."""
    cats = available(hist, langs=langs) or postable()
    if not cats:
        raise RuntimeError("nicio categorie desenată și gata pentru paradă: " + "; ".join(missing("ferma")[:6]))
    last = {e.get("cat"): i for i, e in enumerate(hist.get("episodes", [])) if _mine(e, langs)}
    return min(cats, key=lambda c: (last.get(c, -1), VEC.index(c)))


def fresh(hist: dict, langs=None) -> list[str]:
    """Categoriile desenate de noi care n-au apărut încă pe una dintre limbile date: prietenii noi vin primii."""
    out: list[str] = []
    for lang in langs or ("en", "ro"):
        used = {e.get("cat") for e in hist.get("episodes", []) if _mine(e, (lang,))}
        out += [c for c in postable() if c not in used and c not in out]
    return out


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


def next_line(lang: str, nxt: str | None) -> str:
    """„Data viitoare: fructele.” (fără emoji)."""
    if not nxt or nxt not in NEXT:
        return ""
    return kids_texts.next_time(lang, NEXT[nxt][lang])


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
    """Titlul, descrierile pe platforme, hashtag-urile și etichetele (studio/kids_texts.py), cu prietenii în ordinea
    din clip și sunetul fiecăruia (doar unde îl face în clip)."""
    bank = _bank()
    tr = _tracks(lang)
    rows = [(emoji(s, bank), _name(s, lang, bank), None if s in SILENT else tr.get(f"s_{s}", {}).get("text")) for s in slugs]
    return kids_texts.parade(lang, cat, ASK.get(cat, "what"), rows, ep, next_line(lang, nxt),
                             kids_match.TRACK_TITLE[MUSIC[cat]])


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
