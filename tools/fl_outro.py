"""Encerramento padrão Flor de Lótus (loja ao fundo, moldura rosé, logo e contatos). outro_frame(lt) -> RGB 1080x1920."""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
OUTRO = 6.0
ROSE, INK, ROSE_L = (221, 141, 142), (248, 236, 232), (240, 184, 182)
SANSSB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
def font(p, s): return ImageFont.truetype(p, s)
def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
LOGO = Image.open(os.path.join(HERE, "..", "assets", "flor_de_lotus", "logo_alpha.png")).convert("RGBA")
def logo(wd):
    h = round(LOGO.height * wd / LOGO.width)
    return LOGO.resize((wd, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))

# 3) encerramento com contatos (quadros)
# ---- encerramento no estilo da marca: loja ao fundo, moldura fina rosé, tipografia elegante ----
FONTS = os.path.join(HERE, "..", "assets", "fonts")
def corm(size, w=500, italic=False):
    f = ImageFont.truetype(os.path.join(FONTS, "CormorantGaramond-Italic[wght].ttf" if italic else "CormorantGaramond[wght].ttf"), size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
ICON = Image.open(os.path.join(HERE, "..", "assets", "flor_de_lotus", "icone_alpha.png")).convert("RGBA")
_bg = Image.open(os.path.join(HERE, "..", "assets", "flor_de_lotus", "loja_araras.jpg")).convert("RGB")
_sc = max(W * 1.1 / _bg.width, H * 1.1 / _bg.height)
_bg = _bg.resize((int(_bg.width * _sc), int(_bg.height * _sc)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(7))
_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for y in range(H):
    k = abs(y - H * 0.5) / (H * 0.5)
    ImageDraw.Draw(_sh).line((0, y, W, y), fill=(22, 10, 16, int(175 + 60 * k)))
MASC = False
TXT = {"tag": "Vestidos de festa", "cta": "Venha provar o seu favorito"}
def _tint(im, col):
    t = Image.new("RGBA", im.size, col + (0,)); t.putalpha(im.getchannel("A")); return t
def usar_tema_masculino():
    """paleta grafite + dourado, fundo da loja de ternos, sem pétalas"""
    global MASC, ROSE, ROSE_L, INK, _bg, _sh, LOGO, ICON
    MASC = True; ROSE, ROSE_L, INK = (198, 166, 112), (226, 200, 150), (240, 236, 228)
    TXT.update(tag="Ternos e vestidos de festa", cta="Venha provar o seu traje")
    LOGO = _tint(LOGO, ROSE_L); ICON = _tint(ICON, ROSE_L)
    b = Image.open(os.path.join(HERE, "..", "assets", "flor_de_lotus", "drive", "terno_preto_andando.jpg")).convert("RGB")
    sc = max(W * 1.1 / b.width, H * 1.1 / b.height)
    _bg = b.resize((int(b.width * sc), int(b.height * sc)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(9))
    _sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for y in range(H):
        k = abs(y - H * 0.5) / (H * 0.5)
        ImageDraw.Draw(_sh).line((0, y, W, y), fill=(12, 12, 14, int(195 + 50 * k)))
def petal(cx, cy, ang, h, w):
    pts = [(w * math.sin(math.pi * i / 20) ** 0.75, -i / 20 * h) for i in range(21)]
    pts += [(-w * math.sin(math.pi * i / 20) ** 0.75, -i / 20 * h) for i in range(20, -1, -1)]
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
def icon(wd, a=1.0):
    ic = ICON.resize((wd, round(ICON.height * wd / ICON.width)), Image.LANCZOS)
    if a < 1: ic.putalpha(ic.getchannel("A").point(lambda v: int(v * a)))
    return ic
def outro_frame(lt):
    z = 1 + 0.06 * min(1, lt / OUTRO)  # zoom lento no fundo
    cw, ch = int(W * 1.1 / z), int(H * 1.1 / z)
    cx, cy = _bg.width // 2, _bg.height // 2
    im = _bg.crop((cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2)).resize((W, H), Image.BICUBIC).convert("RGBA")
    im.alpha_composite(_sh)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(0 if MASC else 8):  # pétalas rosé caindo devagar
        x = (90 + i * 131 + 50 * math.sin(lt * 0.6 + i)) % W; y = (-100 + (lt * (60 + i * 9) + i * 260) % (H + 200))
        d.polygon(petal(x, y, 25 * math.sin(lt * 0.9 + i) + i * 40, 46 + (i % 3) * 14, 15 + (i % 3) * 4), fill=ROSE + (70,))
    # moldura dupla fina
    fa = ease(lt / 0.8)
    for r, al, wd in ((46, 220, 2), (60, 110, 1)):  # moldura dupla com abertura para a lótus no topo
        c = ROSE + (int(al * fa),)
        d.line((r, r, W / 2 - 70, r), fill=c, width=wd); d.line((W / 2 + 70, r, W - r, r), fill=c, width=wd)
        d.line((W - r, r, W - r, H - r), fill=c, width=wd); d.line((W - r, H - r, r, H - r), fill=c, width=wd); d.line((r, H - r, r, r), fill=c, width=wd)
    L.alpha_composite(icon(90, fa), (W // 2 - 45, 22))
    # logo
    lg = logo(860); a = ease((lt - 0.2) / 0.8)
    m = Image.new("L", lg.size, 0); ImageDraw.Draw(m).rectangle((0, 0, int(lg.width * ease((lt - 0.2) / 1.2) * 1.15), lg.height), fill=255)
    al = lg.getchannel("A").point(lambda v: int(v * a))
    lg.putalpha(ImageChops.multiply(al, m.filter(ImageFilter.GaussianBlur(16))))
    L.alpha_composite(lg, (W // 2 - lg.width // 2, 520 - lg.height // 2))
    def line(y, t, f, col, at, sp=0):
        if at <= 0: return
        dy = 24 * (1 - at); A = int(255 * at)
        if sp:
            tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
            for c in t: d.text((x, y + dy), c, font=f, fill=col + (A,)); x += d.textlength(c, font=f) + sp
        else: d.text((W / 2, y + dy), t, font=f, fill=col + (A,), anchor="ma")
    line(680, TXT["tag"], corm(70, 500, True), ROSE_L, ease((lt - 0.7) / 0.6))
    # divisor com lótus
    da = ease((lt - 1.0) / 0.6)
    if da > 0:
        d.line((W / 2 - 60 - 200 * da, 822, W / 2 - 60, 822), fill=ROSE + (int(200 * da),), width=2)
        d.line((W / 2 + 60, 822, W / 2 + 60 + 200 * da, 822), fill=ROSE + (int(200 * da),), width=2)
        L.alpha_composite(icon(80, da), (W // 2 - 40, 796))
    line(880, TXT["cta"], corm(60, 500), INK, ease((lt - 1.2) / 0.6))
    rows = [(1130, "@flordelotusvestidos", corm(62, 600), ROSE_L),
            (1240, "Rua Minas Gerais, 1188 · Centro", corm(48, 500), INK),
            (1302, "Cristalina – Goiás", corm(48, 500), INK),
            (1400, "(61) 99255-1874", corm(54, 600), INK),
            (1500, "Segunda a sexta · 13h30 às 17h30", corm(46, 500, True), INK)]
    for k, (y, t, f, col) in enumerate(rows): line(y, t, f, col, ease((lt - 1.7 - k * 0.25) / 0.6))
    line(1700, "FLOR DE LÓTUS", font(SANSSB, 26), ROSE, ease((lt - 3.0) / 0.6), 12)
    im.alpha_composite(L)
    return im.convert("RGB")

