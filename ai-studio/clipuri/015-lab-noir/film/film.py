"""film.py: scenele reclamei. film.py SCENĂ OUT q mostre [cadre,cu,virgulă]; cadrele sunt cele din montaj (30 pe secundă, 120 bpm = 15 cadre pe bătaie)"""
import sys,os,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from proba import *
SC=dict(h1=(0,90),h2=(90,180),h3=(180,225),d=(225,270),c=(270,315),e=(315,360),f=(360,450),b=(450,540),p=(540,630),z=(630,750))
TX=lambda n:A+f"et_{n}.png"
def S(x,a,b): x=min(max((x-a)/(b-a),0.),1.); return x*x*(3-2*x)
def iesire(x,a,b,p=4): x=min(max((x-a)/(b-a),0.),1.); return 1-(1-x)**p
def mix(a,b,t): return tuple(p+(q-p)*t for p,q in zip(a,b))
TASTE=["PREȚ:"[:k] for k in range(1,6)]; VAL=["59 lei"[:k] for k in range(1,7)]
def texturi(care):
    """etichetele: gol, cursor, apoi rândul scris literă cu literă"""
    P={"gol":(None,"100 ml"),"cur":(("","▮"),"100 ml"),"gol5":(None,"50 ml"),"cur5":(("","▮"),"50 ml")}
    for k in range(1,6): P[f"p{k}"]=((TASTE[k-1]+" "*(5-k),""),"50 ml")
    for k in range(1,7): P[f"v{k}"]=(("PREȚ:",VAL[k-1]+("▮" if k<6 else "")),"50 ml")
    P["v6c"]=(("PREȚ:","59 lei▮"),"50 ml"); P["p5c"]=(("PREȚ:","▮"),"50 ml")
    for n in care:
        if not os.path.exists(TX(n)): eticheta(TX(n),*P[n])
class Lichid:
    """lichidul din sticlă, cu suprafața care se clatină; reface doar pozițiile"""
    def __init__(o,ob,k):
        o.o=ob; bpy.data.meshes.remove(ob.data) if False else None; o.k=k; o.nb,o.nw,o.nt=26,44,14; V=(o.nb+o.nw+o.nt)*k; F=[]; n=o.nb+o.nw+o.nt
        for i in range(n-1):
            for j in range(k): J=(j+1)%k; F.append((i*k+j,i*k+J,(i+1)*k+J,(i+1)*k+j))
        m=bpy.data.meshes.new("lichidA"); m.from_pydata(np.zeros((V,3)).tolist(),[],F); mt=ob.data.materials[0]; ob.data=m; m.materials.append(mt); m.polygons.foreach_set("use_smooth",[True]*len(F)); o.a=np.linspace(0,2*np.pi,k,endpoint=False); zz=np.linspace(0,3.03,1200); o.zz=zz; o.ri=np.array([min(interior(z),1-WALL) for z in zz]); fb=np.linspace(1e-4,1-WALL,o.nb); o.fr=fb; o.fz=np.array([fund(a) for a in fb])
    def pune(o,nivel,inc=0.,faza=0.,val=0.,tv=0.):
        a=o.a; e=.0015; c,s=np.cos(a),np.sin(a); h=lambda r:nivel+r*np.cos(a-faza)*inc+val*np.sin(2*(a-faza)+tv)*r*r
        P=[]; 
        for r,z in zip(o.fr,o.fz): P.append((np.full(o.k,r),np.full(o.k,z-e)))
        z0=o.fz[-1]; top=h(.9); top=h(np.interp(top,o.zz,o.ri))
        for u in np.linspace(0,1,o.nw+1)[1:]: z=z0+(top-z0)*u; P.append((np.interp(z,o.zz,o.ri)+e,z))
        rt=P[-1][0]
        for u,dz in zip(np.r_[.985,.96,.92,np.linspace(.85,1e-4,o.nt-3)],np.r_[-.010,-.015,-.018,np.full(o.nt-3,-.018)]): r=rt*u; P.append((r,h(r)+dz))
        X=np.concatenate([np.stack([r*c,r*s,z],1) for r,z in P]); o.o.data.vertices.foreach_set("co",X.astype(np.float32).ravel()); o.o.data.update()
