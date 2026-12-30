"""mixaj.py MELODIE SFX_DIR OUT.wav: melodia de la 0:41 (140 bpm), pauza, drop-ul; pe fiecare zoom, sunetul lui. baza.py ține sintetizatorul și masterul"""
import sys,os
A=os.path.dirname(os.path.abspath(__file__))+"/"; SD=sys.argv[2]+"/"; NCL=int(os.environ.get("CADRE","823")); sys.argv=["mixaj.py","c",sys.argv[1],sys.argv[3]]
src=open(A+"baza.py").read().replace("NC=750",f"NC={NCL}").replace("DE=dict(a=46.068,b=24.0625)[V]","DE=41.195"); cap_,rest=src.split("# --- efectele, pe cadre ---"); _,dupa=rest.split("# --- spațiul"); exec(cap_)
B=lambda b:b*90/7.
def s(n,vf=None,dur=None,ton=1.):
    """sunet înregistrat; vf = secunda din el care cade pe lovitură; ton = mai gros (<1) sau mai subțire"""
    x=cit(SD+f"{n}.wav",0,9.); 
    if ton!=1: k=np.arange(0,len(x)-1,ton); i=k.astype(int); f=(k-i)[:,None]; x=x[i]*(1-f)+x[i+1]*f; vf=None if vf is None else vf/ton
    x=x[:int(dur*SR)] if dur else x; return cap(x,.002,.06),vf or 0.
def la(b,n,v,vf,pan=0.,ecou=0.,dur=None,ton=1.): x,q=s(n,vf,dur,ton); pune(B(b)-q*30,x,v,pan,ecou)
def boabe(d,s_=0,n=60,k=1.):
    """boabe care cad unele peste altele: multe ciocnituri mici de lemn"""
    t=tt(d); y=np.zeros((len(t),2)); r=np.random.default_rng(s_)
    for _ in range(n): f=r.uniform(700,2100); m=int(.05*SR); q=np.arange(m)/SR; c=np.sin(2*np.pi*f*q)*np.exp(-150*q)+.7*fil(r.normal(0,1,m),1500,7000)*np.exp(-260*q); a=min(r.exponential(d*.28*k),d*.92); i=int(a*SR); p=r.uniform(.1,.9); g=r.uniform(.2,1)*(1-.6*a/d); e=min(m,len(t)-i); y[i:i+e]+=np.stack([c*(1-p),c*p],1)[:e]*g
    return y
