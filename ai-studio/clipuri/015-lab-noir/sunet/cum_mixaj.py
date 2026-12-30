"""sunetul pentru „Cum am făcut-o”: aceleași unelte ca la reclamă, altă bucată din aceeași piesă (pauza cade la 22 s, dropul pe „la o reclamă”)"""
import sys
src=open("mixaj.py").read(); cap_,rest=src.split("# --- efectele, pe cadre ---"); efecte,dupa=rest.split("# --- spațiul"); exec(cap_.replace("NC=750","NC=870").replace("a=46.068","a=72.068"))
pune(0,bas(),-7,0,.25); 
for k,c in enumerate((18,27,35,42,49)): pune(c,capac(k),-15,(-1)**k*.3,.2)
pana(56,vant(1.2,.9,300,6000,s=2),-15); pana(60,vant(.25,.93,300,5000,s=3),-17); pune(60,bas(100,44,.5,7),-11)
w=vant(1.15,.6,1800,9000,s=4,k=1.); pune(71,w,-22,np.linspace(-.4,.4,len(w)),.4); pune(120,bas(110,44,.5,7),-10)
for k in range(9): pune(122+k*3,sticla(2637+k*110,.18,26),-25,(-1)**k*.4,.3)
pune(150,bas(120,50,.4,9),-10); pune(180,sticla(1568,1.6,3.4),-14,0,.6); pune(209,torn(.62),-11,0,.2); pune(240,vant(.3,.5,900,7000,s=6),-15); pune(251,capac(2),-17)
pana(285,vant(.22,.95,300,5000,s=7),-17); pune(285,capac(1),-6,0,.25); pune(285,bas(120,60,.25,14),-12)
for c,v in ((300,-9),(315,-9),(330,-7)): pune(c,bas(95,48,.4,8),v); pune(c,capac(4),-14,0,.5)
for k,c in enumerate((390,405,420)): pune(c,capac(6+k),-10,(-.4,.4,0)[k],.2); pana(c+2,vant(.18,.9,400,5000,s=40+k),-18)
w=vant(.9,.35,200,4200,s=12); pune(446,w,-14,np.linspace(-.3,.6,len(w))); pana(480,vant(.2,.93,300,5000,s=13),-18)
w=vant(2.7,.85,160,5200,s=14,k=1.6); pana(656,w,-14,0,.3); pana(720,vant(.9,.97,200,6500,s=15,k=2.6),-12); pune(720,bas(98,34,1.4,2.8),-5,0,.3)
for k in range(1,5): pune(720+15*k,capac(k),-13,(-1)**k*.3,.2)
pune(795,bas(100,42,.7,5),-9,0,.2); pune(820,bas(110,40,.8,5),-7,0,.3); pune(820,sticla(1318.5,1.8,3.2),-17,0,.7)
i=dupa.index("# intrarea în etichetă"); j=dupa.index("e=np.sqrt(np.maximum"); dupa=dupa[:i]+dupa[j:].replace("(3,48,93,183,228,288,363,408,470,505,535,543,633,700,745)","(3,63,153,213,288,393,483,580,640,690,723,798,823,860)"); exec("# --- spațiul"+dupa)
