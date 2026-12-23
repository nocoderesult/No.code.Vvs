"""Cadrele brute pentru cartonașul „Înainte” și pentru celula din mijlocul peretelui, fără sigla de pe haine (dreptul de a folosi mărci nu vine odată cu filmarea).  curata.py CLIP DE_LA IESIRE [SECUNDE]  — din dosarul magazinului"""
import sys,os,glob,shutil,subprocess,cv2,numpy as np; sys.path.insert(0,'unelte'); from masca import masca; from om import sigle
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1); clip,de,O=sys.argv[1],float(sys.argv[2]),sys.argv[3]; sec=sys.argv[4] if len(sys.argv)>4 else '3.3'; B='.lucru/brut/_brut'
def un(p):
    I=cv2.imread(p).astype(np.float32); a,C,_=masca(I,cv2.imread(p[:-3]+'png',0)); D=sigle(C,a); d=cv2.GaussianBlur(np.abs(D-C).max(-1),(0,0),1.2); m=np.clip(d/3,0,1)[...,None]*(a[...,None]>.9); J=I*(1-m)+D*m; h,w=J.shape[:2]; l=round(h*9/16); x=round((w-l)*.49); q=cv2.resize(J[:,x:x+l],(1080,1920),interpolation=cv2.INTER_LANCZOS4); q=q+(q-cv2.GaussianBlur(q,(0,0),1.6))*.5; cv2.imwrite(f'{O}/{int(os.path.basename(p)[:-4]):04d}.jpg',np.clip(q,0,255).astype(np.uint8),[1,94])
if __name__=='__main__':
    os.makedirs(O,exist_ok=True); subprocess.run([sys.executable,'unelte/decupeaza.py',clip,str(de),sec,'_brut'],check=True,env={**os.environ,'OMP_NUM_THREADS':'1'}); P=sorted(glob.glob(B+'/*.jpg'))
    with ProcessPoolExecutor(4) as ex: list(ex.map(un,P))
    print(len(P),'cadre brute, 30 pe secundă'); shutil.rmtree(B)
