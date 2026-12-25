"""Vocile seriilor cu Blup: replicile fixe, numele fiecărui obiect și sunetul lui („Ham, ham!”), în RO și EN.
EN: Kokoro (Apache 2.0), cu glasul lui Blup jucat din interiorul modelului (kids_kokoro.py). RO: OmniVoice (codul Apache 2.0, modelul CC BY-NC: doar
necomercial, vezi docs/GRESELI.md, 4.25), vocea fixă a lui Blup."""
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
    "ro": {"woof": "Ham, ham!", "meow": "Miau!", "moo": "Muuuu!", "oink": "Oinc, oinc!", "quack": "Mac, mac!", "cluck": "Cot, cot, cotcodac!",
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
# EN: Kokoro (af_heart), mai sus și mai viu din interiorul modelului (kids_kokoro.py). RO: OmniVoice, vocea lui Blup clonată din
# voices/omni/ref/blup_ro.wav (o voce generată de model, nu a unei persoane reale). Niciun filtru de ton peste vocea gata făcută: o strică
# (docs/GRESELI.md, 4.29).
ENGINE = {"en": ("kokoro", "af_heart"), "ro": ("omni", "blup")}


def _prev(lang: str, name: str) -> dict:
    f = OUT / lang / name
    return json.loads(f.read_text()) if f.exists() else {}


def keep_or_make(prev: dict, text: str, lang: str, key: str) -> dict:
    """Replica existentă rămâne neatinsă (sunetul ales și verificat); doar textele noi sau schimbate se generează."""
    p = prev.get(key[2:] if key.startswith("m_") else key)
    # fișierul poate fi .mp3 sau .wav (replicile v4 sunt .wav): contează cel din pista salvată
    have = (OUT / lang / f"{key}.mp3").exists() or bool(p and (OUT.parent.parent / p.get("audio", "-")).exists())
    if p and p.get("text") == text and p.get("engine") == ENGINE[lang][0] and have:
        return p
    (OUT / lang / f"{key}.mp3").unlink(missing_ok=True)
    return line(text, lang, key)


def line(text: str, lang: str, key: str) -> dict:
    eng, model = ENGINE[lang]
    tr = voice.speak(text, lang, ROOT / "voices" / "cache", engine=eng, voice=model)
    src = ROOT / "voices" / "cache" / tr["audio"]
    dst = OUT / lang / f"{key}.mp3"
    dst.parent.mkdir(parents=True, exist_ok=True)
    out = {**tr, "audio": f"kids/v/{lang}/{key}.mp3"}
    if eng == "kokoro":
        from . import kids_kokoro  # aceleași cuvinte la aceleași secunde, cu glasul lui Blup
        return kids_kokoro.spune(out, dst)
    if not dst.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", "volume=1.15", "-ac", "1", "-b:a", "96k", str(dst)], check=True)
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


def build(langs=("en",)):
    """Banca EN (Kokoro). Pentru RO folosește build_ro_omni (OmniVoice). Refolosește tot ce există deja."""
    bank = json.loads((ROOT / "remotion" / "public" / "kids" / "obj" / "bank.json").read_text())
    for lang in langs:
        prev = _prev(lang, "tracks.json")
        tracks = {}
        for k, t in LINES[lang].items():
            tracks[k] = keep_or_make(prev, t, lang, k)
        for o in bank:
            word = o[lang]
            name = en_name(word) if lang == "en" else o.get("ro_say") or word[0].upper() + word[1:] + "!"
            tracks[f"n_{o['slug']}"] = keep_or_make(prev, name, lang, f"n_{o['slug']}")
            snd = "rooster" if o["slug"] == "rooster" else o["sfx"]
            if snd in SOUND[lang]:
                tracks[f"s_{o['slug']}"] = keep_or_make(prev, SOUND[lang][snd], lang, f"s_{o['slug']}")
        weak = [(k, v["match"], v.get("heard")) for k, v in tracks.items() if v["match"] < 0.7 and k.startswith("n_")]
        (OUT / lang / "tracks.json").write_text(json.dumps(tracks, ensure_ascii=False))
        print(lang, len(tracks), "replici; neclare:", len(weak))
        for w in weak[:40]:
            print("   ", w)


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
           "go0": "This one!", "go1": "Here!", "go2": "Hmm... this one?", "nope0": "Nope!", "nope1": "Oops!", "nope2": "Oh no!",
           # cârligele de test (docs/KNOWHOW.md): obiectiv numărat („toate 5”) și întrecerea cu Blup; teaserul de final
           "hook_all4": "Can you find all four shadows?", "hook_all5": "Can you find all five shadows?",
           "hook_all6": "Can you find all six shadows?", "hook_beat": "Can you find the shadow before me?",
           "tease": "Next time... whose shadow is this?"},
    "ro": {"hook": "Găsești umbra potrivită?", "last": "Ultima! Cea mai grea!", "outro": "Le-ai găsit pe toate! Bravo!",
           "go0": "Asta!", "go1": "Hop, aici!", "go2": "Hmm... asta?", "nope0": "Nu!", "nope1": "Hopa!", "nope2": "Oh, nu!",
           "hook_all4": "Găsești toate cele patru umbre?", "hook_all5": "Găsești toate cele cinci umbre?",
           "hook_all6": "Găsești toate cele șase umbre?", "hook_beat": "Găsești umbra înaintea mea?",
           "tease": "Data viitoare... a cui e umbra asta?"},
}


