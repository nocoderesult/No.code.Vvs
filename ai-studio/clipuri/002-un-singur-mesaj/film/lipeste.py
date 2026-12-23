"""Face media pozițiilor salvate pentru cadrele cu mișcare rapidă: 00123_0…4.jpg → 00123.jpg"""
import sys,glob,os,re,cv2,numpy as np
from concurrent.futures import ProcessPoolExecutor
d=sys.argv[1]; G={}
for f in glob.glob(d+'/*_??.jpg'): G.setdefault(re.sub(r'_\d\d\.jpg$','',f),[]).append(f)
def un(k): F=sorted(G[k]); m=np.mean([(cv2.imread(f).astype(np.float32)/255)**2.2 for f in F],0)**(1/2.2)*255; cv2.imwrite(k+'.jpg',np.clip(m+.5,0,255).astype(np.uint8),[1,96]); [os.remove(f) for f in F]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e: list(e.map(un,G))
    print(len(G),'cadre cu neclaritate;',len(glob.glob(d+'/*.jpg')),'cadre în total')
