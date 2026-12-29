"""Verificarea unui film din Blender înainte de postare: datele tehnice, tăria sunetului, cadre stricate (negre, goale,
identice, sărituri în mijlocul unui plan), legătura dintre final și început și ce se aude de fapt peste muzică. Lasă și
foile cu cadre, de privit cu ochiul: nimic nu se postează doar pe baza cifrelor.

  python -m studio.kids_film_check tobogan|amestec|brad|cadou|jucarie|revelion|stranut|contrarii|ploaie|ascuns|pat DIR [ro,en] [--asculta]   # DIR: {nume}-{limba}.mp4 → DIR/ver/*.jpg

  python -m studio.kids_film_check ploaie - ro,en --texte   # înainte de randare: textele, pe toate cadrele, peste un fundal gol

  … DIR ro,en --proba PREVIZUALIZARE   # compară fiecare bucată din film cu cadrele mici randate aici (x_0000.png, ro_0000.png …): prinde un
                                       # personaj ieșit negru sau lipsă, pe care verificarea imaginii întregi nu îl vede (docs/GRESELI.md, 3.1 și 8.5)

„--asculta” cere faster-whisper (large-v3-turbo) și durează ~1 minut pe limbă."""
from __future__ import annotations

import importlib
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

from . import kids_ceas as ceas

ROOT = Path(__file__).resolve().parent.parent
MONTAJ = {"tobogan": "studio.kids_film_make", "amestec": "studio.kids_film_amestec", "brad": "studio.kids_film_brad", "cadou": "studio.kids_film_cadou",
          "usa": "studio.kids_film_usa", "jucarie": "studio.kids_film_jucarie", "revelion": "studio.kids_film_revelion", "stranut": "studio.kids_film_stranut",
          "contrarii": "studio.kids_film_contrarii", "ploaie": "studio.kids_film_ploaie",
          "ascuns": "studio.kids_film_ascuns", "pat": "studio.kids_film_pat", "oite": "studio.kids_film_oite", "trei": "studio.kids_film_trei", "cada": "studio.kids_film_cada", "zid": "studio.kids_film_zid", "cine": "studio.kids_film_cine",
          "trezi": "studio.kids_film_trezi", "clipit": "studio.kids_film_clipit", "dans": "studio.kids_film_dans", "turn": "studio.kids_film_turn",
          "strans": "studio.kids_film_strans", "sunete": "studio.kids_film_sunete", "zid2": "studio.kids_film_zid2", "imbraca": "studio.kids_film_imbraca"}
MB_MAX = 95  # GitHub refuză fișierele peste 100 MB
GB_LIBER = 2.0  # sub atât, un montaj sau o descărcare rămâne tăiată la jumătate (docs/GRESELI.md, 12.13)
URATE = {"en": r"\b(?:[a-z]\*{2,}\w*|f[au]ck\w*|fuk\w*|shit\w*|bitch\w*|cock\b(?!-a)|dick\w*|cunts?\b|ass\b|asshole|damn\w*|sex\w*|kill\w*)",
         "ro": r"\b(?:[a-z]\*{2,}\w*|pul[aăei]\b|pizd\w*|muie\b|fut\w*|c[aă]cat\w*|curv\w*|dracu\w*|proast\w*|prostu\w*)"}  # ce nu are voie să se audă într-un clip pentru copii


def montaj(film: str):
    """Modulul de montaj al filmului: numele fișierului, câte cadre are și cadrul fiecărei replici."""
    return importlib.import_module(MONTAJ[film])


def taieturi(film: str) -> list[int]:
    """Cadrele în care începe un plan nou (din lista de planuri a scenei): acolo imaginea are voie să sară."""
    if (t := getattr(montaj(film), "TAIETURI", None)) is not None: return list(t)  # un clip fără scenă în blender/
    sys.path.insert(0, str(ROOT / "blender"))
    return sorted({s["a"] for s in importlib.import_module(film).shots()} - {0})


def _ff(*a: str, text: bool = True):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *a], capture_output=True, text=text)


