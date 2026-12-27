# 004 · Pe beat

Clip de 20,3 s, 1080×1920, fără voce, pe melodia dată de proprietar. **Nepostat.**

**Ideea într-o frază:** nu știi să montezi și nici nu trebuie, pentru că dintr-un singur mesaj Claude îți montează reclama.

**Pentru cine:** oameni cu o afacere mică, care au filmări și nu știu să le monteze.

**Lumea:** noapte, ploaie, asfalt ud în care se reflectă tot, faruri în ceață. Litere de aur în 3D și, pentru întrebări, marker roșu.

## Scenariul

Melodia are 154,1 bătăi pe minut. Bătaia `n` cade la `0,01 + n × 0,38936` s, iar fiecare schimbare stă pe o bătaie.

| Timp | Bătăi | Scrie | Ce se vede |
|---|---|---|---|
| 0,0–2,35 s | 0–6 | **Nu știi să montezi?** (marker roșu) | Primul cadru e un fulger, cu tunet: o mașină în beznă, în ploaie. Întrebarea se scrie singură, iar demarorul se chinuie |
| 2,35–3,9 s | 6–10 | Nici nu trebuie. | Motorul prinde și farurile se aprind pe lovitura melodiei, cerneala roșie explodează, literele de aur cad pe asfalt |
| 3,9–6,6 s | 10–17 | Scrii un singur *mesaj.* | Mesajul „Fă-mi o reclamă pentru detailing auto.” se scrie în lumină; patru ecrane se aprind pe rând. Ploaia îngheață, apoi Enter |
| 6,6–9,7 s | 17–25 | Reclama se montează *singură.* | Camera trece prin cadre. Filmarea devine un bloc de timp, tăiat de lame de lumină. Bucățile zboară într-un ecran uriaș; una primește un X roșu și cade |
| 9,7–11,7 s | 25–30 | (reclama) Mașina ta *lucește.* | Reclama adevărată, pe tot ecranul, tăiată pe bătaie |
| 11,7–12,9 s | 30–33 | Reclama e *gata.* | Camera se retrage: reclama rula pe ecranul din ploaie |
| 12,9–14,8 s | 33–38 | **Tu cât mai aștepți?** (marker roșu) | Ecranul se stinge, markerul scrie cu lumină, asfaltul o reflectă. Melodia se aude ca din altă cameră |
| 14,8–17,9 s | 38–46 | Comentează **RUN** și îți trimit skillul. | Farurile se aprind din nou. Markerul încercuiește RUN |
| 17,9–20,3 s | 46– | (final) | Monograma S&T, de aur |

## Descrierea postării

```
Nu știi să montezi? Nici nu trebuie. Scrii un singur mesaj și primești reclama, făcută din filmările tale.

Comentează RUN și îți trimit ce și cum.
```

Mesajul pentru cine comentează RUN e cel din `../003-un-rand/SCENARIU.md`.

## Melodia

Fișierul e al proprietarului și nu intră în repo. Sunt două variante ale clipului:

- **cu melodia**, gata de postat oriunde;
- **doar cu efectele**, pentru cine pune melodia din Instagram: pornește de la începutul fișierului, exact pe primul cadru. Efectele au tăria potrivită pentru melodia lăsată la maximum.

Regula Meta: în scop comercial, muzica se folosește doar cu licență; altfel clipul poate fi oprit sau rămâne fără sunet ([regulile pentru muzică](https://www.facebook.com/legal/music_guidelines)). Fără licență, muzica din [Meta Sound Collection](https://www.facebook.com/sound/collection/terms/) e permisă și în reclame, dar tăieturile ar trebui refăcute pe ritmul ei.

## Ce e real și ce e montaj

**Real:**
- Reclama e făcută de Claude cu skillul `../../skill/reclama/`, după pașii din `SKILL.md`, din șapte filmări și mesajul din clip. Planul scris de el e în `film/reclama.json`. Întreagă are 9,7 s: „Afară plouă. / Mașina ta lucește. / Detailing auto.”
- În clip se văd 3,1 s din ea, neatinse.
- Scena de tăieturi pe bătaie (`beat`) și reglajul de culori (`paleta`) au fost adăugate în skill cu ocazia asta. Le primește oricine îl instalează.

**Montaj:**
- Mesajul care se scrie e o scenă, nu o înregistrare de ecran. Terminalul adevărat se vede în 003.
- Blocul tăiat, lamele și X-ul sunt o imagine a montajului. Fețele laterale ale blocului sunt făcute chiar din filmare: fiecare coloană e o clipă.
- Mașina, ploaia de pe filmări și farurile sunt filmate. Asfaltul, ceața, ploaia din față și literele sunt 3D.
- În cadrele din lumea 3D, emblema de pe capacul roții e ștearsă. În reclamă, roata e încadrată fără ea.
- Detailingul e un exemplu, nu un client.

„Singură” e adevărat despre montaj: cadrele, textul, tăieturile și sunetul le alege Claude. Filmările le aduce omul. Unealta nu se numește în clip; o află cine comentează RUN.

## Refacerea

Din `film/`, cu skillul instalat și filmările din `../SURSE.md` puse într-un folder:

```bash
MOTOR=…/skills/reclama/motor
node …/skills/reclama/reclama.mjs gata FOLDER/reclama/reclama.json        # reclama; planul e aici, în reclama.json
python3 litere.py FONT.woff2 FONT-EXT.woff2 marker.json                   # literele markerului, cu ordinea în care se scriu
python3 pregateste.py FOLDER_FILMĂRI RECLAMA.mp4 LUCRU                    # cadrele, blocul de timp, emblema ștearsă
node mixaj.mjs MELODIE.wav FOLDER_SUNETE cu-melodie.wav doar-efecte.wav
node randeaza.mjs LUCRU cu-melodie.wav film.mp4 4
```

Verificarea: `python3 texte.py verificare.json`, apoi `python3 ../../../verifica.py film.mp4 verificare.json - foi/`.
