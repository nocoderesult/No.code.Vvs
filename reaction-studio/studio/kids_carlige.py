"""Ce scrie pe ecran în fiecare film: titlul mare, vorbele care vin după el și ultima vorbă, neterminată, care se leagă de titlu.

Același clip poate ieși cu trei titluri, iar rezultatele aleg:
- „avertisment”: ce nu trebuie să faci sau ce pierzi („NU APRINDE LUMINA!”);
- „rezultat”: ce primești, cu cifra adevărată din clip („3 CULORI ÎN 15 SECUNDE”);
- „curiozitate”: întrebarea la care răspunde clipul („CÂȚI ÎNCAP ÎN PAT?”).
Titlul are cel mult cinci-șase cuvinte, e pe ecran din primul cadru și nu acoperă fața lui Blup. Tot ce promite se întâmplă în clip.

Filmul gata (filme/*.mp4) are vorbele, dar nu are titlul: el se pune la postare, după felul ales (compune), așa că un titlu nou
nu cere altă randare. Cum arată literele: kids_scris.py.

  python -m studio.kids_carlige gata SURSE.json OUT [film…]              # filmele gata, din randările curate, cu sunetul pe care îl au
  python -m studio.kids_carlige foaie OUT.jpg FILM.mp4 film ro|en [tip]  # 24 de cadre din filmul compus, pe o foaie
  python -m studio.kids_carlige compune FILM.mp4 film ro|en tip OUT.mp4"""
from __future__ import annotations

import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image

from . import kids_ceas as ceas
from . import kids_lectii as lectii
from . import kids_scris as T

ROOT = Path(__file__).resolve().parent.parent
TIPURI = ("avertisment", "rezultat", "curiozitate")
W, H, FPS = T.W, T.H, T.FPS

# y = mijlocul titlului (sub fața lui Blup sau deasupra ei); pana = cadrul în care pleacă; yv = mijlocul vorbelor;
# capat = cadrul din care apare ultima vorbă (0: filmul are deja una, rostită); n = câte cadre are filmul
FILM = {
    "toboganul-culorilor": {"modul": "make", "n": 468, "y": 1440, "pana": 43, "yv": 385, "capat": 0},
    "ce-culoare-iese": {"modul": "amestec", "n": 480, "y": 400, "pana": 48, "yv": 566, "capat": 0},
    "impodobim-bradul": {"modul": "brad", "n": 444, "y": 560, "pana": 48, "yv": 545, "capat": 428},
    "cadourile-abia-maine": {"modul": "cadou", "n": 456, "y": 540, "pana": 48, "yv": 525, "capat": 436},
    "trei-oite": {"modul": "trei", "n": 240, "y": 1395, "pana": 44, "yv": 1452, "capat": 222},
    "numara-oile": {"modul": "oite", "n": 384, "y": 1395, "pana": 44, "yv": 560, "capat": 364},
    "nu-vreau-la-baie": {"modul": "cada", "n": 408, "y": 480, "pana": 44, "yv": 1410, "capat": 0},
    "zidul-cu-forme": {"modul": "zid", "n": 384, "y": 400, "pana": 43, "yv": 1530, "capat": 364},
    "zidul-cu-forme-2": {"modul": "zid2", "n": 384, "y": 400, "pana": 43, "yv": 1530, "capat": 366, "cul": "galben"},
    "cand-il-imbraci-de-iarna": {"modul": "imbraca", "n": 432, "y": 372, "pana": 35, "yv": 355, "capat": 0},  # sus: fețele hainelor stau pe scară, de la 470 în jos
    "nu-l-trezi-pe-blup": {"modul": "trezi", "n": 408, "y": 1470, "pana": 43, "yv": 1530, "capat": 388},
    "nu-clipi": {"modul": "clipit", "n": 408, "y": 470, "pana": 43, "yv": 1590, "capat": 388},
    "cand-se-opreste-muzica": {"modul": "dans", "n": 408, "y": 370, "pana": 43, "yv": 1590, "capat": 392},
    "cine-a-mancat-capsuna": {"modul": "cine", "n": 468, "y": 470, "pana": 46, "yv": 1560, "capat": 447},
    "nu-lasa-turnul-sa-cada": {"modul": "turn", "n": 468, "y": 430, "pana": 46, "yv": 1630, "capat": 448, "yc": 1630},  # vorba neterminată stă jos: sus e vârful turnului
    "nu-i-lasa-sa-se-imbratiseze": {"modul": "strans", "n": 432, "y": 430, "pana": 46, "yv": 1615, "capat": 410, "yc": 1615},
    "cine-e-la-usa": {"modul": "usa", "n": 480, "y": 430, "pana": 43, "yv": 355, "capat": 0},  # vorbele stau sus: fețele sunt jos, iar geamul la mijloc
    "pisica-face-muu": {"modul": "sunete", "n": 480, "y": 430, "pana": 46, "yv": 1560, "capat": 0, "cul": "galben"},  # a doua linie galbenă: șura e roșie
    "cea-mai-tare-jucarie": {"modul": "jucarie", "n": 456, "y": 500, "pana": 48, "yv": 480, "capat": 436},
    "treaz-pana-la-miezul-noptii": {"modul": "revelion", "n": 456, "y": 490, "pana": 40, "yv": 470, "capat": 436},
    "si-a-pierdut-culoarea": {"modul": "stranut", "n": 480, "y": 1400, "pana": 38, "yv": 566, "capat": 0},
    "care-e-contrariul": {"modul": "contrarii", "n": 528, "y": 1390, "pana": 40, "yv": 566, "capat": 510},
    "apara-l-10-secunde": {"modul": "ploaie", "n": 480, "y": 400, "pana": 56, "yv": 400, "capat": 0},
    "il-gasesti-pe-blup": {"modul": "ascuns", "n": 432, "y": 1290, "pana": 40, "yv": 452, "capat": 414, "cul": "galben"},
    "cati-sunt-in-pat": {"modul": "pat", "n": 384, "y": 1330, "pana": 44, "yv": 552, "capat": 364},
}

