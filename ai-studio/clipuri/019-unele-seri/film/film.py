"""film.py SCENĂ OUT q mostre cadre: „Unele seri rămân cu tine.” Lab Noir, Blend No. 191. 140 bpm, o bătaie = 12,857 cadre.
Seara, cutia, patru ingrediente care intră în sticlă, o picătură, drop-ul, apoi dimineața. UV=1 randează harta prin care se vede ingredientul în sticlă"""
import sys,os,time,importlib.util; AC=os.path.dirname(os.path.abspath(__file__))+"/"; V17=os.path.abspath(AC+"../../017-in-sticla/film")+"/"; sys.path.insert(0,V17)
from real import *
import sticla as ST_
sp_=importlib.util.spec_from_file_location("film17",V17+"film.py"); f17=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(f17); tex_pbr,spate_cald,soare,frunze=f17.tex_pbr,f17.spate_cald,f17.soare,f17.frunze
UV=bool(os.environ.get("UV")); GEN=os.environ.get("GEN",AC)
from PIL import Image,ImageDraw,ImageFont
from mathutils import Matrix
gol=lambda s,n="g":(lambda o:(s.collection.objects.link(o),o)[1])(bpy.data.objects.new(n,None))
# ---- desenele: eticheta de 50 ml și tipăriturile cutiilor
def desene():
    e=GEN+"et50.png"
    if not os.path.exists(e):
        ST_.RAND[-1]=("ÎMBUTELIERE:","Manuală, Loturi mici"); ST_.eticheta(e,None,"50 ml"); im=Image.open(e).convert("RGB"); d=ImageDraw.Draw(im); P=lambda x,z:((x-X0)*PPU,(Z1-z)*PPU); ink=(26,24,22)
        d.text(P(1.165,2.013),"℮",font=ImageFont.truetype(AC+"e.ttf",int(.0757/.6*PPU)),fill=ink,anchor="ls"); d.text(P(1.045,1.104),"(RO)",font=ImageFont.truetype(V17+"sourcecodepro400.ttf",int(.040/.6*PPU)),fill=ink,anchor="ls")
        x,y=P(1.10,.905); u=PPU*.105; d.rounded_rectangle([x,y+u*.36,x+u,y+u*1.05],int(u*.12),outline=ink,width=9); d.rounded_rectangle([x-u*.05,y+u*.02,x+u*1.0,y+u*.27],int(u*.08),outline=ink,width=9); d.text((x+u*.5,y+u*.88),"24M",font=ImageFont.truetype(V17+"sourcecodepro400.ttf",int(u*.40)),fill=ink,anchor="ms"); im.save(e)
    L=Image.open(V17+"logo.png").getchannel("A"); mono=lambda k:ImageFont.truetype(V17+"sourcecodepro400.ttf",k); sigla=lambda w:L.resize((w,int(L.height*w/L.width)),Image.LANCZOS)
    def scr(d,x,y,t,k,anc="ls"): d.text((x,y),t,font=mono(k),fill=215,anchor=anc)
    f=GEN+"tip_inalta.png"
    if not os.path.exists(f):
        w,h=1500,3170; K=Image.new("L",(w,h),0); d=ImageDraw.Draw(K); a=sigla(int(w*.65)); K.paste(a.point(lambda v:v*225//255),(int(w*.18),int(h*.415))); scr(d,w*.18,h*.125,"Eau de parfum",92)
        for i,t in enumerate(("Parfum artizanal,","creat în loturi mici,","din esențe de calitate","superioară.")): scr(d,w*.18,h*(.535+.030*i),t,74)
        scr(d,w*.18,h*.905,"50 ML",80); K.save(f)
    f=GEN+"tip_capac.png"
    if not os.path.exists(f):
        w,h=3000,2200; K=Image.new("L",(w,h),0); d=ImageDraw.Draw(K); a=sigla(int(w*.50)); K.paste(a.point(lambda v:v*225//255),(int(w*.25),int(h*.36)))
        for i,t in enumerate(("Parfum artizanal. Formulat cu","esențe de parfum provenite din Franța.")): scr(d,w*.5,h*(.70+.048*i),t,66,"ms")
        K.save(f)
# ---- sticla de 50 ml: aceeași formă, eticheta și pompa mai mari față de ea (măsurat după pozele oficiale)
LICH=(.93,.90,.62)
def sticla50(capac=False,dens=.30,nivel=2.75):
    desene(); O=sticla(tex=GEN+"et50.png",culoare=LICH,dens=dens,capac=capac,nivel=nivel); e=O["eticheta"]; X=coord(e); a=np.arctan2(X[:,1],X[:,0])+math.pi/2; a=a*1.25+.09-math.pi/2; X=np.stack([1.004*np.cos(a),1.004*np.sin(a),.54+(X[:,2]-Z0)*1.235],1); pune_coord(e,X)
    for k in("guler","pompa","cot","capac"):
        if k in O: O[k].scale=(1.24,)*3; O[k].location=(0,0,3.05*(1-1.24))
    if UV: O["mlichid"].inputs["Density"].default_value=0
    return O
FANTA=math.radians(-194.5)   # rotația care aduce spre cameră golul din spatele etichetei
# ---- carton
def carton(nume,tip=None,ax=None,neg=False):
    """carton maro (textură fotografiată), cu tipăritura pusă prin coordonatele obiectului: ax=(axa x, axa y, x0, x1, y0, y1)"""
    if neg: m=principled(nume,Base_Color=(.011,.011,.012,1),Roughness=.55)
    else: m=tex_pbr(nume,"carton",.11,1.1,.16,(.84,.80,1.36))
    N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]
    if neg:
        t=N.new("ShaderNodeTexCoord"); no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=60; no.inputs["Detail"].default_value=6; L.new(t.outputs["Object"],no.inputs["Vector"]); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.10; bu.inputs["Distance"].default_value=.02; L.new(no.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"])
    if tip:
        i,j,x0,x1,y0,y1=ax; t=N.new("ShaderNodeTexCoord"); s=N.new("ShaderNodeSeparateXYZ"); L.new(t.outputs["Object"],s.inputs[0]); c=N.new("ShaderNodeCombineXYZ")
        for k,(q,p0,p1) in enumerate(((i,x0,x1),(j,y0,y1))): r=N.new("ShaderNodeMapRange"); r.clamp=False; r.inputs["From Min"].default_value=p0; r.inputs["From Max"].default_value=p1; L.new(s.outputs[q],r.inputs["Value"]); L.new(r.outputs[0],c.inputs[k])
        im=N.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(tip,check_existing=True); im.image.colorspace_settings.name="Non-Color"; im.extension="CLIP"; im.interpolation="Cubic"; L.new(c.outputs[0],im.inputs[0]); no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=38; no.inputs["Detail"].default_value=5; L.new(t.outputs["Object"],no.inputs["Vector"]); uz=N.new("ShaderNodeMapRange"); uz.inputs["From Min"].default_value=.30; uz.inputs["From Max"].default_value=.62; uz.inputs["To Min"].default_value=.72; L.new(no.outputs[0],uz.inputs["Value"]); mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; L.new(im.outputs[0],mu.inputs[0]); L.new(uz.outputs[0],mu.inputs[1]); x=N.new("ShaderNodeMix"); x.data_type="RGBA"; sr=b.inputs["Base Color"].links[0].from_socket; L.new(mu.outputs[0],x.inputs[0]); L.new(sr,x.inputs[6]); x.inputs[7].default_value=(.020,.013,.010,1); L.new(x.outputs[2],b.inputs["Base Color"])
    return m
def placa(nume,dim,loc,mat,par=None,tes=.035):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=nume; o.data.transform(Matrix.Diagonal((*dim,1))); o.location=loc; o.data.materials.append(mat); o.parent=par; bv=o.modifiers.new("b","BEVEL"); bv.width=min(tes,min(dim)*.45); bv.segments=4; o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); o.modifiers.new("n","WEIGHTED_NORMAL"); return o
def cutie_inalta(s,w=2.25,h=4.75):
    """cutia înaltă din poza oficială a parfumului (fața spre -y)"""
    desene(); G=gol(s,"cutie_inalta"); m=carton("carton_fata",GEN+"tip_inalta.png",(0,2,-w/2,w/2,-h/2,h/2)); k=carton("carton_simplu"); neg=principled("fanta",Base_Color=(.012,.007,.004,1),Roughness=.9)
    placa("corp",(w,w,h),(0,0,h/2),m,G,.045); placa("fantasus",(w*.93,w*.93,.02),(0,0,h+.004),neg,G,.002); c=placa("clapa",(w*.97,w*.985,.035),(0,-.012,h+.026),k,G,.012); c.rotation_euler=(math.radians(.7),0,0); return G
L_,W_,D_=6.1,4.4,2.35
def cutie_postala(s):
    """cutia care se deschide: maro afară, neagră înăuntru, capac prins pe latura lungă din spate. Întoarce (rădăcina, balamaua)"""
    desene(); G=gol(s,"cutie"); k=carton("carton_c"); neg=carton("negru_c",neg=True); g=.085; placa("fundC",(L_,W_,g),(0,0,g/2),k,G); placa("fundN",(L_-2*g,W_-2*g,.02),(0,0,g+.012),neg,G,.004)
    for x in(-1,1): placa("cap",(g*2,W_,D_),(x*(L_/2-g),0,D_/2),k,G,.06)
    placa("fata",(L_,g*1.8,D_),(0,-(W_/2-g*.9),D_/2),k,G,.06); placa("spateC",(L_,g,D_),(0,W_/2-g/2,D_/2),k,G); placa("spateN",(L_-.36,.02,D_-.1),(0,W_/2-g-.012,D_/2),neg,G,.004)
    H=gol(s,"balama"); H.parent=G; H.location=(0,W_/2,D_+.03); m=carton("carton_capac",GEN+"tip_capac.png",(0,1,-L_/2,L_/2,-W_/2,W_/2)); placa("capacC",(L_+.04,W_+.04,g),(0,-W_/2,g/2),m,H,.03); placa("capacN",(L_-.05,W_-.05,.02),(0,-W_/2,-.012),neg,H,.004); F=gol(s,"clapeta"); F.parent=H; F.location=(0,-W_,0); placa("clC",(L_-.45,g*.8,1.5),(0,.05,-.75),k,F,.03); placa("clN",(L_-.5,.02,1.45),(0,.10,-.74),neg,F,.004)
    for x in(-1,1): u=gol(s,"ureche"); u.parent=H; u.location=(x*(L_/2-.2),-W_/2,0); u.rotation_euler=(0,x*math.radians(8),0); placa("ur",(g*.8,W_*.86,1.25),(0,0,-.62),k,u,.03); placa("urN",(.02,W_*.84,1.2),(-x*.05,0,-.61),neg,u,.004)
    return G,H
# ---- hârtia neagră mototolită: creste drepte pe trei mărimi, ca la hârtia adevărată
def mat_hartie():
    m=principled("hartie_neagra",Base_Color=(.0165,.0165,.0175,1),Roughness=.58,Sheen_Weight=.10,Sheen_Roughness=.5); N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; t=N.new("ShaderNodeTexCoord"); no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=26; no.inputs["Detail"].default_value=8; L.new(t.outputs["Object"],no.inputs["Vector"]); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.10; bu.inputs["Distance"].default_value=.02; L.new(no.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"]); return m
def mototol(nume,w,h,n,sem,mat,baza_=None,k=1.,pas=None):
    from scipy.interpolate import LinearNDInterpolator as LI
    r=np.random.default_rng(sem); nx=int(n*w/max(w,h)); ny=int(n*h/max(w,h)); x,y=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(-h/2,h/2,ny),indexing="ij"); Q=np.stack([x.ravel(),y.ravel()],1); D=np.zeros((len(Q),3)); ar=w*h
    for dens,am in((1.1,.42),(5.5,.20),(30,.062),(150,.018)):
        c=int(ar*dens)+8; p=np.concatenate([r.uniform(-.56,.56,(c,2))*[w,h],np.array([[a,b] for a in(-.6,-.2,.2,.6) for b in(-.6,-.2,.2,.6)])*[w,h]]); v=r.normal(0,1,(len(p),3))*am*k*[.62,.62,1.]; D+=LI(p,v)(Q+D[:,:2]*.0)
    if pas is not None: D[:,2]*=pas(Q[:,0]+D[:,0],Q[:,1]+D[:,1])
    P=np.concatenate([Q,np.zeros((len(Q),1))],1)+D
    if baza_ is not None: P[:,2]+=baza_(P[:,0],P[:,1])
    o=plasa(nume,P,grila(nx,ny),mat); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); s=o.modifiers.new("g","SOLIDIFY"); s.thickness=.012; return o
def hartie_in_cutie(G,ung=36.,rez=1.):
    """o foaie pe toată cutia, cu un culcuș pe diagonală, și patru foi scurte la margini"""
    m=mat_hartie(); a=math.radians(ung); u=lambda x,y:((x)*math.cos(a)+(y)*math.sin(a),-(x)*math.sin(a)+(y)*math.cos(a))
    def culcus(x,y): p,q=u(x,y); d=np.hypot(np.maximum(np.abs(p)-1.35,0),q); return .22+1.70*np.clip((d-.98)/.85,0,1)**1.2
    L=[mototol("hartie0",L_-.36,W_-.32,int(420*rez),4,m,culcus,1.,lambda x,y:(lambda p,q:.30+.70*np.clip((np.hypot(np.maximum(np.abs(p)-1.35,0),q)-1.)/.6,0,1))(*u(x,y)))]
    for i,(x,y,w,h,g,z) in enumerate(((-1.95,-1.30,2.2,1.5,15,1.95),(1.85,1.25,2.2,1.5,-20,2.02),(-1.6,1.55,2.4,1.1,8,1.98),(1.75,-1.40,2.3,1.35,-8,1.98))): o=mototol(f"hartie{i+1}",w,h,int(230*rez),20+i,m,None,.92); o.location=(x,y,z); o.rotation_euler=(.18*(1 if y<0 else -1),.15*(-1 if x<0 else 1),math.radians(g)); L.append(o)
    for o in L:   # nimic nu trece prin pereții cutiei
        o.parent=G; o.rotation_mode='XYZ'; T=Matrix.LocRotScale(o.location,o.rotation_euler,None); X=np.array([T@Vector(v) for v in coord(o)]); X[:,0]=np.clip(X[:,0],-(L_/2-.21),L_/2-.21)+0; X[:,1]=np.clip(X[:,1],-(W_/2-.19),W_/2-.14); X[:,2]=np.maximum(X[:,2],.12)
        # culcușul: hârtia stă sub sticlă și pe lângă ea, niciodată peste etichetă
        p=X[:,0]*math.cos(a)+X[:,1]*math.sin(a)+2.05; q=-X[:,0]*math.sin(a)+X[:,1]*math.cos(a); d=np.hypot(np.maximum(np.maximum(.9-p,p-2.6),0),q)-1.44; X[:,2]=np.minimum(X[:,2],np.where(d<0,np.maximum(1.55-np.sqrt(np.maximum(1.44**2-(d+1.44)**2,0)),.12),1.55+1.9*d)); pune_coord(o,X); o.location=(0,0,0); o.rotation_euler=(0,0,0)
    return a
# ---- lumini și locuri
def calea(a,b,u): return tuple(p+(q-p)*u for p,q in zip(a,b))
def seara(s,k=1.,masa_z=0.,perete=6.5,hd=.10,luciu=True):
    """noapte caldă: masă închisă, perete stins cu o pată de lampă"""
    hdri(s,"studio.hdr",hd,40); m=principled("masa",Base_Color=(.020,.012,.008,1),Roughness=.30,Coat_Weight=.25,Coat_Roughness=.12); N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; t=N.new("ShaderNodeTexCoord"); no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=.9; no.inputs["Detail"].default_value=10; no.inputs["Roughness"].default_value=.7; L.new(t.outputs["Object"],no.inputs["Vector"]); r=N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value=.3; r.inputs["From Max"].default_value=.7; r.inputs["To Min"].default_value=.20; r.inputs["To Max"].default_value=.42; L.new(no.outputs[0],r.inputs["Value"]); L.new(r.outputs[0],b.inputs["Roughness"])
    bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,masa_z)); bpy.context.object.data.materials.append(m)
    if perete: p=tex_pbr("perete","tencuiala",.09,1.,.7,(.17,.118,.085)); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,perete,0),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(p); return lumina("lampa",(1.2,perete-1.7,6.4),(0,perete,3.2),420*k,1.2,1.2,(1,.66,.38))
