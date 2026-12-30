"""real.py: obiecte scanate după unele adevărate și lumină de studio fotografiată (vin cu aduce.py, în dosarul MODELE)"""
from lumi import *
MO=os.environ.get("MODELE",A+"modele")+"/"
def glb(f,nume):
    """încarcă o scanare, o centrează și o aduce la mărimea 1 (raza cea mai mare)"""
    v=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=MO+f); N=[o for o in bpy.data.objects if o not in v]; M=[o for o in N if o.type=="MESH"]; bpy.context.view_layer.update()
    for o in M: o.data.transform(o.matrix_world); o.parent=None; o.matrix_world.identity()
    for o in N:
        if o.type!="MESH": bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in M]; bpy.context.view_layer.objects.active=M[0]; len(M)>1 and bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.select_set(False); o.name=nume; o.rotation_mode="XYZ"; o.rotation_euler=(0,0,0)
    for m in o.data.materials:   # scanările fără lumină primesc un material adevărat
        N,L=m.node_tree.nodes,m.node_tree.links
        if not any(n.type=="BSDF_PRINCIPLED" for n in N):
            t=[n for n in N if n.type=="TEX_IMAGE"][0]; [N.remove(n) for n in list(N) if n.type not in("TEX_IMAGE",)]; b=N.new("ShaderNodeBsdfPrincipled"); O=N.new("ShaderNodeOutputMaterial"); L.new(t.outputs[0],b.inputs["Base Color"]); L.new(b.outputs[0],O.inputs[0])
    return o
def coord(o): X=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",X); return X.reshape(-1,3)
def pune_coord(o,X): o.data.vertices.foreach_set("co",X.astype(np.float32).ravel()); o.data.update()
def axe(o):
    """întoarce obiectul pe axele lui: lungimea pe x, lățimea pe y"""
    X=coord(o); c=(X.max(0)+X.min(0))/2; X=X-c; w,V=np.linalg.eigh(np.cov(X[::7].T)); V=V[:,::-1]; V[:,2]*=np.sign(np.linalg.det(V)); X=X@V; X/=np.abs(X).max(); pune_coord(o,X); return X
def fara_neoane(im):
    """neoanele în triunghi de pe tavanul studioului se vedeau pe sticlă ca niște zgârieturi: le aduc la lumina tavanului"""
    if im.name.startswith("studio.hdr") and not im.get("curat"):
        w,h=im.size; x=np.empty(w*h*4,np.float32); im.pixels.foreach_get(x); x=x.reshape(h,w,4); t=x[int(h*.70):,:,:3]; m=t.max(2,keepdims=True); t*=np.minimum(1,.55/np.maximum(m,1e-6)); im.pixels.foreach_set(x.ravel()); im.update(); im.pack(); im["curat"]=1
    return im
def hdri(s,f,k=1.,rz=0.):
    w=s.world.node_tree; N,L=w.nodes,w.links; e=N.new("ShaderNodeTexEnvironment"); e.image=fara_neoane(bpy.data.images.load(MO+f,check_existing=True)); t=N.new("ShaderNodeTexCoord"); m=N.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value=tuple(math.radians(a) for a in (rz if isinstance(rz,tuple) else (0,0,rz))); L.new(t.outputs["Generated"],m.inputs[0]); L.new(m.outputs[0],e.inputs[0]); L.new(e.outputs[0],N["Background"].inputs[0]); N["Background"].inputs[1].default_value=k
