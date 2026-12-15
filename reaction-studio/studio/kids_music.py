"""Muzica și efectele seriei, cu instrumente reale (FluidSynth + FluidR3 GM, licență MIT): melodie de clopoțel,
chitară cu acorduri, tubă „um-pa”, tobe. Totul original, compus din cod, buclă perfectă de 16 măsuri la 120 BPM."""
from __future__ import annotations

import subprocess
from pathlib import Path

import mido

SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
TPB = 480
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def n(s: str) -> int:
    """„G4” → 67"""
    pc = NOTE[s[0]] + (1 if "#" in s else 0)
    return 12 * (int(s[-1]) + 1) + pc


def render(events, path: Path, programs: dict[int, int], bpm: int = 120, gain: float = 0.6, tail: float = 1.5):
    """events: (start_beat, channel, midi_note, velocity, dur_beats)"""
    mid = mido.MidiFile(ticks_per_beat=TPB)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=0))
    for ch, prog in programs.items():
        tr.append(mido.Message("program_change", channel=ch, program=prog, time=0))
    msgs = []
    for st, ch, note, vel, dur in events:
        msgs.append((int(st * TPB), 1, mido.Message("note_on", channel=ch, note=note, velocity=vel)))
        msgs.append((int((st + dur) * TPB), 0, mido.Message("note_off", channel=ch, note=note, velocity=0)))
    msgs.sort(key=lambda m: (m[0], m[1]))
    last = 0
    for t, _, m in msgs:
        m.time = t - last
        last = t
        tr.append(m)
    end = max((st + dur) for st, *_, dur in events) if events else 1
    tr.append(mido.MetaMessage("end_of_track", time=int(tail * bpm / 60 * TPB)))
    midp = path.with_suffix(".mid")
    mid.save(str(midp))
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", str(gain), "-r", "44100", "-F", str(path), SF2, str(midp)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    midp.unlink(missing_ok=True)


CHORDS = {"C": ["C4", "E4", "G4"], "G": ["B3", "D4", "G4"], "Am": ["C4", "E4", "A4"], "F": ["C4", "F4", "A4"]}
BASS = {"C": ("C2", "G2"), "G": ("G2", "D2"), "Am": ("A2", "E2"), "F": ("F2", "C2")}
# melodia: (notă, durată în bătăi); fiecare rând = o măsură de 4 bătăi
MEL = [
    [("G4", 1), ("G4", .5), ("E4", .5), ("G4", 1), ("C5", 1)],
    [("B4", 1), ("A4", .5), ("G4", .5), ("D4", 2)],
    [("E4", 1), ("A4", .5), ("A4", .5), ("C5", 1), ("A4", 1)],
    [("G4", 1), ("F4", .5), ("E4", .5), ("F4", 2)],
    [("G4", 1), ("G4", .5), ("E4", .5), ("G4", 1), ("C5", 1)],
    [("D5", 1), ("C5", .5), ("B4", .5), ("D5", 2)],
    [("C5", 1), ("A4", 1), ("B4", 1), ("G4", 1)],
    [("C5", 2), (None, 2)],
]
PROG = ["C", "G", "Am", "F", "C", "G", "F", "C"]


def theme(path: Path, bpm: int = 120):
    ev = []
    for half in range(2):
        for b in range(8):
            bar = half * 8 + b
            t0 = bar * 4
            ch = PROG[b]
            if b == 6:  # F → G în a doua jumătate a măsurii
                parts = [("F", 0, 2), ("G", 2, 2)]
            else:
                parts = [(ch, 0, 4)]
            # melodia (clopoțel) + dublură discretă (xilofon, o octavă mai jos)
            t = t0
            for note, d in MEL[b]:
                if note:
                    ev.append((t, 0, n(note) + (12 if half == 1 and b in (4, 5) else 0), 100, d * 0.9))
                    ev.append((t, 4, n(note) - 12, 52, d * 0.6))
                t += d
            for c, off, ln in parts:
                for q in range(int(ln)):
                    beat = t0 + off + q
                    # chitara: acorduri pe contratimp
                    for j, cn in enumerate(CHORDS[c]):
                        ev.append((beat + 0.5 + j * 0.02, 1, n(cn), 64, 0.4))
                    # tuba „um-pa”: fundamentala pe 1, cvinta pe 3
                    if q % 2 == 0:
                        r, fth = BASS[c]
                        ev.append((beat, 2, n(r if q == 0 else fth), 96, 0.8))
            for q in range(4):
                beat = t0 + q
                ev.append((beat, 9, 36 if q in (0, 2) else 39, 92 if q in (0, 2) else 70, 0.25))
                ev.append((beat, 9, 42, 44, 0.1))
                ev.append((beat + 0.5, 9, 42, 30, 0.1))
                if half == 1:
                    ev.append((beat + 0.5, 9, 54, 38, 0.1))
            if half == 1 and b in (1, 3, 5):
                for k, cn in enumerate(CHORDS[ch]):
                    ev.append((t0 + 2 + k * 0.5, 3, n(cn) + 12, 58, 0.4))
    render(ev, path, {0: 9, 1: 24, 2: 58, 3: 45, 4: 13}, bpm=bpm, gain=0.55, tail=0.1)


def sfx(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    # gliss magic (xilofon în sus) — pentru apariția umbrei
    render([(i * 0.08, 0, n(x), 90, 0.3) for i, x in enumerate(["C5", "E5", "G5", "C6", "E6", "G6", "C7"])], out / "magic.wav", {0: 13}, gain=0.7)
    # lovitura de dezvăluire: orchestră + cinel
    render([(0, 0, n("C4"), 110, 1.2), (0, 0, n("G4"), 100, 1.2), (0, 9, 49, 100, 1.5)], out / "hit.wav", {0: 55}, gain=0.6)
    # tic-tac (woodblock)
    render([(0, 0, n("A5"), 110, 0.2)], out / "tick.wav", {0: 115}, gain=0.8, tail=0.3)
    render([(0, 0, n("E5"), 110, 0.2)], out / "tock.wav", {0: 115}, gain=0.8, tail=0.3)
    # „corect!” (celesta, arpegiu)
    render([(i * 0.1, 0, n(x), 100, 0.6) for i, x in enumerate(["C6", "E6", "G6", "C7"])], out / "correct.wav", {0: 8}, gain=0.7)
    # aplauze pentru final
    render([(0, 0, n("C4"), 120, 3.0)], out / "applause.wav", {0: 126}, gain=0.7, tail=0.5)
    # trompetă de tobă (drum roll) scurt înainte de dezvăluire
    render([(i * 0.0625, 9, 38, 40 + i * 3, 0.05) for i in range(16)], out / "roll.wav", {}, gain=0.7, tail=0.3)
    # sunete de obiect din GM: pasăre, telefon, elicopter, valuri
    render([(0, 0, n("C5"), 110, 1.5)], out / "tweet.wav", {0: 123}, gain=0.7)
    render([(0, 0, n("C5"), 110, 1.5)], out / "ring.wav", {0: 124}, gain=0.7)
    render([(0, 0, n("C4"), 110, 1.8)], out / "helicopter.wav", {0: 125}, gain=0.7)
    render([(0, 0, n("C4"), 110, 1.8)], out / "splash.wav", {0: 122}, gain=0.7)


if __name__ == "__main__":
    import sys
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "remotion/public/kids/m")
    out.mkdir(parents=True, exist_ok=True)
    theme(out / "theme.wav")
    sfx(out)
    print("gata:", sorted(p.name for p in out.glob("*.wav")))
