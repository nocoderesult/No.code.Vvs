"""Unelte de sunet: citire, volum, efecte făcute aici. Folosite de sunet.py."""
import subprocess,json,os,re,numpy as np
C=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/cale.json')); SR=48000; rng=np.random.default_rng(5)
def ia(f,a=0,d=None,filtru=None):
    c=['ffmpeg','-v','error']+(['-ss',str(a)] if a else [])+['-i',f]+(['-t',str(d)] if d else [])+(['-af',filtru] if filtru else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']; return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float).copy()
E=lambda n,a=0,d=None,f=None:ia(f"{C['efecte']}/{n}.wav",a,d,f)
db=lambda x:10**(x/20); rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); varf=lambda x,v:x/np.abs(x).max()*db(v); tt=lambda d:np.arange(int(d*SR))/SR; st=lambda x,w=0:np.stack([x,np.roll(x,int(w*SR))],1)
def capete(x,a=.004,b=.03):
    na,nb=max(1,int(a*SR)),max(1,int(b*SR)); x=x.copy(); x[:na]*=np.linspace(0,1,na)[:,None]; x[-nb:]*=np.linspace(1,0,nb)[:,None]; return x
class Banda:
    def __init__(s,T,bucla=False): s.N=round(T*SR); s.x=np.zeros((s.N,2)); s.b=bucla
    def pune(s,t,x,vol=0,pan=0):
        x=x*db(vol)*np.array([min(1,1-pan),min(1,1+pan)]); i=round(t*SR)
        if s.b: np.add.at(s.x,(np.arange(len(x))+i)%s.N,x); return
        if i<0: x=x[-i:]; i=0
        k=min(len(x),s.N-i)
        if k>0: s.x[i:i+k]+=x[:k]
    def la_varf(s,t,x,vol,pan=0): i=np.abs(x).sum(1); k=int(np.argmax(np.convolve(i,np.ones(480)/480,'same'))); s.pune(t-k/SR,varf(x,vol),0,pan)      # vârful sunetului cade exact la t
def zgomot(d,f0,f1,forma):
    n=int(d*SR); x=rng.standard_normal(n); o=np.zeros(n); K=20; w=np.hanning(2*n//K+2)
    for k in range(K+1):
        c=k*n//K; a,b=max(0,c-n//K),min(n,c+n//K); fc=f0*(f1/f0)**(k/K); X=np.fft.rfft(x[a:b]); fr=np.fft.rfftfreq(b-a,1/SR); X*=np.exp(-(np.log2(np.maximum(fr,1)/fc)/.45)**2); s=np.fft.irfft(X,b-a); o[a:b]+=s*w[a-(c-n//K):][:b-a][:len(s)]
    return capete(st(o*forma(np.linspace(0,1,n)),.006))
def clopot(f,d=.9): t=tt(d); return capete(st(np.sin(2*np.pi*f*t+1.4*np.exp(-t*7)*np.sin(4*np.pi*f*t))*np.exp(-t*5.5)+.3*np.sin(6*np.pi*f*t)*np.exp(-t*11),.004))
def bum(d=.9,f=44): t=tt(d); return capete(st(np.sin(2*np.pi*(f*t+90/12*(1-np.exp(-12*t))))*np.exp(-t*4.6)),.001,.1)
def voce_curata(f,niv=-15):
    x=ia(f,0,None,'highpass=f=90,equalizer=f=260:t=q:w=1:g=-2,equalizer=f=3600:t=q:w=1.1:g=3,equalizer=f=9500:t=q:w=1:g=1.5,acompressor=threshold=-21dB:ratio=3:attack=5:release=90:makeup=2'); e=np.convolve((x**2).mean(1),np.ones(960)/960,'same'); return x*db(niv-rms(x[e>1e-4]))
def jos_cat_vorbeste(voce,adanc=-9.5,intra=.05,iese=.22,inainte=.08):
    N=len(voce); act=(np.convolve((voce**2).mean(1),np.ones(2400)/2400,'same')>1e-5).astype(float); k=int(inainte*SR); act=np.concatenate([act[k:],np.zeros(k)]); a=act[::48]; g=np.zeros(len(a)); y=0; ka,kr=1-np.exp(-1/(intra*1000)),1-np.exp(-1/(iese*1000))
    for n in range(len(a)): y+=(a[n]-y)*(ka if a[n]>y else kr); g[n]=y
    return db(adanc*np.interp(np.arange(N),np.arange(len(g))*48,g))[:,None]
def scrie(f,x): subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',f],input=x.astype(np.float32).tobytes(),check=True)
def tarie(x):
    r=subprocess.run(['ffmpeg','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128=peak=true','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode(errors='ignore'); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
def la_tarie(x,tinta=-14.0,plafon=-1.3):
    p=db(plafon)
    for _ in range(4): x=x*db(tinta-tarie(x)); a=np.abs(x); m=a>p*.72; x=np.where(m,np.sign(x)*(p*.72+p*.28*np.tanh((a-p*.72)/(p*.28))),x)
    return x