def laterale(k=1.,x=4.2,col=(1,.84,.66)): return panou("stg",(-x,-.2,2.6),(0,0,2.2),.8,5.8,5*k,col),panou("dr",(x-.2,1.0,2.6),(0,0,2.2),.5,5.8,7*k,col)
# ---- scenele
def sc_de(s):
    """b0–b4: seara. O dungă de lumină trece peste umărul sticlei și arată doar o parte din ea"""
    O=sticla50(); seara(s,.16,hd=.02); O["R"].rotation_euler=(0,0,math.radians(-16)); a=panou("stg",(-3.8,1.2,2.4),(0,0,2.),.55,6.,9,(1,.72,.44)); b=panou("dr",(3.6,2.4,2.6),(0,0,2.),.35,6.,9,(1,.62,.34)); w=spate_cald((0,5.2,1.7),(0,0,1.7),4.6,3.4,.30,(1,.52,.20)); d_=bpy.data.lights.new("fasie","SPOT"); d_.energy=2600; d_.spot_size=math.radians(15); d_.spot_blend=.75; d_.shadow_soft_size=.12; d_.color=(1,.78,.54); k=bpy.data.objects.new("fasie",d_); s.collection.objects.link(k); c=camera((0,-14,3),(0,0,3),78,2.8); E=[[q for q in o.data.materials[0].node_tree.nodes if q.type=="MATH"][0].inputs[1] for o in(a,b)]; e0=[x.default_value for x in E]
    def f(n):
        t=n/30; u=S(n,-6,48); d=13.6-1.7*u; O["R"].rotation_euler=(0,0,math.radians(-20+9*u)); k.location=(-6.5,-7.5,5.2); k.rotation_euler=(Vector((-1.75+1.9*u,0,2.75-.35*u))-Vector(k.location)).to_track_quat("-Z","Y").to_euler(); tinta(c,(-.5+.5*u,-d,4.35),(0,0,4.35),rul=-1.2*(1-u),foc=d-.95)
    return f
