// „Cum am făcut-o”, 27 s, 30 de cadre pe secundă, 15 cadre pe bătaie. Totul e funcție de cadru: seek(n)
const N=810,$=(h,p)=>{const d=document.createElement('div');d.innerHTML=h;const e=d.firstElementChild;p.appendChild(e);return e},lume=document.getElementById('lume'),sus=document.getElementById('sus');
const cl=(x,a=0,b=1)=>Math.min(Math.max(x,a),b),mix=(a,b,k)=>a+(b-a)*k,S=(n,a,b)=>{const x=cl((n-a)/(b-a));return x*x*x*(x*(6*x-15)+10)},ies=(n,a,d=14,p=4)=>1-Math.pow(1-cl((n-a)/d),p);
const arc=(n,a,z=.74,w=.42)=>{const t=n-a;if(t<=0)return 0;const d=w*Math.sqrt(1-z*z);return 1-Math.exp(-z*w*t)*(Math.cos(d*t)+z*w/d*Math.sin(d*t))};   // arc cu o singură trecere mică
const R=(e,x,y,w,h)=>{e.style.left=x+'px';e.style.top=y+'px';e.style.width=w+'px';e.style.height=h+'px'},ar=(e,o)=>{e.style.opacity=o;e.style.visibility=o>0.002?'visible':'hidden'};
const SC=[[0,90],[90,180],[180,225],[225,270],[270,315],[315,360],[360,450],[450,540],[540,630],[630,750]],TX=[['59 lei.',0,88],['Parfum artizanal.',118,176],['Franța',182,225],['20%',232,270],['14–21 de zile.',272,360],['Loturi mici.',362,404],['Manual',406,450],['Scrie pe sticlă.',451,502],['59 lei · 99 lei',540,628],['Nu se poartă.',632,680],['labnoir.ro',700,750]];
const IM={};const img=async s=>{if(!IM[s]){const i=new Image();i.src=s;await i.decode();IM[s]=i}return IM[s]};
let U,OS;const V={};
// ---------- piesele
V.tapet=$('<div class="ab full" style="overflow:hidden"><img src="a/tapet.jpg" class="full"><div class="full" style="background:radial-gradient(90% 60% at 50% 42%,rgba(255,196,80,.0),rgba(60,26,4,.62) 100%),linear-gradient(rgba(70,30,4,.55),rgba(70,30,4,0) 30%)"></div></div>',document.getElementById('sc'));lume.before(V.tapet);
const bara=(t)=>`<div class="bar"><i></i><i></i><i></i><b>${t}</b></div>`;
// editorul
V.ed=$(`<div class="w" style="left:36px;top:330px;width:1008px;height:1430px;background:#14100b">${bara('Lab Noir')}</div>`,lume);
V.media=$('<div class="pan" style="left:18px;top:80px;width:262px;height:690px"></div>',V.ed);V.insp=$('<div class="pan" style="left:728px;top:80px;width:262px;height:690px"></div>',V.ed);
V.viz=$('<div class="pan" style="left:298px;top:80px;width:412px;height:690px;background:#000"><canvas width="824" height="1380" style="width:412px;height:690px"></canvas></div>',V.ed);
V.tl=$('<div class="pan" style="left:18px;top:788px;width:972px;height:540px"><canvas width="1944" height="1080" style="width:972px;height:540px"></canvas></div>',V.ed);
V.cu=$('<div class="ab" style="left:0;top:0;width:1008px;height:1430px"><canvas width="2016" height="2860" style="width:1008px;height:1430px"></canvas></div>',V.ed);
V.tab=$('<div class="ab" style="left:0;top:1342px;width:1008px;height:88px"></div>',V.ed);
['Montaj','Culoare','Sunet','Export'].forEach((t,i)=>{V['tab'+i]=$(`<div style="left:${120+i*200}px;top:22px;width:168px;height:46px;text-align:center;font-size:26px;font-weight:560;line-height:46px;border-radius:12px">${t}</div>`,V.tab)});
// miniaturile din stânga: prima imagine din fiecare scenă
SC.forEach((s,i)=>{const e=$('<div class="ab" style="overflow:hidden;border-radius:8px"><img class="ab"></div>',V.media);R(e,16+(i%2)*120,16+Math.floor(i/2)*133,110,124);const m=e.firstChild;m.src=`a/ad/${String(s[0]+Math.floor((s[1]-s[0])*.6)).padStart(4,'0')}.jpg`;m.style.cssText='position:absolute;width:110px;top:-40px'});
['Scară','Rotire','Lumină','Viteză','Volum'].forEach((t,i)=>{V['g'+i]=$(`<div class="ab" style="left:20px;top:${28+i*128}px;width:222px;height:90px"><div class="et">${t}</div><div style="left:0;top:50px;width:222px;height:7px;border-radius:9px;background:#3a3125"></div><div class="k" style="left:0;top:50px;height:7px;border-radius:9px;background:#f0b545"></div><div class="p" style="top:40px;width:27px;height:27px;border-radius:50%;background:#fbf3df;box-shadow:0 3px 8px rgba(0,0,0,.5)"></div></div>`,V.insp)});
// sticla pe tot ecranul și ferestrele cu raze X
V.baza=$('<div class="ab full" style="overflow:hidden;border-radius:0"><img class="full" src="a/s6.png"><div class="full" style="background:#0b0703"></div></div>',lume);
const FE=[['Forma',0,[150,520,440,420],[620,700,430,560]],['Lutul',1,[560,600,400,400]],['Sticla',2,[96,900,440,430]],['Parfumul',3,[540,960,450,400]],['Eticheta',4,[236,1270,560,410]]];
FE.forEach((f,i)=>{V['f'+i]=$(`<div class="w">${bara(f[0])}<img class="full" src="a/s${f[1]}.png"></div>`,lume)});
V.cur=$('<svg id="cur" viewBox="0 0 24 24"><path d="M5 2.5v16.2l4.1-3.8 2.7 6.3 2.9-1.2-2.7-6.2h5.7z" fill="#111" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg>',lume);
// titlurile: fiecare cuvânt urcă din spatele rândului
const TT=[['Sticla asta\n<i>nu e filmată.</i>',150,150,-40,196],['Montată <i>pe ritm.</i>',160,142,236,312],['Colorată <i>ca parfumul.</i>',168,124,424,502],['750 <i>de cadre.</i>',160,150,548,618],['Făcut pentru\n<i>Lab Noir.</i>',170,150,735,9999]];
TT.forEach((t,i)=>{V['t'+i]=$(`<div class="t" style="top:${t[1]}px;font-size:${t[2]}px">${t[0].split('\n').map(r=>{let it=false;return '<div>'+r.split(' ').map(c=>{if(c.includes('<i>'))it=true;const x=c.replace(/<\/?i>/g,'');const o=`<span><u${it?' style="font-style:italic"':''}>${x}</u></span>`;if(c.includes('</i>'))it=false;return o}).join(' ')+'</div>'}).join('')}</div>`,sus)});
// ---------- desenele
function linie(g,n){ // pistele adevărate: scenele, textele, muzica, efectele
  const k0=2,W=972;g.setTransform(k0,0,0,k0,0,0);g.clearRect(0,0,W,540);
  const z=S(n,318,345),px=mix(1.19,4.6,z),ph=redare(n),x0=mix(40,W*.5-ph*px,z),X=f=>x0+f*px;
  g.fillStyle='#2a231a';g.fillRect(0,0,W,46);g.font='500 19px Int';for(let s=0;s<=25;s+=z>.5?1:5){const x=X(s*30);g.fillStyle='#8d8068';g.fillText('0:'+String(s).padStart(2,'0'),x+7,30);g.fillRect(x,24,1.5,22)}
  const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,Math.max(w,1),h,r)};
  TX.forEach((t,i)=>{const a=ies(n,246+i*4,12);if(!a)return;const x=X(t[1])+1,w=(t[2]-t[1])*px-3;g.save();g.globalAlpha=a;g.translate(0,(1-a)*-40);rr(x,60,w,54,9);g.fillStyle='#e9dcc0';g.fill();g.clip();g.fillStyle='#2a1a06';g.font='600 21px Int';if(w>70)g.fillText(t[0],Math.max(x+12,12),94);g.restore()});
  SC.forEach((s,i)=>{const a=arc(n,240+i*7.5,.7,.5);if(a<=0)return;const x=X(s[0])+1,w=(s[1]-s[0])*px-3,y=126-(1-a)*190,h=170;if(x>W||x+w<0)return;g.save();g.globalAlpha=cl(a*2);rr(x,y,w,h,10);g.clip();const tw=h*.5625;for(let q=0;q*tw<w;q++){if(x+q*tw>W||x+q*tw+tw<0)continue;const f=Math.min(Math.floor(s[0]+(q*tw+tw/2)/px),s[1]-1);g.drawImage(IM['a/foaie.jpg'],(f%25)*72,Math.floor(f/25)*128,72,128,x+q*tw,y,tw+1,h)}
    g.fillStyle='rgba(20,12,4,.0)';g.restore();rr(x,y,w,h,10);g.lineWidth=2.5;g.strokeStyle=ph>=s[0]&&ph<s[1]&&n>300?'#ffc454':'rgba(255,240,210,.28)';g.stroke()});
  [['muzica',308,120,'#c9781b','#3a230c'],['efecte',438,84,'#d9cba8','#332b1e']].forEach(([c,y,h,cu,fo],j)=>{const a=S(n,262+j*14,300+j*14);if(!a)return;const x=X(0),w=750*px*a;rr(x,y,w,h,10);g.fillStyle=fo;g.fill();g.save();g.clip();g.fillStyle=cu;const e=U[c],st=3;for(let q=Math.max(0,-x);q<w&&x+q<W;q+=st*1.6){const i=Math.floor(q/px*5),v=Math.max(e[i]||0,e[i+1]||0,e[i+2]||0),hh=Math.max(3,v*(h-14));g.fillRect(x+q,y+h/2-hh/2,st,hh)}g.restore()});
  if(n>296){const x=X(ph);g.fillStyle='#ff5a3c';g.fillRect(x-1.5,0,3,540);g.beginPath();g.moveTo(x-15,0);g.lineTo(x+15,0);g.lineTo(x+15,18);g.lineTo(x,34);g.lineTo(x-15,18);g.fill()}
}
const redare=n=>n<300?0:n<424?(n<315?0:(n-315)*1.0):120;       // capul de redare merge în timp real
const nod=[['Lumină',96,1010],['Contrast',330,930],['Auriu',564,1010],['Strălucire',790,920]];
function culoare(g,n){
  g.setTransform(2,0,0,2,0,0);g.clearRect(0,0,1008,1430);const rr=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r)};
  // nodurile, legate pe rând
  nod.forEach((q,i)=>{if(i){const p=nod[i-1],k=S(n,436+i*15-6,436+i*15+6);if(k){const a=[p[1]+150,p[2]+46],b=[q[1]-0,q[2]+46],m=60;g.lineWidth=5;g.strokeStyle='#ffc454';g.beginPath();for(let u=0;u<=k+1e-6;u+=.02){const v=1-u,x=v*v*v*a[0]+3*v*v*u*(a[0]+m)+3*v*u*u*(b[0]-m)+u*u*u*b[0],y=v*v*v*a[1]+3*v*v*u*a[1]+3*v*u*u*b[1]+u*u*u*b[1];u?g.lineTo(x,y):g.moveTo(x,y)}g.stroke()}}});
  nod.forEach((q,i)=>{const a=arc(n,430+i*15,.66,.5);if(a<=0)return;g.save();g.translate(q[1]+75,q[2]+46);g.scale(a,a);rr(-75,-46,150,92,16);g.fillStyle='#2b2318';g.fill();g.lineWidth=3;g.strokeStyle=n<445+i*15?'#ffc454':'rgba(255,240,210,.3)';g.stroke();g.fillStyle='#fbf3df';g.font='560 25px Int';g.textAlign='center';g.fillText(q[0],0,9);[-75,75].forEach(x=>{g.beginPath();g.arc(x,0,8,0,7);g.fillStyle='#ffc454';g.fill()});g.restore()});
  g.textAlign='left';
  const q=S(n,470,505),a0=ies(n,424,16);g.globalAlpha=a0;[[18,'Osciloscop'],[764,'Curbă']].forEach(([x,t])=>{rr(x,80,226,810,12);g.fillStyle='#1d1811';g.fill();g.fillStyle='#b9ab90';g.font='500 23px Int';g.fillText(t,x+18,118)});
  for(let l=0;l<=4;l++){g.fillStyle='rgba(255,240,210,.12)';g.fillRect(34,150+l*172,194,1.5)}
  for(let c=0;c<60;c++)for(let l=0;l<48;l++){const v=OS.brut[c][l]*(1-q)+OS.gata[c][l]*q;if(v<.6)continue;g.globalAlpha=a0*cl(.16+v/26);g.fillStyle='#ffc866';g.fillRect(34+c*3.24,150+688*(1-(l+1)/48),2.7,12)}
  g.globalAlpha=a0;for(let l=0;l<=4;l++){g.fillStyle='rgba(255,240,210,.12)';g.fillRect(780+l*48.5,150,1.5,688);g.fillRect(780,150+l*172,194,1.5)}
  g.lineWidth=5;g.strokeStyle='#ffc454';g.beginPath();const cb=x=>mix(.07+.8*x,x*x*(3-2*x)*.72+x*.28,q);for(let u=0;u<=1.001;u+=.02)g.lineTo(780+194*u,838-688*cb(u));g.stroke();[.25,.5,.75].forEach(u=>{g.beginPath();g.arc(780+194*u,838-688*cb(u),11,0,7);g.fillStyle='#fbf3df';g.fill()});g.globalAlpha=1;
  // roțile de culoare
  [['Umbre',170,.35,-2.2],['Mijloc',504,.5,-.75],['Lumini',838,.42,-.95]].forEach(([t,x,d,u],i)=>{const a=ies(n,428+i*5,16),y=1190+(1-a)*60;g.globalAlpha=a;const r=96,c=g.createConicGradient(0,x,y);['#e0563f','#e6b53c','#79b557','#48a6a8','#5572c8','#b257b0','#e0563f'].forEach((k,j)=>c.addColorStop(j/6,k));g.beginPath();g.arc(x,y,r,0,7);g.arc(x,y,r-13,0,7,true);g.fillStyle=c;g.fill();const f=g.createRadialGradient(x,y,0,x,y,r);f.addColorStop(0,'#3a3024');f.addColorStop(1,'#1c1710');g.beginPath();g.arc(x,y,r-15,0,7);g.fillStyle=f;g.fill();const k=arc(n,460+i*8,.6,.3),px=x+Math.cos(u)*d*r*k,py=y+Math.sin(u)*d*r*k;g.strokeStyle='rgba(255,243,223,.35)';g.lineWidth=2;g.beginPath();g.moveTo(x-r+22,y);g.lineTo(x+r-22,y);g.moveTo(x,y-r+22);g.lineTo(x,y+r-22);g.stroke();g.beginPath();g.arc(px,py,14,0,7);g.fillStyle='#fbf3df';g.fill();g.lineWidth=4;g.strokeStyle='#14100b';g.stroke();g.globalAlpha=1});
}
V.zid=$('<canvas class="full" width="1080" height="1920"></canvas>',lume);V.gata=$(`<div class="w" style="z-index:30">${bara('Lab Noir. Reclama')}<img class="full"></div>`,lume);V.semn=$('<div style="position:absolute;left:0;width:1080px;top:1768px;text-align:center;font:560 38px Int;letter-spacing:-.4px;color:#fbf3df">S&amp;T Advertising</div>',sus);V.zid.style.zIndex=25;
async function perete(g,n){ // toate cele 750 de cadre; de aproape sunt cadre, de departe se vede sticla
  const u=S(n,536,612),z=Math.exp(mix(Math.log(10.4),0,u)),cw=43.2,ch=64,fx=12.5*cw,fy=mix(14.5,15,u)*ch,X=c=>540+(c*cw-fx)*z,Y=r=>mix(1130,960,u)+(r*ch-fy)*z;g.globalCompositeOperation='source-over';g.globalAlpha=1;g.fillStyle='#0d0a06';g.fillRect(0,0,1080,1920);const M=IM['a/foaie.jpg'],gap=mix(1.6,.0,S(n,585,612))*z,rot=[];
  for(let r=0;r<30;r++)for(let c=0;c<25;c++){const x=X(c),y=Y(r),w=cw*z,h=ch*z;if(x>1080||y>1920||x+w<0||y+h<0)continue;rot.push([r*25+c,x,y,w,h])}
  for(const[i,x,y,w,h]of rot){const a=x+gap,b=y+gap,W=w-2*gap,H=h-2*gap;if(rot.length<70){const I=await img(`a/ad/${String(i).padStart(4,'0')}.jpg`);g.drawImage(I,0,160,1080,1600,a,b,W,H)}else g.drawImage(M,(i%25)*72,Math.floor(i/25)*128+11,72,106.7,a,b,W,H)}
  const k=S(n,572,628);if(k){const T=await img('a/ad/0092.jpg');const ox=X(0),oy=Y(0),ow=25*cw*z,oh=30*ch*z;g.globalAlpha=k;g.globalCompositeOperation='multiply';g.drawImage(T,ox,oy,ow,oh);g.globalCompositeOperation='lighter';g.globalAlpha=k*.55;g.drawImage(T,ox,oy,ow,oh);g.globalCompositeOperation='source-over';g.globalAlpha=S(n,606,630);g.drawImage(T,ox,oy,ow,oh);g.globalAlpha=1}
  const d=g.createLinearGradient(0,0,0,620);d.addColorStop(0,'rgba(10,7,3,.94)');d.addColorStop(.62,'rgba(10,7,3,.8)');d.addColorStop(1,'rgba(10,7,3,0)');g.globalAlpha=S(n,540,552)*(1-S(n,614,630));g.fillStyle=d;g.fillRect(0,0,1080,620);g.globalAlpha=1}
