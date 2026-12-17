"""Vídeo "Cuidados después del Hyaluron Pen" (guia das primeiras 48 h, sem narração) — cores da marca.
Uso: cuidados_hyaluron.py FONTS_DIR ASSETS_DIR - [PREVIEW_DIR]  (sem preview: frames RGB24 1080x1920@30 em stdout)
Env: PREV_TS=..., SFX_OUT=arquivo.json"""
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

def dots(fr, cur):
    d = ImageDraw.Draw(fr)
    for i in range(1, 6):
        x = W / 2 + (i - 3) * 46; r = 11 if i == cur else 7
        d.ellipse((x - r, 1450 - r, x + r, 1450 + r), fill=(ROSE if i == cur else (EDGE if i > cur else (214, 170, 182))) + (255,))


# ======================= CUIDADOS DESPUÉS DEL HYALURON PEN (sem narração) =======================
DUR = 40.0
ITEMS = {
 1: ("No toques ni presiones\ntus labios", "EVITA", "Deja que el producto se asiente\ncon tranquilidad."),
 2: ("Sin maquillaje\nen la zona", "EVITA", "Durante las primeras 24 horas,\nlabios limpios y libres."),
 3: ("Nada de sol, sauna\nni ejercicio intenso", "EVITA", "El calor aumenta la hinchazón:\nespera 48 horas."),
 4: ("Comidas muy calientes\no picantes", "EVITA", "Prefiere comidas templadas\nlos primeros días."),
 5: ("Hidrata tus labios\ny bebe agua", "SÍ", "Usa el bálsamo que te indicamos\ny mantente hidratada."),
 6: ("Una leve hinchazón\nes normal", "SÍ", "Desaparece en pocos días.\n¿Dudas? Escríbeme."),
}
SC = [0.0, 4.2] + [4.2 + 5.0 * k for k in range(1, 7)]   # intro, 6 itens de 5 s, final
SC = SC[:8] + [DUR]
Q_T, ST_T, EX_T = 0.2, 1.1, 1.7
def stamp(txt, col):
    tx = text_img(txt, PB(62), col, track=6); w, h = tx.width + 64, tx.height + 22
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=18, outline=col + (255,), width=7, fill=(255, 252, 250, 240)); im.alpha_composite(tx, (32, 11))
    return im.rotate(-8, resample=Image.BICUBIC, expand=True)
ST = {"EVITA": glow(stamp("EVITA", INK), (200, 190, 180), 16, 0.4), "SÍ": glow(stamp("SÍ", ROSE_D), (240, 190, 204), 16, 0.6)}
Q_IM = {i: card(text_img(q, PB(56), INK, spacing=6), padx=64, pady=36) for i, (q, _, _) in ITEMS.items()}
EX_IM = {i: card(text_img(e, PM(40), INK, spacing=10), padx=56, pady=32) for i, (_, _, e) in ITEMS.items()}
K_IM = {i: kicker(f"Cuidados · {i}/6") for i in ITEMS}
def ban(c, t, cx, cy, r=170):
    sk = ease((t - 0.7) / 0.7)
    c.line([(cx + r * math.cos(u), cy + r * math.sin(u)) for u in [-math.pi * 0.75 + 2 * math.pi * i / 90 for i in range(91)]], sk, INK, 11)
    c.line([(cx - r * 0.71, cy - r * 0.71), (cx + r * 0.71, cy + r * 0.71)], sk, INK, 11)
def v1(t):
    c = Canvas(VW, 520); k = ease(t / 0.8); c.blob(450, 260, 230, ROSE_L, k, 61)
    up, lo, mid, full = lips_paths(450, 270, 0.7); c.poly(full, (236, 170, 186), k)
    for p in (up, lo, mid): c.line(p, k)
    ban(c, t, 450, 260); return c.out()
