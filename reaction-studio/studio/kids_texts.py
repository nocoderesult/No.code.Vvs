"""Textele postărilor lui Blup: titlul YouTube, descrierea pe fiecare platformă, hashtag-urile și etichetele.

Cine le citește: părintele, care se uită cu cel mic (docs/KNOWHOW.md, „Descrierile”; studiul din 18 dec. 2026 pe 14
conturi Instagram și 257 de Shorts pentru copii, plus ghidurile oficiale YouTube și Meta). Reguli:

- **Vorbim cu părintele, la „tu”**, cald și concret. Primul rând e un moment pe care îl recunoaște („Cel mic face deja
  „Muuuu!” ca vaca?”) sau o mică provocare pentru cel mic; apoi exact cum se joacă împreună cu clipul. Fără ton de
  manual („Sfat pentru părinți”), fără promisiuni mai mari decât ce face clipul. Cârligul se schimbă de la un episod
  la altul (după numărul episodului), ca postările să nu sune la fel.
- **Emoji puține**: cel mult unul în titlu și unul la finalul primului rând pe Instagram/Facebook; niciunul în
  descrierea YouTube. Fără liste de emoji (feedback 18 dec.: „pui o grămadă de emoji-uri”).
- **YouTube** (clipurile sunt „pentru copii”, comentariile sunt oprite): titlul spune ce e în clip și se termină cu
  #shorts; descrierea: cârligul, jocul împreună, cine apare (în propoziție), de ce contează vocea părintelui, seria.
  3 hashtag-uri (YouTube le arată deasupra titlului). Etichetele ajută doar la căutările scrise altfel.
- **Instagram, Facebook** (comentariile merg): cârligul, jocul pe scurt, o întrebare sinceră despre cel mic, seria;
  5 hashtag-uri specifice (limita Instagram).
- **Creditul**: doar muzica, pentru că licența CC BY 4.0 o cere (titlul, autorul, sursa, licența și adresa ei). Fără
  rând de „Ilustrații” (cerut pe 18 dec.); licențele desenelor stau în repo, lângă fișiere.
- **Niciodată**: cereri de like/share/comentariu/abonare (Meta: „engagement bait”; `kids_guard.lint`), „👇”,
  MAJUSCULE, cuvinte cheie înșirate, „clip nou în fiecare zi” sau alte promisiuni.
"""
from __future__ import annotations

import re

TITLE_FIT = 95  # YouTube taie la 100; lăsăm loc pentru numărul episodului

# cât de multe emoji are voie fiecare text (kids_check verifică)
EMOJI_MAX = {"title": 1, "body": 1, "body_yt": 0}
_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]")


def emoji_count(text: str) -> int:
    return len(_EMOJI.findall(text))


def fit(*candidates: str, limit: int = TITLE_FIT) -> str:
    """Primul titlu care încape (cel mai complet întâi), altfel cel mai scurt."""
    for t in candidates:
        if len(t) <= limit:
            return t
    return min(candidates, key=len)


# emoji-ul cu fața animalului (doar unul, în titlu și la primul rând): mai prietenos decât animalul întreg
FACE = {"cow": "🐮", "pig": "🐷", "horse": "🐴", "dog": "🐶", "cat": "🐱", "rabbit": "🐰", "mouse": "🐭", "tiger": "🐯",
        "monkey": "🐵", "bear": "🐻", "panda": "🐼", "frog": "🐸", "lion": "🦁", "chicken": "🐔"}


def face(slug: str, default: str) -> str:
    return FACE.get(slug, default)


