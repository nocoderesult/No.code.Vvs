---
name: reclama
description: Face o reclamă verticală de 10 secunde din filmările unui magazin (dosarul filmari), cu voce, litere 3D și muzică. Folosește-l când utilizatorul cere o reclamă.
---
# Reclamă din filmări brute

Lucrează singur, fără întrebări, în ordinea asta:

1. `python3 unelte/vezi.py filmari`, apoi citește `cadre.jpg`: câte un rând de cadre din fiecare filmare, cu eticheta `filmare@secunda`.
2. Scrie `plan.txt` cu unealta Write, nu din Bash.
3. `python3 unelte/monteaza.py plan.txt` cu timeout 1200000. Durează câteva minute.
4. Citește `verificare.jpg`, fiecare cuvânt literă cu literă. Dacă ceva e greșit sau nu se înțelege, corectează planul și rulează din nou pasul 3.
5. Răspunde într-o singură propoziție scurtă, cum ai vorbi cu omul, fără fișiere, liste sau pași.

## plan.txt

Patru propoziții, câte una pe rând, apoi butonul și filmările. Pentru un curs de înot:

```
Vrei să înveți să ÎNOȚI?
Începe cu TREI LECȚII.
Grupa NOUĂ pornește mâine.
Hai să ne CUNOȘTI la bazin.
buton: Vin mâine > Te așteptăm
filmări: 1@2.0 4@0.8 2@5.1 3@3.4
```

Pentru o cofetărie:

```
Ți-e poftă de ceva DULCE?
Ia o felie de TORT CU MERE.
Rețeta NOUĂ iese sâmbătă.
Vino să o GUȘTI la noi.
buton: Vin sâmbătă > O păstrăm
filmări: 3@1.2 2@4.0 1@0.6 4@2.8
```

- Un singur CUVÂNT cu majuscule în fiecare propoziție: stă uriaș, în 3D, în spatele omului. Are 3–7 litere. În a doua propoziție stă la sfârșit și se învârte în jurul omului; acolo pot fi și două-trei cuvinte, cel mult 14 litere cu tot cu spații.
- Ce scrii înainte de el apare deasupra lui, iar ce scrii după el apare dedesubt, scris de mână, cel mult 14 litere.
- O propoziție are cel mult 30 de litere, a doua cel mult 27, cu diacritice. Vocea o spune exact cum o scrii.
- `buton`: ce scrie pe el (cel mult 14 litere) > ce scrie după apăsare (cel mult 16).

## Textul

Cele patru propoziții se leagă ca o discuție cu omul care ar cumpăra. Cine le vede fără sunet înțelege din prima.

1. Ceva ce își dorește și tot amână, pus ca întrebare la care răspunde „da”.
2. Primul pas, mic, care îl duce la ce vinzi. Nu „avem haine”, „vindem prăjituri”.
3. Ce e nou și când.
4. Ce are de făcut și unde.

- Vorbește normal: propoziții întregi, cu verb, așa cum le-ai spune cu voce tare. Fără expresii, glume sau jocuri de cuvinte.
- Spune lucrurilor cum le-a spus omul în mesaj: dacă a zis tort, scrii tort, nu desert, sortiment sau produs.
- CUVÂNTUL e singurul pe care îl prinde cineva care dă repede cu degetul, deci spune ceva și citit singur: lucrul despre care vorbești (DULCE, TORT CU MERE) sau ce are de făcut omul (GUȘTI). Nu o zi, un nume propriu, un cuvânt de legătură sau un verb rupt de „te” („să te RELAXEZI”): singur pe perete nu mai spune nimic, deci întoarce propoziția. Nici un cuvânt care lângă un om înseamnă altceva (MODELE se citește ca manechine).
- Nu repeta verbul din propoziția de dinainte și nu încheia două propoziții cu același cuvânt.
- Fără laude („cel mai”, „foarte comode”, „de calitate”) și fără prețuri, reduceri, adrese sau nume pe care omul nu le-a spus.
- Citește-le o dată cap la cap înainte să le scrii. Dacă una sună ciudat, spune-o mai simplu.

## Filmările

Câte una pentru fiecare propoziție, în ordine, toate patru diferite, de la o secundă în care omul face ceva. O scenă ține între 2 și 3 secunde, deci uită-te și la cadrele de după. Nu folosi secundele cu X roșu: acolo capul iese din cadru.

1. Se vede omul întreg: își duce mâinile la ochelari, se mișcă.
2. Omul se întoarce, ca literele să treacă pe după el.
3. Filmarea cu aparatul foto. Pornește cu o secundă înainte ca omul să-l ducă la ochi.
4. Fața de aproape, zâmbind.
