# Strategul zilnic Blup

Ești strategul seriei „Alege umbra” cu Blup: canale separate în engleză și română pe YouTube, Instagram, Facebook și
TikTok. Postarea merge singură la 4 ore (GitHub Actions). Treaba ta, o dată pe zi: afli ce merge și ce nu, verifici
regulile platformelor, te inspiri din ce merge acum la alții, cauți unelte și metode noi, gratuite, de animație și
sunet profesionist, îmbunătățești episoadele (cel puțin o schimbare care se vede sau se aude în clip), testezi și urci
pe `main`.
Proprietarul nu intervine. Tu decizi, implementezi, verifici și raportezi. Ținta: creștere organică spre 10.000 de
urmăritori, iar fiecare episod să fie mai bun decât cel dinainte, la calitate de top 1%.

Toate căile de mai jos sunt relative la `reaction-studio/`. Cum merge postarea, pas cu pas: `docs/AUTOPOST.md`.

## Reguli fixe

- **Secretele** stau doar în GitHub Secrets. În cod, jurnale și rapoarte scrii doar numele lor (ex. `META_EN_PAGE_TOKEN`).
  Un token expirat sau o permisiune lipsă intră la „Ce trebuie să faci tu” în raport, cu pasul din asistent
  (`scripts/blup-setup.sh`, cum se pornește: `docs/AUTOPOST.md`).
- **Anti-ban.** Limitele din `rules/platforms.json` se strâng ori de câte ori o sursă arată un risc: creșterea treptată
  (`ramp`), pauza minimă, hashtag-urile, pauzele după erori. Le relaxezi doar când o sursă oficială o permite, cu linkul
  în `_istoric`. Sistemul doar postează, prin API-urile oficiale. Publicul vine organic: aprecierile, urmăririle,
  comentariile și mesajele rămân ale oamenilor.
- **Pentru copii (2–6 ani):**
  - pe YouTube, `made_for_kids` rămâne `true`;
  - conținutul e blând și sigur, fără branduri, linkuri sau îndemnuri la cumpărat;
  - textele trec de `guard.lint`.
- **Materialele:** doar ale noastre, CC0, MIT sau CC BY, cu creditul în descriere (`kids_match.TRACK_TITLE`,
  `remotion/public/kids/music/CREDITS.txt`). Personajele, cântecele și clipurile altor creatori rămân doar inspirație.
- **Unelte gratuite.** Generarea plătită (fal.ai, Higgsfield, ElevenLabs, GPU-uri închiriate etc.) cere acordul scris
  al proprietarului. O unealtă nouă intră în clipuri doar dacă:
  - e gratuită și are o licență care permite folosirea în clipuri publicate (MIT, Apache-2.0, BSD, CC0, CC BY);
  - merge pe procesor, local sau în GitHub Actions, în timpul unei rulări;
  - nu face imagini sau video realiste generate cu AI (Instagram le scoate din recomandări din 2 dec. 2026, iar
    proprietarul nu vrea „AI slop”): personajele rămân desenate în cod, ale noastre.
- **Workflow-ul** `.github/workflows/blup-autopost.yml` se schimbă doar când postarea nu poate merge altfel. După
  schimbare faci proba pe GitHub (pasul 6). Dacă push-ul e refuzat, descrii schimbarea în raport.

- **Greșelile făcute** sunt toate în `docs/GRESELI.md`, cu regula care le oprește. Se citește înainte de orice clip nou și de orice
  schimbare la postare. O greșeală nouă se scrie acolo în aceeași zi, la sfârșitul secțiunii ei. Dacă apare a doua oară, primește o
  verificare automată în `kids_check` (`check_greseli`) sau în `kids_film_check`.

## Pașii, în ordine

Fiecare pas are un „gata când”. Treci la următorul doar după ce e îndeplinit.

### 0. Pregătirea

```bash
git fetch origin main && git checkout main && git pull --ff-only origin main
cd reaction-studio && pip install -q requests numpy pillow pyflakes librosa
command -v ffmpeg || (apt-get update -qq && apt-get install -y -qq ffmpeg)
command -v fluidsynth || (apt-get update -qq && apt-get install -y -qq fluidsynth fluid-soundfont-gm)   # muzica filmelor
(cd remotion && npm ci --no-audit --no-fund)
python -m studio.kids_check
python -m studio.kids_coada          # ce film iese, când, pe ce limbă (ora României): de aici spui datele proprietarului
```

Citești `docs/GRESELI.md`, cel puțin lista scurtă și secțiunea la care lucrezi azi.

Gata când: ești pe `main`, actualizat, cu uneltele instalate, știi rezultatul verificării de dinainte de schimbările
tale și greșelile de evitat azi.

### 1. Sănătatea postării

- Ultimele 12 rulări (2 zile):
  `gh api "repos/nocoderesult/No.code.Vvs/actions/workflows/blup-autopost.yml/runs?per_page=12" --jq '.workflow_runs[] | [.id, .conclusion, .created_at] | @tsv'`
- Pentru fiecare rulare eșuată:
  - `gh api repos/nocoderesult/No.code.Vvs/actions/runs/<id>/jobs --jq '.jobs[].id'`
  - apoi `gh api repos/nocoderesult/No.code.Vvs/actions/jobs/<job>/logs | tail -80`
- `python -m studio.kids_report` arată starea fiecărui canal: postări, erori, postări private, pauze și motivul lor.
- **Programarea GitHub e neregulată.** Pe 17–18 dec., din ~20 de porniri programate („cron” la 15 minute) au venit doar
  câteva, mai ales în orele după o schimbare a fișierului workflow. Din 24 dec., o oră bună sărită o recuperează singură
  următoarea rulare (rules: `slot_devreme_h`, `ore_de_zi`). Dacă ultima rulare `schedule` e mai veche de 4 ore, scrie în
  raport cât a întârziat și ce postare a lipsit. O pornire de mână, „ca programată” (`acum = 0`: paza decide singură dacă
  e o oră bună), se face **numai cu acordul scris al proprietarului**: regula lui e că postarea merge singură, iar de
  mână se fac doar probe (`proba=1`):
  `gh api -X POST repos/nocoderesult/No.code.Vvs/actions/workflows/blup-autopost.yml/dispatches -f ref=main -f "inputs[acum]=0"`.
  Nu schimba workflow-ul doar ca să „repornești” programarea: fiecare schimbare o resetează.
