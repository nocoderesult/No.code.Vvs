# Reclama by S&T

Pui filmările într-un folder, îi scrii lui Claude un mesaj și primești o reclamă verticală, cu animații, text și sunet.

> Fă-mi o reclamă din filmările din folderul paine. Pâine cu maia, mâine de la 7.

## Instalarea, o singură dată

Ai nevoie de [Claude Code](https://claude.com/claude-code) și de [Node](https://nodejs.org) (18 sau mai nou). Lipește asta în Claude Code:

> Instalează skillul din https://github.com/nocoderesult/No.code.Vvs/tree/claude/wizardly-brown-izwyzq/ai-studio/skill/reclama în ~/.claude/skills/reclama. Descarcă doar folderul acela, nu tot repo-ul, că e mare. Apoi rulează npm install acolo și verifică totul cu node reclama.mjs stare.

Dacă nu ai Google Chrome, Claude mai descarcă și un browser fără fereastră: cu el se desenează cadrele.

## Cum îl folosești

1. Pune într-un folder 3–6 filmări, făcute și cu telefonul, în picioare sau culcat. Merg și poze.
2. Deschide Claude Code în folderul acela și spune-i ce vinzi și când.
3. Dacă vrei muzica ta, pune și fișierul audio: tăieturile cad pe bătaia ei. Altfel pune el una.
4. Reclama apare în folderul `reclama`, ca `reclama.mp4`.

Randarea se face pe calculatorul tău și ține câteva minute. Filmările nu se încarcă de skill nicăieri; Claude vede doar planșele cu cadre.

## Ce să știi

- Culorile și fonturile sunt mereu aceleași. Asta face reclamele să semene între ele.
- Sus apare o monogramă mică S&T. O scoți cu „scoate semnătura S&T”.
- La sfârșit poate apărea numele firmei tale: „pune la final Brutăria Ana”.
- L-am testat pe Linux. Pe Mac și pe Windows ar trebui să meargă la fel; dacă nu merge, scrie-ne.

Îl poți folosi gratuit pentru reclamele tale și ale clienților tăi. Monograma S&T e marca noastră.

Fonturi: Bodoni Moda, Manrope și JetBrains Mono, sub licența SIL Open Font License 1.1 (`motor/fonturi/OFL.txt`). Grafica 3D: three.js (MIT). Muzica și efectele de sunet sunt făcute de skill, din calcule.
