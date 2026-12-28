# Kitul conturilor Blup

Aceeași identitate pe toate cele 8 conturi: Blup 3D, din filme. Poza de profil se randează în Blender
(`cd blender; python avatar.py ../brand/blup-avatar-3d.png --fond galben`); coperta de Facebook și bannerul de YouTube se refac
din `remotion/src/kids/BrandKit.tsx`:

```bash
cd reaction-studio/remotion
npx remotion still src/index.ts BrandAvatar avatar.png
npx remotion still src/index.ts BrandFb fb.png --props='{"lang":"ro","kind":"fb"}'
npx remotion still src/index.ts BrandYt yt.png --props='{"lang":"ro","kind":"yt"}'
```

## Imaginile

| Fișier | Unde | Note |
|---|---|---|
| `blup-avatar-3d.png` (1080×1080) | poza de profil pe toate conturile, EN și RO (din 22 decembrie 2026) | Blup din filme, cu fața mare și zâmbet, pe galben: se citește și la 32 px în cerc |
| `blup-avatar.png` (1080×1080) | poza de profil de la început (Blup desenat plat) | rămâne doar ca arhivă |
| `mozaic/1.jpg` … `6.jpg` (1080×1920) | coperțile a șase postări de Instagram care fac împreună un Blup mare | le pune proprietarul, de mână, pe primele șase postări de pe profil: `6.jpg` pe prima (stânga sus), `5.jpg` pe a doua, tot așa până la `1.jpg` pe a șasea; postările noi ies doar în fila Reels, ca imaginea să rămână întreagă (`studio/kids_mozaic.py`); se refac cu `blender/mozaic.py` |
| `fb-cover-en.png`, `fb-cover-ro.png` (1640×624) | coperta Paginii de Facebook | tot ce contează e în mijloc (x 280–1360), cât arată telefonul |
| `yt-banner-en.jpg`, `yt-banner-ro.jpg` (2560×1440) | bannerul canalului YouTube | conținutul e în zona văzută peste tot, 1546×423 din mijloc |

## Numele și textele

Username-urile `meetblup` și `salutblup` erau libere pe YouTube și TikTok la 17 decembrie 2026.
Pe Instagram și Facebook, dacă sunt luate: `meet.blup` și `salut.blup`.

### EN

- **Nume** (peste tot): `Blup | Kids learning cartoons` (29 de caractere; cuvintele pe care le caută părinții sunt în nume, că după ele găsește Instagram contul)
- **Username**: `meetblup`
- **Pagina de Facebook**, categoria Video Creator. Bio:
  `Colors, shapes, numbers and animals in 20 seconds. A new cartoon game for ages 2–6 every day.`
- **Instagram**: Professional, Creator, categoria Video Creator, legat de Pagina EN. Bio:
  ```
  Colors, shapes, numbers & animals in 20 seconds 💖
  A new cartoon every day, ages 2–6
  Your little one guesses, Blup answers
  👇 All the cartoons
  ```
  Un singur link: `https://www.youtube.com/@meetblup`
- **TikTok** bio: `Find the right shadow with Blup! 👀 A new game every day 🧩`
- **YouTube** descriere:
  `Hi, I'm Blup! 💖 I'm a pink jelly and I learn by getting into things: I mix colors in my belly, count my friends in bed and hide between strawberries. Short cartoons with a little game in each one, for ages 2–6: colors, counting, opposites, shapes. Your little one guesses, I answer. A new cartoon every day!`

### RO

- **Nume** (peste tot): `Blup | Desene și jocuri copii` (29 de caractere)
- **Username**: `salutblup` (pe Instagram: `salut.blup`)
- **Pagina de Facebook**, categoria Video Creator. Bio:
  `Culori, numere și contrarii, în 15 secunde. Un desen nou în fiecare zi, pentru copii de 2–6 ani.`
- **Instagram**: Professional, Creator, categoria Video Creator, legat de Pagina RO. Bio (primul rând e scris de proprietar, văzut pe 28 dec.; nu se
  schimbă fără el):
  ```
  Comunitatea copiilor din | Romania
  Un desen nou în fiecare zi, pentru 2–6 ani
  Cel mic ghicește, Blup îi răspunde
  👇 Toate desenele
  ```
  Un singur link: `https://www.youtube.com/@salutblup`
- **TikTok** bio: `Găsește umbra potrivită cu Blup! 👀 Un joc nou în fiecare zi 🧩`
- **YouTube** descriere:
  `Salut, eu sunt Blup! 💖 Sunt un jeleu roz și învăț din trăsnăi: amestec culori în burtă, îmi număr prietenii din pat și mă ascund printre căpșuni. Desene scurte, cu câte un joc în fiecare, pentru 2–6 ani: culori, numere, contrarii, forme. Cel mic ghicește, eu îi răspund. Un desen nou în fiecare zi!`

## Reguli

- Pe Instagram nu fixa postări cât se așază Blup cel mare din șase coperți: o postare fixată mută toată grila cu un loc.
- YouTube: în Studio → Settings → Channel → Advanced settings → Audience alegi „Yes, set this channel as made for kids”.
  Clipurile se urcă oricum cu `selfDeclaredMadeForKids: true`.
- Fără „follow”, „subscribe”, „link in bio” sau „giveaway” în descrieri: aceleași cuvinte interzise ca la postări.
- Conturile sunt ale unui adult (data nașterii reală la TikTok și Instagram), cu conținut pentru copii.