# forma cu articol a numelor românești, pentru propoziții firești („ca purcelușul”, „Azi vin pe rând: vaca, oaia…”);
# kids_check verifică să existe pentru fiecare personaj din paradă și din „Cine se ascunde?”
THE_RO = {
    "vacă": "vaca", "purceluș": "purcelușul", "oaie": "oaia", "cal": "calul", "găină": "găina", "rață": "rața",
    "capră": "capra", "câine": "câinele", "pisică": "pisica", "iepuraș": "iepurașul", "broască": "broasca",
    "leu": "leul", "elefant": "elefantul", "girafă": "girafa", "zebră": "zebra", "maimuță": "maimuța", "tigru": "tigrul",
    "urs": "ursul", "hipopotam": "hipopotamul", "panda": "panda", "crocodil": "crocodilul",
    "pește": "peștele", "delfin": "delfinul", "caracatiță": "caracatița", "crab": "crabul", "țestoasă": "țestoasa",
    "balenă": "balena", "stea de mare": "steaua de mare", "căluț de mare": "căluțul de mare", "meduză": "meduza",
    "rechin": "rechinul",
    "bufniță": "bufnița", "papagal": "papagalul", "pinguin": "pinguinul", "flamingo": "flamingoul", "cocoș": "cocoșul",
    "vultur": "vulturul", "lebădă": "lebăda", "păun": "păunul", "tucan": "tucanul", "struț": "struțul",
    "măr": "mărul", "banană": "banana", "portocală": "portocala", "căpșună": "căpșuna", "struguri": "strugurii",
    "pepene": "pepenele", "ananas": "ananasul", "pară": "para", "cireșe": "cireșele", "lămâie": "lămâia",
    "morcov": "morcovul", "roșie": "roșia", "broccoli": "broccoli", "știulete de porumb": "știuletele de porumb",
    "cartof": "cartoful", "castravete": "castravetele", "ardei": "ardeiul", "vânătă": "vânăta", "dovleac": "dovleacul",
    "mazăre": "mazărea",
    "mașină de pompieri": "mașina de pompieri", "mașină de poliție": "mașina de poliție", "ambulanță": "ambulanța",
    "autobuz": "autobuzul", "tractor": "tractorul", "tren": "trenul", "avion": "avionul", "elicopter": "elicopterul",
    "barcă cu pânze": "barca cu pânze", "bicicletă": "bicicleta",
}


def low(name: str) -> str:
    return name[:1].lower() + name[1:]


def the(lang: str, name: str) -> str:
    """„vaca” / „the cow”."""
    n = low(name)
    return THE_RO.get(n, n) if lang == "ro" else f"the {n}"


def has_the(name: str) -> bool:
    return low(name) in THE_RO


AND = {"ro": "și", "en": "and"}
NUM = {"ro": {3: "trei", 4: "patru", 5: "cinci", 6: "șase", 7: "șapte", 8: "opt", 9: "nouă", 10: "zece"},
       "en": {3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}}


def num(lang: str, n: int) -> str:
    return NUM[lang].get(n, str(n))


def joined(lang: str, items: list[str]) -> str:
    """„vaca, oaia și calul” / „cow, sheep and horse”."""
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} {AND[lang]} {items[-1]}"


def quote(lang: str, text: str) -> str:
    return f"„{text}”" if lang == "ro" else f"“{text}”"


def pack(*, title: str, yt: list[str], ig: list[str], tags_ig: list[str], tags_yt: list[str], yt_tags: list[str],
         credit: str) -> dict:
    """Câmpurile episodului (meta): `body`/`hashtags` pentru Instagram, Facebook, TikTok; `body_yt`/`hashtags_yt` și
    `yt_tags` pentru YouTube (kids_guard.caption_for alege). `caption` rămâne textul complet de Instagram."""
    body = "\n\n".join(x for x in ig if x)
    body_yt = "\n\n".join(x for x in yt if x)
    return {"title": title, "body": body, "body_yt": body_yt, "hashtags": tags_ig, "hashtags_yt": tags_yt,
            "yt_tags": yt_tags, "credit": credit, "caption": f"{body}\n\n{' '.join(tags_ig)}\n\n{credit}"}


# vizionarea împreună: copiii mici învață mai mult dintr-un clip când un adult e acolo și vorbește cu ei (AAP, „Media
# and Young Minds”; docs/KNOWHOW.md), așa că descrierea YouTube se încheie cu asta, spus pe față
WHY = {"en": "Little ones learn the most when they don't watch alone. Your voice matters more than any cartoon.",
       "ro": "Cei mici învață cel mai mult când nu se uită singuri. Vocea ta contează mai mult decât orice desen animat."}
