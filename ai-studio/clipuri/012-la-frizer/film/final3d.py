"""final3d.py: oglinda (og), telefonul aranjat care se învârte (dp), scaunul gol (gol), mașina de aproape (ms). sim|cadru"""
from film import *
FN=dict(og=64,dp=66,gol=66,sp=122,ms=54)
def og_tel(f):
    t=f/FPS; u=11*math.sin((t-.12)*2.7)*(1-ss(np.array(t),.86,1.10)); nod=11*pulse(t,.95,1.05,1.07,1.18)+9*pulse(t,1.20,1.30,1.32,1.46); return dict(ung=float(u),inc=-9+nod,lat=1.2*math.sin(t*2.1),sus=0)
def og_ogl(f):
    """oglinda intră de jos-dreapta, în spatele telefonului, și îi arată ceafa"""
    t=f/FPS; k=bez(t/.50,.2,.7,.25,1); p=Vector((.375,.92,1.70))+Vector((.60*(1-k),0,-.85*(1-k)))+Vector((0,0,.006*math.sin(t*3))); cam=Vector((0,-4.75,1.52)); tin=Vector((.0,.42,1.20)); n=((cam-p).normalized()+(tin-p).normalized()).normalized(); y=-n; z=Vector((0,0,1)); x=y.cross(z).normalized(); z=x.cross(y); R=Matrix((x,y,z)).transposed().to_4x4(); return Matrix.Translation(p)@R@Ry(-14+10*(1-k)+1.5*math.sin(t*2.6))
def dp_tel(f): return s1(f/FPS)
BT=float(os.environ.get("BATAIE","0.5"))
def sp_tel(f):
    """scaunul gol: vine din rotire și se oprește cu fața (bătaia 1,5), stă, se întoarce cu spatele (emblema, bătaia 4), stă, pleacă iar la bătaia 7,2"""
    t=f/FPS; b=t/BT; u=360-330*max(1-b/1.5,0)**2.2; u+=arc(t-1.5*BT,9,12.5,5.5) if b>1.5 else 0
    if b>2.9: u+=180*bez((b-2.9)/1.1,.42,0,.25,1)
    if b>4: u+=arc(t-4*BT,7,12.5,5.5)
    if b>1.5: u+=1.3*math.sin((t-1.5*BT)*1.5)
    q=f-7.2*BT*FPS
    if q>0: u+=1.45*q*q
    return dict(ung=u)
MISC=dict(og=og_tel,dp=dp_tel,gol=dp_tel,sp=sp_tel)
def sim(ce):
    fn=MISC[ce]; P=par.Par(700,46000); d=CC+ce+"/"; os.makedirs(d,exist_ok=True); M=lambda f: m34(poz_telefon(**fn(f))); C=lambda f: np.array(Rz(fn(f)["ung"]))[:3]; P.gata(M(-31),np.random.default_rng(3))
    for f in range(-30,FN[ce]+1):
        P.simuleaza(M(f-1),M(f),C(f-1),C(f),SF,cd=1.5,sub=14)
        if f>=-1: np.savez(d+f"{f+1:04d}.npz",X=P.X.astype(np.float32),L=P.L)
    print(ce,FN[ce])
