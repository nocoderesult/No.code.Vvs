"""monta.py SURSE OUT [cadre|tot]: montajul filmului „Unele seri rămân cu tine”. Ingredientul se vede chiar prin sticlă (harta UV randată cu refracția adevărată), sticla se rotește, intrăm în următorul. Textul e cel aprobat, cuvânt cu cuvânt.
EXT=jpg scrie JPG, CURAT=1 fără text"""
import sys,os,glob; AC=os.path.dirname(os.path.abspath(__file__))+"/"; sys.path.insert(0,AC+"../../017-in-sticla/film")
from culoare import *; from PIL import Image,ImageDraw,ImageFont; from concurrent.futures import ProcessPoolExecutor as PE; from functools import lru_cache
cv2.setNumThreads(1); W,H=1080,1920; T=823; B=lambda b:b*90/7.
Sm=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); ies=lambda x,a,b,p=4:1-(1-np.clip((x-a)/(b-a),0,1))**p
EX=dict(de=1.35,cu=1.25,ca=1.35,tr=1.25,va=1.12,am=1.2,pi=1.25,ce=1.22,fi=1.12,r0=1.15,r1=1.15,r2=1.1,r3=1.15,r4=1.2,r5=1.1,r6=1.08,r7=1.08); CO=dict(fi=1.20,r5=1.16,r6=1.18,r7=1.18)
class Surse:
    def __init__(o,D):
        o.F={}; o.c={}
        for f in glob.glob(f"{D}/**/*.exr",recursive=True): k=os.path.basename(os.path.dirname(f)); o.F.setdefault(k,{})[int(os.path.basename(f)[:4])]=f
        o.N={k:np.array(sorted(v)) for k,v in o.F.items()}
    def lin(o,k,n):
        """lumina randată, neatinsă"""
        n=int(o.N[k][np.argmin(np.abs(o.N[k]-n))])
        if (k,n) not in o.c:
            if len(o.c)>10: o.c.pop(next(iter(o.c)))
            x=np.maximum(np.nan_to_num(exr(o.F[k][n])),0).astype(np.float32); o.c[k,n]=x if x.shape[1]==W else np.maximum(cv2.resize(x,(W,H),interpolation=cv2.INTER_LINEAR if "_uv" in k else cv2.INTER_AREA if x.shape[1]>W else cv2.INTER_CUBIC),0)
        return o.c[k,n]
