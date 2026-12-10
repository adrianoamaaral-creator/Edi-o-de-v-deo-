"""Recorta a logo da academia (preta sobre o vidro vermelho da porta) e salva como máscara (PNG com alfa).
Uso: academia_logo.py QUADRO_DA_PORTA.png SAIDA.png"""
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
im = Image.open(sys.argv[1]).convert("RGB"); W, H = im.size; s = W / 1080
box = tuple(int(v * s) for v in (330, 780, 760, 1510)); a = np.asarray(im.crop(box)).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
m = (r < 95) & (np.maximum(g, b) < 80)                     # preto da logo (o vidro é vermelho forte)
m = ndimage.binary_opening(m, iterations=2); m = ndimage.binary_closing(m, iterations=3)
lab, n = ndimage.label(m); sizes = ndimage.sum(m, lab, range(1, n + 1))
keep = np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz > 0.01 * m.sum()])
keep = ndimage.binary_fill_holes(keep) if False else keep
ys, xs = np.where(keep); keep = keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
al = Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2 * s)).point(lambda v: 0 if v < 60 else min(255, int((v - 60) * 255 / 130)))
out = Image.new("RGBA", al.size, (255, 255, 255, 0)); out.putalpha(al); out.save(sys.argv[2]); print(out.size)
