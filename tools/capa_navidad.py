"""Capa del reel de Navidad BBLips (texto dentro del recorte 3:4/4:5 de la cuadrícula del perfil)."""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); A = os.path.join(R, "assets"); FD = os.path.join(A, "fonts")
W, H = 1080, 1920; OUT = sys.argv[1]
CREAM = (250, 245, 239); BEIGE = (236, 222, 204); BLUSH = (244, 196, 202)
def corm(sz, w=500, it=True):
    f = ImageFont.truetype(os.path.join(FD, "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz); f.set_variation_by_axes([w]); return f
script = lambda s: ImageFont.truetype(os.path.join(FD, "GreatVibes-Regular.ttf"), s)
inter = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", s)
im = ImageOps.exif_transpose(Image.open(os.path.join(A, "bruna/bruna_hyaluron_pen.jpg"))).convert("RGB")
pw, ph = im.size; ch = ph * 0.80; cw = ch * W / H; x0 = (pw - cw) / 2; y0 = ph * 0.12
bg = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)); bg = ImageEnhance.Contrast(ImageEnhance.Color(bg).enhance(1.05)).enhance(1.04).convert("RGBA")
G = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(G)
for y in range(H):
    k = max(0.0, min(1.0, (y - 820) / 520)); g.line((0, y, W, y), fill=(14, 10, 11, int(210 * k ** 1.1)))
bg.alpha_composite(G)
L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
def spaced(y, t, f, col, sp):
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, y), c, font=f, fill=col); x += d.textlength(c, font=f) + sp
spaced(1060, "BBLIPS · ESTÉTICA", inter(28), BEIGE + (255,), 12)
d.text((W / 2 - 12, 1290), "Feliz Navidad", font=script(190), fill=BLUSH + (255,), anchor="ms")
d.text((W / 2, 1385), "gracias por un 2026 tan especial", font=corm(58), fill=CREAM + (250,), anchor="ms")
d.line((W / 2 - 70, 1440, W / 2 + 70, 1440), fill=BLUSH + (220,), width=2)
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .7)))
bg.alpha_composite(sh); bg.alpha_composite(L)
m = Image.open(os.path.join(A, "logo_bblips_mask.png")).getchannel("A"); lw = 150; m = m.resize((lw, int(m.height * lw / m.width)), Image.LANCZOS)
lg = Image.new("RGBA", m.size, CREAM + (255,)); lg.putalpha(m); bg.alpha_composite(lg, ((W - lw) // 2, 1480))
rng = random.Random(5); S = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s = ImageDraw.Draw(S)
for _ in range(60):
    x, y, r = rng.random() * W, rng.random() * H, rng.uniform(2, 6); a = rng.uniform(.4, 1); c = (255, 214, 222) if rng.random() < .3 else (255, 236, 200)
    s.ellipse((x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2), fill=c + (int(40 * a),)); s.ellipse((x - r, y - r, x + r, y + r), fill=c + (int(200 * a),))
    if r > 4.8: s.line((x - r * 3, y, x + r * 3, y), fill=c + (int(170 * a),), width=2); s.line((x, y - r * 3, x, y + r * 3), fill=c + (int(170 * a),), width=2)
bg.alpha_composite(S.filter(ImageFilter.GaussianBlur(.8))); bg.convert("RGB").save(OUT, quality=94)
