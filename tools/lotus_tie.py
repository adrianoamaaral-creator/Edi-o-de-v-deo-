"""Tutoriais animados de nó de gravata com a identidade Flor de Lótus (ilustração original, sem filmagens de terceiros).
Uso: lotus_tie.py {windsor|braco} > frames.raw   (rgb24 1080x1920 @30fps no stdout)
     lotus_tie.py {windsor|braco} --preview DIR  (salva alguns quadros PNG)
     lotus_tie.py {windsor|braco} --dur          (imprime a duração em segundos)"""
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
MODE = sys.argv[1]
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFI = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
SANSB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
SANSSB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
F = {}
def font(p, s):
    if (p, s) not in F: F[p, s] = ImageFont.truetype(p, s)
    return F[p, s]

# ---------- paleta Flor de Lótus ----------
# identidade oficial: logo rosé sobre preto (assets/flor_de_lotus/logo_original.png)
BG1, BG2 = (24, 17, 20), (6, 5, 6)
INK = (246, 230, 226)        # texto sobre o preto
CARD_INK = (70, 34, 46)      # setas dentro do cartão claro
PINK = (221, 141, 142)       # rosé da logo
PINK_L = (112, 70, 74)
PINK_D = (206, 126, 128)
LEAF = (108, 162, 124)
LEAF_D = (74, 124, 92)
TIE, TIE_D = (150, 28, 72), (88, 14, 42)
TIE2 = (222, 158, 166)  # parte já amarrada (tom suave)
SKIN, SKIN_D = (240, 200, 176), (206, 160, 136)
SHIRT, SHIRT_D = (255, 255, 255), (214, 196, 204)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t

# ---------- fundo ----------
def make_bg():
    g = Image.new("RGB", (1, H))
    for y in range(H):
        k = y / (H - 1); g.putpixel((0, y), tuple(int(lerp(BG1[i], BG2[i], k)) for i in range(3)))
    im = g.resize((W, H)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.ellipse((-300, -200, 700, 700), fill=PINK + (45,))
    d.ellipse((600, 1300, 1500, 2200), fill=PINK + (25,))
    ov = ov.filter(ImageFilter.GaussianBlur(120))
    return Image.alpha_composite(im, ov)
BG = make_bg()

# ---------- lótus ----------
def petal_poly(cx, cy, ang, h, w):
    pts = []
    for i in range(41):
        s = i / 40; x = w * math.sin(math.pi * s) ** 0.75; pts.append((x, -s * h))
    for i in range(40, -1, -1):
        s = i / 40; x = -w * math.sin(math.pi * s) ** 0.75; pts.append((x, -s * h))
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]

def lotus(d, cx, cy, s, t=1.0, alpha=255):
    """desenha a flor; t (0..1) abre as pétalas em sequência"""
    layers = [  # (ângulo, altura, largura, cor)
        (-78, 120, 34, PINK_L), (78, 120, 34, PINK_L),
        (-50, 150, 40, PINK_L), (50, 150, 40, PINK_L),
        (-26, 170, 44, PINK), (26, 170, 44, PINK),
        (0, 190, 48, PINK_D),
    ]
    for i, (a, h, w, c) in enumerate(layers):
        k = back((t - i * 0.07) / 0.5) if t < 1 else 1
        if k <= 0: continue
        poly = petal_poly(cx, cy, a * k, h * s * k, w * s)
        d.polygon(poly, fill=c + (alpha,), outline=(255, 255, 255, int(alpha * 0.7)), width=max(1, int(3 * s)))
    # folha/água
    kk = ease(t / 0.6) if t < 1 else 1
    if kk > 0:
        for j, (yy, ww) in enumerate([(14, 150), (38, 105)]):
            r = ww * s * kk
            d.arc((cx - r, cy + yy * s - 18 * s, cx + r, cy + yy * s + 18 * s), 0, 180, fill=LEAF + (alpha,), width=max(2, int(7 * s)))

