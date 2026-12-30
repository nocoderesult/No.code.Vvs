# 017 „Ce e în sticla asta?” · scenariu

27,4 s, 1080×1920, 30 de cadre pe secundă, 140 de bătăi pe minut (o bătaie = 12,857 cadre). Melodia începe la 41,195 s.

**Ideea:** un singur zoom care nu se oprește. Intrăm în sticlă, din lichid în cafea, din cafea în trandafir, din trandafir în vanilie, până rămâne o picătură. Pe drop ne întoarcem prin toate, cu viteză, și ajungem iar la sticlă. Fiecare trecere e o picătură prin care se vede lumea următoare.

| Bătăi | Imagine | Text |
|---|---|---|
| 0–4 | sticla pe travertin, umbre de frunze; ne apropiem | Ce e în sticla asta? |
| 4–8 | în parfum, printre bule | Esențe din Franța. |
| 8–13 | boabe scanate, sărite în aer | Cafea proaspătă. |
| 13–19 | trandafir scanat, cu rouă | Trandafir. |
| 19–24 | păstăi cu semințe, pe cremă care se învârte | Vanilie. |
| 24–32 | liniște: o picătură, cu sticla în ea | Concentrație 20%. |
| 32–36 | **drop**: înapoi prin toate lumile | |
| 36–44 | sticla, cu ingredientele în aer | O combinație neașteptată. / Blend No. 191. |
| 44–52 | o tăietură pe fiecare bătaie: cafea, trandafiri, vanilie | Maturat 14–21 de zile. / Îmbuteliat manual. |
| 52–58 | cele două mărimi | 50 ml 59 lei / 100 ml 99 lei |
| 58–64 | cadrul de la început, ca să se lege | Îl găsești pe labnoir.ro. |

Pe fiecare lovitură din muzică imaginea sare scurt înainte și înapoi, cu sunetul ei: boabe, frunze, picături, pufăit, bas.

## Pașii
`film/aduce.py` (modele) → `film/film.py` (cadrele 3D, în paralel, din `film/randare.json`) → `film/monta.py` (treceri, culoare, texte) → `sunet/mixaj.py` (sunet).
