# Marca S&T, pe ecran

Aceleași culori, aceleași litere și aceeași lume în fiecare clip. Valorile sunt scrise într-un singur loc, `../skill/reclama/motor/brand.js`, și toate scenele le iau de acolo.

## Culorile

| Numele | Valoarea | Unde |
|---|---|---|
| noapte, fond, oțel | `#050608` `#090c11` `#10151d` | fundalul: negru rece, cu ceață |
| hârtie | `#eef0f2` | macheta, foaia, textul care contează |
| text, ceață | `#c3c9d2` `#8f98a4` | textul mic, liniile planșei |
| aur | `#f4e9cf` → `#cdb68a` → `#8a7048` | cuvântul mare pe fundal negru, monograma, lumina caldă |
| alb cald | `#ffffff` → `#ffe6bd` | cuvântul mare peste foc sau peste o poză |
| galben | `#ffc52e` | **doar RUN** și ce ține de el: tasta și cursorul. Liniile etichetelor sunt `hartie` |
| roșu | `#d4372c` | **doar markerul**: un cerc, un X sau o întrebare scrisă de mână. Lumina lui poate cădea pe asfalt, dar în jur rămâne negru. Niciodată litere de tipar sau fundal |

Filmările își păstrează culorile, doar puțin mai reci în umbre. O altă culoare apare numai dacă e a altcuiva și trebuie recunoscută: portocaliul lui Claude, doar în fereastra terminalului.

## Literele

**La clipurile din filmări, de la 007 încoace:** o singură familie, **Anybody**, groasă și îngustă, mare cât lățimea ecranului. Cuvântul care contează arată ca mâncarea din scenă (carne, castravete, cașcaval, sos), cu grosime, umbră și lumina scenei. Rândul de legătură e simplu, crem, puțin mai lat. S&T rămâne în Bodoni, auriu pe negru, pe un obiect din scenă: la 007, steagul din burger.

**Skillul și clipurile 003–005** folosesc literele de mai jos. Într-un clip nu se amestecă cele două stiluri. Geist a fost doar în 006, respins.

| Fontul | Unde |
|---|---|
| Bodoni Moda | pe negru: un singur cuvânt mare pe ecran (cel mult două, dacă nu se despart), auriu; cursiv, rândul de sub ofertă |
| Anton | peste foc, poze și filmări: cuvântul mare, cu majuscule, alb cald, cu margine și umbră închise |
| Manrope | restul propoziției |
| Sedgwick Ave Display | scrisul cu markerul roșu: apare trăgând linia, literă cu literă, cel mult două propoziții în clip |
| JetBrains Mono | terminalul, numele fișierelor, cotele |

Contrastul bate stilul: dacă un cuvânt nu se citește dintr-o privire pe coperta micșorată cât pe telefon, se schimbă litera sau culoarea.

## Lumea

Reflector de sus, prin ceață. Planșă de arhitect, creion, compas, machetă albă. Camera zboară printre ele și nu stă niciodată pe loc. A doua lume, din 004: noapte, ploaie, asfalt ud în care se reflectă totul, litere de aur în 3D. A treia, din 005: foc, masă de lemn, fum și scântei, cu un singur produs în mijloc. A patra, din 006: un produs, o lampă, întuneric și loc gol. A cincea, din 007: bucătăria, cu tigaie în flăcări, tocător, plită, masă de lemn și perete aproape negru; culorile puternice vin doar din mâncare și din foc. Un clip stă într-o singură lume.

## S&T în clip

- Monograma mică, sus la mijloc, în fiecare scenă, mai jos de butoanele aplicației. La 007 apare o singură dată, la sfârșit, pe steagul din burger: monograma pusă sus în fiecare scenă ar fi stricat imaginea.
- La sfârșit, monograma mare de aur: compasul o desenează, apoi prinde lumină. Fără oameni și fără numele lor.
- Numele partenerilor și fețele lor nu apar.

## Vocea

Puține cuvinte, „tu”, propoziții care se înțeleg din prima. Fără superlative, emoji, cifre sau rezultate inventate. Când vocea e făcută pe calculator, se spune.

Arătăm, nu lăudăm unealta. În profil și în descrieri nu scriem că trebuie să montezi cu AI și nu numim Claude; în clip, numele apare cel mult o dată. Cine comentează RUN primește în mesaj ce și cum: unealta, pe nume, și ce îi trebuie. Eticheta AI a Instagramului rămâne pornită la clipurile care o cer.

## Profilul

Propunere din studiul celor 20 de conturi, încă neaprobată de proprietar. De ce e așa și ce postăm: [`../docs/CONT.md`](../docs/CONT.md).

```
Nume:       S&T | Agenție de marketing
Categorie:  Agenție de publicitate
Bio:        Hibridă: filmăm ce ai, creăm ce lipsește 🎬
            Pentru afaceri locale ☕💈🚗
            Faci tu reclama? Comentează RUN
            O facem noi? Scrie-ne 👇
Link:       Analiză gratuită: ce îți alungă clienții
```

Suntem o **agenție de marketing hibridă**: filmare reală și imagine creată, după client. Sloganul: **„Filmăm ce ai. Creăm ce lipsește.”** Cuvântul „hibridă” apare mereu lângă explicația asta, niciodată singur.

Primul rând spune ce facem, al doilea pentru cine, apoi cele două uși: o faci tu sau o facem noi. Numele conține cuvintele după care caută un patron și încape în cele 30 de caractere ale câmpului; bio-ul are 124 din 150. Fără cifre și fără „cei mai buni” până nu avem clienți.

La fiecare reclamă spunem cinstit ce e real și ce e creat, pe imagine („REAL …” / „CREAT …”) sau în mesaj, înainte de treabă.

## Verificarea

```bash
python3 brand/verifica.py skill/reclama clipuri/003-un-rand/film
python3 brand/verifica.py clipuri/006-ramane-burgerul/film/{film.js,hartie.js,film.html}    # afis.js nu: afișul vechi încalcă regulile dinadins
```

Citește codul și spune fiecare culoare și fiecare font din afara mărcii. Nu vede filmările și nici dacă roșul rămâne doar la marker: asta se verifică pe cadre.
