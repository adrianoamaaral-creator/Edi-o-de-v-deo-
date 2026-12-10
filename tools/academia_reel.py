"""Reel de inauguração da academia em estilo criador de conteúdo (128 BPM).
Abre na fachada e no letreiro com o título "INAUGURAÇÃO" + logo + "CORPO E SAÚDE ACADEMIA" (estilo do letreiro), drop com
cortes na batida e transições de impacto (zoom com desfoque radial, chicote lateral, giro, glitch RGB, flash),
@ do personal no 1º trecho em que ele aparece foto dele ao lado da logo e final com a queima de fogos na fachada.
Entrada: clipes já convertidos para SDR 1080x1920@30 (ver tools/academia_render.sh).
Uso: academia_reel.py SDR_DIR - [PREVIEW_DIR]   (sem preview: frames RGB24 1080x1920@30 em stdout)
Env: CUTS_OUT=arquivo.json (tempos dos cortes)   PREV_TS=0.5,2.1,...   DUR_ONLY=1 (imprime DURAÇÃO DROP OUTRO)
     PHOTO=foto final (padrão assets/academia/vitor_logo.jpg)   LOGO=máscara da logo"""
import sys, os, json, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SD = sys.argv[1]; PREVIEW = sys.argv[3] if len(sys.argv) > 3 else None
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
LOGO = os.environ.get("LOGO", f"{HERE}/../assets/academia/logo_mask.png")
PHOTO = os.environ.get("PHOTO", f"{HERE}/../assets/academia/vitor_logo.jpg")
BPM = 128; B = 60 / BPM; BAR = 4 * B
TAG = "@vitorhugo_personaltrainer"

# (clipe, início na fonte, duração na saída, velocidade, movimento, transição PARA o próximo, marcação (x0, x1, y) ou None)
# transições: zoom | drop (zoom + flash + tremida) | whipL | whipR | spinL | spinR | glitch | flash
SEGS = [("IMG_8259", 0.00, 2 * BAR, 1.20, "push", "zoom", None),            # fachada à noite: nome -> logo
        ("IMG_8531", 0.00, BAR, 1.067, "push", "drop", None),               # letreiro + INAUGURAÇÃO / logo / CORPO E SAÚDE ACADEMIA
        ("IMG_8533", 2.00, 2 * BAR, 1.33, "push", "whipL", None),           # DROP: vista de cima, academia lotada
        ("IMG_8252", 2.00, BAR, 1.50, "push", "spinR", None),               # salão cheio
        ("IMG_8250", 0.00, BAR, 1.40, "push", "glitch", (0.5, 0.5, 540)),   # personal andando (camisa MUSCULAÇÃO) + @
        ("IMG_8250", 4.20, 2 * B, 1.40, "still", "whipR", None),            # (jump cut)
        ("IMG_8257", 0.30, BAR, 1.65, "push", "spinL", None),               # personal colocando anilha
        ("IMG_8556", 0.00, BAR, 1.50, "push", "whipL", None),               # fileiras de aparelhos
        ("IMG_8530", 1.00, BAR, 1.60, "push", "glitch", None),              # equipe no mezanino
        ("IMG_8524", 0.00, BAR, 1.35, "push", "zoom", None),                # grafite -> logo na parede
        ("IMG_8526", 0.20, BAR, 1.55, "push", "flash", None),               # sala de bike
        ("PHOTO", 0.00, 2 * BAR, 1.00, "photo", "zoom", (0.66, 0.66, 600)), # foto do personal ao lado da logo + @
        ("IMG_2379", 1.80, 4 * BAR, 1.00, "push", None, None)]              # final: queima de fogos na fachada (com o som real)
