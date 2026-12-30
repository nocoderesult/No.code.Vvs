// „Cum am făcut-o”, 27 s, 30 de cadre pe secundă, 15 cadre pe bătaie. Totul e funcție de cadru: seek(n)
const N=810,$=(h,p)=>{const d=document.createElement('div');d.innerHTML=h;const e=d.firstElementChild;p.appendChild(e);return e},lume=document.getElementById('lume'),sus=document.getElementById('sus');
const cl=(x,a=0,b=1)=>Math.min(Math.max(x,a),b),mix=(a,b,k)=>a+(b-a)*k,S=(n,a,b)=>{const x=cl((n-a)/(b-a));return x*x*x*(x*(6*x-15)+10)},ies=(n,a,d=14,p=4)=>1-Math.pow(1-cl((n-a)/d),p);
const arc=(n,a,z=.74,w=.42)=>{const t=n-a;if(t<=0)return 0;const d=w*Math.sqrt(1-z*z);return 1-Math.exp(-z*w*t)*(Math.cos(d*t)+z*w/d*Math.sin(d*t))};   // arc cu o singură trecere mică
const R=(e,x,y,w,h)=>{e.style.left=x+'px';e.style.top=y+'px';e.style.width=w+'px';e.style.height=h+'px'},ar=(e,o)=>{e.style.opacity=o;e.style.visibility=o>0.002?'visible':'hidden'};
const SC=[[0,90],[90,180],[180,225],[225,270],[270,315],[315,360],[360,450],[450,540],[540,630],[630,750]],TX=[['59 lei.',0,88],['Parfum artizanal.',118,176],['Franța',182,225],['20%',232,270],['14–21 de zile.',272,360],['Loturi mici.',362,404],['Manual',406,450],['Scrie pe sticlă.',451,502],['59 lei · 99 lei',540,628],['Nu se poartă.',632,680],['labnoir.ro',700,750]];
const IM={};const img=async s=>{if(!IM[s]){const i=new Image();i.src=s;await i.decode();IM[s]=i}return IM[s]};
let U,OS;const V={};
const bara=(t)=>`<div class="bar"><i></i><i></i><i></i><b>${t}</b></div>`;

