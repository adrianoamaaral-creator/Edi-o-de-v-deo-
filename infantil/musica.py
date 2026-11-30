"""Trilha original alegre para desenho infantil (estilo ukulele + xilofone + palmas suaves) e efeitos sonoros.
Uso: musica.py linha_tempo.json saida_trilha.wav saida_efeitos.wav
Os efeitos (pop, brilho, passos, festa) caem nos tempos dos eventos da linha do tempo."""
import sys, json, wave, numpy as np
lt = json.load(open(sys.argv[1], encoding="utf-8")); DUR = lt["dur"]; SR = 44100
CFG = lt.get("trilha", {})
n = int(DUR * SR) + SR; rng = np.random.default_rng(CFG.get("semente", 5))
L = np.zeros(n); R = np.zeros(n)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, t0, pan=0.5, buf=None):
    s = int(t0 * SR)
    if s >= n: return
    e = min(s + len(sig), n); (L if buf is None else buf[0])[s:e] += sig[:e - s] * (1 - pan); (R if buf is None else buf[1])[s:e] += sig[:e - s] * pan

def pluck(f, dur=0.9, amp=0.18, bright=0.5):  # Karplus-Strong (corda dedilhada, timbre de ukulele)
    N = int(SR / f); buf = rng.uniform(-1, 1, N); out = np.zeros(int(dur * SR))
    for i in range(len(out)):
        out[i] = buf[i % N]; buf[i % N] = 0.5 * (buf[i % N] + buf[(i + 1) % N]) * (0.994 + 0.005 * bright)
    return out * amp * np.minimum(np.arange(len(out)) / 40, 1)
_pl = {}
def pl(m, **k):
    key = (m, tuple(k.items()))
    if key not in _pl: _pl[key] = pluck(hz(m), **k)
    return _pl[key]
def xilo(m, amp=0.12):
    t = np.arange(int(0.7 * SR)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30)) * np.exp(-t * 7) * amp
def baixo(m, d, amp=0.2):
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.5) * np.minimum(t / 0.01, 1) * amp
def palma(amp=0.05):
    t = np.arange(int(0.12 * SR)) / SR; x = rng.standard_normal(len(t))
    x = np.convolve(x, [1, -0.9], "same"); return x * np.exp(-t * 45) * amp
def chocalho(amp=0.018):
    t = np.arange(int(0.06 * SR)) / SR; x = np.diff(rng.standard_normal(len(t) + 1)); return x * np.exp(-t * 60) * amp

# C – G – Am – F (Dó maior), 112 bpm, 1 compasso por acorde
BPM = CFG.get("bpm", 112); beat = 60 / BPM; bar = beat * 4
acordes = [[60, 64, 67, 72], [59, 62, 67, 71], [57, 60, 64, 69], [57, 60, 65, 69]]
raizes = [48, 43, 45, 41]
melodia = [[(0, 76), (1, 79), (2, 76), (3, 72)], [(0, 74), (1.5, 71), (2, 74), (3, 79)],
           [(0, 72), (1, 76), (2, 72), (3.5, 69)], [(0, 69), (1, 72), (2, 77), (3, 76)]]