FIREWORKS = SEGS[-1]
CUTS = []; t = 0
for s in SEGS[:-1]: t += s[2]; CUTS.append(round(t, 4))
DROP = CUTS[1]; DUR = round(t + SEGS[-1][2], 4); OUTRO = round(CUTS[-1] + 2 * BAR, 4)  # música: drop segue 2 compassos nos fogos, depois final
if os.environ.get("CUTS_OUT"): json.dump(CUTS, open(os.environ["CUTS_OUT"], "w"))
if os.environ.get("DUR_ONLY"): print(DUR, DROP, OUTRO, CUTS[-1], FIREWORKS[1]); sys.exit()

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x):
    x = min(max(x, 0), 1); c = 2.0; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def put(fr, im, cx, cy, sc, k):
    if k <= 0.01: return
    w2, h2 = max(1, int(im.width * sc)), max(1, int(im.height * sc)); m = im.resize((w2, h2), Image.BILINEAR)
    if k < 0.999: m.putalpha(m.getchannel("A").point(lambda v: int(v * k)))
    cx = min(max(cx, w2 / 2 + 10), W - w2 / 2 - 10)
    fr.alpha_composite(m, (int(cx - w2 / 2), int(cy - h2 / 2)))

# ---------- título "INAUGURAÇÃO" + logo + nome (só no letreiro, antes do drop) ----------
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
def sign_name():
    """'CORPO E SAÚDE / ACADEMIA' no estilo do letreiro da fachada: serifa larga em negrito, letras brancas iluminadas"""
    SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"; lines = [("CORPO E SAÚDE", 100), ("ACADEMIA", 76)]
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); ims = []
    for txt, sz in lines:
        f = ImageFont.truetype(SERIF, sz); x0, y0, x1, y1 = d.textbbox((0, 0), txt, font=f)
        im = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0); ImageDraw.Draw(im).text((4 - x0, 4 - y0), txt, font=f, fill=255)
        ims.append(im.resize((int(im.width * 1.18), im.height), Image.LANCZOS))  # letras mais largas, como no letreiro
    gap = 14; w = max(i.width for i in ims); h = sum(i.height for i in ims) + gap; pad = 50
    m = Image.new("L", (w + 2 * pad, h + 2 * pad), 0); m.paste(ims[0], (pad, pad)); m.paste(ims[1], (pad + 6, pad + ims[0].height + gap))
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", m.size, (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.8)))
    out.alpha_composite(sh, (5, 8))
    glow = Image.new("RGBA", m.size, RED + (0,)); glow.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, int(v * 1.2)))); out.alpha_composite(glow)
    edge = Image.new("RGBA", m.size, (255, 120, 140, 0)); edge.putalpha(m.filter(ImageFilter.MaxFilter(5))); out.alpha_composite(edge)
    core = Image.new("RGBA", m.size, (246, 250, 255, 0)); core.putalpha(m); out.alpha_composite(core); return out
T_INAUG = text_layer("INAUGURAÇÃO", 118, (255, 255, 255), 3); T_LOGO = logo_layer(330); T_NAME = sign_name()
TS, ST = CUTS[0], B
def title_k(t):
    if not (TS <= t < DROP): return 0
    return ease((t - TS) / 0.3) * ease((DROP - t) / 0.06)
def draw_title(fr, t):
    if not (TS <= t < DROP): return
    out = ease((DROP - t) / 0.08)
    for j, (im, cy) in enumerate([(T_INAUG, 640), (T_LOGO, 930), (T_NAME, 1230)]):
        p = (t - TS - j * ST) / (0.28 if j == 1 else 0.2)
        if p <= 0: continue
        sc = back(p) if j == 1 else (1.3 - 0.3 * ease(p))
        put(fr, im, W / 2, cy, sc, min(1, p * 2.5) * out)

