"""Omul, gata de pus în scenă: decupaj fin, haine fără sigle, culoare de reclamă, lumină de contur în culoarea scenei.
om.py SCENA MASURI.json   citește .lucru/brut/SCENA/0001.jpg + .png, scrie .lucru/om/SCENA/0001.webp"""
import sys,os,json,glob,cv2,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from masca import masca,K,bl,morf
cv2.setNumThreads(1); LAT=1500
def sigle(C,a):
    """scrisul subțire și mai deschis decât pânza dispare: rămâne doar materialul"""
    L=C@np.float32([.114,.587,.299]); rg=C[...,2]-C[...,1]; p=((L>120)&(rg>3)&(rg<46)&(C[...,2]-C[...,0]<42)&(a>.97)).astype(np.uint8); p=cv2.morphologyEx(p,cv2.MORPH_OPEN,K(9)); n,l,st,_=cv2.connectedComponentsWithStats(p); ok=st[:,4]>12000; ok[0]=False
    if not ok.any(): return C      # numai pe o bucată mare de pânză; dinții și pielea nu se ating
    p=ok[l].astype(np.uint8); p=(morf(morf(p.astype(np.float32),cv2.MORPH_CLOSE,41),cv2.MORPH_ERODE,13)>.6).astype(np.uint8); D=cv2.GaussianBlur(C,(0,0),1.2); O=morf(D,cv2.MORPH_OPEN,23,2); d=(D-O).min(-1)
    m=((d>5)&(p>0)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,K(9)); n,l,st,_=cv2.connectedComponentsWithStats(m); ok=np.zeros(n,bool); ok[1:]=(st[1:,4]>60)&(st[1:,2]<330)&(st[1:,3]<170); m=cv2.GaussianBlur(cv2.dilate(ok[l].astype(np.float32),K(9)),(0,0),2.2)[...,None]
    return C*(1-m)+cv2.GaussianBlur(O,(0,0),4)*m
