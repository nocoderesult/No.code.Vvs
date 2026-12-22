"""Clipurile lui Blup făcute în Blender (blender/, studio/kids_film_make.py): se randează o singură dată, în paralel, pe
GitHub (.github/workflows/blup-film.yml), iar clipul gata, cu sunet, stă în filme/. Postarea lui trece prin aceeași
automatizare și aceleași reguli ca orice episod (formatul „film”): fiecare film iese o singură dată pe fiecare cont. Un film
nou, nepostat, vine înaintea formatelor obișnuite.

  python -m studio.kids_film verifica     # fișierele există, au amprenta, durata și mărimea așteptate"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from . import kids_match, kids_texts

STATE = kids_match.STATE
SERIES = "film"
FILES = Path(__file__).resolve().parent.parent / "filme"

# Felul primului rând din textul de Instagram și Facebook („carlig”), pe limbă; bilanțul arată care aduce mai multe aprecieri:
# - „cand”: un moment pe care părintele îl știe de acasă („Când îi spui…”);
# - „continuare”: duce gluma mai departe într-o propoziție scurtă („A rezistat până la «doi»”);
# - „intrebare”: o întrebare la care răspunde clipul. Rezultatele studiului: docs/KNOWHOW.md, jurnalul din 22 dec.
CARLIGE = ("cand", "continuare", "intrebare")

# „sondaj” (pe limbă): răspunsurile sondajului de sub Reel, 2–4, de cel mult 25 de caractere. Pe Instagram, întrebarea e chiar
# textul postării, deci stă în primul paragraf; e o singură întrebare în tot textul. Pe Facebook rămâne o întrebare deschisă.
SONDAJ_MAX = 25

# fiecare film: fișierul pe limbă (cu amprenta lui, ca să postăm exact clipul verificat), ce se vede în el și textele
FILMS: dict[str, dict] = {
    "toboganul-culorilor": {
        "sha256": {"ro": "ce80e35172ee9303905233d3bded318cf86a265a7a93b88ca6f5586645c90dbc",
                   "en": "bb19e6bbfd2e3bdfb942e72b25dff89afde803aed5e96da98d06686951aa1b1f"},
        "carlig": {"ro": "continuare", "en": "continuare"},
        "objects": ["roșu", "galben", "albastru", "curcubeu"],
        "secunde": 19.5,
        "cover_ms": 16640,  # coperta din grila Instagram: Blup curcubeu, cu cuvântul întreg deasupra
        "texte": {
            "ro": dict(
                title="Toboganul culorilor 🌈 Învățăm culorile cu Blup: roșu, galben, albastru #shorts",
                yt=["Un, doi, trei și Blup alunecă drept în piscina cu bile! De fiecare dată iese în altă culoare.",
                    "Cum vă jucați: numărați împreună cu Blup, iar cât stă ascuns în bile, întreabă-l pe cel mic ce culoare crede "
                    "că urmează. Apoi spuneți-o tare: roșu, galben, albastru. La final vine curcubeul, cu toate culorile.",
                    kids_texts.WHY["ro"]],
                ig=["Un, doi, trei… și Blup iese din bile în altă culoare! 🌈",
                    "Cum vă jucați: cât stă ascuns, cel mic ghicește culoarea, apoi o spuneți tare împreună: roșu, galben, albastru.",
                    "Care e culoarea preferată a celui mic acum?"],
                tags_ig=["#culori", "#invatamculorile", "#deseneanimate", "#gradinita", "#blup"],
                tags_yt=["#culori", "#invatamculorile", "#deseneanimate"],
                yt_tags=["învățăm culorile", "invatam culorile", "culori pentru copii", "culorile pentru copii", "desene animate pentru copii",
                         "tobogan", "piscina cu bile", "învățăm să numărăm", "Blup"]),
            "en": dict(
                title="Color Slide 🌈 Learn Colors with Blup: Red, Yellow, Blue #shorts",
                yt=["One, two, three, and Blup slides right into the ball pit! Every time, out pops a brand new color.",
                    "How to play: count along with Blup. While Blup is hiding in the balls, ask your little one which color is coming "
                    "next, then say it out loud: red, yellow, blue. At the end there's a rainbow with all the colors.",
                    kids_texts.WHY["en"]],
                ig=["One, two, three… and Blup pops out in a new color! 🌈",
                    "How to play: while Blup is hiding, your little one guesses the color, then you say it out loud together: red, "
                    "yellow, blue.",
                    "What's your little one's favorite color right now?"],
                tags_ig=["#learncolors", "#colorsforkids", "#toddlerlearning", "#kidslearning", "#blup"],
                tags_yt=["#learncolors", "#colorsforkids", "#toddlerlearning"],
                yt_tags=["learn colors", "colors for kids", "learn colors for toddlers", "color slide", "ball pit", "learn to count",
                         "toddler learning", "preschool", "Blup"]),
        },
    },
    "ce-culoare-iese": {
        "sha256": {"ro": "8fa01b780b190d68221ce9f7d8d0e1029fa97f95ba1642404bd7d76ad73a3a50",
                   "en": "4cbc2932097f65a833d7fa4f515ac71264629b38d2df5161b229075af15f6405"},
        "carlig": {"ro": "intrebare", "en": "intrebare"},
        "objects": ["roșu", "galben", "albastru", "portocaliu", "verde", "mov"],
        "secunde": 20.0,
        "cover_ms": 5185,  # coperta: vârtejul din burtă și „roșu + galben = ?”
        "texte": {
            "ro": dict(
                title="Ce culoare iese? 🎨 Roșu + galben = ? Amestecăm culorile cu Blup #shorts",
                yt=["Blup înghite o bilă roșie, apoi una galbenă… și culorile se învârt în burta lui ca o acadea! Ce culoare iese?",
                    "Cum vă jucați: la semnul întrebării, întreabă-l pe cel mic ce culoare crede că iese. Roșu cu galben face portocaliu, "
                    "galben cu albastru face verde, iar albastru cu roșu face mov. Apoi încercați și acasă, cu acuarele.",
                    kids_texts.WHY["ro"]],
                ig=["Roșu + galben = ? Blup le amestecă direct în burtă! 🎨",
                    "Cum vă jucați: la semnul întrebării, cel mic spune ce culoare crede că iese. Apoi încercați și acasă, cu acuarele.",
                    "Care amestec l-a mirat cel mai tare pe cel mic?"],
                tags_ig=["#culori", "#invatamculorile", "#deseneanimate", "#gradinita", "#blup"],
                tags_yt=["#culori", "#invatamculorile", "#deseneanimate"],
                yt_tags=["amestecul culorilor", "ce culoare iese", "învățăm culorile", "invatam culorile", "culori pentru copii",
                         "roșu și galben", "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="What Color Does It Make? 🎨 Red + Yellow = ? Mixing Colors with Blup #shorts",
                yt=["Blup gulps down a red ball, then a yellow one… and the colors swirl around like a lollipop! What color does it make?",
                    "How to play: when you see the question mark, ask your little one to guess. Red and yellow make orange, yellow and "
                    "blue make green, and blue and red make purple. Then try it together at home with paint.",
                    kids_texts.WHY["en"]],
                ig=["Red + yellow = ? Blup mixes them right in the belly! 🎨",
                    "How to play: at the question mark, your little one guesses the color. Then try it together at home with paint.",
                    "Which mix surprised your little one the most?"],
                tags_ig=["#learncolors", "#colormixing", "#toddlerlearning", "#kidslearning", "#blup"],
                tags_yt=["#learncolors", "#colormixing", "#toddlerlearning"],
                yt_tags=["mixing colors", "color mixing for kids", "what color does it make", "learn colors", "learn colors for toddlers",
                         "red and yellow make orange", "toddler learning", "preschool", "Blup"]),
        },
    },
    "impodobim-bradul": {
        "sha256": {"ro": "d241893ca5abaf33c49037a8b4171ffce42fe62065bb4cddc60f7772adccb7aa", "en": "86c1837a7f948d1bddd06d2fb3f737e705a71cd3743b8978157032e7f709237c"},
        "carlig": {"ro": "continuare", "en": "cand"},
        "sondaj": {"en": ("The little one", "Mom", "Dad", "Nobody can reach it")},
        "objects": ["brad", "globuri", "stea", "beculețe"],
        "secunde": 18.5,
        "pana": "2026-12-25",  # după Crăciun nu se mai postează
        "cover_ms": 17500,  # coperta: Blup împodobit, cu luminițele aprinse și steaua pe cap
        "texte": {
            "ro": dict(
                title="Când îl lași pe cel mic să împodobească bradul 🎄 Desene animate de Crăciun cu Blup #shorts",
                yt=["Blup pune toate globurile pe aceeași creangă, așază steaua în vârf și anunță: „Gata!”. Creanga are altă părere.",
                    "Un joc pentru când împodobiți: cel mic alege globul, îi spune culoarea și îi caută o creangă liberă. "
                    "La sfârșit le numărați împreună.",
                    kids_texts.WHY["ro"]],
                ig=["Toate globurile pe aceeași creangă. Ce poate merge prost? 🎄",
                    "Un joc pentru când împodobiți: cel mic alege globul, îi spune culoarea și îi caută o creangă liberă.",
                    "La voi în casă cine pune steaua în vârf?"],
                tags_ig=["#craciun", "#braduldecraciun", "#deseneanimate", "#viatadeparinte", "#blup"],
                tags_yt=["#craciun", "#deseneanimate", "#bradul"],
                yt_tags=["desene animate de crăciun", "desene animate de craciun", "împodobim bradul", "impodobim bradul", "bradul de crăciun",
                         "desene animate pentru copii", "crăciun pentru copii", "Blup"]),
            "en": dict(
                title="When You Let the Little One Decorate the Christmas Tree 🎄 Funny Cartoon with Blup #shorts",
                yt=["Blup hangs every single ornament on the same branch, puts the star on top and announces: “All done!” The branch has "
                    "other plans.",
                    "A little game for tree time: your little one picks an ornament, names its color and finds it an empty branch. "
                    "When you're finished, count them together.",
                    kids_texts.WHY["en"]],
                ig=["When your little one says “All done!” 🎄\nWho puts the star on top at your house?",
                    "Every ornament on one branch: keep an eye on that branch.",
                    "A little game for tree time: they pick an ornament, name its color and find it an empty branch."],
                tags_ig=["#christmastree", "#christmaswithkids", "#toddlerlife", "#animation", "#blup"],
                tags_yt=["#christmas", "#christmastree", "#kidsanimation"],
                yt_tags=["christmas cartoon for kids", "decorating the christmas tree", "funny christmas cartoon", "christmas for toddlers",
                         "christmas tree", "kids animation", "Blup"]),
        },
    },
    "cadourile-abia-maine": {
        "sha256": {"ro": "99260e810d257f842b202601a329967db7a4c4b80f6291bab51adecc8d8d9733", "en": "fd99746dd2317620cf0777cda060f70068d4edb8c16b36c8fd83ef187c3ddfe7"},
        "carlig": {"ro": "cand", "en": "continuare"},
        "sondaj": {"ro": ("În Ajun, seara", "Dimineața, pe 25", "Le-am deschis deja"), "en": ("Christmas Eve", "Christmas morning", "We already did")},
        "objects": ["cadou", "brad", "fundă", "confetti"],
        "secunde": 19.0,
        "pana": "2026-12-25",
        "cover_ms": 15875,  # coperta: doi ochi care se uită din cutie, pe sub capac
        "texte": {
            "ro": dict(
                title="Când îi spui că deschide cadourile abia mâine 🎁 Desene animate de Crăciun cu Blup #shorts",
                yt=["Mai e o singură noapte până la cadouri. Blup fluieră și se uită în altă parte… dar mâna lui are alte planuri.",
                    "Un joc pentru seara de Ajun: alegeți un cadou și ghiciți împreună ce e înăuntru. E mare sau mic? Ușor sau greu? "
                    "Face zgomot când îl miști? Răspunsul îl aflați mâine.",
                    kids_texts.WHY["ro"]],
                ig=["Când îi spui „cadourile se deschid abia mâine”. 🎁\nLa voi când se deschid cadourile?",
                    "Blup are răbdare. Mâna lui, nu.",
                    "Un joc pentru seara de Ajun: ghiciți împreună ce e înăuntru, după cât e de greu și ce zgomot face când îl miști."],
                tags_ig=["#craciun", "#cadouri", "#deseneanimate", "#viatadeparinte", "#blup"],
                tags_yt=["#craciun", "#deseneanimate", "#cadouri"],
                yt_tags=["desene animate de crăciun", "desene animate de craciun", "cadouri de crăciun", "cadouri de craciun", "seara de ajun",
                         "desene animate pentru copii", "crăciun pentru copii", "Blup"]),
            "en": dict(
                title="When You Say Presents Have to Wait Until Morning 🎁 Funny Christmas Cartoon with Blup #shorts",
                yt=["One more night until presents. Blup whistles and looks the other way… but one hand has other plans.",
                    "A little game for Christmas Eve: pick a present and guess together what's inside. Is it big or small? Light or heavy? "
                    "Does it make a sound when you move it? You'll find out in the morning.",
                    kids_texts.WHY["en"]],
                ig=["Blup can wait until morning. That hand can't. 🎁\nWhen do you open presents at your house?",
                    "A little game for Christmas Eve: guess together what's inside, by how heavy it is and the sound it makes when you move it."],
                tags_ig=["#christmaseve", "#christmaswithkids", "#toddlerlife", "#animation", "#blup"],
                tags_yt=["#christmas", "#christmaseve", "#kidsanimation"],
                yt_tags=["christmas cartoon for kids", "christmas presents", "funny christmas cartoon", "christmas for toddlers",
                         "christmas eve", "kids animation", "Blup"]),
        },
    },
    "cea-mai-tare-jucarie": {
        "sha256": {"ro": "0ccbcaef6de5f93a3d0a01ef343643d7b715b9e795121455258b0ce3f707591c", "en": "0f5dac3248a656819410700372138d81ce7b32c6118a279e5412d94066410ef6"},
        "carlig": {"ro": "continuare", "en": "cand"},
        "sondaj": {"ro": ("Cu robotul", "Cu cutia", "Cu hârtia de ambalaj"), "en": ("The robot", "The box", "The wrapping paper")},
        "objects": ["robot", "cutie", "brad", "confetti"],
        "secunde": 19.0,
        "de_la": "2026-12-25",  # abia în dimineața de Crăciun, când se deschid cadourile
        "pana": "2026-12-28",
        "cover_ms": 7950,  # coperta: Blup îmbrățișează cutia, robotul se uită la noi
        "texte": {
            "ro": dict(
                title="Când îi iei cea mai tare jucărie 📦 Desene animate de Crăciun cu Blup #shorts",
                yt=["Un robot care face cu mâna, are antenă și se aprinde tot! Blup spune „Uau!”… și se îndrăgostește de cutie.",
                    "Un joc pentru dimineața de Crăciun: păstrează cutia cea mai mare și întreabă-l pe cel mic ce poate fi. O mașină? O casă? "
                    "O barcă? Apoi faceți împreună sunetul: vrum, vrum!",
                    kids_texts.WHY["ro"]],
                ig=["Un robot cu luminițe și antenă. 🎁\nCu ce crezi că s-a jucat Blup toată dimineața?",
                    "Un joc pentru azi: întreabă-l pe cel mic ce poate fi cutia cea mare, o mașină, o casă sau o barcă."],
                tags_ig=["#craciun", "#cadouri", "#deseneanimate", "#viatadeparinte", "#blup"],
                tags_yt=["#craciun", "#deseneanimate", "#cadouri"],
                yt_tags=["desene animate de crăciun", "desene animate de craciun", "cadouri de crăciun", "jucării de crăciun", "robot pentru copii",
                         "desene animate pentru copii", "crăciun pentru copii", "Blup"]),
            "en": dict(
                title="When You Buy Them the Coolest Toy Ever 📦 Funny Christmas Cartoon with Blup #shorts",
                yt=["A robot that waves, lights up and even has an antenna! Blup says “Wow!”… and falls in love with the box.",
                    "A little game for Christmas morning: keep the biggest box and ask your little one what it could be. A car? A house? "
                    "A boat? Then make the sound together: vroom, vroom!",
                    kids_texts.WHY["en"]],
                ig=["When you spend weeks finding the perfect toy. 🎁\nWhat do you think Blup played with all morning?",
                    "A little game for today: ask your little one what the biggest box could be, a car, a house or a boat."],
                tags_ig=["#christmasmorning", "#christmaswithkids", "#toddlerlife", "#animation", "#blup"],
                tags_yt=["#christmas", "#christmasmorning", "#kidsanimation"],
                yt_tags=["christmas cartoon for kids", "christmas presents", "funny christmas cartoon", "christmas for toddlers",
                         "robot for kids", "kids animation", "Blup"]),
        },
    },
    "treaz-pana-la-miezul-noptii": {
        "sha256": {"ro": "75afae5121b1eeb45ce908d377f4dab6b826cf7facbe9112114f215e6ba8b2b7", "en": "91d6d6a95f4710a04f04630bd738db3c22737312da7d38c1a82a9afe6f966e00"},
        "carlig": {"ro": "cand", "en": "continuare"},
        "sondaj": {"ro": ("Cel mic", "Mama", "Tata", "Toți, la zece"), "en": ("The little one", "Mom", "Dad", "Everyone, by ten")},
        "objects": ["ceas", "coif", "suflătoare", "artificii", "baloane"],
        "secunde": 19.0,
        "de_la": "2026-12-29",
        "pana": "2027-01-01",
        "cover_ms": 6625,  # coperta: Blup își ține pleoapele cu degetele
        "texte": {
            "ro": dict(
                title="Când îl lași treaz până la miezul nopții 🎆 Desene animate de Revelion cu Blup #shorts",
                yt=["Ora nouă: „Nu mi-e somn!”. La unsprezece și jumătate, Blup își ține pleoapele cu degetele. „Trei! Doi…” și… unu?",
                    "Un truc pentru seara de Revelion: faceți numărătoarea inversă la ora opt. Numărați împreună de la zece la zero și "
                    "faceți zgomot cât încape, apoi toată lumea ajunge la timp în pat.",
                    kids_texts.WHY["ro"]],
                ig=["Când zice „nu mi-e somn!” la ora nouă. 🎆\nCine adoarme primul la voi de Revelion?",
                    "La miezul nopții, Blup a numărat: „Trei! Doi…”",
                    "Un truc pentru seara de Revelion: faceți numărătoarea inversă la ora opt. Cel mic are petrecerea lui, iar voi, un miez de noapte liniștit."],
                tags_ig=["#revelion", "#anulnou", "#deseneanimate", "#viatadeparinte", "#blup"],
                tags_yt=["#revelion", "#deseneanimate", "#anulnou"],
                yt_tags=["desene animate de revelion", "revelion cu copii", "anul nou pentru copii", "numărătoarea inversă", "la mulți ani 2027",
                         "artificii pentru copii", "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="When You Let Them Stay Up Until Midnight 🎆 Funny New Year's Cartoon with Blup #shorts",
                yt=["Nine o'clock: “I'm not sleepy!” By half past eleven, Blup is holding both eyelids open. “Three! Two…” and… one?",
                    "A little trick for New Year's Eve: do the countdown at eight. Count down from ten together, make all the noise you want, "
                    "and everyone still gets to bed on time.",
                    kids_texts.WHY["en"]],
                ig=["“I'm not sleepy!” Blup made it all the way to “two”. 🎆\nWho falls asleep first at your house on New Year's Eve?",
                    "A little trick for New Year's Eve: do the countdown at eight. Your little one gets the party, and you get a quiet midnight."],
                tags_ig=["#newyearseve", "#newyearwithkids", "#toddlerlife", "#animation", "#blup"],
                tags_yt=["#newyear", "#newyearseve", "#kidsanimation"],
                yt_tags=["new year cartoon for kids", "new years eve for kids", "countdown for kids", "funny new year cartoon", "new year 2027",
                         "fireworks for kids", "kids animation", "Blup"]),
        },
    },
    "si-a-pierdut-culoarea": {
        "sha256": {"ro": "b7b1bf00fa486899ea006dd93d08e906f9175804c2c8488c3bf273b3e3931b1d",
                   "en": "8cc11d202df6eec26de36591f87c292636d8adc778a5c1a231a4bf77250ecb1c"},
        "carlig": {"ro": "intrebare", "en": "cand"},
        "sondaj": {"ro": ("Albastru", "Galben", "Roșu"), "en": ("Blue", "Yellow", "Red")},
        "objects": ["alb", "albastru", "galben", "roșu", "roz", "margaretă", "curcubeu"],
        "secunde": 20.0,
        "cover_ms": 3750,  # coperta: Blup alb, cele trei bile și întrebarea
        "texte": {
            "ro": dict(
                title="Hap-ciu! 🌼 Lui Blup i-a zburat culoarea! Ce culoare îl face din nou roz? #shorts",
                yt=["Un strănut… și culoarea lui Blup a zburat! E alb din cap până-n picioare. Albastru? Nu! Galben? Nu, nu, nu! Roșu? "
                    "Alb cu roșu fac… ROZ!",
                    "Cum vă jucați: la semnul întrebării, întreabă-l pe cel mic ce culoare crede că iese. Apoi faceți roz și acasă: iaurt alb "
                    "și câteva fructe de zmeură strivite.",
                    kids_texts.WHY["ro"]],
                ig=["Ce culoare îl face pe Blup din nou roz? 🌼\nA strănutat așa de tare, că i-a zburat culoarea!",
                    "Cum vă jucați: la semnul întrebării, cel mic ghicește culoarea. Apoi faceți roz și acasă, din iaurt alb și câteva fructe de zmeură strivite."],
                tags_ig=["#culori", "#invatamculorile", "#deseneanimate", "#gradinita", "#blup"],
                tags_yt=["#culori", "#invatamculorile", "#deseneanimate"],
                yt_tags=["ce culoare iese", "alb și roșu fac roz", "amestecul culorilor", "învățăm culorile", "invatam culorile",
                         "culori pentru copii", "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="Achoo! 🌼 Blup Sneezed His Color Away! Which Color Turns Him Pink Again? #shorts",
                yt=["One big sneeze… and Blup's color flew away! He's white from head to toe. Blue? Nope! Yellow? No, no, no! Red? White and "
                    "red make… PINK!",
                    "How to play: when you see the question mark, ask your little one to guess the color. Then make pink at home: plain "
                    "yogurt and a few mashed raspberries.",
                    kids_texts.WHY["en"]],
                ig=["When you sneeze so hard that your color flies away. 🌼\nWhich color turns Blup pink again?",
                    "How to play: at the question mark, your little one guesses the color. Then make pink at home with plain yogurt and a few mashed raspberries."],
                tags_ig=["#learncolors", "#colormixing", "#toddlerlearning", "#kidsanimation", "#blup"],
                tags_yt=["#learncolors", "#colormixing", "#toddlerlearning"],
                yt_tags=["white and red make pink", "what color makes pink", "mixing colors", "color mixing for kids", "learn colors",
                         "learn colors for toddlers", "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
    "care-e-contrariul": {
        "sha256": {"ro": "f67786ea428461f58a10d155cd40f52acba73e7b7e982efbe2e7ca6eec8c4dbe", "en": "e0d26744b9611e235be15e867dc5c33491bc803ccad1da727b7603cf0c657f23"},
        "carlig": {"ro": "cand", "en": "intrebare"},
        "sondaj": {"ro": ("NU!", "MAI!", "AL MEU!", "DE CE?"), "en": ("NO!", "MORE!", "MINE!", "WHY?")},
        "objects": ["mare", "mic", "cald", "rece", "sus", "jos", "da", "nu"],
        "secunde": 22.0,
        "cover_ms": 830,  # coperta: Blup cât palmierii, cu întrebarea și „MARE ↔ ?”
        "texte": {
            "ro": dict(
                title="Care e contrariul? 🎈 Ultimul e cuvântul preferat al oricărui copil! #shorts",
                yt=["Mare cât palmierii… apoi așa de mic, că încape pe castelul de nisip! Blup joacă toate contrariile: mare și mic, cald și "
                    "rece, sus și jos. Iar la „da”, răspunsul vine singur.",
                    "Cum vă jucați: la semnul întrebării, cel mic spune contrariul înaintea lui Blup. Apoi jucați-le și voi, cu tot corpul: "
                    "tu te faci mare, el se face mic; tu te ridici pe vârfuri, el se lasă pe vine.",
                    kids_texts.WHY["ro"]],
                ig=["Când îl întrebi care e contrariul lui „da”. 🎈\nCare e cuvântul preferat al celui mic?",
                    "Cum vă jucați: la semnul întrebării, cel mic spune contrariul înaintea lui Blup. Apoi jucați-le și voi, cu tot corpul: tu te faci mare, el se face mic."],
                tags_ig=["#contrarii", "#jocuripentrucopii", "#deseneanimate", "#gradinita", "#blup"],
                tags_yt=["#contrarii", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["contrarii pentru copii", "care e contrariul", "învățăm contrariile", "cuvinte cu sens opus", "mare și mic",
                         "cald și rece", "sus și jos", "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="What's the Opposite? 🎈 The Last One Is Every Toddler's Favorite Word! #shorts",
                yt=["As big as the palm trees… then small enough to stand on a sandcastle! Blup acts out all the opposites: big and small, "
                    "hot and cold, up and down. And after “yes”, the answer comes all by itself.",
                    "How to play: at the question mark, your little one says the opposite before Blup does. Then act them out with your "
                    "whole body: you get big, they get small; you go up on your toes, they crouch down low.",
                    kids_texts.WHY["en"]],
                ig=["What's your little one's favorite word these days? 🎈\nBlup saves his for the very end.",
                    "How to play: at the question mark, your little one says the opposite before Blup does. Then act them out with your whole body: you get big, they get small."],
                tags_ig=["#opposites", "#toddlerlearning", "#toddlerlife", "#kidsanimation", "#blup"],
                tags_yt=["#opposites", "#toddlerlearning", "#kidsanimation"],
                yt_tags=["opposites for kids", "what's the opposite", "learn opposites", "big and small", "hot and cold", "up and down",
                         "opposites for toddlers", "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
    "apara-l-10-secunde": {
        "sha256": {"ro": "892069a2e3e02fd063d51b105906f9606640946be9a9d4c544b5b39fea35cdc3", "en": "c3b757894f038950cb71049976b2faa1b500f67872a76a50deef5b436199784a"},
        "carlig": {"ro": "intrebare", "en": "cand"},
        "sondaj": {"ro": ("Nimic", "Fuge norul", "Cad toate bilele"), "en": ("Nothing", "The cloud floats away", "All the balls fall")},
        "objects": ["roșu", "galben", "albastru", "nor", "bile", "numere"],
        "secunde": 20.0,
        "cover_ms": 330,  # coperta: Blup speriat, norul cu bile și conturul degetului
        "texte": {
            "ro": dict(
                title="Apără-l pe Blup 10 secunde! ☔ Ce se întâmplă când ridici degetul? #shorts",
                yt=["Un nor îl plouă pe Blup cu bile colorate: roșu, galben, albastru, apoi toate deodată! Degetul tău e umbrela lui. "
                    "Ține-l deasupra lui până la zero… și vezi ce se întâmplă când îl ridici.",
                    "Cum vă jucați: cel mic ține degetul deasupra ecranului, fără să-l atingă, și spune culoarea înaintea lui Blup. "
                    "Apoi numărați împreună, de la 10 la 1.",
                    kids_texts.WHY["ro"]],
                ig=["Ce se întâmplă când ridici degetul? ☔\nȚine-l până la zero și vezi.",
                    "Cum vă jucați: cel mic ține degetul deasupra ecranului, fără să-l atingă, și spune culoarea înaintea lui Blup. Apoi numărați împreună, de la 10 la 1."],
                tags_ig=["#culori", "#jocuripentrucopii", "#deseneanimate", "#gradinita", "#blup"],
                tags_yt=["#culori", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["joc cu degetul pe ecran", "apără-l pe Blup", "culorile pentru copii", "învățăm culorile", "numărăm de la 10 la 1",
                         "ploaie cu bile colorate", "jocuri pentru copii", "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="Protect Blup for 10 Seconds! ☔ What Happens When You Lift Your Finger? #shorts",
                yt=["A cloud is raining colorful balls on Blup: red, yellow, blue, then all of them at once! Your finger is his umbrella. "
                    "Hold it above him until zero… and see what happens when you lift it.",
                    "How to play: your little one holds a finger above the screen, without touching it, and says the color before Blup "
                    "does. Then count down together from 10 to 1.",
                    kids_texts.WHY["en"]],
                ig=["When your finger is the only umbrella he's got. ☔\nWhat happens when you lift it?",
                    "How to play: your little one holds a finger above the screen, without touching it, and says the color before Blup does. Then count down together from 10 to 1."],
                tags_ig=["#colors", "#toddlerlearning", "#toddlerlife", "#kidsanimation", "#blup"],
                tags_yt=["#colors", "#toddlerlearning", "#kidsanimation"],
                yt_tags=["put your finger here", "protect him for 10 seconds", "learn colors", "colors for toddlers", "count down from 10",
                         "raining balls", "interactive game for kids", "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
    "il-gasesti-pe-blup": {
        "sha256": {"ro": "a6f3f47f02f2f6a1ff524b4ba0133e2916dba9afbe62b321bee0e21c6c792cf9",
                   "en": "9b68af9f60f632141cf6a8f667a9f51d95e3c24ba008202bf20edf8326fb8f80"},
        "carlig": {"ro": "cand", "en": "intrebare"},
        "sondaj": {"ro": ("La căpșuni", "La portocale", "La pepeni", "La ultima"), "en": ("Strawberries", "Oranges", "Watermelons", "The last one")},
        "objects": ["căpșună", "portocală", "pepene", "bol", "fructe"],
        "secunde": 18.0,
        "cover_ms": 2667,  # coperta: lada cu căpșuni, una trage cu ochiul, și „Îl găsești pe Blup?”
        "texte": {
            "ro": dict(
                title="Îl găsești pe Blup? 🍓 S-a ascuns printre fructe! #shorts",
                yt=["Blup se joacă de-a v-ați ascunselea la piață: e căpșună printre căpșuni, portocală printre portocale și pepene printre "
                    "pepeni. De fiecare dată îl dă de gol chicotitul… iar ultima ascunzătoare îi păcălește și pe cei mari.",
                    "Cum vă jucați: puneți pauză după ce se ascunde. Cel mic îl arată cu degetul și spune fructul: căpșună, portocală, "
                    "pepene. Apoi dați mai departe și vedeți dacă a ghicit.",
                    kids_texts.WHY["ro"]],
                ig=["Când se joacă de-a v-ați ascunselea, dar nu se poate abține din chicotit. 🍓\nUnde l-ai găsit cel mai greu?",
                    "Cum vă jucați: puneți pauză după ce se ascunde. Cel mic îl arată cu degetul și spune fructul: căpșună, portocală, pepene. Apoi vedeți dacă a ghicit."],
                tags_ig=["#fructe", "#jocuripentrucopii", "#deseneanimate", "#gradinita", "#blup"],
                tags_yt=["#fructe", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["de-a v-ați ascunselea", "găsește-l pe Blup", "fructe pentru copii", "învățăm fructele", "joc de atenție pentru copii",
                         "jocuri pentru copii", "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="Can You Find Blup? 🍓 He's Hiding in the Fruit! #shorts",
                yt=["Blup is playing hide-and-seek at the market: a strawberry among strawberries, an orange among oranges, a watermelon among "
                    "watermelons. His giggle gives him away every time… and the last hiding spot fools the grown-ups too.",
                    "How to play: pause right after he hides. Your little one points at him and names the fruit: strawberry, orange, "
                    "watermelon. Then press play and see if the guess was right.",
                    kids_texts.WHY["en"]],
                ig=["Which hiding spot fooled you the longest? 🍓\nHe giggles in every single one.",
                    "How to play: pause right after he hides. Your little one points at him and names the fruit: strawberry, orange, watermelon. Then press play and see if the guess was right."],
                tags_ig=["#hideandseek", "#toddlerlearning", "#toddlerlife", "#kidsanimation", "#blup"],
                tags_yt=["#hideandseek", "#toddlerlearning", "#kidsanimation"],
                yt_tags=["hide and seek", "can you find him", "find the hidden character", "fruits for toddlers", "learn fruits",
                         "hidden object game for kids", "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
    "cati-sunt-in-pat": {
        "sha256": {"ro": "6f55459bfabcbebed12f073ad5590e2de5b7dd3596fee32bb852bf17d02d1cc1", "en": "cb6f621f0de21e3cf5bd33f5e145e14a79769bd2f08818476708eb33d89d1b93"},
        "carlig": {"ro": "cand", "en": "intrebare"},
        "sondaj": {"ro": ("10", "11", "Am pierdut șirul"), "en": ("10", "11", "I lost count")},
        "objects": ["numere", "numărat", "pat", "noapte"],
        "secunde": 16.0,
        "cover_ms": 10583,  # coperta: toți zece prinși în aer, cu ochii mari, și „Câți sunt în pat?”
        "texte": {
            "ro": dict(
                title="Câți sunt în pat? 🌙 Numără până la 10 cu Blup! #shorts",
                yt=["E ora de culcare, dar sub pilotă nu doarme nimeni! La fiecare săritură mai iese unul, iar Blup îi numără de la 1 la 10… "
                    "până se deschide ușa.",
                    "Cum vă jucați: numărați împreună, cu voce tare, la fiecare săritură. Apoi căutați-l pe al unsprezecelea: el chiar "
                    "doarme, dar nu în pat.",
                    kids_texts.WHY["ro"]],
                ig=["Când îi spui „noapte bună” și închizi ușa. 🌙\nCâți ai numărat?",
                    "Cum vă jucați: numărați împreună, cu voce tare, la fiecare săritură. Apoi căutați-l pe al unsprezecelea: el chiar doarme, dar nu în pat."],
                tags_ig=["#numere", "#jocuripentrucopii", "#deseneanimate", "#gradinita", "#blup"],
                tags_yt=["#numere", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["numărăm până la 10", "numerele pentru copii", "învățăm numerele", "ora de culcare", "noapte bună",
                         "jocuri pentru copii", "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="How Many in Bed? 🌙 Count to 10 with Blup! #shorts",
                yt=["It's bedtime, but nobody under this quilt is sleeping! One more pops out with every bounce, and Blup counts them from "
                    "1 to 10… until the door opens.",
                    "How to play: count out loud together on every bounce. Then look for number eleven: really asleep, just not in the bed.",
                    kids_texts.WHY["en"]],
                ig=["How many did you count? 🌙\nNumber eleven is really asleep. Just not in the bed.",
                    "How to play: count out loud together on every bounce, all the way to 10. Then look for the one who is really sleeping."],
                tags_ig=["#counting", "#toddlerlearning", "#toddlerlife", "#kidsanimation", "#blup"],
                tags_yt=["#counting", "#toddlerlearning", "#kidsanimation"],
                yt_tags=["count to 10", "counting for toddlers", "learn numbers", "numbers for kids", "bedtime cartoon",
                         "ten in the bed", "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
}


# Un film nou e în lucru: până la ora asta rulările programate nu mai scot formatele obișnuite, ca filmul să iasă primul
# (locul zilei și pauza dintre postări rămân libere pentru el). Dacă nu e gata până atunci, totul merge ca înainte.
ASTEAPTA_PANA = "2026-12-22T04:00:00+00:00"
FUS = {"ro": "Europe/Bucharest", "en": "America/New_York"}


def hold(posts: list[dict], now: dt.datetime | None = None) -> bool:
    """Așteptăm filmul nou? Nu mai așteptăm după ora fixată sau după ce un film e gata de postat."""
    now = now or dt.datetime.now(dt.timezone.utc)
    if not ASTEAPTA_PANA or now >= dt.datetime.fromisoformat(ASTEAPTA_PANA):
        return False
    return not any(ready(f, lg) for f in FILMS for lg in ("ro", "en"))


def texts(film: str, lang: str) -> dict:
    """Titlul și descrierile. Muzica e a noastră (studio/kids_film_sound.py), deci fără rând de credit."""
    return kids_texts.pack(**FILMS[film]["texte"][lang], credit="")


def ready(film: str, lang: str) -> bool:
    return bool(FILMS[film]["sha256"].get(lang))


def in_season(film: str, lang: str, now: dt.datetime | None = None) -> bool:
    """Un film de sărbătoare se postează doar din ziua lui („de_la”) și până la data lui („pana”), ambele incluse, după
    calendarul publicului (România, respectiv New York); celelalte, oricând."""
    now = now or dt.datetime.now(dt.timezone.utc)
    zi = now.astimezone(ZoneInfo(FUS[lang])).date().isoformat()
    return FILMS[film].get("de_la", "") <= zi <= FILMS[film].get("pana", "9999-12-31")


def pending(plan: dict[str, list[str]], posts: list[dict], now: dt.datetime | None = None) -> dict[str, tuple[str, list[str]]]:
    """Pentru fiecare limbă care postează acum: primul film încă nepostat (și încă de sezon) și canalele pe care lipsește.
    Întâi cele care lipsesc pe Instagram sau Facebook: unul rămas în urmă doar pe YouTube (acolo a ieșit atunci clipul lung)
    nu ține ocupat locul zilei de pe celelalte."""
    done = {(p.get("lang"), p.get("platform"), (p.get("choices") or {}).get("film")) for p in posts if p.get("ok") and p.get("id") != "dry-run"}
    out: dict[str, tuple[str, list[str]]] = {}
    for lang, plats in plan.items():
        lipsa = [(film, miss) for film in FILMS if ready(film, lang) and in_season(film, lang, now)
                 and (miss := [pl for pl in plats if (lang, pl, film) not in done])]
        if lipsa:
            out[lang] = next((x for x in lipsa if {"instagram", "facebook"} & set(x[1])), lipsa[0])
    return out


def fetch(film: str, lang: str) -> Path:
    """Fișierul filmului, cu amprenta verificată: se postează doar clipul verificat cadru cu cadru."""
    p = FILES / f"{film}-{lang}.mp4"
    want, got = FILMS[film]["sha256"][lang], hashlib.sha256(p.read_bytes()).hexdigest()
    if got != want:
        raise RuntimeError(f"{p.name}: fișierul nu e cel verificat ({got[:12]}, așteptat {want[:12]})")
    return p


def make(todo: dict[str, tuple[str, list[str]]]) -> list[dict]:
    """Episoadele de postat (aceeași formă ca la celelalte formate), trecute și în istoric."""
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"used": [], "episodes": []}
    res = []
    for lang, (film, _) in todo.items():
        num = kids_match.episode_number(lang, "film", SERIES)
        ep = f"film-{film}"
        res.append({"file": str(fetch(film, lang)), "lang": lang, "episode": ep, **texts(film, lang), "objects": FILMS[film]["objects"],
                    "music": "proprie", "cover_ms": FILMS[film].get("cover_ms"), "sondaj": FILMS[film].get("sondaj", {}).get(lang), "choices": {"format": "film", "film": film}, "number": num})
        old = next((e for e in hist["episodes"] if e["id"] == ep), None)
        if old:
            old["langs"] = sorted({*old.get("langs", []), lang})
        else:
            hist["episodes"].append({"id": ep, "format": "film", "series": SERIES, "film": film, "langs": [lang], "objects": FILMS[film]["objects"],
                                     "choices": {"format": "film", "film": film}, "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    for film_ in FILMS:
        for lang_ in ("ro", "en"):
            if ready(film_, lang_):
                f_ = fetch(film_, lang_)
                print(film_, lang_, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate:format=duration,size",
                                                    "-of", "csv=p=0", str(f_)], capture_output=True, text=True).stdout.split())
            else:
                print(film_, lang_, "nu e gata")
    sys.exit(0)
