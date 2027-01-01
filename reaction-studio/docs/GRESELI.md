# Greșelile noastre, ca să nu le mai facem

Aici e scris tot ce a mers prost de când îl facem pe Blup: ce s-a văzut, de ce, regula care oprește greșeala și cine o verifică.

**Cum se folosește**

- Înainte de un film nou se citesc secțiunile 1–6, înainte de o postare secțiunile 7–10. Lista scurtă de mai jos se bifează la fiecare film.
- O greșeală nouă intră aici în aceeași zi, la sfârșitul secțiunii ei, cu numărul următor. Numerele nu se schimbă: codul trimite la ele.
- Dacă o greșeală apare a doua oară, nu mai ajunge să fie scrisă: primește o verificare automată.
- La „Verificare”, **automat** înseamnă că un program o prinde singur. „Cu ochiul” înseamnă că trebuie privit, iar locul e scris.

## Lista scurtă, la fiecare film

Înainte de randarea mare (32 de minute pe 18 mașini):

- [ ] Previzualizarea întreagă, din 2 în 2 cadre, privită în foaie, fiecare cadru (1.6, 1.7, 2.15, 2.28).
- [ ] Harta fețelor (`blender/fete.py FILM 2`) făcută pe mișcarea de acum, înainte de randarea mare: spune singură ce față e acoperită și ce braț stă ca un ciot (2.67, 2.104).
- [ ] Clipele rapide (aterizări, bile în gură, strănut) privite cadru cu cadru (2.10, 2.30).
- [ ] Primul cadru și încă trei, la calitatea finală, mărite: pete pe obraz sau pe corp, cifre, îmbinări (2.12–2.16, 2.113).
- [ ] În prima secundă se întâmplă ceva mare și ușor de înțeles, apoi la fiecare 1–2 secunde se schimbă ceva; nicio bucată moartă (1.9, 1.26).
- [ ] Vocea ascultată cu Whisper mare în mixul întreg, nu singură (4.1).
- [ ] Fiecare vorbă de pe ecran văzută la primul, la mijlocul și la ultimul ei cadru: nu acoperă nicio față (6.1).

Înainte de postare:

- [ ] `kids_film_check NUME OUT ro,en --proba PREVIZUALIZARE --asculta`, fără nicio problemă (3.1, 5.1, 8.5).
- [ ] Foile privite pe ambele limbi; ultimul cadru se leagă de primul (1.10).
- [ ] `kids_check` scrie „TOTUL E ÎN REGULĂ”.
- [ ] Proprietarul a văzut clipul (13.7).

## 1. Ideea și povestea

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 1.1 | „Primele cuvinte” era o înșiruire rapidă, fără sens: copilul nu avea ce să facă. | Clipul are o acțiune clară pentru copil (ghicește, numără, caută, apără) și pauze în care poate răspunde. | cu ochiul, pe scenariu |
| 1.2 | Fundaluri prea simple: un personaj pe o scenă goală. | Un loc adevărat: prim-plan, mijloc, fundal, lumină, lucruri mici care se mișcă. | cu ochiul, lângă trei clipuri din topul animației |
| 1.3 | Am învățat de la prezentatori umani și de la conturi mici „drăguțe”. | Pentru animație, modele sunt doar canalele de animație pentru copii din topul mondial. Pentru cârlige, texte și profil, creatorii aleși de proprietar. | înainte de studiu |
| 1.4 | Personaje care semănau cu unele cunoscute (tren și mașini cu față, personaje galbene cu ochelari). | Copiem mecanica, niciodată personajul. Vehicule fără fețe și fără text. | cu ochiul, la primul desen |
| 1.5 | Imagini realiste făcute cu AI: „arată a ai slop”. Instagram nu le mai recomandă dacă nu sunt etichetate. | Totul e desenat în cod sau modelat în Blender. | la alegerea metodei |
| 1.6 | Forme care pot fi înțelese greșit: Blup întins ca o coloană, un braț drept cu o minge la capăt, o gaură rotundă în ceva roz, o pată maro. | Blup rămâne rotund în fiecare cadru; brațul lung are degete răsfirate; nimic subțire nu iese din gură; trecerile se fac printr-o stea aurie. | cu ochiul, toate cadrele previzualizării |
| 1.7 | Un puf alb peste gura lui Blup arăta ca un colț de dinte. **A doua oară, pe 29 dec.**: în „Zidul cu forme 2”, bucățelele de burete treceau peste ochii amândurora. | Nimic alb nu trece peste o față: pufurile, penele, firimiturile și licuricii ocolesc fețele. În scenă, drumul fiecărei bucăți se alege liber (`zid2._in_fata`). | automat: `blender/fete.py` scrie ce lucru mic trece prin fața unei fețe, iar `kids_check` îl arată |
| 1.8 | Clipuri prea lungi pentru ce arată (45–60 s). | 15–20 de secunde la filme; la jocurile zilnice, limita din `kids_check`. | automat: `kids_check` |
| 1.9 | Secunde fără mișcare: 10–13 în „Numără oițele”, primele două la „Găsește umbra”, cinci la rând în clipul de probă făcut cu AI. | Camera, poza sau sunetul se schimbă la fiecare 1–2 secunde, și în prima secundă. | automat: „cea mai liniștită secundă” în `kids_film_check`, cel puțin 6% din imagine în mișcare |
| 1.10 | Finalul nu se lega de început (confetti în aer, animal în săritură). | Ultimul cadru seamănă cu primul: clipul se reia fără să se vadă. | automat: „final → început” în `kids_film_check` |
| 1.11 | Titlul promitea ceva ce nu era în clip („ATENȚIE LA ULTIMA”). | Fiecare titlu e adevărat în clip. | cu ochiul, la scrierea titlurilor |
| 1.12 | La „Îl găsești pe Blup?” timpul de căutat era prea scurt pentru un copil mic. | Căutarea ține cel puțin două secunde, cu același ritm la fiecare rundă. | cu ochiul, la viteză normală |
| 1.13 | Mereu același prieten primul (girafa), aceleași categorii la rând. | Alegerea la întâmplare ține cont de ce s-a postat și se probează pe 200 de semințe când se schimbă regula. | automat: fără prieten repetat în episod (`kids_check`); proba, cu mâna |
| 1.14 | Întrebarea ținea 1,27 secunde, iar răspunsul venea imediat: copilul nu avea când să ghicească. | Întrebarea ține cel mult o secundă, apoi rămâne cel puțin o jumătate de secundă până la răspuns. Cât se gândește copilul, întrebarea stă scrisă. | înainte de randare, pe lungimile vocii din ambele limbi |
| 1.15 | Poanta de la sfârșit (cel mic rămâne cu desenul pe față) se vedea o treime de secundă, apoi o acoperea trecerea spre început. | Ce e amuzant se vede întreg, cu fața spre cameră, cel puțin o secundă înainte de orice trecere. Dacă nu încape, filmul se lungește cu o jumătate de măsură. | cu ochiul, în previzualizarea mică: se numără cadrele în care se vede poanta |
| 1.16 | La „Când se oprește muzica”, pătratul pe care încremenea Blup era ascuns sub el, iar în față se vedea altul, mov: copilul ar fi spus „mov”, nu „albastru”. | Ce trebuie să citească copilul se vede în fața personajului, iar restul se stinge cât ține întrebarea. | cu ochiul, pe cadrul în care se pune întrebarea: ce culoare spui prima dată? |
| 1.17 | În „Cine a mâncat căpșuna?”, cât ronțăia cel mic după capac, o secundă întreagă se clătina doar capacul: nu se vedea nici hoțul, nici fapta. Firimiturile puse întâi ca indiciu se pierdeau printre fructe și cădeau pe fața lui Blup. | Fapta se vede: cel mic scoate capul de după capac, cu obrajii plini. Copilul știe ceva ce personajul nu știe, de aceea are ce răspunde. | cu ochiul, pe previzualizare |
| 1.18 | La „Nu lăsa turnul să cadă!”, între „Suflă!” și vânt rămâneau cinci cadre: copilul nu apuca să sufle, filmul o făcea singur. | După ce i se cere copilului să facă ceva (suflă, arată, spune), urmează cel puțin o jumătate de secundă în care doar așteptăm, cu cuvântul scris; abia apoi se întâmplă urmarea. | înainte de randare, pe lungimile vocii din ambele limbi |
| 1.19 | Filmul 19: fulgul se așeza în vârful turnului și toți deschideau ochii aproape imediat. Copilul n-apuca să știe ceva ce personajele nu știu, deci gluma nu exista. | Între clipa în care copilul vede buclucul și clipa în care îl află personajele stă cel puțin o jumătate de secundă de liniște. Apoi află pe rând, la cel puțin 4 cadre unul de altul. | cu ochiul, la numărat de cadre |
| 1.20 | Filmul 20: două îmbrățișări lungi (3 secunde fiecare) în care se schimba numai fața, iar norul stătea nemișcat jumătate de secundă. | Cât se așteaptă, corpurile se leagănă pe ritmul muzicii, iar orice acoperă ecranul crește sau se mișcă mereu. | cu ochiul, foaia cu toate cadrele |
| 1.21 | Filmul 21: umbra elefantului, văzută din față, semăna cu trei movile. Copilul n-avea ce ghici. | O umbră de ghicit se probează singură, fără restul cadrului. Animalul se vede din partea din care îl știu copiii din cărți (elefantul, din profil, cu trompa sus), iar urechile stau desprinse de corp. | cu ochiul, umbra mărită |
| 1.22 | Filmul 21: cât se gândea copilul la prima umbră, două secunde, pisica din geam stătea ca o poză. | Umbra sau obiectul de ghicit se mișcă pe ritm cât ține gândirea (o ureche, coada, un legănat), iar mișcarea arată încă un indiciu. | cu ochiul: cadrele din pauza de gândire, unul lângă altul |
| 1.23 | Filmul 23: în prima variantă a scenariului, Blup intra într-un cufăr cu capac. Un copil care îl imită se poate sufoca. | Nicio glumă pe care un copil o poate repeta cu pericol: fără cufere, saci și cutii care se închid, fără boabe înghițite întregi, fără lins ceva înghețat. Ce dispare, dispare după o perdea. | pe scenariu, înainte de primul desen |
| 1.24 | În cinci filme cu ceas, întrebarea se termina cu 0–1 secunde înainte de răspuns: numărătoarea mergea peste voce, iar copilul n-avea când să răspundă. La filmul 25 era la fel în prima variantă: „Ce lipsește?” se termina la cadrul 251, iar răspunsul venea la 254. | De la ultimul cuvânt al întrebării până la răspuns e cel puțin o secundă; cel mai bine, o măsură întreagă, cât merge ceasul. Dacă nu încape, se lungește filmul, nu se taie gândirea. | automat: `kids_film_check.gandire`, și la `--texte`, înainte de randare |
| 1.25 | Episodul automat „Cine se ascunde?” ținea 46 de secunde: primul glas venea la 2,3 s, primul răspuns la 5,1 s, iar scrisul era mic. Regulile învățate la filme nu ajunseseră și la el. | Ce învățăm la filme intră în aceeași zi și în episodul automat: glasul și titlul din primul cadru, primul răspuns la secunda 2, sub 30 de secunde, o poantă la sfârșit, ultimul cadru legat de primul. | automat: `kids_check` („cine face”) |
| 1.26 | Episodul automat: până la primul răspuns, două secunde, Blup stătea pe loc și se uita la tufiș. Cea mai mare schimbare din prima secundă era sub jumătate din cea a filmelor noastre (2 față de 5). A doua oară, după 1.9. | În prima secundă se întâmplă ceva mare și ușor de înțeles: la glas, Blup tresare și sare cu mâinile sus, iar pe fiecare bătaie a ceasului animalul scoate capul din altă parte a tufișului. | **automat**: `kids_check --render` („prima secundă”) |

## 2. Scena în Blender