SUS,JOS=150,90
def prelungeste(C,a):
    """părul care iese puțin din filmare, sus, se încheie rotund; jos imaginea continuă, ca omul să poată fi ridicat"""
    h,w=a.shape; A=np.zeros((h+SUS+JOS,w),np.float32); D=np.concatenate([C[SUS+12:12:-1],C,C[h-2:h-2-JOS:-1]]); A[SUS:SUS+h]=a; A[SUS+h:]=a[h-2:h-2-JOS:-1]
    r=lambda y:np.flatnonzero(np.diff(np.concatenate([[0],(cv2.GaussianBlur(a[y:y+6].mean(0)[None],(0,0),4)[0]>.5).astype(int),[0]]))).reshape(-1,2); U,V=r(3),r(43); X=np.arange(w); H=np.zeros(w)
    for x0,x1 in U:
        l=x1-x0; v=next(((b,c) for b,c in V if b<(x0+x1)/2<c),None)
        if l<24 or v is None: continue
        dx=(max(6,x0-v[0])+max(6,v[1]-x1))/2; z=min(SUS-24,.3*l,l*40/dx/4); H=np.maximum(H,z*np.clip(1-((X-(x0+x1)/2)/(l/2+1))**2,0,1))
        m=np.median(C[14:60,x0+l//5:x1-l//5].reshape(-1,3),0); k=(np.clip((X-x0+6)/12,0,1)*np.clip((x1+6-X)/12,0,1))[None,:,None]; t=np.clip((SUS+16-np.arange(SUS+16))/16,0,1)[:,None,None]*k; D[:SUS+16]=D[:SUS+16]*(1-t*.6)+m*t*.6
    if H.max()>0: g=cv2.GaussianBlur(np.random.default_rng(3).standard_normal(w)[None],(0,0),3)[0]; H=H+np.clip(H/12,0,1)*g*9; y=np.arange(SUS,0,-1)[:,None]; A[:SUS]=np.clip((H[None]-y)/11+.5,0,1)*(H>1.5); A[SUS:SUS+10]=np.maximum(A[SUS:SUS+10],np.clip(H/4,0,1)[None]*(a[10:11]>.5))
    return D,A
def muta(x,dx,dy): return cv2.warpAffine(x,np.float32([[1,0,dx],[0,1,dy]]),(x.shape[1],x.shape[0]),borderMode=cv2.BORDER_REPLICATE)
def pregateste(I,M,cul,exp=1.06):
    """cul = culoarea scenei, RGB 0..255"""
    a,C,B=masca(I,M); C,a=prelungeste(sigle(C,a),a); bg=np.float32(cul[::-1])/255; g=np.clip(C/255,0,1); L=g@np.float32([.114,.587,.299])
    # părul: marginea semitransparentă ia din culoarea nouă, nu din peretele alb
    pr=np.clip((.55-L)/.2,0,1)*np.clip((.99-a)/.25,0,1); de=np.clip((L-.35)/.15,0,1)*np.clip((.9-a)/.35,0,1)*np.clip((.035-(g[...,2]-g[...,1]))/.02,0,1)*np.clip((.16-(g.max(-1)-g.min(-1)))/.05,0,1); pr=np.maximum(pr,de*.72); neg=np.float32([.075,.062,.07])+bg*.05; g=g*(1-pr[...,None])+(np.minimum(g,.34)*.35+neg*.65)*pr[...,None]
    # culoare: puțin mai cald, umbre adânci, piele luminoasă
    x=g**2.2*exp; x=x*(1+x/6)/(1+x*.5); g=np.clip(x,0,1)**(1/2.2); L=g@np.float32([.114,.587,.299]); g=L[...,None]+(g-L[...,None])*1.14; g=g+(g-bl(g,26))*.2; g=g+(g-cv2.GaussianBlur(g,(0,0),1.4))*.45; g=np.clip(g*np.float32([.975,.995,1.02]),0,1); L=np.clip(g@np.float32([.114,.587,.299]),0,1)
    # lumina de contur vine din stânga sus (aceeași lampă ca la litere), iar din dreapta se întoarce culoarea peretelui
    tx=np.clip(.5+1.3*L,0,1.4); A=np.clip(a,0,1)
    def rim(dx,dy,s1,s2): f=A*np.clip(1-muta(bl(A,s1),dx,dy),0,1); l=A*np.clip(1-muta(bl(A,s2),dx*3,dy*3),0,1); return np.clip(f*1.9,0,1)**1.25*tx+l*tx*.38
    s=rim(9,8,6,30)[...,None]*(np.float32([.84,.93,1.])*.62+bg*.2); d=rim(-9,3,7,36)[...,None]*(bg*.95+.05); g=1-(1-g)*(1-np.clip(s*.5,0,1))*(1-np.clip(d*.62,0,1))
    jos=np.linspace(0,1,g.shape[0],dtype=np.float32)[:,None,None]; g=g*(1-.1*jos)+bg*.05*jos
    return np.clip(g,0,1),A
def cadru(x):
    p,o,m=x; I=cv2.imread(p).astype(np.float32); M=cv2.imread(p[:-3]+'png',0); g,a=pregateste(I,M,m['cul'],m.get('exp',1.06)); h,w=a.shape; s=m['sc']; cx=m['urma'][int(os.path.basename(p)[:-4])-1] if 'urma' in m else m['cx']; q=np.dstack([g*a[...,None],a]).astype(np.float32)
    T=np.float32([[s,0,LAT/2-cx*s],[0,s,0]]); q=cv2.warpAffine(q,T,(LAT,int(round(h*s))-1),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA); al=np.clip(q[...,3:],0,1); c=np.clip(q[...,:3]/np.maximum(al,1e-3),0,1); c=np.where(al<.004,0,c); Image.fromarray((np.dstack([c[...,::-1],al])*255+.5).astype(np.uint8)).save(o,'WEBP',quality=92,method=1); return p
if __name__=='__main__':
    n,m=sys.argv[1],json.load(open(sys.argv[2])); m=m[n]; os.makedirs(f'.lucru/om/{n}',exist_ok=True); P=sorted(glob.glob(f'.lucru/brut/{n}/*.jpg')); P=P[::int(os.environ.get('PAS','1'))]
    with ProcessPoolExecutor(int(os.environ.get('PROCESE','4'))) as ex: r=list(ex.map(cadru,[(p,f'.lucru/om/{n}/'+os.path.basename(p)[:-3]+'webp',m) for p in P]))
    print(n,len(r),'cadre')
