# Reaction Studio — personaje animate care reacționează la clipuri amuzante

Fabrică de conținut scurt pentru o nișă: caută clipuri amuzante, le descarcă, găsește momentul-cheie și face
video-uri verticale în care personajul nișei reacționează la fiecare clip — câte o versiune pe limbă (EN + RO).

```
clip (2–4 s) ─► personajul reacționează (2–3 s) ─► clip ─► reacție ─► …   → MP4 1080x1920 + textul postării, pe limbă
```

## TOP 8 de 1 minut (formatul principal)

```bash
python rs.py top reels/top8-1-haos.json            # → data/pets/renders/top8-1-haos-ro.mp4 și -en.mp4 (+ textul postării)
```

Teaser cu #1 și text-cârlig → #8 … #1, fiecare fază întreagă (pregătire + poantă), Doc reacționează în bulă exact la
momentul-cheie → la 4 faze, reluare cu încetinitorul în care Doc comentează ce se vede → final „Scrie numărul!”.
Planurile `reels/top8-*.json` arată cum se scrie un video (faze, reacții, efecte, replici EN + RO).

## Montajul cu ștampile: Doc Max vorbește (Remotion)

```bash
python rs.py voices                               # o dată: vocile gratuite EN + RO
(cd remotion && npm install)                      # o dată: Remotion
python rs.py reel reels/example-pets.json         # → data/pets/renders/*-en.mp4 și *-ro.mp4 (+ textul postării)
```

- **Personajul** e desenat vectorial în Remotion (`remotion/src/character/`): 15 emoții desenate distinct (ochelarii zboară
  la șoc, palma lovește fața, ochi-inimioare care bat, lacrimi de râs, privirea „deadpan” cu ochelarii pe nas), brațe cu
  gesturi, clipit, moțul care sare după mișcarea capului, buze sincronizate cu vocea.
- **Vocea**: ElevenLabs v4 prin fal.ai (râde și icnește natural; ~0,05 $ pe video) sau, fără credit, Piper (gratuit, local).
  Whisper verifică fiecare replică („clar %”) și dă timpii cuvintelor pentru subtitrări și buze.
- **Montajul** pe caz: clip cu Doc în bulă reacționând live → cadru înghețat + ștampila „DIAGNOSTIC” → Doc pe tot ecranul
  spune poanta, cu subtitrări cuvânt cu cuvânt. La final: „Următorul pacient!” + îndemn.
- **Zonele sigure** de pe Instagram sunt respectate (textul doar în x 70–930, y 290–1240). `--safe` le arată cu roșu.
- Planul (`reels/*.json`) îl scrie Claude după ce se uită la clipuri: momentele, ștampilele și poantele în EN și RO.
- Ce merge și de ce: `research/findings.md` (analiză pe 1.148 de clipuri reale de la 20 de creatori).
- Remotion e gratuit pentru persoane fizice și firme de până la 3 angajați; peste, cere licență de firmă.

## Nișe

| Nișă | Personaj | Fișier |
| --- | --- | --- |
| **pets** (activă) | Doc Max, veterinarul — ochelari, halat, stetoscop | `niches/pets.toml` |
| santier | Nea Costel, șeful de șantier | `niches/santier.toml` |

Nișa activă se alege în `config.toml` (`niche = "pets"`) sau per comandă: `python rs.py --niche santier run`.
Fișierul nișei are tot: aspectul personajului, conturile și căutările de unde vin clipurile, titlurile, îndemnurile și
hashtag-urile pe limbi, ghidul de reacții și ce evităm. O nișă nouă = copiezi `pets.toml`, îl modifici, apoi
`python rs.py --niche <nume> character build`.

## Ce face, pe scurt

| Pas | Comandă | Ce iese |
| --- | --- | --- |
| Caută | `python rs.py find` | clipuri noi în `data/library.json` (YouTube, TikTok, Instagram, Facebook, linkuri, inbox) |
| Descarcă | `python rs.py fetch` | video-uri în `data/raw/` |
| Analizează | `python rs.py scan` | scene, momentul de vârf, foaie de contact `data/<nișă>/scan/<id>.jpg` |
| Privire de ansamblu | `python rs.py overview` | o imagine cu cele mai bune momente din toate clipurile |
| Plan | `python rs.py plan` | `data/<nișă>/plans/plan-*.json` (clipuri, reacții, texte pe limbi — editabil) |
| Montaj | `python rs.py render <plan>` | `data/<nișă>/renders/*-en.mp4`, `*-ro.mp4` + `.caption.txt` pentru fiecare |
| Tot odată | `python rs.py run --videos 2` | 2 video-uri noi × fiecare limbă, din clipuri nefolosite |

Clipurile folosite sunt ținute minte în `state/used.json` (intră în git), deci nu se repetă nici între calculatoare.

