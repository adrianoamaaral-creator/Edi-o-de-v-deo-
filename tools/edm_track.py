"""Faixa eletrônica original (128 BPM, Lá menor: Am-F-C-G) para o reel de inauguração.
Build de 2 compassos (filtro abrindo, caixa acelerando, riser) -> drop com kick 4x4, sidechain "pumping",
supersaw, baixo no contratempo, arpejo com delay, palmas com reverb. Whoosh leve em cada corte.
Uso: edm_track.py DURACAO DROP cortes.json saida.wav [OUTRO]   (OUTRO: a partir daí, final com acorde longo e pancada)"""
import sys, json, wave, numpy as np
from scipy import signal
DUR, DROP = float(sys.argv[1]), float(sys.argv[2]); CUTS = json.load(open(sys.argv[3])); OUT = sys.argv[4]
OUTRO = float(sys.argv[5]) if len(sys.argv) > 5 else None
SR = 44100; BPM = 128; B = 60 / BPM; N = int(DUR * SR) + SR; rng = np.random.default_rng(11)
def z(): return np.zeros((N, 2))
bus = {k: z() for k in ("kick", "drums", "music", "fx", "verb")}
def add(name, sig, t, g=1.0, pan=0.0, verb=0.0):
    i = int(round(t * SR))
    if i >= N or i < 0: return
    if sig.ndim == 1: sig = np.stack([sig * (1 - max(pan, 0)), sig * (1 + min(pan, 0))], 1)
    e = min(N, i + len(sig)); bus[name][i:e] += sig[:e - i] * g
    if verb: bus["verb"][i:e] += sig[:e - i] * g * verb
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, fc, o=2): return signal.sosfilt(signal.butter(o, min(fc, SR / 2.2), "low", fs=SR, output="sos"), x, axis=0)
def hp(x, fc, o=2): return signal.sosfilt(signal.butter(o, fc, "high", fs=SR, output="sos"), x, axis=0)
def note(n): return 440 * 2 ** ((n - 69) / 12)

# ---------- instrumentos ----------
def kick(g=1.0):
    t = tt(0.5); f = 48 + 170 * np.exp(-t * 32); body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
    click = hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 300) * 0.5
    return np.tanh(2.5 * body + click) * g
def clap():
    t = tt(0.35); x = signal.sosfilt(signal.butter(2, [900, 3500], "band", fs=SR, output="sos"), rng.standard_normal(len(t)))
    e = np.zeros(len(t))
    for o in (0, 0.009, 0.019, 0.03): j = int(o * SR); e[j:] += np.exp(-np.arange(len(t) - j) / SR * (60 if o < 0.03 else 18))
    return x * e * 0.9
def snare():
    t = tt(0.18); tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 35) * 0.6
    nz = hp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 28) * 0.7; return tone + nz
def hat(d=0.045, dec=90):
    t = tt(d); return hp(rng.standard_normal(len(t)), 7000, 4) * np.exp(-t * dec) * 0.5
def saw_stack(freqs, d, voices=7, spread=0.22):
    t = tt(d); L = np.zeros(len(t)); R = np.zeros(len(t))
    for f in freqs:
        for v in range(voices):
            det = (v - (voices - 1) / 2) / ((voices - 1) / 2) * spread; ph0 = rng.random()
            w = 2 * ((f * 2 ** (det / 12) * t + ph0) % 1) - 1; p = (v / (voices - 1)) * 2 - 1
            L += w * (1 - p) * 0.5; R += w * (1 + p) * 0.5
    return np.stack([L, R], 1) / (voices * len(freqs)) * 2.2
def bass_note(f, d):
    t = tt(d); saw = 2 * ((f * t) % 1) - 1; sub = np.sin(2 * np.pi * f / 2 * t)
    e = np.minimum(t / 0.004, 1) * np.minimum((d - t) / 0.02, 1)
    return (lp(saw, 900) * 0.55 + sub * 0.8) * e
def pluck(f, d=0.22):
    t = tt(d); w = 2 * ((f * t) % 1) - 1 + 0.5 * (2 * ((f * 1.005 * t) % 1) - 1)
    return lp(w, 3800) * np.exp(-t * 14) * 0.4