ECRAN: dict[str, dict[str, dict[str, tuple[str, str]]]] = {
    "toboganul-culorilor": {
        "ro": {"avertisment": ("NU CLIPI!", "SE SCHIMBĂ!"), "rezultat": ("3 CULORI ÎN", "15 SECUNDE"), "curiozitate": ("CE CULOARE", "IESE ACUM?")},
        "en": {"avertisment": ("DON'T BLINK!", "HE CHANGES!"), "rezultat": ("3 COLORS IN", "15 SECONDS"), "curiozitate": ("WHAT COLOR", "COMES OUT?")}},
    "ce-culoare-iese": {
        "ro": {"avertisment": ("NU AMESTECA", "ÎN BURTĂ!"), "rezultat": ("2 CULORI FAC", "UNA NOUĂ"), "curiozitate": ("ROȘU + GALBEN", "= CE IESE?")},
        "en": {"avertisment": ("DON'T MIX", "IN YOUR BELLY!"), "rezultat": ("2 COLORS MAKE", "A NEW ONE"), "curiozitate": ("RED + YELLOW", "= WHAT?")}},
    "impodobim-bradul": {
        "ro": {"avertisment": ("NU-L LĂSA", "LA BRAD!"), "rezultat": ("BRAD GATA ÎN", "18 SECUNDE"), "curiozitate": ("CINE AJUNGE", "ÎN VÂRF?")},
        "en": {"avertisment": ("KEEP HIM OFF", "THE TREE!"), "rezultat": ("TREE DONE IN", "18 SECONDS"), "curiozitate": ("WHO ENDS UP", "ON TOP?")}},
    "cadourile-abia-maine": {
        "ro": {"avertisment": ("NU-L LĂSA", "CU CADOUL!"), "rezultat": ("A REZISTAT", "3 SECUNDE"), "curiozitate": ("CE E ÎN", "CUTIE?")},
        "en": {"avertisment": ("HIDE THE", "PRESENTS!"), "rezultat": ("HE LASTED", "3 SECONDS"), "curiozitate": ("WHAT'S IN", "THE BOX?")}},
    "trei-oite": {
        "ro": {"avertisment": ("NU NUMĂRA", "OIȚE CU EL!"), "rezultat": ("TREI OIȚE", "ȘI GATA!"), "curiozitate": ("CÂTE OIȚE", "REZISTĂ?")},
        "en": {"avertisment": ("DON'T LET HIM", "COUNT SHEEP!"), "rezultat": ("3 SHEEP AND", "HE'S OUT!"), "curiozitate": ("HOW LONG", "WILL HE LAST?")}},
    "numara-oile": {
        "ro": {"avertisment": ("NU ADORMI", "ÎNAINTEA LUI!"), "rezultat": ("ADORMIT ÎN", "4 OIȚE"), "curiozitate": ("CINE ADOARME", "PRIMUL?")},
        "en": {"avertisment": ("DON'T DOZE OFF", "BEFORE HIM!"), "rezultat": ("ASLEEP IN", "4 SHEEP"), "curiozitate": ("WHO FALLS", "ASLEEP FIRST?")}},
    "nu-vreau-la-baie": {
        "ro": {"avertisment": ("NU-I SPUNE", "GATA BAIA!"), "rezultat": ("A CRESCUT", "CÂT CADA!"), "curiozitate": ("CUM ÎL BAGI", "LA BAIE?")},
        "en": {"avertisment": ("DON'T END", "BATH TIME!"), "rezultat": ("HE GREW AS BIG", "AS THE TUB!"), "curiozitate": ("HOW TO GET HIM", "IN THE BATH")}},
    "zidul-cu-forme": {
        "ro": {"avertisment": ("NU SPUNE", "CERC!"), "rezultat": ("3 FORME,", "APOI BUF!"), "curiozitate": ("TRECE PRIN", "TOATE?")},
        "en": {"avertisment": ("DON'T SAY", "CIRCLE!"), "rezultat": ("3 SHAPES,", "THEN SPLAT!"), "curiozitate": ("CAN HE FIT", "THEM ALL?")}},
    "zidul-cu-forme-2": {
        "en": {"avertisment": ("WATCH OUT FOR", "THE LAST WALL!"), "rezultat": ("3 SHAPES,", "1 SURPRISE!"), "curiozitate": ("WHAT SHAPE IS", "THE LAST ONE?")}},
    "cand-il-imbraci-de-iarna": {
        "ro": {"avertisment": ("NU-L ÎMBRĂCA", "ÎNCĂ!"), "rezultat": ("ÎMBRĂCAT ÎN", "13 SECUNDE!"), "curiozitate": ("CE ZICE CÂND", "E GATA?")}},
    "nu-l-trezi-pe-blup": {
        "ro": {"avertisment": ("NU-L TREZI", "PE BLUP!"), "rezultat": ("L-A PICTAT", "ÎN SOMN!"), "curiozitate": ("CE PĂȚEȘTI", "CÂND DORMI?")},
        "en": {"avertisment": ("DON'T WAKE", "HIM UP!"), "rezultat": ("HE GOT PAINTED", "IN HIS SLEEP!"), "curiozitate": ("WHAT IF YOU", "FALL ASLEEP?")}},
    "cand-se-opreste-muzica": {
        "ro": {"avertisment": ("NU TE MIȘCA", "LA STOP!"), "rezultat": ("STOP MUZICA,", "ALTĂ CULOARE!"), "curiozitate": ("CE CULOARE", "SE FACE?")},
        "en": {"avertisment": ("DON'T MOVE", "WHEN IT STOPS!"), "rezultat": ("MUSIC STOPS,", "NEW COLOR!"), "curiozitate": ("WHAT COLOR", "WILL HE TURN?")}},
    "nu-clipi": {
        "ro": {"avertisment": ("NU CLIPI", "PÂNĂ LA 10!"), "rezultat": ("N-A CLIPIT", "DELOC!"), "curiozitate": ("DE CE NU", "CLIPEȘTE?")},
        "en": {"avertisment": ("DON'T BLINK", "UNTIL 10!"), "rezultat": ("HE NEVER", "BLINKED!"), "curiozitate": ("WHY WON'T", "HE BLINK?")}},
    "cine-a-mancat-capsuna": {
        "ro": {"avertisment": ("UITĂ-TE BINE,", "DISPARE CEVA!"), "rezultat": ("MINCIUNA SE", "VEDE ÎN BURTĂ!"), "curiozitate": ("CINE A MÂNCAT", "CĂPȘUNA?")},
        "en": {"avertisment": ("LOOK CLOSELY,", "ONE VANISHES!"), "rezultat": ("THE LIE SHOWS", "IN HIS BELLY!"), "curiozitate": ("WHO ATE THE", "STRAWBERRY?")}},
    "nu-lasa-turnul-sa-cada": {
        "ro": {"avertisment": ("NU LĂSA TURNUL", "SĂ CADĂ!"), "rezultat": ("7 CULORI,", "UN SINGUR TURN!"), "curiozitate": ("CINE DĂRÂMĂ", "TURNUL?")},
        "en": {"avertisment": ("DON'T LET THE", "TOWER FALL!"), "rezultat": ("7 COLORS,", "ONE TOWER!"), "curiozitate": ("WHO KNOCKS", "IT DOWN?")}},
    "nu-i-lasa-sa-se-imbratiseze": {
        "ro": {"avertisment": ("NU-I LĂSA SĂ SE", "ÎMBRĂȚIȘEZE!"), "rezultat": ("2 ÎMBRĂȚIȘĂRI,", "2 CULORI NOI"), "curiozitate": ("LA FINAL,", "CARE E BLUP?")},
        "en": {"avertisment": ("DON'T LET", "THEM HUG!"), "rezultat": ("2 HUGS,", "2 NEW COLORS"), "curiozitate": ("AT THE END,", "WHO IS BLUP?")}},
    "cine-e-la-usa": {
        "ro": {"avertisment": ("NU DESCHIDE", "UȘA ÎNCĂ!"), "rezultat": ("BLUP RĂMÂNE", "PE DINAFARĂ!"), "curiozitate": ("CIOC-CIOC!", "CINE E?")},
        "en": {"avertisment": ("DON'T OPEN", "IT YET!"), "rezultat": ("BLUP GETS", "LOCKED OUT!"), "curiozitate": ("KNOCK KNOCK!", "WHO'S THERE?")}},
    "pisica-face-muu": {
        "ro": {"avertisment": ("NU O CREDE", "PE PISICĂ!"), "rezultat": ("PISICA FACE", "MUUU?!"), "curiozitate": ("CUM FACE", "PISICA?")},
        "en": {"avertisment": ("DON'T TRUST", "THIS CAT!"), "rezultat": ("THE CAT SAYS", "MOOO?!"), "curiozitate": ("WHAT DOES", "THE CAT SAY?")}},
    "cea-mai-tare-jucarie": {
        "ro": {"avertisment": ("AI DAT BANII", "DEGEABA!"), "rezultat": ("JUCĂRIA DE", "0 LEI"), "curiozitate": ("CU CE SE", "JOACĂ?")},
        "en": {"avertisment": ("YOU WASTED", "YOUR MONEY!"), "rezultat": ("BEST TOY EVER:", "$0"), "curiozitate": ("WHAT WILL HE", "PLAY WITH?")}},
    "treaz-pana-la-miezul-noptii": {
        "ro": {"avertisment": ("NU-L LĂSA", "PÂNĂ LA 12!"), "rezultat": ("A REZISTAT.", "APROAPE."), "curiozitate": ("REZISTĂ", "PÂNĂ LA 12?")},
        "en": {"avertisment": ("DON'T PROMISE", "MIDNIGHT!"), "rezultat": ("HE MADE IT.", "ALMOST."), "curiozitate": ("WILL HE MAKE", "IT TO 12?")}},
    "si-a-pierdut-culoarea": {
        "ro": {"avertisment": ("NU MIROSI", "FLOAREA!"), "rezultat": ("DIN ALB,", "DIN NOU ROZ"), "curiozitate": ("UNDE A FUGIT", "CULOAREA?")},
        "en": {"avertisment": ("DON'T SMELL", "THAT FLOWER!"), "rezultat": ("FROM WHITE", "BACK TO PINK"), "curiozitate": ("WHERE DID HIS", "COLOR GO?")}},
    "care-e-contrariul": {
        "ro": {"avertisment": ("NU-I SPUNE", "DA!"), "rezultat": ("ÎNVAȚĂ", "4 CONTRARII"), "curiozitate": ("GHICEȘTI", "ULTIMUL?")},
        "en": {"avertisment": ("NEVER TELL HIM", "YES!"), "rezultat": ("LEARN 4", "OPPOSITES"), "curiozitate": ("CAN YOU GUESS", "THE LAST ONE?")}},
    "apara-l-10-secunde": {
        "ro": {"avertisment": ("NU RIDICA", "DEGETUL!"), "rezultat": ("DEGETUL TĂU:", "UMBRELA LUI"), "curiozitate": ("REZIȘTI", "10 SECUNDE?")},
        "en": {"avertisment": ("DON'T LIFT", "YOUR FINGER!"), "rezultat": ("YOUR FINGER:", "HIS UMBRELLA"), "curiozitate": ("CAN YOU HOLD", "10 SECONDS?")}},
    "il-gasesti-pe-blup": {
        "ro": {"avertisment": ("NU CLIPI,", "ÎL PIERZI!"), "rezultat": ("GĂSEȘTE-L", "DE 4 ORI"), "curiozitate": ("UNDE S-A", "ASCUNS?")},
        "en": {"avertisment": ("DON'T BLINK,", "YOU'LL LOSE HIM!"), "rezultat": ("FIND HIM", "4 TIMES"), "curiozitate": ("WHERE DID", "HE HIDE?")}},
    "cati-sunt-in-pat": {
        "ro": {"avertisment": ("NU APRINDE", "LUMINA!"), "rezultat": ("NUMĂRĂ", "PÂNĂ LA 10"), "curiozitate": ("CÂȚI ÎNCAP", "ÎN PAT?")},
        "en": {"avertisment": ("DON'T TURN ON", "THE LIGHT!"), "rezultat": ("COUNT TO 10", "IN BED"), "curiozitate": ("HOW MANY FIT", "IN ONE BED?")}},
}

