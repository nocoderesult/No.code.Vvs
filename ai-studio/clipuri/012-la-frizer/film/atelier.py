"""atelier.py: tunsul întreg, simulat o singură dată: laterala stângă, laterala dreaptă, bretonul, freza. Salvează tot ce trebuie la randare."""
from film import *; import tuns
AT=CC+"atelier/"
# fiecare scenă: primul cadru, câte cadre, unghiul scaunului
SCE=dict(st=(0,48,31),dr=(66,66,-31),br=(150,92,0),fr=(262,58,-24)); FIN=326
UNG=[(-90,31),(48,31),(65,-31),(132,-31),(149,0),(243,0),(261,-24),(400,-24)]
def ung(f): return float(np.interp(f,[a for a,_ in UNG],[b for _,b in UNG]))+(1.0*math.sin(f*.11)+.5*math.sin(f*.23+1))*.5
def tel(f):
    """telefonul tresare când îl atinge mașina și foarfeca"""
    t=0; r=-9.; la=0.
    for f0,s in ((14,1),(80,-1)): u=(f-f0)/FPS; la+=s*1.6*pulse(u,0,.10,.55,.95)+(s*.25*math.sin(f*2.4) if 0<u<.75 else 0)
    for f0 in (150+29,150+66): u=(f-f0)/FPS; r+=1.6*math.exp(-abs(u)*9)*(u>0)
    return dict(ung=ung(f),inc=r,lat=la)
def Mt(f): return m34(poz_telefon(**tel(f)))
def Cs(f): return np.array(Rz(ung(f)))[:3]
# mașina: înălțimea lamei (coordonatele telefonului), pe laterala s
def lama(f,f0): u=(f-f0)/FPS; return .29+.83*bez(u/.80,.30,.05,.62,.92)*1.0 if u<.80 else 1.12+.5*(u-.80)
ST0,DR0=10,76
def masina_poz(f,s,f0):
    """matricea mașinii în coordonatele telefonului; s=-1 stânga, +1 dreapta"""
    u=(f-f0)/FPS; z=lama(f,f0); af=.62*max(0,-u/.33)**1.6*(1 if u<0 else 0)+.9*max(0,u-.80)**1.5; vib=.0011*math.sin(f*2.9); sc=2.35; inc=9+34*max(0,min(1,(u-.70)/.2))
    x=s*(W/2+.040+af)+vib; return Tr(x,-.050,z)@Rz(s*34)@Ry(0)@Rx(-inc)@Tr(0,.004*sc,-.168*sc)@Matrix.Scale(sc,4)
# foarfeca: două clinchete, de la dreapta spre stânga
CL=(150+30,150+67); ZT=.905*H-.045
def foarfeca_poz(f):
    a,b=CL; u=(f-a)/FPS; g=(b-a)/FPS
    x=.40-.40*bez((f-150-4)/(a-150-4),.2,.6,.4,1)*1.0; x+=-.215*bez((f-a-5)/(b-a-7),.4,0,.4,1) if f>a+5 else 0; x+=.75*bez((f-b-6)/16,.5,0,.9,.6) if f>b+6 else 0
    d=0
    for c in CL:
        q=f-c; d=max(d,0)
    def desch(q): return 17*(1-bez((q+4)/4,.5,0,.8,1)) if q<0 else 17*bez((q-3)/8,.3,0,.4,1)
    d=desch(f-a) if f<a+11 else desch(f-b); return Tr(x+.10,-.030,ZT+.008*math.sin(f*.21))@Rz(6)@Ry(180)@Rx(0)@Matrix.Scale(2.75,4),d
# pieptenele: trece peste freză, din față spre spate
PI0=262+12
def pieptene_poz(f):
    u=np.clip((f-PI0)/26,-1,2); y=np.interp(u,[-1,0,.35,1,2],[-.75,-.10,-.055,.16,.75]); z=np.interp(u,[-1,0,.35,1,2],[H+.02,H-.07,H+.10,H+.185,H+.50]); r=np.interp(u,[-1,0,.35,1,2],[95,78,30,-22,-40]); return Tr(.01+.012*math.sin(f*.3),y,z)@Rx(r)@Rz(0)@Matrix.Scale(2.6,4)
