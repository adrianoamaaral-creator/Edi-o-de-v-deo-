"""Curiosidades sobre os lábios (60 s) nas cores da marca, com a mesma linguagem do brand_style.py
(kicker, chips, cards, gradiente rosa, trilha + efeitos sonoros, sem voz).
Uso: curiosidades.py FONTS_DIR ASSETS_DIR - [PREVIEW_DIR]   (sem preview: frames RGB24 1080x1920@30 em stdout)
Env: PREV_TS=1,5,...   SFX_OUT=arquivo.json (salva os tempos dos efeitos sonoros)"""
import sys, os, math, random, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, AD = sys.argv[1], sys.argv[2]; PREVIEW = sys.argv[4] if len(sys.argv) > 4 else None
W, H, FPS, DUR = 1080, 1920, 30, 60.0

BG = (248, 243, 237); ACC = (214, 120, 146); ACC2 = (176, 72, 104); WHITE = (255, 255, 255); INK = (22, 18, 19); BEIGE = (236, 225, 212)
GRAY = (122, 110, 106); DIM = (200, 188, 180); CARD = (255, 253, 250); EDGE = (224, 210, 197); SOFT = (250, 226, 232); GLOWC = (240, 190, 204)

def F(name, size): return ImageFont.truetype(f"{FD}/{name}", size)
def PB(s): return F("Poppins-Bold.ttf", s)
def PS(s): return F("Poppins-SemiBold.ttf", s)
def PM(s): return F("Poppins-Medium.ttf", s)
def MONO(s): return F("SpaceMono-Bold.ttf", s)
def SER(s):
    f = F("PlayfairDisplay-Italic%5Bwght%5D.ttf", s)
    try: f.set_variation_by_axes([600])
    except Exception: pass
    return f

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x):
    x = min(max(x, 0), 1); c = 1.6; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def clamp(x): return min(max(x, 0), 1)
def alpha(im, k):
    if k >= 0.999: return im
    if k <= 0: return None
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * k))); return im

def text_img(t, font, fill, track=0):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(sum(d.textlength(c, font=font) + track for c in t) - track) + 8 if track else int(d.textlength(t, font=font)) + 8
    asc, desc = font.getmetrics(); im = Image.new("RGBA", (max(w, 1), asc + desc + 8), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    if track:
        x = 4
        for c in t: dd.text((x, 4), c, font=font, fill=fill + (255,)); x += d.textlength(c, font=font) + track
    else: dd.text((4, 4), t, font=font, fill=fill + (255,))
    return im
def gradient_text(t, font, top=(232, 150, 172), bot=(176, 72, 104)):
    m = text_img(t, font, (255, 255, 255)).getchannel("A"); w, h = m.size
    g = Image.new("RGBA", (1, h))
    for y in range(h):
        k = y / max(h - 1, 1); g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)) + (255,))
    g = g.resize((w, h)); g.putalpha(m); return g
def glow(im, color=ACC, r=22, strength=1.1, pad=None):
    pad = pad or r * 3; big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(im, (pad, pad))
    a = big.getchannel("A").filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * strength)))
    g = Image.new("RGBA", big.size, color + (0,)); g.putalpha(a)
    out = Image.new("RGBA", big.size, (0, 0, 0, 0)); out.alpha_composite(g); out.alpha_composite(big); return out
def put(fr, im, cx, cy, k=1.0, sc=1.0):
    if im is None or k <= 0: return
    if abs(sc - 1) > 0.002: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
    im = alpha(im, k)
    if im is not None: fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def wrap(t, font, maxw):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); lines, cur = [], ""
    for w_ in t.split():
        c = (cur + " " + w_).strip()
        if d.textlength(c, font=font) <= maxw or not cur: cur = c
        else: lines.append(cur); cur = w_
    return lines + [cur]
def wrap_bal(t, font, maxw):
    n = len(wrap(t, font, maxw)); w_ = maxw
    while w_ > 300 and len(wrap(t, font, w_ - 20)) == n: w_ -= 20
    return wrap(t, font, w_)

