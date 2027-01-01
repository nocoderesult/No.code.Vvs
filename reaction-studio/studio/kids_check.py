"""Verificarea completă înainte de orice schimbare urcată (o rulează strategul și o poți rula oricând):

- regulile (rules/platforms.json) sunt complete;
- fiecare variantă pe care o poate alege învățarea există cu adevărat (muzică + ritm, tipar de greșeli, titlu, descriere);
- toate textele, în toate combinațiile, respectă limitele fiecărei platforme și nu conțin cuvinte interzise;
- banca de voci e completă în EN și RO (numele și sunetul fiecărui obiect, replicile jocului) și fișierele există;
- paza și învățarea funcționează pe un istoric simulat;
- token-urile nu ajung în istoricul public, iar paza de identitate oprește conturile care nu sunt Blup.

  python -m studio.kids_check            # iese cu cod 1 dacă ceva nu e în regulă
  python -m studio.kids_check --render   # + randează un episod EN complet (durează câteva minute)
"""
from __future__ import annotations

import contextlib
import datetime as dt
import io
import itertools
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from . import kids_guard as guard
from . import kids_learn, kids_match, kids_texts

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "remotion" / "public"
problems: list[str] = []


def bad(msg: str):
    problems.append(msg)
    print("  ✗", msg)


def check_rules():
    R = guard.rules()
    for k in ("ramp", "slots_utc", "slot_devreme_h", "ore_de_zi", "day_tz", "min_gap_h", "backoff_h", "platforms"):
        if k not in R:
            bad(f"rules/platforms.json: lipsește „{k}”")
    for plat in ("youtube", "instagram", "facebook", "tiktok"):
        P = R.get("platforms", {}).get(plat, {})
        for k in ("max_hashtags", "caption_max"):
            if k not in P:
                bad(f"rules: {plat} fără „{k}”")
    if R.get("platforms", {}).get("youtube", {}).get("made_for_kids") is not True:
        bad("rules: YouTube trebuie să rămână made_for_kids = true")
    top = max(n for _, n in R.get("ramp", {}).get("steps", [[0, 1]]))
    for lang in ("en", "ro"):
        hours = guard.best_hours(lang, top)
        if len(hours) < top:  # altfel limita zilei din ramp nu poate fi atinsă niciodată
            bad(f"rules: slots_utc {lang} are doar {len(hours)} ore bune la {R.get('min_gap_h')} h una de alta, limita ajunge la {top}")
        if any(not 0 <= h <= 23 for h in R.get("slots_utc", {}).get(lang, [])):
            bad(f"rules: slots_utc {lang} trebuie să fie ore între 0 și 23")
    if not 0 <= float(R.get("slot_devreme_h", 0)) < float(R.get("min_gap_h", 2.5)):
        bad("rules: o oră bună nu are voie să se deschidă cu mai mult decât pauza minimă dintre postări")
    for lang in ("en", "ro"):
        a, b = R.get("ore_de_zi", {}).get(lang, (0, 0))
        for h in guard.best_hours(lang, top):
            t = dt.datetime(2026, 12, 20, h, 5, tzinfo=dt.timezone.utc)
            if h in guard.best_hours(lang, 3) and not guard.e_zi(lang, t):
                bad(f"rules: ora bună {h}:00 UTC cade noaptea la publicul {lang.upper()} (ore_de_zi {a}–{b})")


def check_options():
    beats = json.loads((PUB / "kids" / "music" / "beats.json").read_text())
    for m in kids_learn.DIMS["music"]:
        if not (PUB / "kids" / "music" / m).exists() or m not in beats:
            bad(f"muzica {m}: lipsește fișierul sau ritmul din beats.json")
        if m not in kids_match.TRACK_TITLE:
            bad(f"muzica {m}: lipsește titlul pentru credite (TRACK_TITLE)")
    for f in kids_learn.DIMS["fails"]:
        if f not in kids_match.TRIES_PATTERNS:
            bad(f"tiparul de greșeli „{f}” nu există în kids_match.TRIES_PATTERNS")
    for lang in ("en", "ro"):
        for t in kids_learn.DIMS["title"]:
            if t not in kids_texts.MATCH_TITLE[lang]:
                bad(f"titlul „{t}” lipsește în {lang}")
        for c in kids_learn.DIMS["caption"]:
            if c not in kids_texts.MATCH_CAPTION[lang]:
                bad(f"descrierea „{c}” lipsește în {lang}")
    for w in kids_learn.DIMS["wild"]:
        if w not in kids_match.WILD:
            bad(f"categoria „{w}” nu e în kids_match.WILD")
    # cârligele și teaserul (docs/KNOWHOW.md): vocea și titlul există pentru fiecare număr de runde
    if set(kids_learn.DIMS["teaser"]) != {"nu", "da"}:
        bad("teaser: variantele trebuie să fie „nu” și „da”")
    for lang in ("en", "ro"):
        ln = kids_match.lines(lang)
        for h in kids_learn.DIMS["hook"]:
            if h == "h0":
                continue
            if h not in kids_match.HOOK_TITLE[lang] or h not in kids_match.HOOK_LINE:
                bad(f"cârligul „{h}” nu are titlu sau voce în kids_match ({lang})")
                continue
            for n in kids_learn.DIMS["rounds"]:
                if kids_match.HOOK_LINE[h].format(n=n) not in ln:
                    bad(f"cârligul „{h}” ({lang}, {n} runde): lipsește vocea {kids_match.HOOK_LINE[h].format(n=n)}")
        if "tease" not in ln or lang not in kids_match.TEASE_TEXT:
            bad(f"teaserul ({lang}): lipsește vocea „tease” sau textul")


def check_bank():
    from . import kids_objects, kids_voice
    bank = json.loads((PUB / "kids" / "obj" / "bank.json").read_text())
    if len({o["slug"] for o in bank}) != len(bank):
        bad("banca de obiecte: slug-uri duplicate")
    for o in bank:
        for k in ("ro", "en", "cat", "sfx", "ro_say", "ro_show", "color", "theme"):
            if not o.get(k):
                bad(f"obiectul {o['slug']}: lipsește „{k}”")
        if not (PUB / o["img"]).exists():
            bad(f"obiectul {o['slug']}: lipsește ilustrația {o['img']}")
        if o["sfx"] not in kids_voice.SOUND["en"] and o["sfx"] not in kids_voice.SFX_FILE:
            bad(f"obiectul {o['slug']}: sunetul „{o['sfx']}” nu există în kids_voice.SOUND sau SFX_FILE")
        if o.get("theme") not in kids_objects.THEMES:
            bad(f"obiectul {o['slug']}: fundal necunoscut „{o.get('theme')}”")
    if len(bank) < 60:
        bad(f"banca are doar {len(bank)} obiecte: prea puține pentru episoade variate")


# pe YouTube clipurile sunt „pentru copii”, deci comentariile sunt oprite: descrierea de acolo nu trimite la ele
NO_COMMENTS = re.compile(r"comment|comentari|scrie-ne|scrieți|tell us|👇", re.I)
# descrierile nu mai au rând despre desene (cerut pe 18 dec. 2026), doar creditul muzicii (CC BY 4.0 îl cere)
NO_ART_CREDIT = re.compile(r"ilustra|illustrat|personaje și animație|characters and animation|dreamshaper|fluent emoji", re.I)


def check_post(label: str, x: dict, own_music: bool = False):
    """Textele unei postări (docs/KNOWHOW.md, „Descrierile”): titlul încape, fiecare platformă primește cât îi permit
    regulile, fără cuvinte de momeală, iar pe YouTube fără trimiteri la comentarii."""
    R = guard.rules()
    if len(guard.title_for(x)) > R["platforms"]["youtube"]["title_max"] or len(x["title"]) > 100:
        bad(f"{label}: titlul e prea lung ({len(x['title'])})")
    for plat, P in R["platforms"].items():
        cap = guard.caption_for(plat, x)
        if cap.count("#") > P["max_hashtags"]:
            bad(f"{label} {plat}: prea multe hashtag-uri")
        if len(cap) > P["caption_max"]:
            bad(f"{label} {plat}: descriere prea lungă")
    for w in guard.lint(" ".join(x.get(k, "") for k in ("title", "body", "body_yt"))):
        bad(f"{label}: cuvânt de evitat „{w}”")
    if NO_COMMENTS.search(x["title"] + " " + guard.caption_for("youtube", x)):
        bad(f"{label} youtube: trimite la comentarii, dar la clipurile pentru copii ele sunt oprite")
    for k in ("body_yt", "hashtags_yt", "yt_tags"):
        if not x.get(k):
            bad(f"{label}: lipsește „{k}” (textul separat pentru YouTube)")
    if x.get("yt_tags") and len(",".join(x["yt_tags"])) > 450:
        bad(f"{label}: etichetele YouTube depășesc 450 de caractere")
    # emoji puține (feedback 18 dec.: „pui o grămadă de emoji-uri”): cel mult unul în titlu și în textul de Instagram,
    # niciunul în descrierea YouTube
    for k, most in kids_texts.EMOJI_MAX.items():
        if kids_texts.emoji_count(x.get(k, "")) > most:
            bad(f"{label}: „{k}” are {kids_texts.emoji_count(x.get(k, ''))} emoji (cel mult {most})")
    for plat in R["platforms"]:
        if NO_ART_CREDIT.search(guard.caption_for(plat, x)):
            bad(f"{label} {plat}: descrierea are din nou rândul despre desene/ilustrații")
    if own_music and "Kevin MacLeod" in x.get("credit", ""):
        bad(f"{label}: muzica e a noastră, dar textul o dă altcuiva")
    if not own_music and "creativecommons.org/licenses/by/4.0" not in x.get("credit", ""):
        bad(f"{label}: creditul muzicii nu are licența CC BY 4.0 cu adresa ei")


def check_texts():
    bank = json.loads((PUB / "kids" / "obj" / "bank.json").read_text())
    rng = random.Random(5)
    for lang, t, c in itertools.product(("en", "ro"), kids_learn.DIMS["title"], kids_learn.DIMS["caption"]):
        for n in kids_learn.DIMS["rounds"]:
            objs = kids_match.pick(bank, [], rng, n=n)
            m = kids_match.texts(objs, lang, kids_learn.DIMS["music"][0], t, c, ep=128)  # cu „Ep. N”, cel mai lung caz
            check_post(f"umbre {lang} {t}/{c}", m)


def check_match_friends():
    """„Găsește umbra” (v5) cu prietenii desenați: siluetele și cutiile sunt la zi, fiecare are voce în ambele limbi,
    umbrele-momeală sunt altele decât ținta și între ele, iar textele postării sunt curate."""
    if not kids_match.FRIENDS_MODE:
        return
    fs = kids_match.friends()
    meta = json.loads(kids_match.FIT_JSON.read_text()) if kids_match.FIT_JSON.exists() else {}
    fit_ts = (ROOT / "remotion" / "src" / "kids" / "friends" / "fit.ts").read_text()
    if not kids_match.SIL_PNG.exists() or sorted(meta.get("keys", [])) != sorted(o["vec"] for o in fs):
        bad("umbre: siluetele prietenilor nu sunt la zi (python -m studio.kids_friends_fit)")
        return
    for o in fs:
        if f'"{o["vec"]}"' not in fit_ts:
            bad(f"umbre: lipsește cutia lui {o['vec']} din friends/fit.ts (python -m studio.kids_friends_fit)")
    for lang in ("en", "ro"):
        from . import kids_parade
        tr = kids_parade._tracks(lang)
        for o in fs:
            if f"n_{o['slug']}" not in tr:
                bad(f"umbre {lang}: lipsește vocea numelui pentru {o['vec']}")
    for seed in range(12):
        rng = random.Random(seed)
        n = kids_learn.DIMS["rounds"][seed % len(kids_learn.DIMS["rounds"])]
        objs = kids_match.pick_friends([], rng, n=n, wild=kids_learn.DIMS["wild"][seed % len(kids_learn.DIMS["wild"])])
        if len({o["vec"] for o in objs}) != n:
            bad(f"umbre: același prieten de două ori în episod ({[o['vec'] for o in objs]})")
        p = kids_match.props_friends(objs, "ro" if seed % 2 else "en", seed, tease=objs[-1]["slug"])
        seen: set[str] = set()
        for it in p["items"]:
            d = it["decoyVecs"]
            if len(d) != 2 or len(set(d)) != 2 or it["vec"] in d or seen & set(d):
                bad(f"umbre: umbre-momeală greșite pentru {it['vec']}: {d}")
            seen |= set(d) | {it["vec"]}
        for lang, t, c in ((L, kids_learn.DIMS["title"][seed % 3], kids_learn.DIMS["caption"][seed % 4]) for L in ("en", "ro")):
            check_post(f"umbre (prieteni) {lang} {t}/{c}", kids_match.texts(objs, lang, kids_learn.DIMS["music"][0], t, c, ep=128))


def check_voices():
    bank = json.loads((PUB / "kids" / "obj" / "bank.json").read_text())
    for lang in ("en", "ro"):
        tr = json.loads((PUB / "kids" / "v" / lang / "tracks.json").read_text())
        ln = json.loads((PUB / "kids" / "v" / lang / "match.json").read_text())
        for k in ("hook", "last", "outro", "go0", "go1", "go2", "nope0", "nope1", "nope2"):
            if k not in ln or not (PUB / ln[k]["audio"]).exists():
                bad(f"voce {lang}: lipsește replica jocului „{k}”")
        missing = [o["slug"] for o in bank if f"n_{o['slug']}" not in tr or not (PUB / tr[f"n_{o['slug']}"]["audio"]).exists()]
        if missing:
            bad(f"voce {lang}: lipsesc numele pentru {len(missing)} obiecte (ex. {missing[:4]})")
        from . import kids_voice
        have = {**tr, **{f"m_{k}": v for k, v in ln.items()}}
        want = kids_voice.ro_lines() if lang == "ro" else kids_voice.en_lines()
        stale = [k for k, t in want if have.get(k, {}).get("text") != t or have.get(k, {}).get("engine") != kids_voice.ENGINE[lang][0]]
        if stale:
            bad(f"voce {lang}: {len(stale)} replici nu corespund textului din cod (ex. {stale[:4]}): rulează python -m studio.kids_voice {lang}")
        weak = [k for k, v in tr.items() if k.startswith("n_") and v.get("match", 1) < 0.5]
        if weak:
            print(f"  ! voce {lang}: {len(weak)} nume neclare după Whisper (ex. {weak[:4]})")


def randare():
    """Proba randează ce face robotul singur (din 30 decembrie, „Cine face MUUU?”): primele două secunde și jumătate, la jumătate de mărime,
    apoi se uită dacă imaginea chiar e acolo și se mișcă, dacă în prima secundă se întâmplă ceva mare și dacă ceasul nu stă peste Blup."""
    import numpy as np
    from . import kids_cine_face as C
    print("• randare de test („Cine face MUUU?”, primele cadre)")
    job, n = ROOT / "data" / "kids" / "renders" / "proba", 76
    raw = C.imagine(C.recuzita("ro", ["cow", "cat", "duck"]), job, f"--frames=0-{n - 1}", "--scale=0.5")
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(raw), "-vf", "scale=90:160", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    x = np.frombuffer(b, np.uint8).reshape(-1, 160, 90, 3).astype(float); pasi = np.abs(np.diff(x, axis=0)).mean((1, 2, 3))
    yy, xx = np.mgrid[0:160, 0:90]; ceas = np.hypot(xx * 12 + 6 - C.CEAS0[0], yy * 12 + 6 - C.CEAS0[1]) < 88; blup = (x[..., 0] > 190) & (x[..., 1] < 150) & (x[..., 2] > 90) & (x[..., 0] - x[..., 1] > 80)
    sub = blup[:60][:, ceas].mean(1)  # cât din locul ceasului e Blup, la fiecare cadru al primei runde
    if len(x) != n or not 90 < x.mean() < 220 or x.std((1, 2, 3)).min() < 25:
        bad(f"randare: {len(x)} cadre din {n}, lumina medie {x.mean():.0f}, contrastul cel mai mic {x.std((1, 2, 3)).min():.0f}")
    elif np.median(pasi) < .5 or pasi[60:].max() < 10:
        bad(f"randare: imaginea stă pe loc sau animalul nu sare la răspuns (mișcare {np.median(pasi):.2f}, la răspuns {pasi[60:].max():.1f})")
    elif pasi[:30].max() < 6:
        bad(f"randare: în prima secundă nu se întâmplă nimic mare (cea mai mare schimbare e {pasi[:30].max():.1f}; GRESELI 1.26)")
    elif sub.max() > .02:
        bad(f"randare: ceasul stă peste Blup la cadrul {int(sub.argmax())} (GRESELI 6.20)")
    else:
        print(f"  ✓ {raw.relative_to(ROOT)}: {n} cadre, animalul sare la răspuns")