# Vorbele de după titlu: (de la cadrul, până la cadrul, text, fel[, y]) sau, pentru ce spune Blup, („vocea”, setul, replica, cadrul,
# "bucăți|despărțite", (felul fiecăreia)[, y]): timpii lor se iau din voce. Albul duce fraza, culoarea e cuvântul care contează.
VORBE: dict[str, dict[str, tuple]] = {
    "toboganul-culorilor": {
        "ro": ((44, 60, "IUHUU!", "galben", 1440), ("vocea", "culori", "wow", 331, "UAU!", ("albastru",)), (446, 468, "ÎNCĂ O DATĂ!", "galben")),
        "en": ((44, 60, "WHEEE!", "galben", 1440), ("vocea", "culori", "wow", 331, "WOW!", ("albastru",)), (446, 468, "AGAIN!", "galben"))},
    "ce-culoare-iese": {
        "ro": (("vocea", "amestec", "andyellow", 66, "ȘI GALBEN!", ("galben",)), ("vocea", "amestec", "ask", 89, "CE CULOARE|IESE?", ("alb", "rosu")), ("vocea", "amestec", "yb", 170, "GALBEN|ȘI ALBASTRU!", ("galben", "albastru")),
               ("vocea", "amestec", "guess", 236, "GHICEȘTI?", ("rosu",)), ("vocea", "amestec", "br", 328, "ALBASTRU|ȘI ROȘU!", ("albastru", "rosu")), (453, 480, "HOPA!", "galben", 400)),
        "en": (("vocea", "amestec", "andyellow", 66, "AND YELLOW!", ("galben",)), ("vocea", "amestec", "ask", 89, "WHAT COLOR|DOES IT MAKE?", ("alb", "rosu")), ("vocea", "amestec", "yb", 170, "YELLOW|AND BLUE!", ("galben", "albastru")),
               ("vocea", "amestec", "guess", 236, "CAN YOU|GUESS?", ("alb", "rosu")), ("vocea", "amestec", "br", 328, "BLUE|AND RED!", ("albastru", "rosu")), (453, 480, "OOPS!", "galben", 400))},
    "impodobim-bradul": {
        "ro": ((49, 58, "TOATE", "alb"), (58, 69, "PE ACEEAȘI", "alb"), (69, 101, "CREANGĂ", "galben"), (104, 117, "ȘI ACUM", "alb"), (117, 147, "STEAUA", "galben"), ("vocea", "brad", "gata", 175, "GATA!", ("verde",)), (206, 217, "CEVA", "alb"), (217, 233, "SCÂRȚÂIE…", "alb"),
               ("vocea", "brad", "opa", 234, "OPA!", ("galben",)), (253, 274, "ZBANG!", "galben"), (314, 331, "TOATE", "alb"), (331, 358, "PE EL", "galben"), (376, 387, "ACUM", "alb"), (387, 397, "EL E", "alb"), (397, 409, "BRADUL", "verde"), (409, 428, "TA-DAA!", "galben")),
        "en": ((49, 58, "ALL OF THEM", "alb"), (58, 69, "ON ONE", "alb"), (69, 101, "BRANCH", "galben"), (104, 117, "AND NOW", "alb"), (117, 147, "THE STAR", "galben"), ("vocea", "brad", "gata", 175, "ALL DONE!", ("verde",)), (206, 217, "SOMETHING", "alb"), (217, 233, "CREAKS…", "alb"),
               ("vocea", "brad", "opa", 234, "OH NO!", ("galben",)), (253, 274, "BOING!", "galben"), (314, 331, "ALL OF THEM", "alb"), (331, 358, "ON HIM", "galben"), (376, 387, "NOW", "alb"), (387, 397, "HE'S THE", "alb"), (397, 409, "TREE", "verde"), (409, 428, "TA-DA!", "galben"))},
    "cadourile-abia-maine": {
        "ro": ((49, 59, "I-AM ZIS", "alb"), (59, 80, "MÂINE", "galben"), (84, 96, "DAR MÂNA", "alb"), (96, 119, "N-A AUZIT", "galben"), (144, 157, "DOAR", "alb"), (157, 188, "SE UITĂ…", "alb"), (192, 213, "E CINEVA?", "alb"), (292, 304, "CE E", "alb"), (304, 323, "ÎN CUTIE?", "galben"),
               (326, 357, "ȘȘȘ…", "alb"), ("vocea", "cadou", "surpriza", 398, "SURPRIZĂ!", ("galben",))),
        "en": ((49, 59, "I SAID", "alb"), (59, 80, "TOMORROW", "galben"), (84, 96, "BUT HIS HAND", "alb"), (96, 119, "DIDN'T HEAR", "galben"), (144, 157, "JUST", "alb"), (157, 188, "LOOKING…", "alb"), (192, 213, "ANYONE THERE?", "alb"), (292, 304, "WHAT'S IN", "alb"), (304, 323, "THE BOX?", "galben"),
               (326, 357, "SHHH…", "alb"), ("vocea", "cadou", "surpriza", 398, "SURPRISE!", ("galben",)))},
    "trei-oite": {
        "ro": ((69, 98, "DOI…", "portocaliu"), (106, 138, "TREI…", "verde"), (146, 168, "A ADORMIT…", "alb"), (168, 194, "PRIMUL!", "galben"), (200, 222, "ÎNCĂ O DATĂ!", "galben")),
        "en": ((69, 98, "TWO…", "portocaliu"), (106, 138, "THREE…", "verde"), (146, 168, "HE FELL ASLEEP…", "alb"), (168, 194, "FIRST!", "galben"), (200, 222, "AGAIN!", "galben"))},
    "numara-oile": {
        "ro": ((60, 86, "DOI…", "portocaliu"), (110, 138, "TREI…", "verde"), (158, 178, "PAATRU…", "azur"), (182, 196, "A ADORMIT…", "alb"), (196, 214, "PRIMUL!", "galben"), (218, 239, "CÂTE SUNT?", "alb"), ("vocea", "oite", "5", 241, "CINCI!", ("lila",)),
               (258, 277, "TOȚI DORM…", "alb"), (277, 302, "AFARĂ DE UNUL", "galben"), ("vocea", "oite", "iar", 325, "ÎNCĂ O DATĂ!", ("galben",), 1060)),
        "en": ((60, 86, "TWO…", "portocaliu"), (110, 138, "THREE…", "verde"), (158, 178, "FOUUUR…", "azur"), (182, 196, "HE FELL ASLEEP…", "alb"), (196, 214, "FIRST!", "galben"), (218, 239, "HOW MANY?", "alb"), ("vocea", "oite", "5", 241, "FIVE!", ("lila",)),
               (258, 277, "ALL ASLEEP…", "alb"), (277, 302, "EXCEPT ONE", "galben"), ("vocea", "oite", "iar", 325, "AGAIN!", ("galben",), 1060))},
    "nu-vreau-la-baie": {
        "ro": ((47, 66, "O IDEE!", "galben"), (96, 109, "POC!", "azur"), (120, 134, "PLEOSC!", "azur"), ("vocea", "cada", "place", 146, "ÎMI PLACE!", ("galben",)), ("vocea", "cada", "maivreau", 168, "MAI VREAU!", ("galben",)),
               (192, 203, "MAI!", "alb", 330), (204, 215, "MAI!", "galben", 330), (216, 227, "MAI!", "portocaliu", 330), (228, 250, "MAAAI!", "verde", 330), ("vocea", "cada", "iesi", 254, "GATA!|IEȘI!", ("alb", "galben"), 330), ("vocea", "cada", "nuies", 276, "NU VREAU|SĂ IES!", ("alb", "verde"), 330),
               (336, 350, "POC!", "azur", 330), ("vocea", "cada", "vii", 374, "INTRI|ȘI TU?", ("alb", "galben"))),
        "en": ((47, 66, "AN IDEA!", "galben"), (96, 109, "POP!", "azur"), (120, 134, "SPLASH!", "azur"), ("vocea", "cada", "place", 146, "I LOVE IT!", ("galben",)), ("vocea", "cada", "maivreau", 168, "I WANT MORE!", ("galben",)),
               (192, 203, "MORE!", "alb", 330), (204, 215, "MORE!", "galben", 330), (216, 227, "MORE!", "portocaliu", 330), (228, 250, "MOOORE!", "verde", 330), ("vocea", "cada", "iesi", 254, "TIME|TO GET OUT!", ("alb", "galben"), 330), ("vocea", "cada", "nuies", 276, "I DON'T WANT|TO GET OUT!", ("alb", "verde"), 330),
               (336, 350, "POP!", "azur", 330), ("vocea", "cada", "vii", 374, "ARE YOU|COMING IN?", ("alb", "galben")))},
    "zidul-cu-forme": {  # întrebarea rămâne scrisă cât așteaptă răspunsul copilului
        "ro": ((44, 78, "CE FORMĂ E?", "alb"), ("vocea", "forme", "patrat", 79, "PĂTRAT!", ("galben",)), (113, 150, "DAR ASTA?", "alb"), ("vocea", "forme", "triunghi", 151, "TRIUNGHI!", ("galben",)),
               (185, 222, "ȘI ASTA?", "alb"), ("vocea", "forme", "inima", 223, "INIMĂ!", ("galben",)), ("vocea", "forme", "cerc", 284, "CERC!", ("galben",)), ("vocea", "forme", "sieu", 302, "ȘI EU?!", ("alb",)), (336, 354, "BUF!", "galben", 330)),
        "en": ((44, 78, "WHAT SHAPE?", "alb"), ("vocea", "forme", "patrat", 79, "SQUARE!", ("galben",)), (113, 150, "THIS ONE?", "alb"), ("vocea", "forme", "triunghi", 151, "TRIANGLE!", ("galben",)),
               (185, 222, "AND THIS?", "alb"), ("vocea", "forme", "inima", 223, "HEART!", ("galben",)), ("vocea", "forme", "cerc", 284, "CIRCLE!", ("galben",)), ("vocea", "forme", "sieu", 302, "AND ME?!", ("alb",)), (336, 354, "SPLAT!", "galben", 330))},
    "zidul-cu-forme-2": {
        "en": ((44, 90, "WHAT'S NEXT?", "alb"), ("vocea", "forme2", "oval", 91, "OVAL!", ("galben",)), (113, 162, "AND THIS?", "alb"), ("vocea", "forme2", "dreptunghi", 163, "RECTANGLE!", ("galben",)),
               ("vocea", "forme2", "faraforma", 198, "OH NO!|THERE'S NO SHAPE!", ("alb", "alb")), ("vocea", "forme2", "romb2", 227, "DIAMOND?", ("galben",)), ("vocea", "forme2", "oval2", 239, "OVAL?", ("azur",)), ("vocea", "forme2", "dreptunghi2", 251, "RECTANGLE?!", ("portocaliu",)),
               (276, 292, "POOF!", "galben"), ("vocea", "forme2", "ceforma", 292, "WHAT SHAPE|IS THIS?", ("alb", "alb")), (322, 345, "WHAT SHAPE?", "alb"), ("vocea", "forme2", "eblup", 346, "IT'S BLUP!", ("galben",)))},
    "cand-il-imbraci-de-iarna": {  # numele hainei e în culoarea ei; întrebarea rămâne scrisă cât se gândește copilul
        "ro": (("vocea", "haine", "pulover", 39, "PULOVERUL!", ("mov",)), ("vocea", "haine", "cizme", 75, "CIZMELE!", ("albastru",)), ("vocea", "haine", "geaca", 111, "GEACA!", ("rosu",)),
               ("vocea", "haine", "fular", 147, "FULARUL!", ("portocaliu",)), ("vocea", "haine", "caciula", 183, "CĂCIULA!", ("verde",)), (218, 289, "CE LIPSEȘTE?", "alb"), ("vocea", "haine", "manusi", 290, "MĂNUȘILE!", ("azur",)),
               ("vocea", "brad", "gata", 316, "GATA!", ("galben",)), ("vocea", "haine", "vreaubaie", 360, "VREAU|LA BAIE!", ("alb", "galben")), ("vocea", "haine", "iar", 396, "IAR?!", ("alb",)))},
    "nu-l-trezi-pe-blup": {
        "ro": ((44, 65, "CE CULOARE E?", "alb"), ("vocea", "culori", "blue", 66, "ALBASTRU!", ("albastru",)), (121, 136, "ȘȘȘT!", "alb"), (141, 178, "ȘI ASTA?", "alb"), ("vocea", "amestec", "green", 179, "VERDE!", ("verde",)),
               (235, 248, "NU TE TREZI…", "galben"), (250, 282, "DAR ASTA?", "alb"), ("vocea", "culori", "red", 283, "ROȘU!", ("rosu",)), (306, 322, "HONC!", "galben"), (348, 361, "PLEOSC!", "alb"), ("vocea", "amestec", "oops", 364, "HOPA!", ("galben",))),
        "en": ((44, 65, "WHAT COLOR IS IT?", "alb"), ("vocea", "culori", "blue", 66, "BLUE!", ("albastru",)), (121, 136, "SHHH!", "alb"), (141, 178, "AND THIS?", "alb"), ("vocea", "amestec", "green", 179, "GREEN!", ("verde",)),
               (235, 248, "DON'T WAKE UP…", "galben"), (250, 282, "THIS ONE?", "alb"), ("vocea", "culori", "red", 283, "RED!", ("rosu",)), (306, 322, "HONK!", "galben"), (348, 361, "SPLAT!", "alb"), ("vocea", "amestec", "oops", 364, "OOPS!", ("galben",)))},
    "cand-se-opreste-muzica": {  # întrebarea rămâne scrisă cât așteaptă răspunsul copilului; în fața celui mic scrie sus, ca să i se vadă bulinele
        "ro": (("vocea", "dans", "stop", 50, "STOP!", ("rosu",)), (65, 99, "CE CULOARE E?", "alb"), ("vocea", "culori", "blue", 100, "ALBASTRU!", ("albastru",)), (150, 161, "STOP!", "rosu"), (163, 184, "ȘI ACUM?", "alb"), ("vocea", "culori", "yellow", 185, "GALBEN!", ("galben",)),
               (234, 245, "STOP!", "rosu"), (246, 256, "CE CULOARE", "alb"), (256, 273, "IESE?", "galben"), ("vocea", "amestec", "green", 292, "VERDE!", ("verde",)), ("vocea", "dans", "randul", 308, "E RÂNDUL MEU!", ("galben",)), ("vocea", "dans", "stop", 349, "STOP!", ("rosu",), 330), ("vocea", "dans", "buline", 376, "BULINE!", ("portocaliu",), 330)),
        "en": (("vocea", "dans", "stop", 50, "STOP!", ("rosu",)), (65, 99, "WHAT COLOR IS IT?", "alb"), ("vocea", "culori", "blue", 100, "BLUE!", ("albastru",)), (150, 161, "STOP!", "rosu"), (163, 184, "AND NOW?", "alb"), ("vocea", "culori", "yellow", 185, "YELLOW!", ("galben",)),
               (234, 245, "STOP!", "rosu"), (246, 258, "WHAT COLOR", "alb"), (258, 273, "DOES IT MAKE?", "galben"), ("vocea", "amestec", "green", 292, "GREEN!", ("verde",)), ("vocea", "dans", "randul", 308, "MY TURN!", ("galben",)), ("vocea", "dans", "stop", 349, "STOP!", ("rosu",), 330), ("vocea", "dans", "buline", 376, "POLKA DOTS!", ("portocaliu",), 330))},
    "nu-clipi": {  # cifra e pe tablă, în 3D; vorbele cheamă copilul să numere și să nu clipească
        "ro": ((50, 94, "NUMĂRĂ ȘI TU!", "alb"), (218, 262, "NU CLIPI…", "galben"), (282, 290, "POC!", "galben"), ("vocea", "clipit", "amclipit", 290, "AM CLIPIT!", ("alb",)), (318, 334, "SFORRR…", "azur"), ("vocea", "clipit", "castigat", 353, "AM CÂȘTIGAT?", ("galben",))),
        "en": ((50, 94, "COUNT WITH HIM!", "alb"), (218, 262, "DON'T BLINK…", "galben"), (282, 290, "POP!", "galben"), ("vocea", "clipit", "amclipit", 290, "I BLINKED!", ("alb",)), (318, 334, "ZZZZZ…", "azur"), ("vocea", "clipit", "castigat", 353, "DID I WIN?", ("galben",)))},
    "cine-a-mancat-capsuna": {  # întrebarea rămâne scrisă cât se gândește copilul; „Nu eu!” e în culoarea celui care o spune; în prim-plan, vorbele stau pe iarbă, lângă burtă: pe farfuria roșie sau verde nu se citesc
        "ro": ((83, 119, "CE LIPSEȘTE?", "alb"), ("vocea", "cine", "ecapsuna", 120, "CĂPȘUNA!", ("rosu",)), ("vocea", "cine", "nueu", 141, "NU EU!", ("galben",), 1400), (162, 180, "HÂC!", "rosu", 1400),
               (221, 245, "ȘI ACUM?", "alb"), ("vocea", "cine", "eportocala", 246, "PORTOCALA!", ("portocaliu",)), (273, 281, "NU E…", "galben", 1400), (282, 300, "HÂC!", "portocaliu", 1400),
               (344, 381, "CE LIPSEȘTE?", "alb"), ("vocea", "cine", "epepenele", 382, "PEPENELE!", ("verde",)), ("vocea", "cine", "nueu", 405, "NU EU!", ("roz",)), (426, 444, "HÂC!", "rosu", 1385)),
        "en": ((83, 119, "WHAT'S MISSING?", "alb"), ("vocea", "cine", "ecapsuna", 120, "STRAWBERRY!", ("rosu",)), ("vocea", "cine", "nueu", 141, "NOT ME!", ("galben",), 1400), (162, 180, "HIC!", "rosu", 1400),
               (221, 245, "AND NOW?", "alb"), ("vocea", "cine", "eportocala", 246, "ORANGE!", ("portocaliu",)), (273, 281, "NOT M…", "galben", 1400), (282, 300, "HIC!", "portocaliu", 1400),
               (344, 381, "WHAT'S MISSING?", "alb"), ("vocea", "cine", "epepenele", 382, "WATERMELON!", ("verde",)), ("vocea", "cine", "nueu", 405, "NOT ME!", ("roz",)), (426, 444, "HIC!", "rosu", 1385))},
    "nu-lasa-turnul-sa-cada": {  # culoarea e scrisă cu ea însăși; „SUFLĂ!” rămâne pe ecran până vine vântul, ca să apuce copilul să sufle
        "ro": (("vocea", "amestec", "purple", 66, "MOV!", ("mov",)), ("vocea", "culori", "blue", 91, "ALBASTRU!", ("albastru",)), ("vocea", "amestec", "green", 115, "VERDE!", ("verde",)),
               ("vocea", "culori", "yellow", 139, "GALBEN!", ("galben",)), ("vocea", "amestec", "orange", 163, "PORTOCALIU!", ("portocaliu",)), ("vocea", "culori", "red", 187, "ROȘU!", ("rosu",)),
               ("vocea", "culori", "rainbow", 211, "CURCUBEU!", ("curcubeu",)), (235, 281, "SUFLĂ!", "azur"), (302, 341, "MAI TARE!", "azur"), (430, 447, "HOPA!", "alb")),
        "en": (("vocea", "amestec", "purple", 66, "PURPLE!", ("mov",)), ("vocea", "culori", "blue", 91, "BLUE!", ("albastru",)), ("vocea", "amestec", "green", 115, "GREEN!", ("verde",)),
               ("vocea", "culori", "yellow", 139, "YELLOW!", ("galben",)), ("vocea", "amestec", "orange", 163, "ORANGE!", ("portocaliu",)), ("vocea", "culori", "red", 187, "RED!", ("rosu",)),
               ("vocea", "culori", "rainbow", 211, "RAINBOW!", ("curcubeu",)), (235, 281, "BLOW IT AWAY!", "azur"), (302, 341, "ONE MORE TIME!", "azur"), (430, 447, "OOPS!", "alb"))},
    "nu-i-lasa-sa-se-imbratiseze": {  # întrebarea rămâne scrisă cât caută copilul; „TOȚI ODATĂ!” e în toate culorile
        "ro": (("vocea", "amestec", "orange", 60, "PORTOCALIU!", ("portocaliu",)), ("vocea", "strans", "rb", 95, "ROȘU ȘI|ALBASTRU!", ("rosu", "albastru")), ("vocea", "amestec", "purple", 156, "MOV!", ("mov",)),
               ("vocea", "strans", "toti", 190, "TOȚI ODATĂ!", ("curcubeu",)), (294, 311, "HOPA!", "alb"), (313, 361, "CARE E BLUP?", "galben"), ("vocea", "strans", "eu", 362, "EU SUNT|BLUP!", ("alb", "azur"))),
        "en": (("vocea", "amestec", "orange", 60, "ORANGE!", ("portocaliu",)), ("vocea", "strans", "rb", 95, "RED AND|BLUE!", ("rosu", "albastru")), ("vocea", "amestec", "purple", 156, "PURPLE!", ("mov",)),
               ("vocea", "strans", "toti", 190, "GROUP HUG!", ("curcubeu",)), (294, 311, "OOPS!", "alb"), (313, 361, "WHO'S BLUP?", "galben"), ("vocea", "strans", "eu", 362, "I'M|BLUP!", ("alb", "azur")))},
    "cine-e-la-usa": {  # întrebarea rămâne scrisă cât se gândește copilul; ultima rămâne fără răspuns: numai el știe cine e afară
        "ro": (("vocea", "usa", "pisica", 44, "PISICA!", ("portocaliu",), 420), (95, 121, "CINE E?", "galben"), ("vocea", "usa", "iepure", 122, "IEPURAȘUL!", ("alb",)), (169, 189, "CINE E?", "galben"),
               ("vocea", "usa", "nimeni", 190, "NIMENI?", ("alb",)), ("vocea", "usa", "eu", 212, "EU!", ("galben",)), (269, 297, "CINE E?", "galben"), ("vocea", "usa", "elefant", 298, "ELEFANTUL!", ("azur",)),
               (410, 480, "CINE E?", "galben")),
        "en": (("vocea", "usa", "pisica", 44, "A CAT!", ("portocaliu",), 420), (95, 121, "WHO'S THERE?", "galben"), ("vocea", "usa", "iepure", 122, "A BUNNY!", ("alb",)), (169, 189, "WHO'S THERE?", "galben"),
               ("vocea", "usa", "nimeni", 190, "NOBODY?", ("alb",)), ("vocea", "usa", "eu", 212, "IT'S ME!", ("galben",)), (269, 297, "WHO'S THERE?", "galben"), ("vocea", "usa", "elefant", 298, "AN ELEPHANT!", ("azur",)),
               (410, 480, "WHO'S THERE?", "galben"))},
    "pisica-face-muu": {  # propoziția rămâne neterminată cât se gândește copilul; el o termină, apoi se aude animalul
        "ro": (("vocea", "contrarii", "nu", 60, "NU!", ("rosu",)), (70, 86, "PISICA FACE…", "alb"), (86, 105, "MIAU!", "portocaliu"), ("vocea", "sunete", "c_face", 108, "CÂINELE|FACE…", ("alb", "alb")),
               (133, 158, "MIAU?!", "galben"), ("vocea", "contrarii", "nu", 160, "NU!", ("rosu",)), (170, 184, "CÂINELE FACE…", "alb"), (184, 193, "HAM!", "galben"), (193, 212, "HAM! HAM!", "galben"),
               ("vocea", "sunete", "v_face", 216, "VACA|FACE…", ("alb", "alb")), (241, 266, "HAM?!", "galben"), ("vocea", "contrarii", "nu", 268, "NU!", ("rosu",)), (277, 290, "VACA FACE…", "alb"),
               (290, 328, "MUUUUU!", "galben"), ("vocea", "sunete", "si_blup", 346, "ȘI BLUP?", ("alb",)), ("vocea", "sunete", "blup", 396, "BLUP.", ("roz",)), (457, 480, "MUUU?!", "galben")),
        "en": (("vocea", "contrarii", "nu", 60, "NO!", ("rosu",)), (70, 86, "THE CAT SAYS…", "alb"), (86, 105, "MEOW!", "portocaliu"), ("vocea", "sunete", "c_face", 108, "THE DOG|SAYS…", ("alb", "alb")),
               (133, 158, "MEOW?!", "galben"), ("vocea", "contrarii", "nu", 160, "NO!", ("rosu",)), (170, 184, "THE DOG SAYS…", "alb"), (184, 193, "WOOF!", "galben"), (193, 212, "WOOF! WOOF!", "galben"),
               ("vocea", "sunete", "v_face", 216, "THE COW|SAYS…", ("alb", "alb")), (241, 266, "WOOF?!", "galben"), ("vocea", "contrarii", "nu", 268, "NO!", ("rosu",)), (277, 290, "THE COW SAYS…", "alb"),
               (290, 328, "MOOOOO!", "galben"), ("vocea", "sunete", "si_blup", 346, "AND BLUP?", ("alb",)), ("vocea", "sunete", "blup", 396, "BLUP.", ("roz",)), (457, 480, "MOOO?!", "galben"))},
    "cea-mai-tare-jucarie": {
        "ro": ((49, 60, "ROBOT", "alb"), (60, 72, "CU LUMINI", "alb"), (72, 86, "ȘI ANTENĂ", "galben"), ("vocea", "culori", "wow", 87, "UAU!", ("galben",)), (104, 130, "STAI…", "alb"), ("vocea", "jucarie", "cutie", 158, "O CUTIE!", ("galben",)), ("vocea", "jucarie", "vrum", 206, "VRUM, VRUM!", ("galben",)),
               (250, 262, "CUTIA", "alb"), (262, 274, "COSTĂ", "alb"), (274, 299, "0 LEI", "verde"), (314, 340, "ȘI ROBOTUL?", "alb"), (362, 384, "O IDEE!", "galben"), ("vocea", "jucarie", "vrum", 402, "VRUM, VRUM!", ("galben",))),
        "en": ((49, 60, "A ROBOT", "alb"), (60, 72, "WITH LIGHTS", "alb"), (72, 86, "AND AN ANTENNA", "galben"), ("vocea", "culori", "wow", 87, "WOW!", ("galben",)), (104, 130, "WAIT…", "alb"), ("vocea", "jucarie", "cutie", 158, "A BOX!", ("galben",)), ("vocea", "jucarie", "vrum", 206, "VROOM, VROOM!", ("galben",)),
               (250, 262, "THE BOX", "alb"), (262, 274, "COSTS", "alb"), (274, 299, "$0", "verde"), (314, 340, "AND THE ROBOT?", "alb"), (362, 384, "AN IDEA!", "galben"), ("vocea", "jucarie", "vrum", 402, "VROOM, VROOM!", ("galben",)))},
    "treaz-pana-la-miezul-noptii": {
        "ro": ((40, 64, "NU MI-E SOMN!", "galben"), (74, 98, "DUPĂ 2 ORE…", "alb"), (104, 116, "NU E", "alb"), (116, 136, "OBOSIT", "galben"), (154, 168, "TRUCUL", "alb"), (168, 190, "CU DEGETELE", "galben"), ("vocea", "revelion", "trei", 217, "TREI!", ("galben",)), ("vocea", "revelion", "doi", 241, "DOI…", ("alb",)),
               (292, 312, "ARTIFICII!", "galben"), (312, 326, "EL", "alb"), (326, 352, "DOARME", "galben"), ("vocea", "revelion", "ani", 379, "LA MULȚI ANI!", ("galben",))),
        "en": ((40, 64, "I'M NOT SLEEPY!", "galben"), (74, 98, "2 HOURS LATER…", "alb"), (104, 116, "NOT TIRED", "alb"), (116, 136, "AT ALL", "galben"), (154, 168, "THE FINGER", "alb"), (168, 190, "TRICK", "galben"), ("vocea", "revelion", "trei", 217, "THREE!", ("galben",)), ("vocea", "revelion", "doi", 241, "TWO…", ("alb",)),
               (292, 312, "FIREWORKS!", "galben"), (312, 326, "HE'S", "alb"), (326, 352, "ASLEEP", "galben"), ("vocea", "revelion", "ani", 379, "HAPPY NEW YEAR!", ("galben",)))},
    "si-a-pierdut-culoarea": {
        "ro": (("vocea", "stranut", "unde", 38, "UNDE-I|CULOAREA MEA?", ("alb", "roz")), ("vocea", "stranut", "albastru", 73, "ALBASTRU?", ("albastru",)), ("vocea", "stranut", "galben", 170, "GALBEN?", ("galben",)), ("vocea", "stranut", "rosu", 274, "ROȘU?", ("rosu",)), (450, 480, "HAP…", "alb", 1400)),
        "en": (("vocea", "stranut", "unde", 38, "WHERE'S|MY PINK?", ("alb", "roz")), ("vocea", "stranut", "albastru", 73, "BLUE?", ("albastru",)), ("vocea", "stranut", "galben", 170, "YELLOW?", ("galben",)), ("vocea", "stranut", "rosu", 274, "RED?", ("rosu",)), (450, 480, "AH… AH…", "alb", 1400))},
    "care-e-contrariul": {"ro": (), "en": ()},
    "apara-l-10-secunde": {
        "ro": (("vocea", "ploaie", "ridica", 331, "ACUM|RIDICĂ DEGETUL!", ("alb", "rosu")), (446, 480, "ÎNCĂ O DATĂ!", "galben")),
        "en": (("vocea", "ploaie", "ridica", 331, "NOW|LIFT YOUR FINGER!", ("alb", "rosu")), (446, 480, "AGAIN!", "galben"))},
    "il-gasesti-pe-blup": {"ro": (), "en": ()},
    "cati-sunt-in-pat": {"ro": ((290, 314, "ȘȘȘ…", "alb"),), "en": ((290, 314, "SHHH…", "alb"),)},
}
# Ultima vorbă, neterminată: titlul de la început o continuă („De asta…” → „NU APRINDE LUMINA!”)
LEGA = {"ro": {"avertisment": "DE ASTA…", "rezultat": "ȘI UITE-AȘA…", "curiozitate": "DECI…"}, "en": {"avertisment": "WHICH IS WHY…", "rezultat": "AND JUST LIKE THAT…", "curiozitate": "SO…"}}


