"""Tăria sunetului: −14 LUFS, cu vârfurile sub −1 dB și după AAC. O singură cale, pentru filme și pentru episodul pe care robotul îl face singur."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

NORMA = "loudnorm=I=-14:TP=-1.5:LRA=9"


def masurat(iesire: str) -> dict:
    """Măsurătoarea lui loudnorm din ce scrie ffmpeg. Se ia doar ce e între acolade: după ea, ffmpeg 7 și 8 (cel de pe GitHub) mai scriu
    două rânduri, iar 6 nu (docs/GRESELI.md, 12.20)."""
    return json.loads(re.findall(r"\{[^{}]*\}", iesire)[-1])


def filtru(wav: Path) -> str:
    """Filtrul care aduce sunetul la −14 LUFS: măsurat întâi, apoi o singură corecție liniară."""
    m = masurat(subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", f"{NORMA}:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr)
    return (f"{NORMA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
            "aresample=44100,alimiter=limit=0.80:attack=2:release=60:level=disabled")
