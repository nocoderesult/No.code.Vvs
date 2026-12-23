// node poza.cjs /f/film.html iesire.jpg coloane latime t1,t2,…
const {chromium}=require('playwright'),srv=require('./server.cjs'),fs=require('fs'),{execFileSync}=require('child_process');
(async()=>{const [,,pag,out,col,lat,ts]=process.argv,s=await srv(),b=await chromium.launch(),L=ts.split(',').map(Number),d=fs.mkdtempSync(require('path').join(require('os').tmpdir(),'poza-'));const T0=Date.now();let k=0;
const un=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('EROARE',e.stack.slice(0,500)));p.on('console',m=>m.type()==='error'&&!/404/.test(m.text())&&console.log('consolă',m.text().slice(0,200)));await p.goto(`http://127.0.0.1:${s.port}${pag}`);await p.evaluate(()=>window.gata);for(;;){const i=k++;if(i>=L.length)break;await p.evaluate(t=>window.seek(t),L[i]);await p.screenshot({path:`${d}/${String(i).padStart(3,'0')}.jpg`,type:'jpeg',quality:93})}};
await Promise.all([un(),un()]);console.log('ms/cadru',Math.round((Date.now()-T0)/L.length));await b.close();s.close();
execFileSync('python3',['-I','-c',`
import sys,glob
from PIL import Image,ImageDraw
d,o,c,w,ts=sys.argv[1:6];c=int(c);w=int(w);h=round(w*16/9);F=sorted(glob.glob(d+'/*.jpg'));T=ts.split(',')
S=Image.new('RGB',(c*(w+4),((len(F)+c-1)//c)*(h+4)),(60,60,60))
for k,f in enumerate(F):
    im=Image.open(f).resize((w,h),Image.LANCZOS);ImageDraw.Draw(im).text((6,4),T[k],fill=(0,255,120));S.paste(im,((k%c)*(w+4),(k//c)*(h+4)))
S.save(o,quality=88);print(S.size)`,d,out,col,lat,ts],{stdio:'inherit'});fs.rmSync(d,{recursive:true})})();
