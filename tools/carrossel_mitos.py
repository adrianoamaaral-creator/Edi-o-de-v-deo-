"""Carrossel 1080x1350 (feed) do Mitos y verdades: capa + 5 mitos + fechamento, a partir dos quadros do vídeo.
Uso: carrossel_mitos.py DIR_QUADROS FONTS_DIR SAIDA_DIR"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
D, FD, O = sys.argv[1:4]; os.makedirs(O, exist_ok=True)
W, H = 1080, 1350; BG = (248, 243, 237); ROSE = (214, 120, 146); GRAY = (110, 98, 94)
def fit(im, y0, y1):
    c = im.crop((0, y0, 1080, y1)); s = H / c.height; c = c.resize((int(1080 * s), H), Image.LANCZOS)
    out = Image.new("RGB", (W, H), BG); bg = im.crop((0, 0, 40, 40)).resize((W, H)); out.paste(bg); out.paste(c, ((W - c.width) // 2, 0)); return out
def mark(im, n, tot, last=False):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(f"{FD}/Poppins-SemiBold.ttf", 28)
    d.text((W - 50, H - 28), f"{n}/{tot}", font=f, fill=GRAY, anchor="rs")
    if not last:
        d.text((50, H - 28), "Desliza", font=f, fill=ROSE, anchor="ls"); x = 50 + d.textlength("Desliza", font=f) + 16; y = H - 40
        d.line((x, y, x + 34, y), fill=ROSE, width=4); d.line((x + 22, y - 11, x + 35, y, x + 22, y + 11), fill=ROSE, width=4, joint="curve")
    return im
frames = sorted(glob.glob(f"{D}/m*.png")); tot = 1 + len(frames)
mark(fit(Image.open(f"{D}/capa.jpg").convert("RGB"), 240, 1530), 1, tot).save(f"{O}/01_capa.jpg", quality=95)
for k, f in enumerate(frames):
    last = k == len(frames) - 1
    im = fit(Image.open(f).convert("RGB"), 180 if not last else 230, 1710 if not last else 1500)
    mark(im, k + 2, tot, last).save(f"{O}/{k + 2:02d}_{'final' if last else 'mito'}.jpg", quality=95)
print(sorted(os.listdir(O)))
