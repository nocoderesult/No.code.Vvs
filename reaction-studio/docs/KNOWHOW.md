# Know-how: cum cresc canalele lui Blup

Ce știm, din surse, despre clipurile scurte pentru copii mici și despre cum se câștigă urmăritori. Fiecare regulă
de aici are o sursă și un loc în cod. Strategul zilnic (`docs/STRATEG.md`) citește fișierul, îl completează în
„Jurnalul de studiu” și testează câte o tactică nouă pe rând.

## 1. Ce spun sursele

### YouTube: Shorts pentru copii („Made for Kids”)

Sursa: [Best Practices for Made For Kids YouTube Shorts](https://services.google.com/fh/files/helpcenter/best_practices_for_made_for_kids_youtube_shorts.pdf) (Google).

- **Un început solid**: primele secunde îl primesc pe copil și arată despre ce e jocul.
- **Întrebări, repetiție, rime și cântece**: copilul participă, nu doar privește.
- **Fără imagini prea „hiper”** și fără multe tăieturi pe secundă. Informația importantă se repetă.
- **Un final** care îi lasă copilului un moment înainte de Short-ul următor.
- **Fiecare Short e de sine stătător**: îl înțelege și cine îl vede primul.
- **Arată, nu spune**: clipul se înțelege fără sunet și fără să depindă de text, pentru că cei mici nu citesc.
- **Consecvență**: aceleași personaje și teme, ca să fie recunoscute.
- **Titluri**: dau context, vorbesc cu privitorul sau au umor. Se pune #Shorts, fără înșiruiri de cuvinte cheie.
- **Etichetele contează puțin**; titlul și începutul clipului contează mai mult decât descrierea.
- **Shorts plus clipuri lungi**: canalele care le urcă pe amândouă au mai multă implicare și mai mulți abonați noi.
- **Analiza** se face pe 90 de zile. Un rezultat ieșit din comun e tratat ca excepție, nu ca regulă.

### YouTube: principiile de calitate pentru copii

Sursa: [support.google.com/youtube/answer/10774223](https://support.google.com/youtube/answer/10774223).

- **Calitate înaltă**:
  - a fi un om bun;
  - învățare și curiozitate;
  - creativitate și joacă;
  - abilități de viață;
  - descoperirea lumii.
- **Calitate slabă**:
  - conținut puternic promoțional;
  - încurajarea comportamentelor negative;
  - conținut „educativ” doar cu numele;
  - clipuri greu de urmărit, adesea „produse în masă sau generate automat”;
  - conținut senzațional sau înșelător, inclusiv titluri pline de cuvinte cheie;
  - folosirea ciudată a personajelor pentru copii.
- **Efectul**: conținutul de calitate e ridicat în recomandări. Cel slab are mai puține reclame și poate pierde
  monetizarea (YPP).

### YouTube: ce lipsește la „Made for Kids”

Surse: [answer/9632097](https://support.google.com/youtube/answer/9632097), [answer/9527654](https://support.google.com/youtube/answer/9527654).

- Fără comentarii, fără clopoțelul de notificări, fără carduri și fără ecrane de final.
- Concluzia: pe YouTube nu putem cere abonarea printr-un ecran de final. Urmăritorii vin din **serie**: același
  personaj, episoade numerotate, un teaser pentru episodul următor și un format recunoscut din prima secundă.

### Meta: „engagement bait” (momeala pentru reacții)

Sursa: [transparency.meta.com, engagement bait](https://transparency.meta.com/features/approach-to-ranking/content-distribution-guidelines/engagement-bait/).

- Postările care cer explicit voturi, distribuiri, comentarii, etichetări sau like-uri sunt arătate mai puțin pe
  Facebook. Excepțiile sunt persoanele dispărute, strângerile de fonduri, petițiile și dezastrele.
- Concluzia: în descrieri **nu cerem** like, share, comentariu sau follow. O întrebare sinceră pentru părinți e
  în regulă, dar nu o folosim ca momeală. `kids_guard.lint` oprește cuvintele de momeală.

### Instagram

Surse secundare: Buffer, SocialPilot, Adaptly, Blotato, Ayrshare și jurnalul de schimbări Meta (changelog Graph API).

- Semnalele principale, după Adam Mosseri:
  - timpul de vizionare;
  - like-urile raportate la reach;
  - trimiterile (sends) raportate la reach.
- Conținutul original e favorizat.
- **Trial reels**:
  - se pot posta și prin API (`trial_params.graduation_strategy`: MANUAL / SS_PERFORMANCE), din ~dec. 2025;
  - întâi sunt arătate celor care nu te urmăresc;
  - „promovarea” la urmăritori se face doar din aplicație.

### Ms Rachel: ce ține copiii mici atenți

Surse: University of South Wales, Northeastern University, KQED. KQED notează și rezervele.

- **Pauze** în care copilul răspunde.
- **Vorbit direct** către copil.
- **Repetiție**: același cuvânt de mai multe ori, rar și clar.

### Serii și jocuri scurte

- **Serii** (socialk.it, influencers-time):
  - fiecare episod se înțelege și singur;
  - „Partea N” / „Ep. N” și același aspect;
  - follow-urile se urmăresc pe fiecare episod.
  - Ideea că „partea 2” ar primi o distribuție specială **nu e verificată**.
- **Puzzle-uri scurte**:
  - o țintă clară („găsește 3”);
  - o numărătoare inversă;
  - subiecte drăguțe;
  - exemplu: Numberblocks, „spot the difference”, ~798K vizualizări.
- **Ritmul**: canalele mari pentru copii urcă 21+ Shorts pe lună (AIR Media-Tech).
- **În România**: TraLaLa (~7,6–8M), HeyKids (~5,7M), Cat Music, Disney Kids RO. Toate au cântece, personaje
  recurente și titluri simple.

## 2. Ce aplicăm (și unde)

| Tactica | De ce (sursa) | Unde |
|---|---|---|
| Cârlig în prima secundă, spus și arătat („Who's hiding?”, „Cine se ascunde?”, „Find the shadow!”) | început solid (Google) | `WordsShow.tsx`, `MatchShow.tsx` |
| Pauze pentru răspunsul copilului: după „Cine face așa?” și după „Acum tu!” | Ms Rachel, Google (întrebări) | `wordsPlan` (P1, P2) |
| Repetiție: cuvântul e spus de două ori, cu „Spune cu mine!” | Google (repetiție) | `kids_words.py` |
| Ritm calm: 4 animale în ~40 s, fără tăieturi rapide; muzica scade sub voce și în pauze | Google (fără „hiper”) | `WordsShow.tsx` (`duck`) |
| Se înțelege fără sunet: animalul, bula cu sunetul, cuvântul mare | Google (arată, nu spune) | `WordsShow.tsx` |
| Serie: același personaj, „EP N” pe ecran, „Ep. N” în titlu | Google (consecvență), serii | `kids_words.py`, `kids_match.episode_number` |
| Final cu „Bravo!” și toate animalele găsite, apoi un moment de liniște | Google (final) | `WordsShow.tsx` |
| Cârligul la umbre, testat: clasic / „Găsești toate cele N umbre?” (țintă clară) / „Găsești umbra înaintea mea?” (provocare) | Google (început solid), puzzle-uri cu țintă | `kids_match.HOOK_TITLE`, `DIMS["hook"]` |
| Teaser la final: „Data viitoare… a cui e umbra asta?” cu silueta unui animal; episodul următor cu umbre începe cu el | serii (FOMO), Google (final) | `MatchShow.tsx` (`TeaseCard`), `kids_match.make`, `DIMS["teaser"]` |
| Formatul și variantele alese din rezultate; un abonat nou cântărește cât 10 like-uri | 10k urmăritori = scopul | `kids_learn.py` (`format`, `_eng`) |
| Fără cereri de like/follow/share și fără cuvinte de momeală | Meta (engagement bait), YouTube (calitate) | `kids_guard.lint`, `rules/platforms.json` |
| Fiecare episod e altfel: alte animale sau obiecte, voce verificată de Whisper, variante | YouTube (fără producție în masă) | `kids_words.pick`, `kids_match.pick`, `kids_check.py` |

## 3. Ce evităm

- **Enumerări rapide fără sens.** Lecția „Primele cuvinte” v1: un cuvânt pe secundă nu-i spune nimic unui copil de
  2 ani. Fiecare cuvânt are acum o poveste mică: sunet, ghicit, apariție, cuvânt, repetat.
- **Imagini „hiper”**: prea multe tăieturi, culori țipătoare, zgomot continuu.
- **Titluri** pline de cuvinte cheie și momeala de click.
- **Cereri de like, follow sau share** în text ori în voce.
- **Conținut generic**, făcut în masă din același șablon fără variație reală.
- **„AI slop” pentru copii** (vezi jurnalul, 18 dec., „Fără AI slop”): imagini generate care par false, fiecare
  personaj în alt stil, 3D lucios „de cinema” fără autor clar, fundaluri încărcate, imagini fixe care doar alunecă.
  Personajele și fundalurile noi se desenează de noi în cod (`remotion/src/kids/friends/`), în stilul lui Blup.

## 4. Următoarele experimente

1. **Compilație lungă** săptămânală pe YouTube (5–10 min din episoadele săptămânii). Shorts plus clipuri lungi aduc
   mai mulți abonați (Google).
2. **Trial reels pe Instagram**: întâi la cei care nu urmăresc contul; câștigătorii merg la urmăritori.
3. **Răspunsuri la comentarii**: cer scopuri noi la Meta (`instagram_manage_comments`, `pages_manage_engagement`),
   deci o nouă autorizare făcută de tine.
4. **Mai multe animale și categorii** pentru „Cine se ascunde?”: vehicule (sunetul mașinii, trenului), instrumente.
5. **TikTok**, după auditul aplicației.

## 5. Jurnal de studiu

Strategul adaugă aici, în fiecare zi: ce conturi a studiat, ce a observat (cu linkuri) și ce tactică testează.

- **2026-12-18**:
  - Studiate:
    - ghidul Google pentru Shorts „Made for Kids”;
    - principiile YouTube de calitate;
    - regulile Meta despre momeala pentru reacții;
    - semnalele Instagram (Mosseri);
    - stilul Ms Rachel;
    - tacticile de serie și jocurile scurte.
  - Aplicate:
    - „Cine se ascunde?” refăcut calm, cu pauze, repetiție și „EP N”;
    - formatul ales de învățare;
    - abonații noi intră în scor;
    - la umbre: variante de cârlig, teaser cu episodul următor, „EP N” pe ecran și „Ep. N” în titlu.
  - Tactici în test: formatul (`umbre` vs `ascunde`), cârligul la umbre (`h0`/`h1`/`h2`) și teaserul de la final
    (`nu`/`da`). Toate trei sunt alese de învățare și măsurate pe fiecare canal.

- **2026-12-18 (al doilea studiu, cu date oficiale)**: `blup-studiu` (Instagram Business Discovery + YouTube Data
  API; rezultatul criptat, nu public). Conturi: happylittleworld16 (referința ta), minitoonsofficial, littlepukuai,
  little_wonders_stories, cocomelon, msrachelforlittles, pinkfong.official; 10 căutări YouTube (EN + RO).
  - **happylittleworld16**: 100.273 urmăritori în 3 luni (prima postare 15 sept. 2026), 1 reel pe zi, aproape toate la
    09–12 UTC. Mediana like-urilor pe lună: 114 → 232 → 689 → 3.502: a crescut când a găsit formatul.
    - Formatul câștigător: **liste „10 prieteni”** (10 fructe, 10 animale de la fermă, numere 1–10 cu animale,
      A–Z cu animale): mediana 3.481 like-uri, față de 240 la restul (de ~14 ori). Topul: fructe 154.457, numărat
      1–10 cu animale 94.128, 10 animale de la fermă (nume + sunete) 43.795, culori 19.235.
    - Desenele: 3D în stil animație de cinema, făcute cu AI (în bio: „AI Videos | Kids | Animals & Birds”). Coperta:
      titlu mare pe o tăbliță de lemn și o paradă de personaje drăguțe pe o cărare prin grădină, fiecare cu numele lui
      pe o tăbliță.
    - Textul: emoji + întrebarea „care e preferatul tău?” (mediana 681 like-uri cu întrebare, față de 259 fără), apoi
      1–2 rânduri și 5 hashtaguri: `#kidslearning #reels #fyp #viral #love`.
    - Clipurile lor nu pot fi descărcate prin API (au muzică cu drepturi, Instagram nu dă fișierul): am studiat
      98 de coperte, toate textele și orele.
  - **minitoonsofficial** (147k): clipuri AI de **10 secunde**, un singur personaj recurent (bebelușa „Milasha”) și un
    crab, mini-poveste cu emoții mari (doarme → farsă → plânge → se bosumflă). Mediana 3.920 like-uri, maximul 964.419.
  - **littlepukuai** (361k): „Cute AI Toddler Reels”, 3,5 postări pe zi.
  - **YouTube**: Shorts „made for kids” cu peste 10 milioane de vizualizări au mediana de **32 s** (36 din 87 sunt sub
    30 s). Cele mai mari canale românești de copii fac 3D cu AI și cântece: Clopoțelul Magic, „Animăluțele”,
    170M vizualizări (18 s); Hai Hui cu Trupa Lui, „Un cocoș dă deșteptarea”, 135M (22 s), postează la 06–07 UTC.
    „Guess The Animal by Sound” (Reyansh ToonVerse, 14 s): 40M.
  - **Concluzii**:
    1. Standardul vizual al nișei e 3D făcut cu AI (imagine → clip AI). Desenele noastre 2D plate rămân în urmă.
    2. Formatul care crește un cont nou: liste „10 prieteni” calme, cu nume (și sunete la animale).
    3. Clipuri mai scurte: 10–30 s.
    4. Întrebarea „care e preferatul tău?” pe Instagram/Facebook (pe YouTube „made for kids” comentariile sunt oprite).
  - **Aplicat acum**: varianta de text `c3` (întrebarea „preferatul”) intră la învățare; `#kidslearning` (hashtagul lor
    principal) în EN; la „Cine se ascunde?” textul începe cu întrebarea „Care animal îți place cel mai mult?”.
  - **Următorul pas**: format „10 prieteni cu Blup” cu personaje 3D; vocea nouă (Google Gemini TTS, gratuit, știe
    română); clipuri de 20–30 s.

- **2026-12-18 (noaptea): formatul „10 prieteni cu Blup”**, construit după studiul de mai sus.
  - **Desenele 3D, gratuit**: model deschis DreamShaper XL Lightning (licență OpenRAIL++, folosire comercială permisă),
    rulat pe procesor în GitHub Actions, câte 10 mașini în paralel (`studio/kids_art.py`, **Actions → Blup desene**).
    Pe mașinile cu AMX/AVX512-BF16 iese o imagine în ~95 s; pe cele fără bf16 merge de câteva ori mai încet, dar tot
    încape în limita de timp. Personajele sunt decupate cu rembg (`studio/kids_cutout.py`) și ținute în WebP
    (~90 KB bucata). Testat: Blup generat cu AI iese mov-roz, cu tulpină și picioare, deci gazda rămâne Blup desenat
    (aceeași culoare ca avatarul, cu gura sincronizată cu vocea).
  - **Clipul** (`ParadeShow`, ~40 s): coperta e o poză cu toți cei 10 pe cărare și titlul pe o tăbliță de lemn (ca la
    referință), fiecare prieten vine pe cărare din depărtare, sare în față, are tăbliță cu numele și numărul (1–10),
    Blup îi spune numele, el își face sunetul (în balon), sus se adună „abțibildurile” celor întâlniți (copilul vrea
    să-i vadă pe toți), la final „Care ți-a plăcut cel mai mult?” cu o pauză pentru răspuns și „Pa-pa!”. Ultimul cadru
    e identic cu primul: clipul se reia fără cusătură.
  - **De urmărit în rezultate**: dacă parada aduce mai mulți urmăritori decât „Cine se ascunde?”, învățarea o alege
    singură tot mai des (dimensiunea `format`). Categoriile noi (fructe, sălbatice, mare, legume) se adaugă pe rând.
  - **Reguli pentru desene, învățate pe loc**: la personajele galbene cu ochi mari, modelul pune ochelari de înot și
    iese ceva prea asemănător cu personajele unui film cunoscut (banana, lămâia, ananasul). De aceea `glasses,
    goggles, eyewear` sunt acum în promptul negativ, iar variantele cu ochelari nu se aleg.
  - **Vehiculele fără fețe și fără text**: un tren cu față seamănă cu un personaj de serial cunoscut, o mașină de curse
    roșie cu ochi și număr cu unul de film, iar literele generate ies stâlcite („LICE” în loc de „POLICE”). Lotul
    `rules/art/vehicule2.json` are în promptul negativ `face, eyes, mouth, smile, people, driver, text, letters,
    numbers, logo`; vaporul și mașina de curse au fost înlocuite cu velierul și bicicleta.
  - **Alege animale pe care modelul le nimerește**: colibri a ieșit de 4 ori fără ciocul lung și subțire (o dată cu două
    ciocuri), iar „pui de lebădă” iese rățușcă. Colibri a fost înlocuit cu struțul (siluetă clară), iar la lebădă
    promptul cere „long graceful curved neck”. Verifică mereu numărul de picioare: un struț a ieșit cu trei.
  - **Sunete corecte**: un părinte observă imediat un sunet greșit, așa că în paradă zebra nu are sunet (`SILENT` în
    `studio/kids_parade.py`): sunetul din banca de obiecte era de cal („Neigh!”). Girafa, hipopotamul și panda nu au
    sunet. Maimuța („Ooh-ooh, ah-ah!” / „U-u-u, a-a-a!”) și crocodilul („Snap, snap!” / „Hap, hap!”) au primit sunete
    noi.

- **2026-12-18 (dimineața): „Fără AI slop”**. Tu ai văzut parada cu desene AI și ai spus că arată a „AI slop”. Am
  căutat ce înseamnă asta pentru părinți, specialiști și YouTube:
  - **YouTube** (regula „inauthentic content”, clarificată în iulie 2026): conținutul generic, repetitiv, făcut după
    șablon, „ușor de produs cu AI, CGI sau șabloane”, nu mai poate fi monetizat, iar canalele cu prea mult așa ceva
    pierd programul de parteneriat ([TechCrunch, iulie 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/);
    [TechCrunch, iulie 2025](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows)).
  - **Zero to Three** ([mai 2026](https://www.zerotothree.org/resource/ai-slop-early-childhood/)): semnele de slop sunt
    ritmul prea rapid, sunetele tari și schimbările-surpriză puse doar ca să țină atenția, imaginile care par false,
    cântecele și poveștile generice, clipurile „educative” care nu învață nimic și lipsa unui autor clar. Un clip bun
    e captivant, îl face pe copil să participe, are sens și îi dă ceva de spus sau de cântat după ce se termină.
    Repetarea unui clip bun e în regulă.
  - **Carla Engelbrecht** ([„5 kinds of kids slop”, ian. 2026](https://carlaeng.substack.com/p/5-kinds-of-kids-slop)):
    3D-ul lucios „în stil Pixar”, cu lumini frumoase și texturi bogate, e semnătura slop-ului; la fel membrele în plus
    și textul stâlcit. Testul: dă sunetul jos și vezi dacă mai are sens. „Colorat” nu înseamnă că învață ceva.
  - **Cercetare**: copiii de grădiniță într-o sală foarte decorată au stat mai mult neatenți (38,6% din timp, față de
    ~28%) și au răspuns corect mai rar (42% față de 55%) ([Fisher, Godwin și Seltman, 2014](https://pubmed.ncbi.nlm.nih.gov/24855019/)).
    Desenele foarte rapide și fantastice le slăbesc copiilor de 4 ani atenția și autocontrolul imediat după vizionare
    ([Lillard și Peterson, 2011](https://www.npr.org/sections/health-shots/2011/09/12/140401099/spongebob-may-be-too-speedy-for-preschool-brains)).
  - **Ce am schimbat**:
    1. Parada e pe pauză (`PAUSED` în `studio/kids_parade.py`) până aprobi stilul nou.
    2. Prietenii sunt desenați de noi în cod, cu aceeași rețetă ca Blup: volum moale, ochii lui Blup, obrăjori,
       contur subțire (`remotion/src/kids/friends/`). Primii sunt cei 10 de la fermă. Nu mai folosim imagini
       generate și nici emoji Fluent (nu ți-au plăcut).
    3. Personajele se mișcă de-adevăratelea: clipesc, pășesc cu picioarele, se uită la Blup când el le spune numele,
       deschid gura pe sunet și fiecare are gestul lui (vaca dă din cap, câinele dă din coadă, rața din aripi).
    4. Fundalul e o scenă simplă desenată în cod (cer, soare, câțiva nori, dealuri, un hambar, gardul și cărarea),
       fără aglomerație. Singura mișcare din fundal: norii plutesc încet.
    5. Ritmul e puțin mai calm: prietenul pășește mai mult pe cărare, iar după sunet rămâne o pauză ca să-l imite
       copilul.
  - **Următorul pas**: după ce aprobi ferma, desenăm la fel și celelalte categorii, apoi înlocuim imaginile Fluent din
    „Cine se ascunde?” și „Găsește umbra” cu prietenii noștri.

