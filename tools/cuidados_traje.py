"""Vídeo animado 'Cuidados com o traje alugado' (vestido ou terno), no estilo dos vídeos de demonstração
(etiqueta do terno / nó de gravata): logo oficial, passos numerados, ilustração animada num cartão e contatos no final.
Uso: cuidados_traje.py SAIDA_SEM_AUDIO.mp4  |  --preview DIR"""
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

def sc_cabide(d, lt):
    d.line([(260, 420), (1620, 420)], fill=A((170, 156, 148), ease(lt / 0.4)), width=14)
    for k, (cx, kind) in enumerate(((620, "v"), (1260, "t"))):
        e = back((lt - 0.3 - 0.35 * k) / 0.7); a = ease((lt - 0.3 - 0.35 * k) / 0.3)
        if a <= 0: continue
        dy = (1 - e) * -500
        hanger(d, cx, 470 + dy, 1.4, a)
        if kind == "v": dress(d, cx, 760 + dy, 1.35, a)
        else: jacket(d, cx, 640 + dy, 1.2, a)
    for k, cx in enumerate((620, 1260)):
        check_icon(d, (cx + 230, 650), 56, back((lt - 1.4 - 0.25 * k) / 0.45))
def sc_perfume(d, lt):
    xs = (360, 940, 1520); y = 980
    for k, x in enumerate(xs):
        e = back((lt - 0.3 - 0.7 * k) / 0.5); a = ease((lt - 0.3 - 0.7 * k) / 0.25)
        if a <= 0: continue
        d.ellipse((x - 230 * e, y - 230 * e, x + 230 * e, y + 230 * e), fill=A((250, 247, 245), a))
        if k == 0:  # frasco de perfume com borrifo
            d.rounded_rectangle((x - 80, y - 40, x + 80, y + 150), radius=30, fill=A(DRESS, a), outline=A(ROSE_D, a), width=8)
            d.rectangle((x - 30, y - 100, x + 30, y - 40), fill=A(ROSE_D, a)); d.rectangle((x - 12, y - 130, x + 50, y - 100), fill=A(CARD_INK, a))
            for j in range(9):
                ph = (lt * 1.6 + j * 0.13) % 1.0; ang = -0.6 + 0.15 * (j % 5)
                px = x + 60 + 160 * ph * math.cos(ang) * 1.0; py = y - 115 + 160 * ph * math.sin(ang)
                d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=A(ROSE, a * (1 - ph)))
        elif k == 1:  # relógio: espere secar
            d.ellipse((x - 120, y - 120, x + 120, y + 120), outline=A(CARD_INK, a), width=14)
            ang = math.radians(-90 + lt * 160)
            d.line([(x, y), (x + 85 * math.cos(ang), y + 85 * math.sin(ang))], fill=A(ROSE_D, a), width=12)
            d.line([(x, y), (x, y - 60)], fill=A(CARD_INK, a), width=14)
        else:
            dress(d, x, y - 190, 0.5, a)
        if k < 2: arrow(d, (x + 250, y), (xs[k + 1] - 250, y), ease((lt - 0.8 - 0.7 * k) / 0.4))
