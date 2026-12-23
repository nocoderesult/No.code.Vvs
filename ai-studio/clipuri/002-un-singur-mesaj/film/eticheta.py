"""Șterge numele mărunt de pe aparatul foto din filmarea 3 (dreptul de a folosi mărci nu vine odată cu filmarea). Etichetele se urmăresc din cadru în cadru.
   eticheta.py ORIGINAL.mp4 CURAT.mp4"""
import cv2,os,sys,subprocess,numpy as np
f,o=sys.argv[1:3]; os.makedirs(os.path.dirname(o) or '.',exist_ok=True); c=cv2.VideoCapture(f); fps=c.get(5); F=[]
while True:
    ok,im=c.read()
    if not ok: break
    F.append(im)
REF=round(7.0*fps); X,Y,W,H=778,286,128,152; g=lambda im:cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.2)      # bucata de aparat după care se ține
E=[[(803,416),(869,404),(870,423),(805,433)],[(794,350),(817,346),(818,360),(796,364)],[(786,296),(815,291),(817,307),(788,312)]]      # colțurile celor trei etichete în cadrul de referință
R=g(F[REF])[Y:Y+H,X:X+W]; crit=(3,120,1e-6); A={REF:np.float32([[1,0,X],[0,1,Y]])}
for pas in (1,-1):
    w=A[REF].copy(); v=np.zeros((2,3),np.float32); k=REF+pas
    while 0<=k<len(F):
        im=g(F[k]); bun=None
        for start in (w+v,w):
            try: cc,q=cv2.findTransformECC(R,im,start.copy(),cv2.MOTION_AFFINE,crit,None,3)
            except cv2.error: continue
            if bun is None or cc>bun[0]: bun=(cc,q)
        if bun is None or bun[0]<.7: print('oprit la',round(k/fps,2),None if bun is None else round(bun[0],2)); break
        v=(bun[1]-w); w=bun[1].copy(); A[k]=w.copy(); k+=pas
print('urmărit între',round(min(A)/fps,2),'și',round(max(A)/fps,2),'s'); K=lambda n:cv2.getStructuringElement(2,(n,n))
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{F[0].shape[1]}x{F[0].shape[0]}','-r','24000/1001','-i','-','-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
for k,im in enumerate(F):
    if k in A:
        m=np.zeros(im.shape[:2],np.float32)
        for q in E: P=np.float32(q)-[X,Y]; Q=P@A[k][:,:2].T+A[k][:,2]; cv2.fillConvexPoly(m,np.int32(np.round(Q*16)),1,cv2.LINE_AA,4)
        m=cv2.GaussianBlur(m,(0,0),1.3)[...,None]; y,x=np.where(m[...,0]>.01); s=(slice(max(0,y.min()-20),y.max()+20),slice(max(0,x.min()-20),x.max()+20)); d=im[s].astype(np.float32); n=cv2.GaussianBlur(cv2.morphologyEx(cv2.morphologyEx(d,cv2.MORPH_OPEN,K(9)),cv2.MORPH_ERODE,K(3)),(0,0),2.2); im=im.copy(); im[s]=np.clip(d*(1-m[s])+n*m[s],0,255)
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
