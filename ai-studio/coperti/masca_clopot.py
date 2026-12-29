import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
import numpy as np, cv2, onnxruntime as ort
S=ATELIER + '/'; a=cv2.imread(S+'cei20/foto/clopot_mare.jpg'); c=a[640:3500,560:2333]; h,w=c.shape[:2]
o=ort.SessionOptions(); o.intra_op_num_threads=3; o.enable_cpu_mem_arena=False; o.log_severity_level=3; s=ort.InferenceSession(S+'005/modele/decupaj.onnx',o,providers=['CPUExecutionProvider']); inn=s.get_inputs()[0]
def m(q):
    x=cv2.resize(q,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255; x=(x-[.485,.456,.406])/[.229,.224,.225]; y=s.run(None,{inn.name:x.transpose(2,0,1)[None].astype(np.float32)})[-1].squeeze(); y=1/(1+np.exp(-y)) if y.min()<-.01 or y.max()>1.01 else y; return cv2.resize(y.astype(np.float32),(q.shape[1],q.shape[0]),interpolation=cv2.INTER_CUBIC)
M=m(c); d=c[180:1500]; M2=m(d); N=M.copy(); k=np.clip(np.minimum(np.arange(1320),np.arange(1320)[::-1])/120,0,1)[:,None]; N[180:1500]=M[180:1500]*(1-k)+M2*k
N=np.clip(N,0,1); g=cv2.ximgproc.guidedFilter(c,N,8,60) if hasattr(cv2,'ximgproc') else N; np.save('brut/clopot_m.npy',N.astype(np.float32)); cv2.imwrite('brut/clopot.png',c)
v=(c*N[...,None]+np.float32([40,160,40])*(1-N[...,None])).astype(np.uint8); cv2.imwrite('vezi.jpg',cv2.resize(np.hstack([c,v]),None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA),[1,88]); print(c.shape)
