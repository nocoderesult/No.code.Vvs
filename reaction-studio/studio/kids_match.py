"""„Alege umbra” cu Blup (v4): episod unic în EN și RO, după formatul cu cel mai mare outlier din cercetare
(„Alege Silueta”, 124 mil. de vizualizări). Fiecare rundă: obiectul colorat, trei umbre (una bună, două momeli alese
după cât de mult seamănă conturul), Blup încearcă o umbră greșită (uneori două), apoi o pune pe cea bună.
v5: obiectele sunt prietenii desenați de noi (remotion/src/kids/friends, ca în paradă), nu ilustrațiile gata făcute
(Microsoft Fluent): umbrele sunt siluetele lor exacte (studio/kids_friends_fit.py), iar prietenul găsit își face
sunetul cu gura în cartonaș.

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

from . import kids_texts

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
# cârligul (învățarea alege): h0 = clasic; h1 = o țintă clară, „găsește toate cele N” (puzzle-urile scurte cu țintă
# țin mai mult); h2 = provocare, „înaintea lui Blup”. Titlul de pe ecran spune același lucru ca vocea.
HOOK_TITLE = {"en": {"h1": "FIND ALL {n}!", "h2": "BEAT BLUP!"},
              "ro": {"h1": "GĂSEȘTE TOATE CELE {n}!", "h2": "ÎNTRECE-L PE BLUP!"}}
HOOK_LINE = {"h1": "hook_all{n}", "h2": "hook_beat"}
# teaserul de la final (învățarea alege „da”/„nu”): silueta obiectului cu care începe episodul următor
TEASE_TEXT = {"en": "NEXT TIME...", "ro": "DATA VIITOARE..."}
# textele postării (titlul YouTube, descrierile pe platforme, hashtag-urile): studio/kids_texts.py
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


# —— v5: prietenii desenați de noi ——
FRIENDS_MODE = True  # False: ilustrațiile vechi (Fluent), pe care nu le mai postăm
VCATS = ("ferma", "jungla", "pasari", "mare", "livada", "legume")
# runda-surpriză (învățarea alege „wild”): mâncarea → fructe sau legume, natura → marea sau păsările, restul → oricare
WILD_V = {"mâncare": ["livada", "legume"], "natură": ["mare", "pasari"]}
OTHER_V = ["livada", "legume", "mare", "pasari"]
SIL_PNG = PUB / "kids" / "3d" / "friends_sil.png"
FIT_JSON = PUB / "kids" / "3d" / "friends_fit.json"


@lru_cache(maxsize=None)
def friends() -> tuple[dict, ...]:
    """Toți prietenii desenați, ca obiecte de joc: desenul (vec), slug-ul vocilor (ca în paradă), numele, culoarea."""
    from . import kids_parade
    bank = kids_parade._bank()
    out = []
    for c in VCATS:
        for a, s in kids_parade.CATS[c]["items"]:
            ro = kids_parade._name(s, "ro", bank)
            out.append({"slug": s, "vec": f"{c}/{a}", "vcat": c, "cat": "mâncare" if c in ("livada", "legume") else "animale",
                        "en": kids_parade._name(s, "en", bank), "ro": ro, "ro_show": ro, "color": kids_parade.VEC_COLOR.get(a, "#FFD93B"),
                        "emoji": kids_parade.emoji(s, bank), "silent": s in kids_parade.SILENT})
    return tuple(out)


@lru_cache(maxsize=None)
def _sil() -> tuple[np.ndarray, dict]:
    return np.asarray(Image.open(SIL_PNG).convert("L")) < 128, json.loads(FIT_JSON.read_text())


@lru_cache(maxsize=None)
def vmask(vec: str) -> np.ndarray:
    """Silueta prietenului, încadrată exact ca în cartonaș (pătratul cu latura cea mai mare a cutiei, centrat)."""
    a, meta = _sil()
    i, cell, cols = meta["keys"].index(vec), meta["cell"], meta["cols"]
    c = a[(i // cols) * cell:(i // cols + 1) * cell, (i % cols) * cell:(i % cols + 1) * cell]
    ys, xs = np.where(c)
    c = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = c.shape
    side = max(h, w)
    sq = np.zeros((side, side), dtype=np.uint8)
    sq[(side - h) // 2:(side - h) // 2 + h, (side - w) // 2:(side - w) // 2 + w] = c * 255
    return np.asarray(Image.fromarray(sq).resize((96, 96), Image.LANCZOS)) > 127


def viou(a: str, b: str) -> float:
    A, B = vmask(a), vmask(b)
    return float((A & B).sum() / max(1, (A | B).sum()))


def pick_friends(used: list[str], rng: random.Random, n: int = 5, wild: str | None = None) -> list[dict]:
    """Prietenii episodului: primul e un animal de la fermă pe care îl știe orice copil (cârligul), apoi câte unul din
    categorii diferite, fiecare cu un contur clar diferit de ceilalți."""
    from . import kids_parade
    fs = list(friends())
    recent = set(used[-30:])
    fresh = [o for o in fs if o["slug"] not in recent] or fs
    w = rng.choice(WILD_V.get(wild or "", OTHER_V))
    rest = [c for c in OTHER_V if c != w]
    rng.shuffle(rest)
    cats = {4: ["ferma", w, "jungla", rest[0]], 5: ["ferma", w, "jungla", rest[0], rest[1]],
            6: ["ferma", w, "jungla", rest[0], "ferma", rest[1]]}.get(n, ["ferma", w, "jungla", rest[0], rest[1]])
    out: list[dict] = []
    for i, c in enumerate(cats):
        pool = [o for o in fresh if o["vcat"] == c and o not in out] or [o for o in fs if o["vcat"] == c and o not in out]
        if i == 0:
            pool = [o for o in pool if o["vec"].split("/")[1] in kids_parade.FIRST["ferma"]] or pool
        varied = [o for o in pool if all(viou(o["vec"], x["vec"]) < 0.78 for x in out)]  # nu două aproape la fel (măr + portocală)
        out.append(rng.choice(varied or pool))
    return out


def decoys_friends(target: dict, avoid: set[str], rng: random.Random, hard: bool) -> list[str]:
    """Două umbre-momeală dintre prietenii desenați: conturul clar diferit de țintă, dar nu absurd de diferit; la
    ultima rundă, mai apropiat. Prietenii au toți capul mare și corpul mic, deci pragurile sunt mai sus decât la
    ilustrațiile vechi."""
    lo, hi = (0.5, 0.72) if hard else (0.3, 0.6)
    cands = [o for o in friends() if o["vec"] not in avoid and o["vec"] != target["vec"]]
    scored = [(viou(target["vec"], o["vec"]), o) for o in cands]
    same = [o for s, o in scored if lo <= s <= hi and o["vcat"] == target["vcat"]]
    other = [o for s, o in scored if lo <= s <= hi and o["vcat"] != target["vcat"]]
    rng.shuffle(same)
    rng.shuffle(other)
    chosen: list[dict] = []
    for o in same + other:
        if all(viou(o["vec"], c["vec"]) < 0.75 for c in chosen):
            chosen.append(o)
        if len(chosen) == 2:
            break
    if len(chosen) < 2:  # rezervă: cele mai diferite
        rest = sorted(scored, key=lambda x: x[0])
        chosen += [o for _, o in rest if o not in chosen][: 2 - len(chosen)]
    return [c["vec"] for c in chosen]


def props_friends(objs: list[dict], lang: str, seed: int, music: str | None = None, tries: list[int] | None = None,
                  hook: str = "h0", ep: int | None = None, tease: str | None = None) -> dict:
    from . import kids_parade
    tr = kids_parade._tracks(lang)
    ln = lines(lang)
    key = HOOK_LINE.get(hook, "").format(n=len(objs))
    hook_line, title = (ln[key], HOOK_TITLE[lang][hook].format(n=len(objs))) if key in ln else (ln["hook"], TEXT[lang]["title"])
    text = {**TEXT[lang], "title": title}
    if ep:
        text["badge"] = str(ep)
    avoid = {o["vec"] for o in objs}
    music = music or MUSIC[seed % len(MUSIC)]
    tries = tries or TRIES
    beats = json.loads((PUB / "kids" / "music" / "beats.json").read_text())[music]
    items, prev = [], None
    for i, o in enumerate(objs):
        r = random.Random(seed * 31 + i)  # aceleași momeli și poziții în EN și RO
        d = decoys_friends(o, avoid, r, hard=i == len(objs) - 1)
        avoid |= set(d)
        slot = r.randrange(3)
        others = [x for x in range(3) if x != slot]
        # prima greșeală: umbra care seamănă cel mai mult (greșeala „de înțeles”)
        wrong = sorted(others, key=lambda k: -viou(o["vec"], d[others.index(k)]))
        bg = bg_for(o["color"], prev)
        prev = bg
        items.append({"img": "", "vec": o["vec"], "word": o["ro_show"] if lang == "ro" else o["en"], "name": tr[f"n_{o['slug']}"],
                      "sound": None if o["silent"] else tr.get(f"s_{o['slug']}"), "color": o["color"], "bg": bg,
                      "decoys": [], "decoyVecs": d, "slot": slot, "tries": wrong[: tries[i % len(tries)]]})
    out = {"lang": lang, "items": items, "music": {"src": f"kids/music/{music}", "period": beats["period"], "offset": beats["offset"]},
           "lines": {"hook": hook_line, "last": ln["last"], "outro": ln["outro"], "go": [ln["go0"], ln["go1"], ln["go2"]],
                     "nope": [ln["nope0"], ln["nope1"], ln["nope2"]]},
           "text": text}
    tv = next((o["vec"] for o in friends() if o["slug"] == tease), None)
    if tv and "tease" in ln:
        out["tease"] = {"img": "", "vec": tv, "line": ln["tease"]}
        text["tease"] = TEASE_TEXT[lang]
    return out


def lines(lang: str) -> dict:
    return json.loads((PUB / "kids" / "v" / lang / "match.json").read_text())


def props(objs: list[dict], bank: list[dict], lang: str, seed: int, music: str | None = None, tries: list[int] | None = None,
          hook: str = "h0", ep: int | None = None, tease: str | None = None) -> dict:
    tr = json.loads((PUB / "kids" / "v" / lang / "tracks.json").read_text())
    ln = lines(lang)
    key = HOOK_LINE.get(hook, "").format(n=len(objs))
    hook_line, title = (ln[key], HOOK_TITLE[lang][hook].format(n=len(objs))) if key in ln else (ln["hook"], TEXT[lang]["title"])
    text = {**TEXT[lang], "title": title}
    if ep:
        text["badge"] = str(ep)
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
    out = {"lang": lang, "items": items, "music": {"src": f"kids/music/{music}", "period": beats["period"], "offset": beats["offset"]},
           "lines": {"hook": hook_line, "last": ln["last"], "outro": ln["outro"], "go": [ln["go0"], ln["go1"], ln["go2"]],
                     "nope": [ln["nope0"], ln["nope1"], ln["nope2"]]},
           "text": text}
    if tease and "tease" in ln and (PUB / "kids" / "obj512" / f"{tease}.png").exists():
        out["tease"] = {"img": f"kids/obj512/{tease}.png", "line": ln["tease"]}
        text["tease"] = TEASE_TEXT[lang]
    return out


def render(p: dict, out: Path, job: Path, comp: str = "MatchShow"):
    job, out = job.resolve(), out.resolve()
    job.mkdir(parents=True, exist_ok=True)
    pf = job / f"props-{p['lang']}.json"
    pf.write_text(json.dumps(p, ensure_ascii=False))
    raw = job / f"raw-{p['lang']}.mp4"
    # compozițiile 3D (three.js) se randează cu WebGL pe procesor (SwiftShader): pe GitHub Actions nu e placă video
    gl = ["--gl=swangle"] if comp.endswith("3D") else []
    r = subprocess.run(["npx", "remotion", "render", "src/index.ts", comp, str(raw), f"--props={pf}", "--log=error", "--crf=16", *gl],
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


def texts(objs: list[dict], lang: str, music: str, title: str = "t0", caption: str = "c0", ep: int | None = None) -> dict:
    """Titlul YouTube cu obiectele episodului (căutări ca „taxi pentru copii”), descrierile pe fiecare platformă,
    hashtag-urile și creditul muzicii (studio/kids_texts.py). title/caption: variantele alese de învățare (kids_learn)."""
    names = [o["en"] if lang == "en" else o.get("ro_show", o["ro"]) for o in objs]
    shown = [n.title() for n in names] if lang == "en" else [names[0][0].upper() + names[0][1:]] + names[1:]
    rows = [(o.get("emoji") or kids_texts.face(o["slug"], emoji(o)), n, None) for n, o in zip(names, objs)]
    return kids_texts.match(lang, rows, shown, ep, title, caption, TRACK_TITLE[music])


def make(langs=("en", "ro"), seed: int | None = None, choices: dict | None = None) -> list[dict]:
    """choices (de la kids_learn): wild, music, rounds, fails, title, caption, hook, teaser. Lipsă → valorile clasice."""
    bank = json.loads((PUB / "kids" / "obj" / "bank.json").read_text())
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"used": [], "episodes": []}
    seed = seed if seed is not None else int(dt.datetime.now().timestamp())
    rng = random.Random(seed)
    ch = {"wild": None, "music": MUSIC[seed % len(MUSIC)], "rounds": 5, "fails": "clasic", "title": "t0", "caption": "c0",
          "hook": "h0", "teaser": "nu", **(choices or {})}
    if FRIENDS_MODE:
        objs = pick_friends(hist["used"], rng, n=int(ch["rounds"]), wild=ch["wild"])
    else:
        objs = pick(bank, hist["used"], rng, n=int(ch["rounds"]), wild=ch["wild"])
    # promisiunea din teaserul episodului trecut („Data viitoare… a cui e umbra asta?”): obiectul ei deschide episodul
    promised = next((o for o in (friends() if FRIENDS_MODE else bank) if o["slug"] == hist.get("tease")), None)
    if promised:
        objs = [promised] + [o for o in objs if o["slug"] != promised["slug"]][: len(objs) - 1]
    tease = None
    if ch["teaser"] == "da":
        # un animal: siluetele lor le recunoaște orice copil mic („a cui e umbra asta?”)
        nxt = (pick_friends(hist["used"] + [o["slug"] for o in objs], random.Random(seed + 7), n=4) if FRIENDS_MODE
               else pick(bank, hist["used"] + [o["slug"] for o in objs], random.Random(seed + 7), n=4))
        tease = nxt[1]["slug"] if len(nxt) > 1 else None
    ep = f"umbre-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    job = PUB / "render" / ep
    res = []
    for lang in langs:
        num = episode_number(lang, "match")
        mk = props_friends if FRIENDS_MODE else (lambda o, *a, **k: props(o, bank, *a, **k))
        p = mk(objs, lang, seed, music=ch["music"], tries=TRIES_PATTERNS.get(ch["fails"], TRIES), hook=ch["hook"], ep=num, tease=tease)
        out = OUT / f"{ep}-{lang}.mp4"
        render(p, out, job)
        music = Path(p["music"]["src"]).name
        meta = {"file": str(out), "lang": lang, "episode": ep, **texts(objs, lang, music, ch["title"], ch["caption"], num),
                "objects": [o["slug"] for o in objs], "music": music, "choices": ch, "number": num, "tease": tease}
        out.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        res.append(meta)
    hist["used"] += [o["slug"] for o in objs]
    hist["episodes"].append({"id": ep, "seed": seed, "format": "match", "objects": [o["slug"] for o in objs], "choices": ch,
                             "tease": tease, "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    if tease:
        hist["tease"] = tease  # episodul următor cu umbre începe cu obiectul promis
    else:
        hist.pop("tease", None)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    import sys
    langs = tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro")
    for m in make(langs):
        print(m["lang"], m["file"], m["objects"], m["music"])
