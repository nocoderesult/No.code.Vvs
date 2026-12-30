# Postare automată Blup: ce trebuie să faci tu, o singură dată

Sistemul merge singur, fără aprobări. La fiecare 15 minute (GitHub Actions, `.github/workflows/blup-autopost.yml`) face
un pas ieftin, doar cu Python, care decide; randarea și postarea pornesc doar când un canal are voie să posteze:
1. **măsoară** rezultatele postărilor de până acum (cel mult o dată la 3 ore, plus imediat ce o postare împlinește
   6 h și 48 h): vizualizări, procent vizionat, aprecieri, distribuiri, salvări;
2. **învață** din ele: alege mai des muzica, numărul de runde, categoriile, titlurile și descrierile care au mers,
   iar variantele clar slabe le retrage. Învață din prima zi, din cifrele de la 6 h; când o postare împlinește 48 h,
   cifrele ei mai sigure le înlocuiesc pe cele timpurii;
3. **păzește** conturile:
   - conturile noi pornesc cu 3 postări pe zi, apoi 4 după două săptămâni și 6 după o lună;
   - postează câte o dată la fiecare oră bună a publicului (RO: 07:00, 16:00, 19:00 la București; EN: 13:00, 16:00,
     19:00 la New York), cu cel puțin 2,5 ore între postări și ora puțin variată de la o zi la alta. GitHub pornește
     rulările programate doar de 4–6 ori pe zi, la ore neregulate. De aceea o oră bună se deschide cu 2 ore mai devreme
     (`slot_devreme_h`), iar una sărită o recuperează următoarea rulare din aceeași zi, dar nu noaptea (`ore_de_zi`):
     în orice clipă, postările de azi sunt cel mult atâtea câte ore bune s-au deschis;
   - limita zilei se numără pe ziua publicului fiecărei limbi, nu pe ziua UTC;
   - respectă limita de hashtag-uri a fiecărei platforme;
   - un canal care primește o eroare de tip spam sau regulă intră în pauză, iar pauza se dublează dacă eroarea revine.
     Limita pe oră a aplicației Meta nu e o pedeapsă: acolo pauza e de două ore;
4. **postează** un episod nou cu Blup, pe canalele care au voie acum. Întâi un **film nou** făcut în Blender (`studio/kids_film.py`). Când nu mai e
   niciunul nepostat pe contul acela:
   - **„Cine face MUUU?”** (`studio/kids_cine_face.py`, compoziția `CineFace3D`), episodul pe care robotul îl face singur, montat ca filmele:
     animalul sare din tufiș la secunda 2, ceas 3–2–1, trei animale, apoi o păcăleală. 27 de secunde, alte animale pe fiecare cont, cel mult două
     episoade pe zi pe un cont;
   - al treilea loc din zi: o paradă nefolosită de curând („10 prieteni cu Blup”); dacă nu e niciuna, nimic. **Același film a doua oară nu mai
     iese** (`kids_film.RELUARI_PE_ZI = 0`; de ce: `docs/KNOWHOW.md`, 30 dec.).

   Formatele de dinainte, făcute doar la cerere:
   - **„Alege umbra”** (`studio/kids_match.py`, compoziția `MatchShow`);
   - **„Cine se ascunde?”**, primele cuvinte cu Blup (`studio/kids_words.py`, compoziția `WordsShow`): un animal se
     ascunde în tufiș și își face sunetul, Blup întreabă „Cine face așa?”, pauză ca să ghicească copilul, animalul
     iese, Blup spune cuvântul, „Spune cu mine!” / „Acum tu!”, pauză ca să-l repete copilul, bravo. 4 animale,
     ~40 s, ritm calm. Prima versiune (un cuvânt pe secundă) era o enumerare prea rapidă pentru un copil mic.
   - **„10 prieteni cu Blup”**, parada de personaje 3D (`studio/kids_parade.py`, compoziția `ParadeShow`): formatul
     cu care a crescut cel mai repede contul studiat (liste de 10 personaje 3D pe o cărare). Fiecare prieten vine pe
     cărare, sare în față, Blup îi spune numele, el își face sunetul, apoi pleacă; sus se adună „abțibildurile” celor
     întâlniți; la final toți stau la poză și Blup întreabă „Care ți-a plăcut cel mai mult?”. ~40 s. Desenele sunt
     generate gratuit (`studio/kids_art.py`, pe GitHub: **Actions → Blup desene**), decupate cu `studio/kids_cutout.py`.
     Categoriile: fermă, fructe, animale sălbatice, legume, animale din mare, vehicule și păsări.
     Fiecare se repetă cel mult o dată pe săptămână pe același cont (EN și RO se socotesc separat). Descrierea se
     termină cu „🔜 Data viitoare cu Blup: …”, adică categoria care urmează pe acel cont.

   Formatul îl alege învățarea (dimensiunea `format`): seria nouă pornește cu câte un episod pe limbă, apoi vine mai
   des formatul care aduce rezultate mai bune. La umbre, învățarea alege și cârligul (clasic / „toate cele N” /
   „înaintea lui Blup”) și dacă episodul se termină cu un teaser („Data viitoare… a cui e umbra asta?”). Ce știm din
   surse despre cârlige, serii și urmăritori e în `docs/KNOWHOW.md`.

