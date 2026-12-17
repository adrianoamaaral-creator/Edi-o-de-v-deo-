"""Vídeo animado 'Como fechar o zíper do vestido' (zíper invisível + colchete), estilo clean dos vídeos de demonstração.
Uso: ziper_vestido.py SAIDA_SEM_AUDIO.mp4  |  --preview DIR"""
import sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
SANSB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
SANSSB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
CORM = os.path.join(HERE, "..", "assets", "fonts", "CormorantGaramond[wght].ttf")
CORMI = os.path.join(HERE, "..", "assets", "fonts", "CormorantGaramond-Italic[wght].ttf")
_F = {}
def font(p, s, w=None):
    if (p, s, w) not in _F:
        f = ImageFont.truetype(p, s)
        if w: f.set_variation_by_axes([{b"Light": 300, b"Regular": 400, b"Medium": 500, b"SemiBold": 600}[w]])
        _F[p, s, w] = f
    return _F[p, s, w]

# estética clean: fundo off-white, texto grafite, detalhes em rosé suave
BG1 = BG2 = (250, 247, 245)
INK = (58, 50, 52)          # texto principal
GREY = (128, 118, 118)      # texto secundário
HAIR = (226, 214, 212)      # linhas finas
ROSE = (200, 132, 134)      # rosé de destaque
ROSE_D = (188, 128, 130)    # traços/setas nas ilustrações
ROSE_DIM = (232, 222, 220)
CARD = (243, 237, 235)      # painel da ilustração (sem borda)
CARD_INK = (92, 82, 84)
WINE = (150, 62, 82)
SUIT = (64, 64, 74)
NO = (196, 96, 100)
DRESS = (226, 172, 170)
OK = (122, 160, 132)

