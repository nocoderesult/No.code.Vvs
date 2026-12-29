"""telefon.py: telefonul (corp rotunjit cu ramă metalică, geam negru lucios, ecran cu coordonate pentru compunere)"""
import bpy,math,numpy as np
W,H,D,R=.44,.90,.052,.070   # lățime, înălțime, grosime, raza colțului (metri, telefon cât un om așezat)
def contur(inset,n=14):
    r=max(R-inset,.004); w,h=W/2-inset,H/2-inset; P=[]
    for cx,cz,a0 in ((w-r,h-r,0),(-(w-r),h-r,90),(-(w-r),-(h-r),180),(w-r,-(h-r),270)):
        for k in range(n+1): a=math.radians(a0+90*k/n); P.append((cx+r*math.cos(a),cz+r*math.sin(a)))
    return np.array(P)
def plasa(nume,inele,capat=(True,True),mat=None):
    """inele: listă de (contur Nx2, y)"""
    n=len(inele[0][0]); V=[(p[0],y,p[1]+H/2) for c,y in inele for p in c]; F=[]
    for k in range(len(inele)-1):
        for i in range(n): j=(i+1)%n; F.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    if capat[0]: F.append(tuple(range(n))[::-1])
    if capat[1]: F.append(tuple((len(inele)-1)*n+i for i in range(n)))
    m=bpy.data.meshes.new(nume); m.from_pydata(V,[],F); m.validate(); o=bpy.data.objects.new(nume,m); bpy.context.scene.collection.objects.link(o)
    for p in m.polygons: p.use_smooth=len(p.vertices)==4
    if mat: m.materials.append(mat)
    return o
def nod(m): m.use_nodes=True; return m.node_tree.nodes,m.node_tree.links
def principled(nume,**k):
    m=bpy.data.materials.new(nume); N,L=nod(m); b=N["Principled BSDF"]
    for a,v in k.items(): b.inputs[a.replace("_"," ")].default_value=v
    return m
def fa(parinte=None,sigla=None):
    rama=principled("rama",Base_Color=(.42,.27,.115,1),Metallic=1.,Roughness=.24); negru=principled("spate",Base_Color=(.006,.0065,.008,1),Roughness=.22)
    b=.011; pr=[]  # profilul marginii: sfert de cerc față, drept, sfert spate
    for k in range(7): a=math.pi/2*k/6; pr.append((contur(b*(1-math.sin(a))),b*(1-math.cos(a))))
    for k in range(7): a=math.pi/2*k/6; pr.append((contur(b*(1-math.cos(a))),D-b+b*math.sin(a)))
    corp=plasa("corp",pr,(True,True),rama)
    sp=plasa("spate",[(contur(.012),D+.0004),(contur(.0135),D+.0016)],(False,True),negru)
    geam=principled("geam",Base_Color=(.0035,.0038,.0045,1),Roughness=.045,IOR=1.5)
    g=plasa("geam",[(contur(.0082),.0002),(contur(.0088),-.0012),(contur(.0102),-.0018)],(False,True),geam)
    # ecranul: aceeași oglindă neagră, plus coordonate scrise separat, pentru filmarea pusă la montaj
    m=bpy.data.materials.new("ecran"); N,L=nod(m); p=N["Principled BSDF"]; p.inputs["Base Color"].default_value=(.0035,.0038,.0045,1); p.inputs["Roughness"].default_value=.045; p.inputs["IOR"].default_value=1.22
    tc=N.new("ShaderNodeTexCoord"); a=N.new("ShaderNodeOutputAOV"); a.aov_name="ecran"; sx=N.new("ShaderNodeSeparateXYZ"); cx=N.new("ShaderNodeCombineXYZ"); L.new(tc.outputs["UV"],sx.inputs[0]); L.new(sx.outputs[0],cx.inputs[0]); L.new(sx.outputs[1],cx.inputs[1]); cx.inputs[2].default_value=1; L.new(cx.outputs[0],a.inputs["Color"])
    q=contur(.0165); e=plasa("ecran",[(q,-.0021)],(False,False),m)
    me=e.data; me.clear_geometry(); V=[(x,-.0021,z+H/2) for x,z in q]; me.from_pydata(V,[],[tuple(range(len(V)))]); me.materials.clear(); me.materials.append(m); uv=me.uv_layers.new(name="UVMap"); x0,x1=q[:,0].min(),q[:,0].max(); z0,z1=q[:,1].min(),q[:,1].max()
    for l in me.loops: x,z=q[l.vertex_index]; uv.data[l.index].uv=((x-x0)/(x1-x0),(z-z0)/(z1-z0))
    # normala spre cameră (-Y)
    if me.polygons[0].normal.y>0: me.flip_normals()
    if g.data.polygons[-1].normal.y>0: g.data.flip_normals()
    # camera din față: un punct mic
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.0068,segments=24,ring_count=12,location=(0,-.0016,H-.040)); cam=bpy.context.object; cam.scale=(1,.25,1); cam.data.materials.append(principled("ochi",Base_Color=(.004,.005,.012,1),Roughness=.02))
    # butoane pe margine
    but=[]
    for x,z,l in ((W/2+.0012,.62,.075),(-W/2-.0012,.66,.05),(-W/2-.0012,.58,.05)):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,D/2,z)); o=bpy.context.object; o.scale=(.004,.015,l); o.data.materials.append(rama); but.append(o)
    lit=[]
    if sigla:
        import unelte3d as U
        t=U.text3d("S&T",sigla,.150,.0010,principled("aurs",Base_Color=(.80,.58,.28,1),Metallic=1.,Roughness=.20),None,.0004); t.rotation_euler=(math.radians(90),0,0); t.location=(0,D+.0030,H*.60); lit.append(t)  # văzut din față = întors; în oglindă se citește drept
    r=bpy.data.objects.new("telefon",None); bpy.context.scene.collection.objects.link(r)
    for o in [corp,sp,g,e,cam]+but+lit: o.parent=r
    if parinte: r.parent=parinte
    return r
