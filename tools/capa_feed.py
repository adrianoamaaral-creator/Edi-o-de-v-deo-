"""Capa de Reel no estilo das capas principais do feed da Flor de Lótus:
foto em tela cheia + título fino (EB Garamond) no topo: 1ª linha grande em creme/itálico, 2ª menor em branco.
O título fica dentro do corte 3:4 da grade (y 240–1680) e acima da cabeça.

Uso: python3 tools/capa_feed.py SAIDA.png FOTO CX ZOOM Y_TOPO "LINHA 1" "LINHA 2"
  CX: centro horizontal na foto (px); ZOOM: 1 = altura toda; Y_TOPO: 0..1 posição vertical do recorte.
"""
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

F = "/home/user/Edi-o-de-v-deo-/edita-ai/fonts/"
DRIVE = "/home/user/Edi-o-de-v-deo-/assets/flor_lotus/drive/"
W, H, S = 1080, 1920, 2
CREME = (244, 232, 196)
BRANCO = (255, 255, 255)

out, foto, cx, zoom, ytop, l1, l2 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6], sys.argv[7]

im = Image.open(DRIVE + foto).convert("RGB")
h = min(im.height, im.width * 16 / 9) / zoom
w = h * 9 / 16
x0 = min(max(cx - w / 2, 0), im.width - w)
y0 = (im.height - h) * ytop
base = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA")

# leve escurecido só no topo, para o título respirar (a foto não muda de cor)
g = Image.new("L", (1, H))
for y in range(H):
    g.putpixel((0, y), int(max(0.0, 1 - y / 760) ** 1.6 * 120))
top = Image.new("RGBA", (W, H), (0, 0, 0, 255))
top.putalpha(g.resize((W, H)))
base.alpha_composite(top)

txt = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
d = ImageDraw.Draw(txt)
f1 = ImageFont.truetype(F + "eb-garamond-latin-400-italic.ttf", 165 * S)
f2 = ImageFont.truetype(F + "eb-garamond-latin-400-normal.ttf", 88 * S)
d.text((540 * S, 400 * S), l1, font=f1, fill=CREME + (255,), anchor="ms")
d.text((540 * S, 510 * S), l2, font=f2, fill=BRANCO + (255,), anchor="ms")
txt = txt.resize((W, H), Image.LANCZOS)
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh.putalpha(txt.split()[3].point(lambda v: int(v * 0.55)))
sh = sh.filter(ImageFilter.GaussianBlur(10))
base.alpha_composite(sh, (0, 4))
base.alpha_composite(txt)
base.convert("RGB").save(out, quality=95)
