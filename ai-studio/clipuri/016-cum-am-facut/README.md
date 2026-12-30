# 016 „Cum am făcut-o” (27 s)

Sticla e filmată din Blender (formă, parfum, randare), apoi montaj, tăieturi pe ritm, culoare, efecte, sunet, export, zidul de 750 de cadre și reclama.

- `film.html` + `film.js`: tot clipul, funcție de cadru (`seek(n)`), 120 de bătăi pe minut
- `panouri.js`: panourile de montaj, desenate de noi; scenele, textele, undele și graficele sunt cele adevărate ale reclamei 015
- `poza.js`: scoate cadrele (`PAG=film node poza.js DIR i/4 810`); `pregatire.py`: imaginile pentru vizor, miniaturi și tapet
- `mixaj.py`: sunetul (folosește `015-lab-noir/sunet/mixaj.py`)
- Filmările de ecran din Blender, melodia și fonturile nu stau aici. Fonturi: Instrument Serif și Inter (licență SIL OFL, din npm)
- Panourile nu sunt o captură dintr-un program anume. Nu spunem că sunt.
