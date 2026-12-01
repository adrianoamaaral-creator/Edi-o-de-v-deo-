"""Tira as pausas de uma narração e recalcula os tempos das palavras.

Uso: python3 tools/cortar_pausas.py PASTA
A PASTA precisa ter: original.m4a, sil.txt (silencedetect: início fim por linha) e palavras.json.
Gera: voz_corte.wav e cortes.json (trechos mantidos + palavras com tempos novos 'ns'/'ne').
Cada trecho mantido ganha 0,06 s antes e 0,10 s depois (pausa final ~0,16 s), com fade de 10 ms.
"""
import json
import os
import subprocess
import sys

pasta = sys.argv[1]
orig = os.path.join(pasta, "original.m4a")
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", orig],
                           capture_output=True, text=True).stdout)
sil = [tuple(map(float, l.split())) for l in open(os.path.join(pasta, "sil.txt")) if len(l.split()) == 2]
PRE, POS = 0.06, 0.10
keep, cur = [], 0.0
for s, e in sil:
    a, b = max(cur, 0.0), min(s + POS, dur)
    if b > a + 0.05:
        keep.append((round(a, 3), round(b, 3)))
    cur = e - PRE
if cur < dur:
    keep.append((round(cur, 3), round(dur, 3)))
merged = []
for a, b in keep:
    if merged and a <= merged[-1][1]:
        merged[-1] = (merged[-1][0], max(merged[-1][1], b))
    else:
        merged.append((a, b))
keep = [k for k in merged if k[1] - k[0] > 0.12]


def novo(t):
    acc = 0.0
    for a, b in keep:
        if t < a:
            return acc
        if t <= b:
            return acc + (t - a)
        acc += b - a
    return acc


words = json.load(open(os.path.join(pasta, "palavras.json")))
for w in words:
    w["ns"], w["ne"] = round(novo(w["s"]), 2), round(novo(w["e"]), 2)
total = sum(b - a for a, b in keep)
json.dump({"keep": keep, "total": total, "words": words}, open(os.path.join(pasta, "cortes.json"), "w"), ensure_ascii=False)

lines = []
for i, (a, b) in enumerate(keep):
    d = b - a
    lines.append(f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,"
                 f"afade=t=out:st={d - 0.01:.3f}:d=0.01[a{i}];")
lines.append("".join(f"[a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[v]")
script = os.path.join(pasta, "corte.txt")
open(script, "w").write("\n".join(lines))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", orig, "-filter_complex_script", script, "-map", "[v]",
                "-ar", "48000", "-ac", "1", os.path.join(pasta, "voz_corte.wav")], check=True)
print(f"original {dur:.2f}s → sem pausas {total:.2f}s ({len(keep)} trechos)")
print(" ".join(f"{i}:{w['w']}@{w['ns']}" for i, w in enumerate(words)))
