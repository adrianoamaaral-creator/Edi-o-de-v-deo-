"""Vídeo "5 curiosidades sobre tus labios" — cores da marca (creme/bege/rosa/preto), sincronizado com a narração.
Uso: curiosidades.py FONTS_DIR ASSETS_DIR - [PREVIEW_DIR]  (sem preview: frames RGB24 1080x1920@30 em stdout)
Env: PREV_TS=..., SFX_OUT=arquivo.json"""
import sys, os, math, random, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, AD = sys.argv[1], sys.argv[2]; PREVIEW = sys.argv[4] if len(sys.argv) > 4 else None
W, H, FPS = 1080, 1920, 30
BG = (248, 243, 237); INK = (22, 18, 19); GRAY = (118, 106, 102); ROSE = (214, 120, 146); ROSE_D = (176, 72, 104)
ROSE_L = (246, 214, 222); BEIGE = (236, 225, 212); EDGE = (224, 210, 197); WHITE = (255, 255, 255)

# ---------- tempos (segundos da narração) ----------
DUR = 66.6
SC = [0.0, 5.6, 15.85, 25.8, 36.1, 46.85, 60.8, DUR]
CUES = {  # (cena, [(t_absoluto, frase)])
 1: [(7.2, "Casi no tienen glándulas de grasa ni de sudor."), (11.45, "No se protegen solos: por eso se resecan tan rápido.")],
 2: [(17.35, "Su piel es mucho más fina que la del rostro."), (20.6, "Los vasos sanguíneos se transparentan… y por eso son rojos.")],
 3: [(26.55, "La huella del labio es única,"), (29.45, "como tus huellas dactilares: nadie más tiene el mismo dibujo.")],
 4: [(37.25, "Es una de las zonas más sensibles del cuerpo,"), (40.75, "llena de terminaciones nerviosas. Por eso un beso se siente tanto.")],
 5: [(48.2, "Desde los 25 años, el colágeno empieza a bajar."), (53.1, "Los labios pierden volumen e hidratación…"), (57.0, "La buena noticia: se puede estimular.")],
}
TITLES = {1: "Casi no tienen\nglándulas", 2: "Su piel es\nmás fina", 3: "Tu huella labial\nes única", 4: "Súper\nsensibles", 5: "El colágeno\nbaja con los años"}
EV = {1: dict(a=7.5, b=10.0, c=13.2), 2: dict(a=17.4, b=20.7, c=23.35), 3: dict(a=26.6, b=29.5, c=32.4), 4: dict(a=37.3, b=40.8, c=43.7), 5: dict(a=48.2, b=53.1, c=58.5)}

def F(n, s): return ImageFont.truetype(f"{FD}/{n}", s)
PB = lambda s: F("Poppins-Bold.ttf", s); PS = lambda s: F("Poppins-SemiBold.ttf", s); PM = lambda s: F("Poppins-Medium.ttf", s)
MONO = lambda s: F("SpaceMono-Bold.ttf", s)
def SER(s):
    f = F("PlayfairDisplay-Italic%5Bwght%5D.ttf", s); f.set_variation_by_axes([600]); return f
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x): x = min(max(x, 0), 1); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def alpha(im, k):
    if k <= 0: return None
    if k >= 0.999: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * k))); return im
def text_img(t, font, fill, track=0, align="center", spacing=10):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    if "\n" in t or not track:
        bb = d.multiline_textbbox((0, 0), t, font=font, spacing=spacing, align=align)
        bb = [int(math.floor(bb[0])), int(math.floor(bb[1])), int(math.ceil(bb[2])), int(math.ceil(bb[3]))]
        im = Image.new("RGBA", (bb[2] - bb[0] + 16, bb[3] - bb[1] + 16), (0, 0, 0, 0))
        ImageDraw.Draw(im).multiline_text((8 - bb[0], 8 - bb[1]), t, font=font, fill=fill + (255,), spacing=spacing, align=align); return im
    w = int(sum(d.textlength(c, font=font) + track for c in t)) + 8; asc, de = font.getmetrics()
    im = Image.new("RGBA", (w, asc + de + 8), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = 4
    for c in t: dd.text((x, 4), c, font=font, fill=fill + (255,)); x += d.textlength(c, font=font) + track
    return im
def gradient(im, top=(234, 152, 176), bot=ROSE_D):
    m = im.getchannel("A"); w, h = m.size; g = Image.new("RGBA", (1, h))
    for y in range(h): k = y / max(h - 1, 1); g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)) + (255,))
    g = g.resize((w, h)); g.putalpha(m); return g
