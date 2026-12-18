"""Listas animadas nas cores da marca (sem narração): STORY=errores | rutina | cita.
Uso: dicas_labios.py FONTS_DIR ASSETS_DIR - [PREVIEW_DIR]  (sem preview: frames RGB24 1080x1920@30 em stdout)
Env: PREV_TS=..., SFX_OUT=arquivo.json, DUR_ONLY=1, COVER=arquivo.jpg (salva a capa e sai)"""
import sys, os, math, random, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, AD = sys.argv[1], sys.argv[2]; PREVIEW = sys.argv[4] if len(sys.argv) > 4 else None
W, H, FPS = 1080, 1920, 30
BG = (248, 243, 237); INK = (22, 18, 19); GRAY = (118, 106, 102); ROSE = (214, 120, 146); ROSE_D = (176, 72, 104)
ROSE_L = (246, 214, 222); BEIGE = (236, 225, 212); EDGE = (224, 210, 197); WHITE = (255, 255, 255)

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

# ======================= helpers de ilustração =======================
def lips(c, k, cx=450, cy=270, s=0.72, fill=(236, 170, 186)):
    up, lo, mid, full = lips_paths(cx, cy, s); c.poly(full, fill, k)
    for p in (up, lo, mid): c.line(p, k)
    return up, lo
def check(c, k, x, y, s=1.0, col=ROSE_D): c.line([(x, y), (x + 40 * s, y + 40 * s), (x + 120 * s, y - 60 * s)], k, col, int(14 * s))
def sparkle(c, k, x, y, r=26, col=ROSE_D):
    c.line([(x - r, y), (x + r, y)], k, col, 5); c.line([(x, y - r), (x, y + r)], k, col, 5)
def sun(c, k, cx, cy, r=62):
    ring = [(cx + r * math.cos(u), cy + r * math.sin(u)) for u in [i / 60 * 6.283 for i in range(61)]]
    c.poly(ring, (245, 214, 170), k); c.line(ring, k, INK, 5)
    for j in range(10):
        u = j / 10 * 6.283; c.line([(cx + (r + 22) * math.cos(u), cy + (r + 22) * math.sin(u)), (cx + (r + 52) * math.cos(u), cy + (r + 52) * math.sin(u))], k, INK, 5)
def drop(c, k, x, y, s=1.0, col=(160, 200, 225)):
    p = catmull([(x, y - 60 * s), (x + 36 * s, y + 6 * s), (x + 30 * s, y + 34 * s), (x, y + 50 * s), (x - 30 * s, y + 34 * s), (x - 36 * s, y + 6 * s)], closed=True)
    c.poly(p, col, k * 0.9); c.line(p, k, INK, 5)
def pen(c, cx, cy, k, s=1.0, ang=-35):
    a = math.radians(ang); R = lambda pts: [(cx + s * (x * math.cos(a) - y * math.sin(a)), cy + s * (x * math.sin(a) + y * math.cos(a))) for x, y in pts]
    c.poly(R([(-150, -28), (80, -28), (80, 28), (-150, 28)]), ROSE, k); c.poly(R([(-150, -28), (-95, -28), (-95, 28), (-150, 28)]), ROSE_D, k)
    for p in (R([(-150, -28), (80, -28), (120, -16), (150, -6), (150, 6), (120, 16), (80, 28), (-150, 28), (-150, -28)]), R([(80, -28), (80, 28)])): c.line(p, k, INK, 5)
def base(t, seed, col=ROSE_L):
    c = Canvas(VW, 520); c.blob(450, 260, 230, col, ease(t / 0.8), seed); return c, ease(t / 0.8), ease(t / 1.1)

# errores
def e1(t):   # morder/lamer: lábios + gota de saliva
    c, k, kl = base(t, 91); lips(c, k, cy=250); drop(c, ease((t - 0.6) / 0.6), 470, 380, 0.7); return c.out()
def e2(t):   # sol sem proteção: sol sobre os lábios
    c, k, kl = base(t, 92); lips(c, k, cx=400, cy=320, s=0.62); sun(c, ease((t - 0.3) / 0.8), 620, 150, 50); return c.out()
