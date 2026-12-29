"""tuns.py: șuvițele tăiate, care cad: fiecare smoc e un corp cu viteză, rotire, frecare cu aerul; unele rămân pe șezut și pe brațe"""
import numpy as np
NB=8
def rotatii(w):
    """vector de rotire -> matrice (n,3,3)"""
    a=np.linalg.norm(w,axis=1); u=w/np.maximum(a,1e-9)[:,None]; c,s=np.cos(a),np.sin(a); x,y,z=u.T; R=np.empty((len(w),3,3)); t=1-c
    R[:,0,0]=c+x*x*t;R[:,0,1]=x*y*t-z*s;R[:,0,2]=x*z*t+y*s;R[:,1,0]=y*x*t+z*s;R[:,1,1]=c+y*y*t;R[:,1,2]=y*z*t-x*s;R[:,2,0]=z*x*t-y*s;R[:,2,1]=z*y*t+x*s;R[:,2,2]=c+z*z*t; return R
class Smocuri:
    def __init__(o,seed=2): o.rg=np.random.default_rng(seed); o.X=[];o.s=[];o.fir=[];o.nasc=[]; o.c=np.zeros((0,3));o.v=np.zeros((0,3));o.w=np.zeros((0,3));o.R=np.zeros((0,3,3));o.stat=np.zeros(0,bool);o.tr=np.zeros((0,3)); o.t=np.zeros(0)
    def adauga(o,F,l,ln,cl,fir,f,v0,spr=.35,minim=.012,maxim=26,fin=None):
        """F (m,NP,3) firele întregi (lume), l lungimea veche, ln noua lungime; cl smocul; v0 (3,) sau (m,3)"""
        q=(l-ln)>minim; F,l,ln,cl,fir=F[q],l[q],ln[q],cl[q],fir[q]
        if not len(F): return
        NP=F.shape[1]; a=(ln[:,None]+(l-ln)[:,None]*np.linspace(0,1,NB)[None])/l[:,None]*(NP-1); i=np.minimum(a.astype(int),NP-2); r=(a-i)[...,None]; k=np.arange(len(F))[:,None]; P=F[k,i]*(1-r)+F[k,i+1]*r
        if fin is not None: P,cl,q=o.fuior(P,cl,*fin); F,fir=F[q],fir[q]
        u,inv=np.unique(cl,return_inverse=True); n=len(u); C=np.zeros((n,3)); np.add.at(C,inv,P.mean(1)); C/=np.bincount(inv)[:,None]; b=len(o.c)
        o.X.append((P-C[inv][:,None]).astype(np.float32)); o.s.append(inv+b); o.fir.append(fir); o.nasc.append(np.full(len(F),f))
        v=np.broadcast_to(np.asarray(v0,float),(n,3)) if np.ndim(v0)==1 else v0; v=v*o.rg.uniform(.55,1.4,(n,1))+o.rg.normal(0,spr,(n,3)); o.c=np.r_[o.c,C]; o.v=np.r_[o.v,v]; o.w=np.r_[o.w,o.rg.normal(0,3.6,(n,3))]; o.R=np.r_[o.R,np.repeat(np.eye(3)[None],n,0)]; o.stat=np.r_[o.stat,np.zeros(n,bool)]; o.tr=np.r_[o.tr,o.rg.normal(0,1,(n,3))]; o.t=np.r_[o.t,np.zeros(n)]
    def fuior(o,P,cl,rupe,lung,sub_,puf,tine=1.):
        """rupe smocul în șuvițe subțiri, mai lungi și îndoite, cu puf: așa arată părul tăiat, nu ca niște așchii"""
        g=o.rg; cl=cl.astype(np.int64)*rupe+g.integers(0,rupe,len(P)); u,inv=np.unique(cl,return_inverse=True); ales=g.random(len(u))<tine; ales[0]=True; viu=ales[inv]; P,cl=P[viu],cl[viu]; m=len(P); s=np.linspace(0,1,P.shape[1])[None,:,None]; u,inv=np.unique(cl,return_inverse=True); n=len(u); nr=np.bincount(inv)[:,None]
        ax=np.zeros((n,3)); np.add.at(ax,inv,P[:,-1]-P[:,0]); ax/=np.maximum(np.linalg.norm(ax,axis=1,keepdims=True),1e-9); C=np.zeros((n,3)); np.add.at(C,inv,P.mean(1)); C/=nr; D=P-C[inv][:,None]; A=ax[inv][:,None]; pa=(D*A).sum(2,keepdims=True); pe=D-pa*A
        L=np.linalg.norm(P[:,-1]-P[:,0],axis=1)[:,None,None]; e=np.cross(ax,g.normal(0,1,(n,3))); e/=np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-9); e2=np.cross(ax,e); ar=g.uniform(.10,.42,(n,1)); r2=g.uniform(-.22,.22,(n,1)); lu=g.uniform(.75,1.45,(n,1))*lung; ff=np.cross(np.broadcast_to(ax[inv],(m,3)),g.normal(0,1,(m,3)))
        q=pa*A*lu[inv][:,None]+pe*sub_+((s-.5)**2-.08)*4*(ar*e)[inv][:,None]*L*lung+np.sin((s-.5)*2*np.pi)*(r2*e2)[inv][:,None]*L*lung+ff[:,None]*(s**1.6)*L*puf*np.abs(g.normal(0,1,(m,1,1)))+A*g.normal(0,.10,(m,1,1))*L*lung
        return C[inv][:,None]+q,cl,viu
    def pas(o,dt,Cs=None,sub=3):
        """Cs: scaun->lume (3x4)"""
        if not len(o.c): return
        h=dt/sub
        for _ in range(sub):
            m=~o.stat; o.t[m]+=h; ca=2.1; va=.28*np.sin(o.tr*3+o.t[:,None]*5.); o.v[m]+=(-ca*(o.v[m]-va[m])*np.array([1,1,.92])+np.array([0,0,-9.8])*.86)*h; o.c[m]+=o.v[m]*h; o.w[m]*=math.exp(-.5*h); o.R[m]=rotatii(o.w[m]*h)@o.R[m]
            if Cs is not None:
                L=(o.c-Cs[:,3])@Cs[:,:3]; x,y,z=L.T; pe=(np.abs(np.abs(x)-.375)<.045)&(y>-.33)&(y<.27)&(z<.952)&(z>.88)&(o.tr[:,0]>.2); se=(np.abs(x)<.31)&(y>-.33)&(y<-.02)&(z<.822)&(z>.70); q=m&(pe|se)
                if q.any():
                    o.stat|=q; o.v[q]=0; o.w[q]=0; J=np.nonzero(q)[0]
                    for j in J: U,S_,Vt=np.linalg.svd(np.diag([1,1,.22])@o.R[j]); o.R[j]=np.diag([1,1,.22])@o.R[j]
    def tot(o): return (np.concatenate(o.X),np.concatenate(o.s),np.concatenate(o.fir),np.concatenate(o.nasc)) if o.X else (np.zeros((0,NB,3),np.float32),np.zeros(0,int),np.zeros(0,int),np.zeros(0,int))
import math
def pozitii(X,s,nasc,c,R,f):
    """pozițiile smocurilor născute până la cadrul f; restul stau ascunse"""
    P=np.full(X.shape,-60.,np.float32); q=nasc<=f; j=s[q]; P[q]=np.einsum("nij,nkj->nki",R[j],X[q])+c[j][:,None]; return P,q
