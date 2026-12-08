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
    """abertura chique: 'Qual seria o seu favorito?' em Cormorant itálico"""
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
    d.text((W / 2, 1320), "Qual seria", font=cg(118, 500, True), fill=(248, 236, 232, 255), anchor="ma")
    d.text((W / 2, 1445), "o seu favorito?", font=cg(118, 600, True), fill=(240, 184, 182, 255), anchor="ma")
    rose = (221, 141, 142, 230)
    d.line((W / 2 - 330, 1640, W / 2 - 200, 1640), fill=rose, width=2); d.line((W / 2 + 200, 1640, W / 2 + 330, 1640), fill=rose, width=2)
    f = font(SANSSB, 28); t = "FLOR DE LÓTUS"; sp = 12
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, 1625), c, font=f, fill=rose); x += d.textlength(c, font=f) + sp
    return im
overlay_png().save(os.path.join(TMP, "wm.png")); intro_png().save(os.path.join(TMP, "intro.png"))

# 3) encerramento com contatos (quadros)
# ---- encerramento no estilo da marca: loja ao fundo, moldura fina rosé, tipografia elegante ----
FONTS = os.path.join(HERE, "..", "assets", "fonts")
def corm(size, w=500, italic=False):
    f = ImageFont.truetype(os.path.join(FONTS, "CormorantGaramond-Italic[wght].ttf" if italic else "CormorantGaramond[wght].ttf"), size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
ICON = Image.open(os.path.join(HERE, "..", "assets", "flor_de_lotus", "icone_alpha.png")).convert("RGBA")
_bg = Image.open(os.path.join(HERE, "..", "assets", "flor_de_lotus", "loja_araras.jpg")).convert("RGB")
_sc = max(W * 1.1 / _bg.width, H * 1.1 / _bg.height)
_bg = _bg.resize((int(_bg.width * _sc), int(_bg.height * _sc)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(7))
_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for y in range(H):
    k = abs(y - H * 0.5) / (H * 0.5)
    ImageDraw.Draw(_sh).line((0, y, W, y), fill=(22, 10, 16, int(175 + 60 * k)))
def petal(cx, cy, ang, h, w):
    pts = [(w * math.sin(math.pi * i / 20) ** 0.75, -i / 20 * h) for i in range(21)]
    pts += [(-w * math.sin(math.pi * i / 20) ** 0.75, -i / 20 * h) for i in range(20, -1, -1)]
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
def icon(wd, a=1.0):
    ic = ICON.resize((wd, round(ICON.height * wd / ICON.width)), Image.LANCZOS)
    if a < 1: ic.putalpha(ic.getchannel("A").point(lambda v: int(v * a)))
    return ic
def outro_frame(lt):
    z = 1 + 0.06 * min(1, lt / OUTRO)  # zoom lento no fundo
    cw, ch = int(W * 1.1 / z), int(H * 1.1 / z)
    cx, cy = _bg.width // 2, _bg.height // 2
    im = _bg.crop((cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2)).resize((W, H), Image.BICUBIC).convert("RGBA")
    im.alpha_composite(_sh)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(8):  # pétalas rosé caindo devagar
        x = (90 + i * 131 + 50 * math.sin(lt * 0.6 + i)) % W; y = (-100 + (lt * (60 + i * 9) + i * 260) % (H + 200))
        d.polygon(petal(x, y, 25 * math.sin(lt * 0.9 + i) + i * 40, 46 + (i % 3) * 14, 15 + (i % 3) * 4), fill=ROSE + (70,))
    # moldura dupla fina
    fa = ease(lt / 0.8)
    for r, al, wd in ((46, 220, 2), (60, 110, 1)):  # moldura dupla com abertura para a lótus no topo
        c = ROSE + (int(al * fa),)
        d.line((r, r, W / 2 - 70, r), fill=c, width=wd); d.line((W / 2 + 70, r, W - r, r), fill=c, width=wd)
        d.line((W - r, r, W - r, H - r), fill=c, width=wd); d.line((W - r, H - r, r, H - r), fill=c, width=wd); d.line((r, H - r, r, r), fill=c, width=wd)
    L.alpha_composite(icon(90, fa), (W // 2 - 45, 22))
    # logo
    lg = logo(860); a = ease((lt - 0.2) / 0.8)
    m = Image.new("L", lg.size, 0); ImageDraw.Draw(m).rectangle((0, 0, int(lg.width * ease((lt - 0.2) / 1.2) * 1.15), lg.height), fill=255)
    al = lg.getchannel("A").point(lambda v: int(v * a))
    from PIL import ImageChops
    lg.putalpha(ImageChops.multiply(al, m.filter(ImageFilter.GaussianBlur(16))))
    L.alpha_composite(lg, (W // 2 - lg.width // 2, 520 - lg.height // 2))
    def line(y, t, f, col, at, sp=0):
        if at <= 0: return
        dy = 24 * (1 - at); A = int(255 * at)
        if sp:
            tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
            for c in t: d.text((x, y + dy), c, font=f, fill=col + (A,)); x += d.textlength(c, font=f) + sp
        else: d.text((W / 2, y + dy), t, font=f, fill=col + (A,), anchor="ma")
    line(680, "Vestidos de festa", corm(70, 500, True), ROSE_L, ease((lt - 0.7) / 0.6))
    # divisor com lótus
    da = ease((lt - 1.0) / 0.6)
    if da > 0:
        d.line((W / 2 - 60 - 200 * da, 822, W / 2 - 60, 822), fill=ROSE + (int(200 * da),), width=2)
        d.line((W / 2 + 60, 822, W / 2 + 60 + 200 * da, 822), fill=ROSE + (int(200 * da),), width=2)
        L.alpha_composite(icon(80, da), (W // 2 - 40, 796))
    line(880, "Venha provar o seu favorito", corm(60, 500), INK, ease((lt - 1.2) / 0.6))
    rows = [(1130, "@flordelotusvestidos", corm(62, 600), ROSE_L),
            (1240, "Rua Minas Gerais, 1188 · Centro", corm(48, 500), INK),
            (1302, "Cristalina – Goiás", corm(48, 500), INK),
            (1400, "(61) 99255-1874", corm(54, 600), INK),
            (1500, "Segunda a sexta · 13h30 às 17h30", corm(46, 500, True), INK)]
    for k, (y, t, f, col) in enumerate(rows): line(y, t, f, col, ease((lt - 1.7 - k * 0.25) / 0.6))
    line(1700, "FLOR DE LÓTUS", font(SANSSB, 26), ROSE, ease((lt - 3.0) / 0.6), 12)
    im.alpha_composite(L)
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
fc.append(f"[{ni}:v]format=rgba[wm];[{ni + 1}:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1,fade=t=out:st=2.3:d=0.5:alpha=1[it]")
fc.append(f"{prev}[wm]overlay=0:0:enable='between(t,2.6,{clips_end:.2f})'[y1];[y1][it]overlay=0:0:enable='lt(t,2.85)',format=yuv420p[v]")
cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-loop", "1", "-i", os.path.join(TMP, "wm.png"), "-loop", "1", "-t", "3", "-i", os.path.join(TMP, "intro.png"),
       "-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{total - XF:.2f}", "-r", str(FPS),
       "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT]
run(cmd)
print(f"{total - XF:.2f}")
