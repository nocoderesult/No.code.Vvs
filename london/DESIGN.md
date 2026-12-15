# Designul meniului: ce am luat și de unde

Cererea: un meniu unic, frumos, elegant și ușor de folosit. Am citit studii despre meniuri,
ghiduri de design și meniurile digitale folosite deja de restaurante, și am păstrat doar ce e dovedit.

## Ideea: o carte de bar

Meniul se citește ca o carte veche de bar:

- **pagina de titlu**: salutul după ora din zi și masa ta;
- **cuprinsul**: toate cele 10 capitole dintr-o privire;
- **capitolele**: numerotate cu cifre romane (I–X), fiecare cu o poză înrămată;
- **subsolul**: ce cere legea, spus pe scurt.

Pozele produselor sunt **rotunde, cu inel auriu**, ca sigla London. Poze mari apar doar la
recomandările casei și la începutul fiecărui capitol, acolo unde arată bine.

**Tema se schimbă la apus.** Ziua meniul e pe hârtie crem. După apusul soarelui la Salonta trece
pe lemn închis și auriu. Ora apusului se calculează pentru fiecare zi, iar trecerea se face lin,
chiar dacă meniul e deschis pe masă. Butonul soare/lună schimbă tema pentru vizita respectivă.
Dacă telefonul e pus pe modul întunecat, meniul rămâne pe seară.

## Ce am luat de la fiecare sursă

| Problema | Ce spune sursa | Ce am făcut |
|---|---|---|
| Oamenii nu văd toate secțiunile | Pe meniurile QR, clienții ratează categorii întregi (QSR Magazine). Bara de navigare lipită sus ajută dacă e scurtă și clară (Smashing Magazine). | Cuprins sus, cu numărul de produse. Bara cu categorii rămâne lipită și arată capitolul curent. |
| Scrisul mic | Scrisul prea mic e lucrul cel mai deranjant la meniurile QR pentru 26% dintre clienți (Toast). | Textul are 16 px, numele produselor 22–23 px, prețurile 17 px. |
| Prețul | Meniurile cu prețul scris doar ca număr, fără monedă, au adus încasări mai mari (studiu Cornell). | Prețul e doar numărul, aliniat la dreapta. „Prețurile sunt în lei, cu TVA” apare o dată în cuprins și o dată în subsol. |
| Pozele | Pozele ajută la produsele cunoscute, dar o poză slabă strică impresia (Universitatea Durham). Culorile vii fac mâncarea să pară mai gustoasă (Ohio State). | Pozele sunt decupate din meniul tipărit. În listă sunt mici și rotunde, iar marginile decupajului nu se văd. |
| Tema întunecată | Nu e mai ușor de citit pentru toată lumea (de exemplu, pentru cine are astigmatism), iar în soare se vede greu (BOIA, Smashing Magazine). | Ziua crem, seara întunecat, plus buton de schimbare. |
| Contrastul | Ghidurile WCAG AA cer cel puțin 4,5:1 pentru text. | Verificat: textul principal are 15:1 ziua și 17:1 seara, cel secundar 6,3:1 și 7,5:1. |
| Viteza | Pozele WebP la mărimea potrivită și dimensiunile scrise în pagină evită încărcarea lentă și săriturile de text (web.dev, Flipdish). | Pozele rotunde au 192 px (5 KB în medie) și se încarcă doar când ajung pe ecran. Pagina nu încarcă nimic de pe alte site-uri. |
| Legea | Ordinul ANPC 201/2022 cere cantitatea (g sau ml) și alergenii la fiecare produs. Alergenii sunt cei 14 din Regulamentul UE 1169/2011 (Calo, Vite Une Table, Menisto). | `menu.js` are câmpurile `q` (cantitatea) și `al` (alergenii), care apar în fișa produsului. Până se completează, fișa spune „îi afli de la ospătar”. Cu `?verifica=1` vezi câte lipsesc. |
| Servirea | Aplicațiile de plată la masă (sunday, me&u) merg direct din pagină, fără nimic de instalat. | Tot din pagină: „Cheamă ospătarul”, „Cere nota” și comanda direct din fișa produsului. |
| Stilul | Hotelurile și restaurantele bune folosesc puține elemente, un titlu cu serife și text simplu (Paige Madden, Restaurant Branding by Nice). | Titluri Cormorant Garamond, text Inter, cifre Cinzel. Auriul e singura culoare de accent. |

## Ce trebuie să dea localul

- **Cantitatea** (ml sau g) pentru fiecare produs. Ex. `q: "300 ml"`.
- **Alergenii** pentru fiecare produs, din cei 14. Ex. `al: ["lapte"]`. Lista goală, `al: []`, înseamnă fără alergeni majori.
- Prețul la dublu espresso, porția la spirtoase (40 sau 50 ml) și prețurile la gustări.
- Linkul direct de recenzie Google.

## Surse

- Toast, sondaj despre meniurile QR: https://pos.toasttab.com/blog/on-the-line/qr-code-menu-insights
- QSR Magazine, de ce meniul QR poate pierde bani: https://www.qsrmagazine.com/story/why-your-restaurants-qr-code-menu-might-be-losing-you-money/
- Smashing Magazine, meniuri lipite sus: https://www.smashingmagazine.com/2023/05/sticky-menus-ux-guidelines/
- Smashing Magazine, teme întunecate accesibile: https://www.smashingmagazine.com/2025/04/inclusive-dark-mode-designing-accessible-dark-themes/
- BOIA, tema întunecată și lizibilitatea: https://www.boia.org/blog/dark-mode-can-improve-text-readability-but-not-for-everyone
- Cornell, formatul prețului în meniu: https://ecommons.cornell.edu/server/api/core/bitstreams/b93cf159-e20c-4b62-80d3-a1580fbe1a05/content
- Universitatea Durham, pozele din meniu: https://dro.dur.ac.uk/20819
- Ohio State, culoarea din pozele cu mâncare: https://news.osu.edu/how-color-in-photos-can-make-food-look-tastier/
- Calo, legislația ANPC pentru restaurante: https://calo.ro/blog/legislatie-anpc-restaurante
- Vite Une Table, alergenii în meniu: https://viteunetable.com/ro/alergeni-meniu-restaurant
- Menisto, meniul digital și alergenii: https://menisto.com/BlogPost/meniu-digital-alergeni-valori-nutritionale-restaurant
- web.dev, formatul pozelor: https://web.dev/choose-the-right-image-format
- Flipdish, viteza site-urilor de restaurant: https://www.flipdish.com/resources/blog/restaurant-website-speed-optimisation
- Paige Madden, tendințe în site-urile de ospitalitate: https://www.paigemaddendesign.com/blog/trends-in-hospitality-website-design
- Restaurant Branding by Nice, tendințe 2026: https://restaurantbrandingbynice.com/2026-restaurant-design-trends/
- sunday, comandă și plată la masă: https://sundayapp.com/order-and-pay-at-the-same-time/
