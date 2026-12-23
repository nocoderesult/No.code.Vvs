#!/usr/bin/env bash
# Clipul 001, de la cadrele filmate la mp4. Cere: folderul cu cadrele filmate (film/filmare.cjs) și un folder de lucru.
#   PY=python bash fa_clipul.sh CADRE LUCRU
set -euo pipefail
AICI="$(cd "$(dirname "$0")" && pwd)"; RM="$AICI/../../remotion"; CADRE="$(realpath "$1")"; L="$(realpath "$2")"; PY="${PY:-python3}"; mkdir -p "$L/gol" "$L/tmp" "$L/expl"
# 1. explicația (Manim)
"$PY" "$AICI/explicatie_date.py" "$CADRE" "$L/explicatie.json"
"$PY" -c "import sys; from fontTools.ttLib import TTFont; f = TTFont(sys.argv[1]); f.flavor = None; f.save(sys.argv[2])" "$RM/node_modules/@fontsource/unbounded/files/unbounded-latin-900-normal.woff2" "$L/Unbounded-900.ttf"
DATE="$L/explicatie.json" FONT="$L/Unbounded-900.ttf" "$PY" -m manim -r 1080,1920 --fps 30 --disable_caching --progress_bar none --media_dir "$L/media" -v ERROR "$AICI/explicatie.py" Explicatie > /dev/null 2>&1
rm -f "$L"/expl/*.jpg; ffmpeg -v error -y -i "$L/media/videos/explicatie/1920p30/Explicatie.mp4" -q:v 2 "$L/expl/%04d.jpg"
# 2. montajul (Remotion) și 3. sunetul, în paralel
"$PY" "$RM/pregateste.py" "$CADRE" "$L/expl" > /dev/null
cd "$RM"; rm -rf "$L/pachet"; TMPDIR="$L/tmp" npx remotion bundle src/index.ts --out-dir "$L/pachet" --public-dir "$L/gol" --log=error; rm -rf "$L/pachet/public"; ln -s "$RM/public" "$L/pachet/public"
"$PY" "$AICI/sunet.py" "$L/sunet.wav" & SUN=$!
TMPDIR="$L/tmp" npx remotion render "$L/pachet" Cabluri "$L/imagine.mp4" --muted --crf=17 --color-space=bt709 --concurrency=4 --log=error; wait $SUN
# 4. îmbinarea: -14 LUFS, vârf sub -1 dB, AAC 256k
V=$(ffmpeg -hide_banner -nostats -i "$L/sunet.wav" -af ebur128 -f null - 2>&1 | grep -oP 'I:\s+\K-?[\d.]+' | tail -1)
G=$("$PY" -c "print(round(-14.0 - ($V), 2))")
ffmpeg -v error -y -i "$L/imagine.mp4" -i "$L/sunet.wav" -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,alimiter=limit=0.84:level=false:attack=2:release=60" -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$L/cablurile.mp4"
ls -la "$L/cablurile.mp4"
