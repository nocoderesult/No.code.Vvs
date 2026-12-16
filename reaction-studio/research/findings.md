# Ce am învățat de la creatori reali (nov. 2026)

## Date
- **1.910 clipuri** de la **49 de creatori** din nișa animale (TikTok): ultimele 40–60 de clipuri ale fiecăruia —
  vizualizări, durată, titlu. Scriptul: `analyze.py` (rezultatele în `videos.json`). Creatorii noi au fost găsiți
  pornind de la cele mai vizionate YouTube Shorts cu animale (`discover.py`) și căutați apoi pe TikTok.
- Apoi am verificat cadru cu cadru 85 de clipuri candidate și am ales 32 de faze cu pregătire + poantă
  (benzile de cadre: `strips.py`, `windows.py`).
- Ca să compar corect conturi mari cu conturi mici, fiecare clip e măsurat față de **mediana contului lui**
  („de câte ori a mers peste media lui”). Clipurile de 3×+ sunt „outlieri”: 338 din 1.910.
- Am privit apoi cadru cu cadru cele mai bune clipuri, ca să văd ce anume e amuzant.

## Concluzii
1. **Lungimea contează puțin.** Mediana e aproape aceeași la orice durată; 15–20 s are cea mai mare parte de clipuri
   peste 2× (34%). → Ținem video-urile la ~20–30 s, cu ritm alert, fără umplutură.
2. **Animalul cu „voce” și motive omenești câștigă.** Outlierii au titluri la persoana I sau „Me when…”, „when u…”,
   „I'm the kitten's lawyer…” — animalul e tratat ca un om cu planuri (fură mâncare, se preface că doarme, face scandal).
   → Doc Max „pune diagnostice” ca la oameni: *„Ochii închiși nu sunt o deghizare.”*
3. **Cârligul e situația, nu personajul.** Primele 2 secunde trebuie să arate deja momentul ciudat, cu un text care
   creează curiozitate („Pisica asta crede că e invizibilă”). → Cel mai bun clip merge primul.
4. **Agregatorii (ex. @thepetcollective) au cele mai amuzante clipuri**, dar au filigran de licențiere — bune pentru
   învățat ce merge; pentru postări reale, clipuri de la creatori care își dau acordul sau trimise de urmăritori.
5. **Veterinarii care merg pe TikTok** (ex. Dr. Molly Brinkmann) amestecă umorul cu sfaturi utile și au „bucle”
   recurente (pisica cu atitudine la final). → Doc Max are semnături: ștampila DIAGNOSTIC, „Următorul pacient!”,
   moțul care sare, ochelarii care zboară la șoc.

## Reguli de ecran (Instagram Reels, 1080x1920)
Interfața acoperă sus ~270 px, jos ~670 px (descriere, sunet) și dreapta ~150–230 px (butoane).
Tot textul stă în dreptunghiul x 70–930, y 290–1240 (vezi `remotion/src/reel/ui.tsx` → `SAFE`).
Verificare: `python rs.py reel <plan> --safe` desenează zonele acoperite cu roșu.

Surse: [Hopper HQ](https://www.hopperhq.com/blog/instagram-reel-size/), [Socialync](https://www.socialync.io/tools/safe-zones/instagram-reels),
[trymypost](https://www.trymypost.com/blog/instagram-reels-safe-zones-text-placement-2026),
[Upworthy despre Dr. Molly Brinkmann](https://www.upworthy.com/vets-hilarious-impersonations-of-different-pet-breeds/?nb=1).