### Forme

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 2.1 | Un braț de lungime zero oprea randarea („No surface found”). | Brațul pornește de la o lungime mică; dacă nu se vede, nu se construiește. | previzualizare |
| 2.2 | Bolul făcut prin turtirea corpului arăta ca un disc cu urechi. | O formă nouă are silueta ei (`blup.silueta`), nu o deformare extremă. | cu ochiul |
| 2.3 | Brațul lung era tăiat de marginea volumului de calcul. | Volumul crește odată cu brațul. | cu ochiul, la brațul întins |
| 2.4 | Îmbrățișarea unei cutii întindea și brațele pe ea. | Se turtește numai trunchiul. | cu ochiul |
| 2.5 | La turtire sau la aplecare, ochii ieșeau prin pleoape: un punct negru sau alb pe ochiul închis. A venit înapoi la opt filme, pentru că se repara în fiecare scenă. | Pleoapa merge mereu exact după ochi, direct în `blup.pose`; în scenă nu se mai pune nimic. | în cod, la toate personajele |
| 2.6 | Ochii se umflau uriaș când Blup era strâns în cutie. | Deformarea ochiului are limite (`post`). | cu ochiul |
| 2.7 | Vârfurile sprâncenelor ieșeau prin lâna oițelor. | La un personaj cu blană, `Pose.spr` = 0. | cu ochiul, mărit |
| 2.8 | Pupile invizibile sau ochi care se uită în părți diferite. | Pupila stă pe suprafața ochiului, îndreptată spre cameră. | cu ochiul |
| 2.9 | Supărarea arăta a zâmbet: gura deschisă cu colțurile în jos se citește invers. | Fiecare emoție se vede întâi într-un cadru mare, cu tot cu sprâncene. | cu ochiul |
| 2.10 | Bila dispărea la nas, nu în gură: ajungea cu un cadru prea târziu. | Traiectoria ajunge la gură cu un cadru înainte de mușcătură. | cadru cu cadru |
| 2.11 | Crengi prin capac, gât lipit peste burtă, picioare ca niște bețe puse pe deasupra. | Ce e în spate se construiește în spate; părțile intră una în alta, nu se suprapun. | cu ochiul |
| 2.12 | Un pătrat negru la crucea ferestrei: două suprafețe în același plan. | Suprafețele au cel puțin un centimetru între ele. | cu ochiul, la calitatea finală |
| 2.13 | Cerul se vedea prin crăpături, lăzile păreau goale. | Căptușeală în spatele scândurilor, paie sau frunze între fructe. | cu ochiul |
| 2.14 | Vârfuri ascuțite la cifre, puncte negre la capetele tuburilor. | Capete închise și rotunjite; cifrele privite mărit. | cu ochiul, la calitatea finală |
| 2.15 | Flori și bile așezate în afara cadrului îngust de telefon. | Decorul se așază în pana camerei verticale. | cu ochiul, fiecare plan |

### Lumină și culoare

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 2.16 | Pete gri-albastre sau ferestre pătrate pe obrazul lui Blup: se reflectau cerul și lămpile. | Lămpi rotunde, ascunse din reflexii, legate doar de personaj; lac slab; o lumină caldă din dreapta. | cu ochiul, obrazul mărit |
| 2.17 | Culorile ies altfel decât cifrele: galben → portocaliu, roșu → roz, portocaliu → somon. | Culoarea se judecă pe randare. Galbenul bun: (1.0, .66, .012); portocaliul: (1.0, .215, 0). | cu ochiul |
| 2.18 | Lampa bradului ardea tot ce era lângă ea. | Când ceva iese alb, se randează cu fiecare lampă stinsă pe rând, apoi lampa vinovată nu mai atinge obiectul. | cu ochiul |
| 2.19 | Norul întuneca bilele de sub el. | Obiectele de deasupra scenei nu fac umbră dacă nu e nevoie. | cu ochiul |
| 2.20 | Roșu pe roșu: bile în fața unui acoperiș roșu, scris roșu pe perdele roșii. | Fundalul din spatele lucrului important e din altă familie de culori. | cu ochiul |
| 2.21 | Lumina ușii nu se vedea: o acoperea ușa. | Sursa de lumină se vede în cadru sau se vede ce luminează. | cu ochiul |
| 2.22 | Luminile se mutau odată cu camera (three.js). | Ținta luminii e pusă în scenă. | două cadre din planuri diferite |

### Mișcare și cameră

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 2.23 | „x must be strictly increasing”: două chei pe același cadru, mai ales la runda a doua. | Cheile din `tr()` cresc strict; la runde se verifică și întâlnirea cu runda următoare. | automat: previzualizarea se oprește |
| 2.24 | Un cadru ieșit ca o dâră: cheia de la f−0,25 cădea în bucata dinainte. | La începutul unei bucăți separate, cheia se limitează la primul ei cadru. | cu ochiul, primul cadru al fiecărei bucăți |
| 2.25 | Mișcarea ștergea fața. | Obturator .18 la fețe, .34 la căderi grele. | cu ochiul |
| 2.26 | Camera se depărta exact cât creștea Blup, deci nu se vedea că crește. | Când crește personajul, camera stă pe loc. | previzualizare |
| 2.27 | Blup ieșea din cadru când mergea sau sărea. | Camera îl urmează; se privesc capetele fiecărei sărituri. | cu ochiul, toate cadrele |
| 2.28 | Oițele treceau una prin alta și peste fața lui Blup. | Drumurile se calculează fără atingere, cu fața fiecăruia liberă. | cu ochiul, toate cadrele |
| 2.29 | Oița se rotea cu spatele gol exact în fața lunii. | În mijlocul zborului se vede fața. | cu ochiul |
| 2.30 | Lucrurile cădeau ca niște baloane. | O cădere grea are contact, turtire, val în ce e dedesubt și părți care întârzie (urechi, moț). | cadru cu cadru |
| 2.31 | Bilele ieșeau din cadru, avalanșa împroșca în lateral. | Viteza are limită, marginile au pereți nevăzuți. | previzualizare |
| 2.32 | Personaj privit prea departe sau acoperit de obiecte la aterizare. | Fața lui Blup e liberă și mare în fiecare plan. | cu ochiul |
| 2.33 | Fețe tăiate de marginea ecranului în patru locuri la „Nu vreau la baie!” (a doua oară, după 2.27). | O față mare încape întreagă în cadru sau trece prin margine cel mult 6 cadre. Când camera trece de la un prieten la altul, cel care iese pe margine nu e cel care vorbește, iar locul se scrie în `TAIATA_VOIT`. | automat: `kids_check`, din lista fețelor |
| 2.34 | Marginea căzii acoperea gura celui mic tocmai când vorbea. | La fiecare replică, gura e liberă. | cu ochiul, cadrele cu voce |
| 2.35 | Palma cu spumă a lui Blup era ascunsă după cel mic și spuma părea pusă pe capul lui. | Gestul care duce povestea se face în față, cu brațul lung și degetele răsfirate. | previzualizare |
| 2.36 | Blup trecea prin uriaș când sărea din cadă, iar rățușca prin sticlele de pe raft. | Drumul ocolește: întâi spre cameră, apoi pe deasupra. | cu ochiul, fiecare cadru al săriturii |
| 2.37 | O dâră la aterizare: după tumbă, unghiul trecea de la −360° la 0 în timpul expunerii. | După o rotire completă, unghiul rămâne la −360°. | cadru cu cadru |
| 2.38 | Ochii rămâneau pe jumătate închiși două cadre, între clipit și râs, și privirea părea rea. | Râsul începe cât ochii sunt încă închiși. | cadru cu cadru |

