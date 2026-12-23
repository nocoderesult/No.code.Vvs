# ai-studio: contul despre AI

Clipuri scurte în română: un tool AI filmat pe ecran, cu text animat. Separat de Blup: alt folder, alt stil, alte conturi.

**Stadiu:** un clip de probă, arătat proprietarului. Nimic postat, nicio postare automată pornită. Fișierul mp4 nu e aici: repo-ul e public, deci intră după aprobare.

## Reguli

- Fără vocea OmniVoice (licență necomercială). Nimic plătit fără acordul proprietarului contului. Conturile lui Blup nu se ating.
- Clipul se arată înainte de orice postare.
- Titlurile, scrisul pe ecran și sunetul urmează `../reaction-studio/docs/KNOWHOW.md` și `../reaction-studio/docs/GRESELI.md`.
- Pentru fiecare tool se citesc două licențe: a codului și a modelului.
- Ce apare în clip e filmat din tool-ul real. Ce e montat peste se scrie în `SCENARIU.md`.

## Ce e aici

| Loc | Ce conține |
|---|---|
| `docs/NISA.md` | cercetarea de nișă, cu surse |
| `clipuri/001-cabluri/SCENARIU.md` | scenariul, titlurile, descrierile, ce e real și ce e montat, licențele |
| `clipuri/001-cabluri/film/` | filmarea tool-ului, cadru cu cadru (Playwright) |
| `clipuri/001-cabluri/explicatie.py` | animația explicativă (Manim) |
| `clipuri/001-cabluri/sunet.py` | muzica și efectele, sintetizate |
| `clipuri/001-cabluri/fa_clipul.sh` | tot drumul de la cadre la mp4 |
| `remotion/` | montajul: camera, textele, tranzițiile |
| `verifica.py` | verificarea clipului gata |

## Greșeli noi, prinse la primul clip

Se adaugă la lista din `GRESELI.md`, doar pentru contul acesta.

| Ce s-a întâmplat | Regula | Verificare |
|---|---|---|
| Scria „CER CURAT.” cât se mai vedeau două fire. | Fiecare text e adevărat în cadrul în care apare, nu doar la final. | cu ochiul, cadrul mărit de la mijlocul fiecărui text |
| Explicația stătea pe loc în ultima jumătate de secundă, iar comparația aproape deloc nu se mișca. | Camera se mișcă tot timpul, și când imaginea stă. | automat: `verifica.py`, cel puțin 6% din imagine în mișcare |
| „DUPĂ” apărea cu 0,6 s înainte ca poza să fie „după”. | La comparații, textul apare când imaginea e deja așa. | cu ochiul, primul cadru al fiecărui text |
| La dezvăluire scăpa un cadru limpede înaintea luminii: se vedea ca o clipire. | Lumina e cea mai tare chiar pe cadrul schimbării. | automat: `verifica.py` |
| Două texte aveau patru și cinci cuvinte. | 1–3 cuvinte pe ecran, ca la Blup (6.12). | automat: `verifica.py` |
| Mouse-ul sărea dintr-un loc în altul. | Mouse-ul are drum între două butoane. | cu ochiul, cadru cu cadru |
| Textul acoperea butonul despre care vorbea. | Fereastra se termină deasupra textului. | cu ochiul |
| AI-ul lăsa o pată la cutiile galbene de pe perete, în toate cele 6 încercări. | Ce nu iese în tool-ul real nu intră în clip. | proba pe tool, înainte de scenariu |

## Refacerea clipului

```bash
cd ai-studio/remotion && npm install
# filmarea cere Playwright cu Chromium; în cloud e deja instalat, altfel, în folderul film: npm install --no-save playwright && npx playwright install chromium
cd ../clipuri/001-cabluri/film
node filmare.cjs A profilA && node filmare.cjs B profilB     # filmează tool-ul, circa un minut fiecare
cd .. && PY=python3 bash fa_clipul.sh film/cadre lucru        # cere manim, numpy, fonttools, brotli, pillow, ffmpeg
python3 ../../verifica.py lucru/cablurile.mp4 ../../remotion/src/Cabluri.tsx ../../remotion/src/plan.json lucru/foi
```
