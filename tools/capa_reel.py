"""Capa tipográfica e chique para o reel (1080x1920).
Tudo fica dentro do recorte 4:5 do feed (y 285–1635) e do recorte 3:4 da grade (y 240–1680).
Uso: capa_reel.py SAIDA.jpg"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets")
W, H = 1080, 1920
ROSE, ROSE_L, INK = (221, 141, 142), (240, 184, 182), (250, 240, 236)
def corm(sz, w=500, it=False):
    f = ImageFont.truetype(os.path.join(A, "fonts", "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
INTER = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

# fundo: vinho profundo com brilho de cetim
im = Image.new("RGBA", (W, H))
d = ImageDraw.Draw(im)
for y in range(H):
    k = abs(y - H * 0.47) / (H * 0.55)
    c = tuple(int(a + (b - a) * min(1, k)) for a, b in zip((58, 20, 36), (12, 5, 9)))
    d.line((0, y, W, y), fill=c + (255,))
sat = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sat)
sd.ellipse((-500, 300, 900, 900), fill=ROSE + (34,))
sd.ellipse((300, 1100, 1600, 1700), fill=ROSE + (26,))
sd.ellipse((200, 650, 900, 1250), fill=(255, 220, 220, 18))
im.alpha_composite(sat.rotate(-18, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(110)))
# grão sutil (aspecto de papel/tecido)
import random
random.seed(7); gr = Image.new("L", (W // 2, H // 2))
gr.putdata([random.randint(0, 255) for _ in range(gr.width * gr.height)])
gr = gr.resize((W, H)).filter(ImageFilter.GaussianBlur(0.6))
noise = Image.new("RGBA", (W, H), (255, 255, 255, 0)); noise.putalpha(gr.point(lambda v: int(v * 0.035)))
im.alpha_composite(noise)

# lótus grande e translúcida ao fundo
icon = Image.open(os.path.join(A, "flor_de_lotus", "icone_alpha.png")).convert("RGBA")
def ic(wd, alpha):
    x = icon.resize((wd, round(icon.height * wd / icon.width)), Image.LANCZOS)
    x.putalpha(x.getchannel("A").point(lambda v: int(v * alpha))); return x
big = ic(900, 0.07); im.alpha_composite(big, (W // 2 - big.width // 2, 980 - big.height // 2))

d = ImageDraw.Draw(im)
# moldura dupla fina dentro da área segura
for (x0, y0, x1, y1, a, wd) in ((96, 330, W - 96, 1590, 210, 2), (112, 346, W - 112, 1574, 110, 1)):
    gap = 70 if wd == 2 else 86
    c = ROSE + (a,)
    d.line((x0, y0, W / 2 - gap, y0), fill=c, width=wd); d.line((W / 2 + gap, y0, x1, y0), fill=c, width=wd)
    d.line((x1, y0, x1, y1), fill=c, width=wd); d.line((x0, y1, x1, y1), fill=c, width=wd); d.line((x0, y0, x0, y1), fill=c, width=wd)
im.alpha_composite(ic(110, 1.0), (W // 2 - 55, 330 - 38))
for (x, y) in ((96, 330), (W - 96, 330), (96, 1590), (W - 96, 1590)):  # losangos nos cantos
    d.polygon([(x, y - 9), (x + 9, y), (x, y + 9), (x - 9, y)], fill=ROSE + (255,))

def spaced(y, t, f, col, sp):
    tw = sum(d.textlength(ch, font=f) + sp for ch in t) - sp; x = W / 2 - tw / 2
    for ch in t: d.text((x, y), ch, font=f, fill=col); x += d.textlength(ch, font=f) + sp
    return tw

tw = spaced(470, "VESTIDOS DE FESTA", ImageFont.truetype(INTER, 28), ROSE + (255,), 12)
# título
d.text((W / 2, 610), "Qual é", font=corm(150, 500, True), fill=INK + (255,), anchor="ma")
d.text((W / 2, 770), "o seu", font=corm(150, 500, True), fill=INK + (255,), anchor="ma")
d.text((W / 2, 930), "favorito?", font=corm(176, 600, True), fill=ROSE_L + (255,), anchor="ma")
# divisor com losango
yd = 1190
d.line((W / 2 - 190, yd, W / 2 - 22, yd), fill=ROSE + (220,), width=2)
d.line((W / 2 + 22, yd, W / 2 + 190, yd), fill=ROSE + (220,), width=2)
d.polygon([(W / 2, yd - 10), (W / 2 + 10, yd), (W / 2, yd + 10), (W / 2 - 10, yd)], fill=ROSE + (255,))
d.text((W / 2, 1232), "escolha o seu e venha provar", font=corm(50, 500, True), fill=INK + (225,), anchor="ma")
# logo
lg = Image.open(os.path.join(A, "flor_de_lotus", "logo_alpha.png")).convert("RGBA")
lg = lg.resize((560, round(lg.height * 560 / lg.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
im.alpha_composite(lg, (W // 2 - lg.width // 2, 1400))
im.convert("RGB").save(sys.argv[1], quality=95)