def spate(k=2.,col=(1,.72,.34),loc=(0,6.5,2.6),sx=7.5,sy=8.5): return panou("spate",loc,(0,0,2.2),sx,sy,k,col,True)
def emisie(o,k):
    for n in o.data.materials[0].node_tree.nodes:
        if n.type=="MATH": n.inputs[1].default_value=k
def cam_pune(c,loc,t,rul=0.,foc=None,lens=None):
    c.location=loc; q=(Vector(t)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); q.rotate_axis("Z",math.radians(rul)); c.rotation_euler=q
    if foc: c.data.dof.focus_distance=foc
    if lens: c.data.lens=lens
def clat(t,A0=.11,w=11.5,d=2.3): return A0*math.exp(-d*t)*math.cos(w*t) if t>=0 else 0.
def text3(t,ft,marime,loc,k,col=(1,.93,.82),sp=1.):
    c=bpy.data.curves.new("t","FONT"); c.body=t; c.font=bpy.data.fonts.load(A+ft); c.size=marime; c.align_x="CENTER"; c.space_character=sp; o=bpy.data.objects.new("t",c); bpy.context.scene.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,0); o.location=loc; m=bpy.data.materials.new("e"); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.remove(N["Principled BSDF"]); e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=k; L.new(e.outputs[0],N["Material Output"].inputs[0]); c.materials.append(m); o["em"]=1; return o,e
def lumina_principala(k=1.):
    lumina("cheie",(-3.4,-7.5,4.8),(0,0,1.7),620*k,2.0,3.2,(1,.96,.90)); panou("stg",(-4.0,-.4,2.6),(0,0,2.2),1.0,5.8,6*k,(1,.97,.92)); panou("dr",(3.9,.9,2.6),(0,0,2.2),.6,5.8,8*k,(1,.97,.92))
def sc_a(s):
    texturi(["gol"]); O=sticla(tex=TX("gol")); L=Lichid(O["lichid"],200); masa(.13); lumina_principala(); sp=spate(1.6,loc=(0,6.5,1.5),sx=7.5,sy=7.); c=camera((0,-17,2.9),(0,0,2.9),92)
    def f(n):
        t=n/30; z=.0 if n>=0 else -n*.55; z+=.10*abs(math.sin(min(t*9,math.pi)))*(t<.35)*.6 if n>0 else 0; O["R"].location=(0,0,z); O["R"].rotation_euler=(0,math.radians(1.6*math.exp(-t*5)*math.sin(t*26)),math.radians(-14+iesire(n,0,60,2)*13)); L.pune(2.80,clat(t),.4,.03*math.exp(-3*t),t*14); d=17.6-1.5*iesire(n,0,60,3); sh=.05*math.exp(-t*7)*math.sin(t*70); cam_pune(c,(0,-d,2.95+sh),(0,0,2.95+sh*.4)); emisie(sp,(1.6+2.6*math.exp(-t*4))*2.2)
    return f
def sc_b(s):
    texturi(["gol","cur"]); O=sticla(tex=TX("gol")); masa(.13); lumina_principala(); spate(1.6,loc=(0,6.5,1.5),sx=7.5,sy=7.); lumina("raza",(-6,-3.5,1.3),(0,-1,1.2),120,.3,2.2,(1,.9,.75)); c=camera((0,-16,2.95),(0,0,2.95),92,1.8); im={k:bpy.data.images.load(TX(k)) for k in("gol","cur")}
    def f(n):
        k=S(n,494,514); v=(S(n,508,560)+.0); P0,T0=(.5-(n-450)/60,-17.4+(n-450)/50,3.0),(0,0,3.3); P1,T1=(.72-.32*v,-5.5+.35*v,1.12),(-.10+.03*v,-.98,1.13); p,t=mix(P0,P1,k),mix(T0,T1,k); O["R"].rotation_euler=(0,0,math.radians(-1+7*k)); cam_pune(c,p,t,rul=-3.5*k,foc=(Vector(t)-Vector(p)).length*(1-.0) if k<.5 else (Vector((0,-1.0,1.0))-Vector(p)).length,lens=92-22*k); O["tex"].image=im["gol"]
    return f
