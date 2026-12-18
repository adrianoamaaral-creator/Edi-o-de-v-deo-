"""Trilha original animada (pop leve, 120 BPM): bumbo, palma, chimbal, baixo e acordes em pluck.
Sem direitos de terceiros. Uso: python3 tools/musica_animada.py SAIDA.wav DURACAO_SEGUNDOS
"""
import sys
import wave

import numpy as np

SR = 44100
BPM = 120
BEAT = 60 / BPM
out, dur = sys.argv[1], float(sys.argv[2])
n = int(SR * (dur + 1))
L = np.zeros(n)
R = np.zeros(n)
rng = np.random.default_rng(7)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(sig, t, pan=0.0, g=1.0):
    i = int(t * SR)
    if i >= n:
        return
    sig = sig[: n - i] * g
    L[i:i + len(sig)] += sig * (1 - pan)
    R[i:i + len(sig)] += sig * (1 + pan)


def env(d, a=0.004, k=8.0):
    t = np.arange(int(d * SR)) / SR
    return np.minimum(t / a, 1) * np.exp(-k * t), t


def kick():
    e, t = env(0.35, 0.002, 9)
    f = 50 + 110 * np.exp(-35 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * e * 0.9


def clap():
    e, t = env(0.22, 0.002, 22)
    s = rng.standard_normal(len(t))
    s = np.convolve(s, np.ones(6) / 6, "same") - np.convolve(s, np.ones(40) / 40, "same")
    return s * e * 0.55


def hat(d=0.05):
    e, t = env(d, 0.001, 70)
    s = rng.standard_normal(len(t))
    s = s - np.convolve(s, np.ones(4) / 4, "same")
    return s * e * 0.22


def pluck(m, d=0.45):
    e, t = env(d, 0.003, 7)
    f = hz(m)
    s = (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * f * t)) + 0.3 * np.sin(4 * np.pi * f * t)
    return s * e * 0.12


def bass(m, d):
    e, t = env(d, 0.005, 3)
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    return s * e * 0.35


# Fmaj7 – Am7 – Dm7 – Bbmaj7
CH = [(41, [65, 69, 72, 76]), (45, [64, 67, 69, 72]), (38, [62, 65, 69, 72]), (46, [62, 65, 69, 74])]
BAR = 4 * BEAT
nbars = int(dur / BAR) + 2
for b in range(nbars):
    t0 = b * BAR
    root, notes = CH[b % 4]
    intro = b == 0
    for k in range(4):
        tb = t0 + k * BEAT
        if not intro or k >= 2:
            add(kick(), tb, 0, 1.0)
        if k in (1, 3) and not intro:
            add(clap(), tb, 0.05, 1.0)
        for h in (0, 0.5):
            add(hat(0.04 if h == 0 else 0.07), tb + h * BEAT, 0.3, 0.8 if h else 0.5)
    # baixo em colcheias com pausa
    for k, off in enumerate([0, 1.5, 2, 3, 3.5]):
        add(bass(root + (12 if k == 4 else 0), 0.42), t0 + off * BEAT, 0, 1.0 if not intro else 0.6)
    # arpejo em pluck
    seq = notes + notes[::-1]
    for k in range(8):
        add(pluck(seq[k] + 12, 0.35), t0 + k * BEAT / 2, (-0.4 if k % 2 else 0.4), 1.0)

mix = np.stack([L, R], 1)
# sidechain simples: abaixa tudo menos o bumbo logo após cada batida
t_all = np.arange(n) / SR
duck = 1 - 0.35 * np.exp(-((t_all % BEAT) / 0.09))
mix *= duck[:, None]
mix = np.tanh(mix * 1.4) / 1.4
mix = mix[: int(dur * SR)]
fade = int(1.5 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.89
pcm = (mix * 32767).astype(np.int16)
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
