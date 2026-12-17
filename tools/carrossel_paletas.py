"""Carrossel educativo 'Mãe dos noivos x madrinhas: combinações de cores' (10 slides 1080x1350).
Estilo: fundo creme, título em serifa forte com palavra em itálico colorida, etiquetas, numeração e 'Arrasta'.
Usa fotos do catálogo (assets/flor_de_lotus) e vestidos ilustrados quando não há foto da cor.
Uso: carrossel_paletas.py PASTA_SAIDA"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets")
FL = os.path.join(A, "flor_de_lotus")
W, H, S = 1080, 1350, 2  # desenho em 2x
BG, INK, GREY = (247, 242, 236), (43, 34, 36), (110, 98, 98)
ACC = (164, 44, 86)          # vinho/magenta da palavra em destaque
SOFT = (238, 227, 220)       # arco/painel
LINE = (206, 188, 180)

def corm(sz, w=700, it=False):
    f = ImageFont.truetype(os.path.join(A, "fonts", "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz * S)
    f.set_variation_by_axes([w]); return f
def inter(sz, b=False):
    return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{'SemiBold' if b else 'Regular'}.otf", sz * S)

def P(*v): return tuple(int(x * S) for x in v)

def rich_line(d, x, y, parts, size, anchor_center=False):
    """parts: [(texto, destaque?)]; destaque = itálico na cor ACC"""
    fs = [(t, corm(size, 600, True) if h else corm(size, 700), ACC if h else INK) for t, h in parts]
    tw = sum(d.textlength(t, font=f) for t, f, _ in fs)
    xx = x * S - (tw / 2 if anchor_center else 0)
    for t, f, c in fs:
        d.text((xx, y * S), t, font=f, fill=c, anchor="ls"); xx += d.textlength(t, font=f)

def pill(d, x, y, text, dark=False, right=False, big=False):
    f = inter(22 if not big else 26, True); tw = d.textlength(text, font=f) / S
    pw, ph = tw + (34 if not big else 50), (40 if not big else 58)
    x0 = x - pw if right else x
    if dark: d.rounded_rectangle(P(x0, y, x0 + pw, y + ph), radius=int(ph * S / 2), fill=INK)
    else: d.rounded_rectangle(P(x0, y, x0 + pw, y + ph), radius=int(ph * S / 2), outline=LINE, width=2 * S)
    d.text(P(x0 + pw / 2, y + ph / 2), text, font=f, fill=(255, 255, 255) if dark else GREY, anchor="mm")
    return pw

def accent_pill(d, x, y, text):
    f = inter(24, True); tw = d.textlength(text, font=f) / S; pw, ph = tw + 44, 52
    d.rounded_rectangle(P(x, y, x + pw, y + ph), radius=ph * S // 2, fill=ACC)
    d.text(P(x + pw / 2, y + ph / 2), text, font=f, fill=(255, 255, 255), anchor="mm")

def header(d, tag, n):
    pill(d, 60, 56, tag)
    pill(d, W - 60, 56, "SALVE ESSE", dark=True, right=True)
    d.text(P(60, H - 50), "@flordelotusvestidos", font=inter(20), fill=GREY, anchor="ls")
    d.text(P(W - 60, H - 50), f"{n:02d} / 10", font=inter(20), fill=GREY, anchor="rs")

def arch_mask(w, h):
    m = Image.new("L", (w, h), 0); md = ImageDraw.Draw(m)
    md.ellipse((0, 0, w, w), fill=255); md.rectangle((0, w // 2, w, h), fill=255)
    return m

_ph = {}
def photo(name):
    if name not in _ph:
        p = os.path.join(FL, "drive", name + ".jpg")
        if not os.path.exists(p): p = os.path.join(FL, name + ".jpg")
        im = Image.open(p).convert("RGB"); im = ImageEnhance.Color(im).enhance(1.05)
        _ph[name] = ImageEnhance.Contrast(im).enhance(1.03)
    return _ph[name]
def photo_arch(base, name, x, y, w, h, cx=.5, cy=.5, hf=1.0):
    im = photo(name); pw, ph = im.size
    ch = hf * ph; cw = ch * w / h
    if cw > pw: cw = pw; ch = cw * h / w
    x0 = min(max(cx * pw - cw / 2, 0), pw - cw); y0 = min(max(cy * ph - ch / 2, 0), ph - ch)
    fr = im.resize((w * S, h * S), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    base.paste(fr, P(x, y), arch_mask(w * S, h * S))

def dress_illu(d, cx, top, s, col):
    """cabide + vestido longo ilustrado (coordenadas em 1x)"""
    dk = tuple(int(v * 0.78) for v in col); hl = tuple(min(255, int(v * 1.12 + 12)) for v in col)
    hc = (150, 124, 104)
    d.arc(P(cx - 22 * s, top - 150 * s, cx + 22 * s, top - 106 * s), 180, 20, fill=hc, width=int(5 * s * S))
    d.line([P(cx, top - 106 * s), P(cx - 120 * s, top - 40 * s), P(cx + 120 * s, top - 40 * s), P(cx, top - 106 * s)], fill=hc, width=int(5 * s * S), joint="curve")
    for k in (-1, 1): d.line([P(cx + k * 52 * s, top), P(cx + k * 64 * s, top - 42 * s)], fill=dk, width=int(5 * s * S))
    d.polygon([P(cx - 70 * s, top), P(cx + 70 * s, top), P(cx + 52 * s, top + 150 * s), P(cx - 52 * s, top + 150 * s)], fill=col)
    d.polygon([P(cx - 52 * s, top + 150 * s), P(cx + 52 * s, top + 150 * s), P(cx + 150 * s, top + 560 * s), P(cx - 150 * s, top + 560 * s)], fill=col)
    d.line([P(cx - 52 * s, top + 150 * s), P(cx + 52 * s, top + 150 * s)], fill=dk, width=int(6 * s * S))
    for k in (-1, 1):
        d.line([P(cx + k * 18 * s, top + 170 * s), P(cx + k * 64 * s, top + 545 * s)], fill=dk, width=int(3 * s * S))
    d.line([P(cx - 30 * s, top + 20 * s), P(cx - 40 * s, top + 120 * s)], fill=hl, width=int(4 * s * S))

def illu_arch(base, d, x, y, w, h, col):
    m = arch_mask(w * S, h * S); panel = Image.new("RGB", (w * S, h * S), SOFT)
    base.paste(panel, P(x, y), m)
    dress_illu(d, x + w / 2, y + h * 0.31, h / 1000, col)

def swatch(d, x, y, col, label):
    d.ellipse(P(x - 22, y - 22, x + 22, y + 22), fill=col, outline=(255, 255, 255), width=3 * S)
    d.text(P(x + 34, y + 1), label, font=inter(22), fill=GREY, anchor="lm")

def wrap(d, text, f, maxw):
    out, line = [], ""
    for w_ in text.split():
        t = (line + " " + w_).strip()
        if d.textlength(t, font=f) / S > maxw and line: out.append(line); line = w_
        else: line = t
    return out + [line]
def para(d, x, y, text, size=30, col=GREY, maxw=W - 120, center=False, lh=1.4, bold=False):
    f = inter(size, bold)
    for ln in wrap(d, text, f, maxw):
        if center: d.text(P(W / 2, y), ln, font=f, fill=col, anchor="ma")
        else: d.text(P(x, y), ln, font=f, fill=col)
        y += size * lh
    return y

def new():
    im = Image.new("RGB", (W * S, H * S), BG); return im, ImageDraw.Draw(im)
def save(im, out, n):
    im.resize((W, H), Image.LANCZOS).save(os.path.join(out, f"{n:02d}.jpg"), quality=94)

# ---------------- slides ----------------
OLIVA, ESMERALDA = (128, 150, 52), (22, 104, 62)

def s01(out):
    im, d = new(); header(d, "PALETAS DE CASAMENTO", 1)
    rich_line(d, 60, 230, [("A MÃE DOS NOIVOS", False)], 82)
    rich_line(d, 60, 318, [("NÃO É ", False), ("madrinha.", True)], 82)
    para(d, 60, 380, "Veja 6 combinações de cores que deixam a mãe em destaque nas fotos, com vestidos da Flor de Lótus.", 28, maxw=470)
    # dois vestidos no mesmo arco: madrinha e mãe
    d2 = d; im.paste(Image.new("RGB", P(460, 760), SOFT), P(560, 360), arch_mask(460 * S, 760 * S))
    dress_illu(d2, 680, 600, 0.62, OLIVA); dress_illu(d2, 900, 600, 0.62, ESMERALDA)
    d.text(P(790, 760), "≠", font=corm(70, 600), fill=ACC, anchor="mm")
    pill(d, 610, 1020, "MADRINHAS");
    f = inter(22, True); d.rounded_rectangle(P(840, 1020, 960, 1060), radius=20 * S, fill=ACC)
    d.text(P(900, 1040), "MÃE", font=f, fill=(255, 255, 255), anchor="mm")
    accent_pill(d, 60, 1180, "Arrasta  →")
    save(im, out, 1)

def s02(out):
    im, d = new(); header(d, "A REGRA DE OURO", 2)
    rich_line(d, 60, 250, [("ELA COMBINA,", False)], 80)
    rich_line(d, 60, 334, [("mas ", True), ("NÃO SE MISTURA.", False)], 80)
    pts = [("1", "Madrinhas", "usam a mesma cor ou a mesma paleta, escolhida pela noiva."),
           ("2", "Mãe dos noivos", "fica na mesma família de cor, num tom diferente, ou num tom que conversa com a paleta."),
           ("3", "O destaque", "vem do tom, do tecido (cetim, brilho, renda) e dos acessórios.")]
    y = 420
    for n, t, txt in pts:
        d.ellipse(P(60, y, 124, y + 64), fill=ACC); d.text(P(92, y + 32), n, font=corm(40, 700), fill=(255, 255, 255), anchor="mm")
        d.text(P(150, y + 26), t, font=corm(46, 700), fill=INK, anchor="ls")
        y = para(d, 150, y + 44, txt, 28, maxw=860) + 36
    # exemplo: madrinhas na mesma cor, mãe num tom mais profundo
    for k in range(3): dress_illu(d, 150 + k * 190, 930, 0.36, OLIVA)
    d.text(P(720, 1030), "+", font=corm(70, 600), fill=ACC, anchor="mm")
    dress_illu(d, 880, 930, 0.36, ESMERALDA)
    pill(d, 245, 1160, "MADRINHAS")
    f = inter(22, True); d.rounded_rectangle(P(820, 1160, 940, 1200), radius=20 * S, fill=ACC)
    d.text(P(880, 1180), "MÃE", font=f, fill=(255, 255, 255), anchor="mm")
    accent_pill(d, W - 60 - 290, 1218, "Veja as combinações  →")
    save(im, out, 2)

COMBOS = [
    # (título madrinhas, cor dest., título mãe, cor dest., lado madrinha, lado mãe, swatches, dica)
    ("verde-oliva", "verde-esmeralda", ("photo", "manequins_verde", .50, .42, .62), ("photo", "verde_brilho", .50, .50, .70),
     [((128, 150, 52), "Oliva"), ((22, 104, 62), "Esmeralda")], "Mesma família de cor, num tom mais profundo e com brilho: ela combina com as madrinhas e se destaca."),
    ("azul-marinho", "marinho + dourado", ("photo", "manequins_azul", .40, .50, .95), ("photo", "madrinha_azul_dourado", .50, .48, .95),
     [((30, 40, 88), "Marinho"), ((200, 166, 96), "Dourado")], "Pode ser o mesmo tom! O que muda é o tecido nobre, como o cetim, e os acessórios dourados."),
    ("fúcsia", "rosé nude", ("photo", "vitrine_vestidos", .50, .52, .92), ("illu", (222, 176, 166)),
     [((170, 24, 84), "Fúcsia"), ((222, 176, 166), "Rosé nude")], "Um tom suave da mesma família deixa a mãe elegante, sem competir com o brilho das madrinhas."),
    ("verde-menta", "azul-marinho", ("photo", "menta_cetim", .50, .56, .88), ("illu", (34, 44, 92)),
     [((178, 222, 200), "Menta"), ((34, 44, 92), "Marinho")], "Tons claros nas madrinhas pedem um tom fechado na mãe: o contraste fica lindo nas fotos."),
    ("terracota", "caramelo", ("illu", (196, 98, 64)), ("illu", (166, 112, 62)),
     [((196, 98, 64), "Terracota"), ((166, 112, 62), "Caramelo")], "Para casamentos de dia e no campo: tons terrosos que conversam entre si, com a mãe num tom mais fechado."),
    ("lilás", "uva", ("illu", (190, 164, 214)), ("illu", (96, 46, 112)),
     [((190, 164, 214), "Lilás"), ((96, 46, 112), "Uva")], "Do lilás ao uva: a mesma cor em versão mais intensa marca a mãe com sofisticação."),
]

def combo(out, i, c):
    n = i + 3; mtit, mae, left, right, sws, tip = c
    im, d = new(); header(d, f"COMBINAÇÃO {i + 1:02d}", n)
    rich_line(d, 60, 200, [("MADRINHAS ", False), (mtit, True)], 62)
    rich_line(d, 60, 274, [("MÃE DOS NOIVOS ", False), (mae, True)], 62)
    for k, side in enumerate((left, right)):
        x = 60 + k * 500
        if side[0] == "photo": photo_arch(im, side[1], x, 330, 460, 640, side[2], side[3], side[4])
        else: illu_arch(im, d, x, 330, 460, 640, side[1])
    pill(d, 60 + 230 - 74, 990, "MADRINHAS")
    f = inter(22, True); d.rounded_rectangle(P(560 + 230 - 110, 990, 560 + 230 + 110, 1030), radius=20 * S, fill=ACC)
    d.text(P(560 + 230, 1010), "MÃE DOS NOIVOS", font=f, fill=(255, 255, 255), anchor="mm")
    d.text(P(540, 650), "→", font=corm(64, 600), fill=ACC, anchor="mm")
    swatch(d, 90, 1086, sws[0][0], sws[0][1]); swatch(d, 590, 1086, sws[1][0], sws[1][1])
    para(d, 60, 1140, tip, 27, col=INK, maxw=960)
    save(im, out, n)

def s09(out):
    im, d = new(); header(d, "PARA A MÃE DOS NOIVOS", 9)
    rich_line(d, 60, 250, [("O QUE ", False), ("evitar", True)], 86)
    itens = [("Branco, off-white e tons muito claros", "são da noiva: deixe esse destaque para ela."),
             ("A mesma cor e o mesmo modelo das madrinhas", "a mãe some no meio do grupo nas fotos."),
             ("Tons que brigam com a paleta", "na dúvida, escolha um tom da mesma família, mais fechado.")]
    y = 420
    for t, txt in itens:
        d.ellipse(P(60, y, 116, y + 56), outline=ACC, width=4 * S)
        d.line([P(76, y + 16), P(100, y + 40)], fill=ACC, width=4 * S); d.line([P(100, y + 16), P(76, y + 40)], fill=ACC, width=4 * S)
        d.text(P(140, y + 22), t, font=corm(42, 700), fill=INK, anchor="ls")
        y = para(d, 140, y + 40, txt, 28, maxw=880) + 95
    d.rounded_rectangle(P(60, y + 10, W - 60, y + 190), radius=28 * S, fill=SOFT)
    rich_line(d, 100, y + 84, [("Dica: ", True), ("traga a paleta da noiva", False)], 44)
    para(d, 100, y + 108, "Na loja a gente monta junto a combinação das madrinhas e da mãe.", 26, maxw=880)
    save(im, out, 9)

def s10(out):
    im, d = new(); header(d, "FLOR DE LÓTUS", 10)
    lg = Image.open(os.path.join(FL, "logo_alpha.png")).convert("RGBA")
    lw = 520 * S; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
    im.paste(lg, (W * S // 2 - lw // 2, 230 * S), lg)
    rich_line(d, W / 2, 500, [("MONTE A PALETA", False)], 70, anchor_center=True)
    rich_line(d, W / 2, 576, [("com a gente.", True)], 70, anchor_center=True)
    para(d, 0, 630, "Vestidos para madrinhas e para a mãe dos noivos, em várias cores, modelos e tamanhos.", 28, maxw=820, center=True)
    rows = ["Rua Minas Gerais, nº 1188 – Centro, Cristalina-GO", "(61) 99255-1874  ·  Seg a sex, 13h30 às 17h30", "@flordelotusvestidos"]
    y = 800
    for r in rows:
        d.text(P(W / 2, y), r, font=inter(28, r.startswith("@")), fill=ACC if r.startswith("@") else INK, anchor="mm"); y += 56
    d.line(P(W / 2 - 80, 760, W / 2 + 80, 760), fill=LINE, width=2 * S)
    f = inter(26, True); t = "Salve e envie para a mãe dos noivos"; tw = d.textlength(t, font=f) / S
    d.rounded_rectangle(P(W / 2 - tw / 2 - 40, 1030, W / 2 + tw / 2 + 40, 1094), radius=32 * S, fill=ACC)
    d.text(P(W / 2, 1062), t, font=f, fill=(255, 255, 255), anchor="mm")
    save(im, out, 10)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    s01(out); s02(out)
    for i, c in enumerate(COMBOS): combo(out, i, c)
    s09(out); s10(out)
    print("ok")
