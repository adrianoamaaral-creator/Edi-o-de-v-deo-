"""Reels dinâmicos a partir de fotos: Ken Burns forte, transições variadas (whip, zoom, flash),
textos animados linha a linha, tela dividida e grade 2x2, granulação de filme e encerramento padrão.
Uso: reel_fotos.py {dia_noite|detalhes_terno|madrinhas} SAIDA.mp4 [--preview DIR]"""
import sys, os, subprocess, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fl_outro

NOME, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets"); FD = os.path.join(A, "fonts")
PH = os.path.join(A, "flor_de_lotus", "drive")
W, H, FPS, XF = 1080, 1920, 30, 0.4
WHITE = (252, 248, 244)
MASC = NOME != "madrinhas"
ACC = (214, 184, 128) if MASC else (238, 214, 168)
KICK = (214, 184, 128) if MASC else (240, 184, 182)

def corm(sz, w=400, it=False):
    f = ImageFont.truetype(os.path.join(FD, "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
def script(s): return ImageFont.truetype(os.path.join(FD, "GreatVibes-Regular.ttf"), s)
def inter(s): return ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", s)
def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def eio(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

# ---------------- textos: cada linha vira uma camada própria (para animar em sequência) ----------------
STYLE = {  # tipo: (fonte, cor, altura da linha, espaçamento entre letras)
    "kick": (lambda: inter(25), KICK, 62, 10),
    "script": (lambda: script(170), ACC, 175, 0),
    "script_big": (lambda: script(220), ACC, 225, 0),
    "title": (lambda: corm(104, 500), WHITE, 118, 0),
    "title_acc": (lambda: corm(104, 600, True), ACC, 118, 0),
    "sub": (lambda: corm(54, 500, True), WHITE, 66, 0),
}
def line_layer(kind, text):
    f, col, lh, sp = STYLE[kind]; f = f()
    pad = 40; L = Image.new("RGBA", (W, lh + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    base = pad + int(lh * 0.8)
    if sp:
        tw = sum(d.textlength(c, font=f) + sp for c in text) - sp; x = W / 2 - tw / 2
        for c in text: d.text((x, base), c, font=f, fill=col + (255,), anchor="ls"); x += d.textlength(c, font=f) + sp
        d.line((W / 2 - tw / 2 - 70, base - 9, W / 2 - tw / 2 - 22, base - 9), fill=col + (220,), width=2)
        d.line((W / 2 + tw / 2 + 22, base - 9, W / 2 + tw / 2 + 70, base - 9), fill=col + (220,), width=2)
    else:
        d.text((W / 2, base), text, font=f, fill=col + (255,), anchor="ms")
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0))
    sh.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.7)))
    sh.alpha_composite(L); return sh, lh
def text_block(lines, y0):
    out, y = [], y0
    for kind, t in lines:
        if kind == "gap": y += int(t); continue
        L, lh = line_layer(kind, t); out.append((L, y - 40)); y += lh
    return out
def draw_text(fr, block, lt, dur):
    """cada linha sobe de dentro de uma 'janela' (revelação), em sequência; sai com fade no fim"""
    out_a = 1 - ease((lt - (dur - 0.3)) / 0.3)
    for k, (L, y) in enumerate(block):
        u = ease((lt - 0.12 - 0.11 * k) / 0.45)
        if u <= 0: continue
        a = u * out_a
        if a <= 0: continue
        dy = int(46 * (1 - u)); h = L.height
        vis = L.crop((0, 0, W, h - dy)) if dy else L  # recorte: a linha "nasce" de baixo
        if a < 1: vis = vis.copy(); vis.putalpha(vis.getchannel("A").point(lambda v: int(v * a)))
        fr.alpha_composite(vis, (0, y + dy))

# ---------------- fotos ----------------
_cache = {}
def photo(name):
    if name not in _cache:
        im = Image.open(os.path.join(PH, name + ".jpg")).convert("RGB")
        im = ImageEnhance.Color(im).enhance(1.08); _cache[name] = ImageEnhance.Contrast(im).enhance(1.06)
    return _cache[name]
