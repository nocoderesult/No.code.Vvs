"""Înregistrarea terminalului → rec.log (fără antetul lui „script”) și rec.json (când a apărut fiecare bucată de text).
   inregistrare.py NUME                                  arată momentele importante
   inregistrare.py NUME '[[t film, t înregistrare],…]'   scrie și tabelul de viteze"""
import sys,json,os
D=os.path.dirname(os.path.abspath(__file__)); L=f'{D}/luari/{sys.argv[1]}'
b=open(L+'.log','rb').read(); b=b[b.index(b'\n')+1:]; t=o=0; T=[]; O=[]
for l in open(L+'.tim'):
    d,k=l.split(); t+=float(d); o+=int(k); T.append(round(t,3)); O.append(o)
O=[min(x,len(b)) for x in O]; st=float(open(L+'.start').read()); ta=[float(x)-st for x in open(L+'.taste')]
def cand(s,de=0):
    i=b.find(s.encode(),de); return None if i<0 else T[next((k for k,x in enumerate(O) if x>i),-1)]
print(f'{T[-1]:.1f} s, {len(b)} octeți; prima literă scrisă la {ta[0]:.2f}, ultima la {ta[-2]:.2f}, Enter la {ta[-1]:.2f} (ceas de la pornire)')
for s in ('❯','Skill(','vezi.py','cadre.jpg','Wrote','monteaza.py','1/5','2/5','3/5','4/5','5/5','Gata','verificare.jpg','Baked','Cooked','Brewed','Worked','Crunched','Churned','Sautéed','Cogitated'):
    a=cand(s); a is None or print(f'  {s:16s}{a:8.2f}')
if len(sys.argv)>2:
    K=json.loads(sys.argv[2]); open(f'{D}/rec.log','wb').write(b[:O[-1]]); json.dump({'t':T,'o':O,'k':K},open(f'{D}/rec.json','w'))
    def film(r):                                            # din secunda înregistrării în secunda filmului, pe bucata în care se scrie mesajul
        for (a0,r0),(a1,r1) in zip(K,K[1:]):
            if r0<=r<=r1 and r1-r0<8: return round(a0+(a1-a0)*(r-r0)/(r1-r0),3)
    json.dump({'taste':[film(x) for x in ta[:-1]],'enter':film(ta[-1])},open(f'{D}/taste.json','w')); print('scris rec.log, rec.json, taste.json')