PAUSE = {"en": "If they need more time, just pause the video.", "ro": "Dacă are nevoie de mai mult timp, pune pauză."}
HOW = {"en": "How to play:", "ro": "Cum vă jucați:"}

CREDIT_MUSIC = {"en": "Music: “{track}” by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0: "
                      "creativecommons.org/licenses/by/4.0",
                "ro": "Muzică: „{track}” de Kevin MacLeod (incompetech.com), licență CC BY 4.0: "
                      "creativecommons.org/licenses/by/4.0"}


def credit(lang: str, track: str) -> str:
    return CREDIT_MUSIC[lang].format(track=track)


def first_sound(rows: list[tuple[str, str, str | None]]) -> tuple[str, str, str] | None:
    """Primul personaj din clip care își face sunetul: (emoji, nume, sunet)."""
    return next(((e, n, s) for e, n, s in rows if s), None)


# ---------------------------------------------------------------- „10 prieteni cu Blup” (parada)

PARADE_Q = {"who": {"en": "Who's Coming?", "ro": "Cine vine?"}, "what": {"en": "What's This?", "ro": "Ce e asta?"}}
PARADE_ASK = {"who": {"en": "Who's coming?", "ro": "Cine vine?"}, "what": {"en": "What's this?", "ro": "Ce e asta?"}}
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
# pluralul din propoziții („Câte animale de la fermă recunoaște cel mic?”)
PARADE_PLURAL = {"ferma": {"en": "farm animals", "ro": "animale de la fermă"}, "jungla": {"en": "wild animals", "ro": "animale sălbatice"},
                 "mare": {"en": "sea animals", "ro": "animale din mare"}, "pasari": {"en": "birds", "ro": "păsări"},
                 "livada": {"en": "fruits", "ro": "fructe"}, "legume": {"en": "vegetables", "ro": "legume"},
                 "vehicule": {"en": "vehicles", "ro": "mijloace de transport"}}
# întrebarea de la final pe Instagram/Facebook: preferatul celui mic, ca întrebarea lui Blup de la finalul clipului
# („Care ți-a plăcut cel mai mult?”); o întrebare adevărată, nu „scrie-ne în comentarii”
PARADE_FAV = {"en": "Which one is your little one's favorite?", "ro": "Care e preferatul celui mic?"}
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
PARADE_SERIES = {"en": "“10 Friends with Blup”, episode {ep}.", "ro": "„10 prieteni cu Blup”, episodul {ep}."}
NEXT_TIME = {"en": "Next time: {what}.", "ro": "Data viitoare: {what}."}


def next_time(lang: str, what: str) -> str:
    return NEXT_TIME[lang].format(what=what)


def _parade_hooks(lang: str, cat: str, rows: list) -> list[tuple[str, str, str]]:
    """Variantele de cârlig: (prima frază, continuarea, emoji-ul primului rând)."""
    pl, n, snd = PARADE_PLURAL[cat][lang], num(lang, len(rows)), first_sound(rows)
    e0 = rows[0][0]
    hooks = []
    if lang == "en":
        if snd:
            hooks.append((f"Does your little one already go {quote(lang, snd[2])} like {the(lang, snd[1])}?",
                          f"Let's see how many {pl} they can name on their own.", snd[0]))
        hooks.append((f"How many {pl} can your little one name on the first try?", "", e0))
        hooks.append((f"Grab your little one for a guessing game: {n} {pl} are on their way, one by one.", "", e0))
    else:
        if snd:
            hooks.append((f"Cel mic face deja {quote(lang, snd[2])} ca {the(lang, snd[1])}?",
                          f"Hai să vedem câte {pl} recunoaște singur.", snd[0]))
        hooks.append((f"Câte {pl} recunoaște cel mic din prima?", "", e0))
        hooks.append((f"Ia-l pe cel mic lângă tine pentru un joc de ghicit: vin pe rând {n} {pl}.", "", e0))
    return hooks


