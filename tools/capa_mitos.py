"""Capa (thumbnail) do Reel "Mitos y verdades del Hyaluron Pen" — 1080x1920, área segura do grid no centro.
Uso: capa_mitos.py FONTS_DIR ASSETS_DIR saida.jpg [--guias]"""
import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, AD, OUT = sys.argv[1:4]; GUIDES = "--guias" in sys.argv
W, H = 1080, 1920; BG = (248, 243, 237); INK = (22, 18, 19); ROSE = (214, 120, 146); ROSE_D = (176, 72, 104); GRAY = (110, 98, 94)
def F(n, s): return ImageFont.truetype(f"{FD}/{n}", s)
def SER(s):
    f = F("PlayfairDisplay-Italic%5Bwght%5D.ttf", s); f.set_variation_by_axes([600]); return f
PB = lambda s: F("Poppins-Bold.ttf", s); MONO = lambda s: F("SpaceMono-Bold.ttf", s)
def text_img(t, font, fill, track=0):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = int(sum(d.textlength(c, font=font) + track for c in t)) + 10; a, de = font.getmetrics()
    im = Image.new("RGBA", (w, a + de + 10), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = 5
    for c in t: dd.text((x, 5), c, font=font, fill=fill + (255,)); x += d.textlength(c, font=font) + track
    return im
def gradient(im, top=(234, 152, 176), bot=ROSE_D):
    m = im.getchannel("A"); w, h = m.size; g = Image.new("RGBA", (1, h))
    for y in range(h): k = y / max(h - 1, 1); g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)) + (255,))
    g = g.resize((w, h)); g.putalpha(m); return g
def glow(im, color=(240, 190, 204), r=26, s=0.7):
    pad = r * 3; big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(im, (pad, pad))
    a = big.getchannel("A").filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * s)))
    g = Image.new("RGBA", big.size, color + (0,)); g.putalpha(a); o = Image.new("RGBA", big.size, (0, 0, 0, 0)); o.alpha_composite(g); o.alpha_composite(big); return o
def put(c, im, cx, cy): c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def stamp(t, col, ang):
    tx = text_img(t, PB(76), col, track=6); w, h = tx.width + 76, tx.height + 26
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), radius=20, outline=col + (255,), width=8, fill=(255, 252, 250, 245)); im.alpha_composite(tx, (38, 13))
    im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0)); a = Image.new("L", sh.size, 0); a.paste(im.getchannel("A"), (30, 40))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.25)); sh.alpha_composite(im, (30, 30)); return sh

# fundo creme com brilho bege e pontinhos
c = Image.new("RGB", (W, H), BG); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 600, 520, W / 2 + 600, 1700), fill=110)
c = Image.composite(Image.new("RGB", (W, H), (236, 222, 207)), c, g.filter(ImageFilter.GaussianBlur(230))).convert("RGBA")
d = ImageDraw.Draw(c); rnd = random.Random(8)
for _ in range(80):
    x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = rnd.choice([1.5, 2, 2.5]); d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.choice([(228, 170, 186), (214, 196, 176)]) + (150,))

# foto da Bruna com moldura e sombra rosa
ph = Image.open(f"{AD}/bruna/bruna_hyaluron_pen.jpg").convert("RGBA").crop((40, 380, 1091, 1760)); pw = 560; phh = int(ph.height * pw / ph.width)
ph = ph.resize((pw, phh), Image.LANCZOS); m = Image.new("L", ph.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, phh - 1), radius=40, fill=255); ph.putalpha(m)
card = Image.new("RGBA", (pw + 30, phh + 30), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle((24, 24, pw + 24, phh + 24), radius=40, fill=ROSE + (255,)); card.alpha_composite(ph, (0, 0))
py = 740; c.alpha_composite(card, ((W - pw) // 2, py))

# títulos
k = text_img("HYALURON PEN", MONO(34), GRAY, track=7); put(c, k, W / 2 + 18, 330); dd = ImageDraw.Draw(c); dx = W / 2 + 18 - k.width / 2 - 26; dd.ellipse((dx - 9, 330 - 9, dx + 9, 330 + 9), fill=ROSE + (255,))
t1 = glow(gradient(text_img("Mitos", PB(190), (0, 0, 0)))); put(c, t1, W / 2, 470)
t2 = text_img("y verdades", SER(118), INK); put(c, t2, W / 2, 650)
# carimbos
put(c, stamp("MITO", ROSE_D, 10), 270, py + 160)
put(c, stamp("VERDAD", INK, -8), 800, py + phh - 130)
# faixa inferior
b = text_img("Lo que nadie te cuenta", SER(56), INK); put(c, b, W / 2, py + phh + 85)
lg = Image.open(f"{AD}/logo_bblips_mask.png").getchannel("A"); lw = 210; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
L = Image.new("RGBA", lg.size, INK + (255,)); L.putalpha(lg); put(c, L, W / 2, py + phh + 225)

if GUIDES:   # mostra a área que aparece no grid do perfil (3:4) e a área segura do Reels
    d = ImageDraw.Draw(c); y0 = (H - 1440) // 2; d.rectangle((0, y0, W - 1, y0 + 1440), outline=(0, 160, 0, 255), width=4)
c.convert("RGB").save(OUT, quality=95)
