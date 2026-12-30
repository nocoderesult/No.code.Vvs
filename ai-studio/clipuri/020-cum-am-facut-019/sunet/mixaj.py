"""mixaj.py MELODIE SFX_DIR OUT.wav: „Cum am făcut-o” pentru 019, pe aceeași melodie, cu opt bătăi mai târziu; fiecare etapă, linie, fereastră și panou are sunetul ei"""
import sys,os
A17=os.path.dirname(os.path.abspath(__file__))+"/../../017-in-sticla/sunet/"; os.environ["CADRE"]="617"; src17=open(A17+"mixaj.py").read().replace('os.path.dirname(os.path.abspath(__file__))+"/"',"A17").replace('"DE=41.195"','"DE=44.62357"').split("# deschiderea")[0]; exec(src17)
def clic(q=0,f=2600): t=tt(.05); return fil(zg(len(t),60+q),1500,9000)*np.exp(-420*t)+.6*np.sin(2*np.pi*f*t)*np.exp(-260*t)
def linie(b,v=-15,q=1): w=vant(.34,.5,900,9000,s=int(b*7)+3,k=1.5); pune(B(b)-1,w,v,np.linspace(-.8,.8,len(w))*q,.2)   # linia de lumină care schimbă etapa
def zumi(b,sus=1,v=-12): la(b,2625 if sus else 2627,v,.48 if sus else .25,ton=1.05); pune(B(b),bas(125,50,.35,9),-9)
def tasta(b,v=-13,p=0.): pune(B(b),clic(int(b*10)),v,p); pune(B(b),capac(int(b*3)%5),v-4,p)
pune(0,bas(105,42,.7,5),-6,0,.2); la(0,772,-10,.52); la(0,2428,-13,.05); linie(1,-11); pune(B(1),bas(120,50,.4,9),-10); w=torn(.5); pune(B(1),w,-20,0,.3)
# trandafirul: schelet, lut, final
pune(B(2),bas(110,40,.7,5),-7); la(2,2608,-11,.46); tasta(2)
for b in(3,4): zumi(b,b%2); linie(b); la(b,2428,-15,.05)
la(4.4,3179,-14,.08,.2,.4,dur=.6,ton=1.4)
# cutia: carton, hârtie, apoi sticla se ridică
def fosnet(d,s_=0,n=90,lo=1800,hi=9000):
    t=tt(d); y=np.zeros((len(t),2)); r=np.random.default_rng(s_)
    for _ in range(n): m=int(r.uniform(.004,.030)*SR); a=r.uniform(0,d-.05); g=r.random()**2*(.35+.65*np.sin(np.pi*a/d)); c=fil(r.normal(0,1,m),lo*r.uniform(.7,1.3),hi)*np.exp(-np.linspace(0,6,m)); i=int(a*SR); e=min(m,len(t)-i); p=r.uniform(.15,.85); y[i:i+e]+=np.stack([c*(1-p),c*p],1)[:e]*g
    return y
