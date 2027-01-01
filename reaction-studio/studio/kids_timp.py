"""Cât timp mai are o pornire a robotului de postare. GitHub o oprește la 80 de minute, cu tot ce n-a apucat să posteze, iar mașina lui e uneori de
trei ori mai înceată decât de obicei. De aceea fiecare randare știe până când are voie să meargă, iar ce e gata se postează (docs/GRESELI.md, 10.28)."""
from __future__ import annotations

import datetime as dt
import os
import signal
import subprocess
import time

LIMITA_MIN = 80  # „timeout-minutes” din .github/workflows/blup-autopost.yml
PREGATIRE_MIN = 2  # de la pornirea mașinii până la decizie
POSTARE_MIN = 9  # încărcarea pe toate conturile, după ultima randare
CHEIE = "RANDARE_PANA_LA"

ultima = 0.0  # cea mai lungă randare reușită din pornirea asta, în secunde: după ea se vede cât de repede merge mașina


def incepe(decizia: dt.datetime):
    """De aici încolo, nicio randare nu trece de ora la care trebuie să înceapă postarea."""
    os.environ[CHEIE] = str(int(decizia.timestamp() + 60 * (LIMITA_MIN - PREGATIRE_MIN - POSTARE_MIN)))


def ramase() -> float:
    """Secundele rămase pentru randat; în afara robotului, oricâte."""
    return float(os.environ[CHEIE]) - time.time() if os.environ.get(CHEIE) else float("inf")


def incape(de_cate_ori: float = 1.15) -> bool:
    """Mai încape o randare de atâtea ori cât cea mai lungă de până acum?"""
    return ramase() > de_cate_ori * ultima


def ruleaza(cmd: list[str], cwd, limita: float) -> float:
    """O randare, oprită cu tot cu browserul ei dacă depășește limita sau ora postării. Întoarce câte secunde a durat."""
    global ultima
    t0, cat = time.monotonic(), min(limita, ramase())
    if cat <= 0: raise TimeoutError("nu mai e timp de randat în pornirea asta")
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    try:
        out, err = p.communicate(timeout=cat)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL); p.wait()
        raise TimeoutError(f"randarea a fost oprită după {cat / 60:.0f} minute, ca să rămână timp de postat") from None
    if p.returncode: raise RuntimeError(err[-1500:] or out[-1500:])
    ultima = max(ultima, s := time.monotonic() - t0); return s
