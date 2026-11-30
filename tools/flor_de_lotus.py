"""Vídeo "Atendimentos da Flor de Lótus" — vertical 1080x1920@30, texto animado + flor de lótus desenhada.
Uso: flor_de_lotus.py FONTS_DIR - [PREVIEW_DIR]   (sem preview: frames RGB24 em stdout)
Env: ENDERECO="Rua ..., 123 – Bairro, Cidade"  TELEFONE="(00) 00000-0000"  PREV_TS="1,5,12"
Fontes (fontsource/npm): playfair-display-latin-600-normal.woff, playfair-display-latin-500-italic.woff,
poppins-latin-{400,500,600}-normal.woff, great-vibes-latin-400-normal.woff"""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = sys.argv[1]; AD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "flor_de_lotus"); PREVIEW = sys.argv[3] if len(sys.argv) > 3 else None
ENDERECO = os.environ.get("ENDERECO", "Rua Minas Gerais, nº 1188 – Centro\nCristalina – GO")
TELEFONE = os.environ.get("TELEFONE", "(61) 99255-1874")
INSTAGRAM = os.environ.get("INSTAGRAM", "@flordelotusvestidos")
W, H, FPS = 1080, 1920, 30
BG = (250, 245, 241); INK = (62, 42, 56); GRAY = (124, 108, 116); ROSE = (196, 126, 126); ROSE_D = (158, 88, 92)
ROSE_L = (247, 222, 230); GOLD = (186, 150, 96); EDGE = (232, 214, 206); WHITE = (255, 255, 255); PLUM = (74, 46, 66)

# cenas: (início, fim)
SC = [(0.0, 4.6), (4.6, 11.0), (11.0, 17.6), (17.6, 25.0), (25.0, 30.4), (30.4, 38.0)]
DUR = SC[-1][1]

def F(n, s): return ImageFont.truetype(f"{FD}/{n}", s)
SER = lambda s: F("playfair-display-latin-600-normal.woff", s)
SERI = lambda s: F("playfair-display-latin-500-italic.woff", s)
SCRIPT = lambda s: F("great-vibes-latin-400-normal.woff", s)
PR = lambda s: F("poppins-latin-400-normal.woff", s); PM = lambda s: F("poppins-latin-500-normal.woff", s); PS = lambda s: F("poppins-latin-600-normal.woff", s)

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back(x): x = min(max(x, 0), 1); c = 1.5; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def alpha(im, k):
    if k >= 0.999: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * k))); return im
def text_img(t, font, fill, track=0, align="center", spacing=14):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    if "\n" in t or not track:
        bb = d.multiline_textbbox((0, 0), t, font=font, spacing=spacing, align=align)
        bb = [int(math.floor(bb[0])), int(math.floor(bb[1])), int(math.ceil(bb[2])), int(math.ceil(bb[3]))]
        im = Image.new("RGBA", (bb[2] - bb[0] + 24, bb[3] - bb[1] + 24), (0, 0, 0, 0))
        ImageDraw.Draw(im).multiline_text((12 - bb[0], 12 - bb[1]), t, font=font, fill=fill + (255,), spacing=spacing, align=align); return im
    w = int(sum(d.textlength(c, font=font) + track for c in t)) + 8; asc, de = font.getmetrics()
    im = Image.new("RGBA", (w, asc + de + 8), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = 4
    for c in t: dd.text((x, 4), c, font=font, fill=fill + (255,)); x += d.textlength(c, font=font) + track
    return im
def fit_text(t, fontf, size, fill, maxw, **kw):
    while True:
        im = text_img(t, fontf(size), fill, **kw)
        if im.width <= maxw or size <= 20: return im
        size -= 2
def soft_shadow(im, r=22, s=0.28, col=(170, 130, 140), pad=40):
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(im, (pad, pad + 8))
    a = big.getchannel("A").filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * s))
    sh = Image.new("RGBA", big.size, col + (0,)); sh.putalpha(a); sh.alpha_composite(im, (pad, pad)); return sh
