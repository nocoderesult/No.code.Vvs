"""lumi.py SCENĂ OUT q mostre [cadre]: lumile din sticlă. 140 bpm, 30 cadre pe secundă: o bătaie = 12,857 cadre; B(b) = cadrul bătăii b"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from proba import *
B=lambda b:b*90/7.
def S(x,a,b): x=min(max((x-a)/(b-a),0.),1.); return x*x*(3-2*x)
def ies(x,a,b,p=4): x=min(max((x-a)/(b-a),0.),1.); return 1-(1-x)**p
def mix(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
def zoom(n,L,dur=9,p=4):
    """L=[(bătaie, distanță)]: la fiecare lovitură camera sare la distanța nouă și se așază; între lovituri plutește puțin în același sens"""
    d=math.log(L[0][1])
    for i,(b,v) in enumerate(L[1:]): d+=(math.log(v)-math.log(L[i][1]))*ies(n,B(b)-1,B(b)+dur,p)
    return math.exp(d)
def tinta(c,loc,t,rul=0.,foc=None,lens=None):
    c.location=loc; q=(Vector(t)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); q.rotate_axis("Z",math.radians(rul)); c.rotation_euler=q
    if foc: c.data.dof.focus_distance=foc
    if lens: c.data.lens=lens
def plasa(nume,X,F,mat,uv=None):
    m=bpy.data.meshes.new(nume); m.from_pydata(np.asarray(X).tolist(),[],F); m.polygons.foreach_set("use_smooth",[True]*len(F)); o=bpy.data.objects.new(nume,m); bpy.context.scene.collection.objects.link(o); m.materials.append(mat)
    if uv is not None: a=m.attributes.new("v","FLOAT","POINT"); a.data.foreach_set("value",np.asarray(uv,np.float32).ravel())
    return o
def grila(nu,nv,inch=False): return [(i*nv+j,i*nv+(j+1)%nv,(i+1)*nv+(j+1)%nv,(i+1)*nv+j) for i in range(nu-1) for j in range(nv if inch else nv-1)]
def fundal(c0,c1,k=1.,y=9.,centru=(.5,.55),raza=.62,marime=60):
    """perete luminos cu degrade rotund: c0 în mijloc, c1 la margine"""
    bpy.ops.mesh.primitive_plane_add(size=marime); o=bpy.context.object; o.name="fundal"; o.location=(0,y,0); o.rotation_euler=(math.pi/2,0,0); m=bpy.data.materials.new("fundal"); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.remove(N["Principled BSDF"]); e=N.new("ShaderNodeEmission"); t=N.new("ShaderNodeTexCoord"); v=N.new("ShaderNodeVectorMath"); v.operation="DISTANCE"; v.inputs[1].default_value=(*centru,0); L.new(t.outputs["Window"],v.inputs[0]); r=N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation="EASE"; r.color_ramp.elements[0].color=(*c0,1); r.color_ramp.elements[1].color=(*c1,1); r.color_ramp.elements[1].position=raza; L.new(v.outputs["Value"],r.inputs[0]); L.new(r.outputs[0],e.inputs[0]); e.inputs[1].default_value=k; L.new(e.outputs[0],N["Material Output"].inputs[0]); o.data.materials.append(m); o.visible_shadow=False; o.visible_diffuse=False; return o
def bg(s,k,col=(1,1,1)): b=s.world.node_tree.nodes["Background"]; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=k
# ---- boabele de cafea
def boaba_mesh(nu=72,nv=96):
    u=np.linspace(1e-3,np.pi-1e-3,nu); v=np.linspace(0,2*np.pi,nv,endpoint=False); U,V=np.meshgrid(u,v,indexing="ij"); x=np.cos(U); y=np.sin(U)*np.cos(V)*.70*(1-.06*x); z=np.sin(U)*np.sin(V); f=z>0; z=np.where(f,z*.16*(1+.0*x),z*.50)
    ax=.075*np.sin(2.6*x+.5); q=np.exp(-((y-ax)/.055)**2)*(1-np.abs(x)**7)*f; umf=np.exp(-((np.abs(y-ax)-.17)/.13)**2)*.07*f*(1-x**4); z=z-q*.26+umf; r=np.random.default_rng(1)
    for k in range(9): d=r.normal(0,1,3); d*=r.uniform(3,9)/np.linalg.norm(d); z=z+.0045*np.sin(d[0]*x+d[1]*y*1.4+d[2]*z+r.random()*6)
    return np.stack([x,y,z],-1).reshape(-1,3),grila(nu,nv,True),q.ravel()
def mat_cafea():
    m=principled("cafea",Roughness=.33,Coat_Weight=.35,Coat_Roughness=.18); N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; a=N.new("ShaderNodeAttribute"); a.attribute_name="v"; no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=7; no.inputs["Detail"].default_value=8; no.inputs["Roughness"].default_value=.62; t=N.new("ShaderNodeTexCoord"); L.new(t.outputs["Object"],no.inputs["Vector"]); r=N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=(.030,.0095,.0035,1); r.color_ramp.elements[1].color=(.115,.040,.013,1); L.new(no.outputs[0],r.inputs[0]); x=N.new("ShaderNodeMix"); x.data_type="RGBA"; L.new(a.outputs["Fac"],x.inputs[0]); L.new(r.outputs[0],x.inputs[6]); x.inputs[7].default_value=(.26,.125,.048,1); L.new(x.outputs[2],b.inputs["Base Color"])
    n2=N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=26; n2.inputs["Detail"].default_value=6; L.new(t.outputs["Object"],n2.inputs["Vector"]); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.22; bu.inputs["Distance"].default_value=.03; L.new(n2.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"]); return m
def boabe(n,r,cutie,evita=0.,sc=(.8,1.05)):
    """boabe plutitoare: (obiect, poziție, ax, viteză de rotație, viteză)"""
    X,F,q=boaba_mesh(); o=plasa("boaba",X,F,mat_cafea(),q); L=[]
    for k in range(n):
        w=o if k==0 else bpy.data.objects.new("boaba",o.data); 
        if k: bpy.context.scene.collection.objects.link(w)
        for _ in range(60):
            p=np.array([r.uniform(-a,a) for a in cutie]); 
            if np.hypot(p[0],p[2])>evita and all(np.linalg.norm(p-l[1])>1.55 for l in L): break
        w.scale=(r.uniform(*sc),)*3; ax=r.normal(0,1,3); L.append((w,p,ax/np.linalg.norm(ax),r.uniform(-1.1,1.1),r.random()*6.28))
    return L
from mathutils import Quaternion
def roteste(o,ax,a): o.rotation_mode="QUATERNION"; o.rotation_quaternion=Quaternion(Vector(ax),a)
# ---- trandafirul
def trandafir_mesh(nx=46,nt=1500,des=0.):
    x=np.linspace(0,1,nx); t=np.linspace(-2*np.pi,15*np.pi,nt); X,T=np.meshgrid(x,t,indexing="ij"); fi=(np.pi/2)*np.exp(-T/(8*np.pi))*(1-.0*des); p=1-.5*((5/4)*(1-np.mod(3.6*T,2*np.pi)/np.pi)**2-1/4)**2; y=1.95653*X**2*(1.27689*X-1)**2*np.sin(fi); R=p*(X*np.sin(fi)+y*np.cos(fi)); Z=p*(X*np.cos(fi)-y*np.sin(fi))
    w=X**3; Z=Z+.012*w*np.sin(T*17+3*np.sin(T*5))+.008*w*np.sin(T*41); R=R*(1+.010*w*np.sin(T*23+1)); V=np.stack([R*np.sin(T),R*np.cos(T),Z],-1); return V.reshape(-1,3),grila(nx,nt),(X*p.clip(0,1)).ravel()
def mat_petala(c0=(.10,.0009,.005),c1=(.62,.012,.030)):
    m=principled("petala",Roughness=.62,Sheen_Weight=.55,Sheen_Roughness=.35,Subsurface_Weight=.0); N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; a=N.new("ShaderNodeAttribute"); a.attribute_name="v"; r=N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.25; r.color_ramp.elements[0].color=(*c0,1); r.color_ramp.elements[1].position=1.; r.color_ramp.elements[1].color=(*c1,1); L.new(a.outputs["Fac"],r.inputs[0]); L.new(r.outputs[0],b.inputs["Base Color"]); b.inputs["Sheen Tint"].default_value=(1,.35,.42,1); t=N.new("ShaderNodeTexCoord"); no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=34; no.inputs["Detail"].default_value=6; L.new(t.outputs["Object"],no.inputs["Vector"]); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.10; bu.inputs["Distance"].default_value=.02; L.new(no.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"])
    tr=N.new("ShaderNodeBsdfTranslucent"); L.new(r.outputs[0],tr.inputs[0]); x=N.new("ShaderNodeMixShader"); x.inputs[0].default_value=.34; o=N["Material Output"]; L.new(b.outputs[0],x.inputs[1]); L.new(tr.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
def apa(col=(1,1,1)): return umbra_clara(principled("apa",Base_Color=(*col,1),Roughness=0.,IOR=1.33,Transmission_Weight=1.),(.95,.95,.95))
def picuri(V,n,r,cond,mat,rz=(.008,.030)):
    """picături așezate pe suprafață"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=1); g=bpy.context.object; g.data.materials.append(mat); [setattr(p,"use_smooth",True) for p in g.data.polygons]; I=np.where(cond)[0]; P=[]
    for k in range(n):
        for _ in range(40):
            v=V[r.choice(I)]; q=rz[0]+(rz[1]-rz[0])*r.random()**2.4
            if all(np.linalg.norm(v-a)>q+b for a,b in P): break
        o=g if k==0 else bpy.data.objects.new("pic",g.data); 
        if k: bpy.context.scene.collection.objects.link(o)
        o.location=v+np.array([0,0,q*.45]); o.scale=(q,q,q*.78); P.append((v,q))
    return P
