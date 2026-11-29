"""Anima o episódio infantil a partir da linha do tempo (gerada por voz.py). Tudo desenhado em código (vetorial, sem imagens externas).
Uso: animar.py linha_tempo.json FONTS_DIR -            → frames RGB24 1920x1080@30 em stdout (para o ffmpeg)
     animar.py linha_tempo.json FONTS_DIR PREVIEW_DIR  → PNGs nos tempos de PREV_TS=1.5,10,... (env)
     THUMB=arquivo.png animar.py linha_tempo.json FONTS_DIR -   → também salva a miniatura do YouTube (1280x720)"""
import sys, os, math, random, json
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

LT = json.load(open(sys.argv[1], encoding="utf-8")); FD = sys.argv[2]; OUT = sys.argv[3]
W, H, FPS = 1920, 1080, LT["fps"]; DUR = LT["dur"]; SS = 2
CENAS = LT["cenas"]; BOCA = LT["boca"]

# ---------- paleta ----------
SKY1, SKY2 = (110, 196, 255), (206, 238, 255)
OUT_G = (38, 92, 52)                      # contorno da Lulu
SKIN, SKIN_D = (150, 214, 108), (118, 186, 84)
SHELL, SHELL_P, RIM = (64, 156, 104), (112, 196, 126), (250, 214, 110)
PINK, CHEEK = (255, 120, 170), (255, 105, 150, 175)
WHITE, INK = (255, 255, 255), (40, 34, 52)

