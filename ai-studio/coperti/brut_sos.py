import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
import numpy as np, cv2, baza as B, sc_sos as S
W,H=1080,1920; D=ATELIER + "/cei20/coperti-noi/brut/"
for f in (284,288,294):
    im=B.film("sos")[min(64,max(0,int(round((f-240)*1.0))+2))][S.OY:S.OY+H,S.OX:S.OX+W]; o=np.zeros((H,W,3),np.uint8); o[:im.shape[0]]=im
    if im.shape[0]<H: o[im.shape[0]:]=im[-1:]
    cv2.imwrite(D+f"sos_{f}.png",o); print(f,im.shape,S.OX,S.OY)
