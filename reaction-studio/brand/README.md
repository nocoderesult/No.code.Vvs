# Kitul conturilor Blup

Aceeași identitate pe toate cele 8 conturi, în stilul episoadelor (scena turcoaz cu raze, Blup roz, cartonașe cu umbre).
Imaginile se refac din `remotion/src/kids/BrandKit.tsx`:

```bash
cd reaction-studio/remotion
npx remotion still src/index.ts BrandAvatar avatar.png
npx remotion still src/index.ts BrandFb fb.png --props='{"lang":"ro","kind":"fb"}'
npx remotion still src/index.ts BrandYt yt.png --props='{"lang":"ro","kind":"yt"}'
```

## Imaginile

| Fișier | Unde | Note |
|---|---|---|
| `blup-avatar.png` (1080×1080) | poza de profil pe toate conturile, EN și RO | fața e în centru, se citește și la 44 px în cerc |
| `fb-cover-en.png`, `fb-cover-ro.png` (1640×624) | coperta Paginii de Facebook | tot ce contează e în mijloc (x 280–1360), cât arată telefonul |
| `yt-banner-en.jpg`, `yt-banner-ro.jpg` (2560×1440) | bannerul canalului YouTube | conținutul e în zona văzută peste tot, 1546×423 din mijloc |

## Numele și textele

Username-urile `meetblup` și `salutblup` erau libere pe YouTube și TikTok la 17 decembrie 2026.
Pe Instagram și Facebook, dacă sunt luate: `meet.blup` și `salut.blup`.

### EN

- **Nume** (peste tot): `Blup - Find the Shadow`
- **Username**: `meetblup`
- **Pagina de Facebook**, categoria Video Creator. Bio:
  `Find the right shadow with Blup! A new shadow game for little ones every day.`
- **Instagram**: Professional, Creator, categoria Video Creator, legat de Pagina EN. Bio:
  ```
  Find the right shadow with Blup! 👀
  A new shadow game for little ones every day 🧩
  Ages 3–6 💖
  ```
- **TikTok** bio: `Find the right shadow with Blup! 👀 A new game every day 🧩`
- **YouTube** descriere:
  `Hi, I'm Blup! 💖 Every day I bring a new Find the Shadow game: look at the shadows, guess which one matches, and play along with me. Short, colorful games for little ones (ages 3–6) that train attention, shapes and new words. A new game every day!`

### RO

- **Nume** (peste tot): `Blup - Găsește umbra`
- **Username**: `salutblup` (pe Instagram: `salut.blup`)
- **Pagina de Facebook**, categoria Video Creator. Bio:
  `Găsește umbra potrivită cu Blup! Un joc nou cu umbre pentru cei mici, în fiecare zi.`
- **Instagram**: Professional, Creator, categoria Video Creator, legat de Pagina RO. Bio:
  ```
  Găsește umbra potrivită cu Blup! 👀
  Un joc nou cu umbre pentru cei mici, în fiecare zi 🧩
  Pentru copii de 3–6 ani 💖
  ```
- **TikTok** bio: `Găsește umbra potrivită cu Blup! 👀 Un joc nou în fiecare zi 🧩`
- **YouTube** descriere:
  `Salut, eu sunt Blup! 💖 În fiecare zi vin cu un joc nou „Găsește umbra”: te uiți la umbre, ghicești care se potrivește și te joci cu mine. Jocuri scurte și colorate pentru cei mici (3–6 ani), care antrenează atenția, formele și cuvintele noi. Un joc nou în fiecare zi!`

## Reguli

- YouTube: în Studio → Settings → Channel → Advanced settings → Audience alegi „Yes, set this channel as made for kids”.
  Clipurile se urcă oricum cu `selfDeclaredMadeForKids: true`.
- Fără „follow”, „subscribe”, „link in bio” sau „giveaway” în descrieri: aceleași cuvinte interzise ca la postări.
- Conturile sunt ale unui adult (data nașterii reală la TikTok și Instagram), cu conținut pentru copii.
