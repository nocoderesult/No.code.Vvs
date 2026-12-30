"""film4k.py SCENĂ OUT q mostre cadre: varianta 4K. Cutia, ridicarea sticlei, cele patru ingrediente și rotirea de la drop sunt noi; restul vine din film.py"""
from film import *
Rz=lambda g:Quaternion((0,0,1),math.radians(g)); Ry=lambda g:Quaternion((0,1,0),math.radians(g)); Rx=lambda g:Quaternion((1,0,0),math.radians(g))
def aseaza(R,centru,q,h=2.0):
    """sticla se mișcă din mijlocul ei, nu din fund"""
    R.rotation_mode="QUATERNION"; R.rotation_quaternion=q; R.location=Vector(centru)-q@Vector((0,0,h))
def expira(x,a,b): return ies(x,a,b,3.2)
def hartie_noua(G):
    X=np.load(GEN+"hartie.npz")["X"].astype(np.float32); m=mat_hartie(); N=m.node_tree.nodes; N["Principled BSDF"].inputs["Roughness"].default_value=.50
    # cute fine, ca la hârtia de mătase strânsă în pumn: fețe mici, cu muchii
    L=m.node_tree.links; tc=N.new("ShaderNodeTexCoord"); wn=N.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value=1.6; wn.inputs["Detail"].default_value=3; L.new(tc.outputs["Object"],wn.inputs["Vector"]); mxv=N.new("ShaderNodeVectorMath"); mxv.operation="MULTIPLY_ADD"; mxv.inputs[1].default_value=(.8,.8,.8); L.new(wn.outputs["Color"],mxv.inputs[0]); L.new(tc.outputs["Object"],mxv.inputs[2]); pv=None
    for sc_,di in((2.6,.16),(6.5,.055)):
        vo=N.new("ShaderNodeTexVoronoi"); vo.feature="F1"; vo.distance="MANHATTAN"; vo.inputs["Scale"].default_value=sc_; L.new(mxv.outputs[0],vo.inputs["Vector"]); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.75; bu.inputs["Distance"].default_value=di; L.new(vo.outputs["Distance"],bu.inputs["Height"]); pv and L.new(pv.outputs[0],bu.inputs["Normal"]); pv=bu
    L.new(pv.outputs[0],N["Principled BSDF"].inputs["Normal"]); fo=[]
    x0=X[0]; Y=[]
    for ro,ku,dz in((0,1.35,.05),(1,2.3,.35),(0,2.6,.95)):   # aceeași foaie, întoarsă și ridicată: umple cutia până peste margine, dar lasă loc sticlei
        x=x0.copy()[::-1 if ro else 1,::-1 if ro else 1]; x[...,0]*=-1 if ro else 1; x[...,1]*=-1 if ro else 1; x[...,2]=.12+(x[...,2]-.15)*ku+dz; d=np.hypot(x[...,1],np.maximum(np.abs(x[...,0]+.35)-1.75,0)*.9); g=np.sqrt(np.maximum(1.17**2-np.minimum(d,1.17)**2,0)); x[...,2]=np.where(d<1.17,np.minimum(x[...,2],np.maximum(1.44-g,.12+.02*dz)),x[...,2]+.55*np.clip((d-1.17)/.6,0,1)*(dz>.2)); Y.append(x)
    for i,x in enumerate(Y):
        o=plasa(f"hartie{i}",x.reshape(-1,3),grila(*x.shape[:2]),m); o.parent=G; d=o.modifiers.new("n","SUBSURF"); d.levels=d.render_levels=1; k=o.modifiers.new("g","SOLIDIFY"); k.thickness=.008; fo.append(o)
    return fo
