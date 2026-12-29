"""Tot clipul, ca o singură funcție: cadru(f) → imagine în lumină liniară."""
import functools
import baza as B, treceri as T


@functools.lru_cache(None)
def scena(n):
    m, c = {"foc": ("sc_foc", "Foc"), "taie": ("sc_taie", "Taie"), "culoare": ("sc_culoare", "Culoare"), "sos": ("sc_sos", "Sos"), "turn": ("sc_turn", "Turn"), "noi": ("sc_final", "Noi"), "final": ("sc_final", "Final")}[n]; return getattr(__import__(m), c)()


def cadru(f):
    if f < 120: return scena("foc")(f)
    if f < 165: return scena("taie")(f)
    if f < 180: return T.taietura(scena("taie")(f), scena("culoare")(f), f - 165)
    if f < 231: return scena("culoare")(f)
    if f < 250: return T.perdea(scena("culoare")(f) if f < 240 else None, scena("sos")(f) if f >= 240 else None, f, 231)
    if f < 300: return scena("sos")(f)
    if f < 480: return scena("turn")(f)
    if f < 540: return scena("noi")(f)
    return T.inapoi(scena("final")(f), scena("foc")(0), (f - 619) / 10) if f > 619 else scena("final")(f)  # ultimele zece cadre: camera coboară la tigaia de la început, ca reluarea să curgă
