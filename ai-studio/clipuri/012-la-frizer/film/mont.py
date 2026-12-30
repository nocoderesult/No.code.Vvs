"""mont.py: uneltele montajului: timp pe bătăi, straturi 3D, filmări, fundaluri, litere cu mișcare, culoare"""
import sys,os,json,math,functools; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from comp import *
SP=os.environ.get("ATELIER",os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"); Q=float(os.environ.get("Q",".5")); W,H=int(round(1080*Q)),int(round(1920*Q)); FPS=30
D3=os.environ.get("D3",SP+"ciorna/")
cv2.setNumThreads(1)
# ---------- mișcare ----------
def bez(t,x1,y1,x2,y2):
    t=min(max(float(t),0.),1.); a,b=0.,1.
    for _ in range(22):
        m=(a+b)/2; x=3*m*(1-m)**2*x1+3*m*m*(1-m)*x2+m**3
        if x<t: a=m
        else: b=m
    m=(a+b)/2; return 3*m*(1-m)**2*y1+3*m*m*(1-m)*y2+m**3
def ss(t,a,b): u=min(max((t-a)/(b-a),0.),1.); return u*u*(3-2*u)
def lin01(t,a,b): return min(max((t-a)/(b-a),0.),1.)
def arc(t,A=1.,w=14.,d=7.):
    """arc amortizat: pornește de la A și se așază la 0"""
    return A if t<=0 else A*math.exp(-d*t)*(math.cos(w*t)+d/w*math.sin(w*t))
def lovit(t,d=9.):
    """1 la lovitură, apoi scade"""
    return math.exp(-d*t) if t>=0 else 0.
def sare(t,T=.34,o=.10):
    """0→1 cu depășire mică"""
    if t<=0: return 0.
    u=t/T; return 1-math.exp(-5.2*u)*(math.cos(5.6*u)+.55*math.sin(5.6*u))
# ---------- straturi 3D ----------
@functools.lru_cache(None)
def are(sc,d): return np.array(sorted(int(x[:4]) for x in os.listdir(d+sc) if x.endswith(".exr")))
FIR=os.environ.get("FIR",SP+"fir/"); FL=(1.16,1.10,1.02)  # părul: puțin mai luminos și mai blond
def pune_fir(sc,f,A,k=.55,lum=1.):
    """k: cât din imaginea brută (firele) intră peste cea curată"""
    o=FIR+f"fir_{sc}/{f:04d}.exr"
    if not os.path.exists(o): return A
    O={}
    for p in OpenEXR.File(o).parts:
        for n,c in p.channels.items(): O[n]=np.asarray(c.pixels,np.float32)
    x,y=int(O["PX"][0,0]),int(O["PY"][0,0]); C=O["RGBA"]; N_=np.minimum(O["N"],C[...,:3]*3+.25); m=O["M"]; h,w=m.shape; k=.45 if sc=="dp" else k; B=C.copy(); B[...,:3]=(C[...,:3]*(1-k)+N_*k)*(np.array(FL,np.float32) if sc in("og","dp") else 1.)
    m=cv2.GaussianBlur(cv2.dilate(np.clip(m*1.4,0,1),np.ones((3,3),np.uint8)),(0,0),1.1)[...,None]; A=A.copy(); z=A[y:y+h,x:x+w]; A[y:y+h,x:x+w]=z*(1-m)+B*m; return A
@functools.lru_cache(6)
def _strat(sc,f,d):
    A,E=exr(d+sc+f"/{f:04d}.exr"); A=pune_fir(sc,f,A)[...,[2,1,0,3]]; A[...,3]=A[...,3].clip(0,1); g=lambda x: x if x.shape[1]==W else cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA if x.shape[1]>W else cv2.INTER_CUBIC)
    return g(A),(g(E[...,:3]) if E is not None else None)
def strat(sc,f,d=None):
    d=d or (D3 if os.path.isdir(D3+sc) else SP+"ciorna/"); a=are(sc,d); f=int(round(f)); i=max(np.searchsorted(a,f,side="right")-1,0); return _strat(sc,int(a[i]),d)
