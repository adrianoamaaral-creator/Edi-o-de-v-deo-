"""Monta o timeline.json do vídeo de história a partir de uma narração gravada.
Os trechos de fala (início/fim + texto) vêm de transcribe.py, agrupados por beat em SEGMENTOS.json.
Uso: historia_sync.py roteiro.json SEGMENTOS.json saida_timeline.json"""
import sys, json, re
ROT = json.load(open(sys.argv[1])); rot = ROT["beats"]; sg = json.load(open(sys.argv[2])); OUT = sys.argv[3]
def weight(w):
    v = len(re.findall(r"[aeiouáéíóúâêôãõà]+", w.lower())) or 1
    return v + 0.15 * len(w)
GAP = {".": 1.6, ",": 0.9, "?": 1.6, "!": 1.6}
spoken = [b for b in rot if b.get("text")]; assert len(spoken) == len(sg["beats"]), "nº de beats diferente"
tl = []; starts = [segs[0][0] for segs in sg["beats"]]
for i, (b, segs) in enumerate(zip(spoken, sg["beats"])):
    words = []
    for s0, s1, txt in segs:
        a, z = s0 + 0.12, s1 - 0.22          # transcribe.py adiciona folga nas pontas
        ws = txt.split(); gaps = [GAP.get(w[-1], 0) if j < len(ws) - 1 else 0 for j, w in enumerate(ws)]
        tot = sum(weight(w) for w in ws) + sum(gaps); c = a; k = (z - a) / tot
        for w, g in zip(ws, gaps):
            d = weight(w) * k; words.append([w, round(c, 3), round(c + d, 3)]); c += d + g * k
    t0 = 0.0 if i == 0 else starts[i] - 0.1
    t1 = starts[i + 1] - 0.1 if i + 1 < len(spoken) else sg["cut"]
    tl.append(dict(b, text=" ".join(s[2] for s in segs), t0=round(t0, 3), t1=round(t1, 3), words=words))
end = [b for b in rot if not b.get("text")][0]
dur = sg["cut"] + sg["end_pause"]; tl.append(dict(end, t0=sg["cut"], t1=dur, words=[]))
json.dump(dict(dur=round(dur, 3), beats=tl, noite=ROT.get("noite", "1"), proxima=ROT.get("proxima", "NOITE 2")), open(OUT, "w"), ensure_ascii=False, indent=1); print("duração", dur)