// tapetul de chihlimbar, comun tuturor scenelor
V.tapet=$('<div class="ab full" style="overflow:hidden"><img src="a/tapet.jpg" class="full"><div class="full" style="background:radial-gradient(90% 60% at 50% 42%,rgba(255,196,80,.0),rgba(60,26,4,.62) 100%),linear-gradient(rgba(50,20,3,.72),rgba(70,30,4,0) 34%)"></div></div>',document.getElementById('sc'));lume.before(V.tapet);
const lin=(n,a,b)=>cl((n-a)/(b-a)),B=56;
// o fereastră = o bucată din ecranul adevărat: d dosar, i(n) cadrul, s [x,y,l] decupajul, r [x,y,l,h] locul
const UI=1,F=[];const fer=o=>{o.e=$(`<div class="w">${bara(o.t||(o.zi==3?'Lab Noir':''))}<canvas></canvas></div>`,lume);o.b=B;const c=o.c=o.e.querySelector('canvas');c.style.top=o.b+'px';F.push(o);return o};
const nr=(k,m,z=4)=>String(Math.round(cl(k,0,m))).padStart(z,'0')+'.jpg',inv=(n,a,b,m)=>nr(m-m*lin(n,a,b),m),dr=(n,a,b,x,y)=>nr(x+(y-x)*lin(n,a,b),y);
const din={jos:[0,1500],st:[-1150,0],dr:[1150,0],sus:[0,-1500]};
const BL=[54,430,972,1213];
fer({t:'Modelare',a:45,z:135,d:'b1',i:n=>dr(n,45,134,0,89),s:n=>{const k=S(n,60,130);return[mix(750,870,k),mix(100,220,k),mix(1650,1410,k)]},r:()=>BL,dela:0,la:'st'});
fer({t:'Material',a:135,z:180,d:'b4',i:n=>dr(n,137,172,0,23),s:n=>{const k=S(n,140,178);return[mix(1000,1000,k),mix(66,66,k),mix(1640,1500,k)]},r:()=>BL,dela:'dr',la:'st'});
fer({t:'Randare',a:180,z:240,d:'b2',i:n=>dr(n,182,232,24,156),s:n=>{const k=S(n,190,240);return[mix(750,985,k),mix(100,330,k),mix(1650,1180,k)]},r:()=>BL,dela:'dr',la:0});
// panourile editorului: aceleași locuri, desenate la rezoluția clipului (prem_ui.js). p = câți pixeli are un punct
const VZ=[300,420,480,860],TL=[36,1290,1008,440];
const at=async f=>img(`a/at/${nr(f,749)}`),ad=async f=>img(`a/ad/${nr(f,749)}`),gr=n=>1-Math.pow(1-S(n,356,422),1);
const lovit=(n,L,d=8)=>L.map(([q,c])=>[c,n>=q?Math.exp(-(n-q)/d*2.2):0]);
const CT=[0,90,180,225,270,315,360,450,540,630],TA=CT.slice(1);
const cadru=n=>n<300?(n-240)*7.4+60:n<345?CT[Math.min(Math.floor((n-300)/4.5),9)]+((n-300)%4.5)*3+30:n<435?464:n<495?430+(n-435)*.25:n<556?200+(n-495):(n-556)*16.6;
fer({t:'',a:240,z:602,zi:3,p:1.78,draw:async(g,W,H,n)=>{const f=cadru(n);
    if(n>=345&&n<435){const k=gr(n),A=await img('a/br/0464.jpg'),B=await ad(464);program(g,W,H,A,464,(g,x,y,w,h)=>{g.globalAlpha=k;g.drawImage(B,x,y,w,h);g.globalAlpha=1})}
    else if(n>=435&&n<495){const k=S(n,470,484);const I=await ad(f);program(g,W,H,I,f,(g,x,y,w,h)=>{if(!k)return;g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.globalCompositeOperation='lighter';g.globalAlpha=.42*k;g.filter='blur(12px) brightness(.9) contrast(1.5)';g.drawImage(I,x,y,w,h);g.restore()})}
    else program(g,W,H,await at(f),cl(f,0,749))},
  r:n=>{const q=arc(n,240,.8,.4),g=S(n,340,356),u=S(n,488,504),w=S(n,550,566);let r=BL.map((v,i)=>mix(v,VZ[i],q));r=r.map((v,i)=>mix(v,[310,410,460,824][i],g));r=r.map((v,i)=>mix(v,[584,420,450,806][i],u));return r.map((v,i)=>mix(v,VZ[i],w))},dela:0,la:0});
