# 007 · O gătim

Clip de 21 s, 1080×1920, 30 de cadre pe secundă, fără voce, cu muzică și efecte sonore. **Nepostat.**

**Ideea într-o frază:** o reclamă se gătește ca un burger, iar literele arată ca mâncarea din fiecare scenă: carne, castravete, ketchup, cașcaval, chiflă.

**Pentru cine:** oameni care au o afacere și filmări, dar nu știu să le monteze.

**Ce vinde:** rețeta (skillul nostru) sau pe noi: „Vrei rețeta? Sau o gătim noi?”

**De ce ține:** fiecare pas al montajului se vede făcut cu mâncare: tăiat, culoare, sos, servit. La mijloc, pașii cad unul peste altul și devin un burger, apoi burgerul se desface și se vede rețeta.

De ce e altfel decât 006: proprietarul a respins poza care stă și titlul mic din stânga. Aici pornim din filmări adevărate, iar peste ele stau litere mari, în relief, din carne, castravete, cașcaval, ketchup și chiflă. Nimic nu stă pe loc.

## Scenariul

Melodia are 120 de bătăi pe minut, deci o bătaie la fiecare 15 cadre. Basul intră exact la secunda 10.

| Timp | Cadre | Scrie | Ce se vede |
|---|---|---|---|
| 0,0–1,4 s | 0–41 | RECLAMA TA E **CRUDĂ** | Litere din carne crudă, deasupra unei tigăi |
| 1,4–2,0 s | 42–59 | aceleași cuvinte | Tigaia ia foc: rândul de sus arde, literele de carne se rumenesc |
| 2,0–4,0 s | 60–119 | O **GĂTIM?** | Literele se prăjesc în flăcări |
| 4,0–5,5 s | 120–164 | TAI CE E **ÎN PLUS.** | Cuțitul taie pe bătaie; literele sunt din castravete, cad la primele două lovituri și sar la celelalte |
| 5,5–6,0 s | 165–179 | ÎI DAI | Ultima lovitură taie cadrul în fâșii, iar dedesubt e plita, în gri |
| 6,0–8,0 s | 180–239 | ÎI DAI **CULOARE.** | Burgerul se întoarce în aer și lasă în urmă cuvântul. Când cade pe plită, la 6,5, intră culoarea; fiecare literă e alt ingredient |
| 8,0–10,0 s | 240–299 | ÎI PUI **SOS.** | Un jet de ketchup scrie cuvântul, apoi două picături cad pe chiflă. Înainte de lovitură se face liniște |
| 10,0–12,0 s | 300–359 | TAI · CULOARE · SOS | Intră basul. Chifla zboară, iar pașii cad unul peste altul, pe bătaie: castravete, carne, cașcaval, cu numele lor pe margine |
| 12,0–14,0 s | 360–419 | O SERVEȘTI **CALDĂ.** | Chifla se trântește; din spatele ei țâșnește cuvântul din cașcaval topit, cu fire care se întind și se rup |
| 14,0–16,0 s | 420–479 | VREI **REȚETA?** | Burgerul se desface în aer. Literele sunt din chiflă, cu semințe |
| 16,0–18,0 s | 480–539 | SAU O GĂTIM **NOI?** | Înapoi la foc |
| 18,0–21,0 s | 540–629 | COMENTEAZĂ **RUN** | Cade stratul pe care scrie RUN, apoi chifla, apoi steagul S&T. Muzica se oprește odată cu el. În ultimele zece cadre camera coboară înapoi la tigaie, ca reluarea să curgă |

## Ce e real și ce e montat

- **Filmate:** tigaia cu foc, cuțitul, burgerul întors pe plită, burgerul cu ketchup, chifla. Sunt filmări gratuite, nu ale noastre și nici ale unui client; vezi [SURSE.md](SURSE.md).
- **Făcute pe calculator, cadru cu cadru:** literele, straturile cu nume, cașcavalul topit, semințele și picăturile care zboară, steagul. Carnea și chifla de pe litere sunt din poze adevărate. Nimic generat cu AI.
- **Puse deasupra, din alte filmări:** flăcările și scânteile din fața literelor, aburul de lângă burger.
- **Sunetul:** o parte înregistrări, o parte făcute din cod (lama, jetul de ketchup, firele care se rup).
- Chifla care zboară e decupată din filmare; masa de sub ea e completată din culorile de lângă.
- Mâinile din filmări rămân cum sunt. Nu se vede nicio față.

**De știut:** skillul pe care îl trimitem face reclame din filmările omului, cu tăieturi pe muzică, culoare și text. Nu face literele din mâncare; ele sunt construite pentru clipul ăsta. De aceea clipul și descrierea nu promit „exact așa”, iar mesajul pentru RUN o spune direct.

**Unde stau literele:** în jumătatea de jos se opresc înainte de marginea din dreapta (cam 950 din 1080 px), ca să nu le acopere butoanele aplicației.

## Descrierea postării

```
O reclamă se gătește ca un burger 🍔

Comentează RUN și îți trimit rețeta.
```

## Mesajul pentru cine comentează RUN

```
Salut! Uite rețeta:

1. Tai ce e în plus. Rămân doar clipele în care se întâmplă ceva, tăiate pe bătaia muzicii.
2. Îi dai culoare. Aceleași culori și aceleași litere de la început până la sfârșit.
3. Îi pui sos. Puține cuvinte, mari, și câte un sunet la fiecare mișcare.
4. O servești caldă. Iese pe verticală, cu muzică, gata de postat.

O faci singur: pune filmările într-un folder și scrie „Fă-mi o reclamă” și ce vinzi. Skillul și pașii de instalare:
https://github.com/nocoderesult/No.code.Vvs/tree/claude/wizardly-brown-izwyzq/ai-studio/skill/reclama
Îți trebuie un calculator, Claude Code (cu abonament plătit) și Node. Skillul scrie cu litere mari, aurii; pe cele din mâncare le-am făcut noi, special pentru clipul ăsta.

Vrei și tu litere din ce vinzi? O gătim noi: scrie-ne ce vinzi.
```

## Cum se face din nou

Codul e în `film/`. Filmările, pozele, melodia și sunetele se descarcă din [SURSE.md](SURSE.md). Python are nevoie de `numpy opencv-python-headless scipy numba skia-python fonttools brotli shapely`, iar decupajele și de `onnxruntime`.

```
export FONT_ANYBODY=…/anybody LUCRU=…/lucru POZE=…/poze PYTHONPATH=film
(cd film/o_data && bash toate.sh)      # o singură dată: cadrele, decupajele, straturile
for k in 0 1 2 3; do python3 film/randare.py cadre 0 630 4 $k & done; wait
python3 film/mixaj.py melodie.mp3 sunete/ sunet.wav 630
```

| Fișier | Ce face |
|---|---|
| `litere.py`, `felie.py` | litera Anybody, literele tăiate în bucăți, cu margine și umbră |
| `ingrediente.py`, `castravete.py`, `lichid.py` | materialele: roșie, cașcaval, ceapă, chiflă, carne, ketchup, castravete; lichide lucioase care curg |
| `inele.py` | straturile rotunde cu cuvinte pe margine, desenate rază cu rază |
| `sc_*.py` | scenele; fiecare cadru se calculează singur, din numărul lui |
| `steag.py` | steagul S&T |
| `o_data/`, `pregatire_*.py` | pașii făcuți o singură dată: scot cadrele din filmări, urmăresc tigaia, decupează mâna, burgerul și chifla |
| `mixaj.py`, `mixaj_final.py` | sunetul; `mixaj_final.py` are ce se aude de la secunda 10 |
