# 016 „Cum am făcut-o” (27 s)

Ferestre de Mac ca niște raze X peste sticlă, apoi montajul, culoarea, zidul de 750 de cadre și reclama.

- `film.html` + `film.js`: tot clipul, funcție de cadru (`seek(n)`), 30 de cadre pe secundă, 120 de bătăi pe minut
- `pregatire.py`: imaginile pentru vizor, miniaturi și tapet, din cadrele reclamei 015
- `poza.js`: scoate cadrele; `cum_mixaj.py`: sunetul (folosește `015-lab-noir/sunet/mixaj.py`)
- Etapele sticlei: `015-lab-noir/film/facere.py` cu `STADII=1`, planul în `raze.json`
- Interfața de montaj e desenată de noi și arată datele reale ale reclamei (scene, texte, unde de sunet, culoare)
- Fonturi, din npm, nu stau aici: Instrument Serif și Inter (licență SIL OFL)