def parade(lang: str, cat: str, ask: str, rows: list[tuple[str, str, str | None]], ep: int, next_line: str,
           track: str) -> dict:
    """Parada: întâi întrebarea („Cine vine?” / „Ce e asta?”), copilul ghicește, apoi Blup spune numele și prietenul
    își face sunetul (unde are unul). `next_line`: „Data viitoare: fructele.” (sau gol)."""
    sounds = sum(1 for *_, s in rows if s) >= len(rows) / 2
    q, ql = PARADE_Q[ask][lang], quote(lang, PARADE_ASK[ask][lang])
    hooks = _parade_hooks(lang, cat, rows)
    h1, h2, emo = hooks[ep % len(hooks)]
    title = fit(f"{q} {emo} {PARADE_TOPIC[cat][lang]} | {'Guess with Blup' if lang == 'en' else 'Ghicește cu Blup'} · Ep. {ep} #shorts",
                f"{q} {emo} {PARADE_SHORT[cat][lang]} | Blup · Ep. {ep} #shorts")
    if lang == "en":
        names = [low(n) for _, n, _ in rows]
        play = (f"{HOW[lang]} when Blup asks {ql}, let your little one guess first. Then say the name together"
                f"{' and make the sound' if sounds else ''}. {PAUSE[lang]}")
        play_ig = f"When Blup asks {ql}, let them guess first, then {'make the sound' if sounds else 'say the name'} together."
        who = f"Today's friends: {joined(lang, names)}."
    else:
        names = [the(lang, n) for _, n, _ in rows]
        play = (f"{HOW[lang]} când Blup întreabă {ql}, lasă-l pe cel mic să ghicească primul. Apoi spuneți numele "
                f"împreună{' și faceți sunetul amândoi' if sounds else ''}. {PAUSE[lang]}")
        play_ig = (f"Când Blup întreabă {ql}, lasă-l să ghicească primul, apoi "
                   f"{'faceți sunetul' if sounds else 'spuneți numele'} împreună.")
        who = f"Azi vin pe rând: {joined(lang, names)}."
    series = " ".join(x for x in (PARADE_SERIES[lang].format(ep=ep), next_line) if x)
    tags = PARADE_TAGS[cat][lang]
    return pack(title=title,
                yt=[f"{h1} {h2}".strip(), play, who, WHY[lang], series],
                ig=[f"{h1} {emo}", f"{h2} {play_ig}".strip(), PARADE_FAV[lang], series],
                tags_ig=tags, tags_yt=tags[:3], yt_tags=PARADE_YT_TAGS[cat][lang] + BRAND_TAGS[lang],
                credit=credit(lang, track))


# ---------------------------------------------------------------- „Cine se ascunde?” (primele cuvinte)

WORDS_TAGS = {"en": ["#firstwords", "#animalsounds", "#toddlerlearning", "#kidslearning", "#blup"],
              "ro": ["#primelecuvinte", "#suneteleanimalelor", "#deseneanimate", "#gradinita", "#blup"]}
WORDS_YT_TAGS = {"en": ["guess the animal by sound", "animal sounds for toddlers", "first words for toddlers", "who's hiding",
                        "learn to talk"],
                 "ro": ["sunetele animalelor", "ghiceste animalul dupa sunet", "primele cuvinte", "cine se ascunde",
                        "invatam sa vorbim"]}
# replicile lui Blup din clip (remotion/public/kids/v/*/words.json), citate exact
WORDS_SAY = {"en": ("Say it with me!", "Your turn!"), "ro": ("Spune cu mine!", "Acum tu!")}


