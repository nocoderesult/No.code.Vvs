"""Scoate contururile literelor din fontul Anton, în formatul cerut de three.js → anton.json"""
import json,os
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
U=os.path.dirname(os.path.abspath(__file__)); CH='ABCDEFGHIJKLMNOPQRSTUVWXYZĂÂÎȘȚabcdefghijklmnopqrstuvwxyzăâîșț0123456789 .,:;!?…„”-–·%:+'
class Contur(BasePen):
    def __init__(s,g): super().__init__(g); s.o=[]
    def _moveTo(s,p): s.o+=['m',*map(round,p)]
    def _lineTo(s,p): s.o+=['l',*map(round,p)]
    def _curveToOne(s,a,b,c): s.o+=['b',*map(round,c),*map(round,a),*map(round,b)]
    def _qCurveToOne(s,a,b): s.o+=['q',*map(round,b),*map(round,a)]
    def _closePath(s): s.o.append('z')
G={}
for f in ('anton','anton-ext'):
    t=TTFont(f'{U}/fonturi/{f}.woff2'); gs=t.getGlyphSet(); cm=t.getBestCmap(); upm=t['head'].unitsPerEm
    for c in CH:
        if c in G or ord(c) not in cm: continue
        p=Contur(gs); g=gs[cm[ord(c)]]; g.draw(p); G[c]={'ha':round(g.width),'o':' '.join(map(str,p.o))}
    a,d=t['hhea'].ascent,t['hhea'].descent; cap=getattr(t['OS/2'],'sCapHeight',0)
json.dump({'glyphs':G,'familyName':'anton','ascender':a,'descender':d,'underlinePosition':-100,'underlineThickness':50,'boundingBox':{'yMin':d,'xMin':0,'yMax':a,'xMax':1000},'resolution':upm,'cap':cap},open(f'{U}/anton.json','w')); print(len(G),'semne; lipsesc:',[c for c in CH if c not in G])
