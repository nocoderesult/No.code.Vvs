"""litere_par.py: cuvinte din păr. Rădăcini pe fața literelor, fire care ies și cad, cu lungimea limitată ca golurile literelor să rămână goale (cuvântul se citește)."""
import os,numpy as np,cv2,math
os.environ.setdefault("FONT_ANYBODY",os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonturi"))
import skia,litere
PX=640  # înălțimea majusculei în pixeli, la citirea formei
def masti(text,lat=88,gros=850,sp=.03):
    """pentru fiecare literă: masca (float), poziția x și conturul, în unități de înălțime de majusculă"""
    L,w=litere.cuvant(text,lat=lat,gros=gros,h=PX,spatiu=sp); O=[]
    for l in L:
        b=l["p"].getBounds(); m=60; W,H=int(b.width())+2*m,int(b.height())+2*m; s=skia.Surface(W,H); c=s.getCanvas(); c.clear(0xFF000000); c.translate(m-b.left(),m-b.top()); c.drawPath(l["p"],skia.Paint(AntiAlias=True,Color=0xFFFFFFFF)); a=s.toarray()[...,0].astype(np.float32)/255
        O.append(dict(c=l["c"],m=a,x0=(l["x"]+b.left()-m)/PX,z1=(-b.top()+m)/PX))  # colțul stânga-sus al măștii
    return O,w/PX
def coboara(M):
    """pentru fiecare pixel din literă: cât are până iese prin jos și cât gol urmează sub ea (pixeli)"""
    H,W=M.shape; b=M>.5; ies=np.zeros((H,W),np.float32); gol=np.zeros((H,W),np.float32); e=np.zeros(W,np.float32); g=np.full(W,9e3,np.float32); prev=np.zeros(W,bool); gc=np.full(W,9e3,np.float32)
    for y in range(H-1,-1,-1):
        r=b[y]; gc=np.where(r,0,np.where(gc>=9e3,9e3,gc+1)); new=r&~prev
        # gc a fost adus la zero pe rândurile pline; ținem minte golul de dedesubt la intrarea în literă
        g=np.where(new,ult,g) if y<H-1 else g; e=np.where(r,np.where(new,1,e+1),0); ies[y]=e; gol[y]=np.where(r,g,0); ult=gc.copy(); ult=np.where(r,0,ult); prev=r
        gc=np.where(r,0,gc)
    return ies,gol
class Litere:
    def __init__(o,text,H=.30,n=42000,lung=.085,seed=3,lat=88,gros=850,sp=.035):
        rg=np.random.default_rng(seed); o.rg=rg; o.H=H; o.L,w=masti(text,lat,gros,sp); o.w=w*H; k=H/PX; A=np.array([l["m"].sum() for l in o.L]); N=(n*A/A.sum()).astype(int); R=[]; 
        for j,(l,nn) in enumerate(zip(o.L,N)):
            m=l["m"]; h,W=m.shape; y,x=np.nonzero(m>.5); i=rg.choice(len(x),nn,replace=len(x)<nn); px,py=x[i]+rg.random(nn)-.5,y[i]+rg.random(nn)-.5; dt=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); gx=cv2.Sobel(cv2.GaussianBlur(dt,(0,0),4),cv2.CV_32F,1,0); gy=cv2.Sobel(cv2.GaussianBlur(dt,(0,0),4),cv2.CV_32F,0,1); ies,gol=coboara(m); a=np.c_[(l["x0"]*PX+px)*k-o.w/2,(l["z1"]*PX-py)*k,np.full(nn,j),dt[y[i],x[i]]*k,-gx[y[i],x[i]],gy[y[i],x[i]],ies[y[i],x[i]]*k,np.minimum(gol[y[i],x[i]],9e3)*k]; R.append(a)
        R=np.concatenate(R); o.x,o.z,o.j,o.d,gx,gz,o.ies,o.gol=R.T; q=np.hypot(gx,gz)+1e-6; o.gx,o.gz=gx/q,gz/q; o.n=len(R)
        # cât poate atârna: până la marginea de jos a brațului + o parte din golul de sub el
        liber=o.ies+np.where(o.gol>1.,lung*1.45,np.minimum(o.gol*.30,lung*.5)); o.Ld=np.minimum(lung*rg.uniform(.7,1.25,o.n)*np.where((o.gol>1.)&(o.ies<.05),1.35,1.),liber*rg.uniform(.75,1.08,o.n)+.004); o.Ld=np.maximum(o.Ld,.010)
        # lateral liber: 1 la marginile din afara cuvântului, mic spre golurile dintre brațe și dintre litere
        o.lib=np.zeros(o.n)
        for j,l in enumerate(o.L):
            i=np.nonzero(o.j==j)[0]; b=(l["m"]>.5); h,W=b.shape; yy=np.clip(((l["z1"]*PX-o.z[i]/k)).astype(int),0,h-1); xx=np.clip(((o.x[i]+o.w/2)/k-l["x0"]*PX).astype(int),0,W-1); st=np.cumsum(b,1); tot=st[:,-1]; st_=st[yy,xx]; dr=tot[yy]-st_; o.lib[i]=np.where((o.gx[i]<0)&(st_<.6*PX*.5)&(j==0),1,np.where((o.gx[i]>0)&(dr<.6*PX*.5)&(j==len(o.L)-1),1,0))
        # șuvițe
        nc=o.n//22; cen=rg.choice(o.n,nc,False); from scipy.spatial import cKDTree; A=np.c_[o.x,o.z,o.j*3]; o.cl=cKDTree(A[cen]).query(A)[1]; o.cx,o.cz=(o.x[cen])[o.cl],(o.z[cen])[o.cl]; o.ck=rg.uniform(.25,.8,nc)[o.cl]; o.fz=rg.uniform(0,6.28,nc)[o.cl]+rg.normal(0,.35,o.n); o.wx=rg.normal(0,.34,nc)[o.cl]+rg.normal(0,.10,o.n); o.fl=rg.random(o.n)<.05; o.pf=rg.uniform(.75,1.25,nc)[o.cl]
    def fire(o,t=0.,scurt=None,balans=0.,NP=12,grosime=.05,umfla=1.):
        """scurt: lungimea maximă pe fir (tuns). întoarce (n,NP,3) în planul literei: x, y (spre cameră = minus), z"""
        L=o.Ld if scurt is None else np.minimum(o.Ld,scurt); s=np.linspace(0,1,NP)[None]; Lx=L[:,None]; full=o.Ld[:,None]; a=s*Lx; q=a/np.maximum(full,1e-4)
        puf=np.minimum(full,.055)*.55*o.pf[:,None]*umfla; ies=puf*np.sin(np.minimum(q*2.1,1)*np.pi/2)*(1-.25*q)+.10*a*(o.fl[:,None]*1.5); jos=full*.93*q**1.55
        ed=np.clip(1-o.d[:,None]/.022,0,1); w=o.wx[:,None]+balans*(1.+.4*np.sin(o.fz[:,None]))+.10*np.sin(o.fz[:,None]+t*2.1); li=(.22+.78*o.lib)[:,None]; X=o.x[:,None]+full*w*li*q**1.35*.55+ed*o.gx[:,None]*full*(.02+.16*o.lib[:,None])*np.sin(np.minimum(q*1.8,1)*np.pi/2)+.0035*np.sin(o.fz[:,None]+a*70)*np.minimum(q*2,1); Z=o.z[:,None]-jos+ed*np.maximum(o.gz[:,None],0)*full*.20*np.sin(np.minimum(q*2.4,1)*np.pi/2)
        c=o.ck[:,None]*np.minimum(q,1)**1.2; X=X+(o.cx-o.x)[:,None]*c; Z=Z+(o.cz-o.z)[:,None]*c*.5
        return np.stack([X,-grosime*.5-.001-ies,Z],2)
