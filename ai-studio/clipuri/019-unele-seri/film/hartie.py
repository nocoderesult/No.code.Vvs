"""hartie.py OUT.npz: hârtia neagră din cutie, simulată ca pânză: foaia e mai mare decât cutia, se mototolește singură între pereți, sub greutatea sticlei culcate"""
import bpy,sys,time,numpy as np
from mathutils import noise,Vector
L_,W_,D_=6.1,4.4,2.35
def foaie(nx,ny,w,h,z,sem):
    x,y=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(-h/2,h/2,ny),indexing="ij"); Z=np.array([noise.fractal(Vector((a*.8+sem*7,b*.8,sem)),1.,2.,5) for a,b in zip(x.ravel(),y.ravel())])*.30+z
    m=bpy.data.meshes.new("f"); m.from_pydata(np.stack([x.ravel(),y.ravel(),Z],1).tolist(),[],[(i*ny+j,i*ny+j+1,(i+1)*ny+j+1,(i+1)*ny+j) for i in range(nx-1) for j in range(ny-1)]); o=bpy.data.objects.new("f",m); bpy.context.scene.collection.objects.link(o)
    c=o.modifiers.new("c","CLOTH"); s=c.settings; s.quality=9; s.mass=.25; s.tension_stiffness=60; s.compression_stiffness=60; s.shear_stiffness=40; s.bending_model="LINEAR"; s.bending_stiffness=1.2; s.tension_damping=20; s.bending_damping=2; s.air_damping=1.5; s.shrink_min=-.42; q=c.collision_settings; q.use_self_collision=True; q.self_distance_min=.022; q.distance_min=.03; q.collision_quality=4; c.point_cache.frame_end=200; return o
def ziduri(o): m=o.modifiers.new("k","COLLISION"); o.collision.thickness_outer=.03; o.collision.cloth_friction=12; return o
if __name__=="__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.frame_end=200
    def cub(loc,dim): bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=dim; bpy.ops.object.transform_apply(location=False,scale=True); return ziduri(o)
    cub((0,0,-.2),(9,8,.6)); [cub((k*(L_/2+.3),0,3),(1.,9,8)) for k in(-1,1)]; [cub((0,k*(W_/2+.32),3),(9,1.,8)) for k in(-1,1)]
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.08,depth=3.3,rotation=(0,1.5708,0),location=(-.45,0,6)); b=ziduri(bpy.context.object); bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.45,depth=2.2,rotation=(0,1.5708,0),location=(1.6,0,6)); g=ziduri(bpy.context.object)
    for o in(b,g): o.keyframe_insert("location",frame=12); o.location.z=1.42; o.keyframe_insert("location",frame=60)
    r=float(sys.argv[2]) if len(sys.argv)>2 else 1.; F=[foaie(int(150*r),int(108*r),5.5,3.8,1.6,1)]; t=time.time()
    for n in range(1,91): sc.frame_set(n)
    dg=bpy.context.evaluated_depsgraph_get(); X=[]
    for o in F: m=o.evaluated_get(dg).data; q=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get("co",q); X.append(q.reshape(int(150*r),int(108*r),3).astype(np.float16))
    np.savez_compressed(sys.argv[1],X=np.stack(X)); print(round(time.time()-t),"s",X[0].reshape(-1,3).min(0),X[0].reshape(-1,3).max(0))