### Apă, spumă și baloane

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 2.39 | Cada albă ascundea apa, deci nu se vedea că cel mic o bea pe toată. | Lucrul de care depinde povestea se vede: cada e de sticlă, cu apă albastră. Ce fusese ascuns după peretele vechi se face din nou vizibil. | previzualizare |
| 2.40 | Stropii arătau ca niște cioburi, iar coroana de apă ieșea prin peretele căzii. | Stropii sunt rotunzi, apa se oprește la perete și nu zboară peste fețe. | cu ochiul |
| 2.41 | Balonul se spărgea fără să se vadă, apoi părea o ploaie de mărgele pe față. | Balonul spart = dungi scurte în jurul locului, cinci cadre. | cadru cu cadru |
| 2.42 | Valul care schimbă scena semăna cu o pânză, cu o creastă de hârtie ruptă, gri. | Ondulații lungi, spumă care luminează puțin, bule care urcă, un obiect care plutește pe val. | cu ochiul |
| 2.43 | Inima lui Blup avea vârful rupt și o crestătură urâtă sus. | Formele cu colțuri pornesc dintr-un miez ascuțit, pe care se lățește jeleul. Gaura din zid folosește același contur (`B.contur`), ca Blup să încapă exact. | previzualizare |
| 2.44 | Mirarea arăta a supărare. | `tilt` pozitiv ridică sprâncenele a mirare sau îngrijorare, negativ le coboară a supărare. | cu ochiul |
| 2.45 | Când Blup întorcea capul mult, ochiul din spate ieșea din conturul lui. | Capul se întoarce cel mult .70 radiani; restul îl face privirea. | previzualizare |
| 2.46 | Fața lipită de geam arăta un rând de dinți în trapez. | La fața turtită, gura e rotundă și un ochi stă pe jumătate închis: așa e și caraghioasă. | cu ochiul |
| 2.47 | Covorul-puzzle avea găuri negre la îmbinări. | Sub plăci stă o podea de culoarea umbrei lor. | cu ochiul, mărit |
| 2.48 | Cel mic intra în cadru peste Blup. | Când intră cineva, cel din cadru se dă la o parte înainte. | previzualizare |
| 2.49 | La fiecare placă a covorului-puzzle rămânea o pană neagră în colț (doi dinți prea aproape de colț: conturul rotunjit se tăia singur). | O placă rotunjită își ține colțurile la mai mult de două rotunjiri unul de altul. | automat (`arena.placa` se oprește) |
| 2.50 | Degetul pus la buze („Șșșt!”) ieșea tăiat în două: gura se sapă prin tot ce e în fața ei, deci și prin mână. | Un braț care trece prin fața gurii (degetul la buze, mâna la nas) primește `brat_fata = True`: se adaugă după ce s-a săpat gura. | cu ochiul, mărit, la primul cadru în care mâna ajunge la gură |
| 2.51 | Vopseaua de pe față apărea și pe mâna care trecea prin fața ei. | O pictură întinsă pe corp ține seama și de adâncime (`pictura.adancime`): colorează doar pielea feței. | cu ochiul, la cadrele în care o mână trece prin fața picturii |
| 2.52 | O mână galbenă pe o față galbenă nu se vedea: în miniatură, degetul de la „Șșșt!” părea un rât. | Gestul important are altă culoare sau alt fundal decât ce e în spatele lui. Se judecă la mărimea unui timbru, nu mărit. | cu ochiul, în foaia cu cadre de 166 de puncte |
| 2.53 | Pensula albă, sprijinită deasupra gurii deschise, părea o țigară; degetul mare care strânge nasul intra în gură. | Un obiect lung sau un deget lângă gură: gura e închisă ori mai jos, iar obiectul are culoarea lui adevărată (lemn), nu alb. | cu ochiul, mărit, la toate cadrele în care ceva ajunge la mai puțin de un deget de gură |
| 2.54 | Pana celui mic avea jumătate din fire lipsă: forma fusese dată ca patrulatere, iar `set_mesh` citește triunghiuri. | Orice formă ajunge la `set_mesh` tăiată în triunghiuri. | automat: `set_mesh` se oprește cu mesaj |
| 2.55 | Când capul e întors, peretele gurii rămânea galben, cu margini zimțate, ca o gaură ruptă. | Interiorul gurii se colorează după adâncime, nu după conturul văzut din față. | în cod, la toate personajele (`blup.build_body`) |
| 2.56 | Cel mic se oglindea în ochiul lucios al lui Blup, iar pupila părea verde-măsliniu. | Un personaj galben care stă lipit de o față nu se oglindește (`visible_glossy = False`). | cu ochiul, ochii la mărimea adevărată |
| 2.57 | Confetti-ul de lângă cameră ieșea aproape negru: lampa principală luminează doar personajele. | Ce zboară în fața camerei primește puțină lumină proprie, în culoarea lui. | cu ochiul, la primul cadru cu hârtiuțe aproape |
| 2.58 | Pana văzută din muchie părea o așchie albastră, iar întoarsă, o frunză. | Recuzita se recunoaște după ce are numai ea (cotor, fire, despicături) și stă cu fața spre cameră. Întâi se randează singură, pe fundalul personajului. | cu ochiul, obiectul singur |
| 2.59 | La „Zece!” cel mic făcea o piruetă și vorbea cu spatele. | Cât se aude o vorbă, gura celui care vorbește se vede. | cu ochiul, cadrele cu voce (la fel ca 2.34) |
| 2.60 | O hârtiuță albă și dungile crem de la „poc” treceau peste fețe (a doua oară, după 1.7). | Tot ce zboară se alege înainte de randare: nimic peste guri, nimic alb peste fețe. | automat în scenă: `clipit.peste_fata` și `clipit.dunga_peste_fata`, de refolosit la orice confetti, fulg, puf sau dungă |
| 2.61 | Pete palide pe obrazul lui Blup: jeleul lucios oglindea podiumul luminat inegal și capacul crem al pompei. | Ce stă lipit de Blup nu lasă pete în pielea lui: în oglindiri, podiumul are o singură culoare (`spectacol.mat_in_oglinda`), iar recuzita crem nu apare deloc. | cu ochiul, obrajii măriți, la calitatea finală |
| 2.62 | Oițele din public își schimbau culoarea feței când se bucurau. Blender adaugă „.001” la al doilea material cu același nume, iar codul căuta numele exact. | Un material se caută după o bucată din nume (`"jeleu" in nume`), niciodată după sfârșitul lui. | cu ochiul, aceeași oaie în ambele poze |
| 2.63 | La „Stop!”, mâinile lui Blup ieșeau din ecran, iar cel mic zbura în afara lui la trecerea spre început. | În cadrele în care personajul stă, camera e centrată pe el, cu mâinile întregi în ecran. Drumul unei sărituri se verifică la jumătatea ei. | mâinile și drumurile, cu ochiul; fețele, automat (2.33) |
| 2.64 | Brațul dus pe la spate, spre buton, arăta ca un baston. | Un braț lung are mâna la vedere, cu degete, și un arc strâns, lipit de corp. | cu ochiul, un cadru mărit |
| 2.65 | Pe Blup cel galben, partea din umbră avea o pată verzuie, ca o vânătaie: umbra e luminată de cerul albastru, iar iarba se oglindea în obraz. | Un personaj deschis la culoare primește o lumină caldă, slabă, din partea umbrită, iar podeaua și iarba nu apar în oglindirile lui. | cu ochiul, la calitatea finală, obrazul din umbră al fiecărei culori |
| 2.66 | După ce am scos podeaua din oglindiri, marginea de jos a personajelor a ieșit albă, ca un contur: jeleul oglindea cerul de sub orizont. | O reparație la lumină se privește în toată proba mică, nu doar pe bucata reparată. Sub orizont, cerul oglindit se închide treptat (`cer_jos`, în `dans.py`). | cu ochiul, marginea personajului, pe foaia întreagă |
| 2.67 | Cât Blup se prefăcea nevinovat, brațul lui trecea prin fața celui mic și arăta ca un nas roz. Pe foaia mică nu se observa. | Brațul sau trupul unui personaj nu trece peste ochii ori gura altuia. Când stau lipiți, mâna dinspre celălalt e la spate. | automat: `fete.py` notează cadrele, `kids_check` le refuză |
| 2.68 | La râs, gurile larg deschise acopereau jumătate din fructele care se vedeau în burți, adică tocmai poanta. | Cât se vede ceva în burtă, gura se deschide cel mult pe jumătate. | cu ochiul, un cadru mărit |
| 2.69 | Semnul de întrebare auriu nu se vedea pe cel mic, care e galben, iar floarea-soarelui din spatele lui se lipea de el. | Nimic de culoarea personajului nu stă peste el sau chiar în spatele lui. | cu ochiul, pe foaie |
| 2.70 | Portocala din burta celui mic era un disc portocaliu, de nerecunoscut. | Ce se vede printr-un geam se întoarce cu semnul lui spre cameră: frunza portocalei, coaja pepenelui, semințele căpșunei. | cu ochiul, un cadru mărit |
| 2.71 | Fereastra din burtă avea o margine violet: stratul lucios oglindea cerul întunecat dinadins (2.66). | Un geam din jeleu e doar străveziu, iar luciul se desenează. | cu ochiul, un cadru mărit |
| 2.72 | Blup trăgea cu ochiul din spatele mâinilor, dar se deschidea ochiul acoperit, nu cel liber. | `lidL` e ochiul din stânga privitorului; ochiul deschis și mâna lăsată sunt pe aceeași parte. | cu ochiul, un cadru mărit |
| 2.73 | Când doi eroi stau lipiți, mâna unuia intra prin corpul celuilalt: ieșea o secundă prin fața lui (ca o limbă roz) și se vedea prin burta străvezie (filmul „Cine a mâncat căpșuna?”, cadrele 316 și 410–420). | Cât stau lipiți, brațul dinspre celălalt se trage înăuntru (`Pose.brate = (stâng, drept)`) sau stă la spate (`fL`/`fR` negativ). Prin partea străvezie a unuia, corpul celuilalt nu se arată (nodul „TREC” din `cine.fereastra`). O excepție de la „față acoperită” se scrie numai după ce s-a văzut fiecare cadru din ea, mărit. | previzualizarea, mărită la locurile unde se ating |
| 2.74 | Filmul 19: opt secunde pe aceeași încadrare în a doua jumătate. Se mișcau personajele, dar imaginea părea oprită. | Cel mult 4 secunde pe aceeași încadrare: camera coboară, se apropie sau urcă pe acțiune. La o mișcare repede de cameră se pune și neclaritatea de mișcare a camerei, altfel sare. | cu ochiul, foaia cu toate cadrele |
| 2.75 | Filmul 19: prietenii care așteptau la rând stăteau unul în spatele altuia și sub mâinile lui Blup: galbenul nu se vedea deloc până sărea. | Cine urmează să fie numit se vede dinainte: cei care așteaptă stau răsfirați, iar mâinile personajului mare sunt sus. | automat: 2.67 (fețele acoperite); ce e voit se scrie în `ACOPERITA_VOIT` |
| 2.76 | Filmul 20: la îmbrățișare, turtirea se făcea pe toată înălțimea. Mâna ridicată a lui Blup a ajuns o linie subțire, iar el arăta ca o cutie. | Corpul se turtește numai pe înălțimea vecinului, brațele rămân afară din calcul, iar cel mare cedează mai puțin (`strans.lipit`). | cadre mărite la fiecare atingere |
| 2.77 | Filmul 20: prietenii săreau prin fața lui Blup ca să ajungă unul la altul și îi acopereau fața. | Cine pornește spre cineva e așezat de la început pe partea aceea; săriturile sunt joase și trec pe lângă fețe. | automat: 2.67 (fețele acoperite) |
| 2.78 | Norul colorat, făcut din multe bile mici, a ieșit o singură bilă netedă, ca un balon. Când se micșora pe loc, trecea alb peste fețe. | `lume.cloud` topește bilele una în alta; norul pufos are plasa lui (`strans.vata`) și se desface în lături. | foaia cu toate cadrele norului |
| 2.79 | Filmul 20: doi prieteni îmbrățișați aveau un gol de lumină între ei, iar ochiul din interior ieșea din obraz. Peretele dintre ei era măsurat de la tălpi, nu din mijlocul corpului, deci la cei aplecați jeleul se turtea prea devreme. | Distanța până la perete se măsoară din același punct din care s-a calculat (mijlocul corpului): `strans.atingeri` adaugă `.85 * N_[2]`. Un pic de suprapunere (0,06) închide linia de lumină. | trei cadre mărite la fiecare îmbrățișare, cu personajele aplecate |
| 2.80 | Filmul 20: la obraz lângă obraz, cei doi erau întorși 20° unul spre altul și ochiul din interior cădea exact pe muchie, tăiat în două. | Cine stă lipit de altul se întoarce spre cameră, cel mult 8–10°. Privirea se duce spre celălalt din iris, nu din tot corpul. | trei cadre mărite la fiecare îmbrățișare |
| 2.81 | Filmul 20: galbenul se lăsa jos înainte de săritură, iar mâna roșului, rămasă pe loc, îi trecea peste gură. | Îmbrățișarea se desface înainte de elan: brațele lungi se trag în 6 cadre, apoi cresc la loc cele scurte. | clipele rapide, cadru cu cadru |
| 2.82 | Filmul 20: mânuțele scurte ale lui Blup acopereau gura celor doi din spatele lui, la 8 din 10 cadre. Nu se vedea în foaia mică. | Când harta fețelor spune „acoperit”, se află cine pe cine acoperă înainte de a scrie bucata ca voită. Vecinii din spate stau mai sus și mai în lături, iar brațele scurte se trag pe jumătate. | automat: 2.67 (fețele acoperite) |
| 2.83 | Filmul 21: în primul cadru Blup era o dâră pe tot ecranul. Umbra mișcării se uita și la clipa dinainte de cadrul 0, adică la sfârșitul filmului, unde el e în altă parte. | Când filmul se reia printr-o tăietură, mișcarea dinaintea cadrului 0 nu se ia de la coadă. Primul cadru se privește mare. | cu ochiul, primul cadru |
| 2.84 | Filmul 21: cu fața lipită de geam, Blup avea gura albastră. Fundul gurii rămăsese în spatele geamului, iar umbra se vedea prin ea. | Ce se turtește pe un perete păstrează o zecime din relief. În dreptul gurii vine în față și fundul ei, nu numai pielea. | cu ochiul, gura mărită, la mărimea finală |
| 2.85 | Filmul 21: elefantul ateriza peste pisică și iepuraș, iar săritura lor îi acoperea fața tocmai la impact. | Cine stă în calea unui personaj mare se ferește înainte ca el să atingă podeaua; după impact sare pe loc. | clipele rapide, cadru cu cadru |
| 2.86 | Filmul 21: trompa elefantului ieșea prin ușa închisă, cu șapte cadre înainte să se deschidă. | Cine așteaptă după o ușă sau un perete stă destul de departe ca să încapă și părțile lui lungi (trompă, coadă, urechi, brațe). Pasul în prag vine abia după ce s-a dat ușa la o parte. | toate cadrele din previzualizare, din două în două |
| 2.87 | Filmul 21: elefantul avea palmele roz. Rozul din urechi era legat de un loc din spațiu, iar brațele ridicate treceau pe acolo. | O pată de culoare se leagă de partea ei (fața urechii) și se mișcă odată cu ea. Se verifică și cu brațele sus. | cu ochiul, un cadru cu brațele ridicate |
| 2.88 | Filmul 21: pe geam se vedeau bucățele roz prin rama ușii: mâinile ridicate ale lui Blup. | Când un corp se lipește de un geam, brațele stau pe lângă el ori încap întregi în geam. | cu ochiul, marginea geamului mărită |
| 2.89 | Filmul 21: când țâșnea afară, Blup trecea pe după capul elefantului și opt cadre nu i se vedea fața; în plus, în aer cobora și urca, fiindcă se rostogolea în jurul picioarelor. | Zborul care e poanta trece pe unde se vede fața tot timpul. Ce se rostogolește se învârte în jurul mijlocului. | zborul, cadru cu cadru |
| 2.90 | Filmul 21: umbra rămânea pe geam și după ce ușa trecea de muchie, ca o semilună albastră lângă elefant. | Ce stă pe un obiect care se întoarce piere când obiectul ajunge pe muchie. | cadrele în care se deschide ușa, unul câte unul |
| 2.91 | Filmul 21: beculețele și lampa păreau pete plate, iar inima din tablou avea țepi. | Ce strălucește e mai deschis la mijloc și mai colorat pe margine, altfel nu mai e bilă. Un contur cu colț ascuțit se rotunjește înainte să fie teșit. | cu ochiul, trei cadre la mărimea finală |
| 2.92 | Filmul 21: umbra lui Blup apărea în geam dintr-un cadru în altul, ca o tăietură greșită. | Nimic nu apare de-odată în mijlocul unui plan: vine de la marginea a ceva (de sub prag, de după ramă) în cel puțin 6 cadre. | automat: `kids_film_check` („sărituri în mijlocul unui plan”) |
| 2.93 | Filmul 22: gesturile nu se vedeau. O labă peste corpul de aceeași culoare dispărea, iar una maro peste botul deschis părea murdărie sau mustăți. | Mâna care face un gest are altă culoare decât locul peste care stă (`LABA`, în `animale.py`). Unde nu se poate, gestul se joacă altfel: urechea crește, sprâncenele se ridică, gura se deschide. | cu ochiul, gestul mărit la dimensiunea finală |
| 2.94 | Filmul 22: la primul cadru, moara și fluturii erau rupți în bucăți: poziția de dinainte de începutul filmului se lua de la sfârșitul lui. A doua oară. | Ce se repetă în buclă are poziția calculată fără salt și înainte de cadrul 0, și după ultimul. | automat: `turn.lin` oprește randarea dacă un obiect sare între două sferturi de cadru |
| 2.95 | Filmul 22: pălăria prea mare a celui mic îi tăia ochii pe jumătate, iar fața părea stricată. | O margine (bor de pălărie, val, gard) stă deasupra ochilor sau îi acoperă de tot. Când îi acoperă, gura rămâne la vedere. | cu ochiul, trei cadre mărite |
| 2.96 | Filmul 22: Blup umflat semăna cu un cartof. Vecinii îi făceau adâncituri, iar obrajii și brațele, umflături. | Când umflatul e poanta, corpul e o minge curată: brațele se trag înăuntru, obrajii scad, iar vecinii sunt împinși, nu el. | cu ochiul, cadrul cel mai umflat |
| 2.97 | Filmul 22: la fiecare sunet camera se apropia atât de mult, încât fețele din margine erau tăiate. | La un prim-plan, cine se uită la poantă rămâne în cadru cu amândoi ochii sau iese de tot. | cu ochiul și `kids_carlige fete` |
| 2.98 | Filmul 23: jobenul căzut peste ochii celui mic: ochii ieșeau prin bor, iar brațele ridicate dispăreau în pălărie. | Când ceva acoperă ochii, ei se ascund cât ține acoperirea, iar mâinile rămân la vedere, sub bor. Personajul pipăie prin aer, ca să se înțeleagă că nu vede. | cadrele în care cade și se ridică, unul câte unul |
| 2.99 | Filmul 23: lui Blup îi dispăreau întâi ochii. Fără ei nu mai e un personaj, e o minge roz cu o gaură. | Ochii rămân mereu. Poate lipsi gura sau pot lipsi mâinile. | cu ochiul, prima probă |
| 2.100 | Filmul 23: steaua baghetei trecea prin capul lui Blup și părea un corn galben, apoi îi trecea peste față. | Orice lucru ținut în mână sau aruncat are drumul verificat cu cifre înainte de randare, nu doar privit. | automat: `python tinute.py MODUL` (din `blender/`) |
| 2.101 | Filmul 23: stelele care aduceau gura înapoi o acopereau chiar pe ea. | Efectul unei apariții pornește ca un cerc în jurul lucrului care apare, iar mijlocul rămâne liber din primul cadru. | cu ochiul, primele 6 cadre de după „puf” |
| 2.102 | Filmul 23: iepurașul alb arăta cu laba lui albă, peste corpul alb: nu se vedea nimic. | Când mâna n-are pe ce fundal să se vadă, arată altă parte a corpului (aici urechea, ca o săgeată). | cu ochiul, gestul mărit |
| 2.103 | Filmul 23: covorul din fața ferestrei ieșea ars, alb în loc de mov. Am schimbat de două ori lumina greșită. | Când ceva e prea luminat, se stinge pe rând câte o lumină, pe același cadru: așa se vede care e de vină. | același cadru randat cu fiecare lumină stinsă |
| 2.104 | Filmul 23: brațul scurt al celui mic stătea jos, întins peste jobenul din fața lui: părea un ciot neted. **A doua oară, pe 29 dec.**: cel mic intra cu brațul întins spre gaura în care stătea Blup. **A treia oară, tot pe 29 dec.** (filmul 25): brațul lui Blup, întins sub mănușa celui mic; harta fețelor nu era încă făcută. | Un braț scurt nu stă niciodată jos peste alt obiect și nu arată spre altcineva: se ridică (`arm` peste .65) sau se face braț lung, cu degete. | automat, lângă un personaj: `blender/fete.py` și `kids_check`; lângă un obiect, cu ochiul |
| 2.105 | Filmul 23: Blup stătea multe cadre cu gura mică, rotundă și închisă la culoare: părea o gaură. | O gură rotundă ținută mai mult de câteva cadre se face mai mare, cu limba la vedere. | cu ochiul, foaia mărită |
| 2.106 | Două gesturi la rând ale aceleiași mâini se desenau ca două brațe. | Un singur braț pe fiecare parte: între două gesturi mâna trece lin dintr-un loc în altul. Mâinile duse la obraji nu urcă peste gură. | cu ochiul, cadru cu cadru între gesturi |
| 2.107 | La reluare, un film în buclă tresărea: legănatul și clipitul nu se terminau odată cu filmul. | Orice mișcare care se repetă face un număr întreg de cicluri pe toată durata filmului. | se compară primul cadru cu cel de după ultimul, mărime cu mărime |
| 2.108 | Filmul 25: cel mic, îmbrăcat cu șapte haine, s-a făcut de două ori mai lat și îl acoperea pe Blup o treime din film. | Când un personaj crește (haine, umflat, stivă), celălalt se mută din timp pe partea liberă, cu o săritură care intră în poveste. Ochii lui Blup rămân la vedere în orice cadru, iar cine stă în spate stă și mai sus (aici, pe un taburet): altfel capul din față îi acoperă gura. | previzualizare, fiecare al doilea cadru; automat, fețele acoperite (2.67) |
| 2.109 | Filmul 25: prin gura deschisă a celui mic se vedea miezul fularului, un disc cu dungi crem. Arăta ca niște dinți uriași, cu colți. Întâi am crezut că sunt dinții și am schimbat gura degeaba. | Miezul unei haine purtate stă adânc în corp, departe de gură: `haine.py` refuză unul mai lat de .55 la înălțimea gurii. Când o formă arată ciudat, se ascund pe rând piesele, ca să se afle care e, abia apoi se repară. | automat, la încărcarea lui `haine.py`; cu ochiul, un cadru mărit cu gura deschisă |
| 2.110 | Episodul automat: cât se vedea animalul de aproape, Blup rămânea la margine, cu jumătate de față tăiată. În varianta nouă, la plecare, Blup trecea prin fața celui mic și din el rămânea doar o dungă galbenă. | În prim-plan, cine nu e arătat iese de tot din cadru sau încape întreg (Blup tresare și sare înapoi). Când pleacă toți, cel din față pleacă primul: nimeni nu trece prin fața altuia. | cu ochiul, foaia cu trecerile dintre planuri, nu doar cu mijlocul lor |
| 2.111 | Filmul 25: camera era pusă după un singur personaj, deși în plan erau doi. La „Gata!” Blup era tăiat, iar o mănușă ieșea din cadru. | Încadrarea se face după marginile tuturor celor din plan, cu brațe cu tot, la cadrul în care sunt cei mai mari. | cu ochiul, foaia din 2 în 2 cadre |
| 2.112 | Filmul 25 (oprit înainte de a fi reparat): mâneca se termina cu un capăt roz, rotund și neted. | O mânecă sau un tub nu se termină cu un capăt rotund de culoarea pielii: se vede mâna, cu degete, sau mănușa. | cu ochiul, un cadru mărit |
| 2.113 | Episodul automat: o margaretă crescută chiar unde stă Blup ieșea prin burta lui, ca două pete albe, din primul cadru; în fâșia prin care trec eroii cădeau 82 de flori, fire de iarbă și ciuperci. A doua oară când ceva iese printr-un corp, după 2.73. | Nimic din decor nu crește unde calcă eroii: `CineFace3D.pajiste` mută florile în fața lor. Primul cadru se privește și mărit, nu doar în foaie. | **automat**: `remotion/scripts/pajiste.mjs`, rulat de `kids_check` |
| 2.114 | Episodul automat: o frunză zburată din tufiș trecea până la 13 cadre peste ochii animalului, exact când i se spunea numele. A treia oară când ceva trece peste o față, după 1.7. | Ce zboară spre cameră se duce pe lângă față, nu prin fața ei (`CineFace3D.frunza`). | **automat**: `remotion/scripts/pajiste.mjs` („pe_fata”), rulat de `kids_check` |
| 2.115 | Episodul automat: rața, găina și purcelușul își arătau din tufiș toată fața, cu cioc sau rât, chiar din primul cadru, deci răspunsul se vedea înaintea întrebării. Botul calului și trompa elefantului ieșeau prin tufiș. Le-am văzut abia pe clipul făcut de GitHub, cu alte animale decât cele privite de mine. | Din ascunziș se văd doar urechile și jumătatea de sus a ochilor, socotite după ochii fiecăruia (`CineFace3D.OCHI`). Când un episod își alege singur personajele, se privește clipa cheie la toate, nu la trei. | **automat**: `kids_check` compară înălțimile cu figurinele; restul cu ochiul, un cadru cu fiecare animal ascuns |
| 2.116 | Episodul automat avea alt Blup decât filmele: ochi mici, gura cât un nasture, brațe butuc. Fusese făcut în three.js înainte de filmele din Blender și nu i-am mai pus niciodată alături. Cine îl știa din filme nu-l recunoștea. | Un singur Blup, oriunde apare: corpul, gura, brațele și ochii au formulele din `blender/blup.py` (`blupJeleu.ts`). Un personaj refăcut cu altă unealtă se pune lângă cel vechi, în aceeași poză, înainte să iasă. | **automat**: `kids_check` („corpul lui Blup”) le compară în 405 puncte |
| 2.117 | Episodul automat avea culori spălăcite: tonul „ACES” decolorează rozul și verdele. Când am ridicat saturația și contrastul cu efectele din bibliotecă, culorile coborau sub zero și apăreau pete negre pe galben, pe verdele închis și într-un colț al cerului. | Pentru culori de jucărie, tonul neutru, iar saturația și contrastul se opresc la 0 și la 1 (`Post.Grad`). După orice schimbare de culoare se privesc galbenul, verdele închis și colțurile cerului. | cu ochiul: șase cadre din tot episodul |
| 2.118 | Prin gura deschisă a lui Blup se vedea iarba: programul care face pielea sărea peste fundul gurii, fiindcă acolo „distanța” nu mai era una adevărată, iar peretele rămânea cu găuri. | Unde corpul e scobit se caută bucată cu bucată (`des` în `blupJeleu.ts`). O piele fără găuri are fiecare muchie prinsă de două triunghiuri. | **automat**: `remotion/scripts/jeleu.mjs` („gauri”), rulat de `kids_check` |
| 2.119 | Blup curios și Blup uimit păreau supărați: înclinarea sprâncenelor era pe dos față de filme. | `tilt` peste 0 = mirat, sub 0 = încruntat, la fel ca în `blup.py`; fiecare față se vede întâi mărită (2.9). | **automat**: `kids_check` („corpul lui Blup”) |
| 2.120 | În prim-planul celui mic intra din stânga doar capătul brațului lui Blup: un ciot roz, fără corp și fără față. La prim-planul animalului, la fel. | Cine nu e în prim-plan iese de tot din el sau stă cu mâinile jos; în cadru nu rămâne o bucată de personaj. | cu ochiul, la fiecare prim-plan |
| 2.121 | Episodul automat, clipul de probă: la strigătul din prima clipă se vedea ciocul raței peste tufiș, iar la vacă, câine și porc botul trecea prin frunze. A doua oară, după 2.115: fiecare înălțime era bună, dar camera, tufișul care se scutură, săltatul și capul dat pe spate se adunau. | O singură regulă spune unde stă cine se ascunde (`CineFace3D.ivire`), iar fiecare animal stă atât mai în spate cât îi iese botul în față. Gura rămâne închisă cât e ascuns. | **automat**: `kids_check` (`pajiste.mjs`, „botul”): din camera adevărată, toate cele nouă animale, în fiecare cadru; tot acolo, ochii se văd la fiecare ivire |
| 2.122 | O floare roz din tufiș, chiar în spatele lui Blup, părea un cucui pe capul lui. | În spatele unui personaj nu stă nimic mic și rotund de culoarea lui. | cu ochiul, pe conturul capului, la fiecare plan |
| 2.123 | Episodul automat, clipul de probă: când pleca spre tufișul următor, Blup trecea prin prietenul abia găsit (elefantul îi acoperea toată fața), iar prietenii mergeau unul prin altul. Pe cadrele oprite nu se vedea: ținea șase cadre. | Doi eroi nu merg pe aceeași linie în sensuri opuse: unul sare peste celălalt. La drum, Blup sare peste prietenul ghemuit, ca la „capra”, iar ceilalți sar după el. | **automat**: `kids_check` (`pajiste.mjs`, „ating”): toate cele nouă animale, cel mic și Blup, la fiecare cadru al episodului |
| 2.124 | Tot acolo: la mers, mâna scurtă a lui Blup ajungea la ciocul raței de lângă el, iar la păcăleală stătea întinsă peste ea, ca un ciot. Cât număra ceasul, mâna din spate era lăsată în jos și marginea ecranului o tăia. Regula cu mâna exista, dar o verificam doar pe cadrele în care stau pe loc. | Prietenul de lângă Blup stă destul de departe cât să nu-i ajungă mâna la gură (`LANGA`), iar mâinile stau sus sau la urechi, nu întinse pe orizontală ori lăsate în jos. | **automat**: `kids_check` (`pajiste.mjs`, „mana”): în imagine, la fiecare cadru, mâinile lui Blup față de gura fiecărui animal |

