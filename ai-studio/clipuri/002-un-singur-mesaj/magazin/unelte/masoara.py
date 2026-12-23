"""Unde stă omul în fiecare filmare, cât de luminat e și cât îl măresc.  masoara.py '[["s0","litere",[r,g,b]],…]'"""
import sys,json,cv2,numpy as np,glob,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from om import SUS,JOS
O={}
for n,fel,cul in json.loads(sys.argv[1]):
    P=sorted(glob.glob(f'.lucru/brut/{n}/*.png')); c=[]; sus=[]; piele=[]
    for i,p in enumerate(P):
        M=cv2.imread(p,0); q=M[::4,::4]; ys,xs=np.where(q>140); s=np.percentile(ys,.5); c.append(np.median(xs[ys<s+130])*4); sus.append(s*4)
        if i%8==0: I=cv2.imread(p[:-3]+'jpg')[::2,::2].astype(np.float32)/255; L=(I**2.2)@np.float32([.114,.587,.299]); z=(M[::2,::2]>240)&(I[...,2]-I[...,0]>.09)&(L>.02); piele+=[float(np.median(L[z]))] if z.sum()>600 else []
    h=M.shape[0]; c=np.array(c); w=np.exp(-np.linspace(-2.6,2.6,61)**2/2); w/=w.sum(); u=np.convolve(np.pad(c,40,mode='edge'),w,'same')[40:-40]; s=float(np.percentile(sus,25)); tinta={'litere':694,'inel':640,'poze':690,'buton':742}[fel]; urc=70 if fel=='buton' else 0
    sc=float(np.clip((1920+urc-tinta)/(h-s),1.0,1.5)); O[n]=dict(cul=cul,sc=round(sc,3),urma=[round(float(x),1) for x in u*.8+c.mean()*.2],exp=round(float(np.clip((.092/np.median(piele))**.9,.95,2)),2) if piele else 1.06,h=int(round((h+SUS+JOS)*sc))-1,sus=round(urc-JOS*sc,1),cap=round(1920+urc-(h-s)*sc),cadre=len(P),fps=30)
json.dump(O,open('.lucru/masuri.json','w')); print({n:(O[n]['sc'],O[n]['cap'],O[n]['exp'],O[n]['cadre']) for n in O})
