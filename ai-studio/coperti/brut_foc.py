import os, pathlib
ATELIER = os.environ.get("ATELIER", "atelier")  # folderul de lucru, în afara repo-ului
import numpy as np, cv2, sys
import baza as B, sc_foc
C=[getattr(sc_foc,n) for n in dir(sc_foc) if isinstance(getattr(sc_foc,n),type) and hasattr(getattr(sc_foc,n),"arde")]; s=C[0](); W,H=1080,1920
for f in (57,60):
    k=min(f-40,len(s.tr)-1); z,x0,y0,dx,dy=s.tr[k]; im=B.film("foc_a")[k]; M=np.float64([[z/1.25,0,-x0*z],[0,z/1.25,-y0*z]]); r=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); cv2.imwrite(ATELIER + f"/cei20/coperti-noi/brut/foc_{f}.png",r); print(f,k,z)
