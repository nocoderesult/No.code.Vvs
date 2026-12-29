"""decupeaza.py NUME primul ultimul [pas]  → lucru/NUME_m.npy (mască uint8, la mărimea cadrelor)"""
import os
BAZA = os.path.dirname(os.path.abspath(os.environ["LUCRU"])) + "/"  # aici stau filme/, lucru/, sam/ și probe/
import sys,time,numpy as np,cv2,onnxruntime as ort
S = BAZA
nume,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); pas=int(sys.argv[4]) if len(sys.argv)>4 else 1
o=ort.SessionOptions(); o.intra_op_num_threads=4; o.enable_cpu_mem_arena=False; o.enable_mem_pattern=False; o.log_severity_level=3
s=ort.InferenceSession(S+'sam/birefnet_lite.onnx',o,providers=['CPUExecutionProvider']); inn=s.get_inputs()[0]; print(inn.name,inn.shape,inn.type,flush=True)
m=np.load(S+f'lucru/{nume}.npy',mmap_mode='r'); n,h,w=m.shape[:3]
try: out=np.lib.format.open_memmap(S+f'lucru/{nume}_m.npy','r+')
except FileNotFoundError: out=np.lib.format.open_memmap(S+f'lucru/{nume}_m.npy','w+',np.uint8,(n,h,w))
for i in range(a,b+1,pas):
    t=time.time(); x=cv2.resize(m[i],(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255; x=(x-[.485,.456,.406])/[.229,.224,.225]
    y=s.run(None,{inn.name:x.transpose(2,0,1)[None].astype(np.float32)})[-1].squeeze(); y=1/(1+np.exp(-y)) if y.min()<-.01 or y.max()>1.01 else y
    out[i]=np.clip(cv2.resize(y.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*255,0,255).astype(np.uint8); out.flush(); print(i,round(time.time()-t,1),flush=True)
