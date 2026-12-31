"""„Cine face MUUU?”: episodul pe care robotul îl face singur când nu mai e niciun film nou, montat ca filmele din Blender.

- De ce: fără film nou, robotul ar fi postat iar același clip, cu alt titlu. Copia unui clip vechi de o zi aproape nu mai e arătată
  (docs/KNOWHOW.md, 30 dec. 2026), iar „Cine se ascunde?” (studio/kids_words.py) avea primul răspuns abia la secunda 5 și 46 de secunde.
- Cum curge: glasul se aude din primul cadru, titlul e deja scris, ceasul numără 3-2-1 și animalul sare din tufiș la secunda 2. Trei
  animale, altele pe fiecare cont, apoi o păcăleală: ultimul tufiș face ca primul animal, dar el e deja lângă Blup; sare afară „cel mic”.
  La final intră toți înapoi în tufiș, iar „Cine se ascunde?” se leagă de primul cadru.
- Momentele sunt mereu aceleași, pe bătăile muzicii (120 pe minut), deci muzica și zgomotele sunt gata făcute, scrise exact pe imagine
  (studio/kids_cine_face_muzica.py → kids/music/cine_face.mp3). La fiecare episod se schimbă doar animalele, glasurile și scrisul.
- Imaginea: compoziția CineFace3D (remotion/src/kids/three/CineFace3D.tsx), fără text și fără sunet. Scrisul, plăcuța lecției și ceasul se
  pun aici, cu aceleași module ca la filme (kids_scris, kids_lectii, kids_ceas). Merge pe GitHub: doar numpy, Pillow și ffmpeg.

  python -m studio.kids_cine_face ro               # un episod nou
  python -m studio.kids_cine_face ro cow,cat,duck  # cu animalele astea"""
from __future__ import annotations

import datetime as dt
import json
import random
import subprocess
import wave
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image

from . import kids_ceas, kids_lectii, kids_match, kids_texts
from . import kids_scris as T
from .kids_tarie import filtru as tarie

PUB, OUT, STATE = kids_match.PUB, kids_match.OUT, kids_match.STATE
W, H, FPS, BAT, SR = 1080, 1920, 30, 15, 44100  # BAT = cadre pe bătaie
SERIES, COMP, MUZICA = "cineface", "CineFace3D", "kids/music/cine_face.mp3"

# ---------------------------------------------------------------- animalele: numele ca răspuns și cum se scrie glasul
NUME = {
    "cow": ("Vaca", "Cow"), "dog": ("Câinele", "Dog"), "cat": ("Pisica", "Cat"), "duck": ("Rața", "Duck"), "pig": ("Purcelușul", "Pig"),
    "horse": ("Calul", "Horse"), "chicken": ("Găina", "Chicken"), "lion": ("Leul", "Lion"), "elephant": ("Elefantul", "Elephant"),
}
GLAS = {
    "cow": ("MUUU", "MOO"), "dog": ("HAM, HAM", "WOOF, WOOF"), "cat": ("MIAU", "MEOW"), "duck": ("MAC, MAC", "QUACK, QUACK"),
    "pig": ("OINC, OINC", "OINK, OINK"), "horse": ("IHAHA", "NEIGH"), "chicken": ("COTCODAC", "CLUCK, CLUCK"), "lion": ("RAAAR", "ROAR"),
    "elephant": ("TU, TUUU", "TOOT, TOOT"),
}
O = {  # „fă ca o vacă”
    "cow": ("o vacă", "a cow"), "dog": ("un câine", "a dog"), "cat": ("o pisică", "a cat"), "duck": ("o rață", "a duck"), "pig": ("un purceluș", "a pig"),
    "horse": ("un cal", "a horse"), "chicken": ("o găină", "a chicken"), "lion": ("un leu", "a lion"), "elephant": ("un elefant", "an elephant"),
}
EMOJI = {"cow": "🐮", "dog": "🐶", "cat": "🐱", "duck": "🦆", "pig": "🐷"}
TOATE = tuple(NUME)
PRIMUL = tuple(EMOJI)  # glasul din primul cadru e unul pe care îl știe orice copil mic
CATE = 3
PE_ZI = 2  # câte episoade automate pe zi, pe un cont

