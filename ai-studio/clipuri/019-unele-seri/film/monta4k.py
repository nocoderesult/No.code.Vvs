"""monta4k.py SURSE OUT [cadre|tot]: montajul în 4K (2160×3840). Tăieturile cad pe bătaie, din mișcare în mișcare. Textul e cel aprobat, cuvânt cu cuvânt.
K=1|2 mărimea (1 = 1080p), EXT=jpg|png, CURAT=1 fără text"""
import sys,os; K=float(os.environ.get("K","2"))
from monta import *; import monta as M
M.W=W=int(1080*K); M.H=H=int(1920*K); YY,XX=np.mgrid[0:H,0:W].astype(np.float32); YY/=K; XX/=K
EX.update(cu=1.15,ca=1.15,tr=1.18,va=1.12,am=1.12); CO.update(cu=1.12,ca=1.13,tr=1.13,va=1.12,am=1.12)
SC=[(0,"de"),(4,"cu"),(8,"ca"),(12,"tr"),(16,"va"),(20,"am"),(24,"pi"),(32,"ce")]+[(44+i,f"r{i}") for i in range(8)]+[(52,"fi")]
def scena4(n): return [k for b,k in SC if n>=B(b)-.01][-1]
def mic(x,s): return cv2.resize(cv2.GaussianBlur(cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA),(0,0),s),(W,H),interpolation=cv2.INTER_CUBIC)
def cul4(x,co,sa=1.08,au=False):
    b=np.minimum(np.maximum(x-1.0,0),5); y=grad(x+np.maximum(mic(b,4)*.085+mic(b,20)*.07,0),1.2,sa,co).astype(np.float32); return chihlimbar(y) if au else y
def ascute(im):   # claritate fină, doar pe detaliul mic
    return im+(im-cv2.GaussianBlur(im,(0,0),1.1*K))*.22
@lru_cache(64)
def rand4(t,m,sp=0.):
    """rândul de text la mărimea filmului, cu aceeași grosime și același desen al literei ca la 1080p"""
    q=2*K; F=ImageFont.truetype(AC+"newsreader.ttf",int(m*q)); F.set_variation_by_axes([400 if m>140 else 450,72 if m>140 else 48]); w=sum(F.getlength(c)+sp*m*q for c in t)-sp*m*q if sp else F.getlength(t); im=Image.new("L",(int(w+m*q),int(m*2*q)),0); d=ImageDraw.Draw(im)
    if sp:
        x=m*q/2
        for c in t: d.text((x,m*1.3*q),c,font=F,fill=255,anchor="ls"); x+=F.getlength(c)+sp*m*q
    else: d.text((m*q/2,m*1.3*q),t,font=F,fill=255,anchor="ls")
    return np.asarray(im,np.float32)/255,w/2
def scrie4(im,L,m,y,cul,a,fum=0.,sp=0.,mar=1.,dy=0.):
    if a<=0: return im
    ov=np.zeros((H,W),np.float32)
    for i,t in enumerate(L): g,w=rand4(t,m,sp); z=mar; py=(y+i*m*1.14+m*.35+dy)*K; ov=np.maximum(ov,cv2.warpAffine(g,np.float32([[z/2,0,W/2-z/2*(g.shape[1]/2)],[0,z/2,py-z/2*m*K*2.6]]),(W,H),flags=cv2.INTER_AREA))
    if fum>.15: ov=cv2.GaussianBlur(ov,(0,0),fum*K)
    ov*=a; um=np.clip(mic(ov,11)*1.7,0,1)[...,None]
    im=im*(1-.55*um) if min(cul)>150 else im+(np.array([1,.95,.86],np.float32)-im)*.40*um*np.clip(1-im,0,1)
    return im*(1-ov[...,None])+ov[...,None]*np.array(cul,np.float32)/255