def sc_cu(s):
    """b4–b8: cutia se deschide, lumina intră, sticla se ridică din hârtie spre noi și se întoarce"""
    G,H=cutie_postala(s); a=hartie_in_cutie(G); seara(s,.0,hd=.10,perete=0); O=sticla50(); R=O["R"]; R.rotation_mode="QUATERNION"; k=lumina("cheie",(-6.5,3.5,9.5),(0,0,1.5),1500,1.3,1.3,(1,.80,.58)); lumina("contra",(7,5.5,6),(0,0,1.5),900,.8,5,(1,.58,.32)); lumina("sus",(0,1,13),(0,0,1),240,3,3,(1,.86,.72)); lumina("fata",(-5,-12,13),(0,-1,3),900,1.6,1.6,(1,.84,.68)); panou("stg",(-6,-7,8),(0,-6,7),.8,6,2.4,(1,.84,.66)); panou("dr",(6,-6,8),(0,-6,7),.6,6,3.2,(1,.84,.66)); c=camera((0,-14,17),(0,0,1.2),60,4.)
    q0=(Quaternion((0,0,1),a+math.pi/2*1)@Quaternion((1,0,0),math.radians(0)));
    # culcată: axa sticlei pe diagonală, eticheta în sus
    ax=Vector((math.cos(a),math.sin(a),0)); up=Vector((0,0,1)); lat=ax.cross(up)*-1; M=Matrix((up.cross(ax)*-1,-up,ax)).transposed(); q0=M.to_quaternion(); p0=Vector((0,0,1.55))-ax*2.05
    CP,CT=Vector((0,-13.2,17.2)),Vector((0,.75,1.3)); fw=(CT-CP).normalized(); qc=fw.to_track_quat("-Z","Y")   # camera la final
    def f(n):
        u=ies(n,B(4)-7,B(5.55),2.6); H.rotation_euler=(math.radians(-6-112*u),0,0); v=S(n,B(5.5),B(7.7)); t=(n-B(4))/30; e=S(n,B(4),B(8)); cp=CP+fw*(1.2*e+.6*S(n,B(4),B(5.2))); c.location=cp; q=qc.copy(); c.rotation_mode="QUATERNION"; c.rotation_quaternion=q
        # poza finală: în picioare față de cameră, la 7,4 distanță, eticheta spre noi și apoi se învârte
        zc=q@Vector((0,1,0)); yc=-(q@Vector((0,0,-1)))*-1; xc=zc.cross(yc)*-1; M=Matrix((yc.cross(zc),yc,zc)).transposed(); q1=M.to_quaternion(); p1=cp+(q@Vector((0,0,-1)))*8.4-zc*2.0; sp=Quaternion((0,0,1),math.radians(-14+20*v)+FANTA*S(n,B(7.05),B(8.3))); bob=Vector((0,0,.9*math.sin(math.pi*v)))
        R.location=p0.lerp(p1,v)+bob; R.rotation_quaternion=q0.slerp(q1,S(n,B(5.6),B(7.3)))@sp; c.data.dof.focus_distance=(R.location+(R.rotation_quaternion@Vector((0,0,1.8)))-cp).length-.9
    return f
