"""tunde.py: „O TUNDEM?” din păr; mașina urcă, pornește, apoi trece peste cuvânt și îl lasă curat. tunde.py cadru a b pas k n q sp OUT/"""
from lume import *; import lit3d,tuns
from scipy.interpolate import PchipInterpolator as PI_
FPS=30; NF=62; CAP=139; HL=.30; M_=HL/CAP  # metri pe pixel
TXT="O TUNDEM?"; LAT,GROS,SPA=72,760,.075; YB=606  # linia de bază, în pixeli de ecran
PORN,TRECE=15,30
# vârful lamei: (cadru, x px, z px față de linia de bază, unghi)
PZ=np.array([(-6,70,-1900,-36),(0,36,-960,-25),(8,8,-215,-11),(15,0,-150,-7),(19,4,-164,-6),(22.5,-110,-150,6),(26,-690,20,66),(28,-640,66,86),(30,-60,68,90),(32,560,68,90),(35,1500,72,91),(39,2700,84,92),(66,5000,90,92)],float); FX,FZ,FA=[PI_(PZ[:,0],PZ[:,i]) for i in(1,2,3)]
def varf(f):
    on=float(ss(np.array(f),PORN-.5,PORN+1)); v=1.1*math.sin(f*2.7)*on; return float(FX(f))+v,float(FZ(f))+.8*math.sin(f*3.3+1)*on,float(FA(f))+.25*math.sin(f*2.2)*on
SC=12.2; VF=.1735
def poz(f): x,z,a=varf(f); return Tr(x*M_,-.42,z*M_)@Ry(a)@Rz(16*math.sin((f-14)*.055)*(a<40)+0)@Matrix.Scale(SC,4)@Tr(0,0,-VF)
def lama_x(f): x,z,a=varf(f); return x*M_ if a>55 and f>=27 else -9.
def tremur(f): on=float(ss(np.array(f),PORN,PORN+1)*(1-ss(np.array(f),32,38))); return np.array([1.5*math.sin(f*2.9)*on,0,1.2*math.sin(f*2.3+.7)*on])*M_
def cadre(a,b,pas_,k,n,q,sp,out):
    os.makedirs(out,exist_ok=True); s=gol(); hdri(AICI+"mediu.exr",.8); lit3d.PXM=M_; l=LP.Litere(TXT,HL,62000,lung=.070,lat=LAT,gros=GROS,sp=SPA); mat=lit3d.mat_litera(); L,w=LP.litere.cuvant(TXT,lat=LAT,gros=GROS,h=CAP,spatiu=SPA); B=[lit3d.litera3d(lit3d.puncte(x["p"]),x["x"]-w/2,mat,gros=34,bev=3.2) for x in L]; x0=[o.location.x for o in B]
    k_=1/.60; lumina("cheie",(-1.3,-3.0,2.0),(0,0,.0),150,1.6,1.6,(1,.95,.88)); lumina("c1",(1.9,1.1,1.3),(0,0,.05),150,.35,2.4,(1,.84,.62)); lumina("c2",(-1.9,1.1,1.2),(0,0,.05),120,.35,2.4,(1,.88,.70)); lumina("fata",(2.2,-2.8,-.3),(0,-.3,-.6),34,1.6,1.6,(.78,.87,1)); lumina("jos",(-1.6,-1.6,-1.7),(0,-.4,-.9),60,.4,1.8,(1,.86,.66))
    W0,H0=int(1080*q),int(1920*q); cicluri(W0,H0,sp,True); d=9.; c=bpy.data.cameras.new("cam"); cam=bpy.data.objects.new("cam",c); s.collection.objects.link(cam); s.camera=cam; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.lens=36*d/(1920*M_); cam.rotation_euler=(math.pi/2,0,0); zc=(YB-960)*M_; zl=(YB-700)*M_; cam.location=(0,-d,zl); c.shift_y=(zc-zl)/(1920*M_); straturi(s,False); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
    m,mob=unelte3d.masina(1.); m.rotation_mode="QUATERNION"; pq=None; y0=mob.location.x
    for f in range(-1,NF+2):
        lo,qv,sca=poz(f).decompose()
        if pq is not None and pq.dot(qv)<0: qv.negate()
        pq=qv.copy(); m.location=lo; m.rotation_quaternion=qv; m.scale=sca; [m.keyframe_insert(cc,frame=f+10) for cc in("location","rotation_quaternion","scale")]; on=float(ss(np.array(f),PORN-.5,PORN+1)); mob.location.x=y0+.0016*math.sin(f*2.2+1)*on; mob.keyframe_insert("location",frame=f+10)
        t=tremur(f)
        for o,xx in zip(B,x0): o.location=(xx+t[0],0,t[2]); o.keyframe_insert("location",frame=f+10)
    mp=mat_par(**MEL); rz=np.random.default_rng(1).uniform(.00040,.00070,l.n); h=Fire(l.n,12,mp,"lit"); bal=lambda f: .10*math.sin(f*.16)+.16*math.exp(-max(f,0)*.12)*math.cos(f*.42)
    F=lambda f: l.fire(f/FPS,None,bal(f))+tremur(f)
    # smocurile tăiate: aceeași simulare la fiecare rulare
    sm=tuns.Smocuri(5); C_,R_={},{}; taiat=np.zeros(l.n,bool)
    for f in range(24,NF+2):
        xb=lama_x(f)-.02; q_=(~taiat)&(l.x<xb)
        if q_.any(): i=np.nonzero(q_)[0]; P=F(f)[i]; sm.adauga(P,l.Ld[i],np.zeros(len(i)),l.cl[i],i,f,np.array([1.5,-.55,-1.1]),spr=.85,minim=.004,fin=(3,2.2,.30,.10,.34)); taiat|=q_
        sm.pas(1/FPS); C_[f],R_[f]=sm.c.copy(),sm.R.copy()
    Xs,ss_,fir,nasc=sm.tot(); nt=len(sm.c); hs=Fire(len(Xs),tuns.NB,mp,"smocuri")
    def la(f): c=np.zeros((nt,3)); r=np.repeat(np.eye(3)[None],nt,0); 
    def stare(f):
        f=min(max(f,24),NF+1); c=np.zeros((nt,3)); r=np.repeat(np.eye(3)[None],nt,0); m_=len(C_[f]); c[:m_]=C_[f]; r[:m_]=R_[f]; return c,r
    for f in alege([x for i,x in enumerate(range(a,min(b,NF),pas_)) if i%n==k]):
        o=out+f"{f:04d}.exr"
        if os.path.exists(o): continue
        s.frame_set(f+10); P=F(f); V=(F(f+1)-F(f-1))/2*FPS; viu=l.x>=lama_x(f)-.02; h.pune(P,np.where(viu,rz,0),V)
        c0,r0=stare(f); c1,r1=stare(f+1); A,vii=tuns.pozitii(Xs,ss_,nasc,c0,r0,f); D,_=tuns.pozitii(Xs,ss_,nasc,c1,r1,f); hs.pune(A,np.where(vii,rz[fir],0),np.clip((D-A)*FPS,-14,14))
        print("tu",f,round(randeaza(s,o),1),flush=True)
if __name__=="__main__": a,b,p,k,n=map(int,sys.argv[2:7]); cadre(a,b,p,k,n,float(sys.argv[7]),int(sys.argv[8]),sys.argv[9])
