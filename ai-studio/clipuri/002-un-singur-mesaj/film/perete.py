"""Peretele de filmări nepostate: o planșă cu 90 de decupaje din clipuri pe fiecare cadru al filmului.  perete.py [CADRE] [CADRELE_CURĂȚATE]"""
import cv2,glob,os,random,sys,json,numpy as np
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1); S='../surse/'; C,R,w,h=9,10,216,384; N=int(sys.argv[1]) if len(sys.argv)>1 else 104; random.seed(23)
# din fiecare clip doar încadrările în care se înțelege ce se întâmplă: (centru pe orizontală, mărire, momente 0..1)
B={'1294':[(.33,1,(.12,.6))],'2211':[(.31,1,(.1,.5)),(.36,1.15,(.75,))],'2358':[(.41,1,(.1,.6)),(.57,1.35,(.35,.8))],'2934':[(.36,1,(.1,.6)),(.52,1.35,(.35,.85))],'3845':[(.41,1,(.12,.3)),(.45,1.05,(.6,.9))],'3993':[(.44,1,(.1,.6)),(.55,1.4,(.35,.85))],'4258':[(.41,1,(.1,.5)),(.55,1.2,(.3,.8))],'5730':[(.44,1,(.3,.7))],'7194':[(.46,1,(.1,.6)),(.6,1.3,(.35,))],'8854':[(.55,1,(.93,))],'902':[(.41,1,(.1,.5)),(.55,1.35,(.3,.8))],'9584':[(.52,1.35,(.15,.6)),(.57,1.5,(.4,.85))],
'p-decorating-cup':[(.47,1.2,(.5,.75)),(.52,1.4,(.3,.6))],'p-drilling-nails':[(.41,1,(.1,.5)),(.55,1.3,(.3,))],'p-flower-shop-3s':[(.4,1,(.1,.6)),(.57,1.35,(.3,.8)),(.62,1.5,(.5,))],'p-making-a-pink-':[(.41,1,(.1,.5)),(.55,1.35,(.3,.8))],'p-mechanic-worki':[(.41,1,(.1,)),(.62,1.4,(.6,))],'p-onion-on-a-ham':[(.52,1.4,(.1,.35,.6)),(.6,1.6,(.85,))],'p-putting-nail-p':[(.55,1.35,(.2,.7)),(.6,1.5,(.45,))],'p-slow-motion-ch':[(.41,1,(.1,.5)),(.46,1.12,(.8,))],'p-thai-berry-ice':[(.41,1,(.1,.6)),(.55,1.35,(.3,.8))],'p-woman-making-p':[(.5,1.2,(.2,.6)),(.56,1.45,(.4,.85))],'p-woman-sees-bea':[(.41,1,(.1,.4)),(.5,1.15,(.6,.8))]}
def secv(a):
    f,t,x,z=a[:4]
    if os.path.isdir(f):                           # cadre gata curățate și încadrate (curata.py)
        L=sorted(glob.glob(f+'/*.jpg')); L=(L+L[-2::-1])*3; return [cv2.imencode('.jpg',cv2.resize(cv2.imread(p),(w,h),interpolation=cv2.INTER_AREA),[1,92])[1] for p in L[:N]]
    c=cv2.VideoCapture(f); fps=c.get(5); c.set(1,round(t*fps)); O=[]; k=-1; im=None; T=[]
    if len(a)>4:                                   # du-te-vino între două momente, ca mișcarea bună să fie mereu pe ecran
        while len(T)<round((a[4]-t)*fps): T.append(c.read()[1])
    for n in range(N):
        j=int(n*fps/30)
        if T: p=j%(2*len(T)-2); im=T[p if p<len(T) else 2*len(T)-2-p]
        while not T and k<j:
            ok,q=c.read()
            if ok: im=q
            k+=1
        H,W=im.shape[:2]; hh=H/z; ww=hh*9/16; cx=min(max(x*W,ww/2),W-ww/2); cy=hh/2 if '3912' in f else H/2; y0,x0=int(cy-hh/2),int(cx-ww/2); O.append(cv2.imencode('.jpg',cv2.resize(im[y0:y0+int(hh),x0:x0+int(ww)],(w,h),interpolation=cv2.INTER_AREA),[1,92])[1])
    return O
if __name__=='__main__':
    P=[]
    for n,L in B.items():
        c=cv2.VideoCapture(S+n+'.mp4'); d=c.get(7)/c.get(5); assert d>0,n
        for x,z,M in L: P+=[(S+n+'.mp4',max(0,(d-N/30-.15)*m),x,z) for m in M]
    A={(4,4):(sys.argv[2] if len(sys.argv)>2 else '../magazin/.lucru/inainte',0,.49,1),(4,3):(S+'3912.mp4',1.55,.45,1.2,2.35),(5,4):('../surse_curate/2639.mp4',5.5,.53,1,6.7),(4,5):(S+'5806.mp4',5.2,.5,1)}; ales=[list(k) for k in A]; print(len(P),'decupaje din',len(B),'clipuri')
    fam=lambda f:'om' if any(k in f for k in ('inainte','3912','2639','5806','3845','4258','8854','1294')) else f
    # celulele din mijloc se aleg primele: acolo se uită omul; aceeași filmare nu stă lângă ea însăși, nici același om
    Q=list(P); random.shuffle(Q); G=dict(A); K0=sorted([(c,r) for c in range(C) for r in range(R) if (c,r) not in A],key=lambda k:(k[0]-4)**2+(k[1]-4)**2)
    for c,r in K0:
        if not Q: Q=[(f,t*.8+.5,x+.03,z*1.1) for f,t,x,z in P]; random.shuffle(Q)
        ap=[(abs(a-c)+abs(b-r),g) for (a,b),g in G.items()]; cost=lambda q:sum((6 if fam(q[0])==fam(g[0]) else 0)/max(1,d)**2 for d,g in ap)
        i=min(range(len(Q)),key=lambda i:cost(Q[i])+random.random()*.05); G[(c,r)]=Q.pop(i)
    K=sorted(G); os.makedirs('perete',exist_ok=True)
    with ProcessPoolExecutor(4) as ex: V=dict(zip(K,ex.map(secv,[G[k] for k in K])))
    for n in range(N):
        im=np.zeros((R*h,C*w,3),np.uint8)
        for (c,r),v in V.items(): im[r*h:r*h+h,c*w:c*w+w]=cv2.imdecode(v[n],1)
        cv2.imwrite(f'perete/{n+1:04d}.jpg',im,[1,88])
    json.dump(dict(c=C,r=R,w=w,h=h,n=N,ales=ales),open('perete/perete.json','w')); print(len(K),'celule,',N,'cadre; clipuri diferite:',len({g[0] for g in G.values()}))
