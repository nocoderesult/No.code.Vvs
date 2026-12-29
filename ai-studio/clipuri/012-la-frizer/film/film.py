"""film.py: cadrele 3D ale clipului. film.py sim SCENA | film.py cadru SCENA a b pas k n q sp"""
from lume import *
FPS=30; CC=SP+"cache/"; CD=SP+"cadre/"
def bez(t,x1,y1,x2,y2):
    """curbă de mișcare (ca în CSS)"""
    t=float(np.clip(t,0,1)); a,b=0.,1.
    for _ in range(24):
        m=(a+b)/2; x=3*m*(1-m)**2*x1+3*m*m*(1-m)*x2+m**3
        if x<t: a=m
        else: b=m
    m=(a+b)/2; return 3*m*(1-m)**2*y1+3*m*m*(1-m)*y2+m**3
def arc(t,A,w,d): return A*math.exp(-d*t)*(math.cos(w*t)+d/w*math.sin(w*t)) if t>0 else (A if t==0 else 0)
def pulse(t,a,b,c,d): return float(ss(np.array(t),a,b)*(1-ss(np.array(t),c,d)))
# ---------- S1: scaunul se învârte, se oprește pe bătaie, telefonul își suflă bretonul ----------
S1=dict(n=66,stop=1.0,suflu=1.5)
def s1(t):
    if t<.17: u=-3-11*bez((t-.01)/.16,.4,0,.6,1)
    elif t<S1["stop"]: u=-14+386*bez((t-.17)/(S1["stop"]-.17),.40,.0,.30,1)
    else: u=360+arc(t-S1["stop"],12,12.5,5.5)
    v=S1["suflu"]; inc=-9-4.0*pulse(t,v-.22,v-.05,v-.02,v+.06)+3.2*pulse(t,v,v+.07,v+.16,v+.42); sus=.010*pulse(t,v-.22,v-.05,v-.02,v+.05); lat=1.2*math.sin(max(t-S1["stop"],0)*9)*math.exp(-max(t-S1["stop"],0)*4)
    return dict(ung=u,inc=inc,sus=sus,lat=lat)
def sim_s1():
    P=par.Par(700,46000); d=CC+"s1/"; os.makedirs(d,exist_ok=True); rg=np.random.default_rng(4); fz=rg.uniform(0,6.28,(P.ng,3))
    def M(f): return m34(poz_telefon(**s1(f/FPS)))
    def C(f): return np.array(Rz(s1(f/FPS)["ung"]))[:3]
    M0=M(-60); P.X=np.einsum("ij,nkj->nki",M0[:,:3],P.X)+M0[:,3]; br=np.exp(-((P.P[:,0]+.02)/.17)**2)*np.where(P.breton,1,.12*(P.Z==0))
    for f in range(-60,S1["n"]+1):
        t=f/FPS; w=pulse(t,S1["suflu"]-.02,S1["suflu"]+.05,S1["suflu"]+.17,S1["suflu"]+.30); va=.32*np.sin(fz+t*np.array([2.3,1.9,2.7])); va=va+np.array([0,-3.4,5.6])*(w*br)[:,None]; P.simuleaza(M(f-1),M(f),C(f-1),C(f),SF,cd=1.5,sufla=(va,16*w*br),sub=14)
        if f>=-1: np.savez(d+f"{f+1:04d}.npz",X=P.X.astype(np.float32),L=P.L)
    np.savez(d+"fix.npz",l=P.l); print("s1",S1["n"])
def cadre_s1(a,b,pas_,k,n,q,sp,out=None):
    s,sc,T=scena(); P=par.Par(700,46000); d=CC+"s1/"; rg=np.random.default_rng(3); h=Fire(P.nf,16,mat_par(**MEL)); rz=rg.uniform(.00042,.00074,P.nf); L_=lumini(); cicluri(int(1080*q),int(1920*q),sp,True); camera((0,-5.2,1.46),(0,0,1.40),84); straturi(s); fara_cheie_pe_geam(L_,T); o=out or CD+"s1/"; os.makedirs(o,exist_ok=True); sc0=sc.matrix_world.copy(); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
    def citeste(f): z=np.load(d+f"{f+1:04d}.npz"); return z["X"].astype(float),z["L"]
    for ob,fn in ((T,lambda f: poz_telefon(**s1(f/FPS))),(sc,lambda f: Rz(s1(f/FPS)["ung"])@sc0)):
        ob.rotation_mode="QUATERNION"; pq=None
        for f in range(-1,S1["n"]+1):
            l,qv,sca=fn(f).decompose()
            if pq is not None and pq.dot(qv)<0: qv.negate()
            pq=qv.copy(); ob.location=l; ob.rotation_quaternion=qv; ob.scale=sca; ob.keyframe_insert("location",frame=f+10); ob.keyframe_insert("rotation_quaternion",frame=f+10)
    for f in alege([x for i,x in enumerate(range(a,b,pas_)) if i%n==k]):
        if os.path.exists(o+f"{f:04d}.exr"): continue
        s.frame_set(f+10); F=[]
        for g in (f-1,f,f+1): g=min(max(g,-1),S1["n"]); P.X,P.L=citeste(g); F.append(P.firele(m34(poz_telefon(**s1(g/FPS))),16))
        h.pune(F[1],rz,(F[2]-F[0])/2*FPS); print(f,round(randeaza(s,o+f"{f:04d}.exr"),1),flush=True)
if __name__=="__main__":
    ce,sc_=sys.argv[1:3]
    if ce=="sim": globals()["sim_"+sc_]()
    else: a,b,p,k,n=map(int,sys.argv[3:8]); globals()["cadre_"+sc_](a,b,p,k,n,float(sys.argv[8]),int(sys.argv[9]),sys.argv[10] if len(sys.argv)>10 else None)
