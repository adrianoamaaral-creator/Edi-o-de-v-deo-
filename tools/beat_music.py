"""Batida original sintetizada (120 BPM) para reel de academia + whoosh/impacto nos cortes.
Uso: beat_music.py DURACAO cortes.json saida.wav   (cortes.json: lista de tempos em segundos)"""
import sys, json, wave, numpy as np
DUR = float(sys.argv[1]); CUTS = json.load(open(sys.argv[2])); OUT = sys.argv[3]
SR = 44100; BPM = 120; B = 60 / BPM; n = int(DUR * SR); L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(7); DROP = 2.0; OUTRO = 9.0

def add(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= n or i < 0: return
    e = min(n, i + len(sig)); s = sig[:e - i] * g
    L[i:e] += s * (1 - max(pan, 0)); R[i:e] += s * (1 + min(pan, 0))
def env(Ln, a=0.002, d=8.0):
    t = np.arange(Ln) / SR; return np.minimum(t / a, 1) * np.exp(-t * d)
def kick():
    Ln = int(0.45 * SR); t = np.arange(Ln) / SR; f = 45 + 110 * np.exp(-t * 28)
    return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7))
def clap():
    Ln = int(0.25 * SR); x = rng.standard_normal(Ln); y = np.zeros(Ln); a = 0
    for i in range(Ln): a += 0.55 * (x[i] - a); y[i] = x[i] - a
    e = np.zeros(Ln)
    for o in (0, 0.011, 0.022): j = int(o * SR); e[j:] += env(Ln - j, 0.001, 30)
    return y * e * 0.5
def hat(open_=False):
    Ln = int((0.18 if open_ else 0.05) * SR); x = rng.standard_normal(Ln); x = np.diff(np.concatenate([[0], x]))
    return x * env(Ln, 0.0005, 18 if open_ else 70) * 0.18
def bass(f, dur):
    Ln = int(dur * SR); t = np.arange(Ln) / SR; ph = 2 * np.pi * f * t
    s = np.tanh(1.8 * (np.sin(ph) + 0.35 * np.sin(2 * ph))); e = np.minimum(t / 0.01, 1) * np.minimum((dur - t) / 0.03, 1)
    return s * e * 0.38
def stab(fs, dur):
    Ln = int(dur * SR); t = np.arange(Ln) / SR; s = np.zeros(Ln)
    for f in fs:
        for dt in (-0.12, 0.0, 0.12):  # supersaw curto
            ph = (f * 2 ** (dt / 12) * t) % 1; s += 2 * ph - 1
    lp = np.zeros(Ln); a = 0; k = 0.18
    for i in range(Ln): a += k * (s[i] - a); lp[i] = a
    return lp * env(Ln, 0.004, 9) * 0.06
def riser(dur):
    Ln = int(dur * SR); t = np.arange(Ln) / SR; x = rng.standard_normal(Ln); y = np.zeros(Ln); a = 0
    for i in range(Ln): k = 0.01 + 0.5 * (i / Ln) ** 2; a += k * (x[i] - a); y[i] = a
    return y * (t / dur) ** 2 * 0.5
def whoosh():
    Ln = int(0.32 * SR); t = np.arange(Ln) / SR; x = rng.standard_normal(Ln); y = np.zeros(Ln); a = 0
    for i in range(Ln): k = 0.03 + 0.35 * (i / Ln); a += k * (x[i] - a); y[i] = a
    return y * np.sin(np.pi * t / t[-1]) ** 2 * 0.5
def impact():
    Ln = int(1.2 * SR); t = np.arange(Ln) / SR; f = 38 + 60 * np.exp(-t * 12)
    return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 3.2) * 0.9 + rng.standard_normal(Ln) * np.exp(-t * 14) * 0.25

K, C, H, HO = kick(), clap(), hat(), hat(True)
ROOTS = [55.0, 55.0, 43.65, 49.0]  # A, A, F, G (graves)
CH = [[220, 261.6, 329.6], [220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7]]
# intro (0–2 s): só batida abafada + hat, riser para o drop
for b in range(int(DROP / B)): add(K, b * B, 0.45)
for b in range(int(DROP / B) * 2): add(H, b * B / 2, 0.5)
add(riser(DROP), 0, 0.8)
# drop (2 s -> fim): batida cheia; no CTA (9 s) entra um impacto e a batida segue até o fade
t = DROP; bar = 0
while t < DUR - 1e-6:
    for b in range(4):
        tb = t + b * B
        if tb >= DUR - 0.05: break
        add(K, tb, 0.9)
        if b % 2 == 1: add(C, tb, 0.8)
        add(H, tb + B / 2, 0.8, 0.3); add(HO if b == 3 else H, tb + B / 2 + B / 4, 0.4, -0.3)
        add(bass(ROOTS[bar % 4] * (2 if b % 2 else 1), B * 0.48), tb + B / 2)
    add(stab(CH[bar % 4], 0.35), t, 1.0, 0.2); add(stab(CH[bar % 4], 0.35), t + 1.5 * B, 0.8, -0.2)
    t += 4 * B; bar += 1
add(riser(0.5), OUTRO - 0.5, 0.6); add(impact(), OUTRO, 0.8)
for c in CUTS:
    if abs(c - OUTRO) > 0.05: add(whoosh(), c - 0.2, 0.7)
mix = np.stack([L, R], 1)
f = np.minimum(1, (DUR - np.arange(n) / SR) / 0.4)[:, None]; mix *= f  # fade final
mix /= max(1e-9, np.abs(mix).max() / 0.89)
o = wave.open(OUT, "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()