def e3(t):   # exfoliar todos os dias: calendário com 7 dias marcados
    c, k, kl = base(t, 93); x0, y0, cw = 450 - 3.5 * 78, 160, 78
    c.poly([(x0 - 14, y0 - 70), (x0 + 7 * cw + 14, y0 - 70), (x0 + 7 * cw + 14, y0 + 2 * cw + 20), (x0 - 14, y0 + 2 * cw + 20)], (255, 252, 250), k)
    c.line([(x0 - 14, y0 - 70), (x0 + 7 * cw + 14, y0 - 70), (x0 + 7 * cw + 14, y0 + 2 * cw + 20), (x0 - 14, y0 + 2 * cw + 20), (x0 - 14, y0 - 70)], kl, INK, 5)
    c.poly([(x0 - 14, y0 - 70), (x0 + 7 * cw + 14, y0 - 70), (x0 + 7 * cw + 14, y0 - 20), (x0 - 14, y0 - 20)], ROSE, k)
    for j in range(7):
        jk = ease((t - 0.6 - j * 0.12) / 0.35); x = x0 + j * cw + cw / 2
        c.line([(x - 18, y0 + 40), (x + 18, y0 + 76)], jk, ROSE_D, 8); c.line([(x + 18, y0 + 40), (x - 18, y0 + 76)], jk, ROSE_D, 8)
    return c.out()
# rutina
def r1(t):   # exfoliar: pote com grânulos
    c, k, kl = base(t, 94)
    c.poly([(360, 200), (540, 200), (530, 380), (370, 380)], (250, 240, 232), k); c.line([(360, 200), (540, 200), (530, 380), (370, 380), (360, 200)], kl, INK, 6)
    c.poly([(350, 160), (550, 160), (550, 200), (350, 200)], ROSE, k); c.line([(350, 160), (550, 160), (550, 200), (350, 200), (350, 160)], kl, INK, 6)
    rnd = random.Random(5)
    for j in range(16):
        x, y = rnd.uniform(390, 510), rnd.uniform(230, 360); gk = ease((t - 0.5 - j * 0.04) / 0.3); c.poly([(x - 6, y), (x, y - 6), (x + 6, y), (x, y + 6)], ROSE_D, gk)
    for x, y in ((620, 170), (290, 330)): sparkle(c, ease((t - 1.0) / 0.5), x, y)
    return c.out()
def r2(t):   # hidratar: bálsamo + gota
    c, k, kl = base(t, 95); S = SS; cx, cy = 400, 270
    c.d.rounded_rectangle(((cx - 45) * S, (cy - 120) * S, (cx + 45) * S, (cy + 120) * S), radius=30 * S, fill=(250, 232, 236, int(255 * k)), outline=INK + (int(255 * k),), width=5 * S)
    c.d.rounded_rectangle(((cx - 28) * S, (cy + 5) * S, (cx + 28) * S, (cy + 100) * S), radius=16 * S, fill=ROSE + (int(255 * k),))
    c.d.rounded_rectangle(((cx - 28) * S, (cy - 100) * S, (cx + 28) * S, (cy - 34) * S), radius=14 * S, fill=(236, 190, 200, int(255 * k)))
    drop(c, ease((t - 0.6) / 0.6), 560, 270, 1.2); return c.out()
def r3(t):   # proteger do sol
    c, k, kl = base(t, 96); lips(c, k, cx=400, cy=330, s=0.6); sun(c, ease((t - 0.3) / 0.8), 620, 150, 46); check(c, ease((t - 1.0) / 0.5), 560, 360, 0.9); return c.out()
def r4(t):   # beber água: copo
    c, k, kl = base(t, 97); lvl = 300 - 110 * ease((t - 0.4) / 1.0)
    c.poly([(380 + (lvl - 140) * 0.18, lvl), (520 - (lvl - 140) * 0.18, lvl), (505, 400), (395, 400)], (170, 208, 230), k)
    c.line([(365, 140), (535, 140), (505, 400), (395, 400), (365, 140)], kl, INK, 6); drop(c, ease((t - 1.0) / 0.5), 620, 200, 0.8); return c.out()
