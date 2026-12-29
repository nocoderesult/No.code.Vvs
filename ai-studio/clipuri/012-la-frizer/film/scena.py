"""scena.py: scaunul, telefonul, părul, luminile"""
import bpy,math,numpy as np,sys,time,os
from mathutils import Matrix
AICI=os.path.dirname(os.path.abspath(__file__))+"/"; SP=os.environ.get("ATELIER",os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/")
import telefon
def gol(): bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; return s
def scaun(rez="4k"):
    with bpy.data.libraries.load(SP+f"ph/scaun/BarberShopChair_01_{rez}.blend") as (a,b): b.objects=list(a.objects)
    c=[o for o in b.objects if o][0]; bpy.context.scene.collection.objects.link(c); return c
def hdri(f,tarie=1.,rot=0.):
    w=bpy.context.scene.world; N,L=w.node_tree.nodes,w.node_tree.links; e=N.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(f); m=N.new("ShaderNodeMapping"); t=N.new("ShaderNodeTexCoord"); L.new(t.outputs["Generated"],m.inputs[0]); L.new(m.outputs[0],e.inputs[0]); m.inputs["Rotation"].default_value=(0,0,math.radians(rot)); b=N["Background"]; L.new(e.outputs[0],b.inputs[0]); b.inputs[1].default_value=tarie
def lumina(n,loc,tinta,e,sx,sy=None,col=(1,1,1)):
    from mathutils import Vector
    d=bpy.data.lights.new(n,"AREA"); d.energy=e; d.shape="RECTANGLE"; d.size=sx; d.size_y=sy or sx; d.color=col; o=bpy.data.objects.new(n,d); o.location=loc; o.rotation_euler=(Vector(tinta)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); bpy.context.scene.collection.objects.link(o); return o
def mat_par(mel=.62,ros=.45,rug=.28,rad=.32,rnd=.35):
    m=bpy.data.materials.new("par"); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.remove(N["Principled BSDF"]); p=N.new("ShaderNodeBsdfHairPrincipled"); p.parametrization="MELANIN"; I=p.inputs; I["Melanin"].default_value=mel; I["Melanin Redness"].default_value=ros; I["Roughness"].default_value=rug; I["Radial Roughness"].default_value=rad; I["Random Color"].default_value=rnd; I["Random Roughness"].default_value=.2; L.new(p.outputs[0],N["Material Output"].inputs[0]); return m
class Fire:
    """curbele de păr din Blender, cu poziții schimbate la fiecare cadru"""
    def __init__(o,n,NP,mat,nume="par"):
        o.n,o.NP=n,NP; o.c=bpy.data.hair_curves.new(nume); o.c.add_curves([NP]*n); o.o=bpy.data.objects.new(nume,o.c); bpy.context.scene.collection.objects.link(o.o); o.c.materials.append(mat); o.r=o.c.attributes.new("radius","FLOAT","POINT"); o.v=None
        o.c.surface_uv_map=""
    def pune(o,P,raza,vit=None):
        o.c.attributes["position"].data.foreach_set("vector",P.astype(np.float32).ravel()); t=np.linspace(0,1,o.NP,dtype=np.float32); o.r.data.foreach_set("value",(np.asarray(raza,np.float32)[:,None]*(1-.55*t**3)[None]).astype(np.float32).ravel())
        if vit is not None:
            if o.v is None: o.v=o.c.attributes.new("velocity","FLOAT_VECTOR","POINT")
            o.v.data.foreach_set("vector",vit.astype(np.float32).ravel())
        o.c.update_tag()
def camera(loc,tinta,lens=70,fstop=None,foc=None):
    from mathutils import Vector
    c=bpy.data.cameras.new("cam"); o=bpy.data.objects.new("cam",c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; c.lens=lens; c.sensor_fit="VERTICAL"; c.sensor_height=36; o.location=loc; o.rotation_euler=(Vector(tinta)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=foc or (Vector(tinta)-Vector(loc)).length
    return o
def cicluri(rx,ry,sp=32,film=True):
    s=bpy.context.scene; s.render.engine="CYCLES"; c=s.cycles; c.device="CPU"; c.samples=sp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.denoising_input_passes="RGB_ALBEDO_NORMAL"; c.denoising_prefilter="FAST"
    c.max_bounces=7; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=6; c.transparent_max_bounces=8; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; s.render.resolution_x=rx; s.render.resolution_y=ry; s.render.film_transparent=film; s.render.use_persistent_data=True; s.view_settings.view_transform="AgX"; s.render.threads_mode="AUTO"
    s.cycles_curves.shape="RIBBONS" if hasattr(s,"cycles_curves") else None
# scaunul ca obstacole pentru păr (în coordonatele scaunului): spătar, tetieră, șezut, brațe
SF=np.array([[0,.34,1.05,.30,.085,.32],[0,.36,1.41,.15,.075,.075],[0,.0,.66,.36,.33,.135],[-.375,-.02,.905,.05,.30,.045],[.375,-.02,.905,.05,.30,.045]])