def sc_cu(s):
    """b4–b8: de deasupra, pe capacul cu numele. Capacul se dă pe spate, din cutie iese lumină, camera coboară în față, iar sticla se ridică, se îndreaptă și face o rotire întreagă până cu eticheta la noi"""
    G,H=cutie_postala(s); FO=hartie_noua(G); O=sticla50(); R=O["R"]; hdri(s,"studio.hdr",.05,40)
    m=principled("masa",Base_Color=(.016,.009,.006,1),Roughness=.22,Coat_Weight=.3); bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(m)
    fundal((.30,.125,.042),(.010,.004,.002),1.,9.,(.5,.56),.62,46)
    lumina("cheie",(-6.5,-7.5,9.5),(0,0,3.6),900,1.5,2.6,(1,.84,.66)); lumina("contra",(6.5,5.5,8.5),(0,0,4.),1500,1.2,4,(1,.62,.34)); lumina("contra2",(-6.5,5.,6.5),(0,0,4.),900,1.,4,(1,.70,.44)); panou("stg",(-3.9,-.6,5.2),(0,0,5.),.8,6.4,6,(1,.86,.68)); panou("dr",(3.7,.8,5.2),(0,0,5.),.5,6.4,8,(1,.80,.60)); w=spate_cald((0,3.4,5.),(0,0,5.),3.4,5.,.8,(1,.62,.28))
    g=lumina("miez",(0,0,.55),(0,0,8),1,3.6,2.4,(1,.70,.38)); g.visible_camera=False; g2=lumina("miez2",(0,.6,2.6),(0,-.3,6),1,3.,1.6,(1,.66,.34)); g2.visible_camera=False
    c=camera((0,-9,12),(0,0,2.3),60,.9)
    def f(n):
        b=n*7/90.; u=S(b,4.02,5.5); H.rotation_euler=(math.radians(-158*u-5*math.sin(math.pi*min(max((b-5.4)/1.1,0),1))*math.exp(-1.5*max(b-5.4,0))),0,0)
        for i,o in enumerate(FO): o.scale=(1,1,.50+.50*ies(b,4.5+.08*i,5.9+.1*i,3)+.05*math.exp(-3*max(b-5.2,0))*math.sin(9*max(b-5.2,0)))
        L=S(b,4.1,4.9); g.data.energy=1+42*L*(1-.55*S(b,6.,7.6)); g2.data.energy=1+26*S(b,4.6,5.6)*(1-.6*S(b,6.4,7.8))
        v=S(b,4.9,7.0); e=expira(b,4.9,8.0); til=90*(1-S(b,4.95,6.35)); sp=-90+450*(1-(1-min(max((b-4.95)/3.45,0),1))**2.5)
        aseaza(R,(.0+.05*v,-.15*v,1.44+4.25*(.35*v+.65*e)+.12*S(b,7.2,8.4)),Ry(til)@Rz(sp-6))
        k=S(b,4.0,6.7); p=calea((0,-8.6,15.2),(0,-15.9,4.3),k); t=calea((0,-.25,2.2),(0,0,5.05),S(b,4.25,6.6)); d=S(b,6.2,8.); tinta(c,calea(p,(0,-14.9,4.4),d),t,foc=(Vector(p)-Vector(t)).length-1.0)
    return f
# ---- ingredientele: pocnesc pe bătaie lângă obiectiv, apoi se strâng în vârtej în jurul sticlei care se învârte
IG=dict(ca=dict(b=8,c0=(.33,.135,.045),c1=(.014,.006,.003),w=(1,.62,.30)),tr=dict(b=12,c0=(.36,.012,.020),c1=(.018,.0008,.002),w=(1,.50,.34)),va=dict(b=16,c0=(.62,.34,.135),c1=(.060,.024,.008),w=(1,.76,.42)),am=dict(b=20,c0=(.66,.235,.030),c1=(.030,.007,.002),w=(1,.58,.20)))
def firimituri(s,n,r,mat,nume,sub=1,turt=(1,.8,.7)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); g=bpy.context.object; g.name=nume; X=coord(g); pune_coord(g,X*(1+r.normal(0,.22,(len(X),1)))*np.array(turt)) if sub<3 else None; g.data.materials.append(mat); g.data.polygons.foreach_set("use_smooth",[sub>=3]*len(g.data.polygons)); return multe(g,n,nume,s)
def centrat(o):
    X=coord(o); c=(X.max(0)+X.min(0))/2; pune_coord(o,(X-c)/np.linalg.norm(X-c,axis=1).max()); return o
def tub(nume,P,g,m,nv=56,bat=1.):
    """tub neted pe un drum, cu grosimea g în fiecare punct"""
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.zeros_like(P); n=np.array([0.,0,1.])
    for i,t in enumerate(T): n=n-t*(n@t); n/=np.linalg.norm(n); N[i]=n
    Q=np.cross(T,N); v=np.linspace(0,2*np.pi,nv,endpoint=False); X=P[:,None]+g[:,None,None]*(N[:,None]*np.cos(v)[None,:,None]*bat+Q[:,None]*np.sin(v)[None,:,None]); return plasa(nume,X.reshape(-1,3),grila(len(P),nv,True),m)
