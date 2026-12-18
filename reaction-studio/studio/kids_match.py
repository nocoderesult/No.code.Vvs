"""„Alege umbra” cu Blup (v4): episod unic în EN și RO, după formatul cu cel mai mare outlier din cercetare
(„Alege Silueta”, 124 mil. de vizualizări). Fiecare rundă: obiectul colorat, trei umbre (una bună, două momeli alese
după cât de mult seamănă conturul), Blup încearcă o umbră greșită (uneori două), apoi o pune pe cea bună.

  python -m studio.kids_match            # EN + RO
  python -m studio.kids_match en         # doar EN
"""
from __future__ import annotations

import datetime as dt
import json
import random
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
REMOTION = ROOT / "remotion"
PUB = REMOTION / "public"
STATE = ROOT / "state" / "kids_history.json"
POSTS = ROOT / "state" / "kids_posts.json"
OUT = ROOT / "data" / "kids" / "renders"

# fundaluri pastel din style pack (fără roz: Blup e roz)
BG = ["#89AADC", "#82C7C5", "#F5CE46", "#AFDD7E", "#B9A4F0", "#7FCBF0"]
# câte greșeli face Blup în fiecare rundă: prima rundă învață jocul, apoi variază, ultima e „cea mai grea”
TRIES = [1, 0, 2, 1, 1]
TRIES_PATTERNS = {"clasic": TRIES, "mai_multe": [1, 1, 2, 1, 2], "mai_putine": [1, 0, 1, 0, 1]}
MUSIC = ["happy-bee.mp3", "pixel-peeker-polka---faster.mp3", "monkeys-spinning-monkeys.mp3", "merry-go.mp3", "fluffing-a-duck.mp3"]
TEXT = {"ro": {"title": "GĂSEȘTE UMBRA!", "outro": "BRAVO!"}, "en": {"title": "FIND THE SHADOW!", "outro": "GREAT JOB!"}}
# descrierile (prima frază e cârligul); învățarea alege varianta care aduce mai mult
CAPTION = {
    "ro": {"c0": "Care e umbra potrivită? 🔍 Ajută-l pe Blup să găsească umbrele! Câte ai găsit înaintea lui? 👇",
           "c1": "Blup tot alege umbra greșită 😅 Îl ajuți? Spune răspunsul înaintea lui! 🔍",
           "c2": "E timpul pentru jocul umbrelor! 🌟 Ghicește fiecare umbră cu Blup și învață cuvinte noi."},
    "en": {"c0": "Which shadow is the right one? 🔍 Help Blup find the shadows! Did you spot them before Blup? 👇",
           "c1": "Blup keeps picking the wrong shadow 😅 Can you help him? Shout the answer before he does! 🔍",
           "c2": "Shadow game time! 🌟 Guess each shadow with Blup and learn new words along the way."},
}
# hashtag-urile, de la cel mai important; fiecare platformă păstrează doar câte îi permit regulile (rules/platforms.json)
HASHTAGS = {
    "ro": ["#alegeumbra", "#copii", "#jocuripentrucopii", "#desenepentrucopii", "#invatam", "#prescolari", "#blup"],
    "en": ["#findtheshadow", "#kidsgames", "#learningforkids", "#toddlerlearning", "#preschool", "#kidsvideos", "#blup"],
}
# titluri YouTube: {emo} = emoji-urile primelor obiecte, {names} = numele lor
YT_TITLE = {
    "ro": {"t0": ("Alege umbra potrivită!", "și altele", "| Joc pentru copii #shorts"),
           "t1": ("Găsești umbra corectă?", "", "| Joc educativ pentru copii #shorts"),
           "t2": ("A cui e umbra?", "și altele", "| Jocul umbrelor pentru cei mici #shorts")},
    "en": {"t0": ("Find the Right Shadow!", "& more", "| Kids Game #shorts"),
           "t1": ("Can You Match the Shadow?", "", "| Fun Learning for Kids #shorts"),
           "t2": ("Which Shadow Is It?", "& more", "| Shadow Game for Toddlers #shorts")},
}
CREDITS = {
    "ro": "Ilustrații: Microsoft Fluent Emoji (MIT). Muzică: Kevin MacLeod (incompetech.com), licență CC BY 4.0.",
    "en": "Illustrations: Microsoft Fluent Emoji (MIT). Music: Kevin MacLeod (incompetech.com), licensed under CC BY 4.0.",
}
TRACK_TITLE = {"happy-bee.mp3": "Happy Bee", "pixel-peeker-polka---faster.mp3": "Pixel Peeker Polka - faster",
               "monkeys-spinning-monkeys.mp3": "Monkeys Spinning Monkeys", "merry-go.mp3": "Merry Go",
               "fluffing-a-duck.mp3": "Fluffing a Duck", "carefree.mp3": "Carefree"}