# ---------- marcação estilo Instagram ----------
def tag_layer():
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 46); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = int(d.textlength(TAG, font=f)); w, h = tw + 64, 92; ar = 22; pad = 30
    im = Image.new("RGBA", (w + 2 * pad, h + ar + 2 * pad), (0, 0, 0, 0)); sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 6, pad + w, pad + h + 6), 22, fill=(0, 0, 0, 120)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    dd = ImageDraw.Draw(im); dd.rounded_rectangle((pad, pad, pad + w, pad + h), 22, fill=(18, 18, 18, 225))
    cx = pad + w // 2; dd.polygon([(cx - ar, pad + h - 1), (cx + ar, pad + h - 1), (cx, pad + h + ar)], fill=(18, 18, 18, 225))
    dd.text((cx, pad + h // 2), TAG, font=f, fill=(255, 255, 255, 255), anchor="mm"); return im
T_TAG = tag_layer()
def draw_tag(fr, tag, lt, dur, last):
    if not tag: return
    x0, x1, y = tag; p = (lt - 0.15) / 0.22; out = 1.0 if last else ease((dur - lt) / 0.1)
    if p <= 0: return
    put(fr, T_TAG, W * (x0 + (x1 - x0) * lt / dur), y, back(p) * (0.85 + 0.15 * out), min(1, p * 2) * out)

# ---------- fontes de quadros ----------
def photo_frame():
    """foto 3:4 encaixada na largura, com fundo desfocado dela mesma em cima e embaixo (bordas suaves)"""
    ph = Image.open(PHOTO).convert("RGB"); fg = ph.resize((W, int(ph.height * W / ph.width)), Image.LANCZOS); top = (H - fg.height) // 2
    soft = Image.blend(ph.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(40)), Image.new("RGB", (W, H), (0, 0, 0)), 0.35)
    lay = soft.copy(); lay.paste(fg, (0, top)); m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m); fe = 60
    dm.rectangle((0, top + fe, W, top + fg.height - fe), fill=255)
    for i in range(fe): v = int(255 * i / fe); dm.line([(0, top + i), (W, top + i)], fill=v); dm.line([(0, top + fg.height - 1 - i), (W, top + fg.height - 1 - i)], fill=v)
    return Image.composite(lay, soft, m)
def read_seg(name, s0, dur, sp):
    nf = int(round(dur * FPS))
    if name == "PHOTO":
        base = photo_frame()
        for i in range(nf): yield base
        return
    src_len = dur * sp
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{s0:.3f}", "-t", f"{src_len + 0.2:.3f}", "-i", f"{SD}/{name}.mp4",
           "-vf", f"setpts=(PTS-STARTPTS)/{sp},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); last = None
    for i in range(nf):
        buf = p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = Image.frombuffer("RGB", (W, H), buf)
        yield last
    p.stdout.close(); p.wait()

# ---------- transições ----------
def crop_zoom(im, z, dx=0, dy=0):
    cw, ch = W / z, H / z
    cx = min(max(W / 2 - dx / z, cw / 2), W - cw / 2); cy = min(max(H / 2 - dy / z, ch / 2), H - ch / 2)
    return im.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
def avg(ims):
    a = np.zeros((H, W, 3), np.float32)
    for im in ims: a += np.asarray(im, np.float32)
    return Image.fromarray((a / len(ims)).astype(np.uint8))
def fx_zoom(fr, k):
    """zoom rápido com desfoque radial (k: 0..1, 1 no instante do corte)"""
    z = 1 + 0.55 * k * k
    return avg([crop_zoom(fr, z * (1 + 0.05 * k * j)) for j in range(6)]) if k > 0.15 else crop_zoom(fr, z)
def fx_whip(fr, k, off_sign):
    """chicote lateral: deslocamento + borrão de movimento"""
    a = np.asarray(fr); sh = int(off_sign * (k ** 1.6) * W * 0.55); n = 8 if k > 0.1 else 1; step = int(k * 34) * (1 if off_sign >= 0 else -1)
    acc = np.zeros(a.shape, np.float32)
    for j in range(n): acc += np.roll(a, sh + j * step, axis=1)
    return Image.fromarray((acc / n).astype(np.uint8))
def fx_spin(fr, k, ang_sign):
    ang = ang_sign * 38 * k * k; base = crop_zoom(fr, 1 + 0.7 * k)
    if k <= 0.12: return base.rotate(ang, resample=Image.BILINEAR)
    return avg([base.rotate(ang - ang_sign * j * 3.5 * k, resample=Image.BILINEAR) for j in range(5)])
def fx_glitch(fr, k, rnd):
    a = np.asarray(fr); s = int(48 * k); out = a.copy()
    out[..., 0] = np.roll(a[..., 0], s, axis=1); out[..., 2] = np.roll(a[..., 2], -s, axis=1)
    for _ in range(int(9 * k)):
        y0 = rnd.randrange(0, H - 40); hh = rnd.randrange(20, 160); out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], rnd.randrange(-140, 140), axis=1)
    return Image.fromarray(out)