def culoare(x,co=1.10,sa=1.08):
    """strălucire fină, apoi curba de film"""
    b=np.minimum(np.maximum(x-1.0,0),5); s=cv2.resize(b,(270,480),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(s,(0,0),4)*.10+cv2.GaussianBlur(s,(0,0),20)*.08; return grad(x+cv2.resize(g,(W,H)),1.2,sa,co).astype(np.float32)
def marit(im,z,cx=540.,cy=960.,rot=0.):
    if abs(z-1)<1e-4 and abs(rot)<1e-3: return im
    return cv2.warpAffine(im,cv2.getRotationMatrix2D((cx,cy),rot,z),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
# trecerile: din ce, în ce, de la ce bătaie, până la ce bătaie
TR=[("t0",None,"ca",6.95,8.),("t1","ca","tr",10.4,12.),("t2","tr","va",14.4,16.),("t3","va","am",18.4,20.),("t4","am",None,22.4,24.)]
def prin_sticla(S,k,ing,n,s):
    """s: 0 = sticla întreagă, cu lumea mică în ea; 1 = lumea ingredientului pe tot ecranul"""
    f=S.lin(k,n); u=cv2.GaussianBlur(np.minimum(S.lin(k+"_uv",n),1.2),(0,0),1.3); a=np.clip(u[...,2],0,1); gu=cv2.GaussianBlur(u,(0,0),7); w0=np.clip((u[...,2:]-.03)/.25,0,1); u=u*w0+gu*(1-w0); q=np.maximum(u[...,2],1e-3); uu,vv=u[...,0]/q,u[...,1]/q; a=a*Sm(a,.0,.10); mx=(uu-.5)*W*1.02+W/2; my=(.5-(vv-.02))*W*1.02*(2.13/1.86)+H/2+30; mx=mx*(1-s)+XX*s; my=my*(1-s)+YY*s
    g=S.lin(ing,n)*EX[ing]; pr=1.9*(1-s)   # imaginea mică se citește dintr-o copie mai mică, ca să nu sclipească
    if pr>.6: m=cv2.resize(g,(W//2,H//2),interpolation=cv2.INTER_AREA); w=cv2.remap(m,(mx/2).astype(np.float32),(my/2).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    else: w=cv2.remap(g,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    sf=Sm(s,.80,1.)   # la capăt rămâne doar lumea ingredientului
    return (f*1.15*(1-sf)+w*(a[...,None]*(1-sf)+sf)*(1.12-.12*s))
def sursa(n,S):
    if n<B(4)-.01: return S.lin("de",n)*EX["de"]*(.35+.65*Sm(n,-3,16))
    for k,a,b,b0,b1 in TR:
        if B(b0)-.01<=n<B(b1)-.01:
            u=(n-B(b0))/(B(b1)-B(b0))
            if k=="t0": return prin_sticla(S,k,b,n,Sm(u,.45,1.))
            if k=="t4": x=prin_sticla(S,k,a,n,1-Sm(u,0,.40)); return x*(1-Sm(u,.66,1.)*.97)
            return prin_sticla(S,k,a if u<.5 else b,n,1-Sm(u,0,.30) if u<.5 else Sm(u,.66,1.))
    if n<B(6.95)-.01: return S.lin("cu",n)*EX["cu"]
    for k,a,b in(("ca",8,12),("tr",12,16),("va",16,20),("am",20,24)):
        if n<B(b)-.01: return S.lin(k,n)*EX[k]
    if n<round(B(32)): return S.lin("pi",n)*EX["pi"]*Sm(n,B(24)-2,B(25.4))*(1-Sm(n,B(31.45),B(31.85)))
    if n<B(44)-.01: return S.lin("ce",n)*EX["ce"]
    if n<B(52)-.01: k=f"r{int((n+.02)/B(1))-44}"; return S.lin(k,n)*EX[k]
    return S.lin("fi",n)*EX["fi"]
def scena(n):
    if n>=B(52)-.01: return "fi"
    if n>=B(44)-.01: return f"r{int((n+.02)/B(1))-44}"
    return ""
CREM,CAFE=(250,238,220),(42,24,14)
# (de la bătaia, până la bătaia, rândurile, mărimea, y-ul primului rând, culoarea, pâlpâit de intrare în cadre)
TX=[(0,3.86,["Ce rămâne","dintr-o seară?"],160,520,CREM,1),
    (4.5,6.97,["Uneori, e un miros."],112,1530,CREM,9),
    (8.1,10.7,["Cafea proaspătă."],108,1480,CREM,7),(12.1,14.7,["Trandafir."],108,1480,CREM,7),(16.1,18.7,["Vanilie."],108,1480,CREM,7),(20.1,22.65,["Ambră."],108,1480,CREM,7),
    (33.2,43.6,["Dulce. Cald. De seară."],100,400,CREM,30),
    (44.15,51.8,["Persistă discret","până dimineața."],116,1420,None,12)]
FIN=[(52.6,["BLEND NO. 191"],100,330,1),(53.4,["Lab Noir · Unisex"],54,462,0),(54.4,["50 ml — 59 lei"],72,560,0),(55.2,["labnoir.ro"],54,664,0)]
def font(m,g=400):
    F=ImageFont.truetype(AC+"newsreader.ttf",int(m)); F.set_variation_by_axes([g,72 if m>280 else 48]); return F
@lru_cache(64)
def rand(t,m,sp=0.):
    """un rând de text, desenat dublu de mare; sp = spațiu între litere"""
    F=font(m*2,400 if m>140 else 450); w=sum(F.getlength(c)+sp*m*2 for c in t)-sp*m*2 if sp else F.getlength(t); im=Image.new("L",(int(w+m*2),int(m*4)),0); d=ImageDraw.Draw(im)
    if sp:
        x=m
        for c in t: d.text((x,m*2.6),c,font=F,fill=255,anchor="ls"); x+=F.getlength(c)+sp*m*2
    else: d.text((m,m*2.6),t,font=F,fill=255,anchor="ls")
    return np.asarray(im,np.float32)/255,w/2
def scrie(im,L,m,y,cul,a,fum=0.,sp=0.,mar=1.,dy=0.):
    """textul se limpezește încet, ca un miros care vine: din ceață în clar, fără sărituri"""
    if a<=0: return im
    ov=np.zeros((H,W),np.float32)
    for i,t in enumerate(L):
        g,w=rand(t,m,sp); z=mar; px=540; py=y+i*m*1.14+m*.35+dy; ov=np.maximum(ov,cv2.warpAffine(g,np.float32([[z/2,0,px-z/2*(g.shape[1]/2)],[0,z/2,py-z/2*m*2.6]]),(W,H),flags=cv2.INTER_AREA))
    if fum>.15: ov=cv2.GaussianBlur(ov,(0,0),fum)
    ov*=a; um=cv2.resize(cv2.GaussianBlur(cv2.resize(ov,(270,480),interpolation=cv2.INTER_AREA),(0,0),11),(W,H)); um=np.clip(um*1.7,0,1)[...,None]
    im=im*(1-.55*um) if min(cul)>150 else im+(np.array([1,.95,.86],np.float32)-im)*.40*um*np.clip(1-im,0,1)
    return im*(1-ov[...,None])+ov[...,None]*np.array(cul,np.float32)/255
# loviturile muzicii: o împingere mică a camerei, nimic mai mult
LOV=[(4,.022),(8,.020),(12,.020),(16,.020),(20,.020),(32,.040),(36,.012),(40,.012),(52,.020)]+[(b,.022) for b in range(44,52)]
def cadru(n,S,text=True):
    k=scena(n); im=culoare(sursa(n,S),CO.get(k,1.10)); p=sum(v*(np.exp(-(n-round(B(b)))/4.2) if b not in(36,40) else Sm(n-round(B(b)),-5,1)*np.exp(-max(n-round(B(b))-1,0)/8.)) for b,v in LOV if (-5 if b in(36,40) else 0)<=n-round(B(b))<(40 if b in(36,40) else 22)); im=marit(im,1+p+(.075*Sm(n,B(52)-20,T+26)-.0 if k=="fi" else 0),540,1330 if k=="fi" else 960)
    f=np.exp(-max(n-round(B(32)),0)/2.6)*(n>=round(B(32)))*.55; im=im+(1-im)*f*np.array([1,.90,.74],np.float32)
    im=im*(1-.18*((XX/W-.5)**2*1.1+(YY/H-.5)**2*1.5)[...,None]*2)
    if text:
        if n<B(12) or B(12)<=n<B(24): j=Sm(YY,1330,1560)[...,None]*(.56 if B(16)<=n<B(19) else .42)*Sm(n,B(8),B(8.4))*(1-Sm(n,B(22.7),B(23.1))); im=im*(1-j)   # umbră blândă jos, sub numele ingredientului
        if k and k[0]=="r": j=Sm(YY,1060,1330)[...,None]; jj=Sm(YY,1080,1720)[...,None]; q=cv2.resize(cv2.GaussianBlur(cv2.resize(im.astype(np.float32),(270,480),interpolation=cv2.INTER_AREA),(0,0),7),(W,H)); im=(im*(1-j)+q*j)*(1-.66*jj)   # sub text imaginea se topește: rândurile etichetei nu se bat cu el
        for a,b,L,m,y,c,d in TX:
            n0,n1=round(B(a)),B(b)
            if n0-.5<=n<n1: u=1. if d==1 else np.clip((n-n0+1)/d,0,1); u=u*u*(3-2*u); e=np.clip((n-(n1-6))/6,0,1); im=scrie(im,L,m,y,c or CREM,u*(1-e)**1.3,9*(1-u)*(1 if d<20 else 1.5)+8*e,0,1+.00025*(n-n0),(1-u)*10)
        for a,L,m,y,t in FIN:
            n0=round(B(a))
            if n>=n0-.5: u=np.clip((n-n0+1)/16,0,1); u=u*u*(3-2*u); im=scrie(im,L,m,y,CAFE,u,8*(1-u),.055 if t else .01)
    r=np.random.default_rng(n); l=im.mean(2); g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),.7); im=im+(g*(.005+.014*np.sqrt(np.clip(l,0,1))*(1-l*.6)))[...,None]; return (np.clip(im,0,1)*255+r.random((H,W,1),np.float32)).clip(0,255).astype(np.uint8)
_S=None
def u(a):
    global _S; D,P,L,k=a; _S=_S or Surse(D); E=os.environ.get("EXT","png")
    for n in L: cv2.imwrite(f"{P}/{n:04d}.{E}",cadru(n,_S,k)[...,::-1],[16,3] if E=="png" else [1,94])
    return len(L)
if __name__=="__main__":
    D,P=sys.argv[1:3]; L=[int(v) for v in sys.argv[3].split(",")] if len(sys.argv)>3 and sys.argv[3]!="tot" else list(range(T)); os.makedirs(P,exist_ok=True); k=not os.environ.get("CURAT")
    with PE(4) as ex: print(sum(ex.map(u,[(D,P,L[i:i+12],k) for i in range(0,len(L),12)])),"cadre")
