"""culoare.py: din lumină liniară în imagine: negru adânc, auriu plin, luminile nu se ard în alb"""
import numpy as np,cv2,os
os.environ["OPENCV_IO_ENABLE_OPENEXR"]="1"
def exr(f):
    import OpenEXR; p=OpenEXR.File(f).parts[0].channels; k=[a for a in p if a in("RGBA","RGB")] ; return np.asarray(p[k[0]].pixels)[...,:3].astype(np.float32) if k else np.dstack([np.asarray(p[c].pixels) for c in "RGB"]).astype(np.float32)
def ton(x,ex=1.):
    x=np.maximum(x*ex,0); m=x.max(-1,keepdims=True); y=1-np.exp(-m*1.15); r=x/np.maximum(m,1e-6); r=r+(1-r)*np.clip((m-1.2)/9,0,.75); z=y*r; z=np.where(z<=.0031308,z*12.92,1.055*np.maximum(z,1e-9)**(1/2.4)-.055); return z
def grad(x,ex=1.,sat=1.06,contr=1.10):
    z=ton(x,ex); z=np.clip(.5+(z-.5)*contr-.018,0,1); l=(z@np.array([.2126,.7152,.0722],np.float32))[...,None]; z=l+(z-l)*sat; return np.clip(z,0,1)

def chihlimbar(y):
    """parfumul bate spre măsliniu la umbră: galben-verzuiul plin se duce spre chihlimbar"""
    h=cv2.cvtColor(np.clip(y,0,1).astype(np.float32),cv2.COLOR_RGB2HSV); u=lambda v,a,b:(lambda q:q*q*(3-2*q))(np.clip((v-a)/(b-a),0,1)); H,Sa=h[...,0],h[...,1]; w=u(H,39,50)*(1-u(H,80,100))*u(Sa,.38,.62); h[...,0]=H-w*(H-37)*.88; h[...,2]*=1+.05*w
    return cv2.cvtColor(h,cv2.COLOR_HSV2RGB)