const ROT=location.search.includes('rot');
async function seek(n){
  U=U||await(await fetch('a/unde.json')).json();await img('a/foaie.jpg');OS=OS||await(await fetch('a/osc.json')).json();const nr=k=>`a/ad/${String(cl(Math.floor(k),0,749)).padStart(4,'0')}.jpg`;
  // 1. titlul și fereastra trasă peste sticlă; 2. cinci ferestre; 3. totul devine vizorul editorului
  const e=S(n,204,236),ed=n>=204&&n<566,vx=36+298,vy=330+80,vw=412,vh=690,sc=412/1080*1.0;
  ar(V.tapet,n>=204?1:0);V.tapet.firstChild.style.transform=`scale(${1.5+.06*Math.sin(n/70)}) translateY(${-60+n*.06}px)`;
  const b=V.baza;ar(b,n<240?1:0);const bw=mix(1080,vw,e),bh=mix(1920,vh,e);R(b,mix(0,vx,e),mix(0,vy,e),bw,bh);b.style.borderRadius=mix(0,12,e)+'px';b.style.zIndex=ed?5:0;
  if(ROT&&n<240){const q=k=>`a/r${k}/${String(Math.min(n,212)).padStart(4,'0')}.jpg`;b.children[0].src=(await img(q(6))).src;await b.children[0].decode();for(let i=0;i<5;i++)if(n>=[6,75,90,105,120][i]&&n<=212){const m=V['f'+i].children[1];m.src=(await img(q(i))).src;await m.decode()}}
  const bi=b.children[0],bs=mix(1,Math.max(vw/1080,vh/1920),e);bi.style.transformOrigin='0 0';bi.style.transform=`translate(${(bw-1080*bs)/2}px,${(bh-1920*bs)/2}px) scale(${bs})`;b.children[1].style.opacity=.55*S(n,48,78)*(1-S(n,186,200));
  FE.forEach((f,i)=>{const w=V['f'+i],a=i?60+i*15:6;if(n<a||n>=236){ar(w,0);return}let[x,y,W,H]=f[2],o=1,k=arc(n,a,.72,.44);
    if(!i){const u=S(n,6,34),v=arc(n,60,.8,.36);const X=mix(1180,320,u),Y=mix(820,640,u)-60*Math.sin(u*3.14);x=mix(X,x,v);y=mix(Y,y,v);W=mix(460,W,v);H=mix(640,H,v);k=1}
    x+=Math.sin(n/38+i*1.7)*7;y+=Math.cos(n/33+i*2.1)*6;
    const s=mix(.7,1,k);let q=S(n,192+i*2,212+i*2);const cx=36+18+40+SC[i*2][0]*1.19,cy=330+788+126;x=mix(x,cx,q);y=mix(y,cy,q);W=mix(W,90,q);H=mix(H,170,q);o=1-S(n,206+i*2,214+i*2);
    ar(w,cl(k*3)*o);R(w,x,y,W,H);w.style.zIndex=i==0&&n<60?20:10+i;w.style.transform=`scale(${s})`;const m=w.children[1];m.style.left=-x+'px';m.style.top=-y+'px';w.children[0].style.opacity=1-q});
  const cu=V.cur,kx=S(n,6,34);ar(cu,n>2&&n<58?1-S(n,52,58):0);cu.style.left=mix(1330,470,kx)+'px';cu.style.top=mix(842,662,kx)-60*Math.sin(kx*3.14)+'px';cu.style.transform=`scale(${n>5&&n<40?.86:1})`;
  // editorul
  ar(V.ed,ed?1:0);if(ed){const c=S(n,412,432);V.ed.style.transform=`scale(${mix(1.12,1,S(n,204,236))})`;
    ar(V.media,1-c);ar(V.insp,1-c);ar(V.tl,1-c);ar(V.cu,c);R(V.viz,mix(298,262,c),80,mix(412,484,c),mix(690,810,c));const cv=V.viz.firstChild;cv.style.width=mix(412,484,c)+'px';cv.style.height=mix(690,810,c)+'px';
    for(let i=0;i<4;i++){const on=i==(n<420?0:1);V['tab'+i].style.background=on?'#f0b545':'transparent';V['tab'+i].style.color=on?'#1d1204':'#9d907a'}
    const g=cv.getContext('2d'),F=await img(n<430?nr(n<300?60:redare(n)):nr(120));const D=(I,f='none')=>{g.filter=f;const s=Math.max(824/1080,1380/1920),w=1080*s,h=1920*s;g.drawImage(I,(824-w)/2,(1380-h)/2,w,h);g.filter='none'};D(F);
    if(n>=424){const k=S(n,470,505);D(await img('a/s6.png'));g.save();g.beginPath();g.rect(824*k,0,824,1380);g.clip();D(await img('a/s6raw.png'),'none');g.restore();if(k<1){g.fillStyle='#fbf3df';g.fillRect(824*k-3,0,6,1380)}}
    linie(V.tl.firstChild.getContext('2d'),n);if(c)culoare(V.cu.firstChild.getContext('2d'),n);
    for(let i=0;i<5;i++){const k=cl([.62,.5,.78,.4,.7][i]+.16*Math.sin(n/(17+i*4)+i*2)),q=V['g'+i];q.querySelector('.k').style.width=222*k+'px';q.querySelector('.p').style.left=222*k-13+'px'}}
  const zid=n>=536&&n<640;ar(V.zid,zid?1:0);if(zid)await perete(V.zid.getContext('2d'),n);
  const gata=n>=630;ar(V.gata,gata?1:0);if(gata){const h=S(n,716,738),F=[92,232,286,372,548,640];let f=n<720?F[Math.floor((n-630)/15)]+(n%15)*1.5:656+(n-720)*.9;const W=mix(1080,620,h),H=mix(1920,1102+62,h),y=mix(0,560,h)+Math.sin(n/40)*6*h;R(V.gata,(1080-W)/2,y,W,H);V.gata.style.borderRadius=26*h+'px';V.gata.firstChild.style.opacity=h;const m=V.gata.children[1],k=W/1080;m.src=(await img(nr(f))).src;m.style.transformOrigin='0 0';const p=1+.10*(1-ies(n,630+15*Math.floor((n-630)/15),14))*(n<720);m.style.transform=`translate(${-540*k*(p-1)}px,${62*h-960*k*(p-1)}px) scale(${k*p})`;await m.decode()}
  ar(V.semn,S(n,744,756));
  // camera: o înclinare mică, ca o machetă pe masă
  const tz=S(n,318,348)*(1-S(n,398,420)),pz=n<536?Math.pow(cl((n-514)/22),3):0;lume.style.transformOrigin=n<500?'540px 1300px':'540px 815px';lume.style.transform=`translateY(${-190*tz}px) rotateX(${20*tz}deg) rotateZ(${-7*tz}deg) scale(${1+.34*tz+1.5*pz})`;
  TT.forEach((t,i)=>{const e=V['t'+i],[a,z]=[t[3],t[4]];ar(e,n>=a&&n<z+10?1:0);e.querySelectorAll('u').forEach((u,j)=>{const k=ies(n,a+j*3,15,4),x=S(n,z+j,z+9+j);u.style.transform=`translateY(${(1-k)*112-x*112}%) rotate(${(1-k)*5}deg)`})});
}
window.seek=seek;