CULT=dict(t0=(1,.62,.30),t1=(1,.46,.30),t2=(1,.70,.36),t3=(1,.50,.20),t4=(1,.50,.22))
# trecerile: (bătaia lovită, de unde pornește, unde ajunge)
TR=dict(t0=(8,6.95,8.),t1=(12,10.4,12.),t2=(16,14.4,16.),t3=(20,18.4,20.),t4=(24,22.4,24.1))
def sc_t(k):
    def g(s):
        """ingredientul rămâne în sticlă: ieșim din el, sticla se rotește, eticheta trece prin fața noastră, intrăm în următorul"""
        O=sticla50(); R=O["R"]; bt,b0,b1=TR[k]
        if UV: s.world.node_tree.nodes["Background"].inputs[1].default_value=0; s.cycles.diffuse_bounces=0
        else: hdri(s,"studio.hdr",.16,40); laterale(1.,4.0,calea((1,.84,.66),CULT[k],.35)); lumina("cheie",(-4,-7,5),(0,0,1.7),260,1.4,3,(1,.86,.70)); fundal(tuple(.16*x for x in CULT[k]),(.004,.002,.0015),1.,13,(.5,.52),.62); lumina("contra",(3,5,6),(0,0,2),380,2,2,CULT[k])
        # ecranul din mijlocul sticlei: în harta UV scrie poziția, în poza frumoasă e negru
        h=2.13; w=2*(1-WALL)*.985; z0=.60; Z=np.linspace(z0+.012,2.725,60); X=np.array([min(interior(z),1-WALL)*.985 for z in Z]); X[Z<.80]=np.minimum(X[Z<.80],[(1-WALL)*max((z-.60)/.13,0)**(1/2.6)*.98 for z in Z[Z<.80]]); P=[(k*x,0,z) for z,x in zip(Z,X) for k in(-1,1)]; me=bpy.data.meshes.new("ecran"); me.from_pydata(P,[],[(2*k,2*k+1,2*k+3,2*k+2) for k in range(59)]); uv=me.uv_layers.new(name="uv")
        for l in me.loops: q=P[l.vertex_index]; uv.data[l.index].uv=(.5+q[0]/w,(q[2]-z0)/h)
        e=bpy.data.objects.new("ecran",me); s.collection.objects.link(e); m=bpy.data.materials.new("ecran"); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); E=N.new("ShaderNodeEmission"); L.new(E.outputs[0],N.new("ShaderNodeOutputMaterial").inputs[0]); me.materials.append(m)
        if UV: t=N.new("ShaderNodeTexCoord"); p=N.new("ShaderNodeSeparateXYZ"); q=N.new("ShaderNodeCombineColor"); L.new(t.outputs["UV"],p.inputs[0]); L.new(p.outputs[0],q.inputs[0]); L.new(p.outputs[1],q.inputs[1]); q.inputs[2].default_value=1; L.new(q.outputs[0],E.inputs[0])
        else: E.inputs[0].default_value=(0,0,0,1)
        c=camera((0,-17,2),(0,0,1.7),88); zc=1.665
        def f(n):
            u=(n-B(b0))/(B(b1)-B(b0)); a=4.6; far=13.2 if k!="t4" else 15.
            if k=="t0": x=S(u,0,1); d=8.4+(a-8.4)*x; r=FANTA*(.55+.45*ies(u,0,1,2)); r=FANTA*S(n,B(6.6),B(7.95)) 
            elif k=="t4": x=ies(u,0,.8,2.6); d=math.exp(math.log(a)+(math.log(far)-math.log(a))*x); r=FANTA+math.radians(16*u)
            else: x=S(u,0,.34)*(1-S(u,.62,1.)); d=math.exp(math.log(a)+(math.log(far)-math.log(a))*x); r=FANTA-2*math.pi*S(u,.17,.83)
            O["tub"].hide_render=UV or d<8.5
            z=zc+(2.02-zc)*min(max((d-a)/(far-a),0),1); R.rotation_euler=(0,0,r); tinta(c,(0,-d,z),(0,0,z),rul=0)
        return f
    return g
def sc_ca(s):
    """cafeaua: aceeași grămadă adevărată, în lumina lămpii, cu o boabă care se întoarce încet în față"""
    hdri(s,"studio.hdr",.16,-60); o=boaba_reala(); P=np.load(V17+"gramada.npz")["P"]; P=P[np.argsort(P[:,2])]; L=multe(o,len(P)+1+18,"boaba",s); r=np.random.default_rng(12)
    for q,p in zip(L[1:],P): q.rotation_mode="QUATERNION"; q.scale=(1.04,)*3; q.location=p[:3]; q.rotation_quaternion=p[3:]
    e=L[0]; e.scale=(1.75,)*3; e.rotation_mode="XYZ"; H0=3.35; Z=[]
    for q in L[1+len(P):]: a=r.random()*6.283; R=r.uniform(2.6,6.2); ax=r.normal(0,1,3); q.rotation_mode="QUATERNION"; q.scale=(1.04,)*3; Z.append((q,R*math.cos(a)*.8,R*math.sin(a)*1.2,r.uniform(3.6,6.5),ax/np.linalg.norm(ax),r.uniform(-1.6,1.6),r.random()*6))
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(principled("fund",Base_Color=(.008,.003,.0015,1),Roughness=.5)); lumina("cheie",(-7,5.5,7.5),(0,0,2),2100,1.1,1.1,(1,.78,.54)); lumina("contra",(8,-3,5),(0,0,2),900,.8,6,(1,.55,.28)); c=camera((0,0,20),(0,0,H0),62,1.8)
    def f(n):
        t=(n-B(8))/30; d=11.4*math.exp(-.16*t)-1.3*ies(n,B(10),B(11),3)
        for q,x,y,v,ax,w,ph in Z: q.location=(x,y,v+.25*math.sin(t*.8+ph)-.55*t); roteste(q,ax,ph+w*t)
        e.location=(0,.35,H0-.05+.05*math.sin(t*2)); e.rotation_euler=(math.pi+.16*math.sin(t*1.1),.10*math.cos(t),math.radians(66-22*t)); i=.40-.10*t; q=Vector((0,-math.sin(i)*d,H0+math.cos(i)*d)); c.location=q; z=(Vector((0,-.35,H0))-q).to_track_quat("-Z","Y").to_euler(); z.rotate_axis("Z",math.radians(8-7*t)); c.rotation_euler=z; c.data.dof.focus_distance=max(d-.75,.5)
    return f
