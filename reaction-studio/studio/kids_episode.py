"""Generează un episod „Ghicește umbra” unic (5 obiecte nefolosite recent, de la ușor la greu), în EN și RO:
props → randare Remotion → normalizare la -14 LUFS → video + descriere pentru fiecare platformă. Ține istoricul."""
from __future__ import annotations

import datetime as dt
import json
import random
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REMOTION = ROOT / "remotion"
PUB = REMOTION / "public"
STATE = ROOT / "state" / "kids_history.json"
OUT = ROOT / "data" / "kids" / "renders"

HARD = {"sloth", "hedgehog", "llama", "flamingo", "koala", "kangaroo", "camel", "crab", "octopus", "snail", "ferris-wheel", "anchor",
        "microphone", "headphone", "camera", "trophy", "cactus", "volcano", "coconut", "avocado", "croissant", "broccoli", "mushroom",
        "canoe", "kick-scooter", "flying-saucer", "sauropod", "violin", "scissors", "key", "bell", "tent", "palm-tree", "lady-beetle",
        "pickup-truck", "parrot", "gorilla", "hippopotamus", "dragon", "skateboard", "light-bulb", "alarm-clock", "pear", "peach"}
TEXT = {
    "ro": {"title": "GHICEȘTI UMBRA?", "what": "CE ESTE?", "listen": "ASCULTĂ!", "peek": "IA UITĂ-TE!", "last": "ULTIMA E CEA MAI GREA!",
           "outro": "CÂTE AI GHICIT?", "no": "NU!"},
    "en": {"title": "GUESS THE SHADOW!", "what": "WHAT IS IT?", "listen": "LISTEN!", "peek": "TAKE A PEEK!", "last": "THE LAST ONE IS THE HARDEST!",
           "outro": "HOW MANY DID YOU GET?", "no": "NO!"},
}
CAPTION = {
    "ro": ("Ghicești umbra? 🔍 Câte ai ghicit din {n}? Scrie în comentarii! 👇",
           "#ghicesteumbra #copii #desenepentrucopii #jocuripentrucopii #invatam #prescolari #blup"),
    "en": ("Can you guess the shadow? 🔍 How many did you get out of {n}? Tell us in the comments! 👇",
           "#guesstheshadow #kidsgames #learningforkids #toddlerlearning #preschool #kidsvideos #blup"),
}
YT_TITLE = {"ro": "Ghicești umbra? {emoji} Joc pentru copii cu Blup #shorts", "en": "Guess the Shadow! {emoji} Fun Kids Game with Blup #shorts"}
SFX_FILE = {"splash": "kids/m/splash.wav", "whoosh": "sfx/whoosh.wav", "helicopter": "kids/m/helicopter.wav", "ring": "kids/m/ring.wav",
            "tada": "kids/tada.wav", "sparkle": "sfx/sparkle.wav", "boing": "sfx/boing.wav", "pop": "sfx/pop.wav", "chomp": "kids/chomp.wav",
            "ding": "sfx/ding.wav", "boom": "sfx/boom.wav", "strum": "kids/m/correct.wav", "drum": "kids/m/roll.wav", "bells": "kids/m/correct.wav",
            "snip": "sfx/pop.wav", "scribble": "sfx/scribble.wav", "click": "sfx/pop.wav", "horn": "kids/honk.wav"}
EMOJI = {"vehicule": "🚒", "animale": "🦁", "mâncare": "🍌", "jucării": "🧸", "muzică": "🎸", "obiecte": "🎁", "natură": "🌈", "sărbători": "🎄"}


def pick(bank: list[dict], used: list[str], rng: random.Random, n: int = 5) -> list[dict]:
    recent = set(used[-60:])
    fresh = [o for o in bank if o["slug"] not in recent] or bank
    by = {}
    for o in fresh:
        by.setdefault(o["cat"], []).append(o)
    # vehiculele și animalele au cel mai mare „lift” în cercetare → 2 + 2, plus unul din rest
    plan = ["vehicule", "animale", "vehicule", "animale", rng.choice(["mâncare", "jucării", "obiecte", "natură", "muzică"])]
    out = []
    for c in plan:
        pool = [o for o in by.get(c, []) if o not in out] or [o for o in fresh if o not in out]
        out.append(rng.choice(pool))
    # de la ușor la greu: ultima e cea mai grea
    out.sort(key=lambda o: (o["slug"] in HARD, rng.random()))
    if not any(o["slug"] in HARD for o in out):
        hard = [o for o in fresh if o["slug"] in HARD and o not in out]
        if hard:
            out[-1] = rng.choice(hard)
    return out[:n]