## 3. Randarea

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 3.1 | În „Numără oițele”, cel mic ieșea negru în șase cadre. Pe aceeași mașină, poza lui se repeta exact față de cadrul randat înainte, iar Cycles îi căuta mișcarea în alt loc. | Înainte de fiecare cadru se cheamă `lume.altfel(sc)`, care face pozele mereu puțin diferite. | automat: `kids_check` (orice `render`) și `kids_film_check --proba` |
| 3.2 | Ore întregi de randare pe un singur calculator. | Randarea mare merge pe GitHub, pe 18 mașini (`randare.json`). | — |
| 3.3 | Pasul „plan” cădea: mașina lui nu are Blender. | Filmele, `blup.py` și `lume.py` nu importă `bpy` la încărcare. | automat: `plan` se oprește în primul minut |
| 3.4 | `bmesh` și `bpy_extras` nu se găseau. | Întâi `import bpy`, apoi ele. | previzualizare |
| 3.5 | Previzualizări pornite cu codul vechi: modificarea căzuse la jumătate. | Randarea pornește după ce modificarea e salvată și pyflakes nu spune nimic. | înainte de pornire |
| 3.6 | Mai multe intervale despărțite prin virgulă opreau randarea. | Un singur interval (`0:384:2`) sau numere simple (`5,9,12`). | — |
| 3.7 | Un cadru randat singur ieșea altfel: poza depindea de cadrul dinainte. | Poza se calculează doar din numărul cadrului. | un cadru randat singur și în șir |
| 3.8 | Jurnalul unei mașini citit înainte de final răspunde 404. | Se citește după `completed`. | — |
| 3.9 | O schimbare în `randare.json` oprește randarea în curs. | Nu se atinge fișierul cât rulează, decât ca să o oprești. | — |
| 3.10 | Cadre refăcute doar într-o limbă. | Cadrele refăcute se pun în `peste/`, pentru fiecare limbă în care apar. | automat: `kids_film_check --proba` |
| 3.11 | Disc plin: 57 de pachete temporare Remotion, fiecare de 627 MB. | Fiecare script își șterge pachetul temporar. | la „no space left” |
| 3.12 | Cadre vechi amestecate cu cele noi în același dosar: randarea sare peste ce există. | Dosar nou la fiecare probă. | — |
| 3.13 | „Surface level must be within volume data range”: la o plasă prea rară (`fin` .2), un braț subțire nu mai încape între puncte. | `fin` cel mult .12, chiar și la probe. | se oprește singur |
| 3.14 | La „Nu vreau la baie!”, marginea căzii era neagră în 11 cadre, toate de pe aceeași mașină, de la un moment dat până la capăt. Blender păstra date între cadre și le încurca. | Datele nu se mai păstrează între cadre (`use_persistent_data` oprit în `lume.setup`): cel mult o secundă în plus pe cadru. Cadrele stricate se refac separat, în `peste/`. | automat: `kids_film_check` caută bucăți de negru pur pe care cadrele vecine nu le au |
| 3.15 | Blender nu găsea dosarul în care să scrie cadrul. | Calea dosarului se dă întreagă, de la rădăcină. | se oprește singur |
| 3.16 | Fața de masă în carouri a ieșit albă: culoarea era citită dintr-un atribut numit „uv”, iar Cycles păstrează numele acesta pentru el. | Atributele noastre au nume proprii („carou”), niciodată „uv”. | cu ochiul, la prima probă |
| 3.17 | Previzualizarea filmului 18 a căzut pe șase mașini din douăsprezece, înainte de primul cadru („Segmentation fault”): aripile fluturilor foloseau puncte care nu existau. Pe calculatorul de lucru mergea din întâmplare. | Fiecare plasă verifică la construire că fețele ei folosesc doar puncte care există. | automat: `lume.mesh` și `blup.set_mesh` se opresc și spun ce plasă e; `randare.py` scrie linia la care a căzut |
| 3.18 | Bulinele de pe capacul din filmul 18 au marginea zimțată la mărime mare: culoarea era pusă pe punctele plasei, mai rare decât pixelii. | Buline, carouri, dungi: se desenează în material, din coordonate, nu pe punctele plasei. | trei cadre la calitatea finală, mărite |
| 3.19 | Parcul de iarnă părea plat și gol: discul de zăpadă „de departe” trecea cu 55 cm pe deasupra terenului adevărat și îngropa sania și omul de zăpadă. | Un plan „de departe” începe abia unde se termină terenul. Când un obiect pus la nivelul solului pare îngropat, se caută al doilea sol. | cu ochiul, pe decorul gol, înainte de personaje |
| 3.20 | Țepi albi peste personaje la prima probă a filmului 20: sclipirile zăpezii rămân la mărimea întreagă dacă nu sunt conduse la fiecare cadru. | Orice film din parcul de iarnă cheamă `iarna.sclipeste` la fiecare cadru și ascunde sclipirile din dreptul personajelor (`strans.ascunde_licar`). | cu ochiul, la prima probă |
| 3.21 | Strălucirea neonului, pusă după culoarea pixelilor, aprindea și fruntea roz a lui Blup când în spatele lui era neon roz. | Un efect pus peste imagine ține cont de ce se vede din cameră, nu de culoare: `arena_noapte.se_vad` trimite câte o rază la fiecare punct. | cu ochiul, un cadru în care personajul trece prin fața luminii |
| 3.22 | Capacul unui tub, făcut din fețe care se strâng toate într-un singur punct, lăsa o pată neagră în mijlocul deschizăturii (șosetă, cizmă, căciulă). | Capacele se fac în evantai de triunghiuri în jurul unui punct din mijloc: `haine.capac`. | cu ochiul, un cadru de sus, mărit |

