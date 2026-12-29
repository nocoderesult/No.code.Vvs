# Reclama by S&T

Îi dai lui Claude o poză sau un folder cu filmări, îi scrii un mesaj și primești o reclamă verticală, cu text, mișcare și sunet.

> Fă-mi o reclamă din poza asta. Comenzi la 07XX XXX XXX.

> Fă-mi o reclamă din filmările din folderul paine. Pâine cu maia, mâine de la 7.

## Instalarea, o singură dată

Ai nevoie de [Claude Code](https://claude.com/claude-code) și de [Node](https://nodejs.org) (18 sau mai nou). Lipește asta în Claude Code:

> Instalează skillul din https://github.com/nocoderesult/No.code.Vvs/tree/claude/wizardly-brown-izwyzq/ai-studio/skill/reclama în ~/.claude/skills/reclama. Descarcă doar folderul acela, nu tot repo-ul, că e mare. Apoi rulează npm install acolo și verifică totul cu node reclama.mjs stare.

Dacă nu ai Google Chrome, Claude mai descarcă și un browser fără fereastră: cu el se desenează cadrele.

## Cum îl folosești

1. Pune într-un folder o poză bună cu ce vinzi sau 3–6 filmări, făcute și cu telefonul, în picioare sau culcat.
2. Deschide Claude Code în folderul acela și spune-i ce vinzi și unde te găsește lumea.
3. Dacă vrei muzica ta, pune și fișierul audio: tăieturile cad pe bătaia ei. Altfel pune el una.
4. Reclama apare în folderul `reclama`, ca `reclama.mp4`.

Randarea se face pe calculatorul tău și ține câteva minute. Skillul nu încarcă nicăieri pozele și filmările; Claude vede doar planșele cu cadre.

## Dintr-o singură poză

Produsul e decupat și luminat, restul se stinge, iar textul e o singură propoziție. Iese cel mai bine când:

- produsul se vede întreg și e clar, iar poza are cel puțin 1500 de pixeli (orice telefon din ultimii ani);
- e lumină dintr-o parte, de la o fereastră, nu blițul;
- în jur nu mai e altceva lipit de el.

La prima poză se descarcă o singură dată două modele gratuite, 165 MB. Fără ele skillul merge mai departe, dar luminează doar zona produsului.

## Ce să știi

- Culorile și fonturile sunt mereu aceleași. Asta face reclamele să semene între ele.
- Sus apare o monogramă mică S&T. O scoți cu „scoate semnătura S&T”.
- La sfârșit poate apărea numele firmei tale: „pune la final Brutăria Ana”.
- L-am testat pe Linux. Pe Mac și pe Windows ar trebui să meargă la fel; dacă nu merge, scrie-ne.

Îl poți folosi gratuit pentru reclamele tale și ale clienților tăi. Monograma S&T e marca noastră.

Fonturi: Geist, Bodoni Moda, Manrope și JetBrains Mono, sub licența SIL Open Font License 1.1 (`motor/fonturi/OFL.txt`). Grafica 3D: three.js (MIT). Decuparea: [BiRefNet lite](https://huggingface.co/onnx-community/BiRefNet_lite-ONNX) (MIT) și [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small) (Apache 2.0), rulate cu onnxruntime (MIT). Muzica și efectele de sunet sunt făcute de skill, din calcule.
