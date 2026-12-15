# London Coffee Pub: meniul digital

Meniu pentru telefon, deschis din codul QR de pe masă:

- intrare 3D cu sticla London; bulele care ies din sticlă devin categoriile;
- o „carte de bar”: salut, cuprins, capitole numerotate (I–X), produse pe rânduri cu poză rotundă;
- tema de zi (crem) și de seară (lemn închis și auriu), schimbată singură la apusul soarelui, cu buton soare/lună;
- recomandările casei, schimbate după ora din zi; căutare și filtrul „Fără alcool”;
- două butoane: **Cheamă ospătarul** și **Cere nota** (card sau cash, apoi link de recenzie Google).

De ce arată așa și din ce surse: `DESIGN.md`.

Chemarea ajunge pe telefonul de la bar ca notificare, prin aplicația gratuită **ntfy**.

## Structura

```
london/
  public/               ce se publică
    index.html          pagina și designul (culorile de zi în :root, cele de seară în [data-theme="dark"])
    theme.js            alege tema zi/seară înainte să apară pagina (apusul la Salonta)
    app.js              logica: cuprins, capitole, căutare, fișa produsului, chemarea, nota
    menu.js             produsele, prețurile, cantitățile, alergenii, recomandările  ← aici se schimbă meniul
    intro3d.js          intrarea cu sticla (folosește vendor/three.min.js)
    img/                pozele produselor și ale categoriilor (img/m/: variantele mici, rotunde)
    fonts/              Cinzel, Cormorant Garamond, Inter (găzduite local)
    _headers            cache și reguli de securitate
  worker/index.js       serverul: /api/chemare trimite notificarea, /api/stare spune dacă e configurat
  wrangler.jsonc        setările Cloudflare
```

## Codurile QR

Fiecare masă are linkul ei: `ADRESA/?masa=i1` … `i7` (interior) și `ADRESA/?masa=t1` … `t6` (terasă).
Fără cod, clientul alege masa înainte să cheme ospătarul.

## Publicare pe Cloudflare (o singură dată)

Proiect separat de site-ul RA, publicat automat de pe ramura `main`.

1. Cloudflare → **Workers & Pages** → **Create** → **Import a repository** → `nocoderesult/No.code.Vvs`.
2. Project name: `london-coffee-pub` (identic cu `name` din `wrangler.jsonc`) · Build command: gol ·
   Deploy command: `npx wrangler deploy` · **Advanced settings** → Path: `london` ·
   **Builds for non-production branches: oprit** → **Deploy**.
3. Cont gratuit pe ntfy.sh: **Sign up** → **Account** → **Access tokens** → **Create access token** (fără expirare).
4. Proiect → **Settings** → **Variables and Secrets** → **Add** → tip **Secret**:
   `NTFY_TOPIC` = topicul ntfy al localului și `NTFY_TOKEN` = tokenul de la pasul 3 (`tk_…`) → **Deploy**.
   Nu se pun în GitHub.
5. Verificare: `ADRESA/api/stare` trebuie să arate `"chemare":true` și `"cont":true`.

De ce contul: fără el, ntfy.sh numără mesajele după IP, iar Cloudflare trimite de pe IP-uri folosite
în comun cu alte site-uri, deci limita de 250 de mesaje pe zi se poate consuma de alții. Cu tokenul,
cele 250 de mesaje pe zi sunt doar ale localului. Dacă devin prea puține, planul Supporter
(6 $/lună) dă 2.500 pe zi și permite rezervarea topicului.

Opțional: `NTFY_URL` (text), pentru alt server ntfy decât ntfy.sh.

Fără `NTFY_TOPIC`, meniul merge normal, iar la chemare clientul vede „Fă-i semn ospătarului”.
Dacă ntfy refuză (de exemplu, limita zilnică), apare în **Observability → Logs** al proiectului.

## Telefonul de la bar

1. Instalează **ntfy** (App Store sau Google Play).
2. **+** → **Subscribe to topic** → topicul de la pasul 4 (server: ntfy.sh, cel implicit).
3. Lasă notificările pornite. Pe Android, bifează și **Instant delivery**.

Notificările arată masa și cererea: „Masa 3 · Cheamă ospătarul”, „Terasa, masa 2 · Comandă: Mojito”,
„Masa 5 · Cere nota (card)”. Același topic se poate abona pe mai multe telefoane.

## Protecții

- Topicul stă doar în Cloudflare: nu apare în pagină și nici în GitHub.
- Serverul acceptă doar mese existente (i1–i7, t1–t6), cererile „ospătar” sau „notă”, plata card sau cash
  și nume scurte de produs. Cererile vin doar de pe pagina meniului.
- Aceeași masă: o chemare la 2 minute pe telefonul clientului, cel mult una la 15 secunde pe server
  și un plafon de 40 de notificări pe minut.
- Pagina nu încarcă nimic din afară (Content-Security-Policy în `_headers`).

## Adrese utile

- `ADRESA/?demo=1`: arăți meniul cuiva fără să sune la bar.
- `ADRESA/?verifica=1`: arată notițele „De verificat” și câte cantități și alergeni lipsesc.

## De confirmat cu localul

- cantitatea (ml sau g) și alergenii la fiecare produs, cerute de Ordinul ANPC 201/2022
  (în `menu.js`, câmpurile `q` și `al`; până atunci meniul spune „îi afli de la ospătar”);
- prețul la Dublu espresso (20 lei?);
- porțiile la spirtoase (ml);
- prețurile la gustări (panini, sandvișuri);
- recomandările casei (în `menu.js`, la `recomandari`);
- linkul direct de recenzie Google (acum `app.js` deschide căutarea pe Google Maps).

## Local

```
cd london && npx wrangler dev
```

Pentru chemări în local, pune `NTFY_TOPIC=...` într-un fișier `london/.dev.vars` (ignorat de git).

## Surse

Pozele sunt decupate din meniul tipărit al localului și corectate color. three.js (MIT) e în `public/vendor/`.
Fonturile au licența SIL Open Font License.