def glow(im, color=(240, 190, 204), r=24, s=0.7, pad=None):
    pad = pad or r * 3; big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(im, (pad, pad))
    a = big.getchannel("A").filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * s)))
    g = Image.new("RGBA", big.size, color + (0,)); g.putalpha(a); out = Image.new("RGBA", big.size, (0, 0, 0, 0)); out.alpha_composite(g); out.alpha_composite(big); return out
def put(fr, im, cx, cy, k=1.0, sc=1.0):
    if im is None or k <= 0: return
    if abs(sc - 1) > 0.002: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    im = alpha(im, k)
    if im is not None: fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def kicker(t, color=(92, 80, 78)):
    tx = text_img(t.upper(), MONO(26), color, track=6); im = Image.new("RGBA", (tx.width + 34, tx.height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); cy = tx.height // 2 + 1; d.ellipse((4, cy - 7, 18, cy + 7), fill=ROSE + (255,)); im.alpha_composite(tx, (30, 0)); return im
def card(im_inner, padx=60, pady=34, fill=(255, 253, 250)):
    w, h = im_inner.width + 2 * padx, im_inner.height + 2 * pady; c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=34, fill=fill + (250,), outline=EDGE + (255,), width=2); c.alpha_composite(im_inner, (padx, pady))
    return glow(c, (205, 180, 165), 18, 0.35, pad=30)
def pill(t, fill, txtc, border=None, font=None, icon=None):
    tx = text_img(t, font or PS(40), txtc); extra = 50 if icon else 0
    w, h = tx.width + 70 + extra, tx.height + 26; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fill + (255,), outline=(border + (255,)) if border else None, width=3)
    if icon == "x":
        cx, cy = 48, h // 2; d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=ROSE + (255,))
        d.line((cx - 8, cy - 8, cx + 8, cy + 8), fill=WHITE + (255,), width=5); d.line((cx - 8, cy + 8, cx + 8, cy - 8), fill=WHITE + (255,), width=5)
    im.alpha_composite(tx, (35 + extra, (h - tx.height) // 2)); return im

def make_bg():
    im = Image.new("RGB", (W, H), BG); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 560, 560, W / 2 + 560, 1600), fill=95)
    im = Image.composite(Image.new("RGB", (W, H), (238, 224, 210)), im, g.filter(ImageFilter.GaussianBlur(220))).convert("RGBA")
    d = ImageDraw.Draw(im); rnd = random.Random(3)
    for _ in range(70):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = rnd.choice([1.5, 2, 2.5]); d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.choice([(228, 170, 186), (214, 196, 176)]) + (140,))
    return im
BGI = make_bg()

# ---------- desenho com revelação progressiva (traço à mão) ----------
SS = 2
def poly_len(p): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:]))
def partial(p, k):
    if k >= 1: return p
    L = poly_len(p) * k; out = [p[0]]; acc = 0
    for a, b in zip(p, p[1:]):
        s = math.hypot(b[0] - a[0], b[1] - a[1])
        if acc + s >= L:
            r = (L - acc) / s if s else 0; out.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)); break
        out.append(b); acc += s
    return out
def catmull(pts, n=18, closed=False):
    out = []; L = len(pts); rng = range(L) if closed else range(L - 1)
    for i in rng:
        p0 = pts[(i - 1) % L] if closed else pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[(i + 1) % L]; p3 = pts[(i + 2) % L] if closed else pts[min(i + 2, L - 1)]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[0] if closed else pts[-1]); return out
