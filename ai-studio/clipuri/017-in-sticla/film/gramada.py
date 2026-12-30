"""gramada.py OUT.npz: boabele cad și se așază (fizică Blender). Salvează pozițiile și rotațiile"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from lumi import *
def boaba_mica():
    X,F,q=boaba_mesh(6,9); return plasa("c",X*np.array([1,.98,1]),F,principled("x"))
s=baza(.1,1); r=np.random.default_rng(6); bpy.ops.rigidbody.world_add(); s.rigidbody_world.time_scale=1.6; g=boaba_mica(); L=[]; n=300
def rb(o,t): bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.rigidbody.object_add(type=t); o.select_set(False); return o.rigid_body
for k in range(n):
    o=g if k==0 else bpy.data.objects.new("c",g.data)
    if k: s.collection.objects.link(o)
    a=r.random()*6.283; R=7.2*math.sqrt(r.random()); o.location=(R*math.cos(a)*.75,R*math.sin(a)*1.15,1.+k*.04); o.rotation_euler=tuple(r.uniform(0,6.28,3)); b=rb(o,"ACTIVE"); b.collision_shape="CONVEX_HULL"; b.friction=.55; b.restitution=.05; b.mass=.1; b.angular_damping=.3; L.append(o)
bpy.ops.mesh.primitive_plane_add(size=80); b=rb(bpy.context.object,"PASSIVE"); b.friction=.7; b.collision_shape="BOX"
for x,y,sx,sy in((6.6,0,.5,24),(-6.6,0,.5,24),(0,10.2,24,.5),(0,-10.2,24,.5)): bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,20)); o=bpy.context.object; o.scale=(sx,sy,44); bpy.ops.object.transform_apply(scale=True,location=False); b=rb(o,"PASSIVE"); b.collision_shape="BOX"
s.rigidbody_world.substeps_per_frame=5; s.rigidbody_world.solver_iterations=8; s.rigidbody_world.point_cache.frame_end=130
for f in range(1,131): s.frame_set(f)
dg=bpy.context.evaluated_depsgraph_get(); P=[]; 
for o in L: m=o.evaluated_get(dg).matrix_world; P.append([*m.to_translation(),*m.to_quaternion()])
P=np.array(P); print("z",np.percentile(P[:,2],[0,50,90,100]).round(2)); np.savez_compressed(sys.argv[1],P=P.astype(np.float32))