EMOJI = {"vehicule": "🚒", "animale": "🦁", "mâncare": "🍌", "jucării": "🧸", "muzică": "🎸", "obiecte": "🎁", "natură": "🌈", "sărbători": "🎄"}


def episode_number(lang: str, fmt: str, series: str | None = None) -> int:
    """Numărul episodului din serie pe care îl vede publicul: câte episoade din format (și serie) au fost publicate deja
    pe canalul cu cele mai multe (din aceeași limbă), plus unu. Episoadele randate dar nepublicate nu se numără."""
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"episodes": []}
    ids = {e["id"] for e in hist.get("episodes", []) if e.get("format") == fmt and (series is None or e.get("series") == series)}
    posts = json.loads(POSTS.read_text()) if POSTS.exists() else []
    per: dict[str, set] = {}
    for p in posts:
        if p.get("ok") and p.get("lang") == lang and p.get("episode") in ids:
            per.setdefault(p.get("platform", "?"), set()).add(p["episode"])
    return max((len(v) for v in per.values()), default=0) + 1


@lru_cache(maxsize=None)
def mask(slug: str) -> np.ndarray:
    im = Image.open(PUB / "kids" / "obj512" / f"{slug}.png").convert("RGBA").resize((96, 96), Image.LANCZOS)
    return np.array(im)[:, :, 3] > 100


def iou(a: str, b: str) -> float:
    A, B = mask(a), mask(b)
    return float((A & B).sum() / max(1, (A | B).sum()))


def hue(c: str) -> float:
    import colorsys
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hsv(r, g, b)[0] * 360


def bg_for(color: str, prev: str | None) -> str:
    h = hue(color)
    dist = lambda x: min(abs(hue(x) - h), 360 - abs(hue(x) - h))  # noqa: E731
    opts = sorted((c for c in BG if c != prev), key=dist, reverse=True)
    return opts[0]


WILD = ["mâncare", "jucării", "obiecte", "natură", "muzică"]


def pick(bank: list[dict], used: list[str], rng: random.Random, n: int = 5, wild: str | None = None) -> list[dict]:
    recent = set(used[-80:])
    fresh = [o for o in bank if o["slug"] not in recent and (PUB / "kids" / "obj512" / f"{o['slug']}.png").exists()] or bank
    by: dict[str, list[dict]] = {}
    for o in fresh:
        by.setdefault(o["cat"], []).append(o)
    # vehiculele și animalele au cel mai mare „lift” → 2 + 2, plus runda-surpriză (categoria aleasă de învățare)
    w = wild or rng.choice(["mâncare", "mâncare", "jucării", "obiecte", "natură", "muzică"])
    w2 = rng.choice([c for c in WILD if c != w])
    plan = {4: ["vehicule", "animale", w, "vehicule"], 5: ["vehicule", "animale", w, "vehicule", "animale"],
            6: ["vehicule", "animale", w, "vehicule", "animale", w2]}.get(n, ["vehicule", "animale", w, "vehicule", "animale"])
    out: list[dict] = []
    for c in plan:
        pool = [o for o in by.get(c, []) if o not in out] or [o for o in fresh if o not in out]
        # două obiecte din aceeași categorie trebuie să arate clar diferit (nu „mașină de poliție” + „mașină”)
        varied = [o for o in pool if all(iou(o["slug"], x["slug"]) < 0.55 for x in out)]
        out.append(rng.choice(varied or pool))
    return out


