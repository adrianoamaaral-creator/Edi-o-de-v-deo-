"""Capas 1080x1920 da série a partir do quadro de abertura de cada vídeo + selo e logo dentro da área do grid.
Uso: capas_serie.py DIR_QUADROS FONTS_DIR ASSETS_DIR SAIDA_DIR"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, FD, AD, O = sys.argv[1:5]; os.makedirs(O, exist_ok=True)
INK = (22, 18, 19); BG = (248, 243, 237); ROSE = (214, 120, 146)
PB = ImageFont.truetype(f"{FD}/Poppins-Bold.ttf", 40)
m = Image.open(f"{AD}/logo_bblips_mask.png").getchannel("A"); lw = 230; m = m.resize((lw, int(m.height * lw / m.width)), Image.LANCZOS)
LOGO = Image.new("RGBA", m.size, INK + (255,)); LOGO.putalpha(m)
CFG = {"vs_aguja": ("Capa_Hyaluron_Pen_vs_Aguja.jpg", "¿Cuál es para ti?", 0),
       "vs_hidragloss": ("Capa_Hidragloss_vs_Hyaluron_Pen.jpg", "¿Cuál es para ti?", 0),
       "glosario": ("Capa_Glosario_Labios.jpg", None, 120)}
for st, (name, tag, dy) in CFG.items():
    f = sorted(glob.glob(f"{D}/{st}_*.png"))[0]; im = Image.open(f).convert("RGBA")
    if tag:
        d = ImageDraw.Draw(im); tw = d.textlength(tag, font=PB); w, h = tw + 80, 82; x0 = (1080 - w) / 2; y0 = 1000
        d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=41, fill=INK + (255,)); d.text((540, y0 + h / 2), tag, font=PB, fill=BG + (255,), anchor="mm")
    im.alpha_composite(LOGO, ((1080 - lw) // 2, 1555 + dy))
    im.convert("RGB").save(f"{O}/{name}", quality=95); print(name)
