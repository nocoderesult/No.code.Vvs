"""Textele postărilor lui Blup: titlul YouTube, descrierea pe fiecare platformă, hashtag-urile și etichetele.

Reguli (sursele și cifrele: docs/KNOWHOW.md, „Descrierile”, studiul din 18 dec. 2026 pe 14 conturi Instagram și
257 de Shorts pentru copii, plus ghidurile oficiale YouTube și Meta):

- **YouTube** (clipurile sunt „pentru copii”, deci comentariile sunt oprite): titlul contează cel mai mult. Spune ce
  e în clip, vorbește cu privitorul (întrebarea din clip) și se termină cu #shorts, fără înșiruiri de cuvinte cheie.
  Descrierea e pentru părinți și pentru căutare: ce face copilul în clip (exact cât face, fără promisiuni educative
  mai mari), lista personajelor cu sunetul lor, un sfat pentru vizionarea împreună, seria. 3 hashtag-uri (YouTube le
  arată pe primele 3 deasupra titlului). Etichetele ajută doar la căutările scrise altfel (fără diacritice).
- **Instagram, Facebook** (comentariile merg): o întrebare sinceră pentru părinți în primul rând, apoi ce face
  copilul, lista scurtă și sfatul, sub 300 de caractere înainte de hashtag-uri. 5 hashtag-uri specifice (limita
  Instagram), alese după cele folosite de canalele mari pentru copii din fiecare limbă.
- **Niciodată**: cereri de like/share/comentariu/abonare (Meta: „engagement bait”; `kids_guard.lint`), „👇”, MAJUSCULE,
  cuvinte cheie repetate, „clip nou în fiecare zi” sau alte promisiuni.
"""
from __future__ import annotations

TITLE_FIT = 95  # YouTube taie la 100; lăsăm loc pentru numărul episodului


def fit(*candidates: str, limit: int = TITLE_FIT) -> str:
    """Primul titlu care încape (cel mai complet întâi), altfel cel mai scurt."""
    for t in candidates:
        if len(t) <= limit:
            return t
    return min(candidates, key=len)


# emoji-urile cu fața animalului: mai prietenoase decât animalul întreg (🐎 e un cal de curse), ca la canalele mari
# pentru copii („🐶🐱🐴🐐”, „🐶 Ham! 🐱 Miau! 🐭 Chiț!”)
FACE = {"cow": "🐮", "pig": "🐷", "horse": "🐴", "dog": "🐶", "cat": "🐱", "rabbit": "🐰", "mouse": "🐭", "tiger": "🐯",
        "monkey": "🐵", "bear": "🐻", "panda": "🐼", "frog": "🐸", "lion": "🦁", "chicken": "🐔"}


def face(slug: str, default: str) -> str:
    return FACE.get(slug, default)


def listing(rows: list[tuple[str, str, str | None]]) -> str:
    """Lista pe rânduri pentru YouTube: „🐄 vacă – Muuu!” (sunetul doar unde îl face în clip)."""
    return "\n".join(f"{e} {n[:1].upper()}{n[1:]}" + (f" – {s}" if s else "") for e, n, s in rows)


def inline(rows: list[tuple[str, str, str | None]]) -> str:
    """Lista scurtă pentru Instagram/Facebook: „🐄 vacă · 🐷 purceluș · …”."""
    return " · ".join(f"{e} {n[:1].lower()}{n[1:]}" for e, n, _ in rows)


def pack(*, title: str, yt: list[str], ig: list[str], tags_ig: list[str], tags_yt: list[str], yt_tags: list[str],
         credit: str) -> dict:
    """Câmpurile episodului (meta): `body`/`hashtags` pentru Instagram, Facebook, TikTok; `body_yt`/`hashtags_yt` și
    `yt_tags` pentru YouTube (kids_guard.caption_for alege). `caption` rămâne textul complet de Instagram."""
    body = "\n".join(x for x in ig if x)
    body_yt = "\n\n".join(x for x in yt if x)
    return {"title": title, "body": body, "body_yt": body_yt, "hashtags": tags_ig, "hashtags_yt": tags_yt,
            "yt_tags": yt_tags, "credit": credit, "caption": f"{body}\n\n{' '.join(tags_ig)}\n\n{credit}"}