def sc_mesa(d, lt):
    cx, cy = 940, 820; ang = 14 * ease_io((lt - 0.6) / 0.6) * (1 - ease_io((lt - 2.6) / 0.6))
    a = ease(lt / 0.3)
    bowl = [(cx - 190 + 380 * i / 30, cy - 260 + 300 * math.sin(math.pi * i / 30) ** 0.8 if False else cy) for i in range(1)]
    pts = [(cx - 190, cy - 280)] + [(cx + 190 * math.cos(math.pi * i / 24), cy - 280 + 300 * math.sin(math.pi * i / 24)) for i in range(25)][::-1] + [(cx + 190, cy - 280)]
    pts = [(cx + 190 * math.cos(math.pi * i / 24), cy - 280 + 300 * math.sin(math.pi * i / 24)) for i in range(25)]
    wine = [(cx + 175 * math.cos(math.pi * i / 24), cy - 150 + 160 * math.sin(math.pi * i / 24)) for i in range(25)]
    d.polygon(rot(wine, (cx, cy + 300), ang), fill=A(WINE, a))
    d.line(rot(pts + [pts[0]], (cx, cy + 300), ang), fill=A(CARD_INK, a), width=12)
    d.line(rot([(cx, cy + 20), (cx, cy + 300)], (cx, cy + 300), ang), fill=A(CARD_INK, a), width=14)
    d.line([(cx - 130, cy + 300), (cx + 130, cy + 300)], fill=A(CARD_INK, a), width=14)
    # gota cai no guardanapo
    nap = ease((lt - 0.4) / 0.4)
    if nap > 0:
        d.polygon([(560, 1500), (1320, 1500), (1380, 1700), (500, 1700)], fill=A((255, 255, 255), nap), outline=A(ROSE, nap), width=8)
        d.line([(560, 1560), (1340, 1560)], fill=A(ROSE, nap), width=5)
    dp = (lt - 1.1) / 0.8
    if 0 < dp < 1:
        x = cx + 160; y = lerp(cy - 140, 1500, ease_io(dp))
        d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=A(WINE, 1))
    if dp >= 1: d.ellipse((cx + 130, 1520, cx + 200, 1560), fill=A(WINE, min(1, dp - 1 + 0.7)))
    check_icon(d, (1460, 1460), 56, back((lt - 2.1) / 0.45))
def chair(d, cx, cy, a):
    c = A((168, 140, 124), a)
    d.rounded_rectangle((cx - 230, cy - 420, cx + 230, cy - 60), radius=40, outline=c, width=22)
    d.rectangle((cx - 270, cy - 60, cx + 270, cy), fill=c)
    for k in (-1, 1): d.line([(cx + k * 230, cy), (cx + k * 250, cy + 300)], fill=c, width=22)
def sc_sentar(d, lt):
    chair(d, 940, 1380, ease(lt / 0.4))
    a1 = ease((lt - 0.4) / 0.4); a2 = ease((lt - 1.5) / 0.4)
    if a1 > 0:
        dress(d, 470, 600, 0.95, a1)
        sw = ease_io((lt - 0.8) / 0.6)
        arrow(d, (300, 1240), (640, 1240 + 60 * sw), sw, ROSE_D, 10)
    if a2 > 0:
        jacket(d, 1420, 560, 0.85, a2, ease_io((lt - 1.9) / 0.6))
def washer(d, cx, cy, a):
    d.rounded_rectangle((cx - 210, cy - 250, cx + 210, cy + 250), radius=40, fill=A((236, 228, 228), a), outline=A(CARD_INK, a), width=12)
    d.ellipse((cx - 140, cy - 100, cx + 140, cy + 180), outline=A(CARD_INK, a), width=14); d.ellipse((cx - 90, cy - 50, cx + 90, cy + 130), fill=A((190, 210, 226), a))
    for k in range(3): d.ellipse((cx - 160 + k * 50, cy - 210, cx - 130 + k * 50, cy - 180), fill=A(CARD_INK, a))
def iron(d, cx, cy, a):
    d.polygon([(cx - 240, cy + 120), (cx + 200, cy + 120), (cx + 150, cy - 30), (cx - 120, cy - 30)], fill=A((236, 228, 228), a), outline=A(CARD_INK, a))
    d.line([(cx - 240, cy + 120), (cx + 200, cy + 120), (cx + 150, cy - 30), (cx - 120, cy - 30), (cx - 240, cy + 120)], fill=A(CARD_INK, a), width=12)
    d.line([(cx - 100, cy - 30), (cx - 60, cy - 150), (cx + 130, cy - 150), (cx + 140, cy - 30)], fill=A(CARD_INK, a), width=14)
    for k in range(3): d.ellipse((cx - 70 + k * 70, cy + 40, cx - 50 + k * 70, cy + 60), fill=A(CARD_INK, a))
