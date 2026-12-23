"""Pentru vederea desfăcută: omul decupat, dar cu lumina din filmare, și peretele gol din filmare, așezate exact ca în reclamă.  (se rulează din dosarul magazinului)"""
import sys,os,json,cv2,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,'unelte'); from masca import masca; from om import sigle,LAT,prelungeste,SUS,JOS
cv2.setNumThreads(1); F=json.load(open('.lucru/film.json')); s=F['scene'][0]; m=json.load(open('.lucru/masuri.json'))[s['id']]; O='.lucru/strat'; u0=min(next(c['t'] for c in s['cuv'] if c['stil']=='mare')+.48,s['t1']-s['t0']-29/30-.02); U=[u0+i/30 for i in range(29)];      # după ce au aterizat toate literele
f=lambda u:min(s['cadre'],max(1,round((s['de']+u)*s['fps'])+1))
def un(k):
    p=f'.lucru/brut/{s["id"]}/{k:04d}'; I=cv2.imread(p+'.jpg').astype(np.float32); M=cv2.imread(p+'.png',0); a,C,B=masca(I,M); C,a=prelungeste(sigle(C,a),a); B=np.asarray(B,np.float32)*np.ones((I.shape[0],I.shape[1],3),np.float32); B=np.pad(B,((SUS,JOS),(0,0),(0,0)),mode='edge'); h,w=a.shape; e=m['sc']; cx=m['urma'][k-1] if 'urma' in m else m['cx']; T=np.float32([[e,0,LAT/2-cx*e],[0,e,0]]); H=int(round(h*e))-1
    q=cv2.warpAffine(np.dstack([C/255*a[...,None],a]).astype(np.float32),T,(LAT,H),flags=cv2.INTER_CUBIC if e>1 else cv2.INTER_AREA); al=np.clip(q[...,3:],0,1); c=np.where(al<.004,0,np.clip(q[...,:3]/np.maximum(al,1e-3),0,1)); Image.fromarray((np.dstack([c[...,::-1],al])*255+.5).astype(np.uint8)).save(f'{O}/brut/{k:04d}.webp','WEBP',quality=92,method=1)
    if k==f(U[0]):
        b=cv2.warpAffine(B,T,(LAT,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); x0=(LAT-1080)//2; b=b[:,x0:x0+1080]; z=np.zeros((1920,1080,3),np.float32); y=1920-H-int(round(m.get('sus',0))); z[max(0,y):y+H]=b[max(0,-y):][:1920-max(0,y)]; z[:max(0,y)]=b[:3].mean(0) if y>0 else 0; z[y+H:]=b[-3:].mean(0) if y+H<1920 else 0; print('perete',z.min(),z.max(),y,H); cv2.imwrite(f'{O}/perete.jpg',cv2.GaussianBlur(z,(0,0),12),[1,95])
if __name__=='__main__':
    os.makedirs(f'{O}/brut',exist_ok=True); K=sorted({f(u) for u in U}); 
    with ProcessPoolExecutor(4) as ex: list(ex.map(un,K))
    json.dump(dict(u=U,f=[f(u) for u in U]),open(f'{O}/strat.json','w')); print(len(K),'cadre brute')
