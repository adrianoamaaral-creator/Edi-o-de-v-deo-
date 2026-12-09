"""Reel 'desfile' Flor de Lótus: cortes dos takes reais + logo + encerramento com contatos (sem música).
Uso: reel_desfile.py PASTA_TAKES SAIDA.mp4 [--preview]"""
import sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TK, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(os.path.dirname(os.path.abspath(OUT)), ".reel_tmp") if "--tmp" not in sys.argv else sys.argv[sys.argv.index("--tmp") + 1]
os.makedirs(TMP, exist_ok=True)
W, H, FPS = 1080, 1920, 30
XF = 0.25  # duração das transições

# (arquivo, início, duração) — melhores momentos de cada take
CLIPS = [  # cores intercaladas
    ("t4936.mov", 0.7, 2.2),   # terracota — sai da cortina (abertura)
    ("t5710.mov", 2.9, 2.0),   # verde com laço
    ("t5724.mov", 1.3, 1.7),   # pink, fenda
    ("t5706.mov", 15.3, 2.0),  # lilás, corpo inteiro
    ("t4936.mov", 10.0, 2.3),  # marrom, cortina
    ("t5726.mov", 6.4, 1.9),   # fúcsia corset, giro
    ("t5710.mov", 5.2, 1.7),   # verde, costas
    ("t5718.mov", 5.7, 2.0),   # rosé, giro
    ("t4936.mov", 5.8, 2.1),   # cobre acetinado
    ("t5724.mov", 7.5, 1.6),   # pink, amarração nas costas
]
OUTRO = 6.0

ROSE, ROSE_D, INK, BG = (221, 141, 142), (178, 92, 98), (248, 236, 232), (8, 6, 7)
ROSE_L = (240, 184, 182)
SANS = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
SANSB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
SANSSB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
def font(p, s): return ImageFont.truetype(p, s)
def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
LOGO = Image.open(os.path.join(HERE, "..", "assets", "flor_de_lotus", "logo_alpha.png")).convert("RGBA")
def logo(wd):
    h = round(LOGO.height * wd / LOGO.width)
    return LOGO.resize((wd, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))

def run(cmd): subprocess.run(cmd, check=True)

# 1) cortes normalizados (1080x1920, 30 fps, sem áudio)
parts = []
for k, (f, ss, d) in enumerate(CLIPS):
    p = os.path.join(TMP, f"c{k:02d}.mp4"); parts.append((p, d))
    if os.path.exists(p): continue
    # leve "push-in" para dar movimento
    vf = (f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"scale=w='trunc({W}*(1+0.05*t/{d})/2)*2':h='trunc({H}*(1+0.05*t/{d})/2)*2':eval=frame,crop={W}:{H},"
          f"eq=saturation=1.06:contrast=1.03,setsar=1")
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", os.path.join(TK, f), "-t", str(d + XF), "-vf", vf,
         "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", p])

# 2) camadas gráficas
def overlay_png():
    """logo pequena no topo (marca d'água) com degradê para leitura"""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(260): d.line((0, y, W, y), fill=(0, 0, 0, int(120 * (1 - y / 260) ** 1.6)))
    lg = logo(380); im.alpha_composite(lg, (W // 2 - lg.width // 2, 70))
    return im
def intro_png():
    """abertura chique: 'Qual é o seu favorito?' em Cormorant itálico"""
    fd = os.path.join(HERE, "..", "assets", "fonts")
    def cg(sz, w=500, it=False):
        f = ImageFont.truetype(os.path.join(fd, "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
        f.set_variation_by_axes([w]); return f
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(H):
        a = int(185 * max(0, 1 - abs(y - 1480) / 520) ** 1.1)
        if a: d.line((0, y, W, y), fill=(22, 10, 16, a))
    ic = Image.open(os.path.join(HERE, "..", "assets", "flor_de_lotus", "icone_alpha.png")).convert("RGBA")
    ic = ic.resize((110, round(ic.height * 110 / ic.width)), Image.LANCZOS)
    d.text((W / 2, 1320), "Qual é", font=cg(118, 500, True), fill=(248, 236, 232, 255), anchor="ma")
    d.text((W / 2, 1445), "o seu favorito?", font=cg(118, 600, True), fill=(240, 184, 182, 255), anchor="ma")
    rose = (221, 141, 142, 230)
    d.line((W / 2 - 330, 1640, W / 2 - 200, 1640), fill=rose, width=2); d.line((W / 2 + 200, 1640, W / 2 + 330, 1640), fill=rose, width=2)
    f = font(SANSSB, 28); t = "FLOR DE LÓTUS"; sp = 12
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, 1625), c, font=f, fill=rose); x += d.textlength(c, font=f) + sp
    return im
overlay_png().save(os.path.join(TMP, "wm.png")); intro_png().save(os.path.join(TMP, "intro.png"))

# 3) encerramento com contatos (módulo compartilhado)
from fl_outro import outro_frame

if "--preview" in sys.argv:
    outro_frame(5.5).save(os.path.join(TMP, "outro_prev.png")); sys.exit()

outro_mp4 = os.path.join(TMP, "outro.mp4")
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", outro_mp4], stdin=subprocess.PIPE)
for n in range(int((OUTRO + XF) * FPS)): p.stdin.write(outro_frame(n / FPS).tobytes())
p.stdin.close(); p.wait()
parts.append((outro_mp4, OUTRO))

# 4) montagem com transições suaves + logo
inputs = []; [inputs.extend(["-i", q]) for q, _ in parts]
n = len(parts)
# recalcula offsets corretamente: cada xfade sobrepõe XF
fc = []; prev = "[0:v]"; cur = parts[0][1] + XF
for k in range(1, n):
    off = cur - XF
    tr = "fade" if k < n - 1 else "fadeblack"
    fc.append(f"{prev}[{k}:v]xfade=transition={tr}:duration={XF}:offset={off:.3f}[x{k}]")
    prev = f"[x{k}]"; cur = off + parts[k][1] + (XF if k < n - 1 else XF)
total = cur
clips_end = total - OUTRO - XF
ni = n
fc.append(f"[{ni}:v]format=rgba[wm];[{ni + 1}:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1,fade=t=out:st=2.3:d=0.5:alpha=1[it]")
fc.append(f"{prev}[wm]overlay=0:0:enable='between(t,2.6,{clips_end:.2f})'[y1];[y1][it]overlay=0:0:enable='lt(t,2.85)',format=yuv420p[v]")
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-loop", "1", "-i", os.path.join(TMP, "wm.png"), "-loop", "1", "-t", "3", "-i", os.path.join(TMP, "intro.png"),
       "-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{total - XF:.2f}", "-r", str(FPS),
       "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT]
run(cmd)
print(f"{total - XF:.2f}")
