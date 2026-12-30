"""mixaj.py MELODIE SFX_DIR OUT.wav: „Unele seri rămân cu tine”. Melodia de la 0:41 (140 bpm); sunete puține și moi, liniște adevărată la picătură, apoi drop-ul"""
import sys,os
A17=os.path.dirname(os.path.abspath(__file__))+"/../../017-in-sticla/sunet/"; src17=open(A17+"mixaj.py").read().replace('os.path.dirname(os.path.abspath(__file__))+"/"',"A17").split("# deschiderea")[0]; exec(src17)
def fosnet(d,s_=0,n=90,lo=1800,hi=9000):
    """hârtie care foșnește: sute de pocnituri scurte, în valuri"""
    t=tt(d); y=np.zeros((len(t),2)); r=np.random.default_rng(s_)
    for _ in range(n): m=int(r.uniform(.004,.030)*SR); a=r.uniform(0,d-.05); g=r.random()**2*(.35+.65*np.sin(np.pi*a/d)); c=fil(r.normal(0,1,m),lo*r.uniform(.7,1.3),hi)*np.exp(-np.linspace(0,6,m)); i=int(a*SR); e=min(m,len(t)-i); p=r.uniform(.15,.85); y[i:i+e]+=np.stack([c*(1-p),c*p],1)[:e]*g
    return y
def moale(b,v=-7,f=96): pune(B(b),bas(f,36,.9,4.),v,0,.25)
def trece(b0,b1,s_=1,v=-13):
    """ieșim din ingredient, sticla se rotește, intrăm în următorul"""
    d=(b1-b0)*B(1)/30; w=vant(d,.80,220,5200,s=int(b1),k=1.9); pune(B(b0),w,v,np.sin(np.linspace(-np.pi,np.pi,len(w)))*.7*s_,.25); pune(B((b0+b1)/2),sticla(1318.5,1.1,4.5),-22,.2*s_,.6); la(b0,2627,-17,.25,ton=.8)
