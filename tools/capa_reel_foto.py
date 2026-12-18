"""Capa do reel no estilo dos vídeos fixados do perfil: foto em tela cheia +
título com palavra manuscrita dourada e serifa fina branca.
Texto fica dentro dos recortes 4:5 (y 285–1635) e 3:4 (y 240–1680).
Uso: capa_reel_foto.py FOTO.png SAIDA.jpg [MANUSCRITA LINHA2 LINHA3 [DESLOC_Y]]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, "..", "assets", "fonts")
W, H = 1080, 1920
GOLD, WHITE = (238, 214, 168), (252, 248, 244)
def corm(sz, w=400, it=False):
    f = ImageFont.truetype(os.path.join(F, "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
script = ImageFont.truetype(os.path.join(F, "GreatVibes-Regular.ttf"), 230)

src, out = sys.argv[1], sys.argv[2]
DY = int(sys.argv[6]) if len(sys.argv) >= 7 else 0
T1, T2, T3 = (sys.argv[3:6] if len(sys.argv) >= 6 else ("Qual é", "o seu favorito?", "vestidos de festa  ·  Flor de Lótus"))
im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
im = ImageEnhance.Color(im).enhance(1.06); im = ImageEnhance.Contrast(im).enhance(1.04)
im = im.convert("RGBA")
# sombra suave embaixo para o texto respirar (como nos vídeos fixados)
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
for y in range(H):
    k = max(0.0, min(1.0, (y - 860 - DY) / 520)); sd.line((0, y, W, y), fill=(10, 6, 8, int(175 * k ** 1.3)))
im.alpha_composite(sh)

txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
d.text((W / 2 - 40, 1150 + DY), T1, font=script, fill=GOLD + (255,), anchor="ms")
d.text((W / 2 + 10, 1290 + DY), T2, font=corm(104, 400), fill=WHITE + (255,), anchor="ms")
d.text((W / 2, 1385 + DY), T3, font=corm(44, 500, True), fill=WHITE + (225,), anchor="ms")
glow = txt.getchannel("A").filter(ImageFilter.GaussianBlur(10))
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shadow.putalpha(glow.point(lambda v: int(v * 0.55)))
im.alpha_composite(shadow); im.alpha_composite(txt)
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
im.convert("RGB").save(out, quality=94)
im.convert("RGB").crop((0, 285, W, 1635)).save(out.replace(".jpg", "_Feed_4x5.jpg"), quality=94)