# ---- vanilia: vârtej de cremă cu dungi de caramel
class Vartej:
    def __init__(o,mat,nr=300,nt=420,R=9.):
        o.r=np.linspace(0,1,nr)**1.7*R+1e-4; o.a=np.linspace(0,2*np.pi,nt,endpoint=False); o.X=(o.r[:,None]*np.cos(o.a)).ravel(); o.Y=(o.r[:,None]*np.sin(o.a)).ravel(); o.o=plasa("crema",np.stack([o.X,o.Y,o.X*0],1),grila(nr,nt,True),mat,o.X*0)
    def pune(o,faza,ad=1.):
        r,a=np.meshgrid(o.r,o.a,indexing="ij"); s=a+3.1*np.log(r+.10)-faza; val=np.cos(3*s)*.5+.5; val2=np.cos(7*s+1.4*np.sin(r*2+faza*.3)+2)*.5+.5; z=-ad*1.55*np.exp(-(r/.62)**1.1)-ad*.42/(1+r*.9)+.19*(val**1.5)*np.clip(r/.5,0,1)*np.exp(-r/6)+.055*val2*np.clip(r/.7,0,1); c=np.clip((np.cos(2*s+.7*np.sin(r*1.7)+.9)-.35)/.55,0,1)*np.clip(1.25-r/9,0,1); c=c*(.55+.45*val2)
        X=np.stack([o.X,o.Y,z.ravel()],1).astype(np.float32); m=o.o.data; m.vertices.foreach_set("co",X.ravel()); m.attributes["v"].data.foreach_set("value",c.astype(np.float32).ravel()); m.update()
    def z(o,x,y): r=math.hypot(x,y); return -.42/(1+r*.9)+.10