def pastaie_mata():
    """piele de păstaie: maro închis, uleioasă doar pe creste, nu lucioasă ca metalul"""
    m=mat_pastaie()
    for b in m.node_tree.nodes:
        if b.type=="BSDF_PRINCIPLED": b.inputs["Coat Weight"].default_value=.06; b.inputs["Specular IOR Level"].default_value=.22; [m.node_tree.links.remove(l) for l in list(b.inputs["Roughness"].links)]; b.inputs["Roughness"].default_value=.52
    return m
def crema_vartej(r,m):
    """cremă de vanilie aruncată în aer: trece prin față doar pe sub etichetă și peste umăr, urcă pe la spate, cu picături desprinse la capete"""
    L=[]
    for a0,a1,z0,z1,R0,R1,gr in((-215,150,-.55,4.55,2.0,1.75,.30),(-20,215,-.35,3.3,2.45,2.3,.19),(120,300,3.4,5.35,1.55,1.9,.15)):
        t=np.linspace(0,1,520); a=np.radians(a0+(a1-a0)*t); spate=np.cumsum(np.clip(np.sin(a)+.25,0,1)**1.2+.03); spate/=spate[-1]; h=z0+(z1-z0)*spate; R=R0+(R1-R0)*t+.10*np.sin(t*13+a0); h=h+.10*np.sin(t*10+a0)
        g=gr*(.34+.40*(.5+.5*np.sin(t*17+a0))**2+.30*(.5+.5*np.sin(t*31+2*a0))**3)*np.clip(t/.05,0,1)**.5*np.clip((1-t)/.05,0,1)**.5+.004; L.append(tub("crema",np.stack([R*np.cos(a),R*np.sin(a),h],1),g,m))
        for cap,s_ in((0,-1),(-1,1)):
            for q in range(5): d=(q+1)*.12+.1*r.random(); aa=a[cap]+s_*d; bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=gr*.42*(1-.15*q)*r.uniform(.5,1.1)); o=bpy.context.object; o.name="crema"; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); X=coord(o); pune_coord(o,X*np.array([1.25,1,.95])+np.array([R[cap]*math.cos(aa),R[cap]*math.sin(aa),h[cap]+r.normal()*.10])); L.append(o)
    return L
def ambra_limpede(dens):
    """miere întărită: limpede la margini, aurie în miez"""
    m=mat_ambra(dens,(1.,.64,.05)); 
    for n in m.node_tree.nodes:
        if n.type=="BUMP": n.inputs["Strength"].default_value=.07
        if n.type=="MAP_RANGE": n.inputs["To Min"].default_value=.015; n.inputs["To Max"].default_value=.07
    return m
