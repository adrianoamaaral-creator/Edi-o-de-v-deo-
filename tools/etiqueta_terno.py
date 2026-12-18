"""Vídeo animado 'Etiqueta do terno' — identidade Flor de Lótus (logo oficial, preto + rosé).
Uma ilustração original de terno; a câmera aproxima em cada detalhe com destaque e medida.
Uso: etiqueta_terno.py > frames.raw (rgb24 1080x1920 @30)  |  --preview DIR  |  --dur"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
SANSB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
SANSSB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
_F = {}
def font(p, s):
    if (p, s) not in _F: _F[p, s] = ImageFont.truetype(p, s)
    return _F[p, s]

# visual masculino: grafite + dourado envelhecido (os nomes ROSE* foram mantidos, agora são o dourado)
BG1, BG2 = (30, 32, 37), (8, 9, 11)
INK = (236, 232, 224)
ROSE = (198, 166, 112)       # dourado (destaques)
ROSE_D = (156, 118, 58)      # dourado escuro (anéis, etiquetas)
ROSE_DIM = (78, 72, 62)
CARD = (232, 229, 223)
CARD_INK = (30, 32, 40)

def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def ease_io(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def back(t):
    t = max(0.0, min(1.0, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t

# ---------------- fundo ----------------
def make_bg():
    g = Image.new("RGB", (1, H))
    for y in range(H):
        k = y / (H - 1); g.putpixel((0, y), tuple(int(lerp(BG1[i], BG2[i], k)) for i in range(3)))
    im = g.resize((W, H)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse((-300, -200, 700, 700), fill=(90, 96, 110, 60)); d.ellipse((600, 1300, 1500, 2200), fill=ROSE + (18,))
    im = Image.alpha_composite(im, ov.filter(ImageFilter.GaussianBlur(120)))
    # risca de giz sutil, como tecido de terno
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
    for x in range(18, W, 36): ds.line((x, 0, x, H), fill=(255, 255, 255, 9), width=2)
    return Image.alpha_composite(im, st)
BG = make_bg()

def petal_poly(cx, cy, ang, h, w):
    pts = []
    for i in range(21):
        s = i / 20; pts.append((w * math.sin(math.pi * s) ** 0.75, -s * h))
    for i in range(20, -1, -1):
        s = i / 20; pts.append((-w * math.sin(math.pi * s) ** 0.75, -s * h))
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
def floating_petals(d, t):
    return  # sem pétalas no visual masculino
    for i in range(9):
        ph = i * 1.37
        x = (120 + i * 117 + 60 * math.sin(t * 0.5 + ph)) % W
        y = H + 200 - ((t * (38 + i * 7) + i * 230) % (H + 400))
        sc = 0.18 + (i % 3) * 0.05
        d.polygon(petal_poly(x, y, 40 * math.sin(t * 0.8 + ph) + i * 30, 160 * sc, 50 * sc), fill=ROSE + (60,))

# ---------------- logo oficial ----------------
LOGO_SRC = Image.open(os.path.join(HERE, "..", "assets", "flor_de_lotus", "logo_alpha.png")).convert("RGBA")
LOGO_SRC = Image.merge("RGBA", (*Image.new("RGB", LOGO_SRC.size, (214, 190, 146)).split(), LOGO_SRC.getchannel("A")))  # logo em dourado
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

# ---------------- ilustração do terno (coordenadas 1200x3000, desenhada em 2x) ----------------
FS = 2; FW, FH = 1200, 3000
SKIN, SKIN_D = (236, 196, 172), (196, 150, 128)
HAIR = (58, 40, 34)
SHIRT, SHIRT_D = (255, 255, 255), (200, 190, 196)
JACKET, JACKET_D, LAPEL = (52, 54, 66), (30, 31, 40), (42, 44, 56)
TROUSER, TROUSER_D = (48, 50, 62), (30, 31, 40)
TIE, TIE_D = (118, 24, 36), (70, 12, 20)
SHOE = (22, 18, 18)
BELT, BUCKLE = (60, 40, 32), (205, 196, 186)

def mirror(pts): return [(FW - x, y) for x, y in pts]

def draw_figure(ghost=False, open_=False):
    im = Image.new("RGBA", (FW * FS, FH * FS), (0, 0, 0, 0))
    jl = Image.new("RGBA", im.size, (0, 0, 0, 0))  # camada do paletó (pode ficar translúcida)
    d = ImageDraw.Draw(im); dj = ImageDraw.Draw(jl)
    def Q(pts): return [(x * FS, y * FS) for x, y in pts]
    def poly(dd, pts, fill, outline=None, w=3):
        dd.polygon(Q(pts), fill=fill, outline=outline, width=w * FS if outline else 0)
    def both(dd, pts, fill, outline=None, w=3):
        poly(dd, pts, fill, outline, w); poly(dd, mirror(pts), fill, outline, w)
    def ell(dd, box, fill, outline=None, w=3):
        dd.ellipse([v * FS for v in box], fill=fill, outline=outline, width=w * FS if outline else 0)
    def line(dd, pts, fill, w):
        dd.line(Q(pts), fill=fill, width=w * FS, joint="curve")

    # sapatos
    ell(d, (428, 2732, 592, 2836), SHOE); ell(d, (608, 2732, 772, 2836), SHOE)
    ell(d, (470, 2790, 530, 2815), (70, 62, 62)); ell(d, (670, 2790, 730, 2815), (70, 62, 62))
        # calça (com leve quebra sobre o sapato)
    leg = [(425, 1225), (598, 1225), (594, 2700), (590, 2768), (520, 2780), (446, 2768), (440, 2700)]
    both(d, leg, TROUSER, TROUSER_D, 3)
    for sgn in (0, 1):
        f = (lambda p: p) if sgn == 0 else (lambda p: (FW - p[0], p[1]))
        line(d, [f((515, 1250)), f((517, 2690))], TROUSER_D + (160,), 2)  # vinco
        line(d, [f((452, 2712)), f((500, 2728)), f((560, 2722)), f((588, 2706))], TROUSER_D, 4)  # quebra
    # camisa (tronco)
    poly(d, [(545, 430), (655, 430), (735, 520), (785, 1240), (415, 1240), (465, 520)], SHIRT, SHIRT_D, 2)
    for y in (700, 850, 1000, 1150): ell(d, (594, y - 6, 606, y + 6), SHIRT_D)
    # cinto
    poly(d, [(415, 1200), (785, 1200), (785, 1240), (415, 1240)], BELT)
    poly(d, [(578, 1196), (622, 1196), (622, 1244), (578, 1244)], BUCKLE, (140, 130, 120), 2)
    # gravata (ponta na fivela)
    poly(d, [(582, 515), (618, 515), (650, 1150), (600, 1198), (550, 1150)], TIE, TIE_D, 3)
    line(d, [(600, 530), (600, 1180)], TIE_D + (90,), 2)
    # pescoço + cabeça
    poly(d, [(556, 330), (644, 330), (648, 440), (552, 440)], SKIN, SKIN_D, 2)
    ell(d, (505, 140, 695, 380), SKIN, SKIN_D, 3)
    d.chord([v * FS for v in (500, 128, 700, 330)], 180, 360, fill=HAIR)
    # gola do paletó por trás + colarinho da camisa aparecendo ~1 cm acima
    both(d, [(488, 432), (545, 398), (562, 448), (500, 478)], JACKET_D)
    both(d, [(498, 412), (552, 378), (560, 412), (500, 438)], SHIRT, SHIRT_D, 2)
    # pontas do colarinho + nó
    both(d, [(548, 410), (600, 470), (575, 540), (522, 462)], SHIRT, SHIRT_D, 2)
    poly(d, [(568, 455), (632, 455), (618, 522), (582, 522)], TIE, TIE_D, 3)
    line(d, [(592, 462), (600, 515)], TIE_D, 2)

    # paletó: duas metades com o decote em V; abotoado no botão de cima, aberto embaixo
    left = [(532, 432), (600, 1010), (604, 1035), (566, 1380), (318, 1380), (300, 760), (302, 560), (345, 488), (470, 452)]
    if open_:  # paletó aberto (sentado): as frentes se afastam
        left = [(532, 432), (566, 1000), (556, 1100), (536, 1380), (318, 1380), (300, 760), (302, 560), (345, 488), (470, 452)]
    both(dj, left, JACKET, JACKET_D, 3)
    # lapelas
    lap = [(532, 432), (600, 1010), (560, 900), (452, 652), (412, 610), (440, 540), (488, 452)]
    if open_: lap = [(532, 432), (566, 1000), (540, 900), (452, 652), (412, 610), (440, 540), (488, 452)]
    both(dj, lap, LAPEL, JACKET_D, 3)
    # bolsos + lenço rosé
    line(dj, [(370, 1160), (500, 1166)], JACKET_D, 4); line(dj, [(700, 1166), (830, 1160)], JACKET_D, 4)
    line(dj, [(700, 700), (810, 694)], JACKET_D, 4)
    poly(dj, [(712, 699), (740, 660), (760, 690), (785, 655), (800, 696)], (238, 238, 240), (170, 170, 178), 2)
    # botões: de cima abotoado, de baixo aberto
    bx = -46 if open_ else 0
    ell(dj, (586 + bx, 1006, 614 + bx, 1034), (24, 24, 30), (90, 90, 100), 2)
    ell(dj, (570 + bx * 0.7, 1126, 598 + bx * 0.7, 1154), (24, 24, 30), (90, 90, 100), 2)
    if ghost:
        jl.putalpha(jl.getchannel("A").point(lambda v: int(v * 0.22)))
    im = Image.alpha_composite(im, jl)
    d = ImageDraw.Draw(im)
    # mangas + punhos brancos + mãos
    sleeve = [(345, 492), (290, 530), (246, 640), (232, 1290), (330, 1300), (338, 700)]
    both(d, sleeve, JACKET, JACKET_D, 3)
    both(d, [(234, 1288), (330, 1298), (329, 1330), (234, 1321)], SHIRT, SHIRT_D, 2)
    ell(d, (236, 1316, 330, 1455), SKIN, SKIN_D, 3); ell(d, (870, 1316, 964, 1455), SKIN, SKIN_D, 3)
    return im

PADX, PADY = 800, 200  # margem para a câmera poder sair da figura
def mips(im):
    big = Image.new("RGBA", (im.width + 2 * PADX * FS, im.height + 2 * PADY * FS), (0, 0, 0, 0))
    big.paste(im, (PADX * FS, PADY * FS)); im = big
    out = [(1.0, im)]
    for s in (0.5, 0.25):
        out.append((s, im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)))
    return out
FIG = mips(draw_figure(False))
FIG_G = mips(draw_figure(True))
FIG_O = mips(draw_figure(False, True))

# ---------------- câmera / cartão ----------------
VX0, VY0, VW, VH = 90, 580, 900, 1060  # área do cartão onde a ilustração aparece
ASP = VW / VH
def cam_view(cam, levels):
    cx, cy, hh = cam  # centro e altura visível (unidades da figura)
    ww = hh * ASP
    ppu = VH / hh  # pixels de tela por unidade
    # escolhe o nível de detalhe
    for s, img in levels[::-1]:
        if s * FS >= ppu * 0.9: src, sc = img, s * FS; break
    else: src, sc = levels[0][1], FS
    cx += PADX; cy += PADY
    box = ((cx - ww / 2) * sc, (cy - hh / 2) * sc, (cx + ww / 2) * sc, (cy + hh / 2) * sc)
    return src.resize((VW, VH), Image.BICUBIC, box=box)
def to_view(cam, x, y):
    cx, cy, hh = cam; ppu = VH / hh
    return (VX0 + VW / 2 + (x - cx) * ppu, VY0 + VH / 2 + (y - cy) * ppu)

FULL = (600, 1500, 3080)
STEPS = [
    dict(title="Colarinho à mostra", sub="Cerca de 1 cm da camisa\nacima da gola do paletó", cam=(560, 470, 420), kind="collar"),
    dict(title="Punhos à mostra", sub="1 a 1,5 cm da camisa\nalém da manga do paletó", cam=(300, 1300, 420), kind="cuff"),
    dict(title="Gravata alinhada", sub="Nó firme e centralizado,\nbem no meio do colarinho", cam=(600, 520, 420), kind="knot"),
    dict(title="Comprimento certo", sub="A ponta da gravata toca\na fivela do cinto", cam=(600, 1010, 820), kind="length"),
    dict(title="Barra da calça", sub="Uma leve quebra, apenas\nencostando no sapato", cam=(600, 2700, 520), kind="hem"),
    dict(title="Botões do paletó", sub="Abotoe em pé — o último\nbotão fica sempre aberto", cam=(600, 1080, 560), kind="buttons"),
    dict(title="Ao sentar e levantar", sub="Sentou? Abra o paletó.\nLevantou? Feche de novo.", cam=(600, 1000, 1250), kind="sit"),
]

def dashed(d, a, b, col, w=6, dash=18, gap=12):
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = 0.0
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    while n < L:
        e = min(n + dash, L); d.line([(a[0] + ux * n, a[1] + uy * n), (a[0] + ux * e, a[1] + uy * e)], fill=col, width=w); n = e + gap

def ring(d, c, r, prog, col=ROSE_D, w=8):
    if prog <= 0: return
    d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), -90, -90 + 360 * prog, fill=col, width=w)

def pill(d, x, y, text, a, anchor="mm", col=ROSE_D):
    if a <= 0: return
    f = font(SANSB, 34); tw = d.textlength(text, font=f); pw, ph = tw + 44, 62
    if anchor == "lm": x0 = x
    elif anchor == "rm": x0 = x - pw
    else: x0 = x - pw / 2
    d.rounded_rectangle((x0, y - ph / 2, x0 + pw, y + ph / 2), radius=31, fill=col + (int(255 * a),))
    d.text((x0 + pw / 2, y), text, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")

def bracket(d, p1, p2, side, col=ROSE_D, w=6):
    """colchete de medida vertical entre p1 e p2 (tela)"""
    x = p1[0]; tk = 18 * side
    d.line([(x + tk, p1[1]), (x, p1[1]), (x, p2[1]), (x + tk, p2[1])], fill=col, width=w)

def check(d, c, a, ok=True):
    if a <= 0: return
    r = 30; col = ((60, 140, 90) if ok else (190, 60, 70)) + (int(255 * a),)
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=col)
    if ok: d.line([(c[0] - 13, c[1]), (c[0] - 3, c[1] + 11), (c[0] + 15, c[1] - 11)], fill=(255, 255, 255, int(255 * a)), width=7)
    else:
        d.line([(c[0] - 11, c[1] - 11), (c[0] + 11, c[1] + 11)], fill=(255, 255, 255, int(255 * a)), width=7)
        d.line([(c[0] - 11, c[1] + 11), (c[0] + 11, c[1] - 11)], fill=(255, 255, 255, int(255 * a)), width=7)

def annotate(d, kind, cam, p):
    """p: progresso 0..1 da anotação"""
    V = lambda x, y: to_view(cam, x, y)
    r1 = ease(p / 0.5); a2 = ease((p - 0.35) / 0.4)
    if kind == "collar":
        c = V(528, 418); ring(d, c, 95, r1)
        bracket(d, V(478, 392), V(478, 425), 1)
        pill(d, V(478, 0)[0] - 20, V(0, 408)[1], "≈ 1 cm", a2, "rm")
    elif kind == "cuff":
        c = V(282, 1310); ring(d, c, 120, r1)
        bracket(d, V(352, 1298), V(352, 1331), -1)
        pill(d, V(370, 0)[0], V(0, 1314)[1], "1 – 1,5 cm", a2, "lm")
    elif kind == "knot":
        top, bot = V(600, 405), V(600, 640)
        if r1 > 0: dashed(d, top, (bot[0], lerp(top[1], bot[1], r1)), ROSE_D + (255,), 6)
        ring(d, V(600, 488), 110, r1)
        pill(d, V(600, 0)[0], V(0, 660)[1] + 20, "centralizado", a2)
    elif kind == "length":
        y = V(0, 1198)[1]; x0, x1 = V(380, 0)[0], V(820, 0)[0]
        if r1 > 0: dashed(d, (x0, y), (lerp(x0, x1, r1), y), ROSE_D + (255,), 6)
        ring(d, V(600, 1205), 70, r1)
        pill(d, V(820, 0)[0] - 10, y - 70, "fivela do cinto", a2, "rm")
    elif kind == "hem":
        ring(d, V(520, 2740), 120, r1); ring(d, V(680, 2740), 120, r1)
        pill(d, V(600, 0)[0], V(0, 2540)[1], "leve quebra", a2)
    elif kind == "sit":
        lt = p * 1.6 + 1.0
        a1 = ease((lt - SIT_OPEN - 0.1) / 0.4) * (1 - ease((lt - SIT_CLOSE + 0.2) / 0.3))
        a2 = ease((lt - SIT_CLOSE - 0.1) / 0.4)
        y = V(0, 600)[1]
        pill(d, W / 2, y, "Ao sentar: abra o paletó", a1)
        pill(d, W / 2, y, "Ao levantar: feche o paletó", a2, col=(60, 140, 90))
    elif kind == "buttons":
        check(d, (V(640, 1020)[0] + 30, V(0, 1020)[1]), a2, True)
        check(d, (V(560, 1140)[0] - 30, V(0, 1140)[1]), ease((p - 0.55) / 0.35), True)
        ring(d, V(600, 1020), 50, r1); ring(d, V(584, 1140), 50, ease((p - 0.2) / 0.5))
        pill(d, V(640, 0)[0] + 75, V(0, 1020)[1], "abotoado", a2, "lm", (60, 140, 90))
        pill(d, V(560, 0)[0] - 75, V(0, 1140)[1], "sempre aberto", ease((p - 0.55) / 0.35), "rm", (60, 140, 90))

# ---------------- linha do tempo ----------------
N = len(STEPS)
NARR = "--narrado" in sys.argv  # tempos sincronizados com a narração gravada (assets/flor_de_lotus/narracao_etiqueta.m4a)
if NARR:
    # inícios das cenas no vídeo (s), medidos na narração (+0,3 s de atraso do áudio)
    BOUNDS = [3.0, 6.25, 11.8, 16.15, 20.15, 23.3, 27.45, 32.25, 37.4, 52.2]
    INTRO, OVER = BOUNDS[0], BOUNDS[1] - BOUNDS[0]
    DURS = [BOUNDS[k + 2] - BOUNDS[k + 1] for k in range(N)]
    OUTRO = BOUNDS[-1] - BOUNDS[-2]
    SIT_OPEN, SIT_CLOSE = 0.3, 2.7
    ROW_T, BTN_T = [2.1, 2.9, 5.5, 8.0], 9.6
else:
    INTRO, OVER, OUTRO = 2.8, 2.6, 7.0
    DURS = [4.0] * N
    SIT_OPEN, SIT_CLOSE = 1.0, 2.5
    ROW_T, BTN_T = [1.3, 1.65, 2.0, 2.35], 3.0
STARTS = [sum(DURS[:k]) for k in range(N)]
T_STEPS = INTRO + OVER; TS_TOTAL = sum(DURS)
DUR = T_STEPS + TS_TOTAL + OUTRO
def step_at(ts):
    i = max(k for k in range(N) if STARTS[k] <= ts)
    return i, ts - STARTS[i], DURS[i]
if "--dur" in sys.argv: print(f"{DUR:.2f}"); sys.exit()

def ctext(d, y, t, f, fill, spacing=12):
    d.multiline_text((W / 2, y), t, font=f, fill=fill, anchor="ma", align="center", spacing=spacing)
def spaced(d, cy, t, f, fill, sp):
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, cy), c, font=f, fill=fill); x += d.textlength(c, font=f) + sp
def with_alpha(layer, a):
    if a >= 1: return layer
    layer.putalpha(layer.getchannel("A").point(lambda v: int(v * max(0, a)))); return layer

def camera_at(t):
    if t < T_STEPS: return FULL, 0.0
    ts = t - T_STEPS
    if ts >= TS_TOTAL:  # saída: volta ao corpo inteiro
        k = ease_io((ts - TS_TOTAL) / 1.0); c = STEPS[-1]["cam"]
        return tuple(lerp(c[j], FULL[j], k) for j in range(3)), 0.0
    i, lt, SD = step_at(ts)
    prev = FULL if i == 0 else STEPS[i - 1]["cam"]; cur = STEPS[i]["cam"]
    k = ease_io(lt / 1.0)
    cam = tuple(lerp(prev[j], cur[j], k) for j in range(3))
    g = 0.0
    if STEPS[i]["kind"] == "length": g = ease_io((lt - 0.4) / 0.6) * (1 - ease_io((lt - SD + 0.5) / 0.5))
    if STEPS[i]["kind"] == "sit": g = -(ease_io((lt - SIT_OPEN) / 0.5) * (1 - ease_io((lt - SIT_CLOSE) / 0.5)))  # negativo = abrir paletó
    return cam, g

def card_layer(t):
    cam, g = camera_at(t)
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((70, 560, W - 70, 1660), radius=60, fill=CARD + (255,), outline=ROSE + (255,), width=4)
    view = cam_view(cam, FIG)
    if g > 0: view = Image.blend(view, cam_view(cam, FIG_G), g)
    if g < 0: view = Image.blend(view, cam_view(cam, FIG_O), -g)
    mask = Image.new("L", (VW, VH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, VW - 1, VH - 1), radius=44, fill=255)
    view.putalpha(ImageChops.multiply(view.getchannel("A"), mask))
    card.alpha_composite(view, (VX0, VY0))
    ts = t - T_STEPS
    if 0 <= ts < TS_TOTAL:
        i, lt, SD = step_at(ts)
        p = (lt - 1.0) / 1.6
        fade = 1 - ease((lt - SD + 0.35) / 0.3)
        if (p > 0 or STEPS[i]["kind"] == "sit") and fade > 0:
            an = Image.new("RGBA", (W, H), (0, 0, 0, 0)); annotate(ImageDraw.Draw(an), STEPS[i]["kind"], cam, p)
            card.alpha_composite(with_alpha(an, fade))
    return card

def frame(t):
    im = BG.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); floating_petals(ImageDraw.Draw(ov), t); im.alpha_composite(ov)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if t < INTRO:
        put_logo(L, 940, W / 2, 780, ease(t / 0.5), ease((t - 0.1) / 1.3) * 1.15)
        a2 = ease((t - 0.9) / 0.6); dy = 40 * (1 - a2)
        spaced(d, 990 + dy, "GUIA DE ESTILO", font(SANSB, 30), ROSE + (int(255 * a2),), 8)
        spaced(d, 1050 + dy, "ETIQUETA", font(SANSB, 110), INK + (int(255 * a2),), 10)
        spaced(d, 1180 + dy, "DO TERNO", font(SANSB, 110), INK + (int(255 * a2),), 10)
        a3 = ease((t - 1.4) / 0.6)
        ctext(d, 1390, "Os detalhes que fazem\num terno impecável", font(SANS, 42), INK + (int(200 * a3),), 12)
        im.alpha_composite(with_alpha(L, 1 - ease((t - INTRO + 0.35) / 0.35)))
        return im.convert("RGB")
    if t < DUR - OUTRO + 0.6:
        put_logo(L, 420, W / 2, 175)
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
            ctext(d, 330, "Antes de sair,\nconfira estes 7 detalhes", font(SERIF, 58), INK + (int(255 * a),), 14)
        elif ts < TS_TOTAL:
            i, lt, SD = step_at(ts); st = STEPS[i]
            fo = 1 - ease((lt - SD + 0.3) / 0.3)
            kb = back(lt / 0.45); r = 46 * kb
            if r > 1:
                d.ellipse((W / 2 - r, 290 - r, W / 2 + r, 290 + r), fill=ROSE + (int(255 * fo),))
                d.text((W / 2, 290), str(i + 1), font=font(SANSB, int(max(8, 50 * kb))), fill=BG2 + (int(255 * fo),), anchor="mm")
            at = ease((lt - 0.15) / 0.4) * fo; dy = 26 * (1 - ease((lt - 0.15) / 0.4))
            spaced(d, 362 + dy, st["title"].upper(), font(SANSB, 48), ROSE + (int(255 * at),), 3)
            at2 = ease((lt - 0.35) / 0.4) * fo
            ctext(d, 436 + dy, st["sub"], font(SANS, 38), INK + (int(235 * at2),), 10)
            for j in range(N):
                x = W / 2 + (j - (N - 1) / 2) * 50; rr = 11 if j == i else 8
                d.ellipse((x - rr, 1745 - rr, x + rr, 1745 + rr), fill=(ROSE if j <= i else ROSE_DIM) + (255,))
        out = 1 - ease((t - (DUR - OUTRO + 0.2)) / 0.4)
        im.alpha_composite(with_alpha(card, out)); im.alpha_composite(with_alpha(L, out))
        if out < 1 and t >= DUR - OUTRO + 0.2:
            pass
        else:
            return im.convert("RGB")
    lt = t - (DUR - OUTRO + 0.4)
    L2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(L2)
    put_logo(L2, int(800 + 40 * ease(lt / 3)), W / 2, 470, ease(lt / 0.6), ease(lt / 1.2) * 1.15)
    a2 = ease((lt - 0.5) / 0.6); dy = 30 * (1 - a2)
    ctext(d2, 640 + dy, "A elegância está\nnos detalhes.", font(SERIF, 62), INK + (int(255 * a2),), 14)
    a = ease((lt - 1.0) / 0.6)
    d2.line((W / 2 - 160 * a, 840, W / 2 + 160 * a, 840), fill=ROSE + (int(200 * a),), width=3)
    X0, IX = 230, 170
    rows = [
        ("ig", 935, [("@flordelotusvestidos", font(SANSB, 46), ROSE)]),
        ("pin", 1060, [("Rua Minas Gerais, nº 1188 – Centro", font(SANS, 38), INK), ("Cristalina – Goiás", font(SANS, 38), INK)]),
        ("phone", 1215, [("(61) 99255-1874", font(SANSSB, 42), INK)]),
        ("clock", 1335, [("Segunda a sexta-feira", font(SANS, 38), INK), ("das 13h30 às 17h30", font(SANS, 38), INK)]),
    ]
    for k, (ic, y, lines) in enumerate(rows):
        ak = ease((lt - ROW_T[k]) / 0.5)
        if ak <= 0: continue
        A = int(255 * ak); dx = 30 * (1 - ak); c = ROSE + (A,)
        cx, cy = IX + dx, y + 26
        if ic == "ig":
            d2.rounded_rectangle((cx - 24, cy - 24, cx + 24, cy + 24), radius=13, outline=c, width=5)
            d2.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), outline=c, width=5); d2.ellipse((cx + 11, cy - 17, cx + 17, cy - 11), fill=c)
        elif ic == "pin":
            d2.polygon([(cx - 20, cy - 4), (cx + 20, cy - 4), (cx, cy + 30)], fill=c)
            d2.ellipse((cx - 21, cy - 34, cx + 21, cy + 8), fill=c); d2.ellipse((cx - 8, cy - 21, cx + 8, cy - 5), fill=BG2 + (A,))
        elif ic == "phone":
            d2.rounded_rectangle((cx - 17, cy - 28, cx + 17, cy + 28), radius=8, outline=c, width=5)
            d2.line((cx - 6, cy + 18, cx + 6, cy + 18), fill=c, width=4)
        else:
            d2.ellipse((cx - 25, cy - 25, cx + 25, cy + 25), outline=c, width=5)
            d2.line((cx, cy, cx, cy - 15), fill=c, width=5); d2.line((cx, cy, cx + 12, cy + 6), fill=c, width=5)
        yy = y
        for txt, f, col in lines:
            d2.text((X0 + dx, yy), txt, font=f, fill=col + (A,)); yy += f.size + 16
    a3 = ease((lt - BTN_T) / 0.6); pw, ph, y0 = 560, 96, 1560
    d2.rounded_rectangle((W / 2 - pw / 2, y0, W / 2 + pw / 2, y0 + ph), radius=48, fill=ROSE + (int(255 * a3),))
    d2.text((W / 2, y0 + ph / 2), "Salve e compartilhe", font=font(SANSSB, 40), fill=BG2 + (int(255 * a3),), anchor="mm")
    im.alpha_composite(L2)
    return im.convert("RGB")

if "--preview" in sys.argv:
    out = sys.argv[sys.argv.index("--preview") + 1]
    times = [1.8, INTRO + 1.5] + [T_STEPS + STARTS[i] + DURS[i] - 1.0 for i in range(N)] + [DUR - 0.3]
    for k, tt in enumerate(times): frame(tt).save(f"{out}/etiqueta_{k:02d}.png")
else:
    o = sys.stdout.buffer
    for n in range(int(round(DUR * FPS))): o.write(frame(n / FPS).tobytes())
