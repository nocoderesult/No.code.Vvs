"""Distractatronul nostru: unde s-ar uita un copil mic în altă parte?

Moonbug (CoComelon) își testează episoadele cu „Distractatron”: copilul se uită la episod pe un ecran mare, iar alături
rulează un ecran mic cu ceva banal (oameni care fac treburi prin casă). Momentul în care privirea fuge spre ecranul mic
e notat, iar scena aceea e refăcută (surse în docs/KNOWHOW.md, „Jurnal de unelte și metode”). Noi nu avem copii în
fața ecranului, așa că măsurăm ce le ține atenția: mișcare pe ecran și sunete noi. Un clip bun pentru 1–3 ani nu are
găuri: în fiecare clipă se mișcă ceva sau se aude ceva nou, cu măsură (pauzele în care copilul răspunde rămân, dar și
în ele se mișcă ceva). Mai măsurăm prima secundă (cârligul) și finalul: dacă sunetul se stinge (semn că s-a terminat,
deci derulezi mai departe) și cât de bine se leagă ultimul cadru de primul (clipul pornește din nou, ca o buclă).

  python -m studio.kids_attention clip.mp4 [alt.mp4 ...]     # raport pentru fiecare clip
  python -m studio.kids_attention a.mp4 b.mp4 --json out.json
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

FPS = 30
W, H = 135, 240  # cadrele, micșorate (destul pentru mișcare)
PIX = 10  # cât trebuie să se schimbe un pixel (din 255) ca să conteze
MOVE = 0.012  # o parte din ecran care se mișcă (1,2%) = mișcare pe care o vede copilul
DULL = 1.0  # secunde fără mișcare și fără sunet nou = gaură (aici privirea fuge)
HOOK = 1.0  # prima secundă


def frames(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={FPS},scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)


def audio(path: Path, sr: int = 22050) -> tuple[np.ndarray, int]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32), sr


def spans(mask: np.ndarray, min_len: int) -> list[tuple[int, int]]:
    """Intervalele [a, b) în care mask e adevărat cel puțin min_len cadre."""
    out, a = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and a is None:
            a = i
        elif not m and a is not None:
            if i - a >= min_len:
                out.append((a, i))
            a = None
    return out


def audit(path: Path) -> dict:
    import librosa

    fr = frames(path)
    n = len(fr)
    diff = np.abs(np.diff(fr, axis=0))
    moved = np.concatenate([[1.0], (diff > PIX).mean(axis=(1, 2))])  # partea din ecran care s-a schimbat, pe cadru
    y, sr = audio(path)
    hop = sr // FPS
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units="frames")
    rms = librosa.feature.rms(y=y, frame_length=2 * hop, hop_length=hop)[0]
    db = 20 * np.log10(np.maximum(rms, 1e-5))
    m = min(n, len(db))
    new_sound = np.zeros(n, bool)
    for k in on:  # un sunet nou ține atenția cam o jumătate de secundă
        new_sound[k: k + FPS // 2] = True
    alive = (moved >= MOVE) | new_sound
    holes = spans(~alive, int(DULL * FPS))
    hook = slice(0, int(HOOK * FPS))
    tail = slice(max(0, m - FPS), m)
    first_sound = next((int(k) for k in on), None)
    loop = float(np.abs(fr[-1] - fr[0]).mean())  # 0 = ultimul cadru e la fel ca primul (bucla nu se vede)
    rep = {
        "clip": path.name,
        "seconds": round(n / FPS, 1),
        "alive": round(float(alive.mean()), 3),  # cât din clip ține atenția (mișcare sau sunet nou)
        "moving": round(float((moved >= MOVE).mean()), 3),
        "sounds_per_10s": round(len(on) / (n / FPS) * 10, 1),
        "holes": [(round(a / FPS, 2), round((b - a) / FPS, 2)) for a, b in holes],  # (când începe, cât ține), secunde
        "hole_seconds": round(sum(b - a for a, b in holes) / FPS, 1),
        "hook_moving": round(float(moved[hook].mean()), 3),
        "hook_first_sound": None if first_sound is None else round(first_sound / FPS, 2),
        "end_db": round(float(np.median(db[tail])), 1),  # cât de tare e ultima secundă (sub -40 dB: liniște, „s-a terminat”)
        "end_fades": bool(np.median(db[tail]) < np.median(db[:m]) - 12),
        "loop_diff": round(loop, 1),
    }
    return rep


def explain(r: dict) -> str:
    holes = ", ".join(f"{a:.1f}s ({d:.1f}s)" for a, d in r["holes"]) or "niciuna"
    lines = [
        f"{r['clip']}: {r['seconds']} s",
        f"  ține atenția {r['alive'] * 100:.0f}% din timp (mișcare {r['moving'] * 100:.0f}%, {r['sounds_per_10s']} sunete noi la 10 s)",
        f"  găuri de peste {DULL:.0f} s fără mișcare și fără sunet nou: {holes} — în total {r['hole_seconds']} s",
        f"  prima secundă: se mișcă {r['hook_moving'] * 100:.1f}% din ecran pe cadru, primul sunet la "
        f"{'—' if r['hook_first_sound'] is None else str(r['hook_first_sound']) + ' s'}",
        f"  finalul: {r['end_db']} dB{' (se stinge: semn că s-a terminat)' if r['end_fades'] else ''}; "
        f"ultimul cadru față de primul: {r['loop_diff']} (0 = buclă perfectă)",
    ]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    out = None
    if "--json" in argv:
        i = argv.index("--json")
        out = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    reps = [audit(Path(a)) for a in argv]
    for r in reps:
        print(explain(r))
    if out:
        out.write_text(json.dumps(reps, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
