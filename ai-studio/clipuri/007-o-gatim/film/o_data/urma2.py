"""marginea din față a tigăii, în cadrele cu foc: sus luminos, jos întunecat, de-a lungul unui arc de elipsă"""
import os
BAZA = os.path.dirname(os.path.abspath(os.environ["LUCRU"])) + "/"  # aici stau filme/, lucru/, sam/ și probe/
import numpy as np,cv2,json
S = BAZA; cv2.setNumThreads(1)
m=np.load(S+'lucru/foc.npy',mmap_mode='r'); V=[i for i in json.load(open(S+'lucru/foc_unice.json')) if 25<=i<=128]
def pe(q,t,da=0):
    cx,cy,a,b,an=q; c,s=np.cos(np.radians(an)),np.sin(np.radians(an)); x,y=(a+da)*np.cos(t),(b+da*b/a*1.3)*np.sin(t); return np.stack([cx+x*c-y*s,cy+x*s+y*c],-1)
def pr(i): 
    x=np.minimum(m[i][850:1600].max(2),235).astype(np.float32); return cv2.GaussianBlur(cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),(0,0),1.2)
T=np.concatenate([np.linspace(np.radians(8),np.radians(172),150),np.linspace(np.radians(172),np.radians(205),20)])
def smp(g,p): return cv2.remap(g,((p[:,0])*.5).astype(np.float32)[None],((p[:,1]-850)*.5).astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
def scor(g,q,q0):
    d=np.zeros(len(T)); p=pe(q,T)
    for k,w in((9,1),(18,.5)): d+=w*np.clip(smp(g,pe(q,T,-k))-smp(g,pe(q,T,k)),-20,110)
    ok=(p[:,0]>4)&(p[:,0]<1076); pen=.05*abs(q[2]-q0[2])+.12*abs(q[3]-q0[3])+1.2*abs(q[4]-q0[4]); return d[ok].mean()-pen
def cauta(g,q,q0):
    q=np.array(q,float); best=scor(g,q,q0)
    for p in((16,14,8,6,1),(6,5,4,4,.5),(2,2,2,2,.3),(.7,.7,.7,.7,.1)):
        ok=True
        while ok:
            ok=False
            for k in range(5):
                for s in(-1,1):
                    r=q.copy(); r[k]+=s*p[k]; v=scor(g,r,q0)
                    if v>best+1e-3: best,q,ok=v,r,True
    return q,best
Q={}; q=np.array([570.,1190.,498.,178.,0.5])
g=pr(49); st=max((cauta(g,q+[dx,dy,0,0,0],q) for dx in(-40,0,40) for dy in(-60,-30,0,30,60)),key=lambda z:z[1]); q49=st[0]; Q[49]=(*q49,st[1]); print('49',np.round(st[0],1),round(st[1],1))
for L in([i for i in V if i>49],[i for i in V if i<49][::-1]):
    q=q49.copy()
    for i in L:
        g=pr(i); st=max((cauta(g,q+[dx,dy,0,0,0],q49) for dx in(-30,0,30) for dy in(-45,-20,0,20,45)),key=lambda z:z[1]); q=st[0].copy(); Q[i]=(*q,st[1])
for i in V: print(i,[round(float(x),1) for x in Q[i]])
json.dump({str(i):[float(x) for x in Q[i]] for i in V},open(S+'lucru/foc_elipse.json','w'))
R=[]
for i in V[::2][:20]:
    o=m[i][900:1560].copy(); 
    for x,y in pe(Q[i][:5],np.linspace(0,2*np.pi,260)): cv2.circle(o,(int(x),int(y-900)),3,(255,60,0),-1)
    cv2.putText(o,str(i),(16,60),0,1.8,(255,255,255),4); R.append(cv2.resize(o,(396,242),interpolation=cv2.INTER_AREA))
cv2.imwrite(S+'probe/urma2.jpg',np.vstack([np.hstack(R[k:k+5]) for k in range(0,20,5)]),[1,88])