# ---------------------------------------------------------------- momentele, în cadre (30 pe secundă)
ASK, SND, RV, NUM, SCRIS, TINE = 10, 50, 120, 6, 9, 60  # față de începutul rundei: întrebarea, glasul, răspunsul; față de răspuns: numele spus, numele scris, cât ține
RAS, FINAL, INAPOI = 90, 120, 60  # la păcăleală răspunsul ține mai mult (râd toți); la final intră toți înapoi în tufiș (primul atinge frunzele la INAPOI)
TITLU_Y, VORBA_Y, CEAS0 = 392, 392, (172, 672)  # ceasul din prima rundă stă sub titlu, la stânga: la săritura din primele cadre, capul lui Blup ajungea sub el (6.20)
COPERTA_MS = 300  # coperta: Blup în aer, cu mâinile sus, iar din tufiș se văd ochii; la 420 era deja turtit la aterizare, iar animalul ascuns de tot


def runde() -> list[dict]:
    L = [{"s": 0, "snd": 1, "rv": 4 * BAT, "ex": 4 * BAT + TINE}]
    for k in range(1, CATE + 1):
        s = L[-1]["ex"]; L.append({"s": s, "snd": s + SND, "rv": s + RV, "ex": s + RV + (TINE if k < CATE else RAS)})
    return L


SFARSIT = runde()[-1]["ex"]
TOTAL = SFARSIT + FINAL


@lru_cache(None)
def voci(lang: str) -> dict:
    """Toate înregistrările de care e nevoie: glasul fiecărui animal, numele lui, întrebarea și „Eu!”."""
    v = PUB / "kids" / "v" / lang; J = {k: json.loads((v / f"{k}.json").read_text()) for k in ("animale", "words", "usa")}
    nume = {a: J["words"][f"w_{a}"] for a in TOATE}
    if lang == "ro":
        nume = {**json.loads((v / "cineface.json").read_text()), "cat": J["usa"]["pisica"], "elephant": J["usa"]["elefant"]}
    return {"glas": J["animale"], "nume": nume, "intreb": J["words"]["w__hook"], "eu": J["animale"]["eu"]}


def cadre(t: dict) -> int:
    return round(t["duration"] * FPS)


def recuzita(lang: str, animale: list[str]) -> dict:
    """Ce primește compoziția: momentele fiecărei runde și glasurile (pentru gură)."""
    V = voci(lang); R = runde(); rs = []; pista = lambda t: {k: t[k] for k in ("audio", "duration", "amp")}  # noqa: E731
    for r, a in zip(R, [*animale, "mic"]):
        mic = a == "mic"; spus = V["eu"] if mic else V["nume"][a]; nm = r["rv"] + NUM
        rs.append({"slug": a, **r, "name": nm, "again": nm if mic else nm + cadre(spus) + 2, "sound": pista(V["glas"][animale[0] if mic else a]), "again_t": pista(spus if mic else V["glas"][a])})
    q = V["intreb"]
    blup = [{"at": r["s"] + ASK, "t": pista(q)} for r in rs[1:]] + [{"at": r["name"], "t": pista(V["nume"][r["slug"]])} for r in rs[:-1]] + [{"at": TOTAL - 2 - cadre(q), "t": pista(q)}]
    return {"lang": lang, "rounds": rs, "end": SFARSIT, "total": TOTAL, "beat": BAT, "blup": blup}


# ---------------------------------------------------------------- scrisul
INTREB = ("CINE SE ASCUNDE?", "WHO'S HIDING?")
TITLU = ("CINE FACE", "WHO SAYS")
EU, HIHI = ("EU!", "IT'S ME!"), ("HI, HI, HI!", "HEE, HEE, HEE!")


def titlu(lang: str, animale: list[str]) -> tuple[str, str]:
    """Glasul se scrie o singură dată („QUACK?”, nu „QUACK, QUACK?”): dublat, litera ieșea pe jumătate, chiar în primul cadru (GRESELI 6.19)."""
    i = lang == "en"; return TITLU[i], GLAS[animale[0]][i].split(",")[0] + "?"