def mat_crema():
    m=principled("crema",Roughness=.20,Subsurface_Weight=.0,Coat_Weight=.4,Coat_Roughness=.06); N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; a=N.new("ShaderNodeAttribute"); a.attribute_name="v"; r=N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color=(.93,.76,.46,1); r.color_ramp.elements[0].position=.05; r.color_ramp.elements[1].color=(.42,.145,.022,1); r.color_ramp.elements[1].position=.95; L.new(a.outputs["Fac"],r.inputs[0]); L.new(r.outputs[0],b.inputs["Base Color"]); return m
def pastai(n,r,R=(2.1,5.),z=.16):
    """păstăi de vanilie, așezate ca razele, puțin răsucite"""
    m=principled("pastaie",Base_Color=(.022,.0075,.003,1),Roughness=.30,Coat_Weight=.4); N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; t=N.new("ShaderNodeTexCoord"); mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,9,1); w=N.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value=9; w.inputs["Detail"].default_value=5; L.new(t.outputs["Object"],w.inputs["Vector"]); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.6; bu.inputs["Distance"].default_value=.05; L.new(w.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"]); O=[]
    for k in range(n):
        t_=np.linspace(0,1,40); cv=r.uniform(.25,.7)*r.choice([-1,1]); ln=r.uniform(2.6,3.6); x=t_*ln; y=cv*np.sin(t_*np.pi*.9)+.18*np.sin(t_*7); zz=.10*np.sin(t_*4+k); rad=.105*np.clip(t_*9,0,1)**.6*np.clip((1-t_)*7+.12,0,1)**.8*(1+.10*np.sin(t_*31+k)); v=np.linspace(0,2*np.pi,20,endpoint=False); V=np.stack([np.repeat(x[:,None],20,1),y[:,None]+rad[:,None]*np.cos(v),zz[:,None]+rad[:,None]*np.sin(v)*(.72+.10*np.cos(3*v))],-1).reshape(-1,3); o=plasa("pastaie",V,grila(40,20,True),m); O.append(o)
    return O
# ================= scenele
TX=lambda n:A+f"et_{n}.png"
def texturi():
    for n,ml in(("100","100 ml"),("50","50 ml")):
        if not os.path.exists(TX(n)): eticheta(TX(n),None,ml)
CREM=(.86,.70,.50)
def platou(s,col,soare=5.2,un=2.2,dir=(-.62,-.55,.58)):
    """podea și perete dintr-o bucată, soare tare dintr-o parte: umbra e galbenă de la parfum"""
    m=principled("platou",Base_Color=(*col,1),Roughness=.55); y=np.concatenate([np.linspace(-30,6,8),6+5*np.sin(np.linspace(0,np.pi/2,24)[1:]),[11]]); z=np.concatenate([np.zeros(8),5-5*np.cos(np.linspace(0,np.pi/2,24)[1:]),[30]]); X=[(x,a,b) for a,b in zip(y,z) for x in(-40,40)]; o=plasa("platou",X,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(y)-1)],m)
    d=bpy.data.lights.new("soare","SUN"); d.energy=soare; d.angle=math.radians(un); d.color=(1,.90,.76); q=bpy.data.objects.new("soare",d); q.rotation_euler=Vector(dir).to_track_quat("Z","Y").to_euler(); s.collection.objects.link(q); bg(s,.62,(1,.93,.86)); return o,q