def catifea(o,it=110):
    """trandafirul de aproape: marginile rupte de scanare devin linii curate, petala e catifelată, cu nervuri care urcă spre margine"""
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5*max(o.dimensions)); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if len(e.link_faces)==1],sides=70); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]); bm.verts.ensure_lookup_table(); bm.verts.index_update()
    n=len(bm.verts); X=np.array([v.co[:] for v in bm.verts]); E=np.array([[e.verts[0].index,e.verts[1].index] for e in bm.edges if len(e.link_faces)==1]); A=np.array([[e.verts[0].index,e.verts[1].index] for e in bm.edges])
    b=np.zeros(n,bool); b[E.ravel()]=True; g=b.astype(float)
    def med(X,E): S_=np.zeros_like(X); c=np.zeros(n); [(np.add.at(S_,E[:,i],X[E[:,1-i]]),np.add.at(c,E[:,i],1)) for i in(0,1)]; return S_/np.maximum(c,1)[:,None],c
    for _ in range(8): m,_c=med(np.repeat(g[:,None],3,1),A); g=np.maximum(g,m[:,0]*.86)
    for k in range(it):
        for l in(.55,-.57):   # netezire fără micșorare: marginea numai după margine, restul după vecini, tot mai puțin spre mijlocul petalei
            m,c=med(X,E); q=b&(c>=2); Y=X.copy(); Y[q]+=l*(m[q]-X[q])
            if k<24: m,c=med(X,A); w=(~b)&(c>0); Y[w]+=(l*(.25+.75*g[w]))[:,None]*(m[w]-X[w])
            X=Y
    for v,x in zip(bm.verts,X): v.co=x
    bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); o.data.update()
    M=o.data.materials[0]; N,L=M.node_tree.nodes,M.node_tree.links; b_=[q for q in N if q.type=="BSDF_PRINCIPLED"][0]; I=b_.inputs; I["Roughness"].default_value=.82; [L.remove(l) for l in list(I["Roughness"].links)]; I["Specular IOR Level"].default_value=.22; I["Sheen Weight"].default_value=.55; I["Sheen Roughness"].default_value=.32; I["Sheen Tint"].default_value=(1,.30,.34,1)
    def nod(t,**k): q=N.new(t); [setattr(q,a,v) for a,v in k.items()]; return q
    t=nod("ShaderNodeTexCoord"); x=nod("ShaderNodeSeparateXYZ"); L.new(t.outputs["Object"],x.inputs[0]); a=nod("ShaderNodeMath",operation="ARCTAN2"); L.new(x.outputs[1],a.inputs[0]); L.new(x.outputs[0],a.inputs[1]); z=nod("ShaderNodeMath",operation="MULTIPLY"); z.inputs[1].default_value=.35; L.new(x.outputs[2],z.inputs[0]); c=nod("ShaderNodeCombineXYZ"); L.new(a.outputs[0],c.inputs[0]); L.new(z.outputs[0],c.inputs[1])
    v=nod("ShaderNodeTexNoise"); v.inputs["Scale"].default_value=34; v.inputs["Detail"].default_value=5; v.inputs["Distortion"].default_value=.35; L.new(c.outputs[0],v.inputs["Vector"]); f=nod("ShaderNodeTexNoise"); f.inputs["Scale"].default_value=260; f.inputs["Detail"].default_value=3; L.new(t.outputs["Object"],f.inputs["Vector"])
    r=nod("ShaderNodeMapRange"); r.inputs["From Min"].default_value=.3; r.inputs["From Max"].default_value=.7; r.inputs["To Min"].default_value=.58; r.inputs["To Max"].default_value=.96; L.new(v.outputs[0],r.inputs[0]); mu=nod("ShaderNodeVectorMath",operation="SCALE"); L.new(I["Base Color"].links[0].from_socket,mu.inputs[0]); L.new(r.outputs[0],mu.inputs["Scale"]); L.new(mu.outputs[0],I["Base Color"])
    for q,s_,d_ in((v,.16,.012),(f,.10,.003)):
        u=nod("ShaderNodeBump"); u.inputs["Strength"].default_value=s_; u.inputs["Distance"].default_value=d_; L.new(q.outputs[0],u.inputs["Height"]); L.new(I["Normal"].links[0].from_socket,u.inputs["Normal"]); L.new(u.outputs[0],I["Normal"])
def petic(o):
    """astupă gaura dintre două petale scanate (petic.json, măsurat cu raze din camera scenei)"""
    import bmesh,json; q=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/petic.json")); bm=bmesh.new(); bm.from_mesh(o.data); m=bm.faces[:][0].material_index; V=[bm.verts.new(v) for v in q["v"]]
    for f in q["f"]: g=bm.faces.new([V[k] for k in f]); g.smooth=True; g.material_index=m
    U=bm.loops.layers.uv.active; bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); n=len(bm.faces)-len(q["f"]); C=np.array([f.calc_center_median()[:] for f in bm.faces[:n]]); c=np.array(q["v"]).mean(0); k=np.argsort(np.abs(np.linalg.norm(C-c,axis=1)-.10))[0]; uv=bm.faces[int(k)].loops[0][U].uv.copy()
    for f in bm.faces[n:]:
        for l in f.loops: l[U].uv=uv
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[n:]); bm.to_mesh(o.data); bm.free(); o.data.update()
def sc_tr(s):
    hdri(s,"studio.hdr",.17,150); o=roza_reala(); catifea(o); X=coord(o); c0=(X.max(0)+X.min(0))/2; X=(X-c0)/np.abs(X-c0)[:,:2].max(); pune_coord(o,X-np.array([.03,.05,0])); r=np.random.default_rng(8); L=multe(o,58,"roza",s); ap=umbra_clara(principled("apa",Base_Color=(1,1,1,1),Roughness=0.,IOR=1.33,Transmission_Weight=1.),(.95,.95,.95)); roua(o,26,r,ap,(.006,.015),.45,.14); petic(o); G=gol(s); o.parent=G; o.scale=(4.3,)*3; k=0
    for q in L[1:]: a=k*2.399+.6; R=4.7+1.45*math.sqrt(k); q.location=(R*math.cos(a)*.86,R*math.sin(a)*1.12,-2.2-.20*R+r.uniform(-.5,.5)); q.scale=(r.uniform(3.2,4.2),)*3; q.rotation_euler=(r.uniform(-.4,.4)+.25*math.sin(a),r.uniform(-.4,.4)-.25*math.cos(a),r.random()*6.28); k+=1
    for q,p in((L[-1],(.3,-4.5,-2.7)),(L[-2],(-2.9,-5.9,-3.3)),(L[-3],(3.3,-5.6,-3.2))): q.location=p; q.rotation_euler=(.35,.1*p[0],p[0]*2)
    V=coord(o); z0=V[np.hypot(V[:,0],V[:,1])<.05][:,2].max()*4.3; lumina("cheie",(-8.5,5,6.5),(0,0,0),2300,1.1,1.1,(1,.82,.64)); lumina("contra",(8,-5,3.5),(0,0,0),1300,.8,5,(1,.45,.34)); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-6)); bpy.context.object.data.materials.append(principled("fund",Base_Color=(.02,.0006,.0015,1),Roughness=.7)); c=camera((0,0,20),(0,0,0),62,1.8)
    def f(n):
        t=(n-B(12))/30; d=15.2*math.exp(-.17*t)-1.6*ies(n,B(14),B(15),3); G.rotation_euler=(0,0,math.radians(-18+12*t)); i=.55-.14*t; q=Vector((0,-math.sin(i)*d,z0+math.cos(i)*d)); c.location=q; c.rotation_euler=(Vector((0,-.2,z0*.5))-q).to_track_quat("-Z","Y").to_euler(); c.data.dof.focus_distance=max(d-.3,.4)
    return f
def sc_va(s):
    hdri(s,"studio.hdr",.20,20); r=np.random.default_rng(5); m=mat_pastaie(); W=Vartej(crema_reala(),nr=360,nt=520,R=11); G=gol(s)
    PP=[(-1.9,-1.75,32,.16),(1.65,-2.15,-29,.30),(.1,-2.75,9,.20),(-.6,-4.3,-16,.36),(1.2,-5.6,24,.16),(3.9,.6,82,.22),(-3.9,1.2,101,.26),(.6,4.7,-11,.20),(-1.2,6.1,13,.30)]
    for k,(x,y,g,z) in enumerate(PP): o,X,fa=pastaie_reala(r,m,ln=11.5,g=.235,desc=k in(0,1)); o.rotation_euler=(r.uniform(-.04,.04),0,math.radians(g)); o.location=(x,y,z); o.parent=G; k in(0,1) and seminte(o,X,fa,2400,r,s)
    lumina("cheie",(-7.5,6.5,5.2),(0,0,0),1650,1.2,1.2,(1,.80,.58)); lumina("contra",(8,-5,3.6),(0,0,0),620,.9,6,(1,.58,.30)); c=camera((0,0,20),(0,0,0),62,2.)
    def f(n):
        t=(n-B(16))/30; d=12.4*math.exp(-.17*t)-1.3*ies(n,B(18),B(19),3); W.pune(-2.6*t+1); G.rotation_euler=(0,0,.10-.10*t); i=.52-.12*t; q=Vector((0,-math.sin(i)*d-.9,math.cos(i)*d)); c.location=q; z=(Vector((0,-.9,0))-q).to_track_quat("-Z","Y").to_euler(); z.rotate_axis("Z",.08*t); c.rotation_euler=z; c.data.dof.focus_distance=max(d-.1,.4)
    return f
