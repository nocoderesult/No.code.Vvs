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
from statistics import median
from zoneinfo import ZoneInfo

from . import kids_match, kids_texts

STATE = kids_match.STATE
SERIES = "film"
FILES = Path(__file__).resolve().parent.parent / "filme"

# Fiecare film are trei titluri mari pentru primele două secunde (studio/kids_carlige.py), iar primul rând din text e de același
# fel cu titlul: un avertisment, un rezultat sau o curiozitate (titlul întreabă, iar rândul începe cu un moment pe care părintele îl
# știe de acasă, „Când îi spui…”: la noi în nișă, de 2,3 ori mai multe aprecieri; docs/KNOWHOW.md, 22 dec.). La prima postare titlurile vin pe rând, altul în română decât în
# engleză; celelalte două ies mai târziu, doar pe Instagram („reluări”), ca să vedem pe același film care titlu prinde.
TIPURI = ("avertisment", "rezultat", "curiozitate")
RELUARI_PE_ZI = 0  # oprite din 30 dec. 2026: același fișier, cu alt titlu, după o zi sau două, abia mai e arătat (docs/KNOWHOW.md); în locul lui iese un episod nou („Cine face MUUU?”)
CURAT = "curat"  # filmul fără titlul mare de la început (vorbele de la replici rămân)
PROBA_DIN = "2026-12-23T00:00:00+00:00"  # proba titlului: de la ora asta, fiecare film nou iese cu titlu într-o limbă și fără în cealaltă
PROBA_CATE = 4  # câte postări măsurate la 6 ore, de fiecare fel, până alegem
COPERTA_MS = 500  # coperta: momentul în care titlul mare e așezat (alt moment: `coperta_ms` la film)

# „sondaj” (pe limbă): răspunsurile sondajului de sub Reel, 2–4, de cel mult 25 de caractere. Pe Instagram, întrebarea e chiar
# textul postării, deci stă în primul paragraf; e o singură întrebare în tot textul. Pe Facebook rămâne o întrebare deschisă.
SONDAJ_MAX = 25