def crash():
    t = tt(2.2); return hp(rng.standard_normal(len(t)), 5000, 2) * np.exp(-t * 2.2) * 0.35
def impact():
    t = tt(1.6); f = 32 + 90 * np.exp(-t * 9); boom = np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 2.6)
    return boom * 0.9 + lp(rng.standard_normal(len(t)), 1200) * np.exp(-t * 10) * 0.5
def riser(d):
    t = tt(d); x = rng.standard_normal(len(t)); out = np.zeros(len(t)); blk = 2048
    for i in range(0, len(t), blk):
        fc = 300 + 9000 * (i / len(t)) ** 2.2; out[i:i + blk] = signal.sosfilt(signal.butter(2, [fc * 0.6, min(fc * 1.6, 20000)], "band", fs=SR, output="sos"), x[i:i + blk])
    sweep = np.sin(2 * np.pi * np.cumsum(200 + 1400 * (t / d) ** 2) / SR) * 0.15
    return (out * 1.4 + sweep) * (t / d) ** 2
def whoosh():
    t = tt(0.35); x = rng.standard_normal(len(t)); out = np.zeros(len(t)); blk = 1024
    for i in range(0, len(t), blk):
        fc = 600 + 5000 * (i / len(t)); out[i:i + blk] = signal.sosfilt(signal.butter(2, [fc * 0.5, fc * 1.5], "band", fs=SR, output="sos"), x[i:i + blk])
    return out * np.sin(np.pi * t / t[-1]) ** 2 * 0.6

