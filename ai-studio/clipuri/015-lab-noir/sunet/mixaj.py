"""mixaj.py a|b MELODIE IESIRE.wav: sunetul reclamei, pe bătăi (120 pe minut). a = „No More” (CC BY), b = melodia proprietarului. Toate efectele sunt sintetizate aici."""
import sys,subprocess,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,lfilter
from scipy.ndimage import minimum_filter1d,maximum_filter1d,uniform_filter1d
SR=48000; NC=750; T=lambda c:c/30; N=int(T(NC)*SR); db=lambda v:10**(np.asarray(v,float)/20); V,SURSA,OUT=sys.argv[1:4]
DE=dict(a=46.068,b=24.0625)[V]
def cit(f,de,dur): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",f"{de:.5f}","-i",f,"-t",f"{dur:.5f}","-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
def fil(x,jos=None,sus=None,o=2,dus=False): w,k=([jos,sus],"band") if jos and sus else ((jos,"high") if jos else (sus,"low")); return (sosfiltfilt if dus else sosfilt)(butter(o,w,k,fs=SR,output="sos"),x,axis=0)
def cap(x,a=.002,z=.03): x=x.copy(); a=max(int(a*SR),1); z=max(int(z*SR),1); r=np.ones(len(x)); r[:a]=np.linspace(0,1,a); r[-z:]*=np.linspace(1,0,z)**1.5; return x*(r[:,None] if x.ndim==2 else r)
st=lambda m:np.stack([m,m],1); tt=lambda d:np.arange(int(d*SR))/SR; fx=np.zeros((N+5*SR,2)); amb=np.zeros_like(fx); zg=lambda n,s:np.random.default_rng(s).normal(0,1,n)
def pune(c,x,v,pan=0.,ecou=.0):
    x=st(x) if x.ndim==1 else x; x=x*(db(v)/(np.abs(x).max()+1e-9)); th=(np.asarray(pan,float)+1)*np.pi/4; g=np.stack([np.cos(th),np.sin(th)],-1)*2**.5; x=x*g; i=int(round(T(c)*SR)); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(fx)-i); fx[i:i+n]+=x[:n]; amb[i:i+n]+=x[:n]*ecou
def pana(c,x,v,pan=0.,ecou=0.): pune(c-len(x)/SR*30,x,v,pan,ecou)
def bas(f0=92.,f1=38.,d=.9,dc=4.2): t=tt(d); f=f1+(f0-f1)*np.exp(-26*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-dc*t)*np.clip(t/.002,0,1)+.12*fil(zg(len(t),1),900,5000)*np.exp(-60*t)
def sticla(f=2100.,d=1.4,dc=5.): t=tt(d); return sum(g*np.sin(2*np.pi*f*r*t+p)*np.exp(-dc*q*t) for r,g,q,p in ((1,1,1,0),(1.006,.6,1.1,1),(2.32,.5,1.7,.3),(4.25,.28,2.6,.8),(6.63,.13,4,.2)))*np.clip(t/.0006,0,1)
def vant(d,vf,lo=250,hi=5200,s=10,k=2.2): t=tt(d)/d; e=np.where(t<vf,(t/vf)**k,((1-t)/(1-vf+1e-6))**(k*.9)); n=zg(len(t),s); return fil(n,lo,hi*.35)*e+fil(n,hi*.35,hi*1.6)*e**2.2*.9
def picatura(f=620.,d=.42): t=tt(d); fr=f*(1+1.5*np.clip(t/.09,0,1)**1.6); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-15*t)*np.clip(t/.003,0,1)
def capac(s=0): t=tt(.35); n=zg(len(t),20+s); return fil(n,1800,7500)*np.exp(-170*t)+.9*np.sin(2*np.pi*(310+14*s)*t)*np.exp(-42*t)+.5*fil(np.roll(n*np.exp(-150*t),int(.019*SR)),900,4200)
def torn(d=.55):
    t=tt(d); y=np.zeros(len(t)); r=np.random.default_rng(8)
    for k in range(46): a=r.uniform(0,d*.86); b=picatura(260+900*(a/d)+r.uniform(-60,120),.10); i=int(a*SR); m=min(len(b),len(y)-i); y[i:i+m]+=b[:m]*r.uniform(.3,1)
    return y+.18*fil(zg(len(t),9),500,3500)*np.sin(np.pi*t/d)*np.abs(y).max()
def sclipire(d,s=3):
    t=tt(d); y=np.zeros(len(t)); r=np.random.default_rng(s)
    for k in range(int(d*16)): b=sticla(r.choice([2637,3136,3520,4186,5274]),.5,9); i=int(r.uniform(0,d*.8)*SR); m=min(len(b),len(y)-i); y[i:i+m]+=b[:m]*r.uniform(.15,1)
    return y