def lips_paths(cx, cy, s):
    a, h = 190 * s, 92 * s
    up = catmull([(-a, 0), (-a * .6, -h * .45), (-a * .28, -h * .82), (0, -h * .5), (a * .28, -h * .82), (a * .6, -h * .45), (a, 0)])
    lo = catmull([(a, 0), (a * .6, h * .58), (0, h * .88), (-a * .6, h * .58), (-a, 0)])
    mid = catmull([(-a * .95, 0), (-a * .5, h * .1), (0, h * .16), (a * .5, h * .1), (a * .95, 0)])
    T = lambda p: [(cx + x, cy + y) for x, y in p]
    return T(up), T(lo), T(mid), T(up[:-1] + lo[1:])
class Canvas:
    def __init__(s, w, h): s.w, s.h = w, h; s.im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def line(s, p, k, col=INK, w=6):
        q = partial(p, k)
        if len(q) > 1:
            s.d.line([(x * SS, y * SS) for x, y in q], fill=col + (255,), width=w * SS, joint="curve")
            for x, y in (q[0], q[-1]): r = w * SS / 2; s.d.ellipse((x * SS - r, y * SS - r, x * SS + r, y * SS + r), fill=col + (255,))
    def poly(s, p, col, a=1.0):
        if a <= 0: return
        L = Image.new("RGBA", s.im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).polygon([(x * SS, y * SS) for x, y in p], fill=col + (int(255 * a),)); s.im.alpha_composite(L)
    def blob(s, cx, cy, r, col, a=1.0, seed=1):
        rnd = random.Random(seed); ph = [rnd.uniform(0, 6.3) for _ in range(3)]
        p = [(cx + r * (1 + .07 * math.sin(3 * t + ph[0]) + .05 * math.sin(5 * t + ph[1])) * math.cos(t), cy + r * (1 + .07 * math.sin(3 * t + ph[0]) + .05 * math.sin(5 * t + ph[2])) * math.sin(t)) for t in [i / 90 * 6.283 for i in range(91)]]
        s.poly(p, col, a)
    def out(s): return s.im.resize((s.w, s.h), Image.LANCZOS)
VW, VH = 900, 620   # área da ilustração

def vis1(lt_abs):  # glândulas: pills "grasa"/"sudor" riscadas + lábios ressecados
    e = EV[1]; c = Canvas(VW, VH); k = ease((lt_abs - SC[1] - 0.3) / 0.8)
    c.blob(450, 330, 270 * (0.85 + 0.15 * k), ROSE_L, k, 11)
    up, lo, mid, full = lips_paths(450, 330, 1.0)
    c.poly(full, (236, 170, 186), ease((lt_abs - SC[1] - 0.8) / 0.6))
    for p in (up, lo, mid): c.line(p, ease((lt_abs - SC[1] - 0.5) / 1.2))
    dk = ease((lt_abs - e["c"]) / 1.0)   # rachaduras = ressecamento
    for x0 in (-110, -40, 30, 100):
        c.line([(450 + x0, 300 + 40), (450 + x0 + 8, 300 + 62), (450 + x0 - 4, 300 + 84)], dk, ROSE_D, 4)
        c.line([(450 + x0 + 20, 300 - 18), (450 + x0 + 26, 300 - 38)], dk, ROSE_D, 4)
    return c.out()
def vis2(lt_abs):  # camadas de pele: rosto (grossa) x lábios (fina) + vasos
    e = EV[2]; c = Canvas(VW, VH); k = ease((lt_abs - e["a"]) / 0.9)
    def stack(x, n, lab):
        for i in range(n):
            y = 420 - i * 46; c.d.rounded_rectangle(((x - 150) * SS, (y - 36) * SS, (x - 150 + 300 * k) * SS, y * SS), radius=12 * SS, fill=(BEIGE if i % 2 else (226, 206, 188)) + (255,))
    stack(230, 6, "Rostro"); stack(670, 2, "Labios")
    vk = ease((lt_abs - e["b"]) / 1.2)
    for j in range(4):
        y = 452 + j * 10; p = [(530 + i * 14, y + 6 * math.sin(i * 0.9 + j)) for i in range(21)]
        c.line(p, vk, (206, 66, 90), 4)
    rk = ease((lt_abs - e["c"]) / 0.8)
    if rk > 0: c.d.rounded_rectangle((520 * SS, 338 * SS, 820 * SS, 420 * SS), radius=12 * SS, fill=(232, 120, 140, int(170 * rk)))
    im = c.out(); d = ImageDraw.Draw(im)
    d.text((230, 520), "Rostro", font=PS(40), fill=INK + (int(255 * k),), anchor="mm"); d.text((670, 520), "Labios", font=PS(40), fill=ROSE_D + (int(255 * k),), anchor="mm")
    return im
