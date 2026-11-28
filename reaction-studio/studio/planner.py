"""Planul unui video: ce clipuri intră, în ce ordine și cu ce reacție.

`auto_plan` alege singur (după mișcare/sunet). Claude poate apoi edita `plan.json`
după ce se uită la foile de contact — asta dă cele mai bune potriviri.
"""
from __future__ import annotations

import datetime as dt
import json
import random
from pathlib import Path

from .util import ROOT, Library, data_dir, log

SHOCKING = ["shock", "cringe", "worried"]
SKILL = ["approve", "confused", "laugh"]
SLOPPY = ["notes", "facepalm", "angry", "disappointed"]
ENDINGS = ["disappointed", "facepalm", "notes"]


def _pick_reaction(shot: dict, prev: str | None, rnd: random.Random) -> str:
    if shot.get("spike", 0) > 1.6:
        pool = SHOCKING + ["cringe", "shock"]
    elif shot.get("activity", 0) > 12:
        pool = SKILL + ["shock"]
    else:
        pool = SLOPPY + ["confused"]
    pool = [p for p in pool if p != prev] or pool
    return rnd.choice(pool)


def auto_plan(cfg: dict, n_clips: int | None = None, layout: str | None = None, ids: list[str] | None = None,
              seed: int | None = None, title: str | None = None, max_per_src: int | None = None) -> Path:
    v = cfg.get("video", {})
    n_clips = n_clips or v.get("clips_per_video", 4)
    layout = layout or v.get("layout", "cut")
    lib = Library(cfg)
    rnd = random.Random(seed if seed is not None else dt.date.today().toordinal())
    items = [lib.items[i] for i in ids] if ids else lib.by_status("scanned")
    used = {tuple(u) for it in lib.items.values() for u in it.get("used_shots", [])}
    cands = []
    for it in items:
        for k, s in enumerate(it.get("shots", [])):
            if s.get("static") or (it["id"], s["shot"][0]) in used:
                continue
            cands.append((s["score"] + rnd.random() * 0.3, it, s))
    cands.sort(key=lambda c: -c[0])
    per_src: dict[str, int] = {}
    chosen = []
    max_per_src = max_per_src or v.get("max_clips_per_source", 2)
    for _, it, s in cands:
        if per_src.get(it["id"], 0) >= max_per_src:
            continue
        per_src[it["id"]] = per_src.get(it["id"], 0) + 1
        chosen.append((it, s))
        if len(chosen) >= n_clips:
            break
    if not chosen:
        raise SystemExit("Nu am clipuri analizate nefolosite. Rulează întâi: rs.py find / fetch / scan (sau pune video-uri în inbox/).")

    segs, prev = [], None
    for i, (it, s) in enumerate(chosen):
        r = _pick_reaction(s, prev, rnd)
        if i == len(chosen) - 1 and v.get("end_on_disappointment", True):
            r = rnd.choice([e for e in ENDINGS if e != prev] or ENDINGS)
        segs.append({
            "clip": it["id"], "src": it["path"], "start": s["start"], "end": s["end"], "peak": s["peak"],
            "reaction": r, "reaction_len": v.get("reaction_len", 2.2), "caption": "",
            "credit": {"platform": it.get("platform"), "author": it.get("author"), "url": it.get("url")},
        })
        prev = r
    plan = {
        "title": title if title is not None else v.get("title", ""),
        "layout": layout,
        "character": cfg.get("character", {}).get("pack", "characters/nea-costel"),
        "music": v.get("music", "auto"),
        "segments": segs,
    }
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = data_dir(cfg, "plans") / f"plan-{stamp}.json"
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    log(f"Plan: {out.relative_to(ROOT)} ({len(segs)} clipuri, layout {layout})")
    return out


def mark_used(cfg: dict, plan: dict, render_path: Path):
    lib = Library(cfg)
    for s in plan["segments"]:
        it = lib.items.get(s["clip"])
        if not it:
            continue
        shot0 = next((sh["shot"][0] for sh in it.get("shots", []) if sh["start"] <= s["start"] <= sh["shot"][1]),
                     s["start"])
        it.setdefault("used_shots", []).append([it["id"], shot0])
        it.setdefault("used_in", []).append(render_path.name)
    lib.save()
