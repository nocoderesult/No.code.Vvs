"""randare.py: cadrele 3D, împărțite pe mai multe calculatoare. randare.py plan | sim | cadre K OUT | fir K OUT (a doua trecere, doar peste păr: fir.json)"""
import json,os,subprocess,sys,time
A=os.path.dirname(os.path.abspath(__file__)); R=json.load(open(A+"/randare.json")); PY=sys.executable; RAD=os.environ.get("ATELIER",os.path.dirname(A)+"/")
COM=dict(s1=["film.py","cadru","s1"],og=["final3d.py","cadru","og"],dp=["final3d.py","cadru","dp"],sp=["final3d.py","cadru","sp"],st=["atelier.py","cadru","st"],dr=["atelier.py","cadru","dr"],br=["atelier.py","cadru","br"],fr=["atelier.py","cadru","fr"],tu=["tunde.py","cadru"],net=["net.py","cadru","net"],asap=["net.py","cadru","asap"])
def parti(R=R):
    """bucăți egale ca timp; cadrele unei scene rămân, pe cât se poate, împreună"""
    L=[(s,f,c["cost"]) for s,c in R["scene"].items() for f in range(*c["cadre"])]; T=sum(x[2] for x in L); n=R["parti"]; O=[[] for _ in range(n)]; a=0.
    for s,f,c in L: O[min(int((a+c/2)/T*n),n-1)].append((s,f)); a+=c
    return O
def aduce():
    """scaunul: Poly Haven „Barber Shop Chair 01”, licență CC0"""
    import urllib.request,hashlib; d=RAD+"ph/scaun/"; os.makedirs(d+"textures",exist_ok=True); b="https://dl.polyhaven.org/file/ph-assets/Models/"; n="BarberShopChair_01"
    for f,u,m in ((f"{n}_4k.blend",f"blend/4k/{n}/{n}_4k.blend","056462d1f7e5d5cbc152b9ec11cdad7b"),(f"textures/{n}_roughness_4k.jpg",f"jpg/4k/{n}/{n}_roughness_4k.jpg","6ee121d0fc86034eb0acdfb42ef289a7"),(f"textures/{n}_metallic_4k.exr",f"exr/4k/{n}/{n}_metallic_4k.exr","1ca9fb1b1f14253aaf6b697caa756c77"),(f"textures/{n}_diff_4k.jpg",f"jpg/4k/{n}/{n}_diff_4k.jpg","f0f86081b56d53885baa13b80532574c"),(f"textures/{n}_nor_gl_4k.exr",f"exr/4k/{n}/{n}_nor_gl_4k.exr","e6cefcd08d25daf6925a2707b370d37d")):
        if os.path.exists(d+f) and hashlib.md5(open(d+f,"rb").read()).hexdigest()==m: continue
        for i in range(4):
            try:
                x=urllib.request.urlopen(urllib.request.Request(b+u,headers={"User-Agent":"clip-render/1.0"}),timeout=60).read(); assert hashlib.md5(x).hexdigest()==m; open(d+f,"wb").write(x); break
            except Exception as e: print("reiau",f,type(e).__name__); time.sleep(3*(i+1))
        else: raise SystemExit("nu pot aduce "+f)
def impacheteaza(d):
    """culoarea comprimată fin, harta ecranului fără pierderi: de zece ori mai mic"""
    import OpenEXR,numpy as np
    for f in sorted(os.listdir(d)):
        if not f.endswith(".exr") or os.path.exists(d+f+".gata"): continue
        O={}
        for p in OpenEXR.File(d+f).parts:
            for k,c in p.channels.items(): O[k.split(".")[-1]]=np.asarray(c.pixels)
        C=O["Combined"].astype(np.float16); ch={"RGBA":C}
        if "ecran" in O: e=O["ecran"].astype(np.float16); ch.update(U=e[...,0].copy(),V=e[...,1].copy(),M=e[...,2].copy())
        OpenEXR.File({"compression":OpenEXR.DWAA_COMPRESSION,"type":OpenEXR.scanlineimage,"dwaCompressionLevel":40.0},ch).write(d+"_"+f); os.replace(d+"_"+f,d+f)