# vizionarea împreună: copiii mici învață mai mult dintr-un clip când un adult e acolo și vorbește cu ei (AAP), iar
# pauzele cu întrebări ajută la cuvinte noi (docs/KNOWHOW.md); sfatul spune exact ce să facă părintele în clipul ăsta
WHY = {"en": "Little ones learn more from a video when a grown-up watches and talks with them.",
       "ro": "Copiii mici învață mai mult dintr-un clip când un adult se uită cu ei și vorbește cu ei."}

CREDIT_MUSIC = {"en": "Music: \"{track}\" Kevin MacLeod (incompetech.com), licensed under CC BY 4.0.",
                "ro": "Muzică: „{track}” Kevin MacLeod (incompetech.com), licență CC BY 4.0."}


def credit(lang: str, art: str, track: str) -> str:
    return f"{art} {CREDIT_MUSIC[lang].format(track=track)}"


# ---------------------------------------------------------------- „10 prieteni cu Blup” (parada)

PARADE_Q = {"who": {"en": "Who's Coming?", "ro": "Cine vine?"}, "what": {"en": "What's This?", "ro": "Ce e asta?"}}
PARADE_Q_LINE = {"who": {"en": "\"Who's coming?\"", "ro": "„Cine vine?”"}, "what": {"en": "\"What's this?\"", "ro": "„Ce e asta?”"}}
# ce caută părinții, în cuvintele lor (titlurile canalelor mari: „Animale de la fermă pentru copii”, „Animal Sounds”)
PARADE_TOPIC = {
    "ferma": {"en": "Farm Animals and Their Sounds", "ro": "Animalele de la fermă și sunetele lor"},
    "jungla": {"en": "Wild Animals and Their Sounds", "ro": "Animalele sălbatice și sunetele lor"},
    "mare": {"en": "Sea Animals for Kids", "ro": "Animale din mare pentru copii"},
    "pasari": {"en": "Birds for Kids", "ro": "Păsări pentru copii"},
    "livada": {"en": "Fruits for Kids", "ro": "Fructe pentru copii"},
    "legume": {"en": "Vegetables for Kids", "ro": "Legume pentru copii"},
    "vehicule": {"en": "Vehicles and Their Sounds", "ro": "Mijloacele de transport și sunetele lor"},
}
PARADE_SHORT = {"ferma": {"en": "Farm Animals", "ro": "Animale de la fermă"}, "jungla": {"en": "Wild Animals", "ro": "Animale sălbatice"},
                "mare": {"en": "Sea Animals", "ro": "Animale din mare"}, "pasari": {"en": "Birds", "ro": "Păsări"},
                "livada": {"en": "Fruits", "ro": "Fructe"}, "legume": {"en": "Vegetables", "ro": "Legume"},
                "vehicule": {"en": "Vehicles", "ro": "Mijloace de transport"}}
PARADE_N = {"ferma": {"en": "10 farm animals", "ro": "10 animale de la fermă"}, "jungla": {"en": "10 wild animals", "ro": "10 animale sălbatice"},
            "mare": {"en": "10 sea animals", "ro": "10 animale din mare"}, "pasari": {"en": "10 birds", "ro": "10 păsări"},
            "livada": {"en": "10 fruits", "ro": "10 fructe"}, "legume": {"en": "10 vegetables", "ro": "10 legume"},
            "vehicule": {"en": "10 vehicles", "ro": "10 mijloace de transport"}}
# întrebarea pentru părinți (Instagram/Facebook): preferatul celui mic
PARADE_FAV = {"ferma": {"en": "Which farm animal does your little one love most?", "ro": "Care animal de la fermă îi place cel mai mult celui mic?"},
              "jungla": {"en": "Which wild animal does your little one love most?", "ro": "Care animal sălbatic îi place cel mai mult celui mic?"},
              "mare": {"en": "Which sea animal does your little one love most?", "ro": "Care animal din mare îi place cel mai mult celui mic?"},
              "pasari": {"en": "Which bird does your little one love most?", "ro": "Care pasăre îi place cel mai mult celui mic?"},
              "livada": {"en": "Which fruit does your little one love most?", "ro": "Care fruct îi place cel mai mult celui mic?"},
              "legume": {"en": "Which vegetable does your little one love most?", "ro": "Care legumă îi place cel mai mult celui mic?"},
              "vehicule": {"en": "Which vehicle does your little one love most?", "ro": "Care mijloc de transport îi place cel mai mult celui mic?"}}
