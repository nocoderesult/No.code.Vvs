"""monta.py SURSE OUT [cadre]: montajul. Fiecare picătură e o lentilă: în ea se vede lumea următoare, crește și ne înghite. La bătaia 32 drumul se întoarce, cu viteză"""
import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from culoare import *; from PIL import Image,ImageDraw,ImageFont; from concurrent.futures import ProcessPoolExecutor as PE
cv2.setNumThreads(1); A=os.path.dirname(os.path.abspath(__file__))+"/"; W,H=1080,1920; T=823; B=lambda b:b*90/7.
Sm=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); ies=lambda x,a,b,p=4:1-(1-np.clip((x-a)/(b-a),0,1))**p
EX=dict(st=1.12,st2=1.12,li=1.0,ca=1.75,tr=1.35,va=1.15,pi=1.15,fi=1.15,m1=1.25,m2=1.15,m3=1.0,pr=1.12)
class Surse:
    def __init__(o,D):
        o.F={}; o.c={}
        for f in glob.glob(f"{D}/**/*.exr",recursive=True): k=os.path.basename(os.path.dirname(f)); o.F.setdefault(k,{})[int(os.path.basename(f)[:4])]=f
        o.N={k:np.array(sorted(v)) for k,v in o.F.items()}
    def __call__(o,k,n):
        n=int(o.N[k][np.argmin(np.abs(o.N[k]-n))])
        if (k,n) not in o.c:
            if len(o.c)>14: o.c.pop(next(iter(o.c)))
            x=np.nan_to_num(np.maximum(exr(o.F[k][n]),0)).astype(np.float32); x=x if x.shape[1]==W else cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC); x=np.maximum(x,0)*EX[k]; b=np.minimum(np.maximum(x-1.0,0),5); s=cv2.resize(b,(270,480),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(s,(0,0),4)*.10+cv2.GaussianBlur(s,(0,0),20)*.07; x=x+cv2.resize(g,(W,H)); y=grad(x,1.2,1.10,1.12).astype(np.float32)
            if k in("st","st2","fi","m1","m2","m3","pr"): y=chihlimbar(y)
            o.c[k,n]=y
        return o.c[k,n]
def marit(im,z,cx=540.,cy=960.,rot=0.):
    if abs(z-1)<1e-4 and abs(rot)<1e-3: return im
    M=cv2.getRotationMatrix2D((cx,cy),rot,z); return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if z<.6 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def fuga(im,k,cx=540.,cy=960.,n=9):
    """urme de zoom, din centru"""
    if k<.004: return im
    s=cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA) if k>.05 else im; q=s.shape[1]/W; o=np.zeros_like(s)
    for i in range(n): M=cv2.getRotationMatrix2D((cx*q,cy*q),0,1+k*(i/(n-1)-.35)); o+=cv2.warpAffine(s,M,(s.shape[1],s.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    o/=n; return o if q==1 else cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def lentila(a,b,cx,cy,r):
    """b (lumea următoare) văzută prin picătura de rază r, peste a: strâmbată la margine, cu inel de lumină și umbră dedesubt"""
    if r<2: return a
    dx,dy=XX-cx,YY-cy; d=np.sqrt(dx*dx+dy*dy)+1e-3; u=d/r; mic=1-Sm(r,250,1150); f=1+mic*(.55*np.clip(u,0,1)**4); sc=float(np.clip(r*(1+.55*mic)/535.,.02,1))
    mx=540+dx*f/sc; my=960+dy*f/sc; m=np.abs(mx); mx=np.where(mx<0,-mx,mx); mx=np.where(mx>W-1,2*(W-1)-mx,mx); my=np.where(my<0,-my,my); my=np.where(my>H-1,2*(H-1)-my,my); s=b; pr=max(int(round(np.log2(1/max(sc,.12)))),0)
    for _ in range(pr): s=cv2.pyrDown(s)
    q=s.shape[1]/W; w=cv2.remap(s,(np.clip(mx,0,W-1)*q).astype(np.float32),(np.clip(my,0,H-1)*q).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    al=np.clip((r-d)/max(1.6,r*.006)+.5,0,1)[...,None]; um=np.exp(-(np.clip(np.sqrt(dx**2+(dy-r*.10)**2)-r,0,None)/(r*.16+4))**2)*mic*.55; o=a*(1-um[...,None]); inel=np.exp(-((u-.955)/.030)**2)*mic; hl=np.exp(-((dx+r*.42)**2/(r*.20)**2+(dy+r*.50)**2/(r*.11)**2))*mic; ed=1-.62*mic*np.clip((u-.72)/.28,0,1)**2.2; w=w*ed[...,None]+(inel*(.35+.65*np.clip(-(dx+dy)/(1.4*r)+.25,0,1))*.85+hl*.9)[...,None]*np.array([1,.96,.88],np.float32); return o*(1-al)+w*al
# lumile, în ordinea în care intrăm: (scenă, de la, până la) și picăturile dintre ele: (început, sfârșit, x, y, raza de pornire)
LUMI=[("st",0,B(4)),("li",B(4),B(8)),("ca",B(8),B(13)),("tr",B(13),B(19)),("va",B(19),B(24)),("pi",B(24),B(32))]
PIC=[(B(3.62),540,960,40),(B(7.60),540,960,150),(B(12.58),540,960,60),(B(18.58),540,960,60),(B(23.58),540,960,60)]
def drum(v,S):
    """drumul spre înăuntru, la cadrul v (poate avea zecimale)"""
    i=max([j for j,l in enumerate(LUMI) if v>=l[1]-1e-6] or [0]); k,a,b=LUMI[i]; im=S(k,v)
    if i<len(PIC) and v>=PIC[i][0]: t0,cx,cy,r0=PIC[i]; u=(v-t0)/(b-t0); r=r0*(1230/r0)**(u**1.25); im=lentila(marit(im,1+.9*u*u,cx,cy),S(LUMI[i+1][0],v),cx,cy,r)
    return im
INAPOI=([B(32),B(32.9),B(33.8),B(34.7),B(35.5),B(36)],[B(23.99),B(19),B(13),B(8),B(4),B(2.3)])
ORD=("m1","m2","m3","m2","m1","m3","m2","m3")
# loviturile: (bătaie, cât sare imaginea, culori despărțite)
LOV=[(0,.05,1),(2,.05,1),(4,.05,1),(5,.018,0),(6,.03,0),(8,.06,1),(9,.02,0),(10,.035,0),(11,.02,0),(13,.06,1),(14,.02,0),(15,.03,0),(16,.02,0),(17,.03,0),(19,.06,1),(20,.02,0),(21,.03,0),(22,.02,0),(24,.05,1),(26,.012,0),(28,.012,0),(30,.012,0),(32,.09,1),(36,.09,1),(38,.05,1),(40,.05,1),(42,.05,1)]+[(b,.045,b%2==0) for b in range(44,52)]+[(52,.06,1),(54,.03,0),(56,.03,0),(58,.06,1),(60,.03,0),(62,.03,0)]
def sursa(n,S):
    if n<B(32)-.01: return drum(n,S),0.
    if n<B(36)-.01:   # înapoi, cu viteză, cu mai multe poziții amestecate într-un cadru
        g=lambda x:float(np.interp(x,*INAPOI)); K=6; o=sum(drum(g(min(n+.62*j/K,B(36)-.02)),S) for j in range(K))/K; return o,.10
    if n<B(44)-.01: return S("fi",n),0.
    if n<B(52)-.01: return S(ORD[int((n+.02)/B(1))-44],n),0.
    if n<B(58)-.01: return S("pr",n),0.
    return S("st2",n),0.
CREM,CAFE=(255,241,220),(44,18,9)
TX=[(0,3.2,"Ce e în\nsticla asta?",168,300,CAFE),(4.15,7.5,"Esențe din Franța.",122,300,(66,22,2)),(8.15,12.45,"Cafea proaspătă.",136,300,CREM),(13.15,18.45,"Trandafir.",196,300,CREM),(19.15,23.45,"Vanilie.",216,300,CAFE),(25,31.2,"Concentrație 20%.",124,300,CREM),(36.25,39.9,"O combinație\nneașteptată.",152,292,CREM),(40.0,43.9,"Blend No. 191.",150,320,CREM),(44,47.95,"Maturat 14–21 de zile.",100,320,None),(48,51.95,"Îmbuteliat manual.",118,320,None),(58.15,65,"Îl găsești pe\nlabnoir.ro.",150,292,CAFE)]
PRET=[(52.2,57.85,"50 ml",285,84),(52.2,57.85,"59 lei",285,150),(53.2,57.85,"100 ml",795,84),(53.2,57.85,"99 lei",795,150)]
from functools import lru_cache
@lru_cache(64)
def cuv(t,m):
    F=ImageFont.truetype(A+"gloock.ttf",m*2); w=F.getlength(t); im=Image.new("L",(int(w+m*1.2),int(m*3.2)),0); ImageDraw.Draw(im).text((m*.6,m*2.1),t,font=F,fill=255,anchor="ls"); return np.asarray(im,np.float32)/255,w/2
def scrie(im,t,m,y,cul,n,n0,n1,cx=540,puls=0.):
    """cuvintele vin prin zoom, pe rând; la lovituri tresar; ies prin mărire, ca și cum trecem prin ele"""
    if n<n0-.5 or n>=n1: return im
    F=ImageFont.truetype(A+"gloock.ttf",m); lm=max(F.getlength(l) for l in t.split("\n"))
    if lm>940: m=int(m*940/lm); F=ImageFont.truetype(A+"gloock.ttf",m)
    sp=F.getlength(" ")*.92; ov=np.zeros((H,W),np.float32); i=0; q=np.clip((n-(n1-5))/5,0,1); ze=1+q**2*.9+puls*.8; L=t.split("\n"); cy=y+m*1.06*(len(L)-1)/2+m*.36
    for l,ln in enumerate(L):
        C=[(c,F.getlength(c)) for c in ln.split(" ")]; x=cx-(sum(w for _,w in C)+sp*(len(C)-1))/2; by=y+m*.72+l*m*1.06
        for c,w in C:
            u=np.clip((n-n0-i*2.2+1.6)/9,0,1); i+=1
            if n<2 and n0==0: u=1.
            if u>0:
                e=1-(1-u)**4; z=(1+.28*(1-e))*ze; a,_=cuv(c,m); px=cx+(x+w/2-cx)*ze; py=cy+(by-cy)*ze+m*.22*(1-e); M=np.float32([[z/2,0,px-z/2*(w+m*.6)],[0,z/2,py-z/2*m*2.1]]); ov=np.maximum(ov,cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA)*min(u*2.6,1))
            x+=w+sp
    if ov.max()==0: return im
    ov*=1-q**1.5
    if q>0: ov=cv2.GaussianBlur(ov,(0,0),.1+10*q)
    um=cv2.resize(cv2.GaussianBlur(cv2.resize(ov,(270,480),interpolation=cv2.INTER_AREA),(0,0),9),(W,H)); um=np.clip(um*1.5,0,1)[...,None]
    im=im*(1-.50*um) if min(cul)>150 else im+(np.array([1,.93,.80],np.float32)-im)*.42*um*np.clip(1-im,0,1)
    return im*(1-ov[...,None])+ov[...,None]*np.array(cul,np.float32)/255
def cadru(n,S,text=True):
    im,fu=sursa(n,S); p=0.; ca=0.
    for b,k,c in LOV:
        t=n-round(B(b))
        if 0<=t<16: p+=k*np.exp(-t/3.4); ca+=c*k*np.exp(-t/2.2)
    im=fuga(marit(im,1+p),fu+min(ca*1.3,.09)); 
    if ca>.012: d=1+ca*.10; im=np.dstack([marit(im[...,0],d),im[...,1],marit(im[...,2],1/d) if 0 else im[...,2]])
    f=np.exp(-max(n-round(B(32)),0)/1.6)*(n>=round(B(32)))*.85+np.exp(-max(n-round(B(36)),0)/2.2)*(n>=round(B(36)))*.45; im=im+(1-im)*f*np.array([1,.93,.80],np.float32)
    im=im*(1-.16*((XX/W-.5)**2*1.1+(YY/H-.5)**2*1.5)[...,None]*2)
    if text:
        for a,b,t,m,y,c in TX:
            if c is None: c=CAFE if n>=B(44) and n<B(52) and ORD[int((n+.02)/B(1))-44]=="m3" else CREM
            im=scrie(im,t,m,y,c,n,round(B(a)),B(b),puls=p)
        for a,b,t,x,m in PRET: im=scrie(im,t,m,312 if m<100 else 405,CAFE,n,round(B(a)),B(b),cx=x,puls=p)
    r=np.random.default_rng(n); l=im.mean(2); g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),.7); im=im+(g*(.005+.014*np.sqrt(np.clip(l,0,1))*(1-l*.6)))[...,None]; return (np.clip(im,0,1)*255+r.random((H,W,1),np.float32)).clip(0,255).astype(np.uint8)
_S=None
def u(a):
    global _S; D,P,L,k=a; _S=_S or Surse(D)
    for n in L: z=cadru(n,_S,k); E=os.environ.get("EXT","png"); cv2.imwrite(f"{P}/{n:04d}.{E}",z[...,::-1],[16,3] if E=="png" else [1,94])
    return len(L)
if __name__=="__main__":
    D,P=sys.argv[1:3]; L=[int(v) for v in sys.argv[3].split(",")] if len(sys.argv)>3 and sys.argv[3]!="tot" else list(range(T)); os.makedirs(P,exist_ok=True); L=[n for n in L if not os.path.exists(f"{P}/{n:04d}."+os.environ.get("EXT","png")) or len(sys.argv)<=3]; k=not os.environ.get("CURAT")
    with PE(4) as ex: print(sum(ex.map(u,[(D,P,L[i:i+12],k) for i in range(0,len(L),12)])),"cadre")
