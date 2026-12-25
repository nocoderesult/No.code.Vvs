#!/usr/bin/env bash
# Uneltele pentru vocile lui Blup într-o sesiune nouă (o dată pe sesiune, 5–15 minute la prima rulare):
#   EN: Kokoro (kokoro-onnx, Apache 2.0) + fișierele modelului, deschis cu onnx (studio/kids_kokoro.py), și nota de naturalețe UTMOS22 (MIT);
#   RO: OmniVoice (Apache 2.0) într-un mediu separat cu torch pe CPU, vocea clonată din voices/omni/ref/blup_ro.wav;
#   Whisper (faster-whisper) verifică dacă fiecare replică se înțelege.
# Apoi: python -m studio.kids_voice   (generează doar replicile noi sau schimbate, restul rămân neatinse)
set -euo pipefail
cd "$(dirname "$0")/.."

if ! command -v ffmpeg >/dev/null; then
  apt-get update -qq && apt-get install -y -qq ffmpeg
fi
pip install -q kokoro-onnx onnx==1.23.2 pyworld==0.3.5 soundfile faster-whisper huggingface_hub numpy scipy requests pillow

mkdir -p voices/kokoro
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  if [ ! -s "voices/kokoro/$f" ]; then
    curl -sSfL -o "voices/kokoro/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
  fi
done

[ -s voices/utmos/utmos22_strong.onnx ] || python3 -m studio.kids_kokoro aduce

OMNI="${OMNI_VENV:-/home/user/omni-venv}"
if ! "$OMNI/bin/python" -c "import omnivoice, torchaudio" 2>/dev/null; then
  python3 -m venv "$OMNI"
  "$OMNI/bin/pip" install -q --index-url https://download.pytorch.org/whl/cpu "torch==2.11.0" "torchaudio==2.11.0"
  "$OMNI/bin/pip" install -q omnivoice soundfile
fi

python3 -c "import kokoro_onnx, faster_whisper" && "$OMNI/bin/python" -c "import omnivoice"
echo "Vocile sunt gata. Acum: OMNI_PY=$OMNI/bin/python python -m studio.kids_voice"
