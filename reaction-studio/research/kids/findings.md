# Ce le place copiilor: cercetare + direcția pentru Blup

Data: 15 decembrie 2026. Scripturile din acest folder strâng datele (`collect*.py`), le analizează (`analyze.py`) și
măsoară stilul (`stylepack.py`). Rezultatele brute sunt în `analysis.txt`.

## Ce am analizat (și ce nu s-a putut)

| Sursă | Câte clipuri | Cum |
|---|---|---|
| YouTube, căutări | 4.149 | 95 de căutări în 8 limbi (EN, RO, ES, PT, FR, DE, IT, HI), câte 60 de rezultate |
| YouTube, Shorts listate | 3.796 | Shorts-urile celor 87 de canale cele mai prezente în căutări (fără vizualizări în listă) |
| YouTube, clipuri pe canal | 4.958 | aceleași 87 de canale, cu vizualizări → scor față de media canalului |
| TikTok | 4.143 | 37 de conturi pentru copii și familie, până la 150 de clipuri fiecare |
| Web (Google) | 9 căutări | regulile „made for kids”, trenduri 2026, politici YouTube, reguli TikTok/Instagram |
| Reddit | 0 | blochează accesul automat (403), iar motorul de căutare nu îl poate citi |
| Instagram, X | 0 | cer cont; ocolirea logării nu am făcut-o |

**Metoda:** fiecare clip e comparat cu mediana propriului canal. Un clip de cel puțin 3 ori peste mediană e
„outlier”, adică un clip pe care publicul l-a ales, nu doar canalul mare. **Lift** = cât de des apare o categorie
printre outlieri față de restul.

## Ce merge (date)

**YouTube** (4.958 de clipuri, 16,6% outlieri):

| Categorie | Outlieri | Lift |
|---|---|---|
| ghicitori / provocări | 27,4% | 1,65 |
| supereroi | 24,0% | 1,45 |
| dans / mișcare | 23,9% | 1,44 |
| amuzant | 23,9% | 1,44 |
| povești | 22,3% | 1,34 |
| mâncare | 21,1% | 1,27 |
| vehicule | 19,9% | 1,20 |
| bebeluși | 12,3% | 0,74 |
| sărbători | 6,5% | 0,39 |

**TikTok** (4.143 de clipuri, 16,1% outlieri):

| Categorie | Outlieri | Lift |
|---|---|---|
| vehicule | 30,0% | 1,87 |
| relaxant / senzorial | 27,6% | 1,72 |
| ghicitori / provocări | 25,0% | 1,56 |
| cântece | 24,5% | 1,52 |
| monștri / horror ușor | 21,8% | 1,35 |
| mâncare | 20,2% | 1,26 |
| animale | 8,4% | 0,52 |

**Durate:**
- **TikTok:** 21–91 s are cele mai multe outliere (18–20%). Sub 8 s, doar 9,6%.
- **YouTube:** cântecele de 1–3 min (19,7%) și compilațiile de 10–20 min (21,6%).

**Titluri:** pe TikTok, cuvintele cu MAJUSCULE apar de aproape 2 ori mai des la outlieri (8,6% față de 4,5%).

**Exemple care au explodat:**
- „Alege Silueta – Mașina de Poliție” (Micul Mecanic, RO): 124 mil. de vizualizări, de 939 de ori peste media canalului.
- „BINGO” (IshKids): 797 mil.
- „Funny Bottle Milk Song”: 271 mil.
- „BRAINROT Baby Dance” (Vik4S): 24 mil., de 128 de ori peste medie.
- România: Gașca Zurli „A ram sam sam” (567 mil.), HeyKids „Nu mi-e frică de Bau Bau” (239 mil.), TraLaLa „Rățuștele mele” (196 mil.).

**TikTok e al părinților:** outlierii conturilor pentru copii sunt postări pentru adulți: întrebări de parenting
(CBeebies), nostalgie („ce temă PBS KIDS te duce înapoi?”), vedete (Sesame Street), personaje care intră pe
trenduri (The Wiggles pe „Babydoll”). TikTok și Instagram sunt 13+, deci acolo urmăresc părinții și adolescenții.

**Piața:** mediana vizualizărilor în căutări este:
- română: 543.000;
- engleză: 2,9 mil.;
- portugheză: 8,8 mil.;
- franceză: 5,9 mil.

Engleza aduce volumul, româna aduce publicul local fidel.

## Reguli de care ținem cont

