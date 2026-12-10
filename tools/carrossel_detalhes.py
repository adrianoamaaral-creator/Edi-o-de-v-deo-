"""Carrossel 'Detalhes em alta' (1080x1350, 4:5): capa + 7 detalhes + slide final com contatos.
Uso: carrossel_detalhes.py PASTA_TAKES PASTA_SAIDA [--tmp DIR]"""
import sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops

TK, OUTD = sys.argv[1], sys.argv[2]; os.makedirs(OUTD, exist_ok=True)
TMP = sys.argv[sys.argv.index("--tmp") + 1] if "--tmp" in sys.argv else OUTD
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets"); FD = os.path.join(A, "fonts")
W, H = 1080, 1350; SW, SH = 2160, 3840
GOLD, WHITE, ROSE, ROSE_L, INK = (238, 214, 168), (252, 248, 244), (221, 141, 142), (240, 184, 182), (248, 236, 232)
def corm(sz, w=400, it=False):
    f = ImageFont.truetype(os.path.join(FD, "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
def script(s): return ImageFont.truetype(os.path.join(FD, "GreatVibes-Regular.ttf"), s)
INTER = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", s)
ICON = Image.open(os.path.join(A, "flor_de_lotus", "icone_alpha.png")).convert("RGBA")
LOGO = Image.open(os.path.join(A, "flor_de_lotus", "logo_alpha.png")).convert("RGBA")
def fit(im, wd): return im.resize((wd, round(im.height * wd / im.width)), Image.LANCZOS)

# (take, tempo, cx, cy, zoom, título, subtítulo) — zoom relativo à largura da fonte
SLIDES = [
    ("t5710.mov", 3.9, 0.50, 0.50, 1.55, "O laço", "volume que marca presença"),
    ("t5724.mov", 1.9, 0.55, 0.72, 1.70, "A fenda", "movimento a cada passo"),
    ("t5706.mov", 5.4, 0.50, 0.50, 1.12, "O decote em V", "alonga e valoriza a silhueta"),
    ("t5726.mov", 4.6, 0.47, 0.44, 1.75, "A renda", "transparência na medida certa"),
    ("t4936.mov", 7.0, 0.50, 0.58, 1.45, "O cetim", "o brilho que reflete a luz"),
    ("t5724.mov", 8.0, 0.47, 0.36, 1.85, "A amarração", "costas com delicadeza"),
    ("t5718.mov", 1.0, 0.50, 0.34, 1.75, "Ombro a ombro", "romântico e atemporal"),
]
COVER = ("t5720.mov", 1.0, 0.43, 0.40, 1.30)

def grab(take, t):
    p = os.path.join(TMP, f"g_{take}_{t}.png")
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", os.path.join(TK, take), "-frames:v", "1",
                        "-vf", f"scale={SW}:{SH}", p], check=True)
    return Image.open(p).convert("RGB")
def photo(take, t, cx, cy, z):
    im = grab(take, t); cw = SW / z; ch = cw * H / W
    x0 = min(max(cx * SW - cw / 2, 0), SW - cw); y0 = min(max(cy * SH - ch / 2, 0), SH - ch)
    im = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    im = ImageEnhance.Color(im).enhance(1.06); im = ImageEnhance.Contrast(im).enhance(1.04)
    return im.convert("RGBA")
def grad(im, start, strength=175):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for y in range(H):
        k = max(0.0, min(1.0, (y - start) / (H - start) * 1.25)); d.line((0, y, W, y), fill=(12, 6, 9, int(strength * k ** 1.3)))
    top = 150
    for y in range(top): d.line((0, y, W, y), fill=(12, 6, 9, int(110 * (1 - y / top) ** 1.5)))
    im.alpha_composite(g)
def shadowed(im, L):
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0))
    sh.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.6)))
    im.alpha_composite(sh); im.alpha_composite(L)
def spaced(d, y, t, f, col, sp, cx=W / 2):
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = cx - tw / 2
    for c in t: d.text((x, y), c, font=f, fill=col); x += d.textlength(c, font=f) + sp
def header(d, k=None, n=9):
    spaced(d, 46, "FLOR DE LÓTUS", INTER(22), WHITE + (225,), 9)
    if k: d.text((W - 54, 46), f"{k}/{n}", font=INTER(22), fill=WHITE + (200,), anchor="ra")

