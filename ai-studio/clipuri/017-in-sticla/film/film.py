"""film.py SCENĂ OUT q mostre [cadre]: scenele clipului, cu ingredientele scanate. 140 bpm, o bătaie = 12,857 cadre"""
from real import *
TT=lambda f:MO+f
def tex_pbr(nume,dos,sc,rug=1.,nor=.7,col=(1,1,1),umbra=1.):
    """material fotografiat (culoare, asprime, relief), proiectat pe obiect"""
    m=bpy.data.materials.new(nume); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; t=N.new("ShaderNodeTexCoord"); mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(sc,)*3; L.new(t.outputs["Object"],mp.inputs[0]); d=MO+dos+"/"; f=lambda k:[x for x in os.listdir(d) if x.endswith(k)][0]
    def im(k,nc):
        n=N.new("ShaderNodeTexImage"); n.image=bpy.data.images.load(d+f(k),check_existing=True); n.projection="BOX"; n.projection_blend=.25; L.new(mp.outputs[0],n.inputs[0]); 
        if nc: n.image.colorspace_settings.name="Non-Color"
        return n
    c=im("_Color.jpg",0); x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1; L.new(c.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*col,1); L.new(x.outputs[2],b.inputs["Base Color"]); r=im("_Roughness.jpg",1); mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=rug; L.new(r.outputs[0],mu.inputs[0]); L.new(mu.outputs[0],b.inputs["Roughness"]); h=im("_Displacement.jpg",1); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=nor; bu.inputs["Distance"].default_value=.06; L.new(h.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"]); return m
def spate_cald(loc,t,sx,sy,k,col):
    """lumină caldă din spate, văzută doar prin parfum; marginile sunt transparente, nu negre"""
    w=panou("spate",loc,t,sx,sy,k,col); w.visible_camera=False; w.visible_diffuse=False; m=w.data.materials[0]; N,L=m.node_tree.nodes,m.node_tree.links; e=[n for n in N if n.type=="EMISSION"][0]; T=N.new("ShaderNodeBsdfTransparent"); a=N.new("ShaderNodeAddShader"); L.new(e.outputs[0],a.inputs[0]); L.new(T.outputs[0],a.inputs[1]); L.new(a.outputs[0],N["Material Output"].inputs[0]); return w
def soare(s,k,dir,un=1.4,col=(1,.86,.68)): d=bpy.data.lights.new("soare","SUN"); d.energy=k; d.angle=math.radians(un); d.color=col; q=bpy.data.objects.new("soare",d); q.rotation_euler=Vector(dir).to_track_quat("Z","Y").to_euler(); s.collection.objects.link(q); return q
def frunze(s,r,dir,dist=16,n=26,tinta_=(0,3,3)):
    """umbre de frunze: ramuri care stau între soare și perete, nu se văd în cadru"""
    m=principled("frunza",Base_Color=(.02,.03,.01,1)); u=np.linspace(0,1,14); w=np.sin(np.pi*u**.8)*.30; X=np.concatenate([np.stack([u*2.2,w,u*0],1),np.stack([u*2.2,-w,u*0],1)]); F=[(i,i+1,14+i+1,14+i) for i in range(13)]; o=plasa("frunza",X,F,m); G=bpy.data.objects.new("ramura",None); s.collection.objects.link(G); d=Vector(dir).normalized()
    for k,q in enumerate(multe(o,n,"frunza",s)): q.parent=G; t=k/n*9-4.5; q.location=(t+.3*r.normal(),.6*math.sin(t*.8)+r.normal()*.25,0); q.rotation_euler=(r.uniform(-.7,.7),r.uniform(-.5,.5),(.9 if k%2 else -.9)+r.normal()*.35)
    G.location=Vector(tinta_)+d*dist; G.rotation_euler=d.to_track_quat("Z","Y").to_euler()
    for q in G.children: q.visible_camera=False; q.visible_glossy=False; q.visible_transmission=False
    return G
def piatra(s,cz=0.,r=2.3,h=1.6,col=(1,.93,.84)):
    """bloc rotund de travertin sub sticlă"""
    m=tex_pbr("travertin","trav",.22,.85,.55,col); P=[(0,-h),(r,-h),(r,-.05),(r-.05,0),(0,0)]; o=rot("bloc",P,m,None,160); o.location=(0,0,cz); return o
def lumea_sticlei(s,col=(.80,.55,.38),k=4.6,dir=(-.78,-.50,.50),podea=-1.6,ram=True):
    """perete tencuit, bloc de travertin, soare jos cu umbre de frunze"""
    hdri(s,"studio.hdr",.42,40); m=tex_pbr("tencuiala","tencuiala",.09,1.,.8,col); 
    bpy.ops.mesh.primitive_plane_add(size=80,location=(0,5.2,0),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(m); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,podea)); bpy.context.object.data.materials.append(m); q=soare(s,k,dir); G=frunze(s,np.random.default_rng(4),dir) if ram else None; return q,G