def sc_i(k):
    I=IG[k]; b0=I["b"]
    def sc(s):
        r=np.random.default_rng(dict(ca=5,tr=8,va=3,am=9)[k]); O=sticla50(); R=O["R"]; hdri(s,"studio.hdr",.16 if k!="va" else .30,40); fundal(I["c0"],I["c1"],1.,10.,(.5,.52),.60,40)
        lumina("cheie",(-5.5,-9,7.),(0,-3,2.2),1050,1.4,2.4,(1,.88,.74)); lumina("contra",(6.,4.6,6.5),(0,-1,2.4),1500,1.,3.4,(1,.74,.50)); lumina("contra2",(-6.,3.6,1.),(0,-2,2.4),900,1.,3.4,I["w"]); lumina("jos",(1.5,-7.,-3.5),(0,-4,2.2),260,2.,2.,I["w"]); panou("stg",(-4.2,-.4,2.4),(0,0,2.2),.8,5.8,6,(1,.88,.72)); panou("dr",(3.9,.9,2.6),(0,0,2.2),.5,5.8,8,(1,.86,.70)); spate_cald((0,4.4,1.9),(0,0,2),3.4,5.2,.9,I["w"])
        P=[]; H=[]; cr=[]   # P: [obiect, mărime la pocnet, mărime în vârtej]; H: cel mare din față
        if k=="ca":
            o=centrat(boaba_reala()); Q=multe(o,96,"boaba",s); H=[(Q[0],1.40,.30,(1.05+math.pi,.25,.5))]; P=[[q,a:=r.uniform(.30,.62),r.uniform(.20,.30)] for q in Q[1:]]; m=principled("zat",Base_Color=(.045,.014,.005,1),Roughness=.7); P+=[[q,a:=.012+.045*r.random()**2.5,a] for q in firimituri(s,900,r,m,"zat")]
        if k=="tr":
            o=roza_reala(); catifea(o); X=coord(o); c0=(X.max(0)+X.min(0))/2; pune_coord(o,(X-c0)/np.abs(X-c0).max()); Q=multe(o,8,"roza",s); H=[(Q[0],1.75,.62,(0,0,0))]; P=[[q,r.uniform(.45,.7),r.uniform(.40,.58)] for q in Q[1:]]; P+=[[l[0],r.uniform(.55,.95),r.uniform(.42,.62)] for l in petale(46,r,None,None)]; [setattr(n.color_ramp.elements[j],'color',c) for n in bpy.data.materials['petala'].node_tree.nodes if n.type=='VALTORGB' for j,c in enumerate(((.10,.0008,.004,1),(.40,.006,.014,1)))]; P+=[[q,a:=.012+.055*r.random()**2.2,a] for q in firimituri(s,240,r,apa(),"pic",3)]
        if k=="va":
            m=pastaie_mata(); H=[]; 
            for j in range(11): o,X,fa=pastaie_reala(r,m,ln=6.6,g=.25,desc=j in(1,3)); j in(1,3) and seminte(o,X,fa,1100,r,s); (H.append((o,.66,.27,(0,0,(-.30,-.13,.03,.17,.33)[j]-.98))) if j<5 else P.append([o,r.uniform(.40,.65),r.uniform(.20,.29)]))
            mc=crema_reala(); cr=crema_vartej(r,mc); P+=[[q,a:=.02+.13*r.random()**2.4,a] for q in firimituri(s,130,r,mc,"strop",3)]; m2=principled("negru",Base_Color=(.008,.004,.002,1),Roughness=.35); P+=[[q,a:=.010+.012*r.random(),a] for q in firimituri(s,700,r,m2,"samanta2")]
        if k=="am":
            ma=ambra_limpede(.62); mc=ambra_limpede(.95); lumi=spate_cald((0,-3.7,2.4),(0,-9,2.4),4.2,4.6,1.,(1,.72,.12)); F=[bucata(j,ma if j==11 else mc,6 if j==11 else 5) for j in(11,4,7,9,14)]; incluziuni(F[0],64,2,s); H=[(F[0],1.70,.58,(.9,.3,.4))]; P=[[F[1+j%4] if j<4 else (lambda o:(s.collection.objects.link(o),o)[1])(bpy.data.objects.new("ambra",F[1+j%4].data)),(a:=.12+.55*r.random()**1.8),min(a,.36)] for j in range(44)]; P+=[[q,a:=.010+.035*r.random()**2,a] for q in firimituri(s,420,r,mc,"ciob")]
        for o,_,_ in P: o.visible_shadow=False
        Z=[]
        for i,(o,a,b) in enumerate(P):
            g=i*2.39996+r.normal()*.3; d=np.array([math.cos(g),r.uniform(-.55,.75),math.sin(g)*1.45]); mic=a<.13; Z.append(dict(o=o,a=a,b=b,d=d/np.linalg.norm(d)*np.array([1,1,1.1]),r0=r.uniform(.2,1.) if mic else r.uniform(.7,1.2),r1=r.uniform(.8,5.2)**1. if mic else r.uniform(1.0,4.3),g=r.random()*6.283,R=r.uniform(1.75,3.5) if mic else r.uniform(1.95,3.3),z=r.uniform(-1.2,5.6),w=r.uniform(.8,1.25),ax=Vector(r.normal(0,1,3)).normalized(),ph=r.random()*6.28,sp=r.uniform(-1,1)*(3.2 if mic else 2.),dt=r.uniform(-.25,.35)))
        A=Vector((0,-5.6,2.35)); c=camera((0,-15,2.6),(0,0,2.2),66,.30); sens=1 if k in("ca","va") else -1
        def f(n):
            b=n*7/90.-b0; t=(n-b0*90/7.)/30.; e=ies(b,-.16,2.1,3.6); an=math.radians(sens*(-7+7*S(b,1.3,2.9))); A.x=5.6*math.tan(an)
            for q in Z:
                m=S(b,1.55+q["dt"],2.65+q["dt"]); e1=q["r0"]+q["r1"]*e; pa=A+Vector((q["d"]*e1).tolist())+Vector((0,0,-.10*t*t)); g=q["g"]+sens*(q["w"]*(1.1*t+1.6*ies(b,1.6,4.,2.)+.8*S(b,3.3,4.6))); Rr=q["R"]*(1.5-.5*S(b,1.6,3.0)); pb=Vector((Rr*math.cos(g),Rr*math.sin(g),q["z"]+.25*t))
                if pb.y<0 and abs(pb.x)<1.25 and q["b"]>.13: pb.z=pb.z+((-.75 if pb.z<2.2 else 5.0)-(.35 if k=='va' and pb.z<2.2 else 0)+(.75 if k=='va' and pb.z>=2.2 else 0)-pb.z)*S(1.25-abs(pb.x),0,.6)   # nimic mare nu trece prin fața etichetei
                q["o"].location=pa.lerp(pb,m); z=(q["a"]+(q["b"]-q["a"])*m)*(1-m*(q["b"]<=.13)*(pb.y<.2)*S(1.45-abs(pb.x),0,.3)); q["o"].scale=(z,)*3; roteste(q["o"],q["ax"],q["ph"]+q["sp"]*(t+1.2*e))
            for j,(o,a,bb,eu) in enumerate(H):
                m=S(b,1.50+.10*j,2.55+.10*j); u=(j+.4)*2.1; g=(-.9 if sens>0 else 4.04)+u+sens*(1.7*ies(b,1.6,4.,2.)+.5*t); pb=Vector((2.05*math.cos(g),2.05*math.sin(g),((-1.25,5.7,-1.5,6.1,-.95) if k=='va' else (.35,4.3,2.6,.35,4.3))[j])); pa=A+Vector((0,-.28*j if k=='va' else 0,.10+.05*t)); side=Vector((sens*2.6*math.sin(math.pi*m),-.8*math.sin(math.pi*m),0)); o.location=pa.lerp(pb,m)+side; o.scale=((a*(.62+.38*ies(b,-.25,1.5,3.4)))*(1-m)+bb*m,)*3; o.rotation_mode="QUATERNION"
                if k=="tr": q0=(Vector((.10*math.sin(t*.9),-1,.16)).to_track_quat("Z","Y"))@Rz(-58+44*ies(b,-.25,1.6,3)+24*t+60*m)
                elif k=="va": q0=Quaternion((0,1,0),-.98+(eu[2]+.98)*(.25+.75*ies(b,-.25,1.6,3))-.55*(1-ies(b,-.25,1.7,3))+.16*t+1.2*m)@Rx(5*j-10+9*t)
                else: q0=Rx(math.degrees(eu[0])-34*(1-ies(b,-.25,1.7,3))+10*t)@Ry(math.degrees(eu[1])-46*(1-ies(b,-.25,1.7,3))+26*t+70*m)@Rz(math.degrees(eu[2]))
                o.rotation_quaternion=q0
            if k=='am': [setattr(x.inputs[1],'default_value',1.25*(1-S(b,1.45,1.95))) for x in lumi.data.materials[0].node_tree.nodes if x.type=='MATH']
            sp=-8-400*(1-ies(b,1.25,3.55,2.6))*1.+6*(t-1.)+130*max(0,(b-3.35)/.65)**2.2; q=Ry(5*math.sin(t*1.7)*(1-S(b,2.4,3.4)))@Rz(sens*sp if sens>0 else -sp-16); aseaza(R,(0,.0,2.1+.10*math.sin(t*2)),q)
            for j,o in enumerate(cr): o.rotation_euler=(0,0,-sens*(2.9*(1-ies(b,.2,3.0,2.2))-.10*(b-3))); z=.55+.45*S(b,1.3,2.6); o.scale=(1.9-.9*S(b,1.2,2.7),)*2+(1.15-.15*S(b,1.2,2.7),)
            d=15.2-1.7*ies(b,-.4,2.,3)+.6*S(b,1.5,2.7)-.9*S(b,2.7,4.); foc=(d+A.y-.9)*(1-S(b,1.35,2.0))+(d-1.0)*S(b,1.35,2.0); tinta(c,(d*math.sin(an),-d*math.cos(an),2.5),(0,0,2.25),rul=sens*2.5*(1-S(b,.0,2.6)),foc=foc)
        return f
    return sc
