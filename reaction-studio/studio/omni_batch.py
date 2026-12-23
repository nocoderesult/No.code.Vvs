"""Generează replici cu OmniVoice (k2-fsa; codul Apache 2.0, modelul CC BY-NC, doar necomercial) în loturi, cu vocea lui Blup clonată dintr-o referință fixă.
Rulează în mediul separat cu torch (nu în cel principal):

  ~/omni-venv/bin/python studio/omni_batch.py lot.json

lot.json: [{"text": "...", "lang": "ro", "voice": "blup", "out": "voices/omni/ro_blup_xxxx.wav"}, ...]
Referința vocii: voices/omni/ref/{voice}_{lang}.wav + .txt (textul ei). Sare peste fișierele care există deja."""
import json
import sys
import time
from pathlib import Path

import soundfile as sf
import torch
from omnivoice import OmniVoice

ROOT = Path(__file__).resolve().parent.parent


def main(lot: str):
    items = [x for x in json.loads(Path(lot).read_text()) if not (ROOT / x["out"]).exists()]
    print(f"{len(items)} replici de generat", flush=True)
    if not items:
        return
    m = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32)
    prompts = {}
    for i, it in enumerate(items):
        k = (it["voice"], it["lang"])
        if k not in prompts:
            ref = ROOT / "voices" / "omni" / "ref" / f"{it['voice']}_{it['lang']}"
            prompts[k] = m.create_voice_clone_prompt(ref_audio=str(ref.with_suffix(".wav")), ref_text=ref.with_suffix(".txt").read_text().strip())
        torch.manual_seed(it.get("seed", 100 + i % 7))  # „seed” diferit = altă interpretare a aceleiași replici
        t = time.time()
        a = m.generate(text=it["text"], language=it["lang"], voice_clone_prompt=prompts[k], num_step=32)
        out = ROOT / it["out"]
        out.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(out), a[0], m.sampling_rate)
        print(f"[{i + 1}/{len(items)}] {it['text']}  ({time.time() - t:.1f}s)", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
