# 006 · Lasă burgerul

Clip de 24,8 s, 1080×1920, fără voce, cu muzică și sunete adevărate. **Respins de proprietar pe 29 decembrie 2026, nepostat:** o poză care stă, titluri mici în stânga, prea cuminte. L-a înlocuit [007](../007-o-gatim/SCENARIU.md).

**Ideea într-o frază:** un afiș care strigă e dezlipit bucată cu bucată, iar sub el era tot timpul o reclamă bună.

**Pentru cine:** oameni care au o afacere, o poză cu ce vând și un afiș plin de stele și semne de exclamare.

**Ce vinde:** o reclamă de felul ăsta. Și-o face singur, cu skillul nostru, sau o facem împreună.

**De ce ține:** omul își recunoaște propriul afiș și râde, apoi vede pe aceeași poză ce ar fi putut avea. Nu îi spunem că suntem buni; compară el. Formatul se poate repeta la orice: pizza, frizerie, haine.

## Scenariul

Melodia are 105 bătăi pe minut. Bătaia `n` cade la `n × 0,571` s, iar palmele, dezlipirile și tăieturile stau pe bătaie.

| Timp | Bătăi | Scrie | Ce se vede |
|---|---|---|---|
| 0,0–2,0 s | 0–3,5 | De ce pare ieftin un burger bun? | Afișul de cartier. Peste el sunt trântite, pe bătaie, „SUPER OFERTĂ!!!”, „DOAR AZI!!!”, „NOU!!!” |
| 2,0–3,9 s | 3,5–6,9 | Scoate semnele de exclamare. | Cele trei se dezlipesc și zboară |
| 3,9–5,7 s | 6,9–10,1 | Scoate cele cinci fonturi. | Pleacă titlul, sloganul și numărul. Chiar sunt cinci: Lobster, Bangers, Pacifico, Luckiest Guy, Comic Neue |
| 5,8–6,9 s | 10,1–12,1 | Scoate flăcările. | Flăcările, apoi tot afișul |
| 7,8–10,3 s | 14–18 | Lasă burgerul. | Intră basul și se aprinde lumina. Burgerul e exact unde era pe afiș, la aceeași mărime |
| 10,3–12,6 s | 18–22 | – | Trei bucăți de aproape: carnea, castraveții cu sosul, cașcavalul |
| 12,6–14,3 s | 22–25,6 | Se mănâncă cu două mâini. · Comenzi: 07XX XXX XXX | Reclama nouă. Telefonul e cel de pe afiș |
| 14,6–17,1 s | 25,6–30 | Aceeași poză. Altă reclamă. · De la care ai comanda? | Una lângă alta. După întrebare muzica tace, afișul scapă dintr-un colț și cade singur |
| 17,3–21,1 s | 30–37 | Vrei și tu una? · O faci tu, cu skillul nostru. · „Fă-mi o reclamă din poza asta” · Sau o facem împreună. | Se scrie mesajul, se trimite, burgerul se luminează |
| 21,1–24,8 s | 37–43,4 | Comentează **RUN** și îți trimit ce și cum. | R, U, N pe trei lovituri. Singurul galben din clip. Monograma și „S&T Advertising” |

## Descrierea postării

```
Aceeași poză, altă reclamă.

Comentează RUN și îți trimit ce și cum.
```

## Mesajul pentru cine comentează RUN

```
Salut! Uite ce și cum:

1. Scoate ce strigă: semnele de exclamare, fonturile în plus, flăcările.
2. Lasă poza mare, pe un fundal liniștit.
3. Scrie o singură propoziție, una pe care omul o vede în minte. „Se mănâncă cu două mâini” spune mai mult decât „delicios”.

O faci singur: pune poza într-un folder și scrie „Fă-mi o reclamă din poza asta”. Skillul e aici:
https://github.com/nocoderesult/No.code.Vvs/tree/claude/wizardly-brown-izwyzq/ai-studio/skill/reclama
Îți trebuie un calculator și Claude Code, cu abonament plătit.

O facem împreună: trimite-mi poza și spune-mi ce vinzi.
```

## Textul de pe ecran

- O singură familie de litere, **Geist**: 600 pentru titluri, 500 pentru rândul mic. Toate pleacă din aceeași margine din stânga, la 84 de pixeli.
- Propoziții normale, cu literă mare doar la început. Fără umbre, margini, străluciri sau semne de exclamare. Semnele de exclamare sunt doar pe afișul vechi.
- Textul stă pe loc gol, deasupra imaginii, niciodată peste burger.
- Galbenul înseamnă RUN. Aurul înseamnă S&T. Atât.
- Afișul vechi încalcă toate regulile dinadins; culorile și fonturile lui sunt doar în `film/afis.js`.

## Sunetul

Cât stă afișul, melodia se aude ca dintr-un radio mic, iar la fiecare bucată scoasă se deschide. Basul intră odată cu lumina. Dezlipirile sunt sintetizate; palmele, hârtia, sfârâitul și tastele sunt sunete adevărate.

## Ce e real și ce e montaj

- **Poza e una singură** și e fotografie adevărată. Pe afiș e tăiată, cu contur alb și culori împinse, cum se face de obicei; în reclama nouă e aproape neatinsă.
- **Fundalul e prelungit**, ca o poză 2:3 să umple un ecran 9:16: peretele în sus, masa în jos și în părți.
- **Mișcarea** vine din harta de adâncime a pozei. Aburul și fâșia de lumină sunt desenate.
- **Afișul vechi e inventat** de noi, nu e al unei firme. Telefonul e scris cu X-uri.
- **Mesajul** „Fă-mi o reclamă din poza asta” e chiar cel pe care îl primește skillul. Căsuța în care e scris e desenată, iar trecerea la burgerul luminat e montaj: skillul lucrează câteva minute.

## Cum se face

```bash
python3 film/pregatire.py POZA.jpg MODELE LUCRU          # decupajul, adâncimea, fundalul prelungit
python3 -I film/mixaj.py MELODIE.mp3 SUNETE SUNET.wav    # sunetul, la -14 LUFS
MOTOR=../../skill/reclama/motor node film/randeaza.mjs LUCRU LITERE SUNET.wav FILM.mp4 4
python3 film/texte.py verificare.json && python3 ../../verifica.py FILM.mp4 verificare.json - FOI
```

`LITERE` e un folder cu fonturile în woff2, cu numele din `film/film.html`. De unde vine fiecare fișier scrie în [SURSE.md](SURSE.md).
