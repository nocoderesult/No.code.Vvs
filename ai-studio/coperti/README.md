# Coperțile contului

Seria „RECLAMA TA E ___”: un singur lucru pe copertă, cu cuvântul scris din ce vinde omul. S&T e ascuns ca obiect în poză. Sunt **coperți de probă**: clipurile lor nu sunt făcute încă.

| Fișierul | Ce scrie | Poza de bază |
|---|---|---|
| `cafea.py` | RECLAMA TA **DOARME**, în cafea | Pexels [5836617](https://www.pexels.com/photo/5836617/) |
| `frizer.py` | RECLAMA TA E **NETUNSĂ**, din păr tuns | Pexels [8552626](https://www.pexels.com/photo/8552626/) |
| `masina.py` | RECLAMA TA E **MURDARĂ**, scris cu degetul în praf | Pexels [12246987](https://www.pexels.com/photo/12246987/) |
| `sala.py` | RECLAMA TA E **SLABĂ**, din cretă, pe un disc de 0 KG | Pexels [27810158](https://www.pexels.com/photo/27810158/) |
| `maine.py` | CE GĂTIM **MÂINE?**, din abur | Pexels [5371583](https://www.pexels.com/photo/5371583/); `masca_clopot.py` decupează clopotul |
| `cum.py` | CUM AM GĂTIT-O | clipul 008 |
| `carusel.html`, `carusel.cjs` | „Rețeta nr. 1”, 6 imagini de 1080×1350 | cadre din clipul 007 |
| `poza.html`, `poza.cjs` | poza de profil, 640×640 | monograma S&T |

Licența Pexels lasă pozele să fie folosite în reclame, fără nume obligatoriu, dar nu urcate brute în altă parte. De aceea nu sunt în repo, ca și coperțile gata.

`cbaza.py` ține lucrurile comune: culoarea, zgomotul, așezarea literelor (Anybody, din `clipuri/007-o-gatim/film/litere.py`), rândul mic de sus.

## Reguli de așezare

- 1080×1920. În grilă se vede numai mijlocul, între y 240 și 1680.
- La postările fixate, colțul din dreapta sus rămâne liber: acolo pune Instagram piuneza.
- Un singur obiect, un rând mic crem, un cuvânt mare. Se citește și la 130 de pixeli lățime.

## Cum se refac

```bash
export ATELIER=/cale/catre/atelier            # pozele în cei20/foto, fonturile în 008/font
cd $ATELIER/cei20/coperti-noi && python .../coperti/cafea.py
```
