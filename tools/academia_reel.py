"""Reel de inauguração da academia em estilo criador de conteúdo: abre na fachada (nome da academia) e no letreiro (build),\n@ do personal no trecho da musculação,
título "INAUGURAÇÃO DA" + logomarca, e cortes no tempo da batida (128 BPM) com punch-in, flash e tremida. Sem legendas.
Entrada: clipes já convertidos para SDR 1080x1920@30 (ver tools/academia_render.sh).
Uso: academia_reel.py SDR_DIR - [PREVIEW_DIR]   (sem preview: frames RGB24 1080x1920@30 em stdout)
Env: CUTS_OUT=arquivo.json (salva os tempos dos cortes)   PREV_TS=0.5,2.1,...   DUR_ONLY=1"""
import sys, os, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SD = sys.argv[1]; PREVIEW = sys.argv[3] if len(sys.argv) > 3 else None
W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"

BPM = 128; B = 60 / BPM; BAR = 4 * B
# (clipe, início na fonte, duração na saída, velocidade, movimento)
# movimento: "push" zoom lento para dentro | "pull" zoom para fora | "pan" leve deslocamento | "still"
SEGS = [("IMG_8259", 0.00, 2 * BAR, 1.20, "push"),     # fachada à noite: nome da academia -> logo (abertura)
        ("IMG_8531", 0.00, BAR, 1.067, "push"),         # letreiro de perto + título "INAUGURAÇÃO DA" + logo
        ("IMG_8249", 0.40, BAR, 1.50, "pan"),            # DROP: porta de vidro com a logo
        ("IMG_8250", 0.00, BAR, 1.40, "push"),           # musculação (personal com a camisa) + @
        ("IMG_8250", 4.20, 2 * B, 1.40, "still"),        # (jump cut)
        ("IMG_8526", 0.20, 2 * B, 1.60, "push"),         # sala de bike, janela
        ("IMG_8526", 3.00, BAR, 1.60, "pull"),           # chevrons em neon
        ("IMG_8528", 0.00, 1.5 * BAR, 1.00, "push")]     # logo em neon (final)
TAG = "@vitorhugo_personaltrainer"; TAG_SEGS = (3, 4)   # marcação no trecho do rapaz com "MUSCULAÇÃO" na camisa
CUTS = []; t = 0
for s in SEGS[:-1]: t += s[2]; CUTS.append(round(t, 4))
DROP = CUTS[1]; DUR = round(t + SEGS[-1][2], 4); FINAL = CUTS[-1]
if os.environ.get("CUTS_OUT"): json.dump(CUTS, open(os.environ["CUTS_OUT"], "w"))
if os.environ.get("DUR_ONLY"): print(DUR, DROP); sys.exit()

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x):
    x = min(max(x, 0), 1); c = 2.0; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- título "INAUGURAÇÃO DA" + logomarca ----------
RED = (235, 28, 36)
def text_layer(t, size, fill, track):
    f = ImageFont.truetype(FONT, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(sum(d.textlength(c, font=f) + track for c in t) - track) + 80; asc, desc = f.getmetrics()
    im = Image.new("RGBA", (w, asc + desc + 80), (0, 0, 0, 0)); x = 40
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); dd = ImageDraw.Draw(im)
    for c in t:
        ds.text((x + 4, 48), c, font=f, fill=(0, 0, 0, 170)); dd.text((x, 40), c, font=f, fill=fill + (255,)); x += d.textlength(c, font=f) + track
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im); return sh
def logo_layer(h):
    m = Image.open(LOGO).getchannel("A"); w = int(m.width * h / m.height)
    a = m.resize((w * 2, h * 2), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: 0 if v < 90 else min(255, (v - 90) * 4)).resize((w, h), Image.LANCZOS)
    pad = 70; big = Image.new("L", (w + 2 * pad, h + 2 * pad), 0); big.paste(a, (pad, pad))
    glow = Image.new("RGBA", big.size, RED + (0,)); glow.putalpha(big.filter(ImageFilter.GaussianBlur(26)).point(lambda v: min(255, int(v * 1.6))))
    core = Image.new("RGBA", big.size, (255, 255, 255, 0)); core.putalpha(big); glow.alpha_composite(core); return glow
