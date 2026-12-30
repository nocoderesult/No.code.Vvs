# ai-studio: contul S&T Advertising

S&T e o **agenție de marketing hibridă**: filmăm ce ai, creăm ce lipsește. Aici sunt clipurile, coperțile, marca și planul contului ([`docs/CONT.md`](docs/CONT.md)). A început ca un cont despre tool-uri AI, de aceea primele clipuri arată altfel. Separat de Blup: alt folder, alt stil, alte conturi.

**Stadiu:** șapte clipuri de probă. Primul (001) a fost respins: nu asta vrea să arate contul. Al doilea (002) urmează formatul ales de proprietar: Claude pe ecran, apoi reclama întreagă. Al treilea (003) e primul în marca S&T, cu skillul pe care îl trimitem celor care comentează RUN. Al patrulea (004) e fără voce, tăiat pe melodia dată de proprietar. Al cincilea (005), o reclamă la burger dintr-o singură poză, a fost respins: neclar, litere și texte slabe, prea încărcat. Al șaselea (006), un afiș dezlipit până rămâne o reclamă bună, a fost respins și el: o poză care stă, titluri mici. Al șaptelea (007) e din filmări adevărate, cu litere care arată ca mâncarea din fiecare scenă, pe beat; la sfârșit vinde rețeta (skillul) sau ajutorul nostru; proprietarul a zis că e bun. Nimic postat, nicio postare automată pornită. Fișierele mp4 nu sunt aici: repo-ul e public, deci intră după aprobare.

## Reguli