def decoys(target: dict, bank: list[dict], avoid: set[str], rng: random.Random, hard: bool) -> list[str]:
    """Două momeli: conturul clar diferit de țintă (copilul trebuie să poată alege), dar nu absurd de diferit.
    Ultima rundă folosește contururi mai apropiate."""
    lo, hi = (0.42, 0.68) if hard else (0.18, 0.5)
    cands = [o for o in bank if o["slug"] not in avoid and o["slug"] != target["slug"] and (PUB / "kids" / "obj512" / f"{o['slug']}.png").exists()]
    scored = [(iou(target["slug"], o["slug"]), o) for o in cands]
    same = [o for s, o in scored if lo <= s <= hi and o["cat"] == target["cat"]]
    other = [o for s, o in scored if lo <= s <= hi and o["cat"] != target["cat"]]
    rng.shuffle(same)
    rng.shuffle(other)
    chosen: list[dict] = []
    for o in same + other:
        if all(iou(o["slug"], c["slug"]) < 0.72 for c in chosen):
            chosen.append(o)
        if len(chosen) == 2:
            break
    if len(chosen) < 2:  # rezervă: cele mai diferite
        rest = sorted(scored, key=lambda x: x[0])
        chosen += [o for _, o in rest if o not in chosen][: 2 - len(chosen)]
    return [c["slug"] for c in chosen]


def lines(lang: str) -> dict:
    return json.loads((PUB / "kids" / "v" / lang / "match.json").read_text())


def props(objs: list[dict], bank: list[dict], lang: str, seed: int, music: str | None = None, tries: list[int] | None = None) -> dict:
    tr = json.loads((PUB / "kids" / "v" / lang / "tracks.json").read_text())
    ln = lines(lang)
    rng = random.Random(seed)
    avoid = {o["slug"] for o in objs}
    music = music or MUSIC[seed % len(MUSIC)]
    tries = tries or TRIES
    beats = json.loads((PUB / "kids" / "music" / "beats.json").read_text())[music]
    items, prev = [], None
    for i, o in enumerate(objs):
        r = random.Random(seed * 31 + i)  # aceleași momeli și poziții în EN și RO
        d = decoys(o, bank, avoid, r, hard=i == len(objs) - 1)
        avoid |= set(d)
        slot = r.randrange(3)
        wrong = [k for k in range(3) if k != slot]
        # prima greșeală: umbra care seamănă cel mai mult (greșeala „de înțeles”)
        wrong.sort(key=lambda k: -iou(o["slug"], d[[x for x in range(3) if x != slot].index(k)]))
        n_try = tries[i % len(tries)]
        bg = bg_for(o.get("color", "#FFD93B"), prev)
        prev = bg
        items.append({
            "img": f"kids/obj512/{o['slug']}.png", "word": o.get("ro_show", o["ro"]) if lang == "ro" else o["en"],
            "name": tr[f"n_{o['slug']}"], "sound": tr.get(f"s_{o['slug']}"), "color": o.get("color", "#FFD93B"), "bg": bg,
            "decoys": [f"kids/obj512/{x}.png" for x in d], "slot": slot, "tries": wrong[:n_try],
        })
    _ = rng
    return {"lang": lang, "items": items, "music": {"src": f"kids/music/{music}", "period": beats["period"], "offset": beats["offset"]},
            "lines": {"hook": ln["hook"], "last": ln["last"], "outro": ln["outro"], "go": [ln["go0"], ln["go1"], ln["go2"]],
                      "nope": [ln["nope0"], ln["nope1"], ln["nope2"]]},
            "text": TEXT[lang]}


def render(p: dict, out: Path, job: Path, comp: str = "MatchShow"):
    job, out = job.resolve(), out.resolve()
    job.mkdir(parents=True, exist_ok=True)
    pf = job / f"props-{p['lang']}.json"
    pf.write_text(json.dumps(p, ensure_ascii=False))
    raw = job / f"raw-{p['lang']}.mp4"
    r = subprocess.run(["npx", "remotion", "render", "src/index.ts", comp, str(raw), f"--props={pf}", "--log=error", "--crf=16"],
                       cwd=REMOTION, capture_output=True, text=True, timeout=3600)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-1500:] or r.stdout[-1500:])
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "44100",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    raw.unlink(missing_ok=True)


EMOJI_NAME = {"motorcycle": "RACING MOTORCYCLE", "kick-scooter": "SCOOTER", "locomotive": "STEAM LOCOMOTIVE", "lion": "LION FACE",
              "unicorn": "UNICORN FACE", "bear": "BEAR FACE", "panda": "PANDA FACE", "giraffe": "GIRAFFE FACE", "zebra": "ZEBRA FACE",
              "camel": "DROMEDARY CAMEL", "frog": "FROG FACE", "fox": "FOX FACE", "ear-of-corn": "EAR OF MAIZE", "pizza": "SLICE OF PIZZA",
              "basketball": "BASKETBALL AND HOOP", "drum": "DRUM WITH DRUMSTICKS", "wrapped-gift": "WRAPPED PRESENT", "robot": "ROBOT FACE",
              "alien": "EXTRATERRESTRIAL ALIEN", "light-bulb": "ELECTRIC LIGHT BULB", "scissors": "BLACK SCISSORS", "house": "HOUSE BUILDING",
              "castle": "EUROPEAN CASTLE", "sun": "BLACK SUN WITH RAYS", "umbrella": "UMBRELLA WITH RAIN DROPS"}


