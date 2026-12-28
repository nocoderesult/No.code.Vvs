# Sursele

Poza, filmările, melodia și sunetele nu sunt în repo: licențele lor lasă folosirea în reclame, dar nu urcarea lor brută în altă parte.

| Ce | De unde | Licența |
|---|---|---|
| Poza | [Juicy cheeseburger](https://www.foodiesfeed.com/free-food-photo/juicy-cheeseburger), Foodiesfeed | CC0; făcută cu AI, după cum scrie pe site |
| Focul din spate, stânga | [Vibrant flame tendrils](https://mixkit.co/free-stock-video/close-up-shot-of-the-vibrant-flame-tendrils-elegantly-flowing-52285/) (`spate`) | [Mixkit, gratuită](https://mixkit.co/license/#videoFree), și în reclame |
| Focul din dreapta | [Flames slowly growing](https://mixkit.co/free-stock-video/vertical-video-of-flames-slowly-growing-into-a-blazing-fire-52292/) (`sus`) | la fel |
| Focul din jurul burgerului | [Flames over a black background](https://mixkit.co/free-stock-video/mesmerizing-close-up-of-flames-over-a-black-background-52312/) (`inel`) | la fel |
| Focul de sub carne și din final | [Flames suddenly burst](https://mixkit.co/free-stock-video/flames-suddenly-burst-and-intertwine-over-a-black-background-52304/) (`izb`) | la fel |
| Fumul | [Trail of smoke](https://mixkit.co/free-stock-video/a-trail-of-smoke-rapidly-twirls-over-a-dark-background-50951/) (`abur`), [Plume of smoke](https://mixkit.co/free-stock-video/plume-of-smoke-in-lower-third-1962/) (`ceata`) | la fel |
| Melodia | „Lil Pump Type”, Arulo, [Mixkit](https://mixkit.co/free-stock-music/) (`https://assets.mixkit.co/music/410/410.mp3`) | [Mixkit, muzică gratuită](https://mixkit.co/license/#musicFree) |
| Sunetele | Mixkit, cu numerele din `film/mixaj.mjs` (`https://assets.mixkit.co/active_storage/sfx/NUMĂR/NUMĂR.wav`) | [Mixkit, gratuite](https://mixkit.co/license/#sfxFree), și în reclame |
| Restul efectelor | sintetizate de `../../skill/reclama/motor/sunet.mjs` | ale noastre |
| Literele mari | [Anton](https://fonts.google.com/specimen/Anton), pachetul `@fontsource/anton` 6.0.1, în `film/anton.json` (făcut cu `film/font.py`) | OFL 1.1, textul în `film/OFL-anton.txt` |
| three.js | [threejs.org](https://threejs.org) | MIT |

Modelele care decupează poza rulează pe calculator, fără cont și fără costuri. Toate se pot folosi comercial:

| Modelul | La ce | Licența |
|---|---|---|
| [BiRefNet lite](https://huggingface.co/onnx-community/BiRefNet_lite-ONNX) | burgerul, despărțit de fundal | MIT |
| [SAM ViT-B](https://huggingface.co/Xenova/sam-vit-base) | fiecare strat, din câteva puncte | Apache 2.0 |
| [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small) | adâncimea. Doar varianta Small e liberă pentru comerț; Base e CC BY-NC | Apache 2.0 |
| [LaMa](https://huggingface.co/Carve/LaMa-ONNX) | partea ascunsă a straturilor și masa fără burger | Apache 2.0 |