def build_match(langs=("en",)):
    for lang in langs:
        prev = _prev(lang, "match.json")
        out = {k: keep_or_make(prev, t, lang, f"m_{k}") for k, t in MATCH[lang].items()}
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


def en_lines() -> list[tuple[str, str]]:
    """Toate replicile EN, cu aceleași chei ca în tracks.json / match.json (match cu prefixul m_)."""
    bank = json.loads((ROOT / "remotion" / "public" / "kids" / "obj" / "bank.json").read_text())
    out = [(k, t) for k, t in LINES["en"].items()] + [(f"m_{k}", t) for k, t in MATCH["en"].items()]
    for o in bank:
        out.append((f"n_{o['slug']}", en_name(o["en"])))
        snd = "rooster" if o["slug"] == "rooster" else o["sfx"]
        if snd in SOUND["en"]:
            out.append((f"s_{o['slug']}", SOUND["en"][snd]))
    return out


def build_ro_omni(omni_py: str = "/home/user/omni-venv/bin/python"):
    """Banca RO cu OmniVoice, incremental: generează doar replicile noi sau cu text schimbat (în mediul cu torch),
    apoi le transformă în SpeechTrack. Replicile existente și verificate rămân neatinse."""
    import os
    voice.WHISPER_MODEL = "large-v3-turbo"
    items = ro_lines()
    prev = {**_prev("ro", "tracks.json"), **{f"m_{k}": v for k, v in _prev("ro", "match.json").items()}}

    def fresh(k: str, t: str) -> bool:
        p = prev.get(k, {})
        return p.get("engine") == "omni" and p.get("text") == t and (OUT / "ro" / f"{k}.mp3").exists()

    need = [(k, t) for k, t in items if not fresh(k, t)]
    print(f"ro: {len(items) - len(need)} replici păstrate, {len(need)} de generat")
    lot, seen = [], set()
    for _, t in need:  # același sunet („Bip, bip!”) apare la mai multe obiecte: îl generăm o singură dată
        out = str(voice.omni_path(t, "ro").relative_to(ROOT))
        if out not in seen:
            seen.add(out)
            lot.append({"text": t, "lang": "ro", "voice": "blup", "out": out})
    if lot:
        lot_file = ROOT / "voices" / "omni" / "lot_ro.json"
        lot_file.parent.mkdir(parents=True, exist_ok=True)
        lot_file.write_text(json.dumps(lot, ensure_ascii=False, indent=0))
        py = os.environ.get("OMNI_PY", omni_py)
        subprocess.run([py, str(ROOT / "studio" / "omni_batch.py"), str(lot_file)], check=True, cwd=ROOT)
    tracks, match = {}, {}
    for k, t in items:
        if fresh(k, t):
            tr = prev[k]
        else:
            (OUT / "ro" / f"{k}.mp3").unlink(missing_ok=True)
            tr = line(t, "ro", k)
        (match if k.startswith("m_") else tracks)[k[2:] if k.startswith("m_") else k] = tr
    (OUT / "ro" / "tracks.json").write_text(json.dumps(tracks, ensure_ascii=False))
    (OUT / "ro" / "match.json").write_text(json.dumps(match, ensure_ascii=False))
    new_keys = {k for k, _ in need}
    weak = [(k, v["match"], v.get("heard")) for k, v in {**tracks, **{f"m_{k}": v for k, v in match.items()}}.items()
            if k in new_keys and v["match"] < 0.7 and not k.startswith("s_")]
    print("ro", len(tracks) + len(match), "replici; neclare printre cele noi:", len(weak))
    for w in weak:
        print("   ", w)
    # Whisper nu poate judeca un sâsâit sau un bâzâit; la sunete verificăm doar că se aude ceva destul de lung
    short = [(k, round(active_sec(OUT / "ro" / f"{k}.mp3"), 2)) for k in tracks if k.startswith("s_") and k in new_keys]
    short = [x for x in short if x[1] < 0.3]
    print("sunete noi prea scurte sau tăcute:", short or "niciunul")