## 4. Vocea

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 4.1 | Cuvinte scurte înțelese greșit: „Fox” ca „Box”, „Up!” ca „Happy”, „Toate!” ca „Soare!”. | Cuvântul scurt stă într-o propoziție sau se lungește („Toate deodată!”). Se ascultă în mixul întreg. | automat: `--asculta` |
| 4.2 | Whisper mic judeca greșit româna. | Se folosește doar large-v3-turbo. | — |
| 4.3 | Whisper scrie „1”, nu „unu”, și respingea numerele. | Cifrele se acceptă ca numere (`CIFRE` în `voice.py`). | automat |
| 4.4 | O înregistrare goală oprea judecata sau primea o frază inventată. | Sub 0,1 s de sunet, varianta e respinsă. | automat: `_judge` |
| 4.5 | Whisper nu înțelege sunetele de animale. | La ele contează durata sunetului (cel puțin 0,3 s) și urechea. | ascultat, la generare |
| 4.6 | „Încă o dată!” tăiat la finalul clipului. | Fiecare replică se termină înainte de ultimul cadru. | automat: `kids_check` și `--asculta` |
| 4.7 | Vocea în română de zece ori mai lentă cât mai rula ceva. | Vocile se fac singure; restul se oprește cu SIGSTOP. | — |
| 4.8 | Majuscule și „Grrr” citite literă cu literă. | Textul pentru voce se scrie cu litere mici și fără șiruri de consoane. | ascultat |
| 4.9 | „Patru” întins prea mult se auzea „A-T-R-U-U”. | După orice întindere se ascultă din nou. | automat: `--asculta` |
| 4.10 | Zebra necheza ca un cal. | Fiecare animal are sunetul lui sau tace. | la scenariu |
| 4.11 | Aceeași cheie în două seturi de voci, sau o replică refăcută care nu se schimba. | Chei unice; înregistrarea veche se mută înainte de una nouă. | automat: `kids_check` |
| 4.12 | Gura strănutului era înlocuită cu gura de vorbit. | Strănutul, căscatul și oftatul se joacă: nu intră în `SAY`. | cadru cu cadru |
| 4.13 | Gura stătea prea mult pe consoane și părea moartă. | Vocalele primesc mai mult timp. | cu ochiul |
| 4.14 | Oprirea unui proces îl lăsa pe copilul lui să lucreze în paralel. | Se opresc și procesele pornite de el. | `ps` |
| 4.15 | Strigătul „Yaaay!” și „Uh-oh!” se auzeau rău în engleză. **A doua oară, pe 29 dec.**: „Uh-oh! No shape!” s-a auzit „Although no shape”. | Se alege altă expresie („Hooray!”, „Oh no!”), nu se repetă la nesfârșit. | automat: `kids_slide_voice.build` nu mai înregistrează o replică engleză cu ele (`GRELE`); apoi `--asculta` |
| 4.16 | „More! More! More!” tăiat după timpii cuvintelor auzite dădea o bucată de 0,04 secunde. | Strigătele repetate se taie la cele mai liniștite clipe dintre ele. | automat: `voci` ascultă fiecare bucată |
| 4.17 | Sfârșitul lui „Ieși!” dispărea când se tăia liniștea de la capete. | Pragul de tăiere e cel mult .008 la cuvintele care se sting încet. | automat: `voci` ascultă fiecare replică |
| 4.18 | „Vii și tu?” se auzea ca altceva. | O întrebare scurtă începe cu un verb clar („Intri și tu?”). | automat: `--asculta` |
| 4.19 | Ultima replică se suprapunea peste lovitura de la final, întâi în engleză, apoi și în română. | Replica se termină înaintea poantei. Filmul spune în `PANA` până la ce cadru are voie să țină fiecare replică de dinaintea unei poante. | automat: `kids_check`, pe lungimile vocii din ambele limbi |
| 4.20 | „Și… eu?!” avea o pauză de jumătate de secundă în mijloc, iar „Inimă!” începea cu un oftat. Între variantele auzite la fel de bine, programul o lua pe ultima, oricum era spusă. | La scor egal câștigă varianta spusă dintr-o bucată: fără oftat la început, fără pauză în mijloc. | automat: `kids_slide_voice` alege, `kids_check` verifică |
| 4.21 | „Cerc!” se auzea „cer”: ultima consoană era mult mai slabă decât vocala, iar glasul subțire al celui mic o acoperea. | La cuvântul pe care îl învață copilul, consoana de la sfârșit se ridică (`consoana`, în `kids_film_zid.py`). | Whisper, pe mixul întreg și pe fiecare răspuns în parte |
| 4.22 | „Am clipit!” se auzea „Am clipi!”: glasul celui mic e urcat, iar „t”-ul de la sfârșit, urcat și el, se pierdea. Greierii și o notă de trompetă îl acopereau de tot. | La o vorbă care se termină în „t”, „c” sau „p”, ultima consoană rămâne cum a fost rostită (`cu_final`, în `kids_film_clipit.py`), iar efectele încep după ea. | Whisper, pe mixul întreg și pe bucata cu replica |
| 4.23 | La „Ce culoare iese?”, ultimul cuvânt se pierdea sub efectele de jeleu și sub marimbă. | Cât ține o întrebare, efectele și instrumentele cu note înalte coboară. Efectul mare vine după ea. | Whisper, pe bucata fiecărei întrebări |
| 4.24 | Al patrulea „Stop!” din „Când se oprește muzica” era acoperit de buton și de tobă: 10 dB peste fundal în loc de 12. Montajul spusese, dar avertismentul nu fusese citit. | Un film nu e gata cât timp montajul mai scrie o replică sub 12 dB. | automat: montajul scrie fiecare replică acoperită; se citește tot jurnalul |
| 4.25 | Vocea în română era notată „Apache 2.0”. Așa e doar codul; modelul OmniVoice e CC BY-NC, adică fără folos comercial. | La o unealtă se citește licența modelului, nu doar a codului. Vocea în română se schimbă înainte ca Blup să aducă bani. | la fiecare unealtă nouă, pagina modelului |
| 4.26 | Filmul 19: „Mov!” nu se auzea: o vorbă scurtă pornită odată cu bufnitura aterizării. | O vorbă de o silabă începe la 2–3 cadre după lovitură, iar efectele coboară la jumătate cât vorbește cineva. | Whisper, pe montajul întreg |
| 4.27 | Filmul 23: „Gura!” și „Dispari!”, spuse singure, înseamnă „taci” și „pleacă de aici”. | Fiecare vorbă de un cuvânt se citește și ca și cum ar fi strigată unui copil. În română spunem „Gurița!”, „Mânuțele!”, „Dispare Blup!”. În engleză la fel: fără „Blow harder!”, fără „He turned blue”. | cu voce tare, înainte de înregistrare |
| 4.28 | Filmul 23, în engleză: „Boo!”, peste lovitura muzicii, se auzea ca o înjurătură. | Surpriza se spune „Peekaboo!”. Orice strigăt scurt se ascultă în mixul întreg, cu Whisper, nu singur. | `kids_film_check … --asculta` |
| 4.29 | „Care e contrariul?”, în engleză: „Up!” se auzea ca o înjurătură, iar cu un model mai slab și „Hot!” suna urât. Vocea singură se înțelegea perfect; foșnetul săriturii și tobele lipite de începutul cuvântului făceau din el altul. A doua oară după 4.28. | În jurul unui cuvânt de o silabă, muzica și efectele coboară aproape de tot, de la șase cadre înaintea lui până se termină. Când un cuvânt se aude greșit, se ascultă întâi vocea singură: dacă acolo e clar, se repară amestecul, nu vocea. | automat: `kids_film_check --asculta` caută vorbe urâte (`urat`) în tot clipul și la fiecare replică; `kids_check` probează lista |
| 4.30 | „What shape is this?”, spusă de cel mic, se auzea „What shape is best?”: sfârșitul întrebării ieșea cu 10 dB sub începutul ei. | La o replică scurtă se măsoară tăria pe bucăți de 50 ms; sfârșitul rămas în urmă se ridică cu o curbă, nu cu toată replica. | automat: `--asculta` pe clipul întreg; curba e în `kids_film_zid2` (`ceforma`) |

