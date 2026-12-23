"""Montajul „top” cu Remotion: Doc Max animat, care vorbește, cu subtitrări în zonele sigure.

Primește un plan de reel (JSON, scris de Claude după ce se uită la clipuri) și scoate câte un MP4 pe limbă.
Structura fiecărui caz: clip (Doc reacționează live în bulă) → cadru înghețat cu ștampila diagnosticului →
Doc pe tot ecranul spune poanta (voce + buze sincronizate + subtitrări cuvânt cu cuvânt). La final: îndemn.

Planul (exemplu în reaction-studio/reels/example-pets.json):
{
  "hook": {"en": "...", "ro": "..."},
  "cases": [{
     "clip": "<id din bibliotecă>", "start": 6.0, "end": 11.0, "peak": 10.4,
     "live": "gasp", "live_line": "[gasps]",                # reacția din bulă (opțional replica)
     "stamp": {"en": ["DIAGNOSIS", "STEALTH MODE: FAILED"], "ro": ["DIAGNOSTIC", "MOD INVIZIBIL: EȘUAT"]},
     "expr": "smug", "line": {"en": "...", "ro": "..."}     # poanta, cu etichete ca [laughs]
  }],
  "outro": {"expr": "proud", "line": {"en": "...", "ro": "..."}, "cta": {"en": "...", "ro": "..."}}
}
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
import subprocess
from pathlib import Path

from . import voice
from .render import _fit_filter
from .util import ROOT, Library, data_dir, log, probe, run

REMOTION = ROOT / "remotion"
FPS = 30
CASE_LABEL = {"en": "CASE", "ro": "CAZUL"}


def _prep_clip(src: Path, start: float, end: float, out: Path, crop_top: float = 0.0, crop_bottom: float = 0.0):
    """Taie [start, end] și aduce clipul la 1080x1920. `crop_top`/`crop_bottom` taie benzi de sus/jos
    (ex. titluri sau stickere arse în clip de alte conturi)."""
    info = probe(src)
    w, h = info["w"], info["h"]
    keep = 1 - crop_top - crop_bottom
    if keep < 0.999 and h:
        h = int(h * keep)
    aspect = (w / h) if h else 9 / 16
    dur = end - start
    cropped = keep < 0.999
    pre = f"[0:v]crop=iw:ih*{keep:.3f}:0:ih*{crop_top:.3f}[c0];" if cropped else ""
    fc = [pre + _fit_filter("c0" if cropped else "0:v", 1080, 1920, "v0", aspect), "[v0]format=yuv420p[v]"]
    args = ["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src)]
    if info["has_audio"]:
        fc.append("[0:a]aresample=44100,aformat=channel_layouts=stereo,afade=t=in:d=0.04[a]")
    else:
        args += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
        fc.append("[1:a]anull[a]")
    r = run([*args, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-r", str(FPS), "-c:v", "libx264",
             "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", str(out)], timeout=600)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-600:])


def _freeze(clip: Path, t: float, out: Path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.3f}", "-i", str(clip), "-frames:v", "1", "-q:v", "2",
                    str(out)], check=True)


def _cues(track: dict, base: str) -> list[dict]:
    """Expresia urmează vocea: icnet → „gasp”, râs → „laugh”, apoi înapoi la expresia de bază."""
    cues = []
    for e in track.get("events", []):
        kind = {"laugh": "laugh", "gasp": "gasp", "sigh": "deadpan"}.get(e["type"])
        if kind:
            cues.append({"t": round(max(0, e["t"] - 0.05), 3), "expr": kind})
            cues.append({"t": round(e["t"] + e["dur"] + 0.05, 3), "expr": base})
    return cues


def _speech(text: str, lang: str, job: Path, engine: str) -> dict:
    tr = voice.speak(text, lang, ROOT / "voices" / "cache", engine=engine)
    src = ROOT / "voices" / "cache" / tr["audio"]
    shutil.copy2(src, job / tr["audio"])
    out = dict(tr)
    out["audio"] = f"render/{job.name}/{tr['audio']}"
    log(f"    voce {lang} ({tr['engine']}, {tr['duration']:.1f}s, clar {tr['match']:.0%}): {text[:60]}")
    return out


def build(cfg: dict, plan_path: Path, langs: list[str] | None = None, engine: str = "auto", safe_overlay: bool = False,
          out_dir: Path | None = None) -> list[Path]:
    plan = json.loads(Path(plan_path).read_text())
    langs = langs or list(cfg.get("languages", {}).keys()) or ["en"]
    lib = Library(cfg)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M")
    job = REMOTION / "public" / "render" / f"{stamp}-{Path(plan_path).stem}"
    job.mkdir(parents=True, exist_ok=True)
    out_dir = out_dir or data_dir(cfg, "renders")
    handles = {k: v.get("watermark", "") for k, v in cfg.get("languages", {}).items()}

    # 1) clipurile: tăiate, aduse la 1080x1920, plus cadrul înghețat din momentul-cheie
    prepared = []
    for i, c in enumerate(plan["cases"]):
        it = lib.items[c["clip"]]
        clip = job / f"clip{i}.mp4"
        _prep_clip(ROOT / it["path"], c["start"], c["end"], clip)
        peak = min(max(c.get("peak", c["end"]) - c["start"], 0.3), c["end"] - c["start"] - 0.05)
        _freeze(clip, peak, job / f"freeze{i}.jpg")
        prepared.append((it, clip, peak))
        log(f"  clip {i + 1}: {it.get('author', '')} {c['start']}–{c['end']}s, vârf {c.get('peak')}")

    outs = []
    for lang in langs:
        cases = []
        for i, c in enumerate(plan["cases"]):
            it, clip, peak = prepared[i]
            clip_frames = int(round((c["end"] - c["start"]) * FPS))
            live_line = c.get("live_line")
            live = _speech(live_line, lang, job, engine) if live_line else None
            talk = _speech(c["line"][lang], lang, job, engine)
            st = c["stamp"][lang]
            cases.append({
                "clip": f"render/{job.name}/{clip.name}",
                "clipFrames": clip_frames,
                "freezeImg": f"render/{job.name}/freeze{i}.jpg",
                "peakFrame": int(round(peak * FPS)),
                "credit": it.get("author", ""),
                "live": {"expr": c.get("live", "shock"), "speech": live},
                "stamp": {"label": st[0], "text": st[1]},
                "talk": {"speech": talk, "expr": c.get("expr", "talk"), "cues": _cues(talk, c.get("expr", "talk"))},
            })
        o = plan["outro"]
        outro = _speech(o["line"][lang], lang, job, engine)
        props = {
            "lang": lang,
            "hook": plan.get("hook", {}).get(lang, ""),
            "caseLabel": CASE_LABEL.get(lang, "CASE"),
            "cases": cases,
            "outro": {"speech": outro, "expr": o.get("expr", "proud"), "cues": _cues(outro, o.get("expr", "proud")),
                      "cta": o["cta"][lang], "handle": handles.get(lang, "")},
            "safeOverlay": safe_overlay,
        }
        pfile = job / f"props-{lang}.json"
        pfile.write_text(json.dumps(props, ensure_ascii=False))
        out = out_dir / f"{stamp}-{Path(plan_path).stem}-{lang}.mp4"
        log(f"  randez {lang} cu Remotion …")
        raw = job / f"raw-{lang}.mp4"
        r = subprocess.run(["npx", "remotion", "render", "src/index.ts", "Reel", str(raw), f"--props={pfile}",
                            "--log=error"], cwd=REMOTION, capture_output=True, text=True, timeout=3600)
        if r.returncode != 0:
            raise RuntimeError(f"Remotion: {r.stderr[-1500:] or r.stdout[-1500:]}")
        # volum egal pe toată durata (vocea, clipurile și efectele) la nivelul folosit de Reels/TikTok
        rr = run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-c:v", "copy", "-af",
                  "dynaudnorm=f=150:g=11:p=0.9,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "44100", "-c:a", "aac", "-b:a", "192k",
                  "-movflags", "+faststart", str(out)], timeout=900)
        if rr.returncode != 0:
            raise RuntimeError(rr.stderr[-800:])
        raw.unlink(missing_ok=True)
        # textul postării
        L = cfg.get("languages", {}).get(lang, {})
        names = []
        for it, _, _ in prepared:
            a = it.get("author", "")
            if a and a not in names:
                names.append(a)
        credit = L.get("credit", "🎥 {credits}").format(credits=", ".join(names) or "—")
        caption = "\n\n".join(x for x in [plan.get("caption", {}).get(lang) or props["hook"],
                                          plan.get("cta", {}).get(lang, ""), credit, " ".join(L.get("hashtags", []))] if x)
        out.with_suffix(".caption.txt").write_text(caption + "\n")
        outs.append(out)
        log(f"Gata: {out}")
    (out_dir / f"{stamp}-{Path(plan_path).stem}.plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    return outs
