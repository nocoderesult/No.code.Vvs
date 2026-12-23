"""Pachet de personaj generat cu AI (fal.ai): aceleași emoții, dar personajul arată ca un desen 3D.

Pași: 1) din personajul desenat facem o imagine de referință în stilul ales (model de editare imagine);
      2) pentru fiecare emoție, imagine → video (model image-to-video);
      3) normalizăm la 1080x1920 / 30 fps / 3 s și adăugăm efectul sonor al emoției.
Se plătește o singură dată; pachetul apoi se refolosește la infinit.
Modelele și prețurile se schimbă des: verifică-le pe fal.ai înainte și pune-le în config.toml → [ai].
"""
from __future__ import annotations

import base64
import io
import json
import time
import urllib.request
from pathlib import Path

from . import sfx as sfxlib
from .character import EMOTIONS, Character
from .util import ROOT, env, log, run

PROMPTS = {
    "shock": "suddenly gasps in total shock, eyes go wide, jaw drops open, leans back a little",
    "worried": "looks nervous and worried, glances left and right, swallows hard, a drop of sweat on the forehead",
    "notes": "holds a pencil in his mouth and a blue clipboard, gives a judging side-eye, then looks down to write a note",
    "disappointed": "slowly shakes his head in disappointment, sighs, corners of the mouth turned down",
    "facepalm": "raises one hand and slaps it onto his face in a facepalm, head drops slightly",
    "laugh": "bursts out laughing, eyes squeezed shut, shoulders shaking",
    "approve": "is impressed, smiles widely, nods and gives a thumbs up",
    "cringe": "cringes in sympathetic pain, teeth clenched, eyes squeezed, pulls head back",
    "angry": "gets angry, face turns red, frowns hard and shouts silently",
    "confused": "raises one eyebrow, tilts head, looks confused and suspicious",
    "aww": "melts at something adorable, hands on cheeks, big warm smile, blushing",
    "smile": "smiles warmly and nods, pleased",
    "idle": "calmly watches something slightly above the camera, blinks, subtle breathing",
}


def _req(method: str, url: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    key = env("FAL_KEY")
    if key:
        req.add_header("Authorization", f"Key {key}")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())


def fal(model: str, payload: dict, wait: int = 900) -> dict:
    sub = _req("POST", f"https://queue.fal.run/{model}", payload)
    status_url, resp_url = sub["status_url"], sub["response_url"]
    t0 = time.time()
    while time.time() - t0 < wait:
        st = _req("GET", status_url)
        if st.get("status") == "COMPLETED":
            return _req("GET", resp_url)
        if st.get("status") in ("FAILED", "ERROR"):
            raise RuntimeError(f"fal {model}: {st}")
        time.sleep(4)
    raise TimeoutError(f"fal {model}: nu a terminat în {wait}s")


def _download(url: str, dest: Path):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=300) as r:
        dest.write_bytes(r.read())


def _data_uri(img) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def build_ai_pack(cfg: dict, pack_dir: Path, style: str | None, yes: bool, only: list[str] | None = None):
    ai = cfg.get("ai", {})
    style = style or ai.get("style", "high-quality 3D animated movie character, soft studio lighting")
    names = only or list(PROMPTS)
    subject = ai.get("subject", "cartoon character")
    img_model, vid_model = ai.get("image_model"), ai.get("video_model")
    est = ai.get("cost_image_usd", 0.05) + len(names) * ai.get("cost_video_usd", 0.35)
    log(f"Pachet AI: {len(names)} clipuri cu {vid_model}, referință cu {img_model}.")
    log(f"Cost estimat ≈ ${est:.2f} (estimare din config — verifică prețul actual pe fal.ai).")
    if not yes:
        log("Nu am pornit nimic. Rulează din nou cu --yes ca să generez.")
        return None
    pack_dir = Path(pack_dir)
    (pack_dir / "reactions").mkdir(parents=True, exist_ok=True)
    (pack_dir / "sfx").mkdir(parents=True, exist_ok=True)
    sfxlib.write_library(pack_dir / "sfx")

    ref_path = pack_dir / "reference.png"
    if not ref_path.exists():
        base = Character(cfg.get("character", {}).get("look", {})).frame("smile", 1.2)
        prompt = (f"Redraw this exact character as a {style}. Keep the same identity, face and outfit: {subject}. "
                  "Chest-up framing, centered, looking at the camera with a friendly neutral expression, plain soft "
                  "background in the same colors, vertical 9:16 portrait. No text, no extra people.")
        res = fal(img_model, {"prompt": prompt, "image_urls": [_data_uri(base)], "num_images": 1,
                              "output_format": "png", "aspect_ratio": "9:16"})
        _download(res["images"][0]["url"], ref_path)
        log(f"  referință: {ref_path}")
    with open(ref_path, "rb") as f:
        ref_uri = "data:image/png;base64," + base64.b64encode(f.read()).decode()

    meta_path = pack_dir / "character.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    for name in names:
        out = pack_dir / "reactions" / f"{name}.mp4"
        if out.exists():
            continue
        prompt = (f"The {subject} {PROMPTS[name]}. Exaggerated, expressive, comedic reaction. "
                  "Static locked-off camera, no zoom, plain background, no text.")
        log(f"  generez „{name}”…")
        res = fal(vid_model, {"prompt": prompt, "image_url": ref_uri, "duration": "5",
                              "negative_prompt": "camera movement, zoom, text, subtitles, extra people, blur"})
        url = (res.get("video") or {}).get("url") or res.get("video_url")
        rawv = pack_dir / "reactions" / f"_raw_{name}.mp4"
        _download(url, rawv)
        dur = EMOTIONS[name].get("duration", 3.0) if name != "idle" else 5.0
        audio = None
        if EMOTIONS[name]["sfx"]:
            audio = pack_dir / "sfx" / f"_mix_{name}.wav"
            sfxlib.mix_track([(pack_dir / "sfx" / f"{n}.wav", at) for n, at in EMOTIONS[name]["sfx"]], dur, audio)
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(rawv)]
        if audio:
            cmd += ["-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "160k"]
        else:
            cmd += ["-an"]
        cmd += ["-t", f"{dur}", "-vf", "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1",
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out)]
        r = run(cmd)
        if r.returncode != 0:
            raise RuntimeError(r.stderr[-500:])
        rawv.unlink(missing_ok=True)
        if audio:
            audio.unlink(missing_ok=True)
    meta.update({"name": meta.get("name", "Personaj AI"), "kind": "ai", "size": [1080, 1920], "fps": 30,
                 "bg_color": meta.get("bg_color", [200, 210, 218]), "style": style,
                 "reactions": {k: {"file": f"reactions/{k}.mp4", "label": EMOTIONS[k]["label"], "use": EMOTIONS[k]["use"]}
                               for k in PROMPTS if (pack_dir / "reactions" / f"{k}.mp4").exists()}})
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    log(f"Pachet AI gata: {pack_dir.relative_to(ROOT) if pack_dir.is_relative_to(ROOT) else pack_dir}")
    return pack_dir