## 5. Sunetul și muzica

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 5.1 | Vârf de −0,6 și −0,3 dBFS, peste limita de −0,8. | Limitator la .70, AAC la 256k, −14 LUFS. | automat: `kids_film_check` |
| 5.2 | „Roz” era doar cu 4 dB peste muzică; o bubuitură acoperea primul sunet din „Portocală”. | Vocea stă cu cel puțin 12 dB peste fundal, iar efectele tari nu cad pe începutul unui cuvânt. | automat: montajul anunță replicile sub 12 dB; `--asculta` |
| 5.3 | Ambele limbi scriau același fișier de muzică. | Fișierele temporare au limba în nume. | în cod |
| 5.4 | `swish` cu frecvențele invers oprea montajul. | Funcția le pune singură în ordine. | automat |
| 5.5 | Bemolii citiți ca note obișnuite. | Notele cu bemol trec prin `kids_film_revelion.n`. | ascultat |
| 5.6 | Pocnituri la începutul și la finalul efectelor. | Orice efect are 5 ms de intrare și de ieșire. | ascultat |
| 5.7 | Patru sunete în 0,4 secunde. | Cel mult două sunete mari pe secundă. | ascultat |
| 5.8 | Bipurile numărătorii, împinse în jos de voce. | Sunetele care fac parte din joc au canalul lor. | ascultat |
| 5.9 | Un sunet prea scurt lăsa o gaură de liniște. | Efectul ține cât mișcarea. | ascultat |
| 5.10 | Muzica prea încet între replici. | Baza la .55, coborâtă la .16 sub voce. | automat: tăria |
| 5.11 | Primele 14 cadre erau aproape mute, tocmai când omul hotărăște dacă rămâne. | Muzica, un râs sau un efect pornesc din primul cadru, aproape la fel de tare ca restul. | automat: `kids_film_check` compară prima jumătate de secundă cu restul filmului |
| 5.12 | În șoaptă, silabele slabe se pierdeau sub efecte: programul de transcriere auzea „Alba!” în loc de „Albastru!”. | Șoapta păstrează o treime din glas, silabele slabe se ridică, iar efectul de după replică începe când cuvântul s-a terminat. | automat: `kids_film_check --asculta` |
| 5.13 | Filmul 21: clicul clanței ieșea din rest cu 1,5 dB și împingea vârful la −0,2 dBFS în română, deși tăria medie era bună. | Un clic scurt stă la cel mult .30, iar amestecul întreg trece prin `limita(…, .86)` înainte de salvare. | automat: `kids_film_check` (vârful cel mult −0,8 dBFS) |
| 5.14 | Filmul 22: bufnitura de sub „Ham!” era mai tare decât lătratul, deci se pierdea chiar sunetul pe care îl învață copilul. | Sunetul învățat e cu cel puțin 3 dB peste tot restul (muzică și efecte la un loc). | cu cifre: animalul și fundalul, măsurate separat pe fiecare fereastră |
| 5.15 | Filmul 22: după măsurare am mai pus un efect (ușa grajdului), iar el a acoperit „Ham!”. | După orice sunet adăugat sau mutat, cifrele de la 5.14 se iau din nou, pe toate ferestrele. | cu cifre, ultima dată chiar înainte de randarea finală |
| 5.16 | Un sunet care pornește brusc din primul cadru, codat încă o dată în AAC, ieșea stricat în primele 12 milisecunde: vârful sărea la +0,7 dBFS, deși filmul avea −1,8. Așa lucrează codorul obișnuit din ffmpeg. | Când sunetul unui film gata se mai codează o dată (ceasul de ghicit), se folosește `-aac_coder fast`, iar vârful se măsoară pe fișierul codat, nu pe cel dinainte. | automat: `kids_check` (`check_ceas`) măsoară tăria, vârful și lungimea fiecărui clip cu ceas |
| 5.17 | „Zidul cu forme 2”: unde nu vorbește nimeni, muzica și efectele nu mai scad singure, deci a treia trecere și plecarea zidului ieșeau mai tari decât „buf!”-ul, care era poanta. | Tăria se măsoară la fiecare jumătate de secundă, nu doar pe tot clipul. Poanta e cel mai tare moment. | `ffmpeg … ebur128=metadata=1,ametadata=print`, la fiecare film nou |
| 5.18 | Episodul automat: numele animalelor și „Cine se ascunde?” erau la fel de tari ca muzica și pașii. La filme muzica scade singură sub vorbe (5.10), aici uitasem. | Muzica și zgomotele coboară lin la un sfert cu o zecime de secundă înaintea vorbei și urcă la loc după ea. Vorba stă cu cel puțin 5 dB peste ele, măsurat doar în banda vorbirii. | automat: `kids_check` („cine face”, `kids_cine_face.peste_pat`) |

## 6. Scrisul de pe ecran

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 6.1 | Vorbe peste fețe, de cel puțin opt ori. | Vorba stă pe cer, pe perete sau între personaje. | automat: `kids_carlige gata` anunță vorbele care trec peste ochi |
| 6.2 | „GALBEN” scris cu portocaliu. | Numele unei culori se scrie cu ea. | automat: `kids_check` |
| 6.3 | Albastru pe cer albastru, roșu pe perdele roșii. | Noaptea: `azur` și `lila`. Peste roșu: alb și galben. | cu ochiul |
| 6.4 | Grila Instagramului (3:4) tăia rândul de sus. | Titlul stă între 370 și 1550 px, vorbele între 285 și 1635 px. | automat: `kids_check` |
| 6.5 | Litere lipsă din font: ă, ș, ț, „ ”, + și =. | Fontul se verifică pe toate textele; plusul și egalul le desenăm noi. | cu ochiul, foaia cu titluri |
| 6.6 | Umbra titlului, tăiată, se vedea ca o linie pe cer. | Imaginea textului e mai mare decât umbra ei. | cu ochiul |
| 6.7 | Text prea mare sau prea mic: lățimea era măsurată cu alt font. | Se măsoară cu `lat()` și se încadrează cu `incape()`. | cu ochiul, foaia cu titluri |
| 6.8 | O literă ieșită din ecran oprea montajul la jumătate. | Totul se lipește cu `lipeste()`. | automat: `kids_film_check … --texte` |
| 6.9 | Vorbe de două cadre, imposibil de citit. | O vorbă stă cât se aude, dar niciodată sub 5 cadre. | automat: `kids_check` |
| 6.10 | Literele apărute pe rând păreau despărțite. | Cuvântul apare întreg. | cu ochiul |
| 6.11 | „?” peste urechile animalului, săgeți peste cuvinte. | Semnele se așază după lățimile măsurate. | cu ochiul |
| 6.12 | Scrisul nu semăna cu ce prinde la alții. | Titlu lat, un rând alb și unul colorat, în primele două secunde; apoi 1–3 cuvinte la fiecare replică. | cu ochiul |
| 6.13 | „POLKA DOTS!” rămânea pe ecran când apărea ultima vorbă, „AND JUST LIKE THAT…”: două scrise unul peste altul. | Pe ecran e un singur scris o dată. | automat: `kids_carlige.vorbe` taie vorba când vine următoarea, iar `kids_check` caută suprapuneri cu titlul și cu ultima vorbă |
| 6.14 | Un cuvânt scris peste un obiect de aceeași culoare nu se citește („HÂC!” roșu peste farfuria roșie, verde peste farfuria verde). **A doua oară, pe 29 dec.**: în „Zidul cu forme 2”, „IT'S BLUP!” era roz peste plăci de podea roz. | Vorba stă pe un fond de altă culoare, cât mai aproape de locul unde se petrece acțiunea; dacă nu e loc, se schimbă culoarea vorbei. | automat: `kids_carlige gata` măsoară fiecare vorbă la primul, mijlocul și ultimul cadru (`citet`) și scrie „ATENȚIE… se citește greu”; apoi privite mari |
| 6.15 | Filmul 19: vorba neterminată de la final stătea pe fețele din vârful turnului. | Dacă sus sunt fețe, ultima vorbă stă jos (`yc` în `kids_carlige.FILM`). | automat: 6.1 |
| 6.16 | Titlurile aveau 948 px din 1080. Pe telefoanele înalte, Instagram mărește clipul până umple ecranul și taie cam 56 px din fiecare parte: titlul ajungea lipit de margine (măsurat pe înregistrarea de ecran a proprietarului, telefon de 1320×2868). | Ce scriem are cel mult 900 px, iar fețele se verifică față de marginea tăiată (`kids_scris.MARGINE`), nu față de cadrul întreg. | automat: `kids_check` |
| 6.17 | Plăcuța cu numele lecției, pusă în același loc la toate filmele, acoperea fețe pe trei coperte și cifra de pe lună pe a patra. | Un scris nou se încearcă pe toate filmele, în ambele limbi, înainte de a fi pus; unde calcă o față primește alt loc sau un cadru făcut anume. | automat: `check_lectii`; cu ochiul: foaia cu toate copertele |
| 6.18 | Filmul 25: plăcuța lecției stătea chiar pe locul unde ateriza primul personaj, iar titlul copertei acoperea o față. | Plăcuța și titlul se văd și pe cadrele în care aterizează cineva, nu doar pe primul. Dacă locul se ocupă, plăcuța pleacă mai devreme. | cu ochiul, primele 30 de cadre |
| 6.19 | Titlul din primul cadru ieșea pe jumătate la animalele cu glas dublu („WHO SAYS QUACK, QUACK?”: 91 px, față de 188 la „MOO?”), fiindcă litera se micșorează până încape rândul. | În titlu, glasul se scrie o singură dată („QUACK?”). La orice titlu făcut de robot se măsoară litera cea mai mică dintre toate variantele, nu doar a celei privite. | **automat**: `kids_check` (rândul colorat sub 170 px) |
| 6.20 | Episodul automat: ceasul din prima rundă acoperea o sprânceană a lui Blup exact când sărea. Pe loc, Blup încăpea sub el; în salt, nu. | Scrisul și ceasul se așază după locul cel mai înalt la care ajunge un personaj cât stau ele pe ecran, nu după primul cadru. | **automat**: `kids_check --render` („ceasul stă peste Blup”) |

