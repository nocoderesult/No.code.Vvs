"""Vocea lui Blup pentru „Toboganul culorilor” (clipul făcut în Blender: blender/tobogan.py). Puține cuvinte, spuse
vesel: numărătoarea, chiuitul pe tobogan, culorile, „Încă o dată!”. EN: Kokoro; RO: OmniVoice cu vocea lui Blup, mai
multe variante, rămâne cea pe care Whisper o aude cel mai clar. Rezultat: remotion/public/kids/v/{lang}/c_*.mp3 și
culori.json (cu amplitudinea și formele gurii).
  python -m studio.kids_slide_voice [en,ro]"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys

from . import kids_voice, voice
from .kids_voice import OUT, ROOT

LINES = {
    "en": {"count": "One, two, three!", "whee": "Wheee!", "red": "Red!", "yellow": "Yellow!", "blue": "Blue!", "rainbow": "Rainbow!",
           "wow": "Wow!", "again": "Again!"},
    "ro": {"count": "Un, doi, trei!", "whee": "Iuhuu!", "red": "Roșu!", "yellow": "Galben!", "blue": "Albastru!", "rainbow": "Curcubeu!",
           "wow": "Uau!", "again": "Încă o dată!"},
}


def build(langs=("en", "ro"), takes: int = 4, omni_py: str = "/home/user/omni-venv/bin/python"):
    for lang in langs:
        f = OUT / lang / "culori.json"
        tracks = json.loads(f.read_text()) if f.exists() else {}
        todo = {k: t for k, t in LINES[lang].items() if not (tracks.get(k, {}).get("text") == t and (OUT / lang / f"c_{k}.mp3").exists())}
        print(f"{lang}: {len(todo)} replici noi", flush=True)
        if lang == "ro" and todo:
            voice.WHISPER_MODEL = "large-v3-turbo"
            lot = [{"text": t, "lang": "ro", "voice": "blup", "seed": 900 + s,
                    "out": f"voices/omni/takes/c_{hashlib.sha1(t.encode()).hexdigest()[:10]}_{s}.wav"} for t in todo.values() for s in range(takes)]
            lf = ROOT / "voices" / "omni" / "lot_culori.json"
            lf.write_text(json.dumps(lot, ensure_ascii=False))
            subprocess.run([os.environ.get("OMNI_PY", omni_py), str(ROOT / "studio" / "omni_batch.py"), str(lf)], check=True, cwd=ROOT)
            for t in todo.values():
                cands = [(kids_voice._judge(ROOT / it["out"], t, False), it["out"]) for it in lot if it["text"] == t]
                score, best = max(cands)
                print(f"„{t}”: {[round(c, 2) for c, _ in cands]} → {best} ({score:.2f})", flush=True)
                shutil.copy(ROOT / best, voice.omni_path(t, "ro"))
                key = hashlib.sha1(f"omni|ro|blup|{t}".encode()).hexdigest()[:12]
                for old in (ROOT / "voices" / "cache").glob(f"v_ro_{key}.*"):
                    old.unlink()
        for k, t in todo.items():
            (OUT / lang / f"c_{k}.mp3").unlink(missing_ok=True)
            tracks[k] = kids_voice.line(t, lang, f"c_{k}")
            print(f"  {lang} {k}: „{t}” → auzit „{tracks[k].get('heard')}” ({tracks[k].get('match')}) {tracks[k]['duration']}s", flush=True)
        f.write_text(json.dumps(tracks, ensure_ascii=False))


if __name__ == "__main__":
    build(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro"))
