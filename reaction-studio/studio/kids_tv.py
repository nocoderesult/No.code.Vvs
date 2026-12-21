"""„Marea paradă a lui Blup”: clipul lung, pe lat (1920×1080), pentru YouTube, adică pentru televizor.

De ce: pe YouTube, Shorts-urile marcate „pentru copii” n-au adus nicio vizionare (19–21 dec.). La clipurile pentru
copii, YouTube oprește notificările, comentariile și salvarea în playlist, iar copiii mici se uită mult pe televizor,
unde merg clipurile lungi (docs/KNOWHOW.md). Așa că aici paradele desenate de noi (studio/kids_parade.py) vin una după
alta, fiecare întreagă, cu o trecere roz între ele (remotion/src/kids/ParadeTV.tsx), iar descrierea are capitole.

Se postează doar pe YouTube. Ordinea paradelor se rotește de la un episod la altul, ca clipurile să nu fie la fel.

  python -m studio.kids_tv            # EN + RO
  python -m studio.kids_tv en         # doar EN
"""
from __future__ import annotations

import datetime as dt
import json
import random
import subprocess
from pathlib import Path

from . import kids_match, kids_parade, kids_texts

SERIES = "tv"
FORMAT = "tv"
# animale și mâncare pe rând; ferma întâi (parada cu cele mai multe vizionări până acum, 20 dec.)
ORDER = ["ferma", "livada", "jungla", "legume", "mare", "pasari"]
REPEAT_DAYS = 7  # același set de 60 de prieteni: cel mult un clip lung pe săptămână pe fiecare canal
FPS = 30
WIPE = 12  # ca în ParadeTV.tsx: trecerea începe cu 12 cadre înainte de parada următoare


def order(ep: int) -> list[str]:
    """Ordinea paradelor în episodul `ep` (1, 2, ...): fiecare episod începe cu altă categorie."""
    k = (ep - 1) % len(ORDER)
    return ORDER[k:] + ORDER[:k]


AUTO = True  # rulările programate fac singure clipul lung, o dată pe săptămână, după ce primul a fost postat la cerere


def _hist() -> dict:
    return json.loads(kids_match.STATE.read_text()) if kids_match.STATE.exists() else {"episodes": []}


def due(hist: dict, lang: str, now: dt.datetime | None = None) -> bool:
    """A trecut o săptămână de la ultimul clip lung în limba asta (sau n-a fost niciunul)?"""
    now = now or dt.datetime.now(dt.timezone.utc)
    for e in hist.get("episodes", []):
        if e.get("series") == SERIES and lang in e.get("langs", []):
            t = dt.datetime.fromisoformat(e["time"])
            if (now - t).days < REPEAT_DAYS:
                return False
    return True


def langs_for(plan: dict[str, list[str]], now: dt.datetime | None = None, manual: bool = False) -> tuple[str, ...]:
    """Limbile în care postăm acum clipul lung: YouTube are voie (paza), iar la rulările programate a trecut și
    săptămâna de la ultimul (la cerere, cu FORMAT=tv, ajunge să aibă voie)."""
    hist = _hist()
    return tuple(lang for lang, plats in plan.items() if "youtube" in plats and (manual or due(hist, lang, now)))


def auto_ready(plan: dict[str, list[str]], posts: list[dict], now: dt.datetime | None = None) -> bool:
    """Rulările programate aleg clipul lung doar după ce primul a fost postat la cerere (văzut întâi de om) și doar
    când a trecut săptămâna pe un canal YouTube care are voie acum."""
    if not AUTO:
        return False
    ids = {e["id"] for e in _hist().get("episodes", []) if e.get("series") == SERIES}
    if not any(p.get("ok") and p.get("episode") in ids for p in posts):
        return False
    return bool(langs_for(plan, now))


def part_len(p: dict) -> int:
    """Cadrele unei părți, exact ca paradePlan din ParadeShow.tsx (cu `cont`: fără „pa-pa”, trece direct mai departe)."""
    tl = kids_parade.timeline(p)
    return tl["byeAt"] + 12 if p.get("cont") else tl["total"]


