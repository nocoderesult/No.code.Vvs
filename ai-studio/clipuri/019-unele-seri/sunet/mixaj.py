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
# cutia: capacul se dă pe spate, hârtia se ridică, sticla urcă și se rotește
def rotire(b0,b1,ture,v=-13,s_=1,sd=0,top=6500):
    """aer tăiat de sticla care se învârte: câte un val la fiecare tură, tot mai rar, dintr-o parte în alta"""
    d=(b1-b0)*B(1)/30; w=vant(d,.12,260,top,s=40+sd,k=1.5); x=np.linspace(0,1,len(w)); f=ture*(1-(1-x)**2.6); am=.28+.72*np.abs(np.sin(np.pi*f))**1.5; pune(B(b0),w*(am if w.ndim==1 else am[:,None])*(1-x*.0),v,s_*.75*np.sin(2*np.pi*f/2),.25)
def pocnet(b,v=-6):
    """ingredientul explodează pe bătaie: lovitură scurtă, aer împins, apoi nimic care să acopere muzica"""
    pune(B(b),bas(104,34,1.,3.4),v,0,.2); w=vant(.62,.04,180,7000,s=int(b)+70,k=2.2); pune(B(b)-.5,w,v-6,np.linspace(-.2,.6,len(w)),.25); la(b,2627,v-8,.25,ton=.72)
def vartej(b,s_=1):
    """se strâng în jurul sticlei, sticla se oprește cu un clinchet, apoi pornește spre următorul"""
    rotire(b+1.35,b+3.3,1.5,-11,s_,int(b)); pune(B(b+2.95),sticla(1318.5 if s_>0 else 1174.7,1.4,3.8),-18,.15*s_,.6); w=vant((.70)*B(1)/30,.93,240,6800,s=int(b)+5,k=2.6); pana(B(b+4),w,-12,.4*s_,.2)
moale(4,-7,110); w=fil(zg(int(.62*SR),7),260,1900)*np.interp(np.linspace(0,1,int(.62*SR)),[0,.15,.6,1],[0,1,.5,0])*(1+.6*np.sin(2*np.pi*27*tt(.62))); pune(B(4.08),w,-11,-.1,.15); pune(B(5.4),capac(1),-13,0,.2); pune(B(4.5),fosnet(.95,2,170),-12,0,.15); pune(B(5.1),fosnet(.5,5,70),-16,.1,.1); w=vant(1.0,.45,150,3800,s=11,k=1.6); pune(B(4.95),w,-13,np.linspace(-.3,.2,len(w)),.35); rotire(5.05,7.7,1.75,-13,1,1); pune(B(5.05),sticla(1568,1.6,3.4),-18,0,.7); pune(B(7.15),sticla(1318.5,1.8,2.8),-17,0,.7); w=vant(.32,.95,240,6800,s=78,k=2.6); pana(B(8),w,-13,.2,.2)
# cafeaua, trandafirul, vanilia, ambra: pocnet, vârtej, clinchet
pocnet(8); pune(B(8),boabe(1.2,1,110),-9,0,.15); pune(B(9.6),boabe(1.1,2,60),-14,.2,.15); vartej(8,1)
pocnet(12,-7); la(12,2428,-13,.05); w=fosnet(.8,31,60,900,5200); pune(B(12),w,-17,.1,.2); la(13.5,2428,-17,.05,.3,ton=.9); vartej(12,-1)
pocnet(16,-7); la(16.05,1317,-14,.13,0,.2,ton=.7); la(17.6,1317,-18,.13,.2,.2,ton=1.); pune(B(16),fosnet(.35,33,30,700,3800),-17,0,.2); vartej(16,1)
pocnet(20); [pune(B(20)+k*2.4,sticla(f,1.6,3.6),-16-k*.8,(-1)**k*.4,.7) for k,f in enumerate((784,988,1174.7,1568))]; pune(B(20),boabe(.9,41,40),-17,0,.3); vartej(20,-1)
# picătura: aproape nimic
pune(B(24),bas(66,32,1.4,2.6),-10,0,.5); la(24.5,3179,-9,.08,0,.9,dur=1.6,ton=.7); la(28,3179,-14,.08,.1,.9,dur=1.4,ton=.85); la(31.1,3179,-13,.08,0,.6,dur=.7,ton=1.15); w=vant(1.6,.985,120,6000,s=9,k=3.2); pana(B(32),w,-11,0,.3)
# muzica revine
pune(B(32),bas(118,32,1.7,2.3),-3,0,.3); la(32,2908,-10,1.0,0,.1); la(32,1311,-11,.48,ton=.7); pune(B(32),sticla(1318.5,2.4,2.4),-16,-.2,.7); pune(B(32.3),boabe(1.4,10,40),-18,0,.25); la(33.5,2428,-18,.05,.3); rotire(32.05,36.2,2.6,-12,1,9,5200); pune(B(35.6),sticla(1318.5,1.8,3.),-19,.1,.7)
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