def limbi(film: str) -> tuple[str, ...]:
    """Limbile în care are filmul titluri: unele episoade se fac doar pentru unul dintre conturi (kids_film.limbi)."""
    return tuple(ECRAN[film])


# ---------------------------------------------------------------- vorbele
@lru_cache(None)
def vorbe(film: str, lang: str) -> tuple:
    """Vorbele filmului ca (de la, până la, text, fel, y), cu timpii luați din voce unde vorbește Blup."""
    yv = FILM[film]["yv"]; o = []
    for v in VORBE[film][lang]:
        if v[0] != "vocea": o.append((*v[:4], v[4] if len(v) > 4 else yv)); continue
        _, set_, cheie, f0, bucati, fel, *alt = v; q = json.loads((ROOT / "remotion" / "public" / "kids" / "v" / lang / f"{set_}.json").read_text())[cheie]; w = q["words"]; B = bucati.split("|"); i = 0; st = []
        for b in B: st.append(f0 + round(w[min(i, len(w) - 1)]["start"] * FPS)); i += len(b.split())
        assert i == len(w) or len(B) == 1, (film, lang, cheie, bucati, [x["text"] for x in w])
        sf = max(st[-1] + 12, f0 + round(w[-1]["end"] * FPS) + 7)
        for j, b in enumerate(B): o.append((st[j], st[j + 1] if j + 1 < len(B) else sf, b, fel[j], alt[0] if alt else yv))
    o.sort(); capat = FILM[film]["capat"] or FILM[film]["n"]  # ultima vorbă rostită pleacă înainte să apară cea neterminată: niciodată două scrise deodată
    return tuple((a, min(b, o[i + 1][0] if i + 1 < len(o) else capat), *r) for i, (a, b, *r) in enumerate(o))