## Instalare (pe calculatorul tău)

1. Python 3.11+ și ffmpeg (macOS: `brew install ffmpeg`, Windows: `winget install ffmpeg`, Ubuntu: `sudo apt install ffmpeg`).
   Pentru YouTube mai trebuie Node.js sau Deno.
2. În folderul `reaction-studio`:
   ```bash
   pip install -r requirements.txt
   python rs.py doctor --net
   ```
3. Personajele sunt deja incluse (`characters/doc-max/`, `characters/nea-costel/`). Dacă schimbi aspectul în fișierul
   nișei, refă-l cu `python rs.py character build` (~5 minute, gratuit) și poza de profil cu `python rs.py character avatar`.

## Surse de clipuri

- **Conturi TikTok** din nișă (`[search] tiktok_accounts`): ultimele clipuri ale fiecărui cont, sortate după vizualizări.
  Merge și din cloud, fără cont sau token. Reclamele și postările triste sunt sărite automat.
- **YouTube**: merge direct (căutare + descărcare) de pe calculatorul tău. Dacă cere login, exportă cookies din browser
  (`cookies_from_browser = "chrome"` în `config.toml`).
- **TikTok, Instagram, Facebook**: prin [Apify](https://apify.com) (are un plan gratuit lunar). Pune tokenul în variabila
  `APIFY_TOKEN` și pornește sursa în `config.toml` → `[sources]`. Pe TikTok/Instagram caută după hashtag-urile din
  `[search] hashtags`.
- **Linkuri**: lipește linkuri (orice site suportat de yt-dlp) în `inbox/links.txt`, câte unul pe rând.
- **Fișiere**: pune video-uri în `inbox/` (de exemplu descărcate cu un site ca savefrom).
- Un clip anume, imediat: `python rs.py add <fișier-sau-link>`.

Serverele din cloud sunt blocate de YouTube și Instagram, așa că acolo merg doar sursele Apify, linkurile directe și fișierele trimise.

## Personajul

12 reacții + o animație „privește” (pentru layout-ul split): `shock`, `worried`, `notes`, `disappointed`, `facepalm`,
`laugh`, `approve`, `cringe`, `angry`, `confused`, `aww` (ochi-inimioare, pentru animale drăguțe) și `smile`.
Fiecare are efectul ei sonor, sintetizat din cod (fără drepturi de plătit).
Vezi lista cu `python rs.py character list`, toate fețele în `characters/<nume>/preview.jpg` și poza de profil în
`characters/<nume>/avatar.png`.

**Varianta 3D cu AI** (opțional, se plătește o singură dată la fal.ai): `python rs.py character ai` arată costul estimat;
cu `--yes` generează aceleași reacții în stil de film animat, pornind de la desenul nostru. Apoi pui
`pack = "characters/nea-costel-ai"` în `config.toml`.

## Layout-uri

- `cut` (implicit) — clipul, apoi tăietură pe personaj, ca în formatul clasic „prima zi ca șef de șantier”.
- `split` — clipul sus, personajul jos: se uită la clip și reacționează exact în momentul impactului.

`python rs.py plan --layout split` sau `layout = "split"` în `config.toml`.

## Muzică

Pune melodii fără drepturi (de exemplu din YouTube Audio Library) în `music/`; la fiecare video se alege una la întâmplare,
pe fundal. Pe TikTok/Reels e de obicei mai bine să pui sunetul la modă direct din aplicație, iar atunci lasă `music = ""`.

## Automatizare

**Pe calculatorul tău** (descărcarea de pe YouTube merge cel mai bine de aici). Linux/macOS, `crontab -e`, în fiecare zi la 7:40:
```
40 7 * * * cd /calea/spre/reaction-studio && /usr/bin/python3 rs.py run --videos 1 >> data/run.log 2>&1
```
Pe Windows: Task Scheduler → acțiune `python rs.py run --videos 2`, cu folderul de pornire `reaction-studio`.

**Cu Claude** (cea mai bună calitate): cere „fă-mi un video cu Nea Costel”. Skill-ul `reaction-video` face pașii, se uită
la fiecare clip, alege reacția potrivită și îți trimite video-ul plus textul postării. Se poate pune și pe program zilnic.

## Atenție la drepturi

Clipurile găsite aparțin altor oameni. Formatul de reacție e foarte folosit, dar platformele pot da strike-uri
pentru conținut reutilizat. Ca să fie în regulă:
- dă credit autorilor (lista e în `*.credits.txt`, lângă fiecare video);
- adaugă ceva al tău (reacția, textul, comentariul) — nu reposta clipul gol;
- preferă clipuri cu licență Creative Commons sau trimise de urmăritori, și scoate imediat clipurile la care se plânge autorul.
