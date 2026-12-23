---
name: reaction-video
description: Face video-uri scurte (Reels/TikTok/Shorts) în care Doc Max, veterinarul animat, reacționează la clipuri amuzante cu animale — vorbește (voce + buze sincronizate), râde, pune „diagnostice”, cu subtitrări cuvânt cu cuvânt în zonele sigure de pe Instagram, montat în Remotion, câte o versiune EN și RO. Caută clipurile (conturi TikTok, outlieri validați de public), le verifică cadru cu cadru, scrie poantele și randează. Folosește-l când utilizatorul cere un video nou, „fă-mi un video cu Doc Max”, conținut pentru Instagram din nișă sau automatizarea zilnică.
---

# Video de reacție cu Doc Max (montaj Remotion)

**Formatul principal: „TOP 8” de ~1 minut** (`python rs.py top reels/<plan>.json`): teaser cu #1 + text-cârlig →
#8 … #1 (fiecare fază are pregătirea ȘI poanta, Doc reacționează în bulă exact la momentul-cheie, cu efect sonor) →
la 4 faze, reluare cu încetinitorul în care Doc comentează exact ce se vede → final cu „Scrie numărul!”.
Exemple de planuri: `reels/top8-*.json`. Regula de aur a utilizatorului: **video-ul trebuie să aibă logică** —
replica lui Doc descrie ce e pe ecran în acel moment; fără tăieturi fără pregătire; fiecare video cu clipuri diferite
(planurile verifică să nu se repete un clip). Formatul mai vechi, cu ștampile și Doc pe tot ecranul, e `rs.py reel`.

Unealta e în `reaction-studio/`. Fluxul „top” e `python rs.py reel <plan.json>`: Doc Max animat în Remotion, cu voce,
buze sincronizate, ștampile și subtitrări. (Montajul vechi, simplu, `rs.py run/render`, rămâne doar ca rezervă.)
Citește la început `niches/<nișă>.toml` (nișa activă e în `config.toml`) și `research/findings.md` (ce merge și de ce).

## 1. Pregătire

```bash
cd reaction-studio
pip install -q -r requirements.txt
python rs.py voices                         # vocile gratuite EN + RO (o dată)
(cd remotion && npm install --no-audit --no-fund)
python rs.py doctor --net
```

Vocea: `--engine auto` încearcă ElevenLabs v4 prin fal.ai (cea mai bună: râde, icnește, accent natural) și trece pe Piper
(gratuit) dacă fal.ai nu are credit. Spune-i utilizatorului ce voce a ieșit.

## 2. Clipuri amuzante (validate de public)

YouTube: căutarea merge de oriunde, dar descărcarea e blocată pe serverele din cloud („nu ești robot”) — nu încerca
să ocolești verificarea. Variante legitime: rulează pe calculatorul utilizatorului (cere atașarea unui folder prin
Remote Control) sau primește de la el linkuri/fișiere (`python rs.py add <fișier>`). Din cloud, sursa care merge e TikTok
(conturile din nișă + creatorii găsiți prin `research/discover.py`, care pornește de la cele mai vizionate YouTube Shorts).
Evită conturile care licențiază clipuri (FailArmy, The Dodo, The Pet Collective, Newsflare) — dau claim-uri.

```bash
python rs.py find && python rs.py fetch && python rs.py scan
```

Pentru clipuri mai bune: `research/analyze.py` măsoară fiecare clip față de media contului lui; outlierii (3×+) sunt cei
pe care publicul i-a găsit amuzanți. Reia analiza cu conturi noi când vrei (vezi `research/fetch_meta.sh`).
Apoi `python rs.py overview` și, pentru fiecare candidat, o bandă de cadre la 0,5 s ca să găsești exact momentul:
`ffmpeg -ss <s> -t 8 -i <clip> -vf "fps=2,scale=120:-1,tile=8x2" -frames:v 1 banda.jpg` (Read pe imagine).

