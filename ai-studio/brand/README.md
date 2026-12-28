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

| Fontul | Unde |
|---|---|
| Bodoni Moda | pe negru: un singur cuvânt mare pe ecran (cel mult două, dacă nu se despart), auriu; cursiv, rândul de sub ofertă |
| Anton | peste foc, poze și filmări: cuvântul mare, cu majuscule, alb cald, cu margine și umbră închise |
| Manrope | restul propoziției |
| Sedgwick Ave Display | scrisul cu markerul roșu: apare trăgând linia, literă cu literă, cel mult două propoziții în clip |
| JetBrains Mono | terminalul, numele fișierelor, cotele |

Contrastul bate stilul: dacă un cuvânt nu se citește dintr-o privire pe coperta micșorată cât pe telefon, se schimbă litera sau culoarea.

## Lumea

Reflector de sus, prin ceață. Planșă de arhitect, creion, compas, machetă albă. Camera zboară printre ele și nu stă niciodată pe loc. A doua lume, din 004: noapte, ploaie, asfalt ud în care se reflectă totul, litere de aur în 3D. A treia, din 005: foc, masă de lemn, fum și scântei, cu un singur produs în mijloc. Un clip stă într-o singură lume.

## S&T în clip

- Monograma mică, sus la mijloc, în fiecare scenă, mai jos de butoanele aplicației.
- La sfârșit, monograma mare de aur: compasul o desenează, apoi prinde lumină. Fără oameni și fără nume.
- Numele partenerilor și fețele lor nu apar.

## Vocea

Puține cuvinte, „tu”, propoziții care se înțeleg din prima. Fără superlative, emoji, cifre sau rezultate inventate. Când vocea e făcută pe calculator, se spune.

Arătăm, nu lăudăm unealta. În profil și în descrieri nu scriem că trebuie să montezi cu AI și nu numim Claude; în clip, numele apare cel mult o dată. Cine comentează RUN primește în mesaj ce și cum: unealta, pe nume, și ce îi trebuie. Eticheta AI a Instagramului rămâne pornită la clipurile care o cer.

## Profilul

Propunere, încă neaprobată de proprietar.

```
Nume:       S&T | Hybrid Cinema
Categorie:  Agenție de publicitate
Bio:        Reclame video pentru afaceri locale
            Din clipul tău obișnuit, o reclamă de cinema
            Comentează RUN și îți trimitem ce și cum
```

Primul rând spune ce facem și pentru cine, al doilea e promisiunea S&T, al treilea ce primește cine comentează. Bio-ul are 121 de caractere din 150, iar fiecare rând încape întreg pe un telefon îngust. Numele lung, „S&T Advertising | Hybrid Cinema”, are 31 de caractere, iar câmpul primește 30.

## Verificarea

```bash
python3 brand/verifica.py skill/reclama clipuri/003-un-rand/film
```

Citește codul și spune fiecare culoare și fiecare font din afara mărcii. Nu vede filmările și nici dacă roșul rămâne doar la marker: asta se verifică pe cadre.
