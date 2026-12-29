"""urmărirea tigăii: aliniere ECC pe inelul marginii și pe nituri (partea calmă), apoi pe marginea din față (focul)"""
import os
BAZA = os.path.dirname(os.path.abspath(os.environ["LUCRU"])) + "/"  # aici stau filme/, lucru/, sam/ și probe/
import numpy as np,cv2,json
S = BAZA; cv2.setNumThreads(2)
def pe(q,t):
    cx,cy,a,b,an=q; c,s=np.cos(np.radians(an)),np.sin(np.radians(an)); x,y=a*np.cos(t),b*np.sin(t); return np.stack([cx+x*c-y*s,cy+x*s+y*c],-1)
l=np.load(S+'lucru/foc_lin.npy',mmap_mode='r'); U=json.load(open(S+'lucru/calm_unice.json')); I0=27; q0=(433.16,1169.12,498.44,174.34,-.05)
K=.5; pr=lambda im:cv2.resize(cv2.cvtColor(im[880:1440],cv2.COLOR_BGR2GRAY),None,fx=K,fy=K,interpolation=cv2.INTER_AREA).astype(np.float32)
def edge(g): g=cv2.GaussianBlur(g,(0,0),1.0); return g-cv2.GaussianBlur(g,(0,0),6)
T=np.linspace(0,2*np.pi,300); mk=np.zeros((280,540),np.uint8); p=((pe(q0,T)-[0,880])*K).astype(np.int32); cv2.polylines(mk,[p],True,255,14)
for x,y in((253,1042),(354,1052),(456,1033)): cv2.circle(mk,(int(x*K),int((y-880)*K)),16,255,-1)
ref=edge(pr(l[I0])); W={I0:np.eye(2,3,dtype=np.float32)}; cr=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,80,1e-5)
for L in([i for i in U if i>I0],[i for i in U if i<I0][::-1]):
    w=np.eye(2,3,dtype=np.float32)
    for i in L:
        g=edge(pr(l[i])); best=None
        for dx in(-10,0,10):
            for dy in(-14,-7,0,7,14):
                w0=w.copy(); w0[0,2]+=dx; w0[1,2]+=dy
                try: c,w1=cv2.findTransformECC(ref,g,w0,cv2.MOTION_AFFINE,cr,mk,3)
                except cv2.error: continue
                if best is None or c>best[0]: best=(c,w1)
        w=best[1].copy(); W[i]=w; M=w.copy(); print(i,round(best[0],3),np.round(M,3).tolist())
json.dump({str(i):W[i].tolist() for i in U},open(S+'lucru/calm_urma.json','w'))
R=[]
for i in U[::3]:
    o=l[i][880:1440].copy(); M=W[i]; p=(pe(q0,T)-[0,880])*K; p=(p@M[:,:2].T+M[:,2])/K
    for x,y in p: cv2.circle(o,(int(x),int(y)),1,(0,255,255),-1)
    cv2.putText(o,str(i),(20,50),0,1.4,(255,255,255),3); R.append(cv2.resize(o,(640,332)))
while len(R)%3: R.append(R[-1]*0)
cv2.imwrite(S+'probe/urma1.jpg',np.vstack([np.hstack(R[k:k+3]) for k in range(0,len(R),3)]),[1,88])
