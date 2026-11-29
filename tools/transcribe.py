import sys, wave, numpy as np, sherpa_onnx
D=sys.argv[1]; wav=sys.argv[2]; lang=sys.argv[3] if len(sys.argv)>3 else ""
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{D}/small-encoder.int8.onnx",decoder=f"{D}/small-decoder.int8.onnx",tokens=f"{D}/small-tokens.txt",language=lang,task="transcribe",num_threads=4)
w=wave.open(wav); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
hop=int(sr*0.05); db=np.array([20*np.log10(np.sqrt(np.mean(a[i:i+hop]**2))+1e-6) for i in range(0,len(a)-hop,hop)])
voiced=db>-40
# segmentos: regiões com voz separadas por >=0.45 s de silêncio
segs=[];start=None;sil=0
for i,v in enumerate(voiced):
    if v:
        if start is None: start=i
        sil=0; end=i
    elif start is not None:
        sil+=1
        if sil>=9: segs.append((start,end)); start=None
if start is not None: segs.append((start,end))
for s,e in segs:
    t0=max(s*0.05-0.15,0); t1=e*0.05+0.25
    if t1-t0<0.3: continue
    st=rec.create_stream(); st.accept_waveform(sr,a[int(t0*sr):int(t1*sr)]); rec.decode_stream(st)
    print(f"{t0:6.2f}-{t1:6.2f}  {st.result.text.strip()}")
