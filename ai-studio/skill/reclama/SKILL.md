---
name: reclama
description: Face o reclamă verticală (9:16, 10–20 de secunde, cu sunet) din filmările sau pozele dintr-un folder, în stilul S&T, cu animații, text auriu și tăieturi pe muzică. Folosește-l când cineva spune „fă-mi o reclamă”, „fă-mi un reel din filmările mele”, „montează-mi filmările astea” sau dă un folder cu filmări și o ofertă.
allowed-tools: Bash(node "${CLAUDE_SKILL_DIR}/reclama.mjs" *)
---

# Reclama by S&T

Omul îți dă un folder cu filmări și o propoziție, de exemplu „Fă-mi o reclamă. Cafea proaspătă, zilnic de la 8.” Tu alegi cadrele, scrii textul și randezi. El nu știe montaj și nu trebuie întrebat ce scene vrea. Întreabă doar dacă nu se înțelege ce vinde.

## Pașii

Scrie comenzile exact ca aici, una câte una: așa merg fără să mai ceară voie.

1. **Pregătirea.** `node "${CLAUDE_SKILL_DIR}/reclama.mjs" stare`. Dacă lipsește ceva: `npm install` în folderul skillului, iar pentru browser `npx playwright install chromium`, tot acolo (nu e nevoie dacă omul are Chrome).
2. **Uită-te la filmări.** `node "${CLAUDE_SKILL_DIR}/reclama.mjs" vezi "<folder>"`, apoi deschide toate planșele cu Read. Sub fiecare cadru scrie secunda, iar semnele de pe margini sunt la 25, 50 și 75%: cu ele afli unde e subiectul.
3. **Scrie textul înaintea scenelor** (regulile sunt mai jos).
4. **Scrie planul** în `<folder>/reclama/reclama.json`, cu Write, nu din terminal. Căile filmărilor se scriu față de plan, deci `../filmare.mp4`.
5. **Proba.** `node "${CLAUDE_SKILL_DIR}/reclama.mjs" proba "<plan>"`, apoi deschide `proba.jpg` și treci prin lista de verificare. Corectează și repetă până e curat.
6. **Randarea.** `node "${CLAUDE_SKILL_DIR}/reclama.mjs" gata "<plan>"`. Ține câteva minute, așa că dă comenzii timp (10 minute) sau pornește-o în fundal.
7. **Răspunsul.** Cel mult trei propoziții: unde e fișierul, ce scrie în reclamă și ce ai presupus. Fără detalii tehnice.

## Textul

- **Citit cap-coadă, e vorbire normală.** Fiecare scenă duce propoziția mai departe:
  „Întâi sunt boabe **verzi**. / Le prăjim **încet**, / până devin **cafea**. / O miroși din **stradă**. / Cafea proaspătă. Zilnic, de la 8.”
- În fiecare scenă, un singur cuvânt e mare, între steluțe: `"Le prăjim *încet*,"` Alege cuvântul care spune ceva și singur: lucrul, gestul sau rezultatul. Nu o zi, nu o prepoziție. Merge bine până la 9 litere.
- Textul vorbește despre **ce se vede în scena aceea**. Dacă scrie „verzi”, se văd boabe verzi.
- Cel mult 6 cuvinte pe scenă. „Tu”, diacritice, fără emoji, fără superlative.
- **Doar ce a spus omul.** Nu inventa prețuri, date, adrese, procente, păreri de clienți sau stocuri. Dacă a dat o ofertă, ea apare la sfârșit, exact cum a spus-o.

## Filmările

- Caută clipa în care se întâmplă ceva: mâna intră în cadru, se taie, se toarnă, iese abur, se deschide. Pornește cu o jumătate de secundă înainte.
- Nu folosi cadre neclare, bucăți care trec peste o tăietură (secundele apar în listă) sau cadre unde se vede marca altcuiva.
- Fiecare scenă are altă imagine. Cea mai frumoasă merge la `lumina`, iar `oferta` o continuă.
- `subiect` e punctul din filmare care trebuie văzut, `[x, y]` de la 0 la 1. Dacă se mișcă: `[[0, .7, .5], [1.5, .5, .6]]` (secunda, x, y).
- Oameni reali: nu le schimba fața sau corpul și nu scrie despre ei lucruri pe care omul nu le-a spus.

## Planul

