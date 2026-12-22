"""Vocea lui Blup pentru filmele din Blender. Puține cuvinte, spuse vesel. EN: Kokoro; RO: OmniVoice cu vocea lui Blup,
mai multe variante, rămâne cea pe care Whisper o aude cel mai clar. Fiecare film are setul lui de replici: fișierele
remotion/public/kids/v/{lang}/{litera}_*.mp3 și {set}.json (cu amplitudinea și formele gurii).
  python -m studio.kids_slide_voice [en,ro] [culori|amestec|brad|cadou|jucarie|revelion|stranut|contrarii]"""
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
    # „Toboganul culorilor” (blender/tobogan.py)
    "culori": ("c", {
        "en": {"count": "One, two, three!", "whee": "Wheee!", "red": "Red!", "yellow": "Yellow!", "blue": "Blue!", "rainbow": "Rainbow!",
               "wow": "Wow!", "again": "Again!"},
        "ro": {"count": "Un, doi, trei!", "whee": "Iuhuu!", "red": "Roșu!", "yellow": "Galben!", "blue": "Albastru!", "rainbow": "Curcubeu!",
               "wow": "Uau!", "again": "Încă o dată!"}}),
    # „Ce culoare iese?” (blender/amestec.py); „Roșu!” vine din setul „culori”
    "amestec": ("a", {
        "en": {"andyellow": "And yellow!", "ask": "What color does it make?", "orange": "Orange!", "yb": "Yellow and blue!",
               "green": "Green!", "br": "Blue and red!", "guess": "Can you guess?", "purple": "Purple!", "oops": "Oops!"},
        "ro": {"andyellow": "Și galben!", "ask": "Ce culoare iese?", "orange": "Portocaliu!", "yb": "Galben și albastru!",
               "green": "Verde!", "br": "Albastru și roșu!", "guess": "Ghicești?", "purple": "Mov!", "oops": "Hopa!"}}),
    # „Când îl lași pe cel mic să împodobească bradul” (blender/brad.py)
    "brad": ("b", {
        "en": {"gata": "All done!", "opa": "Oh no!", "tada": "Ta-da!"},
        "ro": {"gata": "Gata!", "opa": "Opa!", "tada": "Ta-daa!"}}),
    # „Când îi spui că deschide cadourile abia mâine” (blender/cadou.py)
    "cadou": ("d", {
        "en": {"maine": "Tomorrow?!", "surpriza": "Surprise!"},
        "ro": {"maine": "Mâine?!", "surpriza": "Surpriză!"}}),
    # „Când îi iei cea mai tare jucărie” (blender/jucarie.py); „Uau!” vine din setul „culori”
    "jucarie": ("j", {
        "en": {"cutie": "A box!", "vrum": "Vroom, vroom!"},
        "ro": {"cutie": "O cutie!", "vrum": "Vrum, vrum!"}}),
    # „Când îl lași treaz până la miezul nopții” (blender/revelion.py)
    "revelion": ("r", {
        "en": {"somn": "I'm not sleepy!", "trei": "Three!", "doi": "Two!", "ani": "Happy New Year!"},
        "ro": {"somn": "Nu mi-e somn!", "trei": "Trei!", "doi": "Doi!", "ani": "La mulți ani!"}}),
    # „Blup strănută și îi zboară culoarea” (blender/stranut.py)
    "stranut": ("h", {
        "en": {"ciu": "Achoo!", "unde": "Where's my pink?", "albastru": "Blue?", "galben": "Yellow?", "rosu": "Red?", "nu": "Nope!", "nunu": "No, no, no!", "roz": "I'm pink again!"},
        "ro": {"ciu": "Hapciu!", "unde": "Unde-i culoarea mea?", "albastru": "Albastru?", "galben": "Galben?", "rosu": "Roșu?", "nu": "Nu!", "nunu": "Nu, nu, nu!", "roz": "Sunt iar roz!"}}),
    # „Care e contrariul?” (blender/contrarii.py)
    "contrarii": ("o", {
        "en": {"mare": "Big!", "intreb": "What's the opposite?", "mic": "Small!", "cald": "Hot!", "rece": "Cold!", "sus": "Up!", "jos": "Down!", "da": "Yes!", "nu": "No!"},
        "ro": {"mare": "Mare!", "intreb": "Care e contrariul?", "mic": "Mic!", "cald": "Cald!", "rece": "Rece!", "sus": "Sus!", "jos": "Jos!", "da": "Da!", "nu": "Nu!"}}),
}


def build(langs=("en", "ro"), film: str = "culori", takes: int = 4, omni_py: str = "/home/user/omni-venv/bin/python"):
    pre, lines = LINES[film]
    for lang in langs:
        f = OUT / lang / f"{film}.json"
        tracks = json.loads(f.read_text()) if f.exists() else {}
        todo = {k: t for k, t in lines[lang].items() if not (tracks.get(k, {}).get("text") == t and (OUT / lang / f"{pre}_{k}.mp3").exists())}
        print(f"{lang}: {len(todo)} replici noi", flush=True)
        if lang == "ro" and todo:
            voice.WHISPER_MODEL = "large-v3-turbo"
            lot = [{"text": t, "lang": "ro", "voice": "blup", "seed": 900 + s,
                    "out": f"voices/omni/takes/c_{hashlib.sha1(t.encode()).hexdigest()[:10]}_{s}.wav"} for t in todo.values() for s in range(takes)]
            lf = ROOT / "voices" / "omni" / f"lot_{film}.json"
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
            (OUT / lang / f"{pre}_{k}.mp3").unlink(missing_ok=True)
            tracks[k] = kids_voice.line(t, lang, f"{pre}_{k}")
            print(f"  {lang} {k}: „{t}” → auzit „{tracks[k].get('heard')}” ({tracks[k].get('match')}) {tracks[k]['duration']}s", flush=True)
        f.write_text(json.dumps(tracks, ensure_ascii=False))


if __name__ == "__main__":
    build(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro"), sys.argv[2] if len(sys.argv) > 2 else "culori")