fer({t:'',a:240,z:300,zi:5,p:1.72,draw:async(g,W,H,n)=>timeline(g,W,H,{ph:cl(cadru(n),0,749),x0:0,z:(W-HD-8)/750,cl:i=>arc(n,246+i*2.4,.75,.55),tx:i=>arc(n,266+i*1.6,.75,.55),au:i=>S(n,276+i*6,294+i*4),st:[]}),r:()=>TL,dela:'jos',la:0});
fer({t:'',a:300,z:345,zi:5,p:1.72,draw:async(g,W,H,n)=>{const u=(n-300)/4.5,i=cl(Math.floor(u),0,8),q=S(u%1,0,.55),f=mix(CT[i],CT[i+1],n>=340.5?1:q),z0=(W-HD-8)/750,z=mix(z0,1.75,S(n,300,309)),x0=Math.max(0,f-(W-HD)*.45/z)*S(n,300,309);const t=TA.filter((_,k)=>n>=300+(k+.6)*4.5).length;timeline(g,W,H,{ph:f,x0,z,cl:()=>1,tx:i=>0,au:()=>1,tot:1,taiat:t,lama:f,sel:t,st:lovit(n,TA.map((c,k)=>[300+(k+.6)*4.5,c]),6)})},r:()=>TL,dela:0,la:'st'});
const graf=async n=>{const A=await img('a/br/0464.jpg'),B=await ad(464);return proba((g,w,h)=>{g.drawImage(A,0,0,w,h);g.globalAlpha=gr(n);g.drawImage(B,0,0,w,h)})};
fer({t:'',a:345,z:435,zi:6,p:1.95,draw:async(g,W,H,n)=>lumetri(g,W,H,gr(n),n),r:()=>[470,900,574,860],dela:'dr',la:'st'});
fer({t:'',a:349,z:436,zi:5,p:1.75,draw:async(g,W,H,n)=>parada(g,W,H,await graf(n)),r:()=>[36,930,480,330],dela:'st',la:'st'});
fer({t:'',a:353,z:437,zi:7,p:1.75,draw:async(g,W,H,n)=>vector(g,W,H,await graf(n)),r:()=>[56,1300,400,430],dela:'jos',la:'st'});
fer({t:'',a:435,z:495,zi:6,p:2.1,draw:async(g,W,H,n)=>efecte(g,W,H,'glow'.slice(0,cl(Math.floor((n-441)/3),0,4)),n>=457?'Glow':''),r:()=>[40,960,560,400],dela:'st',la:'st'});
fer({t:'',a:463,z:496,zi:7,p:1.85,draw:async(g,W,H,n)=>control(g,W,H,S(n,468,486),n),r:()=>[190,1290,850,470],dela:'dr',la:'st'});
fer({t:'',a:495,z:556,zi:6,p:1.95,draw:async(g,W,H,n)=>mixer(g,W,H,cadru(n)),r:()=>[40,420,510,810],dela:'st',la:'st'});
fer({t:'',a:497,z:558,zi:8,p:1.72,draw:async(g,W,H,n)=>timeline(g,W,H,{ph:cadru(n),x0:mix(60,120,lin(n,497,558)),z:2.1,cl:()=>1,tx:()=>1,au:()=>1}),r:()=>TL,dela:'jos',la:'jos'});
fer({t:'',a:555,z:602,zi:9,p:2.05,draw:async(g,W,H,n)=>exportul(g,W,H,n<570?S(n,565,567):lin(n,570,600),n<570),r:n=>{const k=S(n,566,574);return[mix(60,60,k),mix(980,1300,k),960,mix(700,250,k)]},dela:'jos',la:0});
// titlurile
const TT=[['Sticla asta\n<i>nu e filmată.</i>',280,134,-40,45],['O <i>modelăm.</i>',280,150,52,130],['Turnăm <i>parfumul.</i>',284,142,138,175],['O <i>randăm.</i>',280,150,183,235],['Punem <i>cadrele.</i>',280,150,243,295],['Tăiem <i>pe ritm.</i>',280,150,302,340],['Îi dăm <i>culoare.</i>',280,150,347,430],['Adăugăm <i>efecte.</i>',286,138,437,490],['Mixăm <i>sunetul.</i>',280,150,497,551],['Și <i>exportăm.</i>',280,150,557,579],['750 <i>de cadre.</i>',276,160,606,652],['Făcut pentru\n<i>Lab Noir.</i>',280,146,741,9999]];
TT.forEach((t,i)=>{V['t'+i]=$(`<div class="t" style="top:${t[1]}px;font-size:${t[2]}px">${t[0].split('\n').map(r=>{let it=false;return '<div>'+r.split(' ').map(c=>{if(c.includes('<i>'))it=true;const x=c.replace(/<\/?i>/g,'');const o=`<span><u${it?' style="font-style:italic"':''}>${x}</u></span>`;if(c.includes('</i>'))it=false;return o}).join(' ')+'</div>'}).join('')}</div>`,sus)});
V.baza=$('<div class="w" style="z-index:2"><img src="a/s6.png" style="position:absolute;left:50%;top:50%"><div class="full" style="width:100%;height:46%;background:linear-gradient(rgba(8,5,2,.72),rgba(8,5,2,0))"></div></div>',lume);
V.zid=$('<canvas class="full" width="1080" height="1920"></canvas>',lume);V.gata=$(`<div class="w" style="z-index:30">${bara('Lab Noir')}<img class="full"></div>`,lume);V.semn=$('<div style="position:absolute;left:0;width:1080px;top:1806px;text-align:center;font:560 38px Int;letter-spacing:-.4px;color:#fbf3df">S&amp;T Advertising</div>',sus);V.zid.style.zIndex=25;
async function perete(g,n){ // toate cele 750 de cadre; de aproape sunt cadre, de departe se vede sticla
  const u=S(n,536,612),z=Math.exp(mix(Math.log(10.4),0,u)),cw=43.2,ch=64,fx=12.5*cw,fy=mix(14.5,15,u)*ch,X=c=>540+(c*cw-fx)*z,Y=r=>mix(1130,960,u)+(r*ch-fy)*z;g.globalCompositeOperation='source-over';g.globalAlpha=1;g.fillStyle='#0d0a06';g.fillRect(0,0,1080,1920);const M=IM['a/foaie.jpg'],gap=mix(1.6,.0,S(n,585,612))*z,rot=[];
  for(let r=0;r<30;r++)for(let c=0;c<25;c++){const x=X(c),y=Y(r),w=cw*z,h=ch*z;if(x>1080||y>1920||x+w<0||y+h<0)continue;rot.push([r*25+c,x,y,w,h])}
  for(const[i,x,y,w,h]of rot){const a=x+gap,b=y+gap,W=w-2*gap,H=h-2*gap;if(rot.length<70){const I=await img(`a/ad/${String(i).padStart(4,'0')}.jpg`);g.drawImage(I,0,160,1080,1600,a,b,W,H)}else g.drawImage(M,(i%25)*72,Math.floor(i/25)*128+11,72,106.7,a,b,W,H)}
  const k=S(n,572,628);if(k){const T=await img('a/ad/0092.jpg');const ox=X(0),oy=Y(0),ow=25*cw*z,oh=30*ch*z;g.globalAlpha=k;g.globalCompositeOperation='multiply';g.drawImage(T,ox,oy,ow,oh);g.globalCompositeOperation='lighter';g.globalAlpha=k*.55;g.drawImage(T,ox,oy,ow,oh);g.globalCompositeOperation='source-over';g.globalAlpha=S(n,606,630);g.drawImage(T,ox,oy,ow,oh);g.globalAlpha=1}
  const d=g.createLinearGradient(0,0,0,620);d.addColorStop(0,'rgba(10,7,3,.94)');d.addColorStop(.62,'rgba(10,7,3,.8)');d.addColorStop(1,'rgba(10,7,3,0)');g.globalAlpha=S(n,540,552)*(1-S(n,614,630));g.fillStyle=d;g.fillRect(0,0,1080,620);g.globalAlpha=1}

