"""imagini.py EXR STADII WEB [ce]: imaginile pentru „Cum am făcut-o”. ce: st = stadiile (schelet peste lut, lut, harta UV), br = cadrele fără culoare, foaie = miniaturile"""
import sys,os,glob; A20=os.path.dirname(os.path.abspath(__file__))+"/"; sys.path[:0]=[A20+"../../019-unele-seri/film"]
from monta import *
import monta
D,ST,WB=sys.argv[1:4]; CE=(sys.argv[4] if len(sys.argv)>4 else "st,br,foaie").split(",")
def scr(f,z): os.makedirs(os.path.dirname(f),exist_ok=True); cv2.imwrite(f,(np.clip(z,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,91])
def cit(f): z=cv2.imread(f); return None if z is None else cv2.resize(z,(W,H),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255
def lucru(a):
    t,k,n=a
    if t=="br":
        x=Surse(D).lin("ce",n)*EX["ce"]; m=x@np.array([.2126,.7152,.0722],np.float32); x=m[...,None]+(x-m[...,None])*.34; scr(f"{WB}/a/br/{n:04d}.jpg",np.clip(np.maximum(x,1e-6)**(1/3.1)*.62+.17,0,1))   # „plat”, ca filmarea în log
    if t=="uv":   # harta adevărată: ce punct din imagine se vede prin fiecare punct al sticlei
        S=Surse(D); u=cv2.GaussianBlur(np.minimum(S.lin("t1_uv",n),1.2),(0,0),1.2); a=np.clip(u[...,2:],0,1); q=np.maximum(u[...,2:],.02); c=np.concatenate([np.clip(u[...,:2]/q,0,1),np.full_like(a,.35)],2); g=.90+.10*((np.floor(c[...,:1]*18)+np.floor(c[...,1:2]*32))%2); b=np.clip(S.lin("t1",n)*1.1,0,1)**(1/2.2)*.38; scr(f"{WB}/st/t1-uv/{n:04d}.jpg",b*(1-a)+c*g*a)
    if t=="lut": scr(f"{WB}/st/{k}-lut/{n:04d}.jpg",cit(f"{ST}/{k}-lut/{n:04d}.png"))
    if t=="sarma":
        z=cit(f"{ST}/{k}-sarma/{n:04d}.png"); l=cit(f"{ST}/{k}-lut/{n:04d}.png")
        if l is not None: g=l.mean(2,keepdims=True); f=np.clip((z.max(2,keepdims=True)-.12)/.35,0,1); z=np.maximum(z,(g**1.2*.60*np.array([1.,.80,.72],np.float32))*(1-f))
        scr(f"{WB}/st/{k}-sarma/{n:04d}.jpg",z)
if __name__=="__main__":
    L=[]
    if "st" in CE: L+=[(t,os.path.basename(d)[:-len(t)-1],int(os.path.basename(f)[:4])) for t in("sarma","lut") for d in glob.glob(f"{ST}/*-{t}") for f in glob.glob(d+"/*.png")]+[("uv","t1",n) for n in range(134,155)]
    if "br" in CE: L+=[("br","ce",n) for n in range(468,512)]
    with PE(4) as ex: list(ex.map(lucru,L,chunksize=6)); print(len(L))
    if "foaie" in CE:
        M=[cv2.resize(cv2.imread(f"{WB}/a/at/{n:04d}.jpg"),(72,128),interpolation=cv2.INTER_AREA) for n in range(823)]; M+=[M[0]*0]*(-823%25); cv2.imwrite(f"{WB}/a/foaie.jpg",np.vstack([np.hstack(M[k:k+25]) for k in range(0,len(M),25)]),[1,91])
