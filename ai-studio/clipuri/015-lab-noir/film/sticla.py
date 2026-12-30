"""sticla.py: sticla de parfum, măsurată după poze (unitatea = raza sticlei). Eticheta se scrie din cod."""
import bpy,math,os,numpy as np
from mathutils import Vector
A=os.path.dirname(os.path.abspath(__file__))+"/"
PPU=1500; X0,X1,Z0,Z1=-1.36,1.62,.71,2.20   # eticheta desfășurată: lungime de arc, înălțime
RAND=[("ESENȚE:","Origine Franța"),("CONCENTRAȚIE:","20% (EDP)"),("MATURARE:","14–21 zile / 18–22°C"),("CONFORMITATE:","IFRA / EU 1223/2009"),("ÎMBUTELIERE:","Manuală, Loturi mici (RO)")]
ZR=[1.595,1.470,1.349,1.217,1.100]; ZP=.982
def eticheta(f,extra=None,ml="100 ml",doar_text=False):
    """extra: (stânga, dreapta) pe rândul liber de sub „Îmbuteliere”. Culoare + (canal alfa) cerneală"""
    from PIL import Image,ImageDraw,ImageFont
    w,h=int((X1-X0)*PPU),int((Z1-Z0)*PPU); K=Image.new("L",(w,h),0); d=ImageDraw.Draw(K); P=lambda x,z:((x-X0)*PPU,(Z1-z)*PPU)
    def scrie(t,x,z,av,ft="sourcecodepro400.ttf",dr=False):
        fo=ImageFont.truetype(A+ft,av/.6*PPU); X,Y=P(x,z)
        if dr: X-=len(t)*av*PPU
        for i,c in enumerate(t): d.text((X+i*av*PPU,Y),c,font=fo,fill=235,anchor="ls")
    L=Image.open(A+"logo.png"); a=L.getchannel("A"); hh=int(.150*PPU); a=a.resize((int(a.width*hh/a.height*.93),hh),Image.LANCZOS); X,Y=P(-.925,1.957); K.paste(a.point(lambda v:v*235//255),(int(X),int(Y-hh)))
    scrie("Eau de parfum",-.920,1.819,.0636); scrie(ml,.726,2.013,.0757,"sourcecodepro400.ttf"); scrie("℮",1.225,2.013,.075) if False else None
    for (s,v),z in zip(RAND+([extra] if extra else []),ZR+[ZP]): scrie(s,-.150,z,.0547,dr=True); scrie(v,-.060,z,.0557 if len(v)<24 else .0535)
    scrie("Parfum artizanal de calitate superioară",-.878,.789,.0482)
    g=int(.0085*PPU)
    for z in(1.743,.947): x,y=P(-1.02,z); d.rectangle([x,y-g/2,w,y+g/2],fill=235)
    x,_=P(-1.02,1); d.rectangle([x-g*.4,0,x+g*.3,h],fill=225)
    if doar_text: K.save(f); return
    k=np.asarray(K,np.float32)/255; r=np.random.default_rng(3); n=r.normal(0,1,(h//3+1,w//3+1)).astype(np.float32); n=np.asarray(Image.fromarray(n).resize((w,h),Image.BICUBIC)); k=np.clip(k*(1-.05*np.maximum(n,0)),0,1)[...,None]; C=np.array([242,232,205.])*(1-k)+np.array([22,20,19.])*k; Image.fromarray(np.dstack([C,255-k*255*0]).clip(0,255).astype(np.uint8)[...,:3]).save(f)
def principled(n,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; I=m.node_tree.nodes["Principled BSDF"].inputs
    for a,b in k.items(): I[a.replace("_"," ")].default_value=b
    return m
def umbra_clara(m,tinta):
    """umbra sticlei lasă lumina să treacă, colorată (fără caustice adevărate, deci fără zgomot)"""
    N,L=m.node_tree.nodes,m.node_tree.links; o=N["Material Output"]; b=o.inputs[0].links[0].from_socket; lp=N.new("ShaderNodeLightPath"); t=N.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value=(*tinta,1); x=N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Shadow Ray"],x.inputs[0]); L.new(b,x.inputs[1]); L.new(t.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
def rot(nume,P,mat,par,k=160,neted=True,tepi=True):
    """suprafață de rotație din profilul P=[(r,z)]"""
    V=[];F=[]; t=np.linspace(0,2*np.pi,k,endpoint=False); n=len(P)
    for r,z in P: V+=[(r*math.cos(a),r*math.sin(a),z) for a in t]
    for i in range(n-1):
        for j in range(k): J=(j+1)%k; F.append((i*k+j,i*k+J,(i+1)*k+J,(i+1)*k+j))
    m=bpy.data.meshes.new(nume); m.from_pydata(V,[],F); m.validate(); o=bpy.data.objects.new(nume,m); bpy.context.scene.collection.objects.link(o); m.materials.append(mat); o.parent=par
    for p in m.polygons: p.use_smooth=True
    import bmesh; b=bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free()
    if tepi:
        try: bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); o.select_set(False)
        except Exception as e: print("neted",e)
    return o
def arc(cx,cz,r,a0,a1,n=10): t=np.radians(np.linspace(a0,a1,n)); return [(cx+r*math.cos(a),cz+r*math.sin(a)) for a in t]
def ext(z): return 1. if z<=2.25 else math.sqrt(max(1-((z-2.25)/.85)**2,.0))
WALL=.055
def interior(z):
    """raza interioară la înălțimea z (fundul e curbat în jos)"""
    if z<=2.25: return 1-WALL
    return math.sqrt(max(1-((z-2.25)/(.85-WALL*.9))**2,0))*(1-WALL)
def fund(r): return .60+.13*(r/(1-WALL))**2.6
def sticla(par=None,nivel=2.87,culoare=(1.,.87,.06),dens=1.25,capac=True,tex=None,rez=1.,pahar=True,pompa=True):
    """întoarce rădăcina și piesele"""
    R=bpy.data.objects.new("sticla",None); bpy.context.scene.collection.objects.link(R); R.parent=par; O={"R":R}
    gl=umbra_clara(principled("sticla",Base_Color=(.985,.99,.985,1),Roughness=0.,IOR=1.50,Transmission_Weight=1.),(.90,.92,.92))
    Zs=np.linspace(2.25,3.034,40); E=[(0,.035),(.55,.028),(.80,.012),(.88,.002)]+arc(.90,.10,.10,-90,0,12)+[(1.,z) for z in np.linspace(.12,2.25,24)][0:]+[(ext(z),z) for z in Zs[1:]]+[(.36,3.05),(.36,3.12),(.27,3.12)]
    zi=np.linspace(2.25,2.99,36); I=[(.27,3.03)]+[(max(interior(z),.27),z) for z in zi[::-1]]+[(1-WALL,z) for z in np.linspace(2.25,.80,16)[1:]]+[(r,fund(r)) for r in np.linspace(1-WALL,0,26)]
    if pahar: O["sticla"]=rot("sticla",E+I,gl,R,k=int(200*rez))
    e=.0015; lq=bpy.data.materials.new("lichid"); lq.use_nodes=True; N,L=lq.node_tree.nodes,lq.node_tree.links; b=N["Principled BSDF"]; I_=b.inputs; I_["Roughness"].default_value=0.; I_["IOR"].default_value=1.36; I_["Transmission Weight"].default_value=1.; I_["Base Color"].default_value=(1,1,1,1); v=N.new("ShaderNodeVolumeAbsorption"); v.inputs["Color"].default_value=(*culoare,1); v.inputs["Density"].default_value=dens; L.new(v.outputs[0],N["Material Output"].inputs[1]); umbra_clara(lq,tuple(c**1.1 for c in culoare)); O["mlichid"]=v
    O["lichid"]=lichid(R,lq,nivel,rez); O["matl"]=lq
    if tex:
        pap=principled("hartie",Roughness=.82); N,L=pap.node_tree.nodes,pap.node_tree.links; b=N["Principled BSDF"]; t=N.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(tex,check_existing=True); t.interpolation="Cubic"; L.new(t.outputs[0],b.inputs["Base Color"]); no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=95; no.inputs["Detail"].default_value=5; c=N.new("ShaderNodeTexCoord"); L.new(c.outputs["Object"],no.inputs["Vector"]); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.16; bu.inputs["Distance"].default_value=.012; L.new(no.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"]); O["tex"]=t; O["hartie"]=pap
        n=180; V=[];F=[];UV=[]
        for i in range(n+1):
            u=i/n; a=(X0+(X1-X0)*u)-math.pi/2
            for j,z in enumerate((Z0,Z1)): V.append((1.004*math.cos(a),1.004*math.sin(a),z)); UV.append((u,j))
        for i in range(n): F.append((2*i,2*i+2,2*i+3,2*i+1))
        m=bpy.data.meshes.new("eticheta"); m.from_pydata(V,[],F); uv=m.uv_layers.new(name="uv")
        for p in m.polygons:
            p.use_smooth=True
            for li in p.loop_indices: uv.data[li].uv=UV[m.loops[li].vertex_index]
        o=bpy.data.objects.new("eticheta",m); bpy.context.scene.collection.objects.link(o); m.materials.append(pap); o.parent=R; s=o.modifiers.new("g","SOLIDIFY"); s.thickness=.006; s.offset=1; O["eticheta"]=o
    if pompa:
        cr=principled("crom",Base_Color=(.55,.56,.58,1),Metallic=1.,Roughness=.13); ng=principled("negru",Base_Color=(.01,.01,.011,1),Roughness=.3); P=bpy.data.objects.new("pompa",None); bpy.context.scene.collection.objects.link(P); P.parent=R; O["pompa"]=P
        O["guler"]=rot("guler",[(0,3.05),(.300,3.05),(.314,3.064),(.314,3.565),(.302,3.582),(.262,3.585),(.262,3.560),(0,3.56)],cr,R,96)
        O["apas"]=rot("apas",[(0,3.50),(.248,3.50),(.248,3.955),(.236,3.972),(0,3.978)],cr,P,96)
        bpy.ops.mesh.primitive_cylinder_add(radius=.046,depth=.02,vertices=40,location=(0,-.246,3.86),rotation=(math.pi/2,0,0)); q=bpy.context.object; q.data.materials.append(ng); q.parent=P
        tu=umbra_clara(principled("tub",Base_Color=(.97,.97,.97,1),Roughness=.05,IOR=1.42,Transmission_Weight=.92),(.8,.8,.8)); O["tub"]=rot("tub",[(.028,3.05),(.034,3.05),(.034,.72),(.028,.72),(.028,3.05)],tu,R,28); O["cot"]=rot("cot",[(0,2.80),(.12,2.80),(.13,2.82),(.13,3.05),(0,3.05)],principled("plastic",Base_Color=(.55,.55,.55,1),Roughness=.35,Transmission_Weight=.5),R,48)
    if capac:
        mt=principled("capac",Base_Color=(.20,.205,.205,1),Metallic=1.,Roughness=.36); mt.node_tree.nodes["Principled BSDF"].inputs["Anisotropic"].default_value=.35; O["capac"]=rot("capac",[(.33,3.05),(.392,3.05),(.403,3.062),(.403,4.13),(.396,4.155),(.375,4.17),(0,4.172)],mt,R,128); rot("capac_i",[(.33,3.05),(.33,4.05),(0,4.05)],ng if pompa else mt,O["capac"],64)
    return O
def profil_lichid(nivel):
    r=np.linspace(0,1-WALL,26); e=.0015; P=[(max(a,0),fund(a)-e) for a in r]; z0=fund(1-WALL)
    for z in np.linspace(z0+.02,nivel,40): P.append((min(interior(z),1-WALL)+e,z))
    rr=P[-1][0]; P+=[(rr-.012,nivel-.010),(rr-.035,nivel-.016),(rr*.6,nivel-.018),(0,nivel-.018)]; return P
def lichid(R,mat,nivel,rez=1.): return rot("lichid",profil_lichid(nivel),mat,R,int(180*rez),tepi=False)
