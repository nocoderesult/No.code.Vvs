#!/bin/bash
# Pașii făcuți o singură dată: din filmările brute ies cadrele, traseul tigăii și decupajele de care are nevoie filmul.
# Filmările stau în $BAZA/filme/NUMĂR.mp4 (numerele sunt în SURSE.md), modelele în $BAZA/sam/, iar LUCRU=$BAZA/lucru.
# Pornește din folderul ăsta: LUCRU=… POZE=… FONT_ANYBODY=… bash toate.sh
set -e
export PYTHONPATH="$PWD/..:$PWD"; mkdir -p "$LUCRU" "$LUCRU/../probe"
e() { python3 extrage.py "$@"; }

# tigaia: cadrele, marginea ei în partea liniștită și în foc
e foc 34129124 null 0 330 1080 1920; e foc_lin 34129124 null 384 150 1080 1920
python3 tigaie.py; python3 elipsa.py; python3 urma.py; python3 urma2.py
python3 -c "import json,os; L=os.environ['LUCRU']; V=json.load(open(L+'/foc_unice.json')); json.dump([i for i in V if 28<=i<=128],open(L+'/foc_a.json','w')); json.dump([i for i in V if i>=131],open(L+'/foc_b.json','w'))"
python3 extrage_lista.py calm_hd 34129124 1350 2400 402,404,406,409,411,414
python3 extrage_lista.py foc_a 34129124 1350 2400 "$LUCRU/foc_a.json"; python3 extrage_lista.py foc_b 34129124 1350 2400 "$LUCRU/foc_b.json"
python3 extrage_lista.py foc_c 34129124 1350 2400 "$(python3 -c "print(','.join(str(int(131.25+2.3976*k)) for k in range(45,104)))")"

# cuțitul, burgerul întors, burgerul cu ketchup, chifla; flăcări, scântei și fum
e taie 8879531 "crop=1200:1440:1350:0" 0 70 1200 1440; e cutit 8879541 null 0 200 1080 2049
e flip 37296040 null 84 110 1920 1080; e flip_hd 37296040 null 104 58 2560 1440
e sos 8879542 "crop=2160:3408:0:600" 128 66 1242 1960; e turn 8879542 "crop=2160:2996:0:1100" 188 185 1188 1648
e fl84 52284 null 40 130 720 1280; e fl85 52285 null 60 130 720 1280; e scantei 3463 null 20 200 720 1280; e fum62 1962 null 60 150 960 540

# decupajele: BiRefNet pentru burger, SAM 2.1 pentru mână și chiflă (merg pe procesor, cam 10 secunde pe cadru)
python3 decupeaza.py flip 21 75; python3 mana.py 104 156
python3 -c "import numpy as np,os; L=os.environ['LUCRU']; n=np.load(L+'/turn.npy',mmap_mode='r').shape[:3]; np.lib.format.open_memmap(L+'/turn_m.npy','w+',np.uint8,n).flush()"
python3 chifla.py 1 0

# de aici, pregătirile din folderul filmului
cd ..; python3 pregatire_foc.py; python3 pregatire_flip.py 168 240; python3 pregatire_chifla.py; python3 inele.py tai culoare sos run capac
