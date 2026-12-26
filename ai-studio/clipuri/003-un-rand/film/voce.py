"""Vocea povestitorului (Supertonic 3, făcută pe calculator).  voce.py spune|asculta DOSAR
   spune: patru luări la fiecare replică; asculta: rămâne cea mai clară, tăiată fix, cu momentul fiecărui cuvânt în DOSAR/voce.json"""
import sys, os, json, re, difflib, subprocess, unicodedata, numpy as np
AICI = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(f'{AICI}/replici.json')); D = sys.argv[2]; os.makedirs(D, exist_ok=True)
if sys.argv[1] == 'spune':
    from supertonic import TTS; import soundfile as sf
    t = TTS(auto_download=True); st = t.get_voice_style(voice_name=R['voce'])
    for k, x in enumerate(R['text']):
        for i in range(4):
            w, _ = t.synthesize(x, voice_style=st, lang='ro', speed=R['viteze'].get(str(k), R['viteza']), total_steps=12); sf.write(f'{D}/{k}_{i}.wav', w.squeeze(), t.sample_rate)
else:
    from faster_whisper import WhisperModel
    SR = 16000; n = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum())
    au = lambda f, af='anull': np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
    m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4); O = []
    for k, x in enumerate(R['text']):
        W = x.split(); B = []
        for i in range(4):
            f = f'{D}/{k}_{i}.wav'; a = au(f); g = list(m.transcribe(np.concatenate([np.zeros(4000, np.float32), au(f, 'atempo=0.5'), np.zeros(8000, np.float32)]), language='ro', beam_size=2, word_timestamps=True)[0])
            w = [(q.word, (q.start - .25) / 2, (q.end - .25) / 2) for s in g for q in s.words]; B.append((difflib.SequenceMatcher(None, n(x), n(' '.join(q[0] for q in w))).ratio(), float(np.mean([s.avg_logprob for s in g])) if g else -9, i, w, a))
        b = max(B, key=lambda q: q[:2]); a = b[4]; e = np.sqrt(np.convolve(a ** 2, np.ones(160) / 160, 'same'))[::80]; on = np.flatnonzero(e > e.max() * .035); i0, i1 = max(0, on[0] * 80 - 240), min(len(a), on[-1] * 80 + 1300)
        P = ''.join(n(w) for w in W); Q = ''.join(n(w[0]) for w in b[3]); tq = []
        for w, s, f in b[3]: l = max(1, len(n(w))); tq += [s + (f - s) * j / l for j in range(len(n(w)))]
        poz = {}
        for u, v, l in difflib.SequenceMatcher(None, P, Q, autojunk=False).get_matching_blocks():
            for j in range(l): poz[u + j] = tq[v + j]
        xs = sorted(poz); c = 0; T = []
        for w in W: T.append(float(np.interp(c, xs, [poz[j] for j in xs])) if xs else 0); c += len(n(w))
        T[0] = i0 / SR; T = list(np.maximum.accumulate([max(0, t - i0 / SR) for t in T]))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{D}/{k}_{b[2]}.wav', '-af', f'atrim=start={i0/SR:.5f}:end={i1/SR:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={(i1-i0)/SR-.05:.4f}:d=0.05', '-ar', '48000', '-ac', '1', f'{D}/{k}.wav'], check=True)
        O.append({'dur': round(float((i1 - i0) / SR), 3), 'cuv': [[w, round(float(t), 3)] for w, t in zip(W, T)], 'auzit': ' '.join(q[0].strip() for q in b[3]), 'sigur': round(b[0], 2)}); print(k, O[-1]['dur'], O[-1]['sigur'], O[-1]['auzit'], [q[1] for q in O[-1]['cuv']], flush=True)
    json.dump(O, open(f'{D}/voce.json', 'w'), ensure_ascii=False)