def princ(o): return [n for m in o.data.materials for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"]
def intre(m,b,intrare,fac):
    """pune un nod între textură și materialul principal; fac(N,L,ieșire) întoarce noua ieșire"""
    N,L=m.node_tree.nodes,m.node_tree.links; k=b.inputs[intrare]; s=k.links[0].from_socket; L.new(fac(N,L,s),k)
def boaba_reala():
    o=glb("cafea.glb","boaba"); axe(o); m=o.data.materials[0]; b=princ(o)[0]
    def cald(N,L,s):
        x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="MULTIPLY"; x.inputs[0].default_value=1; L.new(s,x.inputs[6]); x.inputs[7].default_value=(1.15,.78,.56,1); a=N.new("ShaderNodeMix"); a.data_type="RGBA"; a.blend_type="ADD"; a.inputs[0].default_value=1; L.new(x.outputs[2],a.inputs[6]); a.inputs[7].default_value=(.017,.0065,.0026,1); return a.outputs[2]
    if b.inputs["Base Color"].links: intre(m,b,"Base Color",cald)
    b.inputs["Coat Weight"].default_value=.25; b.inputs["Coat Roughness"].default_value=.22; b.inputs["Metallic"].default_value=0
    for l in list(b.inputs["Metallic"].links): m.node_tree.links.remove(l)
    return o
def roza_reala(f="roza.glb",nuanta=.965,sat=1.25,val=.55):
    o=glb(f,"roza"); m=o.data.materials[0]; b=princ(o)[0]
    def rosu(N,L,s):
        """aceeași petală, dusă spre roșu închis: lumina din textură rămâne, culoarea se schimbă"""
        bw=N.new("ShaderNodeSeparateColor"); L.new(s,bw.inputs[0]); r=N.new("ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.10; e[0].color=(.022,.0004,.0015,1); e[1].position=.98; e[1].color=(.72,.040,.062,1); q=r.color_ramp.elements.new(.52); q.color=(.27,.0028,.012,1); mx=N.new("ShaderNodeMath"); mx.operation="MULTIPLY_ADD"; mx.inputs[1].default_value=.55; av=N.new("ShaderNodeMath"); av.operation="MULTIPLY"; av.inputs[1].default_value=.45; L.new(bw.outputs[1],mx.inputs[0]); L.new(bw.outputs[0],av.inputs[0]); L.new(av.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],r.inputs[0]); return r.outputs[0]
    N,L=m.node_tree.nodes,m.node_tree.links
    if b.inputs["Base Color"].links: intre(m,b,"Base Color",rosu)
    b.inputs["Roughness"].default_value=.55; b.inputs["Sheen Weight"].default_value=.35; b.inputs["Sheen Roughness"].default_value=.4; b.inputs["Sheen Tint"].default_value=(1,.5,.5,1); b.inputs["Metallic"].default_value=0
    t=N.new("ShaderNodeTexCoord"); no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=60; no.inputs["Detail"].default_value=8; L.new(t.outputs["Object"],no.inputs["Vector"]); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.12; bu.inputs["Distance"].default_value=.01; L.new(no.outputs[0],bu.inputs["Height"]); 
    if b.inputs["Normal"].links: L.new(b.inputs["Normal"].links[0].from_socket,bu.inputs["Normal"])
    L.new(bu.outputs[0],b.inputs["Normal"]); tr=N.new("ShaderNodeBsdfTranslucent"); L.new(b.inputs["Base Color"].links[0].from_socket,tr.inputs[0]); x=N.new("ShaderNodeMixShader"); x.inputs[0].default_value=.22; O=[n for n in N if n.type=="OUTPUT_MATERIAL"][0]; L.new(b.outputs[0],x.inputs[1]); L.new(tr.outputs[0],x.inputs[2]); L.new(x.outputs[0],O.inputs[0]); return o
def normale(o): X=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("normal",X); return X.reshape(-1,3)
def multe(o,n,nume,s):
    """copii care folosesc aceeași formă (nu ocupă memorie)"""
    L=[o]
    for k in range(n-1): q=bpy.data.objects.new(nume,o.data); q.rotation_mode="XYZ"; s.collection.objects.link(q); L.append(q)
    return L
def roua(o,n,r,mat,rz,sus=.25,evita=0.):
    """picături de rouă pe o scanare, așezate pe normală; rămân lipite de ea"""
    V,Nn=coord(o),normale(o); R=np.hypot(V[:,0],V[:,1]); I=np.where((Nn[:,2]>sus)&(V[:,2]>np.percentile(V[:,2],45))&(R>evita))[0]; bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1); g=bpy.context.object; g.name="pic"; g.data.materials.append(mat); g.data.polygons.foreach_set("use_smooth",[True]*len(g.data.polygons)); P=[]
    for k,q in enumerate(multe(g,n,"pic",bpy.context.scene)):
        for _ in range(60):
            i=r.choice(I); a=rz[0]+(rz[1]-rz[0])*r.random()**2.6
            if all(np.linalg.norm(V[i]-p)>a+b for p,b in P): break
        P.append((V[i],a)); q.parent=o; q.location=V[i]+Nn[i]*a*.30; q.rotation_mode="QUATERNION"; q.rotation_quaternion=Vector(Nn[i]).to_track_quat("Z","Y"); q.scale=(a,a*r.uniform(.86,1),a*.66)
def lentila(loc,q,mat,rot_=None):
    """picătura mare prin care intrăm în lumea următoare"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=1); g=bpy.context.object; g.name="lentila"; g.data.materials.append(mat); g.data.polygons.foreach_set("use_smooth",[True]*len(g.data.polygons)); g.location=loc; g.scale=(q,q,q*.72); return g
def pastaie_reala(r,m,ln=11.,g=.27,nu=260,nv=72,desc=False):
    """păstaie de vanilie: piele încrețită pe lungime, capăt îndoit; desc = tăiată, cu miezul la vedere"""
    t=np.linspace(0,1,nu); v=np.linspace(0,2*np.pi,nv,endpoint=False); T,W=np.meshgrid(t,v,indexing="ij"); a1,a2=r.uniform(.5,1.6),r.uniform(-.5,.5); x=(t-.5)*ln; y=a1*np.sin(t*np.pi*r.uniform(.8,1.3))+a2*np.sin(t*np.pi*2.7+1); z=.10*np.sin(t*7+r.random()*6); y[t>.93]+=((t[t>.93]-.93)/.07)**2*.55
    rad=g*np.clip(t*16+.25,0,1)**.7*np.clip((1-t)*13+.22,0,1)**.7*(1+.13*np.sin(t*9+r.random()*6)+.05*np.sin(t*27)); R=np.zeros_like(T)
    for k,am in((3,.10),(5,.075),(8,.060),(13,.050),(19,.034),(27,.022)): R+=am*np.sin(k*W+1.6*np.sin(T*r.uniform(5,14)+r.random()*6)+r.random()*6+T*r.uniform(-3,3))
    R=np.where(R<0,R*1.5,R*.75); fa=np.zeros_like(T)
    if desc: q=np.exp(-((W-np.pi/2)/.62)**4)*np.clip((T-.16)*9,0,1)*np.clip((.88-T)*9,0,1); R=R*(1-q)-q*.72; fa=q
    Q=rad[:,None]*(1+R); dy=np.gradient(y,x); L=np.sqrt(1+dy**2); X=np.stack([x[:,None]-dy[:,None]/L[:,None]*Q*np.cos(W),y[:,None]+Q*np.cos(W)/L[:,None],z[:,None]+Q*np.sin(W)*.86],-1); o=plasa("pastaie",X.reshape(-1,3),grila(nu,nv,True),m,(np.clip(-R*3,0,1)).ravel())
    if desc: a=o.data.attributes.new("miez","FLOAT","POINT"); a.data.foreach_set("value",fa.astype(np.float32).ravel())
    return o,X,fa
def mat_pastaie():
    m=principled("pastaie",Roughness=.30,Coat_Weight=.55,Coat_Roughness=.16); N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; a=N.new("ShaderNodeAttribute"); a.attribute_name="v"; mz=N.new("ShaderNodeAttribute"); mz.attribute_name="miez"; t=N.new("ShaderNodeTexCoord"); mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1.1,5,5); L.new(t.outputs["Object"],mp.inputs[0]); no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=2.4; no.inputs["Detail"].default_value=9; no.inputs["Roughness"].default_value=.66; L.new(mp.outputs[0],no.inputs["Vector"]); r=N.new("ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.34; e[0].color=(.0075,.0030,.0017,1); e[1].position=.74; e[1].color=(.072,.024,.0090,1); L.new(no.outputs[0],r.inputs[0]); x=N.new("ShaderNodeMix"); x.data_type="RGBA"; L.new(a.outputs["Fac"],x.inputs[0]); L.new(r.outputs[0],x.inputs[6]); x.inputs[7].default_value=(.006,.0022,.0013,1); y=N.new("ShaderNodeMix"); y.data_type="RGBA"; L.new(mz.outputs["Fac"],y.inputs[0]); L.new(x.outputs[2],y.inputs[6]); y.inputs[7].default_value=(.010,.0045,.0025,1); L.new(y.outputs[2],b.inputs["Base Color"]); n2=N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=16; n2.inputs["Detail"].default_value=8; L.new(mp.outputs[0],n2.inputs["Vector"]); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.42; bu.inputs["Distance"].default_value=.035; L.new(n2.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"]); return m
def seminte(o,X,fa,n,r,s):
    """semințele din miez: mii de boabe minuscule, negre, umede"""
    m=principled("seminte",Base_Color=(.006,.003,.002,1),Roughness=.28,Coat_Weight=.5); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); g=bpy.context.object; g.name="samanta"; g.data.materials.append(m); g.data.polygons.foreach_set("use_smooth",[True]*len(g.data.polygons)); I=np.argwhere(fa>.55)
    for q in multe(g,n,"samanta",s): i,j=I[r.integers(len(I))]; q.parent=o; a=r.uniform(.016,.030); q.location=X[i,j]+r.normal(0,.022,3)+np.array([0,0,.018]); q.scale=(a,a,a*.8)
def crema_reala():
    m=mat_crema(); N=m.node_tree.nodes; b=N["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value=.55; b.inputs["Subsurface Radius"].default_value=(.35,.20,.09); b.inputs["Subsurface Scale"].default_value=.35; b.inputs["Roughness"].default_value=.30; b.inputs["Coat Weight"].default_value=.25
    e=[n for n in N if n.type=="VALTORGB"][0].color_ramp.elements; e[0].color=(.90,.74,.50,1); e[1].color=(.60,.29,.085,1); return m
if __name__=="__main__":
    w=sys.argv[1]; s=baza(.5,32); s.render.resolution_y=int(960*.7); hdri(s,"studio.hdr",.9)
    if w=="b": o=boaba_reala(); print("axe",np.abs(coord(o)).max(0)); K=[(0,0,0),(math.pi/2,0,0),(math.pi,0,0),(-math.pi/2,0,0)]; 
    if w=="g":
        o=boaba_reala(); K=[(0,0,0)]; P=np.load(A+"gramada.npz")["P"]; o.scale=(1.04,1.04,1.04)
        for i,p in enumerate(P):
            q=o if i==0 else bpy.data.objects.new("boaba",o.data); i and s.collection.objects.link(q); q.rotation_mode="QUATERNION"; q.location=p[:3]; q.rotation_quaternion=p[3:]
        print("[n",len(P),P[:,2].max()); o.rotation_mode="XYZ"
    if w=="v":
        r=np.random.default_rng(5); m=mat_pastaie(); K=[(0,0,0)]; W=Vartej(crema_reala(),nr=360,nt=520,R=10); W.pune(0.); s.world.node_tree.nodes["Background"].inputs[1].default_value=.8
        for k in range(7): o,X,fa=pastaie_reala(r,m,desc=k==2); a=k*.9+.4; o.rotation_euler=(r.uniform(-.06,.06),0,a+1.35); R=2.55+.35*(k%2); o.location=(R*math.cos(a),R*math.sin(a),.12+.16*k*.5); k==2 and seminte(o,X,fa,2600,r,s)
        o=bpy.data.objects.new("e",None); s.collection.objects.link(o)
    if w=="r": o=roza_reala(); X=coord(o); print(X.min(0),X.max(0),X.mean(0)); c=(X.max(0)+X.min(0))/2; X=(X-c)/np.abs(X-c)[:,:2].max(); pune_coord(o,X); K=[(0,0,0),(-.6,0,0)]
    if w=="q": o=roza_reala("roza2.glb"); X=coord(o); print(X.min(0),X.max(0)); c=(X.max(0)+X.min(0))/2; X=(X-c)/np.abs(X-c)[:,:2].max(); X[:,2]-=X[:,2].max()-.4; pune_coord(o,X); K=[(0,0,0),(-.6,0,0)]
    lumina("k",(-4,-3,6),(0,0,0),420,1.5,1.5,(1,.93,.85)); c=camera((0,-6,17),(0,0,1),75,1.) if w in "gv" else camera((0,0,5.2),(0,0,0),62)
    s.render.image_settings.file_format="OPEN_EXR"; s.world.node_tree.nodes["Mix Shader"].inputs[0].default_value=0 if False else 0
    for i,e in enumerate(K): o.rotation_euler=e; s.render.filepath=f"/tmp/claude-0/s/593824757405/scratchpad/017/sch/{w}/{i:04d}.exr"; bpy.ops.render.render(write_still=True)