def sim_atelier():
    os.makedirs(AT,exist_ok=True); P=par.Par(700,46000); M0=Mt(-90); P.X=np.einsum("ij,nkj->nki",M0[:,:3],P.X)+M0[:,3]; rg=np.random.default_rng(12); fz=rg.uniform(0,6.28,(P.ng,3)); sm={k:tuns.Smocuri(i+2) for i,k in enumerate(SCE)}; r1,r2=rg.random(P.nf),rg.random(P.ng); fadf,fadg=P.fade(P.Pf,P.Zf,rg),P.fade(P.P,P.Z,rg)+.004; lung=[]; t0=time.time()
    lsus=.150+.030*rg.random(P.nf); gsus=.172; am0,clt0=P.am.copy(),P.clt.copy(); TT,LL,lt,amf,cltf=P.freza()
    def curata_laterale():
        """după mașină: firele scurte stau pieptănate în jos și pe spate"""
        m=(P.Z!=0)&(P.L<.06); P.d[m]=P.N[m]*.60+np.array([0,.10,-.62]); P.d/=np.linalg.norm(P.d,axis=1,keepdims=True); P.marg[m]=.0012
    for f in range(-90,FIN):
        M,C=Mt(f),Cs(f); t=f/FPS; va=.22*np.sin(fz+t*np.array([2.3,1.9,2.7])); cd=np.zeros(P.ng)
        if f>=262-12:  # freza se ridică pe rând, după pieptene
            k=np.clip((f-PI0-8*(P.P[:,0]/W+.5))/14,0,1); m=P.Z==0; q=np.linspace(0,1,K)[None]; P.T[m]=TT[m]; P.kT[m]=(160*(1-.30*q)*(k**1.5)[:,None])[m]; P.marg[m]=.004; P.L[m]=np.where(k[m]>.02,P.L[m]+(LL[m]-P.L[m])*.18,P.L[m]); n=P.Zf==0; kk=np.clip((f-PI0-8*(P.Pf[:,0]/W+.5))/14,0,1); P.l[n]=np.where(kk[n]>.02,P.l[n]+(lt[n]-P.l[n])*.2,P.l[n]); 
            kk=np.clip((f-PI0-2)/20,0,1)**2; P.am[n]=am0[n]*(1-kk)+amf[n]*kk; P.clt[n]=clt0[n]*(1-kk)+cltf[n]*kk
        P.simuleaza(Mt(f-1),M,Cs(f-1),C,SF,cd=1.5,sufla=(va,cd),sub=10)
        for nume,s,f0 in (("st",-1,ST0),("dr",1,DR0)):
            z=lama(f,f0)
            if f0<=f<=f0+27:
                F=P.firele(M,16); X=(F-M[:,3])@M[:,:3]; m=(P.Zf!=0)&(P.Pf[:,0]*s>0)&(P.Pf[:,2]<z)&(P.l>fadf*1.5); ln=np.where(m,fadf,P.l)
                # părul lung de sus care atârnă pe laterală: tăiat la înălțimea lamei, din aproape în aproape
                h=(P.Zf==0)&(P.Pf[:,0]*s>-.02); zr=.10+(H-.06)*r1**.75; af=(X[...,0]*s>W/2-.075)&(X[...,2]<z)|((X[...,2]<z)&(X[...,1]>D*.8)); are=af.any(1); prim=np.argmax(af,1); c=h&are&(z>zr)&(prim>0)&(r1>.45); ln=np.where(c,np.minimum(ln,np.maximum(P.l*prim/15,.10)),ln)
                if f==f0+25: c2=h&((X[:,-1,0]*s>W/2-.09)|(X[:,-1,1]>D*.7)); ln=np.where(c2,np.minimum(ln,lsus),ln); c=c|c2
                tot=np.nonzero(m|c)[0]
                if len(tot): sm[nume].adauga(F[tot],P.l[tot],ln[tot],P.cl[tot],tot,f,C[:,:3]@np.array([s*.42,-.22,-.25]),spr=.20,minim=.035); 
                # ghidajele
                G=(P.X-M[:,3])@M[:,:3]; gm=(P.Z!=0)&(P.P[:,0]*s>0)&(P.P[:,2]<z)&(P.L>fadg*1.5); gl=np.where(gm,fadg,P.L); gh=(P.Z==0)&(P.P[:,0]*s>-.02); 
                if f==f0+25: g2=gh&((G[:,-1,0]*s>W/2-.09)|(G[:,-1,1]>D*.7)); gl=np.where(g2,np.minimum(gl,gsus+.01),gl); gm=gm|g2
                P.taie(gm,gl,m|c,ln)
        if f>=ST0: curata_laterale()
        # firele scurte din lateral stau lipite, fără șuvițe
        scurt=(P.Zf!=0)&(P.l<.05); P.am[scurt]=0; P.clt[scurt]=0
        for i,c0 in enumerate(CL):
            if f==c0:
                F=P.firele(M,16); X=(F-M[:,3])@M[:,:3]; lim=.004; par_=(P.Zf==0)&((P.Pf[:,0]>lim) if i==0 else np.ones(P.nf,bool)); zt=ZT+.006*np.sin(P.Pf[:,0]*40)+.010*(r1-.5); af=(X[...,2]<zt[:,None]); are=af.any(1)&par_; prim=np.argmax(af,1); ln=np.where(are,np.maximum(P.l*np.maximum(prim-.4,0)/15,.05),P.l); ln=np.where(par_,np.minimum(ln,lsus+.02),ln); tot=np.nonzero(par_&(ln<P.l))[0]; sm["br"].adauga(F[tot],P.l[tot],ln[tot],P.cl[tot],tot,f,C[:,:3]@np.array([0.,-.55,-.3]),spr=.22)
                G=(P.X-M[:,3])@M[:,:3]; gm=(P.Z==0)&((P.P[:,0]>lim-.01) if i==0 else np.ones(P.ng,bool)); zg=G[...,2]<ZT; pr=np.where(zg.any(1),np.argmax(zg,1),K-1); gl=np.minimum(np.maximum(P.L*pr/(K-1),.06)+.012,gsus+.02); P.taie(gm,gl,tot if False else np.isin(np.arange(P.nf),tot),ln)
        for k,(a,n,_) in SCE.items():
            if a-1<=f<=a+n+30: sm[k].pas(1/FPS,C)
        if f>=-1: np.savez(AT+f"{f+1:04d}.npz",X=P.X.astype(np.float32),L=P.L.astype(np.float32),l=P.l.astype(np.float32),**{f"{q}_{k}":getattr(sm[k],q).astype(np.float32) for k in SCE for q in ("c","R") if SCE[k][0]-1<=f<=SCE[k][0]+SCE[k][1]+1})
    np.savez(AT+"fix.npz",am=P.am,clt=P.clt,**{f"{q}_{k}":v for k in SCE for q,v in zip(("X","s","fir","nasc"),sm[k].tot())}); print("atelier gata",round(time.time()-t0,1),{k:len(sm[k].tot()[0]) for k in SCE})
