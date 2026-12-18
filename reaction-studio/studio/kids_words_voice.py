"""Vocea lui Blup pentru formatul „Primele cuvinte”: câte un cuvânt spus clar și vesel („Dog!”, „Câine!”).
EN: Kokoro (af_heart, puțin mai subțire, ca în celelalte episoade). RO: OmniVoice cu vocea lui Blup, în mai multe
variante; rămâne cea pe care Whisper o aude cel mai clar. Fișierele: remotion/public/kids/v/{lang}/w_{slug}.mp3 +
words.json (pistele cu amplitudinea pentru gura lui Blup).
  python -m studio.kids_words_voice            # toate cuvintele din WORDS care lipsesc
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys

from . import kids_voice, voice
from .kids_voice import OUT, ROOT

# slug → (EN, RO). Cuvântul afișat e exact cel spus.
WORDS = {
    "dog": ("Dog", "Câine"), "cat": ("Cat", "Pisică"), "duck": ("Duck", "Rață"), "cow": ("Cow", "Vacă"),
    "pig": ("Pig", "Purceluș"), "horse": ("Horse", "Cal"), "frog": ("Frog", "Broască"), "rabbit": ("Bunny", "Iepuraș"),
    "lion": ("Lion", "Leu"), "elephant": ("Elephant", "Elefant"), "monkey": ("Monkey", "Maimuță"), "unicorn": ("Unicorn", "Unicorn"),
    "chicken": ("Chicken", "Găină"), "bear": ("Bear", "Urs"), "tiger": ("Tiger", "Tigru"), "giraffe": ("Giraffe", "Girafă"),
    "penguin": ("Penguin", "Pinguin"), "owl": ("Owl", "Bufniță"), "turtle": ("Turtle", "Țestoasă"), "fox": ("Fox", "Vulpe"),
    "zebra": ("Zebra", "Zebră"), "panda": ("Panda", "Panda"), "butterfly": ("Butterfly", "Fluture"), "snail": ("Snail", "Melc"),
}
CHEER = {"en": "You did it! Great job!", "ro": "Bravo! Ce bine!"}
# „Cine se ascunde?” (v2): replicile jocului. „Ascultă!” (extra.json) și finalul (match.json) există deja.
GAME = {
    "en": {"w__hook": "Who's hiding?", "w__ask": "Who says that?", "w__say": "Say it with me!", "w__turn": "Your turn!"},
    "ro": {"w__hook": "Cine se ascunde?", "w__ask": "Cine face așa?", "w__say": "Spune cu mine!", "w__turn": "Acum tu!"},
}


def say(word: str) -> str:
    return f"{word}!"


def build(langs=("en", "ro"), takes: int = 4, only: list[str] | None = None, omni_py: str = "/home/user/omni-venv/bin/python"):
    for lang in langs:
        f = OUT / lang / "words.json"
        tracks = json.loads(f.read_text()) if f.exists() else {}
        todo = {f"w_{s}": say(w[0 if lang == "en" else 1]) for s, w in WORDS.items() if not only or s in only}
        todo["w__cheer"] = CHEER[lang]
        todo.update(GAME[lang])
        todo = {k: t for k, t in todo.items() if not (tracks.get(k, {}).get("text") == t and (OUT / lang / f"{k}.mp3").exists())}
        print(f"{lang}: {len(todo)} replici noi", flush=True)
        if lang == "ro" and todo:
            voice.WHISPER_MODEL = "large-v3-turbo"
            texts = sorted(set(todo.values()))
            lot = [{"text": t, "lang": "ro", "voice": "blup", "seed": 500 + s,
                    "out": f"voices/omni/takes/w_{hashlib.sha1(t.encode()).hexdigest()[:10]}_{s}.wav"} for t in texts for s in range(takes)]
            lf = ROOT / "voices" / "omni" / "lot_words.json"
            lf.write_text(json.dumps(lot, ensure_ascii=False))
            subprocess.run([os.environ.get("OMNI_PY", omni_py), str(ROOT / "studio" / "omni_batch.py"), str(lf)], check=True, cwd=ROOT)
            for t in texts:
                cands = [(kids_voice._judge(ROOT / it["out"], t, False), it["out"]) for it in lot if it["text"] == t]
                score, best = max(cands)
                print(f"„{t}”: {[round(c, 2) for c, _ in cands]} → {best} ({score:.2f})", flush=True)
                shutil.copy(ROOT / best, voice.omni_path(t, "ro"))
                key = hashlib.sha1(f"omni|ro|blup|{t}".encode()).hexdigest()[:12]
                for old in (ROOT / "voices" / "cache").glob(f"v_ro_{key}.*"):
                    old.unlink()
        for k, t in todo.items():
            (OUT / lang / f"{k}.mp3").unlink(missing_ok=True)
            tracks[k] = kids_voice.line(t, lang, k)
            print(f"  {lang} {k}: „{t}” → auzit „{tracks[k].get('heard')}” ({tracks[k].get('match')}) {tracks[k]['duration']}s", flush=True)
        f.write_text(json.dumps(tracks, ensure_ascii=False))


if __name__ == "__main__":
    build(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro"), only=sys.argv[2].split(",") if len(sys.argv) > 2 else None)
