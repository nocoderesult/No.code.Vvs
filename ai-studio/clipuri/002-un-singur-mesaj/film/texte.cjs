// Textele și schimbările filmului, pentru ai-studio/verifica.py:  node texte.cjs IESIRE.json
const {chromium}=require('playwright'),srv=require('./server.cjs'),fs=require('fs'),path=require('path');
(async()=>{const s=await srv(),b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto(`http://127.0.0.1:${s.port}/f/film.html`);await p.evaluate(()=>window.gata);
const C=await p.evaluate(()=>{const x=document.querySelector('#cap').getContext('2d'),S={mic:['600','Geist',-.022,.74],mare:['400','Anton',.004,.9],cursiv:['italic 400','Cursiv',-.018,.72]};return CAP.map(c=>{const [g,f,sp,h]=S[c.stil];x.font=`${g} ${c.m}px ${f}`;x.letterSpacing=`${sp*c.m}px`;const w=x.measureText(c.x).width,X=c.al==='st'?c.X:(c.X||540)-w/2;return {a:c.t,b:c.b,s:c.x,x0:X,x1:X+w,y0:c.Y-c.m*h,y1:c.Y+c.m*(/[țșȚȘ,jpg]/.test(c.x)?.2:.02),stil:c.stil}})});await b.close();s.close();
const L=process.env.LUCRU||path.resolve(__dirname,'../magazin/.lucru'),V=JSON.parse(fs.readFileSync(__dirname+'/.lucru/voce.json')),js=fs.readFileSync(__dirname+'/film.js','utf8'),V0=JSON.parse(js.match(/V0 = window\.V0 = (\[[^\]]+\])/)[1].replace(/([\[ ,])\./g,'$10.')),cu=(k,i)=>V0[k]+V[k].cuv[i][1],F=JSON.parse(fs.readFileSync(L+'/film.json')),f=t=>Math.round(t*30),T=[],J=[];
const pune=(a,b,t,y0,y1,w,q)=>T.push([f(a),f(b),t,Math.round(y0),Math.round(y1),Math.round(w),q]);
// titlul: bula și „Montat de CLAUDE dintr-un singur mesaj” stau împreună, ca în formatul ales
for(const s of ['Aș posta,','dar nu știu','să montez.'])pune(-.45,2.62,s,298,391,724,'titlu');for(const s of ['Montat de CLAUDE','dintr-un singur mesaj'])pune(-.45,2.62,s,408,826,900,'titlu');
pune(cu(1,1)-.06,3.98,'SUTE',585,1130,960,'p1');
const pr=c=>c.a<5.5?'p1':c.a<8?'p2':c.a<12.5?'lista':'final';
// cuvintele mici ale unui rând vin pe voce: se citesc câte trei
const R={};for(const c of C){if(c.stil==='mic'){const k=`${c.b}|${c.y0}`;(R[k]=R[k]||[]).push(c)}else pune(c.a,c.b,c.s,c.y0,c.y1,c.x1-c.x0,pr(c))}
for(const k in R)for(let i=0;i<R[k].length;i+=3){const g=R[k].slice(i,i+3);pune(g[0].a,g[0].b,g.map(c=>c.s).join(' '),Math.min(...g.map(c=>c.y0)),Math.max(...g.map(c=>c.y1)),g.at(-1).x1-g[0].x0,pr(g[0]))}
[['TEXTUL',3],['VOCEA',4],['LUMINA',5],['MUZICA',6]].forEach(([w,k],i)=>pune(cu(k,0),i<3?cu(k+1,0)-.05:cu(7,0)-.05,w,1435,1632,620,'lista'));
// reclama e arătată cum a ieșit; locurile textelor ei: [sus, jos, lățime], măsurate de locuri.cjs
const LOC=JSON.parse(fs.readFileSync(L+'/locuri.json')),S2=F.scene[2];
F.scene.forEach((q,n)=>{const a=12.8+q.t0,z=12.8+q.t1;for(const st of ['mic','mare','cursiv']){const g=q.cuv.filter(c=>c.stil===st);if(g.length)pune(a+g[0].t,z,g.map(c=>c.x).join(' '),...LOC[n][st],'ad'+n)}if(q.buton)pune(a+q.buton.t,z,q.buton.dupa,1524,1656,560,'ad'+n);J.push(f(a),f(a)+1);if(q.blit)J.push([f(a+q.blit)-1,f(a+q.blit)+20]);if(q.fel==='poze')J.push([f(z)-14,f(z)+2])});
J.push([f(2.55),f(3.5)],[f(3.9),f(4.1)],[f(cu(1,9))-1,f(cu(1,9))+8],[f(5.45),f(6.1)],[f(7.7),f(8.1)],[f(8.5),f(9.3)],[f(cu(5,0)),f(cu(5,0))+20],[f(12.35),f(13.1)],[f(22.35),f(23.1)],[f(24.55),f(24.65)],[f(25)-2,f(25)+1],f(F.scene[1].t0-1.5),f(12),[f(22.8+S2.blit),f(22.8+S2.blit)+3]); // tăietura din cardul mic, bătaia, blițul din card
fs.writeFileSync(process.argv[2],JSON.stringify({cadre:768,texte:T,schimbari:J,titlu:[290,830],blitz:[264,384,f(12.8+S2.t0+S2.blit)],
ingaduite:{'MIȘCARE?':'în reclama arătată: 1000 px, la 40 px de margine','HAINE DE SPORT':'în reclama arătată: inelul trece voit prin margini, partea din față se citește întreagă','Hainele':'în reclama arătată: începe la y 261','Tot amâni să faci':'în reclama arătată: patru cuvinte scurte, care vin unul câte unul, pe voce','ajung luni.':'în reclama arătată: coada literelor coboară cu 4 px sub linie','Te așteptăm':'în reclama arătată: butonul coboară cu 21 px sub linie'}}));console.log(T.length,'texte');})();