def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def ease_io(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def back(t):
    t = max(0.0, min(1.0, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t

def make_bg():
    g = Image.new("RGB", (1, H))
    for y in range(H):
        k = y / (H - 1); g.putpixel((0, y), tuple(int(lerp(BG1[i], BG2[i], k)) for i in range(3)))
    return g.resize((W, H)).convert("RGBA")
BG = make_bg()

def petal_poly(cx, cy, ang, h, w):
    pts = [(w * math.sin(math.pi * i / 20) ** 0.75, -i / 20 * h) for i in range(21)]
    pts += [(-w * math.sin(math.pi * i / 20) ** 0.75, -i / 20 * h) for i in range(20, -1, -1)]
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
def floating_petals(d, t):
    for i in range(9):
        ph = i * 1.37
        x = (120 + i * 117 + 60 * math.sin(t * 0.5 + ph)) % W
        y = H + 200 - ((t * (38 + i * 7) + i * 230) % (H + 400))
        sc = 0.18 + (i % 3) * 0.05
        d.polygon(petal_poly(x, y, 40 * math.sin(t * 0.8 + ph) + i * 30, 160 * sc, 50 * sc), fill=ROSE + (55,))

LOGO_SRC = Image.open(os.path.join(HERE, "..", "assets", "flor_de_lotus", "logo_alpha.png")).convert("RGBA")
_LC = {}
def logo(wd):
    if wd not in _LC:
        h = round(LOGO_SRC.height * wd / LOGO_SRC.width)
        _LC[wd] = LOGO_SRC.resize((wd, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    return _LC[wd]
def put_logo(L, wd, cx, cy, a=1.0, wipe=1.0):
    lg = logo(wd).copy()
    if a < 1 or wipe < 1:
        al = lg.getchannel("A").point(lambda v: int(v * max(0, a)))
        if wipe < 1:
            m = Image.new("L", lg.size, 0)
            ImageDraw.Draw(m).rectangle((0, 0, int(lg.width * max(0, wipe)), lg.height), fill=255)
            al = ImageChops.multiply(al, m.filter(ImageFilter.GaussianBlur(18)))
        lg.putalpha(al)
    L.alpha_composite(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)))

# ---------------- ilustrações (desenhadas em 2x no cartão: 1880 x 2200) ----------------
CX0, CY0, CW, CH = 70, 560, 940, 1100
def A(c, a): return c + (int(255 * max(0, min(1, a))),)
def rot(pts, c, ang):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]

def hanger(d, cx, cy, s, a):
    c = A((150, 120, 100), a); w = int(12 * s)
    d.arc((cx - 34 * s, cy - 70 * s, cx + 34 * s, cy - 2 * s), 180, 30, fill=c, width=w)
    d.line([(cx, cy), (cx - 200 * s, cy + 120 * s), (cx + 200 * s, cy + 120 * s), (cx, cy)], fill=c, width=w, joint="curve")
def dress(d, cx, top, s, a, col=DRESS):
    """vestido longo: alças, corpete, cintura e saia evasê (top = altura do decote)"""
    c = A(col, a); dk = A(tuple(int(v * 0.8) for v in col), a)
    d.line([(cx - 70 * s, top), (cx - 60 * s, top - 90 * s)], fill=dk, width=int(10 * s))
    d.line([(cx + 70 * s, top), (cx + 60 * s, top - 90 * s)], fill=dk, width=int(10 * s))
    d.polygon([(cx - 92 * s, top), (cx + 92 * s, top), (cx + 70 * s, top + 190 * s), (cx - 70 * s, top + 190 * s)], fill=c)
    d.polygon([(cx - 70 * s, top + 190 * s), (cx + 70 * s, top + 190 * s), (cx + 250 * s, top + 760 * s), (cx - 250 * s, top + 760 * s)], fill=c)
    d.line([(cx - 70 * s, top + 190 * s), (cx + 70 * s, top + 190 * s)], fill=dk, width=int(12 * s))
    for k in (-1, 1):  # pregas
        d.line([(cx + k * 30 * s, top + 220 * s), (cx + k * 100 * s, top + 740 * s)], fill=dk, width=int(5 * s))
def jacket(d, cx, top, s, a, open_=0.0):
    c = A(SUIT, a); sh = A((255, 255, 255), a); lp = A((30, 30, 38), a); tie = A(WINE, a)
    d.polygon([(cx - 210 * s, top + 40 * s), (cx + 210 * s, top + 40 * s), (cx + 250 * s, top + 560 * s), (cx - 250 * s, top + 560 * s)], fill=c)
    for k in (-1, 1):  # mangas
        d.polygon([(cx + k * 210 * s, top + 40 * s), (cx + k * 290 * s, top + 140 * s), (cx + k * 300 * s, top + 600 * s), (cx + k * 245 * s, top + 600 * s), (cx + k * 230 * s, top + 200 * s)], fill=c)
    g = 70 * open_ * s
    d.polygon([(cx - 60 * s, top), (cx + 60 * s, top), (cx + 18 * s + g, top + 330 * s), (cx - 18 * s - g, top + 330 * s)], fill=sh)
    d.polygon([(cx - 14 * s, top + 30 * s), (cx + 14 * s, top + 30 * s), (cx + 22 * s, top + 280 * s), (cx, top + 320 * s), (cx - 22 * s, top + 280 * s)], fill=tie)
    for k in (-1, 1):  # lapelas
        d.polygon([(cx + k * 60 * s, top), (cx + k * 120 * s, top + 40 * s), (cx + k * 80 * s, top + 120 * s), (cx + k * (18 * s + g), top + 340 * s)], fill=lp)
    if open_ < 0.5:
        d.ellipse((cx - 14 * s, top + 380 * s, cx + 14 * s, top + 408 * s), fill=A((20, 20, 26), a))
    else:
        for k in (-1, 1): d.line([(cx + k * g, top + 330 * s), (cx + k * (g + 30 * s), top + 560 * s)], fill=lp, width=int(8 * s))
def check_icon(d, c, r, a):
    if a <= 0: return
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=A(OK, a))
    d.line([(c[0] - r * .45, c[1]), (c[0] - r * .1, c[1] + r * .38), (c[0] + r * .5, c[1] - r * .38)], fill=A((255, 255, 255), a), width=int(r * .24))
def prohibit(d, c, r, prog, a=1.0):
    """círculo de 'não faça' desenhado aos poucos"""
    if prog <= 0: return
    w = int(r * 0.16); col = A(NO, a)
    d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), -90, -90 + 360 * min(1, prog / 0.7), fill=col, width=w)
    sp = ease((prog - 0.65) / 0.35)
    if sp > 0:
        p0 = (c[0] - r * .7, c[1] - r * .7); p1 = (lerp(p0[0], c[0] + r * .7, sp), lerp(p0[1], c[1] + r * .7, sp))
        d.line([p0, p1], fill=col, width=w)
