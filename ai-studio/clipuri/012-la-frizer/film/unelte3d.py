"""unelte3d.py: mașina de tuns (aurie, cu plăcuța S&T), foarfeca, pieptenele, făcute din cod"""
import bpy,math,os,numpy as np
from telefon import principled
SPT=os.path.dirname(os.path.abspath(__file__))+"/"
def obiect(nume,V,F,mat=None,neted=True,parinte=None):
    m=bpy.data.meshes.new(nume); m.from_pydata([tuple(map(float,v)) for v in V],[],F); m.validate(); o=bpy.data.objects.new(nume,m); bpy.context.scene.collection.objects.link(o)
    if neted:
        for p in m.polygons: p.use_smooth=True
    if mat: m.materials.append(mat)
    if parinte: o.parent=parinte
    return o
def cutie(nume,c,d,mat,bev=0.,par=None,rot=None):
    x,y,z=c; a,b,h=d[0]/2,d[1]/2,d[2]/2; V=[(sx*a,sy*b,sz*h) for sz in(-1,1) for sy in(-1,1) for sx in(-1,1)]; F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]; o=obiect(nume,V,F,mat,False,par); o.location=c
    if rot: o.rotation_euler=rot
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=3; b.harden_normals=False; [setattr(p,"use_smooth",True) for p in o.data.polygons]
    return o
def aur(r=.22,c=(.56,.36,.155,1)): return principled("aur",Base_Color=c,Metallic=1.,Roughness=r)
def otel(r=.16,c=(.62,.63,.65,1)): return principled("otel",Base_Color=c,Metallic=1.,Roughness=r)
def super_el(a,b,n,k=48):
    t=np.linspace(0,2*np.pi,k,endpoint=False); c,s=np.cos(t),np.sin(t); return np.c_[a*np.sign(c)*np.abs(c)**(2/n),b*np.sign(s)*np.abs(s)**(2/n)]
def lin(P): x=np.array([p[0] for p in P]); y=np.array([p[1] for p in P]); from scipy.interpolate import PchipInterpolator; return PchipInterpolator(x,y)
def text3d(txt,fontf,inalt,gros,mat,par=None,bev=.0):
    c=bpy.data.curves.new("t","FONT"); c.body=txt; c.font=bpy.data.fonts.load(fontf); c.size=inalt; c.extrude=gros; c.align_x="CENTER"; c.align_y="CENTER"; c.bevel_depth=bev; c.bevel_resolution=2; o=bpy.data.objects.new("t",c); bpy.context.scene.collection.objects.link(o); c.materials.append(mat)
    if par: o.parent=par
    return o
