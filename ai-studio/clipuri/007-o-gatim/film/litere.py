"""Literele clipului: Anybody (Tyler Finck, OFL), un singur font, de la foarte îngust la foarte lat.

cuvant("CRUDĂ", lat=50, gros=900, h=400) dă conturul fiecărei litere, așezat, cu linia de bază la y = 0.
Lățimea e continuă: aceeași literă se poate întinde sau strânge cadru cu cadru, fără să se strice.
"""
import functools, os
import numpy as np, skia
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import DecomposingRecordingPen

FONT = os.environ.get("FONT_ANYBODY", "anybody")


class _Pen(BasePen):
    def __init__(s, gs):
        super().__init__(gs); s.p = skia.Path()
    def _moveTo(s, a): s.p.moveTo(a[0], -a[1])
    def _lineTo(s, a): s.p.lineTo(a[0], -a[1])
    def _curveToOne(s, a, b, c): s.p.cubicTo(a[0], -a[1], b[0], -b[1], c[0], -c[1])
    def _qCurveToOne(s, a, b): s.p.quadTo(a[0], -a[1], b[0], -b[1])
    def _closePath(s): s.p.close()


@functools.lru_cache(None)
def _font(ext, lat, gros):
    f = TTFont(f"{FONT}/anybody-latin{'-ext' if ext else ''}-standard-normal.woff2")
    f = instancer.instantiateVariableFont(f, {"wdth": lat, "wght": gros}, inplace=False)
    return f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm, f["OS/2"].sCapHeight or 700


@functools.lru_cache(None)
def _glifa(c, lat, gros):
    for ext in (False, True):
        f, gs, cm, u, cap = _font(ext, lat, gros)
        if ord(c) in cm:
            p = _Pen(gs); gs[cm[ord(c)]].draw(p); p.p.setFillType(skia.PathFillType.kWinding)
            q = skia.Path(p.p); q = skia.Simplify(q) or q  # contururile suprapuse ar strica umbrele și lichidul
            if c == "C":  # brațele mai scurte: la mărimea telefonului, C-ul gros și îngust al fontului seamănă cu G
                b = q.getBounds(); h = b.height(); r = skia.Path(); r.addRect(skia.Rect.MakeLTRB(b.left() + 0.5 * b.width(), b.top() + 0.385 * h, b.right() + 9, b.top() + 0.63 * h)); q = skia.Op(q, r, skia.PathOp.kDifference_PathOp)
            return q, gs[cm[ord(c)]].width, cap
    raise KeyError(c)


def cuvant(text, lat=50, gros=900, h=100, spatiu=0.0, intinde=1.0):
    """h = înălțimea majusculelor în pixeli; spatiu = spațiu în plus între litere, ca parte din h."""
    x, L = 0.0, []
    for c in text:
        p, adv, cap = _glifa(c, lat, gros); k = h / cap
        m = skia.Matrix(); m.setScale(k * intinde, k); q = skia.Path(); p.transform(m, q)
        L.append(dict(c=c, p=q, x=x, lat=adv * k * intinde)); x += adv * k * intinde + spatiu * h
    if L: x -= spatiu * h
    return L, x


def lat_text(text, **k):
    return cuvant(text, **k)[1]


def potriveste(text, w, **k):
    """înălțimea la care textul are exact lățimea w"""
    return 100 * w / cuvant(text, **{**k, "h": 100})[1]


def drum(L, x=0.0, y=0.0):
    o = skia.Path()
    for l in L: o.addPath(l["p"], x + l["x"], y)
    return o


def masca(p, w, h, scara=1.0):
    """conturul umplut, ca imagine float 0..1"""
    a = np.zeros((h, w, 4), np.uint8); s = skia.Surface(a); c = s.getCanvas(); c.scale(scara, scara)
    c.drawPath(p, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True)); s.flushAndSubmit() if hasattr(s, "flushAndSubmit") else None
    return a[..., 3].astype(np.float32) / 255
