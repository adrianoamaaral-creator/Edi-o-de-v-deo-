"""Capa do reel desfile (1080x1920). Tudo o que importa fica dentro do recorte 4:5 do feed (y 285–1635)
e do recorte 3:4 da grade do perfil (y 240–1680).
Uso: capa_reel.py FRAME_VERDE FRAME_COBRE FRAME_PINK SAIDA.png"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets")
W, H = 1080, 1920
ROSE, ROSE_L, INK = (221, 141, 142), (240, 184, 182), (248, 236, 232)
def corm(sz, w=500, it=False):
    f = ImageFont.truetype(os.path.join(A, "fonts", "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
INTER = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"

# fundo: loja desfocada + vinho escuro
bg = Image.open(os.path.join(A, "flor_de_lotus", "loja_araras.jpg")).convert("RGB")
s = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1), Image.LANCZOS)
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(14))
im = bg.convert("RGBA")
sh = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(sh)
for y in range(H): d.line((0, y, W, y), fill=(26, 10, 18, int(205 + 35 * abs(y - H / 2) / (H / 2))))
im.alpha_composite(sh)
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
g.ellipse((140, 560, 940, 1560), fill=ROSE + (40,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(140)))

def petal(cx, cy, ang, h, w):
    pts = [(w * math.sin(math.pi * i / 20) ** 0.75, -i / 20 * h) for i in range(21)]
    pts += [(-w * math.sin(math.pi * i / 20) ** 0.75, -i / 20 * h) for i in range(20, -1, -1)]
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pl)
for (x, y, a, h) in [(90, 160, 30, 70), (980, 240, -40, 60), (60, 1760, 60, 64), (1010, 1700, -20, 72), (520, 90, 80, 48), (840, 1840, 15, 50)]:
    pd.polygon(petal(x, y, a, h, h * 0.32), fill=ROSE + (110,))
im.alpha_composite(pl.filter(ImageFilter.GaussianBlur(1)))

# arcos com os vestidos
AW, AH, GAP, Y0 = 312, 820, 22, 688
X0 = (W - 3 * AW - 2 * GAP) // 2
srcs = [(sys.argv[1], 519), (sys.argv[2], 345), (sys.argv[3], 454)]  # (frame, centro x da modelo)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
for k, (path, cx) in enumerate(srcs):
    fr = Image.open(path).convert("RGB")
    sc = AH / 1640  # corpo inteiro cabe no arco
    sw, shh = AW / sc, AH / sc; top = 1920 - shh - 10
    crop = fr.crop((int(cx - sw / 2), int(top), int(cx + sw / 2), int(top + shh))).resize((AW, AH), Image.LANCZOS)
    m = Image.new("L", (AW, AH), 0); md = ImageDraw.Draw(m)
    md.ellipse((0, 0, AW, AW), fill=255); md.rectangle((0, AW // 2, AW, AH), fill=255)
    x = X0 + k * (AW + GAP)
    # sombra suave
    sd = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sd).rounded_rectangle((x + 6, Y0 + 20, x + AW + 6, Y0 + AH + 16), radius=AW // 2, fill=(0, 0, 0, 120))
    im.alpha_composite(sd.filter(ImageFilter.GaussianBlur(18)))
    piece = crop.convert("RGBA"); piece.putalpha(m)
    im.alpha_composite(piece, (x, Y0))
    # contorno rosé fino, um pouco afastado
    o = 9
    ld.arc((x - o, Y0 - o, x + AW + o, Y0 + AW + o), 180, 360, fill=ROSE + (235,), width=3)
    ld.line((x - o, Y0 + AW // 2, x - o, Y0 + AH + o), fill=ROSE + (235,), width=3)
    ld.line((x + AW + o, Y0 + AW // 2, x + AW + o, Y0 + AH + o), fill=ROSE + (235,), width=3)
    ld.line((x - o, Y0 + AH + o, x + AW + o, Y0 + AH + o), fill=ROSE + (235,), width=3)
    # número para votar
    cxn, cyn, r = x + AW // 2, Y0 + AH + o, 38
    ld.ellipse((cxn - r, cyn - r, cxn + r, cyn + r), fill=(32, 14, 22, 255), outline=ROSE + (255,), width=3)
    ld.text((cxn, cyn + 2), str(k + 1), font=corm(54, 600, True), fill=ROSE_L + (255,), anchor="mm")
im.alpha_composite(lay)

# logo + título
d = ImageDraw.Draw(im)
lg = Image.open(os.path.join(A, "flor_de_lotus", "logo_alpha.png")).convert("RGBA")
lg = lg.resize((440, round(lg.height * 440 / lg.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
im.alpha_composite(lg, (W // 2 - lg.width // 2, 292))
d.text((W / 2, 418), "Qual é", font=corm(112, 500, True), fill=INK + (255,), anchor="ma")
d.text((W / 2, 526), "o seu favorito?", font=corm(112, 600, True), fill=ROSE_L + (255,), anchor="ma")
# rodapé
f = ImageFont.truetype(INTER, 26); t = "VESTIDOS DE FESTA"; sp = 11
tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
for c in t: d.text((x, 1582), c, font=f, fill=ROSE + (255,)); x += d.textlength(c, font=f) + sp
d.line((W / 2 - tw / 2 - 150, 1596, W / 2 - tw / 2 - 30, 1596), fill=ROSE + (220,), width=2)
d.line((W / 2 + tw / 2 + 30, 1596, W / 2 + tw / 2 + 150, 1596), fill=ROSE + (220,), width=2)
im.convert("RGB").save(sys.argv[4], quality=95)