def masina(scara=1.):
    """lungimea pe Z (lama sus), fața cu plăcuța spre -Y; unități: metri, mărime adevărată ~0.17 m, apoi scara"""
    r=bpy.data.objects.new("masina",None); bpy.context.scene.collection.objects.link(r); A=aur(.20); O=otel(); N=principled("negru",Base_Color=(.008,.008,.009,1),Roughness=.32); I=principled("inchis",Base_Color=(.05,.05,.055,1),Metallic=1.,Roughness=.35)
    L=.150  # corpul
    la=lin([(0,.010),(.006,.0165),(.02,.0195),(.05,.0215),(.085,.0205),(.112,.0222),(.132,.0238),(.146,.0236),(.150,.0228)]); lb=lin([(0,.009),(.006,.0145),(.02,.0170),(.05,.0185),(.085,.0165),(.112,.0160),(.132,.0145),(.146,.0118),(.150,.0108)])
    Z=np.r_[np.linspace(0,.02,14),np.linspace(.022,L,60)]; V=[]; F=[]; k=64
    for z in Z: q=super_el(la(z),lb(z),2.7,k); V+=[(x,y,z) for x,y in q]
    for i in range(len(Z)-1):
        for j in range(k): J=(j+1)%k; F.append((i*k+j,i*k+J,(i+1)*k+J,(i+1)*k+j))
    F.append(tuple(range(k))[::-1]); F.append(tuple((len(Z)-1)*k+j for j in range(k))); o=obiect("corp",V,F,A,True,r); o.data.polygons[-1].use_smooth=False; o.data.polygons[-2].use_smooth=False
    # capacul negru de jos și o linie de îmbinare
    V=[];F=[]; Zc=np.linspace(-.0012,.0125,10)
    for z in Zc: q=super_el(la(max(z,0))+.0007,lb(max(z,0))+.0007,2.7,k); V+=[(x,y,z) for x,y in q]
    for i in range(len(Zc)-1):
        for j in range(k): J=(j+1)%k; F.append((i*k+j,i*k+J,(i+1)*k+J,(i+1)*k+j))
    F.append(tuple(range(k))[::-1]); obiect("capac",V,F,N,True,r)
    # blocul lamei: pană de oțel, înclinată spre față, cu dinți
    zb=.1495; w=.0465
    def pana(nume,y0,y1,z0,z1,yv0,yv1,mat,lat): V=[(-lat/2,y0,z0),(lat/2,y0,z0),(lat/2,y1,z0),(-lat/2,y1,z0),(-lat/2,yv0,z1),(lat/2,yv0,z1),(lat/2,yv1,z1),(-lat/2,yv1,z1)]; F=[(0,1,2,3)[::-1],(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; o=obiect(nume,V,F,mat,False,r); b=o.modifiers.new("b","BEVEL"); b.width=.0006; b.segments=2; return o
    pana("lama1",-.0105,-.0060,zb-.012,zb+.0165,-.0040,-.0022,otel(.27,(.50,.51,.53,1)),w); pana("suport",-.0062,.0085,zb-.004,zb+.010,-.0030,.0045,I,w*.92)
    def dinti(n,lat,z0,z1,y0,y1,gros,mat,nume,varf=.35):
        V=[];F=[]; p=lat/n
        for i in range(n):
            x=-lat/2+p*(i+.5); a=p*gros/2; b=a*varf; q=len(V); V+=[(x-a,y0,z0),(x+a,y0,z0),(x+a,y1,z0),(x-a,y1,z0),(x-b,(y0*.3+y1*.7),z1),(x+b,(y0*.3+y1*.7),z1),(x+b,y1,z1),(x-b,y1,z1)]; F+=[tuple(q+j for j in f) for f in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
        return obiect(nume,V,F,mat,False,r)
    dinti(27,w,zb+.0162,zb+.0225,-.0041,-.0021,.60,O,"dinti1"); mob=dinti(22,w*.86,zb+.0100,zb+.0202,-.0020,-.0008,.62,otel(.10,(.72,.73,.75,1)),"dinti2")
    # șuruburi pe lamă, maneta din stânga, comutatorul
    for x in(-.0125,.0125): bpy.ops.mesh.primitive_cylinder_add(radius=.0027,depth=.0016,vertices=28,location=(x,-.0098,zb-.0035),rotation=(math.radians(77),0,0)); s=bpy.context.object; s.data.materials.append(O); s.parent=r; [setattr(q,"use_smooth",len(q.vertices)==4) for q in s.data.polygons]; cutie("crest",(x,-.0107,zb-.0033),(.0038,.0006,.0007),N,0,r,(math.radians(-13),math.radians(30),0))
    cutie("maneta",(-.0262,-.002,.128),(.0032,.0065,.034),O,.0012,r,(0,math.radians(-9),0)); cutie("manetacap",(-.0300,-.002,.110),(.0042,.0080,.0085),A,.0018,r)
    cutie("comut",(.0212,-.003,.062),(.0030,.0062,.015),N,.0012,r); cutie("comutcap",(.0228,-.003,.066),(.0022,.0048,.0062),O,.0009,r)
    # plăcuța S&T: negru lucios, ramă aurie, litere aurii
    y=-float(lb(.092))-.0002
    P=super_el(.0142,.0098,5.,64); q=[(a,0,b) for a,b in P]; ra=[(a*1.09,0,b*1.12) for a,b in P]
    def placa(nume,pts,gr,mat,yy): n=len(pts); V=[(a,yy,b+.092) for a,_,b in pts]+[(a*.97,yy-gr,b*.96+.092) for a,_,b in pts]; F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))]; o=obiect(nume,V,F,mat,False,r); return o
    placa("rama",ra,.0011,A,y+.0007); placa("neg",q,.0016,principled("lac",Base_Color=(.004,.004,.005,1),Roughness=.08),y+.0007)
    t=text3d("S&T",SPT+"bodoni.ttf",.0135,.0004,aur(.16,(.80,.58,.28,1)),r,.00008); t.rotation_euler=(math.radians(90),0,0); t.location=(0,y-.0012,.0920)
    # canelura din mijloc și două nervuri pe laterale (prindere)
    for z in np.linspace(.030,.062,7): cutie("nerv",(0,-float(lb(z))-.0001,z),(.017,.0010,.0016),N,.0004,r)
    r.scale=(scara,)*3; r["mob"]=mob.name; return r,mob