# ---- scenele
def sc_st(s):
    texturi(); O=sticla(tex=TX("100")); piatra(s); q,G=lumea_sticlei(s); panou("stg",(-4.,-.4,2.6),(0,0,2.2),1.,5.8,3.4,(1,.95,.88)); panou("dr",(3.9,.9,2.6),(0,0,2.2),.6,5.8,5,(1,.93,.84)); w=spate_cald((0,4.6,1.9),(0,0,2),3.6,5.6,.9,(1,.66,.30)); c=camera((0,-17,3),(0,0,2.6),92,4.); g0=G.rotation_euler.copy()
    def f(n):
        if n<400: d=zoom(n,[(-1,18.2),(0,18.6),(1,16.6),(2,13.4),(3,15.2),(3.62,4.3)]); k=S(n,B(3),B(3.55)); R=-9+7*ies(n,0,B(2),2)+5*ies(n,B(2),B(3),3); t=n/30
        else: d=zoom(n,[(57,13.),(58,20.8),(60,18.0),(62,19.0),(63.3,18.6)],14); k=0; R=26-28*ies(n,B(58),B(61),3)-7*S(n,B(62),B(64)); t=(n-B(64))/30
        G.rotation_euler=(g0[0]+.035*math.sin(1.5*t),g0[1],g0[2]+.05*math.sin(1.1*t)); z=max(3.22,3.22+(18.6-d)*.069); tinta(c,(0,-d,(z+.53)*(1-k)+2.8*k),(0,0,z*(1-k)+2.4*k),rul=2.0*k,foc=d-.9); O["R"].rotation_euler=(0,0,math.radians(R))
    return f
def sc_ca(s):
    """cafea: grămada adevărată, boabe aruncate în aer, o picătură în șanțul boabei din mijloc"""
    hdri(s,"studio.hdr",.55,-60); o=boaba_reala(); P=np.load(A+"gramada.npz")["P"]; P=P[np.argsort(P[:,2])]; L=multe(o,len(P)+1+34,"boaba",s); r=np.random.default_rng(12)
    for q,p in zip(L[1:],P): q.rotation_mode="QUATERNION"; q.scale=(1.04,)*3; q.location=p[:3]; q.rotation_quaternion=p[3:]
    e=L[0]; e.scale=(1.75,)*3; e.rotation_mode="XYZ"; H0=3.35; Z=[]
    for q in L[1+len(P):]: a=r.random()*6.283; R=r.uniform(2.6,6.2); ax=r.normal(0,1,3); q.rotation_mode="QUATERNION"; q.scale=(1.04,)*3; Z.append((q,R*math.cos(a)*.8,R*math.sin(a)*1.2,r.uniform(7,15),ax/np.linalg.norm(ax),r.uniform(-5,5),r.random()*6))
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(principled("fund",Base_Color=(.008,.003,.0015,1),Roughness=.5)); le=lentila((0,0,H0+.60),.34,umbra_clara(principled("ulei",Base_Color=(1,.93,.80,1),Roughness=0.,IOR=1.40,Transmission_Weight=1.),(.95,.9,.8))); lumina("cheie",(-7,5,11),(0,0,2),1500,1.6,1.6,(1,.87,.70)); lumina("contra",(8,-3,6),(0,0,2),900,1.2,6,(1,.62,.36)); c=camera((0,0,20),(0,0,H0),62,1.8)
    def f(n):
        t=(n-B(8))/30; d=zoom(n,[(7.5,18.),(8,15.),(9,11.),(10,14.2),(11,7.6),(12,8.8),(12.6,2.9)])
        for q,x,y,v,ax,w,ph in Z: u=t+.06; q.location=(x*(1+.25*u),y*(1+.25*u),max(1.2+v*u*.95-4.6*u*u,-3)); roteste(q,ax,ph+w*u)
        e.location=(0,0,H0-.25+.05*math.sin(t*2)); e.rotation_euler=(math.pi+.10*math.sin(t*1.3),.08*math.cos(t),math.radians(58-13*t)); le.location=(.02,0,H0+.30); i=.42*(1-S(n,B(8),B(12.2))); q=Vector((0,-math.sin(i)*d,H0+math.cos(i)*d)); c.location=q; z=(Vector((0,0,H0))-q).to_track_quat("-Z","Y").to_euler(); z.rotate_axis("Z",math.radians(10-7*t)); c.rotation_euler=z; c.data.dof.focus_distance=max(d-.75,.5)
    return f
