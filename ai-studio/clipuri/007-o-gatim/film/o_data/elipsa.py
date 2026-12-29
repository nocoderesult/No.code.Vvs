import os
BAZA = os.path.dirname(os.path.abspath(os.environ["LUCRU"])) + "/"  # aici stau filme/, lucru/, sam/ și probe/
import numpy as np,cv2,json
from scipy.optimize import least_squares
S = BAZA; cv2.setNumThreads(2)
l=np.load(S+'lucru/foc_lin.npy',mmap_mode='r'); U=json.load(open(S+'lucru/calm_unice.json')); I0=27
P=np.float32([(0,185),(60,150),(150,122),(260,106),(400,101),(520,110),(640,131),(740,165),(800,205),(838,262),(825,305),(780,340),(700,372),(600,396),(500,411),(400,418),(300,411),(200,397),(100,374),(40,354),(0,338)])/.9+np.float32([0,880]); P=P.astype(np.float32)
(cx,cy),(d1,d2),an=cv2.fitEllipse(P); a,b=max(d1,d2)/2,min(d1,d2)/2; an=an-90 if d1<d2 else an; print('elipsa',round(cx,1),round(cy,1),round(a,1),round(b,1),round(an,2))
def pe(cx,cy,a,b,an,t):
    c,s=np.cos(np.radians(an)),np.sin(np.radians(an)); x,y=a*np.cos(t),b*np.sin(t); return np.stack([cx+x*c-y*s,cy+x*s+y*c],-1)
def grad(im): g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.6); return g
def prob(g,p): return cv2.remap(g,p[:,0].astype(np.float32)[None],p[:,1].astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
T=np.linspace(0,2*np.pi,400)
def scor(g,q,T=T):
    # marginea tigăii e o linie deschisă: mai luminoasă decât ce e imediat înăuntru și în afară
    c=prob(g,pe(*q,T)); i=prob(g,pe(q[0],q[1],q[2]-11,q[3]-8,q[4],T)); e=prob(g,pe(q[0],q[1],q[2]+11,q[3]+8,q[4],T)); s=np.clip(c-i,-10,40)+np.clip(c-e,-10,40); x=pe(*q,T); ok=(x[:,0]>3)&(x[:,0]<1076); return s[ok].mean()
def cauta(g,q,pas=((6,6,4,4,.5),(2,2,2,2,.25),(.7,.7,.7,.7,.1)),lib=(1,1,1,1,1)):
    q=np.array(q,float); best=scor(g,q)
    for p in pas:
        ok=True
        while ok:
            ok=False
            for k in range(5):
                if not lib[k]: continue
                for s in(-1,1):
                    r=q.copy(); r[k]+=s*p[k]; v=scor(g,r)
                    if v>best+1e-3: best,q,ok=v,r,True
    return q,best
g=grad(l[I0]); q,v=cauta(g,(cx,cy,a,b,an)); print('potrivită',np.round(q,2),round(v,1)); Q={}
qq=q
for i in sorted(U,key=lambda i:abs(i-I0)): pass
ord1=[i for i in U if i>=I0]; ord2=[i for i in U if i<I0][::-1]
for L in (ord1,ord2):
    qq=q.copy()
    for i in L: qq,v=cauta(grad(l[i]),qq,lib=(1,1,1,1,1)); Q[i]=[round(float(x),2) for x in qq]+[round(float(v),1)]
for i in U: print(i,Q[i])
json.dump(Q,open(S+'lucru/calm_elipse.json','w'))
o=l[I0].copy(); 
for x,y in pe(*q,T): cv2.circle(o,(int(x),int(y)),1,(0,255,255),-1)
cv2.imwrite(S+'probe/elipsa.jpg',o[880:1440],[1,90])
