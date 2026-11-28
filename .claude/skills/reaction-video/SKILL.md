---
name: reaction-video
description: Face video-uri scurte (Reels/TikTok/Shorts) în care un personaj animat reacționează la clipuri amuzante dintr-o nișă — acum Doc Max, veterinarul, la animale (cont EN + cont RO). Caută clipuri (conturi TikTok, YouTube, Instagram, Facebook, linkuri), le descarcă, alege momentele bune, potrivește reacțiile și montează câte un video pe limbă, cu textul postării. Folosește-l când utilizatorul cere un video nou, „fă-mi un video cu Doc Max”, conținut pentru Instagram din nișă, să caute clipuri sau să ruleze automatizarea zilnică.
---

# Video de reacție cu personajul nișei

Unealta e în `reaction-studio/` (Python + ffmpeg); rulează comenzile din acel folder.
Formatul: clip amuzant (2–4 s) → tăietură pe personaj care reacționează (2–3 s) → următorul clip …
Rezultatul: câte un MP4 vertical 1080x1920 pentru fiecare limbă (`-en`, `-ro`), plus textul postării (`.caption.txt`).

Nișa activă e în `config.toml` (`niche = "pets"`); tot ce ține de nișă (personaj, conturi-sursă, titluri, hashtag-uri,
ghidul de reacții, ce evităm, ce vindem mai târziu) e în `niches/<nișă>.toml`. Citește fișierul nișei la început.

## 1. Pregătire (o dată pe sesiune)

```bash
cd reaction-studio
pip install -q -r requirements.txt
python rs.py doctor --net
python rs.py status
```

Dacă personajul apare cu ❌: `python rs.py character build` (~5 minute, gratuit). Reacțiile: `python rs.py character list`.

## 2. Clipuri

```bash
python rs.py find        # conturile TikTok din nișă + YouTube + inbox/ + inbox/links.txt
python rs.py fetch       # descarcă cele mai vizionate clipuri noi
python rs.py scan        # scene, momentul de vârf, foi de contact
```

- Conturile TikTok (`[search] tiktok_accounts`) merg și din cloud. YouTube: căutarea merge peste tot, descărcarea doar de pe
  calculatorul utilizatorului (din cloud dă „Sign in to confirm you’re not a bot”; nu insista).
- Clipuri sau linkuri trimise de utilizator: `python rs.py add <fișier-sau-link> [...]`.
- Reclamele și postările triste (animal mort, boală, „rainbow bridge”) sunt filtrate după titlu, dar verifică oricum.

## 3. Alegerea (aici contează judecata ta)

```bash
python rs.py overview    # o imagine cu cele mai bune 2 momente din fiecare clip nefolosit
```

Deschide `data/<nișă>/scan/overview.jpg` (Read). Pentru detalii pe un clip: `data/<nișă>/scan/<id>.jpg`, sau extrage cadre
la secunde anume (`ffmpeg -ss 40 -t 14 -i <clip> -vf "fps=1,scale=150:-1,tile=7x2" -frames:v 1 strip.jpg`).

Apoi `python rs.py plan --clips 4` și editează planul (`data/<nișă>/plans/plan-*.json`):

- Ține doar clipuri unde chiar se întâmplă ceva amuzant. Scoate: reclame, oameni care vorbesc la cameră, ecrane cu text,
  reacțiile altor creatori și tot ce e în `[guide] avoid` din fișierul nișei.
- `start`/`end`: 2,5–4,5 s, cu impactul spre final. Momentul cel mai tare merge **primul** (cârligul din prima secundă).
  `peak` = secunda impactului (contează la layout-ul `split`).
- `reaction`: după ghidul `[guide] reactions` al nișei, nu la întâmplare. Fără aceeași reacție de două ori la rând.
- Variază sursele: maximum 2 clipuri de la același autor.
- `texts.<limbă>.title` = textul de sus (scurt, pe un rând), `texts.<limbă>.cta` = întrebarea/îndemnul din descriere.
  Alege din listele nișei sau scrie unul nou, în același stil.
- `reaction_len` 2–2,6 s; ultima reacție poate fi puțin mai lungă.

## 4. Montajul

```bash
python rs.py render data/<nișă>/plans/plan-XXXX.json
```

Iese `data/<nișă>/renders/<dată>-<nișă>-en.mp4` și `-ro.mp4`, fiecare cu `.caption.txt`, plus `.credits.txt` și `.plan.json`.
Verifică 2–3 cadre (Read pe un `ffmpeg -ss <t> -frames:v 1`) înainte de livrare.
Clipurile folosite intră în `state/used.json` și nu se mai repetă. **Fă commit și push la `state/used.json`** după fiecare
rulare, ca rulările următoare (inclusiv cele din cloud) să știe ce s-a folosit.

## 5. Livrarea

- Trimite video-urile cu `SendUserFile` (display `render`), câte unul pe limbă, și textul din `.caption.txt` al fiecăruia,
  gata de copiat. Poți rescrie textul mai bine; păstrează creditele autorilor și hashtag-urile.
- RO: scrie natural, ca un om (skill-ul `caption-writer` ajută). EN: scurt, cu o întrebare care aduce comentarii.
- **Nu publica nimic** fără acordul explicit al utilizatorului pe varianta exactă (pentru publicare: skill-ul `social-publisher`).

## Rulare automată (fără judecată)

`python rs.py run --videos 2` face tot singur (caută → descarcă → analizează → plan automat → montaj EN+RO).
Când rulezi tu, preferă pașii 2–4: un plan verificat pe `overview.jpg` iese mult mai bine decât cel automat.

## Personajul

- Personajele stau în `characters/<nume>/` (un MP4 pe emoție + `character.json` + `avatar.png` pentru poza de profil).
  Aspectul e în `niches/<nișă>.toml` → `[character.look]`; după schimbare: `python rs.py character build` și
  `python rs.py character avatar`.
- O nișă nouă = un fișier nou în `niches/` (copiază `pets.toml`) + `character build` cu `--niche <nume>`.
- Varianta 3D cu AI (fal.ai): `python rs.py character ai` arată costul și nu pornește fără `--yes`. Cere acordul
  utilizatorului pe cost și verifică întâi modelele și prețurile actuale (skill-ul `fal-ai-media`).
