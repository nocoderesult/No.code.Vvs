"""Lecția fiecărui film, scrisă pe nume.

De ce (docs/KNOWHOW.md, 25 dec. 2026): din conturile de animație citite două zile la rând, cele două cu lecții pentru copii primesc
peste 200 de urmăritori la mia de aprecieri, iar cele cu glume, 4. La amândouă, părintele vede din prima ce învață copilul: numele
lecției e titlul copertei și primul rând al textului. La noi, primul rând spunea o glumă, iar lecția era ascunsă sub „mai mult”.

Numele lecției se vede în trei locuri:
- în clip, o plăcuță cât stă și titlul (primele două secunde), chiar deasupra numelui contului și a butonului „Urmărește”; la postare,
  peste filmul gata, ca titlul (kids_carlige.deasupra);
- pe copertă, numele scurt (kids_coperti.fa);
- în primul rând al textului de Instagram și Facebook (kids_film.texts), care spune și ce anume: „Învățăm culorile cu Blup: albastru,
  galben, verde.” Tot ce numește rândul se și aude în film (kids_check).

Fiecare lecție are mereu aceeași culoare și același semn, ca profilul să arate ca o colecție. Filmele fără lecție stau în FARA, cu motivul."""
from __future__ import annotations

from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter

from . import kids_scris as T

