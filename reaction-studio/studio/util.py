from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _find_font(names: list[str]) -> str:
    dirs = ["/usr/share/fonts", "/Library/Fonts", "/System/Library/Fonts", str(Path.home() / "Library/Fonts"),
            "C:/Windows/Fonts", str(ROOT / "assets")]
    for d in dirs:
        p = Path(d)
        if not p.exists():
            continue
        for n in names:
            hit = next(p.rglob(n), None)
            if hit:
                return str(hit)
    return names[0]


FONT_BOLD = _find_font(["Montserrat-ExtraBold.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"])


def log(msg: str):
    print(msg, file=sys.stderr, flush=True)


def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_config(path: Path | None = None, niche: str | None = None) -> dict:
    path = Path(path or ROOT / "config.toml")
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
    niche = niche or cfg.get("niche")
    if niche:
        npath = ROOT / "niches" / f"{niche}.toml"
        if not npath.exists():
            raise SystemExit(f"Nu există profilul de nișă {npath.relative_to(ROOT)}")
        with open(npath, "rb") as f:
            prof = tomllib.load(f)
        cfg = _merge(cfg, prof)
        cfg["niche_info"] = prof.get("niche", {}) if isinstance(prof.get("niche"), dict) else {}
        cfg["niche"] = niche
    cfg["_root"] = str(ROOT)
    return cfg


def used_path(cfg: dict) -> Path:
    p = ROOT / cfg.get("paths", {}).get("used", "state/used.json")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def load_used(cfg: dict) -> dict:
    p = used_path(cfg)
    return json.loads(p.read_text()) if p.exists() else {"shots": [], "clips": {}}


def save_used(cfg: dict, used: dict):
    used_path(cfg).write_text(json.dumps(used, ensure_ascii=False, indent=1))


def data_dir(cfg: dict, *parts) -> Path:
    """Fiecare nișă își ține separat clipurile, analizele și video-urile: data/<nișă>/…"""
    p = ROOT / cfg.get("paths", {}).get("data", "data") / (cfg.get("niche") or "default")
    p = p.joinpath(*parts)
    p.mkdir(parents=True, exist_ok=True)
    return p


class Library:
    """Evidența clipurilor: găsite → descărcate → scanate → folosite."""

    def __init__(self, cfg: dict):
        self.path = data_dir(cfg) / "library.json"
        self.items: dict[str, dict] = json.loads(self.path.read_text()) if self.path.exists() else {}

    def save(self):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.items, ensure_ascii=False, indent=1))
        tmp.replace(self.path)

    def add(self, item: dict) -> bool:
        if item["id"] in self.items:
            return False
        item.setdefault("status", "found")
        self.items[item["id"]] = item
        return True

    def by_status(self, *status) -> list[dict]:
        return [v for v in self.items.values() if v.get("status") in status]


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(path: Path) -> dict:
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
             "-of", "json", str(path)])
    d = json.loads(r.stdout or "{}")
    info = {"duration": float(d.get("format", {}).get("duration", 0) or 0), "has_audio": False, "w": 0, "h": 0}
    for s in d.get("streams", []):
        if s.get("codec_type") == "video" and not info["w"]:
            info["w"], info["h"] = s.get("width", 0), s.get("height", 0)
        if s.get("codec_type") == "audio":
            info["has_audio"] = True
    return info


def ytdlp_cmd() -> list[str]:
    exe = shutil.which("yt-dlp")
    base = [exe] if exe else [sys.executable, "-m", "yt_dlp"]
    if shutil.which("node") and not shutil.which("deno"):
        base += ["--js-runtimes", "node"]
    return base


def env(name: str, default: str = "") -> str:
    return os.environ.get(name, default)
