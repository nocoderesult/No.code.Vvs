#!/bin/bash
# Tot drumul, de la filmarea terminalului la mp4.  fa_clipul.sh NUMELE_FILMĂRII TABELUL_DE_VITEZE
# Înainte: filmeaza.sh NUME "Fă-mi o reclamă. Haine de sport, vin luni." și inregistrare.py NUME, ca să vezi momentele importante.
set -e
cd "$(dirname "$0")"; A=$(cd ../magazin && pwd); PY=$(python3 -c "import json;print(json.load(open('$A/unelte/cale.json'))['py'])"); IES=../iesire; mkdir -p $IES
VO=$(python3 -c "import json;print(json.load(open('$A/unelte/cale.json'))['voce'])")
[ -f .lucru/voce.json ] || { mkdir -p .lucru; for k in 0 1 2 3 4 5 6 7 8 9; do $VO "$A/unelte/voce.py" spune replici.json $k; done; $PY "$A/unelte/voce.py" asculta replici.json; }   # povestitorul
python3 inregistrare.py "$1" "$2"                                   # terminalul + viteza la care e redat
(cd "$A" && $PY ../film/curata.py filmari/1.mp4 7.9 .lucru/inainte) # „Înainte” și mijlocul peretelui, fără marca de pe haine
$PY perete.py 104                                                   # peretele de filmări
$PY pregateste.py "$A"                                              # unda vocii și barele muzicii
(cd "$A" && $PY ../film/straturi.py && node ../film/straturi.cjs)   # reclama, desfăcută pe straturi
$PY mixaj.py "$A" $IES/film.wav
rm -rf $IES/cadre; node randeaza.cjs $IES/cadre 3 && $PY lipeste.py $IES/cadre
ffmpeg -y -v error -framerate 30 -i $IES/cadre/%05d.jpg -i $IES/film.wav -vf "scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset slow -crf 16 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest $IES/un-singur-mesaj.mp4
(cd "$A" && node ../film/locuri.cjs)                                # unde stau textele reclamei
node texte.cjs $IES/montaj.json && $PY ../../../verifica.py $IES/un-singur-mesaj.mp4 $IES/montaj.json - $IES/foi/          # verificarea