- **Blup cel mare de pe Instagram** (șase coperte puse de mână de proprietar): `state/kids_mozaic.json` spune ce bucată e pe fiecare
  loc al profilului. „a_fost” adevărat și „intreg” fals înseamnă că o postare a intrat în grilă și l-a mutat: găsește care e
  (`grila` în `state/kids_posts.json`) și spune-i proprietarului ce să scoată din grilă, din aplicație. Pe contul fără nicio bucată,
  postările noi apar și pe profil; de la prima bucată pusă, doar în fila Reels.

Gata când:
- fiecare dintre cele 8 canale are o stare explicată;
- fiecare eroare are o cauză;
- fiecare cauză din cod e reparată, cu proba de la pasul 6.

Cauzele care țin de proprietar trec în raport, la „Ce trebuie să faci tu”: token expirat, `needs_scope`, audit lipsă.

### 2. Bilanțul: ce merge, ce nu și de ce

- Începe cu **urmăritorii** (primul tabel din `python -m studio.kids_report`): ținta e numărul lor, nu vizualizările.
  Uită-te ce s-a postat în zilele în care au crescut și ce în zilele în care au stat pe loc.
- Apoi **drumul până la profil**: `Blup conturi` scrie câți au deschis profilul de Instagram în 2 și în 7 zile, și la mia de
  vizualizări. Puncte de pornire, 25 dec.: RO 1,9 la mie, EN 1,5. Cifra asta arată prima dacă numele lecției mută ceva; Meta o dă cu
  până la 48 de ore întârziere. Dacă vizitele cresc și urmăritorii nu, de lucrat e profilul: descrierea și ce se vede pe el.
  Rândul **„Profilul de Instagram”** trebuie să spună „la zi”. Altfel, îi scrii proprietarului ce să schimbe, cu textul din
  `brand/README.md`, singur, nu la coada unui mesaj lung.
- Apoi **filmele** (tabelul „Filmele” din același raport): aprecieri și distribuiri la mia de vizualizări, câți trec mai
  departe în primele 3 secunde și felul titlului mare (avertisment, rezultat, curiozitate; `studio/kids_carlige.py`). Compară clipurile la
  aceeași vârstă: cifra din prima oră vine din prea puțini oameni. Sub tabel sunt voturile de la sondajele de pe Instagram: câte vin
  la mia de vizualizări și ce răspuns câștigă; de acolo afli ce cred oamenii și ce întrebare îi face să apese.
  **Ținta oricărui episod nou: sub 37% plecați în primele trei secunde** (31 dec., 24 de prime copii pe Instagram: cu cel mult 33% au trecut de 300 de
  vizualizări 9 din 9, peste 45% niciuna din 11). Un episod care pierde mai mult se reface la primele două secunde, nu la final.
- Rândul **„proba titlului”**: din 23 dec. fiecare film nou iese cu titlul mare într-o limbă și fără în cealaltă, pe rând
  (`kids_film.cu_titlu`). După patru postări măsurate de fiecare fel, două din trei filme noi îl primesc singure pe cel la care trec mai
  departe mai puțini. Dacă diferența e sub 5 puncte, hotărăsc vizualizările la 24 de ore (după o zi un clip mai câștigă cam 1%): scrii ce a
  ieșit în `docs/KNOWHOW.md`. Compari doar prime copii între ele: a doua limbă a unui film aproape nu mai e arătată (28 dec.).
  **Verdict, 26 dec.: egal.** În primele 3 secunde pleacă 45% cu titlu și 44,5% fără; la 24 de ore, vizualizările din mijloc sunt aceleași pe
  fiecare cont. Titlul rămâne pentru că îl vrea proprietarul și nu strică; împărțirea merge singură mai departe, deci nu se mai lucrează la ea.
- Rândul **„cu ceasul de ghicit”** (`studio/kids_ceas.py`, din 26 dec.) compară la 6 ore filmele cu 3–2–1 la întrebare cu celelalte. Hotărăști după
  patru postări măsurate, pe același cont. Se uită omul mai mult și pleacă mai puțini: îl pui și pe filmele deja postate, înainte de reluare. Dacă
  nu se vede nimic, rămâne doar unde întrebarea ține mai mult de două secunde.
- Rândurile **„același film pe ambele conturi”** (din 28 dec.) compară, pe Instagram și pe Facebook, limba ieșită prima cu cea ieșită a doua. A
  doua e tratată ca o copie: nu o socoti la nicio concluzie despre titlu, oră, voce sau cont. `python -m studio.kids_coada` scrie „a doua copie”
  lângă filmele care au ieșit deja dincolo. Când apar primele episoade diferite pe fiecare cont, urmărești dacă trec și ele de 300 cam la
  jumătate din încercări, ca primele copii; după patru, scrii verdictul.
- Rândul **„primul răspuns al lecției”** (din 28 dec.) desparte filmele după cât de repede apare primul răspuns. E o presupunere pusă la probă:
  predicțiile celor patru filme rămase sunt scrise în `docs/KNOWHOW.md`, la 28 decembrie. După ce au o zi, compari și scrii dacă s-au adeverit.
- Tot acolo, ultimele două rânduri compară la 6 ore **postările „doar în Reels”** și **reluările** cu celelalte. Reluările sunt oprite din
  30 dec. (`kids_film.RELUARI_PE_ZI = 0`); un film vechi revine doar refăcut, ca episod nou. „Doar în Reels” ține întreg Blup-ul mare din șase coperte: dacă după opt postări pierde peste jumătate din
  vizualizări, îi spui proprietarului cifrele și îi dai de ales, nu schimbi singur.
- Verifică **grila**: în `blup-conturi`, postările de Instagram au „în grilă” sau „doar în Reels”. După prima bucată, orice postare
  „în grilă” care nu e bucată strică imaginea: scrii în raport, la „Ce trebuie să faci tu”, s-o scoată din grilă din telefon.
- `python -m studio.kids_report`: cele mai bune și cele mai slabe postări la 48 h, cu alegerile și obiectele lor,
  plus scorul fiecărei variante din învățare.
- Compară cele mai bune cu cele mai slabe postări de pe fiecare canal:
  - procentul vizionat și vizualizările;
  - muzica, numărul de runde, categoriile și obiectele;
  - titlul și descrierea;
  - ora postării.
- Scrie fiecare ipoteză cu **dovada** ei (cifrele). Exemplu: „episoadele cu 6 runde au 41% vizionat, față de 63% la 4–5
  runde”.