def card(inner, padx=56, pady=40, fill=WHITE, radius=36):
    w, h = inner.width + 2 * padx, inner.height + 2 * pady; c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(c).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=fill + (248,), outline=EDGE + (255,), width=2)
    c.alpha_composite(inner, (padx, pady)); return soft_shadow(c)
def stack(items, gap=18, align="center"):
    w = max(i.width for i in items); h = sum(i.height for i in items) + gap * (len(items) - 1)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); y = 0
    for i in items:
        x = (w - i.width) // 2 if align == "center" else 0; im.alpha_composite(i, (x, y)); y += i.height + gap
    return im
def row(items, gap=20):
    w = sum(i.width for i in items) + gap * (len(items) - 1); h = max(i.height for i in items)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); x = 0
    for i in items: im.alpha_composite(i, (x, (h - i.height) // 2)); x += i.width + gap
    return im
def kicker(t, col=ROSE_D):
    tx = text_img(t.upper(), PS(28), col, track=5); line = Image.new("RGBA", (70, 4), col + (255,))
    return row([line, tx, line], 22)
def pill(t, fill=ROSE, txt=WHITE, font=None):
    tx = text_img(t, font or PM(40), txt); w, h = tx.width + 60, tx.height + 18
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fill + (255,))
    im.alpha_composite(tx, (30, (h - tx.height) // 2)); return im

# ---------- ícones (desenhados em 2x) ----------
SS = 3
def icon_canvas(sz): im = Image.new("RGBA", (sz * SS, sz * SS), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def icon_fin(im, sz): return im.resize((sz, sz), Image.LANCZOS)
def ico_clock(col=ROSE_D, sz=64):
    im, d = icon_canvas(sz); s = SS; w = int(5 * s); r = sz * s / 2 - w
    c = sz * s / 2; d.ellipse((c - r, c - r, c + r, c + r), outline=col + (255,), width=w)
    d.line((c, c, c, c - r * 0.6), fill=col + (255,), width=w); d.line((c, c, c + r * 0.45, c + r * 0.2), fill=col + (255,), width=w)
    return icon_fin(im, sz)
def ico_cal(col=ROSE_D, sz=64):
    im, d = icon_canvas(sz); s = SS; w = int(5 * s); m = 6 * s; Z = sz * s
    d.rounded_rectangle((m, m + 6 * s, Z - m, Z - m), radius=8 * s, outline=col + (255,), width=w)
    d.line((m, m + 20 * s, Z - m, m + 20 * s), fill=col + (255,), width=w)
    for x in (0.32, 0.68): d.line((Z * x, m, Z * x, m + 12 * s), fill=col + (255,), width=w)
    return icon_fin(im, sz)
def ico_pin(col=ROSE_D, sz=64):
    im, d = icon_canvas(sz); s = SS; Z = sz * s; c = Z / 2; r = Z * 0.3
    pts = [(c + r * math.cos(a), Z * 0.38 + r * math.sin(a)) for a in [math.radians(160 + i * 220 / 40) for i in range(41)]] + [(c, Z * 0.94)]
    pts = [(c + r * math.cos(math.radians(a)), Z * 0.38 + r * math.sin(math.radians(a))) for a in range(150, 391, 4)] + [(c, Z * 0.94)]
    d.polygon(pts, fill=col + (255,)); ri = r * 0.4; d.ellipse((c - ri, Z * 0.38 - ri, c + ri, Z * 0.38 + ri), fill=WHITE + (255,))
    return icon_fin(im, sz)
def ico_phone(col=ROSE_D, sz=64):
    im, d = icon_canvas(sz); s = SS; Z = sz * s
    d.rounded_rectangle((Z * 0.27, Z * 0.06, Z * 0.73, Z * 0.94), radius=9 * s, fill=col + (255,))
    d.rounded_rectangle((Z * 0.33, Z * 0.16, Z * 0.67, Z * 0.76), radius=3 * s, fill=WHITE + (255,))
    d.ellipse((Z * 0.46, Z * 0.81, Z * 0.54, Z * 0.89), fill=WHITE + (255,)); return icon_fin(im, sz)
def ico_insta(col=ROSE_D, sz=64):
    im, d = icon_canvas(sz); s = SS; Z = sz * s; w = int(5 * s); m = 5 * s
    d.rounded_rectangle((m, m, Z - m, Z - m), radius=16 * s, outline=col + (255,), width=w)
    r = Z * 0.2; d.ellipse((Z / 2 - r, Z / 2 - r, Z / 2 + r, Z / 2 + r), outline=col + (255,), width=w)
    r2 = 3.5 * s; d.ellipse((Z * 0.74 - r2, Z * 0.26 - r2, Z * 0.74 + r2, Z * 0.26 + r2), fill=col + (255,)); return icon_fin(im, sz)
def ico_check(col=ROSE, sz=52):
    im, d = icon_canvas(sz); s = SS; Z = sz * s; d.ellipse((0, 0, Z - 1, Z - 1), fill=col + (255,))
    d.line([(Z * 0.28, Z * 0.52), (Z * 0.44, Z * 0.68), (Z * 0.73, Z * 0.35)], fill=WHITE + (255,), width=int(5 * s), joint="curve")
    return icon_fin(im, sz)
def ico_screen(col=ROSE_D, sz=64):
    im, d = icon_canvas(sz); s = SS; Z = sz * s; w = int(5 * s)
    d.rounded_rectangle((Z * 0.06, Z * 0.14, Z * 0.94, Z * 0.7), radius=6 * s, outline=col + (255,), width=w)
    d.line((Z * 0.36, Z * 0.86, Z * 0.64, Z * 0.86), fill=col + (255,), width=w); d.line((Z * 0.5, Z * 0.7, Z * 0.5, Z * 0.86), fill=col + (255,), width=w)
    return icon_fin(im, sz)

# ---------- flor de lótus com traço progressivo ----------
def catmull(pts, n=22, closed=False):
    out = []; L = len(pts); rng = range(L) if closed else range(L - 1)
    for i in rng:
        p0 = pts[(i - 1) % L] if closed else pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[(i + 1) % L]; p3 = pts[(i + 2) % L] if closed else pts[min(i + 2, L - 1)]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[0] if closed else pts[-1]); return out
def plen(p): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:]))
def partial(p, k):
    if k >= 1: return p
    Lk = plen(p) * k; out = [p[0]]; acc = 0
    for a, b in zip(p, p[1:]):
        s = math.hypot(b[0] - a[0], b[1] - a[1])
        if acc + s >= Lk:
            r = (Lk - acc) / s if s else 0; out.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)); break
        out.append(b); acc += s
    return out