Pentru TOP 8 alege 8 faze pe video; benzile de verificare: `research/strips.py` (10 cadre pe tot clipul) și
`research/windows.py` (12 cadre în fereastra aleasă). Fiecare fază: 3–7 s, cu pregătire + poantă, `peak` = poanta.
Câmpuri opționale: `crop_top` / `crop_bottom` (ex. 0.21 / 0.15) taie titlurile, etichetele sau stickerele arse în clip
de alte conturi (o etichetă „#4” străină strică numărătoarea); verifică pe un cadru cu `drawgrid` unde stau.
Reluarea: `replay.at` = secunda pe care se centrează, `replay.speed` = 0.5 (încetinitor, implicit) sau 1.0 pentru scene
care spun o poveste (ex. fursecuri arse → bucătarul mândru); replica trebuie să urmeze ordinea din imagine.
Pune reluarea înainte de textele arse în clip, ca subtitrările lui Doc să nu se suprapună peste ele. Reacțiile din bulă: `shock`, `laugh`, `aww`,
`confused`, `horror`, `gasp`, `cringe`, `deadpan`, `smug`, `proud`; efecte: `boom`, `boing`, `gulp`, `sparkle`,
`ding`, `record_scratch`. Fără râs „vorbit” cu vocea Piper (sună robotic) — râsul e doar desenat.
Pentru formatul vechi (`reel`) alege 3 cazuri (video de ~25–30 s). Primul = cel mai puternic (cârligul). Sari peste: reclame, clipuri triste/bolnavi,
droguri, animale în pericol real, conținut cu filigran de licențiere când e pentru postare reală (spune-i utilizatorului).

## 3. Planul și poantele (aici e umorul)

Copiază `reels/example-pets.json` și completează-l. Pentru fiecare caz:
- `clip`, `start`, `end` (2,5–4 s), `peak` = secunda momentului (aici îngheață cadrul și cade ștampila).
- `live` = reacția din bulă în momentul-cheie (`gasp`, `laugh`, `aww`, `shock`, `cringe`, `confused`, `horror`) +
  opțional `live_line` (`[gasps]`, `[laughs]`).
- `stamp` pe limbi: `[eticheta, textul]`, ex. `["DIAGNOSIS", "STEALTH MODE: FAILED"]` — scurt, max ~22 caractere.
- `expr` = emoția lui Doc când vorbește: `deadpan` (sec, cea mai amuzantă), `diagnose` (clipboard), `smug`, `aww`,
  `horror`, `facepalm`, `confused`, `proud`, `talk`.
- `line` pe limbi = poanta, **o idee, 6–12 cuvinte**, cu etichete `[laughs]`, `[gasps]`, `[sighs]`. Expresia trece singură
  în râs/icnet exact când se aude.

Cum scrii poantele (din cercetare): tratează animalul ca pe un om cu motive ascunse și dă-i un „diagnostic” medical
serios pentru o prostie evidentă. Livrare seacă, apoi râde. Fără batjocură la adresa stăpânilor. Exemple:
„Domnule, te VĂD. Ochii închiși nu sunt o deghizare. [laughs]” · „Fața asta? E un câine care tocmai a gustat trădarea.”
Română: scrie natural, ca la noi, nu traducere. Vocea Piper înghite cuvintele scurte puse singure între puncte
(„Șmecher. Respect.” → „Foarte șmecher. Îl respect.”) și citește greșit cuvintele străine („beagle” → „câine”);
cifrele scrise de Whisper („100 %”) nu sunt greșeli. Ținta: „clar” ≥ 90% la fiecare replică.
`hook` = textul de pe primul clip (curiozitate, ≤ 40 caractere), `caption`/`cta` = descrierea postării.

## 4. Randare și verificare (obligatoriu înainte de livrare)

```bash
python rs.py reel reels/<plan>.json --safe      # verificare: zonele acoperite de Instagram apar cu roșu
python rs.py reel reels/<plan>.json             # finalul, EN + RO
```

Verifică singur, nu presupune:
1. În log, fiecare replică are „clar ≥ 85%” (Whisper a auzit ce trebuia). Sub 85%: reformulează și randează din nou.
2. Foaie de cadre: `ffmpeg -i <video> -vf "fps=1.5,scale=150:-1,tile=8x5" -frames:v 1 foaie.jpg` și Read pe ea:
   textul doar în afara zonelor roșii (în varianta `--safe`), subtitrări lizibile, diacritice corecte, fără cadre negre,
   ștampila pe cadrul înghețat, emoția potrivită cu momentul.
3. Volumul: ~-14 LUFS (`ffmpeg -i video.mp4 -af ebur128 -f null -`).

## 5. Livrare

Trimite fiecare video cu `SendUserFile` (display `render`) și textul din `.caption.txt` (completat cu creditele).
Nu publica nimic fără acordul explicit al utilizatorului pe varianta exactă.

## Personajul (cod)

`remotion/src/character/`: `DocMax.tsx` (desen + animație: anticipare, depășire, mișcare secundară, clipit, sincronizare
buze din foneme + volum), `expressions.ts` (cele 15 emoții și pozițiile brațelor), `parts.tsx` (mâini, culori).
Verificare vizuală a tuturor emoțiilor: `cd remotion && npx remotion still src/index.ts CharacterSheet foaie.png --frame=40`.
