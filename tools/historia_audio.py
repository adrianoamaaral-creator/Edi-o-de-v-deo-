"""Trilha de suspense + efeitos para o vídeo de história (tudo sintetizado, original).
Uso: historia_audio.py timeline.json saida.wav"""
import sys, json, re, wave, numpy as np
TL = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SR = 44100; DUR = TL["dur"]
n = int(DUR * SR); t = np.arange(n) / SR; L = np.zeros(n); R = np.zeros(n); rng = np.random.default_rng(5)
def norm(w): return re.sub(r"[^\wà-ú]", "", w.lower())
def wt(b, w):
    for ww, a, _ in b["words"]:
        if norm(ww) == w: return a
    return b["t0"]
def add(sig, at, pan=0.5, g=1.0):
    s = int(at * SR); e = min(s + len(sig), n)
    if s >= n or s < 0: return
    L[s:e] += sig[: e - s] * (1 - pan) * g * 1.414; R[s:e] += sig[: e - s] * pan * g * 1.414
def lpf(x, a):  # versão rápida (vetorizada por blocos) do passa-baixa
    k = int(1 / a); c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([np.full(k - 1, y[0]), y])
# drone grave
lfo = 0.6 + 0.4 * np.sin(2 * np.pi * t / 9.0)
dr = (np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 55.4 * t) * 0.4 + np.sin(2 * np.pi * 82.6 * t) * 0.18 + np.sin(2 * np.pi * 110.3 * t) * 0.08) * lfo
noise = lpf(rng.normal(0, 1, n), 1 / 60) * 1.2
L += (dr * 0.09 + noise * 0.05); R += (dr * 0.09 + np.roll(noise, 3000) * 0.05)
for b in TL["beats"]:
    s, t0, t1 = b["scene"], b["t0"], b["t1"]
    seg = np.arange(int((t1 - t0) * SR)) / SR
    if s.startswith("counter") or s in ("coffee", "door", "woman", "final"):   # zumbido de lâmpada fluorescente
        hum = (np.sin(2 * np.pi * 120 * seg) + 0.4 * np.sin(2 * np.pi * 240 * seg) + 0.2 * np.sin(2 * np.pi * 360 * seg)) * 0.012
        add(hum * np.minimum(1, np.minimum(seg / 0.05, (seg[-1] - seg) / 0.05 + 1e-3)), t0)
    if b.get("card"):   # impacto do card
        k = np.arange(int(1.6 * SR)) / SR; f = 40 + 60 * np.exp(-k * 5)
        boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 2.2) * 0.55
        hit = lpf(rng.normal(0, 1, len(k)), 1 / 8) * np.exp(-k * 12) * 0.5
        add(boom + hit, t0 - 0.02)
        sw = np.arange(int(0.6 * SR)) / SR; swell = lpf(rng.normal(0, 1, len(sw)), 1 / 20) * (sw / 0.6) ** 3 * 0.35
        add(swell, t0 - 0.6)
    for w in ("acender", "acendeu"):
        if s in ("pump3", "counter_lit") and any(norm(x[0]) == w for x in b["words"]):
            ton = wt(b, w); k = np.arange(int(0.6 * SR)) / SR
            gate = np.array([1.0 if (kk >= 0.45 or int(kk * 22) % 3 != 1) else 0.0 for kk in k])
            buzz = np.sign(np.sin(2 * np.pi * 100 * k)) * 0.06 * gate * np.exp(-np.maximum(k - 0.45, 0) * 6)
            clunk = np.sin(2 * np.pi * 70 * k) * np.exp(-k * 25) * 0.5
            add(lpf(buzz, 1 / 4) + clunk, ton, 0.6)
    if b.get("engine"):
        k = seg; env = np.minimum(1, np.minimum(k / 1.2, (k[-1] - k) / 1.2 + 1e-3))
        eng = (np.sin(2 * np.pi * 31 * k) + 0.6 * np.sin(2 * np.pi * 62 * k + np.sin(2 * np.pi * 7 * k))) * (0.7 + 0.3 * np.sin(2 * np.pi * 15.5 * k))
        add(eng * env * 0.12 * (0.35 if s == "counter_car" else 1.0), t0, 0.35)
    if b.get("bell"):
        tb = wt(b, "sininho") + 0.35; k = np.arange(int(2.5 * SR)) / SR
        bell = sum(a * np.sin(2 * np.pi * f * k) * np.exp(-k * d) for f, a, d in ((1760, 0.3, 2.2), (2640, 0.18, 3.0), (4170, 0.1, 5.0), (5230, 0.05, 7)))
        add(bell * (1 + 0.4 * np.sin(2 * np.pi * 7 * k)) * 0.5, tb, 0.6); add(bell * 0.25, tb + 0.28, 0.45)
    if s == "woman_close":
        k = seg; tone = (np.sin(2 * np.pi * 880 * k) + np.sin(2 * np.pi * 932.3 * k) + 0.5 * np.sin(2 * np.pi * 1318 * k)) * 0.03
        add(tone * np.minimum(1, k / 0.8) * np.minimum(1, (k[-1] - k) / 0.3 + 1e-3), t0, 0.5)
        k2 = np.arange(int(1.2 * SR)) / SR; add(lpf(rng.normal(0, 1, len(k2)), 1 / 12) * (k2 / 1.2) ** 3 * 0.4, t0 - 1.2)
    if s == "note_back":   # batimento cardíaco
        bt = t0
        while bt < t1:
            for off, g in ((0, 0.6), (0.22, 0.4)):
                k = np.arange(int(0.25 * SR)) / SR; add(np.sin(2 * np.pi * 48 * k) * np.exp(-k * 18) * g, bt + off)
            bt += 60 / 72
    if b.get("glitch"):
        gt = t0
        while gt < t1:
            p = (gt - t0) / (t1 - t0)
            if rng.random() < 0.25 + 0.6 * p:
                k = np.arange(int(rng.uniform(0.03, 0.15) * SR)); g = (rng.normal(0, 1, len(k)) * np.sign(np.sin(2 * np.pi * rng.uniform(200, 900) * k / SR))) * 0.12
                add(g, gt, rng.uniform(0.2, 0.8))
            gt += 0.12
    if b.get("ring"):   # telefone tocando (mesmo padrão do vídeo)
        end = wt(b, "atendeu") if any(norm(x[0]) == "atendeu" for x in b["words"]) else t0 + 3.2
        k = np.arange(int(1.05 * SR)) / SR; burst = (np.sin(2 * np.pi * 440 * k) + np.sin(2 * np.pi * 480 * k)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * k))) * 0.09
        burst *= np.minimum(1, np.minimum(k / 0.01, (k[-1] - k) / 0.01 + 1e-3)); rt = t0
        while rt < end: add(burst[: int(min(1.05, end - rt) * SR)], rt, 0.4 if s == "phone" else 0.25, 1.0 if s == "phone" else 0.5); rt += 1.6
    if b.get("knock"):  # batidas na porta
        kts = ([t0 + 0.2 + k * 1.7 + d for k in range(int((t1 - t0) / 1.7)) for d in (0, 0.22, 0.44)] if b.get("ghost")
               else [wt(b, "bateu") + d for d in (0.1, 0.35, 0.6, 1.2, 1.45)])
        k = np.arange(int(0.3 * SR)) / SR; knock = (np.sin(2 * np.pi * 95 * k) * 0.8 + lpf(rng.normal(0, 1, len(k)), 1 / 6) * 0.6) * np.exp(-k * 28) * 0.7
        for kt in kts: add(knock, kt, 0.5)
    if s == "pump3_off":
        k = np.arange(int(0.8 * SR)) / SR; ton = wt(b, "apagou")
        add(np.sign(np.sin(2 * np.pi * 100 * k)) * 0.05 * np.exp(-k * 5) + np.sin(2 * np.pi * 60 * k) * np.exp(-k * 18) * 0.6, ton, 0.6)
    if s == "end":
        k = np.arange(int(3 * SR)) / SR; f = 38 + 50 * np.exp(-k * 4)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-k * 1.2) * 0.7, t0)
# reverb simples
ir_n = int(1.4 * SR); ir = rng.normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR * 4.0); ir /= np.sqrt((ir ** 2).sum()) * 6
def conv(x):
    m = len(x) + ir_n; N = 1 << (m - 1).bit_length(); return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[: len(x)]
L = L + conv(L) * 0.5; R = R + conv(np.roll(R, 400)) * 0.5
fade = np.ones(n); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo); fade[: int(0.5 * SR)] = np.linspace(0, 1, int(0.5 * SR))
st = np.stack([L * fade, R * fade], 1); st = st / (np.abs(st).max() + 1e-9) * 0.9
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
print("ok", OUT)
