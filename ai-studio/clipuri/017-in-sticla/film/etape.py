"""etape.py EXR STADII WEB: imaginile pentru „Cum am făcut-o”: scheletul peste lut, lutul, cadrul final fără texte și cadrul fără culoare; toate cu aceeași cameră"""
import sys,os,glob; from concurrent.futures import ProcessPoolExecutor as PE
A_=sys.argv; from monta import *
D,ST,WB=sys.argv[1:4]; FIN=dict(tr=range(176,232),ca=range(116,163),va=range(252,297),pi=range(338,354),fi=range(466,554),m2=range(643,656))
def scr(f,z): os.makedirs(os.path.dirname(f),exist_ok=True); cv2.imwrite(f,(np.clip(z,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,91])
def cit(f): z=cv2.imread(f); return None if z is None else cv2.resize(z,(W,H),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255
def lucru(a):
    t,k,n=a
    if t=="fin":
        S=Surse(D); scr(f"{WB}/a/ad/{n:04d}.jpg",S(k,n))
        if k=="fi" and n>=515: x=exr(S.F[k][int(S.N[k][np.argmin(np.abs(S.N[k]-n))])]); x=cv2.resize(np.maximum(x,0),(W,H)); m=x@np.array([.2126,.7152,.0722],np.float32); x=m[...,None]+(x-m[...,None])*.34; y=np.clip(np.maximum(x,1e-6)**(1/3.1)*.62+.17,0,1); scr(f"{WB}/a/br/{n:04d}.jpg",y)   # „plat”, ca filmarea în log
    if t=="lut": scr(f"{WB}/st/{k}-lut/{n:04d}.jpg",cit(f"{ST}/{k}-lut/{n:04d}.png"))
    if t=="sarma":
        z=cit(f"{ST}/{k}-sarma/{n:04d}.png"); l=cit(f"{ST}/{k}-lut/{n:04d}.png"); 
        if l is not None: g=l.mean(2,keepdims=True); f=np.clip((z.max(2,keepdims=True)-.12)/.35,0,1); z=np.maximum(z,(g**1.2*.60*np.array([1.,.80,.72],np.float32))*(1-f))
        scr(f"{WB}/st/{k}-sarma/{n:04d}.jpg",z)
if __name__=="__main__":
    L=([("fin",k,n) for k,r in FIN.items() for n in r] if not os.environ.get("FARA") else [])+[(t,os.path.basename(d)[:-len(t)-1],int(os.path.basename(f)[:4])) for t in("sarma","lut") for d in glob.glob(f"{ST}/*-{t}") for f in glob.glob(d+"/*.png")]
    with PE(int(os.environ.get("P","4"))) as ex: list(ex.map(lucru,L,chunksize=8)); print(len(L))