TD = {"zoom": 0.2, "drop": 0.22, "whipL": 0.2, "whipR": 0.2, "spinL": 0.23, "spinR": 0.23, "glitch": 0.12, "flash": 0.25}
def apply_tr(fr, kind, k, incoming, rnd):
    if kind in ("zoom", "drop"): return fx_zoom(fr, k)
    if kind in ("whipL", "whipR"):
        d = -1 if kind == "whipL" else 1; return fx_whip(fr, k, d if not incoming else -d)
    if kind in ("spinL", "spinR"):
        d = 1 if kind == "spinL" else -1; return fx_spin(fr, k, d if not incoming else -d)
    if kind == "glitch": return fx_glitch(fr, k, rnd)
    return fr

VIG = Image.new("L", (W, H), 0); ImageDraw.Draw(VIG).ellipse((-260, -200, W + 260, H + 200), fill=255)
VIG = VIG.filter(ImageFilter.GaussianBlur(220)).point(lambda v: int(255 - (255 - v) * 0.55))
DARK = Image.new("RGB", (W, H), (0, 0, 0))

def frames():
    t0 = 0.0; rnd = random.Random(3)
    for si, (name, s0, dur, sp, mov, tr_out, tag) in enumerate(SEGS):
        nf = int(round(dur * FPS)); tr_in = SEGS[si - 1][5] if si > 0 else None
        for i, im in enumerate(read_seg(name, s0, dur, sp)):
            t = t0 + i / FPS; lt = i / FPS; p = i / max(nf - 1, 1); rem = dur - lt - 1 / FPS
            z = {"push": 1.03 + 0.10 * p, "pull": 1.12 - 0.10 * p, "still": 1.04, "photo": 1.0 + 0.08 * ease(p)}[mov]
            if si == len(SEGS) - 1: z = 1.0 + 0.06 * p
            dx = dy = 0; shake = 0
            if tr_in == "drop" and lt < 0.35: shake = 26 * (1 - lt / 0.35)
            if tr_in == "flash" and lt < 0.25: shake = 14 * (1 - lt / 0.25)
            if shake: dx += int(rnd.uniform(-shake, shake)); dy += int(rnd.uniform(-shake, shake))
            fr = crop_zoom(im, z, dx, dy)
            # transição de saída (fim do trecho) e de entrada (começo do trecho seguinte)
            if tr_out and rem < TD[tr_out]: fr = apply_tr(fr, tr_out, 1 - rem / TD[tr_out], False, rnd)
            if tr_in and lt < TD[tr_in]: fr = apply_tr(fr, tr_in, 1 - lt / TD[tr_in], True, rnd)
            fr = Image.composite(fr, DARK, VIG).convert("RGBA")
            fl = 0
            if tr_in == "drop" and lt < 0.17: fl = 0.85 * (1 - lt / 0.17)
            if tr_in == "flash" and lt < 0.3: fl = 1 - lt / 0.3
            if tr_out == "flash" and rem < 0.1: fl = max(fl, 1 - rem / 0.1)
            if tr_in in ("zoom", "spinL", "spinR") and lt < 0.06: fl = max(fl, 0.35)
            k = title_k(t)
            if k > 0:
                bl = fr.resize((270, 480), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
                fr = Image.blend(fr, Image.blend(bl, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 0.5), k)
                if 0 <= t - (TS + ST) < 0.12: fl = max(fl, 0.6 * (1 - (t - TS - ST) / 0.12))  # flash quando a logo bate
            if fl > 0: fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), min(fl, 1))
            draw_title(fr, t); draw_tag(fr, tag, lt, dur, si == len(SEGS) - 1)
            if t > DUR - 0.8: fr = Image.blend(fr, Image.new("RGBA", (W, H), (0, 0, 0, 255)), (t - (DUR - 0.8)) / 0.8)
            yield t, fr.convert("RGB")
        t0 += dur

if PREVIEW:
    ts = [float(x) for x in os.environ.get("PREV_TS", "1.0,4.8,6.5,8.0,10.0,12.0,14.0,17.0,19.5,22.0").split(",")]; os.makedirs(PREVIEW, exist_ok=True)
    for t, fr in frames():
        for x in ts:
            if abs(t - x) < 0.5 / FPS: fr.save(f"{PREVIEW}/f_{x:05.2f}.jpg", quality=88)
else:
    out = sys.stdout.buffer
    for _, fr in frames(): out.write(fr.tobytes())
