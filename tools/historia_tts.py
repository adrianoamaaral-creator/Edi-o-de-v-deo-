"""Narração (voz Piper pt-BR, offline) + tempos palavra a palavra para o vídeo de história.
Uso: historia_tts.py roteiro.json modelo.onnx PASTA_SAIDA
Gera PASTA/voz.wav e PASTA/timeline.json (início/fim de cada beat e de cada palavra)."""
import sys, json, re, wave, subprocess, os, numpy as np
R, MODEL, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
SR = 22050; GAP_S, GAP_B, LEAD = 0.22, 0.45, 0.6
ROT = json.load(open(R)); beats = ROT["beats"]

def synth(text, ls):
    p = f"{OUT}/_s.wav"
    subprocess.run([sys.executable, "-m", "piper", "-m", MODEL, "-f", p, "--length-scale", str(ls), "--sentence-silence", "0"],
                   input=text.encode(), check=True, capture_output=True)
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    # corta silêncio das pontas
    env = np.abs(a) > 0.01; idx = np.where(env)[0]
    return a[max(idx[0] - 200, 0): idx[-1] + 600] if len(idx) else a

def weight(w):
    v = len(re.findall(r"[aeiouáéíóúâêôãõà]+", w.lower())) or 1
    return v + 0.15 * len(w)

audio = [np.zeros(int(SR * LEAD))]; t = LEAD; tl = []
for b in beats:
    b0 = t; words = []
    if b.get("text"):
        sents = [s for s in re.split(r"(?<=[.!?])\s+", b["text"].strip()) if s]
        for i, s in enumerate(sents):
            a = synth(s, 1.28 if b.get("ghost") else 1.06)
            if b.get("ghost"):
                e = np.zeros(len(a) + int(SR * 0.5)); e[: len(a)] += a
                for d, g in [(0.11, 0.38), (0.23, 0.22), (0.37, 0.12)]:
                    k = int(SR * d); e[k:k + len(a)] += a * g
                a = e * 0.8
            ws = s.split(); tot = sum(weight(w) for w in ws); dur = len(a) / SR * (0.86 if b.get("ghost") else 0.97); c = t + 0.03
            for w in ws:
                d = dur * weight(w) / tot; words.append([w, round(c, 3), round(c + d, 3)]); c += d
            audio.append(a); t += len(a) / SR
            if i < len(sents) - 1: audio.append(np.zeros(int(SR * GAP_S))); t += GAP_S
        audio.append(np.zeros(int(SR * GAP_B))); t += GAP_B
    else:
        p = b.get("pause", 2.0); audio.append(np.zeros(int(SR * p))); t += p
    tl.append(dict(b, t0=round(b0, 3), t1=round(t, 3), words=words))
a = np.concatenate(audio); a = a / (np.abs(a).max() + 1e-9) * 0.9
w = wave.open(f"{OUT}/voz.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes()); w.close()
json.dump(dict(dur=round(t, 3), beats=tl, noite=ROT.get("noite", "1"), proxima=ROT.get("proxima", "NOITE 2")), open(f"{OUT}/timeline.json", "w"), ensure_ascii=False, indent=1)
os.remove(f"{OUT}/_s.wav"); print("duração", round(t, 2))