def floating_petals(d, t):
    for i in range(9):
        ph = i * 1.37
        x = (120 + i * 117 + 60 * math.sin(t * 0.5 + ph)) % W
        y = (H + 200 - ((t * (38 + i * 7) + i * 230) % (H + 400)))
        a = 40 * math.sin(t * 0.8 + ph) + i * 30
        sc = 0.18 + (i % 3) * 0.05
        d.polygon(petal_poly(x, y, a, 160 * sc, 50 * sc), fill=PINK + (60,))

# ---------- traços (gravata, braço) ----------
def catmull(pts, n=16):
    if len(pts) < 3: return pts
    out = []; L = len(pts)
    for i in range(L - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, L - 1)]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[-1]); return out

OX, OY, SC = W / 2, 1010, 1.25
def P(x, y): return (OX + x * SC, OY + y * SC)

def band(d, pts, w, col, dark, tip=True):
    """faixa de tecido com contorno e ponta em V"""
    cp = [P(*p) for p in catmull(pts)]
    ww = w * SC
    dense = [cp[0]]
    for a, b in zip(cp, cp[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / 3))
        for k in range(1, n + 1): dense.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    hw = ww / 2
    (x1, y1), (x2, y2) = cp[-2], cp[-1]
    L = math.hypot(x2 - x1, y2 - y1) or 1; ux, uy = (x2 - x1) / L, (y2 - y1) / L; nx, ny = -uy, ux
    stamp = [p for p in dense if math.hypot(p[0] - x2, p[1] - y2) > hw + 4] if tip else dense
    def draw(width, c):
        r = width / 2
        for p in stamp: d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=c)
        if tip:
            e = 4 if width > ww else 0; bx, by = x2 - ux * hw * 1.1, y2 - uy * hw * 1.1
            d.polygon([(bx + nx * r, by + ny * r), (x2 + nx * r, y2 + ny * r), (x2 + ux * (hw * 0.8 + e * 1.5), y2 + uy * (hw * 0.8 + e * 1.5)),
                       (x2 - nx * r, y2 - ny * r), (bx - nx * r, by - ny * r)], fill=c)
    draw(ww + 8, dark); draw(ww, col)
    if tip:
        pass
    else:
        p = cp[-1]; r = ww / 2; d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)

def arrow(d, pts, prog, col=CARD_INK):
    if prog <= 0: return
    cp = [P(*p) for p in catmull(pts, 24)]
    n = max(2, int(len(cp) * prog)); seg = cp[:n]
    # tracejado
    acc = 0; on = True; dash = 26
    for i in range(len(seg) - 1):
        a, b = seg[i], seg[i + 1]; acc += math.hypot(b[0] - a[0], b[1] - a[1])
        if acc > dash: acc = 0; on = not on
        if on: d.line([a, b], fill=col + (230,), width=9)
    (x1, y1), (x2, y2) = seg[-2], seg[-1]
    L = math.hypot(x2 - x1, y2 - y1) or 1; ux, uy = (x2 - x1) / L, (y2 - y1) / L; nx, ny = -uy, ux
    s = 30
    d.polygon([(x2 + ux * s, y2 + uy * s), (x2 + nx * s * 0.7, y2 + ny * s * 0.7), (x2 - nx * s * 0.7, y2 - ny * s * 0.7)], fill=col + (240,))

def shirt(d):
    # camisa + colarinho
    d.rounded_rectangle((*P(-250, -230), *P(250, 430)), radius=int(90 * SC), fill=SHIRT, outline=SHIRT_D, width=4)
    d.ellipse((*P(-95, -300), *P(95, -190)), fill=SKIN, outline=SKIN_D, width=4)

def collar_front(d):
    for sgn in (-1, 1):
        d.polygon([P(sgn * 10, -150), P(sgn * 100, -250), P(sgn * 115, -125)], fill=SHIRT, outline=SHIRT_D, width=4)

def forearm(d, front=True):
    # antebraço horizontal com mão à direita
    d.rounded_rectangle((*P(-290, -150), *P(230, -40)), radius=int(55 * SC), fill=SKIN, outline=SKIN_D, width=4)
    d.ellipse((*P(190, -170), *P(300, -20)), fill=SKIN, outline=SKIN_D, width=4)
    d.rounded_rectangle((*P(-300, -158), *P(-200, -32)), radius=int(20 * SC), fill=(120, 104, 140), outline=(90, 76, 110), width=4)  # manga