def laturi(k=1.): panou("stg",(-4.,-.4,2.6),(0,0,2.2),1.,5.8,5*k,(1,.97,.92)); panou("dr",(3.9,.9,2.6),(0,0,2.2),.6,5.8,7*k,(1,.97,.92))
def sc_st(s):
    """b0–b4 și b58–b64: sticla în soare, pe crem; ne ducem spre lichid, la final ne întoarcem de unde am plecat"""
    texturi(); O=sticla(tex=TX("100")); O["R"].rotation_euler=(0,0,math.radians(-3)); platou(s,CREM); laturi(.6); c=camera((0,-17,3),(0,0,2.6),92)
    def f(n):
        if n<400: d=zoom(n,[(-1,15.0),(0,18.2),(2,9.4),(3,11.2),(3.62,4.4)]); k=min(max((18.2-d)/10,0),1); R=-9+7*ies(n,0,B(2),2)+5*ies(n,B(2),B(3),3)
        else: d=zoom(n,[(57,13.),(58,20.2),(60,17.6),(62,18.6),(63.3,18.2)],14); k=0; R=26-28*ies(n,B(58),B(61),3)-7*S(n,B(62),B(64))
        t=(0,0,2.95+(-.55*k)); tinta(c,(0,-d,3.35-.55*k),t,rul=2.0*k); O["R"].rotation_euler=(0,0,math.radians(R))
    return f
