# 003 · Un rând

Clip de 28,5 s, 1080×1920, cu voce, muzică și efecte. **Nepostat.**

**Ideea într-o frază:** nu știi să montezi, dar Claude face reclama din filmările tale dintr-un singur mesaj, iar concurența ta poate face asta chiar diseară.

**Pentru cine:** oameni cu o afacere mică, care au filmări și nu știu să le monteze.

**Tool-ul filmat:** Claude Code cu skillul nostru, `../../skill/reclama/`. Mesajul: „Fă-mi o reclamă scurtă. Pâine cu maia, mâine de la 7.”

## Scenariul

| Timp | Se aude | Ce se vede |
|---|---|---|
| 0,0–1,5 s | Nu știi să montezi? | Un oraș făcut din straturi de montaj: benzi cu filmări, „Mască”, „Corecție culoare”, noduri și curbe |
| 1,5–4,6 s | Uite cum face Claude o reclamă dintr-un singur mesaj. | Orașul se strânge într-o singură linie, din linie se deschide terminalul. Mesajul se scrie, iar cele patru filmări intră în el |
| 4,6–5,9 s | Alege cadrele. | Planșa cu cadre pe care a primit-o Claude, cu cadrul din cuptor încercuit cu roșu |
| 5,9–7,2 s | Scrie textul. | Textul reclamei, pe foaie |
| 7,2–8,7 s | Și le pune pe muzică. | O riglă cu unda melodiei; scenele se așază pe bătăi. Camera intră în prima |
| 8,7–21,0 s | (muzica) | Reclama întreagă, pe tot ecranul: „Întâi e doar aluat. Îl crestăm cu lama, iese din cuptor cu coaja aurie. Pâine cu maia. Mâine, de la 7.” |
| 21,0–23,6 s | Concurența ta poate face asta diseară. | Reclama rulează în vitrina unui magazin. Camera se retrage: se aprind și celelalte, una rămâne stinsă, „firma ta” |
| 23,6–26,2 s | Comentează RUN și îți trimit skillul. | La „RUN” se aprinde și vitrina ta, iar în ea rulează sfârșitul reclamei |
| 26,2–28,5 s | (final) | Monograma S&T, de aur |

## Descrierea postării

```
Nu știi să montezi? Claude a făcut reclama din clip din patru filmări și un singur mesaj, cu skillul nostru.

Comentează RUN și îți trimit skillul.
```

## Mesajul pentru cine comentează RUN

```
Salut! Uite skillul: https://github.com/nocoderesult/No.code.Vvs/tree/claude/wizardly-brown-izwyzq/ai-studio/skill/reclama

Îți trebuie un calculator și Claude Code, care merge cu abonamentul Claude plătit. Instalarea e scrisă pe pagină: copiezi un mesaj în Claude și o face el.
```

Eticheta AI a Instagramului se pornește la postare: vocea e făcută pe calculator.

## Ce e real și ce e montaj

**Real:**
- Mesajul, literă cu literă, și antetul ferestrei vin din înregistrarea terminalului (Claude Code 2.1.358). Claude avea instalat skillul nostru, care aduce stilul, animațiile și sunetul. În rest a primit doar mesajul și folderul cu patru filmări, apoi a lucrat singur până la capăt, fără nicio întrebare: 3 minute și 40 de secunde.
- Planșa cu cadre e fișierul la care s-a uitat Claude. Textul de pe foaie e cel scris de el în plan, literă cu literă.
- Imaginea reclamei e fișierul ieșit din aceeași înregistrare, neatins.

**Montaj:**
- Fereastra terminalului e redesenată din înregistrare, cu culorile noastre. Se văd doar antetul și rândul în care se scrie; anunțurile programului (limita săptămânală, sfaturi) nu apar. Scrisul e de trei ori mai rapid.
- Filmările care intră în terminal sunt o imagine a ideii: în realitate erau deja în folder.
- Cercul roșu e pus de noi. Claude a ales din filmarea aceea clipa de la 6,9 s; cadrul încercuit, cel de la 7,4 s, e cel mai apropiat de pe planșă.
- Sunetul reclamei e refăcut pentru film: aceleași efecte, la aceleași momente, dar cu altă melodie. În înregistrare, Claude a folosit tema proprie a skillului.
- Din reclamă lipsesc ultimele 2,7 s, adică monograma: filmul se termină cu ea. În vitrine apar cadre din aceeași reclamă.
- Orașul, foaia, rigla și strada sunt modele 3D. Brutăria e un exemplu, nu un client.
- Vocea e făcută pe calculator (Supertonic 3, vocea M3).

„Concurența ta poate face asta diseară” spune ce se poate, nu că cineva a și făcut-o. Se sprijină pe trei încercări cap-coadă, fiecare de 3:40–4:46 minute. Skillul a fost încercat numai pe Linux, în cloud.

## Refacerea

Din `film/`, cu skillul instalat (`npm install` în `../../../skill/reclama`):

```bash
./porneste.sh && ./filmeaza.sh a2 FOLDER_CU_FILMĂRI "Fă-mi o reclamă scurtă. Pâine cu maia, mâine de la 7."
python3 voce.py spune VOCE && python3 voce.py asculta VOCE        # Supertonic 3 și faster-whisper
XTERM=… node pregateste.mjs REZULTAT FOLDER_CU_FILMĂRI VOCE LUCRU  # XTERM: folderul cu @xterm/headless
node mixaj.mjs LUCRU VOCE MELODIE PLAN LUCRU/sunet.wav
node randeaza.mjs LUCRU LUCRU/sunet.wav film.mp4
```

Verificarea: `node texte.mjs LUCRU verificare.json`, apoi `python3 ../../../verifica.py film.mp4 verificare.json - foi/`. Semnalează cinci lucruri, toate voite: finalul pe negru, aproape nemișcat și care nu se leagă de început; întunericul de o clipă din reclamă, dinaintea luminii; două cadre din zborul camerei, luate drept clipire; propoziția de la 1,5 s, cu 0,3 semne pe secundă peste limită.

Duratele și locul cercului sunt în `film/montaj.json`. Înregistrările terminalului rămân în afara repo-ului (`film/luari/`).
