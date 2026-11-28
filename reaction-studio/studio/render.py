"""Montajul final (ffmpeg): clip → reacție → clip → reacție …, 1080x1920, gata de Reels/TikTok/Shorts.

Layout-uri:
  cut   – ca în exemplul tău: clipul, apoi tăietură pe personaj care reacționează (implicit)
  split – clipul sus, personajul jos; personajul privește și reacționează în momentul-cheie
"""
from __future__ import annotations

import datetime as dt
import json
import random
import re
import tempfile
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw

from .character import font
from .planner import mark_used
from .util import ROOT, data_dir, log, probe, run

W, H, FPS = 1080, 1920, 30
VENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS)]
AENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2"]
AFMT = "aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo"


def _ff(args: list[str], what: str):
    r = run(["ffmpeg", "-v", "error", "-y", *args], timeout=1800)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg ({what}): {r.stderr.strip()[-800:]}")


def _text_png(text: str, out: Path, y: int, size: int = 76, box: bool = True, w: int = W, h: int = H) -> Path:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # micșorează puțin fontul dacă așa încape pe un singur rând (arată mai curat decât un rând rupt)
    for sz in range(size, int(size * 0.78) - 1, -2):
        if d.textlength(text, font=font(sz)) <= w - 150:
            size = sz
            break
    f = font(size)
    words, lines, cur = text.split(), [], ""
    for wd in words:
        test = (cur + " " + wd).strip()
        if d.textlength(test, font=f) > w - 140 and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = test
    if cur:
        lines.append(cur)
    lh = int(size * 1.18)
    if box and lines:
        tw = max(d.textlength(l, font=f) for l in lines)
        d.rounded_rectangle([(w - tw) / 2 - 34, y - 22, (w + tw) / 2 + 34, y + lh * len(lines) + 14],
                            radius=26, fill=(255, 255, 255, 235))
        for i, l in enumerate(lines):
            tw = d.textlength(l, font=f)
            d.text(((w - tw) / 2, y + i * lh), l, font=f, fill=(20, 20, 24))
    else:
        for i, l in enumerate(lines):
            tw = d.textlength(l, font=f)
            d.text(((w - tw) / 2, y + i * lh), l, font=f, fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
    img.save(out)
    return out


def _fit_filter(label_in: str, w: int, h: int, label_out: str, src_aspect: float, zoom: float = 1.0) -> str:
    """Video încadrat cu fundal estompat din același clip (stilul clasic de repost).
    `zoom` > 1 mărește clipul peste încadrarea exactă (taie puțin sus/jos), util pentru clipuri verticale."""
    if abs(src_aspect - w / h) < 0.06:
        return f"[{label_in}]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1[{label_out}]"
    zw, zh = int(w * zoom) // 2 * 2, int(h * zoom) // 2 * 2
    return (f"[{label_in}]fps={FPS},split[a_{label_out}][b_{label_out}];"
            f"[a_{label_out}]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=28:2,"
            f"eq=brightness=-0.07[bg_{label_out}];"
            f"[b_{label_out}]scale={zw}:{zh}:force_original_aspect_ratio=decrease,"
            f"crop='min(iw,{w})':'min(ih,{h})'[fg_{label_out}];"
            f"[bg_{label_out}][fg_{label_out}]overlay=(W-w)/2:(H-h)/2,setsar=1[{label_out}]")


def _clip_part(seg: dict, out: Path, tmp: Path, cfg: dict) -> float:
    src = ROOT / seg["src"]
    info = probe(src)
    start = float(seg["start"])
    dur = max(0.5, float(seg["end"]) - start)
    aspect = (info["w"] / info["h"]) if info["h"] else 9 / 16
    inputs = ["-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src)]
    fc = [_fit_filter("0:v", W, H, "v0", aspect)]
    vlabel = "v0"
    idx = 1
    if seg.get("caption"):
        png = _text_png(seg["caption"], tmp / f"cap_{out.stem}.png", 300, 62, box=False)
        inputs += ["-i", str(png)]
        fc.append(f"[{vlabel}][{idx}:v]overlay=0:0[vc]")
        vlabel, idx = "vc", idx + 1
    if info["has_audio"]:
        fc.append(f"[0:a]{AFMT},volume={cfg.get('video', {}).get('clip_volume', 1.0)},"
                  f"afade=t=in:d=0.03,afade=t=out:st={max(0, dur - 0.06):.3f}:d=0.06,apad,atrim=0:{dur:.3f}[a]")
    else:
        inputs += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
        fc.append(f"[{idx}:a]{AFMT}[a]")
    fc.append(f"[{vlabel}]format=yuv420p,trim=0:{dur:.3f},setpts=PTS-STARTPTS[v]")
    _ff([*inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", *VENC, *AENC,
         "-t", f"{dur:.3f}", str(out)], f"clip {seg['clip']}")
    return dur


def _reaction_file(pack: Path, name: str) -> Path:
    f = pack / "reactions" / f"{name}.mp4"
    if not f.exists():
        raise SystemExit(f"Personajul nu are reacția „{name}” ({f}). Rulează: python rs.py character build")
    return f


def _reaction_part(seg: dict, pack: Path, out: Path) -> float:
    f = _reaction_file(pack, seg["reaction"])
    L = float(seg.get("reaction_len", 2.2))
    info = probe(f)
    inputs = ["-i", str(f)]
    fc = [f"[0:v]fps={FPS},scale={W}:{H},setsar=1,tpad=stop_mode=clone:stop_duration={L:.2f},trim=0:{L:.3f},"
          f"setpts=PTS-STARTPTS,format=yuv420p[v]"]
    if info["has_audio"]:
        fc.append(f"[0:a]{AFMT},apad,atrim=0:{L:.3f},afade=t=out:st={max(0, L - 0.08):.3f}:d=0.08[a]")
    else:
        inputs += ["-f", "lavfi", "-t", f"{L:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
        fc.append(f"[1:a]{AFMT}[a]")
    _ff([*inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", *VENC, *AENC,
         "-t", f"{L:.3f}", str(out)], f"reacție {seg['reaction']}")
    return L


def _split_part(seg: dict, pack: Path, out: Path, meta: dict) -> float:
    src = ROOT / seg["src"]
    info = probe(src)
    start = float(seg["start"])
    clip_len = max(0.5, float(seg["end"]) - start)
    p = min(max(float(seg.get("peak", start + clip_len * 0.7)) - start, 0.3), clip_len)
    L = float(seg.get("reaction_len", 2.2))
    D = max(clip_len, p + L)
    aspect = (info["w"] / info["h"]) if info["h"] else 9 / 16
    bg = meta.get("bg_color", [236, 241, 244])
    hexbg = "0x%02x%02x%02x" % tuple(bg)
    idle = _reaction_file(pack, "idle")
    react = _reaction_file(pack, seg["reaction"])
    inputs = ["-ss", f"{start:.3f}", "-t", f"{clip_len:.3f}", "-i", str(src),
              "-stream_loop", "-1", "-i", str(idle), "-i", str(react)]
    top_h = 1120                      # clipul ia ~60% din ecran, personajul restul
    bot_h = H - top_h
    zoom = 1.3 if aspect < 0.8 else 1.0
    fc = [
        _fit_filter("0:v", W, top_h, "top0", aspect, zoom),
        f"[top0]tpad=stop_mode=clone:stop_duration={D:.2f},trim=0:{D:.3f},setpts=PTS-STARTPTS[top]",
        f"[1:v]fps={FPS},trim=0:{p:.3f},setpts=PTS-STARTPTS[i]",
        f"[2:v]fps={FPS},tpad=stop_mode=clone:stop_duration={D:.2f},trim=0:{D - p:.3f},setpts=PTS-STARTPTS[r]",
        f"[i][r]concat=n=2:v=1:a=0,crop=1080:950:0:270,scale=910:{bot_h},pad={W}:{bot_h}:85:0:color={hexbg},setsar=1[bot]",
        f"[top][bot]vstack=inputs=2,format=yuv420p[v]",
    ]
    if info["has_audio"]:
        fc.append(f"[0:a]{AFMT},apad,atrim=0:{D:.3f}[ca]")
    else:
        inputs += ["-f", "lavfi", "-t", f"{D:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
        fc.append(f"[3:a]{AFMT}[ca]")
    if probe(react)["has_audio"]:
        ms = int(p * 1000)
        fc.append(f"[2:a]{AFMT},adelay={ms}|{ms},apad,atrim=0:{D:.3f}[ra]")
        fc.append("[ca][ra]amix=inputs=2:duration=first:normalize=0[a]")
    else:
        fc.append("[ca]anull[a]")
    _ff([*inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", *VENC, *AENC,
         "-t", f"{D:.3f}", str(out)], f"split {seg['clip']}")
    return D


def _pick_music(cfg: dict, choice) -> Path | None:
    if not choice:
        return None
    folder = ROOT / cfg.get("paths", {}).get("music", "music")
    if choice != "auto":
        p = Path(choice)
        p = p if p.is_absolute() else ROOT / p
        return p if p.exists() else None
    files = [f for f in folder.glob("*") if f.suffix.lower() in (".mp3", ".m4a", ".wav", ".aac", ".ogg")] if folder.exists() else []
    return random.choice(files) if files else None


def _slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s.lower()).strip("-")
    return s[:40] or "reactie"


def _variants(cfg: dict, plan: dict) -> list[dict]:
    """O variantă pe limbă (EN, RO …): același montaj, alte texte. Planurile vechi au un singur `title`."""
    langs = cfg.get("languages", {})
    if plan.get("texts"):
        out = []
        for lang, t in plan["texts"].items():
            L = langs.get(lang, {})
            out.append({"lang": lang, "title": t.get("title", ""), "cta": t.get("cta", ""),
                        "watermark": t.get("watermark", L.get("watermark", "")), "hashtags": L.get("hashtags", []),
                        "credit": L.get("credit", "🎥 {credits}")})
        return out
    v = cfg.get("video", {})
    return [{"lang": "", "title": plan.get("title", ""), "cta": "", "watermark": v.get("watermark", ""),
             "hashtags": [], "credit": "🎥 {credits}"}]


def _credit_names(plan: dict) -> list[str]:
    names = []
    for s in plan["segments"]:
        a = (s.get("credit") or {}).get("author") or ""
        if a and a not in names:
            names.append(a if a.startswith("@") or " " in a else f"@{a}")
    return names


def render(cfg: dict, plan_path: Path, out: Path | None = None, mark: bool = True) -> list[Path]:
    plan = json.loads(Path(plan_path).read_text())
    pack = ROOT / plan.get("character", cfg.get("character", {}).get("pack", "characters/nea-costel"))
    meta = json.loads((pack / "character.json").read_text()) if (pack / "character.json").exists() else {}
    layout = plan.get("layout", "cut")
    v = cfg.get("video", {})
    variants = _variants(cfg, plan)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M")
    base = Path(out) if out else data_dir(cfg, "renders") / f"{stamp}-{_slug(plan.get('niche') or variants[0]['title'] or layout)}.mp4"
    base.parent.mkdir(parents=True, exist_ok=True)
    outs = []
    with tempfile.TemporaryDirectory(prefix="rs_") as td:
        tmp = Path(td)
        parts, total = [], 0.0
        for i, seg in enumerate(plan["segments"]):
            log(f"  segment {i + 1}/{len(plan['segments'])}: {seg['clip']} → {seg['reaction']}")
            if layout == "split":
                p = tmp / f"{i:02d}_s.mp4"
                total += _split_part(seg, pack, p, meta)
                parts.append(p)
            else:
                p1, p2 = tmp / f"{i:02d}_a.mp4", tmp / f"{i:02d}_b.mp4"
                total += _clip_part(seg, p1, tmp, cfg)
                total += _reaction_part(seg, pack, p2)
                parts += [p1, p2]
        lst = tmp / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        music = _pick_music(cfg, plan.get("music"))

        for var in variants:
            target = base if len(variants) == 1 and not var["lang"] else \
                base.with_name(f"{base.stem}-{var['lang']}{base.suffix}")
            inputs = ["-f", "concat", "-safe", "0", "-i", str(lst)]
            fc, vl, idx = [], "0:v", 1
            if var["title"]:
                png = _text_png(var["title"], tmp / f"title_{var['lang']}.png", v.get("title_y", 80), v.get("title_size", 58))
                inputs += ["-i", str(png)]
                fc.append(f"[{vl}][{idx}:v]overlay=0:0[vt]")
                vl, idx = "vt", idx + 1
            if var["watermark"]:
                png = _text_png(var["watermark"], tmp / f"wm_{var['lang']}.png", H - 190, 44, box=False)
                inputs += ["-i", str(png)]
                fc.append(f"[{vl}][{idx}:v]overlay=0:0[vw]")
                vl, idx = "vw", idx + 1
            fc.append(f"[{vl}]format=yuv420p[v]")
            if music:
                inputs += ["-stream_loop", "-1", "-i", str(music)]
                mv = v.get("music_volume", 0.16)
                fc.append(f"[{idx}:a]{AFMT},volume={mv},atrim=0:{total:.3f},afade=t=out:st={max(0, total - 1):.2f}:d=1[m]")
                fc.append("[0:a][m]amix=inputs=2:duration=first:normalize=0[mix]")
                fc.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]")
            else:
                fc.append("[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]")
            _ff([*inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                 "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", *AENC,
                 "-movflags", "+faststart", "-t", f"{total:.3f}", str(target)], f"montaj final {var['lang']}")
            credit = var["credit"].format(credits=", ".join(_credit_names(plan)) or "—")
            caption = "\n\n".join(x for x in [var["title"], var["cta"], credit, " ".join(var["hashtags"])] if x)
            target.with_suffix(".caption.txt").write_text(caption + "\n")
            outs.append(target)
            log(f"Gata: {target.relative_to(ROOT) if target.is_relative_to(ROOT) else target}  ({total:.1f}s)")

    credits = [f"- {s['credit'].get('platform')}: {s['credit'].get('author') or '?'} — {s['credit'].get('url') or s['src']}"
               for s in plan["segments"] if s.get("credit")]
    base.with_suffix(".credits.txt").write_text("Surse clipuri:\n" + "\n".join(credits) + "\n")
    base.with_suffix(".plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    if mark:
        mark_used(cfg, plan, base)
    return outs