def v2(t):
    c = Canvas(VW, 520); k = ease(t / 0.8); c.blob(450, 260, 230, ROSE_L, k, 62); a = math.radians(-20)
    R = lambda pts: [(450 + x * math.cos(a) - y * math.sin(a), 280 + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
    c.poly(R([(-40, -10), (40, -10), (40, 120), (-40, 120)]), (230, 215, 200), k); c.poly(R([(-28, -90), (28, -60), (28, -10), (-28, -10)]), ROSE, k)
    for p in (R([(-40, -10), (40, -10), (40, 120), (-40, 120), (-40, -10)]), R([(-28, -10), (-28, -90), (28, -60), (28, -10)])): c.line(p, ease(t / 1.0), INK, 5)
    ban(c, t, 450, 260); return c.out()
def v3(t):
    c = Canvas(VW, 520); k = ease(t / 0.8); c.blob(450, 260, 230, ROSE_L, k, 63)
    c.poly([(450 + 70 * math.cos(u), 260 + 70 * math.sin(u)) for u in [i / 60 * 6.283 for i in range(61)]], (245, 214, 170), k)
    c.line([(450 + 70 * math.cos(u), 260 + 70 * math.sin(u)) for u in [i / 60 * 6.283 for i in range(61)]], ease(t / 1.0), INK, 5)
    for j in range(10):
        u = j / 10 * 6.283; c.line([(450 + 95 * math.cos(u), 260 + 95 * math.sin(u)), (450 + 128 * math.cos(u), 260 + 128 * math.sin(u))], ease(t / 1.0), INK, 5)
    ban(c, t, 450, 260); return c.out()
def v4(t):
    c = Canvas(VW, 520); k = ease(t / 0.8); c.blob(450, 260, 230, ROSE_L, k, 64)
    cup = [(370, 230), (530, 230), (515, 350), (385, 350), (370, 230)]; c.poly(cup[:-1], (250, 240, 232), k); c.line(cup, ease(t / 1.0), INK, 6)
    c.line([(530 + 34 * math.cos(u), 275 + 30 * math.sin(u)) for u in [-1.4 + 2.8 * i / 30 for i in range(31)]], ease(t / 1.0), INK, 6)
    for x in (410, 450, 490):
        c.line([(x + 10 * math.sin(i * 0.8), 210 - i * 9) for i in range(10)], ease((t - 0.2) / 1.0), ROSE_D, 4)
    ban(c, t, 450, 260); return c.out()
def v5(t):
    c = Canvas(VW, 520); k = ease(t / 0.8); c.blob(450, 260, 230, ROSE_L, k, 65)
    drop = catmull([(450, 120), (515, 240), (520, 290), (495, 345), (450, 365), (405, 345), (380, 290), (385, 240)], closed=True)
    c.poly(drop, (160, 200, 225), k * 0.9); c.line(drop, ease(t / 1.1), INK, 6)
    ck = ease((t - 0.8) / 0.6); c.line([(580, 360), (620, 400), (700, 300)], ck, ROSE_D, 14); return c.out()
def v6(t):
    c = Canvas(VW, 520); k = ease(t / 0.8); c.blob(450, 260, 230, ROSE_L, k, 66)
    s = 0.78 + 0.03 * math.sin(t * 3); up, lo, mid, full = lips_paths(450, 270, s); c.poly(full, (236, 170, 186), k)
    for p in (up, lo, mid): c.line(p, k)
    ck = ease((t - 0.8) / 0.6); c.line([(600, 380), (640, 420), (720, 320)], ck, ROSE_D, 14); return c.out()
VISF = {1: v1, 2: v2, 3: v3, 4: v4, 5: v5, 6: v6}
def dots6(fr, cur):
    d = ImageDraw.Draw(fr)
    for i in range(1, 7):
        x = W / 2 + (i - 3.5) * 46; r = 11 if i == cur else 7
        d.ellipse((x - r, 1450 - r, x + r, 1450 + r), fill=(ROSE if i == cur else (EDGE if i > cur else (214, 170, 182))) + (255,))
I_K = kicker("Hyaluron Pen"); I_BIG = glow(gradient(text_img("Cuidados", PB(150), (0, 0, 0))), (240, 190, 204), 30, 0.7)
I_SER = text_img("después del tratamiento", SER(66), INK); I_PILL = pill("primeras 48 horas", INK, BG, font=PB(44))
def scene_intro(fr, t):
    put(fr, I_K, W / 2, 440, ease((t - 0.1) / 0.4)); p = (t - 0.4) / 0.45; put(fr, I_BIG, W / 2, 620, ease(p), 1.15 - 0.15 * back(p))
    put(fr, I_SER, W / 2, 780, ease((t - 1.0) / 0.4)); p = (t - 1.6) / 0.4; put(fr, I_PILL, W / 2, 920, ease(p), 0.8 + 0.2 * back(p))
    c = Canvas(VW, 380); k = ease((t - 1.2) / 1.2); up, lo, mid, full = lips_paths(450, 200, 0.8); c.poly(full, (236, 170, 186), ease((t - 1.8) / 0.6))
    for pth in (up, lo, mid): c.line(pth, k)
    put(fr, c.out(), W / 2, 1230)
def scene_item(fr, t, i):
    lt = t - SC[i]; _, tag, _ = ITEMS[i]
    put(fr, K_IM[i], W / 2, 250, ease(lt / 0.4))
    p = ease((lt - Q_T) / 0.45); put(fr, Q_IM[i], W / 2, 450 + (1 - p) * 24, p)
    put(fr, VISF[i](lt - 0.3), W / 2, 860, 1.0, 0.82)
    sp = (lt - ST_T) / 0.3
    if sp > 0: put(fr, ST[tag], W / 2 + 270, 450 + Q_IM[i].height / 2 + 24, min(1, sp * 2), 1.45 - 0.45 * ease(sp))
    p = ease((lt - EX_T) / 0.45); put(fr, EX_IM[i], W / 2, 1255 + (1 - p) * 24, p)
    dots6(fr, i)
def bookmark():
    im = Image.new("RGBA", (130, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).polygon([(15, 10), (115, 10), (115, 150), (65, 112), (15, 150)], fill=ROSE + (255,)); return glow(im, (240, 190, 204), 18, 0.7)
E_BM = bookmark(); E_T = text_img("Guarda esta guía", PB(78), INK); E_S2 = text_img("y compártela con quien lo necesite", SER(48), INK)
mm = Image.open(f"{AD}/logo_bblips_mask.png").getchannel("A"); lw = 420; mm = mm.resize((lw, int(mm.height * lw / mm.width)), Image.LANCZOS)
LOGO = Image.new("RGBA", mm.size, INK + (255,)); LOGO.putalpha(mm); E_P = pill("Reserva tu cita", INK, BG, font=PB(46))
def scene_end(fr, t):
    lt = t - SC[7]
    p = (lt - 0.1) / 0.4; put(fr, E_BM, W / 2, 420, ease(p), 0.7 + 0.3 * back(p))
    put(fr, E_T, W / 2, 590, ease((lt - 0.2) / 0.4)); put(fr, E_S2, W / 2, 690, ease((lt - 0.6) / 0.4))
    put(fr, LOGO, W / 2, 1010, ease((lt - 1.2) / 0.5)); p = (lt - 1.8) / 0.4; put(fr, E_P, W / 2, 1320, ease(p), 0.8 + 0.2 * back(p))
    put(fr, text_img("Sigue siempre las indicaciones de tu especialista.", PM(30), GRAY), W / 2, 1440, ease((lt - 2.2) / 0.4))
def render(t):
    fr = BGI.copy(); i = max(k for k in range(len(SC) - 1) if SC[k] <= t)
    if i == 0: scene_intro(fr, t)
    elif i <= 6: scene_item(fr, t, i)
    else: scene_end(fr, t)
    return fr, i
SFX = [[0.0, "pop"], [0.4, "whoosh"]]
for i in range(1, 8): SFX.append([SC[i], "whoosh"])
for i in range(1, 7): SFX += [[SC[i] + Q_T, "pop"], [SC[i] + ST_T, "pop2"], [SC[i] + EX_T, "pop"]]
SFX += [[SC[7] + 0.1, "pop"], [SC[7] + 1.8, "pop2"]]
if os.environ.get("SFX_OUT"): json.dump(sorted(SFX), open(os.environ["SFX_OUT"], "w"))
XF = 0.3; out = sys.stdout.buffer
prev = [float(x) for x in os.environ.get("PREV_TS", "3,8,13,18,23,28,33,38").split(",")] if PREVIEW else None
for n in range(int(round(DUR * FPS))):
    t = n / FPS
    if PREVIEW and not any(abs(t - pt) < 0.5 / FPS for pt in prev): continue
    fr, i = render(t)
    if i > 0 and t - SC[i] < XF:
        pf, _ = render(SC[i] - 0.001); fr = Image.blend(pf, fr, ease((t - SC[i]) / XF))
    if n < 6: fr = Image.blend(Image.new("RGBA", (W, H), BG + (255,)), fr, n / 6)
    if PREVIEW: fr.convert("RGB").save(f"{PREVIEW}/k{t:05.2f}.png")
    else: out.write(fr.convert("RGB").tobytes())