def sc_tr(s):
    """trandafir: o roză scanată, cu rouă, într-un câmp de roze; intrăm în inima ei"""
    hdri(s,"studio.hdr",.60,150); o=roza_reala(); X=coord(o); c0=(X.max(0)+X.min(0))/2; X=(X-c0)/np.abs(X-c0)[:,:2].max(); ce=np.array([.03,.05,0]); pune_coord(o,X-ce); r=np.random.default_rng(8); L=multe(o,58,"roza",s); ap=umbra_clara(principled("apa",Base_Color=(1,1,1,1),Roughness=0.,IOR=1.33,Transmission_Weight=1.),(.95,.95,.95)); roua(o,75,r,ap,(.015,.040),.20,.10); G=bpy.data.objects.new("g",None); s.collection.objects.link(G); o.parent=G; o.scale=(4.3,)*3; k=0
    for q in L[1:]:
        a=k*2.399+.6; R=4.7+1.45*math.sqrt(k); q.location=(R*math.cos(a)*.86,R*math.sin(a)*1.12,-2.2-.20*R+r.uniform(-.5,.5)); q.scale=(r.uniform(3.2,4.2),)*3; q.rotation_euler=(r.uniform(-.4,.4)+.25*math.sin(a),r.uniform(-.4,.4)-.25*math.cos(a),r.random()*6.28); k+=1
    for q,p in((L[-1],(.3,-4.5,-2.7)),(L[-2],(-2.9,-5.9,-3.3)),(L[-3],(3.3,-5.6,-3.2))): q.location=p; q.rotation_euler=(.35,.1*p[0],p[0]*2)
    V=coord(o); z0=V[np.hypot(V[:,0],V[:,1])<.05][:,2].max()*4.3; le=lentila((0,0,z0+.04),.24,ap); le.parent=G; lumina("cheie",(-8,4,9),(0,0,0),1500,1.4,1.4,(1,.92,.84)); lumina("contra",(7,-6,5),(0,0,0),1100,1.2,5,(1,.55,.50)); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-6)); bpy.context.object.data.materials.append(principled("fund",Base_Color=(.02,.0006,.0015,1),Roughness=.7)); c=camera((0,0,20),(0,0,0),62,1.8)
    def f(n):
        t=(n-B(13))/30; d=zoom(n,[(12.5,26.),(13,19.),(14,12.5),(15,15.5),(16,8.2),(17,9.6),(18,5.8),(18.6,2.4)]); G.rotation_euler=(0,0,math.radians(-24+22*t)); i=.62*(1-S(n,B(13),B(18.3))); q=Vector((0,-math.sin(i)*d,z0+math.cos(i)*d)); c.location=q; c.rotation_euler=(Vector((0,0,z0*S(n,B(13),B(16))))-q).to_track_quat("-Z","Y").to_euler(); c.data.dof.focus_distance=max(d-.25,.4)
    return f