# seara
moale(0,-8); pune(0,sticla(1046.5,2.2,2.4),-22,.1,.8); w=vant(1.7,.55,160,2400,s=3,k=1.3); pune(0,w,-21,np.linspace(-.8,.8,len(w)),.4)
# cutia: cartonul, hârtia, sticla care se ridică
moale(4,-8,110); w=fil(zg(int(.62*SR),7),260,1900)*np.interp(np.linspace(0,1,int(.62*SR)),[0,.15,.6,1],[0,1,.5,0])*(1+.6*np.sin(2*np.pi*27*tt(.62))); pune(B(3.95),w,-13,-.1,.15); pune(B(5.35),capac(1),-13,0,.2); pune(B(4.6),fosnet(.8,2,120),-15,0,.15); pune(B(5.7),fosnet(.55,5,60),-18,.1,.1); pune(B(5.6),sticla(1568,1.6,3.4),-19,0,.7); trece(6.7,8,1,-14)
# cafeaua, trandafirul, vanilia, ambra
moale(8); pune(B(8),boabe(1.3,1,70),-11,0,.15); pune(B(10),boabe(.5,2,18),-16,.2,.1); trece(10.4,12,-1)
moale(12); la(12,2428,-14,.05); la(13.2,2428,-19,.05,.3,ton=.9); trece(14.4,16,1)
moale(16); la(16.2,1317,-16,.13,0,.2,ton=.6); w=vant(1.5,.5,180,1500,s=5,k=1.2); pune(B(16),w,-20,np.sin(np.linspace(0,9,len(w)))*.6,.2); trece(18.4,20,-1)
moale(20); [pune(B(20)+k*3.2,sticla(f,1.6,3.6),-20-k*.8,(-1)**k*.35,.7) for k,f in enumerate((784,988,1174.7,1568))]; w=vant(1.1,.35,160,2600,s=15,k=1.6); pune(B(22.4),w,-15,np.linspace(.4,-.2,len(w)),.4)
# picătura: aproape nimic
pune(B(24),bas(66,32,1.4,2.6),-10,0,.5); la(24.5,3179,-9,.08,0,.9,dur=1.6,ton=.7); la(28,3179,-14,.08,.1,.9,dur=1.4,ton=.85); la(31.1,3179,-13,.08,0,.6,dur=.7,ton=1.15); w=vant(1.6,.985,120,6000,s=9,k=3.2); pana(B(32),w,-11,0,.3)
# muzica revine
pune(B(32),bas(118,32,1.7,2.3),-3,0,.3); la(32,2908,-10,1.0,0,.1); la(32,1311,-11,.48,ton=.7); pune(B(32),sticla(1318.5,2.4,2.4),-16,-.2,.7); pune(B(32.3),boabe(1.4,10,40),-18,0,.25); la(33.5,2428,-18,.05,.3)
for b,f in((36,988),(40,1174.7)): moale(b,-9); pune(B(b),sticla(f,2.,3.),-20,(.3 if b==36 else -.3),.7); w=vant(1.2,.5,200,2600,s=b,k=1.4); pune(B(b)-8,w,-20,np.linspace(-.6,.6,len(w))*(1 if b==36 else -1),.3)
pana(B(44),vant(.4,.95,260,5200,s=43,k=2.4),-15,0,.2)
# tăieturile: fiecare cu sunetul lucrului pe care îl vezi
for b in range(44,52): pune(B(b),bas(124,52,.28,12),-10)
pune(B(44),fosnet(.2,11,24),-17); la(45.1,1890,-13,.11,.1,.3); pune(B(46),capac(2),-12,-.2,.2); pune(B(47),sticla(1760,1.,5),-17,.3,.5); pune(B(48),fosnet(.42,12,70),-14,0,.2); pune(B(49),capac(0),-14,.2,.2); pune(B(50),capac(3),-13,-.2,.2); pune(B(50),sticla(1318.5,1.,5),-20,.3,.5); pune(B(51),sticla(1568,1.2,4),-17,0,.6)
for i,b in enumerate(range(45,52)): la(b,2627 if i%2 else 2625,-18,.25 if i%2 else .48,(-1)**i*.4,ton=1.05)
# dimineața
moale(52,-6); pune(B(52),sticla(1046.5,2.6,2.2),-17,-.2,.8); pune(B(52),sticla(1568,2.4,2.4),-20,.3,.8); [pune(B(b),sticla(f,1.3,4.5),v,p,.6) for b,f,v,p in((52.6,784,-22,-.2),(53.4,988,-23,.2),(54.4,1174.7,-21,0),(55.2,1568,-23,.1))]; moale(56,-12); moale(60,-13)
i=dupa.index("# intrarea în etichetă"); j=dupa.index("e=np.sqrt(np.maximum"); q="q=(np.clip((n-T(B(24)))/.35,0,1)*(1-np.clip((n-T(B(31.7)))/.05,0,1)))[:,None]; inf=fil(fil(M,None,900,2),None,1200,2); M=M*(1-q*.75)+inf*q*.62; g=np.interp(n,[0,T(B(24)),T(B(24.6)),T(B(31.6)),T(B(31.7)),T(B(32))-.001,T(B(32)),T(B(61.5)),T(822.5)],[0,0,-5,-4,-40,-40,0,0,-13]); M*=db(g)[:,None]\n"
dupa=dupa[:i]+q+dupa[j:]; k=dupa.index("R=20*np.log10"); exec("# --- spațiul"+dupa[:k])
if os.environ.get("UNDA"):   # înălțimile undelor, cinci pe cadru, pentru panourile din „Cum am făcut-o”
    import json; un=lambda x:[round(float(v),3) for v in (lambda a:a/a.max())(np.abs(x[:N]).max(1)[:NCL*5*(SR//150)].reshape(NCL*5,-1).max(1))]; json.dump(dict(muzica=un(S),efecte=un(E)),open(os.environ["UNDA"],"w"))