# ---- ambra: bucăți de rășină, sparte, cu miezul luminat din spate
def mat_ambra(dens=.30,col=(1.,.60,.13)):
    m=principled("ambra",Base_Color=(1,1,1,1),Roughness=.06,IOR=1.54,Transmission_Weight=1.); N,L=m.node_tree.nodes,m.node_tree.links; b=N["Principled BSDF"]; t=N.new("ShaderNodeTexCoord"); a=N.new("ShaderNodeAttribute"); a.attribute_name="v"; no=N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=3.2; no.inputs["Detail"].default_value=9; no.inputs["Roughness"].default_value=.68; L.new(t.outputs["Object"],no.inputs["Vector"]); r=N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value=.50; r.inputs["From Max"].default_value=.68; r.inputs["To Min"].default_value=.03; r.inputs["To Max"].default_value=.42; L.new(no.outputs[0],r.inputs["Value"]); L.new(r.outputs[0],b.inputs["Roughness"]); n2=N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=9; n2.inputs["Detail"].default_value=10; n2.inputs["Roughness"].default_value=.62; L.new(t.outputs["Object"],n2.inputs["Vector"]); bu=N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.20; bu.inputs["Distance"].default_value=.05; L.new(n2.outputs[0],bu.inputs["Height"]); L.new(bu.outputs[0],b.inputs["Normal"])
    v=N.new("ShaderNodeVolumeAbsorption"); v.inputs["Color"].default_value=(*col,1); v.inputs["Density"].default_value=dens; L.new(v.outputs[0],N["Material Output"].inputs[1]); return umbra_clara(m,(.95,.42,.10))
def bucata(sem,mat,sub=6,turt=(1.,.82,.72)):
    """rășină spartă: un colț rotunjit tăiat de multe fețe, cu valuri fine de spărtură"""
    r=np.random.default_rng(sem); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.object; o.name="ambra"; X=coord(o); N=r.normal(0,1,(15,3)); N/=np.linalg.norm(N,axis=1)[:,None]; D=r.uniform(.66,1.02,15); q=X@N.T; rr=np.where(q>.05,D/np.maximum(q,.05),9.); k=20.; R=-np.log(np.exp(-k*rr).sum(1)+np.exp(-k*1.12))/k; i=rr.argmin(1); P=X*R[:,None]
    for f in range(15): c=N[f]*D[f]+np.cross(N[f],r.normal(0,1,3))*.9; w=(i==f)*np.clip((np.sort(rr,1)[:,1]-rr[:,f])/.10,0,1); dd=np.linalg.norm(P-c,axis=1); R=R+w*.0065*np.sin(dd*r.uniform(26,44)+r.random()*6)*(.4+.6*np.sin(dd*3+f)**2)-w*.05*np.exp(-((dd-.8)/.35)**2)
    for _ in range(6): d=r.normal(0,1,3)*r.uniform(1.5,4); R=R+.012*np.sin(X@d+r.random()*6)
    pune_coord(o,X*R[:,None]*np.array(turt)); o.data.materials.clear(); o.data.materials.append(mat); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); return o
def incluziuni(o,n,sem,s):
    """bule și firimituri prinse în rășină"""
    r=np.random.default_rng(sem); bm=umbra_clara(principled("bula_ambra",Base_Color=(1,.95,.85,1),Roughness=.0,IOR=.66,Transmission_Weight=1.),(1,.9,.7)); fm=principled("firimitura",Base_Color=(.05,.014,.003,1),Roughness=.6); X=[]
    for mt,sub,nn in((bm,3,int(n*.7)),(fm,1,int(n*.3))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); g=bpy.context.object; g.name="incl"; g.data.materials.append(mt); g.data.polygons.foreach_set("use_smooth",[True]*len(g.data.polygons))
        for q in multe(g,nn,"incl",s): d=r.normal(0,1,3); d/=np.linalg.norm(d); q.parent=o; q.location=d*r.uniform(.05,.52)*np.array([1,.8,.7]); a=.010+.040*r.random()**3; q.scale=(a*r.uniform(1,1.6),a,a) if mt is bm else (a*r.uniform(.5,2.2),a*.5,a*.4)
    # „solzii de soare”: crăpături rotunde, aurii, prinse în ambră
    sm=principled("solz",Base_Color=(1,.93,.78,1),Roughness=.10,IOR=.80,Transmission_Weight=1.); umbra_clara(sm,(1,.9,.7)); bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=16,radius=1); g=bpy.context.object; g.name="incl"; g.data.materials.append(sm); g.data.polygons.foreach_set("use_smooth",[True]*len(g.data.polygons))
    for q in multe(g,26,"incl",s): d=r.normal(0,1,3); d/=np.linalg.norm(d); q.parent=o; q.location=d*r.uniform(.12,.50)*np.array([1,.8,.7]); a=.035+.13*r.random()**1.6; q.scale=(a,a*r.uniform(.7,1),a*.07); q.rotation_euler=tuple(r.uniform(0,6.28,3))
def sc_am(s):
    hdri(s,"studio.hdr",.12,60); m=mat_ambra(.30); r=np.random.default_rng(3); G=gol(s); F=[bucata(k,m,6 if k<3 else 5) for k in(11,4,7,9)]; e=F[0]; e.parent=G; e.scale=(2.6,)*3; e.location=(0,.1,1.7); e.rotation_euler=(.5,.2,.4); incluziuni(e,150,2,s)
    PZ=[(-3.3,1.9,.9,1.9),(3.2,2.4,.8,1.8),(-2.5,-3.4,.6,1.5),(2.7,-2.9,.7,1.7),(.2,4.9,1.0,2.0),(-5.2,-.9,.8,1.9),(5.2,-.4,.7,1.6),(.1,-5.4,.5,1.3),(-4.2,5.4,.9,1.9),(4.4,5.8,.9,2.),(-4.4,-6.0,.6,1.6),(4.6,-5.8,.6,1.6),(-.9,-7.7,.5,1.4),(1.3,8.2,.8,1.9)]
    for k,(x,y,z,q) in enumerate(PZ): b=F[1+k%3] if k<3 else bpy.data.objects.new("ambra",F[1+k%3].data); k>=3 and s.collection.objects.link(b); b.parent=G; b.location=(x,y,z); b.scale=(q,)*3; b.rotation_mode="XYZ"; b.rotation_euler=tuple(r.uniform(0,6.28,3))
    # lumina vine de dedesubt și din spate, prin masă, ca o lampă: rășina se aprinde singură
    lum=bpy.data.materials.new("sub"); lum.use_nodes=True; N,L=lum.node_tree.nodes,lum.node_tree.links; N.clear(); g=N.new("ShaderNodeNewGeometry"); d=N.new("ShaderNodeVectorMath"); d.operation="DISTANCE"; d.inputs[1].default_value=(.4,.8,-1.4); L.new(g.outputs["Position"],d.inputs[0]); k=N.new("ShaderNodeValToRGB"); k.color_ramp.interpolation="B_SPLINE"; mr=N.new("ShaderNodeMapRange"); mr.inputs["From Max"].default_value=6.2; L.new(d.outputs["Value"],mr.inputs["Value"]); L.new(mr.outputs[0],k.inputs[0]); k.color_ramp.elements[0].color=(1.,.60,.26,1); k.color_ramp.elements[1].color=(.012,.004,.002,1); q=k.color_ramp.elements.new(.30); q.color=(.34,.13,.038,1); q=k.color_ramp.elements.new(.62); q.color=(.035,.011,.004,1); E=N.new("ShaderNodeEmission"); E.inputs[1].default_value=1.15; L.new(k.outputs[0],E.inputs[0]); L.new(E.outputs[0],N.new("ShaderNodeOutputMaterial").inputs[0]); bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-1.4)); bpy.context.object.data.materials.append(lum)
    lumina("cheie",(-7,6,6),(0,0,1),1500,1.,1.,(1,.86,.68)); lumina("contra",(7,-6,5),(0,0,1),500,.8,5,(1,.82,.62)); c=camera((0,0,20),(0,0,0),62,2.)
    def f(n):
        t=(n-B(20))/30; d=13.0*math.exp(-.17*t)-1.4*ies(n,B(22),B(23),3); G.rotation_euler=(0,0,math.radians(-10+9*t)); e.rotation_euler=(1.35+.16*t,.75+.10*t,.4); i=.50-.12*t; q=Vector((0,-math.sin(i)*d,1.7+math.cos(i)*d)); c.location=q; c.rotation_euler=(Vector((0,-.2,1.5))-q).to_track_quat("-Z","Y").to_euler(); c.data.dof.focus_distance=max(d-1.6,.5)
    return f