def props(objs: list[dict], lang: str, seed: int) -> dict:
    tr = json.loads((PUB / "kids" / "v" / lang / "tracks.json").read_text())
    ex = json.loads((PUB / "kids" / "v" / lang / "extra.json").read_text())
    rng = random.Random(seed)
    wrongs = [k for k in ex if k.startswith("wrong")]
    rng.shuffle(wrongs)
    slugs = {o["slug"] for o in objs}
    items = []
    for i, o in enumerate(objs):
        snd = tr.get(f"s_{o['slug']}")
        wrong = None
        if i in (1, 3):  # două ghicitori greșite pe episod: surpriză, nu tipar
            k = next((w for w in wrongs if ex[w]["img"] not in slugs), None)
            if k:
                wrongs.remove(k)
                wrong = {"line": ex[k], "img": f"kids/obj512/{ex[k]['img']}.png"}
        items.append({"img": f"kids/obj512/{o['slug']}.png", "word": o.get("ro_show", o["ro"]) if lang == "ro" else o["en"], "name": tr[f"n_{o['slug']}"], "sound": snd,
                      "sfx": None if snd else SFX_FILE.get(o["sfx"]), "color": o.get("color", "#FFD93B"), "theme": o.get("theme", "sky"),
                      "wrong": wrong, "cheer": ex[f"cheer{i % 3}"]})
    return {"lang": lang, "items": items, "hook": tr["hook"], "what": tr["what"], "listen": ex["listen"], "peek": ex["peek"],
            "last": tr["last"], "outro": tr["outro"], "text": TEXT[lang]}


def render(p: dict, out: Path, job: Path):
    job.mkdir(parents=True, exist_ok=True)
    pf = job / f"props-{p['lang']}.json"
    pf.write_text(json.dumps(p, ensure_ascii=False))
    raw = job / f"raw-{p['lang']}.mp4"
    r = subprocess.run(["npx", "remotion", "render", "src/index.ts", "ShadowGame", str(raw), f"--props={pf}", "--log=error"],
                       cwd=REMOTION, capture_output=True, text=True, timeout=3600)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-1500:] or r.stdout[-1500:])
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "44100",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    raw.unlink(missing_ok=True)


def make(langs=("en", "ro"), seed: int | None = None) -> list[dict]:
    bank = json.loads((PUB / "kids" / "obj" / "bank.json").read_text())
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"used": [], "episodes": []}
    seed = seed if seed is not None else int(dt.datetime.now().timestamp())
    rng = random.Random(seed)
    objs = pick(bank, hist["used"], rng)
    ep = f"shadow-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    job = PUB / "render" / ep
    res = []
    for lang in langs:
        p = props(objs, lang, seed)
        out = OUT / f"{ep}-{lang}.mp4"
        render(p, out, job)
        emoji = "".join(dict.fromkeys(EMOJI.get(o["cat"], "⭐") for o in objs))
        cap, tags = CAPTION[lang]
        meta = {"file": str(out), "lang": lang, "title": YT_TITLE[lang].format(emoji=emoji),
                "caption": cap.format(n=len(objs)) + "\n\n" + tags + "\n\nIlustrații: Microsoft Fluent Emoji (MIT)" if lang == "ro" else
                cap.format(n=len(objs)) + "\n\n" + tags + "\n\nIllustrations: Microsoft Fluent Emoji (MIT)",
                "objects": [o["slug"] for o in objs]}
        out.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        res.append(meta)
    hist["used"] += [o["slug"] for o in objs]
    hist["episodes"].append({"id": ep, "seed": seed, "objects": [o["slug"] for o in objs]})
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    import sys
    langs = tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro")
    for m in make(langs):
        print(m["lang"], m["file"], m["objects"])
