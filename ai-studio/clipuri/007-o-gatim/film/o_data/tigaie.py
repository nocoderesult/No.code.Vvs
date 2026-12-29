import os
BAZA = os.path.dirname(os.path.abspath(os.environ["LUCRU"])) + "/"  # aici stau filme/, lucru/, sam/ și probe/
import numpy as np,cv2,json
from scipy.optimize import minimize
S = BAZA
cv2.setNumThreads(2)
def unice(m,a,b):
    g=None; o=[]
    for i in range(a,b+1):
        x=cv2.cvtColor(cv2.resize(m[i],(108,192),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32)
        if g is None or np.abs(x-g).mean()>1.0: o.append(i)
        g=x
    return o
l=np.load(S+'lucru/foc_lin.npy',mmap_mode='r'); U=unice(l,18,64); print('cadre unice în partea calmă',len(U),U)
# niturile: potrivire de șablon, cu precizie sub un pixel
I0=U[4]; g0=cv2.cvtColor(l[I0],cv2.COLOR_BGR2GRAY); print('referință',I0)
t=g0[960:1120,100:560]; _,b=cv2.threshold(t,170,255,0); n,_,st,c=cv2.connectedComponentsWithStats(b); P=[(c[k][0]+100,c[k][1]+960,int(st[k][4])) for k in range(1,n) if 100<st[k][4]<900]; print('nituri',[(round(a),round(b),s) for a,b,s in P])
cv2.imwrite(S+'probe/calm.jpg',cv2.resize(l[I0][880:1440],None,fx=.9,fy=.9),[1,90])
json.dump(U,open(S+'lucru/calm_unice.json','w'))
m=np.load(S+'lucru/foc.npy',mmap_mode='r'); V=unice(m,1,329); print('foc unice',len(V),V[:60]); json.dump(V,open(S+'lucru/foc_unice.json','w'))