def emoji(o: dict) -> str:
    """Emoji-ul Unicode al obiectului (ilustrațiile sunt Fluent Emoji, deci numele lor sunt numele Unicode)."""
    import unicodedata
    try:
        c = unicodedata.lookup(EMOJI_NAME.get(o["slug"], o["slug"].replace("-", " ").upper()))
    except KeyError:
        return EMOJI.get(o["cat"], "⭐")
    return c + "\ufe0f" if ord(c) < 0x1F000 or c in "🏎🏍" else c


def texts(objs: list[dict], lang: str, music: str, title: str = "t0", caption: str = "c0") -> dict:
    """Titlu YouTube cu obiectele episodului (căutări ca „taxi pentru copii”), descrierea cu lista lor, hashtag-urile
    și creditele. Hashtag-urile rămân separate: fiecare platformă păstrează câte permit regulile ei."""
    names = [o["en"] if lang == "en" else o.get("ro_show", o["ro"]) for o in objs]
    emo = "".join(emoji(o) for o in objs[:3])
    head, more, tail = YT_TITLE[lang].get(title, YT_TITLE[lang]["t0"])
    t_out = f"{head} {emo} {tail}"
    for k in (3, 2, 1):
        ns = [n.title() if lang == "en" else n for n in names[:k]]
        if lang == "ro":
            ns[0] = ns[0][0].upper() + ns[0][1:]
        t = f"{head} {emo} {', '.join(ns)}{' ' + more if more else ''} {tail}"
        if len(t) <= 95:
            t_out = t
            break
    inside = {"en": "In this episode: ", "ro": "În episod: "}[lang] + " · ".join(f"{n} {emoji(o)}" for n, o in zip(names, objs))
    credit = CREDITS[lang].replace("Kevin MacLeod", f"„{TRACK_TITLE[music]}” Kevin MacLeod" if lang == "ro" else f"\"{TRACK_TITLE[music]}\" Kevin MacLeod")
    body = f"{CAPTION[lang].get(caption, CAPTION[lang]['c0'])}\n{inside}"
    tags = HASHTAGS[lang]
    return {"title": t_out, "body": body, "hashtags": tags, "credit": credit,
            "caption": f"{body}\n\n{' '.join(tags)}\n\n{credit}"}


def make(langs=("en", "ro"), seed: int | None = None, choices: dict | None = None) -> list[dict]:
    """choices (de la kids_learn): wild, music, rounds, fails, title, caption. Lipsă → valorile clasice."""
    bank = json.loads((PUB / "kids" / "obj" / "bank.json").read_text())
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"used": [], "episodes": []}
    seed = seed if seed is not None else int(dt.datetime.now().timestamp())
    rng = random.Random(seed)
    ch = {"wild": None, "music": MUSIC[seed % len(MUSIC)], "rounds": 5, "fails": "clasic", "title": "t0", "caption": "c0", **(choices or {})}
    objs = pick(bank, hist["used"], rng, n=int(ch["rounds"]), wild=ch["wild"])
    ep = f"umbre-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    job = PUB / "render" / ep
    res = []
    for lang in langs:
        p = props(objs, bank, lang, seed, music=ch["music"], tries=TRIES_PATTERNS.get(ch["fails"], TRIES))
        out = OUT / f"{ep}-{lang}.mp4"
        render(p, out, job)
        music = Path(p["music"]["src"]).name
        meta = {"file": str(out), "lang": lang, "episode": ep, **texts(objs, lang, music, ch["title"], ch["caption"]),
                "objects": [o["slug"] for o in objs], "music": music, "choices": ch}
        out.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        res.append(meta)
    hist["used"] += [o["slug"] for o in objs]
    hist["episodes"].append({"id": ep, "seed": seed, "format": "match", "objects": [o["slug"] for o in objs], "choices": ch,
                             "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    import sys
    langs = tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro")
    for m in make(langs):
        print(m["lang"], m["file"], m["objects"], m["music"])