def carton(b,v=-13): w=fil(zg(int(.40*SR),7),260,1900)*np.interp(np.linspace(0,1,int(.40*SR)),[0,.15,.6,1],[0,1,.5,0])*(1+.6*np.sin(2*np.pi*27*tt(.40))); pune(B(b),w,v,-.1,.15)
zumi(5); linie(5); carton(5,-9); pune(B(5.6),capac(1),-12); zumi(6,0,-14); linie(6); pune(B(6),fosnet(.42,2,90),-9); zumi(7); linie(7); pune(B(7)+2,sticla(1568,1.4,3.8),-16,0,.6); pune(B(7),fosnet(.3,5,40),-13,.1)
# ambra
zumi(8,0); linie(8); linie(8.5,-17); [pune(B(8)+k*3.2,sticla(f,1.2,4.6),-20,(-1)**k*.35,.6) for k,f in enumerate((784,988,1174.7,1568))]; zumi(9); linie(9); pune(B(9),sticla(1318.5,1.6,3.2),-17,0,.7); zumi(10,0); w=vant(1.1,.5,200,1800,s=5,k=1.2); pune(B(10),w,-17,np.linspace(.6,-.6,len(w)),.3)
# trandafirul intră în sticlă
zumi(11); linie(11); la(11,2836,-16,.04,0,.3); zumi(12,0); linie(12); tasta(12); [pune(B(12)+i*1.6,clic(i,1900+170*i),-18,.4) for i in range(6)]; zumi(13); linie(13); pune(B(13),boabe(.5,33,40),-11); pune(B(13),sticla(1568,1.6,3.6),-18,0,.6)
# curba zoomului
zumi(14,0); [pune(B(14)+2+i*1.6,sticla(1046.5*2**(i*2/12),.3,14),-19,-.4+.13*i,.2) for i in range(7)]; zumi(15); pana(B(16),vant(.4,.96,200,6000,s=6,k=2.6),-11,0,.2)
# pauza: culoare, sunet, randare
pune(B(16),bas(70,32,1.2,2.8),-9,0,.5); [tasta(16+x,-15,p) for x,p in((.25,.5),(.55,-.5),(.85,-.4))]; w=vant(1.0,.7,400,5200,s=41,k=1.4); pune(B(17),w,-17,np.linspace(-.6,.6,len(w)),.4); pune(B(17),sclipire(1.1),-24,0,.6); la(18,2622,-14,.47); pune(B(18),bas(62,40,.4,7),-14)
la(20,2627,-14,.25); tasta(20,-14); tasta(20.3,-15,-.4); [pune(B(20)+k*2.1,sticla(784*2**((k*5%12)/12),.22,18),-24,(-1)**k*.4) for k in range(11)]; la(22,2608,-14,.46); [pune(B(22)+2+k*1.55,clic(k%6,1800+60*k),-22+k*.25,0) for k in range(14)]; w=vant(1.6,.985,120,7000,s=9,k=2.8); pana(B(24),w,-9,0,.3)
# drop: câte o lume pe bătaie
pune(B(24),bas(120,32,1.6,2.4),-2,0,.3); la(24,2908,-8,1.0,0,.1); la(24,1311,-10,.48,ton=.7)
for i,b in enumerate(range(24,32)):
    linie(b,-12,(-1)**i); i and pune(B(b),bas(135,55,.25,13),-8); la(b,2627 if i%2 else 2625,-12,.25 if i%2 else .48,(-1)**i*.4,ton=1.1); pune(B(b),capac(i),-14,(-1)**i*.3)
    {0:lambda:la(b,2428,-15,.05),1:lambda:pune(B(b),boabe(.35,50+i,24),-13),2:lambda:pune(B(b),sticla(1174.7,.9,5),-17,0,.5),3:lambda:pune(B(b),fosnet(.3,8,50),-11),4:lambda:pune(B(b),sticla(1318.5,1.2,4),-17,0,.5),5:lambda:la(b,1317,-15,.13,ton=.6),6:lambda:pune(B(b),boabe(.3,57,20),-14),7:lambda:carton(b,-13)}[i]()
# peretele cu toate cadrele
pune(B(32),bas(110,34,1.2,3.),-4,0,.2); la(32,772,-9,.52); w=vant(2.8,.35,160,4200,s=22,k=1.3); pune(B(32),w,-14,np.linspace(-.4,.4,len(w)),.3); [pune(B(32)+2+k*2.2,capac(k),-19-k*.2,(-1)**k*.5) for k in range(28)]; pana(B(40),vant(.5,.96,200,6000,s=8,k=2.4),-12,0,.2)
# finalul
pune(B(40),bas(110,36,1.3,2.8),-3,0,.3); la(40,2625,-10,.48); pune(B(40),sticla(1318.5,2.,3.),-16,0,.7)
for b in(41,42,43,44,45,46,47): pune(B(b),capac(b%5),-17,(-1)**b*.3); b%2 or pune(B(b),bas(120,48,.35,9),-11)
la(46,1890,-16,.11,0,.3)
i=dupa.index("# intrarea în etichetă"); j=dupa.index("e=np.sqrt(np.maximum"); dupa=dupa[:i]+"g=np.interp(n,[0,T(B(23.75)),T(B(23.8)),T(B(24))-.001,T(B(24)),T(B(46.5)),T(616.5)],[0,0,-40,-40,0,0,-9]); M*=db(g)[:,None]\n"+dupa[j:]
k=dupa.index("R=20*np.log10"); exec("# --- spațiul"+dupa[:k])
