"""par.py: părul telefonului. Ghidaje simulate (PBD, numba), fire interpolate din ele, tăieturi pe lungime adevărată (metri de fir)."""
import numpy as np, numba as nb, math
from scipy.spatial import cKDTree
W,H,D,R=.44,.90,.052,.070
K=20
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def perimetru(s):
    """s în [0,1]: de pe latura stângă, peste colțuri, până pe latura dreaptă -> x,z,normală"""
    z0=.30*H; Ls=H-R-z0; Lc=math.pi/2*R; Lt=W-2*R; T=2*Ls+2*Lc+Lt; a=np.asarray(s)*T; x=np.empty_like(a); z=np.empty_like(a); nx=np.empty_like(a); nz=np.empty_like(a)
    m=a<Ls; x[m]=-W/2; z[m]=z0+a[m]; nx[m]=-1; nz[m]=0; b=a-Ls
    m=(b>=0)&(b<Lc); q=b[m]/R; x[m]=-W/2+R-R*np.cos(q); z[m]=H-R+R*np.sin(q); nx[m]=-np.cos(q); nz[m]=np.sin(q); b=b-Lc
    m=(b>=0)&(b<Lt); x[m]=-W/2+R+b[m]; z[m]=H; nx[m]=0; nz[m]=1; b=b-Lt
    m=(b>=0)&(b<Lc); q=b[m]/R; x[m]=W/2-R+R*np.sin(q); z[m]=H-R+R*np.cos(q); nx[m]=np.sin(q); nz[m]=np.cos(q); b=b-Lc
    m=b>=0; x[m]=W/2; z[m]=H-R-b[m]; nx[m]=1; nz[m]=0
    return x,z,nx,nz
def radacini(n,rg):
    """rădăcini pe muchia de sus, pe laturi și pe spate. întoarce poz, normală, zona (0 sus, 1 laturi, 2 spate)"""
    kt=int(n*.50); ks=int(n*.30); kb=n-kt-ks
    z0=.30*H; Ls=H-R-z0; Lc=math.pi/2*R; Lt=W-2*R; T=2*Ls+2*Lc+Lt
    s=(Ls+.25*Lc+rg.random(kt)*(Lt+1.5*Lc))/T; sl=rg.random(ks)*(Ls+.25*Lc)/T; sl=np.where(rg.random(ks)<.5,sl,1-sl); S=np.r_[s,sl]; x,z,nx,nz=perimetru(S)
    y=np.r_[D*(.02+.95*rg.random(kt)),D*(.22+.75*rg.random(ks))]; P=np.c_[x,y,z]; N=np.c_[nx,(y/D-.45)*.9,nz]
    xb=(rg.random(kb)-.5)*(W-.02); zb=H*(.42+.565*rg.random(kb)); P=np.r_[P,np.c_[xb,np.full(kb,D),zb]]; N=np.r_[N,np.c_[xb*1.2,np.ones(kb),np.full(kb,.12)]]; N/=np.linalg.norm(N,axis=1,keepdims=True)
    return P,N,np.r_[np.zeros(kt,int),np.ones(ks,int),np.full(kb,2)]
@nb.njit(cache=True)
def sdf_cutie(px,py,pz):
    """distanța până la telefon (cutie rotunjită, y in [0,D], z in [0,H]) și normala ieșirii"""
    cx,cy,cz=px,py-D/2,pz-H/2; hx,hy,hz=W/2-R,D/2-.011,H/2-R; ax,ay,az=abs(cx)-hx,abs(cy)-hy,abs(cz)-hz
    qx,qz=max(ax,0.),max(az,0.); l=math.sqrt(qx*qx+qz*qz); dl=l-(R-.011)+min(max(ax,az),0.); ddy=ay
    a,b=max(dl,0.),max(ddy,0.); o=math.sqrt(a*a+b*b); d=o-.011+min(max(dl,ddy),0.)
    if l>1e-9: gx,gz=qx/l*(1 if cx>0 else -1),qz/l*(1 if cz>0 else -1)
    elif ax>az: gx,gz=(1. if cx>0 else -1.),0.
    else: gx,gz=0.,(1. if cz>0 else -1.)
    sy=1. if cy>0 else -1.
    if o>1e-9: return d,gx*a/o,sy*b/o,gz*a/o
    if dl>ddy: return d,gx,0.,gz
    return d,0.,sy,0.
