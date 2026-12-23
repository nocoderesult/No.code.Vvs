#!/bin/bash
# Descarcă ce nu ține repo-ul: fonturile, three.js, xterm.js și modelul care decupează omul. Se rulează o dată.
# Cere: node, python3 cu fonttools și brotli. Filmările și sunetele se iau de mână, din SURSE.md și SCENARIU.md.
set -e
A=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
ia() { (cd "$T" && f=$(npm pack "$1" --silent | tail -1) && mkdir -p "$2" && tar xzf "$f" -C "$2" --strip-components=1); }
ia @fontsource/anton@5.3.1 anton; ia @fontsource-variable/geist@5.3.1 geist; ia @fontsource/instrument-serif@5.3.1 iserif; ia @fontsource/jetbrains-mono@5.3.1 jbm
ia @xterm/xterm@5.5.0 xterm; ia @xterm/addon-unicode11@0.9.0 uni; ia three@0.188.0 three
F="$A/film/ff"; U="$A/magazin/unelte/fonturi"; mkdir -p "$F" "$U" "$A/film/xterm" "$A/unelte-grele"
cp "$T/anton/files/anton-latin-400-normal.woff2" "$F/anton.woff2"; cp "$T/anton/files/anton-latin-ext-400-normal.woff2" "$F/anton-ext.woff2"
cp "$T/geist/files/geist-latin-wght-normal.woff2" "$F/geist.woff2"; cp "$T/geist/files/geist-latin-ext-wght-normal.woff2" "$F/geist-ext.woff2"
cp "$T/iserif/files/instrument-serif-latin-400-italic.woff2" "$F/iserif-i.woff2"; cp "$T/iserif/files/instrument-serif-latin-ext-400-italic.woff2" "$F/iserif-i-ext.woff2"
cp "$F"/{anton,anton-ext,geist,geist-ext,iserif-i,iserif-i-ext}.woff2 "$U/"
cp "$T/jbm/files/jetbrains-mono-latin-500-normal.woff2" "$F/jbm.woff2"; cp "$T/jbm/files/jetbrains-mono-latin-ext-500-normal.woff2" "$F/jbm-ext.woff2"
cp "$T/jbm/files/jetbrains-mono-latin-700-normal.woff2" "$F/jbm-b.woff2"; cp "$T/jbm/files/jetbrains-mono-latin-ext-700-normal.woff2" "$F/jbm-b-ext.woff2"
cp "$T/xterm/lib/xterm.js" "$T/xterm/css/xterm.css" "$T/uni/lib/addon-unicode11.js" "$A/film/xterm/"
rm -rf "$A/unelte-grele/three"; cp -r "$T/three" "$A/unelte-grele/three"
python3 "$A/magazin/unelte/litere.py"
M="$A/unelte-grele/rvm_resnet50_fp32.onnx"; [ -f "$M" ] || curl -fL -o "$M" https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx
echo "Gata. Copiază magazin/unelte/cale.exemplu.json în cale.json și pune căile de pe calculatorul tău."