def baza3d(o,mat,gros=.05,par=None):
    """corpul literelor (închis la culoare, pielea de sub păr)"""
    import bpy
    V=[];F=[]; k=o.H/PX; O=[]
    for l in o.L:
        c=bpy.data.curves.new("lit","CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=gros/2; c.bevel_depth=.004; c.bevel_resolution=2
        cs,_=cv2.findContours((l["m"]>.5).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
        for q in cs:
            q=q[:,0].astype(np.float64)
            if len(q)<12: continue
            f=np.c_[np.convolve(np.r_[q[-4:,0],q[:,0],q[:4,0]],np.ones(9)/9,"valid"),np.convolve(np.r_[q[-4:,1],q[:,1],q[:4,1]],np.ones(9)/9,"valid")][::4]; sp=c.splines.new("POLY"); sp.points.add(len(f)-1); sp.use_cyclic_u=True
            for p,(x,y) in zip(sp.points,f): p.co=((l["x0"]*PX+x)*k-o.w/2,(l["z1"]*PX-y)*k,0,1)
        c.materials.append(mat); ob=bpy.data.objects.new("lit_"+l["c"],c); bpy.context.scene.collection.objects.link(ob); ob.rotation_euler=(math.pi/2,0,0); O.append(ob)
        if par: ob.parent=par
    return O
