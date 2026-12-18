"""Capa clean do vídeo do zíper: vestido de costas + lupa ampliando o zíper invisível e o colchete.
Reaproveita as ilustrações de ziper_vestido.py. Uso: capa_ziper_zoom.py SAIDA.jpg"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "ziper_vestido.py")).read()
src = src[:src.index("N = len(STEPS)")].replace("__file__", repr(os.path.join(HERE, "ziper_vestido.py")))
exec(src)  # cores, fontes, back_dress, hook_eye, logo...

out = sys.argv[1]; S = 2
im = Image.new("RGBA", (W * S, H * S), BG1 + (255,)); d = ImageDraw.Draw(im)
# vestido de costas, zíper meio aberto e colchete fechado
DX, DT, DS = 340, 600, 0.55
back_dress(d, DX * S, DT * S, DS * S, 1.0, 0.38, 1.0)
tx, ty = DX, DT + 0.17 * 760 * DS          # ponto ampliado
cx, cy, r = 740, 830, 245                   # lupa
# linhas de ligação
for sg in (-1, 1):
    a = math.radians(180 + sg * 58)
    d.line([(tx * S, ty * S), ((cx + r * math.cos(a)) * S, (cy - sg * r * math.sin(math.radians(58))) * S)], fill=ROSE + (255,), width=3 * S)
d.ellipse(((tx - 26) * S, (ty - 26) * S, (tx + 26) * S, (ty + 26) * S), outline=ROSE + (255,), width=3 * S)
# close do zíper invisível (desenhado 1000x1000)
Z = 1000; z = Image.new("RGBA", (Z, Z), DRESS + (255,)); zd = ImageDraw.Draw(z)
zd.rectangle((0, 0, Z, 170), fill=SKIN + (255,))
dk = tuple(int(v * 0.82) for v in DRESS) + (255,)
y0, y1 = 250, 660
side = [(500 + 80 * max(0.0, math.sin(math.pi * (y - y0) / (y1 - y0))) ** 0.8, y) for y in [y0 + (y1 - y0) * i / 40 for i in range(41)]]
other = [(1000 - x, y) for x, y in side[::-1]]
zd.polygon(side + other, fill=SKIN + (255,)); zd.line(side, fill=dk, width=6); zd.line(other, fill=dk, width=6)
zd.line([(500, 170), (500, y0)], fill=dk, width=6); zd.line([(500, y1), (500, Z)], fill=dk, width=6)
hook_eye(zd, 470, 215, 4.2, 1.0, 1.0)
zd.rounded_rectangle((462, y1 - 20, 538, y1 + 80), radius=22, fill=GOLD + (255,))
zd.rounded_rectangle((482, y1 + 70, 518, y1 + 210), radius=16, fill=GOLD + (255,))
zd.rounded_rectangle((494, y1 + 150, 506, y1 + 190), radius=6, fill=tuple(int(v * 0.8) for v in GOLD) + (255,))
z = z.resize((2 * r * S, 2 * r * S), Image.LANCZOS)
m = Image.new("L", z.size, 0); ImageDraw.Draw(m).ellipse((0, 0, z.width, z.height), fill=255)
im.paste(z, ((cx - r) * S, (cy - r) * S), m)
d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), outline=(255, 255, 255, 255), width=10 * S)
d.ellipse(((cx - r - 6) * S, (cy - r - 6) * S, (cx + r + 6) * S, (cy + r + 6) * S), outline=ROSE + (255,), width=3 * S)
im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
put_logo(im, 300, W / 2, 335)
f = font(SANS, 28); t = "PASSO A PASSO"; x = W / 2 - (sum(d.textlength(c, font=f) + 10 for c in t) - 10) / 2; TY = 1300
for c in t: d.text((x, TY), c, font=f, fill=ROSE + (255,)); x += d.textlength(c, font=f) + 10
d.text((W / 2, TY + 143), "Zíper invisível", font=font(CORM, 126, b"Regular"), fill=INK + (255,), anchor="ms")
d.line((W / 2 - 70, TY + 192, W / 2 + 70, TY + 192), fill=ROSE + (255,), width=2)
d.text((W / 2, TY + 210), "como fechar o vestido do jeito certo", font=font(CORMI, 48, b"Regular"), fill=GREY + (255,), anchor="ma")
im = im.convert("RGB"); os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
im.save(out, quality=95); im.crop((0, 285, W, 1635)).save(out.replace(".jpg", "_Feed_4x5.jpg"), quality=95)