# deschiderea: sticla cade în cadru, pufăit de parfum
pune(0,bas(105,42,.7,5),-6,0,.2); la(0,772,-10,.52); pune(0,sticla(1568,1.4,4),-19,.1,.5); la(1.0,1890,-17,.11,.2,.2)
la(2,2627,-11,.25); pune(B(2),bas(120,50,.4,9),-10); la(4,2608,-9,.46,0,.1); la(4,1311,-10,.48,0,.3,ton=.8); pune(B(4),bas(90,36,.8,5),-7)
la(4.1,1321,-13,.02,0,.2,dur=1.9); la(5,3000,-13,.07,-.3,.3); la(6,3000,-12,.07,.3,.3,ton=.8); la(7,1317,-12,.13,0,.3)
# cafeaua
la(8,2625,-9,.48); pune(B(8),bas(110,40,.8,5),-6); pune(B(8),boabe(1.5,1,110),-8,0,.12); pune(B(9),boabe(.5,2,22),-14); la(10,2622,-13,.47); pune(B(10),bas(120,52,.35,10),-11); pune(B(10),boabe(.7,3,34),-12); pune(B(11),boabe(.4,4,16),-15); pune(B(12),capac(3),-13); la(12.6,3179,-9,.08,0,.4,dur=.8)
# trandafirul
la(13,2625,-9,.48,ton=.9); pune(B(13),bas(105,38,.8,5),-6); la(13,2428,-13,.05); la(14,2428,-15,.05,-.4,ton=1.15); la(15,2627,-13,.25); la(15,2428,-14,.05,.4,ton=.9); pune(B(15),bas(120,52,.35,10),-11); la(16,3179,-15,.08,.3,.5,dur=.6,ton=1.4); la(17,2622,-14,.47); la(17,2428,-15,.05,ton=1.1); la(18,3179,-15,.08,-.3,.5,dur=.6,ton=1.6); la(18.6,3179,-9,.08,0,.4,dur=.8)
# vanilia
la(19,2625,-9,.48,ton=.85); pune(B(19),bas(100,38,.8,5),-6); w=vant(2.1,.5,200,1800,s=5,k=1.2); pune(B(19),w,-18,np.sin(np.linspace(0,14,len(w)))*.7,.2); la(20,1317,-14,.13,ton=.6); la(21,2627,-13,.25); pune(B(21),bas(120,52,.35,10),-11); la(22,1317,-14,.13,.2,ton=.7); la(23,2622,-14,.47); pana(B(24),vant(.5,.96,200,6000,s=6,k=2.6),-9,0,.2)
# pauza: o singură picătură
pune(B(24),bas(70,32,1.4,2.6),-8,0,.5); la(24,3179,-7,.08,0,.9,dur=1.6,ton=.7); 
for b,f in((26,.95),(28,.8),(30,.95)): la(b,3179,-11,.08,(-.35,.35,0)[(b-26)//2],.9,dur=1.2,ton=f); pune(B(b),bas(62,40,.4,7),-14)
w=vant(2.3,.985,120,7000,s=9,k=2.8); pana(B(32),w,-9,0,.3)
# drop: înapoi prin toate lumile
pune(B(32),bas(120,32,1.6,2.4),-2,0,.3); la(32,2908,-8,1.0,0,.1); la(32,1311,-8,.48,ton=.7)
for k,b in enumerate((32.9,33.8,34.7,35.5)): la(b,2627,-9,.25,(-1)**k*.5,ton=1.+.09*k); pune(B(b),bas(140,60,.2,14),-10)
pune(B(32.9),boabe(.3,8,18),-14); la(33.8,2428,-14,.05); pune(B(34.7),boabe(.5,9,40),-11); la(35.5,1317,-12,.13)
pune(B(36),bas(110,34,1.2,3.),-3,0,.2); la(36,772,-7,.52); pune(B(36),sticla(1318.5,2.,3.),-16,-.2,.6); pune(B(36),boabe(1.6,10,90),-13,0,.2); la(36,2428,-13,.05)
for b in(38,40,42): la(b,2625 if b%4 else 2627,-11,.48 if b%4 else .25,ton=1.05); pune(B(b),bas(120,46,.45,8),-9)
# tăieturile: sus-jos, fiecare cu alt pocnet
for i,b in enumerate(range(44,52)):
    pune(B(b),bas(135,55,.25,13),-8); la(b,2627 if i%2 else 2625,-12,.25 if i%2 else .48,(-1)**i*.4,ton=1.1); pune(B(b),capac(i),-14,(-1)**i*.3)
    if i%3==0: pune(B(b),boabe(.35,20+i,20),-15)
    elif i%3==1: la(b,2428,-16,.05)
# prețurile și finalul
la(52,2625,-10,.48); pune(B(52),bas(110,42,.6,6),-7); 
for b,f in((52.4,1568),(53.4,1318.5)): pune(B(b),capac(2),-9,-.5 if b<53 else .5,.2); pune(B(b),sticla(f,1.3,4),-17,-.5 if b<53 else .5,.6)
la(54,2627,-14,.25); la(56,2627,-14,.25,ton=.9); la(58,2608,-9,.46); pune(B(58),bas(110,40,.8,5),-6); pune(B(58),sticla(1568,2.,3.),-18,0,.7); la(60.2,1890,-15,.11,0,.3); la(62,2622,-15,.47); pana(B(64)-.5,vant(.5,.97,250,6000,s=30,k=2.6),-13)
i=dupa.index("# intrarea în etichetă"); j=dupa.index("e=np.sqrt(np.maximum")
fin="g=np.interp(n,[0,T(B(31.75)),T(B(31.8)),T(B(32))-.001,T(B(32))],[0,0,-40,-40,0]); M*=db(g)[:,None]\n"
dupa=dupa[:i]+fin+dupa[j:]
k=dupa.index("R=20*np.log10"); exec("# --- spațiul"+dupa[:k])
if os.environ.get("UNDA"):   # înălțimile undelor, cinci pe cadru, pentru panourile din „Cum am făcut-o”
    import json; un=lambda x:[round(float(v),3) for v in (lambda a:a/a.max())(np.abs(x[:N]).max(1)[:NCL*5*(SR//150)].reshape(NCL*5,-1).max(1))]; json.dump(dict(muzica=un(S),efecte=un(E)),open(os.environ["UNDA"],"w"))