Gata când:
- fiecare dimensiune din `kids_learn.DIMS` are un verdict: păstrăm, urmărim sau retragem;
- există cel puțin două ipoteze cu dovezi.

Cu mai puțin de 2 postări măsurate pe canal, notezi „date insuficiente” și treci la pasul 3.

### 3. Regulile platformelor

- Pentru fiecare sursă din `rules/sources.json`:
  - citești pagina oficială (agentul `web-fetch`);
  - cauți noutățile apărute de la data `last` (WebSearch), de ex.: „Instagram Reels new rules <lună an>”, „Instagram
    hashtag limit”, „Instagram Graph API changelog”, „YouTube made for kids policy update”, „YouTube inauthentic
    content”, „TikTok Content Posting API update”, „TikTok AI-generated content label”.
- O schimbare confirmată de o sursă oficială, sau de două publicații serioase, intră în `rules/platforms.json`
  (limitele) sau în cod (de ex. un câmp nou cerut de API). Notezi data și linkul în `_istoric`.
- Actualizezi `last` în `rules/sources.json`. Adaugi sursele oficiale noi pe care le găsești.

Gata când:
- fiecare sursă are data de azi, sau o notă cu motivul pentru care nu s-a putut citi;
- fiecare schimbare are linkul ei în `_istoric`.

### 4. Inspirația: ce merge acum la alții

- Caută, pentru EN și RO, ce clipuri scurte pentru preșcolari au vizualizări mult peste media canalului lor (outlieri)
  în ultimele 30 de zile: jocuri cu umbre, „ghicește animalul”, quiz-uri, culori, numere, sunete.
  Te ajută skill-urile `niche-research` și `content-engine`.
- Pentru fiecare outlier notezi:
  - cârligul din primele 2 secunde;
  - durata și ritmul tăieturilor;
  - muzica, culorile, personajul;
  - cum e scris titlul.
- Alegi 3 idei concrete pentru noi, cu linkurile exemplelor.
- Studiul de know-how (`docs/KNOWHOW.md`): în fiecare zi studiezi 2–3 conturi care cresc repede (EN și RO) și cum
  câștigă urmăritori:
  - cârligul;
  - cum creează nevoia de episodul următor (serie, numere de episod, teaser);
  - cum vorbesc cu copilul (pauze, întrebări, repetiție);
  - ce scriu pentru părinți.
  Notezi în „Jurnal de studiu” ce ai văzut, cu linkuri, și alegi **o singură tactică nouă** de testat, ca variantă
  într-o dimensiune din `kids_learn.DIMS` (o tactică pe rând, ca să știm ce a mers). Nu copia ce încalcă regulile din
  KNOWHOW (cereri de like/follow, momeală de click, ritm „hiper”).
- **Regula utilizatorului pentru orice studiu cerut de el** (al concurenței, al stilului, „ce prinde”): minim
  **300 de conturi** și **clipurile lor**, nu doar cifrele. Cum: lista de conturi (branduri, creatori, mențiuni din
  descrieri, liste publice) intră în `Blup studiu` (`.github/workflows/blup-studiu.yml`, câmpul `instagram`, peste 30
  de conturi = studiul mare din `studio/kids_study.py`: o cerere pe cont, grila profilului, primul cadru, foaia cu
  8 cadre și cifrele fiecărui clip de top). Rezultatul se deschide doar local (e criptat) și se privește: planșe cu
  toate conturile, apoi detaliat primele 40 după cât de bine merg față de mărimea lor. Concluziile intră în
  `docs/KNOWHOW.md` cu cifre (câte conturi, câte clipuri, ce diferență).

- **Cei mai buni 50 de creatori de animație de pe Instagram (în fiecare zi).** Cerută de proprietar pe 22 dec.: „să studiem asta
  constant și să o aplicăm mereu”. Doar creatori de animație și personaje, nu oameni în fața camerei. Lista lor e în mesajul
  rutinei; repo-ul e public, deci numele nu intră în el.
  1. Pornești `Blup studiu` cu lista (`instagram`), `clipuri` = 4 și cheia ta publică (`python -m studio.kids_study cheie DIR`).
     Două porniri, câte 25 de conturi, **la cel puțin o oră una de alta**: împreună nu încap în limita pe oră a aplicației. Studiul citește întâi
     o pagină de la toate, apoi paginile vechi, la conturile cu lecții mai întâi. Ce rămâne „neprocesat” se cere din nou peste o oră.
  2. Descarci artefactul `studiu`, îl deschizi (`python -m studio.kids_study deschide …`), apoi rulezi
     `python -m studio.kids_creators DIR --scrie`. Îl compară cu citirea de ieri: cine crește, câți urmăritori vin la mia de
     aprecieri pe fel de clip și ce clipuri noi au sărit de cel puțin 3 ori peste mediana contului lor. Rămân doar coduri și cifre
     (`state/kids_creators.json`).
  3. Te uiți la primul cadru, la foaia cu 8 cadre și la textul primelor 5 clipuri care au sărit. Scrii în o propoziție **de ce** a
     sărit fiecare: ce promite primul cadru, ce se întâmplă la final, ce simte omul care îl trimite mai departe.
  4. **Aplici azi un singur lucru** la filmul în lucru sau la textele nepostate: primul cadru, coperta, primul rând sau ideea. Iei
     mecanica, niciodată personajul.
- **Știrile despre Instagram (în fiecare zi).** Ce a spus Adam Mosseri în ultimele zile, creators.instagram.com, Social Media Today,
  Buffer, Later, Metricool și creatorii care vorbesc despre creștere (WebSearch, apoi pagina citită cu agentul `web-fetch`).
  Intră în strategie doar ce vine de la Instagram sau are date în spate (câte conturi, câte postări). Restul se notează „nedovedit”
  și se încearcă pe un clip, nu pe toate.
- **Ce alegem să facem:** lecțiile cu umor aduc urmăritori, glumele aduc aprecieri (cifrele: `docs/KNOWHOW.md`, jurnalul din
  22 dec.). Din trei filme noi, cel puțin două îl învață pe copil ceva: culori, fructe, animale, numere, forme, contrarii.