def scris(film: str, lang: str, f: int, im: Image.Image) -> Image.Image:
    """Tot ce e scris în filmul gata la cadrul f, fără titlul mare și fără ultima vorbă (ele se pun la postare)."""
    import importlib

    from . import kids_film_brad as B
    p = FILM[film]; M = importlib.import_module(f"studio.kids_film_{p['modul']}"); im = im.convert("RGBA"); sub = f < p["pana"] or f >= (p["capat"] or p["n"] - 30)
    if p["modul"] not in ("brad", "cadou", "jucarie", "revelion") and not (p["modul"] == "make" and f < 40) and not (p["modul"] == "amestec" and f < p["pana"]):  # poveștile de Crăciun au doar vorbe
        vechi = B.eticheta
        if sub: B.eticheta = lambda *a, **k: Image.new("RGBA", (k.get("W_", W), 200), (0, 0, 0, 0))  # cât stă titlul, întrebarea mică așteaptă
        try: im = M.overlay(im, f, lang).convert("RGBA")
        finally: B.eticheta = vechi
    T.pune_vorba(im, vorbe(film, lang), f, p["yv"]); return im


# ---------------------------------------------------------------- titlul, la postare
def culoare(film: str, lang: str, tip: str) -> str:
    """Roșul titlurilor sau, dacă rândul aprins numește rozul, chiar roz: numele unei culori se scrie cu ea."""
    return "roz" if {"ROZ", "PINK"} & set(ECRAN[film][lang][tip][1].split()) else FILM[film].get("cul", "rosu")


