"""felii.py → imaginile 2–5: reclama pe meserie, poza de la care a plecat și ce e real / ce e creat"""
import sys; sys.argv=["x"]
from hibrid import *
D=[("cafea","CEAȘCA","SPUMA",190),("frizer","MAȘINA DE TUNS","PĂRUL",190),("masina","MAȘINA","PRAFUL",190),("sala","DISCUL","CRETA",190)]
BR={"cafea":(FOTO+"cafea_mare.jpg",(.0,.17,1.0,.83)),"frizer":(FOTO+"frizer_mare.jpg",(.14,.18,.60,.96)),"masina":(FOTO+"suv_mare.jpg",(.10,.33,.90,.87)),"sala":(FOTO+"disc_mare.jpg","disc")}
def felie(n,k):
    nume,real,creat,y0=D[k]; A=lin(cv2.imread(NOI+nume+".png"))[y0:y0+FH]; y=np.arange(FH,dtype=np.float32)[:,None,None]; A=A*(1-ss(y,960,1175 if nume!="sala" else 1150))
    def rand(im,text,x,cy,lh=None,w=None,lat=100,gros=900,col=CREM):
        p,l,q=cuv(text,w,lh,lat=lat,gros=gros); a=pune(p,x,cy,None,FW,FH); return mix(im*(1-.6*np.clip(bl(a,16)*1.2,0,1))[...,None],np.float32(col),a),l,q
    # poza adevărată, ca o fotografie pusă pe masă
    f,z=BR[nume]; B=cv2.imread(f); hh,ww=B.shape[:2]
    if z=="disc": z=None; k0=ww/1600; B=B[int(127*k0):int(895*k0),int(716*k0):int(1316*k0)]
    if nume=="masina":  # numărul adevărat al mașinii nu se vede
        p0,p1=(int(.385*ww),int(.655*hh)),(int(.625*ww),int(.715*hh)); q=B[p0[1]:p1[1],p0[0]:p1[0]]; B[p0[1]:p1[1],p0[0]:p1[0]]=cv2.GaussianBlur(q,(0,0),60)
    if z: B=B[int(z[1]*hh):int(z[3]*hh),int(z[0]*ww):int(z[2]*ww)]
    pw,ph=250,320; s=max(pw/B.shape[1],ph/B.shape[0]); B=cv2.resize(B,None,fx=s*2,fy=s*2,interpolation=cv2.INTER_AREA); a,b=B.shape[:2]; B=B[(a-2*ph)//2:(a-2*ph)//2+2*ph,(b-2*pw)//2:(b-2*pw)//2+2*pw]
    m=9*2; C=np.full((2*ph+2*m,2*pw+2*m,3),232,np.uint8); C[m:-m,m:-m]=B; u=np.deg2rad(-4.5); c_,s_=np.cos(u)/2,np.sin(u)/2; cx,cy=196,1212; M=np.float32([[c_,-s_,cx-c_*C.shape[1]/2+s_*C.shape[0]/2],[s_,c_,cy-s_*C.shape[1]/2-c_*C.shape[0]/2]])
    P=lin(cv2.warpAffine(C,M,(FW,FH),flags=cv2.INTER_AREA)); al=cv2.warpAffine(np.ones(C.shape[:2],np.float32),M,(FW,FH),flags=cv2.INTER_AREA); A=A*(1-.75*np.roll(bl(al,18),(14,8),(0,1)))[...,None]; A=mix(A,P*.92,al)
    AU=np.float32([.74,.57,.32]); x=400; A,_,_=rand(A,"REAL",x,1118,lh=24,gros=700,col=np.float32([.56,.54,.51])); A,_,_=rand(A,real,x,1154,lh=46 if len(real)<10 else 40,lat=100 if len(real)<10 else 82); A,_,_=rand(A,"CREAT",x,1250,lh=24,gros=700,col=np.float32([.52,.40,.23])); A,_,_=rand(A,creat,x,1286,lh=46,col=AU)
    g=np.random.default_rng(5+k).standard_normal((FH,FW,1)).astype(np.float32); A=A+g*.004*np.sqrt(np.clip(A,0,None)+.0015); cv2.imwrite(f"{k+2}.png",ecr(A)); cv2.imwrite(f"{k+2}.jpg",ecr(A),[1,94])
def scena():
    """ultima imagine: locul gol, unde vine ce vinzi tu"""
    w,hh=FW*K,FH*K; P=cv2.imread(HF+"12915481_mare.jpg"); s=1440*K/P.shape[0]*1.02; F=lin(cv2.warpAffine(P,np.float32([[s,0,w/2-s*P.shape[1]*.505],[0,s,(985)*K-s*P.shape[0]*.645]]),(w,hh),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)); x=np.arange(w,dtype=np.float32)[None]/K; y=Yk/K; lum=F.mean(2)
    L=np.exp(-(((x-540)/330)**2+((y-900)/120)**2)); con=np.exp(-((x-540)/(60+np.clip(y,0,900)*.27))**4)*ss(y,-200,300)*(1-ss(y,860,960)); F=lum[...,None]*np.float32([1.0,.90,.74])*(.045+5.2*L+.9*np.exp(-(((x-540)/420)**2+((y-1010)/110)**2)))[...,None]; nor=1+.16*fbm(260*K,4,7,.55,w,hh); F=F+(con*nor*.020*(1-.35*ss(y,100,850)))[...,None]*np.float32([1.0,.82,.56]); F=F*(1-ss(y,1120,1250))[...,None]
    q,l,_=cuv("CE VINZI?",930*K,300*K,lat=66,gros=520,sp=.05); m=pune(q,(w-l)/2,262*K,None,w,hh); C,A=aur2(m,w); F=F*(1-.75*np.roll(bl(m,12*K),(10*K,0),(0,1)))[...,None]; F=mix(F,C,A); I=cv2.resize(F.astype(np.float32),(FW,FH),interpolation=cv2.INTER_AREA)
    def rand(im,text,cy,lh,lat=100,gros=900,col=CREM): p,l,_=cuv(text,None,lh,lat=lat,gros=gros); a=pune(p,(FW-l)/2,cy,None,FW,FH); return mix(im*(1-.6*np.clip(bl(a,16)*1.2,0,1))[...,None],np.float32(col),a)
    I=rand(I,"TU",150,62); I=rand(I,"SCRIE-NE ÎN COMENTARII.",1262,40); I=rand(I,"ÎȚI ARĂTĂM CUM AR ÎNCEPE RECLAMA TA.",1336,27,gros=800,col=np.float32([.74,.57,.32])); g=np.random.default_rng(11).standard_normal((FH,FW,1)).astype(np.float32); I=I+g*.005*np.sqrt(np.clip(I,0,None)+.0015); cv2.imwrite("6.png",ecr(I)); cv2.imwrite("6.jpg",ecr(I),[1,94])
def aur2(m,w):
    import hibrid as Q; a,b=Q.LY,Q.LH; Q.LY,Q.LH=262,300; o=aur(m,w,9,3); Q.LY,Q.LH=a,b; return o
if __name__=="__main__":
    scena()
    for k in range(4): felie(D[k][0],k)
R=[cv2.resize(cv2.imread(f"{k}.png"),(540,720),interpolation=cv2.INTER_AREA) for k in range(1,7)]; cv2.imwrite("toate.jpg",np.hstack(R),[1,88]); t=cv2.imread("1.png"); cv2.imwrite("mic.png",np.hstack([cv2.copyMakeBorder(cv2.resize(t,(w,w*4//3),interpolation=cv2.INTER_AREA),0,400-w*4//3,10,10,0) for w in (130,200,300)]))
