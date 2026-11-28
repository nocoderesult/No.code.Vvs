"""Planul unui video: ce clipuri intră, în ce ordine și cu ce reacție.

`auto_plan` alege singur (după mișcare/sunet). Claude poate apoi edita `plan.json`
după ce se uită la foile de contact — asta dă cele mai bune potriviri.
"""
from __future__ import annotations

import datetime as dt
import json
import random
from pathlib import Path

from .util import ROOT, Library, data_dir, load_used, log, save_used

POOLS = {
    "sudden": ["shock", "cringe", "worried", "shock"],
    "active": ["approve", "confused", "laugh", "shock"],
    "calm": ["notes", "facepalm", "angry", "disappointed", "confused"],
    "endings": ["disappointed", "facepalm", "notes"],
}


def _pick_reaction(shot: dict, prev: str | None, rnd: random.Random, pools: dict) -> str:
    if shot.get("spike", 0) > 1.6:
        pool = pools["sudden"]
    elif shot.get("activity", 0) > 12:
        pool = pools["active"]
    else:
        pool = pools["calm"]
    pool = [p for p in pool if p != prev] or pool
    return rnd.choice(pool)


def pick_texts(cfg: dict, rnd: random.Random, title: str | None = None) -> dict:
    """Titlu + îndemn pentru fiecare limbă din profilul nișei."""
    langs = cfg.get("languages", {})
    out = {}
    for lang, L in langs.items():
        out[lang] = {"title": title if title is not None else rnd.choice(L.get("titles", [""]) or [""]),
                     "cta": rnd.choice(L.get("cta", [""]) or [""])}
    return out


def auto_plan(cfg: dict, n_clips: int | None = None, layout: str | None = None, ids: list[str] | None = None,
              seed: int | None = None, title: str | None = None, max_per_src: int | None = None) -> Path:
    v = cfg.get("video", {})
    n_clips = n_clips or v.get("clips_per_video", 4)
    layout = layout or v.get("layout", "cut")
    lib = Library(cfg)
    rnd = random.Random(seed if seed is not None else dt.date.today().toordinal())
    items = [lib.items[i] for i in ids] if ids else lib.by_status("scanned")
    used = {tuple(u) for it in lib.items.values() for u in it.get("used_shots", [])}
    used |= {tuple(u) for u in load_used(cfg)["shots"]}
    pools = {**POOLS, **cfg.get("planner", {})}
    cands = []
    for it in items:
        for k, s in enumerate(it.get("shots", [])):
            if s.get("static") or (it["id"], s["shot"][0]) in used:
                continue
            cands.append((s["score"] + rnd.random() * 0.3, it, s))
    cands.sort(key=lambda c: -c[0])
    per_src: dict[str, int] = {}
    per_author: dict[str, int] = {}
    chosen = []
    max_per_src = max_per_src or v.get("max_clips_per_source", 2)
    max_per_author = v.get("max_clips_per_author", 1)
    for _, it, s in cands:
        author = it.get("author") or it["id"]
        if per_src.get(it["id"], 0) >= max_per_src or (author and per_author.get(author, 0) >= max_per_author
                                                         and it.get("platform") != "inbox"):
            continue
        per_src[it["id"]] = per_src.get(it["id"], 0) + 1
        per_author[author] = per_author.get(author, 0) + 1
        chosen.append((it, s))
        if len(chosen) >= n_clips:
            break
    if not chosen:
        raise SystemExit("Nu am clipuri analizate nefolosite. Rulează întâi: rs.py find / fetch / scan (sau pune video-uri în inbox/).")

    segs, prev = [], None
    for i, (it, s) in enumerate(chosen):
        r = _pick_reaction(s, prev, rnd, pools)
        if i == len(chosen) - 1 and (v.get("end_on_disappointment") or cfg.get("planner", {}).get("endings")):
            r = rnd.choice([e for e in pools["endings"] if e != prev] or pools["endings"])
        segs.append({
            "clip": it["id"], "src": it["path"], "start": s["start"], "end": s["end"], "peak": s["peak"],
            "shot0": s["shot"][0],
            "reaction": r, "reaction_len": v.get("reaction_len", 2.2), "caption": "",
            "credit": {"platform": it.get("platform"), "author": it.get("author"), "url": it.get("url")},
        })
        prev = r
    plan = {
        "niche": cfg.get("niche", ""),
        "texts": pick_texts(cfg, rnd, title),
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
    """Ține minte clipurile folosite: în biblioteca locală și în state/used.json (care intră în git)."""
    lib = Library(cfg)
    state = load_used(cfg)
    for s in plan["segments"]:
        it = lib.items.get(s["clip"])
        shot0 = s.get("shot0")
        if shot0 is None:
            shot0 = next((sh["shot"][0] for sh in (it or {}).get("shots", [])
                          if sh["shot"][0] <= s["start"] <= sh["shot"][1]), s["start"])
        state["shots"].append([s["clip"], shot0])
        state["clips"][s["clip"]] = s.get("credit", {}).get("url") or s["src"]
        if it:
            it.setdefault("used_shots", []).append([it["id"], shot0])
            it.setdefault("used_in", []).append(render_path.name)
    lib.save()
    save_used(cfg, state)
