"""Arată ce e în filmări: un rând de cadre pentru fiecare clip, cu secunda pe fiecare cadru. python3 unelte/vezi.py filmari"""
import cv2,sys,glob,os,numpy as np
R=[]; w,N=188,12
for k,f in enumerate(sorted(glob.glob(sys.argv[1]+'/*.mp4')),1):
    c=cv2.VideoCapture(f); fps=c.get(5); d=c.get(7)/fps; r=[]
    for j in range(N):
        t=round((j+.4)*d/N,1); c.set(1,round(t*fps)); ok,im=c.read(); h,l=im.shape[:2]; m=l//2; g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); iese=(g[1:7,m-450:m+450].mean(0)<np.percentile(g,85)-70).sum()>230; q=int(h*.86/2); im=cv2.resize(im[:,m-q:m+q],(w,round(w*h/(2*q))),interpolation=cv2.INTER_AREA)
        cv2.rectangle(im,(0,0),(66,22),(0,0,0),-1); cv2.putText(im,f'{k}@{t}',(4,16),0,.45,(0,235,255),1,16); 
        if iese: cv2.line(im,(w-20,5),(w-6,19),(0,0,255),3,16); cv2.line(im,(w-6,5),(w-20,19),(0,0,255),3,16)      # capul iese din cadru sus
        r.append(im)
    R.append(np.hstack(r)); print(f'{k}: {os.path.basename(f)}, {d:.1f} secunde'.replace('.',',',2).replace(',mp4','.mp4'))
cv2.imwrite('cadre.jpg',np.vstack(R),[1,88]); print('cadre.jpg gata; X roșu = capul iese din cadru sus')