def fundal_picatura(loc):
    """lumină de lampă în spatele picăturii, stinsă repede spre negru cald"""
    o=f17.fundal_cald(loc) if hasattr(f17,"fundal_cald") else None; m=o.data.materials[0]; e=[n for n in m.node_tree.nodes if n.type=="VALTORGB"][0].color_ramp.elements
    [n for n in m.node_tree.nodes if n.type=="MAP_RANGE"][0].inputs["From Max"].default_value=9.5
    for q,c in zip(e,((1.,.66,.34),(.86,.46,.17),(.36,.135,.036),(.075,.022,.007),(.014,.0045,.002),(.004,.0015,.001))): q.color=(*c,1)
    return o
def sc_pi(s):
    """b24–b32: liniște. O picătură; în ea se vede sticla. La b31 pornește în jos"""
    O=sticla50(); O["R"].location=(0,9.5,2.2); O["R"].rotation_euler=(0,math.pi,0)
    for q in bpy.data.objects:
        if q.type=="MESH": q.visible_camera=False; q.visible_shadow=False
    fundal_picatura((0,14,0)); panou("stg",(-5,1.5,1),(0,0,0),1.0,8,12,(1,.86,.68)); panou("dr",(5,1.5,0),(0,0,0),.6,8,8,(1,.66,.42)); bg(s,.03); u=np.linspace(0,np.pi,110); rr=np.sin(u); zz=np.cos(u); rr=rr*(1-.10*np.clip(zz,0,1)**1.5); zz=np.where(zz>0,zz*1.13,zz); m=umbra_clara(principled("pic",Base_Color=(1,.93,.74,1),Roughness=0.,IOR=1.36,Transmission_Weight=1.),(1,.9,.7)); P=rot("picatura",[(max(a,0),b) for a,b in zip(rr,zz)],m,None,140,tepi=False); c=camera((0,-12,0),(0,0,0),70)
    def f(n):
        t=(n-B(24))/30; d=16.5-1.55*t; w_=.030*sum(math.exp(-max(n-B(b),0)/8)*math.sin(max(n-B(b),0)*.85)*(n>=B(b)) for b in(24,28,31)); y=-(max(n-B(31.1),0)/30)**2*46; P.scale=(1-w_,1-w_,1+1.6*w_); P.location=(0,0,y+.05*math.sin(t*1.7)); tinta(c,(0,-d,0),(0,0,0),foc=d)
    return f
def roi19(s):
    """boabe, trandafiri, păstăi și ambră în jurul sticlei: plutesc încet, ca într-o amintire"""
    r=np.random.default_rng(23); L=[]; o=boaba_reala()
    for q in multe(o,28,"boaba",s): L.append([q,r.uniform(.16,.23),r.uniform(-1.6,1.6)])
    o=roza_reala(); X=coord(o); c0=(X.max(0)+X.min(0))/2; pune_coord(o,(X-c0)/np.abs(X-c0).max())
    for q in multe(o,8,"roza",s): L.append([q,r.uniform(.52,.80),r.uniform(-.8,.8)])
    m=mat_pastaie()
    for k in range(6): o,X,fa=pastaie_reala(r,m,ln=9,g=.24); L.append([o,.26,r.uniform(-.9,.9)])
    ma=mat_ambra(1.35)
    for k in range(11): o=bucata(30+k%4,ma,5) if k<4 else bpy.data.objects.new("ambra",L[-4]and FM[k%4]); (k<4 and FM.append(o.data)) or k>=4 and s.collection.objects.link(o); L.append([o,r.uniform(.24,.42),r.uniform(-1.,1.)])
    r.shuffle(I:=list(range(len(L)))); L=[L[i] for i in I]
    for i,l in enumerate(L): ax=r.normal(0,1,3); l+=[ax/np.linalg.norm(ax),r.random()*6.28,i*2.399+r.normal()*.2,r.uniform(2.0,3.9),r.uniform(-.05,6.6),r.uniform(.6,1.1)]; l[0].scale=(l[1],)*3
    def pune(t,ex=1.,ro=0.):
        for o,sc,w,ax,ph,a,R,z,v in L: g=a+ro*v+.16*t*v; x=R*ex*math.cos(g); y=R*ex*math.sin(g); h=2.2+(z-2.2)*ex; h+=S(-y,-.3,.7)*(1-S(abs(x),1.25,2.2))*((-.25 if z<3 else 7.0)-h); h+=(1-S(abs(x),2.3,3.2))*((max(h,7.0) if z>4.2 else min(h,3.5))-h); o.location=(x,y,max(h,.12+sc*.5)+.10*math.sin(1.1*t+ph)); roteste(o,ax,ph+w*t)
    return pune
FM=[]
def soclu(s,r=2.0,h=.55,col=(.050,.030,.020)):
    m=tex_pbr("soclu","trav",.22,.62,.45,col); o=rot("soclu",[(0,-h),(r,-h),(r,-.05),(r-.05,0),(0,0)],m,None,160); return o
def sc_ce(s):
    """b32–b44: muzica revine. Sticla în mijloc, cele patru ingrediente plutesc în jurul ei"""
    O=sticla50(); soclu(s); seara(s,1.55,-.55,6.2,.16); laterale(1.); lumina("cheie",(-4.5,-7,5.6),(0,0,1.9),620,1.6,3,(1,.86,.70)); lumina("contra",(5,4.6,6.5),(0,0,2.4),900,1.6,2.2,(1,.58,.30)); w=spate_cald((0,4.6,1.9),(0,0,2),3.6,5.6,.62,(1,.66,.34)); R=roi19(s); c=camera((0,-17,3),(0,0,3),82,2.8)
    def f(n):
        t=(n-B(32))/30; u=ies(n,B(32)-2,B(35.5),3.4); d=20.6-1.0*u-.55*t+1.5*S(n,B(42.5),B(44)); R(t*.8,.16+.84*u,1.0*u); a=math.radians(-20+15*u+2.0*t); O["R"].rotation_euler=(0,0,math.radians(-26+20*u+1.5*t)); tinta(c,(d*math.sin(a*.35),-d*math.cos(a*.35),3.7),(0,0,2.75),foc=d-1)
    return f