def petal(ang, L, Wd, base=(0, 0)):
    a = math.radians(ang); bx, by = base
    pts = catmull([(0, 0), (Wd, -L * 0.42), (Wd * 0.35, -L * 0.85), (0, -L), (-Wd * 0.35, -L * 0.85), (-Wd, -L * 0.42)], closed=True)
    return [(bx + x * math.cos(a) - y * math.sin(a), by + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
LOTUS = [  # (ângulo, comprimento, largura, cor de preenchimento, ordem)
    (-72, 150, 48, (240, 200, 214)), (72, 150, 48, (240, 200, 214)),
    (-44, 205, 60, (236, 186, 204)), (44, 205, 60, (236, 186, 204)),
    (-18, 245, 66, (230, 168, 192)), (18, 245, 66, (230, 168, 192)), (0, 270, 70, (222, 150, 178)),
]
def draw_lotus(k, sz=520, line=ROSE_D, fillk=None, water=True):
    """k: 0..1 progresso do traço; fillk: 0..1 preenchimento"""
    fillk = k if fillk is None else fillk; S = 2 * sz / 560; Z = sz * 2
    im = Image.new("RGBA", (Z, Z), (0, 0, 0, 0)); d = ImageDraw.Draw(im); base = (280, 560 * 0.72)
    n = len(LOTUS)
    for i, (ang, L, Wd, col) in enumerate(LOTUS):
        ki = min(max(k * (n + 2) / 3 - i * (n - 1) / (n * 3 / 1.0) * 0 - i * 0.45, 0), 1)
        ki = ease(min(max((k - i * 0.07) / 0.5, 0), 1))
        p = petal(ang, L, Wd, base)
        fk = ease(min(max((fillk - 0.35 - i * 0.04) / 0.45, 0), 1))
        if fk > 0:
            Lyr = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(Lyr).polygon([(x * S, y * S) for x, y in p], fill=col + (int(235 * fk),)); im.alpha_composite(Lyr)
        q = partial(p, ki)
        if len(q) > 1: d.line([(x * S, y * S) for x, y in q], fill=line + (255,), width=max(2, int(5 * S)), joint="curve")
    if water:
        wk = ease(min(max((k - 0.5) / 0.5, 0), 1))
        for j, (wl, dy) in enumerate(((210, 26), (140, 52))):
            x0, x1 = base[0] - wl * wk, base[0] + wl * wk
            if wk > 0: d.line([(x0 * S, (base[1] + dy) * S), (x1 * S, (base[1] + dy) * S)], fill=GOLD + (255,), width=max(2, int(4 * S)))
    return im.resize((sz, sz), Image.LANCZOS)

# ---------- logo oficial (gerada por tools/flor_logo.py) ----------
LOGO = Image.open(f"{AD}/logo_full.png"); ICON = Image.open(f"{AD}/logo_icon.png")
def scaled(im, w): return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
LOGO_BIG = scaled(LOGO, 900); LOGO_END = scaled(LOGO, 820); ICON_S = scaled(ICON, 190)
def wipe(im, k):
    """revela a logo da esquerda para a direita, com borda suave"""
    if k >= 1: return im
    w = im.width; edge = 140; x = k * (w + edge) - edge
    g = np.clip((x + edge - np.arange(w)) / edge, 0, 1)
    m = Image.fromarray((np.tile(g, (im.height, 1)) * 255).astype(np.uint8), "L")
    out = im.copy(); out.putalpha(Image.fromarray((np.asarray(im.getchannel("A"), dtype=np.float32) * np.asarray(m) / 255).astype(np.uint8))); return out

# ---------- fundo ----------
def make_bg():
    im = Image.new("RGB", (W, H), BG); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 620, 420, W / 2 + 620, 1560), fill=110)
    im = Image.composite(Image.new("RGB", (W, H), (246, 226, 230)), im, g.filter(ImageFilter.GaussianBlur(240))).convert("RGBA")
    d = ImageDraw.Draw(im); m = 44
    d.rounded_rectangle((m, m, W - m, H - m), radius=40, outline=GOLD + (120,), width=2)
    d.rounded_rectangle((m + 14, m + 14, W - m - 14, H - m - 14), radius=30, outline=GOLD + (60,), width=1)
    return im