def sc_li(s):
    """b4–b8: în parfum. Bule de aer care urcă, lumină de chihlimbar"""
    fundal((1.,.50,.055),(.42,.10,.004),1.35,14,(.5,.60),.70); bg(s,.8,(1,.62,.22)); r=np.random.default_rng(4); m=umbra_clara(principled("bula",Base_Color=(1,.97,.9,1),Roughness=0.,IOR=.74,Transmission_Weight=1.),(1,.95,.85)); bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,radius=1); g=bpy.context.object; [setattr(p,"use_smooth",True) for p in g.data.polygons]; g.data.materials.append(m); L=[(g,0,9.,0,1.10,0.)]
    for k in range(230):
        o=bpy.data.objects.new("bula",g.data); s.collection.objects.link(o); y=r.uniform(-3,12.5); q=.04+.42*r.random()**4.5; a=r.uniform(-1,1)*(y+9)*.30; h=r.uniform(-6,6); 
        if math.hypot(a,h)<1.35*(y+9)/18+.2 and y<9.5: a+=math.copysign(1.7*(y+9)/18+.3,a)
        L.append((o,a,y,h,q,r.random()*6.28))
    panou("sus",(0,3,9),(0,3,0),12,8,9,(1,.85,.5)); panou("stg",(-8,2,1),(0,4,0),3,12,8,(1,.7,.3)); panou("jos",(3,2,-9),(0,3,0),8,6,3,(1,.35,.06)); c=camera((0,-9,0),(0,9,0),50,1.6)
    def f(n):
        t=(n-B(4))/30; d=zoom(n,[(3.5,22.),(4,17.2),(5,14.0),(6,15.6),(7.0,10.),(7.6,5.6)]); 
        for o,x,y,h,q,ph in L: o.scale=(q*(1+.03*math.sin(9*t+ph)),q,q*(1-.03*math.sin(9*t+ph))); o.location=(x+.12*math.sin(2.4*t+ph),y,(h+t*(.6+1.5*q) if y!=9. or x else 0))
        tinta(c,(.0,9-d,0),(0,9,0),rul=-5+4*t,foc=max(d-1,1))
    return f
def sc_ca(s):
    """b8–b13: cafea. Boabe care plutesc; intrăm în șanțul uneia"""
    fundal((.70,.205,.045),(.075,.016,.005),1.0,22,(.5,.52),.78); bg(s,.55,(1,.72,.5)); r=np.random.default_rng(11); L=boabe(150,r,(8.5,15,12),2.6); e=L[0][0]; lumina("cheie",(-7,-9,9),(0,0,0),2600,4,4,(1,.90,.78)); lumina("contra",(8,9,5),(0,0,0),3200,3,7,(1,.55,.25)); panou("dr",(6,-3,0),(0,0,0),2,9,5,(1,.8,.6)); c=camera((0,-20,0),(0,0,0),62,2.2)
    e.scale=(1.75,)*3; ap=apa(); bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,radius=1); pic=bpy.context.object; [setattr(p,"use_smooth",True) for p in pic.data.polygons]; pic.data.materials.append(ap); pic.scale=(.30,.20,.30); pic.location=(0,-.40,0)
    def f(n):
        t=(n-B(8))/30; d=zoom(n,[(7.5,34.),(8,17.),(9,12.),(10,14.6),(11,8.2),(12,9.2),(12.6,3.6)])
        for o,p,ax,w,ph in L[1:]: roteste(o,ax,ph+w*t*1.5); o.location=(p[0],p[1],p[2]+.35*math.sin(t*.9+ph)-.5*t)
        q=Quaternion((1,0,0),math.pi/2)@Quaternion((0,0,1),math.radians(62-9*t)); e.rotation_mode="QUATERNION"; e.rotation_quaternion=q; e.location=(0,.35,0); tinta(c,(.0,-d,0),(0,0,0),rul=6-6*t,foc=d-.3)
    return f