def arrow(d, p0, p1, a, col=ROSE_D, w=10):
    if a <= 0: return
    c = A(col, a); x = lerp(p0[0], p1[0], a); y = lerp(p0[1], p1[1], a)
    d.line([p0, (x, y)], fill=c, width=w)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); L = 34
    d.polygon([(x, y), (x - L * math.cos(ang - .5), y - L * math.sin(ang - .5)), (x - L * math.cos(ang + .5), y - L * math.sin(ang + .5))], fill=c)

SKIN = (240, 222, 210)
METAL = (150, 148, 156)
GOLD = (196, 170, 128)

def hook_eye(d, cx, y, s, a, k):
    """colchete: k = 1 fechado (gancho dentro do olho), 0 aberto"""
    w = max(2, int(6 * s)); c = A(METAL, a)
    ex = cx + 18 * s
    d.ellipse((ex - 10 * s, y - 10 * s, ex + 10 * s, y + 10 * s), outline=c, width=w)
    hx = lerp(cx - 70 * s, cx + 10 * s, k)
    d.line([(hx - 40 * s, y), (hx + 8 * s, y)], fill=c, width=w)
    d.arc((hx - 2 * s, y, hx + 18 * s, y + 20 * s), 270, 90, fill=c, width=w)

def back_dress(d, cx, top, s, a, zs, hook=1.0):
    """vestido visto de costas; zs = 0 zíper fechado, 1 aberto até o fim"""
    c = A(DRESS, a); dk = A(tuple(int(v * 0.82) for v in DRESS), a)
    for k in (-1, 1):
        d.line([(cx + k * 150 * s, top + 10 * s), (cx + k * 130 * s, top - 110 * s)], fill=dk, width=int(12 * s))
    d.polygon([(cx - 190 * s, top), (cx + 190 * s, top), (cx + 150 * s, top + 520 * s), (cx - 150 * s, top + 520 * s)], fill=c)
    d.polygon([(cx - 150 * s, top + 520 * s), (cx + 150 * s, top + 520 * s), (cx + 420 * s, top + 1150 * s), (cx - 420 * s, top + 1150 * s)], fill=c)
    d.line([(cx - 150 * s, top + 520 * s), (cx + 150 * s, top + 520 * s)], fill=dk, width=int(8 * s))
    ZL = 760 * s; ys = top + zs * ZL
    d.line([(cx, ys), (cx, top + ZL)], fill=dk, width=max(2, int(4 * s)))
    if zs > 0.01:
        gw = 70 * s * min(1, zs * 1.6); gt = gw * (1 - hook); ym = top + (ys - top) * 0.35 * hook
        poly = [(cx - gt, top), (cx + gt, top), (cx + gw, ym), (cx, ys), (cx - gw, ym)]
        d.polygon(poly, fill=A(SKIN, a))
        d.line([(cx - gt, top), (cx - gw, ym), (cx, ys), (cx + gw, ym), (cx + gt, top)], fill=dk, width=max(2, int(4 * s)))
    # cursor + puxador
    d.rounded_rectangle((cx - 13 * s, ys - 6 * s, cx + 13 * s, ys + 24 * s), radius=int(6 * s), fill=A(GOLD, a))
    d.rounded_rectangle((cx - 7 * s, ys + 20 * s, cx + 7 * s, ys + 62 * s), radius=int(5 * s), fill=A(GOLD, a))
    # colchete no topo
    hook_eye(d, cx, top + 22 * s, s * 0.9, a, hook)
    return ys

def badge(d, c, r, n, a):
    if a <= 0: return
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=A(ROSE, a))
    d.text(c, str(n), font=font(SANSB, int(r * 1.1)), fill=A((255, 255, 255), a), anchor="mm")

def sc_over(d, lt):
    back_dress(d, 940, 420, 1.15, ease(lt / 0.5), 0.0, 1.0)

def sc_abrir(d, lt):
    a = ease(lt / 0.4)
    hk = 1 - ease((lt - 0.4) / 0.4)
    zs = ease_io((lt - 0.9) / 1.2)
    back_dress(d, 940, 380, 1.15, a, zs, hk)
    arrow(d, (1280, 520), (1280, 1180), ease((lt - 0.9) / 1.0))
    check_icon(d, (1440, 420), 56, back((lt - 2.2) / 0.45))

