"""Reel de academia em estilo criador de conteúdo: abre no letreiro/fachada, cortes no tempo da batida (120 BPM),
punch-in e flash nos cortes, tremidinha no impacto e legenda palavra a palavra.
Entrada: clipes já convertidos para SDR 1080x1920@30 (ver tools/academia_render.sh).
Uso: academia_reel.py SDR_DIR - [PREVIEW_DIR]   (sem preview: frames RGB24 1080x1920@30 em stdout)
Env: CUTS_OUT=arquivo.json (salva os tempos dos cortes)   PREV_TS=0.5,2.1,...   DUR_ONLY=1"""
import sys, os, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SD = sys.argv[1]; PREVIEW = sys.argv[3] if len(sys.argv) > 3 else None
W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
FONT2 = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
YEL = (255, 214, 10); WHITE = (255, 255, 255); BLACK = (0, 0, 0)

# (clipe, início na fonte, duração na saída, velocidade, movimento)
# movimento: "push" zoom lento para dentro | "pull" zoom para fora | "pan" leve deslocamento | "still"
SEGS = [("IMG_8531", 0.00, 2.00, 1.00, "push"),   # letreiro na fachada (gancho)
        ("IMG_8249", 0.40, 1.50, 1.50, "pan"),    # porta de vidro com a logo
        ("IMG_8250", 0.00, 1.50, 1.50, "push"),   # área de musculação
        ("IMG_8250", 4.10, 1.00, 1.50, "still"),  # (jump cut)
        ("IMG_8526", 0.20, 1.50, 1.60, "push"),   # sala de bike, janela
        ("IMG_8526", 3.50, 1.50, 1.60, "pull"),   # chevrons em neon
        ("IMG_8528", 0.00, 3.40, 0.85, "push")]   # logo em neon (final + CTA)
CUTS = []; t = 0
for s in SEGS[:-1]: t += s[2]; CUTS.append(round(t, 3))
DUR = round(t + SEGS[-1][2], 3)
if os.environ.get("CUTS_OUT"): json.dump(CUTS, open(os.environ["CUTS_OUT"], "w"))
if os.environ.get("DUR_ONLY"): print(DUR); sys.exit()

