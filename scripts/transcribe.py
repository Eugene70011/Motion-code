import sherpa_onnx, soundfile as sf, json
d='models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/'
r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',joiner=d+'joiner.int8.onnx',tokens=d+'tokens.txt',model_type='nemo_transducer',num_threads=2)
a,sr=sf.read('build/v16.wav',dtype='float32')
# chunk at silences into <=25s pieces
sil=[tuple(map(float,l.split())) for l in open('build/sil.txt')]
cuts=[0.0]
for s,e in sil:
    m=(s+e)/2
    if m-cuts[-1]>12: cuts.append(m)
cuts.append(len(a)/sr)
words=[]
for i in range(len(cuts)-1):
    s0,e0=cuts[i],cuts[i+1]
    st=r.create_stream(); st.accept_waveform(sr,a[int(s0*sr):int(e0*sr)]); r.decode_stream(st)
    res=st.result
    toks,ts=res.tokens,res.timestamps
    cur=None
    for tk,t in zip(toks,ts):
        if tk.startswith(' ') or cur is None:
            if cur: words.append(cur)
            cur=[tk.strip(),round(s0+t,2)]
        else: cur[0]+=tk
    if cur: words.append(cur)
for i,(w,t) in enumerate(words): print(f"{i}:{t:.2f}:{w}",end='  ')
json.dump(words,open('timeline/words.json','w'))