def sc_vestir(d, lt):
    e = ease_io(lt / 1.4); a = ease(lt / 0.4)
    dress(d, 940, 520 + (1 - e) * 320, 1.15, a)
    for k, x in enumerate((420, 1460)):
        arrow(d, (x, 1500), (x, 700), ease((lt - 0.3 - 0.15 * k) / 1.0))
    check_icon(d, (1460, 420), 56, back((lt - 1.9) / 0.45))

def sc_alinhar(d, lt):
    a = ease(lt / 0.4)
    back_dress(d, 940, 380, 1.15, a, 0.55, 0)
    e = ease_io((lt - 0.6) / 1.0); wy = 380 + 520 * 1.15
    for k in (-1, 1):
        off = k * 60 * (1 - e)
        for j in range(5):
            x0 = 940 + k * (40 + j * 70)
            d.line([(x0, wy + off), (x0 + k * 40, wy + off)], fill=A(ROSE_D, a), width=8)
    arrow(d, (360, wy + 120), (360, wy), ease((lt - 0.6) / 0.8))
    arrow(d, (1520, wy - 120), (1520, wy), ease((lt - 0.6) / 0.8))
    check_icon(d, (1440, 420), 56, back((lt - 1.9) / 0.45))

def sc_segurar(d, lt):
    a = ease(lt / 0.4)
    zs = 1 - 0.7 * ease_io((lt - 1.0) / 1.6)
    ys = back_dress(d, 940, 380, 1.15, a, zs, 1)
    zb = 380 + 760 * 1.15
    arrow(d, (760, zb - 120), (760, zb + 160), ease((lt - 0.4) / 0.6))
    badge(d, (660, zb - 120), 40, 1, ease((lt - 0.4) / 0.4))
    arrow(d, (1130, ys + 140), (1130, ys - 160), ease((lt - 0.9) / 0.6))
    badge(d, (1230, ys + 140), 40, 2, ease((lt - 0.9) / 0.4))

def sc_cursor(d, lt):
    a = ease(lt / 0.4)
    y = lerp(1550, 650, ease_io((lt - 0.5) / 1.6))
    top, bot = 250, 1850
    # abertura em "olho": presa em cima pelo colchete e embaixo pelo cursor
    d.rectangle((240, top, 1640, bot), fill=A(DRESS, a))
    dk = A(tuple(int(v * 0.82) for v in DRESS), a)
    if y - top > 20:
        side = [(940 + 110 * max(0.0, math.sin(math.pi * (yy - top) / (y - top))) ** 0.8, yy) for yy in [top + (y - top) * i / 30 for i in range(31)]]
        other = [(1880 - x, yy) for x, yy in side[::-1]]
        d.polygon(side + other, fill=A(SKIN, a)); d.line(side, fill=dk, width=6); d.line(other, fill=dk, width=6)
    d.line([(940, y), (940, bot)], fill=dk, width=6)
    for yy in range(300, 1800, 60):  # guia reta
        d.line([(1180, yy), (1180, yy + 30)], fill=A(ROSE_D, a * 0.7), width=6)
    d.rounded_rectangle((900, y - 20, 980, y + 80), radius=20, fill=A(GOLD, a))
    d.rounded_rectangle((920, y + 70, 960, y + 200), radius=16, fill=A(GOLD, a))
    arrow(d, (1300, 1500), (1300, 800), ease((lt - 0.5) / 1.2))
    check_icon(d, (1500, 520), 56, back((lt - 2.2) / 0.45))

def sc_colchete(d, lt):
    a = ease(lt / 0.4)
    d.rectangle((240, 700, 1640, 1800), fill=A(DRESS, a))
    d.rectangle((240, 520, 1640, 700), fill=A(SKIN, a))
    dk = A(tuple(int(v * 0.82) for v in DRESS), a)
    k = ease_io((lt - 0.6) / 1.0); gt = 60 * (1 - k)
    d.polygon([(940 - gt, 700), (940 + gt, 700), (1030, 1800), (850, 1800)], fill=A(SKIN, a))
    d.line([(940 - gt, 700), (850, 1800)], fill=dk, width=6); d.line([(940 + gt, 700), (1030, 1800)], fill=dk, width=6)
    hook_eye(d, 900, 790, 5.0, a, k)
    arrow(d, (1300, 1700), (1300, 1150), ease((lt - 1.9) / 0.8))
    check_icon(d, (1440, 900), 70, back((lt - 1.6) / 0.45))