def check_corp():
    """Un singur Blup (GRESELI 2.116): corpul, gura, umerii și ochii din browser (blupJeleu.ts, episodul automat) sunt cei din filme
    (blender/blup.py), pielea n-are găuri (2.118), iar curiosul și uimitul n-au sprâncenele încruntate (2.119)."""
    import importlib.util
    import types
    import numpy as np
    g = subprocess.run(["node", "scripts/jeleu.mjs"], cwd=ROOT / "remotion", capture_output=True, text=True, timeout=90)
    try:
        q = json.loads(g.stdout.splitlines()[-1])
    except (ValueError, IndexError) as e:
        return bad(f"corpul lui Blup: n-a putut fi măsurat ({e}): {g.stderr[-200:]}")
    for nume in ("skimage", "skimage.measure"):  # aici se folosesc doar formulele, nu și plasa făcută de skimage
        if nume not in sys.modules:
            sys.modules[nume] = types.ModuleType(nume)
            sys.modules[nume].marching_cubes = None
    spec = importlib.util.spec_from_file_location("blup_din_filme", ROOT / "blender" / "blup.py"); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
    P = np.array(q["puncte"], np.float32); dif = {"corpul": float(np.abs(B.sd_body(P[:, 0], P[:, 1], P[:, 2]) - np.array(q["corp"])).max())}
    for w in q["gura"]:
        F_ = w["F"]; m = B.mouth2d(P[:, 0] * .3, P[:, 2], B.Pose(open=F_["open"], width=F_["width"], smile=F_["smile"], round=F_["round"]))
        dif[f"gura „{w['nume']}”"] = float(np.abs(m - np.array(w["d"])).max())
    for w in q["umar"]:
        dif[f"brațul la {w['lift']}"] = float(np.abs(np.array(B.arm_pts(w["s"], w["lift"], w["fwd"])) - np.array(w["p"])).max())
    dif["ochii"] = max(abs(q["ochi"]["x"] - B.EYE["x"]), abs(q["ochi"]["z"] - B.EYE["z"]), *(abs(a - b) for a, b in zip(q["ochi"]["r"], B.EYE["r"]))); dif["înălțimea"] = abs(q["inalt"] - B.H)
    rau = [f"{k} cu {v:.3f}" for k, v in dif.items() if not v < .012]
    if rau:
        bad(f"corpul lui Blup din episodul automat nu mai e cel din filme: diferă {', '.join(rau)}")
    if q["gauri"]:
        bad(f"corpul lui Blup are {q['gauri']} muchii deschise: prin gură se vede ce e în spatele lui")
    if [f for f in ("curious", "wow") if q["fete"][f]["tilt"] < 0]:
        bad("fața curioasă sau uimită are sprâncenele încruntate („tilt” sub 0)")


def check_cine_face():
    """„Cine face MUUU?” (studio/kids_cine_face.py), episodul pe care robotul îl face singur: primul răspuns la 2 secunde, un singur scris
    odată, toate vocile la locul lor, muzica pe primul cadru, animale diferite de la un episod la altul, cel mult două pe zi pe un cont."""
    import numpy as np
    from . import kids_autopost, kids_ceas, kids_film, kids_tarie, kids_timp, kids_tv, kids_words
    from . import kids_cine_face as C
    from .kids_scris import LAT, masuri, vorba
    root, a3 = (ROOT / "remotion" / "src" / "Root.tsx").read_text(), (ROOT / "remotion" / "src" / "kids" / "three" / "Animals3D.tsx").read_text()
    if f'id="{C.COMP}"' not in root:
        bad(f"cine face: compoziția {C.COMP} nu e înregistrată în Root.tsx")
    lipsa = [a for a in C.TOATE if f"{a}:" not in a3[a3.find("ANIMALS_3D"):]]
    if lipsa or not set(C.PRIMUL) <= set(C.TOATE) or not set(C.TOATE) == set(C.GLAS) == set(C.O):
        bad(f"cine face: animale fără figurină, nume, glas sau „fă ca…” ({lipsa})")
    # din tufiș se văd doar creștetul și jumătatea de sus a ochilor, nu ciocul sau râtul (GRESELI 2.115): înălțimile din episod sunt cele ale figurinelor
    scena = (ROOT / "remotion" / "src" / "kids" / "three" / "CineFace3D.tsx").read_text(); ochi = dict(re.findall(r"(\w+): ([\d.]+)", re.search(r"export const OCHI[^{]*\{([^}]*)\}", scena)[1]))
    for a, nume in re.findall(r"(\w+): (\w+3D),", a3[a3.find("ANIMALS_3D"):]):
        corp = a3[a3.find(f"export const {nume}:"):]; pana = corp.find("<ToyEye"); y = float(re.search(r"<ToyEye p=\{\[-?[\d.]+, (-?[\d.]+),", corp)[1]) + float(re.findall(r"<group position=\{\[0, ([\d.]+)(?: \+ bob)?, [\d.]+\]\} rotation=", corp[:pana])[-1])
        if a in C.TOATE and abs(float(ochi.get(a, 0)) - y) > .011:
            bad(f"cine face: ochii figurinei „{a}” sunt la {y:.2f}, dar episodul îi crede la {ochi.get(a)}: din tufiș s-ar vedea prea mult sau prea puțin")
    mici = [f"„{' '.join(t)}” ({m:.0f} px)" for lang in ("ro", "en") for a in C.PRIMUL if (m := masuri(*(t := C.titlu(lang, [a])), 1, LAT)[0][1]) < 170]
    if mici:
        bad(f"cine face: titlul din primul cadru iese prea mic: {', '.join(mici)}")
    g = subprocess.run(["node", "scripts/pajiste.mjs", json.dumps([*([r[k] for k in ("s", "snd", "rv", "ex")] for r in C.runde()), C.TOTAL])], cwd=ROOT / "remotion", capture_output=True, text=True, timeout=90)
    try:  # florile din fâșia prin care trec eroii ies prin burta lui Blup (GRESELI 2.113)
        q = json.loads(g.stdout.splitlines()[-1])
        if q["inauntru"] or q["pe_fata"] or not q["inainte_inauntru"] or q["flori"] < .9 * q["inainte"]:
            bad(f"cine face: flori în locul prin care trec eroii sau frunze peste fața lor ({q})")
        if q["ating"]:  # GRESELI 2.123: la drum, Blup trecea prin prietenul abia găsit
            bad(f"cine face: eroii trec unul prin altul în {q['ating']} cadre: {q['unde']}")
        if q["mana"]:  # GRESELI 2.124: mâna scurtă a lui Blup stătea la ciocul raței
            bad(f"cine face: mâna lui Blup stă la gura altcuiva în {q['mana']} cadre: {q['unde']}")
        if q["botul"] or q["ochi"] < 4:  # GRESELI 2.115 și 2.121: la toate animalele, în fiecare cadru, din camera adevărată
            bad(f"cine face: din tufiș se vede botul sau ciocul înaintea întrebării, ori ochii nu se văd deloc ({q['botul']} cadre, ochii {q['ochi']} cadre: {q['cine']})")
    except (ValueError, IndexError, KeyError) as e:
        bad(f"cine face: pajiștea n-a putut fi verificată ({e}): {g.stderr[-200:]}")
    R = C.runde()
    if R[0]["rv"] / C.FPS > 2 or not 20 <= C.TOTAL / C.FPS <= 30:
        bad(f"cine face: primul răspuns vine la {R[0]['rv'] / C.FPS:.1f} s, iar episodul ține {C.TOTAL / C.FPS:.0f} s (trebuie cel mult 2 s și 20–30 s)")
    if any((r["rv"] % C.BAT) or r["rv"] - 3 * C.BAT < r["snd"] for r in R):
        bad("cine face: răspunsurile nu cad pe bătaia muzicii sau ceasul pornește înaintea glasului")
    pat = C.citeste(C.PUB / C.MUZICA, 2)
    if abs(len(pat) / C.SR - C.TOTAL / C.FPS) > .02:
        bad(f"cine face: muzica ține {len(pat) / C.SR:.2f} s, episodul {C.TOTAL / C.FPS:.2f} s (python -m studio.kids_cine_face_muzica pat)")
    m = np.abs(pat).max(1)
    for r in R:  # bătaia ceasului se aude chiar la cadrul ei: fișierul nu s-a decalat la comprimare
        k = round((r["rv"] - 3 * C.BAT) / C.FPS * C.SR); w = m[max(0, k - 2000):k + 3000]
        if abs(int(np.argmax(w > .6 * w.max())) - min(k, 2000)) > .02 * C.SR:
            bad(f"cine face: muzica nu e aliniată cu imaginea la cadrul {r['rv'] - 3 * C.BAT}")
    for lang in ("ro", "en"):
        try:
            V = C.voci(lang)
        except (FileNotFoundError, KeyError) as e:
            bad(f"cine face {lang}: lipsesc voci ({type(e).__name__}: {e})")
            continue
        for a in C.TOATE:
            for fel, x, lim in (("glasul", V["glas"][a], 1.3), ("numele", V["nume"][a], 1.4)):
                if not (PUB / x["audio"]).exists() or x["duration"] > lim or not x.get("amp"):
                    bad(f"cine face {lang}: {fel} pentru „{a}” lipsește sau e prea lung ({x.get('duration')} s)")
            nume = V["nume"][a]
            if nume.get("text", "").strip("!. ") != C.NUME[a][lang == "en"] or (nume.get("match") or 0) < .6:
                bad(f"cine face {lang}: la „{a}” se aude „{nume.get('heard') or nume.get('text')}”, dar scrie „{C.NUME[a][lang == 'en']}”")
        for k in range(0, len(C.TOATE), C.CATE):  # vorba se aude limpede peste muzică (GRESELI 5.10, 5.18)
            slab = [f"„{f}” la cadrul {c}: {d:.0f} dB" for f, c, d in C.peste_pat(C.recuzita(lang, list(C.TOATE[k:k + C.CATE]))) if d < 5]
            if slab:
                bad(f"cine face {lang}: vorbe prea aproape de muzică ({'; '.join(slab)})")
        for k, aa in enumerate(itertools.permutations(C.TOATE, C.CATE)):
            if aa[0] not in C.PRIMUL or (aa[1] != C.TOATE[(C.TOATE.index(aa[0]) + 1) % 9] and aa[2] != C.TOATE[(C.TOATE.index(aa[0]) + 4) % 9]):
                continue  # o parte din combinații ajunge: fiecare animal pe fiecare loc
            p = C.recuzita(lang, list(aa)); W_ = sorted([(a, b) for a, b, *_ in C.vorbe(p)] + [(w[4] if len(w) > 4 else w[0], w[1]) for w in C.ferestre(p)][1:] + [(0, R[0]["rv"] - 3)])
            if any(b > c for (_, b), (c, _) in zip(W_, W_[1:])):
                bad(f"cine face {lang} {aa}: două scrisuri odată pe ecran")
                break
            if any(r["again"] + C.cadre(r["again_t"]) > r["ex"] + 14 for r in p["rounds"]):
                bad(f"cine face {lang} {aa}: glasul de la răspuns ține până în runda următoare")
                break
            x = C.texte(lang, list(aa), k % len(C.JOC[lang])); prima = x["body"].split("\n")
            check_post(f"cine face {lang} {aa}", x, own_music=True)
            if x["body"].count("?") != 1 or "{" in x["body"] + x["body_yt"]:
                bad(f"cine face {lang} {aa}: jocul de acasă pune o a doua întrebare sau are locuri necompletate")
            if len(prima[0]) > 64 or "Blup" not in prima[0][:40] or len(prima[1]) > 90 or prima[2].count("?") != 1 or prima[0].count("?") + prima[1].count("?"):
                bad(f"cine face {lang} {aa}: primele rânduri ale textului nu respectă regula ({prima[:3]})")
            s = C.sondaj(lang)
            if not 2 <= len(s) <= 4 or any(len(x) > 25 for x in s):
                bad(f"cine face {lang} {aa}: sondajul nu are 2–4 răspunsuri scurte ({s})")
        i = lang == "en"
        for txt, fel in [(C.INTREB[i], "alb"), (C.EU[i], "galben"), (C.HIHI[i], "alb"), *((C.NUME[a][i].upper() + "!", "galben") for a in C.TOATE), *((C.GLAS[a][i] + "!", "alb") for a in C.TOATE)]:
            x0, _, x1, _ = vorba(txt, fel).getchannel("A").point(lambda v: 255 * (v > 200)).getbbox()  # literele, fără umbra din jur
            if x1 - x0 > LAT:
                bad(f"cine face {lang}: „{txt}” e prea lat pentru ecran ({x1 - x0} px)")
    # alegerea animalelor: primul e unul cunoscut, iar două episoade la rând pe același cont n-au același prim animal și nici aceeași trupă
    rng, hist = random.Random(3), {"episodes": []}
    vechi = {"ro": None, "en": None}
    for i in range(30):
        lang = ("ro", "en")[i % 2]; aa = C.alege(hist, lang, rng)
        if len(set(aa)) != C.CATE or aa[0] not in C.PRIMUL or not set(aa) <= set(C.TOATE):
            bad(f"cine face: alegerea animalelor nu respectă regulile ({aa})")
        if vechi[lang] and (vechi[lang][0] == aa[0] or len(set(vechi[lang]) & set(aa)) > 1):
            bad(f"cine face: două episoade la rând seamănă prea mult ({vechi[lang]} → {aa})")
        joc = C.joc_nou(hist, lang)
        if any(e["joc"] == joc for e in [e for e in hist["episodes"] if e["lang"] == lang][1 - len(C.JOC[lang]):]):
            bad(f"cine face: jocul de acasă din text se repetă prea repede ({lang}, {joc})")
        vechi[lang] = aa; hist["episodes"].append({"series": C.SERIES, "lang": lang, "objects": aa, "joc": joc})
    # cel mult două pe zi pe un cont, iar rularea programată îl alege doar când nu mai e niciun film nou
    acum = dt.datetime(2027, 3, 3, 18, 0, tzinfo=dt.timezone.utc)
    unu = lambda i, lang="ro": {"ok": True, "id": str(i), "lang": lang, "platform": "instagram", "episode": f"e{i}", "time": "2027-03-03T10:00:00+00:00", "choices": {"format": "cineface"}}  # noqa: E731
    if not C.are_loc([unu(1), unu(2, "en")], "ro", acum) or C.are_loc([unu(1), unu(2)], "ro", acum) or not C.are_loc([unu(1), unu(2)], "ro", acum + dt.timedelta(days=1)):
        bad("cine face: numărul de episoade automate pe zi nu e respectat")
    pastrate = kids_film.pending, kids_tv.auto_ready, kids_tv.langs_for
    try:
        kids_film.pending, kids_tv.auto_ready = (lambda *a, **k: {}), (lambda *a, **k: False)
        kids_tv.langs_for = lambda plan, *a, **k: tuple(lang for lang, plats in plan.items() if "youtube" in plats)
        if kids_autopost.pick_format({"ro": ["instagram"]}, [], acum) != "cuvinte" or kids_autopost.pick_format({"ro": ["instagram"]}, [unu(1), unu(2)], acum) not in ("parada", "nimic"):
            bad("cine face: rularea programată nu îl alege când nu mai e niciun film nou (sau depășește două pe zi)")
        kids_film.pending = lambda *a, **k: {"ro": ("x", ["instagram"])}
        if kids_autopost.pick_format({"ro": ["instagram"]}, [], acum) != "film":
            bad("cine face: un film nou nu mai iese primul")
        # clipul lung al săptămânii vine pe lângă episodul scurt, într-o singură limbă, și niciodată înaintea unui film nou (GRESELI 10.27)
        tot = {"en": ["youtube", "instagram", "facebook"], "ro": ["youtube", "instagram"]}
        kids_tv.auto_ready = lambda *a, **k: True
        if kids_autopost.imparte(tot, [], acum) != (tot, None):
            bad("tv: clipul lung trece înaintea unui film nou")
        kids_film.pending = lambda *a, **k: {}
        rest, lung = kids_autopost.imparte(tot, [], acum)
        if lung != "en" or rest != {"en": ["instagram", "facebook"], "ro": ["youtube", "instagram"]} or tot["en"][0] != "youtube":
            bad(f"tv: clipul lung lasă Instagram sau Facebook fără episod ({lung}, {rest})")
        if kids_autopost.pick_format(rest, [], acum) != "cuvinte":
            bad("tv: în rularea cu clipul lung nu mai iese și episodul scurt")
        kids_tv.auto_ready = lambda *a, **k: False
        if kids_autopost.imparte(tot, [], acum) != (tot, None):
            bad("tv: clipul lung iese înainte să treacă săptămâna")
    finally:
        kids_film.pending, kids_tv.auto_ready, kids_tv.langs_for = pastrate
    if len(kids_ceas.cadran("3", 1.0).getbbox() or ()) != 4:
        bad("cine face: ceasul nu se desenează")
    # tăria sunetului se măsoară și cu ffmpeg-ul de pe GitHub: după rezultat, ffmpeg 7 și 8 mai scriu două rânduri (GRESELI 12.20)
    rez = '[Parsed_loudnorm_0 @ 0x1] \n{\n\t"input_i" : "-32.25",\n\t"target_offset" : "-0.05"\n}\n'
    for coada in ("", "[out#0/null @ 0x2] video:0KiB audio:3000KiB muxing overhead: unknown\nsize=N/A time=00:00:04.00 bitrate=N/A speed=31.2x    \n"):
        try:
            if kids_tarie.masurat(rez + coada) != {"input_i": "-32.25", "target_offset": "-0.05"}:
                bad("tăria sunetului: măsurătoarea lui ffmpeg e citită greșit")
        except ValueError as e:
            bad(f"tăria sunetului: măsurătoarea nu se citește cu orice ffmpeg ({e})")
    # proba se oprește când cade episodul nou; postarea adevărată mai încearcă o dată, apoi trece la varianta veche, dar numai în limba care
    # n-a ieșit (GRESELI 10.26, 10.28)
    pastrate, afara = (C.make, kids_words.make, kids_tv.make, kids_timp.ultima, os.environ.pop(kids_timp.CHEIE, None)), io.StringIO()
    try:
        cad, facute = {"ro": 9}, []
        def nou(langs, *a, **k):
            if cad.get(langs[0], 0) > 0: cad[langs[0]] -= 1; raise ValueError("a căzut")
            facute.append(langs[0]); return [f"nou-{langs[0]}"]
        C.make, kids_words.make, kids_tv.make = nou, (lambda langs, *a, **k: [f"vechi-{langs[0]}"]), (lambda langs, *a, **k: [f"lung-{langs[0]}"])
        with contextlib.redirect_stdout(afara), contextlib.redirect_stderr(io.StringIO()):
            viu = kids_autopost.episod_automat(("en", "ro"), False); cad["ro"] = 1; odata = kids_autopost.episod_automat(("ro", "en"), False); cad["ro"] = 1
            try:
                kids_autopost.episod_automat(("ro",), True); proba = "a trecut"
            except ValueError:
                proba = "s-a oprit"
            # o mașină de trei ori mai înceată: prima limbă a ținut 34 de minute, iar până la postare mai sunt 25
            kids_timp.ultima = 34 * 60; os.environ[kids_timp.CHEIE] = str(int(time.time() + 25 * 60)); incet = kids_autopost.episod_automat(("en", "ro"), False), kids_autopost.clip_lung("en")
            kids_timp.ultima = 13 * 60; iute = kids_autopost.episod_automat(("en", "ro"), False)[0] + kids_autopost.clip_lung("en")
        if viu != (["nou-en", "vechi-ro"], {"format": "ascunde"}) or odata != (["nou-ro", "nou-en"], {"format": "cineface"}) or proba != "s-a oprit" or afara.getvalue().count("::error title=") != 4:
            bad(f"cine face: când cade episodul automat, robotul nu face ce trebuie (o limbă cade mereu: {viu}; cade o dată: {odata}; proba {proba})")
        if incet != ((["nou-en"], {"format": "cineface"}), []) or iute != ["nou-en", "nou-ro", "lung-en"]:
            bad(f"cine face: pe o mașină înceată, prima limbă nu mai pleacă la timp ({incet}; pe una bună: {iute})")
        # o randare care nu se mai termină e oprită cu tot cu copiii ei, iar fără timp rămas nici nu mai pornește
        os.environ[kids_timp.CHEIE] = str(int(time.time()) + 2); t0, oprite = time.monotonic(), 0
        for _ in range(2):
            try: kids_timp.ruleaza(["sh", "-c", "sleep 30 & wait"], ROOT, 60)
            except TimeoutError: oprite += 1
        if oprite != 2 or time.monotonic() - t0 > 8: bad("robotul: o randare care depășește ora postării nu e oprită")
    finally:
        C.make, kids_words.make, kids_tv.make, kids_timp.ultima = pastrate[:4]; os.environ.pop(kids_timp.CHEIE, None)
        if pastrate[4]: os.environ[kids_timp.CHEIE] = pastrate[4]
    limita = re.search(r"setDelayRenderTimeoutInMilliseconds\((\d+)\)", (ROOT / "remotion" / "remotion.config.ts").read_text())
    if not limita or int(limita[1]) < 120000:
        bad("randarea: prima imagine 3D are voie mai puțin de două minute; pe o mașină înceată, robotul renunță la episodul nou (GRESELI 10.28)")
    flux = (ROOT.parent / ".github" / "workflows" / "blup-autopost.yml").read_text()
    if f"timeout-minutes: {kids_timp.LIMITA_MIN}\n" not in flux:
        bad("robotul: limita de timp din kids_timp nu e cea din blup-autopost.yml")