LOGO = os.environ.get("LOGO", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "academia", "logo_mask.png"))
T_INAUG = text_layer("INAUGURAÇÃO", 118, (255, 255, 255), 3); T_DA = text_layer("DA", 96, RED, 6); T_LOGO = logo_layer(560)
def put(fr, im, cx, cy, sc, k):
    if k <= 0.01: return
    w2, h2 = max(1, int(im.width * sc)), max(1, int(im.height * sc)); m = im.resize((w2, h2), Image.BILINEAR)
    if k < 0.999: m.putalpha(m.getchannel("A").point(lambda v: int(v * k)))
    fr.alpha_composite(m, (int(cx - w2 / 2), int(cy - h2 / 2)))
# (início do título, intervalo entre elementos) — no build (2º compasso) e no final sobre o neon
TITLES = [(CUTS[0], B), (FINAL + 2 * B, B / 2)]
def title_state(t):
    for ts, st in TITLES:
        end = DROP if ts < DROP else DUR + 1
        if ts <= t < end: return ts, st, end
    return None
def draw_title(fr, t):
    s = title_state(t)
    if not s: return
    ts, st, end = s; out = 1.0 if end > DUR else ease((end - t) / 0.08)
    for j, (im, cy) in enumerate([(T_INAUG, 600), (T_DA, 742), (T_LOGO, 1140)]):
        p = (t - ts - j * st) / (0.18 if j < 2 else 0.28)
        if p <= 0: continue
        sc = (1.35 - 0.35 * ease(p)) if j < 2 else back(p) * 1.0
        put(fr, im, W / 2, cy, sc, min(1, p * 2.5) * out)
def tag_layer():
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 46); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = int(d.textlength(TAG, font=f)); w, h = tw + 64, 92; ar = 22; pad = 30
    im = Image.new("RGBA", (w + 2 * pad, h + ar + 2 * pad), (0, 0, 0, 0)); sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 6, pad + w, pad + h + 6), 22, fill=(0, 0, 0, 120)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    dd = ImageDraw.Draw(im); dd.rounded_rectangle((pad, pad, pad + w, pad + h), 22, fill=(18, 18, 18, 225))
    cx = pad + w // 2; dd.polygon([(cx - ar, pad + h - 1), (cx + ar, pad + h - 1), (cx, pad + h + ar)], fill=(18, 18, 18, 225))  # setinha para baixo
    dd.text((cx, pad + h // 2), TAG, font=f, fill=(255, 255, 255, 255), anchor="mm"); return im
T_TAG = tag_layer()
def draw_tag(fr, si, lt, t):
    if si not in TAG_SEGS: return
    t0 = sum(SEGS[k][2] for k in range(TAG_SEGS[0])); t1 = t0 + sum(SEGS[k][2] for k in TAG_SEGS)
    p = (t - t0 - 0.12) / 0.22; out = ease((t1 - t) / 0.1)
    if p <= 0: return
    put(fr, T_TAG, W / 2 if si == TAG_SEGS[0] else W * 0.4, 540, back(p) * (0.85 + 0.15 * out), min(1, p * 2) * out)

def title_bg(t):
    """0..1: quanto o fundo fica desfocado/escurecido atrás do título."""
    s = title_state(t)
    if not s: return 0
    ts, _, end = s; return ease((t - ts) / 0.3) * (1.0 if end > DUR else ease((end - t) / 0.06))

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
            for hit in (DROP, FINAL) + tuple(ts + 2 * st for ts, st in TITLES):  # tremida no drop, no final e na batida da logo
                if 0 <= t - hit < 0.3: shake = max(shake, 24 * (1 - (t - hit) / 0.3))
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
            k = title_bg(t)
            if k > 0:
                bl = fr.resize((270, 480), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
                fr = Image.blend(fr, Image.blend(bl, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 0.5), k)
                for ts, st in TITLES:  # flash quando a logo bate
                    if 0 <= t - (ts + 2 * st) < 0.12: fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.6 * (1 - (t - ts - 2 * st) / 0.12))
            draw_title(fr, t); draw_tag(fr, si, lt, t)
            if t > DUR - 0.35: fr = Image.blend(fr, Image.new("RGBA", (W, H), (0, 0, 0, 255)), (t - (DUR - 0.35)) / 0.35)
            yield t, fr.convert("RGB")
        t0 += dur

if PREVIEW:
    ts = [float(x) for x in os.environ.get("PREV_TS", "0.5,1.8,3.3,4.5,5.2,6.5,8.0,9.0,12.0,15.0").split(",")]; os.makedirs(PREVIEW, exist_ok=True)
    for t, fr in frames():
        for x in ts:
            if abs(t - x) < 0.5 / FPS: fr.save(f"{PREVIEW}/f_{x:05.2f}.jpg", quality=88)
else:
    out = sys.stdout.buffer
    for _, fr in frames(): out.write(fr.tobytes())
