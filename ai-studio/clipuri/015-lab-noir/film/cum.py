"""cum.py OUT [cadre]: „Cum am făcut-o”, 29 de secunde, din etapele adevărate ale reclamei. AD = cadrele reclamei fără texte, MK = construcția, FOTO = poza de pe site"""
import sys,os,subprocess; from litere import *; from culoare import *; from concurrent.futures import ProcessPoolExecutor as PE; from functools import lru_cache
cv2.setNumThreads(1); B=os.environ.get("LUCRU","lucru/"); AD,MK=os.environ.get("AD",B+"curat"),os.environ.get("MK",B+"mkc"); NC=870; AUR=np.array([255,196,84],np.float32)/255; CR=np.array(CREM,np.float32)/255
SC=[0,90,180,225,270,315,360,450,540,630,750]
def S(x,a,b): x=min(max((x-a)/(b-a),0.),1.); return x*x*(3-2*x)
def ies(x,a,b,p=4): x=min(max((x-a)/(b-a),0.),1.); return 1-(1-x)**p
def png(f): x=cv2.imread(f)[...,::-1].astype(np.float32)/255; return x if x.shape[1]==1080 else cv2.resize(x,(1080,1920),interpolation=cv2.INTER_CUBIC)
@lru_cache(6)
def ad(n): return png(f"{AD}/{min(max(int(n),0),749):04d}.png")
@lru_cache(4)
def mk(n): return png(f"{MK}/{min(max(int(n),0),269):04d}.png")
@lru_cache(1)
def foto():
    x=cv2.imread(B+"foto/lab-noir-eau-de-parfum-5.jpg")[...,::-1].astype(np.float32)/255; x=x[:,463:1543]; y=np.zeros((1920,1080,3),np.float32); y[320:]=x; g=cv2.GaussianBlur(np.repeat(x[:6].mean(0,keepdims=True),340,0),(0,0),40); y[:340]=g; m=np.clip((np.arange(1920)-320)/60,0,1)[:,None,None].astype(np.float32); z=y.copy(); z[:320]=g[:320]; z[320:380]=y[320:380]*m[320:380]+g[-1:]*(1-m[320:380]); return z
