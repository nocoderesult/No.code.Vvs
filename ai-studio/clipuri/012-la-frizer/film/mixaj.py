"""mixaj.py MELODIE.wav IESIRE.wav DOAR_EFECTELE.wav: sunetul clipului „La frizer”, pe bătăi (120 pe minut), pornit de pe drop.
Mașina de tuns, foarfeca, pieptenele, clinchetele și trecerile prin aer sunt sintetizate aici; restul: numerele de la Mixkit, în SURSE.md"""
import sys,subprocess,os,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,lfilter
from scipy.ndimage import minimum_filter1d,maximum_filter1d,uniform_filter1d
SR=48000; NB=56; T=lambda b:b*.5; N=int(T(NB)*SR); DROP=24.0625; zar=np.random.default_rng(5); db=lambda v:10**(np.asarray(v,float)/20)
A5=os.environ["SFX5"]; A9=os.environ["SFX9"]
def cit(f,de=0.,dur=None): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",f"{de:.5f}","-i",f,*(["-t",f"{dur:.5f}"] if dur else []),"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
def fil(x,jos=None,sus=None,o=2,dus=False): w,k=([jos,sus],"band") if jos and sus else ((jos,"high") if jos else (sus,"low")); return (sosfiltfilt if dus else sosfilt)(butter(o,w,k,fs=SR,output="sos"),x,axis=0)
def cap(x,a=.002,z=.03): x=x.copy(); a=min(max(int(a*SR),1),len(x)//2); z=min(max(int(z*SR),1),len(x)//2); r=np.ones(len(x)); r[:a]=np.linspace(0,1,a); r[-z:]*=np.linspace(1,0,z)**1.5; return x*(r[:,None] if x.ndim==2 else r)
def vit(x,r): q=np.arange(0,len(x)-1,r); return np.stack([np.interp(q,np.arange(len(x)),x[:,c]) for c in (0,1)],1)
def ia(n,de=0.,dur=None,r=1.,jos=None,sus=None,a=.002,z=.05):
    f=f"{A9}/{n}.wav" if str(n).isdigit() else f"{A5}/{n}.wav"; x=cit(f,de,dur); x=vit(x,r) if r!=1 else x; x=fil(x,jos,sus) if jos or sus else x; return cap(x,a,z)
varf=lambda x,v: x*(db(v)/(np.abs(x).max()+1e-9)); st=lambda m: np.stack([m,m],1); tt=lambda d: np.arange(int(d*SR))/SR
fx=np.zeros((N+4*SR,2)); urme=[]
def pune(t,x,v=None,pan=0.,nume=""):
    """t: secunda la care începe; v: vârful în dB; pan −1..1 (sau o serie)"""
    x=st(x) if x.ndim==1 else x; x=varf(x,v) if v is not None else x; i=int(round(t*SR)); p=np.asarray(pan,float); th=(p+1)*np.pi/4; g=np.stack([np.cos(th),np.sin(th)],-1)*2**.5
    if i<0: x=x[-i:]; g=g if g.ndim==1 else g[-i:]; i=0
    n=min(len(x),len(fx)-i); fx[i:i+n]+=x[:n]*(g if g.ndim==1 else g[:n]); urme.append((round(t*2,2),nume))
def pana(t,x,v=None,pan=0.,nume=""): pune(t-len(x)/SR,x,v,pan,nume)
# ---------- sintetizate ----------
def masina(d,f0=98.,sarc=lambda t:0*t,vol=lambda t:0*t+1.,ton=1.,s=1):
    """mașina de tuns: motor cu armonice de metal, iar când prinde părul se afundă și fâșâie"""
    z=np.random.default_rng(s); t=tt(d); L=np.clip(sarc(t),0,1); j=lfilter([.0006],[1,-.9994],z.normal(0,1,len(t)))*.5; f=f0*(1-.075*L+.004*np.sin(2*np.pi*6.3*t)+.004*j); ph=np.cumsum(f)/SR; y=0
    for k in range(1,64):
        fk=k*f0*ton
        if fk>13000: break
        a=k**-.62*(.55+1.5*np.exp(-((fk-900)/420)**2)+2.2*np.exp(-((fk-2700)/800)**2)+1.7*np.exp(-((fk-5600)/1300)**2)); y=y+a*np.sin(2*np.pi*k*ph+z.uniform(0,6.28))*(1.25 if k%2==0 else .8)
    y=y/np.abs(y).max(); p=(.5+.5*np.sin(2*np.pi*2*ph))**4; n=fil(z.normal(0,1,len(t)),3200,9500); y=np.tanh(y*1.6)*.72+n*.16*(.3+p)
    c=fil(z.normal(0,1,len(t))*(z.random(len(t))<.022),1500,7500)*2.4; h=fil(z.normal(0,1,len(t)),1800,6500)*.20; return (y*(1-.12*L)+(c+h*(.4+.6*p))*L)*vol(t)
def foarfeca(v=1.,s=3):
    """clinchet: lamele alunecă una pe alta, apoi se închid"""
    z=np.random.default_rng(s); d=.34; t=tt(d); a=.055; u=np.clip(t/a,0,1); r=fil(z.normal(0,1,len(t)),4200,12500)*(u**2.2)*(t<a)*.55; q=t-a; m=q>=0; k=np.zeros(len(t))
    for f,g,dc in ((2140*v,.5,34),(3390*v,1.,30),(5230*v,.8,38),(7710*v,.55,52),(10400*v,.3,70)): k+=g*np.sin(2*np.pi*f*q+z.uniform(0,6))*np.exp(-dc*np.maximum(q,0))*m
    c=fil(z.normal(0,1,len(t)),1800,9000)*np.exp(-190*np.maximum(q,0))*m; return r+k*.42+c*.9
def pieptene(d=.45,n=30,s=4):
    z=np.random.default_rng(s); t=tt(d+.08); y=np.zeros(len(t))
    for i in range(n):
        q=(i/n)**.92*d+z.uniform(-.002,.002); f=1500+2300*(i/n)+z.uniform(-90,90); k=t-q; m=k>=0; y+=(np.sin(2*np.pi*f*k)*np.exp(-420*np.maximum(k,0))+.6*np.sin(2*np.pi*f*2.3*k)*np.exp(-600*np.maximum(k,0)))*m*(.6+.4*z.random())
    return y+fil(z.normal(0,1,len(t)),3000,9000)*.05*np.clip(t/.05,0,1)*np.clip((d+.05-t)/.08,0,1)
def clinc(f=2350.,d=.6,dc=11.):
    t=tt(d); return sum(g*np.sin(2*np.pi*f*r*t)*np.exp(-dc*q*t) for r,g,q in ((1,1,1),(2.76,.55,1.6),(5.4,.28,2.6),(1.005,.5,1.1)))*np.clip(t/.0008,0,1)
def bufnet(f0=95.,f1=46.,d=.30,dc=14.): t=tt(d); f=f1+(f0-f1)*np.exp(-34*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-dc*t)*np.clip(t/.002,0,1)
def pufnet(d=.42,s=9): z=np.random.default_rng(s); t=tt(d); return (fil(z.normal(0,1,len(t)),260,2600)+.5*fil(z.normal(0,1,len(t)),2600,8000))*np.clip(t/.03,0,1)*np.exp(-7.5*t)
def vant(d,vf,lo=250,hi=5200,s=10,k=2.2):
    """trecere prin aer, cu vârful la fracțiunea vf"""
    z=np.random.default_rng(s); t=tt(d)/d; e=np.where(t<vf,(t/vf)**k,((1-t)/(1-vf))**(k*.9)); n=z.normal(0,1,len(t)); a=fil(n,lo,hi*.35); b=fil(n,hi*.35,hi*1.6); return a*e+b*e**2.2*.9
oprit=lambda t,v=-8.,p=0.: (pune(t-.004,st(bufnet(92,48,.26,17)),v,p,"scaun oprit"),pune(t-.045,ia("im8",0,.36,1.02,jos=140),v-3,p,"lemn"),pune(t-.012,ia("2769",.045,.30,.78,jos=700,sus=7000,z=.2),v-11,p,"metal"))
# ---------- pe bătăi ----------
# 1. scaunul se învârte și se oprește pe palmă; telefonul își suflă bretonul
pune(0,vant(1.02,.62,180,4600,s=1),-13,np.linspace(-.7,.55,int(1.02*SR)),"învârtire"); oprit(T(2),-7.5); pune(T(3)-.03,st(pufnet()),-9,0,"suflat")
# 2. mașina: urcă, pornește, trece peste litere
pana(T(4)+.30,vant(.40,.75,300,4200,s=2),-16,.2,"urcă mașina"); pune(T(5)-.006,ia("cl1",0,.16,1.,jos=300),-8,.1,"pornit")
d=T(6.75)-T(5); s2=masina(d,98,lambda t: np.clip((t-.47)/.05,0,1)*np.clip((.80-t)/.10,0,1),lambda t: np.clip(t/.02,0,1)*(.50+.50*np.clip((t-.40)/.09,0,1))*np.clip((d-t)/.16,0,1)); pune(T(5),st(s2),-9.5,np.interp(tt(d),[0,.42,.50,.78,d],[.05,-.25,-.75,.75,.95]),"mașina peste litere"); pune(T(6)-.10,vant(.42,.30,300,6000,s=3),-13,np.linspace(-.8,.8,int(.42*SR)),"trecere"); pune(T(6.2),st(fil(zar.normal(0,1,int(.62*SR)),900,5200)*np.sin(np.linspace(0,np.pi,int(.62*SR)))**2),-25,0,"cade părul")
# 3. laterala stângă, laterala dreaptă, apoi cadrul crește
for a,b_,h,p,k in ((8.15,10.,9.5,-.65,5),(10.,11.7,11.,.65,6)):
    d=T(b_)-T(a); x=T(h)-T(a); pune(T(a),st(masina(d,98 if k==5 else 104,lambda t: np.clip((t-x+.44)/.08,0,1)*np.clip((x+.03-t)/.03,0,1),lambda t: np.clip(t/.10,0,1)*np.clip((d-t)/.18,0,1),s=k)),-10.5,p,"mașina pe laterală"); pune(T(h)-.050,ia("ha6",.02,.16,1.15,jos=900),-9,p*.6,"taie marginea"); pune(T(h)-.004,st(bufnet(120,60,.16,24)),-13,p*.4,"margine")
pana(T(12.5)+.05,vant(.62,.86,240,5200,s=6),-13,0,"cadrul crește"); pune(T(12.5)-.004,st(bufnet(105,50,.24,17)),-10,0,"plin")
d=T(16)-T(14); pune(T(14),st(masina(d,147,lambda t: .35+.35*(np.sin(2*np.pi*4*t)>.2),lambda t: np.clip(t/.01,0,1)*np.clip((d-t)/.03,0,1),1.15,7)),-13.5,.15,"mașina adevărată")
# 4. cuvântul lung cade, foarfeca îl scurtează de două ori, apoi foarfeca adevărată
pana(T(16)+.20,vant(.26,.7,220,3800,s=8),-15,0,"cade cuvântul"); pune(T(16)+.17,st(bufnet(88,46,.22,17)),-12,0,"așezat")
for b_,v in ((18.,1.),(20.4667,1.09)): pune(T(b_)-.055,st(foarfeca(v,int(b_))),-5.5,.25 if b_<19 else -.25,"clinchet"); pune(T(b_)-.02,ia("2378",1.60 if b_<19 else 2.02,.20,1.05,jos=1500),-11,0,"hârtie"); pune(T(b_)+.05,vant(.40,.25,220,3000,s=int(b_)),-17,0,"cade bucata")
for b_,v,g,s_ in ((22.,1.12,-8,31),(22.5,1.2,-11,32),(23.,1.14,-8.5,33),(23.5,1.22,-9.5,34),(23.76,1.05,-4.5,35)): pune(T(b_)-.055,st(foarfeca(v,s_)),g,.2,"foarfeca adevărată")
# 5. pieptenele trece prin litere; pulverizatorul
pune(T(24.6),st(pieptene(.44)),-8.5,np.interp(np.arange(int(.52*SR))/SR,[0,.44],[-.8,.8]),"pieptene"); pune(T(25.5)-.004,ia("po2",0,.22,.9),-11,0,"gata"); pune(T(27)-.03,ia("1890",.09,.52,1.),-11,.35,"pulverizator")
# 6. oglinda vine, două atingeri, apoi liniște și intrăm în telefon
pune(T(28)-.02,vant(.55,.72,260,4800,s=11),-14,np.linspace(.9,.35,int(.55*SR)),"oglinda"); pune(T(28.5)-.004,ia("po2",0,.2,1.15),-13,0,"așa?")
for b_,v,p in ((30.,1.,.45),(30.5,1.12,.5)): pune(T(b_)-.001,st(clinc(2093*v)),-13,p,"clinchet oglindă")
x=ia("im6",0,1.1,.9,jos=70)[::-1]; pana(T(32),cap(x[-int(.46*SR):],.40,.004),-9,0,"invers"); pana(T(32)+.01,vant(.50,.97,220,7000,s=12,k=3.),-10,0,"intrarea")
# 7. reclama
pune(T(32)-.004,ia("im5",.03,1.4,1.,sus=2200,z=.8),-6.5,0,"lovitură adâncă"); pune(T(32)-.045,ia("im6",0,.9,1.,z=.5),-9,0,"izbitură")
pune(T(32.75),vant(.62,.62,300,6500,s=13),-11,np.linspace(-.1,.8,int(.62*SR)),"pelerina"); pune(T(33.35)-.12,ia("1898",1.28,.36,1.),-12,.45,"pânza"); pune(T(33.5)-.004,st(bufnet(100,44,.34,12)),-8,0,"UNUL"); pune(T(33.5)-.045,ia("im8",0,.36,.8,jos=90),-9,0,"UNUL lemn")
for b_,v,s_ in ((35.,1.1,41),(35.5,1.18,42),(36.,1.12,43)): pune(T(b_)-.055,st(foarfeca(v,s_)),-9.5,-.25,"foarfeca")
pune(T(36.5)-.10,vant(.30,.36,400,6500,s=14),-15,0,"tăietură"); pune(T(37.)-.09,ia("2799",.06,.9,1.,jos=900,z=.6),-9,.1,"briciul se deschide"); pune(T(37.)-.002,st(clinc(3136,.9,7)),-19,.1,"sclipire")
[pune(T(b_)-.055,st(foarfeca(v,s_)),-9,.15,"foarfeca pe barbă") for b_,v,s_ in ((38.,1.06,51),(38.5,1.16,52))]; pune(T(39)-.09,vant(.26,.35,400,6000,s=15),-15,0,"tăietură"); pune(T(39.2),st(pieptene(.30,14,s=21)),-19,-.2,"pieptene în barbă")
pune(T(40)-.004,st(bufnet(95,46,.26,15)),-11,0,"TE RIDICI")
for b_,r in ((41.5,.94),(42.,1.),(43.,1.09)): pune(T(b_)-.02,ia("ab1",.36,.34,r,jos=350,z=.2),-13,0,"pompa scaunului"); pune(T(b_)-.045,ia("im8",0,.36,.86*r,jos=110),-8 if b_>42.5 else -11,0,"treaptă"); pune(T(b_)-.003,st(bufnet(100*r,48*r,.22,17)),-9 if b_>42.5 else -13,0,"treaptă bas")
# 8. intră așa / iese așa / scaunul e liber / RUN
for b_ in (44.,46.): pana(T(b_+.5)+.02,vant(.34,.80,200,5200,s=int(b_)),-12,np.linspace(-.8,.3,int(.34*SR)),"învârtire"); oprit(T(b_+.5),-7.5)
pune(T(46.5)-.002,st(clinc(2637,.8,8)),-19,.2,"freza gata")
pune(T(48)-.02,vant(.80,.55,180,4600,s=16),-13,np.linspace(.7,-.5,int(.80*SR)),"învârtire"); oprit(T(49.5),-8); pune(T(49.9),ia("1016",.05,.45,.8,jos=250),-22,0,"scârțâit")
pana(T(52)+.02,vant(.62,.70,180,4800,s=17),-13,np.linspace(-.7,.4,int(.62*SR)),"se întoarce"); oprit(T(52),-9); pune(T(52.5)-.045,ia("im6",0,.8,1.06,z=.45),-6.5,0,"RUN"); pune(T(52.5)-.004,st(bufnet(110,46,.36,11)),-7,0,"RUN bas"); pune(T(52.5)-.002,st(clinc(3136,1.1,5.5)),-18,0,"RUN sclipire")
w=vant(.62,.90,180,6500,s=18,k=2.6); pana(T(56)+.0,cap(w,.002,.004),-10,np.linspace(.6,-.7,len(w)),"o ia de la capăt")
E=fx[:N].copy()
# ---------- melodia: de pe drop, 28 de secunde ----------
M=cit(sys.argv[1],DROP,T(NB)); M=np.pad(M,((0,max(N-len(M),0)),(0,0)))[:N]; M=M/np.abs(M).max(); n=np.arange(N)/SR
def fereastra(a,b,x=.006): return np.clip((n-a)/x,0,1)*np.clip((b-n)/x,0,1)
# cuvântul urât: vocea din mijloc se stinge, basul și toba rămân, iar foarfeca îl acoperă
f=fereastra(35.925-DROP,36.30-DROP,.012)[:,None]; m=M.mean(1,keepdims=True); mj=fil(m,None,230,2,True); M=M*(1-f)+((M-m)*.45+mj+(m-mj)*.05)*f
# o bătaie de liniște înainte de reclamă
a=T(31.)+.05; q=(np.clip((n-a)/.30,0,1)*(n<T(32)-.0008))[:,None]; inf=fil(fil(M,None,330,2),None,420,2); M=(M*(1-q)**1.5+inf*q**.7*1.2); g=np.interp(n,[0,a,a+.22,T(31.72),T(31.80),T(32)-.0008,T(32)],[0,0,-5,-20,-70,-70,0]); M*=db(g)[:,None]
# melodia se dă la o parte când vorbesc uneltele
e=np.sqrt(np.maximum(uniform_filter1d((E**2).mean(1),int(.012*SR)),0)); e=maximum_filter1d(e,int(.010*SR)); c=np.exp(-1/(.16*SR)); r=lfilter([1-c],[1,-c],e); r=np.maximum(r,uniform_filter1d(e,int(.02*SR))*.8); red=np.clip((20*np.log10(r+1e-6)+34)/16,0,1)*4.6; GM=-3.2
S=M*db(GM-red)[:,None]; mix=S+E*db(1.0); mix=np.tanh(mix*1.04)/np.tanh(1.04)
def limita(x,tp=-1.2):
    o=np.abs(resample_poly(x,4,1,axis=0)).max(1); o=np.pad(o,(0,max(4*len(x)-len(o),0)))[:4*len(x)].reshape(-1,4).max(1); g=np.minimum(1,db(tp)/(o+1e-9)); k=int(.0025*SR); g=minimum_filter1d(g,2*k+1); g=uniform_filter1d(g,k); c=np.exp(-1/(.06*SR)); y=g.copy(); y=np.minimum(y,1); return x*y[:,None]
def scrie(f,x): x=cap(x,.0004,.003); subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le",f],input=x.astype(np.float32).tobytes(),check=True)
scrie(sys.argv[2],limita(mix)); Ed=np.tanh(E*db(4.5)); scrie(sys.argv[3],limita(Ed,-2.)); print(len(urme),"sunete")
if os.environ.get("CONTROL"):  # cât iese fiecare efect peste muzică, în banda lui cea mai bună (o treime de octavă)
    from numpy.fft import rfft,rfftfreq
    mu=S.mean(1); ef=(E*db(1.)).mean(1); fc=np.geomspace(60,14000,24)
    for b_,nume in sorted(urme):
        i=int(T(b_)*SR); L=int(.30*SR); d_=max((np.sum(ef[j:j+4800]**2),j) for j in range(max(i,0),min(i+L,N-4800),480))[1] if i<N-L-4800 else max(min(i,N-4801),0)
        w=np.hanning(4800); A=np.abs(rfft(ef[d_:d_+4800]*w))**2; B=np.abs(rfft(mu[d_:d_+4800]*w))**2; f=rfftfreq(4800,1/SR); r=[]
        for c_ in fc:
            k=(f>c_/1.122)&(f<c_*1.122)
            if k.any() and A[k].sum()>A.sum()*.02: r.append((10*np.log10(A[k].sum()/(B[k].sum()+1e-9)+1e-9),int(c_)))
        r=max(r) if r else (-99,0); print(f"b{b_:6.2f} {nume:22s} {r[0]:+5.1f} dB peste muzică la {r[1]} Hz",("  <-- slab" if r[0]<3 else ""))
