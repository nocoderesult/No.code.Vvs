"""stadii.py SCENA sarma|lut OUT Q SPP cadre: aceleași scene, cu aceeași cameră, în stadiile de lucru, pentru „Cum am făcut-o”. SCENA=cad: boabele cad în grămadă (fizica adevărată, din CAD=traseu.npz)"""
import sys,os; AR=sys.argv; sys.argv=["film.py"]; A0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,A0); import film as FI; from film import *
def rarit(m,tinta_):
    """aceeași formă, cu mai puține fețe, ca să se vadă plasa"""
    if len(m.polygons)<=tinta_*1.2: return
    o=bpy.data.objects.new("rar",m); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new("d","DECIMATE"); d.ratio=tinta_/len(m.polygons); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); n=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    for q in [q for q in bpy.data.objects if q.type=="MESH" and q.data==m]: q.data=n
TI=dict(roza=16000,boaba=700,pastaie=1700,sticla=2600,lichid=1500,lentila=300,pic=60,bloc=300,capac=260,guler=240,tub=60,eticheta=90)
def mat_sarma(g):
    m=bpy.data.materials.new("sarma"); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); w=N.new("ShaderNodeWireframe"); w.use_pixel_size=True; w.inputs[0].default_value=g; i=N.new("ShaderNodeObjectInfo"); l=N.new("ShaderNodeLayerWeight"); l.inputs[0].default_value=.35; mu=N.new("ShaderNodeMix"); mu.data_type="RGBA"; mu.inputs[6].default_value=(.020,.017,.016,1); mu.inputs[7].default_value=(.085,.062,.052,1); L.new(l.outputs["Facing"],mu.inputs[0]); x=N.new("ShaderNodeMix"); x.data_type="RGBA"; L.new(w.outputs[0],x.inputs[0]); L.new(mu.outputs[2],x.inputs[6]); L.new(i.outputs["Color"],x.inputs[7]); e=N.new("ShaderNodeEmission"); L.new(x.outputs[2],e.inputs[0]); L.new(e.outputs[0],N.new("ShaderNodeOutputMaterial").inputs[0]); return m
def sc_cad(s):
    hdri(s,"studio.hdr",.75,-60); D=np.load(os.environ["CAD"])["T"]; o=boaba_reala(); L=multe(o,D.shape[1],"boaba",s); lumina("cheie",(-7,5,11),(0,0,2),1500,1.6,1.6,(1,.87,.70)); lumina("contra",(8,-3,6),(0,0,2),900,1.2,6,(1,.62,.36)); bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(principled("fund",Base_Color=(.008,.003,.0015,1),Roughness=.5)); c=camera((0,-20,14),(0,0,2),50,8.)
    for q in L: q.rotation_mode="QUATERNION"; q.scale=(1.04,)*3
    def f(n):
        i=min(max(int(round(6+n*3.4)),0),len(D)-1); 
        for q,p in zip(L,D[i]): q.location=p[:3]; q.rotation_quaternion=p[3:]
        u=n/27.; d=25-9*ies(u,0,1,2.2); a=-.45+.35*u; h=.75; c.location=(d*math.sin(a)*math.cos(h),-d*math.cos(a)*math.cos(h),2+d*math.sin(h)); c.rotation_euler=(Vector((0,0,1.6))-c.location).to_track_quat("-Z","Y").to_euler(); c.data.dof.focus_distance=d
    return f
if __name__=="__main__":
    k,st,out,q,sp=AR[1],AR[2],AR[3],float(AR[4]),int(AR[5]); L=[int(x) for x in AR[6].split(",")]; os.makedirs(out,exist_ok=True); s=baza(q,sp); s.render.image_settings.file_format="PNG"; f=(sc_cad if k=="cad" else FN[k])(s); s.view_settings.view_transform="Standard"
    M=[o for o in bpy.data.objects if o.type=="MESH"]; nm=lambda o:o.name.split(".")[0]
    if st=="sarma":
        for m in {o.data for o in M}:
            t=[TI[nm(o)] for o in M if o.data==m and nm(o) in TI]; t and rarit(m,t[0])
        for o in bpy.data.objects:
            if o.type!="MESH": continue
            a=nm(o); o.color=(1.,.36,.05,1) if a in("sticla","capac","guler","tub","lentila","crema") else ((.95,.10,.13,1) if a=="roza" else (1.,.62,.30,1) if a in("boaba","pastaie") else (.55,.50,.46,1)); 
            if a in("Plane","stg","dr","spate","samanta","seminte_crema","frunza","lichid","crema"): o.hide_render=True
        w=bpy.data.worlds.new("gol"); w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.012,.010,.010,1); s.world=w; vm=mat_sarma(float(os.environ.get("GROS","1.1")))
        s.cycles.max_bounces=0
        for c in bpy.data.cameras: c.dof.use_dof=False
    else:
        for o in M:
            if nm(o) in("samanta",): o.hide_render=True
        vm=principled("lut",Base_Color=(.60,.50,.43,1),Roughness=.62)
    bpy.context.view_layer.material_override=vm; s.render.use_motion_blur=False
    for n in L:
        t=time.time(); f(n); s.frame_set(n); f(n); s.render.filepath=f"{out}/{n:04d}.png"; bpy.ops.render.render(write_still=True); print("cadru",k,st,n,round(time.time()-t,1),flush=True)
