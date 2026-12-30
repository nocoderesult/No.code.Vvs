"""masca.py SEG i0 i1 k n: decupează oamenii din filmare, ca literele să treacă prin spatele lor"""
import sys,os,cv2,numpy as np,onnxruntime as o
P=os.environ.get("ATELIER",os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"); n,a,b,k,m=sys.argv[1],*map(int,sys.argv[2:6]); os.makedirs(P+f"masti/{n}",exist_ok=True)
so=o.SessionOptions(); so.intra_op_num_threads=int(os.environ.get("TH","3")); so.enable_cpu_mem_arena=False; so.enable_mem_pattern=False; s=o.InferenceSession(P+"../005/modele/decupaj.onnx",so); M=np.array([.485,.456,.406],np.float32); S=np.array([.229,.224,.225],np.float32); c=cv2.VideoCapture(P+f"seg/{n}.mp4")
for i in range(a,b):
    if i%m!=k: continue
    f=P+f"masti/{n}/{i:04d}.png"
    if os.path.exists(f): continue
    c.set(1,i); ok,x=c.read()
    if not ok: break
    y=cv2.resize(x,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255; r=s.run(None,{"input_image":((y-M)/S).transpose(2,0,1)[None]})[0][0,0]; r=1/(1+np.exp(-r)) if r.min()<-.01 or r.max()>1.01 else r; cv2.imwrite(f,(r.clip(0,1)*255).astype(np.uint8)); print(n,i,flush=True)