def sc_tirar(d, lt):
    a = ease(lt / 0.4)
    zs = ease_io((lt - 0.5) / 1.1)
    hk = 1 - ease((lt - 1.9) / 0.4)
    back_dress(d, 940, 380, 1.15, a, zs, hk)
    arrow(d, (1280, 560), (1280, 1180), ease((lt - 0.5) / 0.9))
    badge(d, (1380, 560), 44, 1, back((lt - 0.4) / 0.4))
    badge(d, (1120, 400), 44, 2, back((lt - 1.8) / 0.4))

STEPS = [
    dict(title="Abra tudo antes", sub="solte o colchete e desça\no zíper até o final", draw=sc_abrir,
         pills=["Colchete aberto · zíper até o fim"]),
    dict(title="Vista sem pressa", sub="entre na peça com calma,\nsem puxar pelo zíper", draw=sc_vestir,
         pills=["Nada de forçar"]),
    dict(title="Alinhe a peça", sub="cintura e costuras no lugar\nantes de começar a fechar", draw=sc_alinhar,
         pills=["Costuras alinhadas"]),
    dict(title="Colchete primeiro", sub="feche o colchete antes\nde subir o zíper", draw=sc_colchete,
         pills=["Ele segura e alinha o topo"]),
    dict(title="Firme a base", sub="uma mão segura embaixo,\na outra sobe o cursor", draw=sc_segurar,
         pills=["Tecido esticado, sem dobras"]),
    dict(title="Invisível: devagar", sub="suba só pelo cursor, em linha reta,\nsem puxar o tecido", draw=sc_cursor,
         pills=["Travou? Desça um pouco e suba de novo"]),
    dict(title="Para tirar: ao contrário", sub="primeiro desça o zíper,\ndepois abra o colchete", draw=sc_tirar,
         pills=["1. zíper · 2. colchete"]),
]

N = len(STEPS)
INTRO, OVER, OUTRO = 3.0, 2.6, 7.0
DURS = [4.6] * N
if "--narrado" in sys.argv:  # tempos casados com assets/flor_de_lotus/vozes/narracao_ziper.m4a
    INTRO, OVER, OUTRO = 5.3, 4.65, 13.5
    DURS = [7.05, 5.05, 4.9, 6.4, 6.5, 10.0, 6.65]
if "--narrado2" in sys.argv:  # tempos casados com assets/flor_de_lotus/vozes/natal_rua_2_4.m4a (2ª gravação)
    INTRO, OVER, OUTRO = 6.8, 3.8, 11.5
    DURS = [5.4, 3.9, 9.3, 5.65, 7.25, 9.0, 4.9]
STARTS = [sum(DURS[:k]) for k in range(N)]
T_STEPS = INTRO + OVER; TS_TOTAL = sum(DURS)
DUR = T_STEPS + TS_TOTAL + OUTRO
ROW_T, BTN_T = [1.3, 1.65, 2.0, 2.35], 3.0
def step_at(ts):
    i = max(k for k in range(N) if STARTS[k] <= ts)
    return i, ts - STARTS[i], DURS[i]

def ctext(d, y, t, f, fill, spacing=12):
    d.multiline_text((W / 2, y), t, font=f, fill=fill, anchor="ma", align="center", spacing=spacing)
def spaced(d, cy, t, f, fill, sp):
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, cy), c, font=f, fill=fill); x += d.textlength(c, font=f) + sp
def with_alpha(layer, a):
    if a >= 1: return layer
    layer.putalpha(layer.getchannel("A").point(lambda v: int(v * max(0, a)))); return layer
def pill(d, x, y, text, a):
    if a <= 0: return
    f = font(CORMI, 44, b"Medium"); tw = d.textlength(text, font=f)
    d.text((x, y), text, font=f, fill=INK + (int(255 * a),), anchor="mm")
    g = 40 * ease(a)
    for k in (-1, 1):
        x0 = x + k * (tw / 2 + 26); d.line((x0, y + 2, x0 + k * g, y + 2), fill=ROSE + (int(255 * a),), width=2)

