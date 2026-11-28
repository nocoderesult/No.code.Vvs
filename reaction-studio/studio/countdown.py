"""Format „TOP 8” de ~1 minut: teaser cu #1 → #8 … #1 → final cu întrebare. Montaj în Remotion.

Logica video-ului: fiecare fază are pregătirea și poanta (nu doar o bucată tăiată), Doc reacționează în bulă exact
în momentul-cheie, iar la fazele cele mai bune vine o reluare cu încetinitorul în care Doc comentează ce se vede.

Planul (exemplu: reels/top8-1.json):
{
  "hook": {"en": "Wait for #1 💀", "ro": "Așteaptă #1 💀"},
  "moments": [                                   # în ordinea de pe ecran: primul = #8, ultimul = #1
    {"clip": "<id>", "start": 3.0, "end": 9.5, "peak": 8.1, "react": "shock", "sfx": "boom",
     "replay": {"at": 8.1, "expr": "deadpan", "line": {"en": "...", "ro": "..."}}}    # replay opțional
  ],
  "outro": {"expr": "proud", "line": {"en": "...", "ro": "..."}, "cta": {"en": "...", "ro": "..."}},
  "caption": {"en": "...", "ro": "..."}
}
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
import subprocess
from pathlib import Path

from . import voice
from .reel import REMOTION, _cues, _freeze, _prep_clip
from .util import ROOT, Library, data_dir, log, run

FPS = 30
REPLAY = {"en": "REPLAY", "ro": "RELUARE"}


def _slowmo(src: Path, start: float, length: float, out: Path, speed: float = 0.5):
    """Reluarea (fără sunet), deja 1080x1920 din clipul pregătit; speed 0.5 = încetinitor."""
    r = run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, start):.3f}", "-t", f"{length:.3f}", "-i", str(src),
             "-vf", f"setpts={1 / speed:.3f}*PTS,fps=30,format=yuv420p", "-an", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "18", str(out)], timeout=300)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-500:])


def _speech(text: str, lang: str, job: Path, engine: str) -> dict:
    tr = voice.speak(text, lang, ROOT / "voices" / "cache", engine=engine)
    shutil.copy2(ROOT / "voices" / "cache" / tr["audio"], job / tr["audio"])
    out = dict(tr)
    out["audio"] = f"render/{job.name}/{tr['audio']}"
    flag = "" if tr["match"] >= 0.85 else "  ⚠ REFORMULEAZĂ"
    log(f"    voce {lang} ({tr['engine']}, {tr['duration']:.1f}s, clar {tr['match']:.0%}): {text[:70]}{flag}")
    return out


def build(cfg: dict, plan_path: Path, langs: list[str] | None = None, engine: str = "auto", safe_overlay: bool = False) -> list[Path]:
    plan = json.loads(Path(plan_path).read_text())
    langs = langs or list(cfg.get("languages", {}).keys()) or ["en"]
    lib = Library(cfg)
    name = Path(plan_path).stem
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M")
    job = REMOTION / "public" / "render" / f"{stamp}-{name}"
    job.mkdir(parents=True, exist_ok=True)
    out_dir = data_dir(cfg, "renders")
    handles = {k: v.get("watermark", "") for k, v in cfg.get("languages", {}).items()}
    moments = plan["moments"]
    n = len(moments)

    # clipurile, o singură dată pentru toate limbile
    prepared = []
    for i, m in enumerate(moments):
        it = lib.items[m["clip"]]
        clip = job / f"m{i}.mp4"
        _prep_clip(ROOT / it["path"], m["start"], m["end"], clip, m.get("crop_top", 0.0), m.get("crop_bottom", 0.0))
        prepared.append((it, clip))
        log(f"  #{n - i}: {it.get('author', '')} {m['start']}–{m['end']}s (vârf {m['peak']}) → {m['react']}")
    # teaser: poanta de la #1, ~1,6 s
    top_it, top_clip = prepared[-1]
    top = moments[-1]
    teaser = job / "teaser.mp4"
    t0 = max(top["start"], top["peak"] - 1.1)
    _prep_clip(ROOT / top_it["path"], t0, min(top["end"], t0 + 1.6), teaser, top.get("crop_top", 0.0),
               top.get("crop_bottom", 0.0))
    teaser_frames = int(round((min(top["end"], t0 + 1.6) - t0) * FPS))

    outs = []
    for lang in langs:
        props_moments = []
        for i, m in enumerate(moments):
            it, clip = prepared[i]
            clip_frames = int(round((m["end"] - m["start"]) * FPS))
            peak = min(max(m["peak"] - m["start"], 0.2), m["end"] - m["start"] - 0.05)
            replay = None
            if m.get("replay"):
                rp = m["replay"]
                sp = _speech(rp["line"][lang], lang, job, engine)
                need = sp["duration"] + 0.35  # reluarea ține cât vorbește Doc
                speed = float(rp.get("speed", 0.5))
                src_len = need * speed
                at = rp.get("at", m["peak"]) - m["start"]
                st = min(max(0.0, at - src_len * 0.6), max(0.0, (m["end"] - m["start"]) - src_len))
                rclip = job / f"r{i}-{lang}.mp4"
                _slowmo(clip, st, src_len + 0.05, rclip, speed)
                replay = {"clip": f"render/{job.name}/{rclip.name}", "frames": int(round(need * FPS)), "speech": sp,
                          "speed": speed,
                          "expr": rp.get("expr", "talk"), "cues": _cues(sp, rp.get("expr", "talk"))}
            props_moments.append({
                "rank": n - i,
                "clip": f"render/{job.name}/{clip.name}",
                "clipFrames": clip_frames,
                "peakFrame": int(round(peak * FPS)),
                "credit": it.get("author", ""),
                "react": m.get("react", "shock"),
                "sfx": m.get("sfx"),
                "replay": replay,
            })
        o = plan["outro"]
        outro = _speech(o["line"][lang], lang, job, engine)
        props = {
            "lang": lang,
            "hook": plan["hook"][lang],
            "teaser": {"clip": f"render/{job.name}/teaser.mp4", "frames": teaser_frames, "react": plan.get("teaser_react", "shock")},
            "moments": props_moments,
            "replayLabel": REPLAY.get(lang, "REPLAY"),
            "outro": {"speech": outro, "expr": o.get("expr", "proud"), "cues": _cues(outro, o.get("expr", "proud")),
                      "cta": o["cta"][lang], "handle": handles.get(lang, "")},
            "safeOverlay": safe_overlay,
        }
        pfile = job / f"props-{lang}.json"
        pfile.write_text(json.dumps(props, ensure_ascii=False))
        raw = job / f"raw-{lang}.mp4"
        out = out_dir / f"{name}-{lang}{'-safe' if safe_overlay else ''}.mp4"
        log(f"  randez {lang} …")
        r = subprocess.run(["npx", "remotion", "render", "src/index.ts", "Countdown", str(raw), f"--props={pfile}", "--log=error"],
                           cwd=REMOTION, capture_output=True, text=True, timeout=5400)
        if r.returncode != 0:
            raise RuntimeError(f"Remotion: {r.stderr[-1500:] or r.stdout[-1500:]}")
        rr = run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-c:v", "copy", "-af",
                  "dynaudnorm=f=150:g=11:p=0.9,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "44100", "-c:a", "aac", "-b:a", "192k",
                  "-movflags", "+faststart", str(out)], timeout=900)
        if rr.returncode != 0:
            raise RuntimeError(rr.stderr[-800:])
        raw.unlink(missing_ok=True)
        L = cfg.get("languages", {}).get(lang, {})
        names = []
        for it, _ in prepared:
            a = it.get("author", "")
            if a and a not in names:
                names.append(a)
        credit = L.get("credit", "🎥 {credits}").format(credits=", ".join(names))
        caption = "\n\n".join(x for x in [plan.get("caption", {}).get(lang, ""), o["cta"][lang], credit,
                                          " ".join(L.get("hashtags", []))] if x)
        out.with_suffix(".caption.txt").write_text(caption + "\n")
        outs.append(out)
        log(f"Gata: {out}")
    (out_dir / f"{name}.plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    return outs
