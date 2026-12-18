"""Capa no estilo clean dos vídeos de demonstração: fundo off-white, foto em moldura arredondada,
título em serifa fina. Tudo dentro do recorte 4:5 do feed (y 285–1635).
Uso: capa_clean.py FOTO SAIDA.jpg KICKER TITULO SUBTITULO [FOCO_Y]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets")
W, H = 1080, 1920
BG, INK, GREY, ROSE = (250, 247, 245), (58, 50, 52), (128, 118, 118), (200, 132, 134)
def corm(sz, w=400, it=False):
    f = ImageFont.truetype(os.path.join(A, "fonts", "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
SANS = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 28)

src, out, kick, title, sub = sys.argv[1:6]
fy = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5
im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)

# logo
lg = Image.open(os.path.join(A, "flor_de_lotus", "logo_alpha.png")).convert("RGBA")
lw = 300; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
im.paste(lg, ((W - lw) // 2, 330 - lg.height // 2), lg)

# foto em moldura arredondada
PW, PH, PY = 700, 880, 410
ph = Image.open(src).convert("RGB")
ph = ImageEnhance.Color(ph).enhance(1.04)
s = max(PW / ph.width, PH / ph.height); ph = ph.resize((round(ph.width * s), round(ph.height * s)), Image.LANCZOS)
y0 = min(max(int(ph.height * fy - PH / 2), 0), ph.height - PH); x0 = (ph.width - PW) // 2
ph = ph.crop((x0, y0, x0 + PW, y0 + PH))
m = Image.new("L", (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW, PH), radius=36, fill=255)
im.paste(ph, ((W - PW) // 2, PY), m)

# textos
def spaced(y, t, f, col, sp):
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, y), c, font=f, fill=col); x += d.textlength(c, font=f) + sp
spaced(1328, kick, SANS, ROSE, 10)
d.text((W / 2, 1490), title, font=corm(126, 400), fill=INK, anchor="ms")
d.line((W / 2 - 70, 1542, W / 2 + 70, 1542), fill=ROSE, width=2)
d.multiline_text((W / 2, 1562), sub, font=corm(48, 400, True), fill=GREY, anchor="ma", align="center", spacing=6)

os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
im.save(out, quality=95)
im.crop((0, 285, W, 1635)).save(out.replace(".jpg", "_Feed_4x5.jpg"), quality=95)