PROG = [([57, 60, 64, 69], 33), ([53, 57, 60, 65], 29), ([48, 52, 55, 60], 36), ([55, 59, 62, 67], 31)]  # (acorde, baixo MIDI)
ARP = [0, 1, 2, 3, 2, 1, 3, 2]
bar_len = 4 * B
def chord_at(t): return PROG[int(max(t - DROP, 0) // bar_len) % 4] if t >= DROP else PROG[int(t // bar_len) % 4]

# ---------- BUILD (0 -> DROP) ----------
nb = int(round(DROP / B))
for b in range(nb):
    tb = b * B
    if b < nb - 1: add("kick", lp(kick(0.75), 400 + 1200 * b / nb), tb)
    add("drums", hat(), tb + B / 2, 0.5, 0.2)
# caixa acelerando no 2º compasso
t = DROP - bar_len; step = B
while t < DROP - B / 2 - 1e-6:
    prog = (t - (DROP - bar_len)) / bar_len; add("drums", snare(), t, 0.25 + 0.6 * prog, 0, 0.3)
    step = B if prog < 0.25 else (B / 2 if prog < 0.5 else B / 4 if prog < 0.75 else B / 8); t += step
# acordes filtrados abrindo
for k in range(int(DROP // bar_len) + 1):
    t0 = k * bar_len
    if t0 >= DROP: break
    ch, _ = PROG[k % 4]; d = min(bar_len, DROP - B / 2 - t0); s = saw_stack([note(n) for n in ch], d)
    fc0 = 500 + 2500 * (t0 / DROP); s = lp(s, fc0); s *= np.minimum(tt(d) / 0.3, 1)[:, None]
    add("music", s, t0, 0.55, 0, 0.5)
for i in range(int(DROP / (B / 2))):
    tb = i * B / 2
    if tb >= DROP - B / 2: break
    ch, _ = chord_at(tb); add("music", lp(pluck(note(ch[ARP[i % 8]] + 12)), 1200 + 4000 * tb / DROP), tb, 0.5, 0.3 * (1 if i % 2 else -1), 0.4)
add("fx", riser(DROP - B / 2), 0, 0.7)

# ---------- DROP ----------
t = DROP; i = 0; END_DROP = OUTRO if OUTRO else DUR
while t < END_DROP - 1e-6:
    k = int(round((t - DROP) / B)); add("kick", kick(), t)
    if k % 2 == 1: add("drums", clap(), t, 0.8, 0, 0.35)
    for s16 in range(4):
        add("drums", hat(0.12, 30) if s16 == 2 else hat(), t + s16 * B / 4, (0.55 if s16 == 2 else 0.28), 0.35 if s16 % 2 else -0.25)
    ch, bn = chord_at(t)
    add("music", bass_note(note(bn + 12), B / 2 * 0.9), t + B / 2, 0.85)
    for s8 in range(2):
        add("music", pluck(note(ch[ARP[(i * 2 + s8) % 8]] + 12)), t + s8 * B / 2, 0.45, 0.35 * (1 if s8 else -1), 0.45)
    if (t - DROP) % bar_len < 1e-6 or abs((t - DROP) % bar_len - bar_len) < 1e-6:
        d = min(bar_len, END_DROP - t); add("music", lp(saw_stack([note(n) for n in ch] + [note(ch[0] - 12)], d), 7000), t, 0.75, 0, 0.35)
    t += B; i += 1
add("fx", impact(), DROP, 0.9); add("fx", crash(), DROP, 0.8)
if OUTRO:  # final: pancada + acorde longo abrindo, kick só no 1º tempo, palmas espaçadas
    add("fx", riser(bar_len / 2), OUTRO - bar_len / 2, 0.5); add("fx", impact(), OUTRO, 1.0); add("fx", crash(), OUTRO, 0.9)
    d = DUR - OUTRO; ch = PROG[0][0]; pad = saw_stack([note(n) for n in ch] + [note(ch[0] - 12)], d)
    pad = lp(pad, 5000) * (np.exp(-tt(d) * 0.6))[:, None]; add("music", pad, OUTRO, 0.8, 0, 0.6)
    add("music", bass_note(note(PROG[0][1]), min(d, 1.5)) * np.exp(-tt(min(d, 1.5)) * 1.5), OUTRO, 1.0)
    add("kick", kick(), OUTRO); add("drums", clap(), OUTRO + 2 * B, 0.6, 0, 0.6); add("kick", kick(0.8), OUTRO + bar_len)
    for j in range(int(d / (B / 2))): add("drums", hat(), OUTRO + j * B / 2 + B / 4, 0.25, 0.3)
for c in CUTS:
    if c > DROP + 0.1: add("fx", whoosh(), c - 0.25, 0.35)
    if abs(((c - DROP) / bar_len) - round((c - DROP) / bar_len)) < 1e-3 and c > DROP + 0.1: add("fx", crash(), c, 0.45)

# ---------- mix ----------
# sidechain: tudo menos o kick "respira" com o bumbo a partir do drop
sc = np.ones(N); tb = DROP
while tb < END_DROP:
    i0 = int(tb * SR); seg = np.arange(min(int(B * SR), N - i0)) / SR; sc[i0:i0 + len(seg)] = 1 - 0.72 * np.exp(-seg * 11); tb += B
ir_t = np.arange(int(1.6 * SR)) / SR
ir = np.stack([rng.standard_normal(len(ir_t)), rng.standard_normal(len(ir_t))], 1) * np.exp(-ir_t * 3.2)[:, None]; ir = lp(ir, 6000) * 0.035
verb = np.stack([signal.fftconvolve(hp(bus["verb"][:, c], 250), ir[:, c])[:N] for c in range(2)], 1)
# delay de 3/16 no grupo musical
dl = int(0.75 * B * SR); music = bus["music"].copy(); music[dl:] += np.roll(bus["music"], 0, 0)[:-dl][:, ::-1] * 0.22
mix = bus["kick"] * 0.95 + (bus["drums"] * 0.75 + music * 0.6 + verb) * sc[:, None] + bus["fx"] * 0.7
mix = hp(mix, 28)
mix = mix[:int(DUR * SR)]; n = len(mix); fade = np.minimum(1, (DUR - np.arange(n) / SR) / 0.5)[:, None]; mix *= fade
mix = np.tanh(mix / np.abs(mix).max() * 1.6) / np.tanh(1.6) * 0.92
o = wave.open(OUT, "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()