const fol=(n,l)=>{let v=0;for(const[a,z,x]of l)v+=x*(S(n,a-9,a+4)*(1-S(n,z-6,z+5)));return v};
async function seek(n){
  U=U||await(await fetch('a/unde.json')).json();await img('a/foaie.jpg');for(const k in IM)if((k.startsWith('b/')||k.startsWith('a/ad/')||k.startsWith('a/at/'))&&Object.keys(IM).length>60)delete IM[k];
  ar(V.tapet,n>=24?1:0);V.tapet.firstChild.style.transform=`scale(${1.5+.06*Math.sin(n/70)}) translate(${Math.sin(n/90)*20}px,${-60+n*.09}px)`;
  // cârligul: poza finală se strânge în fereastra programului
  const e=S(n,26,46);ar(V.baza,n<46?1:0);if(n<46){const r=[mix(0,BL[0],e),mix(0,BL[1],e),mix(1080,BL[2],e),mix(1920,BL[3]+B,e)];R(V.baza,...r);V.baza.style.borderRadius=26*e+'px';const s=mix(1.10,1.07,n/46)*mix(1,.82,e);const m=V.baza.firstChild;m.style.width='1080px';m.style.transform=`translate(-50%,${mix(-47.2,-55,e)}%) scale(${s})`}
  for(const o of F){const iN=o.dela?o.a-5:o.a,ie=o.la?o.z+7:o.z;if(n<iN||n>=ie){ar(o.e,0);continue}ar(o.e,1);
    const k=o.dela?arc(n,iN,.8,.36):1,q=o.la?Math.pow(cl((n-(o.z-3))/10),2.2):0,v=o.dela?din[o.dela]:[0,0],w=o.la?din[o.la]:[0,0];let[x,y,W,H]=o.r(n);const b=o.b;
    const pl=[Math.sin(n/41+o.a)*4,Math.cos(n/37+o.a*1.3)*4];
    R(o.e,x+v[0]*(1-k)+w[0]*q+pl[0],y+v[1]*(1-k)+w[1]*q+pl[1],W,H+b);o.e.style.zIndex=o.zi||4;const rz=((v[0]||w[0])>0?1:-1)*(5*(1-k)+4*q);o.e.style.transform=`rotate(${o.dela||o.la?rz:0}deg) scale(${mix(.92,1,k)})`;
    if(o.draw){const c=o.c,D=1.25,cw=Math.round(W*D),ch=Math.round(H*D);if(c.width!=cw)c.width=cw;if(c.height!=ch)c.height=ch;c.style.width=W+'px';c.style.height=H+'px';const g=c.getContext('2d');g.setTransform(D*o.p,0,0,D*o.p,0,0);await o.draw(g,W/o.p,H/o.p,n);continue}
    const d=typeof o.d=='function'?o.d(n):o.d,I=await img(`b/${d}/${o.i(n)}`),[sx,sy,sw]=o.s(n),c=o.c,cw=Math.round(W),ch=Math.round(H);if(c.width!=cw)c.width=cw;if(c.height!=ch)c.height=ch;c.style.width=W+'px';c.style.height=H+'px';const g=c.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(I,sx,sy,sw,sw*H/W,0,0,cw,ch)}
  const zid=n>=600&&n<676;ar(V.zid,zid?1:0);if(zid)await perete(V.zid.getContext('2d'),536+(n-600)*94/75);
  const gata=n>=675;ar(V.gata,gata?1:0);if(gata){const h=S(n,724,744),L=[104,192,240,296,336,376,470,556],kk=n-675;let f=n<735?L[Math.floor(kk/7.5)]+(kk%7.5)*2.4:656+(n-735)*.9;const W=mix(1080,620,h),H=mix(1920,1102+62,h),y=mix(0,612,h)+Math.sin(n/40)*6*h;R(V.gata,(1080-W)/2,y,W,H);V.gata.style.borderRadius=26*h+'px';V.gata.firstChild.style.opacity=h;const m=V.gata.children[1],k=W/1080;m.src=(await img(`a/ad/${nr(f,749)}`)).src;await m.decode();m.style.width=W+'px';m.style.height=1920*k+'px';m.style.top=mix(0,62,h)+'px'}
  ar(V.semn,S(n,750,762));
  // camera: se apleacă altfel la fiecare pas și împinge spre detaliu
  const rz=fol(n,[[90,135,2.5],[160,180,-2],[240,300,-2.5],[345,390,2],[463,495,-2.5],[520,556,2.5]]),rx=fol(n,[[240,300,13],[300,345,9],[390,435,8],[520,556,12]]),ry=fol(n,[[90,135,-9],[205,240,8],[345,390,-8],[435,495,9],[495,520,-7]]),z=fol(n,[[390,435,.04],[463,495,.05],[580,612,.1]]),p=n<600?Math.pow(cl((n-588)/12),3)*1.6:0,b15=n>=45&&n<600?Math.exp(-((n%15))/3.2)*.012:0;
  lume.style.transformOrigin='540px 1100px';lume.style.transform=n>=600?'none':`translateY(${60*S(n,26,46)}px) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg) scale(${1+z+p+b15})`;
  TT.forEach((t,i)=>{const e=V['t'+i],[a,z]=[t[3],t[4]];ar(e,n>=a&&n<z+8?1:0);e.querySelectorAll('u').forEach((u,j)=>{const k=ies(n,a+j*2.5,13,4),x=S(n,z+j,z+7+j);u.style.transform=`translateY(${(1-k)*118-x*118}%) rotate(${(1-k)*5}deg)`})});
}
window.seek=seek;