def cadre(ce,a,b,pas_,k,n,q,sp,out):
    os.makedirs(out,exist_ok=True); W0,H0=int(1080*q),int(1920*q)
    if ce=="ms":
        s=gol(); hdri(AICI+"mediu.exr",.85); r,mob=unelte3d.masina(1.); L=lumina
        L("cheie",(-.62,-.62,.62),(0,0,.09),2.6,.30,.5,(1,.95,.88)); L("c1",(.5,.45,.45),(0,0,.09),6,.08,.6,(1,.84,.62)); L("c2",(-.5,.45,.35),(0,0,.09),5,.08,.6,(1,.88,.70)); L("fata",(.60,-.5,.1),(0,0,.09),.9,.3,.5,(.78,.87,1)); cicluri(W0,H0,sp,True); camera((0,-.60,.112),(0,0,.096),84,fstop=7.1,foc=.578); straturi(s,False); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
        def poz(f):
            t=f/FPS; k=bez(t/.60,.16,.75,.22,1); u=-150*(1-k)+(-16+7*math.sin(t*1.7)); por=ss(np.array(t),.66,.70); v=.00045*math.sin(f*2.7)*por; return Tr(.004*math.sin(t*2)+v,0,-.26*(1-k)+.0*t)@Ry(7*(1-k)+5+1.2*math.sin(t*1.3))@Rz(u)
        for f in range(-1,FN[ce]+1):
            l,qv,_=poz(f).decompose(); r.rotation_mode="QUATERNION"
            if f>-1 and pq.dot(qv)<0: qv.negate()
            pq=qv.copy(); r.location=l; r.rotation_quaternion=qv; [r.keyframe_insert(c,frame=f+10) for c in("location","rotation_quaternion")]; por=float(ss(np.array(f/FPS),.66,.70)); mob.location.x=.0016*math.sin(f*2.2+1)*por; mob.keyframe_insert("location",frame=f+10)
        for f in alege([x for i,x in enumerate(range(a,min(b,FN[ce]),pas_)) if i%n==k]):
            o=out+f"{f:04d}.exr"
            if os.path.exists(o): continue
            s.frame_set(f+10); print(ce,f,round(randeaza(s,o),1),flush=True)
        return
    s,sc,T=scena(intors=ce=="og"); fn=MISC[ce]; sc0=sc.matrix_world.copy(); LL_=lumini(); cicluri(W0,H0,sp,True); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
    if ce=="og": camera((0,-4.75,1.585),(0,0,1.505),84); lumina("ceafa",(.9,2.1,1.75),(0,.35,1.10),150,.7,.7,(1,.92,.80))
    else: camera((0,-5.2,1.46),(0,0,1.40),84)
    if ce=="sp": lumina("emb",(-1.1,-2.2,1.9),(0,0,1.08),36,.5,.5,(1,.93,.82))
    straturi(s); ani=[(T,lambda f: poz_telefon(**fn(f))),(sc,lambda f: Rz(fn(f)["ung"])@sc0)]; P=None
    if ce in("gol","sp"):
        T.location=(0,0,-50); ani=ani[1:]
        for o in T.children: o.hide_render=True
    if ce=="og": g,_=unelte3d.oglinda(.225); ani.append((g,og_ogl))
    for ob,fu in ani:
        ob.rotation_mode="QUATERNION"; pq=None
        for f in range(-1,FN[ce]+1):
            l,qv,sca=fu(f).decompose()
            if pq is not None and pq.dot(qv)<0: qv.negate()
            pq=qv.copy(); ob.location=l; ob.rotation_quaternion=qv; ob.scale=sca; ob.keyframe_insert("location",frame=f+10); ob.keyframe_insert("rotation_quaternion",frame=f+10)
    if ce not in("gol","sp"):
        P=par.Par(700,46000); d=CC+ce+"/"; rg=np.random.default_rng(3); P.gata(m34(poz_telefon(**fn(0))),rg); mel=dict(MEL); mel.update(rug=.17,rad=.30); h=Fire(P.nf,16,mat_par(**mel)); rz=rg.uniform(.00040,.00068,P.nf)
        def citeste(f): z=np.load(d+f"{f+1:04d}.npz"); return z["X"].astype(float),z["L"].astype(float)
    if ce in("og","dp"): fara_cheie_pe_geam(LL_,T)
    for f in alege([x for i,x in enumerate(range(a,min(b,FN[ce]),pas_)) if i%n==k]):
        o=out+f"{f:04d}.exr"
        if os.path.exists(o): continue
        s.frame_set(f+10)
        if P is not None:
            F=[]
            for g_ in (f-1,f,f+1): P.X,P.L=citeste(g_); F.append(P.firele(m34(poz_telefon(**fn(g_))),16))
            h.pune(F[1],rz,(F[2]-F[0])/2*FPS)
        print(ce,f,round(randeaza(s,o),1),flush=True)
if __name__=="__main__":
    if sys.argv[1]=="sim": sim(sys.argv[2])
    else: a,b,p,k,n=map(int,sys.argv[3:8]); cadre(sys.argv[2],a,b,p,k,n,float(sys.argv[8]),int(sys.argv[9]),sys.argv[10])