def crop(name, cx, cy, h, tw, th):
    im = photo(name); pw, ph = im.size
    ch = min(h * ph, ph); cw = ch * tw / th
    if cw > pw: cw = pw; ch = cw * th / tw
    x0 = min(max(cx * pw - cw / 2, 0), pw - cw); y0 = min(max(cy * ph - ch / 2, 0), ph - ch)
    return im.resize((tw, th), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
def lerp3(a, b, u): return [a[j] + (b[j] - a[j]) * u for j in range(3)]

GRAD = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _g = ImageDraw.Draw(GRAD)
for y in range(H):
    k = max(0.0, min(1.0, (y - 900) / 650)); top = max(0.0, 1 - y / 260)
    _g.line((0, y, W, y), fill=(8, 8, 10, int(195 * k ** 1.2 + 90 * top ** 1.6)))
VIG = Image.new("L", (W // 4, H // 4), 0); _v = ImageDraw.Draw(VIG)
for r in range(60):
    _v.ellipse((-W // 8 + r * 2, -H // 8 + r * 3, W // 4 + W // 8 - r * 2, H // 4 + H // 8 - r * 3), outline=int(150 * (1 - r / 60) ** 2.2))
VIG = VIG.resize((W, H)).filter(ImageFilter.GaussianBlur(30))
VIGL = Image.new("RGBA", (W, H), (0, 0, 0, 0)); VIGL.putalpha(VIG)
random.seed(3); GRAIN = []
for _ in range(4):
    g = Image.new("L", (W // 2, H // 2)); g.putdata([random.randint(0, 255) for _ in range(g.width * g.height)])
    gl = Image.new("RGBA", (W, H), (255, 255, 255, 0)); gl.putalpha(g.resize((W, H)).point(lambda v: int(abs(v - 128) * 0.16))); GRAIN.append(gl)

# ---------------- tipos de cena ----------------
def render_foto(s, lt):
    u = eio(lt / (s["d"] + XF)); cx, cy, h = lerp3(s["a"], s["b"], u)
    h *= 1 + 0.07 * (1 - ease(lt / 0.5))  # "punch" na entrada
    return crop(s["img"], cx, cy, h, W, H).convert("RGBA")
def render_split(s, lt):
    fr = Image.new("RGBA", (W, H), (10, 10, 12, 255)); hw = W // 2
    for k, (img, a, b) in enumerate(s["imgs"]):
        u = eio(lt / (s["d"] + XF)); cx, cy, h = lerp3(a, b, u)
        tile = crop(img, cx, cy, h, hw - 3, H).convert("RGBA")
        e = ease((lt - 0.08 * k) / 0.55); off = int((1 - e) * H * (1 if k == 0 else -1))
        fr.alpha_composite(tile, (k * (hw + 3), off))
    d = ImageDraw.Draw(fr); e = ease((lt - 0.3) / 0.5)
    d.line((hw, H / 2 - H / 2 * e, hw, H / 2 + H / 2 * e), fill=ACC + (255,), width=4)
    lab = inter(38)
    for k, t in enumerate(s["labels"]):
        a = int(255 * ease((lt - 0.5 - 0.1 * k) / 0.4))
        if a: d.text((hw / 2 + k * hw, 330), t, font=lab, fill=WHITE + (a,), anchor="ms")
    return fr
def render_grid(s, lt):
    fr = Image.new("RGBA", (W, H), (10, 10, 12, 255)); tw, th = W // 2 - 3, H // 2 - 3
    for k, (a, b) in enumerate(s["tiles"]):
        u = eio(lt / (s["d"] + XF)); cx, cy, h = lerp3(a, b, u)
        e = ease((lt - 0.12 * k) / 0.4)
        if e <= 0: continue
        tile = crop(s["img"], cx, cy, h * (1 + 0.25 * (1 - e)), tw, th).convert("RGBA")
        if e < 1: tile.putalpha(int(255 * e))
        fr.alpha_composite(tile, ((k % 2) * (tw + 6), (k // 2) * (th + 6)))
    return fr
RENDER = {"foto": render_foto, "split": render_split, "grid": render_grid}

# ---------------- roteiros ----------------
def F(img, d, a, b, txt, y, tr="whip"): return dict(t="foto", img=img, d=d, a=a, b=b, txt=txt, y=y, tr=tr)
SPECS = {
 "dia_noite": [
  dict(t="split", d=3.2, imgs=[("terno_preto_andando", (.50, .45, .95), (.50, .40, .82)), ("offwhite_corpo", (.50, .45, .95), (.50, .40, .82))],
       labels=["NOITE", "DIA"], txt=[("kick", "GUIA DO TRAJE"), ("title", "Casamento"), ("title_acc", "de dia ou de noite?")], y=1240, tr="flash"),
  F("terno_preto_andando", 2.3, (.50, .40, .70), (.50, .46, .92), [("kick", "À NOITE"), ("title", "Terno preto"), ("sub", "clássico e elegante")], 1300),
  F("terno_preto_olhar", 2.1, (.50, .50, .70), (.47, .40, .90), [("kick", "À NOITE"), ("title", "Três peças"), ("sub", "o colete deixa mais formal")], 1300, "zoom"),
  F("terno_preto_sorriso", 2.1, (.50, .40, .95), (.50, .48, .70), [("kick", "DICA"), ("title", "Gravata vinho"), ("sub", "ou estampa discreta")], 1300, "flash"),
  F("offwhite_corpo", 2.3, (.50, .38, .65), (.50, .48, .95), [("kick", "DE DIA"), ("title", "Off-white"), ("sub", "leve e sofisticado")], 1300),
  F("offwhite_forro", 2.1, (.55, .50, .95), (.64, .40, .65), [("kick", "DE DIA"), ("title", "Tons claros"), ("sub", "perfeitos ao ar livre")], 1300, "zoom"),
  F("bege_loja", 2.1, (.50, .40, .62), (.50, .45, .85), [("kick", "AO ENTARDECER"), ("title", "Bege"), ("sub", "do pôr do sol até a festa")], 1300),
  F("offwhite_colete", 2.8, (.50, .45, .90), (.50, .36, .66), [("kick", "NA DÚVIDA?"), ("title", "A gente te ajuda"), ("sub", "a escolher o traje certo")], 1280, "flash"),
 ],
 "detalhes_terno": [
  F("terno_preto_forro", 2.8, (.50, .50, 1.0), (.46, .48, .80), [("kick", "FLOR DE LÓTUS · TRAJES"), ("title", "Os detalhes"), ("title_acc", "do terno")], 1250, "flash"),
  F("terno_preto_forro", 2.1, (.32, .58, .70), (.30, .66, .44), [("kick", "DETALHE 01"), ("title", "O forro"), ("sub", "estampado, charme por dentro")], 1320),
  F("terno_preto_colete", 2.1, (.50, .50, .90), (.50, .62, .55), [("kick", "DETALHE 02"), ("title", "Os botões"), ("sub", "acabamento em tom madeira")], 1320, "zoom"),
  F("terno_preto_olhar", 2.1, (.44, .58, .75), (.40, .70, .42), [("kick", "DETALHE 03"), ("title", "O punho"), ("sub", "a camisa sempre à mostra")], 1320),
  F("terno_preto_sorriso", 2.1, (.56, .45, .75), (.65, .50, .42), [("kick", "DETALHE 04"), ("title", "O lenço"), ("sub", "o toque final no bolso")], 1320, "zoom"),
  F("terno_preto_colete", 2.1, (.50, .45, .85), (.50, .28, .50), [("kick", "DETALHE 05"), ("title", "A gravata"), ("sub", "nó alinhado e estampa discreta")], 1320),
  F("offwhite_colete", 2.1, (.50, .30, .50), (.50, .42, .80), [("kick", "DETALHE 06"), ("title", "O colete"), ("sub", "três peças, elegância completa")], 1320, "flash"),
  F("offwhite_forro", 2.6, (.60, .45, .85), (.67, .36, .52), [("kick", "DETALHE 07"), ("title", "Forro acetinado"), ("sub", "caimento e conforto")], 1320),
 ],
 "madrinhas": [
  F("loja_cores", 2.8, (.50, .50, 1.0), (.48, .44, .78), [("script_big", "Madrinhas"), ("title", "a noiva escolhe a cor"), ("sub", "você escolhe o modelo")], 1080, "flash"),
  dict(t="grid", img="manequins_azul", d=2.6, tiles=[((.16, .46, .64), (.16, .44, .58)), ((.33, .50, .66), (.33, .48, .60)),
       ((.52, .48, .66), (.52, .46, .60)), ((.76, .50, .70), (.76, .48, .64))],
       txt=[("kick", "PALETA AZUL-MARINHO"), ("script", "Mesma cor,"), ("sub", "modelos diferentes")], y=1220, tr="zoom"),
  F("manequins_azul", 1.7, (.16, .45, .62), (.16, .43, .74), [("script", "Paetê"), ("sub", "brilho para a noite")], 1340),
  F("manequins_azul", 1.7, (.33, .50, .74), (.33, .48, .64), [("script", "Manga em tule"), ("sub", "romântico e delicado")], 1340),
  F("manequins_azul", 1.7, (.51, .48, .62), (.51, .46, .74), [("script", "Glitter"), ("sub", "cintilante na medida")], 1340),
  F("manequins_azul", 1.7, (.76, .50, .77), (.76, .48, .66), [("script", "Ombro a ombro"), ("sub", "fenda e manga em tule")], 1340, "flash"),
  dict(t="grid", img="manequins_verde", d=2.6, tiles=[((.15, .44, .42), (.15, .43, .38)), ((.38, .44, .42), (.38, .43, .38)),
       ((.60, .44, .42), (.60, .43, .38)), ((.83, .44, .42), (.83, .43, .38))],
       txt=[("kick", "PALETA VERDE"), ("script", "Mesma cor,"), ("sub", "um estilo para cada madrinha")], y=1220, tr="zoom"),
  F("manequins_verde", 1.7, (.16, .45, .46), (.16, .44, .54), [("script", "Cetim"), ("sub", "frente única, caimento fluido")], 1340),
  F("manequins_verde", 1.7, (.38, .45, .54), (.38, .44, .46), [("script", "Recorte"), ("sub", "cintura à mostra com brilho")], 1340),
  F("manequins_verde", 1.7, (.59, .45, .46), (.59, .44, .54), [("script", "Babados"), ("sub", "decote V e movimento")], 1340),
  F("manequins_verde", 1.7, (.83, .45, .54), (.83, .44, .46), [("script", "Manga em tule"), ("sub", "ombro a ombro com brilho")], 1340, "flash"),
  F("loja_cores", 2.8, (.25, .45, .80), (.62, .45, .80), [("kick", "NA FLOR DE LÓTUS"), ("script", "Todas as cores"), ("sub", "e modelos para cada madrinha")], 1220),
 ],
}
SHOTS = SPECS[NOME]
if MASC: fl_outro.usar_tema_masculino()
for s in SHOTS: s["block"] = text_block(s["txt"], s["y"])

def shot_frame(i, lt):
    """lt conta desde o início da transição de entrada da cena"""
    s = SHOTS[i]; fr = RENDER[s["t"]](s, lt); fr.alpha_composite(GRAD)
    draw_text(fr, s["block"], lt - XF / 2, s["d"] - XF / 2)
    return fr
def finish(fr, n):
    fr = fr.convert("RGBA"); fr.alpha_composite(VIGL); fr.alpha_composite(GRAIN[n % 4]); return fr.convert("RGB")
def mblur(im, amt):
    if amt < 0.05: return im
    sm = im.resize((max(8, int(W / (1 + 30 * amt))), H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
    return Image.blend(im, sm, min(1, amt * 1.6))

def transition(kind, a, b, u):
    """a = cena que sai, b = cena que entra (RGBA), u de 0 a 1"""
    if kind == "whip":
        e = eio(u); off = int(W * e)
        fr = Image.new("RGBA", (W, H)); fr.alpha_composite(a, (-off, 0)); fr.alpha_composite(b, (W - off, 0))
        return mblur(fr.convert("RGB"), 1 - abs(2 * u - 1)).convert("RGBA")
    if kind == "zoom":
        e = eio(u); s1 = 1 + 0.35 * e
        aa = a.resize((int(W * s1), int(H * s1)), Image.BILINEAR).crop((int(W * (s1 - 1) / 2), int(H * (s1 - 1) / 2), int(W * (s1 - 1) / 2) + W, int(H * (s1 - 1) / 2) + H))
        s2 = 1.25 - 0.25 * e
        bb = b.resize((int(W * s2), int(H * s2)), Image.BILINEAR).crop((int(W * (s2 - 1) / 2), int(H * (s2 - 1) / 2), int(W * (s2 - 1) / 2) + W, int(H * (s2 - 1) / 2) + H))
        return Image.blend(aa, bb, e)
    # flash dourado/claro
    base = Image.blend(a, b, eio(u)); fl = Image.new("RGBA", (W, H), (255, 244, 225, 255))
    return Image.blend(base, fl, 0.85 * (1 - abs(2 * u - 1)) ** 1.5)

starts, t = [], 0.0
for s_ in SHOTS: starts.append(t); t += s_["d"]
OUT_START = t; TOTAL = t + fl_outro.OUTRO - XF / 2
def frame(T, n):
    for i, s_ in enumerate(SHOTS):
        e = starts[i] + s_["d"]; lt = T - starts[i] + XF / 2
        if T < e - XF / 2: return finish(shot_frame(i, lt), n)
        if T < e + XF / 2:
            u = (T - (e - XF / 2)) / XF; lb = T - e + XF / 2
            b = shot_frame(i + 1, lb) if i + 1 < len(SHOTS) else fl_outro.outro_frame(lb).convert("RGBA")
            return finish(transition(s_["tr"], shot_frame(i, lt), b, u), n)
    return finish(fl_outro.outro_frame(T - OUT_START + XF / 2), n)

if "--preview" in sys.argv:
    pd = sys.argv[sys.argv.index("--preview") + 1]; os.makedirs(pd, exist_ok=True)
    ts = [starts[i] + SHOTS[i]["d"] * 0.7 for i in range(len(SHOTS))] + [starts[1] - 0.02, starts[2] - 0.05, OUT_START + 4]
    th = [frame(x, 0).resize((216, 384)) for x in ts]
    sh = Image.new("RGB", (216 * 7, 384 * ((len(th) + 6) // 7)))
    for k, x in enumerate(th): sh.paste(x, (216 * (k % 7), 384 * (k // 7)))
    sh.save(os.path.join(pd, f"{NOME}.jpg")); sys.exit()

p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for n in range(int(TOTAL * FPS)): p.stdin.write(frame(n / FPS, n).tobytes())
p.stdin.close(); p.wait(); print(f"{TOTAL:.2f}")