# cita
def c1(t):   # valoração: balão de conversa
    c, k, kl = base(t, 98); b = [(300, 150), (600, 150), (600, 330), (420, 330), (360, 390), (370, 330), (300, 330), (300, 150)]
    c.poly(b[:-1], (255, 252, 250), k); c.line(b, kl, INK, 6)
    for j, x in enumerate((390, 450, 510)):
        dk = ease((t - 0.7 - j * 0.15) / 0.3); c.poly([(x + 14 * math.cos(u), 240 + 14 * math.sin(u)) for u in [i / 24 * 6.283 for i in range(25)]], ROSE_D, dk)
    return c.out()
def c2(t):   # desenho: lábios com pontos marcados
    c, k, kl = base(t, 99); up, lo = lips(c, k, s=0.8, fill=(242, 196, 206))
    for j, p in enumerate(up[6::12] + lo[6::12]):
        dk = ease((t - 0.6 - j * 0.07) / 0.25); c.poly([(p[0] + 7 * math.cos(u), p[1] + 7 * math.sin(u)) for u in [i / 16 * 6.283 for i in range(17)]], ROSE_D, dk)
    return c.out()
def c3(t):   # aplicação: caneta sobre os lábios
    c, k, kl = base(t, 100); lips(c, k, cy=330, s=0.68); pk = ease((t - 0.3) / 0.7); dy = 12 * math.sin(max(t - 1.0, 0) * 6) if t > 1.0 else 0
    pen(c, 560, 170 + dy - (1 - pk) * 40, pk, 0.85, ang=130); return c.out()
def c4(t):   # resultado: lábios + brilhos
    c, k, kl = base(t, 101); lips(c, k, s=0.8)
    for j, (x, y) in enumerate(((270, 150), (640, 170), (600, 390))): sparkle(c, ease((t - 0.7 - j * 0.15) / 0.4), x, y, 24)
    return c.out()
def c5(t):   # cuidados: lista com checks
    c, k, kl = base(t, 102); box = [(320, 110), (580, 110), (580, 420), (320, 420), (320, 110)]; c.poly(box[:-1], (255, 252, 250), k); c.line(box, kl, INK, 6)
    for j in range(3):
        y = 180 + j * 90; c.line([(420, y), (540, y)], ease((t - 0.5 - j * 0.2) / 0.4), GRAY, 8); check(c, ease((t - 0.7 - j * 0.2) / 0.4), 350, y - 4, 0.35)
    return c.out()