BGI = make_bg()
rnd = random.Random(7)
PETALS = [dict(x=rnd.uniform(60, W - 60), y=rnd.uniform(0, H), sp=rnd.uniform(18, 40), r=rnd.uniform(7, 14), ph=rnd.uniform(0, 6.28), rot=rnd.uniform(0, 6.28)) for _ in range(16)]
def petal_sprite(r, ang):
    s = 4; im = Image.new("RGBA", (int(r * 4 * s), int(r * 4 * s)), (0, 0, 0, 0)); c = r * 2 * s
    p = catmull([(0, r * s), (r * 0.7 * s, 0), (0, -r * s), (-r * 0.7 * s, 0)], closed=True)
    p = [(c + x * math.cos(ang) - y * math.sin(ang), c + x * math.sin(ang) + y * math.cos(ang)) for x, y in p]
    ImageDraw.Draw(im).polygon(p, fill=(226, 172, 168, 120)); return im.resize((int(r * 4), int(r * 4)), Image.LANCZOS)
def floating(fr, t):
    for p in PETALS:
        y = (p["y"] + t * p["sp"]) % (H + 80) - 40; x = p["x"] + 26 * math.sin(t * 0.6 + p["ph"])
        sp = petal_sprite(p["r"], p["rot"] + t * 0.4); fr.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2)))