def misca(x,z=1.,dx=0.,dy=0.,rot=0.,cx=.5,cy=.55):
    """zoom / deplasare (px la 1080) în jurul unui punct"""
    if abs(z-1)<1e-4 and abs(dx)+abs(dy)<.02 and abs(rot)<1e-3: return x
    h,w=x.shape[:2]; M=cv2.getRotationMatrix2D((cx*w,cy*h),rot,z); M[:,2]+=(dx*w/1080,dy*w/1080); return cv2.warpAffine(x,M,(w,h),flags=cv2.INTER_CUBIC if z>=1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if x.shape[2]==3 else cv2.BORDER_CONSTANT)
def over(sus,jos):
    a=sus[...,3:]
    if jos.shape[2]==4: return np.concatenate([sus[...,:3]+jos[...,:3]*(1-a),a+jos[...,3:]*(1-a)],2)
    return sus[...,:3]+jos*(1-a)
# ---------- filmări ----------
_cap={}
def seg(n,t,w=None,h=None):
    """cadrul de la secunda t (în timpul bucății), BGR uint8"""
    f=SP+f"seg/{n}.mp4"
    if n not in _cap: c=cv2.VideoCapture(f); _cap[n]=[c,c.get(5),int(c.get(7)),-9,None]
    q=_cap[n]; i=min(max(int(round(t*q[1])),0),q[2]-1)
    if q[3]!=i:
        if q[3]+1!=i: q[0].set(1,i)
        ok,x=q[0].read()
        if ok: q[3],q[4]=i,x
    x=q[4]; return x
def nton(y):
    """inversul curbei de film: ce trece prin ton() iese neschimbat"""
    y=np.clip(y,0,.985); a,b,c,d,e=2.51,.03,2.43,.59,.14; A=a-c*y; B=b-d*y; return (-B+np.sqrt(np.maximum(B*B+4*A*e*y,0)))/(2*A)
def film(n,t,cx=.5,cy=.5,z=1.,gr="cald",exp=1.,w=None,h=None):
    """filmare adevărată, decupată pe verticală, cu culoarea reclamei; întoarce liniar, gata de compus"""
    x=seg(n,t); x=incadreaza(x,w or W,h or H,cx,cy,z); return nton(culoare(x,gr,exp))
def culoare(x,gr="cald",exp=1.):
    if gr=="macro": v=x.astype(np.float32)/255.; g=(v@np.array([.114,.587,.299],np.float32))[...,None]; x=np.clip((g+(v-g)*np.where(v[...,:1]>v[...,2:],.52,.70)),0,1)*255.
    v=x.astype(np.float32)/255.
    if gr=="cruda": g=v.mean(2,keepdims=True); v=(g*.55+v*.45)*.80+.085; return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)*exp
    # negru adânc, contrast, alb cald, umbre spre albastru-verde
    v=np.clip((v*exp-.045)/.93,0,1); v=v+.30*(v*v*(3-2*v)-v)*1.0; g=(v@np.array([.114,.587,.299],np.float32))[...,None]; s=1.34; v=g+(v-g)*s
    l=np.clip(g,0,1); um=(1-l)**2.2; lu=l**1.3; v=v+um*np.array([.016,.006,-.012],np.float32)+lu*np.array([-.060,-.004,.030],np.float32); v=np.clip(v,0,1); v=v*.985
    return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4).astype(np.float32)
