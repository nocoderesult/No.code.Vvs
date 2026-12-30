"""scene.py: scenele clipului „La frizer”, legate de bătăi (120 pe minut, pornit direct de pe drop). cadru(n) → BGR uint8"""
from mont import *
import bisect
B=.5; FB=FPS*B; NB=56; N=840
SW,SH=820,1720
# unde lovește basul în melodie, în bătăi de la drop
HIT=[0,1.5,3,4.5,6,6.5,8,9.5,11,11.5,12.5,14,15,16,17.5,19,20.5,22,23,24,25.5,27,28.5,30,30.5,32,33.5,35,35.5,36.5,38,40,41.5,43,44.5,46,46.5,48,49.5,51,51.5,52.5,54]
def puls(b,d=10.):
    if 31<=b<32: return 0.
    return math.exp(-d*(b-HIT[max(bisect.bisect_right(HIT,b+1e-6)-1,0)])*B)
def intr(x,P): return float(np.interp(x,[a for a,_ in P],[f for _,f in P]))
# ---------- filmări, pe cadre întregi (niciun cadru dublat) ----------
CADR=SP+"cadr/"
@functools.lru_cache(None)
def _ic(n): return sorted(int(x[:4]) for x in os.listdir(CADR+n))
@functools.lru_cache(6)
def cad(n,i): L=_ic(n); return cv2.imread(CADR+f"{n}/{min(max(int(i),L[0]),L[-1]):04d}.jpg")
@functools.lru_cache(6)
def masca(n,i):
    f=SP+f"masti/{n}/{int(i):04d}.png"; m=cv2.imread(f,0) if os.path.exists(f) else None; return None if m is None else m.astype(np.float32)/255.
def filma(n,i,cx=.5,cy=.5,z=1.,exp=1.,gr="cald"): return nton(culoare(incadreaza(cad(n,i),W,H,cx,cy,z),gr,exp))
def afis(n,i,x0,s,jos=0.,exp=1.,dim=1.,sus=.30,cap=None,ox=0.):
    """filmarea așezată jos, cu peretele întunecat continuat în sus, ca un afiș. x0: marginea din stânga (px în filmare), s: mărirea la 1080.
    întoarce (imaginea întreagă, doar oamenii: rgb+alfa)"""
    im=cad(n,i); h,w=im.shape[:2]; k=s*Q; y0=(1920+jos)*Q-h*k; M=np.array([[k,0,-x0*k+ox*Q],[0,k,y0]],np.float32); src=cv2.GaussianBlur(im,(0,0),.40*(1/k**2-1)**.5) if k<.85 else im
    R=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); X=culoare(R,"cald",exp)
    if y0>1:
        # peretele continuat: culoarea fâșiei de sus, netezită pe orizontală, tot mai întunecată spre tavan
        Y=int(math.ceil(y0)); n_=min(Y+int(70*Q),H); T=X[Y:Y+max(int(26*Q),3)]; c=np.median(T,axis=0)[None]; c=cv2.resize(cv2.resize(c,(12,1),interpolation=cv2.INTER_AREA),(W,1),interpolation=cv2.INTER_CUBIC); c=.5*c+.5*np.median(c,axis=1,keepdims=True); yy=np.arange(n_,dtype=np.float32)[:,None,None]; m=np.clip((y0+60*Q-yy)/(58*Q),0,1); m=m*m*(3-2*m); g=np.interp(yy,[0,y0+60*Q],[sus,1.]).astype(np.float32); X[:n_]=(X[:n_]*(1-m)+c*m)*g
    m=masca(n,i); O=None
    if m is not None:
        k2=k*w/m.shape[1]; k3=k*h/m.shape[0]; a=cv2.warpAffine(m,np.array([[k2,0,-x0*k+ox*Q],[0,k3,y0]],np.float32),(W,H),flags=cv2.INTER_LINEAR); a=np.clip((a-.08)/.84,0,1)
        if cap is not None: xa,xb,yb=[v*Q for v in cap(i,k/Q,y0/Q)]; xx=np.arange(W,dtype=np.float32)[None]; yy=np.arange(H,dtype=np.float32)[:,None]; a=a*np.clip((xx-xa)/(14*Q),0,1)*np.clip((xb-xx)/(14*Q),0,1)*np.clip((yb-yy)/(40*Q),0,1)
        O=np.concatenate([nton(X)*a[...,None],a[...,None]],2)
    if dim<1:
        # lumina scade: camera se întunecă, dar becurile rămân becuri, din ce în ce mai calde
        w=np.clip((X.min(2)-.70)/.24,0,1); w=w*w*(3-2*w); w=cv2.GaussianBlur(w,(0,0),max(1.6*Q,.6))[...,None]; e=1-dim; cald=np.array([1-.62*e,1-.30*e,1.],np.float32)*(1+.85*e); X=X*dim*(.55+.45*dim)*(1-w)+X*cald*w
    return nton(X),O