def sc_tr(s):
    """b13–b19: trandafir, din față, cu rouă; intrăm în spirală"""
    fundal((.52,.010,.030),(.060,.001,.006),1.0,16,(.5,.5),.75); bg(s,.6,(1,.72,.72)); V,F,v=trandafir_mesh(); o=plasa("roza",V,F,mat_petala(),v); o.scale=(5.2,)*3; G=bpy.data.objects.new("g",None); s.collection.objects.link(G); o.parent=G; r=np.random.default_rng(8); P0=len(bpy.data.objects); vv=v; picuri(V*5.2,70,r,(vv>.80)&(V[:,2]>.35),apa(),(.028,.115)); 
    for q in list(bpy.data.objects):
        if q.name.startswith(("Sphere","pic")): q.parent=G
    lumina("cheie",(-7,-10,9),(0,0,0),2300,3,3,(1,.93,.88)); lumina("contra",(7,5,7),(0,0,0),3600,3,5,(1,.45,.42)); lumina("jos",(3,-8,-7),(0,0,0),700,4,4,(1,.5,.4)); c=camera((0,-20,0),(0,0,0),62,2.0)
    def f(n):
        t=(n-B(13))/30; d=zoom(n,[(12.5,44.),(13,21.),(14,14.5),(15,17.2),(16,9.6),(17,11.),(18,7.4),(18.6,3.4)]); G.rotation_euler=(math.radians(90-20+16*S(n,B(13),B(18.5))),0,0); o.rotation_euler=(0,0,0); G.rotation_euler.rotate_axis("Z",math.radians(-30+34*t)); z=G.matrix_world; tinta(c,(0,-d-3.6,.0),(0,0,0),rul=0,foc=max(d-.6,1))
    return f
def sc_va(s):
    """b19–b24: vanilie. Vârtej de cremă, privit de sus; intrăm în gaura lui"""
    bg(s,.75,(1,.92,.80)); W=Vartej(mat_crema()); r=np.random.default_rng(3); PA=pastai(9,r); G=bpy.data.objects.new("g",None); s.collection.objects.link(G)
    for k,o in enumerate(PA): a=k/9*6.283+r.uniform(-.2,.2); q=r.uniform(1.75,2.5); o.location=(q*math.cos(a),q*math.sin(a),.12); o.rotation_euler=(r.uniform(-.2,.2),math.radians(-3),a+r.uniform(.5,.9)); o.parent=G
    lumina("cheie",(-7,5,7),(0,0,0),1500,2.5,2.5,(1,.94,.84)); lumina("contra",(7,-4,4),(0,0,0),900,2,6,(1,.80,.55)); c=camera((0,0,20),(0,0,0),62)
    def f(n):
        t=(n-B(19))/30; d=zoom(n,[(18.5,40.),(19,19.),(20,12.5),(21,15.2),(22,8.8),(23,10.),(23.6,3.3)]); W.pune(-5.2*t); G.rotation_euler=(0,0,-1.25*t); i=.30*(1-S(n,B(19),B(23))); c.location=(0,-d*math.sin(i),d*math.cos(i)); q=(-Vector(c.location)).to_track_quat("-Z","Y").to_euler(); q.rotate_axis("Z",.5*t); c.rotation_euler=q
    return f
def fundal_cald(loc):
    """lumină chihlimbarie în spatele picăturii, care se stinge spre roșu închis; o vede și camera, o strânge și picătura"""
    bpy.ops.mesh.primitive_plane_add(size=90,location=loc,rotation=(math.pi/2,0,0)); o=bpy.context.object; m=bpy.data.materials.new("cald"); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); g=N.new("ShaderNodeNewGeometry"); d=N.new("ShaderNodeVectorMath"); d.operation="DISTANCE"; d.inputs[1].default_value=loc; L.new(g.outputs["Position"],d.inputs[0]); k=N.new("ShaderNodeMapRange"); k.inputs["From Max"].default_value=16; L.new(d.outputs["Value"],k.inputs["Value"]); c=N.new("ShaderNodeValToRGB"); e=c.color_ramp; e.interpolation="B_SPLINE"; e.elements[0].color=(1.,.50,.13,1); e.elements[1].position=1.; e.elements[1].color=(.020,.002,.002,1)
    for p,q in((.10,(1.,.42,.09,1)),(.24,(.62,.15,.022,1)),(.42,(.20,.022,.006,1)),(.66,(.060,.005,.003,1))): e.elements.new(p).color=q
    L.new(k.outputs[0],c.inputs[0]); E=N.new("ShaderNodeEmission"); E.inputs[1].default_value=1.5; L.new(c.outputs[0],E.inputs[0]); L.new(E.outputs[0],N.new("ShaderNodeOutputMaterial").inputs[0]); o.data.materials.append(m); return o
