# Coperțile contului

Seria „RECLAMA TA E ___”: un singur lucru pe copertă, cu cuvântul scris din ce vinde omul. S&T e ascuns ca obiect în poză. Sunt **coperți de probă**: clipurile lor nu sunt făcute încă.

| Fișierul | Ce scrie | Poza de bază |
|---|---|---|
| `cafea.py` | RECLAMA TA **DOARME**, în cafea | Pexels [5836617](https://www.pexels.com/photo/5836617/) |
| `frizer.py` | RECLAMA TA E **NETUNSĂ**, din păr tuns | Pexels [8552626](https://www.pexels.com/photo/8552626/) |
| `masina.py` | RECLAMA TA E **MURDARĂ**, scris cu degetul în praf | Pexels [12246987](https://www.pexels.com/photo/12246987/) |
| `sala.py` | RECLAMA TA E **SLABĂ**, din cretă, pe un disc de 0 KG | Pexels [27810158](https://www.pexels.com/photo/27810158/) |
| `hibrid.py` | **HIBRIDĂ**, fiecare literă din altă meserie; prima imagine din caruselul „cine suntem” | cele patru de sus, plus Pexels [35521826](https://www.pexels.com/photo/35521826/) (whisky), [9638442](https://www.pexels.com/photo/9638442/), [12901919](https://www.pexels.com/photo/12901919/) și [12901920](https://www.pexels.com/photo/12901920/) (trandafiri), [12998765](https://www.pexels.com/photo/12998765/) (cărămidă) |
| `felii.py` | imaginile 2–5: coperta, cu poza reală prinsă alături și „REAL … / CREAT …”; 6: TU **CE VINZI?** | aceleași, plus Pexels [12915481](https://www.pexels.com/photo/12915481/) (podium, randare 3D) |
| `inchis.py` | CONTUL TĂU PARE **ÎNCHIS**: 3 lucruri care îți alungă clienții, 5 imagini, scrise pe semnul unei uși | Pexels [1793031](https://www.pexels.com/photo/1793031/) |
| `sala_fara.py` | discul de la sală fără scris, pentru litera R din HIBRIDĂ | din `sala.py` |
| `maine.py` | CE GĂTIM **MÂINE?**, din abur | Pexels [5371583](https://www.pexels.com/photo/5371583/); `masca_clopot.py` decupează clopotul |
| `cum.py` | CUM AM GĂTIT-O | clipul 008 |
| `carusel.html`, `carusel.cjs` | „Rețeta nr. 1”, 6 imagini de 1080×1350 | cadre din clipul 007 |
| `poza.html`, `poza.cjs` | poza de profil, 640×640 | monograma S&T |

Licența Pexels lasă pozele să fie folosite în reclame, fără nume obligatoriu, dar nu urcate brute în altă parte. De aceea nu sunt în repo, ca și coperțile gata.

`cbaza.py` ține lucrurile comune: culoarea, zgomotul, așezarea literelor (Anybody, din `clipuri/007-o-gatim/film/litere.py`), rândul mic de sus.

## Reguli de așezare

- Clipurile: 1080×1920. În grilă se vede numai mijlocul, între y 240 și 1680.
- Caruselele noi: 1080×1440, adică exact cât se vede în grilă.
- La postările fixate, colțul din dreapta sus rămâne liber: acolo pune Instagram piuneza.
- Un singur obiect, un rând mic crem, un cuvânt mare. Se citește și la 130 de pixeli lățime.

## Cum se refac

```bash
export ATELIER=/cale/catre/atelier            # pozele în cei20/foto, fonturile în 008/font
cd $ATELIER/cei20/coperti-noi && python .../coperti/cafea.py && python .../coperti/sala_fara.py

cd $ATELIER/cei20/hibrid                       # pozele în cei20/foto/hibrid
python .../coperti/hibrid.py && python .../coperti/hibrid.py coperta      # fâșiile, apoi 1.png
python .../coperti/felii.py                                               # 2.png … 6.png
python .../coperti/inchis.py 1,2,3                                        # inchis/1.png … 5.png
```