def check_coada():
    """Calendarul din care îi spunem proprietarului când iese un clip (kids_coada) nu promite o oră la care paza l-ar opri: după o postare ieșită
    mai devreme, următoarea stă la cel puțin min_gap_h de ea (GRESELI 13.13)."""
    from . import kids_coada as Q
    acum, pauza, pastrat = dt.datetime(2027, 3, 3, 12, 30, tzinfo=dt.timezone.utc), dt.timedelta(hours=float(guard.rules()["min_gap_h"])), Q.stare
    ieri = {"ok": True, "id": "1", "lang": "ro", "platform": "instagram", "episode": "e1", "time": "2027-03-03T12:12:00+00:00", "choices": {"format": "film", "film": "x"}}
    try:
        Q.stare = lambda nume: [dict(ieri)] if nume == "kids_posts" else {}
        L = Q.coada(2, acum)
    finally:
        Q.stare = pastrat
    ore = [dt.datetime.fromisoformat(ieri["time"]), *(t for t, lg, film, *_ in L if lg == "ro" and film)]
    if len(ore) < 3 or any(b - a < pauza for a, b in zip(ore, ore[1:])) or L != sorted(L, key=lambda x: x[0]):
        bad(f"calendarul postărilor promite ore prea apropiate: {[t.strftime('%d.%m %H:%M') for t in ore[:6]]}")


def check_words():
    """„Cine se ascunde?” (cuvinte v2; din 30 dec. doar rezervă): voci clare pentru fiecare animal și replică, ritm calm, texte curate."""
    import random
    from . import kids_words
    from .kids_words_voice import GAME, WORDS
    root = (ROOT / "remotion" / "src" / "Root.tsx").read_text()
    if 'id="WordsShow"' not in root:
        bad("cuvinte: compoziția WordsShow nu e înregistrată în Root.tsx")
    if f'id="{kids_words.COMP}"' not in root:
        bad(f"cuvinte: compoziția {kids_words.COMP} nu e înregistrată în Root.tsx")
    if kids_words.COMP.endswith("3D"):  # fiecare animal din joc trebuie să aibă figurina 3D (Animals3D.tsx)
        a3 = (ROOT / "remotion" / "src" / "kids" / "three" / "Animals3D.tsx").read_text()
        table = a3[a3.find("ANIMALS_3D"):]
        miss = [s for s in kids_words.POOL if f"{s}:" not in table]
        if miss:
            bad(f"cuvinte 3D: lipsesc figurinele pentru {miss} în Animals3D.tsx (ANIMALS_3D)")
    from . import kids_parade
    for s in kids_words.POOL:  # animalele sunt prietenii desenați de noi (aceiași ca în paradă), nu ilustrații
        cat, _, name = kids_words.vec_of(s).partition("/")
        if cat not in kids_parade.VEC or name not in [a for a, _ in kids_parade.CATS[cat]["items"]] or s not in kids_parade.VEC_COLOR:
            bad(f"cuvinte: „{s}” nu e desenat ({kids_words.vec_of(s)})")
    if not set(kids_words.FIRST) <= set(kids_words.POOL):
        bad("cuvinte: FIRST trebuie să fie din POOL")
    for seed in range(20):
        got = kids_words.pick({"episodes": [{"series": kids_words.SERIES, "objects": kids_words.POOL[:4]}]}, random.Random(seed))
        if len(set(got)) != kids_words.ROUNDS or got[0] not in kids_words.FIRST or set(got) & set(kids_words.POOL[:4]):
            bad(f"cuvinte: alegerea animalelor nu respectă regulile ({got})")
            break
    for lang in ("en", "ro"):
        v = PUB / "kids" / "v" / lang
        words = json.loads((v / "words.json").read_text()) if (v / "words.json").exists() else {}
        tracks = json.loads((v / "tracks.json").read_text()) if (v / "tracks.json").exists() else {}
        want = {f"w_{s}": f"{WORDS[s][0 if lang == 'en' else 1]}!" for s in kids_words.POOL} | GAME[lang]
        for k, text in want.items():
            t = words.get(k)
            if not t:
                bad(f"cuvinte {lang}: lipsește vocea pentru „{k}” (python -m studio.kids_words_voice {lang})")
                continue
            if not (PUB / t["audio"]).exists():
                bad(f"cuvinte {lang}: lipsește fișierul {t['audio']}")
            if t.get("text") != text:
                bad(f"cuvinte {lang}: „{k}” spune „{t.get('text')}”, nu „{text}”")
            if (t.get("match") or 0) < 0.6:
                bad(f"cuvinte {lang}: „{t.get('text')}” nu se aude clar (auzit „{t.get('heard')}”, {t.get('match')})")
            if t["duration"] > 2.2:
                bad(f"cuvinte {lang}: „{t.get('text')}” e prea lungă ({t['duration']} s)")
        for s in kids_words.POOL:
            t = tracks.get(f"s_{s}")
            if not t or not (PUB / t["audio"]).exists():
                bad(f"cuvinte {lang}: lipsește sunetul animalului „{s}”")
        if not words or any(f"w_{s}" not in words for s in kids_words.POOL) or any(k not in words for k in GAME[lang]):
            continue
        sample = kids_words.POOL[: kids_words.ROUNDS]
        tl = kids_words.timeline(kids_words.props(lang, sample, 12))
        secs = tl["total"] / 30
        if not 28 <= secs <= 52:  # v3: animalul își face sunetul și la vedere (+1 s pe rundă)
            bad(f"cuvinte {lang}: episodul are {secs:.1f} s (trebuie 28–52 s: calm, dar fără să plictisească)")
        for i, r in enumerate(tl["rounds"]):
            if r["kAt"] - r["pause"] < 30 or r["rv"] - r["susp"] < 24:
                bad(f"cuvinte {lang}: runda {i + 1} nu lasă destul timp copilului să răspundă")
            if r["ag"] < r["rv"] or r["nAt"] <= r["ag"]:
                bad(f"cuvinte {lang}: runda {i + 1}: animalul trebuie să-și facă sunetul la vedere înainte să-i spună Blup numele")
        for ep in (128, 129):  # cârligul se schimbă de la un episod la altul: verificăm fiecare variantă
            check_post(f"cuvinte {lang} ep{ep}", kids_words.texts(lang, sample, ep))
    for s in kids_words.POOL:
        if not kids_texts.has_the(kids_words.WORDS[s][1]):
            bad(f"cuvinte: lipsește forma cu articol pentru „{kids_words.WORDS[s][1]}” (kids_texts.THE_RO)")


def check_parade():
    """„10 prieteni cu Blup” (parada 3D): pentru fiecare categorie gata, desenele, vocile, durata și textele sunt în regulă.
    O categorie care nu e gata încă (desene sau voci lipsă) nu e o greșeală: autopostarea pur și simplu n-o alege."""
    from . import kids_parade

    if 'id="ParadeShow"' not in (ROOT / "remotion" / "src" / "Root.tsx").read_text():
        bad("parada: compoziția ParadeShow nu e înregistrată în Root.tsx")
    cats = kids_parade.ready()
    for cat in kids_parade.CATS:
        miss = kids_parade.missing(cat)
        print(f"  {cat}: {'gata' if not miss else 'nu e gata (' + '; '.join(miss[:3]) + ('…' if len(miss) > 3 else '') + ')'}")
    art = json.loads(kids_parade.ART.read_text()) if kids_parade.ART.exists() else {}
    for k, v in art.items():
        if not (PUB / v["img"]).exists():
            bad(f"parada: lipsește desenul {v['img']} ({k})")
    for cat in cats:
        for lang in ("en", "ro"):
            items = kids_parade.order(cat, random.Random(5))
            p = kids_parade.props(lang, cat, items)
            for it in p["items"]:
                for tr in (it["nameLine"], it.get("sound")):
                    if tr and tr.get("match", 1) < 0.5 and tr.get("engine") != "kokoro":
                        bad(f"parada {cat} {lang}: „{tr.get('text')}” nu se aude clar (auzit „{tr.get('heard')}”)")
                    if tr and tr["duration"] > 2.6:
                        bad(f"parada {cat} {lang}: „{tr.get('text')}” e prea lungă ({tr['duration']} s)")
            secs = kids_parade.timeline(p)["total"] / 30
            # cu întrebarea „Cine vine?” și pauza pentru răspuns, fiecare prieten durează ~4,6 s
            if not 30 <= secs <= 60:
                bad(f"parada {cat} {lang}: clipul are {secs:.1f} s (trebuie 30–60 s)")
            # cel mai lung caz: cu „Data viitoare” la final
            for ep in (129, 130):  # celelalte variante de cârlig
                check_post(f"parada {cat} {lang} ep{ep}", kids_parade.texts(lang, cat, [s for _, s in items], ep))
            x = kids_parade.texts(lang, cat, [s for _, s in items], 128, next(iter(kids_parade.NEXT)))
            nt = kids_texts.NEXT_TIME[lang].split(":")[0]
            if nt not in x["body"] or nt not in x["body_yt"]:
                bad(f"parada {cat} {lang}: lipsește rândul „Data viitoare” din descriere")
            if lang == "ro":
                for s_ in [s for _, s in items]:
                    if not kids_texts.has_the(kids_parade._name(s_, "ro", kids_parade._bank())):
                        bad(f"parada {cat}: lipsește forma cu articol pentru „{kids_parade._name(s_, 'ro', kids_parade._bank())}” (kids_texts.THE_RO)")
            check_post(f"parada {cat} {lang}", x)
    # postarea automată alege doar categoriile desenate de noi (nu și pe cele cu desene AI)
    cats = kids_parade.postable()
    if not cats and not kids_parade.PAUSED:
        bad("parada: nicio categorie desenată de noi nu e gata, dar parada nu e pe pauză")
    if any(c not in kids_parade.VEC for c in kids_parade.available({"episodes": []})):
        bad("parada: postarea automată ar putea alege o categorie cu desene AI")
    # categoria se repetă cel mult o dată pe săptămână
    now = dt.datetime.now(dt.timezone.utc)
    if cats:
        hist = {"episodes": [{"series": kids_parade.SERIES, "cat": cats[0], "time": (now - dt.timedelta(days=1)).isoformat()}]}
        if cats[0] in kids_parade.available(hist, now):
            bad("parada: o categorie folosită ieri ar fi aleasă din nou")
        # conturile EN și RO au public diferit: ce s-a postat ieri pe RO e încă nou pentru EN, nu și pentru RO
        hist = {"episodes": [{"series": kids_parade.SERIES, "cat": cats[0], "langs": ["ro"],
                              "time": (now - dt.timedelta(days=1)).isoformat()}]}
        if cats[0] in kids_parade.available(hist, now, ("ro",)) or cats[0] not in kids_parade.available(hist, now, ("en",)):
            bad("parada: repetarea categoriei nu se socotește separat pe fiecare limbă")
        if kids_parade.pick(hist, ("ro",)) == cats[0] and len(cats) > 1:
            bad("parada: pe RO s-ar alege din nou categoria de ieri")
        # categoriile nou desenate ies primele, în ordinea în care le-am desenat, separat pe fiecare limbă
        if kids_parade.pick({"episodes": []}) != cats[0]:
            bad("parada: la început nu se alege prima categorie desenată")
        if cats[0] in kids_parade.fresh(hist, ("ro",)) or cats[0] not in kids_parade.fresh(hist, ("en",)):
            bad("parada: „nepostată încă” nu se socotește separat pe fiecare limbă")
        if set(kids_parade.fresh({"episodes": []})) != set(cats):
            bad("parada: fără istoric, toate categoriile desenate ar trebui să fie noi")


CULORI_SCRISE = {"ROȘU": "rosu", "RED": "rosu", "GALBEN": "galben", "YELLOW": "galben", "ALBASTRU": "albastru", "BLUE": "albastru",
                 "PORTOCALIU": "portocaliu", "ORANGE": "portocaliu", "VERDE": "verde", "GREEN": "verde", "MOV": "mov", "PURPLE": "mov", "ROZ": "roz", "PINK": "roz"}


NUMERE_SPUSE = {"ro": "unu doi trei patru cinci șase șapte opt nouă zece".split(), "en": "one two three four five six seven eight nine ten".split()}
FARA_SENS = {"ro": {"și", "de", "la"}, "en": {"and", "from", "to"}}  # cuvintele de legătură din primul rând


def spus(film: str, lang: str) -> str:
    """Tot ce se aude și se scrie într-un film, cu litere mici."""
    from . import kids_carlige, kids_film_check
    vorbe = " ".join(v[2] for v in kids_carlige.vorbe(film, lang))
    modul = {"make": "tobogan"}.get(m := kids_carlige.FILM[film]["modul"], m)
    if modul in kids_film_check.MONTAJ:
        M = kids_film_check.montaj(modul)
        voce = {k: v["text"] for q in M.SETURI for k, v in json.loads((PUB / "kids" / "v" / lang / f"{q}.json").read_text()).items()}
        vorbe += " " + " ".join(voce.get(k, "") for k in dict(M.SAY))
    return vorbe.lower()


def check_lectii():
    """Lecția fiecărui film, scrisă pe nume (studio/kids_lectii.py): e adevărată, se citește întreagă și nu acoperă nimic."""
    from . import kids_carlige as C, kids_coperti, kids_film, kids_lectii as L, kids_scris

    fara = [f for f in kids_film.FILMS if (f in L.FILM) == (f in L.FARA)]
    if set(L.RASPUNS) != set(kids_film.FILMS) or any(s is not None and not 0 < s < 30 for s in L.RASPUNS.values()):
        bad(f"lecții: fiecare film are scrisă secunda primului răspuns (kids_lectii.RASPUNS): {set(L.RASPUNS) ^ set(kids_film.FILMS)}")
    if fara or not all(L.FARA.values()):
        bad(f"lecții: fiecare film are o lecție (kids_lectii.FILM) sau motivul pentru care nu are (FARA): {fara}")
    for film in L.FILM:
        for lang in kids_film.limbi(film):
            r = L.rand(film, lang)
            if len(r) > 64 or "Blup" not in r[:40] or not r.endswith(".") or "?" in r or kids_texts.emoji_count(r) or guard.lint(r):
                bad(f"lecții: {film} {lang}: primul rând are cel mult 64 de caractere, cu „Blup” în primele 40, fără întrebare și fără emoji („{r}”)")
            if kids_film.texts(film, lang, "rezultat")["body"].split("\n")[0] != r:
                bad(f"lecții: {film} {lang}: textul nu începe cu lecția")
            aude = spus(film, lang)
            for w in re.findall(r"\w+", r.split("Blup", 1)[1].lower()):  # ce promite rândul chiar se aude (sau se scrie mare) în film
                if w in FARA_SENS[lang]:
                    continue
                q = NUMERE_SPUSE[lang][int(w) - 1] if w.isdigit() and 0 < int(w) <= 10 else w
                if not re.search(rf"\b{re.escape(q[:5] if len(q) > 5 else q)}", aude) and not (w.isdigit() and re.search(rf"\b{w}\b", aude)):
                    bad(f"lecții: {film} {lang}: „{w}” e în primul rând al textului, dar nu se aude în film")
            x0, y0, x1, y1 = L.cutia(film, lang)
            if x0 < kids_scris.MARGINE or x1 > kids_scris.W - kids_scris.MARGINE or y0 < 285 or y1 > 1660:
                bad(f"lecții: {film} {lang}: plăcuța iese din partea care se vede ({x0:.0f}–{x1:.0f} × {y0:.0f}–{y1:.0f})")
            for tip in C.TIPURI:  # titlul mare și plăcuța stau pe ecran deodată
                h = kids_scris.masuri(*C.ECRAN[film][lang][tip][:2])[3]; y = C.FILM[film]["y"]
                if y0 < y + h / 2 + 12 and y - h / 2 - 12 < y1:
                    bad(f"lecții: {film} {lang} {tip}: plăcuța ({y0:.0f}–{y1:.0f}) calcă titlul ({y - h / 2:.0f}–{y + h / 2:.0f})")
            if film in kids_coperti.FILM:
                for q in kids_coperti.peste_fete(film, lang):
                    bad(f"lecții: coperta {film} {lang}: {q}")