# ---------- fundaluri neclare (din aceeași frizerie) ----------
PL=dict(a=("vert",4.2,3.9,.80,.42,1.05,24,.42),b=("ogl",.9,2.4,.55,.36,1.15,26,.30),c=("por",.2,2.3,.62,.40,1.05,30,.26),d=("cap",.4,3.4,.45,.42,1.1,26,.34),e=("ogl",.4,2.6,.40,.34,1.25,28,.30),f=("lat",.2,3.0,.72,.45,1.2,24,.44))
def fa_plansa(k):
    n,t0,du,cx,cy,z,r,ex=PL[k]; w,h=270,480; O=[]; N=int(du*25)
    for i in range(N):
        f=lin(seg(n,t0+i/25)); f=incadreaza(f,540,960,cx,cy,z); g=f.max(2,keepdims=True); f=f*.45+g*.55; f=f*np.array([.34,.66,1.0],np.float32); f=np.where(g>.80,f*(1+13*(g-.80)/.2),f); f=disc(f,r/2); O.append(cv2.resize(f*ex,(w,h),interpolation=cv2.INTER_AREA).astype(np.float16))
    np.save(SP+f"plan/{k}.npy",np.stack(O))
@functools.lru_cache(None)
def _pl(k): return np.load(SP+f"plan/{k}.npy",mmap_mode="r")
_vg=None
def fundal(k,t,z=1.,dx=0.,dy=0.,vg=.55):
    """înainte și înapoi, ca să nu se termine niciodată"""
    global _vg
    P=_pl(k); n=len(P); q=(t*25)%(2*(n-1)); q=q if q<=n-1 else 2*(n-1)-q; i=int(q); r=q-i; x=np.asarray(P[i],np.float32)*(1-r)+np.asarray(P[min(i+1,n-1)],np.float32)*r
    x=misca(x,z*1.02,dx,dy); x=cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC); y_,x_=(np.mgrid[:H,:W].astype(np.float32)) if _vg is None else (None,None)
    if _vg is None: _vg=(np.clip(np.hypot((x_-W/2)/(W*.75),(y_-H*.52)/(H*.62)),0,1.3)**2.2)[...,None]
    return np.maximum(x,0)*(1-vg*_vg)
# ---------- litere ----------
class Cuv:
    def __init__(s,n):
        m=json.load(open(SP+f"lit/{n}.json")); import OpenEXR; c=OpenEXR.File(SP+f"lit/{n}.exr").channels(); a=np.asarray((c.get("RGBA") or list(c.values())[0]).pixels,np.float32)[...,[2,1,0,3]].copy(); a[...,3]=a[...,3].clip(0,1); s.m=m; s.q=m["q"]; s.w=m["w"]; s.h=m["h"]; s.x0=m["x0"]; s.y1=m["y1"]; L=m["lit"]; s.L=[]; k=len(L)
        # la mărimea de lucru, ca literele să rămână curate
        if Q<.75: a=cv2.resize(a,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA); s.q*=.6
        for i,b in enumerate(L):
            l=(L[i-1][2]+b[1])/2 if i else b[1]-60; r=(b[2]+L[i+1][1])/2 if i<k-1 else b[2]+60; c0,c1=int(round((l-s.x0)*s.q)),int(round((r-s.x0)*s.q)); s.L.append(dict(c=b[0],im=a[:,max(c0,0):c1],xs=max(c0,0)/s.q+s.x0,x=(b[1]+b[2])/2,a=b[1],b=b[2],jos=b[3],sus=b[4]))
        s.im=a
@functools.lru_cache(None)
def cuv(n): return Cuv(n)
def lipeste(C,im,M,al=1.):
    """im (premultiplicat) cu matricea M (px imagine → px ecran) peste C, doar în dreptunghiul atins"""
    h,w=im.shape[:2]; P=(M@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1]],float)); x0,y0=np.floor(P.min(1)).astype(int)-1; x1,y1=np.ceil(P.max(1)).astype(int)+2; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,W),min(y1,H)
    if x1<=x0 or y1<=y0: return
    N=M.copy(); N[:,2]-=(x0,y0); sc=math.hypot(M[0,0],M[1,0]); r=cv2.warpAffine(im,N.astype(np.float32),(x1-x0,y1-y0),flags=cv2.INTER_AREA if sc<.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); r=np.maximum(r,0)*al; r[...,3]=r[...,3].clip(0,1); d=C[y0:y1,x0:x1]; d*=(1-r[...,3:]); d+=r