@nb.njit(cache=True)
def sfere(px,py,pz,S):
    """împinge în afara unor elipsoizi (scaunul), în coordonatele scaunului"""
    for k in range(S.shape[0]):
        cx,cy,cz,rx,ry,rz=S[k]; x,y,z=(px-cx)/rx,(py-cy)/ry,(pz-cz)/rz; q=math.sqrt(x*x+y*y+z*z)
        if q<1.: q=max(q,1e-3); px,py,pz=cx+x/q*rx,cy+y/q*ry,cz+z/q*rz
    return px,py,pz
@nb.njit(parallel=True,cache=True,fastmath=True)
def pas(X,V,M0,M1,S0,S1,rad,dirr,L,marg,T,kT,g,cda,va,SF,dt,sub,it,seed):
    """un cadru. M: telefon -> lume (3x4), S: scaun -> lume. T: forma dorită în coordonatele telefonului, kT: cât de tare ține forma"""
    n=X.shape[0]; h=dt/sub
    for a in nb.prange(n):
        P=X[a].copy(); Q=V[a].copy(); seg=L[a]/(K-1); cd=cda[a]
        for u in range(sub):
            f=(u+1.)/sub; M=M0*(1-f)+M1*f; C=S0*(1-f)+S1*f; old=P.copy()
            for i in range(2,K):
                e=math.exp(-cd*h)
                for c in range(3): Q[i,c]=(Q[i,c]-va[a,c])*e+va[a,c]
                Q[i,2]-=g*h
                for c in range(3): P[i,c]+=Q[i,c]*h
            for c in range(3):
                P[0,c]=M[c,0]*rad[a,0]+M[c,1]*rad[a,1]+M[c,2]*rad[a,2]+M[c,3]
                P[1,c]=P[0,c]+seg*(M[c,0]*dirr[a,0]+M[c,1]*dirr[a,1]+M[c,2]*dirr[a,2])
            for i in range(2,K):
                k=kT[a,i]
                if k>0:
                    kk=1-math.exp(-k*h)
                    for c in range(3): tt=M[c,0]*T[a,i,0]+M[c,1]*T[a,i,1]+M[c,2]*T[a,i,2]+M[c,3]; P[i,c]+=(tt-P[i,c])*kk
            for _ in range(it):
                for i in range(1,K-1):
                    dx,dy,dz=P[i+1,0]-P[i,0],P[i+1,1]-P[i,1],P[i+1,2]-P[i,2]; l=math.sqrt(dx*dx+dy*dy+dz*dz)+1e-9; q=(l-seg)/l
                    w=.5 if i>1 else 0.
                    for c,dd in ((0,dx),(1,dy),(2,dz)): P[i,c]+=w*q*dd; P[i+1,c]-=(1-w)*q*dd
                for i in range(0,K-2):
                    dx,dy,dz=P[i+2,0]-P[i,0],P[i+2,1]-P[i,1],P[i+2,2]-P[i,2]; l=math.sqrt(dx*dx+dy*dy+dz*dz)+1e-9; mi=1.86*seg
                    if l<mi:
                        q=.5*(l-mi)/l
                        for c,dd in ((0,dx),(1,dy),(2,dz)):
                            if i>1: P[i,c]+=q*dd
                            if i+2>1: P[i+2,c]-=q*dd
                for i in range(2,K):
                    x,y,z=P[i,0]-M[0,3],P[i,1]-M[1,3],P[i,2]-M[2,3]; lx,ly,lz=M[0,0]*x+M[1,0]*y+M[2,0]*z,M[0,1]*x+M[1,1]*y+M[2,1]*z,M[0,2]*x+M[1,2]*y+M[2,2]*z
                    d,nx,ny,nz=sdf_cutie(lx,ly,lz); m=marg[a]*min(1.,i/5.)
                    if d<m:
                        q=m-d; lx+=nx*q; ly+=ny*q; lz+=nz*q
                        for c in range(3): P[i,c]=M[c,0]*lx+M[c,1]*ly+M[c,2]*lz+M[c,3]
                        for c in range(3): P[i,c]=P[i,c]*.88+(old[i,c]+(M1[c,3]-M0[c,3])/sub)*.12  # frecare mică
                    x,y,z=P[i,0]-C[0,3],P[i,1]-C[1,3],P[i,2]-C[2,3]; lx,ly,lz=C[0,0]*x+C[1,0]*y+C[2,0]*z,C[0,1]*x+C[1,1]*y+C[2,1]*z,C[0,2]*x+C[1,2]*y+C[2,2]*z
                    qx,qy,qz=sfere(lx,ly,lz,SF)
                    if qx!=lx or qy!=ly or qz!=lz:
                        for c in range(3): P[i,c]=C[c,0]*qx+C[c,1]*qy+C[c,2]*qz+C[c,3]
            for i in range(2,K):
                for c in range(3): Q[i,c]=(P[i,c]-old[i,c])/h
                v=math.sqrt(Q[i,0]**2+Q[i,1]**2+Q[i,2]**2)
                if v>9.:
                    for c in range(3): Q[i,c]*=9./v
        X[a]=P; V[a]=Q
