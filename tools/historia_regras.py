"""Vídeo de história de terror no formato "regras" (estilo animação flat, legenda palavra a palavra,
tag NOITE · hora, cards REGRA #N). História original: Regras do Posto 24h.
Uso: historia_regras.py FONTS_DIR timeline.json -            (frames RGB24 1080x1920@30 em stdout)
     historia_regras.py FONTS_DIR timeline.json PREVIEW_DIR  (PREV_TS=1,5,... salva PNGs)
FONTS_DIR: Anton-Regular.ttf, Caveat.ttf, PermanentMarker-Regular.ttf, SpaceMono-Bold.ttf (Google Fonts)."""
import sys, os, json, math, random, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

FD, TLF, OUTP = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 1080, 1920, 30
SC = 1.2; BW, BH = int(W * SC), int(H * SC)
TL = json.load(open(TLF)); DUR = TL["dur"]; BEATS = TL["beats"]
INTER = "/usr/share/fonts/opentype/inter/"

_fc = {}
def F(name, size):
    k = (name, size)
    if k not in _fc:
        p = name if name.startswith("/") else f"{FD}/{name}"
        f = ImageFont.truetype(p, size)
        if "Caveat" in name:
            try: f.set_variation_by_axes([700])
            except Exception: pass
        _fc[k] = f
    return _fc[k]
BLACK = INTER + "InterDisplay-Black.otf"; XB = INTER + "InterDisplay-ExtraBold.otf"; BOLD = INTER + "Inter-Bold.otf"

OUT = (22, 18, 22); SKIN = (238, 206, 168); PALE = (222, 226, 232); TEAL = (36, 58, 62); TEAL_D = (24, 40, 44)
WOOD = (150, 98, 58); WOOD_D = (108, 68, 40); RED = (196, 50, 46); CAP = (190, 42, 42); SHIRT = (74, 96, 128)

def S(v): return int(round(v * SC))

class C:
    def __init__(self, bg=(0, 0, 0)):
        self.im = Image.new("RGBA", (BW, BH), bg + (255,)); self.d = ImageDraw.Draw(self.im)
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, w=0, r=0):
        self.d.rounded_rectangle((S(x0), S(y0), S(x1), S(y1)), radius=S(r), fill=fill, outline=outline, width=S(w))
    def ell(self, cx, cy, rx, ry, fill=None, outline=None, w=0):
        self.d.ellipse((S(cx - rx), S(cy - ry), S(cx + rx), S(cy + ry)), fill=fill, outline=outline, width=S(w))
    def poly(self, pts, fill=None, outline=None, w=0):
        P = [(S(x), S(y)) for x, y in pts]; self.d.polygon(P, fill=fill)
        if outline: self.d.line(P + [P[0]], fill=outline, width=S(w), joint="curve")
    def line(self, pts, fill, w):
        self.d.line([(S(x), S(y)) for x, y in pts], fill=fill, width=S(w), joint="curve")
    def chord(self, box, a0, a1, fill, outline=None, w=0):
        self.d.chord(tuple(S(v) for v in box), a0, a1, fill=fill, outline=outline, width=S(w))
    def arc(self, box, a0, a1, fill, w):
        self.d.arc(tuple(S(v) for v in box), a0, a1, fill=fill, width=S(w))
    def text(self, x, y, s, font, size, fill, anchor="mm", stroke=0, sfill=OUT):
        self.d.text((S(x), S(y)), s, font=F(font, S(size)), fill=fill, anchor=anchor, stroke_width=S(stroke), stroke_fill=sfill)
    def glow(self, cx, cy, rx, ry, color, alpha, blur):
        pad = blur * 3; x0, y0 = S(cx - rx - pad), S(cy - ry - pad); x1, y1 = S(cx + rx + pad), S(cy + ry + pad)
        L = Image.new("RGBA", (x1 - x0, y1 - y0), color + (0,)); dd = ImageDraw.Draw(L)
        dd.ellipse((S(pad), S(pad), S(pad + 2 * rx), S(pad + 2 * ry)), fill=color + (alpha,))
        L = L.filter(ImageFilter.GaussianBlur(S(blur))); self.im.alpha_composite(L, (x0, y0))
    def overlay(self, color, alpha):
        self.im.alpha_composite(Image.new("RGBA", self.im.size, color + (alpha,)))
    def rgb(self): return self.im.convert("RGB")

def vgrad(c, y0, y1, top, bot):
    for y in range(S(y0), S(y1)):
        k = (y - S(y0)) / max(S(y1) - S(y0), 1)
        c.d.line((0, y, BW, y), fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))