def words(lang: str, rows: list[tuple[str, str, str | None]], ep: int, track: str) -> dict:
    """„Cine se ascunde?”: animalul își face sunetul din tufiș, copilul ghicește, animalul iese, copilul spune cuvântul
    cu Blup („Spune cu mine!” / „Acum tu!”), cu pauze scurte pentru răspuns."""
    snd, n = first_sound(rows), num(lang, len(rows))
    say, turn = (quote(lang, x) for x in WORDS_SAY[lang])
    if lang == "en":
        title = fit(f"Who's Hiding? {rows[0][0]} Guess the Animal by Sound | First Words with Blup · Ep. {ep} #shorts",
                    f"Who's Hiding? {rows[0][0]} Guess the Animal by Sound | Blup · Ep. {ep} #shorts")
        hooks = [("Can your little one recognize animals by their sound?",
                  f"{n.capitalize()} animals hide behind a bush, and your little one guesses who's making each sound.", rows[0][0])]
        if snd:
            hooks.insert(0, (f"Does your little one know who says {quote(lang, snd[2])}?",
                             "An animal hides behind a bush and makes its sound, and your little one guesses who it is.", snd[0]))
        play = (f"{HOW[lang]} listen to the sound together and let your little one guess before the animal pops out. "
                f"When Blup says {say}, say the word together, and on {turn} it's their turn. {PAUSE[lang]}")
        play_ig = f"Listen together and let them guess before the animal pops out. On {say}, say the word together."
        who = f"Hiding today: {joined(lang, [low(x) for _, x, _ in rows])}."
        ask = "Which word did your little one say best?"
        series = f"“Who's Hiding?”, episode {ep}."
    else:
        title = fit(f"Cine se ascunde? {rows[0][0]} Ghicește animalul după sunet | Primele cuvinte cu Blup · Ep. {ep} #shorts",
                    f"Cine se ascunde? {rows[0][0]} Ghicește animalul după sunet | Blup · Ep. {ep} #shorts")
        hooks = [("Cel mic recunoaște animalele după sunet?",
                  f"{n.capitalize()} animale se ascund după tufiș, iar el ghicește cine face fiecare sunet.", rows[0][0])]
        if snd:
            hooks.insert(0, (f"Cel mic știe cine face {quote(lang, snd[2])}?",
                             "Un animal se ascunde după tufiș și își face sunetul, iar el ghicește cine e.", snd[0]))
        play = (f"{HOW[lang]} ascultați împreună sunetul și lasă-l să ghicească înainte să iasă animalul. Când Blup zice "
                f"{say}, spuneți cuvântul amândoi, iar la {turn} e rândul lui. {PAUSE[lang]}")
        play_ig = f"Ascultați sunetul împreună și lasă-l să ghicească înainte să iasă animalul. La {say}, spuneți cuvântul amândoi."
        who = f"Azi se ascund: {joined(lang, [the(lang, x) for _, x, _ in rows])}."
        ask = "Ce cuvânt a spus cel mai clar?"
        series = f"„Cine se ascunde?”, episodul {ep}."
    h1, h2, emo = hooks[ep % len(hooks)]
    tags = WORDS_TAGS[lang]
    return pack(title=title, yt=[f"{h1} {h2}", play, who, WHY[lang], series],
                ig=[f"{h1} {emo}", play_ig, ask, series], tags_ig=tags, tags_yt=tags[:3],
                yt_tags=WORDS_YT_TAGS[lang] + BRAND_TAGS[lang], credit=credit(lang, track))


# ---------------------------------------------------------------- „Găsește umbra” (jocul umbrelor)

