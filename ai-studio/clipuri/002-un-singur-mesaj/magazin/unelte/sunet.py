"""Coloana sonoră a reclamei: muzica de la „drop”, vocea și efectele puse pe ce se vede.  scrie .lucru/reclama.wav și benzile separate"""
import json,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sunete import *
F=json.load(open('.lucru/film.json')); T=F['dur']; fx,vo=Banda(T),Banda(T); wh,w2,mic,vant,aer,pop,pop2,click,zoom,blit=(E(n) for n in (1490,1492,166,1474,1489,2356,2364,1120,772,1133)); intra=[.24,.1,.08,.12]
for k,s in enumerate(F['scene']):
    a,b=s['t0'],s['t1']; g=next(q for q in s['cuv'] if q['stil']=='mare'); vo.pune(a+intra[k],voce_curata(f'.lucru/voce/{k}.wav')); tg=a+g['t']+.06
    if k: fx.la_varf(a,wh,-15,(-.3,.3)[k%2])
    else: fx.pune(0,bum(1.1,42),-8); fx.la_varf(.03,zoom,-13)
    if s['fel']=='inel': fx.la_varf(tg-.02,vant,-13); fx.pune(tg,bum(.5,50),-15)
    else: fx.la_varf(tg-.05,mic,-15); fx.pune(tg,bum(.7,46),-9); fx.la_varf(tg+.01,zoom,-17)
    for q in [q for q in s['cuv'] if q['stil']=='cursiv'][:1]: fx.la_varf(a+q['t']+.05,aer,-21,.2)
    if s['fel']=='poze':
        tb=a+s['blit']; fx.la_varf(tb,blit,-7); fx.pune(tb,zgomot(.45,6500,2600,lambda q:np.exp(-q*7)),-19); fx.pune(tb+.03,clopot(2637,.5),-31)
        for i in range(3): fx.la_varf(tb+.16+i*.13,mic,-19,(-.4,.4,.2)[i]); fx.pune(tb+.36+i*.13,varf(pop,-21),0,(-.4,.4,.2)[i])
        fx.pune(b-.62,zgomot(.62,400,5200,lambda q:q**2.4),-17); fx.la_varf(b-.04,w2,-13)
    if s['fel']=='buton': B=s['buton']; fx.pune(a+B['t'],varf(pop2,-15)); fx.pune(a+B['apas']-.02,varf(click,-9)); fx.pune(a+B['apas']+.09,clopot(1318.5),-19); fx.pune(a+B['apas']+.19,clopot(1975.5),-20)
muz=capete(ia(C['muzica'],25.96,T),.002,.35); muz=muz*db(-15-rms(muz)); g=jos_cat_vorbeste(vo.x); m=muz*g; f=fx.x*jos_cat_vorbeste(vo.x,-3); v=vo.x
z=np.convolve((v**2).mean(1),np.ones(4800)/4800,'same')>1e-4; print('vocea peste muzică și efecte:',round(rms(v[z])-rms((m+f)[z]),1),'dB'); x=la_tarie(m+f+v); scrie('.lucru/reclama.wav',x); scrie('.lucru/efecte.wav',fx.x); scrie('.lucru/voce.wav',v); print('tărie',tarie(x))
