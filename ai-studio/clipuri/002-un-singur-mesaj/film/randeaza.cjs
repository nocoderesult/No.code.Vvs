// node randeaza.cjs DOSAR_IESIRE pagini [de la, până la]: fiecare cadru al filmului; pe zborurile camerei, 5 poziții pe cadru (neclaritate de mișcare)
const {chromium}=require('playwright'),srv=require('./server.cjs'),fs=require('fs');
(async()=>{const [,,out,pg,a0,b0]=process.argv,FPS=30,s=await srv(),b=await chromium.launch();fs.mkdirSync(out,{recursive:true});const P=+pg;let dur=0,gata=0;const T0=Date.now();
const pagina=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.log('EROARE',e.stack.slice(0,400));process.exit(1)});await p.goto(`http://127.0.0.1:${s.port}/f/film.html`);dur=await p.evaluate(()=>window.gata);return p};
const L=await Promise.all(Array.from({length:P},pagina)),N=Math.round(dur*FPS),A=+(a0||0),B=Math.min(N,+(b0||N));
await Promise.all(L.map(async(p,i)=>{const a=A+Math.floor((B-A)*i/P),z=A+Math.floor((B-A)*(i+1)/P);for(let n=a;n<z;n++){const v=await p.evaluate(t=>window.viteza(t),n/FPS),K=v>14?Math.min(18,Math.max(5,Math.ceil(v/14))):1;for(let k=0;k<K;k++){await p.evaluate(t=>window.seek(t),(n+k*.55/K)/FPS);await p.screenshot({path:`${out}/${String(n+1).padStart(5,'0')}${K>1?'_'+String(k).padStart(2,'0'):''}.jpg`,type:'jpeg',quality:96})}
gata++;if(gata%100===0)console.log(gata,'din',B-A,Math.round((Date.now()-T0)/1000)+' s')}}));
console.log('GATA',B-A,'cadre din',N,Math.round((Date.now()-T0)/1000)+' s');await b.close();s.close()})();
