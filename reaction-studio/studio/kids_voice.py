"""Vocile seriilor cu Blup: replicile fixe, numele fiecărui obiect și sunetul lui („Ham, ham!”), în RO și EN.
EN: Kokoro (Apache 2.0), puțin mai subțire (pitch în sus, cu formanții păstrați). RO: OmniVoice (Apache 2.0), vocea fixă a lui Blup."""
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
           "neigh": "Ihahaha!", "roar": "Raaar!", "ribbit": "Oac, oac!", "hoot": "Hu, hu!", "hiss": "Sssss... sss!", "buzz": "Bzzzz!", "tweet": "Cip, cip!",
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
# EN: Kokoro (af_heart), puțin mai subțire. RO: OmniVoice, vocea lui Blup clonată din voices/omni/ref/blup_ro.wav
# (o voce generată de model, nu a unei persoane reale), fără schimbare de ton: e deja luminoasă și naturală.
ENGINE = {"en": ("kokoro", "af_heart"), "ro": ("omni", "blup")}
PITCH = {"ro": 1.0, "en": 1.12}


def line(text: str, lang: str, key: str) -> dict:
    eng, model = ENGINE[lang]
    tr = voice.speak(text, lang, ROOT / "voices" / "cache", engine=eng, voice=model)
    src = ROOT / "voices" / "cache" / tr["audio"]
    dst = OUT / lang / f"{key}.mp3"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        af = f"rubberband=pitch={PITCH[lang]}:formant=preserved,volume=1.15" if PITCH[lang] != 1.0 else "volume=1.15"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", af, "-ac", "1", "-b:a", "96k", str(dst)], check=True)
    out = dict(tr)
    out["audio"] = f"kids/v/{lang}/{key}.mp3"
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
           "go0": "Asta!", "go1": "Hop, aici!", "go2": "Hmm... asta?", "nope0": "Nu!", "nope1": "Hopa!", "nope2": "Oh, nu!"},
}


def build_match(langs=("en",)):
    for lang in langs:
        out = {k: line(t, lang, f"m_{k}") for k, t in MATCH[lang].items()}
        (OUT / lang / "match.json").write_text(json.dumps(out, ensure_ascii=False))
        print(lang, "match", len(out), [(k, v["match"], v.get("heard")) for k, v in out.items()])


def ro_lines() -> list[tuple[str, str]]:
    """Toate replicile RO de care au nevoie episoadele: fixe (v3 + v4), numele și sunetele obiectelor."""
    bank = json.loads((ROOT / "remotion" / "public" / "kids" / "obj" / "bank.json").read_text())
    out = [(k, t) for k, t in LINES["ro"].items()] + [(f"m_{k}", t) for k, t in MATCH["ro"].items()]
    for o in bank:
        out.append((f"n_{o['slug']}", o.get("ro_say") or o["ro"][0].upper() + o["ro"][1:] + "!"))
        snd = "rooster" if o["slug"] == "rooster" else o["sfx"]
        if snd in SOUND["ro"]:
            out.append((f"s_{o['slug']}", SOUND["ro"][snd]))
    return out


def build_ro_omni(omni_py: str = "/home/user/omni-venv/bin/python"):
    """Banca RO cu OmniVoice: 1) generează în lot fișierele lipsă (mediul cu torch), 2) le transformă în SpeechTrack."""
    import os
    voice.WHISPER_MODEL = "large-v3-turbo"
    items = ro_lines()
    lot, seen = [], set()
    for _, t in items:  # același sunet („Bip, bip!”) apare la mai multe obiecte: îl generăm o singură dată
        out = str(voice.omni_path(t, "ro").relative_to(ROOT))
        if out not in seen:
            seen.add(out)
            lot.append({"text": t, "lang": "ro", "voice": "blup", "out": out})
    lot_file = ROOT / "voices" / "omni" / "lot_ro.json"
    lot_file.parent.mkdir(parents=True, exist_ok=True)
    lot_file.write_text(json.dumps(lot, ensure_ascii=False, indent=0))
    py = os.environ.get("OMNI_PY", omni_py)
    subprocess.run([py, str(ROOT / "studio" / "omni_batch.py"), str(lot_file)], check=True, cwd=ROOT)
    # mp3-urile rămase de la vocea veche sau de la un text schimbat se refac (line() nu suprascrie un mp3 existent)
    prev = {}
    for name, pre in (("tracks.json", ""), ("match.json", "m_")):
        f = OUT / "ro" / name
        if f.exists():
            prev.update({pre + k: v for k, v in json.loads(f.read_text()).items()})
    for k, t in items:
        if prev.get(k, {}).get("engine") != "omni" or prev.get(k, {}).get("text") != t:
            (OUT / "ro" / f"{k}.mp3").unlink(missing_ok=True)
    tracks, match = {}, {}
    for k, t in items:
        tr = line(t, "ro", k)
        (match if k.startswith("m_") else tracks)[k[2:] if k.startswith("m_") else k] = tr
    (OUT / "ro" / "tracks.json").write_text(json.dumps(tracks, ensure_ascii=False))
    (OUT / "ro" / "match.json").write_text(json.dumps(match, ensure_ascii=False))
    weak = [(k, v["match"], v.get("heard")) for k, v in {**tracks, **match}.items() if v["match"] < 0.7 and not k.startswith("s_")]
    print("ro", len(tracks) + len(match), "replici; neclare:", len(weak))
    for w in weak:
        print("   ", w)
    # Whisper nu poate judeca un sâsâit sau un bâzâit; la sunete verificăm doar că se aude ceva destul de lung
    short = [(k, round(active_sec(OUT / "ro" / f"{k}.mp3"), 2)) for k in tracks if k.startswith("s_")]
    short = [x for x in short if x[1] < 0.3]
    print("sunete prea scurte sau tăcute:", short or "niciunul")


def active_sec(mp3: Path) -> float:
    """Cât timp din fișier chiar se aude (RMS peste prag), în secunde."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32)
    n = len(y) // 256
    if n == 0:
        return 0.0
    rms = np.sqrt((y[: n * 256].reshape(n, 256) ** 2).mean(1))
    return float((rms > 0.02).sum() * 256 / 16000)