def usor(ce):
    if ce in("st","dr"): c=bpy.context.scene.cycles; c.max_bounces=5; c.transmission_bounces=4; c.transparent_max_bounces=6; c.adaptive_threshold=.04; c.adaptive_min_samples=6
def cadre_atelier(ce,a,b,pas_,k,n,q,sp,out):
    s,sc,T=scena(); P=par.Par(700,46000); fx=np.load(AT+"fix.npz"); am0,clt0=P.am.copy(),P.clt.copy(); _,_,_,amf,cltf=P.freza(); f0,nn,_=SCE[ce]; rz=np.random.default_rng(3).uniform(.00042,.00074,P.nf); mp=mat_par(**MEL); h=Fire(P.nf,16,mp); Xs,ss_,fir,nasc=[fx[f"{z}_{ce}"] for z in ("X","s","fir","nasc")]; RA=int(os.environ.get("RARIT","2")) if ce in("st","dr") else 1; pas_s=slice(None,None,RA); Xs,ss_,fir,nasc=(Xs[pas_s],ss_[pas_s],fir[pas_s],nasc[pas_s]) if len(Xs) else (Xs,ss_,fir,nasc); GR=1.+.36*(RA-1); hs=Fire(len(Xs),tuns.NB,mp,"smocuri") if len(Xs) else None
    if ce in("br","fr"):  # firele stilizate: valorile lor de la acel moment
        pass
    LL_=lumini(); cicluri(int(1080*q),int(1920*q),sp,True); usor(ce); cams=dict(st=((-.10,-4.05,1.515),(-.06,0,1.405)),dr=((.10,-4.05,1.515),(.06,0,1.405)),br=((0,-3.75,1.53),(0,0,1.45)),fr=((0,-4.05,1.63),(0,0,1.55))); camera(*cams[ce],84); straturi(s); os.makedirs(out,exist_ok=True); sc0=sc.matrix_world.copy(); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; ani=[(T,lambda f: poz_telefon(**tel(f))),(sc,lambda f: Rz(ung(f))@sc0)]
    if ce in("st","dr"): m,mob=unelte3d.masina(1.); sg,fb=(-1,ST0) if ce=="st" else (1,DR0); ani.append((m,lambda f: poz_telefon(**tel(f))@masina_poz(f,sg,fb))); x0=mob.location.x
    if ce=="br": m,b1,b2=unelte3d.foarfeca(1.); ani.append((m,lambda f: poz_telefon(**tel(f))@foarfeca_poz(f)[0]))
    if ce=="fr": m=unelte3d.pieptene(1.); ani.append((m,lambda f: poz_telefon(**tel(f))@pieptene_poz(f)))
    for ob,fn in ani:
        ob.rotation_mode="QUATERNION"; pq=None
        for f in range(f0-1,f0+nn+1):
            l,qv,sca=fn(f).decompose()
            if pq is not None and pq.dot(qv)<0: qv.negate()
            pq=qv.copy(); ob.location=l; ob.rotation_quaternion=qv; ob.scale=sca
            for cc in("location","rotation_quaternion","scale"): ob.keyframe_insert(cc,frame=f+10)
    fara_cheie_pe_geam(LL_,T)
    if ce=="br":
        for f in range(f0-1,f0+nn+1):
            d=foarfeca_poz(f)[1]; b1.rotation_euler=(0,math.radians(-d),0); b2.rotation_euler=(0,math.radians(d),0); b1.keyframe_insert("rotation_euler",frame=f+10); b2.keyframe_insert("rotation_euler",frame=f+10)
    def fir_la(g,l):
        z=np.load(AT+f"{g+1:04d}.npz"); P.X,P.L=z["X"].astype(float),z["L"].astype(float); P.l=l if l is not None else z["l"].astype(float); return P.firele(Mt(g),16),z
    for f in alege([x for i,x in enumerate(range(f0+a,min(f0+b,f0+nn),pas_)) if i%n==k],f0):
        o=out+f"{f-f0:04d}.exr"
        if os.path.exists(o): continue
        if ce=="fr": n_=P.Zf==0; k_=np.clip((f-PI0-2)/20,0,1)**2; P.am[n_]=am0[n_]*(1-k_)+amf[n_]*k_; P.clt[n_]=clt0[n_]*(1-k_)+cltf[n_]*k_
        z_=np.load(AT+f"{f+1:04d}.npz")["l"]; sc_=(P.Zf!=0)&(z_<.05); P.am[sc_]=0; P.clt[sc_]=0
        s.frame_set(f+10); F1,z=fir_la(f,None); l=P.l.copy(); F0,z0=fir_la(max(f-1,f0-1),l); F2,z2=fir_la(f+1,l); h.pune(F1,rz,np.clip((F2-F0)/2*FPS,-12,12))
        if hs:
            A,vii=tuns.pozitii(Xs,ss_,nasc,z["c_"+ce],z["R_"+ce],f); B,_=tuns.pozitii(Xs,ss_,nasc,z2["c_"+ce],z2["R_"+ce],f); hs.pune(A,np.where(vii,rz[fir]*GR,0),np.clip((B-A)*FPS,-12,12))
        print(ce,f-f0,round(randeaza(s,o),1),flush=True)
if __name__=="__main__":
    if sys.argv[1]=="sim": sim_atelier()
    else: ce=sys.argv[2]; a,b,p,k,n=map(int,sys.argv[3:8]); cadre_atelier(ce,a,b,p,k,n,float(sys.argv[8]),int(sys.argv[9]),sys.argv[10])