def scrie(C,n,cx,yb,sc=1.,f=None,al=1.,anc="jos",rot=0.):
    """cuvântul n, centrat la cx, cu linia de bază la yb (px la 1080). f(i,n,litera) → dx,dy,rot,sx,sy,al"""
    c=cuv(n) if isinstance(n,str) else n; k=len(c.L)
    for i,l in enumerate(c.L):
        dx=dy=r=0.; sx=sy=1.; a=al
        if f:
            v=f(i,k,l)
            if v is None: continue
            dx,dy,r,sx,sy,a_=(*v,*(0.,0.,0.,1.,1.,1.)[len(v):]); a*=a_
        if a<=.003 or abs(sx)<.004 or abs(sy)<.004: continue
        ax=l["x"]; ay=0. if anc=="jos" else (l["jos"]+l["sus"])/2; X=cx+(ax-c.w/2)*sc+dx; Y=yb-ay*sc+dy; t=math.radians(r+rot); co,si=math.cos(t),math.sin(t); s=sc/c.q*Q
        # px imagine: (u,v) → față de ancoră
        u0=(ax-l["xs"])*c.q; v0=(c.y1-ay)*c.q; A=np.array([[co*sx*s,-si*sy*s],[si*sx*s,co*sy*s]]); T=np.array([X*Q,Y*Q])-A@np.array([u0,v0]); lipeste(C,l["im"],np.c_[A,T],a)
def pinza(): return np.zeros((H,W,4),np.float32)
def neclar(fn,t,n=6,ob=.5):
    """neclaritate de mișcare: media pozițiilor cât stă obturatorul deschis"""
    if n<=1: return fn(t)
    S=None
    for i in range(n): x=fn(t+(i/(n-1)-.5)*ob/FPS); S=x if S is None else S+x
    return S/n
def umbra(F,C,s=26,k=.75,dy=8):
    a=C[...,3]; q=max(int(4*Q*2)//2,1); b=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA); b=bl(b,s*Q/4); b=misca(b[...,None].repeat(3,2),1,0,dy)[...,0]; b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR); return F*(1-np.minimum(b*1.2,1)*k)[...,None]
def raza_x(F,s):
    """neclaritate pe orizontală (panoramare rapidă)"""
    k=max(int(s*Q)|1,1); return cv2.blur(cv2.blur(F,(k,1)),(max(k//2|1,1),1)) if k>1 else F
# ---------- finisaj ----------
_gr=None
def gata(F,n,exp=1.,halo_=.07,gran=.013):
    global _gr
    F=np.maximum(F,0); q=np.minimum(np.maximum(F-1.0,0),12.); q=.30*np.minimum(q,np.median(q,axis=2,keepdims=True)*2.4)+.70*np.median(q,axis=2,keepdims=True)*np.array([.60,.88,1.16],np.float32); S=cv2.resize(q,(W//4,H//4),interpolation=cv2.INTER_AREA); G=sum(bl(S,k*Q/4) for k in(7,24,70)); F=F+cv2.resize(G,(W,H),interpolation=cv2.INTER_LINEAR)*halo_
    o=srgb(ton(F,exp))
    if _gr is None: r=np.random.default_rng(1); _gr=[cv2.GaussianBlur(r.normal(0,1,(H+64,W+64)).astype(np.float32),(0,0),max(.55*Q*1.2,.35)) for _ in range(5)]; _gr=[g/g.std() for g in _gr]
    g=_gr[n%5]; a,b=(n*37)%64,(n*53)%64; g=g[a:a+H,b:b+W]; l=o.mean(2); o=o+(g*gran*(.35+.65*np.clip(1-abs(l-.4)*1.5,0,1)))[...,None]; return (o*255+.5).clip(0,255).astype(np.uint8)
if __name__=="__main__":
    for k in (sys.argv[1:] or PL): fa_plansa(k); print(k,flush=True)
