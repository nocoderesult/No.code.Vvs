"""Din filmări și plan.txt face reclama.mp4.  python3 unelte/monteaza.py plan.txt [--doar-texte]"""
import json,os,re,subprocess,sys,time,shutil,glob,math
from concurrent.futures import ThreadPoolExecutor
U=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(f'{U}/cale.json')); T0=time.time(); PAS,DUR=.4,9.6; VIT=dict(litere=1,inel=.72,poze=1,buton=.9)
def spune(*a): print(*a,flush=True)
def ruleaza(*c,**e):
    r=subprocess.run([str(x) for x in c],env={**os.environ,**e},capture_output=True,text=True)
    if r.returncode: sys.exit('Eroare la '+os.path.basename(str(c[1]))+': '+(r.stderr or r.stdout)[-500:])
    return r.stdout
CULORI=[dict(cul=[255,61,31],lit=[255,244,226],txt=[255,246,232],umbra=[60,4,0]),dict(cul=[36,56,255],lit=[255,244,226],txt=[255,246,232],umbra=[2,4,60]),dict(cul=[255,205,28],lit=[255,61,31],txt=[255,250,240],umbra=[176,74,0]),dict(cul=[255,79,146],lit=[255,244,226],txt=[255,246,232],umbra=[80,0,34])]
# ---- planul
S,B,g=[],None,[]; FEL=('litere','inel','poze','buton')
def cuvinte(s):
    O=[]; dupa=False      # înainte de cuvântul MARE textul e mic; după el e scris de mână
    for w in s.replace('_','').split():
        lit=[c for c in w if c.isalpha()]; mare=len(lit)>1 and all(c.isupper() for c in lit); O.append((w,'mare' if mare else 'cursiv' if dupa else 'mic')); dupa=dupa or mare
    return O
FI=[]
for l in open(sys.argv[1],encoding='utf-8'):
    l=l.strip()
    if not l or l.startswith('#'): continue
    b=re.match(r'^buton\s*:\s*(.+?)\s*>\s*(.+)$',l,re.I); f=re.match(r'^film[aă]ri\s*:\s*(.+)$',l,re.I)
    if b: B=[b[1].strip(),b[2].strip()]
    elif f: FI=re.findall(r'(\d+)@([\d.,]+)',f[1])
    else: S.append(dict(brut=cuvinte(l)))
if len(S)!=4: g.append(f'scrie exact patru propoziții, câte una pe rând; acum sunt {len(S)}')
if len(FI)!=4: g.append('rândul „filmări:” are nevoie de patru perechi filmare@secunda')
if g: sys.exit('\n'.join(g))
for s,f,(c,d) in zip(S,FEL,FI): s.update(clip=int(c),de=float(d.replace(',','.')),fel=f)
F=sorted(glob.glob('filmari/*.mp4'))
for k,s in enumerate(S,1):
    M=' '.join(w.strip('.,!?') for w,f in s['brut'] if f=='mare'); lim=14 if s['fel']=='inel' else 7; s['mare']=M; n=sum(len(w) for w,_ in s['brut'])
    if not M: g.append(f'propoziția {k}: scrie cu MAJUSCULE cuvântul care stă uriaș în spatele omului')
    elif len(M)>lim: g.append(f'propoziția {k}: „{M}” e prea lung, cel mult {lim} litere')
    ord_=[('mic','mare','cursiv').index(f) for _,f in s['brut']]
    if ord_!=sorted(ord_): g.append(f'propoziția {k}: cuvintele cu MAJUSCULE stau unul lângă altul')
    if s['fel']=='inel' and M and s['brut'][-1][1]!='mare': g.append(f'propoziția {k}: se termină cu cuvântul cu MAJUSCULE, fiindcă se învârte în jurul omului')
    if M and s['fel']!='inel' and ' ' in M: g.append(f'propoziția {k}: un singur cuvânt cu MAJUSCULE')
    if sum(len(w)+1 for w,f in s['brut'] if f=='cursiv')>15: g.append(f'propoziția {k}: după cuvântul cu MAJUSCULE, cel mult 14 litere')
    lm=27 if s['fel']=='inel' else 30
    if n>lm: g.append(f'propoziția {k}: prea lungă, cel mult {lm} de litere')
    if not 1<=s['clip']<=len(F): g.append(f'propoziția {k}: nu există filmarea {s["clip"]}')
