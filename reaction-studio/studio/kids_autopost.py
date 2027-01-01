"""O rulare a automatizării (la fiecare 4 ore, din GitHub Actions: .github/workflows/blup-autopost.yml):

1. citește rezultatele postărilor de până acum (studio/kids_metrics.py);
2. paza (studio/kids_guard.py + rules/platforms.json) decide ce canal are voie să posteze acum;
3. învățarea (studio/kids_learn.py) alege formatul, iar la umbre și muzica, categoriile, numărul de runde, cârligul,
   teaserul de la final, titlul și descrierea episodului;
4. episodul nou „Alege umbra” e randat și postat pe canalele permise, cu textul potrivit fiecărei platforme.

Canalele fără secrete sunt sărite. Istoricul: state/kids_posts.json, state/kids_metrics.json, state/kids_guard.json.
  python -m studio.kids_autopost --dry     # tot fluxul, fără să posteze nimic (pentru test)
  python -m studio.kids_autopost --decide  # doar măsurarea + ce canal are voie acum (pasul ieftin de la fiecare oră)"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

from . import kids_accounts as accounts
from . import kids_guard as guard
from . import kids_cine_face, kids_coperti, kids_film, kids_learn, kids_match, kids_metrics, kids_mozaic, kids_parade, kids_timp, kids_tv, kids_words
from .publish import meta, tiktok, youtube

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "state" / "kids_posts.json"
TAGS = {"en": ["find the shadow", "shadow game", "kids games", "learning for kids", "toddler learning", "preschool", "Blup"],
        "ro": ["alege umbra", "umbre", "copii", "desene pentru copii", "jocuri pentru copii", "învățăm", "Blup"]}
FORMATE = ("umbre", "cuvinte", "parada", "tv", "film")  # formatele cerute pe nume; altfel rularea alege singură
TAGS_WORDS = {"en": ["animal sounds", "who's hiding", "first words", "toddler learning", "animals for kids", "learn to talk", "Blup"],
              "ro": ["sunetele animalelor", "cine se ascunde", "primele cuvinte", "animale pentru copii", "învățăm să vorbim", "Blup"]}


def ensure_assets():
    """Ilustrațiile 3D la 512 px (din originalele de 256 px) — se fac o dată, dacă lipsesc."""
    src = ROOT / "remotion" / "public" / "kids" / "obj"
    dst = ROOT / "remotion" / "public" / "kids" / "obj512"
    dst.mkdir(exist_ok=True)
    for p in src.glob("*.png"):
        q = dst / p.name
        if not q.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vf", "scale=512:512:flags=lanczos,unsharp=5:5:0.5", str(q)], check=True)


def set_secret(name: str, value: str):
    """TikTok poate schimba token-ul de reîmprospătare: îl salvăm înapoi ca secret GitHub (doar dacă există GH_PAT)."""
    if os.environ.get("GH_PAT") and os.environ.get("GITHUB_REPOSITORY") and value != os.environ.get(name):
        subprocess.run(["gh", "secret", "set", name, "--body", value, "--repo", os.environ["GITHUB_REPOSITORY"]],
                       env={**os.environ, "GH_TOKEN": os.environ["GH_PAT"]}, check=False, capture_output=True)


def run(dry: bool = False) -> int:
    """La proba (--dry) tot fluxul rulează, dar starea (istoric, postări, pauze) rămâne exact cum era."""
    if not dry:
        return _run(False)
    state = ROOT / "state"
    before = {f: f.read_bytes() for f in state.glob("*.json")} if state.exists() else {}
    try:
        return _run(True)
    finally:
        for f in state.glob("*.json"):
            if f not in before:
                f.unlink()
        for f, b in before.items():
            f.write_bytes(b)
        print("(probă: starea din state/ a rămas neatinsă)")


def _channels() -> dict[tuple[str, str], bool]:
    return {(plat, lang): ok(f"{pre}_{lang.upper()}") for lang in ("en", "ro")
            for plat, pre, ok in (("youtube", "YT", youtube.configured), ("instagram", "IG", meta.configured_ig),
                                  ("facebook", "FB", meta.configured_fb), ("tiktok", "TT", tiktok.configured))}


def _plan(channels: dict, posts: list[dict], forced: bool, dry: bool, now: dt.datetime) -> dict[str, list[str]]:
    """Paza: ce canal are voie să posteze acum (reguli, limita zilei, ore bune, pauze după erori)."""
    plan: dict[str, list[str]] = {}
    if not forced and kids_film.hold(posts, now):
        print(f"un film nou din Blender e aproape gata: formatele obișnuite așteaptă (cel mult până la {kids_film.ASTEAPTA_PANA})")
        return plan
    for (plat, lang), ok in channels.items():
        if not ok and not dry:
            continue
        a, why = guard.allowed(plat, lang, posts, forced=forced, now=now)
        print(f"[{lang}] {plat}: {'DA' if a else 'nu'} — {why}")
        if a:
            plan.setdefault(lang, []).append(plat)
    return plan


def decide() -> int:
    """Pasul ieftin de la fiecare oră (fără Node/ffmpeg): măsoară postările și spune dacă rularea are ce posta.
    Scrie post=yes/no în GITHUB_OUTPUT; randarea și postarea pornesc doar la yes."""
    forced = os.environ.get("FORCE_POST") == "1"
    now = dt.datetime.now(dt.timezone.utc)
    channels = _channels()
    tt_before = {L: os.environ.get(f"TT_{L}_REFRESH_TOKEN") for L in ("EN", "RO")}
    if kids_metrics.due(now):
        try:
            print("rezultate:", json.dumps(kids_metrics.refresh(), ensure_ascii=False))
        except Exception:  # noqa: BLE001
            traceback.print_exc()
        _save_tokens(tt_before)
    else:
        print("rezultate: măsurate de curând, următoarea măsurare peste cel mult 3 h")
    posts = json.loads(POSTS.read_text()) if POSTS.exists() else []
    plan = _plan(channels, posts, forced, False, now) if any(channels.values()) else {}
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"post={'yes' if plan else 'no'}\nat={now.isoformat(timespec='seconds')}\n")
    print("de postat acum:", json.dumps(plan, ensure_ascii=False) if plan else "nimic")
    if kids_mozaic.DE_MANA:
        try:
            kids_mozaic.verifica()
        except Exception:  # noqa: BLE001 — doar se uită pe profil: nu are voie să oprească postarea
            traceback.print_exc()
    return 0


# „Găsește umbra” și „Cine se ascunde?” (variantele dinainte, desenate plat) ies doar la cerere: aveau primul răspuns după secunda 5 și cele mai
# puține vizualizări.
def pick_format(plan: dict, posts: list[dict], now: dt.datetime | None = None) -> str:
    """Formatul rulărilor „auto” (cele programate): întâi un film nou, apoi episodul pe care robotul îl face singur („Cine face MUUU?”).
    Același film a doua oară nu mai iese: copiile aproape că nu mai sunt arătate (docs/KNOWHOW.md). Clipul lung de pe YouTube vine pe lângă
    ele, din `imparte`, nu în locul lor."""
    hist = json.loads(kids_match.STATE.read_text()) if kids_match.STATE.exists() else {"episodes": []}
    # un film nou făcut în Blender, încă nepostat pe unul dintre conturile care au voie acum, iese primul
    if kids_film.pending(plan, posts, now):
        return "film"
    # fără film nou: „Cine face MUUU?”, alt episod de fiecare dată, cel mult două pe zi pe un cont
    if any(kids_cine_face.are_loc(posts, lang, now) for lang in plan):
        return "cuvinte"
    # al treilea loc din zi: o paradă desenată de noi, dacă are o categorie nefolosită de curând; altfel, mai bine nimic decât încă o copie
    if not kids_parade.PAUSED and kids_parade.available(hist, now, tuple(plan)):
        return "parada"
    return "nimic"


def imparte(plan: dict[str, list[str]], posts: list[dict], now: dt.datetime) -> tuple[dict[str, list[str]], str | None]:
    """(planul episodului scurt, limba clipului lung sau None). „Marea paradă” ia o dată pe săptămână locul Shorts-ului pe un canal YouTube,
    într-o singură limbă pe rulare, ca totul să încapă în cele 80 de minute; Instagram, Facebook și celălalt cont își primesc episodul scurt
    în aceeași rulare. Pe 30 dec. clipul lung umpluse singur o pornire de seară, iar ele au rămas goale (docs/GRESELI.md, 10.27). Un film nou
    trece înaintea lui."""
    if not plan or kids_film.pending(plan, posts, now) or not kids_tv.auto_ready(plan, posts, now):
        return plan, None
    lung = kids_tv.langs_for(plan, now)[0]
    rest = {lang: [x for x in plats if (lang, x) != (lung, "youtube")] for lang, plats in plan.items()}
    return {lang: plats for lang, plats in rest.items() if plats}, lung


def clip_lung(lang: str) -> list[dict]:
    """„Marea paradă” într-o limbă. Dacă nu iese sau nu mai încape în timpul rulării, episodul scurt, deja făcut, pleacă fără ea."""
    if not kids_timp.incape(1.3):
        print(f"::warning title=Mașina e înceată::clipul lung rămâne pentru altă pornire (mai sunt {kids_timp.ramase() / 60:.0f} minute de randat)")
        return []
    try:
        return kids_tv.make((lang,))
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        print(f"::error title=Clipul lung a căzut::{type(e).__name__}: {str(e)[:200]!r}")
        return []


def episod_automat(langs: tuple[str, ...], dry: bool) -> tuple[list[dict], dict]:
    """„Cine face MUUU?”, pe rând în fiecare limbă, din două încercări; dacă tot nu iese, limba aceea primește varianta dinainte („Cine se ascunde?”),
    ca ziua să nu rămână goală. Pe o mașină înceată, a doua limbă rămâne pentru pornirea următoare, iar prima pleacă la timp (docs/GRESELI.md, 10.28).
    Proba se oprește la prima cădere: altfel iese verde deși episodul nou n-a mers (10.26)."""
    eps, rezerva = [], False
    for lang in langs:
        if eps and not kids_timp.incape():
            print(f"::warning title=Mașina e înceată::[{lang}] episodul rămâne pentru pornirea următoare (mai sunt {kids_timp.ramase() / 60:.0f} minute de randat)")
            continue
        for face in (kids_cine_face.make, kids_cine_face.make, kids_words.make):
            try:
                eps += face((lang,))
                rezerva |= face is kids_words.make
                break
            except Exception as e:  # noqa: BLE001
                traceback.print_exc()
                print(f"::error title=Episodul automat a căzut::[{lang}] {type(e).__name__}: {str(e)[:200]!r}")  # apare pe pagina rulării
                if dry:
                    raise
    if langs and not eps:
        raise RuntimeError("niciun episod nu s-a putut face în rularea asta")
    return eps, {"format": "ascunde" if rezerva else "cineface"}


def _run(dry: bool) -> int:
    """O rulare: măsoară postările vechi → învață → alege canalele care au voie acum → episod nou → postare."""
    # ora deciziei hotărăște „ora bună” (nu ora de după instalări și așteptarea aleatoare), ca rularea să posteze ce a decis
    at = os.environ.get("DECIDE_AT")
    start = dt.datetime.fromisoformat(at) if at else dt.datetime.now(dt.timezone.utc)
    kids_timp.incepe(start)
    forced = dry or os.environ.get("FORCE_POST") == "1"
    channels = _channels()
    if not dry and not any(channels.values()):
        print("Niciun canal conectat încă (rulează asistentul: reaction-studio/docs/AUTOPOST.md). Nu randez nimic.")
        return 0
    guard.jitter(0 if forced else float(os.environ.get("JITTER_MAX_MIN", "0")))
    tt_before = {L: os.environ.get(f"TT_{L}_REFRESH_TOKEN") for L in ("EN", "RO")}

    # 1) rezultatele postărilor de până acum (din ele învață alegerile episodului nou); pasul „decide” le-a luat deja
    if os.environ.get("SKIP_METRICS") != "1":
        try:
            print("rezultate:", json.dumps(kids_metrics.refresh(), ensure_ascii=False))
        except Exception:  # noqa: BLE001 — fără statistici, postarea merge oricum
            traceback.print_exc()
    posts = json.loads(POSTS.read_text()) if POSTS.exists() else []

    # 2) paza: ce canal are voie să posteze acum
    plan = _plan(channels, posts, forced, dry, start)
    # 2b) identitatea: postăm doar în conturile lui Blup, nu pe un canal personal ales din greșeală la autorizare
    wrong = check_accounts(plan) if not dry else []
    if not plan:
        print("Nimic de postat în rularea asta.")
        _save_tokens(tt_before)
        return 1 if wrong else 0

    # 3) episodul nou, cu alegerile învățate, randat doar în limbile care postează acum
    ensure_assets()
    fmt = os.environ.get("FORMAT") or "auto"
    # pe YouTube, un clip lung din Blender, gata și încă nepostat, ia locul Shorts-ului (Shorts-urile „pentru copii” n-au avut
    # nicio vizionare); pe Instagram și Facebook iese ca de obicei clipul scurt
    conturi = {lang: list(plats) for lang, plats in plan.items()}
    lungi = kids_tv.lungi(plan, posts, start)
    eps_lungi = kids_tv.make_gata(lungi)
    if lungi:
        print("clip lung din Blender, doar pe YouTube:", json.dumps(lungi, ensure_ascii=False))
        plan = {lang: [x for x in plats if x != "youtube" or lang not in lungi] for lang, plats in plan.items()}
        plan = {} if fmt == "tv" else {lang: plats for lang, plats in plan.items() if plats}
    # pe Instagram, când nu mai e niciun film nou, un film deja ieșit revine cu alt titlu (studio/kids_film.py, „reluări”), doar în
    # rulările programate; celelalte platforme primesc formatul obișnuit
    masuri = json.loads(kids_metrics.METRICS.read_text()) if kids_metrics.METRICS.exists() else {}
    relu = kids_film.reluari(plan, posts, masuri, start) if fmt not in FORMATE else {}
    eps_relu = kids_film.make_reluari(relu)
    if relu:
        print("reluare, doar pe Instagram:", json.dumps(relu, ensure_ascii=False))
        plan = {lang: [x for x in plats if x != "instagram" or lang not in relu] for lang, plats in plan.items()}
        plan = {lang: plats for lang, plats in plan.items() if plats}
    # clipul lung al săptămânii (paradele desenate), pe lângă episodul scurt; proba nu-l face, ca să rămână scurtă
    plan, lung = imparte(plan, posts, start) if fmt not in FORMATE and not lungi and not dry else (plan, None)
    if plan and fmt not in FORMATE:
        fmt = pick_format(plan, posts, start)
    if not plan:  # doar clipul lung sau reluarea
        eps, choices = [], {"format": "tv"}
    elif fmt == "tv":  # „Marea paradă a lui Blup”: clipul lung pe lat, doar pe YouTube (Instagram/Facebook rămân pentru rularea următoare)
        langs = kids_tv.langs_for(plan, start, manual=os.environ.get("FORMAT") == "tv")
        plan = {lang: ["youtube"] for lang in langs}
        if not plan:
            print("format: clipul lung, dar niciun canal YouTube nu are voie acum")
            _save_tokens(tt_before)
            return 1 if wrong else 0
        choices = {"format": "tv"}
        print("format: Marea paradă a lui Blup (clipul lung, pe lat, doar YouTube):", ", ".join(langs))
        eps = kids_tv.make(langs)
    elif fmt == "film":  # clip făcut în Blender, deja randat și verificat (studio/kids_film.py): o dată pe fiecare cont
        todo = kids_film.pending(plan, posts, start)
        plan = {lang: plats for lang, (_, plats) in todo.items()}
        if not plan and not eps_lungi + eps_relu:
            print("format: film, dar nu e niciunul nepostat pe conturile care au voie acum")
            _save_tokens(tt_before)
            return 1 if wrong else 0
        print("format: film din Blender:", json.dumps(todo, ensure_ascii=False))
        eps = kids_film.make(todo, posts, masuri)
        choices = {"format": "film"}
    elif fmt == "parada":  # „10 prieteni cu Blup” — parada de personaje 3D
        choices = {"format": "parada"}
        print("format: 10 prieteni cu Blup (parada)")
        eps = kids_parade.make(tuple(plan))
    elif fmt == "nimic":
        print("format: niciun film nou, iar episoadele automate de azi au ieșit deja; nu postez o copie")
        eps, choices = [], {"format": "nimic"}
    elif fmt == "cuvinte":  # „Cine face MUUU?”: episodul pe care robotul îl face singur, cu alte animale pe fiecare cont
        plan = {lang: plats for lang, plats in plan.items() if forced or kids_cine_face.are_loc(posts, lang, start)}
        print("format: Cine face MUUU? (episodul automat):", ", ".join(plan) or "locurile de azi sunt pline")
        eps, choices = episod_automat(tuple(plan), dry)
    else:
        choices = {**kids_learn.ensure_types(kids_learn.choose()), "format": "umbre"}
        print("alegeri:", json.dumps(choices, ensure_ascii=False))
        eps = kids_match.make(tuple(plan), choices=choices)
    tags = TAGS_WORDS if fmt == "cuvinte" else TAGS  # rezervă: episoadele noi își au etichetele lor (yt_tags)

    eps_tv = clip_lung(lung) if lung else []  # după episodul scurt, care pleacă primul, la ora lui
    if lung:
        print("clipul lung al săptămânii, doar pe YouTube, pe lângă episodul scurt:", lung if eps_tv else f"{lung} (n-a ieșit)")
    coada = [(m, list(m.get("platforms") or plan[m["lang"]])) for m in eps_lungi + eps_relu + eps + eps_tv]
    pas = guard.la_rand(start) if fmt == "film" else 0
    if pas:
        coada += _restul_seriei(coada, conturi, posts, masuri, start, forced)

    # 4) postarea, cu textul potrivit fiecărei platforme
    ok_n = fail = 0
    ultima: dict[tuple[str, str], dt.datetime] = {}
    for m, plats in coada:
        lang, video = m["lang"], Path(m["file"])
        L = lang.upper()
        os.environ["COVER_MS"] = str(m.get("cover_ms") or 1000)  # momentul din clip care devine copertă pe Instagram
        for plat in plats:
            if (lang, plat) in ultima and not dry:  # a doua, a treia din serie: la ora ei și doar dacă paza n-a oprit între timp canalul
                _asteapta(ultima[lang, plat] + dt.timedelta(minutes=pas), f"[{lang}] {plat}")
                voie, why = guard.allowed(plat, lang, posts, forced=forced)
                if not voie:
                    print(f"[{lang}] {plat}: sar peste {video.name} — {why}")
                    continue
            ultima[lang, plat] = dt.datetime.now(dt.timezone.utc)
            rec = {"time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "lang": lang, "platform": plat,
                   "video": video.name, "episode": m["episode"], "objects": m["objects"], "choices": dict(m["choices"]) if fmt == "film" or m["choices"].get("format") == "cineface" or m in eps_lungi + eps_relu + eps_tv else choices}
            try:
                if dry:
                    rec["id"] = "dry-run"
                    guard.caption_for(plat, m)
                elif plat == "youtube":
                    r = youtube.upload(f"YT_{L}", video, guard.title_for(m), guard.caption_for(plat, m), lang,
                                       m.get("yt_tags") or tags[lang])
                    rec.update({"id": r["id"], "privacy": r["privacy"]})
                    if m.get("thumb"):  # coperta proprie (clipul lung); dacă YouTube n-o primește, clipul rămâne postat
                        rec["thumb_try"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
                        try:
                            youtube.thumbnail(f"YT_{L}", r["id"], Path(m["thumb"]))
                            rec["thumb"] = True
                        except Exception as e:  # noqa: BLE001
                            rec["thumb"] = guard.redact(f"{type(e).__name__}: {str(e)[:200]} {getattr(getattr(e, 'response', None), 'text', '')[:300]}".strip())
                            print(f"[{lang}] youtube: coperta nu a fost primită ({rec['thumb']})")
                elif plat == "instagram":
                    # Blup mare din șase coperte (studio/kids_mozaic.py): cât timp stă pe profil, postările noi apar doar în fila Reels
                    bucata, in_grila = kids_mozaic.loc(posts, lang, rec["choices"].get("film"), bool(m.get("vesnic")))
                    cop = kids_mozaic.coperta(bucata) if bucata else kids_coperti.adresa(rec["choices"].get("film"), lang)
                    r = meta.instagram_reel(f"IG_{L}", video, guard.caption_for(plat, m), m.get("sondaj"), coperta=cop, in_grila=in_grila, doar_cu_coperta=bool(bucata))
                    rec.update(id=r["id"], grila=r["grila"], coperta=r["coperta"])
                    if r["coperta"] and bucata:
                        rec["choices"] = {**rec["choices"], "bucata": bucata}
                        print(f"[{lang}] instagram: bucata {bucata} din {kids_mozaic.BUCATI} a lui Blup cel mare")
                    print(f"[{lang}] instagram: coperta filmului → {r['coperta']} (cerută: {bool(cop)}); în grila profilului → {r['grila']} (cerut: {in_grila and (not bucata or r['coperta'])})")
                    if r["sondaj"]:
                        rec["sondaj"] = r["sondaj"]
                        print(f"[{lang}] instagram: sondajul de sub clip → {r['sondaj']}")
                elif plat == "facebook":
                    rec["id"] = meta.facebook_reel(f"FB_{L}", video, guard.caption_for(plat, m))
                else:
                    r, new_refresh = tiktok.upload(f"TT_{L}", video, guard.caption_for(plat, m))
                    os.environ[f"TT_{L}_REFRESH_TOKEN"] = new_refresh
                    rec.update({"id": r["id"], "publish_id": r["id"], "privacy": r["privacy"], "video_id": r["video_id"]})
                rec["ok"] = True
                ok_n += 1
                if rec.get("privacy") and rec["privacy"] not in ("public", "PUBLIC_TO_EVERYONE"):
                    # a ieșit privat (aplicația/proiectul nu e auditat încă): nu-l măsurăm și nu mai postăm degeaba
                    rec["private"] = True
                    rec["guard"] = guard.record_error(plat, lang, f"unaudited: postat ca {rec['privacy']} (auditul API lipsește)")
                    print(f"[{lang}] {plat}: postat PRIVAT ({rec['id']}) → {rec['guard']}")
                else:
                    if not dry:
                        guard.record_ok(plat, lang)
                    print(f"[{lang}] {plat}: postat ({rec['id']})")
            except Exception as e:  # noqa: BLE001 — o platformă căzută nu le oprește pe celelalte
                rec["ok"] = False
                rec["error"] = guard.redact(f"{type(e).__name__}: {str(e)[:300]} {getattr(getattr(e, 'response', None), 'text', '')[:300]}".strip())
                rec["guard"] = guard.record_error(plat, lang, rec["error"])
                fail += 1
                print(f"[{lang}] {plat}: EROARE {rec['error']} → {rec['guard']}")
                traceback.print_exc()
            posts.append(rec)
            _tine_minte(posts)
    if not dry:  # copertele clipurilor lungi refuzate înainte (canal neverificat): încă o încercare, cel mult la 12 ore
        try:
            kids_tv.fix_thumbs(posts)
        except Exception:  # noqa: BLE001
            traceback.print_exc()
    _tine_minte(posts)
    _save_tokens(tt_before)
    return 1 if (fail and not ok_n) or wrong else 0


def _tine_minte(posts: list[dict]):
    """Istoricul se scrie după fiecare postare: dacă rularea cade la jumătate, cea următoare știe ce a ieșit deja."""
    POSTS.parent.mkdir(parents=True, exist_ok=True)
    POSTS.write_text(json.dumps(posts[-2000:], ensure_ascii=False, indent=1))


def _asteapta(pana: dt.datetime, cine: str):
    """Ține postarea până la ora ei (seriile cerute anume; rules: boost.la_rand_min)."""
    s = (pana - dt.datetime.now(dt.timezone.utc)).total_seconds()
    if s > 0:
        print(f"{cine}: următoarea iese la {pana:%H:%M:%S} UTC (peste {s / 60:.1f} min)", flush=True)
        time.sleep(min(s, 1800))


def _restul_seriei(coada: list[tuple[dict, list[str]]], conturi: dict[str, list[str]], posts: list[dict], masuri: dict, start: dt.datetime,
                   forced: bool) -> list[tuple[dict, list[str]]]:
    """Celelalte postări ale unei serii cerute („câte 3 pe fiecare cont, la 5 min distanță”; rules: boost), câte un film nou de fiecare
    dată. Toate se pregătesc înaintea primei postări, ca pauza dintre ele să fie chiar cea cerută, iar conturile vin în aceeași ordine
    ca la prima rundă."""
    def ca_si_puse(runda):
        return [{"ok": True, "id": "pregătit", "time": start.isoformat(timespec="seconds"), "lang": m["lang"], "platform": pl, "episode": m["episode"],
                 "choices": dict(m["choices"])} for m, plats in runda for pl in plats]
    rand = [(m["lang"], pl) for m, plats in coada for pl in plats]
    puse, rest = posts + ca_si_puse(coada), []
    for _ in range(5):
        liber = {lang: [pl for pl in plats if guard.allowed(pl, lang, puse, forced=forced, now=start)[0]] for lang, plats in conturi.items()}
        todo = kids_film.pending({lang: plats for lang, plats in liber.items() if plats}, puse, start)
        if not todo:
            break
        print("la rând, în aceeași rulare:", json.dumps(todo, ensure_ascii=False))
        runda = [(m, [pl]) for m in kids_film.make(todo, puse, masuri) for pl in todo[m["lang"]][1]]
        runda.sort(key=lambda x: rand.index(k) if (k := (x[0]["lang"], x[1][0])) in rand else len(rand))
        rest += runda
        puse += ca_si_puse(runda)
    return rest


def check_accounts(plan: dict[str, list[str]]) -> list[str]:
    """Scoate din plan canalele ale căror secrete nu duc la un cont Blup (le întoarce, ca rularea să iasă cu eroare)
    sau al căror cont nu răspunde (acelea primesc pauza obișnuită a pazei)."""
    wrong: list[str] = []
    for lang in list(plan):
        for plat in list(plan[lang]):
            try:
                print(f"[{lang}] {plat}: cont {accounts.label(accounts.check(plat, lang.upper()))}")
                continue
            except accounts.WrongAccount as e:
                wrong.append(f"{plat}:{lang}")
                print(f"[{lang}] {plat}: NU postez — {e}")
            except Exception as e:  # noqa: BLE001 — contul nu răspunde: aceeași pauză ca la o eroare de postare
                err = guard.redact(f"{type(e).__name__}: {str(e)[:300]}")
                print(f"[{lang}] {plat}: contul nu răspunde ({err}) → {guard.record_error(plat, lang, err)}")
            plan[lang].remove(plat)
        if not plan[lang]:
            del plan[lang]
    return wrong


def _save_tokens(before: dict):
    """TikTok schimbă token-ul de reîmprospătare la folosire: îl salvăm înapoi ca secret (dacă există GH_PAT)."""
    for L, old in before.items():
        new = os.environ.get(f"TT_{L}_REFRESH_TOKEN")
        if new and new != old:
            set_secret(f"TT_{L}_REFRESH_TOKEN", new)


if __name__ == "__main__":
    sys.exit(decide() if "--decide" in sys.argv else run(dry="--dry" in sys.argv))