- **YouTube „made for kids”:** comentariile, notificările, reclamele personalizate, cardurile și ecranele de final
  sunt dezactivate, dar abonările rămân ([YouTube](https://support.google.com/youtube/answer/9527654)). Amenzile
  COPPA ajung la 53.088 $ pe încălcare ([PPC Land](https://ppc.land/youtubes-coppa-deadline-hits-what-the-audience-setting-rules-really-mean/)).
- **Conținut repetitiv sau produs în masă:** nu e monetizabil (politica din iulie 2025, clarificată în iulie 2026,
  [Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/)).
  Fiecare episod Blup trebuie să aibă conținut nou: forme, cuvinte, glume.
- **TikTok și Instagram:** vârsta minimă e 13 ani
  ([TikTok](https://www.tiktok.com/transparency/en/protecting-teens/)). Conținutul e pentru familie, nu țintim
  copii sub 13 ani pe aceste platforme.

## Trenduri (web)

- **Personajele cu personalitate** cresc mai repede decât tutorialele, iar conținutul calm, de seară, e în creștere
  ([Whizzy Studios](https://www.whizzystudios.com/post/kids-animation-trends-2026-whats-growing-on-youtube)).
- **„Slow TV”:** părinții aleg emisiuni cu stimulare redusă (Bluey, Ms Rachel); 80% într-un sondaj The Bump
  ([ABC News](https://abcnews.com/family/story/slow-tv-movement/?id=118533593),
  [The Bump](https://www.thebump.com/a/low-stimulation-shows-for-toddlers)).
- **„Italian brainrot”** la 6–12 ani: nume absurde, sunete ca de poezie pentru copii, ușor de imitat, „limba
  secretă” a copiilor ([GMA](https://www.goodmorningamerica.com/family/story/what-parents-should-know-about-the-viral-italian-brainrot-trend-taking-over-kids-screens-121751636)).

## Stilul măsurat (taste-distillation)

Style pack-ul e în `stylepack/kids2d/`, din 13 clipuri de top Hey Duggee, Bluey, Peppa Pig, Hey Bear Sensory și Oggy.

- **Paletă:** cer #89AADC, turcoaz #82C7C5, roz #E98ED7, galben #F5CE46, verde #AFDD7E, alb cald #E2DBD8, plus negru #090B0F pentru momentele senzoriale.
- **Contrast:** abaterea standard a L* = 33,7, deci mare. Mediana L* = 61. Fundal întunecat (L* sub 10) = 23%, din momentele pe negru cu reflector.
- **Ritm:** jumătate din planuri țin sub 0,76 s (mediana), cu aproximativ 38 de tăieturi pe minut. La cântece se ajunge la 70–85 pe minut.
- **Personaje:** foarte simple, cu ochi mari. „Stick” (un băț cu ochi) are milioane de vizualizări cu un cântecel.

## Direcția (taste)

- **Gen:** grafic plat de preșcolar (familia „retro / print”), cu un singur accent: „hero-on-black” (personajul singur pe negru, sub reflector) pentru momentele de suspans.
- **Paletă:** fundal plat din paleta măsurată, diferit pe fiecare rundă. Blup e roșu-roz de jeleu (#FF4D6D), ca să iasă pe orice fundal.
- **Un singur accent pe cadru:** obiectul dezvăluit.
- **Gramatică:** tăietură seacă la negru, apoi silueta, numărătoarea 3-2-1 și dezvăluirea pe „unu”, cu flash alb, schimbare de culoare și confetti. Textul e mare, cu cuvântul cheie, în zona sigură.

## Personajul: Blup

Blup e un jeleu care se transformă în orice. Formatul principal e „Ghicește în ce se transformă Blup!”: silueta pe
negru, copiii ghicesc, apoi dezvăluirea. Formatul adună categoriile cu cel mai mare lift:

| Element din format | Lift |
|---|---|
| ghicitori | 1,56–2,0 |
| vehicule | 1,87 |
| moment senzorial | 1,72 |
| cântec / jingle | 1,52 |
| mâncare | 1,26 |

În plus:
- **Ușor de desenat de copii:** o picătură cu ochi.
- **Bun pentru produse mai târziu:** jucării squishy.
- **Recunoscut și în siluetă:** după ochii albi.
- **Numele „Blup”:** nu am găsit un personaj pentru copii cu acest nume. Înainte de produse trebuie o verificare la EUIPO.

## Planul pentru primele 7 zile (realist)

Nimeni nu poate garanta 10.000 de urmăritori într-o săptămână. Ce crește șansele:

1. **Volum pe 4 platforme:** YouTube Shorts (marcat „made for kids”), TikTok, Instagram Reels și Facebook Reels, cu
   același video adaptat. 3 clipuri pe zi timp de 7 zile înseamnă 84 de postări.
2. **Seriile:** „Ghicește!” (zilnic), cântecele clasice cu Blup („A ram sam sam”, „Wheels on the bus”), apoi
   „Blup și trendul zilei”. Ultima e pentru părinți pe TikTok și Instagram: personajul de copii pe un trend de adulți, ca The Wiggles.
3. **Engleză pentru volum, română pentru public local:** sunt două conturi; costul e doar vocea și cuvântul dezvăluit.
4. **Compilație lungă pe YouTube** din Shorts, de 10–20 min (21,6% outlieri pe YouTube).
5. **Întrebare la final pentru părinți:** „A ghicit copilul tău?” (pe TikTok și Instagram, unde comentariile sunt
   deschise).
