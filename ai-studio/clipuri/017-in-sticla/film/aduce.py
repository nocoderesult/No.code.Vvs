"""aduce.py DOSAR: descarcă modelele scanate și lumina de studio (nu stau în repo). Licențele sunt în SURSE.md"""
import sys,os,urllib.request
O="https://huggingface.co/datasets/allenai/objaverse/resolve/main/"; H="https://dl.polyhaven.org/file/ph-assets/"
F={"cafea.glb":("ob","8146e99925fb4b49839e4fa7ace83f0f"),"roza.glb":("ob","48bc8f9448184489807301064d5dd538"),"roza2.glb":("ob","74520e87c3ed46898668c83356dd9cfa"),
"studio.hdr":H+"HDRIs/hdr/1k/brown_photostudio_02_1k.hdr","studio2.hdr":H+"HDRIs/hdr/1k/studio_small_09_1k.hdr"}
for n,p in (("trav","Travertine009"),("tencuiala","Plaster001")):
    F[n+".zip"]=f"https://ambientcg.com/get?file={p}_2K-JPG.zip"
if __name__=="__main__":
    import gzip,json,io,zipfile
    import time
    D=sys.argv[1]; os.makedirs(D,exist_ok=True); op=None
    def ia(u,k=10):
        """serverele gratuite mai adorm: mai încercăm, cu pauze tot mai lungi"""
        for i in range(k):
            try: return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"film/1.0"}),timeout=60).read()
            except OSError as e:
                print("încă o dată",i+1,u[:60],e,flush=True)
                if i==k-1: raise
                time.sleep(min(10*(i+1),60))
    for n,u in F.items():
        f=f"{D}/{n}"
        if os.path.exists(f): continue
        if u[0]=="ob":
            op=op or json.loads(gzip.decompress(ia(O+"object-paths.json.gz"))); u=O+op[u[1]]
        b=ia(u); open(f,"wb").write(b); print(n,len(b))
        if n.endswith(".zip"): zipfile.ZipFile(io.BytesIO(b)).extractall(f"{D}/{n[:-4]}")