def knot(d, x0=0, y0=-150, w=110, h=95, col=TIE, dark=TIE_D):
    d.polygon([P(x0 - w / 2, y0), P(x0 + w / 2, y0), P(x0 + w * 0.22, y0 + h), P(x0 - w * 0.22, y0 + h)], fill=col, outline=dark, width=5)
    d.line([P(x0 - w * 0.1, y0 + 10), P(x0, y0 + h - 8)], fill=dark, width=3)

def finished_tie(d, k=1.0):
    band(d, [(0, -60), (6, 150), (0, 300 * k + 60 * (1 - k))], 92, TIE, TIE_D)
    knot(d)

# ---------- roteiros ----------
# cada passo: (texto, função de desenho do diagrama, caminho da seta)
def W1(d):
    shirt(d)
    band(d, [(55, -155), (65, 0), (70, 120)], 46, TIE, TIE_D)
    band(d, [(-55, -155), (-75, 100), (-85, 380)], 84, TIE, TIE_D)
    collar_front(d)
def W2(d):
    shirt(d)
    band(d, [(55, -155), (25, 20), (10, 170)], 46, TIE, TIE_D)
    band(d, [(-55, -155), (-10, -40), (110, 70), (190, 200)], 84, TIE, TIE_D)
    collar_front(d)
def W3(d):
    shirt(d)
    band(d, [(55, -155), (25, 20), (10, 170)], 46, TIE2, TIE_D)
    band(d, [(-55, -155), (0, -60)], 84, TIE2, TIE_D, tip=False)
    collar_front(d)
    band(d, [(0, -60), (40, -200), (-60, -290), (-170, -150), (-200, 60)], 84, TIE, TIE_D)
def W4(d):
    shirt(d)
    band(d, [(55, -155), (25, 20), (10, 170)], 46, TIE2, TIE_D)
    collar_front(d)
    band(d, [(-170, -120), (-60, -80), (80, -80), (190, -40), (230, 80)], 84, TIE, TIE_D)
def W5(d):
    shirt(d)
    band(d, [(55, -155), (25, 20), (10, 170)], 46, TIE2, TIE_D)
    collar_front(d)
    band(d, [(-110, -80), (110, -80)], 84, TIE2, TIE_D, tip=False)
    band(d, [(110, -80), (60, -200), (0, -290)], 84, TIE, TIE_D)
def W6(d):
    shirt(d); collar_front(d); finished_tie(d)

def B1(d):
    forearm(d)
    band(d, [(-40, -150), (-60, 0), (-60, 140)], 46, TIE, TIE_D)
    band(d, [(40, -150), (60, 120), (70, 380)], 84, TIE, TIE_D)
    band(d, [(-40, -155), (40, -155)], 46, TIE, TIE_D, tip=False)
def B2(d):
    forearm(d)
    band(d, [(-40, -150), (-60, 0), (-60, 140)], 46, TIE2, TIE_D)
    band(d, [(-40, -155), (40, -155)], 46, TIE2, TIE_D, tip=False)
    band(d, [(40, -150), (10, 10), (-130, 150), (-200, 300)], 84, TIE, TIE_D)
def B3(d):
    forearm(d)
    band(d, [(-40, -150), (-60, 0), (-60, 140)], 46, TIE2, TIE_D)
    band(d, [(-40, -155), (40, -155)], 46, TIE2, TIE_D, tip=False)
    band(d, [(40, -150), (0, 10)], 84, TIE2, TIE_D, tip=False)
    band(d, [(0, 10), (-150, -20), (-170, -200), (-60, -230), (120, -180), (160, 0), (130, 240)], 84, TIE, TIE_D)
def B4(d):
    forearm(d)
    band(d, [(-40, -150), (-60, 0), (-60, 140)], 46, TIE2, TIE_D)
    band(d, [(-60, -40), (60, -60)], 84, TIE2, TIE_D, tip=False)
    band(d, [(150, 60), (40, 0), (-120, 20), (-190, 120)], 84, TIE, TIE_D)