def sc_pi(s):
    """b24–b32: liniște. O picătură în negru; în ea se vede sticla. La b32 cade"""
    texturi(); O=sticla(tex=TX("100")); O["R"].location=(0,9.5,2.35); O["R"].rotation_euler=(math.pi,0,math.radians(4)); O["R"].rotation_euler=(0,math.pi,0)
    for q in bpy.data.objects:
        if q.type=="MESH": q.visible_camera=False; q.visible_shadow=False
    fundal_cald((0,14,0)); panou("stg",(-5,1.5,1),(0,0,0),1.2,8,16,(1,.88,.7)); panou("dr",(5,1.5,0),(0,0,0),.7,8,12,(1,.42,.30)); bg(s,.04)
    k=120; u=np.linspace(0,np.pi,90); rr=np.sin(u); zz=np.cos(u); rr=rr*(1-.10*np.clip(zz,0,1)**1.5); zz=np.where(zz>0,zz*1.13,zz); m=umbra_clara(principled("pic",Base_Color=(1,.80,.40,1),Roughness=0.,IOR=1.36,Transmission_Weight=1.),(1,.8,.4)); P=rot("picatura",[(max(a,0),b) for a,b in zip(rr,zz)],m,None,k,tepi=False); c=camera((0,-12,0),(0,0,0),70)
    def f(n):
        t=(n-B(24))/30; d=zoom(n,[(23.5,40.),(24,12.6),(26,10.8),(28,9.6),(30,8.2),(31,9.2)],16,3); w_=.045*sum(math.exp(-max(n-B(b),0)/7)*math.sin(max(n-B(b),0)*.95)*(n>=B(b)) for b in(24,26,28,29,30,31)); y=-(max(n-B(31.3),0)/30)**2*42; P.scale=(1-w_,1-w_,1+1.6*w_-.0); P.location=(0,0,y); P.rotation_euler=(0,0,0); tinta(c,(0,-d,0),(0,0,-.0),foc=d)
    return f
def petale(n,r,cutie,evita):
    m=mat_petala((.20,.002,.008),(.70,.016,.035)); nu,nv=26,26; u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(-1,1,nv),indexing="ij"); w=np.sin(np.pi*u**.72)**.62*.62; x=v*w; y=u*1.25-.6; z=.34*(v**2)*u-.42*(u-.45)**2+.05*np.sin(5*v+4*u); o=plasa("petala",np.stack([x,y,z],-1).reshape(-1,3),grila(nu,nv),m,(.35+.65*u).ravel()); L=[]
    for k in range(n):
        q=o if k==0 else bpy.data.objects.new("petala",o.data)
        if k: bpy.context.scene.collection.objects.link(q)
        ax=r.normal(0,1,3); L.append((q,ax/np.linalg.norm(ax),r.uniform(-2.2,2.2),r.random()*6.28))
    return L
def roi(s,nb=26,np_=34,nv=7):
    """boabe, petale și păstăi care zboară în jurul sticlei"""
    r=np.random.default_rng(21); X,F,q=boaba_mesh(48,64); o=plasa("boaba",X,F,mat_cafea(),q); L=[]
    for k in range(nb):
        w=o if k==0 else bpy.data.objects.new("boaba",o.data)
        if k: s.collection.objects.link(w)
        w.scale=(r.uniform(.15,.25),)*3; ax=r.normal(0,1,3); L.append([w,ax/np.linalg.norm(ax),r.uniform(-3,3),r.random()*6.28])
    for p,ax,w,ph in petale(np_,r,None,0): p.scale=(r.uniform(.42,.72),)*3; L.append([p,ax,w,ph])
    for p in pastai(nv,r): p.scale=(.36,)*3; ax=r.normal(0,1,3); L.append([p,ax/np.linalg.norm(ax),r.uniform(-1.6,1.6),r.random()*6.28])
    for l in L: a=r.random()*6.283; l+= [a,r.uniform(1.75,3.9),r.uniform(-.2,5.9),r.uniform(.5,1.1)]
    def pune(t,for_=1.,rot_=0.):
        """for_: cât de departe au ajuns (0 = în sticlă, 1 = la locul lor)"""
        for o,ax,w,ph,a,R,z,v in L: g=a+rot_*v+.25*t*v; o.location=(R*for_*math.cos(g),R*for_*math.sin(g),2.2+(z-2.2)*for_+.10*math.sin(1.3*t+ph)); roteste(o,ax,ph+w*t)
    return pune
