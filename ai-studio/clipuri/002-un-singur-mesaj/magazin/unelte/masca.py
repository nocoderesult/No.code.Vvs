"""Mască fină pe perete luminos: peretele gol se estimează, iar părul și pielea se citesc din cât îl întunecă."""
import cv2,numpy as np
K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def bl(x,s,q=4):
    if s<5: return cv2.GaussianBlur(x,(0,0),s)
    h,w=x.shape[:2]; y=cv2.resize(x,(w//q,h//q),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(y,(0,0),s/q),(w,h),interpolation=cv2.INTER_LINEAR)
def morf(x,op,n,q=4):
    # nucleele mari se aplică pe imaginea micșorată: același rezultat, de zece ori mai repede
    h,w=x.shape[:2]; y=cv2.resize(x,(w//q,h//q),interpolation=cv2.INTER_AREA); y=cv2.morphologyEx(y,op,K(max(3,int(round(n/q))|1))); return cv2.resize(y,(w,h),interpolation=cv2.INTER_LINEAR)
def perete(I,M):
    h,w=M.shape; s=8; i=cv2.resize(I,(w//s,h//s),interpolation=cv2.INTER_AREA); m=cv2.dilate(cv2.resize(M,(w//s,h//s),interpolation=cv2.INTER_AREA),K(9)); Y,X=np.mgrid[0:h//s,0:w//s].astype(np.float32); x=X/(w//s)*2-1; y=Y/(h//s)*2-1
    V=np.stack([x**a*y**b for a in range(4) for b in range(4-a)],-1); L=i.mean(-1); ok=(m<6)&(L>np.percentile(L[m<6],3)-14); A=V[ok]; B=np.zeros_like(i)
    for c in range(3):
        v=i[...,c][ok]; k,*_=np.linalg.lstsq(A,v,rcond=None); r=v-A@k; q=np.abs(r)<2.5*r.std()+1e-6; k,*_=np.linalg.lstsq(A[q],v[q],rcond=None); B[...,c]=V@k
    g=ok.astype(np.float32); W=cv2.GaussianBlur(g,(0,0),7)+1e-4; d=cv2.GaussianBlur((i-B)*g[...,None],(0,0),7)/W[...,None]; B=B+np.clip(d,-20,10)*np.clip(W*6,0,1)[...,None]
    return cv2.resize(B,(w,h),interpolation=cv2.INTER_CUBIC)
def masca(I,M):
    """I = cadrul BGR float 0..255, M = masca brută uint8. Întoarce alfa și culoarea fără perete."""
    B=perete(I,M); m=M.astype(np.float32)/255; df=B-I; D=df@np.float32([.5,.3,.2]); D=np.maximum(D,0); mx=I.max(-1); sat=mx-I.min(-1); L=I@np.float32([.114,.587,.299])
    roz=(I[...,2]-I[...,1])-(B[...,2]-B[...,1]); e=np.clip(np.maximum((np.abs(df).max(-1)-5)/11,(roz-4)/7),0,1); e=np.maximum(cv2.GaussianBlur(e,(0,0),1.6),cv2.GaussianBlur((e>.6).astype(np.float32),(0,0),3))
    # tot ce atinge omul și întunecă peretele e al lui, chiar dacă modelul a pierdut o mână mișcată
    q=4; j=cv2.resize(((D>34)|(m>.6)).astype(np.uint8),(M.shape[1]//q,M.shape[0]//q),interpolation=cv2.INTER_AREA); n,l=cv2.connectedComponents(cv2.morphologyEx(j,cv2.MORPH_CLOSE,K(5))); mm=cv2.resize(M,(l.shape[1],l.shape[0]),interpolation=cv2.INTER_AREA)>150; c=np.bincount(l.ravel(),mm.ravel(),n); c[0]=0; tot=(c>60)[l].astype(np.uint8); aprop=np.clip(cv2.resize(cv2.GaussianBlur(cv2.dilate(tot,K(9)).astype(np.float32),(0,0),3),(M.shape[1],M.shape[0]))*1.6,0,1)
    Fd=bl(morf(cv2.GaussianBlur(D,(0,0),1.5),cv2.MORPH_DILATE,23,2),8); key=np.clip((D/np.maximum(Fd,70)-.05)/.72,0,1)*aprop
    negru=((L<66)&(sat<44)).astype(np.float32); zp=np.clip(bl(negru,14)*7,0,1); lum=np.clip((L-150)/40,0,1)*np.clip((I[...,2]-I[...,1]-9)/8,0,1); zp=zp*(1-np.clip(bl(lum,6)*1.5,0,1))
    maro=np.clip((I[...,2]-I[...,0]-(B[...,2]-B[...,0])-6)/16,0,1)*np.clip((D-12)/26,0,1)*(1-np.clip(bl(lum,3)*1.2,0,1)*.0); plin=(m*np.maximum(e,.0)>.88).astype(np.uint8); plin=(morf(plin.astype(np.float32),cv2.MORPH_CLOSE,15,2)>.5).astype(np.uint8); miez=bl(morf(plin.astype(np.float32),cv2.MORPH_ERODE,33),5)
    me=m*np.maximum(e,cv2.GaussianBlur(cv2.erode(plin,K(9)).astype(np.float32),(0,0),2)); a=(1-zp)*np.maximum(me,key*maro)+zp*np.maximum(key,miez); mare=morf(((m>.9)&(D<70)).astype(np.float32),cv2.MORPH_OPEN,15,2); mare=cv2.GaussianBlur(cv2.dilate((mare>.5).astype(np.uint8),K(7)).astype(np.float32),(0,0),1.5); a=np.clip(np.maximum(np.maximum(a,miez),mare*m),0,1)   # aparatul foto alb: mare și sigur, deci plin
    # vârfurile de păr mișcate abia întunecă peretele: acolo rămâne doar cât întunecă, nu peretele alb
    ne=np.clip((L-112)/25,0,1)*np.clip((6-roz)/4,0,1)*np.clip((.93-m)/.08,0,1)*np.clip((40-sat)/10,0,1); a=a*(1-ne)+np.minimum(a,np.clip(D/66,0,1))*ne
    # ce e deschis la culoare dar închis de jur împrejur de om (dinți, ochelari, aparat) rămâne plin; golul dintre braț și corp nu
    q=2; g=cv2.resize(a,(a.shape[1]//q,a.shape[0]//q),interpolation=cv2.INTER_AREA); mq=cv2.resize(m,(g.shape[1],g.shape[0]),interpolation=cv2.INTER_AREA); n,l,st,_=cv2.connectedComponentsWithStats((g<.93).astype(np.uint8)); h_,w_=g.shape; med=np.bincount(l.ravel(),mq.ravel(),n)/np.maximum(np.bincount(l.ravel(),minlength=n),1); ok=(med>.8)&(st[:,0]>1)&(st[:,1]>1)&(st[:,0]+st[:,2]<w_-1)&(st[:,1]+st[:,3]<h_-1)&(st[:,4]<26000); ok[0]=False
    if ok.any(): u=cv2.dilate(ok[l].astype(np.uint8),K(5)).astype(np.float32); u=cv2.resize(cv2.GaussianBlur(u,(0,0),1),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR); a=np.maximum(a,u*m)
    # un obiect deschis la culoare ținut în mână (aparatul foto alb pe perete alb) e plin, chiar dacă modelul ezită
    q=2; w2,h2=I.shape[1]//q,I.shape[0]//q; mq=cv2.resize(m,(w2,h2),interpolation=cv2.INTER_AREA); Lq=cv2.GaussianBlur(cv2.resize(L,(w2,h2),interpolation=cv2.INTER_AREA),(0,0),3); o=cv2.morphologyEx((mq>.36).astype(np.uint8),cv2.MORPH_OPEN,K(15)); o=cv2.morphologyEx(o&(Lq>122).astype(np.uint8),cv2.MORPH_OPEN,K(5)); n,l,st,_=cv2.connectedComponentsWithStats(o); ok=(st[:,4]>500)&(np.bincount(l.ravel(),mq.ravel(),n)/st[:,4]>.85); ok[0]=False      # nu și peretele dintre vârfurile de păr
    if ok.any(): u=cv2.dilate(ok[l].astype(np.uint8),K(5)).astype(np.float32); u=cv2.resize(cv2.GaussianBlur(u,(0,0),1),(m.shape[1],m.shape[0]),interpolation=cv2.INTER_LINEAR); a=np.maximum(a,u*np.clip((m-.2)/.25,0,1))
    a3=a[...,None]; C=np.clip((I-(1-a3)*B)/np.maximum(a3,.1),0,255); return a,C,B
if __name__=='__main__':
    import sys,time
    R=[]
    for p in sys.argv[2:]:
        I=cv2.imread(p+'.jpg').astype(np.float32); M=cv2.imread(p+'.png',0); t=time.time(); a,C,B=masca(I,M); t=time.time()-t; f=np.float32([28,58,240]) if len(R)%2==0 else np.float32([255,60,30]); o=C*a[...,None]+f*(1-a[...,None]); R.append(np.hstack([o,np.repeat(a[...,None]*255,3,-1)]))
    print(round(t,2),'s'); S=np.vstack(R).astype(np.uint8); cv2.imwrite(sys.argv[1],cv2.resize(S,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),[1,90])