def B5(d):
    forearm(d)
    band(d, [(-40, -150), (-60, 0), (-60, 140)], 46, TIE2, TIE_D)
    knot(d, 0, -30, 120, 100, TIE2, TIE_D)
    band(d, [(-160, 100), (-70, 40), (0, 120), (10, 360)], 84, TIE, TIE_D)
def B6(d):
    shirt(d); collar_front(d); finished_tie(d)

SCRIPTS = {
    "windsor": dict(
        kicker="TUTORIAL", title="Nó de gravata\nem 6 passos", step_dur=3.0,
        steps=[
            ("Ponta larga à esquerda,\nbem mais comprida", W1, [(-230, 300), (-150, 360), (-90, 330)]),
            ("Cruze a ponta larga\npor cima da fina", W2, [(-170, 300), (0, 360), (200, 290)]),
            ("Suba por dentro do\ncolarinho e desça à esquerda", W3, [(40, -40), (90, -230), (-40, -340), (-230, -200), (-260, 40)]),
            ("Cruze pela frente,\nda esquerda para a direita", W4, [(-200, 10), (0, 30), (230, -10)]),
            ("Suba de novo por\ndentro do colarinho", W5, [(170, 60), (190, -150), (60, -320)]),
            ("Desça pelo laço da\nfrente e ajuste o nó", W6, [(-160, -280), (-170, 0), (-120, 300)]),
        ]),
    "braco": dict(
        kicker="TRUQUE RÁPIDO", title="Nó de gravata\nno braço", step_dur=2.4,
        steps=[
            ("Pendure no antebraço:\nponta larga mais longa", B1, [(180, 380), (180, 120), (150, -100)]),
            ("Cruze a ponta larga\npor cima da fina", B2, [(120, 280), (-60, 330), (-230, 260)]),
            ("Dê uma volta\npor trás do braço", B3, [(-250, 60), (-250, -250), (100, -270), (250, 0), (220, 200)]),
            ("Cruze pela frente\nmais uma vez", B4, [(220, 160), (0, 170), (-230, 200)]),
            ("Passe por dentro\ndo laço e desça", B5, [(-250, 0), (-120, -80), (60, 40), (80, 300)]),
            ("Tire do braço, vista\npela cabeça e ajuste", B6, [(150, 350), (160, 100), (120, -160)]),
        ]),
}
S = SCRIPTS[MODE]
INTRO, OUTRO = 2.6, 2.8
NST = len(S["steps"]); SD = S["step_dur"]
DUR = INTRO + NST * SD + OUTRO
if "--dur" in sys.argv: print(f"{DUR:.2f}"); sys.exit()

def ctext(d, y, t, f, fill, spacing=12):
    d.multiline_text((W / 2, y), t, font=f, fill=fill, anchor="ma", align="center", spacing=spacing)

def spaced(d, cy, t, f, fill, sp):
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, cy), c, font=f, fill=fill); x += d.textlength(c, font=f) + sp

LOGO_SRC = Image.open(__import__("os").path.join(__import__("os").path.dirname(__file__), "..", "assets", "flor_de_lotus", "logo_alpha.png")).convert("RGBA")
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
            m = Image.new("L", lg.size, 0); x = int(lg.width * max(0, wipe))
            ImageDraw.Draw(m).rectangle((0, 0, x, lg.height), fill=255)
            m = m.filter(ImageFilter.GaussianBlur(18))
            from PIL import ImageChops
            al = ImageChops.multiply(al, m)
        lg.putalpha(al)
    L.alpha_composite(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)))

def brand_header(d, a=255):
    pass

def with_alpha(layer, a):
    if a >= 1: return layer
    al = layer.getchannel("A").point(lambda v: int(v * a)); layer.putalpha(al); return layer