- Fără vocea OmniVoice (licență necomercială). Nimic plătit fără acordul proprietarului contului. Conturile lui Blup nu se ating.
- Clipul se arată înainte de orice postare.
- Culorile, literele și finalul sunt cele din `brand/README.md`, aceleași în fiecare clip. S&T se vede undeva în clip, pe un obiect din scenă sau ca monogramă, iar numele și fețele partenerilor nu apar.
- La sfârșit, un singur îndemn: „Comentează RUN și îți trimit ce și cum.” Pe ecran, 003 și 004 spun încă „skillul”.
- Un clip vinde ceva anume, cu propoziții pe care le vezi în minte (`docs/PREMIUM.md`). Imaginea e filmată, nu o poză care stă, iar literele sunt mari și fac parte din scenă (`docs/PREMIUM.md`, „După 006”).
- Arătăm rezultatul, nu lăudăm unealta: fără „montezi cu AI”, iar Claude se numește rar (`brand/README.md`, „Vocea”).
- Titlurile, scrisul pe ecran și sunetul urmează `../reaction-studio/docs/KNOWHOW.md` și `../reaction-studio/docs/GRESELI.md`.
- Pentru fiecare tool se citesc două licențe: a codului și a modelului.
- Ce apare în clip e filmat din tool-ul real. Ce e montat peste se scrie în `SCENARIU.md`.
- Dacă tool-ul greșește, se repară tool-ul sau instrucțiunile și se filmează din nou. Rezultatul nu se retușează.
- Textul de pe ecran e făcut din propoziții normale, pe care le înțelege oricine din prima, și fără sunet. Cuvintele vin câte unul, două sau trei, pe voce, dar împreună dau propoziția întreagă.
- Imagini și filmări doar cu licență care permite folosirea în reclame. Meta nu dă voie la conținut care încalcă drepturile altcuiva: îl scoate când e raportat și [poate închide conturile care repetă](https://transparency.meta.com/reports/intellectual-property/protecting-intellectual-property-rights/).

## Ce e aici

| Loc | Ce conține |
|---|---|
| `docs/NISA.md` | cercetarea de nișă, cu surse |
| `clipuri/001-cabluri/SCENARIU.md` | scenariul, titlurile, descrierile, ce e real și ce e montat, licențele |
| `clipuri/001-cabluri/film/` | filmarea tool-ului, cadru cu cadru (Playwright) |
| `clipuri/001-cabluri/explicatie.py` | animația explicativă (Manim) |
| `clipuri/001-cabluri/sunet.py` | muzica și efectele, sintetizate |
| `clipuri/001-cabluri/fa_clipul.sh` | tot drumul de la cadre la mp4 |
| `remotion/` | montajul: camera, textele, tranzițiile |
| `clipuri/002-un-singur-mesaj/SCENARIU.md` | scenariul, titlurile, descrierile, ce e real și ce e montat, licențele |
| `clipuri/002-un-singur-mesaj/magazin/` | dosarul filmat: skillul `reclama` și uneltele care montează reclama |
| `clipuri/002-un-singur-mesaj/film/` | clipul din jurul reclamei: terminalul redat, peretele, straturile, textele, sunetul |
| `brand/` | marca S&T: culori, litere, final, și verificarea lor în cod |
| `skill/reclama/` | skillul „Reclama by S&T”: face reclame din filmările oricui, dintr-un mesaj |
| `clipuri/003-un-rand/` | clipul cu skillul: scenariul, sursele, înregistrarea terminalului, scenele 3D, sunetul |
| `clipuri/004-pe-beat/` | clipul pe beat, fără voce: lumea 3D cu ploaie, markerul roșu, planul reclamei, mixajul cu sunete adevărate |
| `clipuri/005-o-singura-poza/` | reclama la burger: poza desfăcută în straturi, lumea cu foc, sunetul, plus ce am luat de la reclamele mari |
| `clipuri/006-ramane-burgerul/` | „Lasă burgerul”: afișul dezlipit, reclama nouă, comparația, oferta; scenariul, sursele, sunetul |
| `clipuri/007-o-gatim/` | „O gătim”: reclama gătită ca un burger, din filmări, cu litere din carne, castravete, cașcaval, ketchup și chiflă; scenele, straturile cu cuvinte, sunetul |
| `clipuri/008-cum-am-gatit-o/` | „Cum am gătit-o”: filmarea din 007 lângă reclamă, despărțite de o linie aurie |
| `clipuri/012-la-frizer/` | „La frizer”: reclama nemontată, un client netuns pe scaun; păr adevărat în 3D, litere din păr, montaj pe drop; scenariul, sursele, scenele și sunetul |
| `clipuri/015-lab-noir/` | reclamă de parfum: sticla făcută în 3D, scenele, culoarea, textele, sunetul; scenariul și sursele |
| `clipuri/016-cum-am-facut/` | „Cum am făcut-o”: sticla în Blender, panourile de montaj, zidul de 750 de cadre |
| `clipuri/017-in-sticla/` | schița „Ce e în sticla asta?” și bucățile 3D refolosite: boabe, trandafir, vanilie, sticla, sunetul |
| `clipuri/019-unele-seri/` | „Unele seri rămân cu tine”: textul proprietarului, ingredientele văzute prin sticlă, cutia, picătura |
| `clipuri/020-cum-am-facut-019/` | „Cum am făcut-o” rapid pentru 019: schelet, lut, final, harta UV din sticlă, culoare, sunet, 823 de cadre |
| `coperti/` | coperțile de probă ale contului (cafenea, frizerie, detailing, sală), caruselele „Hibridă”, „Închis” și „Rețeta”, poza de profil |
| `docs/PREMIUM.md` | ce face o reclamă să pară premium: textul, oferta, așezarea în pagină, cu surse |
| `docs/CONT.md` | contul S&T: ce luăm de la 20 de conturi mari, profilul, săptămâna, drumul până la client |
| `docs/MANUAL.md` | cum lucrează 23 de conturi mari, pe 13 teme: loc, idei, scris, filmat, montaj, serii, ritm, creștere, oameni, vânzare, bani, echipă, cifre |
| `docs/STUDIU.md`, `studiu/` | ce am învățat din trei conturi mari despre AI, cu măsurătorile |
| `verifica.py` | verificarea clipului gata, la ambele feluri de clip |

## Greșeli noi, prinse la primul clip

Se adaugă la lista din `GRESELI.md`, doar pentru contul acesta.

| Ce s-a întâmplat | Regula | Verificare |
|---|---|---|
| Scria „CER CURAT.” cât se mai vedeau două fire. | Fiecare text e adevărat în cadrul în care apare, nu doar la final. | cu ochiul, cadrul mărit de la mijlocul fiecărui text |
| Explicația stătea pe loc în ultima jumătate de secundă, iar comparația aproape deloc nu se mișca. | Camera se mișcă tot timpul, și când imaginea stă. | automat: `verifica.py`, cel puțin 6% din imagine în mișcare |
| „DUPĂ” apărea cu 0,6 s înainte ca poza să fie „după”. | La comparații, textul apare când imaginea e deja așa. | cu ochiul, primul cadru al fiecărui text |
| La dezvăluire scăpa un cadru limpede înaintea luminii: se vedea ca o clipire. | Lumina e cea mai tare chiar pe cadrul schimbării. | automat: `verifica.py` |
| Două texte aveau patru și cinci cuvinte. | 1–3 cuvinte pe ecran, ca la Blup (6.12). | automat: `verifica.py` |
| Mouse-ul sărea dintr-un loc în altul. | Mouse-ul are drum între două butoane. | cu ochiul, cadru cu cadru |
| Textul acoperea butonul despre care vorbea. | Fereastra se termină deasupra textului. | cu ochiul |
| AI-ul lăsa o pată la cutiile galbene de pe perete, în toate cele 6 încercări. | Ce nu iese în tool-ul real nu intră în clip. | proba pe tool, înainte de scenariu |

## Greșeli noi, prinse la al doilea clip

| Ce s-a întâmplat | Regula | Verificare |
|---|---|---|
| Pe ecran stătea uriaș doar „LUNI”. Nu înțelegea nimeni la ce se referă. | Cuvântul mare spune ceva și citit singur, iar textul întreg e o propoziție normală. | cu ochiul: întâi citești doar cuvintele mari, apoi propozițiile cap la cap |
| „Te MIȘTI” lăsa pe perete doar „MIȘTI”. | Un verb nu se rupe de „te” sau „se”. | la fel |
| Virgula lui Ș era ascunsă după capul omului. | Litera cu semn dedesubt stă mai sus. | cadrul mărit, literă cu literă |
| Ștergerea mărcii de pe haine schimba culoarea dinților. | O corecție automată se verifică și acolo unde nu trebuie să lucreze. | cadre mărite cu fața |
| Filmările gratuite arătau mărcile hainelor și ale aparatului foto. | Licența filmării nu acoperă mărcile din ea: se șterg sau se alege alt cadru. | cu ochiul, la mărime întreagă |
| Marca era ștearsă pe filmarea mare, dar rămăsese pe cartonașul mic, făcut din filmarea brută. | Marca se șterge la sursă, iar toate scenele folosesc varianta curată. | fiecare loc în care apare filmarea, mărit |
| În primele cadre ale scenei, aparatul foto era pe jumătate transparent. | Modelul de decupare vede întâi o secundă de filmare; abia apoi se păstrează cadrele. | primele cadre ale fiecărei scene, mărite |
| Cuvântul uriaș „MODELE”, deasupra unei femei, se citea ca manechine. | Cuvântul mare se citește împreună cu ce se vede în cadru. | cu ochiul, înainte de montaj |
| Pe copertă, „Vrei să” părea un singur cuvânt. | Spațiul dintre cuvinte se verifică la mărimea de pe telefon. | coperta, micșorată |
| Scria „le-a făcut singur” și despre muzică, dar piesa e gata făcută. | Verbul e cel adevărat: muzica e pusă, nu făcută. | cu ochiul, fiecare text lângă lista „Ce e real și ce e montaj” |

## Greșeli noi, prinse la al treilea clip și la skill

| Ce s-a întâmplat | Regula | Verificare |
|---|---|---|
| Pe machetă, soclul tăia codița lui „p” și virgula din „pâinea,”. | Literele cu coadă stau mai sus sau soclul coboară. | proba la mărime mare, cu p, g, ș și virgulă |
| Claude n-a văzut melodia din folder și a pus tema skillului. | Ce e în folder se anunță, nu se așteaptă să fie găsit. | automat: `vezi` o arată, iar verificarea planului avertizează |
| Un fișier stricat oprea tot skillul. | Un fișier care nu se citește se sare, cu un avertisment. | automat: `vezi` cu un mp4 stricat în folder |
| Claude scria planul prin terminal și rămânea la o cerere de permisiune. | Skillul spune cu ce unealtă se scrie, iar comenzile lui au voie din start. | un Claude nou, cu un singur mesaj, până la mp4 |
| Vitrinele se ascundeau una după alta, iar strada era doar acoperișuri. | Într-o scenă 3D cu multe obiecte, fața care contează se vede de la fiecare. | planșa cu cadre, înainte de randare |

## Greșeli noi, prinse la al patrulea clip

| Ce s-a întâmplat | Regula | Verificare |
|---|---|---|
| În locul reclamei rula filmarea brută: o imagine mare fusese pusă peste textura unei imagini mici. | Fiecare mărime de imagine are textura ei. | mesajele WebGL din consolă se citesc, nu se sar |
| Când un cadru se deschidea, în spate era negru: se vedea cutia ecranului. | Ce se deschide arată scena următoare din prima clipă. | trecerile, cadru cu cadru |
| La saltul de cameră, două cadre erau goale. | Primul cadru de după salt are deja ce arăta. | la fel |
| Cerneala împrăștiată se oprea pe o linie dreaptă. | O explozie pleacă din mijlocul a ce explodează. | cadrul de la 0,05 s după lovitură |
| Întrebarea roșie se termina de scris cu o jumătate de secundă înainte de tăietură, iar ceața roșie o înghițea. | Textul scris literă cu literă rămâne întreg cel puțin 0,8 s, iar în jurul lui e negru. | automat pentru timp: `film/texte.py` și `verifica.py`; cu ochiul pentru rest |
| Liniile subțiri din „RUN” dispăreau, iar cercul tăia litera N. | Cuvântul pe care omul trebuie să-l scrie e cel mai gros și are loc întreg în cerc. | cadrul micșorat la mărimea de pe telefon |
| Emblema mașinii se vedea pe capacul roții. | Se șterge la sursă, pe toate decupajele din aceeași filmare. | cadre mărite, la fiecare a opta imagine |

## Greșeli noi, prinse la al cincilea clip

| Ce s-a întâmplat | Regula | Verificare |
|---|---|---|
| Literele subțiri, de aur, se pierdeau peste flăcări. | Peste foc, poze și filmări: litere groase, alb cald, cu margine închisă. | coperta, micșorată cât pe telefon |
| Efectul de aer fierbinte îndoia și literele, nu doar focul. | Un efect de imagine ocolește textul. | un cuvânt mare, la mărime întreagă |
| La începutul căderii, chifla urca peste titlu. | Aparatul cade odată cu obiectul. | prima jumătate de secundă, cadru cu cadru |
| La capătul salatei ieșea un vârf negru: plasa 3D se plia. | La marginea unui decupaj, adâncimea se netezește. | fiecare strat singur, mărit, cu foc în spate |
| Când masa dispărea, baza flăcărilor se vedea tăiată drept. | Flacăra se stinge înaintea obiectului care îi ascunde baza. | trecerile, cadru cu cadru |
| Unda de șoc răsucea imaginea în punctul din care pleca, ca într-un ochi. | Un efect care împinge imaginea nu trece de propriul centru. | primele trei cadre după fiecare lovitură, mărite |
| RUN apărea între două bătăi. | Cuvântul pe care omul trebuie să-l scrie cade pe cea mai tare bătaie din partea lui. | loviturile din melodie, măsurate |
| Prima propoziție spunea „e făcută dintr-o singură poză”, deși focul și fumul erau filmate separat. | Prima propoziție spune exact ce s-a întâmplat: „a pornit de la”. | cineva care n-a lucrat la clip caută ce nu e adevărat |
| Semințele rapide lăsau o urmă în trepte, apoi păreau bețe de chibrit. | Ce se mișcă repede se topește pe drumul lui: fiecare punct e acoperit cât stă obiectul peste el, nu desenat de câteva ori. | cadrele de după fiecare lovitură, mărite de două ori |
| Partea ascunsă a straturilor era un petec închis: carnea părea arsă, cheddarul se pierdea. | Ce apare când obiectul se desface se face la fel de frumos ca partea din poză, din bucăți adevărate din ea. | fiecare strat singur, pe fond gri |
| Etichetele stăteau împreună doar 0,7 s și erau mici. | Toate odată cel puțin 0,8 s, la 50 px, în golurile dintre obiecte. | mijlocul scenei, micșorat cât pe telefon |
| Cât scria „Asta e POZA.”, cartonașul stătea cu spatele. | Lucrul numit de text se vede tot timpul cât stă textul. | toate cadrele cu textul |
| Semințele care zburau lăsau urme în trepte. | Ce e mic și rapid se întinde pe drumul lui, nu se copiază de câteva ori. | un cadru de după lovitură, mărit |
| Între foc și semnul de la final era jumătate de secundă aproape neagră. | Finalul începe din spatele ultimei imagini. | foaia cu cadrele trecerii |
| Sunetul avea vârful bun, dar după codare urca cu 3 dB. | Vârful se măsoară pe mp4, nu pe fișierul de sunet. | automat: `verifica.py` |

## Greșeli noi, prinse la clipul 012

Clipul a fost terminat, trimis și respins: „e vechi”. De aici încolo, lista asta se trece înainte de orice randare lungă.

| Ce s-a întâmplat | Regula | Verificare |
|---|---|---|
| Foarfeca trecea pe lângă păr: se auzea tăietura și cădea păr, dar nimic nu era tăiat. | Lamele se închid pe fire. Firele se despart, cad și se aud în același cadru. | trei cadre înainte și trei după fiecare tăietură, mărite de trei ori |
| Lumea era veche: scaun din lemn și alamă, mașină aurie, tonuri de sepia, frizer cu pălărie și vestă. | Decorul, hainele și uneltele se aleg după anul de azi: lumină curată, negru mat, crom, tatuaje, mănuși negre. | foaia cu toate cadrele, privită de cineva care întreabă doar „din ce an e?” |
| Litere late, groase, cu margine aurie și relief: păreau ieftine. | Un singur font bun, curat, fără contur, relief, umbră sau textură. Două mărimi, nu cinci. | titlul singur, alb pe negru, trebuie să arate bine fără niciun efect |
| Maro, crem, auriu și galben pe maro: totul se amesteca. | Negru, alb și o singură culoare vie. Culoarea vie apare doar unde vrei să se uite omul. | cadrul micșorat la 200 px: titlul și subiectul se despart imediat |
| Litere din păr în scena de deschidere: greu de citit, în loc să impresioneze. | Un efect cu textură se folosește o singură dată, pe un cuvânt scurt. Restul textului rămâne curat. | textul citit în mișcare, la viteză normală |
| Proprietarul a văzut stilul abia la final, după ore de randare. | Întâi un cadru de stil, trimis imediat. Randarea lungă începe după el. | cadrul de stil e trimis înaintea primei randări lungi |
| Obiecte făcute în 3D acolo unde existau filmări adevărate mai bune. | Se filmează ce se poate filma. 3D-ul rămâne pentru ce nu se poate filma. | la fiecare scenă 3D: există filmarea asta undeva, gratuit? |
| Verificarea automată a fost pornită după livrare. | `verifica.py` se rulează înainte să plece clipul. | raportul stă lângă fișierul trimis |
| Primul fișier avea 97 MB, greu de deschis pe telefon. | Cel mult 50–55 MB pentru jumătate de minut. | mărimea fișierului, înainte de trimitere |

## Refacerea clipului 001

```bash
cd ai-studio/remotion && npm install
# filmarea cere Playwright cu Chromium; în cloud e deja instalat, altfel, în folderul film: npm install --no-save playwright && npx playwright install chromium
cd ../clipuri/001-cabluri/film
node filmare.cjs A profilA && node filmare.cjs B profilB     # filmează tool-ul, circa un minut fiecare
cd .. && PY=python3 bash fa_clipul.sh film/cadre lucru        # cere manim, numpy, fonttools, brotli, pillow, ffmpeg
python3 ../../verifica.py lucru/cablurile.mp4 ../../remotion/src/Cabluri.tsx ../../remotion/src/plan.json lucru/foi
```

## Refacerea clipurilor 002–005

Pentru 003, 004 și 005, comenzile sunt la sfârșitul fișierului `SCENARIU.md` din folderul fiecăruia. Pentru 002, pașii sunt în `clipuri/002-un-singur-mesaj/`: `aduce.sh` descarcă fonturile, bibliotecile și modelul de decupare, iar `film/fa_clipul.sh` merge de la filmarea terminalului la mp4.
