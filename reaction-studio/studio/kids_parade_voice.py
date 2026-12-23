"""Vocea lui Blup pentru formatul „10 prieteni cu Blup” (parada de personaje 3D, ca la conturile care cresc cel mai
repede): fraza de început pe categorie, numele („E o vacă!”) și sunetul („Muuuu!”) fiecărui prieten și întrebarea de
final. Numele și sunetele care există deja (tracks.json, din banca de obiecte) se refolosesc; aici se generează doar
ce lipsește, în remotion/public/kids/v/{lang}/parade.json.
EN: Kokoro, RO: OmniVoice cu vocea lui Blup (mai multe variante; rămâne cea pe care Whisper o aude cel mai clar).

  python -m studio.kids_parade_voice            # EN + RO
  python -m studio.kids_parade_voice ro         # doar RO
  python -m studio.kids_parade_voice ro legume  # doar RO, doar legumele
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

# categoriile: fundalul, prietenii (cheia desenului → cheia vocii din banca de obiecte), titlul și fraza de început
CATS = {
    "ferma": {"items": [("cow", "cow"), ("pig", "pig"), ("sheep", "sheep"), ("horse", "horse"), ("chicken", "chicken"),
                        ("duck", "duck"), ("goat", "goat"), ("dog", "dog"), ("cat", "cat"), ("rabbit", "rabbit")],
              "title": {"en": "FARM ANIMALS", "ro": "ANIMALE DE LA FERMĂ"},
              "intro": {"en": "Let's meet ten farm friends!", "ro": "Hai să cunoaștem zece prieteni de la fermă!"}},
    "livada": {"items": [("apple", "red-apple"), ("banana", "banana"), ("orange", "orange"), ("strawberry", "strawberry"),
                         ("grapes", "grapes"), ("watermelon", "watermelon"), ("pineapple", "pineapple"), ("pear", "pear"),
                         ("cherries", "cherries"), ("lemon", "lemon")],
               "title": {"en": "FRUITS", "ro": "FRUCTE"},
               "intro": {"en": "Let's meet ten yummy fruits!", "ro": "Hai să cunoaștem zece fructe gustoase!"}},
    "jungla": {"items": [("lion", "lion"), ("elephant", "elephant"), ("giraffe", "giraffe"), ("zebra", "zebra"),
                         ("monkey", "monkey"), ("tiger", "tiger"), ("bear", "bear"), ("hippo", "hippopotamus"),
                         ("panda", "panda"), ("crocodile", "crocodile")],
               "title": {"en": "WILD ANIMALS", "ro": "ANIMALE SĂLBATICE"},
               "intro": {"en": "Let's meet ten wild animals!", "ro": "Hai să cunoaștem zece animale sălbatice!"}},
    "mare": {"items": [("fish", "fish"), ("dolphin", "dolphin"), ("octopus", "octopus"), ("crab", "crab"),
                       ("turtle", "turtle"), ("whale", "spouting-whale"), ("starfish", "starfish"), ("seahorse", "seahorse"),
                       ("jellyfish", "jellyfish"), ("shark", "shark")],
             "title": {"en": "SEA ANIMALS", "ro": "ANIMALE DIN MARE"},
             "intro": {"en": "Let's meet ten sea animals!", "ro": "Hai să cunoaștem zece animale din mare!"}},
    "legume": {"items": [("carrot", "carrot"), ("tomato", "tomato"), ("broccoli", "broccoli"), ("corn", "ear-of-corn"),
                         ("potato", "potato"), ("cucumber", "cucumber"), ("pepper", "pepper"), ("eggplant", "eggplant"),
                         ("pumpkin", "pumpkin"), ("peas", "peas")],
               "title": {"en": "VEGETABLES", "ro": "LEGUME"},
               "intro": {"en": "Let's meet ten yummy vegetables!", "ro": "Hai să cunoaștem zece legume gustoase!"}},
    "vehicule": {"items": [("fire-engine", "fire-engine"), ("police-car", "police-car"), ("ambulance", "ambulance"),
                           ("bus", "bus"), ("tractor", "tractor"), ("locomotive", "locomotive"), ("airplane", "airplane"),
                           ("helicopter", "helicopter"), ("sailboat", "sailboat"), ("bicycle", "bicycle")],
                 "title": {"en": "VEHICLES", "ro": "MIJLOACE DE TRANSPORT"},
                 "intro": {"en": "Let's meet ten cool vehicles!", "ro": "Hai să cunoaștem zece mijloace de transport!"}},
    "pasari": {"items": [("owl", "owl"), ("parrot", "parrot"), ("penguin", "penguin"), ("flamingo", "flamingo"),
                         ("rooster", "rooster"), ("eagle", "eagle"), ("swan", "swan"), ("peacock", "peacock"),
                         ("toucan", "toucan"), ("ostrich", "ostrich")],
               "title": {"en": "BIRDS", "ro": "PĂSĂRI"},
               "intro": {"en": "Let's meet ten pretty birds!", "ro": "Hai să cunoaștem zece păsări frumoase!"}},
}
# prietenii care nu sunt în banca de obiecte: numele afișat, fraza și sunetul
NEW = {
    "sheep": {"en": ("sheep", "It's a sheep!", "Baa, baa!"), "ro": ("oaie", "E o oaie!", "Beee, beee!")},
    "goat": {"en": ("goat", "It's a goat!", "Maa, maa!"), "ro": ("capră", "E o capră!", "Meee, meee!")},
    "orange": {"en": ("orange", "It's an orange!", None), "ro": ("portocală", "E o portocală!", None)},
    "fish": {"en": ("fish", "It's a fish!", None), "ro": ("pește", "E un pește!", None)},
    "starfish": {"en": ("starfish", "It's a starfish!", None), "ro": ("stea de mare", "E o stea de mare!", None)},
    "seahorse": {"en": ("seahorse", "It's a seahorse!", None), "ro": ("căluț de mare", "E un căluț de mare!", None)},
    "jellyfish": {"en": ("jellyfish", "It's a jellyfish!", None), "ro": ("meduză", "E o meduză!", None)},
    "potato": {"en": ("potato", "It's a potato!", None), "ro": ("cartof", "E un cartof!", None)},
    "cucumber": {"en": ("cucumber", "It's a cucumber!", None), "ro": ("castravete", "E un castravete!", None)},
    "pepper": {"en": ("pepper", "It's a pepper!", None), "ro": ("ardei", "E un ardei!", None)},
    "eggplant": {"en": ("eggplant", "It's an eggplant!", None), "ro": ("vânătă", "E o vânătă!", None)},
    "pumpkin": {"en": ("pumpkin", "It's a pumpkin!", None), "ro": ("dovleac", "E un dovleac!", None)},
    "peas": {"en": ("peas", "They're peas!", None), "ro": ("mazăre", "E mazăre!", None)},
    "eagle": {"en": ("eagle", "It's an eagle!", None), "ro": ("vultur", "E un vultur!", None)},
    "swan": {"en": ("swan", "It's a swan!", None), "ro": ("lebădă", "E o lebădă!", None)},
    "peacock": {"en": ("peacock", "It's a peacock!", None), "ro": ("păun", "E un păun!", None)},
    "toucan": {"en": ("toucan", "It's a toucan!", None), "ro": ("tucan", "E un tucan!", None)},
    "hummingbird": {"en": ("hummingbird", "It's a hummingbird!", None), "ro": ("colibri", "E un colibri!", None)},
    # colibri a ieșit mereu fără ciocul lung (sau cu două ciocuri): struțul are o siluetă pe care modelul o nimerește
    "ostrich": {"en": ("ostrich", "It's an ostrich!", None), "ro": ("struț", "E un struț!", None)},
}
# sunetele prietenilor din banca de obiecte care n-au încă unul (maimuța, crocodilul)
SOUNDS = {
    "monkey": {"en": "Ooh-ooh, ah-ah!", "ro": "U-u-u, a-a-a!"},
    "crocodile": {"en": "Snap, snap!", "ro": "Hap, hap!"},
}
# „p_q_*”: întrebarea de dinainte de nume, cât prietenul vine pe cărare (copilul ghicește, apoi Blup spune „E o vacă!”)
FIXED = {
    "en": {"p_fav": "Which one is your favorite?", "p_bye": "Bye-bye!", "p_q_who": "Who's coming?", "p_q_what": "What's this?"},
    "ro": {"p_fav": "Care ți-a plăcut cel mai mult?", "p_bye": "Pa-pa!", "p_q_who": "Cine vine?", "p_q_what": "Ce e asta?"},
}


def wanted(lang: str, cats=None) -> dict[str, str]:
    """Replicile formatului care nu există încă în banca de obiecte (cheie → text); `cats` = doar acele categorii."""
    base = json.loads((OUT / lang / "tracks.json").read_text())
    want = dict(FIXED[lang])
    for cat, c in CATS.items():
        if cats and cat not in cats:
            continue
        want[f"p_intro_{cat}"] = c["intro"][lang]
        for _, slug in c["items"]:
            if f"n_{slug}" not in base and slug in NEW:
                want[f"n_{slug}"] = NEW[slug][lang][1]
            if f"s_{slug}" not in base and slug in NEW and NEW[slug][lang][2]:
                want[f"s_{slug}"] = NEW[slug][lang][2]
            if f"s_{slug}" not in base and slug in SOUNDS:
                want[f"s_{slug}"] = SOUNDS[slug][lang]
    return want


def build(langs=("en", "ro"), takes: int = 3, omni_py: str = "/home/user/omni-venv/bin/python", cats=None):
    for lang in langs:
        f = OUT / lang / "parade.json"
        tracks = json.loads(f.read_text()) if f.exists() else {}
        todo = {k: t for k, t in wanted(lang, cats).items()
                if not (tracks.get(k, {}).get("text") == t and (OUT / lang / f"{k}.mp3").exists())}
        print(f"{lang}: {len(todo)} replici noi", flush=True)
        if lang == "ro" and todo:
            voice.WHISPER_MODEL = "large-v3-turbo"
            texts = sorted(set(todo.values()))
            lot = [{"text": t, "lang": "ro", "voice": "blup", "seed": 700 + s,
                    "out": f"voices/omni/takes/p_{hashlib.sha1(t.encode()).hexdigest()[:10]}_{s}.wav"}
                   for t in texts for s in range(takes)]
            lf = ROOT / "voices" / "omni" / "lot_parade.json"
            lf.write_text(json.dumps(lot, ensure_ascii=False))
            subprocess.run([os.environ.get("OMNI_PY", omni_py), str(ROOT / "studio" / "omni_batch.py"), str(lf)],
                           check=True, cwd=ROOT)
            for t in texts:
                sound = not any(k.startswith(("n_", "p_")) for k, v in todo.items() if v == t)
                cands = [(kids_voice._judge(ROOT / it["out"], t, sound), it["out"]) for it in lot if it["text"] == t]
                score, best = max(cands)
                print(f"„{t}”: {[round(c, 2) for c, _ in cands]} → {best} ({score:.2f})", flush=True)
                shutil.copy(ROOT / best, voice.omni_path(t, "ro"))
                key = hashlib.sha1(f"omni|ro|blup|{t}".encode()).hexdigest()[:12]
                for old in (ROOT / "voices" / "cache").glob(f"v_ro_{key}.*"):
                    old.unlink()
        for k, t in todo.items():
            (OUT / lang / f"{k}.mp3").unlink(missing_ok=True)
            tracks[k] = kids_voice.line(t, lang, k)
            print(f"  {lang} {k}: „{t}” → auzit „{tracks[k].get('heard')}” ({tracks[k].get('match')}) "
                  f"{tracks[k]['duration']}s", flush=True)
        f.write_text(json.dumps(tracks, ensure_ascii=False))


if __name__ == "__main__":
    # python -m studio.kids_parade_voice ro legume   → doar vocile RO ale legumelor
    build(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro"),
          cats=tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else None)