# ======================= histórias =======================
STORY = os.environ.get("STORY", "errores")
S = {
 "errores": dict(k="Cuidado de labios", big="3 errores", ser="que arruinan tus labios", pill="¿Cuántos cometes tú?", kick="Error", stamp=("ERROR", INK),
    items=[("Morderte o lamerte\nlos labios", "La saliva se evapora y los\nreseca todavía más.", e1),
           ("Salir al sol sin\nprotección labial", "El sol también daña tus labios:\nusa un bálsamo con SPF.", e2),
           ("Exfoliarlos\ntodos los días", "Con una o dos veces\npor semana es suficiente.", e3)],
    end=("Comparte con quien", "lo necesita", "¿Cuál de los tres\nte sorprendió?"), intro=e1),
 "rutina": dict(k="Rutina de labios", big="4 pasos", ser="para unos labios bonitos", pill="fácil y en casa", kick="Rutina", stamp=("PASO", ROSE_D),
    items=[("Exfolia con suavidad", "Una o dos veces por semana,\ncon movimientos circulares.", r1),
           ("Hidrata", "Bálsamo o mascarilla labial,\npor la mañana y por la noche.", r2),
           ("Protege del sol", "Bálsamo con SPF,\ntambién en invierno.", r3),
           ("Bebe agua", "La hidratación también\nempieza por dentro.", r4)],
    end=("Guarda esta rutina", "y empieza hoy", "¿Quieres un extra de\nhidratación? Pregunta\npor el Hidragloss."), intro=r2),
 "cita": dict(k="Hyaluron Pen", big="Tu cita", ser="paso a paso", pill="qué esperar el día de tu cita", kick="Tu cita", stamp=("PASO", INK),
    items=[("Valoración", "Bruna analiza tus labios\ny escucha lo que buscas.", c1),
           ("Diseño", "Marcamos los puntos para un\nresultado armónico.", c2),
           ("Aplicación", "El ácido hialurónico entra\npor presión, sin agujas.", c3),
           ("Resultado", "Ves el cambio al momento;\nuna leve hinchazón es normal.", c4),
           ("Cuidados", "Te llevas las indicaciones\npara las primeras 48 horas.", c5)],
    end=("¿Lista para tu cita?", "sin agujas, sin miedo", "Resultados reales ·\nvaloración personalizada"), intro=c2),
}[STORY]
N = len(S["items"]); TI, TD, TE = 4.0, 5.2, 5.0; DUR = TI + N * TD + TE
SC = [0.0] + [TI + j * TD for j in range(N + 1)] + [DUR]
Q_T, ST_T, EX_T = 0.2, 1.1, 1.7
if os.environ.get("DUR_ONLY"): print(DUR); sys.exit(0)
def stamp(txt, col):
    tx = text_img(txt, PB(58), col, track=5); w, h = tx.width + 60, tx.height + 22
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=18, outline=col + (255,), width=7, fill=(255, 252, 250, 240)); im.alpha_composite(tx, (30, 11))
    return im.rotate(-8, resample=Image.BICUBIC, expand=True)
stxt, scol = S["stamp"]; gcol = (240, 190, 204) if scol == ROSE_D else (200, 190, 180)
ST_IM = [glow(stamp(stxt if stxt == "ERROR" else f"{stxt} {j + 1}", scol), gcol, 16, 0.5) for j in range(N)]
Q_IM = [card(text_img(q, PB(58), INK, spacing=6), padx=64, pady=36) for q, _, _ in S["items"]]
EX_IM = [card(text_img(e, PM(40), INK, spacing=10), padx=56, pady=32) for _, e, _ in S["items"]]
K_IM = [kicker(f"{S['kick']} · {j + 1}/{N}") for j in range(N)]
def ndots(fr, cur):
    d = ImageDraw.Draw(fr)
    for j in range(N):
        x = W / 2 + (j - (N - 1) / 2) * 46; r = 11 if j == cur else 7
        d.ellipse((x - r, 1450 - r, x + r, 1450 + r), fill=(ROSE if j == cur else (EDGE if j > cur else (214, 170, 182))) + (255,))
I_K = kicker(S["k"]); I_BIG = glow(gradient(text_img(S["big"], PB(150), (0, 0, 0))), (240, 190, 204), 30, 0.7)
I_SER = text_img(S["ser"], SER(66), INK); I_PILL = pill(S["pill"], INK, BG, font=PB(42))
def scene_intro(fr, t):
    put(fr, I_K, W / 2, 400, ease((t - 0.1) / 0.4)); p = (t - 0.4) / 0.45; put(fr, I_BIG, W / 2, 580, ease(p), 1.15 - 0.15 * back(p))
    put(fr, I_SER, W / 2, 740, ease((t - 1.0) / 0.4)); p = (t - 1.6) / 0.4; put(fr, I_PILL, W / 2, 870, ease(p), 0.8 + 0.2 * back(p))
    put(fr, S["intro"](t - 1.2), W / 2, 1200, 1.0, 0.8)
def scene_item(fr, t, j):
    lt = t - SC[j + 1]
    put(fr, K_IM[j], W / 2, 250, ease(lt / 0.4))
    p = ease((lt - Q_T) / 0.45); put(fr, Q_IM[j], W / 2, 440 + (1 - p) * 24, p)
    put(fr, S["items"][j][2](lt - 0.3), W / 2, 860, 1.0, 0.82)
    sp = (lt - ST_T) / 0.3
    if sp > 0: put(fr, ST_IM[j], W / 2 + 280, 440 + Q_IM[j].height / 2 + 20, min(1, sp * 2), 1.45 - 0.45 * ease(sp))
    p = ease((lt - EX_T) / 0.45); put(fr, EX_IM[j], W / 2, 1255 + (1 - p) * 24, p)
    ndots(fr, j)
