"""texte.py: ce scrie și când (cadre). Fraze scurte, un font, două mărimi."""
from litere import *
CERN=(20,16,10)
T=[("Nu pare.",262,140,45,88,{}),("Știm.",262+146,140,60,88,{}),("Parfum artizanal.",452,74,118,176,{}),
("Esențe din Franța.",250,112,182,225,{}),("Concentrație.",300,112,232,270,{}),
("14–21 de zile.",268,140,272,360,dict(cul=CERN)),("Timp de maturare.",424,74,296,360,dict(cul=CERN)),
("Loturi mici.",268,140,362,404,{}),("Îmbuteliat manual.",268,112,406,450,{}),
("Tot ce e în el\nscrie pe sticlă.",262,128,450,502,dict(pas=2)),
("Prețul\nnu se poartă.",262,140,631,674,dict(pas=2)),("Îți știi parfumul?",268,112,675,9999,dict(pas=2)),("Scrie-l pe labnoir.ro.",400,84,687,9999,dict(pas=2))]
PR=[("50 ml",270,74,541),("59 lei",356,150,541),("100 ml",810,74,541),("99 lei",810,150,541)]
def pret(im,n):
    """două prețuri, în același cadru, deasupra sticlei lor"""
    if not 540<=n<630: return im
    for x,a,b in ((285,"50 ml","59 lei"),(795,"100 ml","99 lei")):
        for t,y,m in ((a,392,70),(b,470,140)):
            d=x-540; k=im.shape[1]/1080; z=np.roll(im,-int(d*k),1); z=titlu(z,t,y,m,n,540,628,pas=0,dur=8); im=np.roll(z,int(d*k),1)
    return im
def pune(im,n):
    if 315<=n<360: y=np.clip((np.arange(im.shape[0])*1080/im.shape[1]-430)/420,0,1)[:,None,None]; im=im*(.42+.58*y*y*(3-2*y)).astype(np.float32)   # ceasul solar: fundal gri, scris crem
    for t,y,m,a,b,k in T: im=titlu(im,t,y,m,n,a,b,**({} if n>=315 else k))
    if 92<=n<178: a=np.clip((n-92)/8,0,1)*np.clip((178-n)/5,0,1); im=sigla(im,318,520,a)
    return pret(im,n)
