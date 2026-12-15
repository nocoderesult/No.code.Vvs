# Postare automată Blup: ce trebuie să faci tu, o singură dată

Automatizarea face asta la fiecare 4 ore:
1. generează un episod nou „Alege umbra” cu Blup, cu 5 obiecte nefolosite recent;
2. îl randează în engleză și în română;
3. îl postează pe toate canalele pentru care există autorizare;
4. ține minte ce a postat.

Rulează gratuit în GitHub Actions (`.github/workflows/blup-autopost.yml`).

**Nu-mi trimite parolele conturilor.** Platformele permit postarea automată doar prin aplicații autorizate, cu
token-uri. Autentificarea cu parola de către un robot încalcă regulile platformelor și duce la blocarea conturilor.
Token-urile le pui tu în GitHub, la **Settings → Secrets and variables → Actions → New repository secret**. Acolo sunt
criptate și nu le vede nimeni, nici eu.

Un canal fără token e sărit, deci poți porni treptat.

## Cel mai simplu: asistentul de configurare (toate platformele, o singură trecere)

Pe calculatorul tău, din folderul repo-ului:

```bash
bash reaction-studio/scripts/blup-setup.sh
```

Are 12 pași: GitHub → Meta (Instagram + Facebook, EN și RO) → YouTube EN → YouTube RO → TikTok EN → TikTok RO →
GH_PAT → primul test. La fiecare pas îți deschide pagina potrivită, îți spune exact ce să apeși și ce să copiezi,
apoi pune singur valorile în GitHub Secrets (cu `gh`). Token-urile Paginilor și ID-urile Instagram le află singur.
Te loghezi doar tu, în browser. Dacă te oprești (Ctrl-C), îl pornești din nou și ține minte ce ai completat.
Ai nevoie de GitHub CLI (`gh`) și `curl`; `jq` sau `python3` ajută, dar nu sunt obligatorii.

Pașii de mai jos sunt aceiași, descriși de mână, dacă vrei să-i faci fără asistent.

## Ce merge imediat și ce cere aprobare

| Platformă | Postare publică automată | Ce trebuie |
|---|---|---|
| Instagram Reels | da, imediat | cont Professional legat de o Pagină de Facebook, plus o aplicație Meta în modul dezvoltare (pentru conturile tale nu e nevoie de aprobare) |
| Facebook Reels | da, imediat | același token de Pagină |
| YouTube Shorts | **privat** până la auditul API-ului | proiectele noi postează automat doar privat până trec auditul gratuit al YouTube (câteva săptămâni) |
| TikTok | **privat** până la auditul aplicației | aplicațiile TikTok neaprobate postează doar privat; auditul se cere din portalul de dezvoltatori |

**Până trec auditurile, ai două variante:**
- **YouTube:** îți pregătesc o dată pe săptămână 42 de clipuri pe limbă, cu titlu și descriere gata. Le încarci odată în YouTube Studio și le programezi la 4 ore.
- **TikTok:** TikTok Studio pe web programează cu până la 10 zile înainte.

## 1. Instagram și Facebook (un token de Pagină pentru fiecare limbă)