def sc_c(s):
    """picătura: suprafață aurie, crater, jet, unde"""
    s.world.node_tree.nodes["Background"].inputs[1].default_value=.1
    nr,nt=260,192; r=(np.linspace(0,1,nr)**1.35)*9; a=np.linspace(0,2*np.pi,nt,endpoint=False); F=[(i*nt+j,i*nt+(j+1)%nt,(i+1)*nt+(j+1)%nt,(i+1)*nt+j) for i in range(nr-1) for j in range(nt)]; m=bpy.data.meshes.new("balta"); X=np.stack([(r[:,None]*np.cos(a)).ravel(),(r[:,None]*np.sin(a)).ravel(),np.zeros(nr*nt)],1); m.from_pydata(X.tolist(),[],F); o=bpy.data.objects.new("balta",m); s.collection.objects.link(o); m.polygons.foreach_set("use_smooth",[True]*len(F))
    g=principled("aur",Base_Color=(.60,.27,.005,1),Roughness=.045,IOR=1.45,Specular_IOR_Level=.75,Coat_Weight=1.,Coat_Roughness=.0); I=g.node_tree.nodes["Principled BSDF"].inputs; I["Emission Color"].default_value=(1.,.42,.01,1); I["Emission Strength"].default_value=.10; m.materials.append(g)
    lq=principled("pic",Base_Color=(1.,.62,.05,1),Roughness=0.,IOR=1.4,Transmission_Weight=1.); D=[]
    for k in range(2):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,radius=1); q=bpy.context.object; q.data.polygons.foreach_set("use_smooth",[True]*len(q.data.polygons)); q.data.materials.append(lq); D.append(q)
    panou("sus",(0,7,4.6),(0,0,0),11,3.4,6,(1,.86,.62),False); panou("lat",(-6,-1,3),(0,0,0),1.2,6,8); panou("lat2",(6,1.5,3),(0,0,0),.8,6,9,(1,.9,.7)); spate(1.15,(1,.55,.10),(0,9,1.2),13,8); c=camera((0,-6.2,1.75),(0,0,.42),62,2.6)
    CAD=(262,285)
    def eta(t):
        """înălțimea suprafeței la t secunde după contact (încetinit)"""
        if t<0: return np.zeros(nr)
        cr=-.46*math.sin(min(t/.30,1)*math.pi)*np.exp(-(r/.40)**2)+.13*math.sin(min(t/.30,1)*math.pi)*np.exp(-((r-.62)/.17)**2); jt=max(t-.24,0); j=.95*math.sin(min(jt/.52,1)*math.pi)*(.74*np.exp(-(r/.085)**3)+.26*np.exp(-(r/.24)**2)); w=np.zeros(nr)
        for l,am in ((.62,.040),(.36,.022)): k=2*np.pi/l; cp=1.55*math.sqrt(l/.5); fr=cp*t; w+=am*np.cos(k*(r-fr))*np.exp(-((r-fr*.72)/(.35+.55*t))**2)*np.exp(-t*.9)/np.sqrt(1+r*1.4)
        return cr+j+w
    def f(n):
        z=sum(eta((n-q)/30) for q in CAD); Z=np.repeat(z,nt); X[:,2]=Z; m.vertices.foreach_set("co",X.astype(np.float32).ravel()); m.update()
        nx=[q for q in CAD if n<q+1]; d=D[0]; d.hide_render=not nx
        if nx: t=(nx[0]-n)/30; h=.18+t*4.6+1.6*t*t; d.location=(0,0,h); st=1+.10*math.sin(n*.9); d.scale=(.165/math.sqrt(st),.165/math.sqrt(st),.165*st)
        l=[q for q in CAD if n>=q]; d=D[1]; t=(n-l[-1])/30 if l else 9; d.hide_render=not(.40<t<.95)
        if not d.hide_render: u=t-.40; d.location=(0,0,.78+1.9*u-3.4*u*u); d.scale=(.075,)*3
        v=(n-270)/45; cam_pune(c,(-.9+1.8*v,-6.3+.7*v,1.85-.25*v),(0,0,.46),rul=2-4*v,foc=6.0)
    return f