# ---------- fundo ----------
def make_bg():
    im = Image.new("RGB", (W, H), BG); ov = Image.new("L", (W, H), 0); d = ImageDraw.Draw(ov)
    d.ellipse((W / 2 - 520, H * 0.45 - 520, W / 2 + 520, H * 0.45 + 520), fill=110); ov = ov.filter(ImageFilter.GaussianBlur(220))
    plum = Image.new("RGB", (W, H), (238, 222, 206)); im = Image.composite(plum, im, ov).convert("RGBA")
    d = ImageDraw.Draw(im); rnd = random.Random(5)
    for _ in range(90):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = rnd.choice([1, 1, 1.5, 2]); a = rnd.randint(60, 170)
        c = rnd.choice([(228, 170, 186), (214, 196, 176), (200, 160, 150)])
        d.ellipse((x - r, y - r, x + r, y + r), fill=c + (a,))
    return im
BGI = make_bg()

def kicker(t, color=(92, 80, 78)):
    tx = text_img(t.upper(), MONO(26), color, track=5); im = Image.new("RGBA", (tx.width + 34, tx.height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); cy = tx.height // 2 + 1; d.ellipse((4, cy - 6, 16, cy + 6), fill=ACC + (255,)); im.alpha_composite(tx, (30, 0))
    return im
def pill(t, font, fill, border, txt, dot=True, pad=(34, 16), glowc=None):
    tx = text_img(t, font, txt); w = tx.width + pad[0] * 2 + (26 if dot else 0); h = tx.height + pad[1] * 2 - 8
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fill + (255,), outline=border + (255,) if border else None, width=2)
    x = pad[0]
    if dot: cy = h // 2; d.ellipse((x - 6, cy - 7, x + 8, cy + 7), fill=(ACC if fill != ACC else WHITE) + (255,)); x += 26
    im.alpha_composite(tx, (x, (h - tx.height) // 2 + 1))
    return glow(im, glowc, 16, 0.9, pad=30) if glowc else glow(im, (0, 0, 0), 1, 0, pad=30)
def card(w, h, r=34):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=CARD + (248,), outline=EDGE + (255,), width=2)
    return glow(im, (200, 175, 160), 18, 0.35, pad=30)

SFX = []
def sfx(t, kind): SFX.append((round(t, 3), kind))

# ---------- forma dos lábios (spline) ----------
def catmull(pts, n=18):
    out = []; P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1]); return out
def lip_paths(a, cx, cy):
    up = catmull([(-a, 0), (-0.62 * a, -0.30 * a), (-0.22 * a, -0.46 * a), (0, -0.36 * a), (0.22 * a, -0.46 * a), (0.62 * a, -0.30 * a), (a, 0)])
    lo = catmull([(a, 0), (0.6 * a, 0.36 * a), (0, 0.52 * a), (-0.6 * a, 0.36 * a), (-a, 0)])
    mid = catmull([(-a, 0), (-0.5 * a, 0.03 * a), (-0.15 * a, 0.0), (0, 0.04 * a), (0.15 * a, 0.0), (0.5 * a, 0.03 * a), (a, 0)])
    f = lambda L: [(cx + x, cy + y) for x, y in L]
    return f(up), f(lo), f(mid)