@nb.njit(parallel=True,cache=True,fastmath=True)
def fire(X,Lg,idx,w,rs,rg_,Mr,ls,NP,am,fr,fa,cl,OUT):
    """fire: punct la lungimea reală a = Σ w * ghidaj(a) + abatere (rădăcină, ondulație, șuviță)"""
    n=idx.shape[0]
    for s in nb.prange(n):
        l=ls[s]
        for i in range(NP):
            a=l*i/(NP-1); px=py=pz=0.; t=a/.62
            for j in range(3):
                g=idx[s,j]; q=min(a/(Lg[g]/(K-1)),(K-1)*1.12); k=int(q)
                if k>K-2: k=K-2
                f=q-k; b=w[s,j]; px+=b*(X[g,k,0]*(1-f)+X[g,k+1,0]*f); py+=b*(X[g,k,1]*(1-f)+X[g,k+1,1]*f); pz+=b*(X[g,k,2]*(1-f)+X[g,k+1,2]*f)
            e=1./(1.+(t*cl[s])**2)  # șuvița se strânge spre vârf
            ox,oy,oz=rs[s,0]*e,rs[s,1]*e,rs[s,2]*e
            d=am[s]*min(1.,t*2.2)
            ox+=d*math.sin(fr[s,0]*a+fa[s,0]); oy+=d*math.sin(fr[s,1]*a+fa[s,1]); oz+=d*.5*math.sin(fr[s,2]*a+fa[s,2])
            OUT[s,i,0]=px+Mr[0,0]*ox+Mr[0,1]*oy+Mr[0,2]*oz; OUT[s,i,1]=py+Mr[1,0]*ox+Mr[1,1]*oy+Mr[1,2]*oz; OUT[s,i,2]=pz+Mr[2,0]*ox+Mr[2,1]*oy+Mr[2,2]*oz
