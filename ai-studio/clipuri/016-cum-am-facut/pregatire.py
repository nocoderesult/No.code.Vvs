"""din cadrele reclamei: imagini pentru vizor, foaia de miniaturi, tapetul, osciloscopul. pregatire.py CU_TEXT CURAT"""
import cv2,numpy as np,sys,json; from concurrent.futures import ThreadPoolExecutor as T
A,C=sys.argv[1:3]
def f(n):
    x=cv2.imread(f"{A}/{n:04d}.png"); cv2.imwrite(f"a/ad/{n:04d}.jpg",cv2.resize(x,(1080,1920),interpolation=cv2.INTER_AREA if x.shape[1]>1080 else 3),[1,92]); return cv2.resize(x,(72,128),interpolation=cv2.INTER_AREA)
with T(4) as ex: M=list(ex.map(f,range(750)))
cv2.imwrite("a/foaie.jpg",np.vstack([np.hstack(M[k:k+25]) for k in range(0,750,25)]),[1,90])
x=cv2.imread(f"{C}/0300.png"); x=cv2.resize(x,(1080,1920),interpolation=3); cv2.imwrite("a/tapet.jpg",cv2.GaussianBlur(x,(0,0),5),[1,92])
