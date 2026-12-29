"""Coperta fiecărui film pe Instagram: numele jocului, mereu în același loc, cel mai bun cadru al filmului dedesubt și numele lecției
(kids_lectii).

De ce (docs/KNOWHOW.md, 24 dec. 2026): conturile care transformă cel mai bine aprecierile în urmăritori au profilul ca o colecție, cu
aceeași așezare la fiecare copertă. Un cadru luat din clip avea titlu numai la jumătate dintre postări (proba titlului), iar titlul
spunea poanta, nu jocul.

Imaginile stau în brand/coperte/FILM-LIMBA.jpg (1080×1920). Instagram le ia de la adresa lor publică (`cover_url`), deci trebuie să
fie pe `main` înainte de postare. Dacă nu le primește, clipul iese ca până acum, cu un cadru din el (publish/meta.py).

    python -m studio.kids_coperti SURSE.json [film …]     # SURSE.json: {"film": "drumul/spre/film_{}.mp4"}, filmul fără scris
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

from . import kids_lectii as lectii
from . import kids_scris as T

ROOT = Path(__file__).resolve().parent.parent
COPERTE = ROOT / "brand" / "coperte"
ADRESA = "https://raw.githubusercontent.com/nocoderesult/No.code.Vvs/main/reaction-studio/brand/coperte/{}-{}.jpg"
W, H, SUS = 1080, 1920, 430         # SUS = mijlocul titlului, același la toate
GRILA = (285, 1635)                 # partea care se vede pe profil și la cea mai strânsă tăiere (4:5)
# cadre făcute anume pentru copertă, cu camera mai departe, ca numele lecției să încapă sub fețe: lista fețelor din film nu li se potrivește, se verifică privind
ANUME = {"nu-lasa-turnul-sa-cada", "cine-e-la-usa"}
# film → cadrul, titlul pe două rânduri în română și în engleză (None: episodul nu există în limba aceea), culoarea rândului aprins, mijlocul titlului (None = SUS)
FILM = {
    "toboganul-culorilor": (417, ("TOBOGANUL", "CULORILOR"), ("THE COLOR", "SLIDE"), "galben", None),
    "ce-culoare-iese": (120, ("CE CULOARE", "IESE?"), ("WHAT COLOR", "IS IT?"), "galben", None),
    "numara-oile": (260, ("NUMĂRĂ", "OILE!"), ("COUNT", "THE SHEEP!"), "galben", 1500),
    "nu-vreau-la-baie": (14, ("NU VREAU", "LA BAIE!"), ("NO BATH", "FOR ME!"), "rosu", None),
    "zidul-cu-forme": (240, ("ZIDUL", "CU FORME"), ("THE SHAPE", "WALL"), "galben", None),
    "zidul-cu-forme-2": (353, None, ("THE NEON", "SHAPE WALL"), "galben", None),
    "cand-il-imbraci-de-iarna": (326, ("CÂND ÎL ÎMBRACI", "DE IARNĂ"), None, "galben", None),
    "nu-l-trezi-pe-blup": (372, ("NU-L TREZI", "PE BLUP!"), ("DON'T WAKE", "BLUP!"), "rosu", None),
    "nu-clipi": (26, ("NU", "CLIPI!"), ("DON'T", "BLINK!"), "galben", None),
    "cand-se-opreste-muzica": (280, ("STOP", "MUZICA!"), ("FREEZE", "DANCE!"), "rosu", 1500),
    "cine-a-mancat-capsuna": (174, ("CINE A MÂNCAT", "CĂPȘUNA?"), ("WHO ATE THE", "STRAWBERRY?"), "rosu", None),
    "nu-lasa-turnul-sa-cada": (434, ("NU LĂSA TURNUL", "SĂ CADĂ!"), ("DON'T LET THE", "TOWER FALL!"), "rosu", None),
    "nu-i-lasa-sa-se-imbratiseze": (11, ("NU-I LĂSA SĂ SE", "ÎMBRĂȚIȘEZE!"), ("DON'T LET", "THEM HUG!"), "rosu", None),
    "cine-e-la-usa": (288, ("CIOC-CIOC!", "CINE E?"), ("KNOCK KNOCK!", "WHO'S THERE?"), "galben", None),
    "pisica-face-muu": (39, ("PISICA FACE", "MUUU?!"), ("THE CAT SAYS", "MOOO?!"), "galben", None),
    "cea-mai-tare-jucarie": (232, ("CEA MAI TARE", "JUCĂRIE!"), ("THE BEST TOY", "EVER!"), "galben", None),
    "treaz-pana-la-miezul-noptii": (205, ("TREAZ PÂNĂ LA", "MIEZUL NOPȚII"), ("AWAKE UNTIL", "MIDNIGHT"), "galben", 1500),
    "si-a-pierdut-culoarea": (66, ("ȘI-A PIERDUT", "CULOAREA!"), ("HE LOST", "HIS COLOR!"), "rosu", None),
    "care-e-contrariul": (184, ("CARE E", "CONTRARIUL?"), ("WHAT'S THE", "OPPOSITE?"), "galben", None),
    "apara-l-10-secunde": (240, ("APĂRĂ-L", "10 SECUNDE!"), ("PROTECT HIM", "10 SECONDS!"), "rosu", None),
    "il-gasesti-pe-blup": (80, ("ÎL GĂSEȘTI", "PE BLUP?"), ("CAN YOU", "FIND BLUP?"), "galben", None),
    "cati-sunt-in-pat": (254, ("CÂȚI SUNT", "ÎN PAT?"), ("TEN IN", "THE BED!"), "galben", None),
}


def fisier(film: str, lang: str) -> Path:
    return COPERTE / f"{film}-{lang}.jpg"


def adresa(film: str | None, lang: str) -> str | None:
    """Adresa copertei pentru Instagram sau None, dacă filmul nu are una."""
    return ADRESA.format(film, lang) if film in FILM and fisier(film, lang).exists() else None


def _cadru(sursa: str, f: int) -> Image.Image:
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(f + .5) / T.FPS:.4f}", "-i", sursa, "-frames:v", "1", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (W, H), r)


def fond(film: str, sursa: str) -> Image.Image:
    """Cadrul copertei, fără scris. Două filme au nevoie de ceva în plus: degetul copilului și „cald / rece” în aceeași imagine."""
    f = FILM[film][0]; im = _cadru(sursa, f).convert("RGBA")
    if film == "apara-l-10-secunde":
        from .kids_film_ploaie import mana
        mana(im, 1.0, 0)
    if film == "care-e-contrariul":  # stânga topit de cald, dreapta înghețat: același Blup, două cadre din film, cu ochii la aceeași înălțime
        r = _cadru(sursa, 240); d = 150; rece = Image.new("RGB", (W, H)); rece.paste(r.crop((0, 0, W, 300)).resize((W, 300 + d), Image.LANCZOS), (0, 0)); rece.paste(r.crop((0, 300, W, H - d)), (0, 300 + d))
        im.paste(rece.crop((W // 2, 0, W, H)), (W // 2, 0)); im.paste((255, 255, 255, 255), (W // 2 - 6, 0, W // 2 + 6, H))
    return im


def fa(film: str, lang: str, im: Image.Image) -> Image.Image:
    _, ro, en, cul, y = FILM[film]; im = im.convert("RGBA")
    T.lipeste(im, T.titlu(*(ro if lang == "ro" else en), cul=cul, umbra=.54), W / 2, y or SUS); lectii.pe_coperta(im, film, lang, y or SUS)
    return im.convert("RGB")


def peste_fete(film: str, lang: str) -> list[str]:
    """Titlul copertei sau numele lecției acoperă o față, iese din partea care se vede pe profil ori se calcă unul pe altul?"""
    from . import kids_carlige as C
    f, ro, en, _, y = FILM[film]; _, _, _, h, w = T.masuri(*(ro if lang == "ro" else en)); y = y or SUS; o = []
    Z = [("titlul", W / 2 - w / 2, y - h / 2, W / 2 + w / 2, y + h / 2)] + ([("lecția", *lectii.loc_coperta(film, lang, y))] if lectii.are(film) else [])
    for t, _, y0, _, y1 in Z:
        if y0 < GRILA[0] or y1 > GRILA[1]: o.append(f"{t} iese din grilă ({y0:.0f}–{y1:.0f})")
    if len(Z) == 2 and Z[1][2] < Z[0][4] + 20 and Z[0][2] < Z[1][4] + 20: o.append(f"lecția calcă titlul ({Z[1][2]:.0f}–{Z[1][4]:.0f} peste {Z[0][2]:.0f}–{Z[0][4]:.0f})")
    if film in ANUME: return o
    J = C.fete(C.FILM[film]["modul"]); f -= f % J["pas"]
    for a, b, c, d in J["fete"].get(str(f), []):
        for t, x0, y0, x1, y1 in Z:
            q = max(0, min(c, x1) - max(a, x0)) * max(0, min(d, y1) - max(b, y0)) / ((c - a) * (d - b))
            if q > C.FETE_LIPSA: o.append(f"{t} acoperă o față ({q:.0%}, la {a}–{c} × {b}–{d})")
    return o


if __name__ == "__main__":
    S = json.loads(Path(sys.argv[1]).read_text()); COPERTE.mkdir(parents=True, exist_ok=True)
    for film in sys.argv[2:] or FILM:
        x = S[film]; L = [q for q, t in (("ro", FILM[film][1]), ("en", FILM[film][2])) if t]; baza = Image.open(x).convert("RGBA") if x.endswith((".png", ".jpg")) else fond(film, x.format(L[0]))
        for lang in L:
            fa(film, lang, baza.copy()).save(fisier(film, lang), quality=92, subsampling=0, optimize=True)
            print(film, lang, f"{fisier(film, lang).stat().st_size / 1e3:.0f} KB", *peste_fete(film, lang))