def frame(t):
    im = BG.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); floating_petals(ImageDraw.Draw(ov), t)
    im = Image.alpha_composite(im, ov)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if t < INTRO:
        k = t / INTRO
        put_logo(L, 940, W / 2, 830, ease(t / 0.5), ease((t - 0.1) / 1.3) * 1.15)
        a2 = int(255 * ease((t - 1.0) / 0.6)); dy = 40 * (1 - ease((t - 1.0) / 0.6))
        spaced(d, 1050 + dy, S["kicker"], font(SANSB, 30), PINK_D + (a2,), 8)
        ctext(d, 1100 + dy, S["title"], font(SERIF, 86), INK + (a2,), 16)
        out = 1 - ease((t - INTRO + 0.35) / 0.35)
        im = Image.alpha_composite(im, with_alpha(L, out))
    elif t < INTRO + NST * SD:
        ts = t - INTRO; i = int(ts // SD); lt = ts - i * SD
        text, fn, path = S["steps"][i]
        put_logo(L, 420, W / 2, 175)
        # badge + texto
        kb = back(lt / 0.45); r = 56 * kb
        if r > 1:
            d.ellipse((W / 2 - r, 300 - r, W / 2 + r, 300 + r), fill=PINK_D)
            d.text((W / 2, 300), str(i + 1), font=font(SANSB, int(max(8, 60 * kb))), fill=BG2, anchor="mm")
        at = ease((lt - 0.15) / 0.4); dy = 30 * (1 - at)
        ctext(d, 390 + dy, text, font(SERIF, 58), INK + (int(255 * at),), 14)
        # cartão do diagrama
        ck = back((lt - 0.05) / 0.55)
        card = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((70, 560, W - 70, 1660), radius=60, fill=(252, 244, 242, 255), outline=PINK + (255,), width=4)
        fn(cd)
        arrow(cd, path, ease((lt - 0.7) / 1.1))
        if ck < 1:
            s = max(0.01, 0.85 + 0.15 * ck)
            sc = card.resize((int(W * s), int(H * s)), Image.BILINEAR)
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0)); card.paste(sc, (int(W * (1 - s) / 2), int(1110 - 1110 * s)))
            card = with_alpha(card, min(1, max(0, ck)))
        im = Image.alpha_composite(im, card)
        # progresso
        for j in range(NST):
            x = W / 2 + (j - (NST - 1) / 2) * 50; on = j <= i
            rr = 11 if j == i else 8
            d.ellipse((x - rr, 1745 - rr, x + rr, 1745 + rr), fill=(PINK_D if on else PINK_L) + (255,))
        # transição de saída do passo
        fade = 1 - ease((lt - SD + 0.25) / 0.25) if i == NST - 1 else 1
        im = Image.alpha_composite(im, with_alpha(L, fade))
    else:
        lt = t - INTRO - NST * SD
        put_logo(L, int(880 + 60 * ease(lt / 2.5)), W / 2, 860, ease(lt / 0.6), ease(lt / 1.2) * 1.15)
        a2 = int(255 * ease((lt - 0.9) / 0.6)); dy = 40 * (1 - ease((lt - 0.9) / 0.6))
        ctext(d, 1060 + dy, "Pronto! Elegante\nem poucos minutos.", font(SERIF, 64), INK + (a2,), 14)
        a3 = int(255 * ease((lt - 1.4) / 0.6))
        pw, ph = 560, 96; y0 = 1290
        d.rounded_rectangle((W / 2 - pw / 2, y0, W / 2 + pw / 2, y0 + ph), radius=48, fill=PINK_D + (a3,))
        d.text((W / 2, y0 + ph / 2), "Salve e compartilhe", font=font(SANSSB, 40), fill=BG2 + (a3,), anchor="mm")
        im = Image.alpha_composite(im, L)
    return im.convert("RGB")

if "--preview" in sys.argv:
    out = sys.argv[sys.argv.index("--preview") + 1]
    times = [1.2, 2.4] + [INTRO + i * SD + SD * 0.9 for i in range(NST)] + [DUR - 0.2]
    for k, tt in enumerate(times): frame(tt).save(f"{out}/{MODE}_{k:02d}.png")
else:
    o = sys.stdout.buffer
    for n in range(int(round(DUR * FPS))): o.write(frame(n / FPS).tobytes())