def extrud(nume,cont,gros,mat,par,bev=.0006,y=0.):
    """contur 2D (x,z) -> placă groasă pe Y, cu muchii teșite"""
    c=bpy.data.curves.new(nume,"CURVE"); c.dimensions="2D"; c.fill_mode="BOTH"; c.extrude=gros/2; c.bevel_depth=bev; c.bevel_resolution=2
    for q in cont:
        s=c.splines.new("POLY"); s.points.add(len(q)-1); s.use_cyclic_u=True
        for p,(x,z) in zip(s.points,q): p.co=(x,z,0,1)
    c.materials.append(mat); o=bpy.data.objects.new(nume,c); bpy.context.scene.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,0)
    if par: o.parent=par
    return o
def foarfeca(scara=1.):
    """vârfurile spre +X, șurubul în origine; întoarce (rădăcina, brațul de sus, brațul de jos). deschiderea = rotația brațelor pe Y"""
    r=bpy.data.objects.new("foarfeca",None); bpy.context.scene.collection.objects.link(r); O=aur(.15,(.82,.58,.25,1)); A=otel(.12,(.75,.76,.78,1)); B=[]
    for s in (1,-1):
        b=bpy.data.objects.new("brat",None); bpy.context.scene.collection.objects.link(b); b.parent=r
        # lama: de la șurub la vârf, muchia dreaptă la interior; mânerul: de la șurub în spate, cu inel
        x=np.linspace(-.006,.092,26); sus=.0088*np.sqrt(np.clip(1-(np.maximum(x,0)/.0925)**2.4,0,1))+.0004; jos=np.full_like(x,-.0012); L=[(a,s*q) for a,q in zip(x,sus)]+[(a,s*q) for a,q in zip(x[::-1],jos)]
        extrud("lama",[L],.0016,O,b,.0005,s*-.0012)
        xm=np.linspace(.004,-.060,20); c=-.0010-.0135*((.004-xm)/.064)**1.5; g=.0046-.0014*np.clip((.004-xm)/.064,0,1); M=[(a,s*(q+w)) for a,q,w in zip(xm,c,g)]+[(a,s*(q-w)) for a,q,w in zip(xm[::-1],c[::-1],g[::-1])]
        extrud("maner",[M],.0030,O,b,.0010,s*-.0012)
        t=np.linspace(0,2*np.pi,44,endpoint=False); e=[(-.0745+.0168*math.cos(a),s*(-.0215+.0128*math.sin(a))) for a in t]; i=[(-.0745+.0128*math.cos(a),s*(-.0215+.0090*math.sin(a))) for a in t]
        extrud("inel",[e,i],.0040,O,b,.0014,s*-.0012); B.append(b)
    for d,ra,m in ((-.0040,.0046,A),(-.0052,.0030,A)):
        bpy.ops.mesh.primitive_cylinder_add(radius=ra,depth=.0022,vertices=32,location=(0,d,0),rotation=(math.pi/2,0,0)); q=bpy.context.object; q.data.materials.append(m); q.parent=r; [setattr(p,"use_smooth",len(p.vertices)==4) for p in q.data.polygons]
    cutie("crest",(0,-.0064,0),(.0042,.0004,.0008),principled("n",Base_Color=(.01,.01,.01,1)),0,r,(0,math.radians(35),0)); r.scale=(scara,)*3; return r,B[0],B[1]