## 7. Coperta și profilul

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 7.1 | Personaj cu ochii închiși pe copertă. | Coperta se ia la 0,5 s; dacă acolo Blup clipește, se mută cu câteva cadre (`coperta_ms`): ochi deschiși, față mare, titlul întreg. | cu ochiul, coperta fiecărei limbi |
| 7.2 | Copertă aglomerată: zece personaje în zigzag. | Un singur subiect mare. | cu ochiul, la 150 px |
| 7.3 | YouTube refuză coperta (403) până la verificarea canalului prin telefon. | Clipul iese oricum, iar coperta se încearcă din nou singură. | automat |
| 7.4 | Coperta și locul în grilă nu se mai pot schimba prin API după publicare. | Se trimit bine de la încărcare. | automat: `is_shared_to_feed` |
| 7.5 | Blup cel mare se rupea când intrau în grilă una sau două postări. | În grilă intră fie zero, fie trei postări deodată (un rând întreg). | automat: raportul conturilor |
| 7.6 | Două zile, clipurile engleze au ieșit doar în fila Reels, ca să nu miște un Blup mare care pe profilul englez nici nu era pus: vizualizări pierdute degeaba. | „Doar în fila Reels” numai pe contul pe care e deja cel puțin o bucată. | automat: `kids_mozaic.loc`, `check_mozaic` |
| 7.7 | O copertă dată de noi s-ar fi pierdut în tăcere: mergea doar cu încărcarea directă, pe care Instagram o refuză de fiecare dată (500). | Coperta pleacă și cu a doua cale (`video_url`); refuzată, clipul iese fără ea, tot pe profil (numai o bucată din Blup cel mare rămâne în Reels). | automat: `publish/meta.py`, `check_poll` |
| 7.8 | Trei zile, contul englez de Instagram a avut numele și textul jocului cu umbre, iar niciun cont nu avea link, deși textul arăta spre el. Textele noi îi fuseseră date proprietarului la coada unui mesaj lung despre coperți. | Profilul de pe Instagram se compară în fiecare zi cu `brand/README.md`. Ce nu se potrivește i se spune proprietarului scurt și separat, cu pașii și textul de copiat. | automat: `kids_accounts.profil` (în „Blup conturi”), `check_followers` |

## 8. Montajul și verificarea

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 8.1 | „moov atom not found” sau sunet gol: fișierul încă se scria. | Se așteaptă sfârșitul procesului, nu un număr de secunde. | — |
| 8.2 | Ultimul cadru nu iese cu `-ss`. | `select=eq(n,…)`. | — |
| 8.3 | `comandă \| head` ascunde eroarea comenzii. | Codul se citește din `${PIPESTATUS[0]}`. | — |
| 8.4 | `pgrep -f` se găsea pe el însuși și aștepta la nesfârșit. | Se așteaptă după PID (`kill -0`). | — |
| 8.5 | Verificarea spunea „fără probleme” la un film cu cadre negre: se uita doar la imaginea întreagă. | Filmul randat se compară, bucată cu bucată, cu previzualizarea. | automat: `--proba` |
| 8.6 | Clipiri sau cadre goale voite, luate drept greșeli. | Se scriu în `CLIPIRI` și `GOALE`, cu motivul, după ce au fost privite. | automat |
| 8.7 | Cadre vechi rămase în dosarul montajului. | Dosar nou la fiecare montaj. | — |
| 8.8 | `ebur128` nu scrie nimic cu `-v error`. | Măsurarea tăriei rulează fără el. | — |
| 8.9 | Harta fețelor făcută din 32 în 32 de cadre spunea „nimic peste fețe”; din 2 în 2 a găsit o vorbă peste cel mic. | O verificare se face pe toate cadrele, nu pe câteva. | automat: `kids_check` cere harta din 2 în 2 cadre |
| 8.10 | Trei detectoare de pete negre făcute doar din imagine dădeau zeci de alarme false. | Un detector intră în verificare numai dacă prinde greșeala cunoscută și tace la filmele bune. | proba pe un film stricat și pe unul bun |
| 8.11 | „Blup cel mare” era dat ca stricat când coborâse întreg, cu un rând. | O verificare știe și variantele bune, nu doar una. | automat: test în `kids_check` |

## 9. Descrierile și sondajele

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 9.1 | Prea multe emoji, „Ilustrații: …”, niciun cuvânt pentru părinte. | Cel mult un emoji, nu în primul rând. Textul vorbește cu părintele. | automat: `kids_check` |
| 9.2 | Cereri de comentarii, etichetări și distribuiri: Meta le pedepsește. | Întrebări deschise; motivul de urmărire e o afirmație. | automat: `guard.lint` |
| 9.3 | Primul rând prea lung sau cu întrebare. | Cel mult 90 de caractere și 13 cuvinte. | automat: `kids_check` |
| 9.4 | Hashtaguri care nu se potriveau cu clipul. | 3 hashtaguri la filme, doar despre ce e în clip. | automat: numărul; cu ochiul: potrivirea |
| 9.5 | Un cuvânt bun respins pentru că conținea unul interzis („Carefree”). | Se caută cuvinte întregi. | automat |
| 9.6 | Sondajul refuzat de Instagram ar fi oprit postarea. | Postarea iese fără sondaj, iar raportul spune asta. | automat |
| 9.7 | Lecția era ascunsă: primul rând spunea poanta, iar ce învață copilul stătea sub „mai mult”. Cel mai văzut film a adunat 3.129 de vizualizări și niciun urmăritor. | Primul rând spune pe nume ce învață copilul, iar tot ce numește se și aude în film. | automat: `check_lectii` |

## 10. Postarea și conturile

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 10.1 | 13 postări pe Facebook invizibile: aplicația Meta era în „Development”. | Aplicația e „Live”. După o schimbare la cont se verifică vizualizările, nu doar răspunsul „publicat”. | raportul conturilor |
| 10.2 | Contul personal blocat de Meta a oprit tot. | Pauza automată se ridică numai după ce proprietarul a rezolvat. | automat: `kids_guard` |
| 10.3 | Canalul YouTube legat de un cont fără canal. | După legare se citește numele canalului. | automat: `blup-conturi` |
| 10.4 | Versiunea API goală făcea adrese cu „//”. | O variabilă goală primește valoarea obișnuită. | în cod |
| 10.5 | Încărcarea directă pe Instagram răspunde 500. | Rezerva prin `video_url`; publicarea se face o singură dată. | automat: test în `kids_check` |
| 10.6 | O amprentă de umplutură ar fi oprit postarea. | Filmul care nu e gata are amprenta goală. | automat: `kids_check` |
| 10.7 | GitHub sare peste pornirile programate. | Patru porniri pe oră; cât lucrez, pornesc eu. | jurnalul rulărilor |
| 10.8 | O rulare pusă la coadă folosea codul vechi. | Rularea ia codul la zi când începe. | — |
| 10.9 | Raportul conturilor arăta numere vechi. | Se pornește după ce starea a fost salvată pe `main`. | — |
| 10.10 | Pasul de decizie cădea: lipsea numpy. | Uneltele se instalează înainte de primul pas care le folosește. | proba pe GitHub |
| 10.11 | Testele scriau în starea adevărată. | Testele folosesc fișiere temporare. | `git status` rămâne la fel după `kids_check` |
| 10.12 | Prea multe postări într-o zi pe conturi noi. | Cel mult 3 pe zi pe cont, la cel puțin 2,5 ore, dacă proprietarul nu cere altfel. | automat |
| 10.13 | Ștergerea unor postări slabe. | Nu se șterge nimic. | — |
| 10.14 | Munca zilnică pierdută cinci zile: ramura ei era refuzată. | Rutina lucrează în sesiunea principală și urcă pe `main` în aceeași zi. | raportul zilei |
| 10.15 | Ziua se numără după ora publicului, nu după UTC. | România începe la 22:00 UTC, New York la 05:00 UTC. | automat |
| 10.16 | O postare înlocuită de mână pe Instagram („Hap-ciu!”) a oprit cifrele tuturor postărilor de pe contul RO: Meta spune „missing permissions” și când postarea nu mai există. | O postare lipsă rămâne doar ea fără cifre. | automat: test în `kids_check` |
| 10.17 | Pe 23 decembrie, postarea de la 07:00 a plecat la 07:54, iar seara, a doua oară, două din șase postări n-au mai ieșit deloc: așteptarea din fundal se terminase, dar pasul de după ea n-a fost făcut, iar calculatorul a adormit. Automatizarea se baza pe porniri făcute de mână la oră. | Când se termină o așteptare, urmează imediat pasul promis. Iar postarea nu mai depinde de asta: o oră bună sărită o recuperează singură următoarea rulare pornită de GitHub, cât e zi la public. | automat: `kids_check` rejoacă ziua de 23 decembrie cu orele la care a pornit GitHub de fapt și cere 3 + 3 postări |
| 10.18 | Din 16 noiembrie, YouTube nu mai consideră de la sine că un clip urcat prin API e fără reclamă plătită; noi nu declaram nimic, fiindcă nu citisem istoricul schimbărilor. | Fiecare urcare declară „fără reclamă plătită” și „pentru copii”. Istoricul schimbărilor API-ului YouTube se citește săptămânal, ca pagina de reguli. | automat: „încărcarea pe YouTube” din `kids_check`; sursa e în `rules/sources.json` |
| 10.19 | Studiul celor 50 de creatori a umplut limita pe oră a aplicației Meta („Application request limit reached”), aceeași aplicație cu care postăm. | Cele două jumătăți ale listei pornesc la o oră una de alta. Studiul citește întâi o pagină de la fiecare cont, paginile vechi numai cât consumul stă sub 75%, și se oprește la 90%. | automat: `kids_study.pe_rand`, test în `kids_check` |
| 10.20 | Filmul cu cadourile avea voie din 25 decembrie, dar coada mergea în ordinea listei: ar fi ieșit abia pe 26, după-amiaza. | Un film cu ziua lui („de_la”) trece înaintea celorlalte cât e de sezon. | automat: `kids_check` („în zilele lui…”) |
| 10.21 | Limita pe oră a aplicației Meta era luată drept „prea multe postări”: un canal care ar fi dat de ea stătea oprit 24 de ore, deși limita trece singură într-o oră. Nu s-a întâmplat încă la o postare; am văzut-o citind codul. | Fiecare fel de oprire are pauza lui: limita pe oră, 2 ore; prea multe postări, 24; bănuiala de spam, 72. | automat: test în `kids_check` |
| 10.22 | „Care e contrariul?” în engleză avea o greșeală urâtă de sunet. Pe 26 decembrie era reparat și verificat, dar l-am ținut pe ramură cât scriam raportul. Sesiunea s-a întrerupt, iar pe 28 decembrie robotul a postat varianta stricată. La fel, opt filme au ieșit fără ceasul de ghicit, gata și el din 26, deși proprietarului îi trimisesem clipul cu ceas și îi spusesem ziua în care iese așa. | Robotul postează ce e pe `main`. O reparație sau o îmbunătățire verificată se unește în `main` imediat, înaintea studiului, a raportului și a oricărei alte treburi. Proprietarului îi spun o zi de ieșire doar pentru ce e deja pe `main`. | automat: `kids_coada` începe cu „NEPUBLICAT” cât timp ceva de care ține postarea e doar pe ramură |
| 10.23 | Același film, urcat pe contul RO și pe cel EN, cu altă voce, dar cu aceeași imagine. A doua limbă a fost tratată ca o copie: pe Facebook, 1 din 18 a trecut de 50 de vizualizări, față de 18 din 19 la cele ieșite primele; pe Instagram, niciuna din 18 n-a trecut de 300, față de 9 din 18. Zece zile am lucrat la filme pe care jumătate din conturi nu le-au arătat nimănui. | Fiecare cont primește episodul lui: același joc, alte forme, culori sau animale. Fișierul nu se schimbă pe ascuns ca să pară altul. | automat: `kids_coada` scrie „a doua copie”, `kids_report` compară zilnic cele două |
| 10.24 | Verificările, coperțile și lista de vorbe presupuneau că orice film există și în română, și în engleză. Primul episod făcut pentru un singur cont le-ar fi oprit pe toate. | Limbile unui film se iau din `kids_film.limbi`, nu se scriu de mână în fiecare loc. | automat: `kids_check` compară limbile textelor, ale fișierelor, ale sondajului și ale scrisului |
| 10.25 | Când nu mai era niciun film nou, robotul urca din nou, după 24 de ore, un film identic, doar cu alt titlu. Regula Instagram spune că din două clipuri identice e recomandat doar originalul, iar a doua noastră copie face 155 de vizualizări, față de 230. | Un film identic nu se urcă a doua oară pe același cont. Golul îl umple episodul automat, de fiecare dată cu alte animale; dacă nici el nu se poate, nu se postează nimic. | automat: `kids_check` (`RELUARI_PE_ZI` e 0) |
| 10.26 | Proba de pe GitHub s-a terminat cu verde, deși episodul nou căzuse: robotul trecuse pe tăcute la varianta veche. Fără citit jurnalul, seara ar fi ieșit iar episodul vechi. | La probă, prima cădere oprește tot. La postarea adevărată rezerva rămâne, dar căderea apare pe pagina rulării și în raportul zilnic. După fiecare probă se citește jurnalul, nu doar culoarea. | **automat**: `kids_check` (`episod_automat`); `kids_report.automate` |
| 10.27 | Pe 30 dec., la 20:23, robotul avea voie pe toate cele șase conturi, dar a venit rândul clipului lung de pe YouTube, care umplea singur toată rularea. Instagram și Facebook au rămas goale până la următoarea pornire, peste cinci ore și jumătate; o seară pierdută pe fiecare cont. Fusese scris când porneam din sfert în sfert de oră, iar GitHub pornește acum de 3–5 ori pe zi. | Ce iese doar pe o platformă vine pe lângă celelalte, în aceeași rulare, niciodată în locul lor (`kids_autopost.imparte`): clipul lung ia doar locul Shorts-ului, într-o singură limbă pe rulare, ca să încapă în cele 80 de minute. Episodul scurt se face și pleacă primul. | automat: `kids_check` (planul cu clipul lung, cu film nou și fără) |
| 10.28 | Pe 31 decembrie seara, mașina GitHub a mers de trei ori mai încet: prima imagine 3D a trecut de limita de 30 de secunde, robotul a renunțat la episodul nou, iar pe EN a ieșit emisiunea veche. A ținut 70 de minute din 80; cu două limbi, pornirea ar fi fost oprită și nu s-ar fi postat nimic. | O randare are voie patru minute pentru prima imagine. Un episod căzut se mai încearcă o dată, apoi numai limba lui trece la varianta veche. Robotul știe cât timp mai are (`studio/kids_timp.py`): ce e gata pleacă, restul rămâne pentru pornirea următoare. | **automat**: `kids_check` (o limbă care cade mereu, una care cade o dată, o mașină înceată, o randare fără sfârșit, limita din `remotion.config.ts`) |