def vis3(lt_abs):  # huella labial: lábios com sulcos + impressão digital
    e = EV[3]; c = Canvas(VW, VH); k = ease((lt_abs - SC[3] - 0.3) / 0.8)
    lx = 450 - 210 * ease((lt_abs - e["b"]) / 0.8)
    c.blob(lx, 300, 240, ROSE_L, k, 31)
    up, lo, mid, full = lips_paths(lx, 300, 0.95)
    c.poly(full, (236, 170, 186), k)
    gk = ease((lt_abs - e["a"]) / 1.6)
    for i in range(-7, 8):
        x = lx + i * 22; c.line([(x, 300 - 62 + abs(i) * 4), (x + 4, 300 - 20), (x - 2, 300 + 20), (x + 3, 300 + 66 - abs(i) * 4)], gk, ROSE_D, 3)
    for p in (up, lo, mid): c.line(p, k)
    fk = ease((lt_abs - e["b"]) / 1.4)
    if fk > 0:
        fx = 690; c.blob(fx, 300, 170, BEIGE, fk, 32)
        for r in range(1, 8):
            p = [(fx + r * 15 * math.cos(t), 300 + r * 19 * math.sin(t)) for t in [math.pi * (0.15 + 1.7 * i / 40) for i in range(41)]]
            c.line(p, fk, INK, 4)
        c.d.text(((lx + fx) / 2 * SS, 300 * SS), "=", font=PB(70 * SS), fill=INK + (int(255 * fk),), anchor="mm")
    return c.out()
def vis4(lt_abs):  # sensibilidade: rede de terminações nervosas + coração
    e = EV[4]; c = Canvas(VW, VH); k = ease((lt_abs - SC[4] - 0.3) / 0.8)
    c.blob(450, 320, 270, ROSE_L, k, 41)
    up, lo, mid, full = lips_paths(450, 320, 0.95); c.poly(full, (236, 170, 186), k)
    for p in (up, lo, mid): c.line(p, k)
    nk = ease((lt_abs - e["b"]) / 1.6); rnd = random.Random(4)
    for j in range(14):
        ang = j / 14 * 2 * math.pi; r0, r1 = 200, 290
        p = [(450 + (r0 + (r1 - r0) * i / 6) * math.cos(ang + 0.12 * math.sin(i)), 320 + (r0 * .62 + (r1 - r0) * .62 * i / 6) * math.sin(ang + 0.12 * math.sin(i))) for i in range(7)]
        c.line(p, nk, ROSE_D, 3)
        if nk >= 1: x, y = p[-1]; c.d.ellipse(((x - 7) * SS, (y - 7) * SS, (x + 7) * SS, (y + 7) * SS), fill=ROSE + (255,))
    hk = (lt_abs - e["c"]) / 0.5
    if hk > 0:
        sc = (0.6 + 0.4 * back(hk)) * (1 + 0.06 * math.sin(max(lt_abs - e["c"] - 0.5, 0) * 7))
        hp = [(760 + 16 * math.sin(t) ** 3 * 4.2 * sc, 110 - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 4.2 * sc) for t in [i / 80 * 6.283 for i in range(81)]]
        c.poly(hp, ROSE, ease(hk))
    return c.out()