# hashtag-urile: Instagram/Facebook câte 5 (subiectul, sunetele/cuvintele, desenele, vârsta, Blup); YouTube primele 3
# (cele mai folosite de Shorts-urile pentru copii din fiecare limbă: RO #suneteleanimalelor #animalepentrucopii
# #deseneanimate #gradinita; EN #animalsounds #toddlerlearning #kidslearning #preschool)
PARADE_TAGS = {
    "ferma": {"en": ["#farmanimals", "#animalsounds", "#toddlerlearning", "#kidslearning", "#blup"],
              "ro": ["#animalepentrucopii", "#suneteleanimalelor", "#deseneanimate", "#gradinita", "#blup"]},
    "jungla": {"en": ["#wildanimals", "#animalsounds", "#toddlerlearning", "#kidslearning", "#blup"],
               "ro": ["#animalesalbatice", "#suneteleanimalelor", "#deseneanimate", "#gradinita", "#blup"]},
    "mare": {"en": ["#seaanimals", "#animalsforkids", "#toddlerlearning", "#kidslearning", "#blup"],
             "ro": ["#animalemarine", "#animalepentrucopii", "#deseneanimate", "#gradinita", "#blup"]},
    "pasari": {"en": ["#birds", "#animalsforkids", "#toddlerlearning", "#kidslearning", "#blup"],
               "ro": ["#pasari", "#animalepentrucopii", "#deseneanimate", "#gradinita", "#blup"]},
    "livada": {"en": ["#fruits", "#fruitnames", "#toddlerlearning", "#kidslearning", "#blup"],
               "ro": ["#fructe", "#invatamprinjoaca", "#deseneanimate", "#gradinita", "#blup"]},
    "legume": {"en": ["#vegetables", "#healthyeating", "#toddlerlearning", "#kidslearning", "#blup"],
               "ro": ["#legume", "#invatamprinjoaca", "#deseneanimate", "#gradinita", "#blup"]},
    "vehicule": {"en": ["#vehicles", "#vehiclesounds", "#toddlerlearning", "#kidslearning", "#blup"],
                 "ro": ["#mijloacedetransport", "#invatamprinjoaca", "#deseneanimate", "#gradinita", "#blup"]},
}
# etichetele YouTube (nu se văd; ajută la căutările fără diacritice și la numele canalului)
PARADE_YT_TAGS = {
    "ferma": {"en": ["farm animals for kids", "farm animal sounds", "animal sounds for toddlers", "guess the animal"],
              "ro": ["animale de la ferma", "animalele de la ferma pentru copii", "sunetele animalelor", "ghiceste animalul"]},
    "jungla": {"en": ["wild animals for kids", "wild animal sounds", "jungle animals for toddlers", "guess the animal"],
               "ro": ["animale salbatice", "animale salbatice pentru copii", "sunetele animalelor", "ghiceste animalul"]},
    "mare": {"en": ["sea animals for kids", "ocean animals for toddlers", "guess the animal"],
             "ro": ["animale din mare", "animale marine pentru copii", "ghiceste animalul"]},
    "pasari": {"en": ["birds for kids", "bird names for toddlers", "guess the bird"],
               "ro": ["pasari pentru copii", "pasari", "ghiceste pasarea"]},
    "livada": {"en": ["fruits for kids", "fruit names for toddlers", "guess the fruit"],
               "ro": ["fructe pentru copii", "fructele", "ghiceste fructul"]},
    "legume": {"en": ["vegetables for kids", "vegetable names for toddlers", "guess the vegetable"],
               "ro": ["legume pentru copii", "legumele", "ghiceste leguma"]},
    "vehicule": {"en": ["vehicles for kids", "vehicle sounds", "fire truck for kids", "guess the vehicle"],
                 "ro": ["mijloace de transport pentru copii", "masini pentru copii", "masina de pompieri", "ghiceste"]},
}
BRAND_TAGS = {"en": ["toddler learning", "preschool", "Blup", "Blup Find the Shadow"],
              "ro": ["desene animate pentru copii", "invatam prin joaca", "Blup", "Blup Gaseste umbra"]}