def sc_d(s):
    O=sticla(tex=None,nivel=1.12,capac=False); L=Lichid(O["lichid"],200); masa(.09); tx,e=text3("20%","instrumentsans700.ttf",2.45,(0,3.2,1.30),0.,sp=.96); panou("stg",(-3.6,-.3,2.6),(0,0,2.2),.7,5.8,6); panou("dr",(3.6,.6,2.6),(0,0,2.2),.45,5.8,8,(1,.9,.7)); lumina("jos",(0,2.6,.5),(0,0,.8),45,2.2,.5,(1,.75,.35)); aur=spate(.55,(1,.50,.06),(0,8.5,.4),8,3.2); c=camera((0,-17,2.6),(0,0,2.3),88)
    def f(n):
        t=(n-237)/30; v=(n-225)/45; k=iesire(n,223,238,2); L.pune(.665+k*(1.09-.665),clat(t,.085,10,1.7) if t>=0 else .02*math.sin(n*.8),.3,.018*math.exp(-1.5*max(t,0)),max(t,0)*12)
        fl=0 if n<225 else (1. if n>=230 else [1.5,.3,1.3,.5,1.1][n-225]); e.inputs[1].default_value=2.0*fl; an=math.radians(-7+11*v); d=17.2-1.6*v; cam_pune(c,(math.sin(an)*d,-math.cos(an)*d,2.7),(0,0,2.25)); O["R"].rotation_euler=(0,0,an)
    return f
def sc_e(s):
    texturi(["gol"]); O=sticla(tex=TX("gol")); L=Lichid(O["lichid"],200); L.pune(2.80); w=s.world.node_tree.nodes["Background"]; w.inputs[0].default_value=(.10,.12,.15,1); w.inputs[1].default_value=.30
    bpy.ops.mesh.primitive_plane_add(size=600); p=bpy.context.object; p.data.materials.append(principled("gri",Base_Color=(.060,.068,.082,1),Roughness=.42)); d=bpy.data.lights.new("soare","SUN"); d.angle=math.radians(1.6); d.color=(1,.87,.66); so=bpy.data.objects.new("soare",d); s.collection.objects.link(so); panou("stg",(-5,0,3.6),(0,0,2.2),1.,6,3); panou("dr",(5,1,3.6),(0,0,2.2),.7,6,3); c=camera((0,-13,8.6),(0,0,1.7),70); tx=None; 0 and text3("1","sourcecodepro800.ttf",5.6,(0,5.3,.004),0.,sp=1.15); 0
    def f(n):
        u=max(0,(n-315)/45); ph=.12+3.3*u**1.3; 0
        z=ph%1; az=math.radians(-105+210*z+90); el=math.radians(9+44*math.sin(z*math.pi)); so.rotation_euler=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el)*.75+.12,math.sin(el))).to_track_quat("Z","Y").to_euler(); d.energy=11.*min(1,math.sin(z*math.pi)*2.6+.05); d.color=mix((1,.55,.25),(1,.93,.80),min(1,math.sin(z*math.pi)*1.4)); q=math.radians(-10+18*u); cam_pune(c,(math.sin(q)*14.2,-math.cos(q)*14.2,8.6-1.2*u),(0,.0,2.75),rul=0); O["R"].rotation_euler=(0,0,q*.8)
    return f
