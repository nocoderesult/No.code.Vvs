#!/usr/bin/env python3
"""Reaction Studio — caută clipuri, le descarcă, le analizează și face video-uri cu personajul care reacționează.

Comenzi rapide:
  python rs.py doctor                      verifică ce merge pe calculatorul ăsta
  python rs.py character build             desenează personajul și toate reacțiile (gratuit)
  python rs.py run                         tot fluxul: caută → descarcă → analizează → plan → video
  python rs.py add <fișier-sau-link>       adaugă un clip anume
  python rs.py plan / render <plan.json>   pași separați (ca să poți edita planul înainte)
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from studio.util import ROOT, Library, data_dir, env, load_config, log, run, ytdlp_cmd  # noqa: E402


def cmd_doctor(cfg, a):
    ok = lambda b: "✅" if b else "❌"
    print(f"{ok(shutil.which('ffmpeg'))} ffmpeg")
    r = run(ytdlp_cmd() + ["--version"])
    print(f"{ok(r.returncode == 0)} yt-dlp {r.stdout.strip()}")
    print(f"{ok(shutil.which('node') or shutil.which('deno'))} node/deno (YouTube îl cere pentru descărcare)")
    try:
        import numpy, PIL  # noqa: F401
        print("✅ numpy + Pillow")
    except ImportError:
        print("❌ numpy/Pillow — rulează: pip install -r requirements.txt")
    pack = ROOT / cfg.get("character", {}).get("pack", "characters/nea-costel")
    print(f"{ok((pack / 'character.json').exists())} personaj: {pack.relative_to(ROOT)}")
    print(f"{ok(env('APIFY_TOKEN'))} APIFY_TOKEN (TikTok / Instagram / Facebook)")
    print(f"{ok(env('FAL_KEY'))} FAL_KEY (vocea ElevenLabs; în cloud cheia o pune proxy-ul)")
    print(f"{ok((ROOT / 'voices' / 'en_US-joe-medium.onnx').exists())} voci locale Piper (python rs.py voices)")
    print(f"{ok((ROOT / 'remotion' / 'node_modules').exists())} Remotion (cd remotion && npm install)")
    if a.net:
        r = run(ytdlp_cmd() + ["--flat-playlist", "-J", "ytsearch1:construction fail"], timeout=120)
        print(f"{ok(r.returncode == 0)} căutare YouTube")
        r = run(ytdlp_cmd() + ["--simulate", "-f", "b", "https://www.youtube.com/shorts/yPcpwTMgjLM"], timeout=120)
        msg = "" if r.returncode == 0 else " → " + (r.stderr.strip().splitlines() or ["?"])[-1][:120]
        print(f"{ok(r.returncode == 0)} descărcare YouTube{msg}")


def cmd_character(cfg, a):
    from studio.character import build_pack
    pack = ROOT / (a.pack or cfg.get("character", {}).get("pack", "characters/nea-costel"))
    look = dict(cfg.get("character", {}).get("look", {}))
    if a.name:
        look["name"] = a.name
    if a.badge:
        look["badge"] = a.badge
    if a.action == "build":
        only = a.only.split(",") if a.only else None
        log(f"Desenez personajul în {pack.relative_to(ROOT)} …")
        build_pack(pack, look, only)
        log(f"Gata. Previzualizare: {(pack / 'preview.jpg').relative_to(ROOT)}")
    elif a.action == "ai":
        from studio.fal_pack import build_ai_pack
        only = a.only.split(",") if a.only else None
        target = ROOT / (a.pack or cfg.get("ai", {}).get("pack", "characters/nea-costel-ai"))
        build_ai_pack(cfg, target, a.style, a.yes, only)
    elif a.action == "avatar":
        from studio.character import avatar
        out = pack / "avatar.png"
        avatar(out, look)
        log(f"Poza de profil: {out.relative_to(ROOT)}")
    elif a.action == "list":
        meta = json.loads((pack / "character.json").read_text())
        print(f"{meta['name']} ({meta.get('kind')}):")
        for k, v in meta["reactions"].items():
            print(f"  {k:13s} {v['label']}  —  {v.get('use', '')}")


def cmd_find(cfg, a):
    from studio.sources import find
    find(cfg, a.query, a.sources.split(",") if a.sources else None, a.limit)


def cmd_fetch(cfg, a):
    from studio.fetch import fetch
    fetch(cfg, a.limit, a.id)


def cmd_add(cfg, a):
    from studio.fetch import add_file_or_url, fetch
    ids = [add_file_or_url(cfg, t) for t in a.targets]
    need = [i for i in ids if Library(cfg).items[i]["status"] == "found"]
    if need:
        fetch(cfg, ids=need)
    if not a.no_scan:
        from studio.scan import scan
        scan(cfg, ids=[i for i in ids if Library(cfg).items[i]["status"] == "downloaded"])
    print("\n".join(ids))


def cmd_scan(cfg, a):
    from studio.scan import scan
    scan(cfg, a.id, a.force)


def cmd_overview(cfg, a):
    from studio.scan import overview
    print(overview(cfg, a.per_clip))


def cmd_plan(cfg, a):
    from studio.planner import auto_plan
    p = auto_plan(cfg, a.clips, a.layout, a.id, a.seed, a.title, a.per_source)
    print(p)


def cmd_render(cfg, a):
    from studio.render import render
    for o in render(cfg, Path(a.plan), Path(a.out) if a.out else None, mark=not a.no_mark):
        print(o)


def cmd_run(cfg, a):
    from studio.fetch import fetch
    from studio.planner import auto_plan
    from studio.render import render
    from studio.scan import scan
    from studio.sources import find
    if not a.no_find:
        find(cfg)
    fetch(cfg)
    scan(cfg)
    outs = []
    for i in range(a.videos):
        try:
            plan = auto_plan(cfg, a.clips, a.layout, seed=None if i == 0 else i * 7919)
        except SystemExit as e:
            log(str(e))
            break
        outs += render(cfg, plan)
    print("\n".join(str(o) for o in outs))


VOICE_FILES = {
    "en_US-joe-medium": "en/en_US/joe/medium/en_US-joe-medium",
    "ro_RO-mihai-medium": "ro/ro_RO/mihai/medium/ro_RO-mihai-medium",
}


def cmd_voices(cfg, a):
    """Descarcă vocile locale gratuite (Piper) de pe HuggingFace, ~60 MB fiecare."""
    import urllib.request
    d = ROOT / "voices"
    d.mkdir(exist_ok=True)
    for name, path in VOICE_FILES.items():
        for ext in (".onnx", ".onnx.json"):
            f = d / f"{name}{ext}"
            if not f.exists():
                log(f"  descarc {f.name} …")
                urllib.request.urlretrieve(f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{path}{ext}", f)
    log("Vocile sunt gata.")


def cmd_reel(cfg, a):
    from studio.reel import build
    langs = a.langs.split(",") if a.langs else None
    for o in build(cfg, Path(a.plan), langs, a.engine, a.safe):
        print(o)


def cmd_top(cfg, a):
    from studio.countdown import build
    langs = a.langs.split(",") if a.langs else None
    for o in build(cfg, Path(a.plan), langs, a.engine, a.safe):
        print(o)


def cmd_status(cfg, a):
    lib = Library(cfg)
    counts = {}
    for it in lib.items.values():
        counts[it.get("status")] = counts.get(it.get("status"), 0) + 1
    free = sum(1 for it in lib.by_status("scanned") for s in it.get("shots", []) if not s.get("static")) - \
        sum(len(it.get("used_shots", [])) for it in lib.items.values())
    print(f"Nișa activă: {cfg.get('niche')} — {cfg.get('niche_info', {}).get('label', '')}")
    print("Bibliotecă:", ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) or "goală")
    print(f"Momente bune încă nefolosite: ~{max(free, 0)}")
    rd = data_dir(cfg, "renders")
    vids = sorted(rd.glob("*.mp4"))[-10:]
    if vids:
        print("Ultimele video-uri:")
        for v in vids:
            print("  ", v.relative_to(ROOT))


def main():
    ap = argparse.ArgumentParser(description="Reaction Studio")
    ap.add_argument("--config", help="alt fișier de configurare (implicit config.toml)")
    ap.add_argument("--niche", help="profilul de nișă din niches/ (implicit cel din config.toml)")
    sp = ap.add_subparsers(dest="cmd", required=True)

    p = sp.add_parser("doctor"); p.add_argument("--net", action="store_true", help="testează și accesul la YouTube")
    p.set_defaults(fn=cmd_doctor)

    p = sp.add_parser("character")
    p.add_argument("action", choices=["build", "ai", "list", "avatar"])
    p.add_argument("--pack"); p.add_argument("--only", help="ex: shock,notes")
    p.add_argument("--name"); p.add_argument("--badge"); p.add_argument("--style")
    p.add_argument("--yes", action="store_true", help="confirmă costul pentru pachetul AI")
    p.set_defaults(fn=cmd_character)

    p = sp.add_parser("find"); p.add_argument("-q", "--query", action="append")
    p.add_argument("--sources", help="youtube,tiktok,instagram,facebook,links,inbox"); p.add_argument("--limit", type=int)
    p.set_defaults(fn=cmd_find)

    p = sp.add_parser("fetch"); p.add_argument("--limit", type=int); p.add_argument("--id", action="append")
    p.set_defaults(fn=cmd_fetch)

    p = sp.add_parser("add"); p.add_argument("targets", nargs="+"); p.add_argument("--no-scan", action="store_true")
    p.set_defaults(fn=cmd_add)

    p = sp.add_parser("scan"); p.add_argument("--id", action="append"); p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_scan)

    p = sp.add_parser("overview", help="o imagine cu cele mai bune momente din toate clipurile nefolosite")
    p.add_argument("--per-clip", type=int, default=2); p.set_defaults(fn=cmd_overview)

    p = sp.add_parser("plan"); p.add_argument("--clips", type=int); p.add_argument("--layout", choices=["cut", "split"])
    p.add_argument("--id", action="append"); p.add_argument("--seed", type=int); p.add_argument("--title")
    p.add_argument("--per-source", type=int, help="câte clipuri maxim din același video sursă")
    p.set_defaults(fn=cmd_plan)

    p = sp.add_parser("render"); p.add_argument("plan"); p.add_argument("--out")
    p.add_argument("--no-mark", action="store_true", help="nu marca clipurile ca folosite")
    p.set_defaults(fn=cmd_render)

    p = sp.add_parser("run"); p.add_argument("--clips", type=int); p.add_argument("--layout", choices=["cut", "split"])
    p.add_argument("--videos", type=int, default=1); p.add_argument("--no-find", action="store_true")
    p.set_defaults(fn=cmd_run)

    p = sp.add_parser("voices", help="descarcă vocile gratuite (Piper) pentru EN și RO"); p.set_defaults(fn=cmd_voices)

    p = sp.add_parser("reel", help="montaj top cu Remotion: Doc Max vorbește, subtitrări, ștampile (EN + RO)")
    p.add_argument("plan"); p.add_argument("--langs", help="ex: en,ro (implicit toate limbile nișei)")
    p.add_argument("--engine", default="auto", choices=["auto", "elevenlabs", "piper"], help="vocea (auto = ElevenLabs, altfel Piper)")
    p.add_argument("--safe", action="store_true", help="desenează zonele acoperite de Instagram (pentru verificare)")
    p.set_defaults(fn=cmd_reel)

    p = sp.add_parser("top", help="video de ~1 min „TOP 8” cu Doc Max (teaser, faze, reluări comentate, final)")
    p.add_argument("plan"); p.add_argument("--langs"); p.add_argument("--safe", action="store_true")
    p.add_argument("--engine", default="auto", choices=["auto", "elevenlabs", "piper"])
    p.set_defaults(fn=cmd_top)

    p = sp.add_parser("status"); p.set_defaults(fn=cmd_status)

    a = ap.parse_args()
    cfg = load_config(Path(a.config) if a.config else None, a.niche)
    a.fn(cfg, a)


if __name__ == "__main__":
    main()
