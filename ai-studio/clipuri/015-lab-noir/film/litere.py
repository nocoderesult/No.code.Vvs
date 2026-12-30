"""litere.py: titlurile. O singură familie, două mărimi, crem pe negru; intră pe bătaie, cuvânt cu cuvânt, de sub o margine"""
import numpy as np,os; from PIL import Image,ImageDraw,ImageFont
A=os.path.dirname(os.path.abspath(__file__))+"/"; CREM=(246,238,218)
def font(m,g=700): return ImageFont.truetype(A+f"instrumentsans{g}.ttf",m)
def lat(t,f,sp): return sum(f.getlength(c) for c in t)+sp*(len(t)-1)-sp*.4*t.count(' ')
def rand_(t,m,g=700,strans=-.035):
    """rânduri centrate -> [(cuvânt, x, y, latime)]"""
    f=font(m,g); sp=strans*m; o=[]; H=m*1.02
    for i,l in enumerate(t.split("\n")):
        x=540-lat(l,f,sp)/2
        for c in l.split(" "): w=lat(c,f,sp); o.append((c,x,i*H,w)); x+=w+f.getlength(" ")+sp*.6
    return o,f,sp
def titlu(im,t,y,m,n,n0,n1,pas=3,g=700,cul=CREM,dur=11,iese=7):
    """im: float 0..1, 1080x1920x3; n0 = prima apariție, n1 = ultimul cadru"""
    if n<n0 or n>=n1: return im
    W,f,sp=rand_(t,m,g); S=2; h,w=im.shape[:2]; k=w/1080
    ov=np.zeros((h,w),np.float32)
    for i,(c,x,dy,lw) in enumerate(W):
        u=np.clip((n-n0-i*pas+1)/dur,0,1); e=1-(1-u)**4; 
        if u<=0: continue
        q=np.clip((n-(n1-iese))/iese,0,1); off=(1-e)*m*1.05-(q**2.4)*m*1.1
        ww,hh=int(lw+m*.4),int(m*1.36); L=Image.new("L",(int(ww*k*S),int(hh*k*S)),0); d=ImageDraw.Draw(L); F=ImageFont.truetype(f.path,m*k*S); xx=m*.14*k*S
        for ch in c: d.text((xx,(m*1.02+off)*k*S),ch,font=F,fill=255,anchor="ls"); xx+=F.getlength(ch)+sp*k*S
        a=np.asarray(L.resize((int(ww*k),int(hh*k)),Image.LANCZOS),np.float32)/255; X=int(round((x-m*.14)*k)); Y=int(round((y+dy)*k)); y0,x0=max(Y,0),max(X,0); y1,x1=min(Y+a.shape[0],h),min(X+a.shape[1],w)
        if y1>y0 and x1>x0: ov[y0:y1,x0:x1]=np.maximum(ov[y0:y1,x0:x1],a[y0-Y:y1-Y,x0-X:x1-X])
    a=ov[...,None]; return im*(1-a)+a*np.array(cul,np.float32)/255
def sigla(im,y,l,a=1.):
    k=im.shape[1]/1080; L=Image.open(A+"logo.png").getchannel("A"); w=int(l*k); L=L.resize((w,int(w*L.height/L.width)),Image.LANCZOS); m=np.asarray(L,np.float32)/255*a; X=int(540*k-w/2); Y=int(y*k); im=im.copy(); s=im[Y:Y+m.shape[0],X:X+w]; im[Y:Y+m.shape[0],X:X+w]=s*(1-m[...,None])+m[...,None]*np.array(CREM,np.float32)/255; return im
