"""Pregătește pentru film unda vocii și barele muzicii, din sunetul adevărat.  pregateste.py DOSAR_MAGAZIN"""
import sys,os,json,subprocess,numpy as np
M=sys.argv[1]; L=M+'/.lucru'; sys.path.insert(0,M+'/unelte'); from sunete import ia,C,SR
v=np.abs(ia(L+'/voce.wav')).max(1); on=np.flatnonzero(v>v.max()*.04); v=v[on[0]:on[-1]]
# numai vorbele, fără pauzele dintre replici
e=np.convolve(v,np.ones(4800)/4800,'same'); v=v[e>e.max()*.06]; b=np.array_split(v,70); u=np.array([np.percentile(x,96) for x in b]); json.dump([round(float(x),3) for x in np.clip(u/u.max(),.05,1)**.8],open('unda.json','w'))
T=25.6; mz=ia(C['muzica'],13.16,T).mean(1); n=4096; fr=np.fft.rfftfreq(n,1/SR); B=np.geomspace(45,13000,29); O=[]
for k in range(round(T*30)):
    i=round(k/30*SR); x=mz[max(0,i-n//2):][:n]; x=np.pad(x,(0,n-len(x)))*np.hanning(n); s=np.abs(np.fft.rfft(x)); O.append([s[(fr>=a)&(fr<c)].max() if ((fr>=a)&(fr<c)).any() else s[np.argmin(abs(fr-a))] for a,c in zip(B[:-1],B[1:])])
O=20*np.log10(np.array(O)+1e-6); O-=np.percentile(O,97,0); O=np.clip((O+34)/34,0,1)
for k in range(1,len(O)): O[k]=np.maximum(O[k],O[k-1]-.075)
json.dump([[round(float(x),3) for x in r] for r in O],open('bare.json','w')); print('gata',O[300:320].mean().round(2))