# lecția → culoarea plăcuței, numele ei în clip și numele scurt de pe copertă
LECTII = {
    "culori": {"cul": (255, 46, 120), "ro": ("CULORILE CU BLUP", "CULORI"), "en": ("COLORS WITH BLUP", "COLORS")},
    "forme": {"cul": (30, 116, 255), "ro": ("FORMELE CU BLUP", "FORME"), "en": ("SHAPES WITH BLUP", "SHAPES")},
    "numere": {"cul": (122, 62, 236), "ro": ("NUMERELE CU BLUP", "NUMERE"), "en": ("NUMBERS WITH BLUP", "NUMBERS")},
    "fructe": {"cul": (255, 104, 20), "ro": ("FRUCTELE CU BLUP", "FRUCTE"), "en": ("FRUITS WITH BLUP", "FRUITS")},
    "animale": {"cul": (18, 168, 92), "ro": ("ANIMALELE CU BLUP", "ANIMALE"), "en": ("ANIMALS WITH BLUP", "ANIMALS")},
    "haine": {"cul": (196, 28, 62), "ro": ("HAINELE CU BLUP", "HAINE"), "en": ("CLOTHES WITH BLUP", "CLOTHES")},
    "contrarii": {"cul": (0, 160, 184), "ro": ("CONTRARIILE CU BLUP", "CONTRARII"), "en": ("OPPOSITES WITH BLUP", "OPPOSITES")},
}
# filmul → lecția și primul rând al textului, în română și în engleză (None: episodul nu există în limba aceea)
FILM = {
    "toboganul-culorilor": ("culori", "Învățăm culorile cu Blup: roșu, galben, albastru.", "Learn colors with Blup: red, yellow, blue."),
    "ce-culoare-iese": ("culori", "Amestecăm culorile cu Blup: roșu și galben, galben și albastru.", "Mix colors with Blup: red and yellow, yellow and blue."),
    "trei-oite": ("numere", "Învățăm să numărăm cu Blup: unu, doi, trei.", "Learn to count with Blup: one, two, three."),
    "numara-oile": ("numere", "Învățăm să numărăm cu Blup: de la 1 la 5.", "Learn to count with Blup: from 1 to 5."),
    "zidul-cu-forme": ("forme", "Învățăm formele cu Blup: pătrat, triunghi, inimă, cerc.", "Learn shapes with Blup: square, triangle, heart, circle."),
    "zidul-cu-forme-2": ("forme", None, "Learn shapes with Blup: diamond, oval, rectangle."),
    "cand-il-imbraci-de-iarna": ("haine", "Învățăm hainele de iarnă cu Blup: șosete, pulover, cizme, geacă.", None),
    "nu-l-trezi-pe-blup": ("culori", "Învățăm culorile cu Blup: albastru, verde, roșu.", "Learn colors with Blup: blue, green, red."),
    "nu-clipi": ("numere", "Învățăm să numărăm cu Blup: de la 1 la 10.", "Learn to count with Blup: from 1 to 10."),
    "cand-se-opreste-muzica": ("culori", "Învățăm culorile cu Blup: albastru, galben, verde.", "Learn colors with Blup: blue, yellow, green."),
    "cine-a-mancat-capsuna": ("fructe", "Învățăm fructele cu Blup: căpșuna, portocala, pepenele.", "Learn fruits with Blup: strawberry, orange, watermelon."),
    "nu-lasa-turnul-sa-cada": ("culori", "Învățăm culorile cu Blup, de la mov la roșu.", "Learn colors with Blup, from purple to red."),
    "nu-i-lasa-sa-se-imbratiseze": ("culori", "Amestecăm culorile cu Blup: roșu și galben, roșu și albastru.", "Mix colors with Blup: red and yellow, red and blue."),
    "cine-e-la-usa": ("animale", "Învățăm animalele cu Blup: pisica, iepurașul, elefantul.", "Learn animals with Blup: cat, bunny, elephant."),
    "pisica-face-muu": ("animale", "Învățăm sunetele animalelor cu Blup: miau, ham, muuu.", "Learn animal sounds with Blup: meow, woof, moo."),
    "si-a-pierdut-culoarea": ("culori", "Învățăm culorile cu Blup: albastru, galben, roșu.", "Learn colors with Blup: blue, yellow, red."),
    "care-e-contrariul": ("contrarii", "Învățăm contrariile cu Blup: mare și mic, cald și rece.", "Learn opposites with Blup: big and small, hot and cold."),
    "apara-l-10-secunde": ("culori", "Învățăm culorile cu Blup: roșu, galben, albastru.", "Learn colors with Blup: red, yellow, blue."),
    "il-gasesti-pe-blup": ("fructe", "Învățăm fructele cu Blup: căpșuna, portocala, pepenele.", "Learn fruits with Blup: strawberry, orange, watermelon."),
    "cati-sunt-in-pat": ("numere", "Învățăm să numărăm cu Blup: de la 1 la 10.", "Learn to count with Blup: from 1 to 10."),
}
FARA = {
    "impodobim-bradul": "glumă de Crăciun", "cadourile-abia-maine": "glumă de Crăciun", "cea-mai-tare-jucarie": "glumă de Crăciun",
    "treaz-pana-la-miezul-noptii": "glumă de Revelion", "nu-vreau-la-baie": "glumă despre ora de baie",
}
# Secunda în care copilul vede primul răspuns al lecției (culoarea, cifra, forma sau numele), citită din cadre; None = n-are ce răspunde.
# Pe primele 36 de postări, cu cât vine mai repede, cu atât pleacă mai puțini în primele 3 secunde. Tiparul a fost găsit după ce am văzut
# cifrele, deci se verifică pe postările de după PROBA_RASPUNS: `kids_report` le compară singur (docs/KNOWHOW.md, 28 dec.)
RASPUNS = {
    "toboganul-culorilor": 3.6, "ce-culoare-iese": 1.7, "impodobim-bradul": None, "cadourile-abia-maine": None, "trei-oite": 2.9, "numara-oile": .7,
    "nu-vreau-la-baie": None, "zidul-cu-forme": 3.3, "zidul-cu-forme-2": .5, "cand-il-imbraci-de-iarna": .2, "nu-l-trezi-pe-blup": 2.8, "nu-clipi": 2.5, "cand-se-opreste-muzica": 4.2,
    "cine-a-mancat-capsuna": 5.0, "nu-lasa-turnul-sa-cada": 2.8, "nu-i-lasa-sa-se-imbratiseze": 1.7, "cine-e-la-usa": 1.8, "pisica-face-muu": 3.6,
    "cea-mai-tare-jucarie": None, "treaz-pana-la-miezul-noptii": None, "si-a-pierdut-culoarea": 5.0, "care-e-contrariul": 3.7,
    "apara-l-10-secunde": 3.3, "il-gasesti-pe-blup": 3.0, "cati-sunt-in-pat": .7,
}
PROBA_RASPUNS = "2026-12-28T10:00"
MARE, SCURT = 50, 84          # mărimea literelor în clip și pe copertă
X, Y = 84, 1590               # în clip: marginea din stânga (ca poza contului) și mijlocul; în dreapta stau butoanele aplicației
Y_JOS, Y_SUS = 1556, 355      # pe copertă: jos sau, la filmele cu titlul jos, sus (partea care se vede și pe profil: 285–1635)
PANA = {"cand-il-imbraci-de-iarna": 26}  # pleacă înainte de titlu: la 24 aterizează cu șosetele în picioare, chiar în locul ei
LOC = {"nu-lasa-turnul-sa-cada": 1612, "nu-l-trezi-pe-blup": 372}  # alt loc în clip: fața celui mov ajunge prea jos; titlul stă prea jos
LOC_COPERTA = {"cand-se-opreste-muzica": 612, "numara-oile": 570}  # alt loc pe copertă: pe pupitrul din spate; sub cifra de pe lună
_Q = 4                        # semnul se desenează de patru ori mai mare și se micșorează