def sc_lavar(d, lt):
    for k, (cx, fn) in enumerate(((560, washer), (1320, iron))):
        a = ease((lt - 0.2 - 0.3 * k) / 0.4)
        if a > 0: fn(d, cx, 900, a)
        prohibit(d, (cx, 900), 330, (lt - 0.9 - 0.5 * k) / 0.7)
    a = ease((lt - 2.0) / 0.4)
    if a > 0:  # capa da loja com check
        d.rounded_rectangle((820, 1350, 1060, 1730), radius=30, fill=A((236, 220, 218), a), outline=A(ROSE_D, a), width=8)
        d.line([(940, 1360), (940, 1720)], fill=A(ROSE_D, a), width=5)
        d.arc((905, 1290, 975, 1360), 180, 360, fill=A(CARD_INK, a), width=10)
        check_icon(d, (1100, 1380), 46, back((lt - 2.3) / 0.45))
def sc_mancha(d, lt):
    a = ease(lt / 0.4)
    d.rounded_rectangle((330, 400, 1550, 1500), radius=60, fill=A((236, 206, 206), a))
    for k in range(3): d.line([(330 + k * 260, 400), (330 + k * 260 + 500, 1500)], fill=A((243, 222, 222), a * 0.8), width=40)
    s = ease((lt - 0.5) / 0.6)
    if s > 0:
        blob = [(940 + (110 + 30 * math.sin(i * 1.7)) * s * math.cos(2 * math.pi * i / 16), 900 + (100 + 26 * math.cos(i * 2.3)) * s * math.sin(2 * math.pi * i / 16)) for i in range(16)]
        d.polygon(blob, fill=A((120, 70, 60), 0.85))
    za = ease((lt - 1.1) / 0.5)
    if za > 0:  # mão esfregando (zigue-zague) proibida
        pts = [(700 + 480 * i / 8, 1180 + (50 if i % 2 else -50)) for i in range(9)]
        n = max(2, int(9 * za)); d.line(pts[:n], fill=A(CARD_INK, za), width=14, joint="curve")
        prohibit(d, (940, 1180), 200, (lt - 1.6) / 0.7)
def calendar(d, cx, cy, a, lt):
    d.rounded_rectangle((cx - 270, cy - 260, cx + 270, cy + 280), radius=36, fill=A((255, 255, 255), a), outline=A(CARD_INK, a), width=12)
    d.rounded_rectangle((cx - 270, cy - 260, cx + 270, cy - 140), radius=36, fill=A(ROSE_D, a))
    d.rectangle((cx - 270, cy - 180, cx + 270, cy - 140), fill=A(ROSE_D, a))
    for k in (-1, 1): d.rounded_rectangle((cx + k * 140 - 14, cy - 300, cx + k * 140 + 14, cy - 220), radius=10, fill=A(CARD_INK, a))
    for r in range(4):
        for c in range(5):
            x = cx - 200 + c * 100; y = cy - 80 + r * 90
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=A((200, 190, 190), a))
    x = cx; y = cy - 80 + 2 * 90
    d.ellipse((x - 46, y - 46, x + 46, y + 46), outline=A(NO if False else OK, a), width=0)
    ring = ease((lt - 0.8) / 0.6)
    if ring > 0: d.arc((x - 50, y - 50, x + 50, y + 50), -90, -90 + 360 * ring, fill=A(OK, a), width=12)