def font(name, size): return ImageFont.truetype(f"{FD}/{name}", size)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_io(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def back(x, c=1.9):
    x = min(max(x, 0), 1); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k

# ---------- desenho com supersampling ----------
class Tela:
    def __init__(s, w, h, k=1.0):
        s.k = k * SS; s.w, s.h = int(w * k), int(h * k); s.im = Image.new("RGBA", (s.w * SS, s.h * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def p(s, v): return [c * s.k for c in v]
    def _transl(s, fill): return fill is not None and len(fill) == 4 and fill[3] < 255
    def ell(s, cx, cy, rx, ry, fill, out=None, w=0):
        if s._transl(fill):   # cor translúcida: mistura por cima em vez de substituir os pixels
            lay = Image.new("RGBA", s.im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse(s.p((cx - rx, cy - ry, cx + rx, cy + ry)), fill=fill)
            s.im.alpha_composite(lay); return
        s.d.ellipse(s.p((cx - rx, cy - ry, cx + rx, cy + ry)), fill=fill, outline=out, width=int(w * s.k))
    def poly(s, pts, fill, out=None, w=0):
        s.d.polygon([(x * s.k, y * s.k) for x, y in pts], fill=fill, outline=out, width=int(w * s.k) if out else 0)
    def line(s, pts, fill, w, curve=True): s.d.line([(x * s.k, y * s.k) for x, y in pts], fill=fill, width=int(w * s.k), joint="curve")
    def arc(s, cx, cy, rx, ry, a0, a1, fill, w): s.d.arc(s.p((cx - rx, cy - ry, cx + rx, cy + ry)), a0, a1, fill=fill, width=int(w * s.k))
    def rrect(s, box, r, fill, out=None, w=0): s.d.rounded_rectangle(s.p(box), r * s.k, fill=fill, outline=out, width=int(w * s.k))
    def fim(s): return s.im.resize((s.w, s.h), Image.LANCZOS)

def contorna(sprite, cor, w):
    """Contorno de desenho animado em volta de qualquer forma (dilata o alfa)."""
    a = sprite.getchannel("A"); size = int(w) * 2 + 1
    big = a.filter(ImageFilter.MaxFilter(size if size % 2 else size + 1))
    o = Image.new("RGBA", sprite.size, cor + (0,)); o.putalpha(big); o.alpha_composite(sprite); return o
def corta(layer, mask):
    a = ImageChops.multiply(layer.getchannel("A"), mask.getchannel("A")); layer = layer.copy(); layer.putalpha(a); return layer
def alfa(im, k):
    if k >= 0.999: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(k, 0)))); return im
def cola(fr, im, cx, cy, sc=1.0, k=1.0, ang=0):
    if im is None or k <= 0.01 or sc <= 0.01: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if ang: im = im.rotate(ang, Image.BICUBIC, expand=True)
    if k < 0.999: im = alfa(im, k)
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

# ---------- cenário ----------
def cenario():
    t = Tela(W, H)
    g = Image.new("RGB", (1, H))
    for y in range(H):
        k = min(y / 760, 1); g.putpixel((0, y), tuple(int(lerp(SKY1[i], SKY2[i], k)) for i in range(3)))
    t.im.paste(g.resize((W * SS, H * SS)))
    t.ell(420, 1020, 900, 360, (150, 216, 128)); t.ell(1500, 1040, 1000, 380, (136, 206, 116))     # colinas distantes
    # árvore ao fundo, à direita
    t.rrect((1752, 560, 1812, 860), 20, (150, 100, 66), (98, 64, 44), 5)
    for cx, cy, r in [(1782, 470, 130), (1690, 540, 95), (1870, 540, 95), (1782, 590, 110)]: t.ell(cx, cy, r, r, (80, 170, 90), (44, 110, 60), 6)
    for cx, cy, r in [(1782, 470, 120), (1690, 540, 86), (1870, 540, 86), (1782, 590, 100)]: t.ell(cx, cy, r, r, (90, 182, 98))
    for cx, cy in [(1730, 450), (1830, 520), (1700, 580), (1800, 620), (1860, 450)]: t.ell(cx, cy, 13, 13, (240, 80, 90))  # maçãs na árvore
    t.ell(960, 1360, 1500, 560, (112, 196, 92))                  # gramado
    t.ell(960, 1400, 1400, 520, (124, 206, 100))
    rnd = random.Random(4)
    for _ in range(70):                                           # tufos de grama
        x, y = rnd.uniform(0, W), rnd.uniform(860, H)
        t.line([(x - 8, y), (x - 12, y - 18)], (92, 170, 76), 4); t.line([(x, y), (x, y - 24)], (92, 170, 76), 4); t.line([(x + 8, y), (x + 12, y - 18)], (92, 170, 76), 4)
    for _ in range(26):                                           # florzinhas
        x, y = rnd.uniform(0, W), rnd.uniform(900, H - 20)
        if 820 < x < 1860 and y < 1010: continue
        c = rnd.choice([(255, 255, 255), (255, 214, 90), (255, 150, 190), (190, 160, 255)])
        for a in range(5):
            ang = a * 72 * math.pi / 180; t.ell(x + 11 * math.cos(ang), y + 11 * math.sin(ang), 8, 8, c)
        t.ell(x, y, 6, 6, (255, 190, 60))
    # toalha de piquenique (xadrez em perspectiva)
    y0, y1, xl0, xr0, xl1, xr1 = 790, 1010, 900, 1780, 830, 1850
    t.poly([(xl0 - 6, y0 - 6), (xr0 + 6, y0 - 6), (xr1 + 8, y1 + 8), (xl1 - 8, y1 + 8)], (180, 40, 60))
    nx, ny = 10, 4
    for j in range(ny):
        for i in range(nx):
            def P(u, v):
                y = lerp(y0, y1, v); return (lerp(lerp(xl0, xl1, v), lerp(xr0, xr1, v), u), y)
            cor = (236, 70, 84) if (i + j) % 2 else (255, 246, 240)
            t.poly([P(i / nx, j / ny), P((i + 1) / nx, j / ny), P((i + 1) / nx, (j + 1) / ny), P(i / nx, (j + 1) / ny)], cor)
    return t.fim()

def sol():
    raios = Tela(420, 420)
    for i in range(12):
        a = i * 30 * math.pi / 180; a1, a2 = a - 0.11, a + 0.11
        raios.poly([(210 + 120 * math.cos(a1), 210 + 120 * math.sin(a1)), (210 + 200 * math.cos(a), 210 + 200 * math.sin(a)),
                    (210 + 120 * math.cos(a2), 210 + 120 * math.sin(a2))], (255, 214, 80))
    cara = Tela(260, 260)
    cara.ell(130, 130, 110, 110, (255, 206, 60), (244, 160, 40), 7)
    cara.ell(95, 115, 10, 14, INK); cara.ell(165, 115, 10, 14, INK); cara.arc(130, 140, 38, 30, 20, 160, INK, 7)
    cara.ell(78, 150, 16, 10, (255, 150, 120, 160)); cara.ell(182, 150, 16, 10, (255, 150, 120, 160))
    return raios.fim(), cara.fim()

def nuvem(seed):
    rnd = random.Random(seed); t = Tela(380, 240)
    bolhas = [(90, 130, 60), (160, 100, 80), (240, 110, 70), (300, 135, 50), (190, 140, 70)]
    for x, y, r in bolhas: t.ell(x, y + 6, r, r, (196, 224, 246))
    for x, y, r in bolhas: t.ell(x, y, r, r, WHITE)
    return t.fim()

def asa():
    t = Tela(80, 90); t.ell(40, 32, 36, 28, (255, 140, 200), (190, 70, 140), 4); t.ell(40, 66, 26, 20, (255, 190, 90), (190, 120, 40), 4)
    t.ell(44, 30, 9, 9, WHITE); return t.fim()

# ---------- Lulu, a tartaruguinha ----------
TK = 0.82                     # escala da personagem na tela
CW, CH = 800, 560             # tela local da personagem (unidades 1x); chão em y=530
def lulu_partes():
    P = {}
    # casco
    c = Tela(CW, CH, TK)
    c.poly([(118, 418), (64, 446), (120, 452)], SKIN, OUT_G, 5)            # rabinho
    c.ell(330, 330, 215, 158, OUT_G); c.ell(330, 330, 207, 150, SHELL)
    c.d.rectangle(c.p((0, 420, CW, CH)), fill=(0, 0, 0, 0))
    mask = c.im.copy()
    pat = Tela(CW, CH, TK)
    for x, y, r in [(330, 300, 62), (205, 335, 48), (455, 335, 48), (260, 215, 44), (400, 215, 44), (330, 400, 30), (140, 400, 34), (520, 400, 34)]:
        pts = [(x + r * math.cos(a * math.pi / 3 + math.pi / 6), y + r * 0.86 * math.sin(a * math.pi / 3 + math.pi / 6)) for a in range(6)]
        pat.poly(pts, SHELL_P)
    c.im.alpha_composite(corta(pat.im, mask))
    c.ell(255, 230, 70, 34, (255, 255, 255, 70))                            # brilho
    c.rrect((104, 398, 556, 450), 26, RIM, (200, 150, 60), 6)              # borda amarela
    for x in range(140, 540, 46): c.ell(x, 424, 6, 6, (232, 180, 80))
    P["casco"] = c.fim()
    # pernas
    for nome, cor in (("perna", SKIN), ("perna_longe", SKIN_D)):
        l = Tela(100, 130, TK); l.ell(50, 62, 40, 54, cor, OUT_G, 6)
        for dx in (-16, 0, 16): l.ell(50 + dx, 106, 7, 5, (255, 255, 255, 150))
        P[nome] = l.fim()
    # cabeça (inclui o pescoço); pivô da rotação no pescoço
    h = Tela(CW, CH, TK)
    h.ell(535, 375, 70, 85, SKIN, OUT_G, 6)
    h.ell(610, 245, 128, 120, OUT_G); h.ell(610, 245, 121, 113, SKIN)
    h.ell(535, 380, 56, 72, SKIN)
    h.ell(578, 180, 40, 16, (255, 255, 255, 60))
    h.ell(548, 292, 26, 16, CHEEK); h.ell(708, 284, 26, 16, CHEEK)
    # lacinho
    h.poly([(588, 140), (520, 96), (512, 168)], PINK, (200, 60, 110), 6); h.poly([(588, 140), (650, 92), (664, 162)], PINK, (200, 60, 110), 6)
    h.ell(588, 138, 22, 20, (255, 160, 200), (200, 60, 110), 6)
    P["cabeca"] = h.fim()
    o = Tela(CW, CH, TK)
    for x, y in ((575, 228), (668, 224)):
        o.ell(x, y, 35, 43, WHITE, OUT_G, 5); o.ell(x + 9, y + 7, 21, 24, INK); o.ell(x + 3, y - 3, 8, 9, WHITE); o.ell(x + 16, y + 16, 4, 4, WHITE)
    P["olhos"] = o.fim()
    f = Tela(CW, CH, TK)
    for x, y in ((575, 232), (668, 228)): f.arc(x, y - 4, 30, 18, 15, 165, OUT_G, 7)
    P["olhos_f"] = f.fim()
    for i in range(6):
        m = Tela(CW, CH, TK); a = i / 5
        if i == 0: m.arc(628, 288, 36, 26, 25, 155, (120, 40, 60), 7)
        else:
            rx, ry = 22 + 14 * a, 8 + 30 * a
            m.ell(628, 306 + ry * 0.3, rx, ry, (120, 30, 50), (90, 20, 40), 4)
            m.ell(628, 306 + ry * 0.75, rx * 0.62, ry * 0.45, (255, 120, 140))
        P[f"boca{i}"] = m.fim()
    return P

def lulu(P, walk=None, boca=0.0, pisca=False, ang=0.0, aceno=None, pulo=0.0):
    im = Image.new("RGBA", (int(CW * TK), int(CH * TK)), (0, 0, 0, 0))
    def perna(sp, x, y, dx=0, dy=0, a=0):
        s = P[sp]
        if a: s = s.rotate(a, Image.BICUBIC, expand=True, center=(s.width / 2, 10))
        im.alpha_composite(s, (int((x + dx) * TK - (s.width - P[sp].width) / 2), int((y + dy) * TK)))
    ph = walk
    def passo(off): return (0, 0) if ph is None else (12 * math.cos(ph + off), -max(0, math.sin(ph + off)) * 20)
    perna("perna_longe", 230, 398, *passo(math.pi)); perna("perna_longe", 470, 398, *passo(0))
    bob = 0 if ph is None else -abs(math.sin(ph)) * 6
    im.alpha_composite(P["casco"], (0, int(bob * TK)))
    cab = P["cabeca"].copy(); cab.alpha_composite(P["olhos_f"] if pisca else P["olhos"])
    cab.alpha_composite(P[f"boca{min(5, int(round(boca * 5)))}"])
    if ang: cab = cab.rotate(ang, Image.BICUBIC, center=(540 * TK, 420 * TK))
    im.alpha_composite(cab, (0, int(bob * TK)))
    perna("perna", 190, 412, *passo(0))
    if aceno is not None: perna("perna", 432, 360, 0, 0, aceno)
    else: perna("perna", 432, 412, *passo(math.pi))
    return im

# ---------- frutinhas (com carinha) ----------
def carinha(t, cx, cy, s=1.0):
    t.ell(cx - 18 * s, cy, 7 * s, 9 * s, INK); t.ell(cx + 18 * s, cy, 7 * s, 9 * s, INK)
    t.ell(cx - 16 * s, cy - 3 * s, 2.5 * s, 2.5 * s, WHITE); t.ell(cx + 20 * s, cy - 3 * s, 2.5 * s, 2.5 * s, WHITE)
    t.arc(cx, cy + 10 * s, 12 * s, 9 * s, 20, 160, INK, 4 * s)
    t.ell(cx - 32 * s, cy + 14 * s, 9 * s, 6 * s, (255, 140, 160, 150)); t.ell(cx + 32 * s, cy + 14 * s, 9 * s, 6 * s, (255, 140, 160, 150))
def fruta(nome):
    t = Tela(200, 200)
    if nome == "maca":
        t.line([(100, 62), (106, 30)], (110, 70, 40), 9); t.ell(132, 36, 26, 13, (90, 180, 80))
        t.ell(74, 112, 58, 62, (232, 52, 60)); t.ell(126, 112, 58, 62, (232, 52, 60)); t.ell(100, 128, 66, 52, (232, 52, 60))
        t.ell(70, 92, 16, 22, (255, 255, 255, 120)); carinha(t, 100, 118)
    elif nome == "banana":
        out = [(100 + 120 * math.cos(math.radians(a)), 50 + 120 * math.sin(math.radians(a))) for a in range(30, 151, 4)]
        inn = [(100 + 150 * math.cos(math.radians(a)), -60 + 150 * math.sin(math.radians(a))) for a in range(128, 51, -3)]
        t.poly(out + inn, (255, 216, 60)); t.ell(out[0][0], out[0][1] - 10, 9, 9, (120, 80, 40)); t.ell(out[-1][0], out[-1][1] - 10, 9, 9, (120, 80, 40))
        t.line([(52, 150), (100, 164), (148, 150)], (255, 240, 150), 5); carinha(t, 100, 128, 0.72)
    elif nome == "laranja":
        t.ell(100, 112, 70, 68, (255, 150, 30))
        rnd = random.Random(2)
        for _ in range(26):
            a, r = rnd.uniform(0, 6.28), rnd.uniform(10, 60); t.ell(100 + r * math.cos(a), 112 + r * math.sin(a), 2.5, 2.5, (240, 120, 20))
        t.ell(76, 88, 16, 20, (255, 255, 255, 110)); t.ell(116, 42, 26, 12, (90, 180, 80)); t.ell(100, 46, 6, 6, (110, 70, 40)); carinha(t, 100, 116)
    elif nome == "morango":
        t.ell(100, 92, 70, 52, (240, 50, 70)); t.poly([(32, 96), (168, 96), (112, 178), (88, 178)], (240, 50, 70)); t.ell(100, 172, 14, 12, (240, 50, 70))
        rnd = random.Random(3)
        for _ in range(16):
            x, y = rnd.uniform(55, 145), rnd.uniform(80, 160)
            if abs(x - 100) < 70 - (y - 80) * 0.6: t.ell(x, y, 3, 4, (255, 230, 120))
        for a in range(5):
            ang = math.radians(-90 + (a - 2) * 34); t.ell(100 + 26 * math.cos(ang), 48 + 14 * math.sin(ang) + 4, 22, 10, (70, 170, 70))
        t.ell(70, 80, 12, 16, (255, 255, 255, 110)); carinha(t, 100, 112, 0.85)
    elif nome == "uva":
        t.line([(100, 60), (104, 30)], (110, 80, 50), 8); t.ell(128, 38, 22, 11, (100, 180, 80))
        t.ell(100, 116, 60, 60, (150, 70, 200)); t.ell(80, 96, 14, 18, (255, 255, 255, 110)); carinha(t, 100, 118, 0.9)
    sp = t.fim(); sp = contorna(sp, (60, 40, 50), 5)
    if nome == "banana": sp = sp.rotate(-12, Image.BICUBIC, expand=True)
    return sp

# ---------- textos ----------
_tx = {}
def texto(s, size, fill=WHITE, stroke=(240, 110, 60), sw=None, nome="Baloo2-ExtraBold.ttf", sombra=True):
    key = (s, size, fill, stroke, sw, nome, sombra)
    if key in _tx: return _tx[key]
    f = font(nome, size); sw = sw if sw is not None else max(4, size // 12)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); x0, y0, x1, y1 = d.textbbox((0, 0), s, font=f, stroke_width=sw)
    pad = 20; im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad + 10), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    if sombra: dd.text((pad - x0, pad - y0 + 8), s, font=f, fill=(0, 0, 0, 60), stroke_width=sw, stroke_fill=(0, 0, 0, 60))
    dd.text((pad - x0, pad - y0), s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    _tx[key] = im; return im

CORES_NUM = {1: (236, 64, 80), 2: (255, 176, 0), 3: (255, 128, 30), 4: (230, 60, 110), 5: (140, 70, 210)}

# ---------- recursos (montados uma vez por processo) ----------
R = {}
def prepara():
    if R: return
    R["bg"] = cenario(); R["raios"], R["sol"] = sol(); R["nuvens"] = [nuvem(i) for i in range(3)]; R["asa"] = asa()
    R["lulu"] = lulu_partes(); R["fr"] = {n: fruta(n) for n in ("maca", "banana", "laranja", "morango", "uva")}
    rnd = random.Random(9)
    R["confete"] = [(rnd.uniform(0, W), rnd.uniform(-900, -20), rnd.uniform(180, 320), rnd.uniform(0, 6.28), rnd.uniform(2, 5),
                     rnd.choice([(255, 90, 110), (255, 200, 40), (90, 190, 255), (140, 220, 90), (190, 120, 255), (255, 150, 60)])) for _ in range(160)]

def cena_em(t):
    for i, c in enumerate(CENAS):
        if t < c["fim"]: return i, c
    return len(CENAS) - 1, CENAS[-1]
def falas(c): return [f for k in ("falas", "antes", "contagem", "depois") for f in c.get(k, [])]

LX, LY = 470, 980             # posição da Lulu (centro x, chão y)
def frame(fi):
    prepara(); t = fi / FPS
    fr = R["bg"].copy()
    # céu vivo: sol, nuvens, borboleta
    cola(fr, R["raios"], 230, 190, ang=t * 12); cola(fr, R["sol"], 230, 190, sc=1 + 0.03 * math.sin(t * 2.5))
    for i, (sp, y, v, x0) in enumerate(zip(R["nuvens"], (150, 260, 110), (22, 14, 18), (500, 1100, 1550))):
        x = (x0 + v * t) % (W + 500) - 250; cola(fr, sp, x, y + 6 * math.sin(t * 0.8 + i), sc=(0.9, 0.7, 0.8)[i])
    bx, by = 760 + 280 * math.sin(t * 0.35), 520 + 90 * math.sin(t * 0.9) + 30 * math.sin(t * 2.1)
    fl = abs(math.sin(t * 14)) * 0.8 + 0.2
    a = R["asa"].resize((max(1, int(80 * fl)), 90)); cola(fr, a, bx - a.width / 2, by, ang=10); cola(fr, a.transpose(Image.FLIP_LEFT_RIGHT), bx + a.width / 2, by, ang=-10)
    ImageDraw.Draw(fr).ellipse((bx - 5, by - 22, bx + 5, by + 22), fill=(80, 50, 70))

    ci, c = cena_em(t); tipo = c["tipo"]; lt = t - c["ini"]
    # ---- Lulu ----
    walk = None; x = LX; pulo = 0.0; ang = 3 * math.sin(t * 1.7); aceno = None
    if tipo == "abertura": x = None
    elif tipo == "entrada":
        k = min(lt / 3.0, 1); x = lerp(-380, LX, ease_io(k))
        if k < 1: walk = lt * 7.5
    else:
        # pulinho a cada número contado
        for f in c.get("contagem", []):
            d = t - f["ini"]
            if 0 <= d < 0.45: pulo = max(pulo, math.sin(d / 0.45 * math.pi) * (40 if tipo == "contar" else 60)); ang = 6
        if c.get("depois") and 0 <= t - c["depois"][0]["ini"] < 1.2: ang = 5 + 4 * math.sin((t - c["depois"][0]["ini"]) * 12)
        if tipo == "final":
            f1 = c["falas"][0]
            if f1["ini"] <= t < f1["fim"] + 0.6: pulo = abs(math.sin((t - f1["ini"]) * 5.5)) * 70
            if t >= c["falas"][1]["ini"]: aceno = -60 + 22 * math.sin((t - c["falas"][1]["ini"]) * 9)
    if x is not None:
        sp = lulu(R["lulu"], walk, BOCA[min(fi, len(BOCA) - 1)], (t % 3.4) < 0.13, ang, aceno)
        sh = Image.new("RGBA", (360, 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((0, 0, 360, 60), fill=(30, 70, 30, int(70 - pulo * 0.5)))
        cola(fr, sh.filter(ImageFilter.GaussianBlur(6)), x - 20, LY - 4, sc=1 - pulo / 300)
        fr.alpha_composite(sp, (int(x - 400 * TK), int(LY - 530 * TK - pulo)))

    # ---- conteúdo de cada cena ----
    if tipo == "abertura":
        k_in = back(lt / 0.7); k_out = 1 - ease(max(0, t - (c["fim"] - 0.5)) / 0.5)
        y_off = -400 * (1 - k_out)
        for i, (s, y, cor) in enumerate([("Lulu e o Piquenique", 340, (255, 110, 60)), ("das Frutinhas!", 490, (236, 64, 110))]):
            ki = back((lt - 0.15 * i) / 0.7)
            cola(fr, texto(s, 150, stroke=cor), W / 2, y + y_off + 8 * math.sin(t * 3 + i), sc=ki, ang=2 * math.sin(t * 2 + i))
        f2 = c["falas"][1]
        kp = back((t - f2["ini"] + 0.2) / 0.5)
        cola(fr, texto("Vamos contar até 5!", 84, fill=(255, 255, 255), stroke=(90, 150, 230)), W / 2, 660 + y_off, sc=kp)
    if tipo == "entrada":
        f2 = c["falas"][1]
        if t >= f2["ini"]:
            k = back((t - f2["ini"]) / 0.5) * (1 - ease((t - c["fim"] + 0.4) / 0.4))
            cola(fr, texto("Vamos contar?", 120, stroke=(90, 150, 230)), 1340, 300 + 6 * math.sin(t * 3), sc=k)
    if tipo == "contar":
        n, nome = c["n"], c["fruta"]; sp = R["fr"][nome]; saida = 1 - ease((t - (c["fim"] - 0.4)) / 0.4)
        xs = [1340 + (i - (n - 1) / 2) * 172 for i in range(n)]
        for i, f in enumerate(c["contagem"]):
            d = t - f["ini"] + 0.05
            if d < 0: continue
            k = back(d / 0.4) * saida
            dep = c["depois"][0]["ini"]; hop = 0
            if t >= dep: hop = abs(math.sin((t - dep) * 5 + i * 0.6)) * 18
            y = 872 - hop + 4 * math.sin(t * 2.2 + i)
            cola(fr, sp, xs[i], y - 70, sc=0.95 * k, ang=4 * math.sin(t * 2 + i))
            if d < 1.3 and t < dep:   # bolinha com o número em cima de cada fruta
                kb = back(d / 0.35) * (1 - ease((d - 0.9) / 0.4))
                cola(fr, texto(str(i + 1), 80, stroke=CORES_NUM[i + 1]), xs[i], y - 210, sc=kb)
        dep = c["depois"][0]
        if t >= dep["ini"] - 0.1:
            k = back((t - dep["ini"] + 0.1) / 0.55) * saida
            cola(fr, texto(str(n), 300, stroke=CORES_NUM[n], sw=18), 1340, 300 + 8 * math.sin(t * 3), sc=k, ang=3 * math.sin(t * 2.4))
            k2 = back((t - dep["ini"] - 0.15) / 0.5) * saida
            cola(fr, texto(c["rotulo"], 90, stroke=CORES_NUM[n]), 1340, 510, sc=k2)
        elif t < c["contagem"][0]["ini"]:   # anúncio da fruta da vez
            k = back(lt / 0.5) * (1 - ease((t - c["contagem"][0]["ini"] + 0.35) / 0.3))
            cola(fr, sp, 1340, 380 + 10 * math.sin(t * 4), sc=1.3 * k, ang=8 * math.sin(t * 3))
    if tipo == "recapitular":
        ordem = ["maca", "banana", "laranja", "morango", "uva"]; saida = 1 - ease((t - (c["fim"] - 0.4)) / 0.4)
        for i, f in enumerate(c["contagem"]):
            d = t - f["ini"] + 0.05
            if d < 0: continue
            cx = 900 + i * 215; n = i + 1
            for j in range(n):
                kj = back((d - j * 0.05) / 0.35) * saida
                cola(fr, R["fr"][ordem[i]], cx, 905 - j * 92 - 50, sc=0.6 * kj)
            kn = back(d / 0.4) * saida; brilho = 1 + 0.15 * max(0, 1 - d / 0.5)
            cola(fr, texto(str(n), 140, stroke=CORES_NUM[n]), cx, 905 - n * 92 - 120 + 6 * math.sin(t * 3 + i), sc=kn * brilho)
        if t < c["contagem"][0]["ini"]:
            k = back(lt / 0.5) * (1 - ease((t - c["contagem"][0]["ini"] + 0.3) / 0.3))
            cola(fr, texto("Todos juntos!", 120, stroke=(90, 150, 230)), 1340, 320, sc=k)
    if tipo == "final":
        f1, f2 = c["falas"]
        k = back(lt / 0.6) * (1 - ease((t - f2["ini"] + 0.1) / 0.3))
        cola(fr, texto("Parabéns!", 190, stroke=(236, 64, 110), sw=14), 1300, 330 + 10 * math.sin(t * 4), sc=k, ang=3 * math.sin(t * 3))
        if t >= f2["ini"]:
            k = back((t - f2["ini"]) / 0.5)
            cola(fr, texto("Tchau, tchau!", 150, stroke=(90, 150, 230)), 1300, 320 + 8 * math.sin(t * 3), sc=k)
            k = back((t - f2["ini"] - 0.6) / 0.5)
            cola(fr, texto("até a próxima", 80, stroke=(255, 150, 40)), 1300, 480, sc=k)
        # confete
        d = ImageDraw.Draw(fr)
        for x0, y0, v, ph, sp_, cor in R["confete"]:
            y = y0 + v * lt
            if y < -20 or y > H + 20: continue
            x = x0 + 40 * math.sin(lt * 1.5 + ph); a = lt * sp_ + ph; s = 11
            pts = [(x + s * math.cos(a + q) * (1 if q in (0, math.pi) else 0.5), y + s * math.sin(a + q)) for q in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
            d.polygon(pts, fill=cor)
    # fade de entrada/saída
    if t < 0.4 or t > DUR - 0.8:
        k = min(t / 0.4, (DUR - t) / 0.8); fr = Image.blend(Image.new("RGBA", fr.size, (255, 255, 255, 255)), fr, max(0, min(k, 1)))
    return fr.convert("RGB")

def frame_bytes(fi): return frame(fi).tobytes()

def miniatura(path):
    prepara(); fr = R["bg"].copy()
    cola(fr, R["raios"], 230, 190); cola(fr, R["sol"], 230, 190)
    for sp, x, y, sc in zip(R["nuvens"], (700, 1250, 1650), (150, 120, 220), (0.9, 0.8, 0.7)): cola(fr, sp, x, y, sc=sc)
    sp = lulu(R["lulu"], None, 0.8, False, 6); sp = sp.resize((int(sp.width * 1.35), int(sp.height * 1.35)), Image.LANCZOS)
    fr.alpha_composite(sp, (60, 1060 - sp.height))
    for i, (n, x, y) in enumerate([("maca", 1080, 760), ("banana", 1300, 800), ("laranja", 1520, 760), ("morango", 1200, 920), ("uva", 1420, 930)]):
        cola(fr, R["fr"][n], x, y, sc=1.25, ang=(-8, 6, -4, 8, -6)[i])
    cola(fr, texto("CONTAR", 210, stroke=(255, 110, 60), sw=18), 1360, 190, ang=4)
    cola(fr, texto("até 5!", 230, stroke=(236, 64, 110), sw=18), 1400, 430, ang=-3)
    fr.convert("RGB").resize((1280, 720), Image.LANCZOS).save(path, quality=92)

if __name__ == "__main__":
    if os.environ.get("THUMB"): miniatura(os.environ["THUMB"])
    if OUT != "-":
        os.makedirs(OUT, exist_ok=True)
        for ts in [float(x) for x in os.environ.get("PREV_TS", "2,8,16,22,30,37,46,54,60,65").split(",")]:
            frame(int(ts * FPS)).save(f"{OUT}/t{ts:05.1f}.png"); print("preview", ts, file=sys.stderr)
    else:
        nf = int(DUR * FPS)
        with Pool(int(os.environ.get("JOBS", os.cpu_count() or 2))) as pool:
            for b in pool.imap(frame_bytes, range(nf), chunksize=8): sys.stdout.buffer.write(b)