def titlu(film: str, lang: str, tip: str) -> Image.Image:
    return T.titlu(*ECRAN[film][lang][tip], cul=culoare(film, lang, tip), umbra=.80 if FILM[film]["modul"] in ("brad", "cadou", "jucarie", "revelion") else .64)


def deasupra(film: str, lang: str, tip: str, f: int, im: Image.Image) -> Image.Image:
    """Ce se pune la postare peste filmul gata: plăcuța cu numele lecției, titlul mare, ceasul de ghicit și ultima vorbă. Un tip care
    nu e în TIPURI („curat”, filmele fără titlu din probă) lasă doar plăcuța și ceasul."""
    p = FILM[film]; cu = tip in TIPURI
    if f < p["pana"] and (cu or lectii.are(film)):
        im = im.convert("RGBA")
        if cu: T.pune_titlu(im, titlu(film, lang, tip), f, p["y"], p["pana"])
        lectii.pune(im, film, lang, f, p["pana"])
    elif cu and p["capat"] and f >= p["capat"]: im = im.convert("RGBA"); T.pune_vorba(im, [(p["capat"], p["n"], LEGA[lang][tip], "alb")], f, p.get("yc", p["y"]))
    return ceas.pune(im, film, lang, f)


# ---------------------------------------------------------------- nimic peste fețe
FETE_MAX = 4      # o față care trece în zbor prin spatele unei vorbe, atâtea cadre, nu deranjează
FETE_LIPSA = .12  # cât din față (ochii și gura) poate acoperi scrisul
SCENA = {"make": "tobogan"}  # montajul primului film are alt nume decât scena lui din blender/
FETE_VOIT: dict[tuple[str, str], str] = {}  # (film, vorba) → de ce e în regulă, după ce a fost privită


@lru_cache(None)
def fete(modul: str) -> dict:
    """Locul fiecărei fețe, pe cadre (blender/fete.py), sau {} dacă filmul nu are încă lista."""
    p = ROOT / "blender" / "fete" / f"{SCENA.get(modul, modul)}.json"; return json.loads(p.read_text()) if p.exists() else {}