class Par:
    def __init__(o,ng=700,nf=42000,seed=5):
        rg=np.random.default_rng(seed); o.rg=rg; o.P,o.N,o.Z=radacini(ng,rg); o.ng=ng
        x=o.P[:,0]; sus=o.Z==0; fata=1-np.clip(o.P[:,1]/D,0,1)
        # direcția de creștere: în sus și în afară, cu cărare puțin la stânga; ce e în față pleacă spre față
        d=o.N.copy(); o.breton=sus&(fata>.52); o.lat=sus&~o.breton; cz=x+.045; sg=np.where(cz>0,1.,-1.); d[o.breton,1]-=.95; d[o.breton,0]+=(.55*sg*np.minimum(np.abs(cz)/.12,1))[o.breton]; d[o.lat,0]+=(1.0*sg*np.minimum(.35+np.abs(cz)/.16,1))[o.lat]; d[o.lat,1]+=.10; d+=rg.normal(0,.11,d.shape); d[o.Z==1,2]-=.25; d[o.Z==1,1]-=.10; d[o.Z==2,2]-=.2; o.d=d/np.linalg.norm(d,axis=1,keepdims=True)
        o.L0=np.where(o.breton,rg.normal(.335,.055,ng)+.34*np.minimum(np.abs(x+.045)/.23,1)**2.2,np.where(sus,rg.normal(.74,.07,ng),np.where(o.Z==1,rg.normal(.52,.09,ng),rg.normal(.56,.08,ng)))); o.marg=.006+.052*rg.random(ng)**1.3+np.where(sus,.016*rg.random(ng),0)
        o.L=o.L0.copy(); o.T,o.kT=o.volum()
        q=np.linspace(0,1,K)[None,:,None]; o.X=o.P[:,None]+o.d[:,None]*q*o.L[:,None,None]; o.V=np.zeros_like(o.X)
        # firele
        P,N,Z=radacini(nf,rg); o.Pf,o.Nf,o.Zf,o.nf=P,N,Z,nf; A=np.c_[P,N*.05,Z*5.]; B=np.c_[o.P,o.N*.05,o.Z*5.]; q,i=cKDTree(B).query(A,3); w=1/(q+.004)**2.0; o.idx=i.astype(np.int32); o.w=w/w.sum(1,keepdims=True)
        # șuvițe: fiecare fir se lipește de cel mai apropiat centru
        nc=nf//26; cen=rg.choice(nf,nc,False); qc,ic=cKDTree(A[cen]).query(A); o.cl=ic
        o.rs=P-np.einsum("sj,sjc->sc",o.w,o.P[o.idx]); o.clt=rg.uniform(1.2,3.4,nc)[ic]
        o.lf=np.einsum("sj,sj->s",o.w,o.L0[o.idx])*np.clip(rg.normal(.94,.12,nf),.45,1.12); o.l=o.lf.copy()
        am=.0035+.0065*rg.random(nc)[ic]; o.am=am*np.where(rg.random(nf)<.06,2.8,1.); fc=rg.uniform(8,22,(nc,3))[ic]; o.fr=fc*rg.uniform(.93,1.07,(nf,3)); o.fa=rg.uniform(0,6.28,(nc,3))[ic]+rg.normal(0,.5,(nf,3))
    def volum(o,k0=52.,h=.098):
        """rădăcina ține în sus: părul face un arc înainte să cadă (coordonatele telefonului)"""
        i=np.arange(K)[None,:,None]; seg=(o.L/(K-1))[:,None,None]; a=seg*i; h=h*np.where(o.Z==0,1.,.45)[:,None,None]; T=o.P[:,None]+o.d[:,None]*h*(1-np.exp(-a/h)); T[...,2]-=.55*np.clip(a[...,0]-h[...,0],0,None); k=k0*np.exp(-a[...,0]/(.55*h[...,0]+1e-6)); k[k<.6]=0; return T,k
    def aranjat(o,P,Z,h0=.150):
        """freza: în sus, împinsă în față la bază, rulată pe spate, toată masa curge spre dreapta. întoarce forma (n,K,3) și lungimea ei"""
        q=np.linspace(0,1,K)[None]; x=P[:,:1]; y=P[:,1:2]; u=x/(W/2); ff=1-np.clip(y/D,0,1); h=h0*(1+.30*ff+.24*u-.30*np.abs(u)**3.2+.10*np.sin(u*2.4+.6))
        X=x+.034*u*np.sin(np.pi*np.minimum(q*1.1,1))+.105*q**1.5*(1-.30*u); Y=y-(.060*ff+.012)*np.sin(np.pi*np.minimum(q*1.05,1))**1.1+(.055+.075*ff)*q**2.8; ZZ=H+h*(np.sin(np.minimum(q*1.0,1)*np.pi*.66)); T=np.stack([X,Y,ZZ],2); return T,np.linalg.norm(np.diff(T,axis=1),axis=2).sum(1)
    def freza(o):
        """lungimi, șuvițe și ondulații pentru părul aranjat: întoarce (T,L) ghidaje, l fire, am, clt"""
        rr=np.random.default_rng(8); t=o.Z==0; TT,LL=o.aranjat(o.P,o.Z); LL=LL*rr.uniform(.93,1.05,len(LL)); TT=TT+np.cumsum(rr.normal(0,.0011,TT.shape),1); nc=o.cl.max()+1; vc=rr.normal(1,.055,nc)[o.cl]; lt=o.aranjat(o.Pf,o.Zf)[1]*vc*rr.uniform(.90,1.03,o.nf); f=rr.random(o.nf)<.035; lt=np.where(f,lt*rr.uniform(1.04,1.22,o.nf),lt); z=o.Zf==0; am=np.where(z,np.where(f,.006,.0016),0.); clt=np.where(z,rr.uniform(2.4,4.6,nc)[o.cl],0.); return TT,LL,lt,am,clt
    def gata(o,M,rg):
        """pune direct starea finală: tuns și aranjat, pe telefonul din poziția M"""
        t=o.Z==0; TT,LL,lt,am,clt=o.freza(); k=np.linspace(0,1,K)[None]; o.L[:]=np.where(t,LL,.006); o.T[t]=TT[t]; o.kT[t]=160*(1-.30*k); m=~t; o.d[m]=o.N[m]*.60+np.array([0,.10,-.62]); o.d/=np.linalg.norm(o.d,axis=1,keepdims=True); o.marg[m]=.0012; o.marg[t]=.004; o.l=np.where(o.Zf==0,lt,o.fade(o.Pf,o.Zf,rg)); o.am,o.clt=am,clt
        o.X=np.where(t[:,None,None],o.T,o.P[:,None]+o.d[:,None]*np.linspace(0,1,K)[None,:,None]*o.L[:,None,None])@M[:,:3].T+M[:,3]; o.V[:]=0
    def fade(o,P,Z,rg):
        """lungimea după mașina de tuns: 1 mm jos, ~26 mm sus"""
        t=ss(P[:,2],.34*H,.985*H); return (.0014+.027*t**1.9)*(1+.18*(rg.random(len(P))-.5))
    def taie(o,mg,Lg,mf,lf):
        """taie ghidajele din masca mg la lungimea Lg și firele din masca mf la lf (metri de fir de la rădăcină)"""
        for a in np.nonzero(mg)[0]:
            Ln=min(o.L[a],Lg[a] if np.ndim(Lg) else Lg); k=np.linspace(0,1,K)*Ln/(o.L[a]/(K-1)); i=np.minimum(k.astype(int),K-2); r=(k-i)[:,None]; o.X[a],o.V[a]=o.X[a,i]*(1-r)+o.X[a,i+1]*r,o.V[a,i]*(1-r)+o.V[a,i+1]*r; o.L[a]=Ln
        o.l[mf]=np.minimum(o.l[mf],lf[mf] if np.ndim(lf) else lf)
    def simuleaza(o,M0,M1,S0,S1,SF,dt=1/30,g=9.8,cd=1.6,vant=(0,0,0),sub=10,it=7,sufla=None):
        """sufla: (n,3) vânt pe ghidaj + (n,) cât de tare îl prinde"""
        va=np.broadcast_to(np.array(vant,float),(o.ng,3)).copy(); cda=np.full(o.ng,float(cd))
        if sufla is not None: va+=sufla[0]; cda+=sufla[1]
        pas(o.X,o.V,M0,M1,S0,S1,o.P,o.d,o.L,o.marg,o.T,o.kT,g,cda,va,SF,dt,sub,it,0)
    def firele(o,M,NP=14):
        OUT=np.empty((o.nf,NP,3)); fire(o.X,o.L,o.idx,o.w,o.rs,o.rg.random(1),M[:,:3],o.l,NP,o.am,o.fr,o.fa,o.clt,OUT); return OUT