def lume_r(s,u,x=0.):
    """b44–b52: aceeași masă, de la noapte (u=0) la zori (u=1)"""
    hdri(s,"studio.hdr",.12+.38*u,40); W=calea((.17,.118,.085),(.86,.76,.64),u**1.2); p=tex_pbr("perete","tencuiala",.09,1.,.7,W); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,5.6,0),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(p); m=tex_pbr("masa","trav",.10,.75,.4,calea((.075,.045,.030),(.92,.84,.74),u**1.2)); bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(m); u<.7 and lumina("lampa",(1.2,3.9,6.4),(0,5.6,3.2),420*(1-u),1.2,1.2,(1,.66,.38)); soare(s,.25+4.2*u**1.3,(-.80,-.42,.30+.10*u),1.2,calea((1,.55,.28),(1,.80,.58),u)); laterale(.9); lumina("cheie",(-4.5,-7,5),(0,0,1.7),420*(1-.65*u),1.6,3,(1,.84,.68))
# cadrele rapide: (ce se vede, u, cameră de la, până la, țintă, obiectiv, diafragmă)
RR=dict(r0=dict(u=0.,ce="s",rs=8,a=(-1.0,-5.6,2.35),b=(-.55,-5.0,2.25),t=(-.42,-.9,2.02),l=80,f=1.6),
 r1=dict(u=.12,ce="s",rs=-20,a=(1.6,-5.4,4.3),b=(1.0,-5.0,4.15),t=(0,0,3.52),l=80,f=1.6),
 r2=dict(u=.26,ce="c",rs=0,a=(-2.0,-9.4,2.9),b=(-1.3,-8.6,2.75),t=(-.20,-1.1,2.30),l=80,f=2.),
 r3=dict(u=.40,ce="s",rs=0,a=(-1.3,-5.4,.95),b=(-.5,-5.0,.85),t=(-.30,-.6,.62),l=70,f=2.),
 r4=dict(u=.30,ce="h",rs=0,a=(.5,-3.6,11.5),b=(.0,-3.0,10.0),t=(0,.1,1.5),l=60,f=2.8),
 r5=dict(u=.62,ce="s",rs=-4,a=(1.3,-8.8,2.2),b=(.7,-8.1,2.1),t=(0,-.9,1.12),l=84,f=1.8),
 r6=dict(u=.80,ce="sc",rs=14,a=(-3.4,-15.2,3.0),b=(-2.6,-14.0,2.9),t=(.55,0,1.30),l=80,f=2.),
 r7=dict(u=.94,ce="s",rs=-16,a=(1.4,-18.2,2.8),b=(.6,-16.8,2.7),t=(0,0,1.15),l=80,f=2.8))
def sc_r(k):
    def g(s):
        q=RR[k]; b0=44+int(k[1]); lume_r(s,q["u"])
        if q["ce"]=="h": G,H=cutie_postala(s); a=hartie_in_cutie(G); H.rotation_euler=(math.radians(-118),0,0); O=sticla50(); ax=Vector((math.cos(a),math.sin(a),0)); up=Vector((0,0,1)); M=Matrix((up.cross(ax)*-1,-up,ax)).transposed(); O["R"].rotation_mode="QUATERNION"; O["R"].rotation_quaternion=M.to_quaternion(); O["R"].location=Vector((0,0,1.55))-ax*2.05
        elif q["ce"]=="c": C=cutie_inalta(s); C.rotation_euler=(0,0,math.radians(-14))
        else: O=sticla50(); O["R"].rotation_euler=(0,0,math.radians(q["rs"]))
        if q["ce"]=="s": spate_cald((0,4.4,1.7),(0,0,1.7),3.4,4.6,.35+.25*q["u"],(1,.74,.48))
        if q["ce"]=="sc": C=cutie_inalta(s); C.location=(2.1,1.7,0); C.rotation_euler=(0,0,math.radians(-21))
        c=camera((0,-9,3),(0,0,2),q["l"],q["f"])
        def f(n): v=(n-B(b0))/12.857; w=.75*ies(v,0,1,2.2)+.25*v; p=calea(q["a"],q["b"],w); tinta(c,p,q["t"],rul=(1.2*(1-w))*(-1)**b0,foc=(Vector(p)-Vector(q["t"])).length); q["ce"][0]=="s" and setattr(O["R"],"rotation_euler",(0,0,math.radians(q["rs"]+4*(1-w))))
        return f
    return g
def sc_fi(s):
    """b52–b64: dimineața. Sticla lângă cutia ei, ca în poza oficială; soare prin frunze"""
    hdri(s,"studio.hdr",.30,40); p=tex_pbr("perete","tencuiala",.09,1.,.7,(.80,.73,.65)); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,6.2,0),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(p); m=tex_pbr("masa","trav",.10,.75,.4,(.96,.88,.78)); bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(m); D=(-.80,-.46,.44); soare(s,4.6,D,1.3,(1,.84,.66)); G=frunze(s,np.random.default_rng(6),D,16,26,(1.5,4,5.2)); O=sticla50(); O["R"].location=(-1.05,0,0); C=cutie_inalta(s); C.location=(1.35,1.75,0); C.rotation_euler=(0,0,math.radians(-21)); panou("stg",(-5.0,-.4,2.6),(-1,0,2.2),1.,5.8,3.4,(1,.95,.88)); panou("dr",(3.6,-1.6,2.6),(-1,0,2.2),.5,5.8,3,(1,.93,.84)); spate_cald((-1.7,5.2,1.7),(-1.05,0,1.7),2.4,4.4,.5,(1,.80,.56)); c=camera((0,-26,3),(0,0,3),80,4.); g0=G.rotation_euler.copy()
    def f(n):
        t=(n-B(52))/30; u=ies(n,B(52)-2,B(56),2.6); d=25.2-1.7*u-.20*t; O["R"].rotation_euler=(0,0,math.radians(-24+20*u+.6*t)); tinta(c,(-.9*(1-u),-d,3.3),(.12,0,4.15),foc=d-.95); G.rotation_euler=(g0[0]+.035*math.sin(1.3*t),g0[1],g0[2]+.05*math.sin(.9*t))
    return f
FN=dict(de=sc_de,cu=sc_cu,ca=sc_ca,tr=sc_tr,va=sc_va,am=sc_am,pi=sc_pi,ce=sc_ce,fi=sc_fi,**{k:sc_t(k) for k in TR},**{k:sc_r(k) for k in RR})
def ruleaza(FN):
    k,out,q,sp=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); L=[int(x) for x in sys.argv[5].split(",")]; os.makedirs(out,exist_ok=True); s=baza(q,max(sp,16) if UV else sp); s.render.image_settings.file_format="OPEN_EXR"; s.render.image_settings.color_depth="16"; s.render.image_settings.exr_codec=os.environ.get("CODEC","DWAB"); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
    if UV: s.cycles.use_denoising=False
    f=FN[k](s); poz=lambda M:[(tuple(o.location),tuple(o.rotation_quaternion if o.rotation_mode=="QUATERNION" else o.rotation_euler),tuple(o.scale)) for o in M]
    for n in L:
        t=time.time(); M=list(bpy.data.objects); [o.animation_data_clear() for o in M]; f(n-1); a=poz(M); f(n+1); b=poz(M); M=[o for o,x,y in zip(M,a,b) if x!=y]
        for m in(n-1,n+1,n):
            f(m)
            for o in M: o.keyframe_insert("location",frame=m); o.keyframe_insert("rotation_quaternion" if o.rotation_mode=="QUATERNION" else "rotation_euler",frame=m); o.name.startswith("picatura") and o.keyframe_insert("scale",frame=m)
        s.frame_set(n); f(n); s.render.filepath=f"{out}/{n:04d}.exr"; bpy.ops.render.render(write_still=True); print("cadru",k,"uv" if UV else "",n,len(M),round(time.time()-t,1),flush=True)
if __name__=="__main__": ruleaza(FN)