def are(film: str) -> bool:
    return film in FILM


def rand(film: str, lang: str) -> str | None:
    """Primul rând al textului: ce învață copilul din filmul ăsta."""
    return FILM[film][1 if lang == "ro" else 2] if film in FILM else None


def cand_raspunde(film: str) -> str:
    """Cât de repede vine primul răspuns al lecției, în trei trepte."""
    s = RASPUNS.get(film)
    return "mai târziu sau deloc" if s is None or s >= 3.4 else "până în 2 s" if s <= 2 else "la 2–3,4 s"


@lru_cache(None)
def semn(fel: str, d: int) -> Image.Image:
    """Desenul lecției pe un rotund alb cu diametrul d."""
    n = d * _Q; u = n / 100; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); D = ImageDraw.Draw(im)
    rosu, galben, albastru, verde = (236, 38, 52, 255), (255, 206, 16, 255), (34, 120, 255, 255), (46, 190, 84, 255)
    rot = lambda x, y, rx, k, ry=None: D.ellipse(((x - rx) * u, (y - (ry or rx)) * u, (x + rx) * u, (y + (ry or rx)) * u), fill=k)  # noqa: E731
    D.ellipse((0, 0, n - 1, n - 1), fill=(255, 255, 255, 255))
    if fel == "culori":
        rot(50, 33, 18, rosu); rot(33, 62, 18, galben); rot(67, 62, 18, albastru)
    elif fel == "forme":
        P = [(50, 18), (65, 42), (35, 42)]; D.rounded_rectangle((20 * u, 49 * u, 46 * u, 75 * u), 4 * u, fill=albastru); rot(66, 62, 14, rosu)
        D.line([(x * u, y * u) for x, y in (*P, P[0], P[1])], fill=galben, width=int(6 * u), joint="curve"); D.polygon([(x * u, y * u) for x, y in P], fill=galben); [rot(x, y, 3, galben) for x, y in P]
    elif fel == "numere":
        for x, y, c, k in ((25, 46, "1", rosu), (49, 54, "2", verde), (74, 46, "3", albastru)): D.text((x * u, y * u), c, font=T.font(int(38 * u)), fill=k, anchor="mm")
    elif fel == "fructe":
        rot(50, 57, 27, (255, 138, 12, 255)); rot(41, 48, 7, (255, 186, 92, 255)); D.line([(50 * u, 32 * u), (52 * u, 20 * u)], fill=(120, 74, 30, 255), width=int(5 * u))
        f = Image.new("RGBA", (int(30 * u), int(16 * u)), (0, 0, 0, 0)); ImageDraw.Draw(f).ellipse((0, 0, f.width - 1, f.height - 1), fill=verde); im.alpha_composite(f.rotate(24, expand=True, resample=Image.BICUBIC), (int(53 * u), int(14 * u)))
    elif fel == "animale":
        k = (112, 62, 210, 255); rot(50, 63, 19, k, 16)
        for x, y, r in ((24, 47, 8), (40, 31, 9), (60, 31, 9), (76, 47, 8)): rot(x, y, r, k, r * 1.25)
    elif fel == "haine":
        D.pieslice((25 * u, 29 * u, 75 * u, 93 * u), 180, 360, fill=verde); D.rounded_rectangle((19 * u, 57 * u, 81 * u, 74 * u), 8 * u, fill=galben); rot(50, 27, 9.5, galben)
    elif fel == "contrarii":
        for x, s, k in ((35, 1, rosu), (65, -1, albastru)):
            D.polygon([(x * u, (50 - 30 * s) * u), ((x - 15) * u, (50 - 7 * s) * u), ((x + 15) * u, (50 - 7 * s) * u)], fill=k); a, b = sorted(((50 - 9 * s) * u, (50 + 28 * s) * u)); D.rounded_rectangle(((x - 6) * u, a, (x + 6) * u, b), 3 * u, fill=k)
    return im.resize((d, d), Image.LANCZOS)


