"""Extrai a logo oficial da Flor de Lótus (rosé sobre preto) para PNG com transparência, ampliada.
Uso: flor_logo.py logo_original.png SAIDA_DIR  → logo_full.png, logo_icon.png"""
import sys
from PIL import Image, ImageFilter
import numpy as np
src, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
lum = im.max(2)
a = np.clip((lum - 18) / (193 - 18), 0, 1)  # brilho → opacidade (fundo preto vira transparente)
col = np.clip(im / np.maximum(a[..., None], 1e-3), 0, 255)  # cor "despremultiplicada"
col[a < 0.05] = (192, 124, 124)
rgba = np.dstack([col, a * 255]).astype(np.uint8)
L = Image.fromarray(rgba, "RGBA")
def up(img, k=4):
    big = img.resize((img.width * k, img.height * k), Image.LANCZOS)
    A = big.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)); big.putalpha(A); return big
up(L.crop((52, 202, 433, 300))).save(f"{out}/logo_full.png")
up(L.crop((52, 202, 155, 295))).save(f"{out}/logo_icon.png")
print("ok")
