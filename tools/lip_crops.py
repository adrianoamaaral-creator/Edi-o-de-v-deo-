"""Recortes quadrados dos lábios (girados para ficarem na horizontal) a partir das fotos do Drive.
Uso: lip_crops.py REPO_DIR [PREVIEW.jpg]   — gera assets/drive_crops/*.jpg (fora do git)"""
import sys
from PIL import Image, ImageOps, ImageDraw
R = sys.argv[1]
# nome: (arquivo, centro x, centro y, lado, ângulo anti-horário)
C = {
 "hp_4099": ("drive_hyaluronpen/hp_4099.jpg", 617, 1028, 600, 130),
 "hp_4101": ("drive_hyaluronpen/hp_4101.jpg", 610, 1144, 720, 90),
 "hp_4206": ("drive_hyaluronpen/hp_4206.jpg", 650, 1150, 680, 112),
 "hp_4210": ("drive_hyaluronpen/hp_4210.jpg", 750, 1328, 880, 90),
 "hp_4120": ("drive_hyaluronpen/hp_4120.jpg", 651, 1103, 600, 120),
 "hp_4135": ("drive_hyaluronpen/hp_4135.jpg", 689, 1337, 640, 90),
 "hg_0542": ("drive_hidragloss/hg_0542.jpg", 868, 1367, 1100, 90),
 "hg_0543": ("drive_hidragloss/hg_0543.jpg", 846, 1240, 1100, 90),
}
if len(sys.argv) > 3: C = {k: (v[0],) + tuple(map(int, sys.argv[3].split(","))) for k, v in C.items() if k == sys.argv[2]}
outs = []
for k, (f, cx, cy, s, a) in C.items():
    im = ImageOps.exif_transpose(Image.open(f"{R}/assets/{f}")).convert("RGB").rotate(a, center=(cx, cy), resample=Image.BICUBIC, fillcolor=(236, 225, 212))
    c = im.crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)).resize((900, 900), Image.LANCZOS); c.save(f"{R}/assets/drive_crops/{k}.jpg", quality=93); outs.append((k, c))
if len(sys.argv) > 2 and len(sys.argv) <= 3 or len(sys.argv) == 3:
    sh = Image.new("RGB", (300 * len(outs), 320), "white")
    for i, (k, c) in enumerate(outs): sh.paste(c.resize((300, 300)), (300 * i, 20)); ImageDraw.Draw(sh).text((300 * i + 5, 3), k, fill="black")
    sh.save(sys.argv[2])
# recortes retangulares simples (ex.: Bruna com a caneta, sem a cliente que não quer aparecer)
BOX = {"hp_1081_tile": ("drive_hyaluronpen/hp_1081_preto.jpg", (0, 380, 1350, 1630))}
for k, (f, b) in BOX.items():
    ImageOps.exif_transpose(Image.open(f"{R}/assets/{f}")).convert("RGB").crop(b).save(f"{R}/assets/drive_crops/{k}.jpg", quality=93)
