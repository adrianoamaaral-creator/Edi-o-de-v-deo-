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
CLIPS = [
    ("t4936.mov", 0.7, 2.2),   # sai da cortina — terracota
    ("t5710.mov", 2.9, 2.0),   # verde com laço
    ("t5710.mov", 5.2, 1.7),   # verde, costas
    ("t5706.mov", 8.4, 1.7),   # lilás, sorriso
    ("t5706.mov", 15.3, 2.0),  # lilás, corpo inteiro
    ("t5720.mov", 2.9, 2.0),   # pink, costas abertas
    ("t5724.mov", 1.3, 1.7),   # pink, fenda
    ("t5724.mov", 7.5, 1.6),   # pink, amarração nas costas
    ("t5726.mov", 6.4, 1.9),   # fúcsia corset, giro
    ("t5718.mov", 5.7, 2.0),   # rosé, giro
    ("t4936.mov", 5.8, 2.1),   # cobre acetinado
    ("t4936.mov", 10.0, 2.3),  # marrom, cortina
    ("t7561.mp4", 4.0, 2.0),   # pink no jardim
    ("t7561.mp4", 9.9, 2.0),   # jardim, sorriso final
]
OUTRO = 6.0

ROSE, ROSE_D, INK, BG = (221, 141, 142), (178, 92, 98), (246, 230, 226), (8, 6, 7)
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
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(H):
        a = int(150 * max(0, 1 - abs(y - 1500) / 420) ** 1.2)
        if a: d.line((0, y, W, y), fill=(0, 0, 0, a))
    lg = logo(820); im.alpha_composite(lg, (W // 2 - lg.width // 2, 1330))
    f = font(SANSB, 38); t = "VESTIDOS DE FESTA"; sp = 9
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, 1560), c, font=f, fill=INK + (255,)); x += d.textlength(c, font=f) + sp
    return im
overlay_png().save(os.path.join(TMP, "wm.png")); intro_png().save(os.path.join(TMP, "intro.png"))

# 3) encerramento com contatos (quadros)
def outro_frame(lt):
    im = Image.new("RGBA", (W, H), BG + (255,))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    g.ellipse((-300, -200, 700, 700), fill=ROSE + (45,)); g.ellipse((600, 1300, 1500, 2200), fill=ROSE + (25,))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(im)
    lg = logo(int(800 + 40 * ease(lt / 3))); a = ease(lt / 0.6)
    if a < 1: lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(lg, (W // 2 - lg.width // 2, 470 - lg.height // 2))
    a2 = ease((lt - 0.4) / 0.6); dy = 30 * (1 - a2)
    d.multiline_text((W / 2, 640 + dy), "Venha provar\no seu favorito!", font=font(SERIF, 62), fill=INK + (int(255 * a2),), anchor="ma", align="center", spacing=14)
    a = ease((lt - 0.8) / 0.6); d.line((W / 2 - 160 * a, 840, W / 2 + 160 * a, 840), fill=ROSE + (int(200 * a),), width=3)
    rows = [("ig", 935, [("@flordelotusvestidos", font(SANSB, 46), ROSE)]),
            ("pin", 1060, [("Rua Minas Gerais, nº 1188 – Centro", font(SANS, 38), INK), ("Cristalina – Goiás", font(SANS, 38), INK)]),
            ("phone", 1215, [("(61) 99255-1874", font(SANSSB, 42), INK)]),
            ("clock", 1335, [("Segunda a sexta-feira", font(SANS, 38), INK), ("das 13h30 às 17h30", font(SANS, 38), INK)])]
    for k, (ic, y, lines) in enumerate(rows):
        ak = ease((lt - 1.0 - k * 0.3) / 0.5)
        if ak <= 0: continue
        A = int(255 * ak); dx = 30 * (1 - ak); c = ROSE + (A,); cx, cy = 170 + dx, y + 26
        if ic == "ig":
            d.rounded_rectangle((cx - 24, cy - 24, cx + 24, cy + 24), radius=13, outline=c, width=5)
            d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), outline=c, width=5); d.ellipse((cx + 11, cy - 17, cx + 17, cy - 11), fill=c)
        elif ic == "pin":
            d.polygon([(cx - 20, cy - 4), (cx + 20, cy - 4), (cx, cy + 30)], fill=c)
            d.ellipse((cx - 21, cy - 34, cx + 21, cy + 8), fill=c); d.ellipse((cx - 8, cy - 21, cx + 8, cy - 5), fill=BG + (A,))
        elif ic == "phone":
            d.rounded_rectangle((cx - 17, cy - 28, cx + 17, cy + 28), radius=8, outline=c, width=5)
            d.line((cx - 6, cy + 18, cx + 6, cy + 18), fill=c, width=4)
        else:
            d.ellipse((cx - 25, cy - 25, cx + 25, cy + 25), outline=c, width=5)
            d.line((cx, cy, cx, cy - 15), fill=c, width=5); d.line((cx, cy, cx + 12, cy + 6), fill=c, width=5)
        yy = y
        for txt, f, col in lines: d.text((230 + dx, yy), txt, font=f, fill=col + (A,)); yy += f.size + 16
    a3 = ease((lt - 2.4) / 0.6); pw, ph, y0 = 560, 96, 1560
    d.rounded_rectangle((W / 2 - pw / 2, y0, W / 2 + pw / 2, y0 + ph), radius=48, fill=ROSE + (int(255 * a3),))
    d.text((W / 2, y0 + ph / 2), "Salve e compartilhe", font=font(SANSSB, 40), fill=BG + (int(255 * a3),), anchor="mm")
    return im.convert("RGB")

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
fc.append(f"[{ni}:v]format=rgba[wm];[{ni + 1}:v]format=rgba,fade=t=out:st=2.0:d=0.5:alpha=1[it]")
fc.append(f"{prev}[wm]overlay=0:0:enable='between(t,2.2,{clips_end:.2f})'[y1];[y1][it]overlay=0:0:enable='lt(t,2.6)',format=yuv420p[v]")
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-loop", "1", "-i", os.path.join(TMP, "wm.png"), "-loop", "1", "-t", "3", "-i", os.path.join(TMP, "intro.png"),
       "-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{total - XF:.2f}", "-r", str(FPS),
       "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT]
run(cmd)
print(f"{total - XF:.2f}")