def pieptene(scara=1.):
    """culcat pe X, dinții spre -Z"""
    r=bpy.data.objects.new("pieptene",None); bpy.context.scene.collection.objects.link(r); N=aur(.17,(.82,.58,.25,1)); L=.178; V=[];F=[]
    x=np.linspace(-L/2,L/2,60); sus=.0085+.0022*np.cos(x/L*np.pi); C=[(a,b) for a,b in zip(x,sus)]+[(L/2+.0022,.004),(L/2+.0018,-.0008)]+[(a,-.0008) for a in x[::-1]]+[(-L/2-.0018,-.0008),(-L/2-.0022,.004)]; extrud("spinare",[C],.0040,N,r,.0011)
    n1,n2=34,52
    def dinte(xc,l,w,z1): q=len(V); V.extend([(xc-w,-.0014,0),(xc+w,-.0014,0),(xc+w,.0014,0),(xc-w,.0014,0),(xc-w*.45,-.0005,z1),(xc+w*.45,-.0005,z1),(xc+w*.45,.0005,z1),(xc-w*.45,.0005,z1)]); F.extend([tuple(q+j for j in f) for f in((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))])
    for i in range(n1): dinte(-L/2+.004+(L/2-.004)*(i+.5)/n1,0,.00075,-.0215)
    for i in range(n2): dinte((L/2-.004)*(i+.5)/n2,0,.00046,-.0215)
    for x0 in(-L/2+.0006,L/2-.0006): cutie("capat",(x0,0,-.0100),(.0034,.0036,.0225),N,.0010,r)
    obiect("dinti",V,F,N,False,r); r.scale=(scara,)*3; return r
def oglinda(raza=.20):
    """oglinda de mână: ramă aurie, mâner spre -Z, fața spre -Y"""
    r=bpy.data.objects.new("oglinda",None); bpy.context.scene.collection.objects.link(r); A=aur(.16); 
    bpy.ops.mesh.primitive_torus_add(major_radius=raza,minor_radius=raza*.062,major_segments=96,minor_segments=20,rotation=(math.pi/2,0,0)); t=bpy.context.object; t.data.materials.append(A); t.parent=r; [setattr(p,"use_smooth",True) for p in t.data.polygons]
    bpy.ops.mesh.primitive_cylinder_add(radius=raza*1.0,depth=.012,vertices=96,rotation=(math.pi/2,0,0),location=(0,.007,0)); d=bpy.context.object; d.data.materials.append(principled("spateo",Base_Color=(.01,.01,.012,1),Roughness=.3)); d.parent=r
    bpy.ops.mesh.primitive_circle_add(radius=raza*.985,vertices=96,fill_type="NGON",rotation=(math.pi/2,0,0),location=(0,-.0005,0)); g=bpy.context.object; m=principled("oglinda",Base_Color=(.93,.93,.92,1),Metallic=1.,Roughness=.0); g.data.materials.append(m); g.parent=r
    z=np.linspace(-raza*1.0,-raza*2.35,40); w=raza*(.075+.05*np.sin(np.linspace(0,np.pi,40))**1.0+.03*np.exp(-((np.linspace(0,1,40)-1)/.08)**2)); V=[];F=[];k=28
    for a,b in zip(z,w):
        for j in range(k): q=2*np.pi*j/k; V.append((b*math.cos(q),b*.62*math.sin(q),a))
    for i in range(39):
        for j in range(k): J=(j+1)%k; F.append((i*k+j,(i+1)*k+j,(i+1)*k+J,i*k+J))
    F.append(tuple(39*k+j for j in range(k))); obiect("maner",V,F,A,True,r); return r,g