ritmo = [0, 1, 1.5, 2, 3, 3.5]  # batida de ukulele: baixo-cima
k = 0; t0 = 0.0
while t0 < DUR + 1:
    ch = acordes[k % 4]
    for b in ritmo:
        for j, m in enumerate(ch):  # arrasta as cordas (strum)
            add(pl(m, dur=0.8, amp=0.07 if b % 1 else 0.09), t0 + b * beat + j * 0.012, pan=0.35 + 0.08 * j)
    add(baixo(raizes[k % 4], bar * 0.9), t0, 0.5); add(baixo(raizes[k % 4] + 7, beat * 1.2, 0.12), t0 + 2.5 * beat, 0.5)
    if (k // 4) % 2 == 1 or k >= 8:  # melodia entra depois da introdução e alterna
        for b, m in melodia[k % 4]: add(xilo(m), t0 + b * beat, 0.6)
    for b in (1, 3): add(palma(), t0 + b * beat, 0.45)
    for b in range(8): add(chocalho(0.02 if b % 2 else 0.012), t0 + b * beat / 2, 0.7)
    k += 1; t0 += bar

def verb(x, seed):
    ir_t = np.arange(int(1.2 * SR)) / SR; ir = np.random.default_rng(seed).standard_normal(len(ir_t)) * np.exp(-ir_t / 0.25)
    ir /= np.abs(ir).sum() / 5; N = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
    return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
L = 0.8 * L + 0.2 * verb(L, 1); R = 0.8 * R + 0.2 * verb(R, 2)
t = np.arange(n) / SR; fade = np.clip(np.minimum(t / 1.0, (DUR + 0.5 - t) / 2.0), 0, 1); L *= fade; R *= fade
def salva(path, a, b):
    st = np.stack([a, b], 1); st /= max(np.abs(st).max(), 1e-6) / 0.8
    o = wave.open(path, "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((st * 32767).astype(np.int16).tobytes()); o.close()
salva(sys.argv[2], L, R)

# ---------- efeitos ----------
E = (np.zeros(n), np.zeros(n))
def pop(amp=0.5, f0=500, f1=1100):
    t = np.arange(int(0.16 * SR)) / SR; f = f0 + (f1 - f0) * (t / t[-1]); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 28) * amp
def brilho(amp=0.22):
    out = np.zeros(int(1.0 * SR))
    for i, m in enumerate([84, 88, 91, 96, 100]):
        x = xilo(m, amp); s = int(i * 0.06 * SR); e = min(s + len(x), len(out)); out[s:e] += x[:e - s]
    return out
def passo(amp=0.12):
    t = np.arange(int(0.08 * SR)) / SR; return np.sin(2 * np.pi * 120 * t) * np.exp(-t * 50) * amp
def whoosh(amp=0.2, d=0.5):
    t = np.arange(int(d * SR)) / SR; x = rng.standard_normal(len(t)); x = np.convolve(x, np.ones(30) / 30, "same")
    return x * np.sin(np.pi * t / d) ** 2 * amp
for c in lt["cenas"]:
    if c["tipo"] == "abertura": add(brilho(0.3), c["falas"][0]["ini"] - 0.3, 0.5, E)
    if c["tipo"] == "entrada":
        for i in range(10): add(passo(), c["ini"] + 0.15 + i * 0.28, 0.4, E)
    if c["tipo"] in ("contar", "recapitular"):
        add(whoosh(), c["ini"], 0.5, E)
        for i, w in enumerate(c["contagem"]): add(pop(0.45, 450 + 60 * i, 1000 + 120 * i), w["ini"], 0.55, E)
        if c.get("depois"): add(brilho(), c["depois"][0]["ini"] - 0.05, 0.6, E)
    if c["tipo"] == "final":
        for i in range(3): add(brilho(0.25), c["ini"] + i * 0.25, 0.3 + 0.2 * i, E)
    # efeitos por cena (episódios de rotina): água, bolhas, escova, e brilho no "É assim que se faz!"
    ef = c.get("efeito"); a0, a1 = c["ini"] + 0.3, c["fim"] - 0.3
    if c.get("palavra"): add(whoosh(0.15, 0.4), c["ini"], 0.5, E)
    if ef == "agua" and a1 > a0:
        m = int((a1 - a0) * SR); x = np.convolve(rng.standard_normal(m), np.ones(6) / 6, "same")
        x *= (0.6 + 0.4 * np.sin(np.arange(m) / SR * 2 * np.pi * 7) ** 2) * np.clip(np.minimum(np.arange(m) / (0.3 * SR), (m - np.arange(m)) / (0.4 * SR)), 0, 1) * 0.10
        add(x, a0, 0.5, E)
    if ef == "bolhas":
        tt = a0
        while tt < a1: add(pop(0.12, rng.uniform(700, 1100), rng.uniform(1400, 2200)), tt, rng.uniform(0.3, 0.7), E); tt += rng.uniform(0.18, 0.45)
    if ef == "escova":
        tt = a0
        while tt < a1:
            m = int(0.16 * SR); x = np.diff(rng.standard_normal(m + 1)) * np.sin(np.linspace(0, np.pi, m)) * 0.05; add(x, tt, 0.55, E); tt += 0.22
    for f in c.get("falas", []):
        if "assim que se faz" in f["texto"]: add(brilho(0.3), f["ini"] - 0.05, 0.5, E)
        if f["texto"].startswith("Ptch"): add(whoosh(0.25, 0.35), f["ini"] + 0.1, 0.5, E)
        if f.get("acao") == "contar":   # a criança vira: "congela!"
            add(whoosh(0.3, 0.3), f["fim"] - 0.15, 0.5, E); add(pop(0.4, 900, 300), f["fim"] + 0.05, 0.5, E)
salva(sys.argv[3], *E)
print("ok trilha + efeitos", DUR)
