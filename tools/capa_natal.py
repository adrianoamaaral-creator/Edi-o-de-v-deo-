"""Capa do Reel de Natal 2026: vitrine decorada + logo + 'Feliz Natal'.
Texto e logo dentro dos recortes 4:5 (y 285–1635) e 3:4 (y 240–1680).
Uso: capa_natal.py SAIDA.jpg"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets"); F = os.path.join(A, "fonts")
W, H = 1080, 1920
GOLD, WHITE = (238, 214, 168), (252, 248, 244)
def corm(sz, w=400, it=False):
    f = ImageFont.truetype(os.path.join(F, "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
out = sys.argv[1]
im = Image.open(os.path.join(A, "flor_de_lotus", "drive", "img_8612.jpg")).convert("RGB"); pw, ph = im.size
ch = ph * 0.86; cw = ch * 9 / 16; cx, cy = 0.50 * pw, 0.43 * ph
im = im.resize((W, H), Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
im = ImageEnhance.Color(im).enhance(1.08); im = ImageEnhance.Contrast(im).enhance(1.05); im = ImageEnhance.Brightness(im).enhance(0.92)
im = im.convert("RGBA")
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
for y in range(H):
    bot = max(0.0, min(1.0, (y - 820) / 520)); top = max(0.0, min(1.0, (640 - y) / 460))
    sd.line((0, y, W, y), fill=(14, 6, 10, int(205 * bot ** 1.2 + 190 * top ** 1.4)))
im.alpha_composite(sh)
# brilhos dourados (como no vídeo)
L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); rng = random.Random(11)
for _ in range(90):
    x, y, r = rng.random() * W, rng.random() * H, rng.uniform(2, 6); a = rng.uniform(0.3, 1)
    d.ellipse((x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2), fill=(255, 220, 160, int(40 * a)))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 238, 200, int(200 * a)))
    if r > 4.8:
        d.line((x - r * 3, y, x + r * 3, y), fill=(255, 240, 210, int(170 * a)), width=2); d.line((x, y - r * 3, x, y + r * 3), fill=(255, 240, 210, int(170 * a)), width=2)
im.alpha_composite(L.filter(ImageFilter.GaussianBlur(0.8)))
# logo no topo
lg = Image.open(os.path.join(A, "flor_de_lotus", "logo_alpha.png")).convert("RGBA")
lw = 560; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
im.alpha_composite(lg, ((W - lw) // 2, 305))
# texto
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
def spaced(y, t, f, col, sp):
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, y), c, font=f, fill=col); x += d.textlength(c, font=f) + sp
spaced(1135, "NATAL  ·  2026", ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 30), (240, 184, 182, 255), 12)
d.text((W / 2 - 15, 1355), "Feliz Natal", font=ImageFont.truetype(os.path.join(F, "GreatVibes-Regular.ttf"), 200), fill=GOLD + (255,), anchor="ms")
d.text((W / 2, 1470), "e gratidão por 2026", font=corm(84, 400), fill=WHITE + (255,), anchor="ms")
d.text((W / 2, 1550), "com muito carinho, Flor de Lótus", font=corm(44, 500, True), fill=WHITE + (225,), anchor="ms")
glow = txt.getchannel("A").filter(ImageFilter.GaussianBlur(10))
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shadow.putalpha(glow.point(lambda v: int(v * 0.6)))
im.alpha_composite(shadow); im.alpha_composite(txt)
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
im.convert("RGB").save(out, quality=94)
im.convert("RGB").crop((0, 285, W, 1635)).save(out.replace(".jpg", "_Feed_4x5.jpg"), quality=94)