# legendas: (início, fim, [linhas]); palavra entre * vai em amarelo
CAPS = [(0.15, 2.00, ["VEM CONHECER", "ESSA *ACADEMIA*"]),
        (2.05, 3.50, ["JÁ NA *ENTRADA*", "OLHA ISSO"]),
        (3.55, 6.00, ["ÁREA DE", "*MUSCULAÇÃO*"]),
        (6.05, 9.00, ["E ESSA SALA", "DE *BIKE*?!"]),
        (9.25, DUR, ["MARCA QUEM", "VAI *TREINAR*", "COM VOCÊ"])]

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x):
    x = min(max(x, 0), 1); c = 2.2; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def word_img(word, size):
    hl = "*" in word; word = word.replace("*", ""); f = ImageFont.truetype(FONT, size)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); x0, y0, x1, y1 = d.textbbox((0, 0), word, font=f, stroke_width=10)
    pad = 30; im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    # sombra
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((pad - x0 + 6, pad - y0 + 10), word, font=f, fill=(0, 0, 0, 150), stroke_width=10, stroke_fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    dd.text((pad - x0, pad - y0), word, font=f, fill=(YEL if hl else WHITE) + (255,), stroke_width=10, stroke_fill=BLACK + (255,))
    return im
# pré-renderiza cada palavra com sua posição final
CAP_LAYOUT = []
for (a, b, lines) in CAPS:
    size = 112 if len(lines) <= 2 else 100; items = []; y = 1180 if len(lines) <= 2 else 1120; gap = -34
    while max(sum(word_img(w, size).width + gap for w in ln.split()) - gap for ln in lines) > 900: size -= 4
    k = 0
    for ln in lines:
        ims = [word_img(w, size) for w in ln.split()]
        tw = sum(i.width for i in ims) + gap * (len(ims) - 1); x = (W - tw) // 2; lh = max(i.height for i in ims)
        for im in ims:
            items.append((im, x + im.width // 2, y + lh // 2, a + 0.09 * k)); x += im.width + gap; k += 1
        y += lh - 52
    CAP_LAYOUT.append((a, b, items))

def draw_caps(fr, t):
    for a, b, items in CAP_LAYOUT:
        if not (a <= t < b): continue
        out = ease((b - t) / 0.12) if b < DUR else 1.0
        for im, cx, cy, t0 in items:
            p = (t - t0) / 0.16
            if p <= 0: continue
            sc = back(p) * (0.75 + 0.25 * out); k = min(1, p * 2) * out
            if k <= 0.01: continue
            w2, h2 = max(1, int(im.width * sc)), max(1, int(im.height * sc)); m = im.resize((w2, h2), Image.BILINEAR)
            if k < 0.999: m.putalpha(m.getchannel("A").point(lambda v: int(v * k)))
            fr.alpha_composite(m, (int(cx - w2 / 2), int(cy - h2 / 2)))

def read_seg(name, s0, dur, sp):
    nf = int(round(dur * FPS)); src_len = dur * sp
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{s0:.3f}", "-t", f"{src_len + 0.2:.3f}", "-i", f"{SD}/{name}.mp4",
           "-vf", f"setpts=(PTS-STARTPTS)/{sp},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); last = None
    for i in range(nf):
        buf = p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = Image.frombuffer("RGB", (W, H), buf)
        yield last
    p.stdout.close(); p.wait()

VIG = Image.new("L", (W, H), 0); ImageDraw.Draw(VIG).ellipse((-260, -200, W + 260, H + 200), fill=255)
VIG = VIG.filter(ImageFilter.GaussianBlur(220)).point(lambda v: int(255 - (255 - v) * 0.55))
DARK = Image.new("RGB", (W, H), (0, 0, 0))

def frames():
    t0 = 0.0; rnd = random.Random(3)
    for si, (name, s0, dur, sp, mov) in enumerate(SEGS):
        nf = int(round(dur * FPS))
        for i, im in enumerate(read_seg(name, s0, dur, sp)):
            t = t0 + i / FPS; lt = i / FPS; p = i / max(nf - 1, 1)
            z = {"push": 1.03 + 0.10 * p, "pull": 1.12 - 0.10 * p, "pan": 1.06, "still": 1.04}[mov]
            if si > 0: z += 0.16 * (1 - ease(lt / 0.22))  # punch-in na entrada do corte
            if si == len(SEGS) - 1: z += 0.05 * (1 - ease(lt / 0.5))
            dx = dy = 0
            if mov == "pan": dx = int(-40 + 80 * p)
            shake = 0
            if si > 0 and lt < 0.18: shake = 18 * (1 - lt / 0.18)
            if abs(t - 2.0) < 0.25 or abs(t - 9.0) < 0.3: shake = max(shake, 22 * (1 - min(abs(t - 2.0), abs(t - 9.0)) / 0.3))
            if shake: dx += int(rnd.uniform(-shake, shake)); dy += int(rnd.uniform(-shake, shake))
            cw, ch = W / z, H / z
            cx = min(max(W / 2 - dx / z, cw / 2), W - cw / 2); cy = min(max(H / 2 - dy / z, ch / 2), H - ch / 2)
            fr = im.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
            fr = Image.composite(fr, DARK, VIG).convert("RGBA")
            # flash branco nos cortes (2 quadros) e mais forte no drop / CTA
            fl = 0
            if si > 0 and lt < 0.1: fl = 0.55 * (1 - lt / 0.1)
            if si in (1, len(SEGS) - 1) and lt < 0.17: fl = 0.85 * (1 - lt / 0.17)
            if fl > 0: fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), fl)
            draw_caps(fr, t)
            if t > DUR - 0.35: fr = Image.blend(fr, Image.new("RGBA", (W, H), (0, 0, 0, 255)), (t - (DUR - 0.35)) / 0.35)
            yield t, fr.convert("RGB")
        t0 += dur

if PREVIEW:
    ts = [float(x) for x in os.environ.get("PREV_TS", "0.6,1.9,2.4,4.0,5.3,6.6,8.0,10.5").split(",")]; os.makedirs(PREVIEW, exist_ok=True)
    for t, fr in frames():
        for x in ts:
            if abs(t - x) < 0.5 / FPS: fr.save(f"{PREVIEW}/f_{x:05.2f}.jpg", quality=88)
else:
    out = sys.stdout.buffer
    for _, fr in frames(): out.write(fr.tobytes())
