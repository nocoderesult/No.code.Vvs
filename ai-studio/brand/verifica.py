"""Verifică dacă tot ce desenăm rămâne în marca S&T: culori numai din familiile paletei, fonturi numai cele din README.
Citește codul, nu filmul: filmările au culorile lor.

    python verifica.py DOSAR_SAU_FIȘIER …"""
import colorsys, re, sys
from pathlib import Path

FONTURI = {"Bodoni", "BodoniTitlu", "Manrope", "Mono", "Anton", "Geist"}
STRAINE = {"#d77757": "portocaliul lui Claude, doar în fereastra terminalului"}


def familie(r, g, b):
    h, _, _ = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    h, c = h * 360, (max(r, g, b) - min(r, g, b)) / 255
    if c <= 0.035 or (195 <= h <= 235 and c <= 0.3): return "rece"  # negru rece, oțel, alb de machetă
    if 28 <= h <= 52: return "aur"
    if (h <= 12 or h >= 355) and c > 0.4: return "roșu"
    return None


def citeste(f):
    for n, l in enumerate(f.read_text().splitlines(), 1):
        for m in re.finditer(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b|\b0x([0-9a-fA-F]{6})\b", l):
            x = (m[1] or m[2]).lower()
            x = "".join(2 * c for c in x) if len(x) == 3 else x[:6]
            yield n, "culoare", "#" + x, "#" + x in STRAINE or familie(*(int(x[i:i + 2], 16) for i in (0, 2, 4)))
        for m in re.finditer(r"rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)", l):
            yield n, "culoare", m[0] + ")", familie(*map(int, m.groups()))
        for m in re.finditer(r"\d(?:px|em|rem)(?:/[\d.]+)?\s+['\"]?([A-Z][A-Za-z ]+)|font-?[fF]amily:\s*['\"]?([A-Z][A-Za-z ]+)|new FontFace\(['\"]([^'\"]+)", l):
            y = next(q for q in m.groups() if q).strip()
            yield n, "font", y, y in FONTURI


fis = sorted({f for a in sys.argv[1:] for f in ([Path(a)] if Path(a).is_file() else Path(a).rglob("*")) if f.suffix in {".js", ".mjs", ".html", ".css"} and "node_modules" not in f.parts})
tot, rau = 0, []
for f in fis:
    for n, ce, x, bun in citeste(f):
        tot += 1
        if not bun: rau.append(f"{f}:{n}: {ce} din afara mărcii: {x}")
print("\n".join(rau) or f"✓ {tot} culori și fonturi în {len(fis)} fișiere, toate din marcă")
sys.exit(bool(rau) or not tot)
