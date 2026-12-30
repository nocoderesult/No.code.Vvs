"""randare.py plan | cadre K OUT: cadrele 3D, împărțite pe mai multe calculatoare, în bucăți egale ca timp"""
import json,os,subprocess,sys,time
A=os.path.dirname(os.path.abspath(__file__)); R=json.load(open(A+"/"+os.environ.get("RANDARE","randare.json")))
def parti():
    L=[(s,f,c["cost"]) for s,c in R["scene"].items() for a in(c["cadre"] if isinstance(c["cadre"][0],list) else [c["cadre"]]) for f in range(*a)]; T=sum(x[2] for x in L); n=R["parti"]; O=[[] for _ in range(n)]; a=0.
    for s,f,c in L: O[min(int((a+c/2)/T*n),n-1)].append((s,f)); a+=c
    return O
if __name__=="__main__":
    if sys.argv[1]=="plan": P=parti(); print(json.dumps(list(range(len(P))))); print([(len(p),p[0],p[-1]) for p in P],file=sys.stderr)
    else:
        k,out=int(sys.argv[2]),os.path.abspath(sys.argv[3]); S={}; [S.setdefault(s,[]).append(f) for s,f in parti()[k]]; rau=0
        for s,F in S.items():
            t=time.time(); c=R["scene"][s]; r=subprocess.run([sys.executable,*([A+"/facere.py"] if s in("mk","raze") else [A+"/film.py",s]),out+"/"+s,str(c.get("marime",R["marime"])),str(c.get("spp",R["spp"])),",".join(map(str,F))],env={**os.environ,**({"STADII":"1"} if s=="raze" else {})}); g=len([f for f in F if os.path.exists(f"{out}/{s}/{f:04d}.exr")]); print(s,g,"din",len(F),round(time.time()-t),"s",flush=True); rau|=g!=len(F)
        sys.exit(int(rau))
