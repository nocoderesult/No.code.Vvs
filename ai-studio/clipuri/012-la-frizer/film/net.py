"""net.py: cuvinte din păr, în vânt (pe tot cadrul 1080×1920). net.py cadru net|asap a b pas k n q sp OUT/"""
from lume import *
FPS=30; HL=.30
CUV=dict(net=dict(text="NETUNSĂ",lat=84,gros=760,sp=.075,lung=.075,n=56000,yb=None,cap=None),
         asap=dict(text="AȘA.",lat=100,gros=850,sp=.05,lung=.088,n=56000,yb=590,cap=None))
def pulse(t,a,b,c,d): return float(ss(np.array(float(t)),a,b)*(1-ss(np.array(float(t)),c,d)))
def vant(f):
    """(lateral, în sus): învârtirea scaunului trage părul, la oprire se leagănă, apoi suflatul telefonului îl ridică"""
    t=f/FPS; l=.10*math.sin(t*2.3)-.18*pulse(f,1,4,5,8)+.95*pulse(f,6,15,24,31)
    if f>30: u=t-1.; l+=.62*math.exp(-3.4*u)*math.cos(9.5*u)*min(1,(f-30)/2.+.3)
    s=.10*pulse(f,8,16,24,30)+1.05*pulse(f,44.5,47.5,51,63); return l,s
def cadre(ce,a,b,pas_,k,n,q,sp,out):
    os.makedirs(out,exist_ok=True); c_=dict(CUV[ce]); s=gol(); s.world.node_tree.nodes["Background"].inputs[0].default_value=(.011,.012,.015,1); l=LP.Litere(c_["text"],HL,c_["n"],lung=c_["lung"],lat=c_["lat"],gros=c_["gros"],sp=c_["sp"])
    if ce=="net": ppm=1080/(l.w*1.13); yb=522+.12*ppm
    else:
        import json; j=[x for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"cuvinte.json"))) if x["nume"]=="asa"][0]; ppm=j["h"]/HL; yb=c_["yb"]
    h=Fire(l.n,12,mat_par(**MEL),"lit"); rz=np.random.default_rng(1).uniform(.00040,.00070,l.n); LP.baza3d(l,telefon.principled("piele",Base_Color=(.62,.52,.38,1),Roughness=.42)); rg=np.random.default_rng(7); nc=int(l.cl.max())+1; ga,gf=rg.uniform(.55,1.35,nc)[l.cl],rg.uniform(0,6.28,nc)[l.cl]
    lumina("cheie",(-1.0,-2.6,1.7),(0,0,.15),200,1.3,1.3,(1,.94,.87)); lumina("c1",(1.6,1.0,1.2),(0,0,.15),140,.30,2.2,(1,.84,.64)); lumina("c2",(-1.6,1.0,1.1),(0,0,.15),110,.30,2.2,(1,.88,.72)); lumina("fata",(1.9,-2.4,.2),(0,0,.1),40,1.6,1.6,(.78,.87,1))
    cicluri(int(1080*q),int(1920*q),sp,True); d=9.; c=bpy.data.cameras.new("cam"); cam=bpy.data.objects.new("cam",c); s.collection.objects.link(cam); s.camera=cam; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.lens=36*d*ppm/1920; cam.rotation_euler=(math.pi/2,0,0); zc=(yb-960)/ppm; zl=.12; cam.location=(0,-d,zl); c.shift_y=(zc-zl)*ppm/1920; straturi(s,False); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
    if hasattr(s.render,"use_border"): s.render.use_border=False
    def F(f):
        lat,sus=vant(f); X=l.fire(f/FPS,None,lat).copy(); u=np.linspace(0,1,X.shape[1])[None]; fl=1+.35*np.sin(f*1.15+gf); L=l.Ld[:,None]; w=u**1.5
        X[...,2]+=sus*ga[:,None]*fl[:,None]*L*w*1.25; X[...,0]+=sus*.45*np.sin(gf+f*.8)[:,None]*L*w+.22*max(lat-.4,0)*np.sin(gf*2+f*1.4)[:,None]*L*w; X[...,1]-=sus*.35*L*w; return X
    for f in alege([x for i,x in enumerate(range(a,b,pas_)) if i%n==k]):
        o=out+f"{f:04d}.exr"
        if os.path.exists(o): continue
        P=F(f); h.pune(P,rz,(F(f+1)-F(f-1))/2*FPS); print(ce,f,round(randeaza(s,o),1),flush=True)
if __name__=="__main__": a,b,p,k,n=map(int,sys.argv[3:8]); cadre(sys.argv[2],a,b,p,k,n,float(sys.argv[8]),int(sys.argv[9]),sys.argv[10])
