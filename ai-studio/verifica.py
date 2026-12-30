"""Verificarea unui clip gata: date tehnice, tăria sunetului, începutul, mișcarea, săriturile, legătura final → început, locul și timpul fiecărui text.
Ia de la Blup doar funcția pentru începutul sunetului (reaction-studio/studio/kids_film_check.py), fără să schimbe ceva acolo. Lasă și foile cu cadre,
de privit cu ochiul: nimic nu se arată doar pe baza cifrelor.

    python verifica.py clip.mp4 montaj.tsx plan.json foi/      montaj în Remotion: textele se citesc din cod
    python verifica.py clip.mp4 montaj.json - foi/             orice alt montaj: {"cadre": N, "texte": [[de, până, "text", y sus, y jos, lățime, "propoziția"], …], "schimbari": [cadre], "titlu": [y sus, y jos],
                                                       "blitz": [cadre cu blitz voit], "ingaduite": {"textul": "de ce are voie să iasă din zona sigură sau să aibă peste trei cuvinte"},
                                                       "repezi": {"textul": "de ce are voie până la 20 de semne pe secundă"}}"""
import json, re, subprocess, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "reaction-studio"))
from studio.kids_film_check import inceput  # noqa: E402

FPS, W, H = 30, 108, 192
v, foi, o = Path(sys.argv[1]), Path(sys.argv[4]), []; gata = json.loads(Path(sys.argv[2]).read_text()) if sys.argv[2].endswith(".json") else None
tsx, latimi = ("", {}) if gata else (Path(sys.argv[2]).read_text(), json.loads(Path(sys.argv[3]).read_text())["latimi"])
N = gata["cadre"] if gata else int(re.search(r"CADRE = (\d+)", tsx)[1])
ff = lambda *a, text=True: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *a], capture_output=True, text=text)

# ---- fișierul și sunetul
j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(v)], capture_output=True, text=True, check=True).stdout)
im, su = (next(s for s in j["streams"] if s["codec_type"] == t) for t in ("video", "audio"))
fapt = (im["codec_name"], im["width"], im["height"], im["pix_fmt"], im["r_frame_rate"], int(im["nb_frames"]), im.get("color_space"), su["codec_name"], su["sample_rate"], su["channels"])
print("  ", *fapt, f'| {float(j["format"]["duration"]):.2f} s, {v.stat().st_size / 1e6:.1f} MB')
astept = ("hevc", 2160, 3840, "yuv420p10le") if gata and gata.get("4k") else ("h264", 1080, 1920, "yuv420p")
if fapt != (*astept, "30/1", N, "bt709", "aac", "48000", 2): o.append(f"date tehnice neașteptate: {fapt}")
if not 20 <= float(j["format"]["duration"]) <= 30: o.append("durata nu e între 20 și 30 de secunde")
e = ff("-i", str(v), "-af", "ebur128=peak=true", "-f", "null", "-").stderr
lufs, vf = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1]); print(f"   {lufs} LUFS, vârf {vf} dBFS")
if not -15.5 <= lufs <= -12.5 or vf > -.8: o.append("tăria sunetului")
o += inceput(v)

# ---- textele: în zona sigură, unul singur pe ecran, 1–3 cuvinte, destul timp de citit (cel mult 17 semne pe secundă, cel puțin 0,65 s)
if gata:
    T = [(*x[:6], x[6] if len(x) > 6 else x[2]) for x in sorted(gata["texte"], key=lambda x: x[0])]
else:
    rand = lambda r: [(a, int(m) if m else None) for a, m in re.findall(r't: "([^"]+)"(?:, lime: true)?(?:, max: (\d+))?', r)]
    Y = int(re.search(r"const Y = (\d+)", tsx)[1])
    R = [(int(a), int(b), Y, 850, rand(r)) for a, b, r in re.findall(r"\[(\d+), (\d+), (\[.*?\])\],\n", tsx)]
    R += [(max(0, int(a)), int(b), int(y), int(l), rand(r)) for a, b, y, l, r in re.findall(r"de=\{(-?\d+)\} pana=\{(\d+)\} y=\{(\d+)\} lat=\{(\d+)\}.*?r=\{(\[.*?\])\}", tsx)]; R.sort(); T = []
    for a, b, y, l, r in R:
        t = " ".join(x for x, _ in r); px = [min(m or (104 if len(r) > 1 else 120), l / sum(latimi[c] for c in x)) for x, m in r]
        lat, inalt = max(p * (sum(latimi[c] for c in x) + .6) for p, (x, _) in zip(px, r)), sum(p * 1.54 for p in px) + 12 * (len(r) - 1); T.append((a, b, t, y - inalt / 2, y + inalt / 2, lat, t))