# ---------------- personagens ----------------
def attendant(c, cx, cy, down=False):
    c.rect(cx - 125, cy + 70, cx + 125, cy + 420, SHIRT, OUT, 5, 60)                   # corpo
    c.rect(cx - 125, cy + 70, cx - 60, cy + 420, CAP, None, 0, 30); c.rect(cx + 60, cy + 70, cx + 125, cy + 420, CAP, None, 0, 30)  # colete
    c.rect(cx - 125, cy + 70, cx + 125, cy + 420, None, OUT, 5, 60)
    c.rect(cx + 18, cy + 140, cx + 62, cy + 162, (240, 240, 235), OUT, 3, 4)            # crachá
    c.rect(cx - 26, cy + 50, cx + 26, cy + 95, SKIN, OUT, 4, 8)                         # pescoço
    c.ell(cx, cy, 78, 80, SKIN, OUT, 5)
    c.chord((cx - 82, cy - 96, cx + 82, cy + 40), 180, 360, CAP, OUT, 5)               # boné
    c.rect(cx - 6, cy - 34, cx + 112, cy - 18, CAP, OUT, 4, 8)                          # aba
    c.ell(cx, cy - 64, 14, 8, (240, 240, 235))
    if down:
        c.line([(cx - 38, cy + 26), (cx - 16, cy + 30)], OUT, 6); c.line([(cx + 16, cy + 30), (cx + 38, cy + 26)], OUT, 6)
        c.line([(cx - 14, cy + 52), (cx - 5, cy + 48), (cx + 5, cy + 53), (cx + 14, cy + 49)], OUT, 4)
        c.poly([(cx + 92, cy - 8), (cx + 84, cy + 14), (cx + 100, cy + 14)], (150, 200, 235)); c.ell(cx + 92, cy + 16, 9, 9, (150, 200, 235))
    else:
        c.ell(cx - 27, cy + 8, 8, 9, OUT); c.ell(cx + 27, cy + 8, 8, 9, OUT)
        c.line([(cx - 13, cy + 42), (cx + 13, cy + 42)], OUT, 4)

def woman(c, cx, cy, smile=False, scale=1.0):
    k = scale; f = lambda dx, dy: (cx + dx * k, cy + dy * k)
    c.rect(*f(-150, -112), *f(150, 430), (10, 10, 13), None, 0, 130 * k)                 # cabelo atrás
    c.poly([f(-82, 92), f(82, 92), f(175, 640), f(-175, 640)], (236, 238, 242), OUT, 5)  # vestido
    c.line([f(-80, 110), f(-120, 420)], PALE, 22 * k); c.line([f(80, 110), f(120, 420)], PALE, 22 * k)
    c.rect(*f(-22, 50), *f(22, 100), PALE, None, 0, 6)
    c.ell(*f(0, 0), 82 * k, 88 * k, PALE, OUT, 5)
    c.chord((*f(-96, -112), *f(96, 34)), 180, 360, (10, 10, 13))                          # franja
    c.rect(*f(-104, -40), *f(-70, 260), (10, 10, 13), None, 0, 14); c.rect(*f(70, -40), *f(104, 260), (10, 10, 13), None, 0, 14)
    c.ell(*f(-28, 4), 9 * k, 10 * k, (8, 8, 10)); c.ell(*f(28, 4), 9 * k, 10 * k, (8, 8, 10))
    c.ell(*f(-28, 24), 16 * k, 5 * k, (200, 196, 206)); c.ell(*f(28, 24), 16 * k, 5 * k, (200, 196, 206))
    if smile: c.arc((*f(-62, -6), *f(62, 58)), 18, 162, (110, 10, 16), 5)
    else: c.line([f(-10, 50), f(10, 50)], (120, 110, 118), 3)

def car(c, x, y, k=1.0, col=(14, 14, 18)):
    c.poly([(x + 40 * k, y), (x + 290 * k, y), (x + 330 * k, y + 60 * k), (x, y + 60 * k)], col, OUT, 4)       # carroceria baixa
    c.rect(x - 10 * k, y + 50 * k, x + 340 * k, y + 120 * k, col, OUT, 4, 20 * k)
    c.poly([(x + 70 * k, y + 6 * k), (x + 150 * k, y + 6 * k), (x + 150 * k, y + 52 * k), (x + 45 * k, y + 52 * k)], (38, 44, 58))
    c.poly([(x + 165 * k, y + 6 * k), (x + 260 * k, y + 6 * k), (x + 295 * k, y + 52 * k), (x + 165 * k, y + 52 * k)], (38, 44, 58))
    for wx in (x + 65 * k, x + 265 * k):
        c.ell(wx, y + 118 * k, 36 * k, 36 * k, (6, 6, 8), OUT, 3); c.ell(wx, y + 118 * k, 14 * k, 14 * k, (60, 60, 66))
    c.rect(x - 8 * k, y + 70 * k, x + 8 * k, y + 88 * k, (60, 20, 20))   # lanterna apagada
    c.rect(x + 322 * k, y + 68 * k, x + 340 * k, y + 84 * k, (70, 70, 60))  # farol apagado