def vis5(lt_abs):  # gráfico: colágeno x idade + seta "se puede estimular"
    e = EV[5]; c = Canvas(VW, VH); k = ease((lt_abs - SC[5] - 0.2) / 0.8)
    c.line([(90, 80), (90, 520), (860, 520)], k, INK, 5)
    ak = ease((lt_abs - e["a"]) / 2.4); pts = []
    for i in range(61):
        x = 90 + i * 12.5; age = 15 + i * (55 / 60); y = 140 if age < 25 else 140 + (age - 25) * 8.2
        pts.append((x, y))
    c.line(pts, ak, ROSE_D, 7)
    xm = 90 + (25 - 15) / 55 * 750
    c.line([(xm, 120), (xm, 520)], ease((lt_abs - e["a"] - 0.4) / 0.6), (190, 170, 160), 3)
    sk = ease((lt_abs - e["c"]) / 0.9)
    if sk > 0:
        p = catmull([(560, 440), (640, 390), (720, 290), (800, 200)]); c.line(p, sk, ROSE, 10)
        if sk > 0.95: c.poly([(800 - 26, 200 + 22), (812, 182), (800 + 28, 214)], ROSE)
    im = c.out(); d = ImageDraw.Draw(im)
    d.text((xm, 560), "25 años", font=PS(34), fill=INK + (int(255 * ease((lt_abs - e["a"]) / 0.6)),), anchor="mm")
    d.text((100, 60), "colágeno", font=PM(30), fill=GRAY + (int(255 * k),), anchor="lm"); d.text((850, 560), "edad", font=PM(30), fill=GRAY + (int(255 * k),), anchor="rm")
    return im
VIS = {1: vis1, 2: vis2, 3: vis3, 4: vis4, 5: vis5}

# ---------- elementos prontos ----------
NUM = {i: glow(gradient(text_img(f"0{i}", PB(230), (0, 0, 0))), (240, 190, 204), 30, 0.7) for i in range(1, 6)}
TIT = {i: text_img(TITLES[i], PB(64), INK, spacing=4) for i in range(1, 6)}
K_CUR = kicker("Curiosidad")
def wrap(s, n):
    words = s.split(); lines = [""]
    for w in words:
        if len(lines[-1]) + len(w) + 1 > n: lines.append(w)
        else: lines[-1] = (lines[-1] + " " + w).strip()
    return "\n".join(lines)
CUE_IM = {i: [(t, text_img(wrap(s, 30), SER(46), INK, spacing=8)) for t, s in CUES[i]] for i in CUES}
I_K = kicker("¿Sabías esto?"); I_BIG = glow(gradient(text_img("5 curiosidades", PB(120), (0, 0, 0))), (240, 190, 204), 30, 0.7)
I_SER = text_img("sobre tus labios", SER(84), INK); I_SUB = text_img("que casi nadie conoce", PM(42), GRAY)
m = Image.open(f"{AD}/logo_bblips_mask.png").getchannel("A"); lw = 460; m = m.resize((lw, int(m.height * lw / m.width)), Image.LANCZOS)
LOGO = Image.new("RGBA", m.size, INK + (255,)); LOGO.putalpha(m)
def bookmark():
    im = Image.new("RGBA", (130, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(15, 10), (115, 10), (115, 150), (65, 112), (15, 150)], fill=ROSE + (255,)); return glow(im, (240, 190, 204), 18, 0.7)
E_BM = bookmark(); E_T1 = text_img("Guarda este vídeo", PB(76), INK); E_P = pill("Reserva tu cita", INK, BG, font=PB(46))

def dots(fr, cur):
    d = ImageDraw.Draw(fr)
    for i in range(1, 6):
        x = W / 2 + (i - 3) * 46; r = 11 if i == cur else 7
        d.ellipse((x - r, 1800 - r, x + r, 1800 + r), fill=(ROSE if i == cur else (EDGE if i > cur else (214, 170, 182))) + (255,))

