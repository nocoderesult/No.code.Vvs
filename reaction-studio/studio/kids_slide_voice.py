"""Vocea lui Blup pentru filmele din Blender. Puține cuvinte, spuse vesel. EN: Kokoro; RO: OmniVoice cu vocea lui Blup,
mai multe variante, rămâne cea pe care Whisper o aude cel mai clar. Fiecare film are setul lui de replici: fișierele
remotion/public/kids/v/{lang}/{litera}_*.mp3 și {set}.json (cu amplitudinea și formele gurii).
  python -m studio.kids_slide_voice [en,ro] [culori|amestec|brad|cadou|jucarie|revelion|stranut|contrarii|ploaie|ascuns|numere|baie|forme|trezi|clipit|dans|cine|salut]"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import wave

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
    # „Apără-l pe Blup! Pune degetul aici” (blender/ploaie.py); culorile și „Încă o dată!” vin din setul „culori”
    "ploaie": ("u", {
        "en": {"ajutor": "Help!", "deget": "Put your finger here!", "toate": "All of them!", "multumesc": "Thank you!", "ridica": "Now lift your finger!"},
        "ro": {"ajutor": "Ajutor!", "deget": "Pune degetul aici!", "toate": "Toate deodată!", "multumesc": "Mulțumesc!", "ridica": "Acum ridică degetul!"}}),
    # „Îl găsești pe Blup?” (blender/ascuns.py); chicotitul e același în ambele limbi
    "ascuns": ("f", {
        "en": {"gasesti": "Can you find me?", "capsuna": "Strawberry!", "portocala": "Orange!", "pepene": "Watermelon!", "siacum": "And now?", "aici": "Right here!"},
        "ro": {"gasesti": "Mă găsești?", "capsuna": "Căpșună!", "portocala": "Portocală!", "pepene": "Pepene!", "siacum": "Și acum?", "aici": "Aici sunt!", "hihi": "Hi hi hi hi!"}}),
    # „Când îi spui «noapte bună» și închizi ușa” (blender/pat.py): numărătoarea până la zece; bună și pentru alte filme
    "numere": ("n", {
        "en": {"1": "One!", "2": "Two!", "3": "Three!", "4": "Four!", "5": "Five!", "6": "Six!", "7": "Seven!", "8": "Eight!", "9": "Nine!", "10": "Ten!"},
        "ro": {"1": "Unu!", "2": "Doi!", "3": "Trei!", "4": "Patru!", "5": "Cinci!", "6": "Șase!", "7": "Șapte!", "8": "Opt!", "9": "Nouă!", "10": "Zece!"}}),
    # „Nu vreau la baie!” (blender/cada.py): replicile de bază; glasul celui mic și al uriașului le face studio/kids_film_cada.py
    "baie": ("w", {
        "en": {"nubaie": "I don't want a bath!", "place": "I love it!", "maivreau": "I want more!", "maimai": "More! More! More!", "iesi": "Time to get out!", "nuies": "I don't want to get out!", "vii": "Are you coming in?"},
        "ro": {"nubaie": "Nu vreau la baie!", "place": "Îmi place!", "maivreau": "Mai vreau!", "maimai": "Mai! Mai! Mai!", "iesi": "Gata! Ieși!", "nuies": "Nu vreau să ies!", "vii": "Intri și tu?"}}),
    # „Zidul cu forme” (blender/zid.py); formele sunt bune și pentru alte episoade
    "forme": ("z", {
        "en": {"ce": "What shape?", "patrat": "Square!", "dar": "This one?", "triunghi": "Triangle!", "si": "And this?", "inima": "Heart!", "cerc": "Circle!", "sieu": "And me?!"},
        "ro": {"ce": "Ce formă e?", "patrat": "Pătrat!", "dar": "Dar asta?", "triunghi": "Triunghi!", "si": "Și asta?", "inima": "Inimă!", "cerc": "Cerc!", "sieu": "Și eu?!"}}),
    # „Zidul cu forme 2” (blender/zid2.py), episod făcut doar pentru contul englez; „And this?” vine din „forme”
    "forme2": ("zz", {
        "en": {"romb": "Diamond!", "ceurmeaza": "What's next?", "oval": "Oval!", "dreptunghi": "Rectangle!", "faraforma": "Oh no! There's no shape!",
               "romb2": "Diamond?", "oval2": "Oval?", "dreptunghi2": "Rectangle?!", "ceforma": "What shape is this?", "eblup": "It's Blup!"}}),
    # „Nu-l trezi pe Blup!” (blender/trezi.py); culorile vin din „culori” și „amestec”, „Și asta?” și „Dar asta?” din „forme”
    "trezi": ("y", {
        "en": {"ceculoare": "What color is it?"},
        "ro": {"ceculoare": "Ce culoare e?"}}),
    # „Nu clipi!” (blender/clipit.py); numărătoarea vine din „numere”
    "clipit": ("i", {
        "en": {"nuclipi": "Don't blink!", "amclipit": "I blinked!", "castigat": "Did I win?"},
        "ro": {"nuclipi": "Nu clipi!", "amclipit": "Am clipit!", "castigat": "Am câștigat?"}}),
    # „Când se oprește muzica” (blender/dans.py); culorile și întrebările vin din „culori”, „amestec” și „trezi”
    "dans": ("t", {
        "en": {"candstop": "When I say stop, don't move!", "stop": "Stop!", "randul": "My turn!", "buline": "Polka dots!"},
        "ro": {"candstop": "Când zic stop, nu te miști!", "stop": "Stop!", "randul": "E rândul meu!", "buline": "Buline!"}}),
    # „Cine a mâncat căpșuna?” (blender/cine.py); „Și acum?” vine din „ascuns”
    "cine": ("g", {
        "en": {"uite": "Look closely!", "lipseste": "What's missing?", "ecapsuna": "The strawberry!", "eportocala": "The orange!",
               "epepenele": "The watermelon!", "nueu": "Not me!"},
        "ro": {"uite": "Uită-te bine!", "lipseste": "Ce lipsește?", "ecapsuna": "Căpșuna!", "eportocala": "Portocala!",
               "epepenele": "Pepenele!", "nueu": "Nu eu!"}}),
    # „Nu lăsa turnul să cadă!” (blender/turn.py): culorile vin din seturile „culori” și „amestec”
    "turn": ("l", {
        "en": {"sufla1": "Blow it away!", "sufla2": "One more time!"},
        "ro": {"sufla1": "Suflă!", "sufla2": "Mai tare!"}}),
    # „Nu-i lăsa să se îmbrățișeze!” (blender/strans.py): „Portocaliu!”, „Mov!” și „Hopa!” vin din „amestec”
    "strans": ("q", {
        "en": {"rg": "Red and yellow!", "rb": "Red and blue!", "toti": "Group hug!", "care": "Which one is Blup?", "eu": "I'm Blup!"},
        "ro": {"rg": "Roșu și galben!", "rb": "Roșu și albastru!", "toti": "Toți odată!", "care": "Care e Blup?", "eu": "Eu sunt Blup!"}}),
    # „Cioc-cioc! Cine e?” (blender/usa.py): întâi se întreabă, apoi se deschide
    "usa": ("v", {
        "en": {"cine": "Who's there?", "pisica": "A cat!", "miau": "Meow!", "iepure": "A bunny!", "nimeni": "Nobody?", "eu": "It's me!", "elefant": "An elephant!"},
        "ro": {"cine": "Cine e?", "pisica": "Pisica!", "miau": "Miau!", "iepure": "Iepurașul!", "nimeni": "Nimeni?", "eu": "Eu!", "elefant": "Elefantul!"}}),
    # „Pisica face MUUU?!” (blender/sunete.py): „Nu!” vine din „contrarii”, glasurile animalelor din „tracks” (s_cat, s_dog, s_cow)
    "sunete": ("x", {
        "en": {"p_face": "The cat says…", "c_face": "The dog says…", "v_face": "The cow says…", "si_blup": "And Blup?", "blup": "Blup!"},
        "ro": {"p_face": "Pisica face…", "c_face": "Câinele face…", "v_face": "Vaca face…", "si_blup": "Și Blup?", "blup": "Blup!"}}),
    # „Ce lipsește?” (blender/magie.py): „Ce lipsește?” vine din „cine”, „Și acum?” din „ascuns”. „Gura!” și „Dispari!” singure sunt vorbe urâte în română,
    # de aceea „Gurița!” și „dispare Blup!” (docs/GRESELI.md, 4.27)
    "magie": ("ma", {
        "en": {"gura": "His mouth!", "abra": "Abracadabra!", "bravo": "Bravo!", "maini": "His hands!", "dispare": "And now… Blup disappears!", "unde": "Where's Blup?", "spate": "Behind you!", "bau": "Peekaboo!"},
        "ro": {"gura": "Gurița!", "abra": "Abracadabra!", "bravo": "Bravo!", "maini": "Mânuțele!", "dispare": "Și acum… dispare Blup!", "unde": "Unde e Blup?", "spate": "În spate!", "bau": "Bau!"}}),
    # „Când îl îmbraci de iarnă” (blender/imbraca.py), episod făcut doar pentru contul românesc: fiecare haină își spune numele. „Gata!” vine din „brad”,
    # „Ce lipsește?” din „cine”
    # „Cine face MUUU?” (studio/kids_cine_face.py): numele animalelor ca răspuns, cu articol; „Pisica!” și „Elefantul!” vin din setul „usa”
    "cineface": ("fa", {
        "en": {},
        "ro": {"cow": "Vaca!", "dog": "Câinele!", "duck": "Rața!", "pig": "Purcelușul!", "horse": "Calul!", "chicken": "Găina!", "lion": "Leul!"}}),
    "haine": ("ha", {
        "ro": {"sosete": "Șosetele!", "pulover": "Puloverul!", "cizme": "Cizmele!", "geaca": "Geaca!", "fular": "Fularul!", "caciula": "Căciula!",
               "manusi": "Mănușile!", "vreaubaie": "Vreau la baie!", "iar": "Iar?!"}}),
    # deschiderea clipului lung „Crăciunul lui Blup” (blender/salut.py)
    "salut": ("k", {
        "en": {"craciun": "Merry Christmas!"},
        "ro": {"craciun": "Crăciun fericit!"}}),
}


# Kokoro spune prost un cuvânt scurt rostit singur („Up!” se aude „happy”, „Hot!” se aude „heart”): îl tăiem din capătul unei
# propoziții scurte, unde sună firesc, și păstrăm varianta pe care Whisper o aude exact
FRAZE = {("contrarii", "en"): {"sus": ("Going up!", "We go up!"), "mic": ("It is so small!", "I am small!"), "cald": ("Very hot!", "It is so hot!")}}


def din_fraza(text: str, fraze: tuple[str, ...], key: str, lang: str = "en") -> dict:
    """Replica `text`, tăiată din propozițiile `fraze` (se termină cu ea). Aceeași formă ca la kids_voice.line."""
    import numpy as np

    sr, best = voice.SR, (-1.0, 0.0, None, "")
    for fr in fraze:
        for viteza in (.75, .92):
            x = voice._trim(voice._kokoro_synth(fr, speed=viteza))
            w = voice._whisper_words(x, lang)
            if len(w) < 2:
                continue
            q, t = np.convolve(np.abs(x), np.ones(300) / 300, "same"), w[-1]["start"]
            a = int(max(0, t - .09) * sr)
            y = x[a + int(np.argmin(q[a:int((t + .05) * sr)])):].copy()
            n = min(len(y), 130)
            y[:n] *= np.linspace(0, 1, n)
            y = np.concatenate([np.zeros(int(.04 * sr)), voice._trim(y) / np.abs(y).max() * .89, np.zeros(int(.12 * sr))]).astype(np.float32)
            heard = voice._whisper_words(y, lang)
            auzit = " ".join(h["text"] for h in heard)
            scor = 1.0 if voice._norm(auzit) == voice._norm(text) else voice._align(text, heard, len(y) / sr)[1] * .5
            print(f"    „{fr}” ×{viteza}: „{auzit}” ({scor:.2f}, {len(y) / sr:.2f} s)", flush=True)
            best = max(best, (scor, len(y) / sr, y, auzit), key=lambda b: b[:2])
    scor, dur, y, auzit = best
    if y is None or scor < 1:
        raise RuntimeError(f"„{text}”: nicio variantă tăiată din propoziție nu se aude exact („{auzit}”): încearcă alte propoziții")
    tare = np.flatnonzero(np.convolve(np.abs(y), np.ones(441) / 441, "same") > .06 * np.abs(y).max())
    words = [{"text": text, "start": round(tare[0] / sr, 3), "end": round(tare[-1] / sr, 3)}]
    wav, dst = ROOT / "voices" / "cache" / f"taiat_{lang}_{key}.wav", OUT / lang / f"{key}.mp3"
    wav.parent.mkdir(parents=True, exist_ok=True)
    voice._write_wav(wav, y)
    ton = kids_voice.PITCH[lang]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"rubberband=pitch={ton}:formant=preserved,volume=1.15", "-ac", "1", "-b:a", "96k", str(dst)], check=True)
    return {"audio": f"kids/v/{lang}/{key}.mp3", "duration": round(dur, 3), "engine": kids_voice.ENGINE[lang][0], "text": text, "lang": lang, "words": words,
            "visemes": voice._visemes(words, []), "amp": voice._amp(y), "events": [], "heard": auzit, "match": round(scor, 2)}


def curat(amp, sec: float, text: str) -> tuple[float, float, float]:
    """Cum e spusă o replică: (cât întârzie vocea, cea mai lungă pauză dinăuntru, cadrul de timp în care se termină), în secunde.
    Pauza de după o virgulă sau un punct dinăuntrul replicii nu se pune la socoteală (docs/GRESELI.md, 4.20)."""
    import numpy as np

    a = np.asarray(amp, float)
    on, dt = np.flatnonzero(a > .10 * a.max()), sec / len(a)
    gol = float((np.diff(on).max() - 1) * dt) if len(on) > 1 and not re.search(r"[,.!?…:;–-]\s", text) else 0.0
    return float(on[0] * dt), gol, float((on[-1] + 1) * dt)


def alege(cands: list[tuple[float, str]], text: str) -> tuple[float, str]:
    """Dintre variantele auzite la fel de bine, cea spusă dintr-o bucată: fără oftat la început, fără pauză în mijloc, cu vocea cea mai
    lungă (se înțelege mai ușor). `max` lua ultima variantă la egalitate, oricum era spusă."""
    top = max(c for c, _ in cands)

    def nota(it):
        import numpy as np

        with wave.open(str(ROOT / it[1])) as w:
            sr, y = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1)
        k = int(.02 * sr)
        amp = np.sqrt((y[:len(y) // k * k].reshape(-1, k) ** 2).mean(1))
        lead, gol, fine = curat(amp, len(amp) * .02, text)
        return -round(max(0, lead - .30) + max(0, gol - .25), 2), fine - lead
    return max((c for c in cands if c[0] >= top - .02), key=nota)


# strigături pe care vocea engleză nu le spune bine (docs/GRESELI.md, 4.15): de două ori s-a pierdut timp cu ele
GRELE = {"en": ("uh-oh", "uh oh", "yaay", "yaaay")}


def build(langs=("en", "ro"), film: str = "culori", takes: int = 4, omni_py: str = "/home/user/omni-venv/bin/python"):
    pre, lines = LINES[film]
    for lang in langs:
        f = OUT / lang / f"{film}.json"
        tracks = json.loads(f.read_text()) if f.exists() else {}
        todo = {k: t for k, t in lines[lang].items() if not (tracks.get(k, {}).get("text") == t and (OUT / lang / f"{pre}_{k}.mp3").exists())}
        print(f"{lang}: {len(todo)} replici noi", flush=True)
        if rele := [t for k, t in todo.items() if any(w in t.lower() for w in GRELE.get(lang, ())) and not FRAZE.get((film, lang), {}).get(k)]:
            raise SystemExit(f"{lang}: {rele}: vocea nu le spune bine; alege altă expresie („Oh no!”, „Hooray!”) sau tai-o dintr-o frază (FRAZE)")
        if lang == "ro" and todo:
            voice.WHISPER_MODEL = "large-v3-turbo"
            lot = [{"text": t, "lang": "ro", "voice": "blup", "seed": 900 + s,
                    "out": f"voices/omni/takes/c_{hashlib.sha1(t.encode()).hexdigest()[:10]}_{s}.wav"} for t in todo.values() for s in range(takes)]
            lf = ROOT / "voices" / "omni" / f"lot_{film}.json"
            lf.write_text(json.dumps(lot, ensure_ascii=False))
            subprocess.run([os.environ.get("OMNI_PY", omni_py), str(ROOT / "studio" / "omni_batch.py"), str(lf)], check=True, cwd=ROOT)
            for t in todo.values():
                cands = [(kids_voice._judge(ROOT / it["out"], t, False), it["out"]) for it in lot if it["text"] == t]
                score, best = alege(cands, t)
                print(f"„{t}”: {[round(c, 2) for c, _ in cands]} → {best} ({score:.2f})", flush=True)
                shutil.copy(ROOT / best, voice.omni_path(t, "ro"))
                key = hashlib.sha1(f"omni|ro|blup|{t}".encode()).hexdigest()[:12]
                for old in (ROOT / "voices" / "cache").glob(f"v_ro_{key}.*"):
                    old.unlink()
        for k, t in todo.items():
            (OUT / lang / f"{pre}_{k}.mp3").unlink(missing_ok=True)
            fraze = FRAZE.get((film, lang), {}).get(k)
            if fraze:
                voice.WHISPER_MODEL, voice._whisper = "large-v3-turbo", None if voice.WHISPER_MODEL != "large-v3-turbo" else voice._whisper
            tracks[k] = din_fraza(t, fraze, f"{pre}_{k}", lang) if fraze else kids_voice.line(t, lang, f"{pre}_{k}")
            print(f"  {lang} {k}: „{t}” → auzit „{tracks[k].get('heard')}” ({tracks[k].get('match')}) {tracks[k]['duration']}s", flush=True)
        f.write_text(json.dumps(tracks, ensure_ascii=False))


if __name__ == "__main__":
    build(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro"), sys.argv[2] if len(sys.argv) > 2 else "culori")