# ---------------- cenários ----------------
def pump(c, x, base, num, lit, dark=False):
    body = (90, 28, 28) if (num == 3 and not lit) else RED
    if dark: body = (70, 22, 22)
    if lit: c.glow(x, base - 110, 150, 170, (170, 255, 200), 110, 40)
    c.rect(x - 48, base - 200, x + 48, base, body, OUT, 4, 10)
    c.rect(x - 36, base - 182, x + 36, base - 130, (150, 255, 190) if lit else ((20, 22, 24) if num == 3 else (40, 60, 50)), OUT, 3, 6)
    c.rect(x - 48, base - 120, x + 48, base - 100, (230, 230, 230) if not (num == 3 and not lit) else (110, 110, 110))
    c.line([(x + 48, base - 90), (x + 70, base - 60), (x + 66, base - 20)], OUT, 6)
    c.ell(x, base - 250, 30, 30, (245, 245, 240) if (num != 3 or lit) else (70, 70, 74), OUT, 4)
    c.text(x, base - 248, str(num), BLACK, 38, (30, 30, 30) if (num != 3 or lit) else (30, 30, 34))

def ext(lit=False, with_car=False):
    c = C(); vgrad(c, 0, 1100, (6, 8, 20), (28, 34, 60))
    rnd = random.Random(7)
    for _ in range(90): c.ell(rnd.uniform(0, 1080), rnd.uniform(0, 720), 2, 2, (200, 205, 225, ) )
    c.ell(860, 250, 52, 52, (232, 230, 210)); c.ell(884, 236, 50, 50, (10, 12, 26))
    c.poly([(0, 1060), (160, 990), (330, 1030), (520, 970), (720, 1040), (900, 985), (1080, 1030), (1080, 1100), (0, 1100)], (14, 18, 32))
    c.rect(0, 1090, 1080, 1920, (34, 36, 44)); c.rect(0, 1480, 1080, 1700, (24, 25, 31))
    for x in range(-40, 1100, 170): c.rect(x, 1585, x + 90, 1597, (200, 190, 120))
    c.glow(420, 1170, 400, 90, (255, 236, 190), 70, 30)
    # placa POSTO 24H
    c.rect(52, 560, 64, 1180, (90, 90, 96)); c.rect(10, 420, 130, 590, (230, 230, 228), OUT, 4, 10)
    c.text(70, 470, "POSTO", BLACK, 30, RED); c.text(70, 535, "24H", BLACK, 52, (30, 30, 30))
    # loja
    c.rect(790, 830, 1065, 1180, (54, 62, 74), OUT, 4); c.rect(780, 800, 1075, 838, RED, OUT, 4)
    c.text(927, 820, "CONVENIÊNCIA", BLACK, 22, (245, 245, 240))
    c.glow(925, 980, 120, 90, (255, 220, 140), 90, 30)
    c.rect(815, 900, 1035, 1060, (255, 224, 150), OUT, 4); c.ell(905, 1010, 22, 22, (120, 90, 60)); c.rect(885, 1030, 925, 1060, (90, 70, 60))
    # cobertura + pilares + bombas
    for px in (150, 690): c.rect(px - 13, 705, px + 13, 1180, (178, 178, 184), OUT, 3)
    c.glow(330, 760, 260, 60, (255, 240, 200), 120, 30)
    if lit: c.glow(580, 760, 80, 50, (190, 255, 210), 140, 25)
    c.rect(80, 640, 760, 712, (216, 216, 222), OUT, 4); c.rect(80, 690, 760, 712, RED, OUT, 4)
    for lx, on in ((210, 1), (330, 1), (450, 1), (580, lit)):
        c.rect(lx - 40, 712, lx + 40, 722, (255, 248, 220) if on else (60, 60, 64))
    for i, x in enumerate((260, 420, 580)): pump(c, x, 1180, i + 1, lit if i == 2 else False)
    if with_car: car(c, 470, 1105, 1.0)
    return c.rgb()

def pump3(lit):
    c = C(); vgrad(c, 0, 1920, (8, 10, 22), (22, 26, 40))
    c.rect(0, 1620, 1080, 1920, (30, 32, 40))
    c.rect(0, 140, 1080, 300, (210, 210, 216), OUT, 5); c.rect(0, 260, 1080, 300, RED, OUT, 5)
    c.rect(500, 302, 580, 316, (255, 250, 225) if lit else (50, 50, 54))
    if lit:
        c.glow(540, 1070, 420, 560, (160, 255, 200), 120, 70); c.glow(540, 1650, 380, 80, (160, 255, 200), 120, 30)
    body = RED if lit else (82, 26, 26)
    c.rect(300, 810, 780, 1630, body, OUT, 8, 40)
    c.rect(350, 870, 730, 1100, (150, 255, 190) if lit else (14, 16, 18), OUT, 6, 18)
    if lit: c.text(540, 985, "88.888", "SpaceMono-Bold.ttf", 82, (20, 70, 40))
    c.rect(300, 1150, 780, 1210, (230, 230, 230) if lit else (100, 100, 104))
    c.rect(380, 1270, 700, 1530, (body[0] - 30, body[1] - 10, body[2] - 10), OUT, 5, 20)
    c.line([(780, 1320), (870, 1420), (880, 1590)], OUT, 18); c.rect(820, 1250, 900, 1350, (40, 40, 44), OUT, 5, 10)
    c.ell(540, 670, 110, 110, (245, 245, 240) if lit else (60, 60, 66), OUT, 7)
    c.text(540, 676, "3", BLACK, 150, (30, 30, 30))
    return c.rgb()