# ---------- ce se vede pe ecranul telefonului ----------
VX0,VX1=200,443; VY0=(SH-432)//2; VY1=VY0+432
@functools.lru_cache(4)
def _lat(i,exp=.92): return culoare(cv2.resize(cad("latc",i),(SW,432),interpolation=cv2.INTER_AREA),"cruda")*exp
def bara(E,y,p,al=1.):
    c=np.array([.16,.16,.16]); d=np.array([.62,.70,.76]); cv2.rectangle(E,(40,y-4),(SW-40,y+4),(c*al).tolist(),-1); x=int(40+(SW-80)*p); cv2.rectangle(E,(40,y-4),(x,y+4),(d*al).tolist(),-1); cv2.circle(E,(x,y),13,(d*1.1*al).tolist(),-1,cv2.LINE_AA)
def ecr_brut(i,p=.12):
    """filmarea lată, nemontată, cu benzi negre și bara de player"""
    E=np.full((SH,SW,3),.0012,np.float32); E[VY0:VY1]=_lat(i); bara(E,VY1+76,p); return E
def bucata(E,im,x0,y0,dx,dy,rot,al=1.):
    h,w=im.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),rot,1.); M[:,2]+=(x0+dx,y0+dy); a=np.ones((h,w),np.float32); R=cv2.warpAffine(im,M,(SW,SH),flags=cv2.INTER_LINEAR); m=cv2.warpAffine(a,M,(SW,SH),flags=cv2.INTER_LINEAR)[...,None]*al; E*=(1-m); E+=R*al
def vertical(i,gr="cruda",exp=.92,w=SW,h=SH,cx=.425,z=1.): return culoare(incadreaza(cad("verm",i),w,h,cx,.5,z),gr)*exp
def ecr_taie(i,ta,tb,tg,p=.2):
    """ta, tb: secunde de la tăierea din stânga / dreapta (negativ = linia încă urcă), tg: de la mărire"""
    E=np.full((SH,SW,3),.0012,np.float32); L=_lat(i); g=bez(tg/.36,.5,0,.12,1) if tg>0 else 0.
    if g<=0:
        E[VY0:VY1,VX0:VX1]=L[:,VX0:VX1]
        for tt,a,b,s in ((ta,0,VX0,-1),(tb,VX1,SW,1)):
            P=L[:,a:b]
            if tt<=0:
                E[VY0:VY1,a:b]=P
                if tt>-.42: k=1-lin01(tt,-.42,0); y=int(VY0-20+(472)*k); x=b if s<0 else a; cv2.line(E,(x,VY1+20),(x,y),(.10,.52,.86),6,cv2.LINE_AA); cv2.circle(E,(x,y),10,(.30,.74,.92),-1,cv2.LINE_AA)
            elif tt<.9: bucata(E,P*max(.25,1-tt*1.1),a,VY0,s*(26+90*tt),2300*tt*tt,-s*70*tt)
        if tb<.2: bara(E,VY1+76,p,1-lin01(ta,.0,.35))
    else:
        h=432+(SH-432)*g; w=h*1215/2160; cx=(VX0+VX1)/2*(1-g)+SW/2*g; V=vertical(i,w=int(round(min(w,SW))),h=int(round(h))); x0=int(round(cx-V.shape[1]/2)); y0=int(round(SH/2-V.shape[0]/2)); xa,xb=max(x0,0),min(x0+V.shape[1],SW); ya,yb=max(y0,0),min(y0+V.shape[0],SH); E[ya:yb,xa:xb]=V[ya-y0:yb-y0,xa-x0:xb-x0]
    return E
