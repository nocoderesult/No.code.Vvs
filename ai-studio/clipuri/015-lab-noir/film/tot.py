"""tot.py CADRE...: (rulat din dosarul de lucru) o singură trecere: cadrul curat (pentru vizor) și cel cu texte (reclama). Sare peste ce e făcut."""
import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ["CURAT"]="1"
import cv2,numpy as np,compune as c; from texte import pune; from concurrent.futures import ProcessPoolExecutor as PE
B=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+"/.."); W=B+"/web/a"
def u(a):
    n,D=a; z=c.cadru(n,D); cv2.imwrite(f"{W}/ad/{n:04d}.jpg",z[...,::-1],[1,94]); r=np.random.default_rng(n+9000)
    t=pune(z.astype(np.float32)/255,n); t=(np.clip(t,0,1)*255+r.random((1920,1080,1),np.float32)).clip(0,255).astype(np.uint8); cv2.imwrite(f"{W}/at/{n:04d}.jpg",t[...,::-1],[1,94]); cv2.imwrite(f"{B}/mare/{n:04d}.png",t[...,::-1],[16,1]); return n
if __name__=="__main__":
    L=[]
    for D in sys.argv[1:]:
        for f in glob.glob(f"{D}/*/*/*.exr"):
            if "/mk/" in f: continue
            n=int(f[-8:-4]); 
            if not os.path.exists(f"{B}/mare/{n:04d}.png"): L.append((n,D))
    with PE(4) as ex: print(len(list(ex.map(u,sorted(L),chunksize=4))),"cadre")