CARD_BASE = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(CARD_BASE).rounded_rectangle((CX0, CY0, CX0 + CW, CY0 + CH), radius=36, fill=CARD + (255,))
def card_layer(t):
    card = CARD_BASE.copy()
    ts = t - T_STEPS
    if 0 <= ts < TS_TOTAL:
        i, lt, SD = step_at(ts)
        fade = 1 - ease((lt - SD + 0.35) / 0.3)
        il = Image.new("RGBA", (CW * 2, CH * 2), (0, 0, 0, 0)); STEPS[i]["draw"](ImageDraw.Draw(il), lt)
        il = il.resize((CW, CH), Image.LANCZOS)
        card.alpha_composite(with_alpha(il, fade), (CX0, CY0))
        d = ImageDraw.Draw(card); ps = STEPS[i]["pills"]
        for k, ptxt in enumerate(ps):
            y = CY0 + CH - 70 - (len(ps) - 1 - k) * 66
            pill(d, W / 2, y, ptxt.replace("  ·  ", " · "), ease((lt - 2.2 - 0.3 * k) / 0.4) * fade)
    elif ts < 0:  # cartão de abertura com cabide, vestido e terno
        lt = ts + OVER
        il = Image.new("RGBA", (CW * 2, CH * 2), (0, 0, 0, 0)); sc_over(ImageDraw.Draw(il), lt)
        card.alpha_composite(il.resize((CW, CH), Image.LANCZOS), (CX0, CY0))
    return card