def sc_f(s):
    texturi(["gol"]); B=[]; lumina_principala(1.1); lumina("sus",(0,1.5,8),(0,0,2),220,6,1.2,(1,.95,.88)); spate(1.3,loc=(.3,9.5,1.6),sx=15,sy=6.8); masa(.13)
    for k in range(5): O=sticla(tex=TX("gol"),nivel=2.80,culoare=[(1,.87,.06),(1,.94,.45),(1,.72,.08),(1,.90,.20),(1,.80,.04)][k],rez=.8); O["R"].location=(-2.75+k*2.75-1.6,(k-1)*1.05,0); O["R"].rotation_euler=(0,0,math.radians(-4+k*3)); B.append(O)
    c=camera((0,-15,3.4),(0,0,2.4),72,2.8); BT=(360,375,390,405)
    def f(n):
        for k,O in enumerate(B[:4]): t=BT[k]-n; z=0 if t<=0 else (t/9)**1.7*2.6; b=.05*math.exp(-(n-BT[k])/3)*abs(math.sin((n-BT[k])*.9)) if t<0 else 0; O["capac"].location=(0,0,z+b); O["capac"].hide_render=t>16
        B[4]["capac"].location=(0,0,9); B[4]["capac"].hide_render=True; B[4]["R"].hide_render=True
        v=sum(iesire(n,q-11,q+2,3) for q in BT[1:]); x=-4.35+v*2.75; y=(v-1)*1.05; w=S(n,405,450); W=iesire(n,404,450,2.6); cam_pune(c,mix((x+.9,-13.0+y,4.3),(1.6,-27.5,5.6),W),mix((x+.05,y,3.1),(-.25,.5,2.75),W),rul=-3*(1-W),foc=13.1+15*W)
    return f
def sc_g(s):
    O=sticla(tex=None,capac=False); L=Lichid(O["lichid"],200); panou("stg",(-3.2,-.8,3.6),(0,0,3.3),.9,6,11,(1,.95,.88)); panou("dr",(3.0,-.4,3.6),(0,0,3.3),.5,6,13); lumina("fata",(-2.5,-6,6),(0,0,3.4),160,1.2,1.2,(1,.96,.9)); spate(1.0,(1,.66,.25),(-.2,7.5,2.6),8.5,7.); masa(.1); O["R"].rotation_euler=(0,0,math.radians(74)); c=camera((0,-9.5,3.6),(0,0,3.4),68,3.5)
    def f(n):
        t=(n-480)/30; ap=.17*(S(n,474,479.5)-S(n,492,504)) ; O["pompa"].location=(0,0,-ap); v=(n-480)/90; L.pune(2.74,clat(t,.05,11,2.) if t>=0 else 0,1.2); cam_pune(c,(-.35+.4*v,-9.4+.9*v,3.55+.1*v),(.72-.18*v,0,3.52),rul=2.5-3*v,foc=9.3)
    return f