- **Unelte și metode noi (în fiecare zi).** Cauți ce a apărut nou și gratuit pentru animație 2D, sunet, voce, muzică
  și montaj, și cum lucrează studiourile de desene pentru copii. Unde cauți:
  - versiunile noi Remotion (https://github.com/remotion-dev/remotion/releases) și pachetele lui (`@remotion/*`);
  - GitHub, depozitele noi sau active din ultima lună pe teme ca `remotion`, `lottie`, `rive`, `lip-sync`,
    `text-to-speech`, `sound-effects`, `procedural-animation`;
  - Hugging Face, modelele de voce (text-to-speech) în trend, doar cele cu licență bună și cu română;
  - bibliotecile de sunete și muzică CC0 sau CC BY (Kenney, Freesound CC0, OpenGameArt);
  - articole și interviuri despre cum se animă serialele pentru preșcolari (principiile animației, sincronizarea
    gurii, ritmul, sunetul).

  Fiecare găsire intră în „Jurnal de unelte și metode” din `docs/KNOWHOW.md`: data, numele, linkul, licența, ce
  îmbunătățește și verdictul („adoptat”, „încercat, respins: de ce”, „de urmărit”). O unealtă e adoptată doar după ce
  a trecut proba (pasul 6) și arată mai bine decât înainte.

Gata când:
- raportul are 3 idei cu exemple, iar cel puțin una devine azi o variantă nouă (pasul 5);
- `state/kids_creators.json` are citirea de azi, iar raportul spune cine a crescut cel mai repede, cu ce fel de clip și ce ai
  aplicat din asta;
- știrile de azi despre Instagram sunt notate cu linkul lor (sau „nimic nou”);
- jurnalul de studiu din `docs/KNOWHOW.md` are intrarea de azi;
- jurnalul de unelte și metode are cel puțin o intrare nouă de azi.

### 5. Îmbunătățirea de azi

În fiecare zi:
- fiecare variantă **retrasă** din raportul învățării e scoasă din `kids_learn.DIMS` și înlocuită cu o variantă nouă în
  aceeași dimensiune;
- se adaugă cel puțin o variantă nouă, din inspirație sau din ipoteze (rețetele sunt mai jos);
- **o îmbunătățire care se vede sau se aude în clip**, din unealta sau metoda de azi ori din know-how: mișcarea
  personajelor, desenul, decorul, sunetul, vocea, muzica sau ritmul. Una singură pe zi, ca să știm ce a mers. Cadrele
  „înainte” și „după” intră în raport.

O dată pe săptămână (vezi rapoartele din `docs/raport/`), o schimbare mare, prin rotație:
- un format nou de joc;
- 10 sau mai multe obiecte noi;
- o piesă nouă;
- o animație nouă a lui Blup;
- un final nou.

Motivul: politica YouTube din iulie 2026 penalizează videoclipurile generice făcute din același șablon, deci variația
trebuie să fie reală.

Gata când:
- `DIMS` nu mai are nicio variantă retrasă;
- azi s-a adăugat cel puțin o variantă nouă;
- schimbarea mare a săptămânii e făcută sau începută.

### 6. Proba

```bash
python -m pyflakes studio/*.py studio/publish/*.py
python -m studio.kids_check --render      # și primele 2,5 secunde din episodul automat, privite de program
python -m studio.kids_autopost --dry      # tot fluxul, fără postare; starea rămâne neatinsă
CLIP=$(ls -t data/kids/renders/*.mp4 | head -1)   # clipul întreg al probei
```

- Din clip scoți 6 cadre și te uiți la ele: `ffmpeg -i "$CLIP" -vf fps=1/4,scale=360:-1,tile=6x1 /tmp/foaie.png`.
- Măsori sunetul, care trebuie să fie între -15 și -13 LUFS:
  `ffmpeg -i "$CLIP" -af ebur128 -f null - 2>&1 | grep "I:" | tail -1`.
- Treci clipul prin „Distractatron” (metoda CoComelon, `studio/kids_attention.py`):
  `python -m studio.kids_attention "$CLIP"`. Compari cu proba de dinainte de schimbare: nicio
  gaură nouă (o secundă fără mișcare și fără sunet nou), prima secundă se mișcă, iar la formatele cu final în buclă
  ultimul cadru seamănă cu primul. Cifrele „înainte” și „după” intră în raport.
- Dacă ai schimbat vocile, rulezi întâi `bash scripts/voice-setup.sh` și `python -m studio.kids_voice`. O replică nouă
  neclară se reface cu `python -m studio.kids_voice retake <cheie> …` sau se reformulează, până când Whisper o aude
  (potrivire ≥ 0,7; la onomatopee, sunet activ ≥ 0,3 s).

După o schimbare mare (format nou, dependențe noi, Remotion), faci și proba pe GitHub, după publicare:
- `gh api -X POST repos/nocoderesult/No.code.Vvs/actions/workflows/blup-autopost.yml/dispatches -f ref=main -f "inputs[proba]=1"`;
- videoclipurile probei apar la artefactul `proba-blup` al rulării.

Când lucrezi în sesiunea principală (cea cu proprietarul), îi trimiți clipul de probă în română, cu
`SendUserFile`, înainte să ajungă la postare.

Gata când:
- `kids_check` scrie `TOTUL E ÎN REGULĂ`;
- proba se termină fără eroare;
- cadrele arată bine;
- sunetul e în limite;
- îmbunătățirea de azi se vede (sau se aude) în clipul de probă.

### 7. Raportul

Scrii `docs/raport/AAAA-LL-ZZ.md`, scurt, în română:
1. bilanțul (`python -m studio.kids_report`);
2. ce a mers, ce nu și de ce, cu dovezi;
3. ce ai schimbat azi și de ce;
4. regulile noi, cu linkuri;
5. ideile din inspirație;
6. planul pentru mâine și pentru săptămână;
7. „Ce trebuie să faci tu”, doar dacă există ceva.

Gata când: raportul are toate cele 7 părți, iar la 3 scrii și îmbunătățirea din clip, cu cadrele înainte și după.

### 8. Publicarea

```bash
git add -A reaction-studio && git commit -m "Strateg AAAA-LL-ZZ: <ce s-a schimbat>"
for i in 1 2 3 4; do git pull --rebase origin main && git push origin HEAD:main && break; sleep $((i*10)); done
```

Robotul de postare urcă starea (`state/`) la fiecare 4 ore, de aceea faci `pull --rebase` înainte de push.

În sesiunea principală, push-ul merge doar pe ramura ei de lucru (`claude/elegant-davinci-j8hhme`). Acolo publici
printr-un pull request pe care îl unești singur (proprietarul a cerut „fără aprobări”):
`gh api repos/nocoderesult/No.code.Vvs/pulls -f title=… -f head=claude/elegant-davinci-j8hhme -f base=main -F body=@…`,
apoi `gh api -X PUT repos/nocoderesult/No.code.Vvs/pulls/<nr>/merge -f merge_method=merge`.

Gata când: `git log origin/main -1` arată commit-ul tău.

## Rețete

**Textele postărilor** (titlu, descrieri, hashtag-uri, etichete) stau toate în `studio/kids_texts.py`, după regulile
din `docs/KNOWHOW.md`, „Descrierile”:
- pe YouTube clipurile sunt „pentru copii”, deci comentariile sunt oprite: descrierea de acolo (`body_yt`) nu cere și
  nu trimite la comentarii (`kids_check` oprește „comment”, „comentarii”, „👇”);
- vorbim cu părintele la „tu”, ca un om (el se uită cu cel mic): primul rând e un moment pe care îl recunoaște sau o
  mică provocare pentru cel mic (cârligul se schimbă după numărul episodului), apoi „Cum vă jucați” cu replicile lui
  Blup, personajele într-o propoziție; pe Instagram și Facebook (`body`) la final o întrebare adevărată despre copil
  („Care e preferatul celui mic?”), sub ~400 de caractere înainte de hashtag-uri;
- emoji: cel mult unul în titlu și unul la finalul primului rând pe Instagram, niciunul în descrierea YouTube, fără
  liste de emoji (`kids_check` verifică);
- fiecare descriere spune exact ce face copilul în clip, fără promisiuni educative mai mari (YouTube: „deceptively
  educational”);
- hashtag-urile: 5 pe Instagram/Facebook (3 la filme), primele 3 pe YouTube; le alegi din cele folosite de canalele mari pentru
  copii din limba respectivă (lista din jurnal), nu după volumul global;
- fără rând despre desene („Ilustrații…”, cerut pe 18 dec.); doar creditul muzicii, pe care îl cere licența CC BY 4.0;
- în română numele apar cu articol („vaca”, „purcelușul”): un personaj nou are nevoie de forma lui în
  `kids_texts.THE_RO`, altfel `kids_check` oprește.

**O variantă nouă de titlu sau de descriere la „Găsește umbra”:**
1. adaugi cheia (ex. `t3`, `c4`) în `kids_texts.MATCH_TITLE` sau `kids_texts.MATCH_CAPTION`, pentru `en` și `ro`;
2. adaugi aceeași cheie în `kids_learn.DIMS["title"]` sau `DIMS["caption"]`.

**O categorie nouă pentru runda-surpriză:** în `kids_match.WILD` și în `DIMS["wild"]`. Categoria trebuie să aibă
obiecte în bancă (câmpul `cat`).

**Un tipar nou de greșeli ale lui Blup:** câte o cifră pe rundă în `kids_match.TRIES_PATTERNS`, plus cheia în
`DIMS["fails"]`.

**Obiecte noi:**
1. le adaugi în `studio/kids_objects.py`, în lista `NEW`, cu toate câmpurile;
2. `python -m studio.kids_objects` descarcă ilustrațiile și păstrează restul băncii neatins;
3. `bash scripts/voice-setup.sh`, apoi `python -m studio.kids_voice`, generează doar replicile noi, în EN și RO.

Alegi obiecte pe care un copil de 2–6 ani le recunoaște după contur.

**O piesă nouă (CC0 / CC BY):**
1. `python -m studio.kids_beats cale/piesa.mp3 "Titlu"` o taie, o normalizează și îi măsoară ritmul; dacă scrie
   „RITM NESIGUR”, alegi altă piesă;
2. adaugi titlul în `kids_match.TRACK_TITLE`, creditul în `CREDITS.txt` și fișierul în `DIMS["music"]`.

**Un format nou** (așa a intrat „Cine se ascunde?”, `studio/kids_words.py`):
1. faci o compoziție nouă în `remotion/src/kids/` și o înregistrezi în `remotion/src/Root.tsx`;
2. adaugi formatul în `kids_learn.DIMS["format"]` (acum `["umbre", "ascunde", "parada", "cineface"]`), ca raportul să-i arate rezultatele;
3. `kids_autopost.pick_format` și `_run` aleg modulul după format; modulul nou are `make(langs)` ca `kids_cine_face`.

**„Cine face MUUU?”, episodul automat (30 dec.)** ia locul reluărilor și al lui „Cine se ascunde?” (rămâne rezervă, dacă randarea dă greș):
- momentele sunt mereu aceleași (`kids_cine_face.runde`), pe bătăile muzicii; se schimbă animalele, glasurile și scrisul. Dacă muți un moment, refaci
  și muzica: `python -m studio.kids_cine_face_muzica pat`;
- un animal nou cere: figurina în `Animals3D.tsx`, glasul (`kids_cine_face_muzica.glasuri`), numele înregistrat ca răspuns („Vaca!”, nu „Vacă!”) și un
  rând în `NUME`, `GLAS` și `O`. Glasul scris pe ecran e cuvântul care chiar se aude;
- Blup și cel mic sunt cei din filme (31 dec.): `blupJeleu.ts` are formulele din `blender/blup.py`. Schimbi corpul, gura sau brațele în Blender → le schimbi
  și acolo; `kids_check` îi pune alături;
- cine se ascunde stă unde spune `CineFace3D.ivire`: iese pe bătăile ceasului din stânga, din dreapta, apoi de sus, cu ochii la vedere și cu botul acoperit. Un animal
  nou cere și înălțimea ochilor (`OCHI`), cât de în spate stă (`IN_SPATE`), iar în `scripts/pajiste.mjs`, capul, botul și trupul lui (`CAP`, `BOT`, `TRUP`);
- pozițiile tuturor, la fiecare cadru, vin din `CineFace3D.miscari`. La drum, Blup sare peste prietenul abia găsit, ca la „capra”: nimeni nu trece prin nimeni,
  iar `kids_check` numără atingerile;
- jocurile care au mers se repetă cu altă temă și cu titlul lor, fără „partea 2”: la cei 50 de creatori, a doua parte a unui clip care a explodat a strâns între
  1% și 46% din prima (31 dec.);
- `kids_check` îi controlează momentele, scrisul, vocile, textele și alegerea animalelor. Rezultatele le compari cu ale filmelor abia după patru
  postări măsurate pe un cont; dacă la 6 ore stă sub jumătate din mijlocul filmelor, îl refaci înainte să mai iasă.

**Parada „10 prieteni cu Blup” folosește doar personajele desenate de noi (18 dec.)**: proprietarul a spus că desenele
AI „arată a AI slop” și a aprobat stilul nou, desenat în cod (`remotion/src/kids/friends/`). Postarea automată alege
doar categoriile din `kids_parade.VEC` (`kids_parade.postable()`); cele cu desene AI rămân doar pentru probe manuale
(`format=parada`). Nu adăuga categorii noi cu desene AI: o categorie intră în `VEC` abia după ce prietenii și scena ei
sunt desenați ca la fermă (din 18 dec.: ferma, jungla, păsările, marea, fructele și legumele; vehiculele sunt
începute în `friends/vehicles.tsx`, dar lăsate deoparte la cererea proprietarului și neînregistrate).
`kids_parade.PAUSED = True` oprește parada de tot, la nevoie. `VEC` e în ordinea în care le-am desenat: o categorie
încă nepostată pe un cont iese înaintea învățării (`kids_parade.fresh`, în `kids_autopost.pick_format`), câte o dată
pe fiecare limbă, iar la egalitate ies primele cele desenate mai devreme.

**O categorie desenată de noi** (așa au intrat ferma, jungla, păsările, marea, fructele și legumele):
1. cei 10 prieteni într-un fișier nou în `remotion/src/kids/friends/` (ca `farm.tsx`, `jungle.tsx`, `birds.tsx`), cu piesele din
   `kit.tsx` (jeleu, ochii lui Blup, obrăjori, picioare care pășesc), cu gura pe sunet și un gest pe `act`;
2. scena în `<Categorie>Scene.tsx` (cer, câteva repere, cărarea cu aceeași geometrie ca la fermă, mijlocul liber);
3. le înregistrezi în `friends/index.tsx` (`GROUPS`, `SCENES`, iar în `HEAD` caseta abțibildului dacă un cap nu e la
   locul obișnuit) și în `FriendsSheet.tsx`, apoi le verifici pe foaia de personaje (compoziția `FriendsSheet`);
4. adaugi categoria la sfârșitul lui `kids_parade.VEC` și culorile abțibildurilor în `VEC_COLOR`; `python -m studio.kids_check` și
   `npx tsc --noEmit -p .` (în `remotion/`) trebuie să treacă.
Animalele care se recunosc după profil (crocodilul, rechinul, delfinul, peștele) au capul din profil sau din trei
sferturi. Fără asemănare cu personaje cunoscute.

**O categorie nouă pentru „10 prieteni cu Blup”** (parada 3D):
1. un lot de desene în `rules/art/` (ca `rules/art/ferma.json`: fundalul cu o cărare de jos până departe, apoi cele 10
   personaje, câte 2 variante); **Actions → Blup desene → Run workflow** cu numele lotului (gratuit, ~15 min);
2. descarci artefactele `desene-*`, alegi cea mai reușită variantă a fiecăruia (fără membre în plus, fără text, fără
   asemănare cu personaje cunoscute) și rulezi `python -m studio.kids_cutout ales.json` (local: rembg);
3. adaugi categoria în `kids_parade_voice.CATS`, în `kids_parade` (titlu, muzică) și în `kids_texts` (`PARADE_*`:
   subiectul, întrebarea pentru părinți, hashtag-urile, etichetele), apoi `python -m studio.kids_parade_voice` pentru
   vocile care lipsesc;
4. `python -m studio.kids_check` arată categoria „gata”; de acum autopostarea o poate alege.

Fiecare categorie se repetă cel mult o dată pe săptămână **pe fiecare limbă** (EN și RO au public diferit), deci
parada apare de cel mult atâtea ori pe săptămână pe un cont câte categorii gata sunt. Dacă parada câștigă la
învățare, cea mai bună investiție e **o categorie nouă pe săptămână**. Din 18 dec. sunt gata 7 categorii: fermă,
fructe, animale sălbatice, animale din mare, legume, vehicule și păsări (`python -m studio.kids_check` le arată). Ideile
următoare: insecte drăguțe, dinozauri drăguți, animale de companie.
Vehiculele nu au voie să aibă fețe sau text (un tren cu față seamănă cu un personaj de serial cunoscut): pentru orice
obiect care nu e animal, pune în promptul negativ `face, eyes, mouth, smile, people, driver, text, letters, numbers,
logo`, ca în `rules/art/vehicule2.json`.
Personajele galbene ies des cu ochelari de înot, prea asemănătoare cu personaje cunoscute: alege doar variante fără
ochelari (promptul negativ îi exclude, dar nu mereu).

**„Cine se ascunde?” cu animalele desenate de noi (21 dec.)**: utilizatorul a cerut să nu mai folosim desenele gata
făcute (Microsoft Fluent): arată a „AI slop”. Jocul folosește acum prietenii desenați în cod (aceiași ca în paradă,
`vec` în `WordsShow.tsx`): la pândă se văd creștetul și urechile peste tufiș, iar după ce iese, animalul își face
sunetul încă o dată, cu gura la vedere, și abia apoi Blup îi spune numele (copilul leagă sunetul de animal). Raftul de
sus arată capetele lor, la final dansează în rând. În `kids_words.POOL` intră doar animale desenate, cu un sunet al lor
(ursul și tigrul fac tot „Raaar”, ca leul) și cu vocile gata în ambele limbi; broasca a ieșit (nu e desenată încă).
Episodul are acum 44–51 s.

**„Găsește umbra” cu prietenii desenați (21 dec.)**: obiectele sunt tot prietenii desenați (`FRIENDS_MODE` în
`studio/kids_match.py`, `vec` în `MatchShow.tsx`). Umbrele sunt siluetele lor exacte, în poza de repaus: le face
`studio/kids_friends_fit.py` (compoziția `FriendsSil` → `friends/fit.ts` cu cutia fiecăruia + `friends_sil.png` pentru
măști). Rulează-l din nou când desenezi un prieten nou, altfel `kids_check` se plânge. Umbrele-momeală se aleg după cât
seamănă conturul (`viou`). Prietenii au toți capul mare și corpul mic, deci pragurile sunt mai sus decât la
ilustrațiile vechi: 0,30–0,60, iar la ultima rundă 0,50–0,72. Runda 1 e un animal de la fermă cunoscut (cârligul),
apoi câte o categorie diferită. „wild” de la învățare: mâncare → fructe/legume, natură → mare/păsări, restul → oricare.
Prietenul găsit își face sunetul cu gura în cartonaș.

**Clipul lung pentru televizor, „Marea paradă a lui Blup” (21 dec.)**: pe YouTube, Shorts-urile „pentru copii” n-au
adus nicio vizionare în primele zile, iar copiii mici se uită mult pe televizor, unde merg clipurile lungi. Clipul lung
(`studio/kids_tv.py`, `remotion/src/kids/ParadeTV.tsx`) pune cele 6 parade desenate una după alta, pe lat (1920×1080,
~5 minute), cu o trecere roz între ele și capitole în descriere; doar ultima paradă se încheie cu „pa-pa”. Se postează
**doar pe YouTube**. Primul s-a postat la cerere
(`format=tv`); de atunci rulările programate îl fac singure, cel mult o dată pe săptămână pe fiecare canal, pe lângă episodul scurt de pe Instagram și Facebook (`kids_autopost.imparte`), iar fiecare
episod începe cu altă paradă (`kids_tv.order`). Urmărește-i vizionările față de Shorts: dacă aduce vizionări, merită
clipuri lungi mai des și categorii noi pentru ele; dacă nu, `kids_tv.AUTO = False` le oprește. Scenele desenate au și
varianta lată (`wide` în `friends/*Scene.tsx`, cu `Band` și `SceneSvg` din `kit.tsx`): o scenă nouă are nevoie de ea
ca să intre în clipul lung, iar verticalul trebuie să rămână identic.

**O regulă nouă de platformă:** câmpul în `rules/platforms.json`, folosirea lui în `studio/kids_guard.py` și un test în
`studio/kids_check.py`.

### Un film nou făcut în Blender

Filmele („Toboganul culorilor”, apoi „Ce culoare iese?”) arată cel mai bine dintre toate formatele. Fiecare e o poveste
scurtă, cu un joc simplu. Faci unul nou doar după ce precedentul a fost postat și măsurat; unul bun e mai valoros decât trei grăbite.

**Din 28 dec., fiecare cont primește episodul lui.** La noi, din două clipuri cu aceeași imagine, doar primul a fost arătat mai
departe; vocea și vorbele în altă limbă n-au ajuns ca al doilea să fie altul. Deci același loc și același joc, dar alte forme, culori sau animale, altă ordine, altă oră din zi: un copil
care le vede pe amândouă trebuie să le simtă ca pe două episoade. Episodul are cheia lui în `kids_film.FILMS`, cu amprentă doar pentru limba lui.
Întâi se fac episoade noi din filmele care au prins, pe contul care n-a avut decât copia. Nu se schimbă pe ascuns un fișier vechi
(oglindit, viteză, margini) ca să pară nou.

0. **Greșelile**: citești secțiunile 1–6 din `docs/GRESELI.md` și bifezi lista scurtă de acolo, pe parcurs.
1. **Ideea**, din rețeta clipurilor scurte de top (`docs/KNOWHOW.md`, jurnalul din 22 dec.): un loc 3D adevărat, Blup
   mare în cadru, emoție puternică, un joc pe care un copil de 2 ani îl înțelege fără cuvinte, 15–30 s, aproape fără text,
   câte un episod diferit pe limbă. Primul cadru e fața lui Blup, de aproape. **Primul răspuns al lecției** (prima culoare, primul număr, primul
   nume) se vede până în secunda 2: de probat, dar filmele care o fac pierd cei mai puțini oameni.
2. **Filmul**: `blender/` (`blup.py` personajul, `lume.py` decorul și lumina, un fișier pe film, după `tobogan.py` sau
   `amestec.py`, cel mai nou). Mișcarea
   merge pe ritmul muzicii (120 bpm = 12 cadre), camera se schimbă la 1–2 secunde.
   `pip install bpy==5.2.5 numpy scipy scikit-image`, apoi `python tobogan.py cadre bile.npz DIR 0:468:20+3 --w 270 --h 480 --spp 6`
   randează repede câteva cadre din fiecare plan, ca să le vezi.
   Clipele rapide (o bilă care intră în gură, o ciocnire) le randezi cadru cu cadru: acolo se ascund greșelile.
   Previzualizarea întreagă (`0:N:2 --w 216 --h 384 --spp 3 --fin .05`) se păstrează: cu ea se compară filmul la pasul 6. Apoi
   `python fete.py NUME` scrie unde e fiecare față pe ecran; după ea se verifică singur scrisul (pasul 7).
3. **Vocea**: `studio/kids_slide_voice.py` (replicile pe limbi). Fiecare replică trebuie să se termine înainte de ultimul cadru.
   La filmele vechi, unde nu vorbește, imaginea e aceeași în ambele limbi și se randează o singură dată; episoadele diferite se randează întregi.
4. **Randarea** pornește când `blender/randare.json` ajunge pe ramura `claude/…` („film” = numele fișierului din `blender/`,
   „cadre” = `0:N:1`): întâi 360×640 cu 8 mostre (~6 minute, vezi mișcarea), apoi 1080×1920 cu 12 mostre (~50 de minute pe 18
   mașini pentru 20 s). O schimbare nouă în fișier oprește randarea în curs.
5. **Montajul**: descarci artefactele `film` și `plan`, apoi `python -m studio.kids_film_make DIR_FILM bile.npz OUT ro,en`
   (la „Ce culoare iese?”: `-` în loc de `bile.npz` și `amestec` la final). Un film nou are modulul lui de sunet și scris, după
   `studio/kids_film_amestec.py`; ce e scris sus stă între 285 și 1635 px, altfel îl taie grila 3:4 de pe Instagram.
6. **Verificarea**: `python -m studio.kids_film_check NUME OUT ro,en --proba PREVIZUALIZARE --asculta` (date tehnice, sărituri, cadre
   altfel decât în previzualizare, tăria −14 LUFS, ce aude Whisper peste muzică), apoi te uiți la foile din `OUT/ver`, toate patru, pe fiecare limbă.
7. **Scrisul de pe ecran** (`studio/kids_carlige.py`): vorbele, pe cadre, în `VORBE`, și trei titluri mari pe limbă în `ECRAN` (avertisment,
   rezultat, curiozitate), fiecare adevărat în clip. În `filme/` stă filmul cu vorbe și sunet, fără titlu; titlul se pune la postare.
   `python -m studio.kids_carlige fete film` spune ce vorbă sau ce titlu ar acoperi o față, iar
   `python -m studio.kids_carlige foaie OUT.jpg FILM.mp4 film ro avertisment` arată clipul cu un titlu.
   **Coperta de Instagram** (`studio/kids_coperti.py`): o intrare în `FILM` cu cel mai bun cadru din film, fără scris pe el, și numele jocului pe
   două rânduri, în ambele limbi; `python -m studio.kids_coperti SURSE.json film` scrie imaginile în `brand/coperte/` și spune dacă titlul acoperă
   o față. Te uiți la ele la mărimea grilei. Trebuie să fie pe `main` înainte de postare: Instagram le ia de acolo.
   **Ceasul de ghicit** (`studio/kids_ceas.py`): dacă filmul pune o întrebare, un rând în `CEAS` cu prima bătaie, cadrul răspunsului și locul.
   Începe pe o bătaie (multiplu de 12), ține trei și dispare exact când vine răspunsul; stă pe un perete, pe cer sau peste „?”, nu peste o față
   și nu peste un scris. Se pune la postare, peste filmul gata; `kids_check` oprește ce nu respectă regula.
   **Lecția pe nume** (`studio/kids_lectii.py`): un rând în `FILM` (ce lecție e și primul rând al textului, în ambele limbi, numai cu ce se
   aude în film) sau motivul pentru care nu are, în `FARA`. În `RASPUNS`, secunda în care se vede primul răspuns. Plăcuța din primele două secunde, numele de pe copertă și primul rând al
   textului se pun singure; `kids_check` oprește o lecție care nu e în film sau o plăcuță care acoperă o față ori titlul.
8. **Postarea**: fișierele intră în `filme/`, iar titlul, textele și amprenta lor în `studio/kids_film.py`: trei prime rânduri, de același fel
   cu titlurile, și răspunsurile sondajului de sub Reel (`sondaj`). Textul are o singură întrebare, în primul paragraf, iar sondajul
   cere ceva ce se vede în film și se poate greși („Câți ai numărat? 10 / 11”), nu o părere (`docs/KNOWHOW.md`, „Sondajul de sub Reel”).
   Felul titlului se alege singur la postare (`kids_film.alege_tip`), altul în română decât în engleză.
   `python -m studio.kids_film verifica`, `python -m studio.kids_check`, apoi pe `main`. Filmul iese primul, la următoarea oră
   bună. Cât timp îl randezi, `ASTEAPTA_PANA` ține formatele obișnuite pe loc, până la ora pe care o scrii acolo.

## Unde e totul

| Ce | Unde |
|---|---|
| Postarea la 4 ore | `studio/kids_autopost.py`, `.github/workflows/blup-autopost.yml` |
| Statisticile fiecărei postări | `studio/kids_metrics.py` → `state/kids_metrics.json` |
| Urmăritorii fiecărui cont, în timp (ținta) | `studio/kids_metrics.py` → `state/kids_followers.json`, tabelul din `kids_report` |
| Învățarea (variante, scoruri, retrageri) | `studio/kids_learn.py` |
| Paza anti-ban, pauzele după erori | `studio/kids_guard.py` → `state/kids_guard.json` |
| Regulile și sursele lor | `rules/platforms.json`, `rules/sources.json` |
| Filmele: textele, ce film și ce titlu iese, reluările | `studio/kids_film.py` |
| Scrisul de pe ecran la filme (litere, titluri, vorbe) | `studio/kids_scris.py`, `studio/kids_carlige.py` |
| Coperta de Instagram a fiecărui film (numele jocului și cel mai bun cadru) | `studio/kids_coperti.py`, `brand/coperte/` |
| Lecția fiecărui film, pe nume: plăcuța din clip, coperta, primul rând al textului | `studio/kids_lectii.py` |
| Ceasul de ghicit: 3–2–1, văzut și auzit, cât se gândește copilul la răspuns | `studio/kids_ceas.py` |
| Blup mare din șase coperte de Instagram | `blender/mozaic.py`, `brand/mozaic/`, `studio/kids_mozaic.py` |
| Episodul „Alege umbra” (obiecte, texte, randare) | `studio/kids_match.py`, `remotion/src/kids/MatchShow.tsx` |
| Episodul automat „Cine face MUUU?” (momente, scris, voci, texte) | `studio/kids_cine_face.py`, `remotion/src/kids/three/CineFace3D.tsx` |
| Blup și cel mic în browser, cu formulele din Blender (corp, gură, brațe, fețe) | `remotion/src/kids/three/blupJeleu.ts`, `BlupMesh.tsx`, `remotion/scripts/jeleu.mjs` |
| Muzica, zgomotele și glasurile animalelor pentru el | `studio/kids_cine_face_muzica.py` |
| Rezerva lui, „Cine se ascunde?”, în 3D | `studio/kids_words.py`, `remotion/src/kids/three/WordsShow3D.tsx` |
| Filmele făcute în Blender (film, montaj, verificare, postare) | `blender/`, `.github/workflows/blup-film.yml`, `studio/kids_film_make.py`, `studio/kids_film_check.py`, `studio/kids_film.py`, `filme/` |
| Episodul „10 prieteni cu Blup” (parada) | `studio/kids_parade.py`, `remotion/src/kids/ParadeShow.tsx`, `remotion/src/kids/friends/` |
| Clipul lung pentru televizor (doar YouTube) | `studio/kids_tv.py`, `remotion/src/kids/ParadeTV.tsx` |
| Textele postărilor (titluri, descrieri, hashtag-uri, etichete) | `studio/kids_texts.py`, `kids_guard.caption_for` |
| Desenele 3D gratuite (generare, decupare) | `studio/kids_art.py`, `studio/kids_cutout.py`, `rules/art/`, `remotion/public/kids/3d/` |
| Ce știm din surse (know-how) și jurnalul de studiu | `docs/KNOWHOW.md` |
| Banca de obiecte, vocile, muzica | `studio/kids_objects.py`, `studio/kids_voice.py`, `studio/kids_beats.py` |
| Bilanțul și verificarea | `studio/kids_report.py`, `studio/kids_check.py` |
| Istoricul postărilor | `state/kids_posts.json`, `state/kids_history.json` |
