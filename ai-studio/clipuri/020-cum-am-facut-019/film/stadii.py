"""stadii.py SCENA sarma|lut OUT Q SPP cadre: scenele lui 019, cu aceeași cameră, în stadiile de lucru. NUMAR=1 scrie câte obiecte și fețe are scena"""
import os; A20=os.path.dirname(os.path.abspath(__file__))+"/"; V=os.path.abspath(A20+"../../017-in-sticla/film/stadii.py"); s=open(V).read(); F19=os.path.abspath(A20+"../../019-unele-seri/film")
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("A0=os.path.dirname(os.path.abspath(__file__))",f"A0={F19!r}")
r("import film as FI; from film import *","import film4k as FI; from film4k import *")
r("eticheta=90)","eticheta=90,hartie=2600,ambra=900,incl=60,cutie=200,petala=110,zat=20,strop=40,ciob=20,samanta2=20)")
r('nm=lambda o:o.name.split(".")[0]','nm=lambda o:(lambda a:"hartie" if a.startswith("hartie") else "ambra" if a.startswith(("ambra","bucata","amb")) else a)(o.name.split(".")[0])')
r('    if st=="sarma":\n',"""    if os.environ.get("NUMAR"): V_=[o for o in M if not o.hide_render and nm(o) not in("Plane","stg","dr","spate")]; print("NUMAR",k,len(V_),sum(len(o.data.polygons) for o in V_),sorted({nm(o) for o in V_})); sys.exit()
    if st=="sarma":\n""")
r('else (1.,.62,.30,1) if a in("boaba","pastaie")','else (1.,.62,.30,1) if a in("boaba","pastaie","ambra") or a in("fata","corp","clapa","spateC","fundC","capacC","clC") else (.62,.60,.66,1) if a=="hartie" else (.95,.10,.13,1) if a=="petala"')
r('"frunza","lichid","crema"): o.hide_render=True','"frunza","lichid","crema","ecran","fundal","incl","fantasus"): o.hide_render=True')
r('if nm(o) in("samanta",): o.hide_render=True','if nm(o) in("samanta","incl","ecran"): o.hide_render=True')
exec(compile(s,V,"exec"))