LOV4=[(4,.020),(8,.034),(12,.034),(16,.034),(20,.034),(32,.045),(36,.012),(40,.012),(52,.020)]+[(b,.022) for b in range(44,52)]
I0=lambda b:int(np.ceil(B(b)-.01))   # primul cadru al scenei: clipirea și împinsătura încep pe tăietură, nu înaintea ei
def cadru4(n,S,text=True):
    k=scena4(n); x=S.lin(k,n)*EX[k]
    if k=="de": x=x*(.35+.65*Sm(n,-3,16))
    if k=="pi": x=x*Sm(n,B(24)-1,B(24.9))*(1-Sm(n,B(31.45),B(31.85)))
    im=ascute(cul4(x,CO.get(k,1.10),au=k in('cu','ca','tr','va','am','ce'))); del x
    p=sum(v*(np.exp(-(n-I0(b))/4.2) if b not in(36,40) else Sm(n-I0(b),-5,1)*np.exp(-max(n-I0(b)-1,0)/8.)) for b,v in LOV4 if (-5 if b in(36,40) else 0)<=n-I0(b)<(40 if b in(36,40) else 22)); im=marit(im,1+p+(.075*Sm(n,B(52)-20,T+26) if k=="fi" else 0),W/2,(1330 if k=="fi" else 960)*K)
    for b,c,v in((32,(1,.90,.74),.55),(8,(1,.86,.66),.30),(12,(1,.55,.50),.26),(16,(1,.92,.78),.28),(20,(1,.78,.45),.28)):   # clipirea de pe bătaie
        d=n-I0(b)
        if 0<=d<12: im=im+(1-im)*np.exp(-d/2.2)*v*np.array(c,np.float32)
    im=im*(1-.36*((XX/1080-.5)**2*1.1+(YY/1920-.5)**2*1.5)[...,None])
    if text:
        if B(4)<=n<B(24): j=Sm(YY,1290,1580)[...,None]*.50*(Sm(n,B(4.3),B(4.9)) if n<B(8) else 1)*(1-Sm(n,B(22.7),B(23.1))); im=im*(1-j)
        if k[0]=="r": j=Sm(YY,1060,1330)[...,None]; jj=Sm(YY,1080,1720)[...,None]; im=(im*(1-j)+mic(im.astype(np.float32),7)*j)*(1-.66*jj)
        for a,b,L,m,y,c,d in TX:
            n0,n1=round(B(a)),B(b)
            if n0-.5<=n<n1: u=1. if d==1 else np.clip((n-n0+1)/d,0,1); u=u*u*(3-2*u); e=np.clip((n-(n1-6))/6,0,1); im=scrie4(im,L,m,y,c or CREM,u*(1-e)**1.3,9*(1-u)*(1 if d<20 else 1.5)+8*e,0,1+.00025*(n-n0),(1-u)*10)
        for a,L,m,y,t in FIN:
            n0=round(B(a))
            if n>=n0-.5: u=np.clip((n-n0+1)/16,0,1); u=u*u*(3-2*u); im=scrie4(im,L,m,y,CAFE,u,8*(1-u),.055 if t else .01)
    r=np.random.default_rng(n); l=im.mean(2); g=cv2.resize(cv2.GaussianBlur(r.normal(0,1,(1920,1080)).astype(np.float32),(0,0),.7),(W,H),interpolation=cv2.INTER_CUBIC); im=im+(g*(.004+.011*np.sqrt(np.clip(l,0,1))*(1-l*.6)))[...,None]; return (np.clip(im,0,1)*255+r.random((H,W,1),np.float32)).clip(0,255).astype(np.uint8)
_S=None
def u4(a):
    global _S; D,P,L,k=a; _S=_S or Surse(D); E=os.environ.get("EXT","jpg")
    for n in L: _S.c.clear(); cv2.imwrite(f"{P}/{n:04d}.{E}",cadru4(n,_S,k)[...,::-1],[16,3] if E=="png" else [1,95])
    return len(L)
if __name__=="__main__":
    D,P=sys.argv[1:3]; L=[int(v) for v in sys.argv[3].split(",")] if len(sys.argv)>3 and sys.argv[3]!="tot" else list(range(T)); os.makedirs(P,exist_ok=True); k=not os.environ.get("CURAT")
    with PE(4) as ex: print(sum(ex.map(u4,[(D,P,L[i:i+6],k) for i in range(0,len(L),6)])),"cadre")