def masuri(film: str, lang: str, scurt: bool = False) -> tuple[int, int]:
    """Lățimea și înălțimea plăcuței, cu tot cu semn, fără umbră."""
    m = SCURT if scurt else MARE; h = int(int(m * T.CAP) * 2.02); d = int(h * 1.24)
    return d + int(h * .24) + int(T.lat(LECTII[FILM[film][0]][lang][scurt], m)) + int(h * .50), d


@lru_cache(None)
def eticheta(film: str, lang: str, scurt: bool = False) -> Image.Image:
    """Plăcuța: semnul pe un rotund alb, puțin mai înalt decât ea, apoi numele lecției cu alb, pe culoarea ei. În jur, 40 px de aer pentru umbră."""
    fel = FILM[film][0]; cul, t, m = LECTII[fel]["cul"], LECTII[fel][lang][scurt], SCURT if scurt else MARE
    w, d = masuri(film, lang, scurt); c = int(m * T.CAP); h = int(c * 2.02); A = 40; W, H = w + 2 * A, d + 2 * A; im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); y = A + (d - h) / 2

    def pilula(jos: float) -> Image.Image:
        o = Image.new("L", im.size, 0); ImageDraw.Draw(o).rounded_rectangle(((A + d * .28) * 2, y * 2, (W - A) * 2, (y + h - jos) * 2), radius=h, fill=255); return o
    tot = pilula(0); T._strat(im, tot.filter(ImageFilter.GaussianBlur(22)), (8, 2, 24), .62, 12)
    im.paste((*(int(v * .72) for v in cul), 255), (0, 0), tot); im.paste((*cul, 255), (0, 0), pilula(h * .09))  # muchia de jos, mai închisă: pare groasă, ca o jucărie
    T.scrie(ImageDraw.Draw(im), t, (A + d + h * .24) * 2, (H / 2 + c / 2 - h * .03) * 2, m * 2, (255, 255, 255, 255))
    o = Image.new("L", im.size, 0); ImageDraw.Draw(o).ellipse((A * 2, A * 2, (A + d) * 2, (A + d) * 2), fill=255); T._strat(im, o.filter(ImageFilter.GaussianBlur(12)), (8, 2, 24), .45, 6); im.alpha_composite(semn(fel, d * 2), (A * 2, A * 2))
    return im.resize((W, H), Image.LANCZOS)


def cutia(film: str, lang: str) -> tuple[float, float, float, float]:
    """Unde stă plăcuța în clip: x0, y0, x1, y1."""
    w, d = masuri(film, lang); y = LOC.get(film, Y); return X, y - d / 2, X + w, y + d / 2


def pana_la(film: str, titlu: int) -> int:
    """Cadrul la care pleacă plăcuța: odată cu titlul sau mai devreme, unde ar sta peste ceva ce tocmai se întâmplă."""
    return PANA.get(film, titlu)


def pune(im: Image.Image, film: str, lang: str, f: int, pana: int):
    """Plăcuța la cadrul f al clipului: e acolo din primul cadru, se așază în opt cadre, mai tresare o dată la o secundă și pleacă odată cu titlul."""
    pana = pana_la(film, pana)
    if film not in FILM or not 0 <= f < pana: return
    z = eticheta(film, lang); k = 1 + .10 * (1 - min(1, f / 8)) ** 2
    if 20 <= f < 30: k += .055 * (1 - abs(f - 24.5) / 5)
    if f >= pana - 4: k = (.90, .68, .40, .14)[f - pana + 4]
    x0, y0, x1, y1 = cutia(film, lang); T.lipeste(im, z if abs(k - 1) < .001 else z.resize((max(1, round(z.width * k)), max(1, round(z.height * k))), Image.LANCZOS), (x0 + x1) / 2, (y0 + y1) / 2)


def loc_coperta(film: str, lang: str, y_titlu: float) -> tuple[float, float, float, float]:
    """Unde stă numele scurt pe copertă: x0, y0, x1, y1 (jos; la filmele cu titlul jos, sus)."""
    w, d = masuri(film, lang, True); y = LOC_COPERTA.get(film, Y_SUS if y_titlu > 960 else Y_JOS); return T.W / 2 - w / 2, y - d / 2, T.W / 2 + w / 2, y + d / 2


def pe_coperta(im: Image.Image, film: str, lang: str, y_titlu: float):
    if film not in FILM: return
    x0, y0, x1, y1 = loc_coperta(film, lang, y_titlu); T.lipeste(im, eticheta(film, lang, True), (x0 + x1) / 2, (y0 + y1) / 2)