def bookmark():
    im = Image.new("RGBA", (130, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).polygon([(15, 10), (115, 10), (115, 150), (65, 112), (15, 150)], fill=ROSE + (255,)); return glow(im, (240, 190, 204), 18, 0.7)
E_BM = bookmark(); E_T = text_img(S["end"][0], PB(74), INK); E_S2 = text_img(S["end"][1], SER(56), INK)
E_N = text_img(S["end"][2], PM(32), GRAY, spacing=8)
mm = Image.open(f"{AD}/logo_bblips_mask.png").getchannel("A"); lw = 380; mm = mm.resize((lw, int(mm.height * lw / mm.width)), Image.LANCZOS)
LOGO = Image.new("RGBA", mm.size, INK + (255,)); LOGO.putalpha(mm); E_P = pill("Reserva tu cita", INK, BG, font=PB(46))
def scene_end(fr, t):
    lt = t - SC[-2]
    p = (lt - 0.1) / 0.4; put(fr, E_BM, W / 2, 360, ease(p), 0.7 + 0.3 * back(p))
    put(fr, E_T, W / 2, 520, ease((lt - 0.2) / 0.4)); put(fr, E_S2, W / 2, 615, ease((lt - 0.6) / 0.4))
    put(fr, E_N, W / 2, 760, ease((lt - 1.0) / 0.4))
    put(fr, LOGO, W / 2, 1040, ease((lt - 1.4) / 0.5)); p = (lt - 2.0) / 0.4; put(fr, E_P, W / 2, 1320, ease(p), 0.8 + 0.2 * back(p))
def render(t):
    fr = BGI.copy(); i = max(k for k in range(len(SC) - 1) if SC[k] <= t)
    if i == 0: scene_intro(fr, t)
    elif i <= N: scene_item(fr, t, i - 1)
    else: scene_end(fr, t)
    return fr, i
if os.environ.get("COVER"):
    fr, _ = render(3.6); m2 = mm.resize((230, int(mm.height * 230 / mm.width)), Image.LANCZOS); L2 = Image.new("RGBA", m2.size, INK + (255,)); L2.putalpha(m2)
    fr.alpha_composite(L2, ((W - 230) // 2, 1480)); fr.convert("RGB").save(os.environ["COVER"], quality=95); sys.exit(0)
SFX = [[0.0, "pop"], [0.4, "whoosh"], [1.6, "pop2"]]
for i in range(1, N + 2): SFX.append([SC[i], "whoosh"])
for i in range(1, N + 1): SFX += [[SC[i] + Q_T, "pop"], [SC[i] + ST_T, "pop2"], [SC[i] + EX_T, "pop"]]
SFX += [[SC[-2] + 0.1, "pop"], [SC[-2] + 2.0, "pop2"]]
if os.environ.get("SFX_OUT"): json.dump(sorted(SFX), open(os.environ["SFX_OUT"], "w"))
XF = 0.3; out = sys.stdout.buffer
prev = [float(x) for x in os.environ.get("PREV_TS", ",".join(str(round(s + 3.4, 2)) for s in SC[:-1])).split(",")] if PREVIEW else None
for n in range(int(round(DUR * FPS))):
    t = n / FPS
    if PREVIEW and not any(abs(t - pt) < 0.5 / FPS for pt in prev): continue
    fr, i = render(t)
    if i > 0 and t - SC[i] < XF:
        pf, _ = render(SC[i] - 0.001); fr = Image.blend(pf, fr, ease((t - SC[i]) / XF))
    if n < 6: fr = Image.blend(Image.new("RGBA", (W, H), BG + (255,)), fr, n / 6)
    if PREVIEW: fr.convert("RGB").save(f"{PREVIEW}/{STORY}_{t:05.2f}.png")
    else: out.write(fr.convert("RGB").tobytes())
