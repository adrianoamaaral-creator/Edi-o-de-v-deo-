"""Troca o azul-claro das luvas e da máscara por preto, preservando dobras e sombras.
Uso: recolor_black.py entrada.jpg saida.jpg [mask=x,y ...] [x0,y0,x1,y1 ...]
  mask=x,y: ponto dentro da máscara (azul bem claro) para uma segunda passada mais sensível só nela.
  caixas: regiões onde NÃO mexer."""
import sys, cv2, numpy as np
src, dst = sys.argv[1], sys.argv[2]
seeds = [tuple(int(v) for v in b[5:].split(",")) for b in sys.argv[3:] if b.startswith("mask=")]
rects = [tuple(int(v) for v in b[5:].split(",")) for b in sys.argv[3:] if b.startswith("rect=")]
excl = [tuple(int(v) for v in b.split(",")) for b in sys.argv[3:] if not (b.startswith("mask=") or b.startswith("rect="))]
im = cv2.imread(src); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
# azul-claro de luva/máscara (OpenCV: H 0-180). Luvas ~ H 100-115, S 60-200, V claro
m = ((h >= 92) & (h <= 122) & (s >= 45) & (v >= 90)).astype(np.uint8) * 255
for x0, y0, x1, y1 in excl: m[y0:y1, x0:x1] = 0
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
# remove manchinhas soltas
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 1500: keep[lab == i] = 255
# 2ª passada: máscara azul bem clara (pouca saturação) — só o componente que contém o ponto indicado
for sx, sy in seeds:
    cand = ((h >= 85) & (h <= 130) & (s >= 9) & (v >= 95)).astype(np.uint8) * 255
    cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(cand)
    l = lab2[sy, sx]
    if l > 0 and st2[l, cv2.CC_STAT_AREA] < 400000: keep[lab2 == l] = 255
    else: print("aviso: ponto da máscara fora da região azul", sx, sy)
# 3ª opção: máscara quase branca — GrabCut dentro do retângulo indicado, sem pegar pele
for x0, y0, x1, y1 in rects:
    gm = np.zeros(im.shape[:2], np.uint8); bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(im, gm, (x0, y0, x1 - x0, y1 - y0), bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
    fg = ((gm == cv2.GC_FGD) | (gm == cv2.GC_PR_FGD))
    skin = (h <= 25) & (s >= 35)                          # tons de pele
    hair = v < 70                                         # cabelo/sombras escuras
    fg = fg & ~skin & ~hair & (s <= 90)
    fg = cv2.morphologyEx(fg.astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n3, lab3, st3, _ = cv2.connectedComponentsWithStats(fg)
    if n3 > 1:
        big = 1 + int(np.argmax(st3[1:, cv2.CC_STAT_AREA])); keep[lab3 == big] = 255
keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
a = cv2.GaussianBlur(keep, (0, 0), 1.6).astype(np.float32)[..., None] / 255.0
lum = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
sel = keep > 0; mean = lum[sel].mean() if sel.any() else 128
shade = np.clip(28 + (lum - mean) * 0.38, 8, 90)[..., None]          # preto com relevo
black = np.concatenate([shade * 1.02, shade, shade * 0.98], axis=2)
out = im.astype(np.float32) * (1 - a) + black * a
cv2.imwrite(dst, np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
print(dst, "pixels trocados:", int(sel.sum()))