```json
{
  "muzica": "../melodie.mp3",
  "scene": [
    { "tip": "schita",  "text": "Întâi sunt boabe *verzi*.", "film": "../boabe.mp4",  "de": 2.1, "subiect": [0.5, 0.62] },
    { "tip": "compas",  "text": "Le prăjim *încet*,",        "film": "../tambur.mp4", "de": 5.3, "subiect": [0.53, 0.52] },
    { "tip": "macheta", "text": "până devin *cafea*.",       "film": "../rasnita.mp4", "de": 0.8, "subiect": [0.57, 0.58] },
    { "tip": "lumina",  "text": "O miroși din *stradă*.",    "film": "../ceasca.mp4", "de": 4.6, "subiect": [0.46, 0.62] },
    { "tip": "oferta",  "titlu": "Cafea proaspătă", "rand": "Zilnic, de la 8.", "continua": true },
    { "tip": "final" }
  ]
}
```

| Scena | Ce face | Unde merge |
|---|---|---|
| `schita` | filmarea e desenată cu creionul, apoi o lamă de lumină o face reală | la început |
| `compas` | un compas auriu deschide filmarea într-un cerc | un gest, un detaliu |
| `macheta` | zbor printr-un oraș de machetă până la un ecran, cu literele turnate în aur | mijlocul; nu poate fi prima |
| `lumina` | beznă, apoi filmarea se vede doar prin litere și camera intră prin ele | înainte de ofertă |
| `beat` | 3–7 filmări tăiate fix pe bătaie, cu salturi și lumini; cuvântul mare stă pe loc | unde muzica lovește, ca prima scenă sau după `lumina` |
| `plansa` | toate filmările pe o planșă, una încercuită cu roșu | o singură dată, când ai mult material |
| `oferta` | `titlu` (ce vinzi), `rand` (când, unde, cât), `buton` dacă omul vrea un îndemn | penultima |
| `final` | monograma S&T sau, cu `"nume": "Cafeneaua Ana"`, numele firmei în același auriu | ultima |

- 4–6 scene, 10–18 secunde. Nu e nevoie de toate tipurile; nu pune aceeași scenă de două ori la rând.
- `de`: secunda din filmare de unde pornește scena. `marime`: cât de aproape (1 e normal, 1.3 mai aproape). `lumina`: mai luminos sau mai întunecat (1 e normal). `viteza`: 0.5 la filmările cu încetinitorul.
- `beat` are `cadre` în loc de `film`: `"cadre": [{ "film": "../roata.mp4", "de": 1.2, "subiect": [0.4, 0.5], "batai": 0.5 }, …]`. Fiecare ține o bătaie dacă nu scrii altfel. Alege cadre apropiate, cu mișcare, fiecare diferit de cel de dinainte.
- `batai`: durata scenei în bătăi. Lasă-l nescris; adaugă-l doar când proba spune că un text stă prea puțin.
- `continua: true` duce mai departe filmarea din scena de dinainte, fără tăietură.
- `muzica`: melodia pusă de om în folder; `vezi` îți spune dacă e una, iar atunci o folosești. Ritmul se găsește singur, iar tăieturile cad pe bătaie. Fără melodie se folosește tema S&T, făcută de skill.
- `"paleta": true`, sus în plan, la filmări cu neon sau culori foarte tari: le aduce spre oțel, auriu și roșu, ca toată reclama să fie dintr-o bucată.
- Culorile și fonturile sunt fixe: asta face reclamele să semene între ele. Nu le schimba.
- `"semn": false` scoate monograma mică S&T de sus, dacă omul o cere.

## Verificarea probei

- [ ] Textul, citit cap-coadă, are sens pentru cineva care nu știe despre ce e vorba.
- [ ] Se vede subiectul: nu e tăiat, nu e acoperit de text sau de degete, nu e în afara cadrului.
- [ ] Cuvântul mare se citește dintr-o privire, iar textul stă destul (altfel apare un rând cu „!”).
- [ ] Imaginea se potrivește cu textul din aceeași scenă.
- [ ] Nu apar mărci străine, numere de telefon sau fețe care nu trebuie arătate.
- [ ] Tot ce scrie vine de la om.

## Bine de știut

- La final, dacă omul a pus o melodie, spune-i că are nevoie de dreptul de a o folosi într-o reclamă.
- Dacă randarea merge greu: `--pagini 2`. Reclama e 1080×1920, 30 de cadre pe secundă, cu sunetul la nivelul cerut de Instagram.