slides = []
# capa
im = photo(*COVER); grad(im, 640)
L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); header(d, 1)
d.text((W / 2 - 20, 1035), "Detalhes", font=script(230), fill=GOLD + (255,), anchor="ms")
d.text((W / 2, 1150), "em alta", font=corm(100, 400), fill=WHITE + (255,), anchor="ms")
d.text((W / 2, 1222), "presentes em vários modelos da loja", font=corm(48, 500, True), fill=WHITE + (235,), anchor="ms")
spaced(d, 1268, "ARRASTE  →", INTER(22), ROSE_L + (255,), 8)
shadowed(im, L); slides.append(im)
# detalhes
for k, (tk, t, cx, cy, z, title, sub) in enumerate(SLIDES, 1):
    im = photo(tk, t, cx, cy, z); grad(im, 820)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); header(d, k + 1)
    spaced(d, 1072, f"DETALHE {k:02d}", INTER(24), ROSE_L + (255,), 10)
    d.text((W / 2, 1218), title, font=script(150), fill=GOLD + (255,), anchor="ms")
    d.text((W / 2, 1288), sub, font=corm(54, 500, True), fill=WHITE + (255,), anchor="ms")
    shadowed(im, L); slides.append(im)
# slide final
bg = Image.open(os.path.join(A, "flor_de_lotus", "loja_araras.jpg")).convert("RGB")
sc = max(W / bg.width, H / bg.height); bg = bg.resize((math.ceil(bg.width * sc), math.ceil(bg.height * sc)), Image.LANCZOS)
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(8)).convert("RGBA")
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
for y in range(H): sd.line((0, y, W, y), fill=(22, 10, 16, int(190 + 50 * abs(y - H / 2) / (H / 2))))
bg.alpha_composite(sh); im = bg; d = ImageDraw.Draw(im)
for r, al, wd in ((44, 220, 2), (58, 110, 1)):
    c = ROSE + (al,)
    d.line((r, r, W / 2 - 66, r), fill=c, width=wd); d.line((W / 2 + 66, r, W - r, r), fill=c, width=wd)
    d.line((W - r, r, W - r, H - r), fill=c, width=wd); d.line((W - r, H - r, r, H - r), fill=c, width=wd); d.line((r, H - r, r, r), fill=c, width=wd)
ic = fit(ICON, 90); im.alpha_composite(ic, (W // 2 - 45, 44 - ic.height // 2))
lg = fit(LOGO, 700); im.alpha_composite(lg, (W // 2 - lg.width // 2, 250 - lg.height // 2))
d.text((W / 2, 470), "Qual detalhe", font=corm(76, 500, True), fill=INK, anchor="ms")
d.text((W / 2, 560), "é o seu favorito?", font=corm(76, 600, True), fill=ROSE_L, anchor="ms")
d.text((W / 2, 625), "conta pra gente nos comentários", font=corm(42, 500, True), fill=INK + (220,), anchor="ms")
d.line((W / 2 - 230, 690, W / 2 - 50, 690), fill=ROSE + (200,), width=2); d.line((W / 2 + 50, 690, W / 2 + 230, 690), fill=ROSE + (200,), width=2)
ic = fit(ICON, 70); im.alpha_composite(ic, (W // 2 - 35, 690 - ic.height // 2))
rows = [(790, "Venha conhecer todos os modelos", corm(50, 500), INK), (880, "@flordelotusvestidos", corm(58, 600), ROSE_L),
        (960, "Rua Minas Gerais, 1188 · Centro", corm(44, 500), INK), (1015, "Cristalina – Goiás", corm(44, 500), INK),
        (1100, "(61) 99255-1874", corm(52, 600), INK), (1175, "Segunda a sexta · 13h30 às 17h30", corm(42, 500, True), INK)]
for y, t, f, c in rows: d.text((W / 2, y), t, font=f, fill=c, anchor="ms")
spaced(d, 1240, "FLOR DE LÓTUS", INTER(22), ROSE + (255,), 12)
d.text((W - 76, 82), "9/9", font=INTER(22), fill=WHITE + (180,), anchor="ra")
slides.append(im)

for i, s in enumerate(slides, 1): s.convert("RGB").save(os.path.join(OUTD, f"{i:02d}.jpg"), quality=94)
print(len(slides))