O dată pe zi, **strategul** (o sesiune Claude programată, manualul lui e `docs/STRATEG.md`):
- citește statisticile și scrie de ce a mers sau nu fiecare postare;
- verifică regulile oficiale ale platformelor și le actualizează în `rules/platforms.json`;
- se inspiră din ce merge acum la alții;
- adaugă variante noi și le înlocuiește pe cele slabe;
- testează, urcă schimbările și scrie un raport scurt în `docs/raport/`.

**Nu-mi trimite parolele conturilor.** Platformele permit postarea automată doar prin aplicații autorizate, cu
token-uri. Autentificarea cu parola de către un robot încalcă regulile platformelor și duce la blocarea conturilor.
Token-urile le pui tu în GitHub, la **Settings → Secrets and variables → Actions → New repository secret**. Acolo sunt
criptate și nu le vede nimeni, nici eu.

Un canal fără token e sărit, deci poți porni treptat. Ca să învețe, sistemul cere și permisiunea de a citi statisticile.

## Cel mai simplu: asistentul de configurare (toate platformele, o singură trecere)

Pe calculatorul tău (Mac, Linux sau Windows cu WSL), în Terminal, din orice folder:

```bash
curl -fsSL https://raw.githubusercontent.com/nocoderesult/No.code.Vvs/main/reaction-studio/scripts/blup-setup.sh -o ~/blup-setup.sh
bash ~/blup-setup.sh
```

Nu ai nevoie de proiect pe calculator. Ai nevoie de GitHub CLI (`gh`):
- pe Mac cu Homebrew: `brew install gh`;
- altfel, descarci instalatorul de pe cli.github.com.

Asistentul are 12 pași: GitHub → Meta (Instagram + Facebook, EN și RO) → YouTube EN → YouTube RO → TikTok EN → TikTok RO →
GH_PAT → primul test.
- La fiecare pas îți deschide pagina potrivită și îți spune exact ce să apeși și ce să copiezi.
- Pune singur valorile în GitHub Secrets (cu `gh`). Token-urile Paginilor și ID-urile Instagram le află singur.
- Te loghezi doar tu, în browser.
- Dacă te oprești (Ctrl-C), îl pornești din nou cu aceeași comandă: pașii terminați îi păstrezi cu Enter.

Valorile se țin minte în `~/.blup-setup.env`, un fișier citibil doar de tine, pe care îl poți șterge la final.

Pașii de mai jos sunt aceiași, descriși de mână, dacă vrei să-i faci fără asistent.

## Ce merge imediat și ce cere aprobare

| Platformă | Postare publică automată | Ce trebuie |
|---|---|---|
| Instagram Reels | da, imediat | cont Professional legat de o Pagină de Facebook, plus o aplicație Meta în modul Live (fără App Review: pentru conturile tale ajung permisiunile standard; în modul Development, postările de pe Facebook le vede doar administratorul aplicației) |
| Facebook Reels | da, imediat | același token de Pagină |
| YouTube Shorts | **privat** până la auditul API-ului | proiectele noi postează automat doar privat până trec auditul gratuit al YouTube (câteva săptămâni) |
| TikTok | **privat** până la auditul aplicației | aplicațiile TikTok neaprobate postează doar privat; auditul se cere din portalul de dezvoltatori |

