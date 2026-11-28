# Reaction Studio — Nea Costel reacționează

Fabrică de conținut scurt: caută clipuri cu greșeli de pe șantier, le descarcă, găsește momentul-cheie
și face un video vertical în care personajul animat **Nea Costel, șef de șantier** reacționează la fiecare clip.

```
clip (2–4 s) ─► Nea Costel reacționează (2–3 s) ─► clip ─► reacție ─► …   → MP4 1080x1920, gata de Reels/TikTok/Shorts
```

## Ce face, pe scurt

| Pas | Comandă | Ce iese |
| --- | --- | --- |
| Caută | `python rs.py find` | clipuri noi în `data/library.json` (YouTube, TikTok, Instagram, Facebook, linkuri, inbox) |
| Descarcă | `python rs.py fetch` | video-uri în `data/raw/` |
| Analizează | `python rs.py scan` | scene, momentul de vârf, foaie de contact `data/scan/<id>.jpg` |
| Plan | `python rs.py plan` | `data/plans/plan-*.json` (clipuri + reacții, editabil) |
| Montaj | `python rs.py render <plan>` | `data/renders/*.mp4` + creditele surselor |
| Tot odată | `python rs.py run --videos 2` | 2 video-uri noi, din clipuri nefolosite |

Clipurile folosite sunt ținute minte, deci fiecare video iese cu clipuri noi.

## Instalare (pe calculatorul tău)

1. Python 3.11+ și ffmpeg (macOS: `brew install ffmpeg`, Windows: `winget install ffmpeg`, Ubuntu: `sudo apt install ffmpeg`).
   Pentru YouTube mai trebuie Node.js sau Deno.
2. În folderul `reaction-studio`:
   ```bash
   pip install -r requirements.txt
   python rs.py doctor --net
   ```
3. Personajul e deja inclus (`characters/nea-costel/`). Dacă îi schimbi aspectul în `config.toml`, refă-l cu
   `python rs.py character build` (~4 minute, gratuit).

## Surse de clipuri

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

10 reacții + o animație „privește” (pentru layout-ul split): `shock`, `worried`, `notes`, `disappointed`, `facepalm`,
`laugh`, `approve`, `cringe`, `angry`, `confused`. Fiecare are efectul ei sonor, sintetizat din cod (fără drepturi de plătit).
Vezi lista cu `python rs.py character list` și toate fețele în `characters/nea-costel/preview.jpg`.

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
40 7 * * * cd /calea/spre/reaction-studio && /usr/bin/python3 rs.py run --videos 2 >> data/run.log 2>&1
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