SCRIS=[(585,"p1"),(588,"p2"),(591,"p3"),(594,"p4"),(597,"p5"),(600,"p5c"),(607,"v1"),(611,"v2"),(615,"v3"),(618,"v4"),(621,"v5"),(624,"v6c"),(630,"v6")]
def eticheta_la(n):
    k="cur5" if ((n-570)//7)%2==0 else "gol5"
    for q,v in SCRIS:
        if n>=q: k=v
    if n>=632 and k=="v6": k="v6c" if ((n-632)//8)%2==1 else "v6"
    return k
def sc_h(s):
    N_=["gol5","cur5","p5c","v6c"]+[f"p{k}" for k in range(1,6)]+[f"v{k}" for k in range(1,7)]; texturi(N_); O=sticla(tex=TX("gol5"),nivel=2.80); masa(.13); lumina_principala(.9); spate(1.6); lumina("raza",(-6,-3.5,1.3),(0,-1,1.1),110,.3,2.2,(1,.9,.75)); c=camera((0,-6,1.2),(0,-1,1.1),70,1.8); im={k:bpy.data.images.load(TX(k)) for k in N_}
    def f(n):
        v=(n-570)/90; k=S(n,618,634); p=mix((-.85,-4.9,1.0),(.05,-7.3,1.40),k); p=(p[0]+.25*v,p[1],p[2]); t=mix((-.12,-.98,1.05),(-.02,-.95,1.46),k); O["R"].rotation_euler=(0,0,math.radians(-7+8*v)); cam_pune(c,p,t,rul=3.5*(1-k),foc=(Vector((0,-1.0,.98))-Vector(p)).length); O["tex"].image=im[eticheta_la(n)]
    return f
def sc_i(s):
    texturi(["gol"]); masa(.13); lumina_principala(); sp=spate(1.6,sx=11,sy=9); B=[]
    for k,(x,y,cu) in enumerate(((0,0,(1,.87,.06)),(-2.35,1.9,(1,.72,.08)),(2.35,1.9,(1,.94,.45)))): O=sticla(tex=TX("gol"),nivel=2.80,culoare=cu,rez=1. if k==0 else .8); O["R"].location=(x,y,0); O["R"].rotation_euler=(0,0,math.radians((-6,14,-16)[k])); B.append(O)
    c=camera((0,-17,2.95),(0,0,2.95),92,5.6)
    def f(n):
        t=(n-660)/90; k=iesire(n,660,676,4); B[1]["R"].location.x=-2.35-(1-k)*3; B[2]["R"].location.x=2.35+(1-k)*3; d=21.2-1.0*t; B[0]["R"].rotation_euler=(0,0,math.radians(-14+iesire(n,660,750,2)*10)); cam_pune(c,(0,-d,3.0),(0,0,3.15),foc=d-1)
    return f

def tarus(n,loc,t,sx,sy,k,col=(1,1,1)):
    o=panou(n,loc,t,sx,sy,k,col); return o
def sc_h1(s):
    """negru; o linie de lumină trece peste sticlă, pe două lovituri"""
    texturi(["gol"]); O=sticla(tex=TX("gol")); L=Lichid(O["lichid"],200); L.pune(2.80); masa(.10); s.world.node_tree.nodes["Background"].inputs[1].default_value=.02
    li=panou("linie",(0,-7,3.4),(0,0,2.6),.55,7,26,(1,.96,.90)); sp=panou("contur",(-3.4,2.6,3.),(0,0,2.6),.5,7,5,(1,.80,.50)); sd=panou("contur2",(3.4,2.6,3.),(0,0,2.6),.5,7,5,(1,.80,.50)); fu=spate(.0,(1,.62,.20),(0,6.5,1.9),6.5,6.5); l=lumina("raza",(0,-7,4.),(0,0,2.),1,.35,3.6,(1,.95,.88)); c=camera((0,-9,3.2),(0,0,3.),80,5.); T=[text3(w,'instrumentsans700.ttf',1.30,(x,.75,3.28),3.,sp=.95) for w,x in (('59',-1.10),('lei.',1.17))]
    def f(n):
        u=min(max((n+3)/50,0),1); a=math.radians(-118+176*S(u,0,1)) if n<47 else math.radians(120-150*iesire(n,45,90,2)); q=(math.sin(a)*6.5,-math.cos(a)*6.5,3.4); li.location=q; li.rotation_euler=(Vector((0,0,2.8))-Vector(q)).to_track_quat("Z","Y").to_euler(); l.location=(q[0],q[1],4.4); l.rotation_euler=(Vector((0,0,1.9))-l.location).to_track_quat("-Z","Y").to_euler(); l.data.energy=330 if abs(a)<1.75 else 0
        k=math.exp(-abs(n-2)/9) if n<45 else math.exp(-(n-45)/13); emisie(sp,(1.2+5*k)*2.2); emisie(sd,(1.2+5*k)*2.2); emisie(fu,(.05+.55*S(n,45,90))*2.2); v=n/90; [t[1].inputs.__getitem__(1).__setattr__('default_value',2.0+3.5*math.exp(-abs(n-1)/5)+1.6*math.exp(-max(n-45,0)/7)*(n>=45)) for t in T]; cam_pune(c,(-.75+1.0*v,-14.3-.9*v,3.35+.1*v),(-.03+.03*v,0,3.25),rul=1.6-1.8*v,foc=13.6+.9*v); O["R"].rotation_euler=(0,0,math.radians(-16+14*v))
    return f
def sc_h2(s):
    """iese din întuneric, camera îi dă ocol"""
    texturi(["gol"]); O=sticla(tex=TX("gol")); L=Lichid(O["lichid"],200); masa(.13); sp=spate(1.6,loc=(0,6.5,1.5),sx=7.5,sy=7.); k0=lumina("cheie",(-3.4,-7.5,4.8),(0,0,1.7),620,2.0,3.2,(1,.96,.90)); p1=panou("stg",(-4.0,-.4,2.6),(0,0,2.2),1.0,5.8,6,(1,.97,.92)); p2=panou("dr",(3.9,.9,2.6),(0,0,2.2),.6,5.8,8,(1,.97,.92)); c=camera((0,-17,2.9),(0,0,2.9),92,4.)
    def f(n):
        v=(n-90)/90; k=iesire(n,88,128,2); an=math.radians(-46+50*iesire(n,88,180,2.2)); d=17.6-1.6*v; emisie(sp,1.6*2.2*k); k0.data.energy=620*k; emisie(p1,6*2.2*(.25+.75*k)); emisie(p2,8*2.2*(.25+.75*k)); O["R"].rotation_euler=(0,0,-an*.85-math.radians(1)); L.pune(2.80,.035*math.exp(-v*2)*math.cos(v*9),.5); cam_pune(c,(math.sin(an*.15)*d,-math.cos(an*.15)*d,2.95),(0,0,2.75),foc=d-1)
    return f
def sc_h3(s):
    """macro pe lichid: fascicul de lumină și particule în suspensie"""
    O=sticla(tex=None,capac=False,nivel=2.80); L=Lichid(O["lichid"],240); masa(.1); r=np.random.default_rng(5); lu=principled("praf",Base_Color=(1,.9,.6,1),Roughness=.3); I=lu.node_tree.nodes["Principled BSDF"].inputs; I["Emission Color"].default_value=(1,.78,.35,1); I["Emission Strength"].default_value=5.
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); g=bpy.context.object; g.data.materials.append(lu); g.hide_render=True; P=[]
    for k in range(190):
        o=bpy.data.objects.new("praf",g.data); s.collection.objects.link(o); rr=.86*math.sqrt(r.random()); a=r.random()*6.283; P.append((o,rr,a,r.uniform(.85,2.72),r.uniform(.05,.16),r.uniform(.2,.7),r.random()*6.28)); q=.0035+.0075*r.random()**3; o.scale=(q,q,q)
    spate(1.5,(1,.68,.26),(.7,6.5,2.0),7.,6.); panou("stg",(-3.4,-.3,3.),(0,0,2.4),.6,6,9,(1,.95,.86)); panou("dr",(3.4,-.2,3.),(0,0,2.4),.4,6,9); fs=panou("fascicul",(2.6,3.8,5.2),(0,0,2.),.6,4,16,(1,.88,.62)); c=camera((0,-6,2.4),(0,0,2.3),82,1.4)
    def f(n):
        t=(n-180)/30; v=(n-180)/45; L.pune(2.70,.05*math.cos(t*6)*math.exp(-t*.6),.4,.012*math.cos(t*8))
        for o,rr,a,z,vz,w,ph in P: o.location=(rr*math.cos(a+w*t),rr*math.sin(a+w*t),min(2.66,z+vz*t+.02*math.sin(3*t+ph)))
        cam_pune(c,(-.9+1.0*v,-8.2+.6*v,2.75),(.05,0,3.22),rul=-3+4*v,foc=7.9); fs.location=(2.6-5.2*v,3.8,5.2)
    return f
def sc_p(s):
    """două sticle pe piedestale negre, lumină simetrică"""
    texturi(["gol","gol5"]); s.world.node_tree.nodes["Background"].inputs[1].default_value=.05; ma=masa(.12); ma.location.z=-1.6; B=[]; pi=principled("piedestal",Base_Color=(.006,.006,.007,1),Roughness=.22)
    for k,(x,e,tx,cu) in enumerate(((-1.42,.80,"gol5",(1,.87,.06)),(1.42,1.,"gol",(1,.87,.06)))):
        O=sticla(tex=TX(tx),nivel=2.80,culoare=cu); O["R"].location=(x,0,0); O["R"].scale=(e,)*3; O["R"].rotation_euler=(0,0,math.radians(5 if k==0 else -5)); B.append(O); ph=rot("pied",[(0,-1.6),(1.22,-1.6),(1.22,-.035),(1.185,0),(0,0)],pi,None,160); ph.location=(x,0,-.002)
    sp=[spate(1.5,loc=(x*1.7,6.5,1.7),sx=5.2,sy=6.6) for x in(-1.42,1.42)]; ch=[lumina("cheie",(sg*4.2,-7.5,4.8),(sg*1.42,0,1.6),420,1.6,3.,(1,.96,.90)) for sg in(-1,1)]; pn=[panou("lat",(sg*4.8,-.2,2.4),(0,0,1.8),.9,6,8,(1,.96,.90)) for sg in(-1,1)]; lumina("jos",(0,-6,.6),(0,0,-.8),90,5,.4,(1,.9,.75)); c=camera((0,-20,2.4),(0,0,1.9),88,5.6)
    def f(n):
        k=1. if n>=540 else 0.; b=math.exp(-max(n-540,0)/8); v=(n-540)/90
        for x in sp: emisie(x,(1.2+2.4*b)*2.2*k)
        for x in ch: x.data.energy=420*(1+.6*b)
        d=26.2-1.3*iesire(n,540,630,2); cam_pune(c,(0,-d,2.5),(0,0,2.75),foc=d-1)
        for i,O in enumerate(B): O["R"].rotation_euler=(0,0,math.radians((1,-1)[i]*(9-8*iesire(n,538,630,2.2))))
    return f
def sc_z(s):
    """o singură sticlă; camera se îndepărtează, lumina cade"""
    texturi(["gol"]); O=sticla(tex=TX("gol")); L=Lichid(O["lichid"],200); L.pune(2.80); masa(.13); sp=spate(1.6,loc=(0,6.5,1.5),sx=7.5,sy=7.); k0=lumina("cheie",(-3.4,-7.5,4.8),(0,0,1.7),620,2.0,3.2,(1,.96,.90)); p1=panou("stg",(-4.0,-.4,2.6),(0,0,2.2),1.0,5.8,6,(1,.97,.92)); p2=panou("dr",(3.9,.9,2.6),(0,0,2.2),.6,5.8,8,(1,.97,.92)); c=camera((0,-13,2.9),(0,0,2.9),92,4.)
    def f(n):
        v=(n-630)/120; k=1-.86*S(n,664,735); emisie(sp,1.6*2.2*k); k0.data.energy=620*(1-.45*S(n,664,740)); emisie(p1,6*2.2*(1-.3*S(n,664,740))); emisie(p2,8*2.2*(1-.3*S(n,664,740))); d=17.4+4.6*iesire(n,630,750,1.7); O["R"].rotation_euler=(0,0,math.radians(9-10*v)); cam_pune(c,(0,-d,2.95),(0,0,3.1+.3*iesire(n,630,750,1.7)),foc=d-1)
    return f
if __name__=="__main__":
    k,out,q,sp=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); L=[int(x) for x in (os.environ.get("LISTA") or sys.argv[5]).split(",")]; os.makedirs(out,exist_ok=True); s=baza(q,sp); s.render.image_settings.file_format="OPEN_EXR"; s.render.image_settings.color_depth="16"; s.render.image_settings.exr_codec="DWAA"; f=globals()["sc_"+k](s); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
    for n in L:
        t=time.time(); M=[o for o in bpy.data.objects if o.type in("EMPTY","CAMERA") or o.name.startswith(("capac","Sphere"))]
        for o in M: o.animation_data_clear()
        for m in (n-1,n+1,n):
            f(m)
            for o in M: o.keyframe_insert("location",frame=m); o.keyframe_insert("rotation_euler",frame=m)
        s.frame_set(n); f(n); s.render.filepath=f"{out}/{n:04d}.exr"; bpy.ops.render.render(write_still=True); print("cadru",k,n,round(time.time()-t,1),flush=True)