def decor(s,c0,c1,cp,k=1.):
    fundal(c0,c1,k,13,(.5,.52),.72); m=principled("podea",Base_Color=(*cp,1),Roughness=.12); bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(m)
def sc_fi(s):
    """b36–b44: ieșim din sticlă; boabele, petalele și păstăile explodează în jurul ei și rămân în aer"""
    texturi(); O=sticla(tex=TX("100")); decor(s,(.80,.030,.040),(.13,.001,.007),(.055,.001,.004),1.15); bg(s,.45,(1,.62,.55)); laturi(1.); lumina("cheie",(-3.4,-7.5,4.8),(0,0,1.7),560,2.,3.2,(1,.95,.90)); lumina("contra",(3.5,6,6.5),(0,0,2),900,3,3,(1,.55,.4)); R=roi(s); w=panou("spate",(0,6.5,1.9),(0,0,2),4.2,6.2,1.7,(1,.55,.18)); w.visible_camera=False; c=camera((0,-17,3),(0,0,3),88,3.2)
    def f(n):
        t=(n-B(36))/30; d=zoom(n,[(35.4,6.),(36,17.8),(38,13.6),(40,18.6),(42,14.6),(43.6,17.)]); a=math.radians(-34*(1-ies(n,B(36),B(44),2.2))); R(t*.55,.12+.88*ies(n,B(35.8),B(37.6),3.2)+.05*t,1.1*ies(n,B(36),B(39),3)+.9*S(n,B(41.8),B(43))); O["R"].rotation_euler=(0,0,-a-math.radians(4)); tinta(c,(0,-d,2.75),(0,0,2.78),rul=5*math.exp(-t*2.4)*math.cos(t*5),foc=d-1)
    return f
CUL=dict(m1=((.62,.17,.035),(.085,.018,.004),(.045,.012,.004)),m2=((.78,.022,.042),(.13,.001,.008),(.055,.001,.004)),m3=((1.05,.80,.46),(.62,.36,.13),(.62,.42,.20)))
def sc_m(k):
    def g(s):
        """b44–b52: aceeași sticlă, trei culori; tăietură pe fiecare bătaie, camera înainte și înapoi"""
        texturi(); O=sticla(tex=TX("100")); decor(s,*CUL[k],1.1); bg(s,.5,(1,.85,.75)); laturi(1.); lumina("cheie",(-3.4,-7.5,4.8),(0,0,1.7),600,2.,3.2,(1,.95,.90)); w=panou("spate",(0,6.5,1.9),(0,0,2),4.2,6.2,1.7,(1,.62,.22)); w.visible_camera=False; c=camera((0,-17,3),(0,0,3),88)
        def f(n):
            b=int((n+.001)//(90/7)); u=(n-B(b))/12.857; d=(17.8-5.2*ies(u,0,1,3)) if b%2==0 else (12.0+5.4*ies(u,0,1,3)); O["R"].rotation_euler=(0,0,math.radians((-1)**b*(24-20*ies(u,0,1,2.4)))); tinta(c,(0,-d,2.9),(0,0,2.9+.25*(17.8-d)/6),rul=(-1)**b*2.2*(1-u))
        return f
    return g
def sc_pr(s):
    """b52–b58: cele două mărimi, în soare"""
    texturi(); BB=[]; platou(s,(.80,.40,.24)); laturi(.5)
    for x,e,tx in((-1.34,.80,"50"),(1.34,1.,"100")): O=sticla(tex=TX(tx)); O["R"].location=(x,0,0); O["R"].scale=(e,)*3; BB.append(O["R"])
    c=camera((0,-26,3),(0,0,3),92)
    def f(n):
        d=zoom(n,[(51.6,17.),(52,26.4),(54,22.6),(56,25.2),(57.5,24.)],12); 
        for i,q in enumerate(BB): q.rotation_euler=(0,0,math.radians((1,-1)[i]*(34-31*ies(n,B(52)-2,B(54.4),3)))); q.location.z=(1.6*(1-ies(n,B(52)-1+i*3,B(53)+i*3,3)))*(n<B(54))
        tinta(c,(0,-d,3.5),(0,0,2.75))
    return f
