"""Vocile seriei „Ghicește umbra”: replicile fixe, numele fiecărui obiect și sunetul lui („Ham, ham!”), în RO și EN.
EN: Kokoro (Apache 2.0). RO: Piper. Vocea lui Blup e puțin mai subțire (pitch în sus, cu formanții păstrați)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from . import voice

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "remotion" / "public" / "kids" / "v"
LINES = {
    "ro": {"hook": "Ghicești umbra?", "what": "Ce este?", "last": "Ultima e cea mai grea!", "outro": "Câte ai ghicit? Bravo!"},
    "en": {"hook": "Can you guess the shadow?", "what": "What is it?", "last": "The last one is the hardest!", "outro": "How many did you get? Great job!"},
}
SOUND = {
    "ro": {"woof": "Ham, ham!", "meow": "Miau!", "moo": "Muuu!", "oink": "Oinc, oinc!", "quack": "Mac, mac!", "cluck": "Cot, cot, cotcodac!",
           "neigh": "Ihahaha!", "roar": "Raaar!", "ribbit": "Oac, oac!", "hoot": "Hu, hu!", "hiss": "Sssss!", "buzz": "Bzzzz!", "tweet": "Cip, cip!",
           "siren": "Nino, nino!", "honk": "Bip, bip!", "choo": "Ciu, ciu!", "vroom": "Vrum, vrum!", "bell": "Cling, cling!", "trumpet": "Tu, tuuu!",
           "boo": "Buuu!", "beep": "Bip, bop!", "ufo": "Uiii, uiii!", "rooster": "Cucurigu!"},
    "en": {"woof": "Woof, woof!", "meow": "Meow!", "moo": "Moo!", "oink": "Oink, oink!", "quack": "Quack, quack!", "cluck": "Cluck, cluck!",
           "neigh": "Neigh!", "roar": "Roar!", "ribbit": "Ribbit!", "hoot": "Hoo, hoo!", "hiss": "Hiss!", "buzz": "Buzz!", "tweet": "Tweet, tweet!",
           "siren": "Wee-oo, wee-oo!", "honk": "Beep, beep!", "choo": "Choo, choo!", "vroom": "Vroom, vroom!", "bell": "Ring, ring!", "trumpet": "Toot, toot!",
           "boo": "Boo!", "beep": "Beep, boop!", "ufo": "Woo-oo!", "rooster": "Cock-a-doodle-doo!"},
}
SFX_FILE = {"splash": "kids/m/splash.wav", "whoosh": "sfx/whoosh.wav", "helicopter": "kids/m/helicopter.wav", "ring": "kids/m/ring.wav",
            "tada": "kids/tada.wav", "sparkle": "sfx/sparkle.wav", "boing": "sfx/boing.wav", "pop": "sfx/pop.wav", "chomp": "kids/chomp.wav",
            "ding": "sfx/ding.wav", "boom": "sfx/boom.wav", "strum": "kids/m/correct.wav", "drum": "kids/m/roll.wav", "bells": "kids/m/correct.wav",
            "snip": "sfx/pop.wav", "scribble": "sfx/scribble.wav", "click": "sfx/pop.wav", "horn": "kids/honk.wav"}
PITCH = {"ro": 1.19, "en": 1.12}


def line(text: str, lang: str, key: str) -> dict:
    eng, model = ("kokoro", "af_heart") if lang == "en" else ("piper", None)
    tr = voice.speak(text, lang, ROOT / "voices" / "cache", engine=eng, voice=model)
    src = ROOT / "voices" / "cache" / tr["audio"]
    dst = OUT / lang / f"{key}.wav"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f"rubberband=pitch={PITCH[lang]}:formant=preserved,volume=1.15", str(dst)], check=True)
    out = dict(tr)
    out["audio"] = f"kids/v/{lang}/{key}.wav"
    return out


PLURAL = {"grapes", "cherries", "headphones"}
MASS = {"broccoli", "corn", "popcorn", "pizza", "ice cream"}


def en_name(word: str) -> str:
    """„It's a fox!” — mai natural pentru copii și mai clar decât cuvântul singur."""
    if word in PLURAL:
        return f"They're {word}!"
    if word in MASS:
        return f"It's {word}!"
    art = "an" if word[0].lower() in "aeio" else "a"
    return f"It's {art} {word}!"


