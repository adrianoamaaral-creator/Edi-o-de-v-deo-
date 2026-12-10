"""Vídeo "Mitos y verdades del Hyaluron Pen" (sem narração) — cores da marca; base de desenho de curiosidades.py.
Uso: mitos_hyaluron.py FONTS_DIR ASSETS_DIR - [PREVIEW_DIR]  (sem preview: frames RGB24 1080x1920@30 em stdout)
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
        d.ellipse((x - r, 1800 - r, x + r, 1800 + r), fill=(ROSE if i == cur else (EDGE if i > cur else (214, 170, 182))) + (255,))

# ======================= MITOS Y VERDADES DEL HYALURON PEN (sem narração) =======================
DUR = 46.5
SC = [0.0, 4.6, 11.6, 18.6, 25.6, 34.0, 41.0, DUR]
ITEMS = {
 1: ("“Duele muchísimo”", False, "Aplicamos anestesia tópica:\nse siente solo una presión leve."),
 2: ("“Lleva agujas”", False, "El ácido hialurónico entra\npor presión, sin ninguna aguja."),
 3: ("“El resultado queda\nexagerado”", False, "Trabajamos por capas, para un\nvolumen sutil y natural."),
 4: ("“Sirve para labios y\nsurco nasogeniano”", True, "Mira el resultado real\nde esta clienta."),
 5: ("“Es para siempre”", False, "El ácido hialurónico se reabsorbe\ncon el tiempo y se mantiene con retoques."),
}
Q_T, ST_T, EX_T = 0.25, 1.5, 2.3   # citação, carimbo, explicação (relativos à cena)
TM = dict(q={i: Q_T for i in ITEMS}, st={i: ST_T for i in ITEMS}, ex={i: EX_T for i in ITEMS}, e_v=0.3, e_logo=1.6, e_p=2.2)
if os.environ.get("TIMING"):
    _t = json.load(open(os.environ["TIMING"])); DUR = _t["dur"]; SC = _t["scenes"] + [DUR]
    for key in ("q", "st", "ex"): TM[key] = {int(k): v for k, v in _t[key].items()}
    for key in ("e_v", "e_logo", "e_p"): TM[key] = _t.get(key, TM[key])

def stamp(txt, col):
    tx = text_img(txt, PB(70), col, track=6); w, h = tx.width + 70, tx.height + 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=18, outline=col + (255,), width=7, fill=(255, 252, 250, 235)); im.alpha_composite(tx, (35, 12))
    return im.rotate(-8, resample=Image.BICUBIC, expand=True)
ST_MITO = glow(stamp("MITO", ROSE_D), (240, 190, 204), 18, 0.6); ST_VERD = glow(stamp("VERDAD", INK), (200, 190, 180), 18, 0.4)
Q_IM = {i: card(text_img(q, SER(66), INK, spacing=6), padx=70, pady=40) for i, (q, _, _) in ITEMS.items()}
EX_IM = {i: card(text_img(e, PM(40), INK, spacing=10), padx=56, pady=34) for i, (_, _, e) in ITEMS.items()}
K_IM = {i: kicker(f"Mito o verdad · {i}/5") for i in ITEMS}

# ---------- ilustrações ----------
def v_pressure(t):
    c = Canvas(VW, 520); k = ease(t / 0.9); c.blob(450, 300, 230, ROSE_L, k, 51)
    up, lo, mid, full = lips_paths(450, 330, 0.85); c.poly(full, (236, 170, 186), k)
    for p in (up, lo, mid): c.line(p, k)
    ak = ease((t - 0.8) / 0.8)
    for x in (330, 450, 570):
        c.line([(x, 90), (x, 190)], ak, ROSE_D, 6); c.line([(x - 20, 168), (x, 192), (x + 20, 168)], ak, ROSE_D, 6)
    return c.out()
def v_noneedle(t):
    c = Canvas(VW, 520); k = ease(t / 0.9); c.blob(450, 260, 230, ROSE_L, k, 52); a = math.radians(-38)
    R = lambda pts: [(450 + x * math.cos(a) - y * math.sin(a), 260 + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
    c.poly(R([(-60, -28), (70, -28), (70, 28), (-60, 28)]), ROSE, k)
    for p in (R([(-110, -28), (70, -28), (70, 28), (-110, 28), (-110, -28)]), R([(70, 0), (175, 0)]), R([(-110, 0), (-170, 0)]), R([(-170, -32), (-170, 32)])):
        c.line(p, ease(t / 1.1), INK, 6)
    sk = ease((t - 1.0) / 0.8); r = 190
    c.line([(450 + r * math.cos(u), 260 + r * math.sin(u)) for u in [-math.pi * 0.75 + 2 * math.pi * i / 90 for i in range(91)]], sk, ROSE_D, 12)
    c.line([(450 - r * 0.71, 260 - r * 0.71), (450 + r * 0.71, 260 + r * 0.71)], sk, ROSE_D, 12)
    return c.out()
def v_layers(t):
    c = Canvas(VW, 520); k = ease(t / 0.9); c.blob(450, 270, 240, ROSE_L, k, 53)
    for j, s in enumerate((0.75, 0.86, 0.97)):
        up, lo, mid, full = lips_paths(450, 280, s); kk = ease((t - 0.3 - j * 0.7) / 0.7)
        c.poly(full, (236 - j * 10, 170 - j * 22, 186 - j * 18), kk * (0.45 if j < 2 else 1))
        for p in (up, lo): c.line(p, kk, INK if j == 2 else ROSE_D, 6 if j == 2 else 3)
        if j == 2: c.line(mid, kk)
    return c.out()
def v_hourglass(t):
    c = Canvas(VW, 520); k = ease(t / 0.9); c.blob(450, 260, 230, ROSE_L, k, 54)
    c.poly([(450 - 70, 260 - 140), (450 + 70, 260 - 140), (450 + 12, 260 - 30), (450 - 12, 260 - 30)], ROSE, k * max(0, 1 - t / 6))
    c.poly([(450 - 85, 260 + 180), (450 + 85, 260 + 180), (450, 260 + 180 - 120 * min(t / 6, 1) - 10)], ROSE, k)
    for p in ([(450 - 110, 260 - 190), (450 + 110, 260 - 190)], [(450 - 110, 260 + 190), (450 + 110, 260 + 190)],
              catmull([(450 - 90, 260 - 190), (450 - 80, 260 - 90), (450 - 15, 260), (450 - 80, 260 + 90), (450 - 90, 260 + 190)]),
              catmull([(450 + 90, 260 - 190), (450 + 80, 260 - 90), (450 + 15, 260), (450 + 80, 260 + 90), (450 + 90, 260 + 190)])):
        c.line(p, ease(t / 1.2), INK, 6)
    return c.out()
def photo_card(path, label, w=410):
    ph = Image.open(path).convert("RGBA"); h = int(ph.height * w / ph.width); ph = ph.resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=22, fill=255); ph.putalpha(m)
    im = Image.new("RGBA", (w + 20, h + 74), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((6, 0), label, font=PS(34), fill=INK + (255,)); d.rounded_rectangle((16, 62, w + 16, h + 68), radius=22, fill=ROSE_L + (255,)); im.alpha_composite(ph, (4, 52))
    return im
BA_A = photo_card(f"{AD}/labios2/antes_recorte.png", "Antes"); BA_D = photo_card(f"{AD}/labios2/despues_recorte.png", "Después")
BA_N = text_img("Resultados reales · pueden variar", PM(26), GRAY)
def v_ba(fr, lt, ta, td, cy):
    put(fr, BA_A, W / 2 - 222, cy, ease((lt - ta) / 0.5)); p = ease((lt - td) / 0.5); put(fr, BA_D, W / 2 + 222, cy + (1 - p) * 30, p)
    put(fr, BA_N, W / 2, cy + 230, ease((lt - td - 0.4) / 0.4))
VISF = {1: v_pressure, 2: v_noneedle, 3: v_layers, 5: v_hourglass}

# ---------- cenas ----------
m = Image.open(f"{AD}/bruna/bruna_hyaluron_pen.jpg").convert("RGBA").crop((60, 430, 1071, 1720)); pw = 560; ph_ = int(m.height * pw / m.width)
BR = m.resize((pw, ph_), Image.LANCZOS); mk = Image.new("L", BR.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, pw - 1, ph_ - 1), radius=30, fill=255); BR.putalpha(mk)
BRc = Image.new("RGBA", (pw + 24, ph_ + 24), (0, 0, 0, 0)); ImageDraw.Draw(BRc).rounded_rectangle((18, 18, pw + 18, ph_ + 18), radius=30, fill=ROSE + (255,)); BRc.alpha_composite(BR, (4, 4))
I_K = kicker("Hyaluron Pen"); I_BIG = glow(gradient(text_img("Mitos y verdades", PB(104), (0, 0, 0))), (240, 190, 204), 30, 0.7)
I_SUB = text_img("lo que necesitas saber", SER(56), INK)
def scene_intro(fr, t):
    put(fr, I_K, W / 2, 300, ease((t - 0.1) / 0.4))
    p = (t - 0.4) / 0.45; put(fr, I_BIG, W / 2, 440, ease(p), 1.15 - 0.15 * back(p))
    put(fr, I_SUB, W / 2, 560, ease((t - 1.0) / 0.4))
    p = ease((t - 1.2) / 0.6); put(fr, BRc, W / 2, 1180 + (1 - p) * 40, p, 0.96 + 0.04 * p + 0.01 * t)
def scene_item(fr, t, i):
    lt = t - SC[i]; q, verdad, _ = ITEMS[i]
    put(fr, K_IM[i], W / 2, 250, ease(lt / 0.4))
    p = ease((lt - TM["q"][i]) / 0.45); put(fr, Q_IM[i], W / 2, 460 + (1 - p) * 24, p)
    if i == 4: v_ba(fr, lt, TM["q"][i] + 0.6, TM["ex"][i], 1020)
    else: put(fr, VISF[i](lt - 0.6), W / 2, 1010)
    sp = (lt - TM["st"][i]) / 0.3
    if sp > 0: put(fr, ST_VERD if verdad else ST_MITO, W / 2 + 250, 460 + Q_IM[i].height / 2 + 28, min(1, sp * 2), 1.45 - 0.45 * ease(sp))
    p = ease((lt - TM["ex"][i]) / 0.45); put(fr, EX_IM[i], W / 2, 1560 + (1 - p) * 24, p)
    dots(fr, i)
E_K = kicker("Antes de cualquier tratamiento"); E_V = glow(gradient(text_img("valoración\npersonalizada", PB(92), (0, 0, 0), spacing=4)), (240, 190, 204), 26, 0.6)
mm = Image.open(f"{AD}/logo_bblips_mask.png").getchannel("A"); lw = 440; mm = mm.resize((lw, int(mm.height * lw / mm.width)), Image.LANCZOS)
LOGO = Image.new("RGBA", mm.size, INK + (255,)); LOGO.putalpha(mm)
E_P = pill("Reserva tu cita", INK, BG, font=PB(46)); E_S = text_img("Bruna Borges · especialista en labios", SER(44), INK)
def scene_end(fr, t):
    lt = t - SC[6]
    put(fr, E_K, W / 2, 330, ease(lt / 0.4)); p = (lt - TM["e_v"]) / 0.45; put(fr, E_V, W / 2, 500, ease(p), 1.1 - 0.1 * back(p))
    put(fr, LOGO, W / 2, 930, ease((lt - TM["e_logo"]) / 0.5))
    p = (lt - TM["e_p"]) / 0.4; put(fr, E_P, W / 2, 1260, ease(p), (0.8 + 0.2 * back(p)) * (1 + 0.02 * math.sin(max(lt - TM["e_p"] - 0.4, 0) * 4)))
    put(fr, E_S, W / 2, 1380, ease((lt - TM["e_p"] - 0.4) / 0.4))

def render(t):
    fr = BGI.copy(); i = max(k for k in range(len(SC) - 1) if SC[k] <= t)
    if i == 0: scene_intro(fr, t)
    elif i <= 5: scene_item(fr, t, i)
    else: scene_end(fr, t)
    return fr, i
if os.environ.get("DUR_ONLY"): print(DUR); sys.exit(0)
SFX = [[0.0, "pop"], [0.4, "whoosh"]]
for i in range(1, 7): SFX.append([SC[i], "whoosh"])
for i in range(1, 6): SFX += [[SC[i] + TM["q"][i], "pop"], [SC[i] + TM["st"][i], "pop2"], [SC[i] + TM["ex"][i], "pop"]]
SFX += [[SC[6] + TM["e_v"], "pop2"], [SC[6] + TM["e_p"], "pop2"]]
if os.environ.get("SFX_OUT"): json.dump(sorted(SFX), open(os.environ["SFX_OUT"], "w"))
XF = 0.3; out = sys.stdout.buffer
prev = [float(x) for x in os.environ.get("PREV_TS", "3.5,10,17,24,31,40,45").split(",")] if PREVIEW else None
for n in range(int(round(DUR * FPS))):
    t = n / FPS
    if PREVIEW and not any(abs(t - pt) < 0.5 / FPS for pt in prev): continue
    fr, i = render(t)
    if i > 0 and t - SC[i] < XF:
        pf, _ = render(SC[i] - 0.001); fr = Image.blend(pf, fr, ease((t - SC[i]) / XF))
    if n < 6: fr = Image.blend(Image.new("RGBA", (W, H), BG + (255,)), fr, n / 6)
    if PREVIEW: fr.convert("RGB").save(f"{PREVIEW}/m{t:05.2f}.png")
    else: out.write(fr.convert("RGB").tobytes())
