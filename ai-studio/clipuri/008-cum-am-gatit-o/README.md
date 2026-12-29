# 008 · Cum am gătit-o

Clip de 12,2 s, 1080×1920, 30 de cadre pe secundă, fără voce. **Nepostat, neaprobat încă.** E a doua postare făcută din clipul 007: în stânga filmarea, în dreapta reclama, în același timp. De ce facem așa ceva: [`../../docs/CONT.md`](../../docs/CONT.md), punctul 1.

**Descrierea:**

```
Stânga: filmarea. Dreapta: reclama. 🍔

Comentează RUN și îți trimit rețeta.
```

| Timp | Cadre | Ce se vede |
|---|---|---|
| 0,0–1,5 s | 0–44 | Burgerul, tăiat în două de o linie aurie. În stânga scrie CUM AM GĂTIT-O, în dreapta curge sosul |
| 1,5–3,5 s | 45–104 | Tigaia: filmarea, apoi linia trece și lasă în urmă literele prăjite |
| 3,5–5,5 s | 105–164 | Cuțitul: la fel, cu literele din castravete |
| 5,5–7,5 s | 165–224 | Plita: la fel, cu culoarea și cuvântul CULOARE |
| 7,5–9,5 s | 225–284 | Sosul: la fel |
| 9,5–12,2 s | 285–364 | Finalul din 007: COMENTEAZĂ RUN |

Linia ajunge mereu pe bătaie. Etichetele FILMAREA și RECLAMA apar numai când linia stă pe mijloc.

## Sursele

Nimic nou: aceleași filmări, aceeași melodie și aceleași sunete ca la 007, trecute în [`../007-o-gatim/SURSE.md`](../007-o-gatim/SURSE.md). Vâjâitul și ticul liniei sunt sintetizate în `film/sunet.py`.

## Cum se reface

Folderul de lucru (`ATELIER`) ține filmările, cadrele clipului 007 (`008/cadre`), melodia și sunetele. Nu e în repo.

```bash
export ATELIER=/cale/catre/atelier FONT_ANYBODY=$ATELIER/008/font/anybody LUCRU=$ATELIER/008/lucru
export PYTHONPATH=$PWD/clipuri/007-o-gatim/film
cd $ATELIER/008
python .../film/brut.py 0 1                  # filmarea netratată, cu aceeași încadrare ca în 007
python .../film/extra.py taie 165 180        # cadre curate din 007, fără trecerea dintre scene
python .../film/extra.py culoare 225 240
python .../film/extra_sos.py 0 1             # scena cu sos, fără rândul „ÎI PUI”
python .../film/cumam.py cadre 0 1           # cadrele clipului; K N pentru mai multe procese
python .../film/sunet.py                     # mixajul, la −14 LUFS
```

Verificat pe fișierul gata: 365 de cadre, niciun flash de un cadru, sunet pe fiecare trecere, −14,0 LUFS, vârf −1,3 dBFS.