PARADE_SERIES = {"en": "From the series \"10 Friends with Blup\", episode {ep}.", "ro": "Seria „10 prieteni cu Blup”, episodul {ep}."}


def parade(lang: str, cat: str, ask: str, rows: list[tuple[str, str, str | None]], ep: int, next_line: str,
           art_credit: str, track: str) -> dict:
    """Parada: întâi întrebarea („Cine vine?” / „Ce e asta?”), copilul ghicește, apoi Blup spune numele și prietenul
    își face sunetul (unde are unul)."""
    emo = "".join(e for e, _, _ in rows[:3])
    sounds = sum(1 for *_, s in rows if s) >= len(rows) / 2
    q, ql = PARADE_Q[ask][lang], PARADE_Q_LINE[ask][lang]
    title = fit(f"{q} {emo} {PARADE_TOPIC[cat][lang]} | {'Guess with Blup' if lang == 'en' else 'Ghicește cu Blup'} · Ep. {ep} #shorts",
                f"{q} {emo} {PARADE_SHORT[cat][lang]} | Blup · Ep. {ep} #shorts")
    if lang == "en":
        who = "who it is" if ask == "who" else "what it is"
        snd = " and each friend makes its sound" if sounds else ""
        hook = f"{ql} Your child guesses first, then Blup says {who}{snd}. {PARADE_N[cat][lang].capitalize()}, one at a time, at a calm pace."
        tip = (f"Parent tip: after {ql}, tap the screen to pause and let your child guess. Then say the name"
               f"{' and the sound' if sounds else ''} together. {WHY[lang]}")
        ig2 = f"{ql} Blup asks, your child guesses, then hears the name{' and the sound' if sounds else ''}."
        ig_tip = f"Tip: pause after {ql} and let them answer."
        inside = "In this video:"
    else:
        who = "cine e" if ask == "who" else "ce e"
        snd = " și fiecare prieten își face sunetul" if sounds else ""
        hook = f"{ql} Copilul ghicește primul, apoi Blup spune {who}{snd}. {PARADE_N[cat][lang].capitalize()}, pe rând, în ritm liniștit."
        tip = (f"Sfat pentru părinți: după {ql}, atingeți ecranul ca să opriți clipul și lăsați-l pe cel mic să ghicească. "
               f"Apoi spuneți împreună numele{' și sunetul' if sounds else ''}. {WHY[lang]}")
        ig2 = f"{ql} Blup întreabă, copilul ghicește, apoi află numele{' și sunetul' if sounds else ''}."
        ig_tip = f"Sfat: opriți clipul după {ql} și lăsați-l pe cel mic să răspundă."
        inside = "În clip:"
    series = PARADE_SERIES[lang].format(ep=ep)
    tags = PARADE_TAGS[cat][lang]
    return pack(title=title,
                yt=[hook, f"{inside}\n{listing(rows)}", tip, "\n".join(x for x in (series, next_line) if x)],
                ig=[f"{PARADE_FAV[cat][lang]} {emo}", ig2, f"{inside} {inline(rows)}", ig_tip, next_line],
                tags_ig=tags, tags_yt=tags[:3], yt_tags=PARADE_YT_TAGS[cat][lang] + BRAND_TAGS[lang],
                credit=credit(lang, art_credit, track))


# ---------------------------------------------------------------- „Cine se ascunde?” (primele cuvinte)

WORDS_TAGS = {"en": ["#firstwords", "#animalsounds", "#toddlerlearning", "#kidslearning", "#blup"],
              "ro": ["#primelecuvinte", "#suneteleanimalelor", "#deseneanimate", "#gradinita", "#blup"]}
WORDS_YT_TAGS = {"en": ["guess the animal by sound", "animal sounds for toddlers", "first words for toddlers", "who's hiding",
                        "learn to talk"],
                 "ro": ["sunetele animalelor", "ghiceste animalul dupa sunet", "primele cuvinte", "cine se ascunde",
                        "invatam sa vorbim"]}


