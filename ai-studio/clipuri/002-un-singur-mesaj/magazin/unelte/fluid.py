"""Cadre noi între cele filmate (23,976 pe secundă → 30, și la nevoie încetinit), din mișcarea fiecărui pixel."""
import cv2,numpy as np
def citeste(f,de,cate):
    c=cv2.VideoCapture(f); c.set(1,max(0,de)); F=[]
    while len(F)<cate:
        ok,im=c.read()
        if not ok: break
        F.append(im)
    return F
def flux(a,b,q=2):
    g=[cv2.GaussianBlur(cv2.cvtColor(cv2.resize(x,None,fx=1/q,fy=1/q,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY),(0,0),.8) for x in (a,b)]; d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); d.setPatchSize(12); d.setPatchStride(4); d.setGradientDescentIterations(25); d.setVariationalRefinementIterations(5)
    return [cv2.resize(d.calc(u,v,None),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)*q for u,v in ((g[0],g[1]),(g[1],g[0]))]
def intre(a,b,k,fl):
    if k<.04: return a
    if k>.96: return b
    h,w=a.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); ab,ba=fl
    # mișcarea până la momentul k, citită din ambele capete
    f0=-(1-k)*k*ab+k*k*ba; f1=(1-k)*(1-k)*ab-k*(1-k)*ba
    A=cv2.remap(a,X+f0[...,0],Y+f0[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); B=cv2.remap(b,X+f1[...,0],Y+f1[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    # unde cele două capete nu se potrivesc (o mână acoperă ceva), rămâne cadrul cel mai apropiat
    e=cv2.GaussianBlur(np.abs(A-B).max(-1),(0,0),2.5); c=np.clip((e-14)/22,0,1)[...,None]; ap=A if k<.5 else B; m=A*(1-k)+B*k
    return np.clip(m*(1-c)+ap*c,0,255).astype(np.uint8)