if not B: g.append('lipsește rândul „buton: text > text după apăsare”')
elif len(B[0])>14 or len(B[1])>16: g.append('butonul: cel mult 14 litere, iar după apăsare cel mult 16')
if g: sys.exit('\n'.join(g))
os.makedirs('.lucru',exist_ok=True)
# ---- vocea
spune('1/5 Vocea spune textul'); t=time.time(); fraza=lambda s:' '.join(w.lower() if f=='mare' else w for w,f in s['brut']); TX=[(lambda x:x[0].upper()+x[1:])(fraza(s)) for s in S]; vechi=json.load(open('.lucru/replici.json')) if os.path.exists('.lucru/replici.json') else {}
R={'voce':'F4','viteza':1.0,'text':TX}
if vechi!=R or not os.path.exists('.lucru/voce.json'):
    json.dump(R,open('.lucru/replici.json','w'),ensure_ascii=False)
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda k:ruleaza(C['voce'],f'{U}/voce.py','spune','.lucru/replici.json',k,OMP_NUM_THREADS='1'),range(4)))
    ruleaza(C['py'],f'{U}/voce.py','asculta','.lucru/replici.json')
V=json.load(open('.lucru/voce.json')); spune(f'    {sum(v["dur"] for v in V):.1f} s de voce, {time.time()-t:.0f} s'.replace('.',','))
# ---- scenele se așază pe ritm: fiecare tăietură cade pe jumătate de bătaie
intra=[.24,.1,.08,.12]; nev=[math.ceil((i+v['dur']+.06)/PAS-1e-6)*PAS for i,v in zip(intra,V)]; nev=[max(a,b) for a,b in zip(nev,(2.0,2.0,2.4,2.8))]; lib=round((DUR-sum(nev))/PAS)
if lib<0: sys.exit(f'textul e prea lung cu {-lib*PAS:.1f} secunde; scurtează propoziția {1+max(range(4),key=lambda k:V[k]["dur"])}')
for k in ([0,1,3,2]*9)[:lib]: nev[k]+=PAS
# ---- decupajul și lumina
import json as J
cine=[F[s['clip']-1] for s in S]
for s,c,d in zip(S,cine,nev): lung=float(ruleaza('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',c)); s['de']=round(max(0,min(s['de'],lung-d*VIT[s['fel']]-.2)),2)      # filmarea trebuie să ajungă până la capătul scenei
semn=[[c,s['de'],round(d,2),VIT[s['fel']]] for c,s,d in zip(cine,S,nev)]; stiu=J.load(open('.lucru/semn.json')) if os.path.exists('.lucru/semn.json') else []; fac=[k for k in range(4) if k>=len(stiu) or stiu[k]!=semn[k]]
if fac:
    spune('2/5 Decupez omul din fiecare cadru'); t=time.time()
    for k in fac: shutil.rmtree(f'.lucru/brut/s{k}',ignore_errors=True); shutil.rmtree(f'.lucru/om/s{k}',ignore_errors=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda k:ruleaza(C['py'],f'{U}/decupeaza.py',cine[k],S[k]['de'],nev[k]+.1,f's{k}',VIT[S[k]['fel']],OMP_NUM_THREADS='1'),fac))
    tot=sum(len(glob.glob(f'.lucru/brut/s{k}/*.jpg')) for k in fac); spune(f'    {tot} cadre, {time.time()-t:.0f} s'); spune('3/5 Șterg siglele, schimb lumina'); t=time.time()
    ruleaza(C['py'],f'{U}/masoara.py',J.dumps([[f's{k}',S[k]['fel'],CULORI[k]['cul']] for k in range(4)]))
    for k in fac: ruleaza(C['py'],f'{U}/om.py',f's{k}','.lucru/masuri.json',OMP_NUM_THREADS='1')
    J.dump(semn,open('.lucru/semn.json','w')); spune(f'    {tot} cadre, {time.time()-t:.0f} s')
