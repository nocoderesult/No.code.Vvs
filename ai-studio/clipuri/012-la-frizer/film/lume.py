"""lume.py: scena comună (scaun, telefon, lumini, cameră, randare pe straturi)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scena import *
from mathutils import Vector
import par,telefon,unelte3d,litere_par as LP
from par import W,H,D,K,ss
MEL=dict(mel=.40,ros=.60,rug=.24,rad=.32,rnd=.45)
def Rz(a): return Matrix.Rotation(math.radians(a),4,"Z")
def Rx(a): return Matrix.Rotation(math.radians(a),4,"X")
def Ry(a): return Matrix.Rotation(math.radians(a),4,"Y")
def Tr(x,y,z): return Matrix.Translation((x,y,z))
SEZUT=Tr(0,.085,.785)
def poz_telefon(ung=0,inc=-9,lat=0,sus=0,rot=0,ridica=0): return Rz(ung)@Tr(0,0,ridica)@SEZUT@Tr(0,0,sus)@Rz(rot)@Rx(inc)@Ry(lat)
def m34(M): return np.array(M)[:3]
def lumini(k=1.):
    L={}; L["cheie"]=lumina("cheie",(-1.6,-2.7,2.75),(0,0,1.25),215*k,1.0,1.0,(1,.94,.87)); L["c1"]=lumina("contra1",(1.35,1.05,2.45),(0,.1,1.35),150*k,.30,1.5,(1,.84,.64)); L["c2"]=lumina("contra2",(-1.45,1.05,2.1),(0,.1,1.25),120*k,.30,1.5,(1,.88,.72)); L["fata"]=lumina("fata",(1.9,-2.6,1.2),(0,0,1.1),46*k,1.6,1.6,(.78,.87,1)); return L
def alege(L,f0=0):
    """doar cadrele cerute prin LISTA (randare împărțită pe mai multe calculatoare)"""
    e=os.environ.get("LISTA"); q=set(int(x)+f0 for x in e.split(",")) if e else None; return [x for x in L if q is None or x in q]
def straturi(s,ecran=True):
    v=s.view_layers[0]
    if ecran: a=v.aovs.add(); a.name="ecran"; a.type="COLOR"
    i=s.render.image_settings; i.media_type="MULTI_LAYER_IMAGE"; i.file_format="OPEN_EXR_MULTILAYER"; i.color_depth="16"; i.exr_codec="ZIP"
def randeaza(s,f): s.render.filepath=f; t=time.time(); bpy.ops.render.render(write_still=True); return time.time()-t
def emblema(sc,intors=False,z0=1.075,raza=.128):
    """S&T auriu, aplicat pe spatele scaunului (urmează curbura pielii)"""
    from unelte3d import aur,text3d
    A=aur(.20,(.80,.58,.28,1)); inv=sc.matrix_world.inverted(); dep=bpy.context.evaluated_depsgraph_get(); r=bpy.data.objects.new("emblema",None); bpy.context.scene.collection.objects.link(r)
    def pe(x,z):
        ok,loc,n,_=sc.ray_cast(inv@Vector((x,2.,z)),inv.to_3x3()@Vector((0,-1,0)),depsgraph=dep); return (sc.matrix_world@loc) if ok else Vector((x,.44,z))
    # inelul: țeavă subțire pe suprafață
    for ra,g in ((raza,.0036),(raza*.90,.0016)):
        c=bpy.data.curves.new("inel","CURVE"); c.dimensions="3D"; c.bevel_depth=g; c.bevel_resolution=4; sp=c.splines.new("POLY"); n=120; sp.points.add(n-1); sp.use_cyclic_u=True
        for i,p in enumerate(sp.points): a=2*math.pi*i/n; q=pe(ra*math.cos(a),z0+ra*math.sin(a)); p.co=(q.x,q.y+g*.6,q.z,1)
        c.materials.append(A); o=bpy.data.objects.new("inel",c); bpy.context.scene.collection.objects.link(o); o.parent=r
    t=text3d("S&T",AICI+"bodoni.ttf",raza*.98,.0016,A,r,.0006); q=pe(0,z0); t.rotation_euler=(math.radians(90),0,math.radians(180)); t.location=(0,q.y+.0045,z0-.002)
    if intors: t.scale=(-1,1,1)
    r.parent=sc; r.matrix_parent_inverse=sc.matrix_world.inverted(); return r
def fara_cheie_pe_geam(L,T):
    """lumina principală nu se mai oglindește în geamul telefonului (rămâne pe păr, piele și metal)"""
    s=bpy.context.scene; c=bpy.data.collections.new("fara_geam"); s.collection.children.link(c)
    for o in s.objects:
        if o.type in("MESH","CURVE","FONT","CURVES") and not (o.parent==T and o.name.startswith(("geam","ecran"))): c.objects.link(o)
    for k in ("cheie","fata"): L[k].light_linking.receiver_collection=c
    return c
def scena(sigla=None,embl=True,intors=False):
    s=gol(); hdri(AICI+"mediu.exr",.85); sc=scaun(); T=telefon.fa(sigla=sigla)
    if embl: bpy.context.view_layer.update(); emblema(sc,intors)
    return s,sc,T
