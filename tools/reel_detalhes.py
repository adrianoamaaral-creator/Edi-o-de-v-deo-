"""Reel 'Detalhes em alta' — closes com zoom lento nos detalhes dos vestidos (takes em 4K),
legendas no estilo do perfil (manuscrita dourada + serifa fina) e encerramento padrão Flor de Lótus.
Uso: reel_detalhes.py PASTA_TAKES SAIDA.mp4 --tmp DIR [--preview]"""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fl_outro import outro_frame, OUTRO

TK, OUT = sys.argv[1], sys.argv[2]
TMP = sys.argv[sys.argv.index("--tmp") + 1]; os.makedirs(TMP, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "..", "assets", "fonts")
W, H, FPS, XF = 1080, 1920, 30, 0.3
SW, SH = 2160, 3840  # resolução da fonte (retrato)
GOLD, WHITE, ROSE = (238, 214, 168), (252, 248, 244), (221, 141, 142)

# (take, início, duração no vídeo, velocidade, (cx, cy, zoom inicial, zoom final), título, subtítulo)
SEGS = [
    ("t5706.mov", 0.3, 2.8, 1.0, (0.50, 0.50, 1.00, 1.08), None, None),  # abertura
    ("t5710.mov", 2.8, 2.4, 0.8, (0.50, 0.53, 1.55, 1.75), "O laço", "volume que marca presença"),
    ("t5724.mov", 0.9, 2.4, 0.7, (0.55, 0.74, 1.70, 1.90), "A fenda", "movimento a cada passo"),
    ("t5706.mov", 4.2, 2.4, 0.8, (0.50, 0.66, 1.40, 1.55), "O decote em V", "alonga e valoriza a silhueta"),
    ("t5726.mov", 3.6, 2.4, 0.8, (0.50, 0.45, 2.10, 2.30), "A renda", "transparência na medida certa"),
    ("t4936.mov", 6.0, 2.4, 0.8, (0.50, 0.62, 1.50, 1.70), "O cetim", "o brilho que reflete a luz"),
    ("t5724.mov", 7.7, 2.4, 0.5, (0.47, 0.36, 1.90, 2.10), "A amarração", "costas com delicadeza"),
    ("t5718.mov", 0.3, 2.4, 0.8, (0.50, 0.34, 1.80, 2.00), "Ombro a ombro", "romântico e atemporal"),
]

def corm(sz, w=400, it=False):
    f = ImageFont.truetype(os.path.join(FD, "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
SCRIPT = lambda s: ImageFont.truetype(os.path.join(FD, "GreatVibes-Regular.ttf"), s)
INTER = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 26)
def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

# degradê inferior para as legendas
GRAD = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(GRAD)
for y in range(H):
    k = max(0.0, min(1.0, (y - 1050) / 450)); gd.line((0, y, W, y), fill=(12, 6, 9, int(165 * k ** 1.3)))

def with_shadow(txt):
    sh = Image.new("RGBA", txt.size, (0, 0, 0, 0))
    sh.putalpha(txt.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.6)))
    sh.alpha_composite(txt); return sh

def spaced(d, y, t, f, col, sp):
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, y), c, font=f, fill=col); x += d.textlength(c, font=f) + sp

def label(k, title, sub, a):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); A = int(255 * a); dy = 30 * (1 - a)
    spaced(d, 1272 + dy, f"DETALHE {k:02d}", INTER, ROSE + (A,), 10)
    d.text((W / 2, 1450 + dy), title, font=SCRIPT(150), fill=GOLD + (A,), anchor="ms")
    d.text((W / 2, 1530 + dy), sub, font=corm(56, 500, True), fill=WHITE + (A,), anchor="ms")
    return with_shadow(L)

