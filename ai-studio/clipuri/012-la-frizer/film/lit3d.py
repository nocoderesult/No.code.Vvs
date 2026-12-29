"""lit3d.py: literele clipului, tăiate din conturul fontului: față crem satinată, muchie aurie teșită (ca literele de pe vitrinele vechi de frizerie).
lit3d.py proba | lit3d.py FISIER.json  (lista de cuvinte). Fiecare cuvânt -> un EXR RGBA + un json cu marginile fiecărei litere."""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("FONT_ANYBODY",os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonturi"))
from scena import *
import skia,litere,telefon,time
from mathutils import Vector
PXM=.001  # 1 px de ecran = 1 mm
def puncte(path,n=18):
    """conturul (skia) -> liste de puncte închise, y în sus"""
    C=[];c=[]
    for v,p in path:
        if v==skia.Path.kMove_Verb:
            if len(c)>2: C.append(c)
            c=[(p[0].x(),p[0].y())]
        elif v==skia.Path.kLine_Verb: c.append((p[1].x(),p[1].y()))
        elif v==skia.Path.kQuad_Verb:
            for t in np.linspace(0,1,n+1)[1:]: a,b,d=(1-t)**2,2*t*(1-t),t*t; c.append((a*p[0].x()+b*p[1].x()+d*p[2].x(),a*p[0].y()+b*p[1].y()+d*p[2].y()))
        elif v==skia.Path.kCubic_Verb:
            for t in np.linspace(0,1,n+1)[1:]: a,b,d,e=(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3; c.append((a*p[0].x()+b*p[1].x()+d*p[2].x()+e*p[3].x(),a*p[0].y()+b*p[1].y()+d*p[2].y()+e*p[3].y()))
        elif v==skia.Path.kConic_Verb:
            q=skia.Path.ConvertConicToQuads(p[0],p[1],p[2],1.,2) if False else [p[0],p[1],p[2]]; c.append((q[2].x(),q[2].y()))
        elif v==skia.Path.kClose_Verb:
            if len(c)>2: C.append(c); 
            c=[]
    if len(c)>2: C.append(c)
    O=[]
    for c in C:
        c=np.array(c); d=np.hypot(*(c-np.roll(c,1,0)).T); c=c[d>.02]; O.append(np.c_[c[:,0],-c[:,1]])
    return O
def des(f,pas=6.):
    """conturul cu puncte dese, ca întinderea să nu lase segmente drepte lungi"""
    g=np.r_[f,f[:1]]; O=[]
    for p,q in zip(g[:-1],g[1:]): n=max(1,int(np.hypot(*(q-p))/pas)); O.append(p+(q-p)*np.linspace(0,1,n,endpoint=False)[:,None])
    return np.concatenate(O)
def mat_litera(fata=(.86,.80,.69),aur=(.80,.55,.22),rug=.40,nume="litera"):
    """față (normala spre cameră) crem satinat; restul aur lustruit"""
    m=bpy.data.materials.new(nume); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; a=N["Principled BSDF"]; a.inputs["Base Color"].default_value=(*fata,1); a.inputs["Roughness"].default_value=rug; a.inputs["Coat Weight"].default_value=.25; a.inputs["Coat Roughness"].default_value=.18
    b=N.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value=(*aur,1); b.inputs["Metallic"].default_value=1.; b.inputs["Roughness"].default_value=.17
    g=N.new("ShaderNodeNewGeometry"); t=N.new("ShaderNodeVectorTransform"); t.vector_type="NORMAL"; t.convert_from="WORLD"; t.convert_to="OBJECT"; L.new(g.outputs["True Normal"],t.inputs[0]); s=N.new("ShaderNodeSeparateXYZ"); L.new(t.outputs[0],s.inputs[0]); c=N.new("ShaderNodeMath"); c.operation="GREATER_THAN"; c.inputs[1].default_value=.985; L.new(s.outputs[2],c.inputs[0]); x=N.new("ShaderNodeMixShader"); L.new(c.outputs[0],x.inputs[0]); L.new(b.outputs[0],x.inputs[1]); L.new(a.outputs[0],x.inputs[2]); L.new(x.outputs[0],N["Material Output"].inputs[0]); return m
def litera3d(C,x0,mat,gros=46,bev=5.,sus=0.,par=None):
    """C: contururi în px; x0: poziția în cuvânt (px)"""
    c=bpy.data.curves.new("lit","CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=(gros/2-bev)*PXM; c.bevel_depth=bev*PXM; c.bevel_resolution=1; c.offset=-bev*PXM*.75
    for f in C:
        s=c.splines.new("POLY"); s.points.add(len(f)-1); s.use_cyclic_u=True; s.points.foreach_set("co",np.c_[f[:,0]*PXM,f[:,1]*PXM,np.zeros(len(f)),np.ones(len(f))].astype(np.float32).ravel())
    c.materials.append(mat); o=bpy.data.objects.new("lit",c); bpy.context.scene.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(x0*PXM,0,sus*PXM)
    if par: o.parent=par
    return o
def lumini_lit(k=1.):
    lumina("cheie",(-.9,-2.3,1.5),(0,0,.05),62*k,1.1,1.1,(1,.95,.88)); lumina("c1",(1.5,.9,1.1),(0,0,.1),70*k,.30,2.0,(1,.84,.62)); lumina("c2",(-1.5,.9,1.0),(0,0,.1),60*k,.30,2.0,(1,.88,.70)); lumina("fata",(1.7,-2.2,-.2),(0,0,.05),13*k,1.4,1.4,(.78,.87,1)); lumina("jos",(0,-.7,-1.5),(0,0,0),16*k,1.6,.3,(1,.80,.55))
def camera_lit(w,h,cx,cy,dist=4.2,ridic=0.):
    """1 px = 1 mm în planul feței"""
    s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y=int(w),int(h); c=bpy.data.cameras.new("cam"); o=bpy.data.objects.new("cam",c); s.collection.objects.link(o); s.camera=o; c.sensor_fit="HORIZONTAL"; c.sensor_width=36; c.lens=36*dist/(w*PXM); o.rotation_euler=(math.pi/2,0,0); o.location=(cx*PXM,-dist-.023,(cy+ridic)*PXM); c.shift_y=-ridic/w; return o
def randeaza_cuvant(sp,out):
    """sp: nume,text,lat,gros,h (majuscula, px), spatiu, [fata], [q] (cât de mare față de ecran)"""
    q=sp.get("q",1.); L,w=litere.cuvant(sp["text"],lat=sp.get("lat",88),gros=sp.get("gros",850),h=sp["h"],spatiu=sp.get("spatiu",.05)); m=mat_litera(**({"fata":sp["fata"]} if "fata" in sp else {})); O=[]; box=[]; pad=70; sus=0; jos=0
    for l in L:
        C=puncte(l["p"])
        if not C: continue
        if "harta" in sp:
            Y,Z=np.array(sp["harta"].get(l["c"],sp["harta"]["*"])).T; C=[np.c_[(g:=des(f))[:,0],np.interp(g[:,1],Y,Z)] for f in C]
        O.append(litera3d(C,l["x"],m,gros=sp.get("adanc",46),bev=sp.get("bev",5.))); a=np.concatenate(C); box.append([l["c"],float(l["x"]+a[:,0].min()),float(l["x"]+a[:,0].max()),float(a[:,1].min()),float(a[:,1].max())]); sus=max(sus,a[:,1].max()); jos=min(jos,a[:,1].min())
    x0=min(b[1] for b in box)-pad; x1=max(b[2] for b in box)+pad; y0=jos-pad; y1=sus+pad; WW,HH=int(round(x1-x0)),int(round(y1-y0)); cam=camera_lit(WW,HH,(x0+x1)/2,(y0+y1)/2,ridic=sp.get("ridic",0.)); s=bpy.context.scene; s.render.resolution_x=int(WW*q); s.render.resolution_y=int(HH*q); s.render.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True)
    json.dump(dict(w=w,x0=x0,y1=y1,W=int(WW*q),H=int(HH*q),q=q,h=sp["h"],lit=box),open(out.replace(".exr",".json"),"w")); [bpy.data.objects.remove(o,do_unlink=True) for o in O+[cam]]; return round(time.time()-t,1)
def pregateste(sp=48,mediu=.8):
    s=gol(); hdri(AICI+"mediu.exr",mediu); lumini_lit(); cicluri(100,100,sp,True); i=s.render.image_settings; i.file_format="OPEN_EXR"; i.color_mode="RGBA"; i.color_depth="16"; return s
if __name__=="__main__":
    lista=json.load(open(sys.argv[1])); d=sys.argv[2]; os.makedirs(d,exist_ok=True); k,n=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,1); pregateste()
    for i,sp in enumerate(lista):
        if i%n!=k: continue
        o=d+sp["nume"]+".exr"
        if os.path.exists(o) and not sp.get("refa"): continue
        print(sp["nume"],randeaza_cuvant(sp,o),flush=True)