def check_ceas():
    """Ceasul de ghicit (studio/kids_ceas.py): cifrele cad pe bătăi, stă în partea care se vede, nu calcă nimic scris, iar cu el clipul rămâne
    la aceeași tărie și la aceeași lungime. (Fețele le verifică kids_carlige.peste_fete, la „greșeli”.)"""
    import subprocess
    from concurrent.futures import ThreadPoolExecutor

    from PIL import Image

    from . import kids_carlige as C, kids_ceas as K, kids_film

    for film in K.CEAS:
        if film not in kids_film.FILMS:
            bad(f"ceas: {film} nu e un film")
            continue
        for lang in kids_film.limbi(film):
            W, S = K.CEAS[film][lang], C.scrise(film, lang)
            for w, (a, b, x0, y0, x1, y1) in zip(W, K.cutii(film, lang)):
                if w[0] % K.BATAIE or not 2.5 * K.BATAIE < w[1] - w[0] <= 3.5 * K.BATAIE or not 0 <= a <= w[0] or b > C.FILM[film]["n"]:
                    bad(f"ceas: {film} {lang}: {w[0]}–{w[1]} nu începe pe o bătaie sau nu ține trei bătăi")
                # sus trece numele contului (până la ~215), în dreapta sunt butoanele (de la 925, între 1038 și 1613); coperta nu are ceas
                if x0 < C.T.MARGINE or y0 < 250 or y1 > 1635 or x1 > (925 if y1 > 1038 and y0 < 1613 else C.T.W - C.T.MARGINE):
                    bad(f"ceas: {film} {lang}: la {w[0]} iese din partea care se vede ({x0}–{x1} × {y0}–{y1})")
                for c, d, t, u0, v0, u1, v1 in S:
                    if a < d and c < b and x0 < u1 and u0 < x1 and y0 < v1 and v0 < y1:
                        bad(f"ceas: {film} {lang}: la {w[0]} stă peste „{t}”")
            if any(q[1] > p[0] for q, p in zip(K.cutii(film, lang), K.cutii(film, lang)[1:])):
                bad(f"ceas: {film} {lang}: două ceasuri deodată")
        im, lg = Image.new("RGB", (C.T.W, C.T.H)), kids_film.limbi(film)[0]
        w = K.CEAS[film][lg][-1]
        if K.pune(im, film, lg, w[1]) is not im or K.pune(im, film, lg, w[0] + 6) is im:
            bad(f"ceas: {film}: nu apare la întrebare sau nu pleacă la răspuns")

    def tarie(x):
        t = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(x), "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        s = t.rsplit("Summary:", 1)[1]
        return float(re.search(r"I:\s+(-?[\d.]+)", s)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", s)[1]), re.findall(r"time=(\S+)", t)[-1]

    def proba(q):
        film, lang = q
        src = ROOT / "filme" / f"{film}-{lang}.mp4"
        a, b = tarie(src), tarie(K.sunet(src, film, lang, tmp / f"{film}-{lang}.m4a"))
        if abs(a[0] - b[0]) > .3 or not -15 <= b[0] <= -13 or b[1] > -.8 or a[2] != b[2]:
            bad(f"ceas: {film} {lang}: cu ceasul, sunetul are {b[0]} LUFS, vârful {b[1]} dB și {b[2]} (filmul: {a})")

    tmp = Path(tempfile.mkdtemp())
    with ThreadPoolExecutor(3) as e:
        list(e.map(proba, [(f, q) for f in K.CEAS for q in ("ro", "en") if kids_film.ready(f, q)]))


def check_film():
    """Clipurile din Blender (studio/kids_film.py): textele, amprenta fișierelor, fiecare film o singură dată pe cont."""
    from . import kids_carlige, kids_film

    if kids_carlige.TIPURI != kids_film.TIPURI or set(kids_carlige.FILM) != set(kids_film.FILMS):
        bad("film: titlurile mari (kids_carlige) nu se potrivesc cu filmele (kids_film)")
    for film, x in kids_film.FILMS.items():
        L = kids_film.limbi(film)  # un episod făcut pentru un singur cont are totul doar în limba lui
        if not L or not set(L) == set(x["sha256"]) == set(x["sondaj"]) == set(kids_carlige.limbi(film)) == set(kids_carlige.VORBE[film]):
            bad(f"film {film}: limbile textelor, ale fișierelor, ale sondajului și ale scrisului nu se potrivesc")
            continue
        for lang in L:
            for tip in kids_film.TIPURI:
                t = kids_film.texts(film, lang, tip)
                check_post(f"film {film} {lang} {tip}", t, own_music=True)
                if not t["title"].endswith("#shorts"):
                    bad(f"film {film} {lang}: titlul nu se termină cu #shorts")
                prim = t["body"].split("\n")[0]
                if len(prim) > 90 or len(prim.split()) > 13 or kids_texts.emoji_count(prim) or "?" in prim:
                    bad(f"film {film} {lang} {tip}: primul rând are {len(prim)} de caractere și {len(prim.split())} cuvinte (cel mult 90 și 13, fără emoji și fără întrebare)")
                if t["body"].split("\n\n")[0].count("?") != 1 or t["body"].count("?") != 1:
                    bad(f"film {film} {lang} {tip}: textul are nevoie de o singură întrebare, în primul paragraf")
                sus, jos = kids_carlige.ECRAN[film][lang][tip][:2]
                if (sus + jos).upper() != sus + jos or not all(2 <= len(z) <= 16 for z in (sus, jos)) or guard.lint(f"{sus} {jos}"):
                    bad(f"film {film} {lang} {tip}: titlul mare e scris greșit („{sus} / {jos}”)")
            for scris, fel in [(v[2], v[3]) for v in kids_carlige.vorbe(film, lang)] + [(kids_carlige.ECRAN[film][lang][tip][1], kids_carlige.culoare(film, lang, tip)) for tip in kids_film.TIPURI]:
                gresit = {CULORI_SCRISE[w] for w in re.findall(r"\w+", scris) if w in CULORI_SCRISE} - {fel}
                if gresit:  # la o lecție de culori, „GALBEN” scris cu portocaliu e o greșeală
                    bad(f"film {film} {lang}: „{scris}” e scris cu {fel}, nu cu {', '.join(sorted(gresit))}")
            if len({kids_film.texts(film, lang, tip)["body"] for tip in kids_film.TIPURI}) != 3:
                bad(f"film {film} {lang}: cele trei texte nu sunt diferite")
            if x["sha256"].get(lang) and not re.fullmatch(r"[0-9a-f]{64}", x["sha256"][lang]):
                bad(f"film {film} {lang}: amprenta fișierului e greșită")
            elif x["sha256"].get(lang):
                try:
                    kids_film.fetch(film, lang)
                except (OSError, RuntimeError) as e:
                    bad(f"film {film} {lang}: fișierul de postat lipsește sau e altul ({e})")
            s = x.get("sondaj", {}).get(lang)
            if s is None:  # sondajul de sub Reel: întrebarea lui e textul postării, deci stă în primul paragraf, singură (mai sus)
                bad(f"film {film} {lang}: lipsește sondajul de sub Reel")
            else:
                if not 2 <= len(s) <= 4 or len(set(s)) != len(s) or not all(1 <= len(o) <= kids_film.SONDAJ_MAX for o in s):
                    bad(f"film {film} {lang}: sondajul vrea 2–4 răspunsuri diferite, de cel mult {kids_film.SONDAJ_MAX} de caractere ({s})")
                for w in guard.lint(" ".join(s)):
                    bad(f"film {film} {lang}: cuvânt de evitat în sondaj „{w}”")
        for k in ("de_la", "pana"):
            if x.get(k) and not re.fullmatch(r"20\d\d-\d\d-\d\d", x[k]):
                bad(f"film {film}: data „{k}” e scrisă greșit ({x[k]})")
        if not 8 <= x.get("coperta_ms", kids_film.COPERTA_MS) * .024 < kids_carlige.FILM[film]["pana"] - 4:
            bad(f"film {film}: coperta nu e luată cât timp titlul e întreg pe ecran")
        if x.get("cover_ms") and not 0 <= x["cover_ms"] / 1000 <= x["secunde"]:
            bad(f"film {film}: coperta e în afara clipului")
    film = next(iter(kids_film.FILMS))
    keep = kids_film.FILMS[film]["sha256"]
    until = kids_film.ASTEAPTA_PANA
    try:
        t0 = dt.datetime(2026, 12, 22, 1, 0, tzinfo=dt.timezone.utc)
        kids_film.ASTEAPTA_PANA = "2026-12-22T04:00:00+00:00"
        full0 = {f: x["sha256"] for f, x in kids_film.FILMS.items()}
        for x in kids_film.FILMS.values():
            x["sha256"] = {"ro": "", "en": ""}
        if not kids_film.hold([], t0) or kids_film.hold([], t0 + dt.timedelta(hours=3, minutes=1)):
            bad("film: așteptarea filmului nou nu ține exact până la ora fixată")
        kids_film.FILMS[film]["sha256"] = {"ro": "0" * 64, "en": ""}
        if kids_film.hold([], t0):
            bad("film: așteptarea continuă și după ce filmul e gata")
        for f, h in full0.items():
            kids_film.FILMS[f]["sha256"] = h
    finally:
        kids_film.ASTEAPTA_PANA = until
        kids_film.FILMS[film]["sha256"] = keep
    try:
        kids_film.FILMS[film]["sha256"] = {"ro": "0" * 64, "en": ""}
        plan = {"ro": ["youtube", "instagram", "facebook"], "en": ["youtube"]}
        post = lambda pl, ok=True: {"ok": ok, "lang": "ro", "platform": pl, "id": "1", "choices": {"format": "film", "film": film}}  # noqa: E731
        only = {film: kids_film.FILMS[film]}
        full = dict(kids_film.FILMS)
        kids_film.FILMS.clear()
        kids_film.FILMS.update(only)
        try:
            if kids_film.pending(plan, []) != {"ro": (film, ["youtube", "instagram", "facebook"])}:
                bad("film: un film nou nu e pus la postat (sau e pus unul care nu e gata)")
            if kids_film.pending(plan, [post("youtube"), post("instagram", False)]) != {"ro": (film, ["instagram", "facebook"])}:
                bad("film: după o postare reușită doar pe YouTube trebuie reluate exact celelalte canale")
            if kids_film.pending(plan, [post(p) for p in plan["ro"]]):
                bad("film: ar ieși a doua oară pe același cont")
            kids_film.FILMS[film] = {**only[film], "sha256": {"ro": "0" * 64, "en": "0" * 64}, "de_la": "2026-12-25", "pana": "2026-12-25"}
            zi = lambda lg, d, h: lg in kids_film.pending(plan, [], dt.datetime(2026, 12, d, h, 30, tzinfo=dt.timezone.utc))  # noqa: E731
            if zi("ro", 24, 21) or not zi("ro", 24, 22) or not zi("ro", 25, 21) or zi("ro", 25, 22):
                bad("film: un film de sărbătoare trebuie postat doar în zilele lui, după ora României")
            if zi("en", 25, 4) or not zi("en", 25, 5) or not zi("en", 26, 4) or zi("en", 26, 5):
                bad("film: un film de sărbătoare trebuie postat doar în zilele lui, după ora din New York")
            altul = {**only[film], "sha256": {"ro": "0" * 64, "en": "0" * 64}}
            altul.pop("de_la", None), altul.pop("pana", None)
            kids_film.FILMS.clear()
            kids_film.FILMS.update({"altul": altul, film: {**altul, "de_la": "2026-12-25", "pana": "2026-12-28"}})
            primul = lambda d: kids_film.pending(plan, [], dt.datetime(2026, 12, d, 6, 0, tzinfo=dt.timezone.utc))["ro"][0]  # noqa: E731
            if (primul(24), primul(25), primul(28), primul(29)) != ("altul", film, film, "altul"):
                bad("film: în zilele lui, un film de sărbătoare trebuie să iasă înaintea celorlalte")
        finally:
            kids_film.FILMS.clear()
            kids_film.FILMS.update(full)
    finally:
        kids_film.FILMS[film]["sha256"] = keep


def check_greseli():
    """Greșelile din docs/GRESELI.md pe care le poate opri un program (numerele sunt cele de acolo)."""
    from PIL import Image

    from . import kids_carlige as C, kids_film_check, kids_slide_voice

    for film in kids_film_check.MONTAJ:
        M = kids_film_check.montaj(film)
        for lang in C.limbi(M.NUME) if M.NUME in C.ECRAN else ("ro", "en"):
            seturi = [json.loads((PUB / "kids" / "v" / lang / f"{q}.json").read_text()) for q in M.SETURI]
            if duble := sorted({k for a, b in itertools.combinations(seturi, 2) for k in a.keys() & b.keys()}):
                bad(f"greșeli 4.11: {film} {lang}: aceeași cheie în două seturi de voci ({duble})")
            voce = {k: v for q in seturi for k, v in q.items()}
            for k, f in dict(M.SAY).items():
                if k not in voce or M.N / M.FPS - f / M.FPS - voce[k]["duration"] < -.08:  # la „Toboganul”, ultimele sutimi ale înregistrării sunt liniște
                    bad(f"greșeli 4.6: {film} {lang}: replica „{k}” lipsește sau trece de sfârșitul clipului")
                    continue
                lead, gol, fine = kids_slide_voice.curat(voce[k]["amp"], voce[k]["duration"], voce[k]["text"])
                if lead > .35 or gol > .45:
                    bad(f"greșeli 4.20: {film} {lang}: „{voce[k]['text']}” începe târziu ({lead:.2f} s) sau are o pauză în mijloc ({gol:.2f} s)")
                if (z := getattr(M, "PANA", {}).get(k)) and f + fine * M.FPS > z:
                    bad(f"greșeli 4.19: {film} {lang}: „{voce[k]['text']}” ține până la cadrul {f + fine * M.FPS:.0f}, peste poanta de la {z}")
    for p in sorted((ROOT / "blender").glob("*.py")):  # 3.1: două cadre la rând cu aceeași poză = personaj negru
        for corp in re.findall(r"    def render\(s, path\):.*?(?=\n    def |\n\S|\Z)", p.read_text(), re.S):
            if "render.render(" in corp and "altfel(" not in corp:
                bad(f"greșeli 3.1: blender/{p.name} randează fără lume.altfel")
    for film, x in C.FILM.items():
        if not 370 <= x["y"] <= 1550 or not all(285 <= v[4] <= 1635 for lang in C.limbi(film) for v in C.vorbe(film, lang)):  # grila 3:4 de pe Instagram
            bad(f"greșeli 6.4: {film}: un titlu sau o vorbă iese din partea care se vede în grilă")
        if (lung := max([C.T.masuri(*C.ECRAN[film][lang][tip][:2])[4] for lang in C.limbi(film) for tip in C.TIPURI] + [C.T.masuri_vorba(v[2], v[3])[1] for lang in C.limbi(film) for v in C.vorbe(film, lang)])) > (sigur := C.T.W - 2 * C.T.MARGINE - 60):
            bad(f"greșeli 6.16: {film}: un scris lat de {lung:.0f} px ajunge în marginea pe care o taie telefoanele înalte (cel mult {sigur})")
        if x["modul"] != "trei" and C.fete(x["modul"]).get("pas", 2) > 2:
            bad(f"greșeli 8.9: {film}: lista fețelor e prea rară, se face din 2 în 2 cadre")
        for q in C.fete_taiate(film):
            bad(f"greșeli 2.33: {film}: marginea ecranului taie o față: {q}")
        for q in C.fete_acoperite(film):
            bad(f"greșeli 2.67: {film}: brațul sau trupul cuiva trece prin fața altuia: {q}")
        for q in C.fete_cu_ceva_mic(film):
            bad(f"greșeli 1.7: {film}: ceva mic trece prin fața unei fețe: {q}")
        for q in C.brate_jos(film):
            bad(f"greșeli 2.104: {film}: un braț scurt stă întins, jos, spre alt personaj: {q}")
        for lang in C.limbi(film):
            for a, b, t, *_ in C.vorbe(film, lang):
                if b - a < 5:  # cea mai scurtă vorbă rostită are 5 cadre
                    bad(f"greșeli 6.9: {film} {lang}: „{t}” stă doar {b - a} cadre")
                if a < x["pana"] or b > (x["capat"] or x["n"]):
                    bad(f"greșeli 6.13: {film} {lang}: „{t}” ({a}–{b}) e pe ecran în același timp cu titlul sau cu ultima vorbă")
            if x["modul"] != "trei":  # clipul făcut în afara Blenderului nu are lista fețelor
                for q in C.peste_fete(film, lang):
                    bad(f"greșeli 6.1: {film} {lang}: scrisul trece peste o față: {q}")
    urat = kids_film_check.urat
    if not urat("Hot. Cold. F" + "uck. Down.", "en") or urat("Can you count? One, two. Cock-a-doodle-doo! Duck. Pass!", "en") or urat("Mov! Pui! Pisica face miau! Cutie!", "ro"):
        bad("4.29: o vorbă urâtă nu e prinsă la ascultare sau una curată e luată drept urâtă")
    for fel, greu in (("roz", True), ("galben", False)):  # 6.14: proba măsurătorii, pe o podea roz
        im = Image.new("RGBA", (C.W, C.H), (196, 22, 128, 255)); C.T.pune_vorba(im, [(0, 24, "BLUP!", fel, 1400)], 12, 1400)
        if C.greu_de_citit(fel, *C.citet(im, "BLUP!", fel, 1400)) != greu:
            bad(f"greșeli 6.14: măsurătoarea scrisului greu de citit nu mai merge („{fel}” pe roz)")
    doc = (ROOT / "docs" / "GRESELI.md").read_text()
    nr = re.findall(r"^\| (\d+\.\d+) \|", doc, re.M)
    if len(set(nr)) != len(nr) or any(int(b.split(".")[1]) != int(a.split(".")[1]) + 1 for a, b in zip(nr, nr[1:]) if a.split(".")[0] == b.split(".")[0]):
        bad("docs/GRESELI.md: numerele trebuie să fie unice și în ordine")
    if "GRESELI.md" not in (ROOT / "docs" / "STRATEG.md").read_text():
        bad("docs/STRATEG.md nu mai trimite la GRESELI.md")


def check_tv():
    """„Marea paradă a lui Blup” (clipul lung pentru YouTube): toate paradele intră, durata e de clip lung, capitolele
    sunt valide pentru YouTube (primul la 0:00, cel puțin 3, fiecare de cel puțin 10 s), textele sunt curate, iar
    rulările programate îl fac cel mult o dată pe săptămână și abia după ce primul a fost postat la cerere."""
    from . import kids_parade, kids_tv

    root = (ROOT / "remotion" / "src" / "Root.tsx").read_text()
    for comp in ("ParadeTV", "ParadeThumb"):
        if f'id="{comp}"' not in root:
            bad(f"tv: compoziția {comp} nu e înregistrată în Root.tsx")

    if not set(kids_tv.ORDER) <= set(kids_parade.postable()):
        print(f"  tv: nu toate paradele sunt gata ({sorted(set(kids_tv.ORDER) - set(kids_parade.postable()))}); clipul lung așteaptă")
        return
    for c in kids_tv.THUMB_CAST:
        if c["vec"].split("/")[0] not in kids_tv.ORDER:
            bad(f"tv: coperta are un prieten dintr-o categorie care nu e în clip ({c['vec']})")
    for lang in ("en", "ro"):
        if not kids_tv.THUMB_TITLE[lang] or kids_texts.emoji_count(" ".join(kids_tv.THUMB_TITLE[lang])):
            bad(f"tv {lang}: tăblița de pe copertă e goală sau are emoji")
    for ep in (1, 2):
        cats = kids_tv.order(ep)
        if sorted(cats) != sorted(kids_tv.ORDER):
            bad(f"tv: ordinea episodului {ep} nu are fiecare paradă o singură dată")
        for lang in ("en", "ro"):
            p = kids_tv.props(lang, cats, kids_tv.lineup(cats, 7))
            if not all(pp.get("cont") for pp in p["parts"][:-1]) or p["parts"][-1].get("cont"):
                bad(f"tv {lang}: doar ultima paradă trebuie să se încheie cu „pa-pa”")
            secs = kids_tv.total_sec(p)
            if not 240 <= secs <= 480:
                bad(f"tv {lang}: clipul are {secs:.0f} s (trebuie 4–8 minute)")
            ch = kids_tv.chapters(p)
            if ch[0][0] != 0 or len(ch) < 3 or any(b[0] - a[0] < 10 for a, b in zip(ch, ch[1:])) or secs - ch[-1][0] < 10:
                bad(f"tv {lang}: capitolele nu sunt valide pentru YouTube ({ch})")
            m = kids_tv.texts(lang, p)
            check_post(f"tv {lang} ep{ep}", m)
            if "#shorts" in m["title"].lower():
                bad(f"tv {lang}: titlul clipului lung are #shorts")
            body = guard.caption_for("youtube", m)
            if any(kids_tv.stamp(t) not in body for t, _ in ch):
                bad(f"tv {lang}: capitolele lipsesc din descrierea YouTube")
            if len(", ".join(m["yt_tags"])) > 450:
                bad(f"tv {lang}: etichetele YouTube depășesc limita (500 de caractere)")
    now = dt.datetime.now(dt.timezone.utc)
    week = {"episodes": [{"id": "tv-x", "series": kids_tv.SERIES, "langs": ["ro"], "time": (now - dt.timedelta(days=2)).isoformat()}]}
    if kids_tv.due(week, "ro", now) or not kids_tv.due(week, "en", now):
        bad("tv: săptămâna dintre clipurile lungi nu se socotește separat pe fiecare limbă")
    plan = {"en": ["youtube", "instagram"], "ro": ["instagram"]}
    if kids_tv.auto_ready(plan, [], now):
        bad("tv: o rulare programată ar face clipul lung înainte ca primul să fie postat la cerere")
    # coperta refuzată se reîncearcă doar pe clipurile lungi, cel mult o dată la 12 ore (aici fără secrete: nu se atinge nimic)
    recs = [{"platform": "youtube", "ok": True, "episode": "nu-e-tv", "lang": "en", "id": "x"},
            {"platform": "youtube", "ok": True, "episode": "nu-e-tv", "lang": "ro", "id": "y", "thumb": True}]
    if kids_tv.fix_thumbs(recs, now) or any("thumb_try" in r for r in recs):
        bad("tv: reîncercarea copertei atinge și clipuri care nu sunt lungi")


def check_tv_gata():
    """Clipurile lungi din Blender (kids_tv.GATA): textele, capitolele, fișierele; ies o dată pe canal, doar pe YouTube, doar în
    sezonul lor, iar un film rămas în urmă doar pe YouTube nu ocupă locul zilei de pe Instagram."""
    from . import kids_film, kids_tv

    for clip, x in kids_tv.GATA.items():
        ch = x["capitole"]
        if ch[0] != 0 or len(ch) < 3 or any(b - a < 10 for a, b in zip(ch, ch[1:])) or x["secunde"] - ch[-1] < 10:
            bad(f"clip lung {clip}: capitolele nu sunt valide pentru YouTube ({ch})")
        for lang in ("ro", "en"):
            if len(x["texte"][lang]["capitole"]) != len(ch):
                bad(f"clip lung {clip} {lang}: numărul de capitole nu se potrivește cu timpii")
            m = kids_tv.texts_gata(clip, lang)
            check_post(f"clip lung {clip} {lang}", m, own_music=True)
            if "#shorts" in m["title"].lower():
                bad(f"clip lung {clip} {lang}: titlul are #shorts")
            if len(", ".join(m["yt_tags"])) > 450:
                bad(f"clip lung {clip} {lang}: etichetele YouTube depășesc limita (500 de caractere)")
            if x["sha256"].get(lang):
                try:
                    kids_tv.fetch(clip, lang)
                except (OSError, RuntimeError) as e:
                    bad(f"clip lung {clip} {lang}: fișierul de postat lipsește sau e altul ({e})")
                c = kids_tv.LAT / f"{clip}-{lang}.jpg"
                if not c.exists() or not 20_000 < c.stat().st_size < 2_000_000:
                    bad(f"clip lung {clip} {lang}: coperta lipsește sau trece de 2 MB")
    clip = next(iter(kids_tv.GATA))
    keep, old_state = dict(kids_tv.GATA[clip]), kids_tv.kids_match.STATE
    now = dt.datetime(2026, 12, 23, 12, 0, tzinfo=dt.timezone.utc)
    try:
        kids_tv.kids_match.STATE = Path(tempfile.mkdtemp()) / "kids_matches.json"
        kids_tv.kids_match.STATE.write_text(json.dumps({"episodes": [{"id": "tv-vechi", "series": kids_tv.SERIES, "langs": ["ro"], "time": now.isoformat()}]}))
        kids_tv.GATA[clip].update(sha256={"ro": "0" * 64, "en": ""}, pana="2026-12-24")
        plan = {"ro": ["youtube", "instagram"], "en": ["youtube"]}
        rec = lambda ep, h, **ch: {"ok": True, "lang": "ro", "platform": "youtube", "id": "1", "episode": ep, "choices": {"format": "tv", **ch}, "time": (now - dt.timedelta(hours=h)).isoformat()}  # noqa: E731
        if kids_tv.lungi(plan, [], now) != {"ro": clip} or kids_tv.lungi({"ro": ["instagram"]}, [], now):
            bad("clip lung: cel gata trebuie să iasă doar pe YouTube și doar în limba în care e gata")
        if kids_tv.lungi(plan, [rec("tv-vechi", 6)], now) or not kids_tv.lungi(plan, [rec("tv-vechi", 30)], now):
            bad("clip lung: două clipuri lungi pe același canal trebuie să aibă cel puțin 20 de ore între ele")
        if kids_tv.lungi(plan, [rec(f"tv-{clip}", 90, clip=clip)], now) or kids_tv.lungi(plan, [], now + dt.timedelta(days=3)):
            bad("clip lung: ar ieși a doua oară pe același canal sau după sezon")
    finally:
        kids_tv.GATA[clip] = keep
        kids_tv.kids_match.STATE = old_state
    f1, f2 = [f for f in kids_film.FILMS if kids_film.ready(f, "ro") and not {"de_la", "pana"} & set(kids_film.FILMS[f])][:2]
    alte = [f for f in kids_film.FILMS if f not in (f1, f2)]
    peste = [{"ok": True, "lang": "ro", "platform": p, "id": "1", "choices": {"film": f}} for f in alte for p in ("youtube", "instagram")]
    peste.append({"ok": True, "lang": "ro", "platform": "instagram", "id": "1", "choices": {"film": f1}})
    if kids_film.pending({"ro": ["youtube", "instagram"]}, peste) != {"ro": (f2, ["youtube", "instagram"])} or kids_film.pending({"ro": ["youtube"]}, peste) != {"ro": (f1, ["youtube"])}:
        bad("film: unul rămas în urmă doar pe YouTube ține ocupat locul zilei de pe Instagram")


def check_logic():
    """Paza și învățarea pe un istoric simulat, într-un folder temporar (nu atinge starea reală)."""
    tmp = Path(tempfile.mkdtemp())
    old_guard, guard.GUARD = guard.GUARD, tmp / "g.json"  # starea reală (pauze) nu trebuie să influențeze testul
    now = dt.datetime(2026, 12, 20, 17, 40, tzinfo=dt.timezone.utc)  # 19:40 la București, ora bună nr. 1 pentru RO
    la = lambda *o: [{"ok": True, "platform": "instagram", "lang": "ro", "id": str(i), "time": f"2026-12-{z}T{h}:00+00:00"} for i, (z, h) in enumerate(o)]  # noqa: E731
    vechi = la((18, "15:40"), (19, "11:40"), (19, "21:40"))
    ok, why = guard.allowed("instagram", "ro", vechi + la((20, "05:50"), (20, "14:10")), now=now)
    if not ok:
        bad(f"paza: ar fi trebuit să permită postarea RO la 17:40 UTC ({why})")
    if guard.allowed("instagram", "ro", vechi + la((20, "05:50")), now=now.replace(hour=10))[0]:
        bad("paza: a permis o postare RO la 12:40 la București, între două ore bune care și-au avut postarea")
    if not guard.allowed("instagram", "ro", vechi, now=now.replace(hour=10))[0]:
        bad("paza: ora bună de la 07:00, sărită de GitHub, n-a fost recuperată la 12:40")
    if guard.allowed("instagram", "ro", vechi, now=now.replace(hour=1))[0]:
        bad("paza: a recuperat o oră bună noaptea, la 03:40 la București")
    late = now.replace(hour=19, minute=55)  # cron-ul GitHub întârziat: tot ora bună de la 17:00 UTC
    if not guard.allowed("instagram", "ro", vechi + la((20, "05:50"), (20, "14:10")), now=late)[0]:
        bad("paza: o rulare întârziată cu 2 ore a pierdut ora bună")
    if guard.allowed("instagram", "ro", vechi + la((20, "16:40")), now=now)[0]:
        bad("paza: a permis o postare la o oră după cea precedentă")
    if guard.allowed("instagram", "ro", vechi + la((20, "05:50"), (20, "12:05")), now=now.replace(hour=14, minute=45))[0]:
        bad("paza: a pus a doua postare pe aceeași oră bună")
    # 23 decembrie: GitHub a pornit doar la orele astea; ziua trebuie să iasă întreagă (3 + 3), nu cu patru postări din șase
    porniri = [dt.datetime(2026, 12, z, h, m, tzinfo=dt.timezone.utc) for z, h, m in ((23, 5, 50), (23, 12, 53), (23, 19, 33), (23, 23, 50), (24, 4, 7))]
    for lang, cate in (("ro", 3), ("en", 3)):
        zi = [{"ok": True, "platform": "instagram", "lang": lang, "id": "v", "time": "2026-12-22T16:28:00+00:00"}]
        for x in porniri:
            if guard.allowed("instagram", lang, zi, now=x)[0]:
                zi.append({"ok": True, "platform": "instagram", "lang": lang, "id": "z", "time": x.isoformat()})
        azi = [x for x in zi[1:] if guard.local_day(dt.datetime.fromisoformat(x["time"]), lang) == dt.date(2026, 12, 23)]
        if len(azi) != cate:
            bad(f"paza: cu pornirile din 23 decembrie ies {len(azi)} postări {lang.upper()}, nu {cate}")
    if guard.best_hours("en", 3) != [0, 21, 18] or guard.best_hours("ro", 3) != [17, 5, 14]:
        bad(f"paza: orele bune nu sunt cele așteptate ({guard.best_hours('en', 3)}, {guard.best_hours('ro', 3)})")
    # limita zilei se numără pe ziua publicului: EN la 13:55, 16:40 și 19:40 la New York = 3 postări în aceeași zi
    en = [{"ok": True, "platform": "youtube", "lang": "en", "id": str(i), "time": t}
          for i, t in enumerate(("2026-12-20T18:55:00+00:00", "2026-12-20T21:40:00+00:00", "2026-12-21T00:40:00+00:00"))]
    at = dt.datetime(2026, 12, 21, 3, 40, tzinfo=dt.timezone.utc)  # 22:40 la New York, tot 20 decembrie
    a, why = guard.allowed("youtube", "en", en, now=at, forced=True)
    if a or "limita zilei" not in why:
        bad(f"paza: a patra postare EN în aceeași zi la New York nu a fost oprită ({why})")
    if not guard.allowed("youtube", "en", en[:2], now=dt.datetime(2026, 12, 21, 0, 40, tzinfo=dt.timezone.utc))[0]:
        bad("paza: a treia postare EN din zi (19:40 la New York) a fost oprită")
    # o seară cu postări în plus (rules: boost): trece peste orele bune și limita zilei, dar păstrează intervalul ei minim
    real_rules, R0 = guard.rules, guard.rules()
    R0["boost"] = {"from": "2026-12-20T21:00:00+00:00", "until": "2026-12-21T03:30:00+00:00", "min_gap_h": 1.5, "extra": {"en": 2}}
    guard.rules = lambda: R0
    try:
        bt = dt.datetime(2026, 12, 20, 22, 40, tzinfo=dt.timezone.utc)
        hist = [{"ok": True, "platform": "youtube", "lang": "en", "id": str(h), "time": (bt - dt.timedelta(hours=h)).isoformat()} for h in (2, 5, 8)]
        if not guard.allowed("youtube", "en", hist, now=bt)[0]:
            bad("paza: postarea în plus cerută pentru seara asta a fost oprită (limita zilei nu trebuia să conteze)")
        near = hist + [{"ok": True, "platform": "youtube", "lang": "en", "id": "n", "time": (bt - dt.timedelta(minutes=40)).isoformat()}]
        if guard.allowed("youtube", "en", near, now=bt)[0]:
            bad("paza: postările în plus nu au păstrat intervalul lor minim")
        full = hist + [{"ok": True, "platform": "youtube", "lang": "en", "id": f"b{i}", "time": t}
                       for i, t in enumerate(("2026-12-20T21:10:00+00:00", "2026-12-20T22:45:00+00:00"))]
        if guard.allowed("youtube", "en", full, now=dt.datetime(2026, 12, 21, 1, 0, tzinfo=dt.timezone.utc))[0]:
            bad("paza: după postările în plus cerute, a mai postat peste limita zilei")
        if guard.allowed("youtube", "ro", [], now=dt.datetime(2026, 12, 20, 23, 40, tzinfo=dt.timezone.utc))[0]:
            bad("paza: limba fără postări în plus a postat la o oră care nu e bună")
        # o fereastră legată de un format („cuvinte”) e doar pentru rulările pornite cu acel format
        R0["boost"]["format"] = "cuvinte"
        if guard.allowed("youtube", "en", hist, now=bt)[0]:
            bad("paza: o rulare programată a folosit postarea în plus păstrată pentru formatul „cuvinte”")
        os.environ["FORMAT"] = "cuvinte"
        try:
            if not guard.allowed("youtube", "en", hist, now=bt, forced=True)[0]:
                bad("paza: pornirea cu format = cuvinte nu a primit postarea în plus")
        finally:
            del os.environ["FORMAT"]
        del R0["boost"]["format"]
        # o postare în plus de după miezul nopții (00:05 la București) nu ia din orele bune ale zilei următoare
        R0["boost"] = {"from": "2026-12-20T20:30:00+00:00", "until": "2026-12-20T22:30:00+00:00", "min_gap_h": 0.65, "extra": {"ro": 2}}
        ro = [{"ok": True, "platform": "youtube", "lang": "ro", "id": str(i), "time": t} for i, t in enumerate(
            ("2026-12-20T20:56:00+00:00", "2026-12-20T22:05:00+00:00", "2026-12-21T05:50:00+00:00", "2026-12-21T14:50:00+00:00"))]
        a, why = guard.allowed("youtube", "ro", ro, now=dt.datetime(2026, 12, 21, 17, 40, tzinfo=dt.timezone.utc))
        if not a:
            bad(f"paza: postarea în plus de după miezul nopții a luat din orele bune de a doua zi ({why})")
    finally:
        guard.rules = real_rules
    real = dt.datetime.now(dt.timezone.utc)  # pauzele se pun față de ora reală
    guard.record_error("youtube", "en", "unaudited: postat ca private")
    if guard.allowed("youtube", "en", [], now=real)[0] or not guard.allowed("youtube", "en", [], forced=True, now=real)[0]:
        bad("paza: pauza pentru lipsa auditului nu merge cum trebuie")
    guard.record_error("instagram", "en", "(#368) action deemed abusive — spam")
    if guard.allowed("instagram", "en", [], forced=True, now=real)[0]:
        bad("paza: pornirea manuală a trecut peste o pauză de tip spam")
    # limita pe oră a aplicației Meta trece singură; aceeași frază cu un subcod Instagram e o oprire adevărată și ține mult mai mult
    limita = 'HTTPError: 403 Client Error: Forbidden for url: https://graph.facebook.com/v23.0/1/media {"error":{"message":"(#4) Application request limit reached","type":"OAuthException","is_transient":true,"code":4%s}}'
    feluri = [guard.classify(limita % x) for x in ("", ',"error_subcode":2207042', ',"error_subcode":2207051,"error_user_msg":"We restrict certain activity to protect our community."')]
    if feluri != ["limita_orei", "rate_limit", "spam"] or not guard.rules()["backoff_h"]["limita_orei"] <= 2:
        bad(f"paza: limita pe oră a aplicației Meta nu e deosebită de o oprire adevărată ({feluri})")
    guard.GUARD = old_guard
    old = kids_learn.HIST, kids_learn.METRICS
    kids_learn.HIST, kids_learn.METRICS = tmp / "h.json", tmp / "m.json"
    try:
        ch = kids_learn.ensure_types(kids_learn.choose(random.Random(1)))
        for d, v in ch.items():
            if v not in kids_learn.DIMS[d]:
                bad(f"învățarea a ales o variantă inexistentă: {d}={v}")
    finally:
        kids_learn.HIST, kids_learn.METRICS = old


def check_serie():
    """„Câte 3 pe fiecare cont, la 5 min distanță” (rules: boost.la_rand_min): o rulare, câte un film nou de fiecare dată, aceeași
    ordine a conturilor; în afara ferestrei și la alt format, o singură postare pe cont, ca de obicei."""
    import datetime as dt

    from . import kids_autopost, kids_film
    from . import kids_guard as guard
    real_rules, R, make, vechi = guard.rules, guard.rules(), kids_film.make, os.environ.get("FORMAT")
    R["boost"] = {"format": "film", "from": "2026-10-20T16:00:00+00:00", "until": "2026-10-20T19:00:00+00:00", "min_gap_h": 0, "la_rand_min": 5, "extra": {"ro": 3, "en": 3}}
    guard.rules = lambda: R
    kids_film.make = lambda todo, posts, masuri=None: [{"lang": lang, "episode": f"film-{f}", "choices": {"format": "film", "film": f}} for lang, (f, _) in todo.items()]
    try:
        os.environ["FORMAT"] = "film"
        acum = dt.datetime(2026, 10, 20, 16, 30, tzinfo=dt.timezone.utc)
        plats = ["youtube", "instagram", "facebook"]
        azi = [{"ok": True, "id": str(h), "lang": lang, "platform": pl, "time": (acum - dt.timedelta(hours=h)).isoformat()} for lang in ("ro", "en") for pl in plats for h in (1, 4, 8)]
        if guard.la_rand(acum) != 5 or guard.la_rand(acum + dt.timedelta(hours=3)):
            bad("seria: pasul de 5 minute nu ține exact cât fereastra cerută")
        prima = kids_film.pending({"ro": plats, "en": plats}, azi, acum)
        coada = [({"lang": lang, "episode": "x", "choices": {"clip": "lung"}}, ["youtube"]) for lang in ("ro", "en")] + [(m, plats[1:]) for m in kids_film.make(prima, azi)]
        coada += kids_autopost._restul_seriei(coada, {"ro": plats, "en": plats}, azi, {}, acum, True)
        ordine = [(m["lang"], pl) for m, pp in coada for pl in pp]
        for lang in ("ro", "en"):
            for pl in plats:
                ale = [m["choices"].get("film") or m["choices"]["clip"] for m, pp in coada if m["lang"] == lang for q in pp if q == pl]
                if len(ale) != 3 or len(set(ale)) != 3:
                    bad(f"seria: {pl} {lang} primește {ale}, nu 3 clipuri diferite")
        if not ordine[:6] == ordine[6:12] == ordine[12:]:
            bad(f"seria: conturile nu vin în aceeași ordine la fiecare rundă ({ordine})")
        os.environ["FORMAT"] = "auto"
        if guard.la_rand(acum) or guard.allowed("instagram", "ro", azi, now=acum)[0]:
            bad("seria: o rulare programată a folosit fereastra cerută doar pentru filme")
    finally:
        guard.rules, kids_film.make = real_rules, make
        os.environ.pop("FORMAT", None) if vechi is None else os.environ.update(FORMAT=vechi)


def check_learning():
    """Cifrele Instagram (cu și fără metricile noi) și scorul: la vizualizări egale, câștigă clipul la care se uită mai mult."""
    import os

    from . import kids_metrics as km
    calls: list[str] = []

    class R:
        def __init__(self, ok: bool, d: dict):
            self.ok, self.status_code, self.text, self._d = ok, 200 if ok else 400, "" if ok else "invalid metric", d

        def json(self):
            return {"data": [{"name": k, "values": [{"value": v}]} for k, v in self._d.items()]}

    val = {"views": 120, "reach": 90, "likes": 3, "saved": 1, "ig_reels_avg_watch_time": 9000, "reels_skip_rate": 0.42, "reposts": 2}
    old_req, old_tok = km.requests, os.environ.get("IG_XX_TOKEN")
    os.environ["IG_XX_TOKEN"] = "x"
    try:
        for merge in (True, False):
            def get(url, params, timeout, merge=merge):  # noqa: ARG001
                calls.append(params["metric"])
                return R(merge or "reels_skip_rate" not in params["metric"], {k: v for k, v in val.items() if k in params["metric"].split(",")})
            km.requests = type("Q", (), {"get": staticmethod(get)})
            calls.clear()
            got = km._instagram("IG_XX", [str(i) for i in range(10)])
            x = got["9"]
            if x["views"] != 120 or x["saves"] != 1 or x["avg_watch_ms"] != 9000 or x["reach"] != 90:
                bad(f"Instagram: cifre citite greșit ({x})")
            if merge and (x.get("skip_rate") != 42.0 or x.get("reposts") != 2 or len(calls) != 10):
                bad(f"Instagram: „trec mai departe” / redistribuirile nu se citesc bine ({x}, {len(calls)} apeluri)")
            if not merge and ("skip_rate" in x or len(calls) != 10 + km.IG_RENUNTA):
                bad(f"Instagram: un set refuzat e cerut mereu ({len(calls)} apeluri pentru 10 postări)")
        lipsa = R(False, {})
        lipsa.text = "Unsupported get request. Object with ID '3' does not exist, cannot be loaded due to missing permissions"
        km.requests = type("Q", (), {"get": staticmethod(lambda url, params, timeout: lipsa if "/3/" in url else R(True, {k: v for k, v in val.items() if k in params["metric"].split(",")}))})
        if sorted(km._instagram("IG_XX", [str(i) for i in range(10)])) != [str(i) for i in range(10) if i != 3]:
            bad("Instagram: o postare ștearsă de mână oprește cifrele celorlalte")
        try:
            km._instagram("IG_XX", ["3"])
            bad("Instagram: un token fără drepturi nu mai e semnalat")
        except PermissionError:
            pass
    finally:
        km.requests = old_req
        os.environ.pop("IG_XX_TOKEN", None) if old_tok is None else os.environ.update(IG_XX_TOKEN=old_tok)
    tmp = Path(tempfile.mkdtemp())
    old = kids_learn.HIST, kids_learn.METRICS
    kids_learn.HIST, kids_learn.METRICS = tmp / "h.json", tmp / "m.json"
    try:
        mk = lambda ep, sec, skip, views=120: {"platform": "instagram", "lang": "ro", "episode": ep, "posted": f"2026-12-20T{len(ep):02d}:00:00+00:00",  # noqa: E731
                                               "at48": {"views": views, "likes": 1, "avg_watch_ms": sec * 1000, **({} if skip is None else {"skip_rate": skip})}}
        rows = [mk("a", 8, 50), mk("bb", 8, 50), mk("ccc", 16, 50), mk("dddd", 8, 30), mk("eeeee", 8, None), mk("ffffff", 90, 50), mk("ggggggg", 1, 95, views=5)]
        kids_learn.METRICS.write_text(json.dumps({r["episode"]: r for r in rows}))
        kids_learn.HIST.write_text(json.dumps({"episodes": [{"id": r["episode"], "format": "match"} for r in rows]}))
        sc = {k: v[0] for k, v in kids_learn.post_scores().items()}
        if not (sc["ccc"] > sc["a"] + 0.3 and sc["dddd"] > sc["a"] + 0.3):
            bad(f"învățarea: timpul de vizionare sau „trec mai departe” nu contează în scor ({sc})")
        if sc["ffffff"] > sc["a"] + 0.51 or abs(sc["eeeee"] - sc["a"]) > 0.01:
            bad(f"învățarea: timpul de vizionare cântărește prea mult sau lipsa lui strică scorul ({sc})")
        if "umbre" not in kids_learn.attention() or "umbre" not in kids_learn.report():
            bad("învățarea: raportul nu arată cât se uită oamenii la fiecare format")
    finally:
        kids_learn.HIST, kids_learn.METRICS = old


def check_followers():
    """Numărătoarea urmăritorilor: citită de la fiecare platformă, scrisă doar când se schimbă, cu creșterea în raport."""
    import datetime as dt
    import os

    from . import kids_accounts as accounts
    from . import kids_metrics as km
    from . import kids_report as rep
    env = {"IG_RO_USER_ID": "1", "IG_RO_TOKEN": "x", "FB_RO_PAGE_ID": "2", "FB_RO_TOKEN": "x"}
    keep, old_get, old_file, old_state = {k: os.environ.get(k) for k in env}, accounts._get, km.FOLLOWERS, rep.STATE
    tmp = Path(tempfile.mkdtemp())
    os.environ.update(env)
    try:
        accounts._get = lambda url, params=None, headers=None: {"followers_count": 7 if url.endswith("/1") else 3}  # noqa: ARG005
        if accounts.followers("instagram", "RO") != 7 or accounts.followers("facebook", "RO") != 3:
            bad("urmăritori: numărul de pe Instagram / Facebook nu se citește")

        def cade(url, params=None, headers=None):  # noqa: ARG001
            if url.endswith("/1"):
                raise RuntimeError("HTTP 400")
            return {"followers_count": 3}
        accounts._get = cade
        got = accounts.all_followers()
        if got.get("facebook:ro") != 3 or "instagram:ro" in got:
            bad(f"urmăritori: un cont care nu răspunde le oprește pe celelalte ({got})")
        km.FOLLOWERS, rep.STATE = tmp / "kids_followers.json", tmp
        t0 = dt.datetime(2026, 12, 20, 8, tzinfo=dt.timezone.utc)
        for h, n in ((0, 5), (3, 5), (6, 9), (12, 9), (30, 9), (33, 14)):
            km.note_followers({"instagram:ro": n}, t0 + dt.timedelta(hours=h))
        h = json.loads(km.FOLLOWERS.read_text())["instagram:ro"]
        if [n for _, n in h] != [5, 9, 9, 14]:
            bad(f"urmăritori: istoricul nu ține doar schimbările și o linie pe zi ({h})")
        row = next(x for x in rep.followers(t0 + dt.timedelta(hours=34)) if x.startswith("| instagram RO"))
        if row != "| instagram RO | 14 | +5 | +9 |":
            bad(f"urmăritori: creșterea din raport e greșită ({row})")
        # vizitele pe profil la mia de vizualizări: un clip vechi intră doar cu ce a strâns în ultimele două zile, celelalte conturi deloc
        snap = lambda *v: [{"t": (t0 + dt.timedelta(hours=h)).isoformat(), "views": n} for h, n in v]  # noqa: E731
        mas = {"instagram:1": {"platform": "instagram", "lang": "ro", "snaps": snap((0, 100), (20, 900), (60, 1000))},
               "instagram:2": {"platform": "instagram", "lang": "ro", "snaps": snap((50, 40), (60, 200))},
               "instagram:3": {"platform": "instagram", "lang": "en", "snaps": snap((60, 7000))},
               "youtube:4": {"platform": "youtube", "lang": "ro", "snaps": snap((60, 9000))}, "instagram:5": {"platform": "instagram", "lang": "ro", "snaps": []}}
        if (n := accounts.vazute(mas, "ro", 2, t0 + dt.timedelta(hours=72))) != 300:
            bad(f"vizite pe profil: vizualizările din ultimele două zile ies greșit ({n})")
        # profilul live față de brand/README.md: textele încap pe Instagram, iar cel vechi se vede în raport
        for L in accounts.LANGS:
            v = accounts.profil_dorit(L)
            if len(v["name"]) > 30 or len(v["biography"]) > 150 or not v["website"].startswith("https://www.youtube.com/@") or v["biography"].count("\n") != 3:
                bad(f"brand/README.md: numele, textul sau linkul de Instagram {L} nu se citesc sau nu încap ({v})")
        v = accounts.profil_dorit("RO")
        for live, vrem in ((v | {"website": "http://youtube.com/@salutblup/"}, "la zi"),
                           ({"name": "Blup - Găsește umbra", "biography": "Găsește umbra potrivită"}, f"numele e „Blup - Găsește umbra”, nu „{v['name']}”; textul nu e cel din brand/README.md; linkul lipsește")):
            accounts._get = lambda url, params=None, headers=None, live=live: live  # noqa: ARG005
            accounts._cache |= {(p_, "RO"): {"name": v["name"], "id": "2"} for p_ in ("youtube", "facebook")}
            if (r := accounts.profil("RO")) != vrem:
                bad(f"profil: diferența față de brand/README.md se citește greșit ({r})")
    finally:
        accounts._get, km.FOLLOWERS, rep.STATE = old_get, old_file, old_state
        accounts._cache.clear()
        for k, v in keep.items():
            os.environ.pop(k, None) if v is None else os.environ.update({k: v})


def check_voice_warp():
    """„Care e contrariul?”: gura din scenă (blender/contrarii.py) merge după aceleași glasuri ca montajul."""
    import ast

    from . import kids_film_contrarii as m
    src = (ROOT / "blender" / "contrarii.py").read_text()
    val = {k: next(ast.literal_eval(n.value) for n in ast.parse(src).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == k)
           for k in ("GLAS", "BALBAIE", "SAY")}
    if val["GLAS"] != m.GLAS or val["BALBAIE"] != m.BALBAIE:
        bad("contrarii: glasurile din scenă nu mai sunt cele din montaj, deci gura nu ține pasul cu vocea")
    if dict((k, f) for k, f in val["SAY"] if k != "nu") != {k: f for k, f in m.SAY.items() if k != "nu"} or tuple(f for k, f in val["SAY"] if k == "nu") != m.NU:
        bad("contrarii: cadrele replicilor diferă între scenă și montaj")


def check_creators():
    """Studiul zilnic al celor mai buni creatori: creșterea, urmăritorii la mia de aprecieri, clipurile care sar, fără nume în repo."""
    import datetime as dt

    from . import kids_creators as kc
    t0 = dt.datetime(2026, 12, 21, 8, tzinfo=dt.timezone.utc)
    clip = lambda i, n, ore, text: {"id": str(i), "like_count": n, "media_product_type": "REELS", "caption": text, "timestamp": (t0 - dt.timedelta(hours=ore)).isoformat()}  # noqa: E731
    lectii = {"urm": 1000, "media": [clip(i, 100, 48 + i, "Learn fruit names with us!") for i in range(10)]}
    glume = {"urm": 1000, "media": [clip(i, 100, 28 + i, "he lasted 20 minutes") for i in range(20, 30)]}
    for a in (lectii, glume):
        a["clipuri"] = {m["id"]: m["like_count"] for m in a["media"]}
    stare = kc.scrie({"cont_unu": lectii, "cont_doi": glume}, {}, t0)
    if "cont_unu" in json.dumps(stare):
        bad("creatori: un nume de cont ar ajunge în repo-ul public")
    now = t0 + dt.timedelta(hours=24)
    l2 = {"urm": 1240, "media": [clip(99, 1000, -2, "Counting 1 to 10")] + lectii["media"]}
    g2 = {"urm": 1050, "media": glume["media"][:-1] + [{**glume["media"][-1], "like_count": 1100}]}
    for a in (l2, g2):
        a["clipuri"] = {m["id"]: m["like_count"] for m in a["media"]}
    azi = {"cont_unu": l2, "cont_doi": g2}
    rows = kc.crestere(azi, stare, now)
    if [(r["cont"], r["fel"], r["plus"], r["apr"]) for r in rows] != [("cont_unu", "lectii", 240, 1000), ("cont_doi", "glume", 50, 1000)]:
        bad(f"creatori: creșterea e greșită ({rows})")
    if kc.fel([clip(i, 1, 1, "Baby shark parody. Colors by the team") for i in range(9)]) != "glume":
        bad("creatori: un cuvânt din semnătura postărilor trece drept lecție")
    if [x.split("din mijloc ")[1] for x in kc.pe_feluri(rows)] != ["240, toate 240", "50, toate 50"]:
        bad(f"creatori: urmăritorii la mia de aprecieri sunt greșiți ({kc.pe_feluri(rows)})")
    unul = [{"cont": str(i), "fel": "glume", "plus": p_, "apr": 1000} for i, p_ in enumerate((9000, 4, 2))]  # un cont uriaș nu are voie să ascundă ce pățesc celelalte
    if kc.pe_feluri(unul)[0].split("din mijloc ")[1] != "4, toate 3002, fără cel mai mare 3":
        bad(f"creatori: un singur cont strică totalul ({kc.pe_feluri(unul)})")
    scurt = {"urm": 1300, "media": lectii["media"][:4], "clipuri": {m["id"]: 200 for m in lectii["media"][:4]}}  # azi doar o parte din postările de ieri
    r = kc.crestere({"cont_unu": scurt}, stare, now)
    if r[0]["intreg"] or kc.pe_feluri(r) or not all(x["intreg"] for x in rows):
        bad(f"creatori: o citire cu mai puține postări umflă urmăritorii la mia de aprecieri ({r})")
    from . import kids_study as ks
    acum = dt.datetime.now(dt.timezone.utc)
    ora = lambda n, ore: {"id": str(ore), "media_type": "VIDEO", "like_count": n, "timestamp": (acum - dt.timedelta(hours=ore)).strftime("%Y-%m-%dT%H:%M:%S+0000")}  # noqa: E731
    media = [ora(100, 200 + i) for i in range(10)] + [ora(900, 30), ora(120, 40), ora(5000, 900)]
    if [m["id"] for m in ks._sarite(media)] != ["30"]:
        bad(f"studiu: clipurile care au sărit în ultimele zile nu sunt alese ({ks._sarite(media)})")
    # toate conturile primesc prima pagină, apoi vin paginile vechi, întâi la lecții, cât e loc (25 dec.: zece conturi necitite)
    cerute: list[tuple[str, str]] = []

    class Rasp:
        status_code = 200

        def __init__(self, u: str, dupa: str | None):
            self.u, self.dupa = u, int(dupa or 0)

        def json(self) -> dict:
            m = {"data": [{"id": f"{self.u}{self.dupa}", "caption": "Learn colors" if self.u == "c" else "glumă"}], "paging": {"cursors": {"after": str(self.dupa + 1)}}}
            return {"business_discovery": {"username": self.u, "media": m} if not self.dupa else {"media": m}}

    def _bd(u: str, media: str, after: str | None = None) -> Rasp:
        cerute.append((u, after or "0"))
        ks._STATE["usage_max"] = 10 * len(cerute)
        return Rasp(u, after)
    vechi = ks._bd, dict(ks._STATE)
    try:
        ks._bd = _bd
        prof = ks.pe_rand(["a", "b", "c", "d"], 3)
    finally:
        ks._bd = vechi[0]
        ks._STATE.clear(); ks._STATE.update(vechi[1])
    if sorted(cerute[:4]) != [(u, "0") for u in "abcd"] or cerute[4:] != [("c", "1"), ("c", "2"), ("a", "1"), ("a", "2")] or [len(p["media"]) for p in prof] != [3, 1, 3, 1]:
        bad(f"studiu: nu citește întâi toate conturile sau nu se oprește la timp ({cerute})")
    if not ks.LOC_PAGINI < ks.PLAFON <= 90:
        bad("studiu: poate umple limita pe oră a aplicației Meta")
    if [(u, m["id"]) for _, u, m in kc.sarituri(azi, now)] != [("cont_doi", "29"), ("cont_unu", "99")]:
        bad(f"creatori: clipurile care sar nu sunt găsite ({[(u, m['id']) for _, u, m in kc.sarituri(azi, now)]})")


def check_films_report():
    """Bilanțul filmelor: aprecierile la mia de vizualizări, pe felul primului rând; postările abia văzute nu intră."""
    from . import kids_film
    from . import kids_report as rep
    f1, f2 = list(kids_film.FILMS)[:2]
    snap = lambda **k: [{"age_h": 24.0, **k}]  # noqa: E731
    tmp, old = Path(tempfile.mkdtemp()), rep.STATE
    (tmp / "kids_metrics.json").write_text(json.dumps({
        "instagram:1": {"platform": "instagram", "lang": "ro", "episode": f"film-{f1}",
                        "snaps": snap(views=1000, likes=5, shares=1, reposts=1, saves=2, skip_rate=19.4, avg_watch_ms=13700, votes=12, poll={"Da": 25, "Nu": 75})},
        "instagram:2": {"platform": "instagram", "lang": "ro", "episode": f"film-{f2}", "snaps": snap(views=500, likes=10, shares=0)},
        "youtube:3": {"platform": "youtube", "lang": "ro", "episode": f"film-{f1}", "snaps": snap(views=3, likes=0)},
        "instagram:4": {"platform": "instagram", "lang": "ro", "episode": "umbre-7", "snaps": snap(views=900, likes=9)},
        "instagram:5": {"platform": "instagram", "lang": "ro", "episode": f"film-{f1}", "snaps": snap(views=400, likes=4), "at6": {"views": 300}},
        "instagram:6": {"platform": "instagram", "lang": "ro", "episode": f"film-{f2}", "posted": "2026-12-29T07:00:00+00:00", "snaps": snap(views=30, likes=0, skip_rate=31.0), "at6": {"views": 100}},
        "instagram:7": {"platform": "instagram", "lang": "en", "episode": f"film-{f1}", "posted": "2026-12-22T07:00:00+00:00", "snaps": snap(views=200, likes=0, skip_rate=48.6)},
        "facebook:8": {"platform": "facebook", "lang": "ro", "episode": f"film-{f1}", "posted": "2026-12-23T07:00:00+00:00", "snaps": snap(views=3)},
        "facebook:9": {"platform": "facebook", "lang": "en", "episode": f"film-{f1}", "posted": "2026-12-22T07:00:00+00:00", "snaps": snap(views=180)}}))
    (tmp / "kids_posts.json").write_text(json.dumps([
        {"platform": "instagram", "id": "1", "choices": {"film": f1, "ecran": "rezultat"}, "grila": True},
        {"platform": "instagram", "id": "5", "choices": {"film": f1, "ecran": "curiozitate", "reluare": True}, "grila": False}]))
    try:
        rep.STATE = tmp
        t = rep.films()
    finally:
        rep.STATE = old
    want = [f"| {f1} | instagram RO | rezultat | 24 | 1000 | 5.0 | 4.0 | 19% | 13.7 s |", f"| {f2} | instagram RO | fără titlu | 24 | 500 | 20.0 | 0.0 | – | 0.0 s |",
            f"| {f1} | instagram RO | curiozitate, reluare, doar în Reels | 24 | 400 | 10.0 | 0.0 | – | 0.0 s |"]
    if t[2:5] != want or any("youtube" in x or "umbre" in x for x in t):
        bad(f"bilanț: tabelul filmelor e greșit ({t[2:]})")
    if f"- sondajul „{f1}” (instagram RO): 12 voturi, 12.0 la mia de vizualizări (Nu 75%, Da 25%)" not in t or sum("sondajul" in x for x in t) != 1:
        bad(f"bilanț: voturile de la sondaj sunt greșite ({t[4:]})")
    if not any("titlul „rezultat”" in x and "5.0 aprecieri" in x and "19% pleacă" in x for x in t):
        bad(f"bilanț: aprecierile pe felul titlului sunt greșite ({t[4:]})")
    for x in ("- același film pe ambele conturi (instagram, 1): ieșit primul 1000 vizualizări, al doilea 200 (medianele); peste 300 ajung 1, respectiv 0",
              "- același film pe ambele conturi (facebook, 1): ieșit primul 180 vizualizări, al doilea 3 (medianele); peste 50 ajung 1, respectiv 0"):
        if x not in t:
            bad(f"bilanț: comparația dintre prima și a doua copie e greșită ({t[4:]})")
    for x in ("- primul răspuns al lecției (postările din care l-am găsit), câți pleacă în 3 s: mai târziu sau deloc 34% (mediana a 2)",
              "- primul răspuns al lecției (de la probă încoace), câți pleacă în 3 s: până în 2 s 31% (mediana a 1)"):
        if x not in t:
            bad(f"bilanț: comparația după primul răspuns e greșită ({t[4:]})")
    for nume in ("doar în fila Reels", "reluările"):
        if f"- {nume}: 300 vizualizări la 6 ore (mediana a 1 postări), față de 100 la celelalte 1" not in t:
            bad(f"bilanț: comparația „{nume}” e greșită ({t[4:]})")


def check_youtube_upload():
    """Clipul pleacă spre YouTube marcat „pentru copii” și fără reclamă plătită; dacă YouTube refuză declarația, pleacă fără ea."""
    from .publish import youtube as y

    class R:
        def __init__(self, code):
            self.status_code, self.headers = code, {"Location": "https://up/x"}

        def json(self):
            return {"id": "v1", "status": {"privacyStatus": "public"}}

        def raise_for_status(self):
            if self.status_code >= 400:
                raise RuntimeError(str(self.status_code))

    cereri: list[tuple[str, dict]] = []
    refuza = 0

    def post(url, data=None, **_):
        cereri.append((url, json.loads(data)))
        return R(refuza if refuza and "paidProductPlacementDetails" in url else 200)

    v = Path(tempfile.mkdtemp()) / "x.mp4"
    v.write_bytes(b"0")
    keep = (y.requests.post, y.requests.put, y._token)
    y.requests.post, y.requests.put, y._token = post, lambda *a, **k: R(200), lambda p: "t"
    try:
        for refuza in (0, 400, 403):
            cereri.clear()
            a = y.upload("YT_T", v, "Titlu", "text", "ro", ["a"])
            url, m = cereri[-1]
            if a["id"] != "v1" or m["status"]["selfDeclaredMadeForKids"] is not True or len(cereri) != 1 + bool(refuza) or not url.endswith("part=" + ",".join(m)):
                bad(f"youtube: încărcarea nu merge cum trebuie ({'refuzată' if refuza else 'normală'}: {cereri})")
            if not refuza and m.get("paidProductPlacementDetails") != {"hasPaidProductPlacement": False}:
                bad("youtube: clipul nu e declarat fără reclamă plătită")
    finally:
        y.requests.post, y.requests.put, y._token = keep


def check_poll():
    """Sondajul de sub Reel: ajunge în cerere așa cum îl vrea Instagram, iar dacă e refuzat clipul tot se postează."""
    from .publish import meta as m

    class R:
        def __init__(self, code, body):
            self.status_code, self.ok, self.body, self.text = code, code < 400, body, json.dumps(body)

        def json(self):
            return self.body

        def raise_for_status(self):
            if not self.ok:
                raise RuntimeError(self.text)

    cereri: list[tuple[str, dict]] = []
    refuza_coperta = refuza_direct = False
    refuza, publicat, citit = False, {"id": "9"}, R(200, {"option_a": "Da", "option_b": "Nu", "option_a_votes_percentage": 0.25, "option_b_votes_percentage": 0.75, "total_votes": 8})
    bun = citit

    def post(url, data=None, **_):
        cereri.append((url, data if isinstance(data, dict) else {}))
        if url.endswith("/media_publish"):
            return R(200, publicat)
        if url.endswith("/media"):
            if refuza_coperta and "cover_url" in data:
                return R(400, {"error": {"code": 100, "error_subcode": 2207052}})
            return R(400, {"error": {"code": 100, "error_subcode": 2207103}}) if refuza and "poll_attachment" in data else R(200, {"id": "7", "uri": "https://rupload/x"})
        return R(500, {"debug_info": {"type": "ProcessingFailedError"}}) if refuza_direct and "rupload" in url else R(200, {})

    def get(url, **_):
        return citit if url.endswith("/poll_attachment") else R(200, {"status_code": "FINISHED", "is_shared_to_feed": True})

    v = Path(tempfile.mkdtemp()) / "x.mp4"
    v.write_bytes(b"0")
    keep, env = (m.requests.post, m.requests.get, m.ig_ready, m._public_copy), {k: os.environ.pop(k, None) for k in ("IG_T_USER_ID", "IG_T_TOKEN", "GITHUB_TOKEN", "GITHUB_REPOSITORY")}
    os.environ.update({"IG_T_USER_ID": "1", "IG_T_TOKEN": "t"})
    m.requests.post, m.requests.get, m.ig_ready, m._public_copy = post, get, lambda p: p, lambda p: ("https://x/clip.mp4", lambda: None)
    try:
        a = m.instagram_reel("IG_T", v, "Da sau nu?", ("Da", "Nu, „mai”"))
        c = next(d for u, d in cereri if u.endswith("/media"))
        if a != {"id": "9", "sondaj": "da", "coperta": False, "grila": True} or json.loads(c.get("poll_attachment", "{}")) != {"option_a": "Da", "option_b": "Nu, „mai”"} or c.get("upload_type") != "resumable":
            bad(f"sondaj: cererea către Instagram e greșită ({a}, {c})")
        cereri.clear()
        refuza = True
        b = m.instagram_reel("IG_T", v, "Da sau nu?", ("Da", "Nu"))
        c = [d for u, d in cereri if u.endswith("/media")]
        if b != {"id": "9", "sondaj": "refuzat", "coperta": False, "grila": True} or len(c) != 2 or "poll_attachment" in c[1] or "is_poll_duration_extended" in c[1]:
            bad(f"sondaj: la refuz, clipul nu se mai postează simplu, o singură dată ({b}, {len(c)} containere)")
        cereri.clear()
        refuza = False
        if m.instagram_reel("IG_T", v, "x") != {"id": "9", "sondaj": None, "coperta": False, "grila": True} or any({"poll_attachment", "cover_url", "share_to_feed"} & set(d) for _, d in cereri):
            bad("sondaj: o postare fără sondaj îl cere totuși")
        publicat = {"id": "9", "caption_add_on_attachment_status": "POLL_CREATION_FAILURE"}
        if m.instagram_reel("IG_T", v, "?", ("Da", "Nu"))["sondaj"] != "refuzat":
            bad("sondaj: „POLL_CREATION_FAILURE” nu e recunoscut")
        if m.voturi("9", "t") != {"total": 8, "parti": {"Da": 25, "Nu": 75}}:
            bad(f"sondaj: voturile sunt citite greșit ({m.voturi('9', 't')})")
        publicat, citit = {"id": "9"}, R(500, {})
        if m.instagram_reel("IG_T", v, "?", ("Da", "Nu"))["sondaj"] != "neverificat":
            bad("sondaj: o citire eșuată strică o postare deja publicată")
        # coperta noastră și locul (Blup mare din șase coperte): cererea exactă, iar o copertă refuzată nu oprește postarea
        cereri.clear()
        x = m.instagram_reel("IG_T", v, "x", coperta="https://x/1.jpg", in_grila=True)
        c = [d for u, d in cereri if u.endswith("/media")]
        if not x["coperta"] or len(c) != 1 or c[0].get("cover_url") != "https://x/1.jpg" or "share_to_feed" in c[0]:
            bad(f"copertă: cererea pentru o bucată e greșită ({x}, {c})")
        cereri.clear()
        m.instagram_reel("IG_T", v, "x", in_grila=False)
        c = [d for u, d in cereri if u.endswith("/media")]
        if len(c) != 1 or c[0].get("share_to_feed") != "false" or "cover_url" in c[0]:
            bad(f"grilă: cererea „doar în Reels” e greșită ({c})")
        cereri.clear()
        refuza_coperta = True
        for doar in (True, False):  # o bucată din Blup cel mare nu intră în grilă fără copertă; un film obișnuit, da
            cereri.clear()
            x = m.instagram_reel("IG_T", v, "x", coperta="https://x/1.jpg", in_grila=True, doar_cu_coperta=doar)
            c, pub = [d for u, d in cereri if u.endswith("/media")], [u for u, _ in cereri if u.endswith("/media_publish")]
            if x["coperta"] or len(pub) != 1 or "cover_url" in c[-1] or (c[-1].get("share_to_feed") == "false") != doar:
                bad(f"copertă: la refuz, clipul nu iese o singură dată, fără ea și {'doar în Reels' if doar else 'tot pe profil'} ({x}, {c}, {len(pub)} publicări)")
        refuza_coperta, refuza_direct, citit = False, True, bun  # serverul de încărcare directă răspunde 500: coperta merge și pe a doua cale
        os.environ.update({"GITHUB_TOKEN": "t", "GITHUB_REPOSITORY": "a/b"})
        cereri.clear()
        x = m.instagram_reel("IG_T", v, "x", ("Da", "Nu"), coperta="https://x/1.jpg", in_grila=False)
        c, pub = [d for u, d in cereri if u.endswith("/media")], [u for u, _ in cereri if u.endswith("/media_publish")]
        if not x["coperta"] or x["sondaj"] != "da" or len(pub) != 1 or {k: c[-1].get(k) for k in ("cover_url", "video_url", "share_to_feed")} != {"cover_url": "https://x/1.jpg", "video_url": "https://x/clip.mp4", "share_to_feed": "false"}:
            bad(f"copertă: la încărcarea prin video_url se pierde coperta, sondajul sau locul ({x}, {c[-1]}, {len(pub)} publicări)")
    finally:
        m.requests.post, m.requests.get, m.ig_ready, m._public_copy = keep
        for k, val in env.items():
            os.environ.pop(k, None)
            if val is not None:
                os.environ[k] = val


def check_coperti():
    """Fiecare film are coperta lui în ambele limbi, la mărimea bună, cu titlul în partea care se vede pe profil și fără fețe acoperite."""
    from PIL import Image

    from . import kids_coperti as K
    from . import kids_film as F
    fara = {"impodobim-bradul", "cadourile-abia-maine", "trei-oite"}  # ieșite deja cu un cadru din ele, nu mai vin
    for film in F.FILMS:
        if film not in K.FILM:
            if film not in fara and any(F.ready(film, q) for q in F.limbi(film)):  # la un film neterminat, coperta vine odată cu randarea finală
                bad(f"copertă: {film} nu are una (studio/kids_coperti.py)")
            continue
        if not any(F.ready(film, q) for q in F.limbi(film)):  # filmul e în lucru
            continue
        for lang in F.limbi(film):
            f = K.fisier(film, lang)
            if not f.exists() or f.stat().st_size > 8_000_000 or Image.open(f).size != (1080, 1920):
                bad(f"copertă: {f.name} lipsește, e prea mare sau nu e 1080×1920")
            elif not (K.adresa(film, lang) or "").endswith(f"/main/reaction-studio/brand/coperte/{f.name}"):
                bad(f"copertă: adresa pentru {f.name} e greșită")
            for x in K.peste_fete(film, lang):
                bad(f"copertă: {film} {lang}: {x}")
    if K.adresa(None, "ro") or K.adresa("nu-exista", "ro"):
        bad("copertă: un film fără copertă primește o adresă")


def check_mozaic_profil(M):
    """Recunoaște bucățile de pe profil (micșorate, tăiate, comprimate) și spune când imaginea nu mai e întreagă."""
    import contextlib
    import io
    import tempfile

    from PIL import Image

    def ca_pe_profil(im, taie):
        w, h = im.size
        x = im.crop((0, (h - taie) // 2, w, (h + taie) // 2)) if taie else im
        o = io.BytesIO()
        x.resize((640, round(640 * x.size[1] / w))).save(o, "JPEG", quality=70)
        return o.getvalue()

    for n in range(1, M.BUCATI + 1):
        im = Image.open(ROOT / "brand" / "mozaic" / f"{n}.jpg").convert("RGB")
        if [M.recunoaste(ca_pe_profil(im, h)) for h in (0, 1440, 1080)] != [n] * 3:
            bad(f"mozaic: bucata {n} nu e recunoscută pe profil")
    for f in ("blup-avatar-3d.png", "blup-avatar.png"):
        if M.recunoaste(ca_pe_profil(Image.open(ROOT / "brand" / f).convert("RGB"), 0)) is not None:
            bad(f"mozaic: altă imagine ({f}) e luată drept bucată")
    vechi = M.STARE, M.pe_profil, {k: os.environ.get(k) for k in ("IG_RO_USER_ID", "IG_RO_TOKEN", "IG_EN_USER_ID", "IG_EN_TOKEN")}
    try:
        os.environ.update(IG_RO_USER_ID="1", IG_RO_TOKEN="x")
        for k in ("IG_EN_USER_ID", "IG_EN_TOKEN"):
            os.environ.pop(k, None)
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as o:
            M.STARE = Path(d) / "s.json"
            for locuri, sus, a_fost in ((([None] * 6), None, False), (M.INTREG, 0, True), ([None, None, *M.INTREG], None, True), ([None] * 3 + M.INTREG + [None], 1, True),
                                        ([None] * 6 + M.INTREG, 2, True), ([None, *M.INTREG[:5]], None, True)):
                M.pe_profil = lambda lang, x=locuri: list(x)
                s = M.verifica()["ro"]
                if (s["intreg"], s["randuri_deasupra"], s["a_fost"]) != (sus is not None, sus, a_fost):
                    bad(f"mozaic: starea profilului e greșită pentru {locuri}")
            M.pe_profil = lambda lang: 1 / 0
            M.verifica()  # o eroare nu oprește nimic
        if "ERA ÎNTREG" not in o.getvalue() or "mai trebuie o postare" not in o.getvalue() or "întreg, cu 2 rânduri" not in o.getvalue():
            bad("mozaic: nu spune când imaginea s-a mișcat și ce o face iar întreagă")
    finally:
        M.STARE, M.pe_profil = vechi[:2]
        for k, v in vechi[2].items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def check_mozaic():
    """Blup mare din șase coperte și reluările: locul fiecărei postări, titlul ales și ce film revine."""
    from . import kids_film as F
    from . import kids_mozaic as M

    ig = lambda film, lang="ro", ore=30, id_="x", **ch: {"ok": True, "lang": lang, "platform": "instagram", "id": id_, "time": (t0 - dt.timedelta(hours=ore)).isoformat(), "choices": {"format": "film", "film": film, **ch}}  # noqa: E731
    t0 = dt.datetime(2026, 12, 26, 15, 0, tzinfo=dt.timezone.utc)
    auto = lambda *a: M.loc(*a, de_mana=False)  # noqa: E731 — bucățile puse de postarea automată
    if auto([], "ro", "x", False) != (None, True) or auto([], "ro", "x", True) != (1, True) or auto([], "en", "cadourile-abia-maine", False) != (None, False):
        bad("mozaic: înainte de prima bucată, postările trebuie să iasă ca de obicei (în afară de postarea de probă)")
    posts = [ig("a", bucata=1), ig("b", bucata=2), {**ig("c", bucata=3), "ok": False}, ig("d", "en", bucata=1)]
    if auto(posts, "ro", "x", True) != (3, True) or auto(posts, "ro", "x", False) != (None, False) or auto(posts, "en", "x", True) != (2, True):
        bad("mozaic: bucata următoare sau postările dintre bucăți sunt greșite")
    if auto([ig(str(i), bucata=i) for i in range(1, 7)], "ro", "x", True) != (None, False):
        bad("mozaic: după a șasea bucată, nimic nu mai are voie în grila profilului")
    vechi, M.STARE = M.STARE, Path(tempfile.mkdtemp()) / "m.json"
    try:
        if any(M.loc(p, l, "x", v, de_mana=True) != (None, False) for p in ([], posts) for l in ("ro", "en") for v in (True, False)):
            bad("mozaic: dacă nu știm ce e pe profil, o postare trebuie să iasă doar în fila Reels")
        gol = [None] * M.LOCURI
        for cum, st, in_grila in (("întreg", {"locuri": M.INTREG + gol, "a_fost": True}, False), ("mutat de o postare", {"locuri": gol, "a_fost": True}, False),
                                  ("pus pe jumătate", {"locuri": [2, 1] + gol, "a_fost": False}, False), ("încă nepus", {"locuri": gol, "a_fost": False}, True)):
            M.STARE.write_text(json.dumps({"ro": st}))
            if M.loc(posts, "ro", "x", True, de_mana=True) != (None, in_grila):
                bad(f"mozaic: cu Blup cel mare {cum}, postarea nouă trebuie să iasă {'și pe profil' if in_grila else 'doar în fila Reels'}")
    finally:
        M.STARE = vechi
    check_mozaic_profil(M)
    check_coperti()
    for n in range(1, M.BUCATI + 1):
        f = ROOT / "brand" / "mozaic" / f"{n}.jpg"
        if not f.exists() or f.stat().st_size > 8_000_000 or __import__("PIL.Image", fromlist=["Image"]).open(f).size != (1080, 1920):
            bad(f"mozaic: coperta {n} lipsește, e prea mare sau nu e 1080×1920")
        if not M.coperta(n).endswith(f"/brand/mozaic/{n}.jpg"):
            bad(f"mozaic: adresa copertei {n} e greșită")

    # titlul primei postări: pe rând, altul în română decât în engleză, același pe toate platformele aceluiași film
    f1, f2, f3, f4 = [f for f, x in F.FILMS.items() if not {"de_la", "pana"} & set(x)][-4:]  # patru filme bune tot anul
    if F.alege_tip(f1, "ro", []) != "avertisment" or F.alege_tip(f1, "en", []) != "rezultat":
        bad("titluri: prima alegere nu e alta în română decât în engleză")
    p = [ig(f1, ecran="avertisment"), {**ig(f1, ecran="avertisment"), "platform": "facebook"}, ig(f2, ecran="rezultat")]
    if F.alege_tip(f3, "ro", p) != "curiozitate" or F.alege_tip(f2, "ro", p) != "rezultat" or F.alege_tip(f1, "en", p) != "rezultat" or F.alege_tip(f4, "en", [], alt="rezultat") != "curiozitate":
        bad("titluri: nu vin pe rând sau se schimbă între platforme")
    multe = [ig(f"{t}{i}", id_=f"{t}{i}", ecran=t) for t in F.TIPURI for i in range(4)] + [ig("altul", id_="z", ecran="rezultat")]
    masuri = {f"instagram:{x['id']}": {"at6": {"views": 900 if x["choices"]["ecran"] == "curiozitate" else 100}} for x in multe}
    if F.alege_tip(f3, "ro", multe, masuri) != "curiozitate":
        bad("titluri: după destule măsurători, nu câștigă titlul cu cele mai multe vizualizări")

    # proba titlului: în română și în engleză pe dos, pe rând, același fel pe toate platformele limbii; după destule măsurători câștigă cel mai bun
    cur = lambda film, lang="ro", ore=30, id_="x": ig(film, lang, ore, id_, ecran=F.CURAT, rand="avertisment")  # noqa: E731
    if F.cu_titlu(f1, "ro", []) or not F.cu_titlu(f1, "en", [cur(f1)]) or not F.cu_titlu(f2, "ro", [cur(f1)]) or F.cu_titlu(f2, "en", [cur(f1), ig(f2, ecran="rezultat")]):
        bad("proba titlului: filmele nu ies pe rând cu titlu și fără, pe dos în cele două limbi")
    if not F.cu_titlu(f1, "en", [], alt=F.CURAT) or F.cu_titlu(f1, "en", [], alt="rezultat") or F.cu_titlu(f1, "ro", [cur(f1), ig(f2, ecran="rezultat", ore=2)]):
        bad("proba titlului: în aceeași rulare sau la o platformă rămasă în urmă, felul se schimbă")
    if F.alege_tip(f1, "ro", [cur(f1)]) != "avertisment" or F.alege_tip(f1, "en", [cur(f1)]) != "rezultat" or F.alege_tip(f3, "ro", [cur(f1), ig(f2, ecran="rezultat")]) != "curiozitate":
        bad("proba titlului: primul rând din text nu mai vine pe rând la filmele fără titlu")
    if F.cu_titlu(f3, "ro", [{**cur(f1), "time": "2026-12-22T10:00:00+00:00"}]):
        bad("proba titlului: ține seama de postările dinainte de probă")
    gata = [x for i in range(F.PROBA_CATE) for x in (cur(f"c{i}", id_=f"c{i}", ore=60 - i), ig(f"t{i}", id_=f"t{i}", ore=40 - i, ecran="rezultat"))]
    for bun in (F.CURAT, "rezultat"):
        ms = {f"instagram:{x['id']}": {"at6": {"views": 100, "skip_rate": 25.0 if x["choices"]["ecran"] == bun else 60.0}} for x in gata}
        if F.cu_titlu(f3, "ro", gata, ms) != (bun != F.CURAT) or F.cu_titlu(f3, "ro", gata + [ig("t9", id_="t9", ore=1, ecran="rezultat")], ms) != (bun == F.CURAT):
            bad(f"proba titlului: după destule măsurători nu câștigă „{bun}” (sau nu mai încearcă și celălalt fel)")

    # reluările: doar când nu mai e niciun film nou, cu alt titlu, la 24 de ore, cel mult două pe zi, cu oprire la rezultate slabe
    if F.RELUARI_PE_ZI:
        bad("reluări: același film a doua oară abia mai e arătat (docs/KNOWHOW.md, 30 dec. 2026); locul e al episodului automat")
    full, plan, pe_zi = dict(F.FILMS), {"ro": ["youtube", "instagram", "facebook"]}, F.RELUARI_PE_ZI
    try:
        F.RELUARI_PE_ZI = 2  # logica rămâne verificată, pentru ziua în care un film vechi de luni bune revine refăcut
        F.FILMS.clear()
        F.FILMS.update({k: {**full[k], "sha256": {"ro": "0" * 64, "en": ""}} for k in (f1, f2)})
        amandoua = [ig(f1, id_="1", ecran="avertisment"), ig(f2, id_="2", ecran="rezultat", ore=40)]
        mas = {"instagram:1": {"at6": {"views": 100}}, "instagram:2": {"at6": {"views": 700}}}
        if F.reluari(plan, amandoua[:1], mas, t0) or F.reluari({"ro": ["facebook"]}, amandoua, mas, t0):
            bad("reluări: un film revine cât mai e unul nou de postat sau pe altă platformă")
        if F.reluari(plan, amandoua, mas, t0) != {"ro": (f2, "avertisment")} and F.reluari(plan, amandoua, mas, t0) != {"ro": (f2, "curiozitate")}:
            bad(f"reluări: nu revine filmul cel mai văzut, cu alt titlu ({F.reluari(plan, amandoua, mas, t0)})")
        if F.reluari(plan, [ig(f1, id_="1", ecran="avertisment", ore=5), ig(f2, id_="2", ecran="rezultat", ore=20)], mas, t0):
            bad("reluări: un film revine mai repede de 24 de ore")
        rel = [ig(f1, id_=f"r{i}", ecran=t, ore=i + 1, reluare=True) for i, t in enumerate(("rezultat", "curiozitate"))]
        if F.reluari(plan, amandoua + rel, mas, t0):
            bad("reluări: mai mult de două pe zi")
        slabe = [ig("altul", id_=f"s{i}", ecran="rezultat", ore=50 + i, reluare=True) for i in range(4)]
        if F.reluari(plan, amandoua + slabe, {**mas, **{f"instagram:s{i}": {"at6": {"views": 20}} for i in range(4)}}, t0):
            bad("reluări: nu se opresc când aduc prea puține vizualizări")
    finally:
        F.RELUARI_PE_ZI = pe_zi
        F.FILMS.clear()
        F.FILMS.update(full)


def check_safety():
    """Token-urile nu ajung în istoricul public, iar paza de identitate oprește conturile care nu sunt Blup."""
    import os

    from . import kids_accounts as accounts
    fake = "EAAB" + "x" * 40
    os.environ["CHECK_FAKE_TOKEN"] = "s3cr3t-value-123456"
    msg = guard.redact(f"ConnectionError url: /v23.0/1?fields=status&access_token={fake}&x=1 s3cr3t-value-123456 Bearer ya29.{'a' * 30}")
    del os.environ["CHECK_FAKE_TOKEN"]
    if "x" * 40 in msg or "s3cr3t" in msg or "a" * 30 in msg:
        bad(f"redact: un token a rămas în mesaj: {msg}")
    accounts._cache.clear()
    accounts._cache[("youtube", "EN")] = {"name": "Blup - Find the Shadow", "handle": "@meetblup", "id": "a"}
    accounts._cache[("youtube", "RO")] = {"name": "Canal personal", "handle": "@cineva", "id": "b"}
    try:
        accounts.check("youtube", "EN")
    except accounts.WrongAccount:
        bad("identitate: canalul Blup EN a fost respins")
    try:
        accounts.check("youtube", "RO")
        bad("identitate: un canal care nu e Blup a trecut verificarea")
    except accounts.WrongAccount as e:
        if "personal" in str(e).lower() or "cineva" in str(e):
            bad("identitate: numele contului greșit apare în mesaj (jurnalele sunt publice)")
    plan = {"en": ["youtube"], "ro": ["youtube"]}
    from . import kids_autopost
    wrong = kids_autopost.check_accounts(plan)
    if plan != {"en": ["youtube"]} or wrong != ["youtube:ro"]:
        bad(f"identitate: planul după verificare e greșit: {plan} {wrong}")
    accounts._cache.clear()
    import importlib

    from .publish import meta as meta_mod
    keep = os.environ.get("GRAPH_VERSION")
    os.environ["GRAPH_VERSION"] = ""  # așa o dă GitHub când variabila repo-ului nu e setată
    importlib.reload(meta_mod)
    if not meta_mod.V or meta_mod.G.endswith("/"):
        bad("Meta: versiunea Graph API e goală când GRAPH_VERSION e goală (încărcările ar merge la …//id)")
    if keep is None:
        os.environ.pop("GRAPH_VERSION", None)
    else:
        os.environ["GRAPH_VERSION"] = keep
    importlib.reload(meta_mod)
    # copia pentru Instagram: fără edit lists, AAC 48 kHz, moov la început (altfel încărcarea e respinsă)
    import subprocess
    tmp = Path(tempfile.mkdtemp())
    src = tmp / "t.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=270x480:rate=30:duration=1", "-f", "lavfi",
                    "-i", "sine=frequency=440:sample_rate=44100:duration=1", "-c:v", "libx264", "-bf", "2", "-c:a", "aac", "-shortest",
                    str(src)], check=True)
    ig = meta_mod.ig_ready(src)
    data = ig.read_bytes()
    if b"elst" in data or data.find(b"moov") > data.find(b"mdat"):
        bad("Instagram: copia pentru încărcare are edit lists sau moov după mdat")


def main() -> int:
    for name, fn in (("reguli", check_rules), ("variante", check_options), ("obiecte", check_bank), ("texte", check_texts), ("umbre", check_match_friends), ("voci", check_voices), ("cuvinte", check_words), ("corpul lui Blup", check_corp), ("cine face", check_cine_face), ("calendarul", check_coada), ("parada", check_parade), ("tv", check_tv), ("clipul lung", check_tv_gata), ("greșeli", check_greseli), ("film", check_film), ("lecții", check_lectii), ("ceas", check_ceas), ("logică", check_logic), ("seria la cerere", check_serie), ("învățare", check_learning), ("urmăritorii", check_followers), ("glasurile", check_voice_warp), ("creatorii", check_creators), ("bilanțul filmelor", check_films_report), ("sondajul", check_poll), ("încărcarea pe YouTube", check_youtube_upload), ("Blup din șase coperte și reluările", check_mozaic), ("siguranță", check_safety)):
        print(f"• {name}")
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            bad(f"{name}: {type(e).__name__}: {e}")
    if "--render" in sys.argv and not problems:
        randare()
    print("\nTOTUL E ÎN REGULĂ" if not problems else f"\n{len(problems)} PROBLEME")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