def sc_ce2(s):
    """drop-ul: sticla intră învârtindu-se pe soclu, iar cafeaua, trandafirii, vanilia și ambra se rotesc cu ea; totul se liniștește și plutește"""
    r=np.random.default_rng(12); O=sticla50(); R=O["R"]; soclu(s,1.9,.5,(.045,.022,.014)); hdri(s,"studio.hdr",.10,40); fundal((.40,.105,.040),(.012,.003,.003),1.,11.,(.5,.56),.62,46)
    m=principled("masa",Base_Color=(.020,.008,.006,1),Roughness=.16,Coat_Weight=.4); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.5)); bpy.context.object.data.materials.append(m)
    lumina("cheie",(-5.5,-8.5,7.5),(0,0,2.2),1150,1.5,2.6,(1,.87,.72)); lumina("contra",(6.,5.,7.),(0,0,2.4),1700,1.2,3.4,(1,.66,.40)); lumina("contra2",(-6.,4.,3.),(0,0,2.4),1100,1.,3.4,(1,.50,.30)); panou("stg",(-4.4,-.4,2.4),(0,0,2.2),.8,5.8,6,(1,.88,.72)); panou("dr",(4.2,.9,2.6),(0,0,2.2),.5,5.8,8,(1,.86,.70)); spate_cald((0,5.0,1.9),(0,0,2),3.2,5.2,.95,(1,.68,.34))
    P=[]; o=centrat(boaba_reala()); P+=[(q,r.uniform(.17,.27)) for q in multe(o,34,"boaba",s)]
    o=roza_reala(); catifea(o); X=coord(o); c0=(X.max(0)+X.min(0))/2; pune_coord(o,(X-c0)/np.abs(X-c0).max()); RZ=multe(o,5,"roza",s); P+=[(l[0],r.uniform(.34,.52)) for l in petale(16,r,None,None)]; [setattr(n.color_ramp.elements[k],"color",c) for n in bpy.data.materials["petala"].node_tree.nodes if n.type=="VALTORGB" for k,c in enumerate(((.10,.0008,.004,1),(.40,.006,.014,1)))]
    mp=pastaie_mata(); P+=[(pastaie_reala(r,mp,ln=6.4,g=.23)[0],r.uniform(.24,.31)) for _ in range(7)]
    mc=ambra_limpede(1.1); F=[bucata(j,mc,5) for j in(4,7,9,14)]; P+=[(f,r.uniform(.24,.38)) for f in F]; 
    for j in range(9): q=bpy.data.objects.new("ambra",F[j%4].data); s.collection.objects.link(q); P.append((q,r.uniform(.12,.34)))
    P+=[(q,.010+.03*r.random()**2) for q in firimituri(s,220,r,principled("zat",Base_Color=(.045,.014,.005,1),Roughness=.7),"zat")]; r.shuffle(I:=list(range(len(P)))); Z=[]
    GR=[(196,1.95,.55,.74),(-14,2.05,.42,.80),(158,2.35,3.35,.56),(24,2.45,2.35,.60),(74,2.7,4.2,.60)]
    for k,i in enumerate(I):
        o,a=P[i]; o.visible_shadow=a>.1; f=(k*.618034)%1; g=math.radians(-52+f*284); Z.append(dict(o=o,a=a,g=g,R=r.uniform(1.75,3.4),z=.25+4.7*((k*.7548777+.31)%1)-(.0 if a>.1 else .3),ax=Vector(r.normal(0,1,3)).normalized(),ph=r.random()*6.28,sp=r.uniform(-.8,.8)))
    c=camera((0,-16,3),(0,0,3),66,.55)
    def f(n):
        b=n*7/90.; t=(n-B(32))/30.; w=1-ies(b,31.6,36.6,3.); 
        for q in Z: g=q["g"]+.045*t-6.6*w; Rr=q["R"]*(1+.35*w); q["o"].location=(Rr*math.cos(g),Rr*math.sin(g),q["z"]+.09*math.sin(1.2*t+q["ph"])+.5*w*math.sin(q["ph"])); q["o"].scale=(q["a"],)*3; roteste(q["o"],q["ax"],q["ph"]+q["sp"]*t+3*w)
        for (gg,Rr,z,a),o in zip(GR,RZ): g=math.radians(gg)+.045*t-6.6*w; Rr=Rr*(1+.35*w); o.location=(Rr*math.cos(g),Rr*math.sin(g),z+.07*math.sin(t+gg)); o.scale=(a,)*3; o.rotation_mode="QUATERNION"; o.rotation_quaternion=(Vector((math.cos(g)*.55,-1,.35)).to_track_quat("Z","Y"))@Rz(gg+9*t)
        u=S(b,31.8,43.8); d=17.4-2.1*ies(b,31.7,35.5,3)-.9*u+.9*S(b,42.6,44); R.rotation_euler=(0,0,math.radians(-15+1.6*t-560*w)); an=math.radians(-5+7*u); tinta(c,(d*math.sin(an),-d*math.cos(an),3.55),(0,0,3.12),foc=d-1.0)
    return f
FN.update(ce=sc_ce2,cu=sc_cu,**{k:sc_i(k) for k in IG})
if __name__=="__main__": ruleaza(FN)
