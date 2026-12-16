"""Adaugă o piesă nouă în muzica episoadelor: o taie la 75 s, o aduce la -20 LUFS și îi măsoară ritmul
(tempo + prima bătaie) în remotion/public/kids/music/beats.json, ca tăieturile să cadă pe bătaie.

  python -m studio.kids_beats cale/piesa.mp3 "Titlul piesei"

Doar muzică cu licență CC0 sau CC BY (de ex. Kevin MacLeod, incompetech.com). După: titlul intră în
kids_match.TRACK_TITLE (pentru credit), numele fișierului în kids_learn.DIMS["music"], creditul în CREDITS.txt.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

MUSIC = Path(__file__).resolve().parent.parent / "remotion" / "public" / "kids" / "music"


def grid(path: Path) -> dict:
    """Tempo: bătăile găsite de librosa dau zona, filtrul pieptene pe anvelopa atacurilor o rafinează (±3%).
    Faza: media circulară a timpilor bătăilor față de perioadă. Verificat pe piesele din beats.json (sub 20 ms)."""
    import librosa
    y, sr = librosa.load(str(path), sr=44100, mono=True, duration=75)
    oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
    _, bt = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, hop_length=256, units="time")
    bt = np.asarray(bt)
    rough = 60 / float(np.median(np.diff(bt)))
    y22, sr22 = librosa.load(str(path), sr=22050, mono=True, duration=75)
    env = librosa.onset.onset_strength(y=y22, sr=sr22, hop_length=64)
    env = np.maximum(env - env.mean(), 0)
    t = np.arange(len(env)) * 64 / sr22
    bpms = np.arange(rough * 0.97, rough * 1.03, 0.01)
    conf = np.array([abs((env * np.exp(2j * np.pi * t * b / 60)).sum()) for b in bpms]) / env.sum()
    bpm = float(bpms[int(conf.argmax())])
    per = 60 / bpm
    z = np.exp(2j * np.pi * bt / per).mean()
    off = (np.angle(z) / (2 * np.pi) * per) % per
    return {"bpm": round(bpm, 3), "period": round(per, 5), "offset": round(float(off), 4), "conf": round(float(conf.max()), 3)}


def add(src: Path, title: str) -> str:
    name = re.sub(r"[^a-z0-9]+", "-", src.stem.lower()).strip("-") + ".mp3"
    dst = MUSIC / name
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-t", "75", "-i", str(src), "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", meas)[-1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "75", "-i", str(src), "-af", f"volume={-20 - lufs:.2f}dB,afade=t=out:st=73:d=2",
                    "-ac", "2", "-b:a", "160k", str(dst)], check=True)
    beats = json.loads((MUSIC / "beats.json").read_text())
    g = grid(dst)
    beats[name] = {k: g[k] for k in ("bpm", "period", "offset")}
    (MUSIC / "beats.json").write_text(json.dumps(beats, indent=1))
    sure = "ritm clar" if g["conf"] >= 0.12 else "RITM NESIGUR (conf sub 0.12): alege altă piesă sau corectează manual"
    print(f"{name}: {title} | {g} | {sure}")
    return name


if __name__ == "__main__":
    add(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else Path(sys.argv[1]).stem)
