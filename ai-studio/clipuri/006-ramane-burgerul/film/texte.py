"""Scrie ce trebuie verificat la filmul gata: textele, cât stau întregi pe ecran, și unde imaginea are voie să se schimbe brusc.
    python3 texte.py verificare.json && python3 ../../../verifica.py film.mp4 verificare.json - foi/"""
import json, sys

s = lambda n: n * 60 / 105  # secunda bătăii n, ca în film.js
k = lambda t: round(t * 30)
MARE = lambda y: (y - 100, y + 28)  # de la căciula lui Ă până sub virgula lui Ș
A, Z = 0.2, 0.05  # un titlu urcă la locul lui în 0,2 s; la plecare se mai citește 0,05 s


def t(de, pana, text, y0, y1, lat, g):
    return (k(de), k(pana), text, y0, y1, lat, g)


TEXTE = [
    t(0, s(3.5) - 0.12 + Z, "De ce pare ieftin un burger bun?", 340, 594, 878, "1"),
    t(s(3.5) + A, s(6.9) - 0.12 + Z, "Scoate semnele de exclamare.", 340, 594, 875, "2"),
    t(s(6.9) + A, s(10.1) - 0.12 + Z, "Scoate cele cinci fonturi.", 340, 594, 640, "3"),
    t(s(10.1) + A, s(12.1) + Z, "Scoate flăcările.", 340, 468, 876, "4"),
    t(s(14) + 0.05, s(18), "Lasă burgerul.", 340, 468, 765, "5"),
    t(s(22.1) + A, s(25.35), "Se mănâncă cu două mâini.", 340, 594, 763, "6"),
    t(s(22.1) + 0.3 + A, s(25.35), "Comenzi: 07XX XXX XXX", 628, 674, 486, "6"),
    t(s(25.75), s(29.9), "Aceeași poză.", 340, 468, 747, "7"),
    t(s(25.9) + A, s(29.9), "Altă reclamă.", 466, 594, 710, "7"),
    t(s(26.8) + A, s(29.45), "De la care ai comanda?", 1270, 1337, 670, "7"),
    t(s(30.1) + A, s(37) - 0.12 + Z, "Vrei și tu una?", 340, 468, 758, "8"),
    t(s(31) + A, s(37) - 0.12 + Z, "O faci tu, cu skillul nostru.", 562, 742, 604, "8"),
    t(s(34) - 0.2, s(37) - 0.12 + Z, "Fă-mi o reclamă din poza asta", 806, 856, 591, "8"),
    t(s(34.3) + A, s(37) - 0.12 + Z, "Sau o facem împreună.", 966, 1056, 846, "8"),
    t(s(38), s(43.4), "Comentează RUN", 340, 770, 720, "9"),
    t(s(39) + A, s(43.4), "și îți trimit ce și cum.", 818, 888, 558, "9"),
    t(s(40.2) + A, s(43.4), "S&T Advertising", 1050, 1096, 503, "9"),
]
motiv = "propoziție întreagă, din cel mult două rânduri, cu o singură literă și o singură mărime de titlu"
json.dump(
    {
        "cadre": 744,
        "texte": TEXTE,
        "ingaduite": {q[2]: motiv for q in TEXTE},
        "repezi": {},
        # cât se dezlipesc hârtiile, la tăieturi și când reclama se strânge și se desface
        "schimbari": [[0, 6], [k(s(1)) - 4, k(s(1)) + 6], [k(s(2)) - 4, k(s(2)) + 6], [k(s(3.4)), k(s(14.8))]]
        + [[k(s(n)) - 2, k(s(n)) + 3] for n in (18, 19.5, 21, 22, 34, 37, 37.5, 37.75, 38)]
        + [[k(s(25.1)), k(s(27.2))], [k(s(29)), k(s(30.6))]],
        "blitz": [k(s(1)) + d for d in range(-4, 5)] + [k(s(2)) + d for d in range(-4, 5)] + list(range(k(s(3.9)), k(s(14.8)))) + [k(s(26)) + d for d in range(-4, 5)] + list(range(k(s(29)), k(s(30.6)))),
    },
    open(sys.argv[1], "w"),
    ensure_ascii=False,
)
