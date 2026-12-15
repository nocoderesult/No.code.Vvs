/* Meniul London Coffee Pub, transcris din cele 13 pagini tipărite (dec. 2026).
   p = preț în lei; v = variante [nume, preț]; t = replica scurtă de pe meniul tipărit;
   img = poza din img/ (decupată din meniul tipărit); nota = de verificat cu proprietarul.
   q = cantitatea, cum o spune localul: "30 ml", "0,33 l", "150 g" (lipsește încă, o dă proprietarul);
   al = alergenii, cu cheile: gluten, crustacee, oua, peste, arahide, soia, lapte, nuci, telina, mustar,
        susan, sulfiti, lupin, moluste. Ex.: al: ["lapte"]; al: [] = fără alergeni majori. Lipsesc încă.
   Ordinul ANPC 201/2022 cere cantitatea și alergenii la fiecare produs; până se completează, meniul spune
   „îi afli de la ospătar”. Cu ?verifica=1 în adresă vezi câte lipsesc.
   La categorii: img = poza de deschidere, stil = "mic" (răcoritoare: o linie pe marcă) sau "grupuri" (spirtoase: liste de text). */
window.LONDON_MENU = {
  local: "London Coffee Pub",
  oras: "Salonta",
  /* recomandările casei, după ora din zi (proprietarul le poate schimba) */
  recomandari: {
    dimineata: ["Cappuccino", "Latte", "Ice coffee", "Ceai de ghimbir și lămâie", "Limonadă cu sirop"],
    zi: ["Ice coffee", "Frappé", "Limonadă cu sirop", "Hugo", "Strawberry Mojito"],
    seara: ["Hugo", "Aperol Spritz", "Gin Tonic", "Mojito", "Strawberry Mojito"]
  },
  categorii: [
    { id: "cafea", titlu: "Cafea", sub: "Boabe atent selectate, preparate cu grijă.", img: "bn-cafea", tab: "macchiato", produse: [
      { n: "Espresso", d: "Intens, autentic, cu gust puternic și aromă bogată.", p: 10, img: "espresso" },
      { n: "Dublu espresso", d: "Intens, aromat, pentru un plus de energie.", p: 20, img: "dublu", nota: "De confirmat: 20 lei, față de 10 lei espresso simplu." },
      { n: "Cappuccino", d: "Echilibrul perfect între espresso, lapte fierbinte și un strat fin de spumă.", p: 11, img: "cappdeco" },
      { n: "Macchiato", d: "Espresso cu o notă de lapte, pentru un gust intens și catifelat.", p: 11, img: "macchiato" },
      { n: "Latte", d: "Cremos, delicat, perfect pentru orice moment.", p: 12, v: [["cu sirop", 16]], img: "latte" },
      { n: "Ice coffee", d: "Răcoritor, cu gust intens de cafea.", p: 12, v: [["cu sirop", 16]], img: "icecoffee" },
      { n: "Frappé", d: "Rece, cremos și plin de savoare.", p: 15, v: [["cu sirop", 18]], img: "frappe" },
      { n: "Cafea decofeinizată", d: "Aromă autentică, fără cofeină.", p: 10, img: "decaf" },
      { n: "Cappuccino decofeinizat", d: "Toată savoarea, fără cofeină.", p: 11, img: "cappuccino" }
    ], extra: { titlu: "Siropuri pentru cafea", text: "Alege aroma care ți se potrivește și dă un nou gust cafelei tale preferate.", lista: ["Caramel", "Caramel sărat", "Vanilie", "Tiramisu", "Cocos", "Cookie", "Pumpkin Spice", "Lavandă", "Scorțișoară"] } },

    { id: "ceai", titlu: "Ceaiuri", sub: "Gust natural, momente relaxante.", img: "bn-ceai", tab: "ceai-padure", produse: [
      { n: "Ceai verde", d: "Proaspăt și delicat, cu note fine.", p: 10, img: "ceai-verde" },
      { n: "Ceai de mentă", d: "Răcoritor și aromat, perfect pentru orice moment al zilei.", p: 10, img: "ceai-menta" },
      { n: "Ceai de fructe de pădure", d: "Un amestec de fructe, cu gust intens și parfumat.", p: 10, img: "ceai-padure" },
      { n: "Ceai de fructe de pădure aromate", d: "Arome fine și o notă dulce-acrișoară.", p: 10, img: "ceai-padure2" },
      { n: "Ceai de ghimbir și lămâie", d: "Revigorant și încălzitor, plin de energie.", p: 10, img: "ceai-ghimbir" },
      { n: "Ceai de portocale", d: "Aromat, cu note citrice.", p: 10, img: "ceai-portocale" },
      { n: "Ceai de mușețel", d: "Blând și liniștitor, pentru momente de relaxare.", p: 10, img: "ceai-musetel" }
    ] },

    { id: "limonada", titlu: "Limonadă", sub: "Răcoritoare, fresh și plină de gust.", img: "bn-limonada", tab: "limonada-sirop", produse: [
      { n: "Limonadă simplă", d: "Răcoritoare, fresh și plină de gust, combinația perfectă pentru orice moment.", p: 15, img: "limonada" },
      { n: "Limonadă cu sirop", d: "Alege aroma preferată: căpșuni, mango, fructul pasiunii, kiwi sau zmeură.", p: 18, img: "limonada-sirop" }
    ] },

    { id: "cocktail", titlu: "Cocktailuri", sub: "Story în fiecare pahar.", alcool: true, img: "bn-cocktail", tab: "hugo", produse: [
      { n: "Hugo", t: "Lejer, proaspăt, irezistibil.", d: "Un cocktail fresh și elegant, cu prosecco, sirop de soc, mentă și lime. Răcoritor, floral și perfect pentru serile calde.", p: 20, img: "hugo" },
      { n: "Gin Tonic", t: "Clasicul care nu se demodează.", d: "Un clasic atemporal, cu gin premium, apă tonică și o notă citrică. Simplu, rafinat și plin de caracter.", p: 20, img: "gintonic" },
      { n: "Aperol Spritz", t: "Soare într-un pahar.", d: "Aperitivul italian preferat, cu Aperol, prosecco și apă tonică. Ușor amar și răcoritor, perfect pentru momente de relaxare.", p: 20, img: "aperol" },
      { n: "Cuba Libre", t: "Energie bună, oricând.", d: "Un cocktail plin de energie, cu rom, cola și lime. Gust intens și echilibru perfect.", p: 18, img: "cubalibre" },
      { n: "Mojito", t: "Fresh, plin de viață și mereu la modă.", d: "Un mix fresh de rom, mentă proaspătă, lime, zahăr și apă minerală. Răcoritor și revigorant.", p: 18, img: "mojito" },
      { n: "Sex on the Beach", t: "Fructat, jucăuș, de neuitat.", d: "Vodcă, piersică, suc de portocale și suc de merișoare. Dulce, răcoritor, perfect pentru o seară distractivă.", p: 20, img: "sotb" },
      { n: "Piña Colada", t: "O escapadă tropicală în fiecare pahar.", d: "Rom, piure de ananas și cremă de cocos. Catifelat, dulce și exotic, te poartă direct în vacanță.", p: 20, img: "pinacolada" },
      { n: "Kamikaze (shot)", t: "Rapid, intens, legendar.", d: "Un shot clasic, intens și răcoritor, cu vodcă, triple sec și suc de lime. Mic, dar cu mare efect.", p: 9, img: "kamikaze" }
    ] },

    { id: "faraalcool", titlu: "Mocktailuri", sub: "Cocktailuri fără alcool. Gusturi tropicale, momente autentice.", img: "bn-faraalcool", tab: "smojito", produse: [
      { n: "Virgin Sunrise", d: "Un cocktail răcoritor cu suc de portocale, suc de ananas și grenadină.", p: 20, img: "vsunrise" },
      { n: "Strawberry Mojito", d: "O combinație revigorantă de căpșuni proaspete, lime, mentă și apă minerală.", p: 20, img: "smojito" },
      { n: "Blue Lagoon", d: "Gust fresh de citrice, suc de lămâie și sirop de blue curaçao (fără alcool).", p: 20, img: "bluelagoon" },
      { n: "Virgin Mojito", d: "Varianta fără alcool a clasicului mojito, cu lime, mentă proaspătă și apă minerală.", p: 20, img: "vmojito" },
      { n: "Purple Dream", d: "Un cocktail special cu gust de fructe de pădure, lime și note florale.", p: 20, img: "purpledream" },
      { n: "Blue Coconut", d: "Un cocktail tropical cu gust de cocos, ananas și citrice.", p: 20, img: "bluecoconut" },
      { n: "Virgin Piña Colada", d: "O combinație delicioasă de suc de ananas, cremă de cocos și gheață.", p: 20, img: "vpina" }
    ] },

    { id: "bere", titlu: "Bere", sub: "Berea potrivită pentru fiecare moment.", alcool: true, img: "bn-bere", tab: "bere-pint", produse: [
      { n: "Amstel 0,3 l", d: "Proaspătă și echilibrată, cu gust lejer și un final răcoritor.", p: 9, img: "bere-amstel" },
      { n: "Amstel halbă", d: "O porție generoasă, perfectă pentru serile relaxate.", p: 12, img: "bere-halba" },
      { n: "Amstel la țap", d: "Servită rece, cu un gust plăcut și echilibrat.", p: 10, img: "bere-tap" },
      { n: "Heineken", d: "Un lager blond cu gust proaspăt, note discrete de malț și un final curat.", p: 12, img: "bere-heineken" },
      { n: "Birra Moretti", d: "Stil italian, gust rotund și echilibrat, pentru momente savurate fără grabă.", p: 10, img: "bere-moretti" },
      { n: "Corona", d: "Bere blondă, cu note fine și un caracter ușor, perfectă pentru vibe-ul de vacanță.", p: 14, img: "bere-corona" },
      { n: "Ciuc", d: "Bere românească, răcoritoare și echilibrată.", p: 11, img: "bere-ciuc" },
      { n: "Strongbow Red", d: "Cidru cu aromă fructată de mere roșii, dulce-acrișor și răcoritor.", p: 12, img: "bere-strongbow" }
    ] },

    { id: "vin", titlu: "Vinuri", sub: "Selecția noastră, la sticlă și la pahar.", alcool: true, img: "bn-vin", tab: "vin-pahar", produse: [
      { n: "Vin alb la pahar", d: "Un pahar de 200 ml.", p: 12, img: "vin-pahar" },
      { n: "Hellburg Demisec Alb", d: "Echilibrat, cu arome fine. Sticlă.", p: 80, img: "vin-demisec" },
      { n: "Hellburg Sec Alb", d: "Elegant, note proaspete. Sticlă.", p: 80, img: "vin-sec" },
      { n: "Hellburg Roze Demidulce", d: "Delicat, arome fructate. Sticlă.", p: 80, img: "vin-roze" },
      { n: "Hellburg Frizi", d: "Spumant fresh. Sticlă.", p: 80, img: "vin-frizi" },
      { n: "Prosecco Zarea", d: "Bule fine, arome proaspete. Sticlă.", p: 80, v: [["la pahar", 14]], img: "vin-zarea" },
      { n: "Mionetto Orange", d: "Prosecco vibrant, note fructate. Sticlă.", p: 90, v: [["la pahar", 22]], img: "vin-mionetto" },
      { n: "Sole Chardonnay", d: "Vin alb elegant, fructat. Sticlă.", p: 150, img: "vin-sole" }
    ] },

    { id: "spirtoase", titlu: "Spirtoase", sub: "Pe porție.", alcool: true, stil: "grupuri", img: "bn-spirtoase", tab: "sp-whisky", nota: "Cantitatea unei porții e de confirmat cu localul (40 ml sau 50 ml).", grupuri: [
      { titlu: "Whisky & bourbon", img: "sp-whisky", produse: [
        { n: "Ballantine's", p: 8 }, { n: "Jim Beam", p: 10 }, { n: "Whisky JB", p: 10 }, { n: "Alexandrion", p: 12 },
        { n: "Jack Daniel's", p: 13 }, { n: "Brâncoveanu", p: 13 }, { n: "Jameson", p: 16 }, { n: "Chivas Regal", p: 16 },
        { n: "Jameson Black Barrel", p: 17 }, { n: "Courvoisier", p: 25, nota: "Pe meniu scrie „13 Courvoisier”." } ] },
      { titlu: "Vodcă", img: "sp-vodka", produse: [ { n: "Absolut Blue", p: 10 }, { n: "Finlandia", p: 10 } ] },
      { titlu: "Rom", img: "sp-rom", produse: [ { n: "Bacardi Blanca", p: 10 }, { n: "Bacardi Negra", p: 10 }, { n: "Captain Morgan", p: 10 },
        { n: "Captain Morgan Mango", p: 10 }, { n: "Captain Morgan White", p: 13 } ] },
      { titlu: "Aperitive & lichioruri", img: "sp-aperitiv", produse: [ { n: "Aperol", p: 8 }, { n: "Jägermeister", p: 10 }, { n: "Lichior Angeli", p: 12 },
        { n: "Unicum", p: 12 }, { n: "Disaronno", p: 13 }, { n: "Sheridan's", p: 15 } ] },
      { titlu: "Tequila", img: "sp-tequila", produse: [ { n: "Tequila Camino Blanco", p: 13 } ] },
      { titlu: "Românești", img: "sp-coniac", produse: [ { n: "Vechea Românească", p: 11 }, { n: "Jidvei", p: 13 }, { n: "Pălincă de mere", p: 20 },
        { n: "Pălincă de prune", p: 20 }, { n: "Pălincă de gutui", p: 30 } ] }
    ] },

    { id: "sucuri", titlu: "Răcoritoare", sub: "Servite reci.", stil: "mic", img: "bn-sucuri", tab: "cola", grupuri: [
      { titlu: "Coca-Cola & Sprite", produse: [ { n: "Coca-Cola", p: 10, img: "cola" }, { n: "Coca-Cola Zero", p: 10, img: "colazero" }, { n: "Coca-Cola Zero fără cofeină", p: 10, img: "colazerozero" }, { n: "Sprite", p: 10, img: "sprite" } ] },
      { titlu: "Fanta", produse: [ { n: "Fanta portocale", p: 10, img: "fanta" }, { n: "Fanta struguri", p: 10, img: "fanta-struguri" } ] },
      { titlu: "Fuze Tea", produse: [ { n: "Fuze Tea piersici", p: 13, img: "fuze-piersici" }, { n: "Fuze Tea lămâie", p: 13, img: "fuze-lamaie" } ] },
      { titlu: "Cappy", produse: [ { n: "Cappy portocale", p: 12, img: "cappy-portocale" }, { n: "Cappy piersici", p: 12, img: "cappy-piersici" }, { n: "Cappy pere", p: 12, img: "cappy-pere" }, { n: "Cappy portocale roșii", p: 12, img: "cappy-rosii" } ] },
      { titlu: "Schweppes", produse: [ { n: "Schweppes Tonic", p: 12, img: "schweppes-tonic" }, { n: "Schweppes Mandarine", p: 12, img: "schweppes-mandarine" }, { n: "Schweppes Bitter Lemon", p: 12, img: "schweppes-bitter" } ] },
      { titlu: "Energizante", produse: [ { n: "Red Bull", p: 13, img: "redbull" }, { n: "Burn", p: 11, img: "burn" } ] },
      { titlu: "Apă Dorna", produse: [ { n: "Apă plată 0,33 l", p: 9, img: "dorna-plata-mica" }, { n: "Apă minerală 0,33 l", p: 9, img: "dorna-minerala-mica" }, { n: "Apă plată 0,75 l", p: 15, img: "dorna-plata-mare" }, { n: "Apă minerală 0,75 l", p: 15, img: "dorna-minerala-mare" } ] }
    ] },

    { id: "gustari", titlu: "Gustări", sub: "Panini, sandvișuri, croissante.", img: "bn-gustari", tab: "croissant", nota: "Prețurile gustărilor nu sunt pe meniul tipărit.", produse: [
      { n: "Croissante", d: "Proaspete, alături de cafeaua ta.", img: "croissant" },
      { n: "Panini", d: "Întreabă ospătarul de sortimentul zilei.", icon: "panini" },
      { n: "Sandvișuri", d: "Întreabă ospătarul de sortimentul zilei.", icon: "sandvis" }
    ] }
  ]
};
