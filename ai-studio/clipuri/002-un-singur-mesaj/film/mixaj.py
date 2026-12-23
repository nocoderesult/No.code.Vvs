"""Sunetul filmului întreg: muzica (75 bpm, „drop” la 12,8 s), povestitorul, reclama cu vocea și efectele ei, efecte pe ce se vede.
   mixaj.py DOSAR_MAGAZIN IESIRE.wav [fara]      („fara” = fără povestitor)"""
import sys,os,json; M=os.path.abspath(sys.argv[1]); out=sys.argv[2]; fara=len(sys.argv)>3; sys.path.insert(0,M+'/unelte'); from sunete import *
T,AD0,FIN,L0,Z0=25.6,12.8,22.4,8.78,3.02; V0=[.1,3.0,5.5,8.0,8.8,9.6,10.4,11.22,12.36,22.82]; voce=json.load(open('.lucru/voce.json')); cu=lambda k,i:V0[k]+voce[k]['cuv'][i][1]
fx,vo=Banda(T,True),Banda(T); wh,w2,mic,vant,aer,pop,pop2,click,zoom,tic,tas=(E(n) for n in (1490,1492,166,1474,1489,2356,2364,1120,772,2568,2542)); tas=tas[int(.09*SR):int(.24*SR)]
# --- muzica: înainte de „drop” se aude ca din altă cameră; la cuvântul „muzica” se deschide
muz=ia(C['muzica'],13.16,T); muz=np.pad(muz,((0,max(0,round(T*SR)-len(muz))),(0,0)))[:round(T*SR)]; i=round(AD0*SR); m0=round(6.4*SR); muz[:i]*=db(-18.5-rms(muz[:i])); muz[i:]*=db(-14.8-rms(muz[i:]))
j1=ia(C['muzica'],13.16,T,'lowpass=f=900:p=2,lowpass=f=1800:p=1'); j1=np.pad(j1,((0,max(0,len(muz)-len(j1))),(0,0)))[:len(muz)]; j1*=db(-17-rms(j1[:i])); t=np.arange(len(muz))/SR; tm=cu(6,0); k=np.interp(t,[0,Z0-.05,Z0+.1,cu(1,9)-.05,cu(1,9)+.12,5.7,5.9,7.9,8.05,tm-.02,tm+.1,T],[0,0,.0,0,1,1,.55,.55,.75,.75,0,0])[:,None]; muz=muz*np.sqrt(1-k)+j1*np.sqrt(k); muz=capete(muz,.004,.012)
# --- efecte
fx.la_varf(2.9,wh,-12); fx.pune(Z0,bum(.8,44),-13); fx.la_varf(3.2,w2,-15,.15)
ts=cu(1,1); fx.pune(ts,bum(.6,50),-11); fx.la_varf(ts+.03,zoom,-16); fx.la_varf(4.02,aer,-19)
tn=cu(1,9); fx.pune(tn+.09,bum(1.0,40),-10.5); fx.la_varf(tn+.02,zoom,-15); fx.pune(tn+.02,zgomot(.75,3600,240,lambda q:(1-q)**1.3),-19)
for q in range(16): fx.pune(tn+.03+q*.024+.01*rng.random(),varf(tic,-31+3*rng.random()),0,rng.uniform(-.6,.6))
for q in range(4): fx.pune(5.31+q*.06,varf(pop,-17+q*.8),0,(-.3,-.1,.1,.3)[q])
fx.la_varf(5.92,wh,-14); fx.la_varf(cu(2,4)+.02,mic,-18)
if os.path.exists('taste.json'):
    K=json.load(open('taste.json'))
    for a in K['taste']: y=np.interp(np.arange(0,len(tas)-1,.9+.22*rng.random()),np.arange(len(tas)),tas[:,0]); fx.pune(a,capete(varf(st(y),-21),.001,.02)*(.7+.5*rng.random()),0,rng.uniform(-.25,.25))
    fx.pune(K['enter'],varf(tas,-10)); fx.pune(K['enter'],bum(.4,52),-17); fx.pune(K['enter']-.02,zgomot(.42,700,4200,lambda q:q**1.6*np.minimum(1,(1-q)/.08)),-21)
fx.pune(cu(2,8)-.03,zgomot(.42,1500,5200,lambda q:np.sin(np.pi*q)),-27)
for q in range(5): fx.pune(8.0+q*.055,varf(tic,-18),0,-.3+.15*q)
fx.la_varf(L0+.06,w2,-11); fx.pune(L0+.02,bum(.9,42),-10)
for k_ in (3,4,5,6): fx.la_varf(cu(k_,0)+.03,zoom,-20)
for k_,tt_ in enumerate((cu(4,0),cu(5,0),cu(6,0),cu(7,0))): fx.la_varf(tt_-.02,mic,-22,(-.3,-.1,.1,.3)[k_]); fx.pune(tt_+.13,clopot(1318.5*2**(k_*2/12),.5),-27)      # fiecare lucru se bifează
fx.pune(cu(4,0)+.02,varf(pop2,-16)); fx.pune(cu(5,0)-.02,zgomot(.62,1400,7600,lambda q:np.sin(np.pi*q)**1.2),-20); fx.pune(cu(6,0),bum(.5,56),-11); fx.pune(cu(6,0)+.02,varf(pop2,-17))
fx.pune(cu(7,2),bum(.7,46),-9); fx.la_varf(cu(7,2)+.03,zoom,-14); fx.pune(AD0-1.05,zgomot(1.05,350,5200,lambda q:q**2.6),-14); fx.la_varf(12.72,wh,-14)
fx.la_varf(FIN+.1,w2,-12); fx.la_varf(cu(9,4)+.02,zoom,-17); fx.pune(cu(9,4),bum(.6,48),-13); fx.la_varf(25.16,mic,-18)
# --- reclama: benzile scrise chiar de unealtă
r=ia(M+'/.lucru/efecte.wav'); fx.pune(AD0,r); vo.pune(AD0,ia(M+'/.lucru/voce.wav'))
if not fara:
    for k_,a in enumerate(V0): x=voce_curata(f'.lucru/voce/{k_}.wav'); vo.pune(a,x); print(f'{k_}: {a:.2f} → {a+len(x)/SR:.2f}  {" ".join(w for w,_ in voce[k_]["cuv"])}')
g=jos_cat_vorbeste(vo.x,-12.5); f=fx.x*jos_cat_vorbeste(vo.x,-5.5); m=muz*g; v=vo.x; z=np.convolve((v**2).mean(1),np.ones(4800)/4800,'same')>1e-4; print('vocea peste muzică și efecte:',round(rms(v[z])-rms((m+f)[z]),1),'dB; peste muzică:',round(rms(v[z])-rms(m[z]),1),'dB')
x=la_tarie(m+f+v); scrie(out,x); print('scris',out,round(len(x)/SR,2),'s, tărie',tarie(x),'vârf',round(20*np.log10(np.abs(x).max()),1))