def vorbe(p: dict) -> list[tuple]:
    """Ce se scrie după titlu, câte unul o dată: întrebarea, glasul, apoi (după ceas) numele."""
    i = p["lang"] == "en"; o = []; prim = p["rounds"][0]["slug"]; q = cadre(p["blup"][0]["t"])
    for k, r in enumerate(p["rounds"]):
        mic = r["slug"] == "mic"; a = prim if mic else r["slug"]
        if k: o += [(r["s"] + ASK, r["snd"] - 1, INTREB[i], "alb"), (r["snd"], r["rv"] - 3 * BAT, GLAS[a][i] + "!", "alb")]
        if mic: o += [(r["rv"] + SCRIS, r["rv"] + 48, EU[i], "galben"), (r["rv"] + 52, r["ex"] - 4, HIHI[i], "alb")]
        else: o.append((r["rv"] + SCRIS, r["ex"] - 2, NUME[a][i].upper() + "!", "galben"))
    o.append((TOTAL - 2 - q, TOTAL, INTREB[i], "alb"))
    return o


def ferestre(p: dict) -> tuple:
    """Ceasul de ghicit: trei bătăi, apoi răspunsul."""
    return tuple((r["rv"] - 3 * BAT, r["rv"], *(CEAS0 if k == 0 else (W // 2, VORBA_Y + 8)), *((0,) if k == 0 else ())) for k, r in enumerate(p["rounds"]))


def deasupra(im: Image.Image, p: dict, f: int) -> Image.Image:
    """Tot ce e scris la cadrul f: titlul mare și plăcuța lecției cât se aude primul glas, apoi vorbele și ceasul."""
    pana = p["rounds"][0]["rv"] - 3
    if f < pana:
        im = im.convert("RGBA"); T.pune_titlu(im, T.titlu(*titlu(p["lang"], [r["slug"] for r in p["rounds"]])), f, TITLU_Y, pana)
        kids_lectii.pune(im, "cine-e-la-usa", p["lang"], f, pana)  # plăcuța „ANIMALELE CU BLUP”, aceeași ca la filmul cu ușa
    else:
        V = vorbe(p)
        if any(a <= f < b for a, b, *_ in V): im = im.convert("RGBA"); T.pune_vorba(im, V, f, VORBA_Y)
    return kids_ceas.pune_la(im, ferestre(p), f, BAT)


# ---------------------------------------------------------------- sunetul
@lru_cache(64)
def citeste(f: Path, canale: int = 1) -> np.ndarray:
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-map", "0:a", "-ar", str(SR), "-ac", str(canale), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).astype(np.float64); x.flags.writeable = False; return x.reshape(-1, canale) if canale > 1 else x


def egal(x: np.ndarray) -> np.ndarray:
    """La aceeași tărie: se măsoară doar unde se aude ceva."""
    return x / (np.sqrt((x[np.abs(x) > .15 * np.abs(x).max()] ** 2).mean()) + 1e-9)


def replici(p: dict) -> list[tuple[str, int, float, float, float]]:
    """(fișierul, cadrul, tăria, stânga–dreapta, cât rămâne din muzică și zgomote sub ea) pentru tot ce se spune în episod."""
    o = []
    for r in p["rounds"]:
        o.append((r["sound"]["audio"], r["snd"], .92, .60, .60)); o.append((r["again_t"]["audio"], r["again"], 1.0 if r["slug"] == "mic" else .80, .54, .30 if r["slug"] == "mic" else .45))
    return o + [(b["t"]["audio"], b["at"], 1.0, .46, .26) for b in p["blup"]]


def amestec(p: dict) -> tuple[np.ndarray, np.ndarray]:
    """Vocile și patul (muzica și zgomotele), separat; ce trece de sfârșit se aude la început, fiindcă filmul se reia.
    Patul coboară lin puțin înaintea fiecărei vorbe și urcă la loc după ea (GRESELI 5.10): copilul aude întâi cuvântul."""
    n = round(TOTAL / FPS * SR); V, jos = np.zeros((n, 2)), np.ones(n); pat = citeste(PUB / MUZICA, 2); pat = np.pad(pat, ((0, max(0, n - len(pat))), (0, 0)))[:n]
    for f, cadru, g, pan, sub in replici(p):
        x = egal(citeste(PUB / f)) * g * .135; m = int(.004 * SR); x[:m] *= np.linspace(0, 1, m); x[-m:] *= np.linspace(1, 0, m)
        y = np.stack([x * min(1, 2 * (1 - pan)), x * min(1, 2 * pan)], 1); k = round(cadru / FPS * SR) % n
        i = np.arange(k - round(.12 * SR), k + len(x) + round(.28 * SR)); c = np.interp(i, (i[0], k - .02 * SR, k + len(x), i[-1]), (1, sub, sub, 1)); jos[i % n] = np.minimum(jos[i % n], c)
        while len(y): j = min(len(y), n - k); V[k:k + j] += y[:j]; y = y[j:]; k = 0
    return V, pat * jos[:, None]


def peste_pat(p: dict) -> list[tuple[str, int, float]]:
    """Cu câți decibeli stă fiecare replică peste muzică și zgomote, în banda vorbirii (300–4000 Hz)."""
    V, pat = (x.mean(1) for x in amestec(p)); o = []
    for f, cadru, *_ in replici(p):
        n = len(citeste(PUB / f)); i = (np.arange(n) + round(cadru / FPS * SR)) % len(V); h = np.fft.rfftfreq(n, 1 / SR); banda = (h > 300) & (h < 4000)
        a, b = ((np.abs(np.fft.rfft(x[i]))[banda] ** 2).sum() + 1e-9 for x in (V, pat)); o.append((Path(f).stem, cadru, 10 * float(np.log10(a / b))))
    return o


def sunet(p: dict, dst: Path) -> Path:
    V, pat = amestec(p); x = V + pat; x *= min(1, .97 / np.abs(x).max())
    with wave.open(str(dst), "wb") as h: h.setnchannels(2); h.setsampwidth(2); h.setframerate(SR); h.writeframes((x * 32767).round().astype("<i2").tobytes())
    return dst


# ---------------------------------------------------------------- episodul
def imagine(p: dict, job: Path, *extra: str) -> Path:
    """Doar imaginea, fără text și fără sunet (three.js, pe procesor). „extra” trece mai departe la remotion, de pildă „--frames=0-59”."""
    job.mkdir(parents=True, exist_ok=True); pf, raw = job / f"props-{p['lang']}.json", job / f"raw-{p['lang']}.mp4"; pf.write_text(json.dumps(p, ensure_ascii=False))
    r = subprocess.run(["npx", "remotion", "render", "src/index.ts", COMP, str(raw), f"--props={pf}", "--log=error", "--crf=12", "--muted", "--color-space=bt709", "--gl=swangle", *extra], cwd=kids_match.REMOTION, capture_output=True, text=True, timeout=3000)
    if r.returncode: raise RuntimeError(r.stderr[-1500:] or r.stdout[-1500:])
    return raw


def montaj(raw: Path, p: dict, out: Path) -> Path:
    """Scrisul și ceasul peste imagine, apoi sunetul."""
    out.parent.mkdir(parents=True, exist_ok=True); wav = sunet(p, out.with_suffix(".wav"))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(raw), "-vf", "scale=in_color_matrix=bt709:in_range=tv", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "12M", "-bufsize", "18M", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-af", tarie(wav), "-ar", str(SR), "-c:a", "aac", "-aac_coder", "fast", "-b:a", "192k", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    f = 0
    while len(b := dec.stdout.read(W * H * 3)) == W * H * 3:
        im = Image.frombytes("RGB", (W, H), b); o = deasupra(im, p, f); enc.stdin.write(b if o is im else o.convert("RGB").tobytes()); f += 1
    enc.stdin.close(); dec.wait()
    if enc.wait() or f != TOTAL: raise RuntimeError(f"montajul s-a oprit la cadrul {f} din {TOTAL}")
    wav.unlink(missing_ok=True); return out


def are_loc(posts: list[dict], lang: str, now: dt.datetime | None = None) -> bool:
    """Cel mult două episoade automate pe zi pe un cont: locul bun al zilei rămâne al filmelor."""
    fus = ZoneInfo({"ro": "Europe/Bucharest", "en": "America/New_York"}[lang]); azi = (now or dt.datetime.now(dt.timezone.utc)).astimezone(fus).date()
    return len({p.get("episode") for p in posts if p.get("ok") and p.get("id") != "dry-run" and p.get("lang") == lang and (p.get("choices") or {}).get("format") == "cineface" and dt.datetime.fromisoformat(p["time"]).astimezone(fus).date() == azi}) < PE_ZI


def alege(hist: dict, lang: str, rng: random.Random) -> list[str]:
    """Trei animale pentru un cont. Primul (cel din titlu) e unul pe care îl știe orice copil și n-a mai fost demult primul; ceilalți doi
    sunt cei care n-au mai apărut de cel mai mult timp. Primul nu e același cu al ultimului episod de pe celălalt cont."""
    ale = [e for e in reversed(hist.get("episodes", [])) if e.get("series") == SERIES and e.get("objects")]
    aici, dincolo = [e["objects"] for e in ale if e.get("lang") == lang], next((e["objects"][0] for e in ale if e.get("lang") != lang), None)
    demult = lambda a, primul=False: next((i for i, o in enumerate(aici) if (o[0] == a if primul else a in o)), 99)  # noqa: E731
    prim = max(PRIMUL, key=lambda a: (min(demult(a), 1), a != dincolo, demult(a, True), demult(a), rng.random()))
    return [prim, *sorted((a for a in TOATE if a != prim), key=lambda a: (-demult(a), rng.random()))[:CATE - 1]]


# jocul de acasă din text ({0}, {1}, {2} = „o vacă”, „o pisică”…): altul la fiecare episod, ca profilul să nu arate același text de două ori pe zi
JOC = {
    "ro": ("ascunde-te după canapea și fă ca {0}, ca {1} sau ca {2}. Cel mic ghicește cine ești, apoi vă schimbați.",
           "în mașină, unul face ca {0}, ca {1} sau ca {2}, iar ceilalți ghicesc. Cine nimerește face următorul sunet.",
           "la culcare, spuneți noapte bună ca {0}, ca {1} și ca {2}, tot mai încet. Cine râde primul stinge lumina.",
           "mergeți prin casă ca {0}. Când bați din palme, vă schimbați: acum ca {1}, acum ca {2}.",
           "deschideți o carte cu animale. Cel mic arată cu degetul, tu faci sunetul. Greșește o dată dinadins și vezi dacă te corectează.",
           "fă ca {0}, ca {1} sau ca {2}, iar cel mic caută animalul prin casă: într-o carte, printre jucării, pe pijama."),
    "en": ("hide behind the couch and sound like {0}, {1} or {2}. Your little one guesses who you are, then you switch.",
           "in the car, one of you sounds like {0}, {1} or {2}, and everyone else guesses. Whoever gets it makes the next sound.",
           "at bedtime, say good night like {0}, like {1} and like {2}, softer each time. Whoever giggles first turns off the light.",
           "walk around the house like {0}. Clap your hands and switch: now like {1}, now like {2}.",
           "open a book with animals. Your little one points, you make the sound. Get one wrong on purpose and see if you get corrected.",
           "sound like {0}, {1} or {2}, and your little one finds that animal around the house: in a book, among the toys, on a pair of pajamas.")}


def joc_nou(hist: dict, lang: str) -> int:
    """Al câtelea joc de acasă urmează pe contul ăsta: cel de după jocul ultimului episod."""
    ult = next((e.get("joc", 0) for e in reversed(hist.get("episodes", [])) if e.get("series") == SERIES and e.get("lang") == lang), -1)
    return (ult + 1) % len(JOC[lang])


def texte(lang: str, animale: list[str], joc: int = 0) -> dict:
    """Titlul, textul postării și hashtag-urile, după regulile filmelor: întâi lecția, apoi gluma, o singură întrebare și un joc de acasă."""
    i = lang == "en"; a, b, c = animale; e = EMOJI[a]; nm = [NUME[x][i] for x in animale]; gl = GLAS[a][i]; acasa = ("A game for today: " if i else "Un joc pentru azi: ") + JOC[lang][joc].format(*(O[x][i] for x in animale))
    if i:
        return kids_texts.pack(
            title=f"Who Says {gl.title() if ',' in gl else gl}? {e} Guess the Animal by Its Sound #shorts",
            ig=[f"Learn animals with Blup: {nm[0].lower()}, {nm[1].lower()}, {nm[2].lower()}.\nWhen the last bush goes “{gl.lower()}”, but the {nm[0].lower()} is already here.\nHow many animals did you count? {e}",
                acasa,
                "A short cartoon with animal sounds, for kids aged 1–6. Blup has a new game every day."],
            yt=[f"Three animals hide in the bushes, and your little one guesses each one by its sound: {nm[0].lower()}, {nm[1].lower()} and {nm[2].lower()}. The last bush sounds just like the {nm[0].lower()}, but the {nm[0].lower()} is already here. So who is it?",
                acasa, kids_texts.WHY["en"]],
            tags_ig=["#animalsounds", "#guessinggame", "#kidscartoon"], tags_yt=["#animalsounds", "#guessinggame", "#kidscartoon"],
            yt_tags=["animal sounds", "guess the animal", "animals for toddlers", "what does the cow say", "guess the sound", "cartoon for kids", "preschool game", "Blup"], credit="")
    mic = lambda x: x[0].lower() + x[1:]  # noqa: E731
    return kids_texts.pack(
        title=f"Cine face {gl.title() if ',' in gl else gl}? {e} Ghicește animalul după sunet #shorts",
        ig=[f"Învățăm animalele cu Blup: {mic(nm[0])}, {mic(nm[1])}, {mic(nm[2])}.\nCând ultimul tufiș face „{gl.lower()}”, dar {mic(nm[0])} e deja aici.\nCâte animale ai numărat? {e}",
            acasa,
            "Desen animat scurt cu sunetele animalelor, pentru copii de 1–6 ani. Blup are un joc nou în fiecare zi."],
        yt=[f"Trei animale stau ascunse în tufișuri, iar cel mic le ghicește după sunet: {mic(nm[0])}, {mic(nm[1])} și {mic(nm[2])}. Ultimul tufiș face exact ca primul, dar {mic(nm[0])} e deja aici. Atunci cine e?",
            acasa, kids_texts.WHY["ro"]],
        tags_ig=["#suneteleanimalelor", "#jocuripentrucopii", "#deseneanimate"], tags_yt=["#suneteleanimalelor", "#jocuripentrucopii", "#deseneanimate"],
        yt_tags=["sunetele animalelor", "ghicește animalul", "animale pentru copii", "cum face vaca", "jocuri pentru copii", "desene animate cu animale", "desene animate pentru copii", "Blup"], credit="")


def sondaj(lang: str) -> tuple[str, ...]:
    """Trei animale și cel mic, care doar o imită pe prima: un răspuns pe care îl poți greși, ca la „Câți ai numărat? 10 sau 11”, sondajul cu cele
    mai multe voturi (docs/KNOWHOW.md, 30 decembrie). O părere („Pe care îl știe cel mai bine?”) nu strânge voturi."""
    return ("3", "4", "I lost count") if lang == "en" else ("3", "4", "Am pierdut șirul")


def make(langs=("en", "ro"), animale: list[str] | None = None, seed: int | None = None) -> list[dict]:
    """Câte un episod nou pe fiecare limbă, cu alte animale, trecut în istoric."""
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"used": [], "episodes": []}; rng = random.Random(seed if seed is not None else dt.datetime.now().timestamp()); res = []
    for lang in langs:
        aa = animale or alege(hist, lang, rng); joc = joc_nou(hist, lang); ep = f"cineface-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}-{lang}"; p = recuzita(lang, aa); out = OUT / f"{ep}.mp4"; raw = imagine(p, PUB / "render" / ep); montaj(raw, p, out); raw.unlink(missing_ok=True)
        m = {"file": str(out), "lang": lang, "episode": ep, **texte(lang, aa, joc), "objects": aa, "music": "cine_face", "choices": {"format": "cineface", "ecran": "titlu"}, "sondaj": sondaj(lang), "cover_ms": COPERTA_MS, "look": "3d"}
        out.with_suffix(".json").write_text(json.dumps(m, ensure_ascii=False, indent=1)); res.append(m)
        hist["episodes"].append({"id": ep, "format": "cineface", "series": SERIES, "lang": lang, "objects": aa, "joc": joc, "look": "3d", "choices": m["choices"], "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    STATE.parent.mkdir(parents=True, exist_ok=True); STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1)); return res


if __name__ == "__main__":
    import sys
    for m_ in make(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("ro",), sys.argv[2].split(",") if len(sys.argv) > 2 else None): print(m_["lang"], m_["file"], m_["title"])