def lips_img(a=300, fill=True, stroke=INK, sw=7, ss=2):
    """Lábios ilustrados (supersample); retorna RGBA centrado em (a+40, 0.6a+40)."""
    A = a * ss; pad = 40 * ss; w = 2 * A + 2 * pad; h = int(1.1 * A) + 2 * pad; cx, cy = w / 2, pad + 0.48 * A
    up, lo, mid = lip_paths(A, cx, cy); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if fill:
        m = Image.new("L", (w, h), 0); dm = ImageDraw.Draw(m); dm.polygon(up + mid[::-1], fill=255); dm.polygon(lo + mid, fill=255)
        g = Image.new("RGBA", (1, h))
        for y in range(h): k = y / (h - 1); g.putpixel((0, y), (int(236 - 40 * k), int(150 - 70 * k), int(170 - 52 * k), 255))
        g = g.resize((w, h)); g.putalpha(m); im.alpha_composite(g)
        hl = Image.new("L", (w, h), 0); ImageDraw.Draw(hl).ellipse((cx - 0.35 * A, cy + 0.12 * A, cx + 0.1 * A, cy + 0.26 * A), fill=120)
        hl = hl.filter(ImageFilter.GaussianBlur(14 * ss)); wl = Image.new("RGBA", (w, h), (255, 255, 255, 0)); wl.putalpha(hl); im.alpha_composite(wl)
    if stroke:
        d.line(up, fill=stroke + (255,), width=sw * ss, joint="curve"); d.line(lo, fill=stroke + (255,), width=sw * ss, joint="curve")
        d.line(mid, fill=stroke + (255,), width=sw * ss, joint="curve")
    return im.resize((w // ss, h // ss), Image.LANCZOS)

# ---------- barra de progresso + cabeçalho das curiosidades ----------
def progress(fr, idx, k):
    d = ImageDraw.Draw(fr); x0, w_, gap, y = 90, (W - 180 - 4 * 16) / 5, 16, 190
    for i in range(5):
        x = x0 + i * (w_ + gap); d.rounded_rectangle((x, y, x + w_, y + 10), radius=5, fill=(230, 218, 206, 255))
        f = 1 if i < idx else (k if i == idx else 0)
        if f > 0: d.rounded_rectangle((x, y, x + max(10, w_ * f), y + 10), radius=5, fill=ACC + (255,))

# ---------- A: gancho ----------
PHOTO = Image.open(f"{AD}/hidragloss/labios_limpio.png").convert("RGB")
def photo_panel(fr, k, y0, h, z0=1.0, z1=1.12, focus=(0.55, 0.5), a=1.0):
    z = z0 + (z1 - z0) * k; sc = max(W * z / PHOTO.width, h * z / PHOTO.height)
    img = PHOTO.resize((int(PHOTO.width * sc), int(PHOTO.height * sc)), Image.BICUBIC)
    cx = (img.width - W) * focus[0]; cy = (img.height - h) * focus[1]
    crop = img.crop((int(cx), int(cy), int(cx) + W, int(cy) + h)).convert("RGBA")
    m = Image.new("L", (W, h), 255); dm = ImageDraw.Draw(m)
    for i in range(90): dm.line((0, i, W, i), fill=int(255 * i / 90))
    crop.putalpha(m.point(lambda v: int(v * a))); fr.alpha_composite(crop, (0, y0))
A_Q = text_img("¿Sabías que...?", SER(84), INK)
A_N = glow(gradient_text("5", PB(330)), GLOWC, 34, 0.7)
A_T = text_img("curiosidades", PB(104), INK)
A_K = kicker("sobre tus labios")
A_L = lips_img(150)
def scene_A(fr, lt):
    photo_panel(fr, clamp(lt / 5.0), 1240, 680, 1.0, 1.12, a=ease((lt - 0.2) / 0.6))
    put(fr, A_Q, W / 2, 330, ease(lt / 0.45), 0.9 + 0.1 * back(lt / 0.45))
    lt = lt * 1.6   # gancho mais rápido
    p = (lt - 0.6) / 0.45; put(fr, A_N, W / 2 - 250, 690, ease(p), 1.3 - 0.3 * back(p))
    put(fr, A_L, W / 2 + 170, 640, ease((lt - 0.9) / 0.4), (0.7 + 0.3 * back((lt - 0.9) / 0.4)) * (1 + 0.03 * math.sin(max(lt - 1.3, 0) * 4)))
    put(fr, A_T, W / 2, 900, ease((lt - 1.2) / 0.4), 1.12 - 0.12 * back((lt - 1.2) / 0.4))
    put(fr, A_K, W / 2, 1020, ease((lt - 1.6) / 0.4))

# ---------- curiosidades (estrutura comum) ----------
FACTS = [
    dict(head="Tus labios casi no tienen glándulas de grasa", body="Tampoco tienen glándulas de sudor: no producen su propia protección.", chip="por eso se resecan tan rápido"),
    dict(head="Su piel es mucho más fina que la del rostro", body="Los vasos sanguíneos se transparentan: por eso los labios son rojos.", chip="y sufren más con el sol y el frío"),
    dict(head="Tu huella de labios es única", body="Como las huellas dactilares, nadie tiene el mismo patrón de surcos.", chip="su estudio se llama queiloscopia"),
    dict(head="Son una de las zonas más sensibles del cuerpo", body="Concentran una enorme cantidad de terminaciones nerviosas.", chip="por eso un beso se siente tanto"),
    dict(head="El colágeno empieza a bajar desde los 25", body="Con los años, los labios pierden volumen, contorno e hidratación.", chip="la buena noticia: se puede estimular"),
]
for i, f in enumerate(FACTS):
    f["k"] = kicker(f"Curiosidad {i + 1:02d} / 05")
    f["num"] = glow(gradient_text(f"{i + 1:02d}", PB(120)), GLOWC, 22, 0.6)
    f["lines"] = [text_img(l, PB(70), INK) for l in wrap_bal(f["head"], PB(70), 900)]
    f["blines"] = [text_img(l, SER(48), (70, 60, 58)) for l in wrap_bal(f["body"], SER(48), 880)]
    f["pill"] = pill(f["chip"], PS(36), ACC, None, WHITE, glowc=GLOWC)
FT0, FLEN = 5.0, 10.0
IL_Y = 1030   # centro da ilustração
def fact_frame(fr, i, lt, ill):
    f = FACTS[i]; progress(fr, i, clamp(lt / FLEN))
    put(fr, f["k"], W / 2, 270, ease(lt / 0.4))
    y = 360
    for j, l in enumerate(f["lines"]):
        p = (lt - 0.25 - j * 0.18) / 0.4; put(fr, l, W / 2, y + l.height / 2 + (1 - ease(p)) * 26, ease(p)); y += 88
    ill(fr, lt)
    y = 1390
    for j, l in enumerate(f["blines"]):
        put(fr, l, W / 2, y + (1 - ease((lt - 3.2 - j * 0.2) / 0.5)) * 20, ease((lt - 3.2 - j * 0.2) / 0.5)); y += 68
    p = (lt - 5.2) / 0.4; c = f["pill"].rotate(-2, resample=Image.BICUBIC, expand=True)
    put(fr, c, W / 2, 1640, ease(p), (0.85 + 0.15 * back(p)) * (1 + 0.015 * math.sin(max(lt - 5.6, 0) * 4)))

# 1: glândulas (dois tiles "grasa" e "sudor" riscados)
def gland_tile(label, icon):
    s = 300; im = Image.new("RGBA", (s, s + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, s - 1, s - 1), radius=50, fill=CARD + (255,), outline=EDGE + (255,), width=3)
    cx, cy = s / 2, s / 2
    if icon == "drop":
        d.polygon([(cx, cy - 92), (cx - 58, cy + 8), (cx + 58, cy + 8)], fill=(236, 190, 120, 255)); d.ellipse((cx - 60, cy - 32, cx + 60, cy + 82), fill=(236, 190, 120, 255))
        d.ellipse((cx - 30, cy + 2, cx - 8, cy + 34), fill=(255, 240, 210, 255))
    else:
        for dx, dy, r in ((-50, -20, 34), (40, -40, 26), (10, 40, 40)):
            d.polygon([(cx + dx, cy + dy - r * 1.7), (cx + dx - r * 0.95, cy + dy + 0.1 * r), (cx + dx + r * 0.95, cy + dy + 0.1 * r)], fill=(150, 196, 226, 255))
            d.ellipse((cx + dx - r, cy + dy - r * 0.6, cx + dx + r, cy + dy + r * 1.2), fill=(150, 196, 226, 255))
    t = text_img(label, PS(40), GRAY); im.alpha_composite(t, ((s - t.width) // 2, s + 10)); return im
G_T = [gland_tile("grasa", "drop"), gland_tile("sudor", "sweat")]
X_MARK = Image.new("RGBA", (180, 180), (0, 0, 0, 0)); _d = ImageDraw.Draw(X_MARK); _d.ellipse((0, 0, 179, 179), fill=ACC + (255,))
_d.line((55, 55, 125, 125), fill=WHITE + (255,), width=16); _d.line((125, 55, 55, 125), fill=WHITE + (255,), width=16); X_MARK = glow(X_MARK.resize((110, 110), Image.LANCZOS), GLOWC, 16, 0.8)
def ill_1(fr, lt):
    for k, x in enumerate((W / 2 - 190, W / 2 + 190)):
        p = (lt - 0.9 - k * 0.25) / 0.4; put(fr, G_T[k], x, IL_Y, ease(p), 0.85 + 0.15 * back(p))
        q = (lt - 1.9 - k * 0.35) / 0.35; put(fr, X_MARK, x + 115, IL_Y - 150, ease(q), 0.6 + 0.4 * back(q))

# 2: camadas (rosto até 16 vs lábios 3–5)
L2_A = text_img("rostro", PS(40), GRAY); L2_B = text_img("labios", PS(40), ACC2)
N2_A = text_img("hasta 16 capas", PB(44), INK); N2_B = gradient_text("3 a 5 capas", PB(44))
def ill_2(fr, lt):
    d = ImageDraw.Draw(fr); base = IL_Y + 230; lh, gap, wd = 22, 7, 300
    for col, (cx, n, c0, c1, lab, num) in enumerate(((W / 2 - 200, 16, (232, 214, 198), (214, 190, 170), L2_A, N2_A), (W / 2 + 200, 4, (246, 196, 208), (214, 120, 146), L2_B, N2_B))):
        t0 = 0.9 + col * 0.25; k = clamp((lt - t0) / (1.6 if n > 8 else 0.6)); shown = int(round(n * ease(k)))
        if lt < t0: continue
        for j in range(shown):
            y = base - (j + 1) * (lh + gap); m = j / max(n - 1, 1); c = tuple(int(c0[q] + (c1[q] - c0[q]) * m) for q in range(3))
            d.rounded_rectangle((cx - wd / 2, y, cx + wd / 2, y + lh), radius=9, fill=c + (255,))
        if col == 1 and shown:   # vasos sanguíneos visíveis logo acima
            pv = clamp((lt - 2.2) / 0.8); y = base - shown * (lh + gap) - 34
            pts = [(cx - wd / 2 + 10 + q * 7, y + 10 * math.sin(q * 0.55)) for q in range(int(40 * pv))]
            if len(pts) > 1: d.line(pts, fill=(200, 60, 90, 255), width=6, joint="curve")
        put(fr, lab, cx, base + 40, ease((lt - t0) / 0.4))
        put(fr, num, cx, base - 16 * (lh + gap) - 70, ease((lt - t0 - (1.4 if n > 8 else 0.5)) / 0.4))

# 3: impressão labial (sulcos desenhados progressivamente)
L3 = lips_img(330, fill=True, stroke=None)
def lip_print_lines():
    """Linhas verticais (sulcos) dentro dos lábios, em coordenadas da imagem L3."""
    a = 330; cx, cy = L3.width / 2, 40 + 0.48 * a; up, lo, mid = lip_paths(a, cx, cy)
    m = Image.new("L", L3.size, 0); dm = ImageDraw.Draw(m); dm.polygon(up + mid[::-1], fill=255); dm.polygon(lo + mid, fill=255)
    rnd = random.Random(11); lines = []
    for q in range(34):
        x = cx - 0.92 * a + q * (1.84 * a / 33) + rnd.uniform(-6, 6); tilt = (x - cx) / a * 14
        for top, sgn in ((True, -1), (False, 1)):
            seg = [(x + tilt * s * sgn + rnd.uniform(-2, 2), cy + sgn * (10 + s * 9)) for s in range(30)]
            seg = [p for p in seg if 0 <= p[0] < m.width and 0 <= p[1] < m.height and m.getpixel((int(p[0]), int(p[1]))) > 0]
            if len(seg) > 2: lines.append(seg)
    rnd.shuffle(lines); return lines
P3 = lip_print_lines()
def ill_3(fr, lt):
    p = ease((lt - 0.9) / 0.5); put(fr, L3, W / 2, IL_Y - 10, p, 0.9 + 0.1 * back((lt - 0.9) / 0.5))
    k = clamp((lt - 1.6) / 1.6)
    if k <= 0 or p < 0.99: return
    layer = Image.new("RGBA", L3.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for ln in P3[:int(len(P3) * k)]: d.line(ln, fill=(150, 50, 80, 170), width=4, joint="curve")
    fr.alpha_composite(layer, (int(W / 2 - L3.width / 2), int(IL_Y - 10 - L3.height / 2)))
    # lupa
    q = ease((lt - 2.4) / 0.5)
    if q > 0:
        d = ImageDraw.Draw(fr); mx, my = W / 2 + 230 + (1 - q) * 80, IL_Y - 140
        d.ellipse((mx - 80, my - 80, mx + 80, my + 80), outline=INK + (int(255 * q),), width=12)
        d.line((mx + 56, my + 56, mx + 130, my + 130), fill=INK + (int(255 * q),), width=22)

# 4: sensibilidade (pontos nervosos pulsando)
L4 = lips_img(300)
rnd4 = random.Random(4); NERV = [(rnd4.uniform(-280, 280), rnd4.uniform(-120, 150), rnd4.uniform(0, 6.28)) for _ in range(40)]
def ill_4(fr, lt):
    p = (lt - 0.9) / 0.5; put(fr, L4, W / 2, IL_Y, ease(p), 0.9 + 0.1 * back(p))
    d = ImageDraw.Draw(fr); k = clamp((lt - 1.6) / 1.5)
    for j, (x, y, ph) in enumerate(NERV[:int(len(NERV) * k)]):
        s = 0.5 + 0.5 * math.sin(lt * 5 + ph); r = 5 + 4 * s; a = int(150 + 100 * s)
        d.ellipse((W / 2 + x - r, IL_Y - 30 + y - r, W / 2 + x + r, IL_Y - 30 + y + r), fill=(255, 246, 250, a))
    for j in range(3):   # ondas
        ph = ((lt - 2.0) * 0.8 + j / 3) % 1
        if lt > 2.0:
            R = 300 + 260 * ph; a = int(130 * (1 - ph))
            d.ellipse((W / 2 - R, IL_Y - R * 0.62, W / 2 + R, IL_Y + R * 0.62), outline=ACC + (a,), width=4)

# 5: colágeno caindo (gráfico)
C5 = card(860, 470)
AGES = ["20", "30", "40", "50", "60"]; AGE_I = [text_img(a, PM(30), GRAY) for a in AGES]
C5_K = text_img("colágeno", PS(32), GRAY); C5_P = pill("≈ −1% al año", PB(36), SOFT, ACC, ACC2, glowc=(244, 200, 212))
def ill_5(fr, lt):
    p = ease((lt - 0.8) / 0.45); cx0, cy0 = W / 2 - C5.width / 2, IL_Y - C5.height / 2
    put(fr, C5, W / 2, IL_Y + (1 - p) * 30, p)
    if p < 0.99: return
    d = ImageDraw.Draw(fr); gx0, gx1, gy0, gy1 = W / 2 - 340, W / 2 + 340, IL_Y - 150, IL_Y + 130
    d.line((gx0, gy1, gx1, gy1), fill=EDGE + (255,), width=3)
    fr.alpha_composite(C5_K, (int(gx0 - 4), int(gy0 - 60)))
    for j, im in enumerate(AGE_I): fr.alpha_composite(im, (int(gx0 + j * (gx1 - gx0) / 4 - im.width / 2), int(gy1 + 12)))
    k = clamp((lt - 1.3) / 2.0); pts = []
    for q in range(int(120 * k) + 1):
        u = q / 120; x = gx0 + u * (gx1 - gx0); v = 1.0 if u < 0.12 else 1 - 0.85 * ((u - 0.12) / 0.88) ** 0.9
        pts.append((x, gy1 - 20 - v * (gy1 - gy0 - 40)))
    if len(pts) > 1:
        poly = pts + [(pts[-1][0], gy1), (gx0, gy1)]; ar = Image.new("RGBA", fr.size, (0, 0, 0, 0)); ImageDraw.Draw(ar).polygon(poly, fill=ACC + (45,)); fr.alpha_composite(ar)
        d.line(pts, fill=ACC + (255,), width=8, joint="curve"); x, y = pts[-1]; d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=WHITE + (255,), outline=ACC + (255,), width=6)
    q = (lt - 2.6) / 0.4; put(fr, C5_P, W / 2 + 160, IL_Y - 110, ease(q), 0.85 + 0.15 * back(q))

ILLS = [ill_1, ill_2, ill_3, ill_4, ill_5]

# ---------- G: final ----------
m = Image.open(f"{AD}/logo_bblips_mask.png").getchannel("A"); lw = 500; m = m.resize((lw, int(m.height * lw / m.width)), Image.LANCZOS)
LOGO = Image.new("RGBA", m.size, INK + (255,)); LOGO.putalpha(m); LOGO = glow(LOGO, (240, 200, 210), 20, 0.4)
G_K = kicker("Guárdalo y compártelo")
G_S = text_img("Cuida tus labios con quien sabe", SER(52), INK)
G_P = pill("Reserva tu cita", PB(46), INK, None, (250, 244, 238), dot=False, pad=(60, 26), glowc=(236, 190, 204))
G_H = text_img("@BRUNABORGESESTETIC", MONO(30), (176, 150, 158), track=3)
def scene_G(fr, lt):
    put(fr, G_K, W / 2, 470, ease(lt / 0.4))
    put(fr, LOGO, W / 2, 760, ease((lt - 0.2) / 0.6), 0.92 + 0.08 * ease((lt - 0.2) / 0.6))
    put(fr, G_S, W / 2, 1080, ease((lt - 0.7) / 0.5))
    p = (lt - 1.1) / 0.4; put(fr, G_P, W / 2, 1240, ease(p), (0.8 + 0.2 * back(p)) * (1 + 0.02 * math.sin(max(lt - 1.5, 0) * 4)))
    put(fr, G_H, W / 2, 1380, ease((lt - 1.5) / 0.4))

SCENES = [(0.0, FT0, "A")] + [(FT0 + i * FLEN, FT0 + (i + 1) * FLEN, i) for i in range(5)] + [(FT0 + 5 * FLEN, DUR, "G")]
def render_scene(name, t, t0):
    fr = BGI.copy(); lt = t - t0
    if name == "A": scene_A(fr, lt)
    elif name == "G": scene_G(fr, lt)
    else: fact_frame(fr, name, lt, ILLS[name])
    return fr

# efeitos sonoros
sfx(0.0, "pop"); sfx(0.38, "whoosh"); sfx(0.75, "pop2")
for s0, _, n in SCENES[1:]: sfx(s0, "whoosh")
for i in range(5):
    s0 = FT0 + i * FLEN; sfx(s0 + 0.9, "pop"); sfx(s0 + 5.2, "pop2")
sfx(FT0 + 1.9, "pop2"); sfx(FT0 + 2.25, "pop2")
for j in range(16): sfx(FT0 + FLEN + 0.9 + j * 0.1, "tick")
for j in range(4): sfx(FT0 + FLEN + 1.15 + j * 0.15, "tick")
for j in range(20): sfx(FT0 + 2 * FLEN + 1.6 + j * 0.08, "tick")
sfx(FT0 + 3 * FLEN + 2.0, "pop2")
sfx(FT0 + 4 * FLEN + 2.6, "pop2")
sfx(FT0 + 5 * FLEN + 1.1, "pop2")
if os.environ.get("SFX_OUT"): json.dump(sorted(SFX), open(os.environ["SFX_OUT"], "w"))

XF = 0.28; out = sys.stdout.buffer
prev = [float(x) for x in os.environ.get("PREV_TS", "3,9,19,29,39,49,58").split(",")] if PREVIEW else None
for n in range(int(round(DUR * FPS))):
    t = n / FPS
    if PREVIEW and not any(abs(t - pt) < 0.5 / FPS for pt in prev): continue
    i = max(k for k, s in enumerate(SCENES) if s[0] <= t); s0, s1, nm = SCENES[i]
    fr = render_scene(nm, t, s0)
    if i > 0 and t - s0 < XF:
        p0, _, pn = SCENES[i - 1]; fr = Image.blend(render_scene(pn, t, p0), fr, ease((t - s0) / XF))
    if n < 6: fr = Image.blend(Image.new("RGBA", (W, H), BG + (255,)), fr, n / 6)
    if PREVIEW: fr.convert("RGB").save(f"{PREVIEW}/n{t:05.2f}.png")
    else: out.write(fr.convert("RGB").tobytes())