def words(lang: str, rows: list[tuple[str, str, str | None]], ep: int, art_credit: str, track: str) -> dict:
    """„Cine se ascunde?”: animalul își face sunetul din tufiș, copilul ghicește, animalul iese, copilul spune cuvântul
    cu Blup („Spune cu mine!” / „Acum tu!”), cu pauze scurte pentru răspuns."""
    emo = "".join(e for e, _, _ in rows[:3])
    if lang == "en":
        title = fit(f"Who's Hiding? {emo} Guess the Animal by Sound | First Words with Blup · Ep. {ep} #shorts",
                    f"Who's Hiding? {emo} Guess the Animal by Sound | Blup · Ep. {ep} #shorts")
        hook = ("\"Who makes this sound?\" An animal hides behind a bush and makes its sound. Your child guesses, the animal "
                "pops out, then your child says the word with Blup.")
        tip = ("Parent tip: Blup makes short pauses for your child to guess the animal and then repeat the word. If your "
               f"little one needs more time, tap the screen to pause. {WHY[lang]}")
        series = f"From the series \"Who's Hiding?\", episode {ep}."
        ig = ["Which animal does your little one love most? " + emo,
              "Who's hiding in the bush? Your child listens to the sound, guesses the animal, then says the word with Blup.",
              f"In this video: {inline(rows)}",
              "Tip: if your little one needs more time to answer, tap the screen to pause."]
        inside = "In this video:"
    else:
        title = fit(f"Cine se ascunde? {emo} Ghicește animalul după sunet | Primele cuvinte cu Blup · Ep. {ep} #shorts",
                    f"Cine se ascunde? {emo} Ghicește animalul după sunet | Blup · Ep. {ep} #shorts")
        hook = ("„Cine face așa?” Un animal se ascunde după tufiș și își face sunetul. Copilul ghicește, animalul iese din "
                "tufiș, apoi cel mic spune cuvântul împreună cu Blup.")
        tip = ("Sfat pentru părinți: Blup face pauze scurte, ca cel mic să ghicească animalul și apoi să repete cuvântul. "
               f"Dacă are nevoie de mai mult timp, atingeți ecranul ca să opriți clipul. {WHY[lang]}")
        series = f"Seria „Cine se ascunde?”, episodul {ep}."
        ig = ["Care animal îi place cel mai mult celui mic? " + emo,
              "Cine se ascunde în tufiș? Copilul ascultă sunetul, ghicește animalul și spune cuvântul cu Blup.",
              f"În clip: {inline(rows)}",
              "Sfat: dacă cel mic are nevoie de mai mult timp să răspundă, atingeți ecranul ca să opriți clipul."]
        inside = "În clip:"
    tags = WORDS_TAGS[lang]
    return pack(title=title, yt=[hook, f"{inside}\n{listing(rows)}", tip, series], ig=ig, tags_ig=tags, tags_yt=tags[:3],
                yt_tags=WORDS_YT_TAGS[lang] + BRAND_TAGS[lang], credit=credit(lang, art_credit, track))


# ---------------------------------------------------------------- „Găsește umbra” (jocul umbrelor)