def impacheteaza_fir(d):
    """imaginea curată, cea brută și harta părului, decupate la zona lui"""
    import OpenEXR,numpy as np
    for f in sorted(os.listdir(d)):
        if not f.endswith(".exr") or f.startswith("_"): continue
        O={}
        for p in OpenEXR.File(d+f).parts:
            for k,c in p.channels.items(): O[k.replace("ViewLayer.","")]=np.asarray(c.pixels)
        if "Noisy Image" not in O: continue
        m=O["fir.X"].astype(np.float16); y,x=np.where(m>0)
        if not len(y): y=x=np.array([0,1])
        y0,y1,x0,x1=max(y.min()-6,0),y.max()+7,max(x.min()-6,0),x.max()+7; z=(slice(y0,y1),slice(x0,x1)); h,w=m[z].shape
        ch={"RGBA":O["Combined"][z].astype(np.float16).copy(),"N":O["Noisy Image"][z][...,:3].astype(np.float16).copy(),"M":m[z].copy(),"PX":np.full((h,w),x0,np.float32),"PY":np.full((h,w),y0,np.float32)}
        OpenEXR.File({"compression":OpenEXR.DWAA_COMPRESSION,"type":OpenEXR.scanlineimage,"dwaCompressionLevel":30.0},ch).write(d+"_"+f); os.replace(d+"_"+f,d+f)
if __name__=="__main__":
    c=sys.argv[1]
    if c=="plan": P=parti(); print(json.dumps(list(range(len(P))))); print([(len(p),p[0],p[-1]) for p in P],file=sys.stderr)
    elif c=="sim":
        aduce(); ps=[subprocess.Popen([PY,A+"/"+x[0]]+x[1:]) for x in (["film.py","sim","s1"],["atelier.py","sim"],["final3d.py","sim","og"],["final3d.py","sim","dp"])]; sys.exit(max(p.wait() for p in ps))
    elif c=="cadre":
        k,out=int(sys.argv[2]),os.path.abspath(sys.argv[3]); S={}; [S.setdefault(s,[]).append(f) for s,f in parti()[k]]; bun=0
        for s,F in S.items():
            o=f"{out}/{s}/"; os.makedirs(o,exist_ok=True); t=time.time(); e=dict(os.environ,LISTA=",".join(map(str,F))); r=subprocess.run([PY,A+"/"+COM[s][0]]+COM[s][1:]+["0","999","1","0","1",str(R["marime"]),str(R["scene"][s].get("spp",R["spp"])),o],env=e); impacheteaza(o); g=len([x for x in os.listdir(o) if x.endswith(".exr")]); print(s,g,"din",len(F),round(time.time()-t),"s",flush=True); bun|=r.returncode or g!=len(F)
        sys.exit(1 if bun else 0)
    elif c=="fir":
        Z=json.load(open(A+"/fir.json")); k,out=int(sys.argv[2]),os.path.abspath(sys.argv[3]); S={}; [S.setdefault(s,[]).append(f) for s,f in parti(Z)[k]]; bun=0; q=float(os.environ.get("MARIME",Z["marime"]))
        for s,F in S.items():
            o=f"{out}/fir_{s}/"; os.makedirs(o,exist_ok=True); t=time.time(); r=subprocess.run([PY,A+"/par_fin.py",s,o,str(int(os.environ.get("MOSTRE",Z["scene"][s]["spp"]))),str(q)],env=dict(os.environ,LISTA=",".join(map(str,F)))); impacheteaza_fir(o); g=len([x for x in os.listdir(o) if x.endswith(".exr")]); print(s,F[0],F[-1],"cod",r.returncode,"gata",g,"din",len(F),round(time.time()-t),"s",flush=True); bun|=r.returncode or g<len(F)
        sys.exit(1 if bun else 0)
