"""Desenele 3D ale lui Blup (stilul conturilor care cresc cel mai repede: personaje drăguțe, 3D, foarte colorate),
generate gratuit cu un model deschis (DreamShaper XL Lightning, licență OpenRAIL++, folosire comercială permisă),
pe procesor. Rulează pe GitHub Actions în paralel (.github/workflows/blup-desene.yml) sau local.

  python -m studio.kids_art LOT.json OUT_DIR            # tot lotul
  SHARD=3/20 python -m studio.kids_art LOT.json OUT_DIR  # doar a treia parte din 20 (pentru rularea în paralel)

LOT.json: {"style": {...}, "items": [{"id": "fructe/mar", "kind": "char"|"bg", "subject": "...", "seeds": [1, 2]}]}
Personajele ies pe fundal alb (le decupează kids_cutout), fundalurile în format vertical."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

MODEL = os.environ.get("ART_MODEL", "Lykon/dreamshaper-xl-lightning")

# CLIP citește doar 77 de token-uri: subiectul întâi, stilul scurt după el
STYLE = {
    "char": "{subject}, 3d pixar style cartoon character, cute, big glossy eyes, smiling, vibrant colors, soft light, "
            "full body, centered, plain white background",
    "bg": "{subject}, 3d pixar style cartoon background, bright sunny day, lush, vibrant colors, soft light, "
          "depth of field, empty scene, no text",
}
NEGATIVE = ("text, letters, words, watermark, logo, signature, frame, border, blurry, lowres, jpeg artifacts, deformed, "
            "disfigured, ugly, bad anatomy, extra limbs, extra eyes, cropped, out of frame, photo, realistic photo, scary, "
            "creepy, horror, dark, gloomy, grayscale, nsfw, glasses, goggles, eyewear")
SIZE = {"char": (1024, 1024), "bg": (768, 1344)}


def pipeline():
    import torch
    from diffusers import DPMSolverMultistepScheduler, StableDiffusionXLPipeline

    torch.set_num_threads(os.cpu_count() or 4)
    # bf16: jumătate din memorie (în fp32 modelul nu încape în 15–16 GB) și rapid pe procesoarele cu AMX/AVX512-BF16
    dtype = torch.bfloat16 if os.environ.get("ART_DTYPE", "bf16") == "bf16" else torch.float32
    pipe = StableDiffusionXLPipeline.from_pretrained(MODEL, variant="fp16", torch_dtype=dtype,
                                                     use_safetensors=True, low_cpu_mem_usage=True)
    # recomandarea modelului: DPM++ SDE Karras, 4–6 pași, CFG 2
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, algorithm_type="sde-dpmsolver++",
                                                             use_karras_sigmas=True)
    pipe.set_progress_bar_config(disable=True)
    return pipe


def run(lot_file: str, out_dir: str) -> int:
    import torch

    lot = json.loads(Path(lot_file).read_text())
    items = lot["items"]
    shard = os.environ.get("SHARD")
    if shard:
        i, n = (int(x) for x in shard.split("/"))
        jobs = [(it, s) for it in items for s in it.get("seeds", [1])][i - 1::n]
    else:
        jobs = [(it, s) for it in items for s in it.get("seeds", [1])]
    out = Path(out_dir)
    jobs = [(it, s) for it, s in jobs if not (out / f"{it['id']}__{s}.jpg").exists()]
    print(f"{len(jobs)} imagini de generat", flush=True)
    if not jobs:
        return 0
    pipe = pipeline()
    steps, cfg = int(lot.get("steps", 6)), float(lot.get("cfg", 2.0))
    for k, (it, seed) in enumerate(jobs, 1):
        kind = it.get("kind", "char")
        w, h = it.get("size", SIZE[kind])
        prompt = it.get("prompt") or STYLE[kind].format(subject=it["subject"])
        t = time.time()
        img = pipe(prompt=prompt, negative_prompt=it.get("negative", NEGATIVE), width=w, height=h,
                   num_inference_steps=steps, guidance_scale=cfg,
                   generator=torch.Generator("cpu").manual_seed(int(seed))).images[0]
        f = out / f"{it['id']}__{seed}.jpg"
        f.parent.mkdir(parents=True, exist_ok=True)
        img.save(f, quality=94)
        print(f"[{k}/{len(jobs)}] {it['id']} seed {seed} ({time.time() - t:.0f}s)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1], sys.argv[2]))
