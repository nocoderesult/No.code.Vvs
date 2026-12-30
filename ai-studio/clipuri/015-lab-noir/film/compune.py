"""compune.py CADRE OUT.mp4 SUNET [a b]: culoare, lumină moale, granulație, texte, apoi mp4. Cadrele: CADRE/*/NNNN.exr"""
import sys,os,glob,subprocess; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from culoare import *; from texte import *; from concurrent.futures import ProcessPoolExecutor as PE
cv2.setNumThreads(1); LOV={0:.010,45:.012,60:.008,285:.006,360:.007,375:.007,390:.007,405:.008,540:.020,630:.010}
def cadru(n,D):
    f=glob.glob(f"{D}/*/{n:04d}.exr")+glob.glob(f"{D}/*/*/{n:04d}.exr"); x=exr(f[0]); x=x if x.shape[1]==1080 else cv2.resize(x,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    b=np.maximum(x-1.1,0); b=np.minimum(b,6); s=cv2.resize(b,(270,480),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(s,(0,0),5)*.10+cv2.GaussianBlur(s,(0,0),22)*.07; x=np.maximum(x,0)+cv2.resize(g,(1080,1920),interpolation=cv2.INTER_CUBIC)
    z=sum(v*np.exp(-(n-c)/4) for c,v in LOV.items() if n>=c)+(.05*(n-540)/90 if 540<=n<630 else 0); 
    if z>.0008: M=cv2.getRotationMatrix2D((540,960),0,1+z); x=cv2.warpAffine(x.astype(np.float32),M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    y=chihlimbar(grad(np.maximum(x,0),1.2)).astype(np.float32); r=np.random.default_rng(n); l=(y@np.array([.2126,.7152,.0722],np.float32)); gr=cv2.GaussianBlur(r.normal(0,1,(1920,1080)).astype(np.float32),(0,0),.7); y=y+(gr*(.006+.016*np.sqrt(np.clip(l,0,1))*(1-l*.6)))[...,None]
    y=np.clip(y,0,1) if os.environ.get("CURAT") else pune(np.clip(y,0,1),n); return (np.clip(y,0,1)*255+r.random((1920,1080,1),np.float32)-.0).clip(0,255).astype(np.uint8)
def u(a): n,D,P=a; p=f"{P}/{n:04d}.png"; cv2.imwrite(p,cadru(n,D)[...,::-1],[16,1]); return n
if __name__=="__main__":
    D,P=sys.argv[1:3]; L=[int(v) for v in sys.argv[3].split(",")] if len(sys.argv)>3 else range(750); os.makedirs(P,exist_ok=True)
    with PE(4) as ex: print(len(list(ex.map(u,[(n,D,P) for n in L],chunksize=4))),"cadre")
