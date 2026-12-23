"""Decupează omul, local, cu RobustVideoMatting.  decupeaza.py CLIP DE_LA SECUNDE SCENA [VITEZA]"""
import sys,os,json,numpy as np,cv2,onnxruntime as o
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fluid import citeste,flux,intre
cv2.setNumThreads(1); f,a,d,n=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; vit=float(sys.argv[5]) if len(sys.argv)>5 else 1.; O=f'.lucru/brut/{n}'; os.makedirs(O,exist_ok=True); so=o.SessionOptions(); so.intra_op_num_threads=1
s=o.InferenceSession(json.load(open(os.path.dirname(os.path.abspath(__file__))+'/cale.json'))['rvm'],so,providers=['CPUExecutionProvider']); fps=cv2.VideoCapture(f).get(5); G=citeste(f,round(a*fps),int(d*vit*fps)+3); F=[]; fl=(-1,None)
for i in range(round(d*30)+1):   # filmarea are 24 de cadre pe secundă, reclama 30: cadrele din mijloc se construiesc din mișcare
    p=i/30*vit*fps; j=int(p); k=p-j
    if j+1>=len(G): break
    if .04<=k<=.96 and fl[0]!=j: fl=(j,flux(G[j],G[j+1]))
    F.append(intre(G[j],G[j+1],k,fl[1]))
r=[np.zeros((1,1,1,1),np.float32)]*4; D=np.array([.4],np.float32); K=[*range(min(30,len(F)-1),0,-1),*range(len(F))]
for k,i in enumerate(K):   # prima secundă se dă întâi înapoi: modelul trebuie să vadă o vreme un obiect ținut în mână ca să-l lase plin
    _,p,*r=s.run(None,{'src':F[i][...,::-1].astype(np.float32).transpose(2,0,1)[None]/255,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':D})
    if k>=len(K)-len(F): cv2.imwrite(f'{O}/{i+1:04d}.jpg',F[i],[1,97]); cv2.imwrite(f'{O}/{i+1:04d}.png',(p[0,0]*255+.5).astype(np.uint8),[16,1])
