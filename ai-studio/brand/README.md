# Marca S&T, pe ecran

Aceleași culori, aceleași litere și aceeași lume în fiecare clip. Valorile sunt scrise într-un singur loc, `../skill/reclama/motor/brand.js`, și toate scenele le iau de acolo.

## Culorile

| Numele | Valoarea | Unde |
|---|---|---|
| noapte, fond, oțel | `#050608` `#090c11` `#10151d` | fundalul: negru rece, cu ceață |
| hârtie | `#eef0f2` | macheta, foaia, textul care contează |
| text, ceață | `#c3c9d2` `#8f98a4` | textul mic, liniile planșei |
| aur | `#f4e9cf` → `#cdb68a` → `#8a7048` | cuvântul mare, monograma, lumina caldă |
| roșu | `#d4372c` | cercul de marker, **o singură dată în clip** |

Filmările își păstrează culorile, doar puțin mai reci în umbre. O altă culoare apare numai dacă e a altcuiva și trebuie recunoscută: portocaliul lui Claude, doar în fereastra terminalului.

## Literele

| Fontul | Unde |
|---|---|
| Bodoni Moda | un singur cuvânt mare pe ecran (cel mult două, dacă nu se despart), auriu; cursiv, rândul de sub ofertă |
| Manrope | restul propoziției |
| JetBrains Mono | terminalul, numele fișierelor, cotele |

## Lumea

Reflector de sus, prin ceață. Planșă de arhitect, creion, compas, machetă albă. Camera zboară printre ele și nu stă niciodată pe loc.

## S&T în clip

- Monograma mică, sus la mijloc, în fiecare scenă, mai jos de butoanele aplicației.
- La sfârșit, monograma mare de aur: compasul o desenează, apoi prinde lumină. Fără oameni și fără nume.
- Numele partenerilor și fețele lor nu apar.

## Vocea

Puține cuvinte, „tu”, propoziții care se înțeleg din prima. Fără superlative, emoji, cifre sau rezultate inventate. Când vocea e făcută pe calculator, se spune.

## Verificarea

```bash
python3 brand/verifica.py skill/reclama clipuri/003-un-rand/film
```

Citește codul și spune fiecare culoare și fiecare font din afara mărcii. Nu vede filmările și nici dacă roșul apare o singură dată: asta se verifică pe cadre.
