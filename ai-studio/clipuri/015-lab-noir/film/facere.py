"""facere.py: sticla construită pas cu pas, aceeași scenă ca în reclamă. Pași (cadre): plasa 0, lutul 30, sticla 60, lichidul 90, eticheta 120, pompa și capacul 150, luminile 180/195/210, gata 225–270"""
from film import *
PASI=dict(plasa=0,lut=30,sticla=60,lichid=90,eticheta=120,capac=150,lum1=180,lum2=195,lum3=210,gata=225,fin=270)
def sc_mk(s):
    texturi(["gol"]); O=sticla(tex=TX("gol")); L=Lichid(O["lichid"],200); m=masa(.13); sp=spate(1.6,loc=(0,6.5,1.5),sx=7.5,sy=7.); k0=lumina("cheie",(-3.4,-7.5,4.8),(0,0,1.7),620,2.0,3.2,(1,.96,.90)); p1=panou("stg",(-4.0,-.4,2.6),(0,0,2.2),1.0,5.8,6,(1,.97,.92)); p2=panou("dr",(3.9,.9,2.6),(0,0,2.2),.6,5.8,8,(1,.97,.92)); neutru=lumina("neutru",(-4,-9,9),(0,0,2),900,7,7); c=camera((0,-17,2.9),(0,0,2.9),92,8.)
    lut=principled("lut",Base_Color=(.42,.42,.42,1),Roughness=.75); W=bpy.data.materials.new("plasa"); W.use_nodes=True; N,K=W.node_tree.nodes,W.node_tree.links; N.remove(N["Principled BSDF"]); e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(1,.72,.30,1); e.inputs[1].default_value=1.6; K.new(e.outputs[0],N["Material Output"].inputs[0])
    ob=[o for o in bpy.data.objects if o.type=="MESH" and not o.name.startswith(("Plane","stg","dr","spate"))]; mats={o.name:[x.material for x in o.material_slots] for o in ob}; bg=s.world.node_tree.nodes["Background"]
    PF=[(0,.0),(.9,0),(1,.10),(1,2.25)]+[(ext(z),z) for z in np.linspace(2.3,3.02,14)]+[(.36,3.05),(.36,3.12)]; fir=[]
    def curba(P,ci=False):
        cu=bpy.data.curves.new("fir","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.0065; q=cu.splines.new("POLY"); q.points.add(len(P)-1); [setattr(q.points[i],"co",(*p,1)) for i,p in enumerate(P)]; q.use_cyclic_u=ci; o=bpy.data.objects.new("fir",cu); s.collection.objects.link(o); cu.materials.append(W); o.parent=O["R"]; return o
    for k in range(24): a=k*math.pi/12; fir.append((k/24,curba([(r*math.cos(a),r*math.sin(a),z) for r,z in PF])))
    for z,r in [(0,.9),(.1,1),(.6,1),(1.2,1),(1.8,1),(2.25,1),(2.6,ext(2.6)),(2.85,ext(2.85)),(3.0,ext(3.0)),(3.1,.36),(3.12,.403),(3.6,.403),(4.13,.403)]: fir.append((z/4.4,curba([(r*math.cos(t),r*math.sin(t),z) for t in np.linspace(0,2*np.pi,72,endpoint=False)],True)))
    for k in range(12): a=k*math.pi/6; fir.append((.75+k/60,curba([(.403*math.cos(a),.403*math.sin(a),z) for z in(3.06,4.13)])))
    P=PASI
    def f(n):
        v=n/270; an=math.radians(-58+58*iesire(n,0,270,1.4)); O["R"].rotation_euler=(0,0,an-math.radians(1)); d=19.4-1.4*v; cam_pune(c,(0,-d,2.95),(0,0,3.05),foc=d-1)
        for q,o in fir: o.hide_render=not(n<P["lut"]+4) or q>n/22+.02; 
        for o in ob:
            g=o.name.split(".")[0]; et=g=="eticheta"; li=g=="lichidA" or g=="lichid"; ca=g.startswith("capac"); po=g in("guler","apas","tub","cot","Cylinder")
            o.hide_render=n<P["lut"] or (n<P["lichid"] and li and n>=P["sticla"]) or (n<P["sticla"] and (li or po)) or (n<P["eticheta"] and et) or (P["sticla"]<=n<P["capac"] and (ca or po))
            for sl,mt in zip(o.material_slots,mats[o.name]): sl.material=lut if n<P["sticla"] else mt
        L.pune(.66+(2.80-.66)*iesire(n,P["lichid"],P["lichid"]+20,2.4) if n>=P["lichid"] else 2.8,.09*math.exp(-max(n-110,0)/14)*math.cos((n-90)*.42) if n>=90 else 0,.4)
        for o in bpy.data.objects:
            if o.name.startswith("capac") and o.name=="capac": o.location=(0,0,((max(165-n,0)/15)**1.7)*2.4 if n>=P["capac"] else 0)
        u=min(max((n-P["eticheta"])/14,0),1); O["eticheta"].location=(0,-(1-iesire(n,120,134,3))*.9,0)
        A=n<P["lum1"]; neutru.data.energy=(900 if n<P["sticla"] else 520) if A else 0; bg.inputs[1].default_value=(.9 if n<P["lut"] else 1.1) if A else .4
        k0.data.energy=620*(n>=P["lum1"]); emisie(p1,(1.2 if A and n>=P["sticla"] else 6.*(n>=P["lum2"]))*2.2); emisie(p2,(1.2 if A and n>=P["sticla"] else 8.*(n>=P["lum2"]))*2.2); emisie(sp,(.55*(n>=P["sticla"]) if A else 1.6*iesire(n,P["lum3"],P["lum3"]+8,2)*(n>=P["lum3"]))*2.2); m.hide_render=n<P["lut"]
    if os.environ.get("STADII"):  # aceeași poziție în toate stadiile: cadrul = stadiu*1000 + cadrul clipului (0..212), pentru „fereastra cu raze X”
        ST=(26,45,75,115,140,175,265)
        def g(n): m=n%1000; f(ST[n//1000]); q=min(m/212,1); a=math.radians(26*(1-q)**1.6); O["R"].rotation_euler=(0,0,a); cam_pune(c,(0,-18.0,2.95),(0,0,2.75),foc=17.)
        return g
    return f
if __name__=="__main__":
    out,q,sp=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); L=[int(x) for x in (os.environ.get("LISTA") or sys.argv[4]).split(",")]; os.makedirs(out,exist_ok=True); s=baza(q,sp); s.render.image_settings.file_format="OPEN_EXR"; s.render.image_settings.color_depth="16"; s.render.image_settings.exr_codec="DWAA"; f=sc_mk(s)
    for n in L: t=time.time(); f(n); s.frame_set(n); f(n); s.render.filepath=f"{out}/{n:04d}.exr"; bpy.ops.render.render(write_still=True); print("cadru",n,round(time.time()-t,1),flush=True)