def sc_devolver(d, lt):
    a = ease(lt / 0.4); calendar(d, 560, 900, a, lt)
    b = back((lt - 0.9) / 0.6); ab = ease((lt - 0.9) / 0.3)
    if ab > 0:  # capa protetora
        x, y = 1330, 900; s = max(0.01, b)
        d.arc((x - 40 * s, y - 380 * s, x + 40 * s, y - 300 * s), 180, 360, fill=A(CARD_INK, ab), width=12)
        d.rounded_rectangle((x - 230 * s, y - 300 * s, x + 230 * s, y + 380 * s), radius=50, fill=A((236, 220, 218), ab), outline=A(ROSE_D, ab), width=10)
        d.line([(x, y - 290 * s), (x, y + 370 * s)], fill=A(ROSE_D, ab), width=6)
        d.ellipse((x - 22 * s, y - 200 * s, x + 22 * s, y - 156 * s), fill=A(ROSE_D, ab))
    check_icon(d, (1550, 560), 56, back((lt - 1.8) / 0.45))

STEPS = [
    dict(title="Pendure ao receber", sub="cabide é o lugar do traje,\nnada de deixar dobrado", draw=sc_cabide,
         pills=["Sempre no cabide"]),
    dict(title="Perfume antes", sub="perfume e maquiagem antes\nde vestir, e espere secar", draw=sc_perfume,
         pills=["1. perfume  ·  2. secar  ·  3. vestir"]),
    dict(title="Atenção à mesa", sub="cuidado com taças e pratos,\nguardanapo sempre no colo", draw=sc_mesa,
         pills=["Guardanapo no colo"]),
    dict(title="Ao sentar", sub="ajeite a saia do vestido\ne abra o paletó do terno", draw=sc_sentar,
         pills=["Vestido: ajeite a saia", "Terno: abra o paletó"]),
    dict(title="Não lave nem passe", sub="deixe a limpeza e o\ncuidado com a loja", draw=sc_lavar,
         pills=["A limpeza é com a gente"]),
    dict(title="Manchou? Calma", sub="não esfregue nem use produtos,\nsó avise a loja na devolução", draw=sc_mancha,
         pills=["Não esfregue · avise a loja"]),
    dict(title="Devolva no prazo", sub="no dia combinado,\nde preferência na capa protetora", draw=sc_devolver,
         pills=["No prazo  ·  na capa"]),
]
N = len(STEPS)
INTRO, OVER, OUTRO = 3.0, 2.6, 7.0
DURS = [4.6] * N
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
        il = Image.new("RGBA", (CW * 2, CH * 2), (0, 0, 0, 0)); sc_cabide(ImageDraw.Draw(il), lt + 0.0)
        card.alpha_composite(il.resize((CW, CH), Image.LANCZOS), (CX0, CY0))
    return card

def frame(t):
    im = BG.copy()
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if t < INTRO:
        put_logo(L, 620, W / 2, 640, ease(t / 0.5), ease((t - 0.1) / 1.3) * 1.15)
        a2 = ease((t - 0.9) / 0.6); dy = 30 * (1 - a2)
        spaced(d, 850 + dy, "GUIA DE CUIDADOS", font(SANS, 28), ROSE + (int(255 * a2),), 10)
        ctext(d, 910 + dy, "Traje alugado", font(CORM, 132, b"Regular"), INK + (int(255 * a2),))
        al = ease((t - 1.2) / 0.6)
        d.line((W / 2 - 70 * al, 1110, W / 2 + 70 * al, 1110), fill=ROSE + (255,), width=2)
        a3 = ease((t - 1.4) / 0.6)
        ctext(d, 1160, "vestido ou terno: como cuidar\ne aproveitar sem preocupação", font(CORMI, 50, b"Regular"), GREY + (int(255 * a3),), 10)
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
            ctext(d, 320, "Do provador à devolução,\nconfira estes 7 cuidados", font(CORM, 64, b"Regular"), INK + (int(255 * a),), 8)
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
    ctext(d2, 620 + dy, "Cuidou bem,\naproveitou muito.", font(CORMI, 76, b"Regular"), INK + (int(255 * a2),), 6)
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
    sh.save(os.path.join(out, "cuidados.jpg")); print(f"{DUR:.2f}")
else:
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sys.argv[1]], stdin=subprocess.PIPE)
    for n in range(int(round(DUR * FPS))): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print(f"{DUR:.2f}")
