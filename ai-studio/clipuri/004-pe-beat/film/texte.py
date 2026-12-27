"""Scrie ce trebuie verificat la filmul gata: textele, tăieturile și luminile de pe bătaie.
    python3 texte.py verificare.json && python3 ../../../verifica.py film.mp4 verificare.json - foi/"""
import json, sys

b = lambda n: 0.01 + n * 0.38936  # secunda bătăii n
k = lambda t: round(t * 30)
# de la, până la, textul, y sus, y jos, lățimea
TEXTE = [
    (0, k(b(6)), "Nu știi să montezi?", 330, 700, 930),
    (k(b(6)), k(b(10)), "Nici nu trebuie.", 1180, 1640, 900),
    (k(b(10)) + 1, k(b(17)), "Scrii un singur mesaj.", 350, 700, 800),
    (k(b(17)) + 4, k(b(25)), "Reclama se montează singură.", 350, 700, 800),
    (k(b(25)) + 1, k(b(30)), "Mașina ta lucește.", 366, 700, 900),
    (k(b(30)) + 1, k(b(33.5)), "Reclama e gata.", 350, 700, 700),
    (k(b(33.5)), k(b(38)), "Tu cât mai aștepți?", 600, 1400, 900),
    (k(b(38)), k(b(46)), "Comentează RUN și îți trimit skillul.", 380, 960, 960),
]
FULGERE = [0, 2, 4]
TAIETURI = [6, 8, 9, 10, 17, 17.5, 18.5, 19.5, 20, 20.5, 21, 21.5, 22, 22.5, 23, 23.5, 24, 25, 25.5, 26.5, 27.5, 28, 29, 30, 33, 38, 40, 41, 43.5, 46]
LUMINI = [6, 17, 17.5, 18.5, 19.5, 22, 25, 25.5, 38, 46]
motiv = "propoziția vine cuvânt cu cuvânt, pe bătaie; mare e unul singur"
json.dump(
    {
        "cadre": 609,
        "texte": TEXTE,
        "ingaduite": {t[2]: motiv for t in TEXTE},
        "schimbari": [[k(b(n)) - 6, k(b(n)) + 9] for n in FULGERE + TAIETURI],
        "blitz": [k(b(n)) + d for n in LUMINI for d in (-1, 0, 1, 2)],
    },
    open(sys.argv[1], "w"),
    ensure_ascii=False,
)