def counter(state="off", down=False, with_car=False, final=False):
    c = C(TEAL); c.rect(0, 0, 1080, 190, TEAL_D)
    c.glow(540, 160, 330, 70, (220, 245, 240), 120, 30); c.rect(290, 150, 790, 168, (235, 250, 245), OUT, 3, 8)
    # janela com o posto lá fora
    c.rect(120, 360, 960, 900, (8, 12, 24), OUT, 14)
    c.d.rectangle((S(127), S(367), S(953), S(893)), fill=None)
    mini = ext(lit=state != "off", with_car=with_car).resize((S(826), S(1468)), Image.LANCZOS).crop((S(0), S(450), S(826), S(976)))
    if final:
        d = ImageDraw.Draw(mini); x, y = S(494), S(450)
        d.ellipse((x - S(19), y - S(120), x + S(19), y - S(80)), fill=(10, 10, 13)); d.rectangle((x - S(19), y - S(100), x + S(19), y - S(50)), fill=(10, 10, 13))
        d.ellipse((x - S(14), y - S(115), x + S(14), y - S(84)), fill=PALE); d.polygon([(x - S(14), y - S(80)), (x + S(14), y - S(80)), (x + S(26), y), (x - S(26), y)], fill=(236, 238, 242))
        ImageDraw.Draw(mini).ellipse((x - S(6), y - S(104), x - S(2), y - S(99)), fill=(0, 0, 0)); ImageDraw.Draw(mini).ellipse((x + S(2), y - S(104), x + S(6), y - S(99)), fill=(0, 0, 0))
    c.im.paste(mini, (S(127), S(367)))
    c.rect(533, 360, 547, 900, OUT); c.rect(120, 360, 960, 900, None, OUT, 14)
    c.line([(200, 400), (300, 520)], (255, 255, 255, 40), 6)
    # relógio digital (texto entra por frame)
    c.rect(810, 200, 1010, 300, (10, 10, 12), OUT, 6, 10)
    # papel das regras na parede
    c.poly([(36, 950), (120, 942), (128, 1060), (44, 1068)], (240, 232, 210), OUT, 3)
    for i in range(5): c.line([(52, 972 + i * 17), (112, 968 + i * 17)], (60, 70, 120), 3)
    attendant(c, 540, 900, down)
    c.rect(0, 1150, 1080, 1200, WOOD, OUT, 5); c.rect(0, 1200, 1080, 1920, WOOD_D, OUT, 5)
    for x in (270, 540, 810): c.line([(x, 1240), (x, 1920)], (90, 56, 34), 6)
    c.rect(720, 1035, 920, 1150, (60, 62, 70), OUT, 5, 12); c.rect(745, 1050, 895, 1095, (120, 200, 160), OUT, 3, 6)
    if final: c.overlay((0, 0, 10), 90)
    return c.rgb()

def coffee():
    c = C(TEAL); c.rect(0, 0, 1080, 220, TEAL_D)
    c.rect(0, 1400, 1080, 1460, WOOD, OUT, 5); c.rect(0, 1460, 1080, 1920, WOOD_D, OUT, 5)
    c.rect(250, 620, 830, 1400, (52, 52, 58), OUT, 7, 30); c.rect(250, 620, 830, 750, RED, OUT, 7, 30)
    c.text(540, 688, "CAFÉ", BLACK, 90, (250, 248, 240))
    c.rect(320, 800, 760, 910, (30, 30, 34), OUT, 5, 12); c.ell(700, 855, 18, 18, (255, 60, 50))
    c.ell(400, 855, 18, 18, (60, 60, 60)); c.ell(470, 855, 18, 18, (60, 60, 60))
    c.rect(360, 1330, 720, 1365, (20, 20, 22), OUT, 4, 8)
    c.poly([(400, 1050), (680, 1050), (700, 1330), (380, 1330)], (180, 205, 215, ), OUT, 6)  # jarra vazia
    c.rect(380, 1010, 700, 1055, (30, 30, 34), OUT, 5, 10); c.line([(700, 1100), (770, 1110), (770, 1260), (700, 1270)], OUT, 12)
    for i in range(5): c.poly([(880 + i * 4, 1400 - i * 60), (980 - i * 4, 1400 - i * 60), (970 - i * 4, 1340 - i * 60), (890 + i * 4, 1340 - i * 60)], (245, 240, 230), OUT, 3)
    c.poly([(560, 1150), (760, 1130), (770, 1230), (570, 1250)], (245, 236, 210), OUT, 3)
    c.text(665, 1190, "R$ 3", "Caveat.ttf", 58, (40, 48, 90))
    return c.rgb()

def wrap(txt, font, size, maxw):
    f = F(font, S(size)); out = []
    for para in txt.split("\n"):
        line = ""
        for w in para.split():
            t = (line + " " + w).strip()
            if f.getlength(t) > S(maxw) and line: out.append(line); line = w
            else: line = t
        out.append(line)
    return out