1. **Contul Instagram (EN, apoi RO):** setezi contul Professional (Creator sau Business) și îl legi de o Pagină de Facebook.
2. **Aplicația Meta:** pe developers.facebook.com, **Create App** de tip **Business**. Adaugi produsul **Facebook Login for Business** și API-ul Instagram.
3. **Token-ul de utilizator:** în **Graph API Explorer**:
   - alegi aplicația și bifezi permisiunile: `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `business_management`;
   - apeși **Generate Access Token**;
   - în **Access Token Debugger** apeși **Extend Access Token** (devine valabil 60 de zile).
4. **Token-ul de Pagină:** cu token-ul extins, în Explorer rulezi `GET /me/accounts`. Din răspuns copiezi `access_token` și `id`-ul Paginii. Un token de Pagină obținut din token-ul extins nu expiră.
5. **ID-ul contului Instagram:** rulezi `GET /{id-pagina}?fields=instagram_business_account` și copiezi `id`-ul.
6. **Secretele GitHub:**
   - pentru engleză: `META_EN_PAGE_TOKEN`, `FB_EN_PAGE_ID`, `IG_EN_USER_ID`;
   - pentru română: `META_RO_PAGE_TOKEN`, `FB_RO_PAGE_ID`, `IG_RO_USER_ID`.

## 2. YouTube (câte un proiect Google pentru fiecare canal, din cauza cotei)

Cota gratuită e de 10.000 de unități pe zi pe proiect, iar o încărcare costă 1.600. Asta înseamnă cel mult 6
clipuri pe zi pe proiect, adică exact unul la 4 ore. De aceea, două canale au nevoie de două proiecte.

1. **Proiectul:** pe console.cloud.google.com faci un proiect nou („blup-en”) și activezi **YouTube Data API v3**.
2. **Ecranul de consimțământ OAuth:** îl setezi External, adaugi contul tău, apoi apeși **Publish app** (In production). În modul Testing token-urile expiră după 7 zile.
3. **Clientul OAuth:** la **Credentials → Create credentials → OAuth client ID**, alegi tipul Web application. La redirect URI pui `https://developers.google.com/oauthplayground`.
4. **Token-ul de reîmprospătare:** pe developers.google.com/oauthplayground:
   - la rotița din dreapta bifezi **Use your own OAuth credentials** și pui ID-ul și secretul clientului;
   - la scope pui `https://www.googleapis.com/auth/youtube.upload`;
   - apeși **Authorize** și te loghezi cu contul canalului (alegi canalul EN);
   - apeși **Exchange authorization code for tokens** și copiezi **Refresh token**.
5. **Secretele GitHub:** `YT_EN_CLIENT_ID`, `YT_EN_CLIENT_SECRET`, `YT_EN_REFRESH_TOKEN`. Repeți totul cu proiectul „blup-ro” pentru `YT_RO_...`.
6. **Auditul (ca să fie public automat):** depui formularul de audit al YouTube API Services, cu proiectul și cum folosești API-ul (încărcare pe canalele proprii).

Clipurile sunt marcate automat „made for kids”, cum cere legea (COPPA). Consecința: comentariile sunt închise pe YouTube.

## 3. TikTok

1. **Aplicația:** pe developers.tiktok.com faci o aplicație și adaugi **Login Kit** și **Content Posting API** (cu Direct Post). Scope-ul e `video.publish`. La redirect URI pui o adresă a ta (ex. `https://example.com/callback`).
2. **Autorizarea:** deschizi în browser linkul de autorizare, logat cu contul TikTok EN:
   `https://www.tiktok.com/v2/auth/authorize/?client_key=CHEIA&scope=video.publish&response_type=code&redirect_uri=ADRESA&state=blup`
   După aprobare, copiezi `code=...` din bara de adrese.
3. **Schimbul codului pe token-uri** (din orice terminal):
   `curl -X POST https://open.tiktokapis.com/v2/oauth/token/ -d client_key=CHEIA -d client_secret=SECRETUL -d code=CODUL -d grant_type=authorization_code -d redirect_uri=ADRESA`
   Copiezi `refresh_token` (valabil 365 de zile).
4. **Secretele GitHub:** `TT_CLIENT_KEY`, `TT_CLIENT_SECRET`, `TT_EN_REFRESH_TOKEN`; apoi repeți pașii 2–3 cu contul RO pentru `TT_RO_REFRESH_TOKEN`.
5. **Opțional, `GH_PAT`:** un token GitHub cu drept de scriere la secrete. TikTok poate schimba token-ul de reîmprospătare, iar automatizarea îl salvează singură înapoi ca secret.
6. **Pentru postare publică:** ceri auditul aplicației din portal. Până atunci, clipurile apar privat în cont.

## 4. Pornirea

1. Ca programarea la 4 ore să ruleze, fluxul trebuie să fie pe ramura principală (`main`). Asta cere unirea ramurii de lucru (un pull request).
2. Primul test: **Actions → Blup autopost → Run workflow**. În log vezi ce s-a postat și unde.
3. Pe un repo privat ai 2.000 de minute gratuite pe lună. O rulare durează aproximativ 8–10 minute, deci 6 pe zi intră în limită.