def frame(t):
    im = BG.copy()
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if t < INTRO:
        put_logo(L, 620, W / 2, 640, ease(t / 0.5), ease((t - 0.1) / 1.3) * 1.15)
        a2 = ease((t - 0.9) / 0.6); dy = 30 * (1 - a2)
        spaced(d, 850 + dy, "PASSO A PASSO", font(SANS, 28), ROSE + (int(255 * a2),), 10)
        ctext(d, 910 + dy, "Zíper invisível", font(CORM, 124, b"Regular"), INK + (int(255 * a2),))
        al = ease((t - 1.2) / 0.6)
        d.line((W / 2 - 70 * al, 1110, W / 2 + 70 * al, 1110), fill=ROSE + (255,), width=2)
        a3 = ease((t - 1.4) / 0.6)
        ctext(d, 1160, "como fechar o vestido do jeito certo,\ncom colchete e sem forçar", font(CORMI, 50, b"Regular"), GREY + (int(255 * a3),), 10)
        im.alpha_composite(with_alpha(L, 1 - ease((t - INTRO + 0.35) / 0.35)))
        return im.convert("RGB")
    if t < DUR - OUTRO + 0.6:
        put_logo(L, 300, W / 2, 170)
        ck = back((t - INTRO) / 0.6)
        card = card_layer(t)
        if ck < 1:
            s = max(0.01, 0.85 + 0.15 * ck)
            sc = card.resize((int(W * s), int(H * s)), Image.BILINEAR)
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0)); card.paste(sc, (int(W * (1 - s) / 2), int(1110 - 1110 * s)))
            card = with_alpha(card, max(0, ck))
        ts = t - T_STEPS
        if ts < 0:
            a = ease((t - INTRO - 0.3) / 0.6)
            ctext(d, 320, "Feche o vestido do jeito certo\nem 7 passos", font(CORM, 64, b"Regular"), INK + (int(255 * a),), 8)
        elif ts < TS_TOTAL:
            i, lt, SD = step_at(ts); st = STEPS[i]
            fo = 1 - ease((lt - SD + 0.3) / 0.3)
            an = ease(lt / 0.4) * fo
            spaced(d, 262, f"{i + 1:02d}  /  07", font(SANS, 26), ROSE + (int(255 * an),), 6)
            at = ease((lt - 0.15) / 0.4) * fo; dy = 20 * (1 - ease((lt - 0.15) / 0.4))
            ctext(d, 304 + dy, st["title"], font(CORM, 80, b"Medium"), INK + (int(255 * at),))
            at2 = ease((lt - 0.35) / 0.4) * fo
            ctext(d, 420 + dy, st["sub"], font(SANS, 34), GREY + (int(255 * at2),), 10)
            seg, gap = 64, 14; x0 = W / 2 - (N * seg + (N - 1) * gap) / 2
            for j in range(N):
                x = x0 + j * (seg + gap)
                d.line((x, 1745, x + seg, 1745), fill=(ROSE if j <= i else HAIR) + (255,), width=3)
        out = 1 - ease((t - (DUR - OUTRO + 0.2)) / 0.4)
        im.alpha_composite(with_alpha(card, out)); im.alpha_composite(with_alpha(L, out))
        if not (out < 1 and t >= DUR - OUTRO + 0.2):
            return im.convert("RGB")
    lt = t - (DUR - OUTRO + 0.4)
    L2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(L2)
    put_logo(L2, int(560 + 20 * ease(lt / 3)), W / 2, 470, ease(lt / 0.6), ease(lt / 1.2) * 1.15)
    a2 = ease((lt - 0.5) / 0.6); dy = 30 * (1 - a2)
    ctext(d2, 620 + dy, "Fechou certinho,\naproveite a festa.", font(CORMI, 76, b"Regular"), INK + (int(255 * a2),), 6)
    a = ease((lt - 1.0) / 0.6)
    d2.line((W / 2 - 70 * a, 840, W / 2 + 70 * a, 840), fill=ROSE + (int(255 * a),), width=2)
    X0, IX = 230, 170
    rows = [
        ("ig", 935, [("@flordelotusvestidos", font(SANSSB, 42), ROSE)]),
        ("pin", 1060, [("Rua Minas Gerais, nº 1188 – Centro", font(SANS, 36), INK), ("Cristalina – Goiás", font(SANS, 36), INK)]),
        ("phone", 1215, [("(61) 99255-1874", font(SANS, 40), INK)]),
        ("clock", 1335, [("Segunda a sexta-feira", font(SANS, 36), INK), ("das 13h30 às 17h30", font(SANS, 36), INK)]),
    ]
    for k, (ic, y, lines) in enumerate(rows):
        ak = ease((lt - ROW_T[k]) / 0.5)
        if ak <= 0: continue
        A_ = int(255 * ak); dx = 30 * (1 - ak); c = ROSE + (A_,)
        if k: d2.line((X0 + dx, y - 34, W - 170, y - 34), fill=HAIR + (A_,), width=2)
        cx, cy = IX + dx, y + 26
        if ic == "ig":
            d2.rounded_rectangle((cx - 24, cy - 24, cx + 24, cy + 24), radius=13, outline=c, width=5)
            d2.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), outline=c, width=5); d2.ellipse((cx + 11, cy - 17, cx + 17, cy - 11), fill=c)
        elif ic == "pin":
            d2.polygon([(cx - 20, cy - 4), (cx + 20, cy - 4), (cx, cy + 30)], fill=c)
            d2.ellipse((cx - 21, cy - 34, cx + 21, cy + 8), fill=c); d2.ellipse((cx - 8, cy - 21, cx + 8, cy - 5), fill=BG2 + (A_,))
        elif ic == "phone":
            d2.rounded_rectangle((cx - 17, cy - 28, cx + 17, cy + 28), radius=8, outline=c, width=5)
            d2.line((cx - 6, cy + 18, cx + 6, cy + 18), fill=c, width=4)
        else:
            d2.ellipse((cx - 25, cy - 25, cx + 25, cy + 25), outline=c, width=5)
            d2.line((cx, cy, cx, cy - 15), fill=c, width=5); d2.line((cx, cy, cx + 12, cy + 6), fill=c, width=5)
        yy = y
        for txt, f, col in lines:
            d2.text((X0 + dx, yy), txt, font=f, fill=col + (A_,)); yy += f.size + 16
    a3 = ease((lt - BTN_T) / 0.6); pw, ph, y0 = 560, 96, 1560
    d2.rounded_rectangle((W / 2 - pw / 2, y0, W / 2 + pw / 2, y0 + ph), radius=48, outline=ROSE + (int(255 * a3),), width=3)
    d2.text((W / 2, y0 + ph / 2), "Salve e compartilhe", font=font(SANS, 36), fill=ROSE + (int(255 * a3),), anchor="mm")
    im.alpha_composite(L2)
    return im.convert("RGB")

if "--preview" in sys.argv:
    out = sys.argv[sys.argv.index("--preview") + 1]; os.makedirs(out, exist_ok=True)
    times = [2.0, INTRO + 2.0] + [T_STEPS + STARTS[i] + DURS[i] - 1.0 for i in range(N)] + [DUR - 0.3]
    th = [frame(tt).resize((270, 480)) for tt in times]
    sh = Image.new("RGB", (270 * 5, 480 * 2))
    for k, x in enumerate(th): sh.paste(x, (270 * (k % 5), 480 * (k // 5)))
    sh.save(os.path.join(out, "ziper.jpg")); print(f"{DUR:.2f}")
else:
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sys.argv[1]], stdin=subprocess.PIPE)
    for n in range(int(round(DUR * FPS))): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print(f"{DUR:.2f}")