def note(back=False):
    c = C((28, 44, 48))
    for y in range(0, 1920, 120): c.line([(0, y), (1080, y)], (32, 50, 54), 3)
    p = C((0, 0, 0)); p.im = Image.new("RGBA", (BW, BH), (0, 0, 0, 0)); p.d = ImageDraw.Draw(p.im)
    p.rect(150, 300, 930, 1290, (226, 220, 200) if back else (242, 234, 212), OUT, 5, 6)
    if not back:
        p.text(540, 410, "REGRAS DO POSTO", "Caveat.ttf", 92, (30, 36, 80)); p.line([(260, 460), (820, 455)], (30, 36, 80), 5)
        y = 520
        for r in ["1. Depois da meia-noite, a bomba 3 fica apagada. Se acender sozinha, NÃO OLHE.",
                  "2. Carro sem placa? Não vá até ele. Ele vai embora sozinho.",
                  "3. Ninguém toma café às 3h. Se pedirem: acabou."]:
            for ln in wrap(r, "Caveat.ttf", 58, 660):
                p.text(200, y, ln, "Caveat.ttf", 58, (40, 48, 98), anchor="lm"); y += 64
            y += 34
        p.text(860, 1240, "vira  ->", "Caveat.ttf", 46, (90, 90, 110), anchor="rm")
    else:
        for i in range(9): p.line([(230, 560 + i * 78), (850, 556 + i * 78)], (215, 208, 188), 3)
        y = 660
        for ln in wrap("4. Se ela disser que vai esperar o próximo turno...", "PermanentMarker-Regular.ttf", 62, 640):
            p.text(195, y, ln, "PermanentMarker-Regular.ttf", 62, (160, 18, 22), anchor="lm"); y += 84
        y += 30
        for ln in wrap("NÃO ESPERE COM ELA.", "PermanentMarker-Regular.ttf", 78, 660):
            p.text(540, y, ln, "PermanentMarker-Regular.ttf", 78, (175, 14, 18)); y += 96
        y += 50
        p.text(540, y, "O próximo turno não vem.", "Caveat.ttf", 54, (90, 20, 24))
        p.ell(800, 1235, 40, 26, (150, 30, 30, 90)); p.ell(830, 1255, 16, 12, (150, 30, 30, 110))
    for tx, ty, a in ((230, 300, -12), (850, 300, 10)):
        t = Image.new("RGBA", (S(150), S(50)), (230, 220, 170, 170)).rotate(a, expand=True)
        p.im.alpha_composite(t, (S(tx) - t.width // 2, S(ty) - t.height // 2))
    sh = p.im.split()[3].filter(ImageFilter.GaussianBlur(S(14))); shadow = Image.new("RGBA", p.im.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: v * 0.6))
    c.im.alpha_composite(shadow, (S(14), S(22)))
    c.im.alpha_composite(p.im.rotate(-2 if not back else 2.5, resample=Image.BICUBIC, center=(BW // 2, BH // 2)))
    return c.rgb()

def door():
    c = C(TEAL); c.rect(0, 0, 1080, 200, TEAL_D)
    for i, y in enumerate(range(1350, 1920, 110)):
        for j, x in enumerate(range(0, 1080, 135)): c.rect(x, y, x + 135, y + 110, (58, 62, 68) if (i + j) % 2 else (46, 50, 56))
    c.rect(300, 400, 780, 1360, (176, 180, 186), OUT, 6, 6); c.rect(340, 440, 740, 1320, (8, 12, 22), OUT, 5)
    g = C(); g.im = Image.new("RGBA", (BW, BH), (0, 0, 0, 0)); g.d = ImageDraw.Draw(g.im)
    woman(g, 560, 760, False, 0.75); g.im.putalpha(g.im.split()[3].point(lambda v: int(v * 0.28)))
    g.im = g.im.filter(ImageFilter.GaussianBlur(S(4))); m = Image.new("L", (BW, BH), 0); ImageDraw.Draw(m).rectangle((S(345), S(445), S(735), S(1315)), fill=255)
    c.im.paste(g.im, (0, 0), ImageChops.multiply(g.im.split()[3], m))
    c.line([(380, 520), (470, 640)], (255, 255, 255, 50), 8); c.line([(600, 900), (700, 1030)], (255, 255, 255, 35), 6)
    c.rect(360, 860, 720, 900, (200, 204, 210), OUT, 4, 10)
    c.rect(450, 1100, 630, 1160, (230, 50, 46), OUT, 3, 8); c.text(540, 1131, "ABERTO 24H", BLACK, 26, (255, 255, 255))
    c.rect(510, 300, 570, 318, (120, 120, 126), OUT, 3)
    return c.rgb()

def bell(c, ang):
    L = Image.new("RGBA", (S(200), S(200)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.line((S(100), S(10), S(100), S(60)), fill=(150, 150, 156), width=S(6))
    d.chord((S(55), S(50), S(145), S(150)), 180, 360, fill=(222, 178, 60), outline=OUT, width=S(4))
    d.rectangle((S(52), S(98), S(148), S(110)), fill=(222, 178, 60), outline=OUT, width=S(4)); d.ellipse((S(90), S(106), S(110), S(126)), fill=OUT)
    L = L.rotate(ang, resample=Image.BICUBIC, center=(S(100), S(10)))
    c.alpha_composite(L, (S(540) - S(100), S(310)))

def woman_scene(smile):
    c = C(TEAL); c.rect(0, 0, 1080, 200, TEAL_D); c.glow(540, 170, 300, 60, (220, 245, 240), 100, 30)
    for y in (420, 620, 820, 1020):
        c.rect(0, y, 250, y + 18, (90, 70, 50), OUT, 3)
        for k, x in enumerate(range(12, 240, 44)): c.rect(x, y - 90 + (k % 2) * 16, x + 34, y, [(160, 60, 60), (60, 110, 150), (200, 170, 70), (80, 140, 90)][k % 4], OUT, 3, 4)
    c.rect(800, 380, 1080, 1250, (176, 180, 186), OUT, 6); c.rect(835, 420, 1080, 1230, (8, 12, 22), OUT, 4)
    c.glow(540, 760, 260, 420, (230, 235, 255), 40, 50)
    woman(c, 540, 600, smile)
    c.rect(0, 1180, 1080, 1240, WOOD, OUT, 5); c.rect(0, 1240, 1080, 1920, WOOD_D, OUT, 5)
    c.rect(40, 1090, 260, 1180, (60, 62, 70), OUT, 5, 12)
    c.overlay((10, 0, 30), 40)
    return c.rgb()

def woman_close():
    c = C((12, 8, 12)); c.glow(540, 820, 520, 640, (120, 10, 20), 120, 120)
    woman(c, 540, 820, True, 3.0)
    c.overlay((60, 0, 10), 40)
    return c.rgb()

def clock_scene():
    c = C(TEAL); c.rect(0, 0, 1080, 200, TEAL_D)
    c.rect(130, 560, 950, 960, (10, 10, 12), OUT, 10, 30); c.rect(160, 590, 920, 930, (20, 6, 8), None, 0, 20)
    c.text(540, 1010, "CAIXA 01", "SpaceMono-Bold.ttf", 40, (120, 150, 150))
    return c.im

def end_scene():
    c = C((6, 6, 10)); c.glow(540, 900, 420, 300, (120, 10, 20), 70, 120)
    return c.rgb()

# ---------------- cache de cenas ----------------
CACHE = {}
def base(key):
    if key not in CACHE:
        b = {"ext": lambda: ext(), "ext_car_off": lambda: ext(False, True), "ext_car": lambda: ext(True, True),
             "pump3_off": lambda: pump3(False), "pump3_on": lambda: pump3(True),
             "counter_off": lambda: counter("off"), "counter_on": lambda: counter("on"), "counter_down": lambda: counter("on", True),
             "counter_car": lambda: counter("on", False, True), "final": lambda: counter("on", False, False, True),
             "coffee": coffee, "note": lambda: note(False), "note_back": lambda: note(True), "door": door,
             "woman": lambda: woman_scene(False), "woman_smile": lambda: woman_scene(True), "woman_close": woman_close,
             "clock": clock_scene, "end": end_scene}[key]()
        CACHE[key] = b
    return CACHE[key]

def word_t(b, w):
    for ww, t0, t1 in b["words"]:
        if norm(ww) == w: return t0
    return b["t0"]
def norm(w): return re.sub(r"[^\wà-ú]", "", w.lower())
def flick(t, ton): return t >= ton + 0.45 or (t >= ton and int((t - ton) * 22) % 3 != 1)

def frame_base(b, t):
    s = b["scene"]
    if s == "ext_car": return base("ext_car_off" if b.get("ghostcar") else "ext_car")
    if s == "pump3": return base("pump3_on" if flick(t, word_t(b, "acender")) else "pump3_off")
    if s == "counter": key = "counter_off"
    elif s == "counter_lit": key = "counter_on" if flick(t, word_t(b, "acendeu")) else "counter_off"
    elif s in ("counter_down", "counter_car", "final", "clock"): key = s
    elif s == "woman": key = "woman_smile" if b.get("smile") and t >= word_t(b, "sorriu") else "woman"
    else: key = s
    return base(key)

DIGF = None
def dynamic(b, t, img):
    """desenha elementos animados sobre a cena (coordenadas da cena). Recebe/retorna RGB(A)."""
    s = b["scene"]
    if s.startswith("counter") or s in ("final",):
        im = img.convert("RGBA")
        d = ImageDraw.Draw(im); clk = b["clock"]
        txt = clk if (s != "final" or int(t * 2) % 2 == 0) else clk.replace(":", " ")
        d.text((S(910), S(252)), txt, font=F("SpaceMono-Bold.ttf", S(58)), fill=(255, 50, 40), anchor="mm")
        return im
    if s == "clock":
        im = img.copy(); d = ImageDraw.Draw(im)
        txt = "05:59" if int(t * 1.6) % 2 == 0 else "05 59"
        gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).text((S(540), S(770)), txt, font=F("SpaceMono-Bold.ttf", S(250)), fill=(255, 30, 30, 200), anchor="mm")
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(S(18))))
        d.text((S(540), S(770)), txt, font=F("SpaceMono-Bold.ttf", S(250)), fill=(255, 60, 50), anchor="mm")
        return im
    if s == "door":
        im = img.convert("RGBA"); tb = word_t(b, "sininho") + 0.35; dt = t - tb
        ang = 0 if dt < 0 else 28 * math.exp(-dt * 1.6) * math.sin(dt * 14)
        bell(im, ang); return im
    if s == "ext_car" and b.get("engine"):
        im = img.convert("RGBA"); d = ImageDraw.Draw(im)
        for k in range(6):
            ph = (t * 0.7 + k / 6) % 1
            x, y, r = 470 - ph * 120, 1205 - ph * 60, 10 + ph * 40
            d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), fill=(140, 140, 150, int(110 * (1 - ph))))
        return im
    return img

# ---------------- legendas / cards / HUD ----------------
COL = {"g": (92, 226, 110), "r": (255, 56, 56), "y": (255, 214, 74), "w2": (210, 225, 255)}
def chunks(b):
    out = []; cur = []
    for w in b["words"]:
        cur.append(w)
        n = sum(len(x[0]) for x in cur) + len(cur) - 1
        if len(cur) >= 3 or n >= 13 or re.search(r"[.,!?…]$", w[0]): out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def render_chunk(words, hl, quote):
    f = F(BLACK, 100); parts = []
    for i, (w, _, _) in enumerate(words):
        txt = w.upper().rstrip(".") if not w.endswith("...") else w.upper()
        col = COL.get(hl.get(norm(w), ""), (255, 255, 255))
        parts.append((txt, col))
    sp = f.getlength(" "); tw = sum(f.getlength(p[0]) for p in parts) + sp * (len(parts) - 1)
    if tw > W - 80: f = F(BLACK, int(100 * (W - 80) / tw)); sp = f.getlength(" "); tw = sum(f.getlength(p[0]) for p in parts) + sp * (len(parts) - 1)
    im = Image.new("RGBA", (int(tw) + 60, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for txt, col in parts:
        ds.text((x + 4, 108), txt, font=f, fill=(0, 0, 0, 180), anchor="ls", stroke_width=10, stroke_fill=(0, 0, 0, 180))
        d.text((x, 100), txt, font=f, fill=col, anchor="ls", stroke_width=9, stroke_fill=(10, 10, 12)); x += f.getlength(txt) + sp
    sh = sh.filter(ImageFilter.GaussianBlur(6)); sh.alpha_composite(im); return sh

def render_card(tag, title):
    tf = F(BOLD, 40); bf = F(f"Anton-Regular.ttf", 118)
    lines = title.split("\n"); lw = [bf.getlength(l) for l in lines]
    w = int(max(lw + [tf.getlength(tag) + 60])) + 80; h = 110 + 135 * len(lines) + 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pw = tf.getlength(tag) + 56; d.rounded_rectangle(((w - pw) / 2, 10, (w + pw) / 2, 78), radius=10, fill=(205, 30, 34))
    d.text((w / 2, 45), tag, font=tf, fill=(255, 255, 255), anchor="mm")
    for i, l in enumerate(lines):
        d.text((w / 2, 165 + i * 135), l, font=bf, fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=(8, 8, 10))
    return im

def render_hud(night, clk, dot):
    f = F("SpaceMono-Bold.ttf", 30); txt = f"NOITE {night}  ·  {clk}  ·  POSTO"
    w = int(f.getlength(txt)) + 90; im = Image.new("RGBA", (w, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 59), radius=14, fill=(0, 0, 0, 120))
    if dot: d.ellipse((22, 20, 42, 40), fill=(235, 40, 40))
    d.text((58, 31), txt, font=f, fill=(225, 225, 225), anchor="lm"); return im

# pré-cálculos
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
VIG = np.clip(1.08 - 0.55 * r ** 2.2, 0.35, 1.0).astype(np.float32)[..., None]
rng = np.random.default_rng(1); GRAIN = [rng.normal(0, 2.5, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(6)]
CH = {}; CARDS = {}; HUDS = {}
for bi, b in enumerate(BEATS):
    for ci, ch in enumerate(chunks(b)) if b["words"] else []:
        CH[(bi, ci)] = (ch[0][1], render_chunk(ch, b.get("hl", {}), b.get("quote")))
    if b.get("card"): CARDS[bi] = render_card(*b["card"])

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def frame(t):
    bi = next((i for i, b in enumerate(BEATS) if t < b["t1"]), len(BEATS) - 1); b = BEATS[bi]
    p = (t - b["t0"]) / max(b["t1"] - b["t0"], 0.01)
    if b["scene"] == "end":
        im = base("end").copy(); d = ImageDraw.Draw(im); a = ease((t - b["t0"]) / 0.8)
        d.text((S(540), S(860)), "CONTINUA...", font=F("Anton-Regular.ttf", S(150)), fill=tuple(int(v * a) for v in (245, 245, 245)), anchor="mm")
        d.rounded_rectangle((S(400), S(990), S(680), S(1060)), radius=S(12), fill=tuple(int(v * a) for v in (205, 30, 34)))
        d.text((S(540), S(1026)), "NOITE 2", font=F(BOLD, S(44)), fill=tuple(int(v * a) for v in (255, 255, 255)), anchor="mm")
        d.text((S(540), S(1150)), "comenta TURNO pra parte 2", font=F(BOLD, S(42)), fill=tuple(int(v * a) for v in (170, 170, 175)), anchor="mm")
        img = im.resize((W, H), Image.LANCZOS)
    else:
        src = frame_base(b, t); src = dynamic(b, t, src)
        z0, z1 = b.get("zoom", [1, 1.1]); z = z0 + (z1 - z0) * ease(p)
        fx, fy = b.get("focus", [0.5, 0.5])
        fx += 0.004 * math.sin(t * 0.9); fy += 0.003 * math.sin(t * 1.3 + 1)
        ww, wh = BW / z, BH / z; cx = min(max(fx * BW, ww / 2), BW - ww / 2); cy = min(max(fy * BH, wh / 2), BH - wh / 2)
        img = src.convert("RGB").resize((W, H), Image.BILINEAR, box=(cx - ww / 2, cy - wh / 2, cx + ww / 2, cy + wh / 2))
    img = img.convert("RGBA")
    # escurece topo e base para o texto
    if not hasattr(frame, "grad"):
        g = np.zeros((H, 1), np.float32); g[:380, 0] = np.linspace(0.55, 0, 380); g[1250:, 0] = np.linspace(0, 0.6, H - 1250)
        frame.grad = Image.fromarray((np.repeat(g, W, 1) * 255).astype(np.uint8)); frame.black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    img = Image.composite(frame.black, img, frame.grad)
    # card da regra
    if bi in CARDS:
        cd = CARDS[bi]; dt = t - b["t0"]; k = 1 + 0.35 * (1 - ease(dt / 0.18))
        cw = cd.resize((int(cd.width * k), int(cd.height * k)), Image.BILINEAR) if k > 1.001 else cd
        a = ease(dt / 0.12); cw = cw.copy(); cw.putalpha(cw.split()[3].point(lambda v: int(v * a)))
        sx = int(6 * math.sin(dt * 60) * max(0, 1 - dt / 0.35)); img.alpha_composite(cw, (W // 2 - cw.width // 2 + sx, 330 - cw.height // 2 + 90))
    # HUD
    night = "1"
    if b.get("glitch") and t >= word_t(b, "tempo"): night = "1284" if random.random() > 0.08 else "1"
    elif b.get("glitch") and random.random() < 0.1: night = random.choice(["1284", "1", "12"])
    hk = (night, b["clock"], int(t * 1.25) % 2 == 0)
    if hk not in HUDS: HUDS[hk] = render_hud(*hk)
    if b["scene"] != "end": img.alpha_composite(HUDS[hk], (40, 110))
    # legenda
    chs = [(k, v) for k, v in CH.items() if k[0] == bi]
    cur = None
    for (kb, kc), (st, im) in chs:
        if st <= t: cur = (st, im)
    if cur:
        st, ci = cur; dt = t - st; k = 1 + 0.12 * (1 - ease(dt / 0.1))
        cw = ci.resize((int(ci.width * k), int(ci.height * k)), Image.BILINEAR) if k > 1.001 else ci
        img.alpha_composite(cw, (W // 2 - cw.width // 2, 1440 - cw.height // 2))
    # pós: vinheta, grão, flicker, glitch
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    fl = 1.0
    if b["scene"].startswith("counter") or b["scene"] in ("final", "coffee", "door", "woman"):
        fl = 1 + 0.025 * math.sin(t * 50) * (random.random() > 0.7)
    a = a * VIG * fl + GRAIN[(int(t * FPS) // 2) % 6]
    if b.get("glitch") or (b["scene"] == "woman_close" and random.random() < 0.06):
        strength = 0.15 + 0.85 * p if b.get("glitch") else 0.4
        if random.random() < 0.35 * strength + 0.05:
            for _ in range(random.randint(2, 6)):
                y0 = random.randint(0, H - 80); hgt = random.randint(10, 90); a[y0:y0 + hgt] = np.roll(a[y0:y0 + hgt], random.randint(-50, 50), axis=1)
            a[..., 0] = np.roll(a[..., 0], int(8 * strength), axis=1)
    # entrada/saída suaves nas pontas
    if t < 0.4: a *= t / 0.4
    if t > DUR - 0.6: a *= max(0, (DUR - t) / 0.6)
    return np.clip(a, 0, 255).astype(np.uint8)

if __name__ == "__main__":
    random.seed(3)
    if OUTP == "-":
        n = int(round(DUR * FPS)); out = sys.stdout.buffer
        for i in range(n): out.write(frame(i / FPS).tobytes())
    else:
        os.makedirs(OUTP, exist_ok=True)
        for ts in os.environ.get("PREV_TS", "1").split(","):
            Image.fromarray(frame(float(ts))).save(f"{OUTP}/f_{float(ts):06.2f}.png")
