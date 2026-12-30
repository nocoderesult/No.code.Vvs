"""comp.py: compunerea: fundal adevărat (neclar), randarea cu părul, filmarea pusă pe ecran, lumina și culoarea"""
import cv2,numpy as np,OpenEXR
def lin(x): x=x.astype(np.float32)/255.; return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4).astype(np.float32)
def srgb(x): x=np.clip(x,0,None); return np.where(x<=.0031308,x*12.92,1.055*np.power(np.maximum(x,1e-8),1/2.4)-.055)
def exr(f):
    p=OpenEXR.File(f).parts; O={}
    for q in p:
        for k,c in q.channels.items(): O[k.split(".")[-1]]=np.asarray(c.pixels,np.float32)
    if "RGBA" in O: return O["RGBA"],(np.stack([O["U"],O["V"],O["M"]],-1) if "M" in O else None)
    return O["Combined"],O.get("ecran")
def disc(im,r):
    """neclaritate de obiectiv (disc), în lumină liniară"""
    n=int(r)*2+1; y,x=np.mgrid[:n,:n]-int(r); k=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32); return cv2.filter2D(im,-1,k/k.sum(),borderType=cv2.BORDER_REFLECT)
def bl(x,s): return cv2.GaussianBlur(x,(0,0),s)
def ecran(aov,img):
    """img: BGR liniar; aov = (u,v,1)*acoperire (RGB) -> contribuția ecranului și masca"""
    m=aov[...,2]; q=np.maximum(m,1e-4); h,w=img.shape[:2]; u=(aov[...,0]/q*w-.5).astype(np.float32); v=((1-aov[...,1]/q)*h-.5).astype(np.float32); s=cv2.remap(img,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return s*m[...,None],m
def ton(x,exp=1.):
    """curbă de film: umbre dense, lumini moi"""
    x=np.clip(x*exp,0,None); a,b,c,d,e=2.51,.03,2.43,.59,.14; return np.clip((x*(a*x+b))/(x*(c*x+d)+e),0,1)
def pune(sus,jos): a=sus[...,3:]; return sus[...,:3]*1.+jos*(1-a)
def halo(F,prag=.75,t=.10,s=(6,22,64)):
    q=np.maximum(F-prag,0); return F+t*sum(bl(q,k*F.shape[1]/1080) for k in s)
def incadreaza(im,W,H,cx=.5,cy=.5,z=1.):
    """decupaj 'cover' în W×H, cu centrul (cx,cy) și mărirea z; nu iese niciodată din imagine"""
    h,w=im.shape[:2]; s=max(W/w,H/h)*max(z,1.); a,b=W/(2*s)/w,H/(2*s)/h; cx=min(max(cx,a),1-a); cy=min(max(cy,b),1-b)
    if s<.85: im=cv2.GaussianBlur(im,(0,0),.40*(1/s**2-1)**.5)
    M=np.array([[s,0,W/2-cx*w*s],[0,s,H/2-cy*h*s]],np.float32); return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def cadru(f,i):
    c=cv2.VideoCapture(f); c.set(1,i); ok,x=c.read(); return x
