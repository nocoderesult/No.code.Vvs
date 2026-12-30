"""taie.py NUME...: scoate cadrele filmărilor, o dată, la calitate mare (cadr/NUME/0000.jpg)"""
import sys,os,cv2,numpy as np
P=os.environ.get("ATELIER",os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/")
# nume: (fișier, primul, ultimul, decupaj x0,y0,w,h în sursă, mărire, claritate)
L=dict(mas=("seg/mas.mp4",200,239,None,1.,.35),cea=("px/4178342.mp4",None,None,None,1.,.5),vertc=("seg/vertc.mp4",30,104,None,1.,.25),cap=("seg/cap.mp4",0,34,None,1.,.25),bra=("seg/bra.mp4",0,34,None,1.,.25),brb=("seg/brb.mp4",30,66,None,1.,.25),pia=("seg/pia.mp4",10,60,None,1.,.25),ogl=("seg/ogl.mp4",8,78,None,1.,.25),tai=("px/7686515.mp4",4,50,(456,0,1040,1080),1.9,.7),latc=("seg/latc.mp4",0,210,None,.5,.2),verm=("seg/vertc.mp4",0,210,None,.8,.3))
L["cea"]=("seg/cea.mp4",78,112,None,1.,.4)
def clar(x,k,s=1.2):
    y=x.astype(np.float32); b=cv2.GaussianBlur(y,(0,0),s); d=y-b; d=np.sign(d)*np.maximum(np.abs(d)-1.2,0); return np.clip(y+d*k*2,0,255).astype(np.uint8)
_T={}
def fara_sigla(x,i):
    """pelerina avea o marcă tipărită: dungile se continuă peste ea, de sus până jos"""
    g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32)
    if "t" not in _T: raise SystemExit("lipsește modelul")
    t=_T["t"]; h,w=t.shape; px,py=_T["poz"]; a0,b0,a1,b1=max(px-70,0),max(py-70,0),min(px+w+70,g.shape[1]),min(py+h+70,g.shape[0]); r=cv2.matchTemplate(g[b0:b1,a0:a1],t,cv2.TM_CCOEFF_NORMED); _,s,_,q=cv2.minMaxLoc(r); px,py=a0+q[0],b0+q[1]; _T["poz"]=(px,py); _T["s"]=s
    return _umple(x,px+w/2,py+h/2)
def _umple(x,cx,cy,hw=118,hh=96):
    H,W=x.shape[:2]; y0,y1=int(cy-hh),int(cy+hh); xa,xb=int(cx-hw-60),int(cx+hw+60); xa=max(xa,0); xb=min(xb,W); f=x.astype(np.float32); T=f[y0-9:y0,xa:xb].mean(0); B=f[y1:y1+9,xa:xb].mean(0); n=xb-xa; X=np.arange(n,dtype=np.float32); hp=lambda v: v-cv2.GaussianBlur(v.reshape(1,-1),(0,0),14).ravel(); tg,bg=hp(T.mean(1)),hp(B.mean(1)); best=(1e9,1,0); c=n/2; M=slice(40,n-40)
    for a in np.linspace(.90,1.22,33):
        for d in np.linspace(-26,26,53):
            u=(X-c)*a+c+d; v=np.interp(u,X,bg); e=-np.corrcoef(tg[M],v[M])[0,1]
            if e<best[0]: best=(e,a,d)
    e,a,d=best; O=f.copy(); yy=np.arange(y0,y1); lam=((yy-y0)/(y1-y0)).astype(np.float32)[:,None]; m=1-lam+lam*a; xt=((X[None]-c)-lam*d)/m+c; xbm=(xt-c)*a+c+d; F=np.zeros((len(yy),n,3),np.float32)
    for k in range(3): F[...,k]=(1-lam)*np.interp(xt,X,T[:,k])+lam*np.interp(xbm,X,B[:,k])
    F+=np.random.default_rng(int(cx*7+cy)).normal(0,2.0,F.shape[:2])[...,None].astype(np.float32); Y,Z=np.mgrid[y0:y1,xa:xb]; r=np.hypot((Z-cx)/hw,(Y-cy)/hh); w=np.clip((1.0-r)/.16,0,1)[...,None]; O[y0:y1,xa:xb]=O[y0:y1,xa:xb]*(1-w)+F*w; return np.clip(O,0,255).astype(np.uint8)
def fa(n):
    f,a,b,dc,mar,kl=L[n]; os.makedirs(P+f"cadr/{n}",exist_ok=True); c=cv2.VideoCapture(P+f)
    if n=="ogl":
        c2=cv2.VideoCapture(P+f); X=[]; 
        while True:
            ok,x=c2.read()
            if not ok: break
            X.append(x)
        g=cv2.cvtColor(X[40],cv2.COLOR_BGR2GRAY).astype(np.float32); _T["t"]=g[1590:1766,204:396]; S={}
        for sens in (range(40,b+1),range(39,a-1,-1)):
            _T["poz"]=(204,1590)
            for i in sens:
                if i<len(X) and i>=17: S[i]=fara_sigla(X[i],i); _T.setdefault("cale",{})[i]=_T["poz"]
        # înainte de 17, tipăritura iese din cadru prin stânga: poziția se prelungește din mișcarea de dinainte
        K=_T["cale"]; vx=(K[20][0]-K[17][0])/3; vy=(K[20][1]-K[17][1])/3
        for i in range(a,17):
            x=cv2.copyMakeBorder(X[i],0,0,400,0,cv2.BORDER_REPLICATE); S[i]=_umple(x,400+K[17][0]+(i-17)*vx+96,K[17][1]+(i-17)*vy+88)[:,400:]
        for i,x in S.items(): cv2.imwrite(P+f"cadr/{n}/{i:04d}.jpg",clar(x,kl),[1,97])
        return
    i=0
    while i<=b:
        ok,x=c.read()
        if not ok: break
        if i>=a:
            if dc: x0,y0,w,h=dc; x=x[y0:y0+h,x0:x0+w]
            if mar!=1: x=cv2.resize(x,None,fx=mar,fy=mar,interpolation=cv2.INTER_LANCZOS4 if mar>1 else cv2.INTER_AREA)
            cv2.imwrite(P+f"cadr/{n}/{i:04d}.jpg",clar(x,kl,1.2 if mar<=1 else 1.9),[1,97])
        i+=1
if __name__=="__main__":
    for n in sys.argv[1:]: fa(n); print(n,len(os.listdir(P+f"cadr/{n}")),flush=True)