**Până trec auditurile:** Instagram și Facebook postează public din prima zi. Când YouTube sau TikTok primesc un clip
ca privat, sistemul pune canalul pe pauză o săptămână, apoi încearcă din nou. Așa nu urcă degeaba clipuri pe care nu le
vede nimeni. După ce primești aprobarea, apeși o dată **Run workflow** și canalul pornește imediat.

## 1. Instagram și Facebook (un token de Pagină pentru fiecare limbă)

1. **Contul Instagram (EN, apoi RO):** setezi contul Professional (Creator sau Business) și îl legi de o Pagină de Facebook.
2. **Contul de developer Meta (o singură dată):** logat cu contul de Facebook care administrează Paginile, deschizi
   [developers.facebook.com/async/registration](https://developers.facebook.com/async/registration/): **Next** (accepți
   termenii) → **Verify your account** → **Select your occupation**. Dacă vezi „Sorry, the link you followed may be
   broken”, nu ești logat pe developers.facebook.com: apasă **Login** sus în dreapta și deschide din nou linkul.
3. **Aplicația Meta:** pe [developers.facebook.com/apps/creation](https://developers.facebook.com/apps/creation/), la
   use cases derulezi până jos, sub „Looking for something else?”, și alegi **Other** (eticheta „This option is going
   away soon” e în regulă: aplicația creată așa merge mai departe) → **Business**, apoi **Create app**. Adaugi produsele **Facebook Login for Business** și
   **Instagram** (API setup with Facebook login).
4. **Token-ul de utilizator:** în **Graph API Explorer**:
   - alegi aplicația și bifezi permisiunile: `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`, `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `read_insights`, `business_management`;
   - apeși **Generate Access Token**;
   - în **Access Token Debugger** apeși **Extend Access Token** (devine valabil 60 de zile).
5. **Token-ul de Pagină:** cu token-ul extins, în Explorer rulezi `GET /me/accounts`. Din răspuns copiezi `access_token` și `id`-ul Paginii. Un token de Pagină obținut din token-ul extins nu expiră.
6. **ID-ul contului Instagram:** rulezi `GET /{id-pagina}?fields=instagram_business_account` și copiezi `id`-ul.
7. **Secretele GitHub:**
   - pentru engleză: `META_EN_PAGE_TOKEN`, `FB_EN_PAGE_ID`, `IG_EN_USER_ID`;
   - pentru română: `META_RO_PAGE_TOKEN`, `FB_RO_PAGE_ID`, `IG_RO_USER_ID`.

## 2. YouTube (câte un proiect Google pentru fiecare canal, din cauza cotei)

Cota gratuită e de 10.000 de unități pe zi pe proiect, iar o încărcare costă 1.600. Asta înseamnă cel mult 6
clipuri pe zi pe proiect, adică exact unul la 4 ore. De aceea, două canale au nevoie de două proiecte.

1. **Proiectul:** pe console.cloud.google.com faci un proiect nou („blup-en”) și activezi **YouTube Data API v3** și **YouTube Analytics API**.
2. **Ecranul de consimțământ OAuth:** îl setezi External, adaugi contul tău, apoi apeși **Publish app** (In production). În modul Testing token-urile expiră după 7 zile.
3. **Clientul OAuth:** la **Credentials → Create credentials → OAuth client ID**, alegi tipul Web application. La redirect URI pui `https://developers.google.com/oauthplayground`.
4. **Token-ul de reîmprospătare:** pe developers.google.com/oauthplayground:
   - la rotița din dreapta bifezi **Use your own OAuth credentials** și pui ID-ul și secretul clientului;
   - la scope pui `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly`;
   - apeși **Authorize** și te loghezi cu contul canalului (alegi canalul EN);
   - apeși **Exchange authorization code for tokens** și copiezi **Refresh token**.
5. **Secretele GitHub:** `YT_EN_CLIENT_ID`, `YT_EN_CLIENT_SECRET`, `YT_EN_REFRESH_TOKEN`. Repeți totul cu proiectul „blup-ro” pentru `YT_RO_...`.
6. **Auditul (ca să fie public automat):** depui formularul de audit al YouTube API Services, cu proiectul și cum folosești API-ul (încărcare pe canalele proprii).

Clipurile sunt marcate automat „made for kids”, cum cere legea (COPPA). Consecința: comentariile sunt închise pe YouTube.

## 3. TikTok

1. **Aplicația:** pe developers.tiktok.com faci o aplicație și adaugi **Login Kit**, **Content Posting API** (cu Direct Post) și **Display API**. Scope-urile sunt `user.info.basic`, `video.publish` și `video.list`. La redirect URI pui o adresă a ta (ex. `https://example.com/callback`).
2. **Autorizarea:** deschizi în browser linkul de autorizare, logat cu contul TikTok EN:
   `https://www.tiktok.com/v2/auth/authorize/?client_key=CHEIA&scope=user.info.basic,video.publish,video.list&response_type=code&redirect_uri=ADRESA&state=blup`
   După aprobare, copiezi `code=...` din bara de adrese.
3. **Schimbul codului pe token-uri** (din orice terminal):
   `curl -X POST https://open.tiktokapis.com/v2/oauth/token/ -d client_key=CHEIA -d client_secret=SECRETUL -d code=CODUL -d grant_type=authorization_code -d redirect_uri=ADRESA`
   Copiezi `refresh_token` (valabil 365 de zile).
4. **Secretele GitHub:** `TT_CLIENT_KEY`, `TT_CLIENT_SECRET`, `TT_EN_REFRESH_TOKEN`; apoi repeți pașii 2–3 cu contul RO pentru `TT_RO_REFRESH_TOKEN`.
5. **Opțional, `GH_PAT`:** un token GitHub cu drept de scriere la secrete. TikTok poate schimba token-ul de reîmprospătare, iar automatizarea îl salvează singură înapoi ca secret.
6. **Pentru postare publică:** ceri auditul aplicației din portal. Până atunci, clipurile apar privat în cont.

## 4. Pornirea

1. Programarea (la fiecare 15 minute; GitHub sare sau întârzie multe rulări programate, așa că le punem des) rulează de pe
   ramura principală (`main`), unde e deja.
2. Verifică întâi conturile: **Actions → Blup conturi → Run workflow** (asistentul o pornește singur la final). Tot aici
   vezi oricând primele cifre ale postărilor din ultimele 3 zile, citite direct de la platforme. Arată la
   ce canal YouTube, Pagină, cont Instagram și cont TikTok duce fiecare autorizare și iese cu eroare dacă unul nu e al
   lui Blup (de exemplu canalul personal ales din greșeală). Același control rulează înainte de fiecare postare: pe un
   cont care nu are „Blup” în nume nu se postează nimic până nu refaci autorizarea lui.
3. Primul test: **Actions → Blup autopost → Run workflow**. Pornirea manuală postează imediat, fără să aștepte ora
   bună, și reîncearcă un canal oprit pentru lipsa auditului (după ce auditul e aprobat). În log vezi ce s-a postat și unde.
   Cu **acum = 0**, pornirea manuală se poartă ca o rulare programată: postează doar dacă e o oră bună.
   **format**: `auto` (implicit) = film nou, apoi episodul automat; `cuvinte` = „Cine face MUUU?”; `umbre` = „Alege umbra”;
   `parada` = „10 prieteni cu Blup”. O
   fereastră de postări în plus (`boost` în `rules/platforms.json`) poate fi legată de un format: atunci o folosesc doar
   pornirile cu acel format. Cu `la_rand_min` în `boost`, o singură pornire (`format = film`, `acum = 1`) face toate postările
   cerute de pe fiecare cont, la atâtea minute una de alta, câte un film nou de fiecare dată.
4. Repo-ul e public, deci minutele GitHub Actions sunt gratuite. Starea (`state/`) e publică: are doar ID-uri de
   postări și cifre, niciodată token-uri (mesajele de eroare trec printr-un filtru care le scoate).

## 5. Ce face singur și ce te poate întreba

- **Singur:** postarea, măsurarea, învățarea, pauzele după erori, actualizarea regulilor, variantele noi, rapoartele.
- **Doar tu poți:**
  - să refaci autorizarea când expiră un token: rulezi din nou asistentul, pentru platforma respectivă;
  - să ceri auditurile YouTube și TikTok;
  - să răspunzi la mesajele din conturi.

  Strategul scrie în raportul zilnic (`docs/raport/`), la „Ce trebuie să faci tu”, doar când e cazul.
- **Verificare oricând:** `python -m studio.kids_report` (starea canalelor), `python -m studio.kids_check` (totul e în regulă?)
  și fluxul **Blup conturi** (la ce conturi duc secretele).