def intro(lt):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    a1, a2, a3 = ease((lt - 0.2) / 0.7), ease((lt - 0.6) / 0.7), ease((lt - 1.0) / 0.7)
    d.text((W / 2 - 20, 1330 + 30 * (1 - a1)), "Detalhes", font=SCRIPT(220), fill=GOLD + (int(255 * a1),), anchor="ms")
    d.text((W / 2, 1440 + 30 * (1 - a2)), "em alta", font=corm(96, 400), fill=WHITE + (int(255 * a2),), anchor="ms")
    d.text((W / 2, 1515 + 20 * (1 - a3)), "presentes em vários modelos da loja", font=corm(50, 500, True), fill=WHITE + (int(235 * a3),), anchor="ms")
    spaced(d, 1560 + 20 * (1 - a3), "FLOR DE LÓTUS · VESTIDOS DE FESTA", INTER, ROSE + (int(255 * a3),), 8)
    return with_shadow(L)

def frames(take, ss, n_src):
    """gera quadros da fonte (retrato 2160x3840) a partir de ss"""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", os.path.join(TK, take), "-frames:v", str(n_src),
                          "-vf", f"fps={FPS},scale={SW}:{SH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(SW * SH * 3)
        if len(b) < SW * SH * 3: break
        yield np.frombuffer(b, np.uint8).reshape(SH, SW, 3)
    p.wait()

def render_seg(k, seg, only=None):
    take, ss, dur, speed, (cx, cy, z0, z1), title, sub = seg
    n_out = int(round((dur + XF) * FPS)); n_src = int(n_out * speed) + 3
    src = frames(take, ss, n_src); buf = [next(src), next(src)]; bi = 0
    out = []
    for n in range(n_out):
        if only is not None and n != only: pass
        s = n * speed; i = int(s); f = s - i
        while bi < i:
            try: buf = [buf[1], next(src)]
            except StopIteration: buf = [buf[1], buf[1]]
            bi += 1
        if only is not None and n != only: continue
        fr = buf[0] if f < 0.01 else (buf[0] * (1 - f) + buf[1] * f).astype(np.uint8)
        lt = n / FPS; z = z0 + (z1 - z0) * (lt / dur)
        cw, ch = SW / z, SH / z
        x0 = min(max(cx * SW - cw / 2, 0), SW - cw); y0 = min(max(cy * SH - ch / 2, 0), SH - ch)
        im = Image.fromarray(fr).resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")
        im.alpha_composite(GRAD)
        if title is None: im.alpha_composite(intro(lt))
        else:
            a = min(ease((lt - 0.25) / 0.6), 1 - ease((lt - (dur - 0.45)) / 0.35))
            if a > 0: im.alpha_composite(label(k, title, sub, a))
        out.append(im.convert("RGB"))
    return out

if "--preview" in sys.argv:
    th = []
    for k, seg in enumerate(SEGS):
        mid = int(seg[2] * 0.6 * FPS); th.append(render_seg(k, seg, only=mid)[0].resize((270, 480)))
    sheet = Image.new("RGB", (270 * len(th), 480))
    for i, t in enumerate(th): sheet.paste(t, (270 * i, 0))
    sheet.save(os.path.join(TMP, "detalhes_prev.jpg")); sys.exit()

def enc(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
parts = []
for k, seg in enumerate(SEGS):
    pth = os.path.join(TMP, f"d{k:02d}.mp4"); parts.append((pth, seg[2]))
    if os.path.exists(pth): continue
    p = enc(pth)
    for im in render_seg(k, seg): p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
op = os.path.join(TMP, "outro.mp4")
if not os.path.exists(op):
    p = enc(op)
    for n in range(int((OUTRO + XF) * FPS)): p.stdin.write(outro_frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
parts.append((op, OUTRO))

inputs = []; [inputs.extend(["-i", q]) for q, _ in parts]
fc = []; prev = "[0:v]"; cur = parts[0][1] + XF
for k in range(1, len(parts)):
    off = cur - XF
    fc.append(f"{prev}[{k}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{k}]")
    prev = f"[x{k}]"; cur = off + parts[k][1] + XF
total = cur - XF
fc.append(f"{prev}format=yuv420p[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{total:.2f}",
                "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], check=True)
print(f"{total:.2f}")
