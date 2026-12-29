"""extrage.py NUME SURSA filtru start nr  → lucru/NUME.npy (cadre BGR uint8)"""
import os
BAZA = os.path.dirname(os.path.abspath(os.environ["LUCRU"])) + "/"  # aici stau filme/, lucru/, sam/ și probe/
import subprocess,sys,numpy as np,re
S = BAZA
def una(nume,sursa,vf,start,nr,w,h):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',S+f'filme/{sursa}.mp4','-vf',f"select='between(n,{start},{start+nr-1})',{vf},scale={w}:{h}:flags=lanczos",'-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    m=np.lib.format.open_memmap(S+f'lucru/{nume}.npy','w+',np.uint8,(nr,h,w,3)); k=0
    while k<nr:
        b=p.stdout.read(w*h*3)
        if len(b)<w*h*3: break
        m[k]=np.frombuffer(b,np.uint8).reshape(h,w,3); k+=1
    p.kill(); m.flush(); print(nume,k,'din',nr,flush=True)
if __name__=='__main__': a=sys.argv; una(a[1],a[2],a[3],*map(int,a[4:8]))
