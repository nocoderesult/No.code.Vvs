import sys,time,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sticla import *
def studio(E,rotz=0,k=1.):
    im=bpy.data.images.new("studio",E.shape[1],E.shape[0],float_buffer=True); im.pixels.foreach_set(np.dstack([E,np.ones(E.shape[:2],np.float32)]).astype(np.float32).ravel()); im.pack(); W=bpy.context.scene.world; N,L=W.node_tree.nodes,W.node_tree.links; e=N.new("ShaderNodeTexEnvironment"); e.image=im; L.new(e.outputs[0],N["Background"].inputs[0]); m=N.new("ShaderNodeMapping"); t=N.new("ShaderNodeTexCoord"); L.new(t.outputs["Generated"],m.inputs[0]); L.new(m.outputs[0],e.inputs[0]); m.inputs["Rotation"].default_value=(0,0,math.radians(rotz)); N["Background"].inputs[1].default_value=k; return N["Background"]
def lumina(n,loc,t,e,sx,sy=None,col=(1,1,1),vis=True):
    d=bpy.data.lights.new(n,"AREA"); d.energy=e; d.shape="RECTANGLE"; d.size=sx; d.size_y=sy or sx; d.color=col; o=bpy.data.objects.new(n,d); o.location=loc; o.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); bpy.context.scene.collection.objects.link(o); o.visible_camera=False; return o
def panou(n,loc,t,sx,sy,k,col=(1,1,1),cam=False,moale=True):
    """panou luminos cu margini moi: se vede frumos în sticlă"""
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.name=n; o.scale=(sx,sy,1); o.location=loc; o.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat("Z","Y").to_euler(); m=bpy.data.materials.new(n); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.remove(N["Principled BSDF"]); e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=k; L.new(e.outputs[0],N["Material Output"].inputs[0]); o.data.materials.append(m); o.visible_camera=cam; o.visible_shadow=False
    if moale:
        t=N.new("ShaderNodeTexCoord"); g=N.new("ShaderNodeTexGradient"); g.gradient_type="QUADRATIC_SPHERE"; mp=N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(-1,-1,0); mp.inputs["Scale"].default_value=(2,2,1); mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=k*2.2; L.new(t.outputs["UV"],mp.inputs[0]); L.new(mp.outputs[0],g.inputs[0]); L.new(g.outputs[1],mu.inputs[0]); L.new(mu.outputs[0],e.inputs[1])
    return o
def baza(q,sp):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.02,.022,.026,1); w.node_tree.nodes["Background"].inputs[1].default_value=.4
    NT=w.node_tree; lp=NT.nodes.new("ShaderNodeLightPath"); ng=NT.nodes.new("ShaderNodeBackground"); ng.inputs[0].default_value=(0,0,0,1); mx=NT.nodes.new("ShaderNodeMixShader"); NT.links.new(lp.outputs["Is Camera Ray"],mx.inputs[0]); NT.links.new(NT.nodes["Background"].outputs[0],mx.inputs[1]); NT.links.new(ng.outputs[0],mx.inputs[2]); NT.links.new(mx.outputs[0],NT.nodes["World Output"].inputs[0]); s.render.engine="CYCLES"; c=s.cycles; c.device="CPU"; c.samples=sp; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=16; c.transmission_bounces=14; c.glossy_bounces=6; c.diffuse_bounces=2; c.transparent_max_bounces=16; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=8; s.render.resolution_x=int(1080*q); s.render.resolution_y=int(1920*q); s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Medium High Contrast"; s.render.use_persistent_data=True; return s
def camera(loc,t,lens,f=None,foc=None):
    c=bpy.data.cameras.new("c"); o=bpy.data.objects.new("c",c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.lens=lens; o.location=loc; o.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=foc or (Vector(t)-Vector(loc)).length
    return o
def masa(rug=.16,col=(.012,.013,.015)):
    bpy.ops.mesh.primitive_plane_add(size=60); o=bpy.context.object; o.data.materials.append(principled("masa",Base_Color=(*col,1),Roughness=rug)); return o
if __name__=="__main__":
    t=time.time(); q,sp=float(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3]; eticheta(A+"et.png"); s=baza(q,sp); O=sticla(tex=A+"et.png"); O["R"].rotation_euler=(0,0,math.radians(-6)); masa()
    camera((0,-17,3.1),(0,0,2.02),100)
    lumina("cheie",(-3.2,-7.5,4.6),(0,0,1.7),520,2.2,3.4,(1,.97,.92)); panou("stg",(-4.2,-.6,2.6),(0,0,2.2),1.3,5.5,5); panou("dr",(4.0,1.0,2.6),(0,0,2.2),.8,5.5,7); panou("spate",(0,6.5,2.4),(0,0,2.2),6.5,7.,1.5,(1,.93,.82),True)
    s.render.filepath=out; bpy.ops.render.render(write_still=True); print("randat",round(time.time()-t,1))
