# 012 · La frizer

Clip de 28 s, 1080×1920, 30 de cadre pe secundă, fără voce, pe melodia aleasă de proprietar. **Nepostat.**

**Ideea într-o frază:** o reclamă nemontată e un client netuns: o așezăm pe scaun, o tundem și iese altfel.

**Pentru cine:** oameni care au o afacere și filmări, dar nu știu să le monteze.

**Ce vinde:** rețeta (skillul nostru): „Comentează RUN”.

**De ce ține:** clientul de pe scaun e chiar telefonul cu filmarea lui. Fiecare mișcare a frizerului e un pas adevărat de montaj: scurtat pe laterale = cadrul lat devine vertical, luat din lungime = 1:15 ajunge 0:06, aranjat = culoare. La jumătate intrăm în telefon și vedem reclama de 6 secunde ieșită din filmarea de la început.

## Regulile învățate, aplicate aici

- Începe direct pe drop, cu scaunul deja în mișcare; titlul e pe ecran din primul cadru și are patru cuvinte.
- Problema și soluția apar în primele cinci secunde.
- Propoziția de pe ecran se și întâmplă: „scurt” se scurtează, din „lungime” se taie, „aranjăm” se aranjează, „altul” se ridică odată cu scaunul.
- Un singur cuvânt mare pe scenă, o singură literă, două mărimi. Cuvântul trece prin spatele pălăriei.
- Originalul se vede lângă rezultat: la secunda 22 intră telefonul netuns, la 23 iese cel tuns, pe aceeași mișcare.
- Marca stă pe obiecte (mașina de tuns, oglinda, spătarul), iar numele apare abia la sfârșit.
- Un singur îndemn. Sfârșitul se leagă de primul cadru.

## Scenariul

Melodia are 120 de bătăi pe minut, deci o bătaie la fiecare 15 cadre. Primul cadru cade pe drop (secunda 24,06 din melodie). Mișcările mari cad pe bas și pe palme.

| Timp | Cadre | Scrie | Ce se vede |
|---|---|---|---|
| 0,0–2,0 s | 0–59 | RECLAMA TA E **NETUNSĂ** | Scaunul se învârte și se oprește pe palmă; pe telefon merge filmarea lată, nemontată, iar bretonul îi acoperă ecranul. Cuvântul e din păr |
| 2,0–4,0 s | 60–119 | O **TUNDEM?** | Mașina aurie S&T trece peste literele din păr, iar părul cade |
| 4,0–7,0 s | 120–209 | **SCURT** PE LATERALE. | Mașina ia stânga, apoi dreapta; cuvântul se îngustează la fiecare trecere, iar pe ecran cad marginile filmării și rămâne cadrul vertical |
| 7,0–8,0 s | 210–239 | la fel | Mașina adevărată, la tâmplă |
| 8,0–11,0 s | 240–329 | LUĂM DIN **LUNGIME.** | Foarfeca taie bretonul de două ori; cuvântul se scurtează odată cu el, iar pe ecran timpul scade de la 1:15 la 0:26 și la 0:06 |
| 11,0–12,0 s | 330–359 | la fel | Foarfeca adevărată |
| 12,0–13,5 s | 360–404 | **ARANJĂM** CE RĂMÂNE. | Pieptenele dă freza pe spate; literele strâmbe se îndreaptă pe rând, iar imaginea capătă culoare |
| 13,5–14,0 s | 405–419 | la fel | Pieptenele și pulverizatorul adevărate |
| 14,0–16,0 s | 420–479 | E BINE **AȘA?** | Oglinda arată ceafa, telefonul dă din cap de două ori, apoi camera intră în ecran. O bătaie de liniște |
| 16,0–22,0 s | 480–659 | TE AȘEZI **UNUL.** TE RIDICI **ALTUL.** | Reclama frizeriei, 6 secunde: pelerina, foarfeca, briciul, barba, scaunul care urcă în trepte |
| 22,0–23,0 s | 660–689 | INTRĂ **AȘA.** | Scaunul se oprește cu telefonul netuns |
| 23,0–24,0 s | 690–719 | IESE **AȘA.** | Aceeași oprire, cu telefonul tuns |
| 24,0–25,8 s | 720–776 | SCAUNUL E **LIBER.** | Scaunul gol se oprește cu fața |
| 25,8–28,0 s | 777–839 | COMENTEAZĂ **RUN** | Scaunul se întoarce și arată emblema S&T, apoi o ia de la capăt |

## Ce e real și ce e montat

- **Filmate:** toate cadrele cu oameni. Sunt filmări gratuite dintr-o frizerie, nu ale noastre și nici ale unui client; vezi [SURSE.md](SURSE.md).
- **Făcute pe calculator:** telefonul cu păr, uneltele aurii, literele, oglinda, scaunul gol (modelul scaunului e gratuit). Nimic generat cu AI.
- **Cronometrul e adevărat:** cele cinci filmări din care e făcută reclama au împreună 75,3 s, bucățile alese au 26,2 s, iar reclama are 6,0 s.
- Peretele de deasupra scaunului e prelungit în sus, ca să încapă titlul. De pe pelerină e ștearsă marca unei mașini de tuns.
- **Sunetul:** mașina de tuns, foarfeca, pieptenele și clinchetele sunt făcute din cod; restul sunt înregistrări. Un cuvânt urât din melodie e acoperit de foarfecă.

## Cum se face din nou

1. `film/randare.json` pornește cadrele 3D pe 18 calculatoare (fluxul „S&T film”), iar `film/fir.json` a doua trecere, doar peste păr.
2. `film/taie.py` scoate cadrele din filmări, `film/masca.py` decupează oamenii.
3. `film/scene.py cadre` compune cele 840 de cadre (cu `film/mont.py` și `film/comp.py`), iar `film/mixaj.py` face sunetul.
4. ffmpeg le leagă la 30 de cadre pe secundă. Ies trei fișiere: clipul întreg, clipul doar cu efecte (melodia se adaugă la postare) și reclama frizeriei singură, 6 secunde.