ms=J.load(open('.lucru/masuri.json'))
# ---- filmul
t0=0; sc=[]
for k,(s,v,d) in enumerate(zip(S,V,nev)):
    m=ms[f's{k}']; c=[]; cap=m['cap']; W=v['cuv']
    for (w,f),(_,tw) in zip(s['brut'],W):
        w=w.rstrip('.,') if f=='mare' else w      # semnul întrebării rămâne lângă cuvântul uriaș
        if f=='mare' and c and c[-1]['stil']=='mare': c[-1]['x']+=' '+w
        else: c.append(dict(t=round(intra[k]+tw,3),x=w,stil=f))
    gros=next(q for q in c if q['stil']=='mare'); cur=[q for q in c if q['stil']=='cursiv']; x=dict(id=f's{k}',fel=s['fel'],t0=round(t0,3),t1=round(t0+d,3),**CULORI[k],de=0,fps=m['fps'],cadre=m['cadre'],om=dict(h=m['h'],dx=0,sus=m['sus']),cuv=c,repede=[[0,.14,4],[gros['t']-.07,gros['t']+.17,8],[gros['t']+.17,gros['t']+.3,3]])
    if s['fel']=='litere': x.update(cap=cap,asez=dict(mic=dict(x=62,al='st',k=1.42),cursiv=dict(x=540,y=1590)))
    if s['fel']=='inel': x.update(jos=1330,gradient=[1560,1900,.8],asez=dict(mic=dict(x=540,y=452,k=1.75),cursiv=dict(x=540,y=1640,k=.8)),repede=[[0,.14,4],[gros['t']-.2,gros['t']+.16,8],[gros['t']+.16,gros['t']+.36,3]])
    if s['fel']=='poze':
        blit=round(max(gros['t']+.5,(cur[0]['t'] if cur else d*.55)-.42),3); x.update(cap=cap,blit=blit,aparat=[370,cap+320],gradient=[1220,1640,.9],asez=dict(mic=dict(x=62,al='st',k=1.42,cul='#5E1D00'),cursiv=dict(x=540,y=1590)),poze=[dict(scena=0,t=round(sc[0]['t1']-sc[0]['t0']-.25,3),x=206,y=1106,z=2.6,s=.8,r=.17),dict(scena=1,t=round(sc[1]['t1']-sc[1]['t0']-.35,3),x=880,y=1090,z=2.2,s=.79,r=-.15),dict(scena=3,t=0,x=540,y=1146,z=3.7,s=.69,r=.035)]); x['repede']+=[[blit,blit+.55,5],[d-.62,d-.4,6],[d-.4,d,12]]
    if s['fel']=='buton':
        tb=round(min(max(q['t'] for q in c)+.12,d-1.25),3); x.update(cap=cap,lat=9.7,gradient=[1190,1660,.95],asez=dict(mic=dict(x=62,al='st',k=1.42),cursiv=dict(x=540,y=1478,k=.76),buton=1590),buton=dict(t=tb,apas=round(min(tb+.62,d-.6),3),text=B[0],dupa=B[1]))
    sc.append(x); t0+=d
J.dump(dict(dur=DUR,scene=sc),open('.lucru/film.json','w'),ensure_ascii=False,indent=0)
spune('4/5 Desenez literele 3D în jurul omului'); shutil.rmtree('.lucru/iesire',ignore_errors=True); t=time.time(); r=subprocess.run(['node',f'{U}/randeaza.cjs'])
if r.returncode: sys.exit('Eroare la desenare')
spune('5/5 Muzica, efectele și fișierul final'); ruleaza('python3',f'{U}/sunet.py'); ruleaza('ffmpeg','-y','-v','error','-framerate','30','-i','.lucru/iesire/%05d.jpg','-i','.lucru/reclama.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','reclama.mp4')
T=[]
for x in sc: a,b=x['t0'],x['t1']; g_=next(q for q in x['cuv'] if q['stil']=='mare')['t']; T+=[a+min(g_+.45,b-a-.6),b-(.66 if x['fel']=='poze' else .12)]
fl='+'.join(f'eq(n\\,{round(t*30)})' for t in T); ruleaza('ffmpeg','-y','-v','error','-i','reclama.mp4','-vf',f"select='{fl}',scale=324:-1,tile=8x1:padding=4",'-fps_mode','vfr','-frames:v','1','verificare.jpg')
for v,s in zip(V,TX):
    if v['sigur']<.8: spune(f'Atenție: vocea se aude „{v["auzit"]}” în loc de „{s}”')
spune(f'Gata în {(time.time()-T0)/60:.1f} minute: reclama.mp4, verificare.jpg'.replace('.',',',1))