import skia
os.environ.setdefault("FONT_ANYBODY",os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonturi"))
@functools.lru_cache(200)
def text2d(s,h,lat=76,gros=800,sp=.03):
    """text plat, pentru interfața de pe ecran: mască (h,w)"""
    import litere; T,w=litere.cuvant(s,lat=lat,gros=gros,h=h,spatiu=sp); a,b=int(w)+24,int(h*1.5)+24; S=skia.Surface(a,b); c=S.getCanvas(); c.clear(0xFF000000)
    for l in T: c.save(); c.translate(12+l["x"],b-14-h*.2); c.drawPath(l["p"],skia.Paint(AntiAlias=True,Color=0xFFFFFFFF)); c.restore()
    return S.toarray()[...,0].astype(np.float32)/255.
def pune2d(E,m,cx,yb,col,al=1.,dy=0,rot=0.):
    """yb: linia de bază"""
    h,w=m.shape; M=cv2.getRotationMatrix2D((w/2,h/2),rot,1.); M[:,2]+=(cx-w/2,yb-h+14+dy); r=cv2.warpAffine(m,M,(E.shape[1],E.shape[0]),flags=cv2.INTER_LINEAR)[...,None]*al; E*=(1-r); E+=r*np.array(col,np.float32)
DUR=[75.3,26.2,6.0]  # secunde, adevărate: filmările întregi (8,44+25,12+12,78+10,12+18,84) · bucățile alese din ele · reclama
def minute(s): s=int(round(s)); return f"{s//60}:{s%60:02d}"
@functools.lru_cache(None)
def banda():
    """banda de montaj: cadre mici din filmările folosite"""
    L=[("vertc",40),("vertc",74),("cap",3),("cap",24),("bra",6),("bra",20),("brb",34),("brb",50),("pia",14),("pia",40),("ogl",16),("ogl",50)]; w=60; O=[]
    for n,i in L: x=culoare(incadreaza(cad(n,i),w-4,116,.425 if n=="vertc" else .5),"cruda"); O.append(np.pad(x,((0,0),(0,4),(0,0))))
    return np.concatenate(O,1)
def ecr_lung(i,t1,t2,gr=0.):
    """verticala + banda de montaj care se scurtează la fiecare clinchet"""
    E=vertical(i); y=np.linspace(0,1,SH,dtype=np.float32)[:,None,None]; E=E*(1-.84*np.clip((y-.54)/.14,0,1)*np.clip((1.03-y)/.04,0,1)); X=banda(); hb,wb=X.shape[:2]; y0=1250; x0=50
    k1,k2=int(wb*.42),int(wb*.12); cr=wb if t1<0 else (k1 if t2<0 else k2)
    s=[bez(t1/.30,.2,.6,.3,1) if t1>0 else 0,bez(t2/.30,.2,.6,.3,1) if t2>0 else 0]; val=DUR[0]+(DUR[1]-DUR[0])*s[0]+(DUR[2]-DUR[1])*s[1]
    du=(bez(max(t1-.10,0)/.35,.3,0,.2,1)*(wb-k1)/2 if t1>=0 else 0) if t2<0 else (wb-k1)/2+bez(max(t2-.10,0)/.35,.3,0,.2,1)*(k1-k2)/2
    P=X[:,:cr]; xa=int(x0+du); E[y0:y0+hb,xa:xa+cr]=P; cv2.rectangle(E,(xa-5,y0-6),(xa+cr+1,y0+hb+5),(.40,.60,.80),6,cv2.LINE_AA)
    for tt,a,b,o in ((t1,k1,wb,0.),(t2,k2,k1,(wb-k1)/2)):
        if 0<=tt<.8: bucata(E,X[:,a:b]*1.,int(x0+o+a),y0,40*tt,2100*tt*tt-120*tt,-34*tt)
    q=1+.16*max(lovit(t1,11),lovit(t2,11)); m=text2d(minute(val),170); m=cv2.resize(m,None,fx=q,fy=q); pune2d(E,m,SW/2,1190+10*(q-1)*10,(.80,.88,.93)); return E
def ecr_culoare(i,k):
    """k: cât a trecut pieptenele (0..1); în stânga lui, culoarea e gata"""
    A=vertical(i)
    if k<=0: return A
    G=vertical(i,"cald",1.); x=int(SW*min(k,1)*1.02)
    if k>=1: return G
    xs=np.arange(SW)[None,:,None]; yy=np.arange(SH)[:,None,None]; m=np.clip((x-(xs-(yy-SH/2)*.10))/26,0,1).astype(np.float32); E=A*(1-m)+G*m; e=np.exp(-((x-(xs-(yy-SH/2)*.10))/9.)**2).astype(np.float32); return np.minimum(E+e*np.array([.20,.60,.90],np.float32),.97)
def ecr_ad(b,exp=.95):
    """reclama gata, pe ecranul mic: câte o bătaie din fiecare filmare"""
    L=[("cap",4,.5),("bra",10,.5),("brb",40,.5),("pia",26,.5),("ogl",44,.5),("vertc",66,.40)]; u=b%6; n,i,cx=L[int(u)]; return culoare(incadreaza(cad(n,i+(u%1)*FB),SW,SH,cx,.5,1.02),"cald")*exp
# ---------- compunerea cu telefonul ----------
def compune(bgk,b,t,sc,f3,E,spate=None,fata=None,z=1.,dx=0.,dy=0.,rot=0.,bgt=None,ec=1.0,um=.72,ex=1.,bz=1.,bdx=0.,bdy=0.,sus=.0,luciu=None):
    """fundal → litere → telefon (cu ecran) → litere din față"""
    p=puls(b); F=fundal(bgk,t if bgt is None else bgt,bz*(1+(z-1)*.35+.012*p),bdx+dx*.3,bdy+dy*.3)*(1+.16*p)
    if sus>0: yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; F=F*(1-sus*(1-np.clip((yy-.22)/.20,0,1)))
    if spate is not None: F=umbra(F,spate,30,um); F=over(spate,F)
    A,ao=strat(sc,f3); A=luciu(A) if luciu else A; z=z*(1+.008*p); A=misca(A,z,dx,dy,rot); F=over(A,F)
    if ao is not None and E is not None: ao=misca(ao,z,dx,dy,rot); S,m=ecran(ao,nton(E)); F=F+S*ec+cv2.resize(bl(cv2.resize(S,(W//4,H//4),interpolation=cv2.INTER_AREA),34*Q/4),(W,H))*.20
    if fata is not None: F=umbra(F,fata,22,um); F=over(fata,F)
    return F*ex
def cuvant_par(nume,f,y0,al=1.,z=1.,dx=0.):
    """cuvânt din păr, randat pe cadre (1080 px lățime), pus cu marginea de sus la y0"""
    d=D3 if os.path.isdir(D3+nume) else SP+"ver/"; a=are(nume,d); i=max(np.searchsorted(a,int(round(f)),side="right")-1,0); X=_brut(d+nume+f"/{int(a[i]):04d}.exr",nume,int(a[i]))
    C=pinza(); s=Q*1080/X.shape[1]*z; cy=590*Q; lipeste(C,X,np.array([[s,0,W/2+dx*Q-X.shape[1]/2*s],[0,s,y0*Q+cy*(1-z)]]),al); return C
@functools.lru_cache(4)
def _brut(f,nume,i): A,_=exr(f); A=pune_fir(nume,i,A)[...,[2,1,0,3]]; A[...,3]=A[...,3].clip(0,1); return A
def coboara(a,T=.24,d=24,p=.02): return lambda i,k,L: (0,-d*(1-sare(a-i*p,T)),0,1,1,min(1,max((a-i*p)/.06,0)))
def urca(a,T=.24,d=30,p=.018): return lambda i,k,L: (0,d*(1-sare(a-i*p,T)),0,1,1,min(1,max((a-i*p)/.07,0)))
# ---------- 1. RECLAMA TA E NETUNSĂ (0–4): începe pe drop ----------
def s1(b,t):
    f=t*FPS; l=lovit(t-2*B,10); z=1+.030*ss(b,.3,4)+.030*l+.055*math.exp(-9*t)+.018*lovit(t-3*B,8)
    C=cuvant_par("net",f,0); scrie(C,"reclama",540,330); C=misca(C,1+.010*ss(b,0,4)+.010*l,cy=.24); return compune("a",b,t,"s1",f,ecr_brut(48+f,.10+.02*b),C,z=z,ex=1+.35*math.exp(-16*t),sus=.25)
# ---------- 2. O TUNDEM? (4–8) ----------
def s2(b,t):
    f=(b-4)*FB; u=t-6*B; F=fundal("d",t,1.1+.03*(b-4)+.012*puls(b),0,-60)*(1+.16*puls(b)); l=lovit(t-5*B,8); A,_=strat("tu",f); z=1+.008*(b-4)+.014*l+.022*lovit(u,9); A=misca(A,z); um=A.copy(); um[int(H*.40):]*=0; F=umbra(F,um,30,.8); return over(A,F)
# ---------- 3. SCURT PE LATERALE. (8–16) ----------
def s3(b,t):
    n=t*FPS; st=b<10; h=9.5 if st else 11; f=min(n-108.5,43) if st else min(n-131,65); u=t-h*B; l=lovit(u,9)
    if u<0: l=0
    p=0. if b<9.5 else (.5*sare(t-9.5*B,.26) if b<11 else .5+.5*sare(t-11*B,.26)); i=min(max(int(round(13*p)),0),13); c=cuv(f"scurt{i:02d}"); w0,w1=cuv("scurt00").w,cuv("scurt13").w; pl,pr=min(p,.5),max(p-.5,0); xl=540-w0/2+(w0-w1)*pl; xr=540+w0/2-(w0-w1)*pr; cx=(xl+xr)/2
    C=pinza()
    def lit(i_,k,L): d=(t-8*B)-i_*.03+.03; s=sare(d,.24) if d<.7 else 1.; return 0,-60*(1-s)+(-7*l if i_%2 else 5*l),(6*l if i_%2 else -5*l),1,max(s,.02),min(1,max(d/.05,0))
    scrie(C,c,cx,448,1.+.03*l,lit); d=t-10*B
    if d>=0: scrie(C,"laterale",540,540,1.,urca(d+.03))
    return compune("b" if st else "c",b,t,"st" if st else "dr",f,ecr_taie(40+(n-120),t-9.5*B,t-11*B,t-11.5*B),None,C,z=1+.012*((b-8)%2)+.022*l+.018*lovit(t-12.5*B,9),dx=(10 if st else -10)*l,sus=.45,bdy=190 if st else 0)
def text_macro(F,C,k=.55): F=umbra(F,C,30,k); return over(C,F)
def s3m(b,t):
    """mașina adevărată, la tâmplă (14–16)"""
    u=b-14; F=filma("mas",206+u*FB,.56,.40,1.04+.03*u+.02*puls(b),.95,"macro"); C=pinza(); scrie(C,"scurt13",540,448); scrie(C,"laterale",540,540); return text_macro(F*_sus(.42),C)
@functools.lru_cache(8)
def _sus(k,a=.10,c=.36): yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; return 1-k*(1-np.clip((yy-a)/(c-a),0,1)**1.5)
# ---------- 4. LUĂM DIN LUNGIME. (16–24) ----------
YS,YA1,YA2,YB1,YB2,YJ=250,128,-320,-384,-696,-830
def lungime(C,t1,t2,cx=540,yb=561):
    c=cuv("lungime"); s=Q/c.q; w=c.im.shape[1]
    def fas(y1,y0,dx,dy,rot,al=1.):
        r0,r1=int(round((c.y1-y1)*c.q)),int(round((c.y1-y0)*c.q)); r0,r1=max(r0,0),min(r1,c.im.shape[0]); im=c.im[r0:r1].copy(); e=max(int(3*c.q),1)
        for q in (slice(0,e),slice(-e,None)): im[q,:,:3]=im[q,:,3:]*np.array([.12,.62,1.25],np.float32)
        t=math.radians(rot); co,si=math.cos(t)*s,math.sin(t)*s; A=np.array([[co,-si],[si,co]]); yc=(y1+y0)/2; X=np.array([(cx-c.w/2+(c.x0+w/2/c.q)+dx)*Q,(yb-yc+dy)*Q]); T=X-A@np.array([w/2,im.shape[0]/2]); lipeste(C,im,np.c_[A,T],al)
    A_,B_=YA1-YA2,YB1-YB2
    if t2>.42: scrie(C,"lungimen",cx,yb,1+.05*arc(t2-.42,1,16,9)); return
    ur1=0 if t1<.10 else A_*bez((t1-.10)/.24,.55,0,.35,1); ur2=0 if t2<.10 else B_*bez((t2-.10)/.22,.55,0,.35,1)
    if t1<0: fas(YS,YJ,0,0,0); return
    if 0<=t1<.9: fas(YA1,YA2,30*t1,2600*t1*t1+60*t1,9*t1)
    if t2<0: fas(YA2,YJ,0,-ur1,0)
    else:
        fas(YA2,YB1,0,-ur1,0)
        if t2<.9: fas(YB1,YB2,-26*t2,-A_+2600*t2*t2+60*t2,-8*t2)
        fas(YB2,YJ,0,-ur1-ur2,0)
    fas(YS,YA1,0,0,0)
def s4(b,t):
    n=t*FPS; f=n-240; t1,t2=(f-30)/FPS,(f-67)/FPS; l=max(lovit(t1,10),lovit(t2,10)); X=pinza(); k=bez((t-16*B+.04)/.30,.1,.7,.2,1); lungime(X,t1,t2); C=misca(X,1,0,(1-k)*-900) if k<1 else X; scrie(C,"luam",540,330,1.,coboara(t-16*B+.03))
    return compune("d",b,t,"br",f,ecr_lung(100+f,t1,t2),C,z=1+.02*(b-16)/6+.022*l,sus=.35)
def s4m(b,t):
    """foarfeca adevărată (22–24)"""
    u=b-22; F=filma("tai",10+u*FB,.49+.02*u,.5,1.02+.03*u+.02*puls(b),1.02,"macro"); C=pinza(); scrie(C,"luam",540,330); scrie(C,"lungimen",540,561); return text_macro(F*_sus(.62),C)
# ---------- 5. ARANJĂM CE RĂMÂNE. (24–28) ----------
_rz=np.random.default_rng(12); JUM=[(float(_rz.uniform(-24,24)),float(_rz.uniform(-60,50)),float(s*_rz.uniform(20,58))) for s in (1,-1,1,-1,1,-1,1,-1)]
def aranjam(C,t,cx=540,yb=446):
    def L(i,k,l):
        x,y,r=JUM[i]; d=t-(12.+.30+i*.052); s=sare(d,.26) if d>0 else 0.; a=t-12.+.05-i*.012; e=min(1,max(a/.05,0)); w=2.2*math.sin(t*9+i*1.7)*(1-min(s,1)); return x*(1-s),y*(1-s)-50*(1-sare(a,.22)),(r+w*2)*(1-s),1,1,e
    scrie(C,"aranjam",cx,yb,1.,L,anc="centru")
def s5(b,t):
    n=t*FPS; f=n-356; C=pinza(); aranjam(C,t); d=t-25.5*B; l=lovit(d,9)
    if d>=0: scrie(C,"ceramane",540,540,1.,urca(d+.03))
    return compune("a",b,t,"fr",f,ecr_culoare(66+(n-360),lin01(n,369,383)),C,z=1+.03*(b-24)/3+.022*l,bgt=t+1.3,bdx=-120,sus=.45)
def s5m(b,t):
    u=b-27; F=filma("cea",82+u*FB,.60,.5,1.0+.05*u+.02*puls(b),1.0,"macro"); C=pinza(); scrie(C,"aranjam",540,446,anc="jos"); scrie(C,"ceramane",540,540); return text_macro(F*_sus(.60),C)
# ---------- 6. E BINE AȘA? (28–32), apoi intrăm în telefon ----------
def _s6(b,t):
    n=t*FPS; f=n-418; a=t-28*B; d=t-28.5*B; r=max(lovit(t-30*B,8),lovit(t-30.5*B,8)); C=pinza(); scrie(C,"ebine",540,330,1.,coboara(a+.03))
    if d>=0: scrie(C,"asaq",500,566,1.,lambda i,k,L: (0,46*(1-sare(d+.03-i*.05,.26)),(-9*r if i==3 else 0),1,max(sare(d+.03-i*.05,.26),.02),min(1,max((d+.03-i*.05)/.05,0))))
    k=lin01(b,31,32); e=bez(k,.55,0,.75,.55); E=ecr_ad(b-28) if b<31 else vertical(54-(480-n),"cald",.95)
    if e<=0: return compune("b",b,t,"og",f,E,C,z=1+.03*(b-28)/3+.012*r,bgt=t+.7,bdx=60,bdy=210,sus=.62)
    # intrarea în telefon: ecranul crește până umple cadrul
    A,ao=strat("og",f); m=ao[...,2]; s=m.sum(); mx=float((m.sum(0)*np.arange(W)).sum()/s)/Q; my=float((m.sum(1)*np.arange(H)).sum()/s)/Q; lat=float((m>.5).sum(1).max())/Q; z0=1.03; z1=1080/lat*1.17; z=z0*(z1/z0)**e; q=(z-z0)/(z1-z0); X=mx+(540-mx)*q; Y=my+(960-my)*q
    # misca() mărește în jurul lui (540,1056): deplasarea duce centrul ecranului la (X,Y)
    dx=X-(540+(mx-540)*z); dy=Y-(1056+(my-1056)*z); F=fundal("b",t+.7,1.02*(1+.5*(z-1)),60,210)*(1-.5*e); yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; F=F*(1-.62*(1-np.clip((yy-.22)/.20,0,1))); C=misca(C,z,dx,dy); F=over(C,umbra(F,C,30,.72)); F=over(misca(A,z,dx,dy),F); S,_=ecran(misca(ao,z,dx,dy),nton(E)); return F+S
def s6(b,t):
    if b<31.2: return _s6(b,t)
    return neclar(lambda x: _s6(min(max(x/B,28),31.999),min(max(x,14.),15.9995)),t,12 if b<31.45 else 28,.60)
# ---------- 7. reclama frizeriei (32–44) ----------
@functools.lru_cache(8)
def _josit(a,b): yy=np.linspace(0,1920,H,dtype=np.float32)[:,None,None]; x=1-np.clip((yy-a)/(b-a),0,1); return x*x*(3-2*x)
def _palarie(i,k,y0):
    """unde e pălăria în cadrul mare: doar ea trece prin fața literelor"""
    m=masca("vertc",i); h,w=m.shape; r=np.where((m[:,:int(w*.62)]>.5).sum(1)>6)[0][0]; c=np.where(m[min(r+int(h*.03),h-1),:int(w*.62)]>.5)[0]; g=np.split(c,np.where(np.diff(c)>8)[0]+1); g=max(g,key=len); a,b=g[0]/w*1990,g[-1]/w*1990; return a,b,r/h*2150
def s7(b,t):
    if b<35:
        u=b-32; i=54+u*FB; e=math.exp(-9.5*u*B); s=.68+.010*u+.223*e+.006*puls(b); x0=(846-540/.893)*e+140*(1-e)
        def cap_(i_,k,y0): a,c,r=_palarie(int(i_),k,y0); return (a-x0)*k-70,(c-x0)*k+90,y0+(r+430)*k
        F,O=afis("vertc",i,x0,s,cap=cap_); C=pinza(); scrie(C,"teasezi",540,330,1.,coboara(t-16.+.02,d=40)); d=t-33.5*B
        if d>-.24: y=-900*(1-lin01(d,-.24,0)**2) if d<0 else 0.; sq=arc(d,1,20,9) if d>0 else 0; scrie(C,"unul",540,640,1.,lambda i_,k,L:(0,y-abs(i_-2)*14*(1 if d<0 else 0),0,1+.10*sq,1-.16*sq,1))
        F=F*(1-ss(d,-.12,.08)*.50*_josit(560,820)); F=over(C,umbra(F,C,30,.6)); return over(O,F) if O is not None else F
    if b<36.5: u=b-35; j=b>=35.5; return filma("cap",3+u*FB,.42 if j else .5,.50 if j else .42,(1.20 if j else 1.02)+.05*u+.03*lovit((b-(35.5 if j else 35))*B,10))
    if b<38: u=b-36.5; return filma("bra",6+u*FB,.60,.56,1.06+.07*u+.03*lovit(u*B,10),1.0,"macro")
    if b<39: u=b-38; return filma("brb",41+u*FB,.5,.5,1.02+.06*u+.03*lovit(u*B,10))
    if b<40: u=b-39; return filma("pia",27+u*FB,.40,.5,1.02+.06*u+.03*lovit(u*B,10),.92)
    u=b-40; tr=[sare(t-20.75,.20),sare(t-21.,.20),sare(t-21.5,.24)]; h=.30*tr[0]+.30*tr[1]+.40*tr[2]; s=.900+.010*u+.05*math.exp(-9*u*B); F,O=afis("ogl",14+u*FB,(1212-1080/s)*.5,s,jos=370+185*ss(b,41,44),dim=1-.66*min(h,1)); C=pinza(); scrie(C,"teridici",540,330,1.,coboara(t-20.+.02,d=40))
    X=pinza()
    if t>20.70: scrie(X,"altul",540,612,1.,lambda i,k,L:(0,560*(1-h),0,1,1,1))
    C=over(C,X); F=over(C,umbra(F,C,30,.6)); return over(O,F) if O is not None else F
def sclipire(b):
    """o dungă de lumină trece peste emblema aurie de pe spătar, odată cu RUN"""
    def g(A):
        cx,cy,r=547,1270,134; y0,y1,x0,x1=[int(v*Q) for v in (cy-r,cy+r,cx-r,cx+r)]; A=A.copy(); Z=A[y0:y1,x0:x1,:3]; yy,xx=np.mgrid[:Z.shape[0],:Z.shape[1]].astype(np.float32); xx=xx/Q-r; yy=yy/Q-r
        m=np.clip((Z[...,2]/(Z[...,0]+2e-3)-1.55)/.9,0,1)*np.clip((r-np.hypot(xx,yy))/6,0,1); u=(xx+.55*yy)/r; c=-1.7+3.4*lin01(b,52.5,53.7); d=-1.7+3.4*lin01(b,54.0,55.0); k=.75*ss(b,51.9,52.3)+4.2*(np.exp(-((u-c)/.24)**2)+.7*np.exp(-((u-d)/.24)**2)); Z*=(1+k*m)[...,None]; return A
    return g
# ---------- 8. intră așa / iese așa / scaunul e liber (44–56) ----------
JOS8=84  # scaunul mai jos, ca freza să nu acopere virgula de la Ș
def s8(b,t):
    n=t*FPS
    if b<48:
        q=b<46; b0=44 if q else 46; f=intr(b,[(b0,22.5),(b0+.5,30),(b0+2,44)]); d=t-(b0+.5)*B; l=lovit(d,10); C=pinza()
        if d>=0: zz=1+.22*(1-min(sare(d+.03,.20),1.04)); al=min(1,(d+.03)/.05); C=cuvant_par("asap",f,0,al,zz) if q else C
        if d>=0 and not q: scrie(C,"asa",540,590,zz,None,al)
        scrie(C,"intra" if q else "iese",540,330,1.,coboara(t-b0*B+.03)); return compune("a",b,t,"s1" if q else "dp",f,ecr_brut(50+n-660,.3) if q else ecr_ad((b-46)*1.5+4),C,z=1.02+.03*l,sus=.35,dy=JOS8)
    f=n-720; C=pinza(); a=t-24.; l=max(lovit(t-49.5*B,10),lovit(t-52.5*B,10)); ies=lin01(t,25.68,25.84)
    if b<51.8:
        scrie(C,"scaunul",540,330,1.,lambda i,k,L:(0,-24*(1-sare(a+.03-i*.02,.2))-160*ies*ies,0,1,1,min(1,max((a+.03-i*.02)/.06,0))*(1-ies))); d=t-49.5*B
        if d>=0: scrie(C,"liber",540,590,1.,lambda i,k,L:(0,60*(1-sare(d+.03-i*.03,.24))-200*ies*ies,0,1,max(sare(d+.03-i*.03,.24),.02),min(1,max((d+.03-i*.03)/.05,0))*(1-ies)))
    else:
        d=t-26.; scrie(C,"comenteaza",540,330,1.,coboara(d+.06,.22,30,.012)); e=t-52.5*B; s=sare(e+.02,.24)
        if e>=0: scrie(C,"run",540,690,1.+.9*(1-min(s,1.05))+.020*puls(b),lambda i,k,L:(0,0,0,1,1,min(1,(e+.02)/.05)),anc="centru")
    if n>=834: return compune("a",b,t,"s1",n-834+30-6,ecr_brut(48),C,z=1.)
    return compune("a",b,t,"sp",f,None,C,z=1+.02*l,sus=.30,luciu=sclipire(b) if 779<=n<829 else None)
SC=[(0,s1),(4,s2),(8,s3),(14,s3m),(16,s4),(22,s4m),(24,s5),(27,s5m),(28,s6),(32,s7),(44,s8)]
def liniar(n): t=n/FPS; b=t/B; s=[f for a,f in SC if a<=b+1e-6][-1]; return s(b,t)
def cadru(n): return gata(liniar(n),n)
if __name__=="__main__":
    if sys.argv[1]=="foaie":  # foaie OUT cadre... coloane
        O=[]; L=[int(x) for x in sys.argv[3].split(",")]; col=int(sys.argv[4]) if len(sys.argv)>4 else 6; lw=int(os.environ.get("LW","320"))
        from multiprocessing import Pool
        with Pool(int(os.environ.get("NP","3"))) as p: R=p.map(cadru,L,chunksize=1)
        for n,x in zip(L,R): x=cv2.resize(x,(lw,int(lw*16/9)),interpolation=cv2.INTER_AREA); cv2.putText(x,f"{n} b{n/FPS/B:.2f}",(6,18),0,.5,(0,255,255),1,cv2.LINE_AA); O.append(x)
        while len(O)%col: O.append(np.zeros_like(O[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(O[i:i+col]) for i in range(0,len(O),col)]),[1,90])
    else:
        d,a,b,k,n=sys.argv[2],*map(int,sys.argv[3:7]); os.makedirs(d,exist_ok=True)
        for i in range(a,min(b,N)):
            if i%n!=k: continue
            o=f"{d}/{i:04d}.png"
            if os.path.exists(o): continue
            cv2.imwrite(o+".tmp.png",cadru(i),[cv2.IMWRITE_PNG_COMPRESSION,1]); os.replace(o+".tmp.png",o)