def scene_intro(fr, t):
    put(fr, I_K, W / 2, 640, ease((t - 0.15) / 0.4))
    p = (t - 1.6) / 0.45; put(fr, I_BIG, W / 2, 820, ease(p), 1.15 - 0.15 * back(p))
    put(fr, I_SER, W / 2, 990, ease((t - 2.6) / 0.4)); put(fr, I_SUB, W / 2, 1090, ease((t - 3.6) / 0.4))
    c = Canvas(VW, 380); k = ease((t - 1.0) / 1.2); up, lo, mid, full = lips_paths(450, 200, 0.8)
    c.poly(full, (236, 170, 186), ease((t - 1.8) / 0.6))
    for pth in (up, lo, mid): c.line(pth, k)
    put(fr, c.out(), W / 2, 1420)
def scene_cur(fr, t, i):
    s0 = SC[i]; lt = t - s0
    put(fr, K_CUR, W / 2, 250, ease(lt / 0.4))
    p = (lt - 0.1) / 0.45; put(fr, NUM[i], W / 2, 430, ease(p), 1.2 - 0.2 * back(p))
    put(fr, TIT[i], W / 2, 650, ease((lt - 0.5) / 0.45))
    put(fr, VIS[i](t), W / 2, 1060)
    cues = CUE_IM[i]
    for j, (tc, im) in enumerate(cues):
        nxt = cues[j + 1][0] if j + 1 < len(cues) else 1e9
        if t < tc - 0.05 or t > nxt + 0.3: continue
        k = ease((t - tc) / 0.35) * (1 - ease((t - nxt) / 0.3)); put(fr, card(im), W / 2, 1540 + (1 - ease((t - tc) / 0.35)) * 20, k)
    dots(fr, i)
def scene_end(fr, t):
    lt = t - SC[6]
    p = (lt - 0.2) / 0.4; put(fr, E_BM, W / 2, 470, ease(p), 0.7 + 0.3 * back(p))
    put(fr, E_T1, W / 2, 640, ease((lt - 0.3) / 0.4))
    put(fr, LOGO, W / 2, 960, ease((lt - 1.2) / 0.5))
    p = (lt - 1.8) / 0.4; put(fr, E_P, W / 2, 1250, ease(p), (0.8 + 0.2 * back(p)) * (1 + 0.02 * math.sin(max(lt - 2.2, 0) * 4)))
    put(fr, text_img("Bruna Borges · especialista en labios", SER(44), INK), W / 2, 1370, ease((lt - 2.3) / 0.4))

def render(t):
    fr = BGI.copy(); i = max(k for k in range(len(SC) - 1) if SC[k] <= t)
    if i == 0: scene_intro(fr, t)
    elif i <= 5: scene_cur(fr, t, i)
    else: scene_end(fr, t)
    return fr, i

SFX = [[0.0, "pop"], [1.6, "whoosh"]]
for i in range(1, 7): SFX.append([SC[i], "whoosh"])
for i in range(1, 6):
    SFX.append([SC[i] + 0.1, "pop"])
    for t, _ in CUES[i]: SFX.append([t, "pop2"])
SFX += [[SC[6] + 0.2, "pop"], [SC[6] + 1.8, "pop2"]]
if os.environ.get("SFX_OUT"): json.dump(sorted(SFX), open(os.environ["SFX_OUT"], "w"))

XF = 0.3; out = sys.stdout.buffer; prev_frame = {}
prev = [float(x) for x in os.environ.get("PREV_TS", "3,9,14,19,24.5,30.5,34,42,45,51,59,63").split(",")] if PREVIEW else None
for n in range(int(round(DUR * FPS))):
    t = n / FPS
    if PREVIEW and not any(abs(t - pt) < 0.5 / FPS for pt in prev): continue
    fr, i = render(t)
    if i > 0 and t - SC[i] < XF:
        pf, _ = render(SC[i] - 0.001); fr = Image.blend(pf, fr, ease((t - SC[i]) / XF))
    if n < 6: fr = Image.blend(Image.new("RGBA", (W, H), BG + (255,)), fr, n / 6)
    if PREVIEW: fr.convert("RGB").save(f"{PREVIEW}/q{t:05.2f}.png")
    else: out.write(fr.convert("RGB").tobytes())