# variantele de titlu și de primă frază le alege învățarea (kids_learn: DIMS["title"], DIMS["caption"]); cheile rămân
# aceleași, textele vorbesc cu părintele, fără emoji și fără „👇” / „scrie-ne”
MATCH_TITLE = {
    "en": {"t0": ("Find the Right Shadow!", "& more", "Shadow Matching Game for Kids"),
           "t1": ("Can You Match the Shadow?", "", "Shadow Puzzle for Toddlers"),
           "t2": ("Whose Shadow Is It?", "& more", "Shadow Game with Blup"),
           # 21 dec.: cârligul „ghicește cine e” (jocurile de ghicit cu animale; parada cu prieteni câștigă la învățare)
           "t3": ("Guess Who by the Shadow!", "& more", "Shadow Guessing Game for Kids")},
    "ro": {"t0": ("Alege umbra potrivită!", "și altele", "Jocul umbrelor pentru copii"),
           "t1": ("Găsești umbra corectă?", "", "Joc de atenție pentru copii mici"),
           "t2": ("A cui e umbra?", "și altele", "Jocul umbrelor cu Blup"),
           "t3": ("Ghicești cine e după umbră?", "și alții", "Ghicitoare cu umbre pentru copii")},
}
MATCH_CAPTION = {
    "en": {"c0": "How many shadows can your little one find before Blup does?",
           "c1": "Blup keeps picking the wrong shadow. Can your little one help?",
           "c2": "A short attention game to play together with your little one.",
           "c3": "Which object did your little one like best?"},
    "ro": {"c0": "Câte umbre găsește cel mic înaintea lui Blup?",
           "c1": "Blup tot alege umbra greșită. Cel mic îl poate ajuta?",
           "c2": "Un joc scurt de atenție, de jucat împreună cu cel mic.",
           "c3": "Ce obiect i-a plăcut cel mai mult celui mic?"},
}
MATCH_TAGS = {"en": ["#shadowmatching", "#kidslearning", "#preschool", "#toddlerlearning", "#blup"],
              "ro": ["#invatamprinjoaca", "#jocuripentrucopii", "#deseneanimate", "#gradinita", "#blup"]}
MATCH_YT_TAGS = {"en": ["shadow matching", "find the shadow", "shadow game for kids", "guess the shadow", "kids games"],
                 "ro": ["joc cu umbre", "gaseste umbra", "ghiceste umbra", "jocuri pentru copii", "jocuri educative"]}


def match(lang: str, rows: list[tuple[str, str, str | None]], names_title: list[str], ep: int | None, title_key: str,
          caption_key: str, track: str) -> dict:
    """„Găsește umbra”: pentru fiecare obiect, câteva umbre; copilul o alege pe cea potrivită, apoi Blup încearcă."""
    emo = rows[0][0]
    head, more, tail = MATCH_TITLE[lang].get(title_key, MATCH_TITLE[lang]["t0"])
    end = f" · Ep. {ep} #shorts" if ep else " #shorts"
    cands = []
    for k in (3, 2, 1):
        ns = ", ".join(names_title[:k]) + (f" {more}" if more else "")
        cands.append(f"{head} {emo} {ns} | {tail}{end}")
    cands.append(f"{head} {emo} {tail}{end}")
    title = fit(*cands)
    key = caption_key if caption_key in MATCH_CAPTION[lang] else "c0"
    cap = MATCH_CAPTION[lang][key]
    names = joined(lang, [low(n) for _, n, _ in rows])
    if lang == "en":
        what = "Each object has a few shadows, and only one is really its own."
        play = (f"{HOW[lang]} let your little one point to the right shadow before Blup picks, then say the object's "
                f"name together. {PAUSE[lang]}")
        play_ig = "Let them point to the right shadow before Blup picks, then say the name together."
        who = f"In today's episode: {names}."
        series = f"“Find the Shadow with Blup”{f', episode {ep}' if ep else ''}."
    else:
        what = "Fiecare obiect are câteva umbre și doar una e a lui."
        play = (f"{HOW[lang]} lasă-l pe cel mic să arate cu degetul umbra potrivită înainte să aleagă Blup, apoi spuneți "
                f"împreună cum se numește obiectul. {PAUSE[lang]}")
        play_ig = "Lasă-l să arate umbra potrivită înainte să aleagă Blup, apoi spuneți împreună cum se numește."
        who = f"În episodul de azi: {names}."
        series = f"„Găsește umbra cu Blup”{f', episodul {ep}' if ep else ''}."
    # prima frază nu e o întrebare (c2): întrebarea despre preferatul celui mic vine la final pe Instagram/Facebook
    closing = MATCH_CAPTION[lang]["c3"] if key == "c2" else ""
    tags = MATCH_TAGS[lang]
    return pack(title=title, yt=[f"{cap} {what}", play, who, WHY[lang], series],
                ig=[f"{cap} {emo}", f"{what} {play_ig}", closing, series],
                tags_ig=tags, tags_yt=tags[:3], yt_tags=MATCH_YT_TAGS[lang] + BRAND_TAGS[lang], credit=credit(lang, track))