def build(langs=("en", "ro")):
    bank = json.loads((ROOT / "remotion" / "public" / "kids" / "obj" / "bank.json").read_text())
    for lang in langs:
        tracks = {}
        for k, t in LINES[lang].items():
            tracks[k] = line(t, lang, k)
        for o in bank:
            word = o[lang]
            name = en_name(word) if lang == "en" else o.get("ro_say") or word[0].upper() + word[1:] + "!"
            tracks[f"n_{o['slug']}"] = line(name, lang, f"n_{o['slug']}")
            snd = "rooster" if o["slug"] == "rooster" else o["sfx"]
            if snd in SOUND[lang]:
                tracks[f"s_{o['slug']}"] = line(SOUND[lang][snd], lang, f"s_{o['slug']}")
        weak = [(k, v["match"], v.get("heard")) for k, v in tracks.items() if v["match"] < 0.7 and k.startswith("n_")]
        (OUT / lang / "tracks.json").write_text(json.dumps(tracks, ensure_ascii=False))
        print(lang, len(tracks), "replici; neclare:", len(weak))
        for w in weak[:40]:
            print("   ", w)


if __name__ == "__main__":
    build()


EXTRA = {
    "en": {"listen": "Listen!", "peek": "Take a peek!", "cheer0": "Yay!", "cheer1": "Hooray!", "cheer2": "Awesome!"},
    "ro": {"listen": "Ascultă!", "peek": "Ia uită-te!", "cheer0": "Ura!", "cheer1": "Bravo!", "cheer2": "Super!"},
}
# ghicitorile greșite și amuzante ale lui Blup (cu imaginea din balonul de gând)
WRONG = {
    "en": [("Is it a giant sock?", "x_socks"), ("Is it a flying pizza?", "pizza"), ("Is it a sleepy cloud?", "x_cloud"),
           ("Is it a pancake with legs?", "x_pancakes"), ("Is it a banana in pajamas?", "banana"), ("Is it a dancing donut?", "doughnut"),
           ("Is it my teddy bear?", "teddy-bear"), ("Is it a jumping snail?", "snail")],
    "ro": [("E o șosetă uriașă?", "x_socks"), ("E o pizza zburătoare?", "pizza"), ("E un nor somnoros?", "x_cloud"),
           ("E o clătită cu picioare?", "x_pancakes"), ("E o banană în pijama?", "banana"), ("E o gogoașă care dansează?", "doughnut"),
           ("E ursulețul meu de pluș?", "teddy-bear"), ("E un melc care sare?", "snail")],
}


def build_extra(langs=("en", "ro")):
    for lang in langs:
        out = {}
        for k, t in EXTRA[lang].items():
            out[k] = line(t, lang, k)
        for i, (t, img) in enumerate(WRONG[lang]):
            tr = line(t, lang, f"wrong{i}")
            tr["img"] = img
            out[f"wrong{i}"] = tr
        (OUT / lang / "extra.json").write_text(json.dumps(out, ensure_ascii=False))
        print(lang, "extra", len(out), [(k, v["match"]) for k, v in out.items() if v["match"] < 0.7])


# „Alege umbra” (v4): replicile fixe ale lui Blup
MATCH = {
    "en": {"hook": "Can you find the right shadow?", "last": "Last one! The trickiest!", "outro": "You found them all! Bravo!",
           "go0": "This one!", "go1": "Here!", "go2": "Hmm... this one?", "nope0": "Nope!", "nope1": "Oops!", "nope2": "Oh no!"},
    "ro": {"hook": "Găsești umbra potrivită?", "last": "Ultima! Cea mai grea!", "outro": "Le-ai găsit pe toate! Bravo!",
           "go0": "Asta!", "go1": "Hop, aici!", "go2": "Hmm... asta?", "nope0": "Nu!", "nope1": "Ups!", "nope2": "Oh, nu!"},
}


def build_match(langs=("en",)):
    for lang in langs:
        out = {k: line(t, lang, f"m_{k}") for k, t in MATCH[lang].items()}
        (OUT / lang / "match.json").write_text(json.dumps(out, ensure_ascii=False))
        print(lang, "match", len(out), [(k, v["match"], v.get("heard")) for k, v in out.items()])