# variantele de titlu și de primă frază le alege învățarea (kids_learn: DIMS["title"], DIMS["caption"]); cheile rămân
# aceleași, textele sunt rescrise pentru părinți (cine citește descrierea) și fără „👇” / „scrie-ne”
MATCH_TITLE = {
    "en": {"t0": ("Find the Right Shadow!", "& more", "Shadow Matching Game for Kids"),
           "t1": ("Can You Match the Shadow?", "", "Shadow Puzzle for Toddlers"),
           "t2": ("Whose Shadow Is It?", "& more", "Shadow Game with Blup")},
    "ro": {"t0": ("Alege umbra potrivită!", "și altele", "Jocul umbrelor pentru copii"),
           "t1": ("Găsești umbra corectă?", "", "Joc de atenție pentru copii mici"),
           "t2": ("A cui e umbra?", "și altele", "Jocul umbrelor cu Blup")},
}
MATCH_CAPTION = {
    "en": {"c0": "Which shadow is the right one? 🔍 Your child guesses first, then Blup checks. How many did they find before Blup?",
           "c1": "Blup keeps picking the wrong shadow 😅 Your little one can help by calling out the answer first.",
           "c2": "Shadow game time with Blup 🌟 Each object has a few shadows; your child looks for the right one and learns its name.",
           "c3": "Which one did your little one like most? 🔍 Find the shadows together with Blup."},
    "ro": {"c0": "Care e umbra potrivită? 🔍 Copilul ghicește primul, apoi Blup verifică. Câte a găsit cel mic înaintea lui Blup?",
           "c1": "Blup tot alege umbra greșită 😅 Cel mic îl poate ajuta: spune răspunsul înaintea lui.",
           "c2": "Jocul umbrelor cu Blup 🌟 Fiecare obiect are câteva umbre; copilul o caută pe cea potrivită și îi învață numele.",
           "c3": "Care obiect i-a plăcut cel mai mult celui mic? 🔍 Găsiți umbrele împreună cu Blup."},
}
MATCH_TAGS = {"en": ["#shadowmatching", "#kidslearning", "#preschool", "#toddlerlearning", "#blup"],
              "ro": ["#invatamprinjoaca", "#jocuripentrucopii", "#deseneanimate", "#gradinita", "#blup"]}
MATCH_YT_TAGS = {"en": ["shadow matching", "find the shadow", "shadow game for kids", "guess the shadow", "kids games"],
                 "ro": ["joc cu umbre", "gaseste umbra", "ghiceste umbra", "jocuri pentru copii", "jocuri educative"]}


def match(lang: str, rows: list[tuple[str, str, str | None]], names_title: list[str], ep: int | None, title_key: str,
          caption_key: str, art_credit: str, track: str) -> dict:
    """„Găsește umbra”: pentru fiecare obiect, câteva umbre; copilul o alege pe cea potrivită, apoi Blup încearcă."""
    emo = "".join(e for e, _, _ in rows[:3])
    head, more, tail = MATCH_TITLE[lang].get(title_key, MATCH_TITLE[lang]["t0"])
    end = f" · Ep. {ep} #shorts" if ep else " #shorts"
    cands = []
    for k in (3, 2, 1):
        ns = ", ".join(names_title[:k]) + (f" {more}" if more else "")
        cands.append(f"{head} {emo} {ns} | {tail}{end}")
    cands.append(f"{head} {emo} {tail}{end}")
    title = fit(*cands)
    cap = MATCH_CAPTION[lang].get(caption_key, MATCH_CAPTION[lang]["c0"])
    if lang == "en":
        hook = ("Whose shadow is it? 🔍 Each object comes with a few shadows. Your child looks for the right one first, then "
                "sees whether Blup finds it too.")
        tip = ("Parent tip: let your child point to the right shadow before Blup picks, then say the object's name "
               f"together. {WHY[lang]}")
        series = f"From the series \"Find the Shadow with Blup\"{f', episode {ep}' if ep else ''}."
        ig_tip = "Tip: let your little one point to the right shadow before Blup picks."
        inside = "In this episode:"
    else:
        hook = ("A cui e umbra? 🔍 Fiecare obiect vine cu câteva umbre. Copilul o caută primul pe cea potrivită, apoi vede "
                "dacă o găsește și Blup.")
        tip = ("Sfat pentru părinți: lăsați-l pe cel mic să arate cu degetul umbra potrivită înainte să aleagă Blup, apoi "
               f"spuneți împreună numele obiectului. {WHY[lang]}")
        series = f"Seria „Găsește umbra cu Blup”{f', episodul {ep}' if ep else ''}."
        ig_tip = "Sfat: lăsați-l pe cel mic să arate cu degetul umbra potrivită înainte să aleagă Blup."
        inside = "În episod:"
    tags = MATCH_TAGS[lang]
    return pack(title=title, yt=[hook, f"{inside} {inline(rows)}", tip, series],
                ig=[cap, f"{inside} {inline(rows)}", ig_tip, series],
                tags_ig=tags, tags_yt=tags[:3], yt_tags=MATCH_YT_TAGS[lang] + BRAND_TAGS[lang],
                credit=credit(lang, art_credit, track))