def sc_va(s):
    """vanilie: păstăi încrețite, una tăiată, cu semințe, pe cremă care se învârte"""
    hdri(s,"studio.hdr",.85,20); r=np.random.default_rng(5); m=mat_pastaie(); W=Vartej(crema_reala(),nr=360,nt=520,R=11); G=bpy.data.objects.new("g",None); s.collection.objects.link(G)
    PP=[(-1.9,-1.75,32,.16),(1.65,-2.15,-29,.30),(.1,-2.75,9,.20),(-.6,-4.3,-16,.36),(1.2,-5.6,24,.16),(3.9,.6,82,.22),(-3.9,1.2,101,.26),(.6,4.7,-11,.20),(-1.2,6.1,13,.30)]
    for k,(x,y,g,z) in enumerate(PP): o,X,fa=pastaie_reala(r,m,ln=11.5,g=.235,desc=k in(0,1)); o.rotation_euler=(r.uniform(-.04,.04),0,math.radians(g)); o.location=(x,y,z); o.parent=G; k in(0,1) and seminte(o,X,fa,2400,r,s)
    ng=principled("punct",Base_Color=(.012,.006,.004,1),Roughness=.4); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); g=bpy.context.object; ig=coord(g); fg=[tuple(p.vertices) for p in g.data.polygons]; bpy.data.objects.remove(g); PC=np.array([(.75+8.*r.random()**.8,r.random()*6.283,r.uniform(.010,.026)) for _ in range(900)]); pu=plasa("seminte_crema",np.zeros((900*len(ig),3)),[tuple(k*len(ig)+v for v in f) for k in range(900) for f in fg],ng)
    lumina("cheie",(-7,6,8),(0,0,0),1250,1.5,1.5,(1,.93,.82)); lumina("contra",(8,-5,5),(0,0,0),620,1.2,6,(1,.80,.58)); c=camera((0,0,20),(0,0,0),62,2.)
    def f(n):
        t=(n-B(19))/30; d=zoom(n,[(18.5,16.5),(19,14.2),(20,9.6),(21,12.2),(22,7.4),(23,8.8),(23.6,2.7)]); W.pune(-4.2*t); G.rotation_euler=(0,0,.12-.13*t)
        z=coord(W.o)[:,2].reshape(len(W.r),-1); nt=len(W.a); aa=PC[:,1]-4.2*t/3.1/(1+.25*PC[:,0]); i=np.minimum(np.searchsorted(W.r,PC[:,0]),len(W.r)-1); zz=z[i,((aa%6.28318)/6.28319*nt).astype(int)%nt]; pune_coord(pu,(np.stack([PC[:,0]*np.cos(aa),PC[:,0]*np.sin(aa),zz+.2*PC[:,2]],1)[:,None]+ig[None]*(PC[:,2:3]*np.array([[1,1.3,.5]]))[:,None]).reshape(-1,3))
        i=.50*(1-S(n,B(19),B(23))); c.location=(0,-d*math.sin(i),d*math.cos(i)); q=(-Vector(c.location)).to_track_quat("-Z","Y").to_euler(); q.rotate_axis("Z",.08*t); c.rotation_euler=q; c.data.dof.focus_distance=max(d-.1,.4)
    return f
def roi(s,nb=30,nr=9,nv=7,seed=21):
    """boabe, trandafiri și păstăi scanate, în aer, în jurul sticlei"""
    r=np.random.default_rng(seed); L=[]; o=boaba_reala()
    for q in multe(o,nb,"boaba",s): L.append([q,r.uniform(.17,.25),r.uniform(-3,3)])
    o=roza_reala(); X=coord(o); c0=(X.max(0)+X.min(0))/2; pune_coord(o,(X-c0)/np.abs(X-c0).max())
    for q in multe(o,nr,"roza",s): L.append([q,r.uniform(.50,.80),r.uniform(-1.4,1.4)])
    m=mat_pastaie()
    for k in range(nv): o,X,fa=pastaie_reala(r,m,ln=9,g=.24); L.append([o,.27,r.uniform(-1.5,1.5)])
    for i,l in enumerate(L): ax=r.normal(0,1,3); a=i*2.399+r.normal()*.2; R=r.uniform(1.95,3.7); l+=[ax/np.linalg.norm(ax),r.random()*6.28,a,R,r.uniform(-.1,6.1),r.uniform(.6,1.1)]; l[0].scale=(l[1],)*3
    def pune(t,ex=1.,ro=0.):
        for o,sc,w,ax,ph,a,R,z,v in L:
            g=a+ro*v+.22*t*v; y=R*ex*math.sin(g); x=R*ex*math.cos(g); h=2.2+(z-2.2)*ex; h+=S(-y,-.3,.7)*(1-S(abs(x),1.2,2.1))*((-.45 if z<3 else 5.6)-h); o.location=(x,y,h+.10*math.sin(1.3*t+ph)); roteste(o,ax,ph+w*t)
    return pune
