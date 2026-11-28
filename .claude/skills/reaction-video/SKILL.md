---
name: reaction-video
description: Face video-uri scurte (Reels/TikTok/Shorts) în care personajul animat „Nea Costel, șef de șantier” reacționează la clipuri cu greșeli de pe șantier. Caută clipuri pe YouTube, TikTok, Instagram și Facebook, le descarcă, alege momentele bune, potrivește reacția și montează video-ul final. Folosește-l când utilizatorul cere un video de reacție, conținut nou cu personajul, „fă-mi un video cu Nea Costel”, să caute clipuri de pe șantier sau să ruleze automatizarea de conținut.
---

# Video de reacție cu personajul animat

Totul se face cu unealta din `reaction-studio/` (Python + ffmpeg). Rulează comenzile din acel folder.
Formatul: clip cu o greșeală (2–4 s) → tăietură pe personaj care reacționează (2–3 s) → următorul clip …
Rezultatul e un MP4 vertical 1080x1920, cu sunet, gata de postat.

## 1. Pregătire (o dată pe sesiune)

```bash
cd reaction-studio
pip install -q -r requirements.txt
python rs.py doctor --net
```

Dacă `doctor` arată personajul cu ❌, rulează `python rs.py character build` (~4 minute, gratuit).
Reacțiile disponibile și când se potrivesc: `python rs.py character list`.

## 2. Clipuri

Alege sursa după ce merge pe mașina asta (vezi `doctor`):

- **Clipuri sau linkuri de la utilizator** (cea mai sigură cale): `python rs.py add <fișier-sau-link> [...]`.
  Fișierele încărcate în chat se adaugă direct, cu calea lor.
- **Căutare automată**: `python rs.py find` (YouTube + linkurile din `inbox/links.txt` + video-urile din `inbox/`),
  apoi `python rs.py fetch`. Pentru TikTok / Instagram / Facebook trebuie `APIFY_TOKEN` și sursa pornită în `config.toml`.
- Pe servere din cloud, YouTube și Instagram refuză de obicei descărcarea („Sign in to confirm you’re not a bot”).
  Nu insista: spune-i utilizatorului pe scurt și oferă-i variantele: rulează pe calculatorul lui, trimite clipurile/linkurile,
  sau folosește Apify. Căutarea pe YouTube (doar titluri și linkuri) merge oricum, deci îi poți da lista de linkuri găsite.

Apoi: `python rs.py scan` — găsește scenele și momentul de vârf din fiecare și face câte o foaie de contact
în `data/scan/<id>.jpg` (rânduri: început · vârf · final, cu scor; scenele statice sunt marcate „static”).

## 3. Planul (aici contează judecata ta)

```bash
python rs.py plan --clips 4            # --layout split pentru clip sus / personaj jos
```

Deschide planul (`data/plans/plan-*.json`) și **uită-te la foaia de contact a fiecărui clip** (Read pe JPG). Apoi editează planul:

- Păstrează doar clipuri în care chiar se întâmplă ceva: greșeală, cădere, improvizație, îndemânare. Scoate ecranele cu text,
  logo-urile, intro-urile, oamenii care vorbesc la cameră și **reacțiile altor creatori** (folosim doar clipul brut).
- Ajustează `start` / `end` ca să prindă pregătirea + impactul (ideal 2–4 s, impactul spre final). `peak` = secunda impactului
  (contează la layout-ul `split`).
- Alege `reaction` după ce se vede, nu la întâmplare:

| Ce se întâmplă în clip | Reacție |
| --- | --- |
| accident brusc, cădere, ceva periculos | `shock` |
| durere, lovitură („au!”) | `cringe` |
| pericol care încă se desfășoară | `worried` |
| muncă făcută prost, improvizație | `notes` sau `facepalm` |
| distrugeri, reguli încălcate | `angry` |
| situație absurdă, logică imposibilă | `confused` |
| comic, fără răniți | `laugh` |
| îndemânare, truc reușit | `approve` |
| final de video, eșec previzibil | `disappointed` |

- Nu pune aceeași reacție de două ori la rând. Primul clip = cel mai puternic (cârligul); ultimul se termină de obicei cu
  `disappointed`, `facepalm` sau `notes`.
- Nu folosi `laugh` sau `approve` când cineva pare rănit grav. Sari peste clipurile cu răni reale, sânge sau morți.
- `title` e textul de sus (implicit „Prima zi ca șef de șantier”); `caption` pe un segment = text scurt peste clip (opțional).
- `reaction_len` 2–3 s; ultima reacție poate fi puțin mai lungă (2.6–3).

## 4. Montajul

```bash
python rs.py render data/plans/plan-XXXX.json
```

Rezultatul: `data/renders/<dată>-<titlu>.mp4` + `.credits.txt` (sursele) + `.plan.json`.
Verifică 2–3 cadre (`ffmpeg -ss 2 -i video.mp4 -frames:v 1 cadru.jpg` și Read) înainte să-l dai mai departe.
Clipurile folosite sunt marcate în bibliotecă și nu mai apar în video-urile următoare.

## 5. Livrarea

- Trimite video-ul cu `SendUserFile` (display `render`).
- Scrie textul postării cu skill-ul `caption-writer` (română, cârlig în primul rând, 3–5 hashtag-uri) și pune creditele
  din `.credits.txt` („clipuri: @autor1, @autor2”).
- **Nu publica nimic** fără acordul explicit al utilizatorului pe varianta exactă. Pentru programare/publicare există skill-ul
  `social-publisher`.

## Fluxul rapid, fără judecată (pentru rulări automate)

`python rs.py run --videos 2` face totul singur (caută → descarcă → analizează → plan automat → montaj).
Când rulezi tu, preferă pașii 2–4: planul verificat pe foile de contact iese mult mai bine decât cel automat.

## Personajul

- Personajul desenat stă în `characters/nea-costel/` (un MP4 pe emoție + `character.json`). Aspectul (nume, ecuson, culori)
  se schimbă în `config.toml` → `[character.look]`, apoi `python rs.py character build`.
- Varianta cu AI (stil 3D, prin fal.ai) se face cu `python rs.py character ai` — afișează costul estimat și nu pornește fără
  `--yes`. Cere acordul utilizatorului pe cost înainte, și verifică întâi numele și prețurile modelelor actuale (skill-ul
  `fal-ai-media`) și pune-le în `config.toml` → `[ai]`. Apoi schimbă `[character] pack` pe pachetul nou.