def cam(x,z=1.,dx=0.,dy=0.,rot=0.): M=cv2.getRotationMatrix2D((540,960),rot,z); M[:,2]+=(dx,dy); return cv2.warpAffine(x,M,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def ext(z): return 1. if z<=2.25 else np.sqrt(max(1-((z-2.25)/.85)**2,0))
PF=[(.9,0),(1,.1),(1,2.25)]+[(ext(z),z) for z in np.linspace(2.3,3.02,20)]+[(.40,3.06),(.403,4.15),(.375,4.17)]
def linii(im,P,k,gr=4.,cul=AUR):
    """desenează linia P până la fracțiunea k, cu un pic de lumină în jur"""
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; L=d[-1]*k
    if L<=1: return im
    q=[tuple(p) for p,e in zip(P,d) if e<L]; i=min(np.searchsorted(d,L),len(P)-1); u=(L-d[i-1])/(d[i]-d[i-1]+1e-9); q.append(tuple(P[i-1]+(P[i]-P[i-1])*u)); m=np.zeros(im.shape[:2],np.uint8); cv2.polylines(m,[np.int32(np.array(q)*16)],False,255,int(gr),cv2.LINE_AA,4); m=m.astype(np.float32)/255; g=cv2.GaussianBlur(m,(0,0),9)*.5; a=np.clip(m+g,0,1)[...,None]; return im*(1-a)+cul*a
def umbra_sus(im,k=.62,h=760): return im*(1-k*np.clip(1-np.arange(im.shape[0])/h,0,1)**1.2)[:,None,None].astype(np.float32)
def carton(im,x,cx,cy,w,rot=0.,a=1.):
    h=int(w*x.shape[0]/x.shape[1]); M=cv2.getRotationMatrix2D((x.shape[1]/2,x.shape[0]/2),rot,w/x.shape[1]); M[:,2]+=(cx-x.shape[1]/2,cy-x.shape[0]/2); y=cv2.warpAffine(x,M,(1080,1920),flags=cv2.INTER_AREA); m=cv2.warpAffine(np.ones(x.shape[:2],np.float32),M,(1080,1920),flags=cv2.INTER_LINEAR)[...,None]*a; return im*(1-m)+y*m
@lru_cache(1)
def probe(): return [cv2.resize(cv2.imread(B+"cum_probe/"+f)[...,::-1].astype(np.float32)/255,(540,960)) for f in ("1.png","2.png","3.png")]
@lru_cache(1)
def unda():
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",B+"sunet/a.wav","-ac","1","-ar","6000","-f","s16le","-"],capture_output=True).stdout,np.int16)/32768; k=200; return np.sqrt((a[:len(a)//k*k].reshape(-1,k)**2).mean(1))
@lru_cache(1)
def mozaic():
    """toate cele 750 de cadre: 25 pe rând, 30 de rânduri"""
    M=np.zeros((30*192,25*108,3),np.float32)
    for n in range(750): M[n//25*192:n//25*192+192,n%25*108:n%25*108+108]=cv2.resize(ad.__wrapped__(n),(108,192),interpolation=cv2.INTER_AREA)
    return M
T=[("Sticla asta\nnu e filmată.",262,140,0,56,{}),("Am pornit\nde la poza lor.",262,128,62,118,{}),
("Întâi forma.",268,140,122,178,{}),("Apoi sticla.",268,140,181,209,{}),("Parfumul.",268,140,211,239,{}),("Eticheta.",268,140,241,269,{}),("Capacul.",268,140,271,299,{}),("Lumina.",268,140,301,372,{}),
("Ce nu era destul\nde bun a ieșit.",262,120,392,476,{}),("Fiecare tăietură\ncade pe bătaie.",262,120,482,568,{}),("750 de cadre,\nunul câte unul.",262,124,574,656,{}),
("De la o poză",268,132,662,716,{}),("la o reclamă.",268,132,720,792,{}),("Vrei și tu una?",268,120,796,9999,{}),("Comentează",430,74,815,9999,{}),("RUN",486,270,820,9999,dict(cul=(255,196,84)))]
def cadru(n):
    if n<60:  # se desface înapoi până la plasă
        k=269-269*S(n,16,57)**1.15; im=mk(k); im=cam(im,1.02+.03*n/60)
    elif n<120:
        z=.90+.04*(n-60)/60; im=cam(foto(),z,0,150); im=umbra_sus(im); X=lambda r,h:(540+r*305*z,1110+(320+1435-h*305-960)*z); k=ies(n,72,104,2.2)
        for sg in(1,-1): im=linii(im,[X(0,0)]+[X(sg*r,h) for r,h in PF]+[X(0,4.17)],k)
    elif n<390: im=cam(mk(n-120),1.0+.0*n)
    elif n<480:
        im=np.zeros((1920,1080,3),np.float32)+np.array([.012,.011,.010],np.float32); P=probe()
        for i,c in enumerate((390,405,420)):
            if n<c: continue
            u=ies(n,c,c+10,4); j=max(n-(444+i*6),0); x,y,r=((300,930,-5),(770,1010,4),(520,1330,-2))[i]; im=carton(im,P[i],x+(i-1)*j*14,y+(1-u)*500+1.5*j*j,470,r+j*(1.6*(i-1) or 1.2))
    elif n<570:
        im=np.zeros((1920,1080,3),np.float32)+np.array([.012,.011,.010],np.float32); t=(n-480)/90; U=unda(); pas=4.2; cap_=90+t*330; x0=540-cap_*pas; mx=U.max()
        for i,v in enumerate(U):
            x=x0+i*pas
            if -5<x<1085: h=int(20+300*(v/mx)); c=(AUR if x<540 else CR*.42); im[960-h//2:960+h//2,int(max(x,0)):int(max(x,0))+3]=c
        for a,b in zip(SC[:-1],SC[1:]):
            x=x0+a*pas; w=(b-a)*pas-10; q=ad(min(a+22,b-1) if a else 60); hh=440; ww=int(max(w,20)); th=cv2.resize(q,(int(hh*1080/1920*1.0),hh),interpolation=cv2.INTER_AREA)
            for c in range(int(np.ceil(ww/th.shape[1]))):
                xa=int(x+c*th.shape[1]); fr=th[:,:max(0,min(th.shape[1],ww-c*th.shape[1]))]; s=max(0,-xa); e=min(fr.shape[1],1080-xa)
                if e>s: im[1180:1180+hh,xa+s:xa+e]=fr[:,s:e]*(1. if x<540 else .45)
            if 0<=x<1078: im[780:1640,int(x)-1:int(x)+2]=CR
        im[740:1660,538:543]=np.array([1,1,1])
    elif n<660:
        M=mozaic(); u=ies(n,570,652,2.6); w=1080/8*(1-u)+0; sc=(9.2*(1-u)+.40*u); H,W=M.shape[:2]; A=np.array([[sc,0,540-sc*(W*.5+(1-u)*120)],[0,sc,1180-sc*(H*.5)]],np.float32); im=cv2.warpAffine(M,A,(1080,1920),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR); g=np.clip((np.arange(1920)-520)/420,.035,1)[:,None,None].astype(np.float32); im=im*g
    elif n<720: im=umbra_sus(cam(foto(),1.0-.05*(n-660)/60,0,90))
    elif n<795: i=(n-720)//15; a=(98,236,276,382,545)[i]; im=ad(a+(n-720)%15*1.6); im=umbra_sus(im,.5) if i in(2,) else im
    else: im=cam(ad(664+(n-795)*.9),1.,0,250*ies(n,795,822,2.5))*(1-.35*S(n,800,830)); 
    if n>=838: im=sigla_st(im,(n-838)/10)
    for t,y,m,a,b,k in T: im=titlu(im,t,y,m,n,a-6 if a==0 else a,b,**k)
    r=np.random.default_rng(n); return (np.clip(im,0,1)*255+r.random((1920,1080,1),np.float32)).clip(0,255).astype(np.uint8)
def sigla_st(im,a): return titlu(im,"S&T Advertising",812,54,99,0,999,cul=CREM) if a>=0 else im
def u(a): n,P=a; cv2.imwrite(f"{P}/{n:04d}.png",cadru(n)[...,::-1],[16,1]); return n
if __name__=="__main__":
    P=sys.argv[1]; os.makedirs(P,exist_ok=True); L=[int(v) for v in sys.argv[2].split(",")] if len(sys.argv)>2 else range(NC)
    with PE(3) as ex: print(len(list(ex.map(u,[(n,P) for n in L],chunksize=6))))
