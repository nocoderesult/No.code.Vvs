"""Scrie ce trebuie verificat la filmul gata: textele, trecerile voite și luminile de pe bătaie.
    python3 texte.py verificare.json && python3 ../../../verifica.py film.mp4 verificare.json - foi/"""
import json, sys

b = lambda n: 0.48 * (n + 1)  # secunda bătăii n, ca în film.js
k = lambda t: round(t * 30)
T1, T2, T3, T4, T5, TF = b(4), b(17), b(24), b(32), b(35.2), b(40)
# de la, până la, textul, y sus, y jos, lățimea
TEXTE = [
    (0, k(T1), "Reclama asta a pornit de la o singură poză.", 335, 612, 945),
    (k(b(4.4)), k(b(6)), "CHIFLĂ caldă", 440, 1450, 820),
    (k(b(6.2)), k(b(8)), "BACON crocant", 440, 1420, 860),
    (k(b(8.2)), k(b(10)), "CHEDDAR topit", 500, 1540, 900),
    (k(b(10.2)), k(b(11.75)), "CARNE la grătar", 540, 1420, 850),
    (k(b(14) + 0.1), k(T2), "Ți-e foame?", 385, 800, 840),
    (k(b(18)), k(b(20.1)), "Asta e poza.", 1360, 1615, 460),
    (k(b(20.2)), k(b(23.8)), "fă-mi o reclamă din poza asta", 1392, 1630, 888),
    (k(b(24.45)), k(b(27.75)), "Strat cu strat.", 340, 610, 480),
    (k(b(28)), k(b(31.4)), "Am pus lumină, foc, fum.", 330, 592, 960),
    (k(T4 + 0.1), k(T5 - 0.1), "Putea fi burgerul tău.", 335, 706, 660),
    (k(T5), k(TF), "Comentează RUN și îți trimit ce și cum.", 350, 1020, 940),
]
motiv = "propoziție întreagă, din cel mult două rânduri; mare e un singur cuvânt"
LOVITURI = [0, 4, 12, 12.75, 13.4, 14, 17, 17.6, 24, 28, 29, 30, 32, 36, 40]
TRECERI = [4.4, 4.6, 6, 6.2, 8, 8.2, 10, 10.2]  # aparatul sare de la un ingredient la altul: cuvântul alb trece repede prin cadru
json.dump(
    {
        "cadre": 649,
        "texte": TEXTE,
        "ingaduite": {t[2]: motiv for t in TEXTE},
        "repezi": {
            "Reclama asta a pornit de la o singură poză.": "stă pe ecran din primul cadru și se vede din nou când clipul se reia",
            "CARNE la grătar": "trei cuvinte puse chiar lângă ce numesc",
        },
        "schimbari": [[k(b(n)) - 6, k(b(n)) + 9] for n in LOVITURI + TRECERI],
        "blitz": [k(b(n)) + d for n in LOVITURI + TRECERI for d in range(-2, 5)],
    },
    open(sys.argv[1], "w"),
    ensure_ascii=False,
)