def _judge(wav: Path, text: str, sound: bool) -> float:
    """Cât de bună e o variantă: la nume, cât de clar o aude Whisper; la sunete, cât timp chiar se aude."""
    import numpy as np
    y = voice._trim(voice._read_mono(wav))
    if len(y) < voice.SR * 0.1:  # modelul mai scoate și câte o variantă goală
        return -1.0
    active = float((np.abs(y) > 0.05).mean() * len(y) / voice.SR)
    y = np.concatenate([np.zeros(int(voice.SR * 0.04), np.float32), (y / (np.max(np.abs(y)) or 1) * 0.89).astype(np.float32),
                        np.zeros(int(voice.SR * 0.12), np.float32)])
    heard = voice._whisper_words(y, "ro")
    if sound:  # sunetul trebuie să se audă destul de lung și să înceapă cu litera potrivită („Muuu”, nu „Oooo”)
        first = " ".join(w["text"] for w in heard).strip().lower()[:1]
        return min(active, 0.6) + (0.5 if first and first == text.strip().lower()[:1] else 0.0)
    return voice._align(text, heard, len(y) / voice.SR)[1]


def retake(keys: list[str], n: int = 6, omni_py: str = "/home/user/omni-venv/bin/python"):
    """Replicile RO neclare se generează din nou în n variante; rămâne cea pe care Whisper o aude cel mai clar
    (la sunete: cea care se aude cel mai mult). Toate obiectele care folosesc același text primesc varianta nouă."""
    import hashlib
    import os
    import shutil
    voice.WHISPER_MODEL = "large-v3-turbo"
    items = dict(ro_lines())
    texts = sorted({items[k] for k in keys})
    lot = [{"text": t, "lang": "ro", "voice": "blup", "seed": 300 + s,
            "out": f"voices/omni/takes/{hashlib.sha1(t.encode()).hexdigest()[:10]}_{s}.wav"} for t in texts for s in range(n)]
    for it in lot:
        (ROOT / it["out"]).unlink(missing_ok=True)
    lot_file = ROOT / "voices" / "omni" / "lot_retake.json"
    lot_file.write_text(json.dumps(lot, ensure_ascii=False))
    subprocess.run([os.environ.get("OMNI_PY", omni_py), str(ROOT / "studio" / "omni_batch.py"), str(lot_file)], check=True, cwd=ROOT)
    tracks, match = _prev("ro", "tracks.json"), _prev("ro", "match.json")
    for t in texts:
        sound = all(k.startswith("s_") for k in keys if items[k] == t)
        cands = [(_judge(ROOT / it["out"], t, sound), it["out"]) for it in lot if it["text"] == t]
        score, best = max(cands)
        print(f"„{t}”: {[round(c, 2) for c, _ in cands]} → aleasă {best} ({score:.2f})")
        shutil.copy(ROOT / best, voice.omni_path(t, "ro"))
        key = hashlib.sha1(f"omni|ro|blup|{t}".encode()).hexdigest()[:12]  # cache-ul lui voice.speak pentru textul ăsta
        for f in (ROOT / "voices" / "cache").glob(f"v_ro_{key}.*"):
            f.unlink()
        for k, kt in items.items():
            if kt == t:
                (OUT / "ro" / f"{k}.mp3").unlink(missing_ok=True)
                tr = line(t, "ro", k)
                if k.startswith("m_"):
                    match[k[2:]] = tr
                else:
                    tracks[k] = tr
                print(f"   {k}: auzit „{tr['heard']}” ({tr['match']})")
    (OUT / "ro" / "tracks.json").write_text(json.dumps(tracks, ensure_ascii=False))
    (OUT / "ro" / "match.json").write_text(json.dumps(match, ensure_ascii=False))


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


if __name__ == "__main__":  # python -m studio.kids_voice → EN + RO, doar replicile noi (după scripts/voice-setup.sh)
    import sys
    langs = sys.argv[1:2] if sys.argv[1:2] == ["retake"] else (sys.argv[1:] or ["en", "ro"])
    if "en" in langs:
        build(("en",))
        build_match(("en",))
    if "ro" in langs:
        build_ro_omni()
    if "retake" in langs:  # python -m studio.kids_voice retake n_crown n_violin … → variante noi pentru replicile neclare
        retake([k for k in sys.argv[1:] if k != "retake"])
