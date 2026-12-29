"""extrage_lista.py NUME SURSA latime inaltime n1,n2,...   (ultimul argument poate fi și un fișier json cu listă)"""
import os
BAZA = os.path.dirname(os.path.abspath(os.environ["LUCRU"])) + "/"  # aici stau filme/, lucru/, sam/ și probe/
import subprocess,sys,numpy as np,json
S = BAZA
nume,src,w,h,l=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
l=json.load(open(l)) if l.endswith('.json') else [int(x) for x in l.split(',')]
a,b=min(l),max(l); vf=sys.argv[6] if len(sys.argv)>6 else 'null'
sel='+'.join(f'eq(n\\,{x})' for x in l) if len(l)<60 else f'between(n\\,{a}\\,{b})'
p=subprocess.Popen(['ffmpeg','-v','error','-i',S+f'filme/{src}.mp4','-vf',f"select='{sel}',{vf},scale={w}:{h}:flags=lanczos",'-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
m=np.lib.format.open_memmap(S+f'lucru/{nume}.npy','w+',np.uint8,(len(l),h,w,3)); k=0; n=a
order=l if len(l)<60 else list(range(a,b+1)); S_=set(l)
for i in order:
    d=p.stdout.read(w*h*3)
    if len(d)<w*h*3: print('gata devreme la',i); break
    if i in S_: m[k]=np.frombuffer(d,np.uint8).reshape(h,w,3); k+=1
p.kill(); m.flush(); print(nume,k,'din',len(l))