# ---------- elementos das cenas ----------
MAXW = W - 200
def brand_mark(sz=150):
    return draw_lotus(1, sz, water=False)
def scene_elems():
    E = {}
    # 1 — abertura
    E[0] = [
        ("logo", None, 860, 0.15),
        (kicker("Nossos atendimentos"), (W // 2, 1150), 0, 2.2),
        (text_img("Saiba como e quando\nfalar com a gente", SERI(54), GRAY), (W // 2, 1290), 0, 2.7),
    ]
    # 2 — on-line
    info = stack([row([ico_cal(), text_img("Segunda a sexta-feira", PM(46), INK)], 20), row([ico_clock(), text_img("Das 8h às 18h", SER(64), ROSE_D)], 20)], 18)
    E[1] = [
        (ico_screen(ROSE_D, 120), (W // 2, 500), 0, 0.2),
        (kicker("Atendimento on-line"), (W // 2, 640), 0, 0.4),
        (text_img("Pertinho de você,\nonde você estiver", SER(80), INK), (W // 2, 820), 0, 0.7),
        (card(info), (W // 2, 1150), 0, 1.5),
        (text_img("Tire suas dúvidas, peça informações\ne receba orientações sem sair de casa.", PR(38), GRAY), (W // 2, 1440), 0, 2.4),
    ]
    # 3 — presencial
    info = stack([row([ico_cal(), text_img("Segunda a sexta-feira", PM(46), INK)], 20), row([ico_clock(), text_img("Das 13h30 às 17h30", SER(64), ROSE_D)], 20)], 18)
    E[2] = [
        (ICON_S, (W // 2, 450), 0, 0.2),
        (kicker("Atendimento presencial"), (W // 2, 620), 0, 0.4),
        (text_img("Venha nos fazer\numa visita!", SER(84), INK), (W // 2, 800), 0, 0.7),
        (card(info), (W // 2, 1100), 0, 1.5),
        (pill("Sem precisar agendar", ROSE, WHITE, PS(46)), (W // 2, 1320), 0, 2.3),
        (text_img("É só chegar: será um prazer\nreceber você.", SERI(48), GRAY), (W // 2, 1490), 0, 3.0),
    ]
    # 4 — agendados
    items = [row([ico_check(), text_img(t, PM(48), INK)], 22) for t in ("Noivas", "Cerimônias religiosas", "Ajustes")]
    lst = Image.new("RGBA", (max(i.width for i in items), sum(i.height for i in items) + 28 * 2), (0, 0, 0, 0)); y = 0
    for i in items: lst.alpha_composite(i, (0, y)); y += i.height + 28
    E[3] = [
        (ico_cal(ROSE_D, 110), (W // 2, 430), 0, 0.2),
        (kicker("Com hora marcada"), (W // 2, 570), 0, 0.4),
        (text_img("Um momento\nsó seu", SER(88), INK), (W // 2, 750), 0, 0.7),
        (card(lst, padx=70, pady=48), (W // 2, 1080), 0, 1.5),
        (text_img("Agende o seu horário e receba\natenção exclusiva, com todo o cuidado\nque esse momento merece.", PR(38), GRAY), (W // 2, 1400), 0, 2.6),
    ]
    # 5 — horário especial
    E[4] = [
        (ico_clock(ROSE_D, 110), (W // 2, 560), 0, 0.2),
        (kicker("Horário especial"), (W // 2, 700), 0, 0.4),
        (text_img("Não consegue vir\nnos horários acima?", SER(76), INK), (W // 2, 880), 0, 0.7),
        (text_img("Sem problema!", SERI(64), ROSE_D), (W // 2, 1080), 0, 1.6),
        (text_img("Fale com a gente e combinamos\num horário especial para você.", PR(42), GRAY), (W // 2, 1230), 0, 2.2),
    ]
    # 6 — contato
    addr = fit_text(ENDERECO, PM, 40, INK, MAXW - 220) if "\n" not in ENDERECO else text_img(ENDERECO, PM(38), INK, align="left")
    contact = stack([row([ico_pin(), addr], 22), row([ico_phone(), text_img(TELEFONE, PS(50), ROSE_D)], 22), row([ico_insta(), text_img(INSTAGRAM, PM(42), INK)], 22)], 30, align="left")
    E[5] = [
        ("logo_end", None, 640, 0.0),
        (kicker("Esperamos por você"), (W // 2, 900), 0, 1.0),
        (card(contact, padx=56, pady=46), (W // 2, 1180), 0, 1.6),
        (text_img("Seg. a sex. · On-line: 8h às 18h\nPresencial: 13h30 às 17h30", PR(36), GRAY), (W // 2, 1500), 0, 2.4),
    ]
    return E
E = scene_elems()
LOTUS_FINAL = {}

def frame(t):
    fr = BGI.copy(); floating(fr, t)
    for si, (t0, t1) in enumerate(SC):
        if not (t0 - 0.01 <= t < t1 + 0.0): continue
        lt = t - t0; out = ease((t - (t1 - 0.5)) / 0.5) if si < len(SC) - 1 else ease((t - (DUR - 0.8)) / 0.8)
        for im, pos, cy, delay in E[si]:
            k = ease((lt - delay) / 0.7)
            if k <= 0: continue
            vis = k * (1 - out)
            if vis <= 0.003: continue
            if im == "logo":
                lk = ease(min(max((lt - delay) / 2.2, 0), 1)); L = wipe(LOGO_BIG, lk); L = alpha(L, 1 - out)
                fr.alpha_composite(L, (W // 2 - L.width // 2, cy - L.height // 2)); continue
            if im == "logo_end":
                sc = 0.9 + 0.1 * back((lt - delay) / 0.9); L = LOGO_END.resize((int(LOGO_END.width * sc), int(LOGO_END.height * sc)), Image.LANCZOS)
                fr.alpha_composite(alpha(L, vis), (W // 2 - L.width // 2, cy - L.height // 2)); continue
            if im == "lotus":
                lk = min(max((lt - delay) / 2.0, 0), 1); L = draw_lotus(lk, 560); fr.alpha_composite(alpha(L, 1 - out), (W // 2 - 280, cy - 300)); continue
            if im == "lotus_s":
                if "s" not in LOTUS_FINAL: LOTUS_FINAL["s"] = draw_lotus(1, 380)
                L = LOTUS_FINAL["s"]; sc = 0.85 + 0.15 * back((lt - delay) / 0.9)
                L2 = L.resize((int(L.width * sc), int(L.height * sc)), Image.LANCZOS)
                fr.alpha_composite(alpha(L2, vis), (W // 2 - L2.width // 2, cy - L2.height // 2)); continue
            x, y = pos; y = y + (1 - k) * 40 - out * 30
            fr.alpha_composite(alpha(im, vis), (int(x - im.width / 2), int(y - im.height / 2)))
    return fr.convert("RGB")

if PREVIEW:
    os.makedirs(PREVIEW, exist_ok=True)
    for ts in os.environ.get("PREV_TS", "3,9,15,23,29,36").split(","):
        frame(float(ts)).save(f"{PREVIEW}/f_{float(ts):05.1f}.png")
else:
    out = sys.stdout.buffer
    for i in range(int(DUR * FPS)): out.write(frame(i / FPS).tobytes())