def sc_fi(s):
    """ieșim din sticlă; ingredientele explodează în jurul ei și plutesc"""
    texturi(); O=sticla(tex=TX("100")); piatra(s,r=2.0); lumea_sticlei(s,(.60,.055,.045),4.2,ram=False); panou("stg",(-4.,-.4,2.6),(0,0,2.2),1.,5.8,5,(1,.95,.88)); panou("dr",(3.9,.9,2.6),(0,0,2.2),.6,5.8,7,(1,.93,.84)); w=spate_cald((0,4.6,1.9),(0,0,2),3.6,5.6,1.3,(1,.62,.25)); R=roi(s); c=camera((0,-17,3),(0,0,3),88,3.)
    def f(n):
        t=(n-B(36))/30; d=zoom(n,[(35.4,6.),(36,18.4),(38,16.2),(40,19.4),(42,15.4),(43.6,17.6)]); R(t*.55,.10+.90*ies(n,B(35.8),B(37.6),3.2)+.05*t,1.1*ies(n,B(36),B(39),3)+.9*S(n,B(41.8),B(43))); O["R"].rotation_euler=(0,0,math.radians(30*(1-ies(n,B(36),B(44),2.2))-4)); tinta(c,(0,-d,3.5),(0,0,3.12),rul=5*math.exp(-t*2.4)*math.cos(t*5),foc=d-1)
    return f