def scrise(film: str, lang: str) -> list[tuple]:
    """Tot ce se scrie peste film, fără ceas: (de la, până la, text, x0, y0, x1, y1)."""
    p = FILM[film]; C = [(a, b, t, *T.masuri_vorba(t, fel)[1:], y) for a, b, t, fel, y in vorbe(film, lang)]
    for tip in TIPURI: s, j = ECRAN[film][lang][tip][:2]; _, _, _, h, w = T.masuri(s, j); C.append((0, p["pana"], f"{s} / {j}", w, h, p["y"]))
    if p["capat"]: C += [(p["capat"], p["n"], LEGA[lang][tip], *T.masuri_vorba(LEGA[lang][tip])[1:], p.get("yc", p["y"])) for tip in TIPURI]
    C = [(a, b, t, W / 2 - w / 2, y - h / 2, W / 2 + w / 2, y + h / 2) for a, b, t, w, h, y in C]
    if lectii.are(film): C.append((0, lectii.pana_la(film, p["pana"]), "plăcuța cu lecția", *lectii.cutia(film, lang)))
    return C


def peste_fete(film: str, lang: str) -> list[str]:
    """Vorbele, titlurile și ceasul, când ar acoperi o față: „PRIMUL!” 200–210 (72%)."""
    p = FILM[film]; J = fete(p["modul"]); o = []
    if not J: s = SCENA.get(p["modul"], p["modul"]); return [f"lipsește blender/fete/{s}.json (din blender/: python fete.py {s})"]
    C = scrise(film, lang) + [(a, b, "ceasul", *q) for a, b, *q in ceas.cutii(film, lang)]
    for a, b, t, x0, y0, x1, y1 in C:
        L = []
        for f in range(-(-a // J["pas"]) * J["pas"], b, J["pas"]):
            q = max((max(0, min(x1, c[2]) - max(x0, c[0])) * max(0, min(y1, c[3]) - max(y0, c[1])) / ((c[2] - c[0]) * (c[3] - c[1])) for c in J["fete"].get(str(f), [])), default=0)
            if q > FETE_LIPSA: L.append((f, q))
        S = []  # bucățile fără pauză: o față care doar trece în zbor nu se numără
        for f, q in L:
            if S and f - S[-1][-1][0] == J["pas"]: S[-1].append((f, q))
            else: S.append([(f, q)])
        o += [f"„{t}” {s[0][0]}–{s[-1][0]} ({max(q for _, q in s):.0%})" for s in S if len(s) * J["pas"] > FETE_MAX and (film, t) not in FETE_VOIT]
    return o


TAIATA_LAT, TAIATA, TAIATA_MAX = 170, .15, 6  # o față lată de cel puțin 170 px, tăiată mai mult de 15%, cel mult 6 cadre la rând


TAIATE_VECHI = ("numara-oile", "cine-a-mancat-capsuna", "cea-mai-tare-jucarie")  # filme gata dinainte să știm că telefoanele înalte taie marginile

TAIATA_VOIT: dict[str, tuple] = {  # film → (de la, până la, de ce e în regulă), după ce a fost privit filmul gata
    "pisica-face-muu": ((112, 130, "camera pleacă de la pisică la câine: vorbește câinele, el e întreg"), (148, 156, "camera se întoarce la toți"), (192, 198, "latră câinele, pisica iese pe margine"),
                        (208, 230, "camera trece la vacă: ea vorbește, câinele iese pe margine"), (294, 300, "camera se dă înapoi cât mugește vaca"), (392, 400, "se apropie de Blup umflat, vecinii ies pe margini"),
                        (436, 462, "camera se întoarce la pisică, pentru reluare: câinele iese pe margine")),
}


def fete_taiate(film: str) -> list[str]:
    """Fețele mari pe care le taie marginea ecranului mai mult de o clipă: „68–84 (44%)”. Marginea e cea de pe telefoanele înalte (kids_scris.MARGINE)."""
    J = fete(FILM[film]["modul"]); S = []; m = 0 if film in TAIATE_VECHI else T.MARGINE
    for f, L in sorted((int(k), v) for k, v in J.get("fete", {}).items()):
        q = max((1 - max(0, min(c[2], W - m) - max(c[0], m)) * max(0, min(c[3], H) - max(c[1], 0)) / ((c[2] - c[0]) * (c[3] - c[1])) for c in L if c[2] - c[0] >= TAIATA_LAT), default=0)
        if q <= TAIATA: continue
        if S and f - S[-1][-1][0] == J["pas"]: S[-1].append((f, q))
        else: S.append([(f, q)])
    return [f"{s[0][0]}–{s[-1][0]} ({max(q for _, q in s):.0%})" for s in S if len(s) * J["pas"] > TAIATA_MAX and not any(a <= s[0][0] and s[-1][0] <= b for a, b, _ in TAIATA_VOIT.get(film, ()))]


ACOPERITA_MAX = 4     # un braț care trece în zbor peste o față, atâtea cadre, nu deranjează
ACOPERITA_VOIT: dict[str, tuple[tuple[int, int, str], ...]] = {  # film → (de la, până la, de ce e în regulă), după ce bucata a fost privită
    "numara-oile": ((0, 384, "oile sar peste cei doi, apoi se așază pe pat, în fața lor"),),
    "nu-vreau-la-baie": ((92, 106, "cel mic întinde mâna după bulă"), (230, 250, "sare din cadă prin fața lui Blup")),
    "zidul-cu-forme": ((338, 346, "cel mic trece prin spatele lui Blup cel pătrat"),),
    "nu-l-trezi-pe-blup": ((80, 200, "îi pictează fața, asta e gluma"), (298, 308, "îi pune nasul roșu"), (348, 358, "„Pleosc!”: cade pe fața lui")),
    "nu-clipi": ((98, 372, "cel mic îi flutură mâna prin fața ochilor, ca să-l facă să clipească"),),
    "cati-sunt-in-pat": ((60, 284, "zece săritori în același pat trec unii prin fața altora, asta e gluma; cel nou se vede întreg când i se spune numărul"),),
    "cine-a-mancat-capsuna": ((66, 76, "scoate capul de după capac, lângă cotul lui Blup"), (204, 214, "la fel"), (314, 340, "se uită pe furiș de după Blup")),
    "nu-i-lasa-sa-se-imbratiseze": ((82, 108, "galbenul zboară cu tumba pe capul lui Blup, albastrul sare de sub portocaliu: chiar asta se privește"), (198, 208, "movul și verdele sar în grup, unul prin fața celuilalt"), (370, 380, "Blup ridică mâna: atinge doar marginea ochiului vecinului"), (424, 431, "roșu și galben intră din aer, de la marginile ecranului")),
    "cine-e-la-usa": ((338, 348, "elefantul îl strânge pe Blup de perete, apoi Blup țâșnește: chiar asta e poanta"),),
    "pisica-face-muu": ((40, 46, "vaca apare de după gard, din spatele pisicii"), (88, 96, "pisica sare de bucurie: urechea ei atinge doar marginea gurii vacii"), (112, 166, "vaca se ascunde după gard, apoi se uită peste el cu amândoi ochii"), (184, 214, "la fel, la „Ham!”"), (226, 244, "urechea pisicii atinge doar marginea gurii vacii, zâmbetul se vede"), (452, 468, "vaca se lasă după gard, ca să se lege sfârșitul de început")),
    "cand-il-imbraci-de-iarna": ((0, 431, "hainele stau una după alta pe scară, apoi se îmbracă una peste alta: asta e povestea. Blup și cel mic, căutați separat, sunt acoperiți doar cât sare cel mic (16–24, 88–96) și cât îi cade căciula pe ochi (200–222)"),),
    "nu-lasa-turnul-sa-cada": ((0, 144, "cei care așteaptă sunt îngropați în zăpadă până la ochi: gura nu se vede, ochii se văd la toți șase"),),
}


MICI_VOIT: dict[str, tuple[tuple[int, int, str], ...]] = {"cand-il-imbraci-de-iarna": ((0, 431, "moțul căciulii, capetele fularului, deschizăturile: haine care trec unele prin fața altora, un cadru sau două"),)}    # lucruri mici care trec prin fața unei fețe și e bine așa (degetul copilului, un desen)
CIOTURI_VOIT: dict[str, tuple[tuple[int, int, str], ...]] = {}  # brațe scurte întinse spre cineva, după ce bucata a fost privită


def _bucati(film: str, cheie: str, voit: dict, macar: int) -> list[str]:
    """Bucățile de film adunate din lista fețelor: „290–300”. O listă făcută înainte de verificarea asta nu spune nimic."""
    J = fete(FILM[film]["modul"]); S = []
    for f in sorted(map(int, J.get(cheie) or {})):
        if any(a <= f <= b for a, b, _ in voit.get(film, ())): continue
        if S and f - S[-1][-1] <= 2 * J["pas"]: S[-1].append(f)
        else: S.append([f])
    return [f"{s[0]}–{s[-1]}" for s in S if s[-1] - s[0] + J["pas"] > macar]


def fete_cu_ceva_mic(film: str) -> list[str]:
    """Bucățile în care o firimitură, un puf sau alt lucru mic trece prin fața unei fețe (docs/GRESELI.md, 1.7)."""
    return _bucati(film, "mici", MICI_VOIT, 0)


def brate_jos(film: str) -> list[str]:
    """Bucățile în care un braț scurt stă întins, jos, spre alt personaj: arată ca un ciot (docs/GRESELI.md, 2.104)."""
    return _bucati(film, "cioturi", CIOTURI_VOIT, ACOPERITA_MAX)


def fete_acoperite(film: str) -> list[str]:
    """Bucățile în care brațul sau trupul unui personaj trece prin fața ochilor ori a gurii altuia: „339–375”. O listă veche, fără aceste cadre, nu spune nimic."""
    return _bucati(film, "acoperite", ACOPERITA_VOIT, ACOPERITA_MAX)


def _cit(src: Path, extra: str = ""):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"{extra}scale={W}:{H}:flags=lanczos:in_color_matrix=bt709:in_range=tv", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)


def _scrie(dst: Path, sunet: Path, crf: int, preset: str):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(sunet), "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-maxrate", "12M", "-bufsize", "18M",
                             "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", "-movflags", "+faststart", str(dst)], stdin=subprocess.PIPE)