# fiecare film: fișierul pe limbă (cu amprenta lui, ca să postăm exact clipul verificat), ce se vede în el și textele
FILMS: dict[str, dict] = {
    "toboganul-culorilor": {
        "sha256": {"ro": "6012f33c2fb8e958b154e45d9db9e0dbb4e3770841da39d1f5d7c9bf0a6942bb",
                   "en": "b1fdaa637b7b53cf273032652a4f48d1c75083b74d6926ba270d2f57a428a995"},
        "sondaj": {"ro": ("Roșu", "Galben", "Albastru", "Curcubeu"), "en": ("Red", "Yellow", "Blue", "Rainbow")},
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
                ig=dict(avertisment="Dacă clipești, îl pierzi: Blup iese mereu în altă culoare.",
                        rezultat="Trei culori în cincisprezece secunde, cu un tobogan și o piscină cu bile.",
                        curiozitate="Când intri roz în bile și ieși în altă culoare.",
                        intreb="Care e culoarea preferată a celui mic acum? 🌈",
                        joc="Cum vă jucați: cât stă ascuns, cel mic ghicește culoarea, apoi o spuneți tare împreună: roșu, galben, albastru.",
                        cheie="Desen animat scurt pentru copii de 2–5 ani care învață culorile.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#culori", "#invatamculorile", "#deseneanimate"],
                tags_yt=["#culori", "#invatamculorile", "#deseneanimate"],
                yt_tags=["învățăm culorile", "invatam culorile", "culori pentru copii", "culorile pentru copii", "desene animate pentru copii",
                         "tobogan", "piscina cu bile", "învățăm să numărăm", "Blup"]),
            "en": dict(
                title="Color Slide 🌈 Learn Colors with Blup: Red, Yellow, Blue #shorts",
                yt=["One, two, three, and Blup slides right into the ball pit! Every time, out pops a brand new color.",
                    "How to play: count along with Blup. While Blup is hiding in the balls, ask your little one which color is coming "
                    "next, then say it out loud: red, yellow, blue. At the end there's a rainbow with all the colors.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Blink and you'll miss it: Blup pops out in a new color.",
                        rezultat="Three colors in fifteen seconds, one slide and a ball pit.",
                        curiozitate="When you jump in pink and pop out in a new color.",
                        intreb="What's your little one's favorite color right now? 🌈",
                        joc="How to play: while Blup is hiding, your little one guesses the color, then you say it out loud together: red, yellow, blue.",
                        cheie="A short cartoon for kids ages 2 to 5 who are learning colors.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#learncolors", "#colorsforkids", "#toddlerlearning"],
                tags_yt=["#learncolors", "#colorsforkids", "#toddlerlearning"],
                yt_tags=["learn colors", "colors for kids", "learn colors for toddlers", "color slide", "ball pit", "learn to count",
                         "toddler learning", "preschool", "Blup"]),
        },
    },
    "ce-culoare-iese": {
        "sha256": {"ro": "09b09456ed06b11decaba81209d968610e135189a36311df0e51709a1887dd9d",
                   "en": "d684a7962ea30f43bca623c1b32ad9c1631a911a43a93b1a294267a143904adc"},
        "sondaj": {"ro": ("Portocaliu", "Verde", "Mov"), "en": ("Orange", "Green", "Purple")},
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
                ig=dict(avertisment="Nu amesteca în burtă. Blup poate, noi folosim acuarele.",
                        rezultat="Din trei culori, Blup face alte trei.",
                        curiozitate="Când mănânci roșu cu galben și burta face restul.",
                        intreb="Care amestec l-a mirat cel mai tare pe cel mic? 🎨",
                        joc="Cum vă jucați: la semnul întrebării, cel mic spune ce culoare crede că iese. Apoi încercați și acasă, cu acuarele.",
                        cheie="Desen animat scurt pentru copii de 3–6 ani care învață să amestece culorile.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#culori", "#invatamculorile", "#deseneanimate"],
                tags_yt=["#culori", "#invatamculorile", "#deseneanimate"],
                yt_tags=["amestecul culorilor", "ce culoare iese", "învățăm culorile", "invatam culorile", "culori pentru copii",
                         "roșu și galben", "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="What Color Does It Make? 🎨 Red + Yellow = ? Mixing Colors with Blup #shorts",
                yt=["Blup gulps down a red ball, then a yellow one… and the colors swirl around like a lollipop! What color does it make?",
                    "How to play: when you see the question mark, ask your little one to guess. Red and yellow make orange, yellow and "
                    "blue make green, and blue and red make purple. Then try it together at home with paint.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Don't mix colors in your belly. Blup can. We use paint.",
                        rezultat="Three colors in, three brand new ones out.",
                        curiozitate="When you eat red and yellow and your belly does the rest.",
                        intreb="Which mix surprised your little one the most? 🎨",
                        joc="How to play: at the question mark, your little one guesses the color. Then try it together at home with paint.",
                        cheie="A short cartoon for kids ages 3 to 6 about mixing colors.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#learncolors", "#colormixing", "#toddlerlearning"],
                tags_yt=["#learncolors", "#colormixing", "#toddlerlearning"],
                yt_tags=["mixing colors", "color mixing for kids", "what color does it make", "learn colors", "learn colors for toddlers",
                         "red and yellow make orange", "toddler learning", "preschool", "Blup"]),
        },
    },
    "impodobim-bradul": {
        "sha256": {"ro": "58dc2503e178df3df3a68a4cd5b238a5027feca7ab07af5798c88ebca87f86dc", "en": "e0fa29a13d742d1615df072b0261a3ff86d217556311f20d7d67f6ab20d4ac33"},
        "sondaj": {"ro": ("Cel mic", "Mama", "Tata", "Nu ajunge nimeni"), "en": ("The little one", "Mom", "Dad", "Nobody can reach it")},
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
                ig=dict(avertisment="Nu-l lăsa singur lângă brad nici măcar o secundă.",
                        rezultat="Bradul e gata în optsprezece secunde. Fii atent la creangă.",
                        curiozitate="Când îl lași pe cel mic să împodobească singur bradul.",
                        intreb="La voi în casă cine pune steaua în vârf? 🎄",
                        joc="Un joc pentru când împodobiți: cel mic alege globul, îi spune culoarea și îi caută o creangă liberă.",
                        cheie="Desen animat scurt de Crăciun, pentru copii și părinți.",
                        motiv="Blup face o trăsnaie nouă în fiecare zi."),
                tags_ig=["#craciun", "#braduldecraciun", "#deseneanimate"],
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
                ig=dict(avertisment="Never leave a toddler alone with the Christmas tree.",
                        rezultat="Tree done in eighteen seconds. Keep an eye on that branch.",
                        curiozitate="When your little one decorates the tree and says “All done!”",
                        intreb="Who puts the star on top at your house? 🎄",
                        joc="A little game for tree time: they pick an ornament, name its color and find it an empty branch.",
                        cheie="A short Christmas cartoon for kids and parents.",
                        motiv="Blup gets into something new every day."),
                tags_ig=["#christmastree", "#christmaswithkids", "#toddlerlife"],
                tags_yt=["#christmas", "#christmastree", "#kidsanimation"],
                yt_tags=["christmas cartoon for kids", "decorating the christmas tree", "funny christmas cartoon", "christmas for toddlers",
                         "christmas tree", "kids animation", "Blup"]),
        },
    },
    "cadourile-abia-maine": {
        "sha256": {"ro": "8e0eb344e168328469729fb948d15b8409afe412629728933084c428adf829b7", "en": "e4094e481b516b279c2168fc1e7babd42da394ec835508af605fb4d8df40971c"},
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
                ig=dict(avertisment="Nu-l lăsa singur cu cadoul. Are răbdare, dar mâna lui n-are.",
                        rezultat="A promis că așteaptă până mâine. A rezistat trei secunde.",
                        curiozitate="Când îi spui „cadourile se deschid abia mâine”.",
                        intreb="La voi când se deschid cadourile? 🎁",
                        joc="Un joc pentru seara de Ajun: ghiciți împreună ce e înăuntru, după cât e de greu și ce zgomot face când îl miști.",
                        cheie="Desen animat scurt de Crăciun, pentru copii și părinți.",
                        motiv="Blup face o trăsnaie nouă în fiecare zi."),
                tags_ig=["#craciun", "#cadouri", "#deseneanimate"],
                tags_yt=["#craciun", "#deseneanimate", "#cadouri"],
                yt_tags=["desene animate de crăciun", "desene animate de craciun", "cadouri de crăciun", "cadouri de craciun", "seara de ajun",
                         "desene animate pentru copii", "crăciun pentru copii", "Blup"]),
            "en": dict(
                title="When You Say Presents Have to Wait Until Morning 🎁 Funny Christmas Cartoon with Blup #shorts",
                yt=["One more night until presents. Blup whistles and looks the other way… but one hand has other plans.",
                    "A little game for Christmas Eve: pick a present and guess together what's inside. Is it big or small? Light or heavy? "
                    "Does it make a sound when you move it? You'll find out in the morning.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Hide the presents well. Blup can wait, but that hand can't.",
                        rezultat="He promised to wait until morning. He lasted three seconds.",
                        curiozitate="When you tell them presents have to wait until morning.",
                        intreb="When do you open presents at your house? 🎁",
                        joc="A little game for Christmas Eve: guess together what's inside, by how heavy it is and the sound it makes when you move it.",
                        cheie="A short Christmas cartoon for kids and parents.",
                        motiv="Blup gets into something new every day."),
                tags_ig=["#christmaseve", "#christmaswithkids", "#toddlerlife"],
                tags_yt=["#christmas", "#christmaseve", "#kidsanimation"],
                yt_tags=["christmas cartoon for kids", "christmas presents", "funny christmas cartoon", "christmas for toddlers",
                         "christmas eve", "kids animation", "Blup"]),
        },
    },
    "trei-oite": {  # proba de pe Higgsfield, pornită din cadrul nostru (studio/kids_film_trei.py); restul filmelor sunt făcute în Blender
        "sha256": {"ro": "c603a08d8cc849aef7130d8aa050deefdec549832a871e3efbbb7da002e7a540", "en": "439ac5adc8d78bcdfa011a87bb2f873ad10e0e1c878bba1fdf11d0fddaef907f"},
        "sondaj": {"ro": ("La prima", "La a treia", "La a zecea", "Eu nu adorm!"), "en": ("The first", "The third", "The tenth", "I never do!")},
        "objects": ["numere", "culori", "oițe", "noapte"],
        "secunde": 10.0,
        "cover_ms": 8400,  # coperta: toți dorm, numai cel mic râde
        "texte": {
            "ro": dict(
                title="3 oițe și a adormit 🐑 Numere și culori cu Blup #shorts",
                yt=["Roșu, portocaliu, verde: trei oițe sar în pat, iar Blup trebuie să le numere. La a treia doarme el, nu cel mic.",
                    "Cum vă jucați: numărați oițele împreună, apoi întreabă-l pe cel mic ce culoare are fiecare.",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Nu număra oițe cu Blup. La a treia doarme el, nu copilul.",
                        rezultat="Trei oițe a numărat. Restul le numără cel mic, singur.",
                        curiozitate="Când îi numeri oițe celui mic și te ia somnul pe tine.",
                        intreb="La a câta oiță adormi tu? 🐑",
                        joc="Cum vă jucați: numărați împreună cele trei oițe, apoi întreabă-l pe cel mic ce culoare are fiecare.",
                        cheie="Desen animat scurt de noapte bună: numere până la 3 și culori, pentru copii de 1–4 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#culori", "#numere", "#deseneanimate"],
                tags_yt=["#culori", "#numere", "#deseneanimate"],
                yt_tags=["numărăm până la 3", "învățăm culorile", "învățăm numerele", "oițe", "desen de noapte bună", "copii mici",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="3 Sheep and He's Asleep 🐑 Numbers & Colors with Blup #shorts",
                yt=["Red, orange, green: three sheep jump onto the bed and Blup has to count them. By the third, he's the one asleep.",
                    "How to play: count the sheep together, then ask your little one to name the color of each.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Don't count sheep with Blup. By three, he's the one asleep.",
                        rezultat="He counted three sheep. The little one is still wide awake.",
                        curiozitate="When you count sheep for the little one and doze off yourself.",
                        intreb="How many sheep until you're asleep? 🐑",
                        joc="How to play: count the three sheep together, then ask your little one to name the color of each.",
                        cheie="A short goodnight cartoon: counting to 3 and colors, for kids ages 1 to 4.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#learncolors", "#countingsheep", "#toddlerlearning"],
                tags_yt=["#learncolors", "#counting", "#kidsanimation"],
                yt_tags=["count to 3", "learn colors", "learn numbers", "sheep for kids", "goodnight cartoon", "colors for toddlers",
                         "toddler cartoon", "preschool", "Blup"]),
        },
    },
    "numara-oile": {
        "sha256": {"ro": "6cafa60919f03bc9407283ba720d5019b27375604ce447927d96439edd0fb1d6", "en": "43423bb48dc615ccc1ff1184e69e19f5b24e879247e3fd928b914ab9d39c8a17"},
        "sondaj": {"ro": ("Cel mic", "Eu", "Amândoi odată", "Nimeni"), "en": ("The little one", "Me", "Both at once", "Nobody")},
        "objects": ["numere", "numărat", "oițe", "noapte"],
        "secunde": 16.0,
        "cover_ms": 13000,  # coperta: toți dorm, numai cel mic zâmbește la noi
        "coperta_ms": 1000,  # la 0,5 s oița e prinsă în cădere, neclară; la o secundă stă pe pat, cu cifra 1 pe lună
        "texte": {
            "ro": dict(
                title="Numără oițele cu Blup 🐑 Cine adoarme primul? #shorts",
                yt=["Blup numără oițe ca să-l adoarmă pe cel mic. La trei cască, la patru doarme… iar pe a cincea o numără cel mic, singur.",
                    "Cum vă jucați: numărați împreună fiecare oiță care sare peste pat. Când adoarme Blup, lasă-l pe cel mic să spună ce urmează.",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Nu adormi înaintea celui mic. Blup n-a rezistat nici până la cinci.",
                        rezultat="Patru oițe și doarme buștean. Doar că nu cel mic.",
                        curiozitate="Când îl adormi pe cel mic, dar adormi tu primul.",
                        intreb="Cine adoarme primul la voi? 🌙",
                        joc="Cum vă jucați: numărați împreună fiecare oiță. Când adoarme Blup, lasă-l pe cel mic să spună ce urmează.",
                        cheie="Desen animat scurt de seară, pentru copii de 2–5 ani care învață să numere până la 5.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#numere", "#oradeculcare", "#deseneanimate"],
                tags_yt=["#numere", "#oradeculcare", "#deseneanimate"],
                yt_tags=["numărăm oițe", "numărăm până la 5", "învățăm numerele", "ora de culcare", "noapte bună", "culorile pentru copii",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="Counting Sheep with Blup 🐑 Who Falls Asleep First? #shorts",
                yt=["Blup is counting sheep to put the little one to sleep. He yawns at three, he's gone by four… and the little one counts "
                    "number five alone.",
                    "How to play: count every sheep that jumps over the bed. When Blup falls asleep, let your little one say the next number.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Don't fall asleep before the little one. Blup didn't make it to five.",
                        rezultat="Four sheep and he's fast asleep. Just not the little one.",
                        curiozitate="When you put the little one to bed and fall asleep first.",
                        intreb="Who falls asleep first at your house? 🌙",
                        joc="How to play: count every sheep together. When Blup falls asleep, let your little one say the next number.",
                        cheie="A short bedtime cartoon for kids ages 2 to 5 who are learning to count to 5.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#countingsheep", "#toddlerlearning", "#toddlerlife"],
                tags_yt=["#counting", "#toddlerlearning", "#kidsanimation"],
                yt_tags=["counting sheep", "count to 5", "learn numbers", "counting for toddlers", "bedtime cartoon", "colors for toddlers",
                         "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
    "nu-vreau-la-baie": {
        "sha256": {"ro": "9ccc7944859e6d9242354215777d0d41a100065d274289996811561cb2209d50", "en": "088eb279c8c9bc4fb801162613411b9c580b9e836f8a70593a283e4fac15b78a"},
        "sondaj": {"ro": ("Să-l bag", "Să-l scot", "Amândouă"), "en": ("Getting in", "Getting out", "Both")},
        "objects": ["baie", "spumă", "baloane de săpun", "rățușcă"],
        "secunde": 17.0,
        "cover_ms": 12100,  # coperta: cel mic e cât cada și strigă, Blup ține de căciula de spumă
        "texte": {
            "ro": dict(
                title="Nu vreau la baie! 🛁 Îl bagi greu în cadă, îl scoți și mai greu #shorts",
                yt=["Cel mic nu vrea la baie. Blup suflă un balon de săpun… și în câteva secunde cel mic nu mai vrea să iasă din cadă. Ba mai și crește!",
                    "Un joc pentru diseară: ia puțină spumă în palmă, suflă baloane și lasă-l pe cel mic să le spargă. Apoi întreabă-l ce culoare "
                    "are rățușca lui Blup.",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Nu-i spune „gata baia”. Al nostru a crescut cât cada.",
                        rezultat="N-a vrut la baie. Acum nu mai vrea să iasă.",
                        curiozitate="Când te lupți să-l bagi la baie, apoi te lupți să-l scoți.",
                        intreb="La voi ce e mai greu: să-l bagi la baie sau să-l scoți? 🛁",
                        joc="Un joc pentru diseară: suflă-i baloane de săpun din palmă și lasă-l să le spargă.",
                        cheie="Desen animat scurt pentru ora de baie, pentru copii de 1–5 ani și părinți.",
                        motiv="Blup face o trăsnaie nouă în fiecare zi."),
                tags_ig=["#oradebaie", "#parinti", "#deseneanimate"],
                tags_yt=["#oradebaie", "#deseneanimate", "#copii"],
                yt_tags=["ora de baie", "nu vreau la baie", "desene animate baie", "baloane de săpun", "copii mici", "rățușcă de baie",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="I Don't Want a Bath! 🛁 Funny Bath Time Cartoon with Blup #shorts",
                yt=["The little one won't get in the bath. Blup blows one soap bubble… and a few seconds later the little one won't get out. And he "
                    "keeps growing!",
                    "A game for tonight: put some foam in your palm, blow bubbles and let your little one pop them. Then ask what color Blup's "
                    "rubber duck is.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Don't say “bath's over.” Ours grew as big as the tub.",
                        rezultat="He didn't want a bath. Now he won't get out.",
                        curiozitate="When they won't get in the bath, and then won't get out.",
                        intreb="What's harder at your house: getting them in or getting them out? 🛁",
                        joc="A game for tonight: blow soap bubbles from your palm and let your little one pop them.",
                        cheie="A short bath time cartoon for kids ages 1 to 5 and their parents.",
                        motiv="Blup gets into something new every day."),
                tags_ig=["#bathtime", "#toddlerlife", "#kidsanimation"],
                tags_yt=["#bathtime", "#kidsanimation", "#toddlers"],
                yt_tags=["bath time cartoon", "i don't want a bath", "bath song for kids", "soap bubbles", "rubber duck", "funny cartoon for kids",
                         "toddler cartoon", "kids animation", "Blup"]),
        },
    },
    "zidul-cu-forme": {
        "sha256": {"ro": "b17bfd99f1f750207fa9aba37482308f0ad3dfee3d4bd60c05791a23ac9c1532", "en": "216888360aee3798f8a60c551fedfa96530785a51ff3fbd5c745e7eaa33a8532"},
        "sondaj": {"ro": ("Pătratul", "Triunghiul", "Inima"), "en": ("The square", "The triangle", "The heart")},
        "objects": ["pătrat", "triunghi", "inimă", "cerc"],
        "secunde": 16.0,
        "cover_ms": 10000,  # coperta: Blup e inimă, exact în gaura zidului
        "coperta_ms": 400,  # cu titlu: lipit de ecran, cu ochii deschiși (la 500 ms îi strânge)
        "texte": {
            "ro": dict(
                title="Ce formă e? 🔷 Învață formele cu Blup: pătrat, triunghi, inimă și cerc #shorts",
                yt=["Din castel vin ziduri de burete, fiecare cu altă gaură: pătrat, triunghi, inimă. Blup ia forma și trece! Ultima gaură e prea "
                    "mică pentru el… dar nu și pentru cel mic.",
                    "Un joc pentru azi: căutați prin casă un pătrat, un triunghi și un cerc. Farfuria e cerc, geamul e pătrat… voi ce ați găsit?",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Nu spune „cerc” lângă Blup. A ajuns lipit de ecran.",
                        rezultat="Trei forme în 16 secunde, apoi Blup s-a lipit de ecran.",
                        curiozitate="Blup ia orice formă, până vine o gaură mult prea mică.",
                        intreb="Care formă i-a ieșit cel mai bine lui Blup? 🔷",
                        joc="Un joc pentru azi: căutați prin casă un pătrat, un triunghi și un cerc.",
                        cheie="Desen animat scurt în care cei mici învață formele, pentru copii de 2–5 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#formegeometrice", "#invatamprinjoaca", "#deseneanimate"],
                tags_yt=["#formegeometrice", "#deseneanimate", "#copii"],
                yt_tags=["forme geometrice", "învață formele", "pătrat triunghi cerc", "forme pentru copii", "jocuri educative copii", "grădiniță",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="What Shape Is It? 🔷 Learn Shapes with Blup: Square, Triangle, Heart, Circle #shorts",
                yt=["Soft foam walls roll out of the castle, each one with a different hole: a square, a triangle, a heart. Blup turns into the shape "
                    "and pops right through! The last hole is far too small for him… but not for the little one.",
                    "A game for today: look around the house for a square, a triangle and a circle. A plate is a circle, a window is a square… what "
                    "did you find?",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Don't say “circle” near Blup. He ended up stuck to your screen.",
                        rezultat="Three shapes in 16 seconds, then Blup hits your screen.",
                        curiozitate="Blup can turn into any shape, until the hole is way too small.",
                        intreb="Which shape looks best on Blup? 🔷",
                        joc="A game for today: find a square, a triangle and a circle around the house.",
                        cheie="A short cartoon that helps kids ages 2 to 5 learn their shapes.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#learnshapes", "#toddlerlearning", "#kidsanimation"],
                tags_yt=["#shapes", "#kidsanimation", "#toddlers"],
                yt_tags=["shapes for kids", "learn shapes", "square triangle circle", "shapes for toddlers", "preschool learning", "toddler cartoon",
                         "kids animation", "Blup"]),
        },
    },
    "nu-l-trezi-pe-blup": {
        "sha256": {"ro": "ef9af181b8eceda67b71eb771182fb56f652cbb66f2dc599fad4deff9bea31ec", "en": "e4c93842d477835c604ff74d200cb40a5d2e84e2ed82bfe80bd2dba96caf5fcf"},
        "sondaj": {"ro": ("Mustață", "Ochelari", "Nas roșu"), "en": ("A mustache", "Glasses", "A red nose")},
        "objects": ["albastru", "verde", "roșu"],
        "secunde": 17.0,
        "cover_ms": 15500,  # coperta: amândoi cu mustață și ochelari, cel mic cu nasul roșu
        "texte": {
            "ro": dict(
                title="Ce culoare e? 🎨 Șșșt, nu-l trezi pe Blup: albastru, verde și roșu #shorts",
                yt=["Blup doarme, iar cel mic are trei culori și un plan: mustață albastră, ochelari verzi, nas roșu. Totul se face în șoaptă… "
                    "până când nasul face „honc!”.",
                    "Un joc pentru azi: vorbiți o vreme doar în șoaptă și spuneți ce culoare are fiecare lucru din cameră. Cine râde primul?",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Cine adoarme primul se trezește cu mustață. Blup a adormit primul.",
                        rezultat="Trei culori pe fața lui Blup, iar el tot doarme.",
                        curiozitate="Cel mic pictează în șoaptă, până face nasul „honc!”.",
                        intreb="Tu ce i-ai picta lui Blup? 🎨",
                        joc="Un joc pentru azi: vorbiți doar în șoaptă și spuneți ce culoare are fiecare lucru din cameră.",
                        cheie="Desen animat scurt în care cei mici învață culorile, pentru copii de 1–5 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#invatamculorile", "#invatamprinjoaca", "#deseneanimate"],
                tags_yt=["#culori", "#deseneanimate", "#copii"],
                yt_tags=["culori pentru copii", "învață culorile", "albastru verde roșu", "ce culoare e", "jocuri educative copii", "grădiniță",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="What Color Is It? 🎨 Shh, Don't Wake Blup: Blue, Green and Red #shorts",
                yt=["Blup is asleep, and the little one has three colors and a plan: a blue mustache, green glasses, a red nose. It all happens in a "
                    "whisper… until the nose goes HONK!",
                    "A game for today: talk only in whispers for a while and name the color of everything in the room. Who laughs first?",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Whoever falls asleep first wakes up with a mustache. Blup fell asleep first.",
                        rezultat="Three colors on his face, and Blup is still fast asleep.",
                        curiozitate="The little one paints in a whisper, until the nose goes honk.",
                        intreb="What would you paint on Blup? 🎨",
                        joc="A game for today: talk only in whispers and name the color of everything in the room.",
                        cheie="A short cartoon where little ones learn their colors, for kids aged 1–5.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#learncolors", "#toddlerlearning", "#kidscartoon"],
                tags_yt=["#learncolors", "#kidscartoon", "#toddlers"],
                yt_tags=["learn colors", "colors for kids", "blue green red", "what color is it", "toddler learning", "preschool learning",
                         "cartoon for kids", "Blup"])},
    },
    "nu-clipi": {
        "sha256": {"ro": "3ffeab8d75004b0a27cfc619585626bfbca2bc3bd2c3d6df0031c39a863e8b9e", "en": "3ece4b6a0e118eaf3014c6eed784d75a1b4132d1018195c4e0be0cea8778a0bd"},
        "sondaj": {"ro": ("Da, la balon", "Da, mai devreme", "Deloc!"), "en": ("Yes, at the pop", "Yes, before that", "Not once!")},
        "objects": ["numere", "numărat", "balon", "confetti"],
        "secunde": 17.0,
        "cover_ms": 11600,  # coperta: balonul uriaș lipit de obrazul lui Blup, cel mic abia mai ține ochii deschiși
        "coperta_ms": 1100,  # cu titlu: cel mic îi face „nu-nu” cu degetul, Blup se uită țintă
        "texte": {
            "ro": dict(
                title="Nu clipi! 👀 Numără până la 10 cu Blup: cine clipește primul? #shorts",
                yt=["Concurs de privit: cel mic numără până la zece și face de toate ca să-l facă pe Blup să clipească. Nu merge nici când se sparge "
                    "balonul. Iar de ce, se vede abia la sfârșit.",
                    "Un joc pentru azi: stați față în față, numărați împreună, cu voce tare, până la zece și vedeți cine clipește primul.",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Nu clipi până la zece. Cel mic a rezistat până la balon.",
                        rezultat="Zece secunde, un balon spart, iar Blup n-a clipit nici măcar o dată.",
                        curiozitate="Blup nu clipește deloc. De ce, se vede abia la sfârșit.",
                        intreb="Tu ai clipit? 👀",
                        joc="Un joc pentru azi: stați față în față, numărați împreună până la zece și vedeți cine clipește primul.",
                        cheie="Desen animat scurt în care cei mici numără până la 10, pentru copii de 2–6 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#numere", "#jocuripentrucopii", "#deseneanimate"],
                tags_yt=["#numere", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["numărăm până la 10", "numerele pentru copii", "învățăm numerele", "cine clipește primul", "concurs de privit", "jocuri pentru copii",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="Don't Blink! 👀 Count to 10 with Blup: Who Blinks First? #shorts",
                yt=["A staring contest: the little one counts to ten and tries everything to make Blup blink. Even the popping balloon doesn't work. "
                    "You only find out why at the very end.",
                    "A game for today: sit face to face, count out loud together to ten and see who blinks first.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Don't blink until ten. The little one lasted until the balloon.",
                        rezultat="Ten seconds, one popped balloon, and Blup never blinked once.",
                        curiozitate="Blup never blinks. You only see why at the very end.",
                        intreb="Did you blink? 👀",
                        joc="A game for today: sit face to face, count to ten together and see who blinks first.",
                        cheie="A short cartoon where little ones count to 10, for kids ages 2 to 6.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#counting", "#toddlerlearning", "#kidscartoon"],
                tags_yt=["#counting", "#toddlerlearning", "#kidsanimation"],
                yt_tags=["count to 10", "counting for toddlers", "learn numbers", "staring contest", "don't blink challenge", "numbers for kids",
                         "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
    "cand-se-opreste-muzica": {
        "sha256": {"ro": "7c55d78a9ed77fa114621eb8b1e3ccb7c2e89c43f682cc9130ae2145525d102d", "en": "34c90072eff565186663982ced334a58d56fddef3f57e3c7b15b45ba2dc42f95"},
        "sondaj": {"ro": ("Albastru", "Verde", "Buline!"), "en": ("Blue", "Green", "Polka dots!")},
        "objects": ["culori", "dans", "muzică", "petrecere"],
        "secunde": 17.0,
        "cover_ms": 11450,  # coperta: Blup pe jumătate albastru, pe jumătate galben, cu gura „o”
        "coperta_ms": 1170,  # cu titlu: Blup dansează pe pătratele colorate, cel mic pe casetofon
        "texte": {
            "ro": dict(
                title="Dansul statuilor 🎵 Când se oprește muzica, Blup își schimbă culoarea #shorts",
                yt=["Cel mic pornește și oprește muzica, iar Blup are o singură regulă: la „Stop!” nu se mișcă. Doar că pătratul pe care a "
                    "încremenit îl umple de culoare: albastru, galben, apoi amândouă deodată.",
                    "Un joc pentru azi: puneți muzică și dansați împreună. Când se oprește, toată lumea încremenește și spune ce culoare are sub picioare.",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Unde te prinde stopul, aia îți e culoarea. Blup a prins două.",
                        rezultat="Trei opriri, trei culori. A patra oară n-a mai pățit-o Blup.",
                        curiozitate="Blup a încremenit fix între albastru și galben. Urmează o culoare nouă.",
                        intreb="Tu ce culoare ai vrea să prinzi la stop? 🎵",
                        joc="Un joc pentru azi: puneți muzică și dansați. Când se oprește, toată lumea încremenește și spune ce culoare are sub picioare.",
                        cheie="Desen animat scurt în care cei mici învață culorile prin dans, pentru copii de 1–6 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#invatamculorile", "#jocuripentrucopii", "#deseneanimate"],
                tags_yt=["#culori", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["dansul statuilor", "jocul statuilor", "culori pentru copii", "învață culorile", "albastru și galben", "dans pentru copii",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="Freeze Dance 🎵 When the Music Stops, Blup Changes Color #shorts",
                yt=["The little one runs the music, and Blup has one rule: when it stops, don't move. But the square he freezes on fills him with its "
                    "color: blue, yellow, then both at once.",
                    "A game for today: put on a song and dance together. When it stops, everyone freezes and names the color under their feet.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Wherever the music stops you, that's your color. Blup landed on two.",
                        rezultat="Three stops, three new colors. The fourth time, it wasn't Blup's turn.",
                        curiozitate="Blup froze right between blue and yellow. A new color is coming.",
                        intreb="What color would you want to land on? 🎵",
                        joc="A game for today: put on a song and dance. When it stops, everyone freezes and names the color under their feet.",
                        cheie="A short cartoon where little ones learn colors through a freeze dance, for kids aged 1–6.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#freezedance", "#learncolors", "#kidscartoon"],
                tags_yt=["#freezedance", "#learncolors", "#kidscartoon"],
                yt_tags=["freeze dance", "freeze dance for kids", "learn colors", "colors for kids", "blue and yellow make green", "musical statues",
                         "cartoon for kids", "Blup"])},
    },
    "cine-a-mancat-capsuna": {
        "sha256": {"ro": "65809c4c1270a063a4d1cf0ef3a3eaf37167f7e5b75d47b7d8976687903a9727", "en": "c1c954f20a68a4272a869cb7bca2f0b156396b3fe98cdaa4e93009d931232608"},
        "sondaj": {"ro": ("Blup", "Cel mic", "Eu!"), "en": ("Blup", "The little one", "Me!")},
        "objects": ["fructe", "căpșună", "capac", "picnic"],
        "secunde": 19.5,
        "cover_ms": 7250,  # coperta: „Hâc!”, căpșuna se vede în burta celui mic
        "coperta_ms": 1290,  # cu titlu: toate cele patru fructe pe masă, Blup și cel mic se uită la ele
        "texte": {
            "ro": dict(
                title="Cine a mâncat căpșuna? 🍓 Joc de memorie cu fructe pentru copii #shorts",
                yt=["Patru fructe stau cuminți pe masă. Cade capacul, se aude un ronțăit, iar când se ridică, unul lipsește. Toți zic „Nu eu!”… până "
                    "vine sughițul.",
                    "Un joc pentru acasă: puneți patru fructe sub un prosop, luați unul pe ascuns și întrebați „Ce lipsește?”. Apoi schimbați rolurile.",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Când întrebi cine a mâncat căpșuna și toți zic „Nu eu!”.",
                        rezultat="A zis „Nu eu!”. Apoi a sughițat și s-a văzut tot.",
                        curiozitate="Patru fructe, un capac și cineva care ronțăie. La final, vinovatul e altul.",
                        intreb="Cine a mâncat pepenele? 🍉",
                        joc="Un joc pentru azi: puneți patru fructe sub un prosop și luați unul pe ascuns. Cel mic spune ce lipsește, apoi schimbați rolurile.",
                        cheie="Desen animat scurt, un joc de memorie cu fructe, pentru copii de 1–6 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#jocdememorie", "#jocuripentrucopii", "#deseneanimate"],
                tags_yt=["#jocdememorie", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["joc de memorie", "ce lipsește", "joc de memorie pentru copii", "fructe pentru copii", "învață fructele", "cine a mâncat căpșuna",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="Who Ate the Strawberry? 🍓 Fruit Memory Game for Kids #shorts",
                yt=["Four pieces of fruit sit on the table. The lid comes down, something goes crunch, and one of them is gone. Everyone says “Not me!”… "
                    "until the hiccups start.",
                    "A game for home: hide four pieces of fruit under a towel, sneak one away and ask, “What's missing?” Then switch roles.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="When you ask who ate the strawberry and everyone says “Not me!”",
                        rezultat="He said “Not me!” Then the hiccups came, and we saw everything.",
                        curiozitate="Four fruits, one lid, one suspicious crunch. The last culprit is a surprise.",
                        intreb="Who ate the watermelon? 🍉",
                        joc="A game for today: hide four pieces of fruit under a towel and sneak one away. Your little one says what's missing, then you switch roles.",
                        cheie="A short cartoon memory game with fruit, for kids aged 1–6.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#memorygame", "#fruitforkids", "#kidscartoon"],
                tags_yt=["#memorygame", "#fruitforkids", "#kidscartoon"],
                yt_tags=["memory game for kids", "what's missing", "fruit for kids", "learn fruit names", "who ate the strawberry", "guessing game for kids",
                         "cartoon for kids", "Blup"])},
    },
    "nu-lasa-turnul-sa-cada": {
        "sha256": {"ro": "9a213af97fe1d1b0ba0fc6d825d307378e94944dca4e6d309e72ee06cc0d566d", "en": "b691f7d92a4665e26d188c079b649b0ddd94cffe3a79a6737f547ecbdf41b204"},
        "sondaj": {"ro": ("Fulgul", "Blup", "Eu, n-am suflat!"), "en": ("The snowflake", "Blup", "Me, I didn't blow!")},
        "objects": ["culori", "curcubeu", "turn", "fulg de nea"],
        "secunde": 19.5,
        "cover_ms": 9000,  # coperta: turnul gata, cu toți șapte râzând sub curcubeu
        "coperta_ms": 1500,  # cu titlu: toți sunt înfipți în zăpadă, în jurul lui Blup, și râd
        "texte": {
            "ro": dict(
                title="Nu lăsa turnul să cadă! ❄️ Învață culorile cu Blup #shorts",
                yt=["Șapte prieteni de jeleu fac un turn și fiecare își spune culoarea. Apoi vine un fulg de nea… și trebuie să sufli tare!",
                    "Un joc pentru acasă: faceți un turn din pahare de plastic colorate și spuneți culoarea fiecăruia. La final, suflați împreună până cade.",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Când turnul e aproape gata și apare un fulg de nea.",
                        rezultat="Șapte culori au făcut un turn. L-a dărâmat un fulg de nea.",
                        curiozitate="La final, copilul tău vede ceva ce Blup nu vede.",
                        intreb="Cine a dărâmat turnul? ❄️",
                        joc="Un joc pentru azi: faceți un turn din pahare de plastic colorate și spuneți culoarea fiecăruia. La final, suflați împreună până cade.",
                        cheie="Desen animat scurt cu cele 7 culori, pentru copii de 1–6 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#culori", "#jocuripentrucopii", "#deseneanimate"],
                tags_yt=["#culori", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["culori pentru copii", "învață culorile", "culorile curcubeului", "joc cu culori", "nu lăsa turnul să cadă", "desene animate cu zăpadă",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="Don't Let the Tower Fall! ❄️ Learn Colors with Blup #shorts",
                yt=["Seven jelly friends build a tower, and each one says its color. Then a snowflake shows up… and you have to blow!",
                    "A game for home: build a tower from colored plastic cups and name every color. Then blow together until it falls.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="When the tower is almost done and a snowflake shows up.",
                        rezultat="Seven colors built a tower. One snowflake took it down.",
                        curiozitate="At the end, your little one sees what Blup doesn't.",
                        intreb="Who knocked the tower down? ❄️",
                        joc="A game for today: build a tower from colored plastic cups and name every color. Then blow together until it falls.",
                        cheie="A short cartoon with 7 colors, for kids aged 1–6.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#learncolors", "#colorsforkids", "#kidscartoon"],
                tags_yt=["#learncolors", "#colorsforkids", "#kidscartoon"],
                yt_tags=["learn colors", "colors for kids", "rainbow colors for kids", "color game for toddlers", "don't let the tower fall", "snow cartoon for kids",
                         "cartoon for kids", "Blup"])},
    },
    "nu-i-lasa-sa-se-imbratiseze": {
        "sha256": {"ro": "b6acc30a9192f75061be89fd8b7a441d34aa33185e6eb0cfe8ffaf3060fe2fa5", "en": "d5e28be9d7d66e37800d1eb5c04a908e3334310d58ce2df8392b8daaf3387207"},
        "sondaj": {"ro": ("Cel roz", "Cel albastru", "Nu mai știu!"), "en": ("The pink one", "The blue one", "I'm lost!")},
        "objects": ["culori", "amestec de culori", "prieteni", "zăpadă"],
        "secunde": 18.0,
        "cover_ms": 14300,  # coperta: toți au culoarea altuia, iar cel mic, roz, face cu mâna
        "coperta_ms": 600,  # cu titlu: roșu și galben tocmai s-au strâns în brațe
        "texte": {
            "ro": dict(
                title="Nu-i lăsa să se îmbrățișeze! 🤗 Amestecă culorile cu Blup #shorts",
                yt=["Când doi prieteni de jeleu se îmbrățișează, culorile lor se amestecă. Dar când se strâng toți odată, se încurcă de tot… și trebuie să-l găsești tu pe Blup!",
                    "Un joc pentru acasă: amestecați două culori de acuarelă și ghiciți împreună ce iese. Întâi roșu cu galben, apoi roșu cu albastru.",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Când se strâng toți în brațe și fiecare pleacă cu culoarea altuia.",
                        rezultat="S-au strâns toți în brațe. Acum Blup nu mai e roz.",
                        curiozitate="La final sunt șapte prieteni și niciunul nu mai are culoarea lui.",
                        intreb="Care e Blup la final? 🤗",
                        joc="Un joc pentru azi: amestecați două culori de acuarelă și ghiciți împreună ce iese. Întâi roșu cu galben, apoi roșu cu albastru.",
                        cheie="Desen animat scurt despre culori care se amestecă, pentru copii de 1–6 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#culori", "#jocuripentrucopii", "#deseneanimate"],
                tags_yt=["#culori", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["culori pentru copii", "învață culorile", "amestec de culori", "ce culoare iese", "roșu și galben", "desene animate despre prietenie",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="Don't Let Them Hug! 🤗 Mix Colors with Blup #shorts",
                yt=["When two jelly friends hug, their colors mix. But when they all hug at once, the colors get all mixed up… and you have to find Blup!",
                    "A game for home: mix two watercolors and guess together what color comes out. Red and yellow first, then red and blue.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="When everyone hugs at once and leaves with the wrong color.",
                        rezultat="Everyone hugged at once. Now Blup isn't pink anymore.",
                        curiozitate="At the end there are seven friends, all in the wrong color.",
                        intreb="Which one is Blup at the end? 🤗",
                        joc="A game for today: mix two watercolors and guess together what color comes out. Red and yellow first, then red and blue.",
                        cheie="A short cartoon about mixing colors, for kids aged 1–6.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#learncolors", "#colormixing", "#kidscartoon"],
                tags_yt=["#learncolors", "#colormixing", "#kidscartoon"],
                yt_tags=["learn colors", "color mixing for kids", "red and yellow make orange", "red and blue make purple", "colors for toddlers", "hug cartoon for kids",
                         "cartoon for kids", "Blup"])},
    },
    "cine-e-la-usa": {
        "sha256": {"ro": "354ec50888df43e12e7d0cc6c561087504354d6828a3ba9f27192aae2bb9ed55", "en": "b109b8c5d3b22158af95d5d03ac51ed7278cf445fec7c74dfd1031415813697b"},
        "sondaj": {"ro": ("Pisica", "Iepurașul", "Elefantul"), "en": ("The cat", "The bunny", "The elephant")},
        "objects": ["pisică", "iepuraș", "elefant", "umbre", "ușă"],
        "secunde": 20.0,
        "cover_ms": 13400,  # coperta: elefantul înțepenit în ușă
        "coperta_ms": 900,  # cu titlu: umbra cu urechi din geam
        "texte": {
            "ro": dict(
                title="Cioc-cioc! Cine e la ușă? 🚪 Ghicește animalul după umbră #shorts",
                yt=["Cineva bate la ușa lui Blup, dar prin geam se vede doar umbra. Ghicește cine e înainte să se deschidă ușa! Al patrulea musafir abia încape, iar la final Blup rămâne chiar el pe dinafară.",
                    "Un joc pentru acasă: unul bate la ușă și face ca un animal, celălalt ghicește cine e. Întâi întrebi, apoi deschizi.",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Când deschizi ușa la toată lumea și rămâi tu pe dinafară.",
                        rezultat="Au intrat toți musafirii. Blup a rămas afară.",
                        curiozitate="La ușă se vede doar umbra. Al patrulea musafir abia încape.",
                        intreb="Pe cine ai ghicit primul? 🚪",
                        joc="Un joc pentru azi: unul bate la ușă și face ca un animal, celălalt ghicește cine e. Întâi întrebi, apoi deschizi.",
                        cheie="Desen animat scurt cu animale și umbre de ghicit, pentru copii de 1–6 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#ghicitori", "#jocuripentrucopii", "#deseneanimate"],
                tags_yt=["#ghicitori", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["ghicește animalul", "ghicește umbra", "cioc cioc cine e", "animale pentru copii", "ghicitori pentru copii", "desene animate cu animale",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="Knock Knock! Who's There? 🚪 Guess the Animal by Its Shadow #shorts",
                yt=["Someone is knocking at Blup's door, but all you can see is a shadow. Guess who it is before the door opens! The fourth guest barely fits, and in the end Blup is the one who gets locked out.",
                    "A game for home: one of you knocks and acts like an animal, the other one guesses who it is. Always ask first, then open the door.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="When you let everyone in and end up locked out yourself.",
                        rezultat="All the guests got in. Blup got locked out.",
                        curiozitate="All you see is a shadow. The fourth guest barely fits.",
                        intreb="Who did you guess first? 🚪",
                        joc="A game for today: one of you knocks and acts like an animal, the other one guesses who it is. Always ask first, then open the door.",
                        cheie="A short cartoon with animals and shadows to guess, for kids aged 1–6.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#guesstheanimal", "#knockknock", "#kidscartoon"],
                tags_yt=["#guesstheanimal", "#knockknock", "#kidscartoon"],
                yt_tags=["guess the animal", "guess the shadow", "knock knock who's there", "animals for toddlers", "animal shadows", "guessing game for kids",
                         "cartoon for kids", "Blup"])},
    },
    "pisica-face-muu": {
        "sha256": {"ro": "c3c2f67301de2e68a92a7b98bb7616bdaab007efdd05ca41b957e3d1de4335c0", "en": "ec2058c139edd25c92931c202aa111e00a3d26259949bcb2d50e2d03b1fbf647"},
        "sondaj": {"ro": ("Miau", "Muuu", "Doarme toată ziua"), "en": ("Meow", "Moo", "She sleeps all day")},
        "objects": ["pisică", "câine", "vacă", "sunetele animalelor", "fermă"],
        "secunde": 20.0,
        "cover_ms": 1417,  # coperta: pisica face MUUU cu gura până la urechi, Blup nu-și crede ochilor
        "texte": {
            "ro": dict(
                title="Pisica face MUUU?! 🐮 Sunetele animalelor de la fermă, pe dos #shorts",
                yt=["La fermă s-au încurcat vocile: pisica face „muuu”, câinele miaună, iar vaca latră subțire. Strigă „Nu!” de fiecare dată când sunetul e greșit și spune-l tu pe cel bun. La final e rândul lui Blup, și nimeni nu se aștepta la asta.",
                    "Un joc pentru acasă: spune „Vaca face…” și pune sunetul altui animal. Câștigă cine strigă primul „Nu!”.",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Pisica asta deschide gura și iese vocea vacii.",
                        rezultat="Pisica a făcut „muuu” și toată ferma a amuțit.",
                        curiozitate="Când pisica deschide gura și iese vocea vacii.",
                        intreb="Cum face pisica la voi acasă? 🐱",
                        joc="Un joc pentru azi: spune „Vaca face…” și pune sunetul altui animal. Câștigă cine strigă primul „Nu!”.",
                        cheie="Desen animat scurt cu sunetele animalelor de la fermă, pentru copii de 1–6 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#animaledelaferma", "#jocuripentrucopii", "#deseneanimate"],
                tags_yt=["#animaledelaferma", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["sunetele animalelor", "animale de la fermă", "cum face vaca", "cum face pisica", "animale pentru copii", "desene animate cu animale",
                         "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="The Cat Says MOO?! 🐮 Farm Animal Sounds Mixed Up #shorts",
                yt=["The voices got mixed up on the farm: the cat says moo, the dog says meow, and the cow has a tiny little bark. Shout \"No!\" every time the sound is wrong and say the right one yourself. At the end it's Blup's turn, and nobody saw that coming.",
                    "A game for home: say \"The cow says…\" and use another animal's sound. The first one to shout \"No!\" wins.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="This cat opens her mouth and a cow comes out.",
                        rezultat="The cat said moo and the whole farm went quiet.",
                        curiozitate="When the cat opens her mouth and a cow comes out.",
                        intreb="What does the cat at your house say? 🐱",
                        joc="A game for today: say \"The cow says…\" and use another animal's sound. The first one to shout \"No!\" wins.",
                        cheie="A short cartoon with farm animal sounds, for kids aged 1–6.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#animalsounds", "#farmanimals", "#kidscartoon"],
                tags_yt=["#animalsounds", "#farmanimals", "#kidscartoon"],
                yt_tags=["animal sounds", "farm animals for kids", "what does the cow say", "what does the cat say", "animals for toddlers", "funny animal sounds",
                         "cartoon for kids", "Blup"])},
    },
    "cea-mai-tare-jucarie": {
        "sha256": {"ro": "9c24b1dadf2033a234fc61c0230dcb34517d7833acef9c153a635ab21059d964", "en": "fe58a834480fd59bd158159452cbef56d6c89f02089b698b5b11633fbd82e5d2"},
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
                ig=dict(avertisment="Ai căutat jucăria perfectă o lună. El o vrea pe alta.",
                        rezultat="Cea mai bună jucărie din casă costă zero lei.",
                        curiozitate="Când îi iei cea mai tare jucărie și el vede cutia.",
                        intreb="Cu ce crezi că s-a jucat Blup toată dimineața? 🎁",
                        joc="Un joc pentru azi: întreabă-l pe cel mic ce poate fi cutia cea mare, o mașină, o casă sau o barcă.",
                        cheie="Desen animat scurt de Crăciun, pentru copii și părinți.",
                        motiv="Blup face o trăsnaie nouă în fiecare zi."),
                tags_ig=["#craciun", "#cadouri", "#deseneanimate"],
                tags_yt=["#craciun", "#deseneanimate", "#cadouri"],
                yt_tags=["desene animate de crăciun", "desene animate de craciun", "cadouri de crăciun", "jucării de crăciun", "robot pentru copii",
                         "desene animate pentru copii", "crăciun pentru copii", "Blup"]),
            "en": dict(
                title="When You Buy Them the Coolest Toy Ever 📦 Funny Christmas Cartoon with Blup #shorts",
                yt=["A robot that waves, lights up and even has an antenna! Blup says “Wow!”… and falls in love with the box.",
                    "A little game for Christmas morning: keep the biggest box and ask your little one what it could be. A car? A house? "
                    "A boat? Then make the sound together: vroom, vroom!",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="You spent a month finding the perfect toy. He picked another one.",
                        rezultat="The best toy in the house costs zero dollars.",
                        curiozitate="When you buy the coolest toy ever and they see the box.",
                        intreb="What do you think Blup played with all morning? 🎁",
                        joc="A little game for today: ask your little one what the biggest box could be, a car, a house or a boat.",
                        cheie="A short Christmas cartoon for kids and parents.",
                        motiv="Blup gets into something new every day."),
                tags_ig=["#christmasmorning", "#christmaswithkids", "#toddlerlife"],
                tags_yt=["#christmas", "#christmasmorning", "#kidsanimation"],
                yt_tags=["christmas cartoon for kids", "christmas presents", "funny christmas cartoon", "christmas for toddlers",
                         "robot for kids", "kids animation", "Blup"]),
        },
    },
    "cand-il-imbraci-de-iarna": {  # episod făcut doar pentru contul românesc
        "sha256": {},
        "sondaj": {"ro": ("Vreau la baie!", "Mi-e cald!", "Mi-e foame!", "Nu mai vreau afară!")},
        "objects": ["șosete", "pulover", "cizme", "geacă", "fular", "căciulă", "mănuși"],
        "secunde": 18.0,
        "de_la": "2026-12-30",
        "pana": "2027-03-01",  # hainele de iarnă, cât e iarnă
        "cover_ms": 14020,  # coperta: îmbrăcat tot, amândoi veseli
        "coperta_ms": 700,  # cu titlu: toată coada pe scară
        "texte": {
            "ro": dict(
                title="Când îl îmbraci de iarnă 🧦 Învățăm hainele cu Blup, desene animate #shorts",
                yt=["Hainele de iarnă stau la coadă pe scară: șosetele, puloverul, cizmele, geaca, fularul, căciula și mănușile. Fiecare își spune numele, apoi sare pe cel mic. "
                    "Când e, în sfârșit, gata de plecat, mai are ceva de spus.",
                    "Un joc pentru acasă: înainte să ieșiți, copilul spune numele hainei, iar tu i-o pui. Începeți cu șosetele, iar la sfârșit uitați-vă în oglindă: ce lipsește?",
                    kids_texts.WHY["ro"]],
                ig=dict(avertisment="Când l-ai îmbrăcat din cap până-n picioare și abia atunci îți spune.",
                        rezultat="Șapte haine în 13 secunde, apoi trei cuvinte care strică tot.",
                        curiozitate="E gata de plecat. Mai are un singur lucru de spus.",
                        intreb="Al tău ce spune când e, în sfârșit, îmbrăcat? 🧦",
                        joc="Un joc pentru azi: copilul spune numele hainei, tu i-o pui. Începeți cu șosetele.",
                        cheie="Desen animat scurt despre hainele de iarnă, pentru copii de 1–6 ani.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#hainedeiarna", "#deseneanimate", "#viatadeparinte"],
                tags_yt=["#hainedeiarna", "#deseneanimate", "#invatamprinjoaca"],
                yt_tags=["haine de iarnă pentru copii", "învățăm hainele", "vocabular pentru copii", "ne îmbrăcăm de iarnă", "desene animate de iarnă", "desene animate pentru copii",
                         "desene animate în română", "Blup"]),
        },
    },
    "zidul-cu-forme-2": {  # episod făcut doar pentru contul englez: același clip pe ambele conturi aproape nu e arătat a doua oară
        "sha256": {"en": "daf41e7e97b53f13c8c8dc9812a07f06bbe0bd4f20d8051755a267bca133e013"},
        "sondaj": {"en": ("A cloud", "A flower", "A house")},
        "objects": ["romb", "oval", "dreptunghi", "neon", "seară"],
        "secunde": 16.0,
        "de_la": "2026-12-29",  # din ziua asta e primul la rând
        "cover_ms": 14700,  # coperta: Blup umple exact gaura în forma lui
        "coperta_ms": 700,  # cu titlu: Blup zâmbește, cu rombul de neon în spate
        "texte": {
            "en": dict(
                title="Neon Shape Wall 💎 Learn Shapes with Blup: Diamond, Oval, Rectangle #shorts",
                yt=["It's evening in the arena, and the holes in the walls glow like neon: a diamond, an oval, a rectangle. Blup turns into each shape and "
                    "slips right through! Then comes a blank wall, with no shape at all… so he makes one of his own.",
                    "A game for today: look around the house for a diamond, an oval and a rectangle. A kite is a diamond, the door is a rectangle… what "
                    "did you find?",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="When the last wall is blank and it's already on its way.",
                        rezultat="Three neon shapes in 16 seconds, then one blank wall.",
                        curiozitate="The last wall has no shape. Blup goes through it anyway.",
                        intreb="Which shape should Blup turn into next? 💎",
                        joc="A game for today: find a diamond, an oval and a rectangle around the house.",
                        cheie="A short cartoon that helps kids ages 2 to 5 learn their shapes.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#learnshapes", "#toddlerlearning", "#kidsanimation"],
                tags_yt=["#shapes", "#kidsanimation", "#toddlers"],
                yt_tags=["shapes for kids", "learn shapes", "diamond oval rectangle", "shapes for toddlers", "preschool learning", "toddler cartoon",
                         "neon shapes", "Blup"]),
        },
    },
    "treaz-pana-la-miezul-noptii": {
        "sha256": {"ro": "2f30803be151486b2b8b4fdb2564f62d1ea1ea5c93a8f93f2d117be099c38446", "en": "586bbfdb998105ada7bfa2c4784d9a6aece8436e48c1ef8e980376ec09d89705"},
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
                ig=dict(avertisment="Dacă îl lași până la 12, doarme exact la artificii.",
                        rezultat="Blup a rezistat până la miezul nopții. Aproape.",
                        curiozitate="Când zice „nu mi-e somn!” la ora nouă.",
                        intreb="Cine adoarme primul la voi de Revelion? 🎆",
                        joc="Un truc pentru seara de Revelion: faceți numărătoarea inversă la ora opt. Cel mic are petrecerea lui, iar voi, un miez de noapte liniștit.",
                        cheie="Desen animat scurt de Revelion, pentru copii și părinți.",
                        motiv="Blup face o trăsnaie nouă în fiecare zi."),
                tags_ig=["#revelion", "#anulnou", "#deseneanimate"],
                tags_yt=["#revelion", "#deseneanimate", "#anulnou"],
                yt_tags=["desene animate de revelion", "revelion cu copii", "anul nou pentru copii", "numărătoarea inversă", "la mulți ani 2027",
                         "artificii pentru copii", "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="When You Let Them Stay Up Until Midnight 🎆 Funny New Year's Cartoon with Blup #shorts",
                yt=["Nine o'clock: “I'm not sleepy!” By half past eleven, Blup is holding both eyelids open. “Three! Two…” and… one?",
                    "A little trick for New Year's Eve: do the countdown at eight. Count down from ten together, make all the noise you want, "
                    "and everyone still gets to bed on time.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Let them stay up and they'll sleep right through the fireworks.",
                        rezultat="Blup made it to midnight. Almost.",
                        curiozitate="When they say “I'm not sleepy!” at nine o'clock.",
                        intreb="Who falls asleep first at your house on New Year's Eve? 🎆",
                        joc="A little trick for New Year's Eve: do the countdown at eight. Your little one gets the party, and you get a quiet midnight.",
                        cheie="A short New Year's cartoon for kids and parents.",
                        motiv="Blup gets into something new every day."),
                tags_ig=["#newyearseve", "#newyearwithkids", "#toddlerlife"],
                tags_yt=["#newyear", "#newyearseve", "#kidsanimation"],
                yt_tags=["new year cartoon for kids", "new years eve for kids", "countdown for kids", "funny new year cartoon", "new year 2027",
                         "fireworks for kids", "kids animation", "Blup"]),
        },
    },
    "si-a-pierdut-culoarea": {
        "sha256": {"ro": "ff39bc8b768c42c0f9f57b7c79b399c4d1ca207aadec1d9c0b8335a949469ee1",
                   "en": "de44498d57dee262376a8d6fdbeb86568975a905a757f205b74279f7289bd12b"},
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
                ig=dict(avertisment="Nu mirosi floarea asta. Lui Blup i-a zburat culoarea.",
                        rezultat="Alb ca laptele la început, roz la loc în cincisprezece secunde.",
                        curiozitate="Când strănuți atât de tare, că îți zboară culoarea.",
                        intreb="Ce culoare îl face pe Blup din nou roz? 🌼",
                        joc="Cum vă jucați: la semnul întrebării, cel mic ghicește culoarea. Apoi faceți roz și acasă, din iaurt alb și câteva fructe de zmeură strivite.",
                        cheie="Desen animat scurt pentru copii de 3–6 ani care învață culorile.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#culori", "#invatamculorile", "#deseneanimate"],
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
                ig=dict(avertisment="Don't smell this flower. Blup did, and lost his color.",
                        rezultat="White as milk at first, pink again in fifteen seconds.",
                        curiozitate="When you sneeze so hard that your color flies away.",
                        intreb="Which color turns Blup pink again? 🌼",
                        joc="How to play: at the question mark, your little one guesses the color. Then make pink at home with plain yogurt and a few mashed raspberries.",
                        cheie="A short cartoon for kids ages 3 to 6 who are learning colors.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#learncolors", "#colormixing", "#toddlerlearning"],
                tags_yt=["#learncolors", "#colormixing", "#toddlerlearning"],
                yt_tags=["white and red make pink", "what color makes pink", "mixing colors", "color mixing for kids", "learn colors",
                         "learn colors for toddlers", "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
    "care-e-contrariul": {
        "sha256": {"ro": "3cdcfae854db876fc556980d343fae70917515017b93f711c5092d069513e53b", "en": "226bc96cae94cf09d07dccd0e59947e382fb0f0f67591ced1285089213f901ec"},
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
                ig=dict(avertisment="Nu-i spune „da”. Contrariul e cuvântul lui preferat.",
                        rezultat="Patru contrarii în douăzeci de secunde, jucate cu tot corpul.",
                        curiozitate="Când îl întrebi care e contrariul lui „da”.",
                        intreb="Care e cuvântul preferat al celui mic? 🎈",
                        joc="Cum vă jucați: la semnul întrebării, cel mic spune contrariul înaintea lui Blup. Apoi jucați-le și voi, cu tot corpul: tu te faci mare, el se face mic.",
                        cheie="Desen animat scurt pentru copii de 3–6 ani care învață contrariile.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#contrarii", "#jocuripentrucopii", "#deseneanimate"],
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
                ig=dict(avertisment="Never tell him yes. You know what the opposite is.",
                        rezultat="Four opposites in twenty seconds, acted out with the whole body.",
                        curiozitate="When you ask a toddler what the opposite of yes is.",
                        intreb="What's your little one's favorite word these days? 🎈",
                        joc="How to play: at the question mark, your little one says the opposite before Blup does. Then act them out with your whole body: you get big, they get small.",
                        cheie="A short cartoon for kids ages 3 to 6 who are learning opposites.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#opposites", "#toddlerlearning", "#toddlerlife"],
                tags_yt=["#opposites", "#toddlerlearning", "#kidsanimation"],
                yt_tags=["opposites for kids", "what's the opposite", "learn opposites", "big and small", "hot and cold", "up and down",
                         "opposites for toddlers", "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
    "apara-l-10-secunde": {
        "sha256": {"ro": "15fabe68dfcb53157b9e31008154d76a1d0bff809a6ab190b3100630006f1f1b", "en": "3407b1028e3230919922c870e81227beff063dbc924855ab3bc4a544509b56fa"},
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
                ig=dict(avertisment="Nu ridica degetul până la zero. Norul abia așteaptă.",
                        rezultat="Degetul tău e umbrela lui Blup timp de zece secunde.",
                        curiozitate="Când degetul tău e singura lui umbrelă.",
                        intreb="Ce se întâmplă când ridici degetul? ☔",
                        joc="Cum vă jucați: cel mic ține degetul deasupra ecranului, fără să-l atingă, și spune culoarea înaintea lui Blup. Apoi numărați împreună, de la 10 la 1.",
                        cheie="Joc animat scurt pentru copii de 3–6 ani care învață culorile și numerele.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#culori", "#jocuripentrucopii", "#deseneanimate"],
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
                ig=dict(avertisment="Don't lift your finger before zero. The cloud is waiting.",
                        rezultat="Your finger is Blup's umbrella for ten seconds.",
                        curiozitate="When your finger is the only umbrella he's got.",
                        intreb="What happens when you lift your finger? ☔",
                        joc="How to play: your little one holds a finger above the screen, without touching it, and says the color before Blup does. Then count down together from 10 to 1.",
                        cheie="A short finger game for kids ages 3 to 6 who are learning colors and numbers.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#colors", "#toddlerlearning", "#toddlerlife"],
                tags_yt=["#colors", "#toddlerlearning", "#kidsanimation"],
                yt_tags=["put your finger here", "protect him for 10 seconds", "learn colors", "colors for toddlers", "count down from 10",
                         "raining balls", "interactive game for kids", "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
    "il-gasesti-pe-blup": {
        "sha256": {"ro": "1decb6288ded56b8f15582973f9530eaa77ebec57ee0f73521e67a7f59a25ac1",
                   "en": "70acc5d0bc77586c00cce49b3a84cc76a99084802067042673ac765ee2b31fd0"},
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
                ig=dict(avertisment="Dacă clipești, îl pierzi. Blup se ascunde printre fructe.",
                        rezultat="Patru ascunzători, trei fructe și un Blup care chicotește.",
                        curiozitate="Când se joacă de-a v-ați ascunselea, dar nu se poate abține din chicotit.",
                        intreb="Unde l-ai găsit cel mai greu? 🍓",
                        joc="Cum vă jucați: puneți pauză după ce se ascunde. Cel mic îl arată cu degetul și spune fructul: căpșună, portocală, pepene. Apoi vedeți dacă a ghicit.",
                        cheie="Joc animat scurt de atenție pentru copii de 2–5 ani, cu fructe.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#fructe", "#jocuripentrucopii", "#deseneanimate"],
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
                ig=dict(avertisment="Blink and you'll lose him. Blup is hiding in the fruit.",
                        rezultat="Four hiding spots, three fruits and one giggle that gives him away.",
                        curiozitate="When you play hide-and-seek but can't stop giggling.",
                        intreb="Which hiding spot fooled you the longest? 🍓",
                        joc="How to play: pause right after he hides. Your little one points at him and names the fruit: strawberry, orange, watermelon. Then press play and see if the guess was right.",
                        cheie="A short hide-and-seek game for kids ages 2 to 5, with fruit.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#hideandseek", "#toddlerlearning", "#toddlerlife"],
                tags_yt=["#hideandseek", "#toddlerlearning", "#kidsanimation"],
                yt_tags=["hide and seek", "can you find him", "find the hidden character", "fruits for toddlers", "learn fruits",
                         "hidden object game for kids", "funny cartoon for kids", "preschool", "Blup"]),
        },
    },
    "cati-sunt-in-pat": {
        "sha256": {"ro": "a96772cdacfdfd30177d29b3d84aab4beb3a094dd0e1f093adfeab1ddcc28c4d", "en": "97058061ea2e8417e816f123b6cb7949649be8e6c051f65bd363cb350922cee9"},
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
                ig=dict(avertisment="Nu aprinde lumina. În pat ar trebui să fie doar unul.",
                        rezultat="De la unu la zece în zece secunde, sărind în pat.",
                        curiozitate="Când îi spui „noapte bună” și închizi ușa.",
                        intreb="Câți ai numărat? 🌙",
                        joc="Cum vă jucați: numărați împreună, cu voce tare, la fiecare săritură. Apoi căutați-l pe al unsprezecelea: el chiar doarme, dar nu în pat.",
                        cheie="Desen animat scurt pentru copii de 2–5 ani care învață să numere până la 10.",
                        motiv="Blup are un joc nou în fiecare zi."),
                tags_ig=["#numere", "#jocuripentrucopii", "#deseneanimate"],
                tags_yt=["#numere", "#jocuripentrucopii", "#deseneanimate"],
                yt_tags=["numărăm până la 10", "numerele pentru copii", "învățăm numerele", "ora de culcare", "noapte bună",
                         "jocuri pentru copii", "desene animate pentru copii", "Blup"]),
            "en": dict(
                title="How Many in Bed? 🌙 Count to 10 with Blup! #shorts",
                yt=["It's bedtime, but nobody under this quilt is sleeping! One more pops out with every bounce, and Blup counts them from "
                    "1 to 10… until the door opens.",
                    "How to play: count out loud together on every bounce. Then look for number eleven: really asleep, just not in the bed.",
                    kids_texts.WHY["en"]],
                ig=dict(avertisment="Don't turn on the light. There should be one in that bed.",
                        rezultat="One to ten in ten seconds, jumping on the bed.",
                        curiozitate="When you say good night and close the door.",
                        intreb="How many did you count? 🌙",
                        joc="How to play: count out loud together on every bounce, all the way to 10. Then look for the one who is really sleeping, just not in the bed.",
                        cheie="A short cartoon for kids ages 2 to 5 who are learning to count to 10.",
                        motiv="Blup has a new game every day."),
                tags_ig=["#counting", "#toddlerlearning", "#toddlerlife"],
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


def texts(film: str, lang: str, tip: str = TIPURI[0]) -> dict:
    """Titlul și descrierile. Textul de Instagram și Facebook: ce învață copilul (kids_lectii), rândul de felul titlului de pe ecran,
    întrebarea (pe Instagram e și întrebarea sondajului), cum se joacă, apoi ce fel de clip e, cu cuvintele după care caută un
    părinte, și ce mai urmează.
    Muzica e a noastră (studio/kids_film_sound.py), deci fără rând de credit."""
    from . import kids_lectii
    x = dict(FILMS[film]["texte"][lang])
    r = x.pop("ig"); sus = [kids_lectii.rand(film, lang), r[tip], r["intreb"]]
    return kids_texts.pack(**x, ig=["\n".join(s for s in sus if s), r["joc"], f"{r['cheie']} {r['motiv']}"], credit="")


def limbi(film: str) -> tuple[str, ...]:
    """Limbile în care există filmul. Un episod nou se face pentru un singur cont (docs/KNOWHOW.md, 28 dec.), deci are textele, vocea și
    coperta doar în limba lui."""
    return tuple(lg for lg in ("ro", "en") if lg in FILMS[film]["texte"])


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
    Un film cu ziua lui („de_la”) trece înaintea celorlalte cât e de sezon: cel cu cadourile iese în dimineața de Crăciun, nu când îi vine rândul.
    Întâi cele care lipsesc pe Instagram sau Facebook: unul rămas în urmă doar pe YouTube (acolo a ieșit atunci clipul lung)
    nu ține ocupat locul zilei de pe celelalte."""
    done = {(p.get("lang"), p.get("platform"), (p.get("choices") or {}).get("film")) for p in posts if p.get("ok") and p.get("id") != "dry-run"}
    out: dict[str, tuple[str, list[str]]] = {}
    for lang, plats in plan.items():
        lipsa = [(film, miss) for film in sorted(FILMS, key=lambda f: not FILMS[f].get("de_la")) if ready(film, lang) and in_season(film, lang, now)
                 and (miss := [pl for pl in plats if (lang, pl, film) not in done])]
        if lipsa:
            out[lang] = next((x for x in lipsa if {"instagram", "facebook"} & set(x[1])), lipsa[0])
    return out


def _postate(posts: list[dict], lang: str | None = None, film: str | None = None, plat: str | None = None) -> list[dict]:
    """Postările reușite ale filmelor, după limbă, film și platformă."""
    return [p for p in posts if p.get("ok") and p.get("id") != "dry-run" and (p.get("choices") or {}).get("film")
            and (lang is None or p.get("lang") == lang) and (film is None or p["choices"]["film"] == film) and (plat is None or p.get("platform") == plat)]


def vizualizari(p: dict, masuri: dict, varsta: str = "at6") -> int | None:
    """Vizualizările unei postări la 6 ore (sau la 48, `at48`), dacă a fost măsurată atunci."""
    return ((masuri.get(f"{p['platform']}:{p.get('id')}") or {}).get(varsta) or {}).get("views")


def proba_titlului(posts: list[dict], masuri: dict) -> dict[str, list[float]]:
    """Din proba titlului, pe Instagram: cât la sută trec mai departe în primele 3 secunde, la 6 ore, cu titlu și fără."""
    out: dict[str, list[float]] = {"cu titlu": [], CURAT: []}
    for p in _postate(posts, plat="instagram"):
        sk = ((masuri.get(f"instagram:{p.get('id')}") or {}).get("at6") or {}).get("skip_rate")
        if sk is not None and p["time"] >= PROBA_DIN and not p["choices"].get("reluare"):
            out[CURAT if p["choices"].get("ecran") == CURAT else "cu titlu"].append(sk)
    return out


def cu_titlu(film: str, lang: str, posts: list[dict], masuri: dict | None = None, alt: str | None = None) -> bool:
    """Primește filmul titlul mare la început? Primele cinci postări cu titlu au pierdut în 3 secunde mai mulți oameni decât primele
    cinci fără (58% față de 36%), dar difereau și filmul, și limba, și ora. De aceea fiecare film nou iese acum în ambele feluri: cu
    titlu într-o limbă, fără în cealaltă, pe rând. După `PROBA_CATE` măsurate de fiecare fel, două din trei filme noi primesc felul la
    care trec mai departe mai puțini."""
    noi = [p for p in _postate(posts) if p["time"] >= PROBA_DIN and not p["choices"].get("reluare") and p["choices"].get("ecran") in (*TIPURI, CURAT)]
    aici = [p for p in noi if p["lang"] == lang]
    if (deja := [p["choices"]["ecran"] for p in aici if p["choices"]["film"] == film]):
        return deja[-1] != CURAT  # același clip pe toate platformele limbii
    m, feluri = proba_titlului(posts, masuri or {}), {p["choices"]["film"]: p["choices"]["ecran"] for p in sorted(aici, key=lambda p: p["time"])}
    if min(len(v) for v in m.values()) >= PROBA_CATE:
        mai_bun = median(m["cu titlu"]) < median(m[CURAT])
        return mai_bun if len(feluri) % 3 else not mai_bun
    if (dincolo := [alt] if alt else [p["choices"]["ecran"] for p in noi if p["choices"]["film"] == film]):
        return dincolo[-1] == CURAT
    return bool(feluri) and list(feluri.values())[-1] == CURAT


def scor_tipuri(posts: list[dict], masuri: dict) -> dict[str, tuple[int, float]]:
    """Fiecare fel de titlu: la câte postări de Instagram e măsurat și de câte ori peste mijlocul filmelor din aceeași limbă ajung
    vizualizările lui la 6 ore (mediana)."""
    out: dict[str, list[float]] = {}
    for lang in ("ro", "en"):
        rows = [(p["choices"].get("ecran"), v) for p in _postate(posts, lang, plat="instagram") if (v := vizualizari(p, masuri))]
        if len(rows) >= 3:
            mij = median(v for _, v in rows)
            for t, v in rows:
                if t in TIPURI:
                    out.setdefault(t, []).append(v / mij)
    return {t: (len(x), median(x)) for t, x in out.items()}


def alege_tip(film: str, lang: str, posts: list[dict], masuri: dict | None = None, alt: str | None = None) -> str:
    """Titlul primei postări. Dacă filmul a ieșit deja pe o platformă, rămâne titlul de acolo. Altfel, felul folosit cel mai rar în
    limba asta (la egalitate, altul decât în cealaltă limbă: `alt`, dacă iese în aceeași rulare). După ce fiecare fel are cel puțin
    patru postări măsurate, două din trei filme noi primesc felul care aduce cele mai multe vizualizări."""
    fel = lambda p: p["choices"].get("rand") or p["choices"].get("ecran")  # noqa: E731 — fără titlu, felul rămâne la primul rând din text
    prime = [p for p in _postate(posts, lang) if fel(p) in TIPURI and not p["choices"].get("reluare")]
    if (deja := [fel(p) for p in prime if p["choices"]["film"] == film]):
        return deja[-1]
    folosite = [t for _, t in {(p["choices"]["film"], fel(p)) for p in prime}]
    scor = scor_tipuri(posts, masuri or {})
    if len(folosite) % 3 and all(scor.get(t, (0, 0))[0] >= 4 for t in TIPURI):
        return max(TIPURI, key=lambda t: scor[t][1])
    celalalt = {alt} | {fel(p) for p in _postate(posts, "en" if lang == "ro" else "ro", film)}
    ordine = TIPURI if lang == "ro" else TIPURI[1:] + TIPURI[:1]
    return min(ordine, key=lambda t: (folosite.count(t), t in celalalt, ordine.index(t)))


def reluarile_merg(posts: list[dict], masuri: dict, lang: str) -> bool:
    """Reluările se opresc singure dacă, după patru măsurate, au sub 40% din vizualizările primelor postări la aceeași vârstă."""
    ig = [(bool(p["choices"].get("reluare")), v) for p in _postate(posts, lang, plat="instagram") if (v := vizualizari(p, masuri)) is not None]
    a, b = [v for r, v in ig if not r], [v for r, v in ig if r]
    return len(b) < 4 or not a or median(b) >= .4 * median(a)


def reluari(plan: dict[str, list[str]], posts: list[dict], masuri: dict, now: dt.datetime | None = None) -> dict[str, tuple[str, str]]:
    """Același film cu alt titlu, doar pe Instagram, când nu mai e niciun film nou de pus acolo: întâi filmul care a adus cele mai
    multe vizualizări, cu un titlu pe care nu l-a avut, la cel puțin 24 de ore de la ultima lui postare. {limba: (film, titlul)}."""
    now = now or dt.datetime.now(dt.timezone.utc)
    out: dict[str, tuple[str, str]] = {}
    for lang, plats in plan.items():
        if "instagram" not in plats or pending({lang: ["instagram"]}, posts, now) or not reluarile_merg(posts, masuri, lang):
            continue
        zi = lambda t, lang=lang: t.astimezone(ZoneInfo(FUS[lang])).date()  # noqa: E731
        azi = [p for p in _postate(posts, lang, plat="instagram") if p["choices"].get("reluare") and zi(dt.datetime.fromisoformat(p["time"])) == zi(now)]
        if len(azi) >= RELUARI_PE_ZI:
            continue
        alese = []
        for film in FILMS:
            ale_lui = _postate(posts, lang, film, "instagram")
            ramase = [t for t in TIPURI if t not in {p["choices"].get("ecran") for p in ale_lui}]
            if not (ale_lui and ramase and ready(film, lang) and in_season(film, lang, now)):
                continue
            if now - max(dt.datetime.fromisoformat(p["time"]) for p in ale_lui) < dt.timedelta(hours=24):
                continue
            alese.append((max([vizualizari(p, masuri) or 0 for p in ale_lui]), film, ramase))
        if alese:
            _, film, ramase = max(alese, key=lambda x: x[0])
            rar = [p["choices"].get("ecran") for p in _postate(posts, lang, plat="instagram")]
            out[lang] = (film, min(ramase, key=rar.count))
    return out


def fetch(film: str, lang: str) -> Path:
    """Fișierul filmului, cu amprenta verificată: se postează doar clipul verificat cadru cu cadru."""
    p = FILES / f"{film}-{lang}.mp4"
    want, got = FILMS[film]["sha256"][lang], hashlib.sha256(p.read_bytes()).hexdigest()
    if got != want:
        raise RuntimeError(f"{p.name}: fișierul nu e cel verificat ({got[:12]}, așteptat {want[:12]})")
    return p


def _episod(film: str, lang: str, tip: str, reluare: bool = False, titlu: bool = True) -> dict:
    """Un clip de postat: filmul verificat, cu numele lecției și titlul mare puse peste primele două secunde (cele fără titlu din probă au
    doar lecția), plus ceasul de ghicit la filmele cu întrebare. Dacă nu se pot pune, filmul iese fără ele (primul rând din text rămâne)."""
    from . import kids_carlige, kids_ceas, kids_lectii
    src, ch = fetch(film, lang), {"format": "film", "film": film, "ecran": tip, **({"reluare": True} if reluare else {})}
    fel, clip, ms = tip if titlu else CURAT, src, FILMS[film].get("cover_ms")
    if not titlu:
        ch |= {"ecran": CURAT, "rand": tip}
    try:
        if titlu or kids_lectii.are(film) or kids_ceas.are(film):
            kids_match.OUT.mkdir(parents=True, exist_ok=True)
            clip = kids_carlige.compune(src, film, lang, fel, kids_match.OUT / f"{film}-{lang}-{fel}.mp4")
        if titlu:
            ms = FILMS[film].get("coperta_ms", COPERTA_MS)
        if kids_lectii.are(film):
            ch["lectie"] = kids_lectii.FILM[film][0]
        if kids_ceas.are(film):
            ch["ceas"] = True
    except Exception as e:  # noqa: BLE001 — un scris care nu se poate pune nu oprește postarea
        print(f"[{lang}] {film}: scrisul de la început nu s-a putut pune ({type(e).__name__}: {str(e)[:200]}); clipul iese fără el")
        clip, ch["ecran"] = src, "fara" if titlu else CURAT
    return {"file": str(clip), "lang": lang, "episode": f"film-{film}", **texts(film, lang, tip), "objects": FILMS[film]["objects"], "music": "proprie", "cover_ms": ms,
            "sondaj": FILMS[film].get("sondaj", {}).get(lang), "choices": ch, "vesnic": not FILMS[film].get("pana"),
            **({"platforms": ["instagram"]} if reluare else {"number": kids_match.episode_number(lang, "film", SERIES)})}


def make(todo: dict[str, tuple[str, list[str]]], posts: list[dict] = (), masuri: dict | None = None) -> list[dict]:
    """Episoadele de postat (aceeași formă ca la celelalte formate), trecute și în istoric."""
    hist = json.loads(STATE.read_text()) if STATE.exists() else {"used": [], "episodes": []}
    res: list[dict] = []
    for lang, (film, _) in todo.items():
        alt = next((m["choices"] for m in res if m["choices"]["film"] == film), {})
        m = _episod(film, lang, alege_tip(film, lang, list(posts), masuri, alt.get("rand") or alt.get("ecran")), titlu=cu_titlu(film, lang, list(posts), masuri, alt.get("ecran")))
        res.append(m)
        old = next((e for e in hist["episodes"] if e["id"] == m["episode"]), None)
        if old:
            old["langs"] = sorted({*old.get("langs", []), lang})
        else:
            hist["episodes"].append({"id": m["episode"], "format": "film", "series": SERIES, "film": film, "langs": [lang], "objects": FILMS[film]["objects"],
                                     "choices": {"format": "film", "film": film}, "time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    return res


def make_reluari(alese: dict[str, tuple[str, str]]) -> list[dict]:
    """Reluările alese de `reluari`: filmul e deja în istoric, deci nu-l mai trecem o dată."""
    return [_episod(film, lang, tip, reluare=True) for lang, (film, tip) in alese.items()]


if __name__ == "__main__":
    for film_ in FILMS:
        for lang_ in limbi(film_):
            if ready(film_, lang_):
                f_ = fetch(film_, lang_)
                print(film_, lang_, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate:format=duration,size",
                                                    "-of", "csv=p=0", str(f_)], capture_output=True, text=True).stdout.split())
            else:
                print(film_, lang_, "nu e gata")
    sys.exit(0)