def lineup(cats: list[str], seed: int) -> list[list[tuple[str, str]]]:
    """Prietenii fiecărei parade, în ordinea din clip (aceeași în EN și RO)."""
    return [kids_parade.order(cat, random.Random(seed + i)) for i, cat in enumerate(cats)]


def props(lang: str, cats: list[str], items: list[list[tuple[str, str]]]) -> dict:
    parts = []
    for i, (cat, its) in enumerate(zip(cats, items)):
        p = kids_parade.props(lang, cat, its)
        p["tv"] = True
        if i < len(cats) - 1:
            p["cont"] = True
        parts.append(p)
    return {"lang": lang, "parts": parts}


def chapters(p: dict) -> list[tuple[int, str]]:
    """(secunda de început, categoria) pentru fiecare parte; capitolul începe când se deschide trecerea."""
    out, t = [], 0
    for i, pp in enumerate(p["parts"]):
        out.append((0 if i == 0 else max(0, t - WIPE // 2) // FPS, pp["scene"]))
        t += part_len(pp)
    return out


def total_sec(p: dict) -> float:
    return sum(part_len(pp) for pp in p["parts"]) / FPS


def stamp(sec: int) -> str:
    return f"{sec // 60}:{sec % 60:02d}"


# ---------------------------------------------------------------- textele (doar YouTube: comentariile sunt oprite)

CH_NAME = {"ferma": {"en": "Farm animals", "ro": "Animalele de la fermă"},
           "livada": {"en": "Fruits", "ro": "Fructele"},
           "jungla": {"en": "Wild animals", "ro": "Animalele sălbatice"},
           "legume": {"en": "Vegetables", "ro": "Legumele"},
           "mare": {"en": "Sea animals", "ro": "Animalele din mare"},
           "pasari": {"en": "Birds", "ro": "Păsările"}}
TITLE_CAT = {"ferma": {"en": "Farm Animals", "ro": "Animale de la fermă"}, "livada": {"en": "Fruits", "ro": "fructe"},
             "jungla": {"en": "Wild Animals", "ro": "animale sălbatice"}, "legume": {"en": "Vegetables", "ro": "legume"},
             "mare": {"en": "Sea Animals", "ro": "animale din mare"}, "pasari": {"en": "Birds", "ro": "păsări"}}
# ce caută părinții pentru clipurile lungi („learn animals for toddlers”, „animale pentru copii”, „primele cuvinte”)
YT_TAGS = {"en": ["learn animals for toddlers", "animal sounds for toddlers", "first words for toddlers",
                  "toddler learning video", "farm animals for kids", "wild animals for kids", "sea animals for kids",
                  "fruits for kids", "vegetables for kids", "birds for kids", "guess the animal", "preschool learning",
                  "Blup", "Blup Find the Shadow"],
           "ro": ["animale pentru copii", "sunetele animalelor", "primele cuvinte", "desene animate pentru copii",
                  "animale de la ferma", "animale salbatice", "animale din mare", "fructe pentru copii",
                  "legume pentru copii", "pasari pentru copii", "ghiceste animalul", "invatam prin joaca", "Blup",
                  "Blup Gaseste umbra"]}
HASHTAGS = {"en": ["#toddlerlearning", "#animalsounds", "#firstwords"],
            "ro": ["#animalepentrucopii", "#suneteleanimalelor", "#primelecuvinte"]}


def _cap(s: str) -> str:
    return s[0].upper() + s[1:]


def _minutes(lang: str, sec: float) -> str:
    m = round(sec / 60)
    if lang == "en":
        return f"About {m} minutes" if m > 1 else "About a minute"
    return f"Aproape {m} minute" if sec < m * 60 else f"Peste {m} minute"


def credit(lang: str, tracks: list[str]) -> str:
    names = [kids_texts.quote(lang, t) for t in tracks]
    if lang == "en":
        return (f"Music: {kids_texts.joined(lang, names)} by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0: "
                "creativecommons.org/licenses/by/4.0")
    return (f"Muzică: {kids_texts.joined(lang, names)} de Kevin MacLeod (incompetech.com), licență CC BY 4.0: "
            "creativecommons.org/licenses/by/4.0")


def texts(lang: str, p: dict) -> dict:
    cats = [pp["scene"] for pp in p["parts"]]
    n = sum(len(pp["items"]) for pp in p["parts"])
    first3 = [TITLE_CAT[c][lang] for c in cats[:3]]
    if lang == "en":
        title = kids_texts.fit(f"{', '.join(first3)} and More | Learn {n} First Words with Blup | Toddler Learning",
                               f"{', '.join(first3)} and More | {n} First Words with Blup",
                               f"Learn {n} First Words with Blup | Toddler Learning")
        hook = (f"{_minutes(lang, total_sec(p))} of gentle guessing games for little ones: {n} friends come down the path "
                f"one by one, and before each one Blup asks “Who's coming?” or “What's this?”.")
        play = (f"{kids_texts.HOW[lang]} when Blup asks, let your little one guess first. Then say the name together, and "
                f"for the animals, make their sound too. At the end of each parade, Blup asks which one they liked best. {kids_texts.PAUSE[lang]}")
        head = "Chapters:"
    else:
        title = kids_texts.fit(f"{_cap(', '.join(first3))} și multe altele | {n} de cuvinte cu Blup pentru copii",
                               f"{_cap(', '.join(first3))} și multe altele | Primele cuvinte cu Blup",
                               f"{n} de cuvinte cu Blup | Animale, fructe și legume pentru copii")
        hook = (f"{_minutes(lang, total_sec(p))} de joacă liniștită pentru cei mici: {n} de prieteni vin pe rând pe cărare, "
                f"iar înainte de fiecare, Blup întreabă „Cine vine?” sau „Ce e asta?”.")
        play = (f"{kids_texts.HOW[lang]} când Blup întreabă, lasă-l pe cel mic să ghicească primul. Apoi spuneți numele "
                f"împreună, iar la animale faceți și sunetul lor. La finalul fiecărei parade, Blup îl întreabă care i-a plăcut cel mai mult. "
                f"{kids_texts.PAUSE[lang]}")
        head = "Capitole:"
    chap = "\n".join(f"{stamp(s)} {CH_NAME[c][lang]}" for s, c in chapters(p))
    tracks = list(dict.fromkeys(kids_match.TRACK_TITLE[kids_parade.MUSIC[c]] for c in cats))
    yt = [hook, play, f"{head}\n{chap}", kids_texts.WHY[lang]]
    return kids_texts.pack(title=title, yt=yt, ig=yt, tags_ig=HASHTAGS[lang], tags_yt=HASHTAGS[lang],
                           yt_tags=YT_TAGS[lang], credit=credit(lang, tracks))


# coperta (remotion/src/kids/ParadeThumb.tsx): Blup în mijloc și câte un prieten din fiecare paradă, pe cărarea de la fermă
THUMB_TITLE = {"en": ["FRIENDS!"], "ro": ["DE PRIETENI!"]}  # cu numărul în steluță: „60 FRIENDS!” / „60 DE PRIETENI!”
THUMB_CAST = [{"vec": "legume/carrot", "x": 420, "y": 830, "h": 280}, {"vec": "mare/octopus", "x": 1500, "y": 830, "h": 280},
              {"vec": "ferma/cow", "x": 590, "y": 950, "h": 360}, {"vec": "jungla/lion", "x": 1330, "y": 950, "h": 360},
              {"vec": "livada/strawberry", "x": 230, "y": 1040, "h": 380}, {"vec": "pasari/parrot", "x": 1690, "y": 1040, "h": 380}]


def thumb(lang: str, n: int, out: Path, job: Path) -> Path:
    """Coperta pentru YouTube: 1280×720, JPG (sub 2 MB)."""
    job.mkdir(parents=True, exist_ok=True)
    pf = job / f"thumb-{lang}.json"
    pf.write_text(json.dumps({"lang": lang, "scene": "ferma", "title": THUMB_TITLE[lang], "count": str(n), "cast": THUMB_CAST},
                             ensure_ascii=False))
    r = subprocess.run(["npx", "remotion", "still", "src/index.ts", "ParadeThumb", str(out.resolve()), f"--props={pf.resolve()}",
                        "--frame=0", "--jpeg-quality=90", "--scale=0.6667", "--log=error"],
                       cwd=kids_match.REMOTION, capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-1500:] or r.stdout[-1500:])
    return out


def fix_thumbs(posts: list[dict], now: dt.datetime | None = None) -> int:
    """Copertele refuzate de YouTube (canalul nu era încă verificat cu telefonul) se încearcă din nou, cel mult o dată
    la 12 ore pe clip: după verificare, clipurile lungi deja postate își primesc singure coperta. Întoarce câte au mers."""
    from . import kids_guard
    from .publish import youtube
    now = now or dt.datetime.now(dt.timezone.utc)
    ids = {e["id"] for e in _hist().get("episodes", []) if e.get("series") == SERIES}
    done = 0
    for rec in posts:
        if rec.get("platform") != "youtube" or not rec.get("ok") or rec.get("episode") not in ids or rec.get("thumb") is True:
            continue
        last = rec.get("thumb_try")
        if last and (now - dt.datetime.fromisoformat(last)).total_seconds() < 12 * 3600:
            continue
        prefix = f"YT_{rec['lang'].upper()}"
        if not youtube.configured(prefix):
            continue
        rec["thumb_try"] = now.isoformat(timespec="seconds")
        try:
            job = kids_match.PUB / "render" / rec["episode"]
            img = thumb(rec["lang"], len(rec.get("objects") or []) or 60, job / f"thumb-{rec['lang']}.jpg", job)
            youtube.thumbnail(prefix, rec["id"], img)
            rec["thumb"] = True
            done += 1
            print(f"[{rec['lang']}] youtube: coperta clipului lung {rec['id']} a fost primită")
        except Exception as e:  # noqa: BLE001 — încă neverificat: rămâne cu coperta aleasă de YouTube
            rec["thumb"] = kids_guard.redact(f"{type(e).__name__}: {str(e)[:200]} {getattr(getattr(e, 'response', None), 'text', '')[:200]}".strip())
            print(f"[{rec['lang']}] youtube: coperta tot nu e primită pentru {rec['id']}")
    return done


def make(langs=("en", "ro"), seed: int | None = None) -> list[dict]:
    hist = json.loads(kids_match.STATE.read_text()) if kids_match.STATE.exists() else {"used": [], "episodes": []}
    seed = seed if seed is not None else int(dt.datetime.now().timestamp())
    ep = f"tv-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    job = kids_match.PUB / "render" / ep
    res, cats_all = [], {}
    for lang in langs:
        num = kids_match.episode_number(lang, FORMAT, SERIES)
        cats = order(num)
        items = lineup(cats, seed)
        p = props(lang, cats, items)
        out = kids_match.OUT / f"{ep}-{lang}.mp4"
        kids_match.render(p, out, job, comp="ParadeTV")
        slugs = [s for its in items for _, s in its]
        cover = None
        try:
            cover = str(thumb(lang, len(slugs), out.with_suffix(".jpg"), job))
        except Exception as e:  # noqa: BLE001 — fără copertă proprie, YouTube alege una din cadre
            print(f"[{lang}] coperta nu s-a randat: {str(e)[:300]}")
        meta = {"file": str(out), "lang": lang, "episode": ep, **texts(lang, p), "objects": slugs, "cats": cats,
                "choices": {"format": FORMAT}, "number": num, "platforms": ["youtube"], "thumb": cover}
        out.with_suffix(".json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        cats_all[lang] = cats
        res.append(meta)
    hist["episodes"].append({"id": ep, "seed": seed, "format": FORMAT, "series": SERIES, "langs": list(langs),
                             "cats": cats_all, "choices": {"format": FORMAT},
                             "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    kids_match.STATE.parent.mkdir(parents=True, exist_ok=True)
    kids_match.STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    import sys
    for m in make(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("en", "ro")):
        print(m["lang"], m["file"], m["title"])