for n, (a, b, t, y0, y1, lat, prop) in enumerate(T):   # bucățile aceleiași propoziții (vin pe voce, 1–3 cuvinte odată) pot sta împreună; două propoziții diferite, nu (cel mult două cadre, cât trece una în alta)
    s = (b - a) / FPS
    print(f"   {a / FPS:5.2f}–{b / FPS:5.2f} s  {t:20s} {s:.2f} s, {len(t) / s:4.1f} semne/s | y {y0:.0f}–{y1:.0f}, lat {lat:.0f}")
    repede = (gata or {}).get("repezi", {}).get(t)
    if s < .65 or len(t) / s > (20 if repede else 17): o.append(f"text prea scurt pe ecran: {t}")
    elif len(t) / s > 17: print(f"         ↳ peste 17 semne pe secundă, îngăduit: {repede}")
    motiv = (gata or {}).get("ingaduite", {}).get(t)
    if len(t.split()) > 3: print(f"         ↳ peste trei cuvinte, îngăduit: {motiv}") if motiv else o.append(f"text de peste trei cuvinte: {t}")
    if any(b > c + 2 and prop != q for c, _, _, _, _, _, q in T[n + 1:]) or (not gata and n == len(T) - 1 and b > N): o.append(f"două texte odată, la cadrul {b}")
    if y0 < 285 or y1 > 1635 or lat > 960:
        print(f"         ↳ iese din zona sigură, îngăduit: {motiv}") if motiv else o.append(f"text în afara zonei sigure: {t}")

# ---- imaginea, cadru cu cadru, la rezoluție mică
F = np.frombuffer(ff("-v", "error", "-i", str(v), "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-", text=False).stdout, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
d, lum, std = np.abs(np.diff(F, axis=0)).mean((1, 2, 3)), F.mean((1, 2, 3)), F.std((1, 2, 3))
voite = {x for a, b, *_ in T for x in (a, b)} | ({x for c in gata["schimbari"] for x in ((c,) if isinstance(c, int) else range(c[0], c[1] + 1))} if gata else set()) | {int(x) for x in re.findall(r"f <=? (\d+)\)", tsx)} | {int(x) for x in re.findall(r"f >= (\d+)", tsx)} | (set() if gata else {int(412.5 + k * 7.5 + a) for k in range(9) for a in (0, .5)})
sar = [(i + 1, round(float(d[i]), 1)) for i in range(1, len(d) - 1) if not {i, i + 1, i + 2} & voite and d[i] > 3.2 * max(1.5, np.median(d[max(0, i - 4):i + 5]))]
same = [i + 1 for i in range(len(d)) if d[i] < .05]
dz = np.diff(F.mean(3).reshape(-1, H // 12, 12, W // 12, 12).mean((2, 4)), axis=0)   # clipire: peste o cincime din imagine sare și se întoarce într-un singur cadru
clip = [int(i) + 1 for i in np.flatnonzero((np.where(dz[:-1] * dz[1:] < 0, np.minimum(abs(dz[:-1]), abs(dz[1:])), 0) > 30).mean((1, 2)) > .2) if int(i) + 1 not in (gata or {}).get("blitz", [])]
viu = (np.abs(np.diff(F.mean(3), axis=0)).reshape(-1, H // 12, 12, W // 12, 12).mean((2, 4)) > 1.2).mean((1, 2)); sec = np.convolve(viu, np.ones(FPS) / FPS, "valid")
lent = np.flatnonzero(sec < .06); lent = [(int(g[0]), int(g[-1]) + FPS) for g in np.split(lent, np.flatnonzero(np.diff(lent) > 1) + 1)] if len(lent) else []
dif = np.abs(F[-1] - F[0]).mean(2); t0, t1 = (gata or {}).get("titlu", (700, 1300)); leg = float(np.r_[dif[:t0 // 10], dif[t1 // 10:]].mean())
print(f"   {len(F)} cadre, luminozitate {lum.min():.0f}–{lum.max():.0f}, cea mai liniștită secundă {sec.min():.0%} din imagine în mișcare (cadrul {int(sec.argmin())}), final → început {leg:.1f} în afara titlului")
if lum.min() < 25 or std.min() < 12: o.append(f"cadru negru sau gol: {int(lum.argmin())} / {int(std.argmin())}")
if same: o.append(f"cadre identice cu cel dinainte: {same[:12]}")
if sar: o.append(f"sărituri în afara schimbărilor voite: {sar[:12]}")
if clip: o.append(f"clipire de un cadru (lumina sare și se întoarce): {clip[:12]}")
if lent: o.append(f"aproape nimic nu se mișcă: {lent}")
if leg > 5: o.append("finalul nu se leagă de început")
foi.mkdir(parents=True, exist_ok=True)
for k in range(3): ff("-v", "error", "-y", "-i", str(v), "-vf", f"select='between(n,{k * N // 3},{(k + 1) * N // 3 - 1})*not(mod(n,8))',scale=190:-1,tile=10x3", "-frames:v", "1", str(foi / f"{v.stem}_{k}.jpg"))
print("\n" + ("PROBLEME:\n  ✗ " + "\n  ✗ ".join(o) if o else f"FĂRĂ PROBLEME; mai rămân de privit foile din {foi}")); sys.exit(bool(o))
