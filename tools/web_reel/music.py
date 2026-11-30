"""Trilha original animada (~104 bpm) + efeitos (clique, "whoosh" nos giros e cortes) para o reel "web de prueba".
Uso: music.py saida.wav [timeline.json]"""
import sys, json, os, wave, numpy as np
TL = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "timeline.json")))
SR = 44100; DUR = TL["duration"]; n = int(DUR * SR); t = np.arange(n) / SR
L = np.zeros(n); R = np.zeros(n); rng = np.random.default_rng(11)
BPM = 104; beat = 60 / BPM
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, st, pan=.5, g=1.0):
    s = int(st * SR); e = min(s + len(sig), n)
    if s >= n or e <= s: return
    L[s:e] += sig[:e - s] * g * (1 - pan) * 2 ** .5 * .7; R[s:e] += sig[:e - s] * g * pan * 2 ** .5 * .7
def env(d, a=.005, r=None):
    tt = np.arange(int(d * SR)) / SR; return tt, np.minimum(tt / a, 1) * (np.exp(-tt / r) if r else 1)
def kick():
    tt, e = env(.35, .002, .12); f = 50 + 90 * np.exp(-tt * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * e * .9
def clap():
    tt, e = env(.25, .001, .06); return rng.normal(0, 1, len(tt)) * e * .25
def hat(o=False):
    tt, e = env(.2 if o else .05, .001, .05 if o else .012); x = rng.normal(0, 1, len(tt)); return np.diff(x, prepend=0) * e * .12
def pluck(m, d=.5, g=.16):
    tt, e = env(d, .003, .18); f = hz(m)
    return (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * 2 * f * tt) + .12 * np.sin(2 * np.pi * 3 * f * tt)) * e * g
def pad(ms, d):
    tt = np.arange(int(d * SR)) / SR; e = np.minimum(tt / .3, 1) * np.minimum((d - tt) / .3, 1)
    return sum(np.sin(2 * np.pi * hz(m) * tt * (1 + .002 * j)) for j, m in enumerate(ms)) * e * .035
def bass(m, d):
    tt, e = env(d, .004, .35); f = hz(m); return (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt)) * e * .32
# progressão (Lá menor -> tom pop leve): Am – F – C – G
CH = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]; BS = [45, 41, 36, 43]
bar = 4 * beat; start = 0.0; b = 0
end_music = TL["shots"][-1]["t1"]
while start < end_music:
    ch = CH[b % 4]; add(pad([m + 12 for m in ch], bar + .2), start)
    for k in range(4):
        st = start + k * beat
        add(kick(), st, .5, .9 if b > 0 or k > 1 else .5)
        if k in (1, 3): add(clap(), st, .55)
        add(hat(), st + beat / 2, .62); add(hat(), st, .4, .6)
        add(bass(BS[b % 4], beat * .9), st + (beat / 2 if k % 2 else 0))
    patt = [0, 2, 1, 2, 0, 2, 1, 2]
    for k, ix in enumerate(patt):
        if rng.random() < .85: add(pluck(ch[ix] + 24, .4, .09), start + k * beat / 2 + .005, .3 + .4 * rng.random())
    start += bar; b += 1
# efeitos
def click():
    tt, e = env(.04, .0005, .006); return (np.sin(2 * np.pi * 2400 * tt) * .6 + rng.normal(0, .5, len(tt))) * e * .5
def whoosh(d=.35):
    tt = np.arange(int(d * SR)) / SR; x = rng.normal(0, 1, len(tt)); y = np.zeros_like(x); a = 0
    c = .02 + .25 * np.sin(np.pi * tt / d)               # filtro passa-baixa que abre e fecha
    for i in range(len(x)): a += c[i] * (x[i] - a); y[i] = a
    return y * np.sin(np.pi * tt / d) ** 2 * .45
for c in TL["clicks"]: add(click(), c, .5, 1.0)
for _, tf in TL["flips"]: add(whoosh(.45), tf, .45, .7)
add(whoosh(.45), TL["hook_flip"], .5, .7)
for s in TL["shots"][1:]: add(whoosh(.3), s["t0"] - .12, .5, .45)
# reverb curto, fade final, normalização
ir = rng.normal(0, 1, int(.8 * SR)) * np.exp(-np.arange(int(.8 * SR)) / SR / .22) * .015
L = L + np.convolve(L, ir)[:n]; R = R + np.convolve(R, ir[::-1])[:n]
fade = np.clip((DUR - t) / 1.2, 0, 1); L *= fade; R *= fade
st = np.stack([L, R], 1); st /= np.abs(st).max() / .89
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
