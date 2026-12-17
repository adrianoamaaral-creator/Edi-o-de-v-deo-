"""Série no estilo da marca (sem narração): STORY=vs_aguja | vs_hidragloss | glosario.
Uso: serie_hyaluron.py FONTS_DIR ASSETS_DIR - [PREVIEW_DIR]  (sem preview: frames RGB24 1080x1920@30 em stdout)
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


# ======================= SÉRIE: comparativas + glosario (sem narração) — STORY=vs_aguja | vs_hidragloss | glosario =======================
STORY = os.environ.get("STORY", "vs_aguja")
mm = Image.open(f"{AD}/logo_bblips_mask.png").getchannel("A"); lw = 420; mm = mm.resize((lw, int(mm.height * lw / mm.width)), Image.LANCZOS)
LOGO = Image.new("RGBA", mm.size, INK + (255,)); LOGO.putalpha(mm); E_P = pill("Reserva tu cita", INK, BG, font=PB(46))
def big(t, s=130): return glow(gradient(text_img(t, PB(s), (0, 0, 0))), (240, 190, 204), 28, 0.7)
SFX = [[0.0, "pop"], [0.4, "whoosh"]]

# ---------- ícones ----------
def icon_pen(c, cx, cy, k, s=1.0):
    a = math.radians(-35); R = lambda pts: [(cx + s * (x * math.cos(a) - y * math.sin(a)), cy + s * (x * math.sin(a) + y * math.cos(a))) for x, y in pts]
    c.poly(R([(-150, -28), (80, -28), (80, 28), (-150, 28)]), ROSE, k); c.poly(R([(-150, -28), (-95, -28), (-95, 28), (-150, 28)]), ROSE_D, k)
    for p in (R([(-150, -28), (80, -28), (120, -16), (150, -6), (150, 6), (120, 16), (80, 28), (-150, 28), (-150, -28)]), R([(80, -28), (80, 28)])): c.line(p, k, INK, 5)
def icon_syr(c, cx, cy, k, s=1.0):
    a = math.radians(-38); R = lambda pts: [(cx + s * (x * math.cos(a) - y * math.sin(a)), cy + s * (x * math.sin(a) + y * math.cos(a))) for x, y in pts]
    c.poly(R([(-50, -24), (60, -24), (60, 24), (-50, 24)]), (200, 205, 215), k)
    for p in (R([(-100, -24), (60, -24), (60, 24), (-100, 24), (-100, -24)]), R([(60, 0), (150, 0)]), R([(-100, 0), (-150, 0)]), R([(-150, -28), (-150, 28)])): c.line(p, k, INK, 5)
def icon_gloss(c, cx, cy, k, s=1.0):
    c.d.rounded_rectangle(((cx - 45 * s) * SS, (cy - 110 * s) * SS, (cx + 45 * s) * SS, (cy + 110 * s) * SS), radius=int(30 * s * SS), fill=(250, 232, 236, int(255 * k)), outline=INK + (int(255 * k),), width=5 * SS)
    c.d.rounded_rectangle(((cx - 28 * s) * SS, (cy + 0 * s) * SS, (cx + 28 * s) * SS, (cy + 95 * s) * SS), radius=int(16 * s * SS), fill=ROSE + (int(255 * k),))
    c.d.rounded_rectangle(((cx - 28 * s) * SS, (cy - 96 * s) * SS, (cx + 28 * s) * SS, (cy - 30 * s) * SS), radius=int(14 * s * SS), fill=(236, 190, 200, int(255 * k)))

# ---------- COMPARATIVA ----------
CMP = {
 "vs_aguja": dict(k="Comparativa", t1="Hyaluron Pen", t2="vs.", t3="relleno con aguja", L="Hyaluron Pen", Rn="Con aguja", Lc=ROSE, Rc=BEIGE, Rt=INK,
     icons=(icon_pen, icon_syr),
     rows=[("Técnica", "Presión,\nsin agujas", "Inyección con\naguja o cánula"), ("Sensación", "Presión\nleve", "Pinchazos\n(con anestesia)"),
           ("Resultado", "Volumen sutil\ny natural", "Volumen más marcado\ne instantáneo"), ("Recuperación · similar", "Hinchazón pasajera;\na veces, hematoma", "Hinchazón pasajera;\na veces, hematoma"),
           ("Ideal si…", "Te dan miedo\nlas agujas", "Buscas un cambio\nmás rápido")],
     end=("¿Cuál es para ti?", "Lo vemos en tu\nvaloración personalizada")),
 "vs_hidragloss": dict(k="¿Cuál elegir?", t1="Hidragloss", t2="vs.", t3="Hyaluron Pen", L="Hidragloss", Rn="Hyaluron Pen", Lc=ROSE, Rc=INK, Rt=BG,
     icons=(icon_gloss, icon_pen),
     rows=[("Qué es", "Hidratación\nprofunda", "Ácido hialurónico\nsin agujas"), ("Objetivo", "Glow, textura\ny suavidad", "Volumen\ny contorno"),
           ("Resultado", "Labios lisos\ny luminosos", "Volumen sutil\ny natural"), ("Ideal si…", "Tus labios están\nsecos y sin brillo", "Quieres más volumen\nsin agujas")],
     end=("¿Y si quiero los dos?", "Se pueden complementar:\nlo vemos en tu valoración")),
}
if STORY in CMP:
    C = CMP[STORY]; NR = len(C["rows"]); ROW_DT = 3.1
    T_INTRO = 3.8; T_CMP = 1.2 + NR * ROW_DT + 2.6; T_END = 5.2; DUR = T_INTRO + T_CMP + T_END
    SC = [0.0, T_INTRO, T_INTRO + T_CMP, DUR]
    RT = [(1.2 + k * ROW_DT, 1.45 + k * ROW_DT, 1.75 + k * ROW_DT) for k in range(NR)]
    ET = dict(k=0.0, t=0.3, logo=1.2, pill=1.8)
    if os.environ.get("TIMING"):
        _t = json.load(open(os.environ["TIMING"])); DUR = _t["dur"]; SC = _t["scenes"] + [DUR]; RT = [tuple(r) for r in _t["rows"]]; ET.update(_t.get("end", {}))
    I_K = kicker(C["k"]); I_1 = big(C["t1"], 118); I_2 = text_img(C["t2"], SER(80), INK); I_3 = text_img(C["t3"], PB(76), INK)
    def head(txt, fill, tc):
        tx = text_img(txt, PB(40), tc); w, h = 372, tx.height + 40; im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fill + (255,)); im.alpha_composite(tx, ((w - tx.width) // 2, (h - tx.height) // 2)); return glow(im, (210, 185, 170), 14, 0.35, pad=24)
    HL = head(C["L"], C["Lc"], WHITE); HR = head(C["Rn"], C["Rc"], C["Rt"])
    VS = Image.new("RGBA", (100, 100), (0, 0, 0, 0)); dv = ImageDraw.Draw(VS); dv.ellipse((4, 4, 96, 96), fill=INK + (255,)); dv.text((50, 50), "vs", font=SER(44), fill=BG + (255,), anchor="mm")
    def cell(txt, side):
        tx = text_img(txt, PM(33), INK, spacing=6); w, h = 430, 132; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=((255, 247, 249) if side == 0 else (255, 253, 250)) + (250,), outline=((ROSE if side == 0 else EDGE)) + (255,), width=3)
        im.alpha_composite(tx, ((w - tx.width) // 2, (h - tx.height) // 2)); return glow(im, (210, 185, 170), 12, 0.3, pad=20)
    ROWS = [(kicker(r[0]), cell(r[1], 0), cell(r[2], 1)) for r in C["rows"]]
    RY0, RH = 520, 192 if NR == 5 else 230
    def scene_intro(fr, t):
        put(fr, I_K, W / 2, 420, ease((t - 0.1) / 0.4)); p = (t - 0.3) / 0.45; put(fr, I_1, W / 2, 570, ease(p), 1.15 - 0.15 * back(p))
        put(fr, I_2, W / 2, 710, ease((t - 0.9) / 0.4)); p = (t - 1.2) / 0.45; put(fr, I_3, W / 2, 820, ease(p), 1.1 - 0.1 * back(p))
        c = Canvas(VW, 460); c.blob(240, 230, 190, ROSE_L, ease((t - 1.4) / 0.6), 71); c.blob(660, 230, 190, BEIGE, ease((t - 1.6) / 0.6), 72)
        C["icons"][0](c, 240, 230, ease((t - 1.6) / 0.6), 0.9); C["icons"][1](c, 660, 230, ease((t - 1.8) / 0.6), 0.9)
        put(fr, c.out(), W / 2, 1180); put(fr, VS, W / 2, 1180, ease((t - 2.0) / 0.4))
    def scene_cmp(fr, t):
        lt = t - SC[1]
        p = ease((lt - 0.1) / 0.45); put(fr, HL, 290, 370 + (1 - p) * 20, p); put(fr, HR, 790, 370 + (1 - p) * 20, p); put(fr, VS, W / 2, 370, ease((lt - 0.4) / 0.4))
        for k, (kk, cl, cr) in enumerate(ROWS):
            tl, tL, tR = RT[k]; y = RY0 + k * RH
            put(fr, kk, W / 2, y - 14, ease((lt - tl) / 0.35))
            p = ease((lt - tL) / 0.4); put(fr, cl, 290 - (1 - p) * 40, y + 70, p)
            p = ease((lt - tR) / 0.4); put(fr, cr, 790 + (1 - p) * 40, y + 70, p)
    E_K = kicker(C["end"][0]); E_T = text_img(C["end"][1], SER(64), INK, spacing=8)
    def scene_end(fr, t):
        lt = t - SC[2]; put(fr, E_K, W / 2, 420, ease((lt - ET["k"]) / 0.4)); p = ease((lt - ET["t"]) / 0.45); put(fr, E_T, W / 2, 560 + (1 - p) * 20, p)
        put(fr, LOGO, W / 2, 980, ease((lt - ET["logo"]) / 0.5)); p = (lt - ET["pill"]) / 0.4; put(fr, E_P, W / 2, 1290, ease(p), 0.8 + 0.2 * back(p))
    SCENE_FUN = [scene_intro, scene_cmp, scene_end]
    SFX.append([SC[1], "whoosh"]); SFX.append([SC[2], "whoosh"])
    for k in range(NR): SFX += [[SC[1] + RT[k][0], "pop"], [SC[1] + RT[k][1], "pop2"], [SC[1] + RT[k][2], "pop2"]]
    SFX += [[SC[2] + ET["pill"], "pop2"]]
    PREV_DEFAULT = f"2.5,{SC[1]+5},{SC[2]-0.3},{DUR-1}"

# ---------- GLOSARIO ----------
if STORY == "glosario":
    TERMS = [("Arco de Cupido", "La curva en forma de «M» en el centro\ndel labio superior.", "cupido"),
             ("Bermellón", "La parte roja de los labios,\ndonde la piel es más fina.", "bermellon"),
             ("Comisuras", "Las esquinas de la boca,\ndonde se unen ambos labios.", "comisuras"),
             ("Filtrum", "El canal vertical entre la nariz\ny el labio superior.", "filtrum"),
             ("Surco nasogeniano", "La línea que va de la nariz\na la comisura de la boca.", "surco"),
             ("Ácido hialurónico", "Una molécula que tu cuerpo ya produce:\nretiene agua, hidrata y da volumen.", "acido")]
    TD = 5.0; T_INTRO = 4.0; T_END = 5.0; DUR = T_INTRO + len(TERMS) * TD + T_END
    SC = [0.0] + [T_INTRO + k * TD for k in range(len(TERMS) + 1)] + [DUR]
    TDEF = [1.6] * len(TERMS); ET = dict(k=0.0, t=0.3, logo=1.2, pill=1.8)
    if os.environ.get("TIMING"):
        _t = json.load(open(os.environ["TIMING"])); DUR = _t["dur"]; SC = _t["scenes"] + [DUR]; TDEF = _t["defs"]; ET.update(_t.get("end", {}))
    BASEC = (196, 182, 176)
    def face(t, part):
        c = Canvas(VW, 640); k = ease(t / 0.8); cx, cy = 450, 400
        c.blob(cx, 330, 300, ROSE_L, k * 0.8, 81)
        nose = catmull([(330, 150), (350, 205), (395, 225), (450, 215), (505, 225), (550, 205), (570, 150)])
        up, lo, mid, full = lips_paths(cx, cy, 1.0)
        folds = [catmull([(352, 190), (300, 280), (255, 385), (245, 470)]), catmull([(548, 190), (600, 280), (645, 385), (655, 470)])]
        phil = [[(435, 226), (404, 326)], [(465, 226), (496, 326)]]
        lipfill = (236, 170, 186) if part != "bermellon" else (232, 140, 162)
        c.poly(full, lipfill, k * (1 if part == "bermellon" else 0.55))
        for p in [nose, up, lo, mid] + folds + phil: c.line(p, k, BASEC, 4)
        c.d.ellipse((410 * SS, 206 * SS, 432 * SS, 220 * SS), fill=BASEC + (int(255 * k),)); c.d.ellipse((468 * SS, 206 * SS, 490 * SS, 220 * SS), fill=BASEC + (int(255 * k),))
        h = ease((t - 0.7) / 1.0)
        if part == "cupido": c.line([p for p in up if abs(p[0] - cx) < 0.4 * 190], h, ROSE_D, 10)
        elif part == "bermellon":
            for p in (up, lo): c.line(p, h, ROSE_D, 8)
        elif part == "comisuras":
            for x in (cx - 190, cx + 190):
                c.line([(x + 34 * math.cos(u), cy + 34 * math.sin(u)) for u in [i / 50 * 6.283 for i in range(51)]], h, ROSE_D, 8)
        elif part == "filtrum":
            c.poly([(435, 226), (465, 226), (496, 326), (404, 326)], ROSE, h * 0.5)
            for p in phil: c.line(p, h, ROSE_D, 9)
        elif part == "surco":
            for p in folds: c.line(p, h, ROSE_D, 9)
        return c
    def molecule(t):
        c = Canvas(VW, 640); k = ease(t / 0.8); c.blob(450, 320, 290, ROSE_L, k * 0.8, 82)
        for j in range(5):
            x0 = 210 + j * 120; y0 = 300 + (30 if j % 2 else -30); hk = ease((t - 0.3 - j * 0.15) / 0.5)
            hexa = [(x0 + 52 * math.cos(math.pi / 3 * i + math.pi / 6), y0 + 52 * math.sin(math.pi / 3 * i + math.pi / 6)) for i in range(7)]
            c.poly(hexa[:-1], (250, 232, 236), hk); c.line(hexa, hk, INK, 5)
            if j < 4: c.line([(x0 + 45, y0 + (26 if j % 2 == 0 else -26) * 0.9), (x0 + 75, y0 + (30 if j % 2 == 0 else -30))], hk, INK, 5)
        for j, (dx, dy) in enumerate([(-170, -170), (160, -190), (-200, 150), (190, 160), (0, 210)]):
            dk = ease((t - 1.2 - j * 0.12) / 0.5); x, y = 450 + dx, 320 + dy
            drop = catmull([(x, y - 34), (x + 20, y), (x, y + 18), (x - 20, y)], closed=True); c.poly(drop, (150, 195, 225), dk)
        return c
    I_K = kicker("Glosario"); I_1 = big("Glosario", 140); I_2 = text_img("de tus labios", SER(76), INK); I_3 = pill("6 palabras que escucharás en tu cita", INK, BG, font=PS(36))
    T_IM = [(kicker(f"Glosario · {i + 1}/6"), big(n, 96 if len(n) < 14 else 82), card(text_img(d, PM(38), INK, spacing=10), padx=50, pady=32)) for i, (n, d, _) in enumerate(TERMS)]
    def scene_intro(fr, t):
        put(fr, I_K, W / 2, 380, ease((t - 0.1) / 0.4)); p = (t - 0.3) / 0.45; put(fr, I_1, W / 2, 530, ease(p), 1.15 - 0.15 * back(p))
        put(fr, I_2, W / 2, 680, ease((t - 0.9) / 0.4)); p = (t - 1.4) / 0.4; put(fr, I_3, W / 2, 800, ease(p), 0.85 + 0.15 * back(p))
        put(fr, face(t - 1.2, None).out(), W / 2, 1160, 1.0, 0.9)
    def make_term(i):
        def scene(fr, t):
            lt = t - SC[i + 1]; kk, nm, df = T_IM[i]; part = TERMS[i][2]
            put(fr, kk, W / 2, 250, ease(lt / 0.4)); p = (lt - 0.15) / 0.45; put(fr, nm, W / 2, 390, ease(p), 1.12 - 0.12 * back(p))
            vis = molecule(lt - 0.4) if part == "acido" else face(lt - 0.3, part)
            put(fr, vis.out(), W / 2, 850, 1.0, 0.82); p = ease((lt - TDEF[i]) / 0.45); put(fr, df, W / 2, 1265 + (1 - p) * 24, p)
            d = ImageDraw.Draw(fr)
            for j in range(6):
                x = W / 2 + (j - 2.5) * 46; r = 11 if j == i else 7
                d.ellipse((x - r, 1450 - r, x + r, 1450 + r), fill=(ROSE if j == i else (EDGE if j > i else (214, 170, 182))) + (255,))
        return scene
    E_K = kicker("¿Cuál no conocías?"); E_T = text_img("Cuéntamelo en\ncomentarios", SER(70), INK, spacing=8)
    def scene_end(fr, t):
        lt = t - SC[-2]; put(fr, E_K, W / 2, 420, ease((lt - ET["k"]) / 0.4)); p = ease((lt - ET["t"]) / 0.45); put(fr, E_T, W / 2, 570 + (1 - p) * 20, p)
        put(fr, LOGO, W / 2, 980, ease((lt - ET["logo"]) / 0.5)); p = (lt - ET["pill"]) / 0.4; put(fr, E_P, W / 2, 1290, ease(p), 0.8 + 0.2 * back(p))
    SCENE_FUN = [scene_intro] + [make_term(i) for i in range(len(TERMS))] + [scene_end]
    for j, s0 in enumerate(SC[1:-2]): SFX += [[s0, "whoosh"], [s0 + 0.15, "pop"], [s0 + 1.0, "pop2"], [s0 + TDEF[j], "pop"]]
    SFX += [[SC[-2], "whoosh"], [SC[-2] + ET["pill"], "pop2"]]
    PREV_DEFAULT = ",".join(str(round(s + 3.6, 2)) for s in SC[:-1])

if os.environ.get("DUR_ONLY"): print(DUR); sys.exit(0)
if os.environ.get("SFX_OUT"): json.dump(sorted(SFX), open(os.environ["SFX_OUT"], "w"))
def render(t):
    fr = BGI.copy(); i = max(k for k in range(len(SC) - 1) if SC[k] <= t); SCENE_FUN[i](fr, t); return fr, i
XF = 0.3; out = sys.stdout.buffer
prev = [float(x) for x in os.environ.get("PREV_TS", PREV_DEFAULT).split(",")] if PREVIEW else None
for n in range(int(round(DUR * FPS))):
    t = n / FPS
    if PREVIEW and not any(abs(t - pt) < 0.5 / FPS for pt in prev): continue
    fr, i = render(t)
    if i > 0 and t - SC[i] < XF:
        pf, _ = render(SC[i] - 0.001); fr = Image.blend(pf, fr, ease((t - SC[i]) / XF))
    if n < 6: fr = Image.blend(Image.new("RGBA", (W, H), BG + (255,)), fr, n / 6)
    if PREVIEW: fr.convert("RGB").save(f"{PREVIEW}/{STORY}_{t:05.2f}.png")
    else: out.write(fr.convert("RGB").tobytes())