# --- efectele, pe cadre ---
pune(0,bas(),-7,0,.25); w=vant(1.5,.55,900,9000,s=2,k=1.4); pune(0,w,-19,np.linspace(-.9,.9,len(w)),.4)
pune(45,bas(110,44,.6,6),-8,0,.2); pune(60,bas(120,50,.45,8),-11); pana(45,vant(.28,.92,300,6000,s=4),-18)
pana(90,vant(.5,.9,200,5000,s=5),-14,np.linspace(-.5,.4,int(.5*SR)),.2); pune(90,sticla(1568,2.2,2.6),-20,.1,.7)
pana(180,vant(.3,.93,400,7000,s=6),-16); pune(181,sclipire(1.4),-20,np.linspace(-.5,.5,int(1.4*SR)),.6)
pune(224,torn(),-13,0,.2); pune(225,bas(130,55,.4,8),-12); pune(237,sticla(1245,1.2,4),-21,0,.5)
pana(270,vant(.25,.93,300,5200,s=7),-17); pune(285,picatura(420,.5),-8,0,.6); pune(285,bas(100,46,.5,8),-12); pune(300,picatura(760,.3),-15,.15,.6); pune(306,picatura(980,.25),-19,-.2,.6)
for k,c in enumerate((315,328,341,352)): w=vant(.40,.45,300,4200,s=30+k,k=1.8); pune(c-3,w,-19,np.linspace(-.8,.8,len(w)),.2)
for k,c in enumerate((360,375,390,405)):
    pana(c,vant(.20,.95,300,5000,s=11+k),-17,-.2+.13*k); pune(c,capac(k),-6.5,-.25+.16*k,.25); pune(c,sticla(1850+130*k,.8,8),-18,-.25+.16*k,.4); pune(c,bas(120,60,.25,14),-12)
w=vant(1.1,.25,180,3800,s=16,k=1.6); pune(406,w,-17,0,.2)
pana(511,vant(.75,.88,140,5600,s=17,k=2.4),-10,0,.3); pune(512,bas(70,36,.8,5),-13)
pune(540,bas(98,34,1.4,2.8),-5,0,.3); pune(540,sticla(1318.5,2.,3.),-17,-.55,.7); pune(540,sticla(1046.5,2.2,2.8),-17,.55,.7)
pana(630,vant(.35,.92,250,4800,s=19),-16); pune(630,bas(100,42,.7,5),-9,0,.3); pune(682,sticla(1568,1.6,3.4),-20,0,.7); pune(700,sticla(2093,1.8,3.2),-21,.1,.7)
w=vant(.8,.96,200,6500,s=21,k=2.6); pana(750,cap(w,.002,.004),-13,np.linspace(.6,-.6,len(w)))
# --- spațiul: o încăpere mică, întunecată ---
r=np.random.default_rng(1); t=tt(1.5); ir=r.normal(0,1,(len(t),2))*np.exp(-4.6*t)[:,None]; ir=fil(ir,260,6500); ir/=np.sqrt((ir**2).sum(0)); from scipy.signal import fftconvolve
E=(fx+fftconvolve(amb,ir,axes=0)[:len(fx)]*.55)[:N]
# --- melodia ---
M=cit(SURSA,DE,T(NC)+.05)[:N]; M=np.pad(M,((0,N-len(M)),(0,0))); M/=np.abs(M).max(); n=np.arange(N)/SR
if V=="b":  # cuvântul urât: vocea din mijloc se stinge, basul și toba rămân
    z=.012; f=(np.clip((n-(35.925-DE))/z,0,1)*np.clip(((36.30-DE)-n)/z,0,1))[:,None]; m=M.mean(1,keepdims=True); mj=fil(m,None,230,2,True); M=M*(1-f)+((M-m)*.45+mj+(m-mj)*.05)*f
# intrarea în etichetă: totul se înfundă, apoi liniște, apoi prețul
a0=T(494) if V=="b" else T(500); q=(np.clip((n-a0)/.5,0,1)*(n<T(540)-.0008))[:,None]; inf=fil(fil(M,None,300,2),None,400,2); M=M*(1-q)**1.5+inf*q**.7*1.15; g=np.interp(n,[0,T(518),T(527),T(531),T(540)-.0008,T(540)],[0,-1,-16,-70,-70,0]); M*=db(g)[:,None]
if V=="a": M*=db(np.interp(n,[0,T(420),T(424),T(494),T(540)-.001,T(540)],[0,0,3.5,3.5,0,0]))[:,None]
M*=db(np.interp(n,[0,T(735),T(749.5)],[0,0,-5]))[:,None]
e=np.sqrt(np.maximum(uniform_filter1d((E**2).mean(1),int(.012*SR)),0)); e=maximum_filter1d(e,int(.01*SR)); c=np.exp(-1/(.16*SR)); r=lfilter([1-c],[1,-c],e); r=np.maximum(r,uniform_filter1d(e,int(.02*SR))*.8); red=np.clip((20*np.log10(r+1e-6)+34)/16,0,1)*4.
S=M*db(-3.6-red)[:,None]; mix=S+E*db(1.5); mix=np.tanh(mix*1.04)/np.tanh(1.04)
def limita(x,tp=-1.6):
    o=np.abs(resample_poly(x,4,1,axis=0)).max(1)[:4*len(x)].reshape(-1,4).max(1); g=np.minimum(1,db(tp)/(o+1e-9)); k=int(.0025*SR); return x*uniform_filter1d(minimum_filter1d(g,2*k+1),k)[:,None]
def lufs(x):
    p=subprocess.run(["ffmpeg","-hide_banner","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af","ebur128=peak=true","-f","null","-"],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode(); return float(p.split("Summary")[1].split("I:")[1].split("LUFS")[0])
for _ in range(4): L=lufs(limita(mix)); mix*=db(-13.4-L)
x=cap(limita(mix),.0004,.003); subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le",OUT],input=x.astype(np.float32).tobytes(),check=True); print(V,"LUFS",lufs(x),"vârf",round(20*np.log10(np.abs(x).max()),2))
R=20*np.log10(np.sqrt(np.maximum(uniform_filter1d((x**2).mean(1),int(.1*SR)),1e-9))); print("nivel pe scene",[(c,round(float(R[int(T(c)*SR)]),0)) for c in (3,48,93,183,228,288,363,408,470,505,535,543,633,700,745)])