CUL=dict(m1=(.34,.13,.055),m2=(.60,.05,.045),m3=(.95,.76,.50))
def sc_m(k):
    def g(s):
        """aceeași sticlă în lumea fiecărui ingredient; tăietură pe bătaie, camera înainte și înapoi"""
        texturi(); O=sticla(tex=TX("100")); r=np.random.default_rng(3); lumea_sticlei(s,CUL[k],4.4,ram=k=="m3"); panou("stg",(-4.,-.4,2.6),(0,0,2.2),1.,5.8,5,(1,.95,.88)); panou("dr",(3.9,.9,2.6),(0,0,2.2),.6,5.8,7,(1,.93,.84)); w=spate_cald((0,4.6,1.9),(0,0,2),3.6,5.6,1.2,(1,.64,.28))
        if k=="m1":
            P=np.load(A+"gramada.npz")["P"]; o=boaba_reala(); e=.36
            for q,p in zip(multe(o,len(P),"boaba",s),P): q.rotation_mode="QUATERNION"; q.scale=(1.04*e,)*3; q.location=(p[0]*e,p[1]*e*.62-.7,p[2]*e-.42+.06*math.hypot(p[0],p[1])*-.3); q.rotation_quaternion=p[3:]
        if k=="m2":
            o=roza_reala(); X=coord(o); c0=(X.max(0)+X.min(0))/2; pune_coord(o,(X-c0)/np.abs(X-c0).max())
            for i,q in enumerate(multe(o,22,"roza",s)): a=i*2.399; R=1.75+.42*math.sqrt(i); e=r.uniform(.72,1.0); q.scale=(e,)*3; q.location=(R*math.cos(a)*1.05,R*math.sin(a)*.9,-.30-.14*R+r.uniform(-.1,.15)); q.rotation_euler=(.45*math.sin(a)+.25,-.45*math.cos(a),r.random()*6.28)
        if k=="m3":
            m=mat_pastaie(); 
            for i in range(17): o,X,fa=pastaie_reala(r,m,ln=9.5,g=.24); a=r.uniform(-.35,.35)+(0 if i%2 else .5); o.scale=(.62,)*3; o.location=(r.uniform(-1.3,1.3),-1.5+.24*(i%13),-.62+.11*(i%5)); o.rotation_euler=(0,0,a)
            
        c=camera((0,-17,3),(0,0,3),88,4.)
        def f(n):
            b=int((n+.001)//(90/7)); u=(n-B(b))/12.857; d=(19.4-5.2*ies(u,0,1,3)) if b%2==0 else (13.4+5.6*ies(u,0,1,3)); O["R"].rotation_euler=(0,0,math.radians((-1)**b*(24-20*ies(u,0,1,2.4)))); tinta(c,(0,-d,3.4),(0,0,2.85+.1*(18.6-d)/6),rul=(-1)**b*2.2*(1-u),foc=d-1)
        return f
    return g
def sc_pr(s):
    texturi(); lumea_sticlei(s,(.80,.50,.33),4.6); panou("stg",(-5.4,-.4,2.6),(0,0,2.2),1.,5.8,4,(1,.95,.88)); panou("dr",(5.3,.9,2.6),(0,0,2.2),.6,5.8,6,(1,.93,.84)); BB=[]
    for x,e,tx,h in((-1.42,.80,"50",1.6),(1.42,1.,"100",1.6)): O=sticla(tex=TX(tx)); O["R"].location=(x,0,0); O["R"].scale=(e,)*3; BB.append(O["R"]); p=piatra(s,r=1.30,h=h); p.location=(x,0,0); w=spate_cald((x*1.2,4.6,1.7),(x,0,1.7),2.4,4.6,.9,(1,.66,.30))
    c=camera((0,-26,3),(0,0,3),92)
    def f(n):
        d=zoom(n,[(51.6,17.),(52,27.),(54,23.),(56,25.8),(57.5,24.4)],12)
        for i,q in enumerate(BB): q.rotation_euler=(0,0,math.radians((1,-1)[i]*(34-31*ies(n,B(52)-2,B(54.4),3)))); q.location.z=(1.6*(1-ies(n,B(52)-1+i*3,B(53)+i*3,3)))*(n<B(54))
        tinta(c,(0,-d,3.6),(0,0,2.55))
    return f
SCN=dict(st=(0,58),li=(46,109),ca=(97,173),tr=(161,250),va=(238,314),pi=(303,410),fi=(456,566),m1=(566,669),m2=(566,669),m3=(566,669),pr=(668,746),st2=(745,823))
FN=dict(st=sc_st,st2=sc_st,li=sc_li,ca=sc_ca,tr=sc_tr,va=sc_va,pi=sc_pi,fi=sc_fi,m1=sc_m("m1"),m2=sc_m("m2"),m3=sc_m("m3"),pr=sc_pr)
MISCA=("boaba","petala","pastaie","bula","Sphere","picatura","roza","lentila","punct")
if __name__=="__main__":
    k,out,q,sp=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); L=[int(x) for x in (os.environ.get("LISTA") or sys.argv[5]).split(",")]; os.makedirs(out,exist_ok=True); s=baza(q,sp); s.world.node_tree.nodes["Mix Shader"]; s.render.image_settings.file_format="OPEN_EXR"; s.render.image_settings.color_depth="16"; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; f=FN[k](s); ST=set()
    def pozitii(M): return [(tuple(o.location),tuple(o.rotation_quaternion if o.rotation_mode=="QUATERNION" else o.rotation_euler),tuple(o.scale)) for o in M]
    for n in L:
        t=time.time(); M=[o for o in bpy.data.objects if o.type in("EMPTY","CAMERA") or o.name.startswith(MISCA)]
        for o in M: o.animation_data_clear()
        f(n-1); a=pozitii(M); f(n+1); b=pozitii(M); M=[o for o,x,y in zip(M,a,b) if x!=y]   # chei doar pentru ce se mișcă
        for m in(n-1,n+1,n):
            f(m)
            for o in M: o.keyframe_insert("location",frame=m); o.keyframe_insert("rotation_quaternion" if o.rotation_mode=="QUATERNION" else "rotation_euler",frame=m); o.name.startswith("picatura") and o.keyframe_insert("scale",frame=m)
        s.frame_set(n); f(n); s.render.filepath=f"{out}/{n:04d}.exr"; bpy.ops.render.render(write_still=True); print("cadru",k,n,len(M),round(time.time()-t,1),flush=True)