## 11. Studiul și cifrele

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 11.1 | Cifrele din prima oră mint: 26% „treceau mai departe”, apoi au ajuns la 38,5%. | Concluziile se trag după 24–48 de ore. | — |
| 11.2 | „Întrebarea aduce de 2,6 ori mai multe aprecieri”, dintr-un singur cont. Pe 14 conturi: 1,02. | O regulă cere cel puțin 10 conturi, fiecare comparat cu el însuși. | — |
| 11.3 | „Toate cele 13 surse verificate”, când fuseseră trei. | Se scrie exact ce s-a verificat. | la raport |
| 11.4 | Limita Meta atinsă la jumătatea studiului. | Oprire la 65%, loturi la o oră distanță. | automat: `kids_study` |
| 11.5 | Pagini care refuză programele (Cloudflare, 403, 429). | Nu se ocolesc: altă sursă. | — |
| 11.6 | Nume de cont ghicite. | Întâi se caută contul, apoi se cere. | automat: „negăsit” în raport |
| 11.7 | O unealtă care număra ca reușite și analizele căzute. | Se numără doar ce are rezultat. | în cod |
| 11.8 | Numele altor conturi într-un jurnal public. | În depozit intră doar concluzii adunate. | înainte de commit |
| 11.9 | În aceeași seară am schimbat patru lucruri deodată (titlul mare, sondajul, „doar în Reels”, trei postări la 5 minute). Cele cinci postări s-au oprit la cel mult 170 de vizualizări, după trei filme cu peste 1.000, și nu se mai putea spune care a stricat. | Se schimbă un singur lucru o dată. Ce se îndoiește de el se probează pe jumătate din postări: același film, cu el într-o limbă și fără el în cealaltă, pe rând. | automat: `kids_film.cu_titlu` împarte, `kids_report` compară |
| 11.10 | Două conturi de glume erau socotite lecții, pentru un „colors” și un „name” din semnătura fiecărei postări: contul din mijloc ieșea cu 131 de urmăritori la mia de aprecieri în loc de 230. | O lecție cere cel puțin două cuvinte diferite din listă. | automat: `kids_creators.fel`, test în `kids_check` |
| 11.11 | În timpul probei titlului am pus lecția pe nume tocmai în postările fără titlu, chiar de Crăciun. Mediana „fără titlu” a urcat la 50%, deci titlul părea mai bun; fără cele trei postări era egalitate (44,5% și 45%). | Cât ține o probă, orice altă schimbare intră în ambele brațe deodată sau așteaptă. La citire se numără separat zilele de sărbătoare. | la fiecare probă: se scrie ce altceva s-a schimbat între timp |
| 11.12 | „Același film merge mult mai bine pe contul RO”, apoi trei explicații căutate în voce, în public și în concurență. De fapt, RO postase primul la nouă din zece filme; la al zecelea a postat primul EN, și a câștigat EN. | Înainte să dau vina pe cont, oră, voce sau titlu, verific ordinea în care au ieșit clipurile. Primele copii se compară numai între ele. | automat: rândul „același film pe ambele conturi” din `kids_report` |

## 12. Codul și calculatorul

| Nr. | Ce s-a întâmplat și de ce | Regula | Verificare |
|---|---|---|---|
| 12.1 | `json.dumps` și prettier au rescris fișiere întregi. | Regulile și codul se schimbă ca text, doar unde e nevoie. | `git diff --stat` |
| 12.2 | O înlocuire din script care nu găsea textul lăsa totul nesalvat. | Fiecare înlocuire are `assert`; se salvează numai dacă trec toate. | automat |
| 12.3 | O variabilă din buclă ascundea funcția `n`. | pyflakes după fiecare schimbare. | automat |
| 12.4 | Ordinea argumentelor încurcată (`torus(R, r)`, `deasupra(film, limbă, tip, f, im)`). | Se citește semnătura înainte. | — |
| 12.5 | Whisper nu poate citi fișiere pe Python 3.13. | Sunetul i se dă ca numere, prin ffmpeg. | — |
| 12.6 | Calculatorul din cloud repornește și pierde ce rula. | Munca bună ajunge pe ramură cât mai des. | — |
| 12.7 | Prea multe lucruri grele deodată: toate mergeau de cinci ori mai încet. | Cel mult trei randări mici sau o singură voce. | — |
| 12.8 | Comenzi lungi care țineau totul pe loc. | În fundal, pe bucăți. | — |
| 12.9 | Pe Mac, `$nume?` oprea asistentul. | `${nume}`, probat cu bash 3.2. | — |
| 12.10 | Pachete nepotrivite între ele sau prea noi. | Versiuni fixate, vechi de cel puțin două săptămâni. | — |
| 12.11 | Whisper mare și trei randări Blender, pornite deodată, au oprit calculatorul (memoria). | Ascultarea cu Whisper mare rulează singură. | — |
| 12.12 | O unealtă copiată cu `sed` a rămas fără linia în care era definită o variabilă. | După o copiere: pyflakes sau `bash -n`, apoi o probă de un cadru. | — |
| 12.13 | Disc plin a doua oară (prima: 3.11): cadrele filmelor vechi și clipurile de studiu ocupaseră tot, iar o citire a creatorilor și un montaj au rămas tăiate la jumătate. | Cadrele unui film se scot după ce filmul e postat; o descărcare criptată se scoate după ce e deschisă. | automat: `kids_film_check` și uneltele de descărcare se opresc sub 2 GB liberi |
| 12.14 | O listă de cadre amestecată (interval și virgule) a oprit pe tăcute două din trei randări de probă. | Lista de cadre e fie un interval, fie numere cu virgulă. După o probă se numără cadrele ieșite. | — |
| 12.15 | Locul unui personaj era dat uneori ca text („cap”), alteori ca punct. Compararea textului cu un punct a oprit scena. | Întâi se verifică felul valorii (`isinstance(x, str)`), apoi se compară. | — |
| 12.16 | O treabă lăsată în fundal se oprea singură la jumătate de oră: vocile în română rămâneau neterminate. | Orice treabă lungă din fundal primește timpul ei maxim la pornire. | — |
| 12.17 | Whisper se oprea cu eroare când primea drumul spre fișier. | I se dă sunetul deja citit, la 16 kHz, un singur canal. | — |
| 12.18 | Clipurile descărcate la studiu au umplut discul, iar câteva citiri s-au salvat goale. | Înainte de un studiu se vede cât loc mai e, iar clipurile privite nu se țin. O citire goală nu se socotește. | — |
| 12.19 | Pe o mașină nouă lipsea `fluidsynth`, deci muzica filmului nu se putea face, iar lipsa s-a văzut abia la montaj. | Uneltele de sunet se instalează la pasul 0 (`docs/STRATEG.md`), împreună cu celelalte. | pasul 0 |
| 12.20 | Tăria sunetului nu s-a putut măsura pe GitHub: acolo e ffmpeg 8, care mai scrie două rânduri după rezultat, iar aici e ffmpeg 6. Programul citea tot până la capăt. | Din ce scrie un program se ia doar bucata căutată, nu „tot ce urmează”. Ce rulează pe GitHub se probează acolo, cu `proba=1`, înainte de prima postare. | **automat**: `kids_check` (`kids_tarie.masurat`) |
| 12.21 | Verificarea frunzelor (2.114) avea cifrele camerei copiate de mână. Când camera s-a mutat, ar fi verificat liniștită un plan care nu mai există. | O verificare citește cifrele din scena ei (`CineFace3D.PLANURI`), niciodată o copie. | în cod: `remotion/scripts/pajiste.mjs` |

## 13. Lucrul cu proprietarul

| Nr. | Ce s-a întâmplat | Regula |
|---|---|---|
| 13.1 | Mai multe clipuri începute deodată. | Unul singur: gata, arătat, postat, apoi următorul. |
| 13.2 | Răspunsuri în engleză, lungi. | În română, scurt; pașii numerotați, de pe ecranul la care se află. |
| 13.3 | O listă trimisă la mijlocul lucrului nu a ajuns. | Ce trebuie să știe e în mesajul final. |
| 13.4 | Riscul ca parole sau coduri să ajungă în chat. | Nu se cer și nu se primesc niciodată. |
| 13.5 | Am continuat probe după „Stop”. | „Stop” oprește tot ce nu a fost cerut. |
| 13.6 | La o întrebare de confirmare am dat explicații. | Întâi „da” sau „nu”, apoi treaba. |
| 13.7 | Clipuri postate fără să fie văzute. | Filmul nou i se trimite înainte de postare. |
| 13.8 | Nimic de văzut după ore de lucru. | O imagine sau un clip la fiecare etapă. |
| 13.9 | I-am spus că filmul 21 iese pe 28 decembrie; coada îl scotea pe 26. | Data unei postări se citește din coadă, după ce filmul e trecut în listă: `python -m studio.kids_coada`. |
| 13.10 | I-am spus că postarea de la 20:00 n-a pornit; ieșise deja, cu 51 de minute mai devreme. | Ce s-a postat se citește din `state/kids_posts.json` de pe `main`, chiar înainte de mesaj. |
| 13.11 | I-am spus proprietarului că studiul zilnic putea opri o postare 24 de ore. Era o presupunere: o probă pornită câteva minute mai târziu a arătat că cifrele postărilor se citesc normal și cu limita aceea plină. | Ce nu e verificat se spune ca presupunere sau se verifică întâi. O probă de cinci minute vine înaintea frazei, nu după ea. Repetată pe 26 dec., de trei ori: am dat vina pe voce pentru un cuvânt care se auzea urât (de vină erau tobele), pe cât de repede începe jocul pentru un film care ieșise într-o seară proastă și am scris că un clip „a sărit cel mai tare”, deși altele săriseră mai mult. Un „pentru că” sau un „cel mai” se scrie doar după ce cifrele au fost puse una lângă alta. |
| 13.12 | I-am spus proprietarului de două ori că un clip iese „în jur de 19:00”. GitHub n-a pornit robotul unsprezece ore, iar clipul a ieșit abia a doua zi, dimineața. | O oră de postare se spune mereu cu „dacă robotul pornește la timp”, iar mesajul următor începe cu ce a ieșit de fapt. | la fiecare mesaj cu ore |
| 13.13 | După o postare ieșită mai devreme (14:12), calendarul arăta încă una pe același cont la 16:02, deși paza cere 2,5 ore între ele. Proprietarul ar fi primit o oră la care robotul nu are voie să posteze. | Ora următoarei postări se socotește de la ultima ieșită, nu doar după orele bune. | **automat**: `kids_check` (`check_coada`) |