def tehnic(v: Path, n: int, dim: str = "1080,1920") -> list[str]:
    """Rezoluția, cadrele pe secundă, numărul de cadre, mărimea, tăria. Întoarce problemele găsite."""
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt",
                        "-of", "csv=p=0", str(v)], capture_output=True, text=True, check=True).stdout.strip()
    mb = v.stat().st_size / 1e6
    e = _ff("-i", str(v), "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    lufs, peak = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    print(f"  {p} | {mb:.1f} MB | {lufs} LUFS, vârf {peak} dBFS")
    o = []
    if p != f"h264,{dim},yuv420p,24/1,{n}":
        o.append(f"date tehnice neașteptate: {p}")
    if not -15.5 <= lufs <= -12.5 or peak > -0.8:
        o.append(f"tăria sunetului: {lufs} LUFS, vârf {peak} dBFS")
    if mb > MB_MAX:
        o.append(f"fișier prea mare: {mb:.0f} MB")
    return o


def inceput(v: Path) -> list[str]:
    """Prima jumătate de secundă hotărăște dacă omul rămâne: trebuie să se audă aproape la fel de tare ca restul filmului."""
    y = np.frombuffer(_ff("-v", "error", "-i", str(v), "-ac", "1", "-ar", "24000", "-f", "f32le", "-", text=False).stdout, np.float32); h = 12000
    r = 20 * np.log10(np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-5); d = float(r[0] - np.median(r)); print(f"  prima jumătate de secundă: {d:+.1f} dB față de restul")
    return [f"filmul începe aproape mut: {d:+.1f} dB față de restul (GRESELI 5.11)"] if d < -9 else []


def cadre(v: Path, cuts: list[int], foi: Path, eticheta: str, goale: tuple[int, ...] = (), dim: tuple[int, int] = (108, 192),
          foaie: str = "scale=190:-1,tile=10x3", pe_foi: int = 4) -> list[str]:
    """Cadru cu cadru, la rezoluție mică: negru, gol, repetat, sărituri în afara tăieturilor, final → început."""
    w, h = dim
    raw = _ff("-v", "error", "-i", str(v), "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-", text=False).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.float32)
    d = np.abs(np.diff(F, axis=0)).mean((1, 2, 3))
    lum, std = F.mean((1, 2, 3)), F.std((1, 2, 3))
    sar = [(i + 1, round(float(d[i]), 1)) for i in range(1, len(d) - 1)
           if (i + 1) not in cuts and d[i] > 3.2 * max(1.5, np.median(d[max(0, i - 4):i + 5]))]
    same = [i + 1 for i in range(len(d)) if d[i] < .05 and i + 1 not in goale]  # goale = scena rămasă goală dinadins (GOALE din modulul filmului)
    loop = float(np.abs(F[-1] - F[0]).mean()); b = 12  # „vii” = câte pătrate din imagine se mișcă; la filmele bune, cea mai liniștită secundă are peste 14%
    viu = (np.abs(np.diff(F.mean(3), axis=0)).reshape(-1, h // b, b, w // b, b).mean((2, 4)) > 1.2).mean((1, 2)); sec = np.convolve(viu, np.ones(24) / 24, "valid"); mort = np.flatnonzero(sec < .06)
    neg = (F.max(3) < 14).mean((1, 2)); vec = np.array([np.median(np.r_[neg[max(0, i - 4):i], neg[i + 1:i + 5]]) for i in range(len(neg))]); pete = [i for i in range(len(neg)) if neg[i] > vec[i] + .005 and neg[i] > 3 * vec[i]]  # un obiect randat negru
    print(f"  {len(F)} cadre, luminozitate {lum.min():.0f}–{lum.max():.0f}, mișcare medie {d.mean():.1f}, cea mai liniștită secundă {sec.min():.0%} (cadrul {int(sec.argmin())}), final → început {loop:.1f}")
    print("  tăieturi:", ", ".join(f"{c} ({d[c - 1]:.0f})" for c in cuts))
    foi.mkdir(parents=True, exist_ok=True)
    pas = max(1, round(len(F) / (30 * pe_foi)))
    for k in range(pe_foi):
        a, b = len(F) * k // pe_foi, len(F) * (k + 1) // pe_foi
        _ff("-v", "error", "-y", "-i", str(v), "-vf", f"select='between(n,{a},{b - 1})*not(mod(n-{a},{pas}))',{foaie}",
            "-frames:v", "1", str(foi / f"{eticheta}_{k}.jpg"))
    o = []
    if lum.min() < 40 or std.min() < 12:
        o.append(f"cadru negru sau gol: {int(lum.argmin())} / {int(std.argmin())}")
    if pete:
        o.append(f"o bucată de negru pur, pe care cadrele vecine nu o au (GRESELI 3.14): {pete[:12]}")
    if same:
        o.append(f"cadre identice cu cel dinainte: {same[:12]}")
    if sar:
        o.append(f"sărituri în mijlocul unui plan: {sar[:12]}")
    if len(mort):
        o.append(f"aproape nimic nu se mișcă între cadrele {mort[0]} și {mort[-1] + 24}")
    return o


def proba(v: Path, d: Path, lang: str, dif: float = 38, cate: int = 5) -> list[str]:
    """Filmul fără vorbe (cu sunet, înainte de `kids_carlige gata`), pe bucăți de 40×40 px, lângă previzualizarea lui. Cadrele refăcute
    din dosarul „peste” se iau de acolo, ca la montaj. Față de o previzualizare în cealaltă limbă, gurile au voie să difere."""
    w, h, b = 216, 384, 8; mic = lambda im: np.asarray(im if im.size == (w, h) else im.resize((w, h), Image.BOX), np.float32)  # noqa: E731
    bloc = lambda a: np.asarray(a, np.float32).reshape(h // b, b, w // b, b, 3).mean((1, 3))  # noqa: E731
    raw = _ff("-v", "error", "-i", str(v), "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-", text=False).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3); rau, vazute = [], 0
    for f in range(len(F)):
        p = next((q for q in (d / f"{lang}_{f:04d}.png", d / f"x_{f:04d}.png", d / f"ro_{f:04d}.png") if q.exists()), None)
        if p is None: continue
        q = v.parent / "peste" / f"{lang}_{f:04d}.png"; vazute += 1
        m = np.abs(bloc(mic(Image.open(q).convert("RGB")) if q.exists() else F[f]) - bloc(mic(Image.open(p).convert("RGB")))).mean(2); k = int((m > dif).sum())
        if k >= (cate if p.name[:2] in ("x_", lang) else 16): y, x = np.unravel_index(m.argmax(), m.shape); rau.append(f"{f} ({k} bucăți, la {x * 40},{y * 40})")
    print(f"  proba: {vazute} cadre comparate cu previzualizarea")
    return [f"cadre altfel decât în previzualizare: {', '.join(rau[:12])}"] if rau else ([] if vazute else ["proba: niciun cadru de comparat"])


def urat(auzit: str, lang: str) -> list[str]:
    """Vorbele urâte dintr-o transcriere („Up!” se auzea ca o înjurătură peste foșnetul săriturii: docs/GRESELI.md, 4.28 și 4.29)."""
    return re.findall(URATE[lang], auzit.lower())


def asculta(v: Path, say, fps: int, lang: str, model) -> list[str]:
    """Ce înțelege un model de recunoaștere a vocii din clipul gata, cu muzica și efectele peste replici; întoarce vorbele urâte."""
    y = np.frombuffer(_ff("-v", "error", "-i", str(v), "-ac", "1", "-ar", "16000", "-f", "f32le", "-", text=False).stdout, np.float32)
    aude = lambda x: " ".join(s.text.strip() for s in model.transcribe(x, language=lang, vad_filter=False, condition_on_previous_text=False)[0])  # noqa: E731
    tot = aude(y)
    print("  tot clipul:", tot)
    rau = [f"în tot clipul se aude „{x}”" for x in urat(tot, lang)]
    for k, f in (say.items() if isinstance(say, dict) else say):
        t = f / fps
        s = aude(y[max(0, int((t - .25) * 16000)):int((t + 1.6) * 16000)])
        print(f"    {k} ({t:.2f} s):", s)
        rau += [f"la „{k}” ({t:.2f} s) se aude „{x}”" for x in urat(s, lang)]
    return rau


def _text(x: tuple[str, str, int]) -> str:
    film, lang, f = x
    try:
        montaj(film).overlay(Image.new("RGB", (1080, 1920), (120, 190, 240)), f, lang)
    except Exception as e:  # orice eroare de desenare ar opri montajul la jumătate
        return f"{lang}, cadrul {f}: {type(e).__name__}: {e}"
    return ""


def texte(film: str, langs: list[str]) -> list[str]:
    """Textele de pe ecran, desenate pe fiecare cadru, fără imaginea randată: prinde erorile înainte de montaj."""
    with ProcessPoolExecutor(4) as ex:
        return [e for e in ex.map(_text, [(film, lang, f) for lang in langs for f in range(montaj(film).N)], chunksize=12) if e]


GANDIRE = 24  # cadre: cel puțin o secundă întreagă între sfârșitul întrebării și răspuns
SCURTE = {"nu-i-lasa-sa-se-imbratiseze", "cine-e-la-usa", "pisica-face-muu", "il-gasesti-pe-blup", "zidul-cu-forme-2"}  # făcute înainte de regulă, cu 0–1 secunde de gândit


def gandire(film: str, langs: list[str]) -> list[str]:
    """Cât timp are copilul să răspundă: de la ultimul cuvânt al întrebării până la răspuns, cel puțin o secundă (GRESELI 1.24)."""
    M, o = montaj(film), []
    for lang in () if M.NUME in SCURTE else langs:
        V = {k: v for s in M.SETURI for k, v in json.loads((ROOT / "remotion/public/kids/v" / lang / f"{s}.json").read_text()).items()}
        S = [(k, f, f + V[k]["duration"] * M.FPS) for k, f in (M.SAY.items() if isinstance(M.SAY, dict) else ((x[0], x[-1]) for x in M.SAY))]
        for w in ceas.CEAS.get(M.NUME, {}).get(lang, ()):
            o += [f"{lang}: „{k}” se termină la {b:.0f}, iar răspunsul vine la {w[1]}: copilul are doar {(w[1] - b) / M.FPS:.1f} s de gândit" for k, a, b in S if a < w[1] - 2 and b > w[1] - GANDIRE]
    return o


def main() -> int:
    a, mici = sys.argv[1:], None
    if "--proba" in a: i = a.index("--proba"); mici = Path(a[i + 1]); del a[i:i + 2]
    a = [x for x in a if not x.startswith("--")]
    film, d, langs = a[0], Path(a[1]), (a[2] if len(a) > 2 else "ro,en").split(",")
    if "--texte" in sys.argv:
        rau_ = texte(film, langs) + gandire(film, langs)
        print("\n".join(rau_[:12]) or f"textele filmului „{film}” se desenează pe toate cadrele ({', '.join(langs)})")
        return 1 if rau_ else 0
    if (gb := shutil.disk_usage(d).free / 1e9) < GB_LIBER:
        print(f"✗ discul e aproape plin ({gb:.1f} GB liberi, trebuie {GB_LIBER:.0f}): fă loc, apoi pornește din nou verificarea")
        return 1
    M, rau, model = montaj(film), 0, None
    cuts = sorted({*taieturi(film), *getattr(M, "CLIPIRI", ())})  # și cadrele în care lumina pâlpâie sau se aprinde voit
    if "--asculta" in sys.argv:
        from faster_whisper import WhisperModel
        model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
    rau += len(g := gandire(film, langs))
    print("\n".join(f"  ✗ {x}" for x in g), end="\n" if g else "")
    for lang in langs:
        v = d / f"{M.NUME}-{lang}.mp4"
        print(v.name)
        p = tehnic(v, M.N) + inceput(v) + cadre(v, cuts, d / "ver", lang, getattr(M, "GOALE", ())) + (proba(v, mici, lang) if mici else [])
        rau += len(p)
        for x in p:
            print("  ✗", x)
        if model:
            r = asculta(v, M.SAY, M.FPS, lang, model)
            rau += len(r)
            for x in r:
                print("  ✗", x)
    print(f"\n{f'{rau} PROBLEME; foile sunt în' if rau else 'FĂRĂ PROBLEME: mai rămân de privit foile din'} {d / 'ver'}")
    return 1 if rau else 0


if __name__ == "__main__":
    sys.exit(main())