def _treci(src: Path, sunet: Path, dst: Path, n: int, peste, crf: int, preset: str) -> Path:
    """Citește filmul cadru cu cadru, îl trece prin „peste(f, imagine)” și îl scrie la loc, cu sunetul neatins."""
    dec, enc = _cit(src), _scrie(dst, sunet, crf, preset); f = 0
    while len(b := dec.stdout.read(W * H * 3)) == W * H * 3:
        im = Image.frombytes("RGB", (W, H), b); o = peste(f, im); enc.stdin.write(b if o is im else o.convert("RGB").tobytes()); f += 1
    enc.stdin.close(); a, b = dec.wait(), enc.wait()
    if a or b or f != n: raise RuntimeError(f"{dst.name}: {f} cadre din {n}, ffmpeg {a}/{b}")
    return dst


def compune(film_mp4: Path, film: str, lang: str, tip: str, dst: Path) -> Path:
    """Filmul gata + numele lecției, titlul ales și ceasul de ghicit (cu sunetul lui) = clipul de postat."""
    sunet = film_mp4
    if ceas.are(film):
        try: sunet = ceas.sunet(film_mp4, film, lang, dst.with_name(f"{dst.stem}-sunet.m4a"))
        except Exception as e: print(f"{film} {lang}: ceasul rămâne mut ({type(e).__name__}: {str(e)[:120]})", flush=True)  # noqa: BLE001 — un „toc” care nu se poate pune nu oprește postarea
    return _treci(film_mp4, sunet, dst, FILM[film]["n"], lambda f, im: deasupra(film, lang, tip, f, im), 17, "medium")


def _lab(a):
    """Culorile din RGB în Lab, unde distanța dintre două culori seamănă cu cât de diferite le vede ochiul."""
    import numpy as np  # doar la montaj; postarea nu are nevoie de el
    a = np.asarray(a, np.float32) / 255; a = np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92)
    x = a @ np.array(((.4124, .2126, .0193), (.3576, .7152, .1192), (.1805, .0722, .9505)), np.float32) / np.array((.9505, 1, 1.089), np.float32)
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116); return np.stack((116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])), -1), x[..., 1]


def citet(im: Image.Image, text: str, fel: str, y: float) -> tuple[float, float]:
    """Cât se deosebesc literele unei vorbe de ce e în jurul lor, în treimea unde se văd cel mai slab: (distanța de culoare, contrastul de lumină)."""
    import numpy as np
    w, h = T.masuri_vorba(text, fel)[1:]; x0, y0 = max(0, int(W / 2 - w / 2) - 14), int(y - h / 2) - 10
    A = np.asarray(im.convert("RGB").crop((x0, y0, min(W, int(W / 2 + w / 2) + 14), int(y + h / 2) + 10))).astype(np.float32); c1, c2 = (np.array(q, np.float32) for q in T.FEL[fel][:2])
    k = np.clip(((A - c1) @ (c2 - c1)) / max(1.0, float((c2 - c1) @ (c2 - c1))), 0, 1)[..., None]; lit = np.abs(A - (c1 + k * (c2 - c1))).max(-1) < 26; aproape = lit.copy()
    for d in range(1, 8):  # marginea literei și umbra ei nu sunt nici literă, nici fundal
        for ax in (0, 1): aproape |= np.roll(lit, d, ax) | np.roll(lit, -d, ax)
    lab, L = _lab(A); o = []
    for a in np.array_split(np.arange(A.shape[1]), 3):
        i, j = lit[:, a], ~aproape[:, a]
        if i.sum() > 200 and j.sum() > 200:
            p, q = float(np.median(L[:, a][i])), float(np.median(L[:, a][j])); o.append((float(np.linalg.norm(np.median(lab[:, a][i], 0) - np.median(lab[:, a][j], 0))), (max(p, q) + .05) / (min(p, q) + .05)))
    return min((x for x, _ in o), default=99.0), min((x for _, x in o), default=99.0)


def greu_de_citit(fel: str, culoare_: float, lumina: float) -> bool:
    """Literele albe au umbră și le ajunge contrastul de lumină; cele colorate se pierd când fundalul are aproape aceeași culoare
    (măsurat pe 73 de vorbe din șase filme, 29 decembrie)."""
    return lumina < 2.2 if fel == "alb" else culoare_ < 45


def gata(film: str, lang: str, curat: Path, sunet: Path, out: Path) -> Path:
    """Filmul gata, din randarea curată + vorbele; sunetul se ia neschimbat din filmul de până acum."""
    peste = Path(curat).parent / "peste"  # un cadru refăcut separat (altă replică) îl înlocuiește pe cel din film
    V = [(a, b, t_, fel, y, {min(b - 1, a + 6), (a + b) // 2, max(a, b - 2)}) for a, b, t_, fel, y in vorbe(film, lang)]; slab: dict[tuple, tuple] = {}

    def pune(f, im):
        q = peste / f"{lang}_{f:04d}.png"; o = scris(film, lang, f, Image.open(q).convert("RGB") if q.exists() else im)
        for a, _, t_, fel, y, K in V:
            if f in K and fel in T.FEL: slab[(a, t_, fel)] = tuple(map(min, slab.get((a, t_, fel), (99.0, 99.0)), citet(o, t_, fel, y)))
        return o
    for x in peste_fete(film, lang): print(f"ATENȚIE, {film} {lang}: scrisul trece peste o față: {x}", flush=True)
    d = _treci(curat, sunet, out / f"{film}-{lang}.mp4", FILM[film]["n"], pune, 20, "slow"); print(f"{d.name}: {d.stat().st_size / 1e6:.1f} MB", flush=True)
    for (a, t_, fel), v in sorted(slab.items()):
        if greu_de_citit(fel, *v): print(f"ATENȚIE, {film} {lang}: „{t_}” ({fel}, cadrul {a}) se citește greu peste ce e în spate (culoare {v[0]:.0f}, lumină {v[1]:.1f}): schimbă-i culoarea", flush=True)
    return d


def foaie(out: Path, film_mp4: Path, film: str, lang: str, tip: str = "", cate: int = 24, col: int = 12, lat: int = 170):
    """Cadre din tot filmul (compus, dacă se dă tipul), pe o foaie."""
    n = FILM[film]["n"]; K = sorted({0, 4, *range(12, FILM[film]["pana"], 14), n - 8, *(int(n * i / cate) for i in range(cate))})[:cate + 6]; dec = _cit(film_mp4); L = []; f = 0; h = round(lat * H / W)
    while len(b := dec.stdout.read(W * H * 3)) == W * H * 3:
        if f in K: im = Image.frombytes("RGB", (W, H), b); L.append((deasupra(film, lang, tip, f, im) if tip else im).convert("RGB").resize((lat, h), Image.LANCZOS))
        f += 1
    o = Image.new("RGB", (col * (lat + 3), -(-len(L) // col) * (h + 3)), "white"); [o.paste(q, ((i % col) * (lat + 3), (i // col) * (h + 3))) for i, q in enumerate(L)]; o.save(out, quality=90); print(o.size, f)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "gata":
        src = json.loads(Path(sys.argv[2]).read_text()); out_ = Path(sys.argv[3]); out_.mkdir(parents=True, exist_ok=True)
        sunet_ = lambda k, q: v if (v := ROOT / "filme" / f"{k}-{q}.mp4").exists() else Path(src[k].format(q))  # un film nou își are sunetul în sursă  # noqa: E731
        for x in sys.argv[4:] or list(FILM): k_, _, l_ = x.partition(":"); [gata(k_, q, Path(src[k_].format(q)), sunet_(k_, q), out_) for q in ([l_] if l_ else limbi(k_))]
    elif c == "fete":
        for k_ in sys.argv[2:] or list(FILM): [print(k_, q, *(peste_fete(k_, q) or ["nimic peste fețe"]), sep="\n    ") for q in limbi(k_)]; print(k_, "fețe tăiate de marginea ecranului:", *(fete_taiate(k_) or ["niciuna"])); print(k_, "fețe acoperite de un braț sau de un trup:", *(fete_acoperite(k_) or ["niciuna"]))
    elif c == "foaie": foaie(Path(sys.argv[2]), Path(sys.argv[3]), *sys.argv[4:7])
    elif c == "compune": print(compune(Path(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5], Path(sys.argv[6])))
