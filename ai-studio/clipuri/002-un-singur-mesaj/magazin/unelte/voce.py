"""Vocea: trei luări la fiecare replică, rămâne cea mai clară; apoi momentul fiecărui cuvânt.  voce.py spune|asculta replici.json"""
import sys,os,json,difflib,re,subprocess,unicodedata,numpy as np
R=json.load(open(sys.argv[2])); D='.lucru/voce'; os.makedirs(D,exist_ok=True)
if sys.argv[1]=='spune':
    from supertonic import TTS; import soundfile as sf
    t=TTS(auto_download=True); st=t.get_voice_style(voice_name=R['voce'])
    for k in sys.argv[3:]:
        for i in range(3): w,_=t.synthesize(R['text'][int(k)],voice_style=st,lang='ro',speed=R.get('viteze',{}).get(k,R.get('viteza',1.08)),total_steps=12); sf.write(f'{D}/{k}_{i}.wav',w.squeeze(),t.sample_rate)
else:
    from faster_whisper import WhisperModel
    C=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/cale.json')); SR=16000
    au=lambda f,af='anull':np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
    n=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.lower()) if c.isalnum())
    m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4,download_root=C['urechi']); O=[]
    for k,x in enumerate(R['text']):
        W=x.split(); B=[]
        for i in range(3):
            a=au(f'{D}/{k}_{i}.wav'); g=list(m.transcribe(np.concatenate([np.zeros(4000,np.float32),au(f'{D}/{k}_{i}.wav','atempo=0.5'),np.zeros(8000,np.float32)]),language='ro',beam_size=2,word_timestamps=True)[0]); w=[(q.word,(q.start-.25)/2,(q.end-.25)/2) for s in g for q in s.words]; B.append((difflib.SequenceMatcher(None,n(x),n(' '.join(q[0] for q in w))).ratio(),float(np.mean([s.avg_logprob for s in g])) if g else -9,i,w,a))
        b=max(B,key=lambda q:q[:2]); a=b[4]; e=np.sqrt(np.convolve(a**2,np.ones(160)/160,'same'))[::80]; on=np.flatnonzero(e>e.max()*.035); i0,i1=max(0,on[0]*80-240),min(len(a),on[-1]*80+1300)
        # potrivirea literă cu literă între ce am scris și ce s-a auzit dă începutul fiecărui cuvânt
        P=''.join(n(w) for w in W); Q=''.join(n(w[0]) for w in b[3]); tq=[]
        for w,s,f in b[3]:
            l=max(1,len(n(w))); tq+=[s+(f-s)*j/l for j in range(len(n(w)))]
        poz={}
        for u,v,l in difflib.SequenceMatcher(None,P,Q,autojunk=False).get_matching_blocks():
            for j in range(l): poz[u+j]=tq[v+j]
        xs=sorted(poz); c=0; T=[]
        for w in W:
            t=float(np.interp(c,xs,[poz[j] for j in xs])) if xs else 0; c+=len(n(w));
            T.append(t)
        T[0]=i0/SR; T=[max(0,t-i0/SR) for t in T]; T=list(np.maximum.accumulate(T)); subprocess.run(['ffmpeg','-y','-v','error','-i',f'{D}/{k}_{b[2]}.wav','-af',f'atrim=start={i0/SR:.5f}:end={i1/SR:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={(i1-i0)/SR-.05:.4f}:d=0.05','-ar','48000','-ac','1',f'{D}/{k}.wav'],check=True)
        O.append({"dur":round(float((i1-i0)/SR),3),'cuv':[[w,round(float(t),3)] for w,t in zip(W,T)],'auzit':' '.join(q[0].strip() for q in b[3]),'sigur':round(b[0],2)})
    json.dump(O,open('.lucru/voce.json','w'),ensure_ascii=False,indent=0)
