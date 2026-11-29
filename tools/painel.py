"""Luzes do painel por cor (vermelha, amarela, verde/azul). ~1min15, tela cheia.
Uso: python3 painel.py <saida.mp4> [inicio] [fim] [t1,t2,... => PNGs]
"""
import math, subprocess, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFilter
from rotatoria import (W, H, FPS, F, SB, INTER, PAPER, CARD, INK, YEL, NAVY, RED, GREEN, WHITE,
                       paper_texture, tag, paste_scaled, pop, slide_in, stamp, stamp_img, clamp, prog, ease_out, ease_io)

ORANGE = (226, 168, 0)
COL = {"r": (238, 52, 44), "a": (255, 170, 20), "g": (60, 210, 90), "b": (60, 140, 255)}
OFF = (70, 72, 80)
T = dict(luz=0.66, pode=2.70, cor=3.79, pensa=6.58, verm=8.11, perigo=9.19, para=10.06, exemplo=13.43, oleo=14.78,
         lamp=15.94, mostra=17.14, termo=20.49, bat=23.70, freio=27.20, excl=28.54, mao=30.48, amar=33.13, atenc=34.37,
         segue=35.38, ofic=37.74, injec=40.34, motor=41.82, abs=43.29, pneu=44.95, verde=47.68, info=49.43, ligada=51.94,
         seta=52.92, baixo=54.12, azul=55.26, alto=56.16, resumo=57.21, rv=58.19, ra=59.80, rg=61.53, cada=63.92, manual=67.87,
         salva=69.45, me=72.97)
T_END = 75.03
BG = paper_texture(W, H, PAPER, 6).convert("RGBA")

ICONS = [("oleo", "r", "oleo"), ("termo", "r", "termo"), ("bat", "r", "bat"), ("freio", "r", "freio"),
         ("motor", "a", "injec"), ("abs", "a", "abs"), ("pneu", "a", "pneu"),
         ("seta", "g", "seta"), ("baixo", "g", "baixo"), ("alto", "b", "alto")]
POS = {}
for i, (n, _, _) in enumerate(ICONS[:5]): POS[n] = (150 + i * 195, 960)
for i, (n, _, _) in enumerate(ICONS[5:]): POS[n] = (150 + i * 195, 1060)
INFO = {"oleo": ("ÓLEO", "motor sem pressão de óleo"), "termo": ("TEMPERATURA", "motor aquecendo"),
        "bat": ("BATERIA", "não está carregando"), "freio": ("FREIO", "freio de mão puxado ou problema no freio"),
        "motor": ("INJEÇÃO", "o desenho do motor"), "abs": ("ABS", "sistema de freio ABS"), "pneu": ("PNEU", "pressão baixa"),
        "seta": ("SETA", "pisca ligado"), "baixo": ("FAROL BAIXO", "farol baixo ligado"), "alto": ("FAROL ALTO", "luz azul = farol alto")}

def icon(d, name, x, y, s, col):
    w = max(2, int(7 * s))
    if name == "oleo":
        d.ellipse([x - 40 * s, y - 10 * s, x + 20 * s, y + 24 * s], outline=col, width=w)
        d.line([(x + 18 * s, y), (x + 50 * s, y - 14 * s)], fill=col, width=w)
        d.line([(x - 40 * s, y + 4 * s), (x - 56 * s, y - 10 * s)], fill=col, width=w)
        d.line([(x - 12 * s, y - 10 * s), (x - 12 * s, y - 22 * s)], fill=col, width=w)
        d.ellipse([x + 46 * s, y + 4 * s, x + 56 * s, y + 18 * s], fill=col)
    elif name == "termo":
        d.line([(x, y - 40 * s), (x, y + 12 * s)], fill=col, width=int(10 * s)); d.ellipse([x - 13 * s, y + 6 * s, x + 13 * s, y + 30 * s], fill=col)
        for k in (-14, 0, 14): d.line([(x + 6 * s, y - 30 * s + k * s), (x + 18 * s, y - 30 * s + k * s)], fill=col, width=max(2, int(4 * s)))
        for sg in (-1, 1): d.arc([x + sg * 40 * s - 22 * s, y + 24 * s, x + sg * 40 * s + 22 * s, y + 44 * s], 180, 360, fill=col, width=w)
    elif name == "bat":
        d.rectangle([x - 44 * s, y - 24 * s, x + 44 * s, y + 30 * s], outline=col, width=w)
        d.rectangle([x - 32 * s, y - 34 * s, x - 18 * s, y - 24 * s], fill=col); d.rectangle([x + 18 * s, y - 34 * s, x + 32 * s, y - 24 * s], fill=col)
        d.line([(x - 30 * s, y), (x - 16 * s, y)], fill=col, width=w); d.line([(x - 23 * s, y - 7 * s), (x - 23 * s, y + 7 * s)], fill=col, width=w)
        d.line([(x + 16 * s, y), (x + 30 * s, y)], fill=col, width=w)
    elif name in ("freio", "abs"):
        d.ellipse([x - 28 * s, y - 28 * s, x + 28 * s, y + 28 * s], outline=col, width=w)
        for sg in (-1, 1): d.arc([x - 46 * s, y - 40 * s, x + 46 * s, y + 40 * s], 120 if sg < 0 else -60, 240 if sg < 0 else 60, fill=col, width=w)
        txt = "!" if name == "freio" else "ABS"; f = F(SB if name == "freio" else INTER, int((44 if name == "freio" else 20) * s))
        tw = d.textlength(txt, font=f); d.text((x - tw / 2, y - (26 if name == "freio" else 13) * s), txt, font=f, fill=col)
    elif name == "motor":
        pts = [(-44, -10), (-30, -10), (-30, -22), (10, -22), (10, -14), (30, -14), (44, -24), (44, 26), (30, 16), (30, 26), (-30, 26), (-30, 14), (-44, 14)]
        d.polygon([(x + a * s, y + b * s) for a, b in pts], outline=col, width=w)
        d.line([(x - 14 * s, y - 22 * s), (x - 14 * s, y - 32 * s)], fill=col, width=w); d.line([(x - 26 * s, y - 32 * s), (x - 2 * s, y - 32 * s)], fill=col, width=w)
    elif name == "pneu":
        d.arc([x - 40 * s, y - 40 * s, x + 40 * s, y + 36 * s], 150, 390, fill=col, width=w)
        d.line([(x - 34 * s, y + 18 * s), (x + 34 * s, y + 18 * s)], fill=col, width=w)
        f = F(SB, int(40 * s)); d.text((x - 6 * s, y - 26 * s), "!", font=f, fill=col)
    elif name == "seta":
        for sg in (-1, 1):
            cx = x + sg * 26 * s
            d.polygon([(cx + sg * 26 * s, y), (cx - sg * 2 * s, y - 24 * s), (cx - sg * 2 * s, y - 10 * s), (cx - sg * 22 * s, y - 10 * s),
                       (cx - sg * 22 * s, y + 10 * s), (cx - sg * 2 * s, y + 10 * s), (cx - sg * 2 * s, y + 24 * s)], fill=col)
    elif name in ("baixo", "alto"):
        d.arc([x - 4 * s, y - 30 * s, x + 52 * s, y + 30 * s], 270, 90, fill=col, width=w)
        d.line([(x + 24 * s, y - 30 * s), (x + 24 * s, y + 30 * s)], fill=col, width=w)
        for k in range(4):
            yy = y - 22 * s + k * 15 * s
            if name == "alto": d.line([(x - 40 * s, yy), (x + 6 * s, yy)], fill=col, width=max(2, int(5 * s)))
            else: d.line([(x - 40 * s, yy + 12 * s), (x + 6 * s, yy)], fill=col, width=max(2, int(5 * s)))

def gauge(d, cx, cy, r, val, label):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(16, 16, 20), outline=(120, 120, 130), width=6)
    for k in range(11):
        a = math.radians(225 - k * 27); x1, y1 = cx + (r - 14) * math.cos(a), cy - (r - 14) * math.sin(a); x2, y2 = cx + (r - 40) * math.cos(a), cy - (r - 40) * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=(220, 220, 225), width=5)
    a = math.radians(225 - val * 270)
    d.line([(cx, cy), (cx + (r - 50) * math.cos(a), cy - (r - 50) * math.sin(a))], fill=(255, 80, 60), width=8)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(200, 200, 205))
    f = F(INTER, 28); tw = d.textlength(label, font=f); d.text((cx - tw / 2, cy + r * 0.45), label, font=f, fill=(170, 170, 178))

def lit_state(t):
    on = {}
    for n, c, k in ICONS:
        t0 = T[k]
        if c == "r": end = T["amar"]
        elif c == "a": end = T["verde"]
        else: end = T["resumo"]
        on[n] = (t0 <= t < end) or (t >= T["resumo"] + 0.3 and t < T["cada"])
        if n == "seta" and on[n]: on[n] = int((t - t0) * 2.6) % 2 == 0
    if T["luz"] <= t < T["cor"]:                                  # luz misteriosa no começo
        on["motor"] = int((t - T["luz"]) * 3) % 2 == 0
    return on

def dashboard(c, t):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([30, 420, 1050, 1130], 60, fill=(30, 30, 36), outline=(60, 60, 68), width=6)
    d.rounded_rectangle([50, 440, 1030, 1110], 50, fill=(20, 20, 24))
    gauge(d, 290, 690, 200, 0.15 + 0.05 * math.sin(t), "km/h"); gauge(d, 790, 690, 200, 0.12 + 0.04 * math.sin(t * 1.3), "rpm x1000")
    on = lit_state(t)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for n, ccode, _ in ICONS:
        x, y = POS[n]
        if on[n]: icon(gd, n, x, y, 1.0, COL[ccode] + (255,))
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
    for n, ccode, _ in ICONS:
        x, y = POS[n]; icon(d, n, x, y, 1.0, COL[ccode] if on[n] else OFF)

def zoom_card(c, t, name):
    ccode = [cc for n, cc, _ in ICONS if n == name][0]; t0 = T[[k for n, _, k in ICONS if n == name][0]]
    s = pop(t, t0, 0.3)
    card = Image.new("RGBA", (960, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, 959, 299], 30, fill=(20, 20, 24), outline=COL[ccode], width=8)
    lit = not (name == "seta" and int((t - t0) * 2.6) % 2)
    g = Image.new("RGBA", card.size, (0, 0, 0, 0)); icon(ImageDraw.Draw(g), name, 170, 150, 2.2, COL[ccode] + (255,))
    if lit: card.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
    icon(d, name, 170, 150, 2.2, COL[ccode] if lit else OFF)
    title, desc = INFO[name]
    d.text((330, 60), title, font=F(SB, 64), fill=WHITE)
    words = desc.split(); lines = [""]
    for w in words:
        if d.textlength(lines[-1] + " " + w, font=F(INTER, 40)) > 590: lines.append(w)
        else: lines[-1] = (lines[-1] + " " + w).strip()
    for i, ln in enumerate(lines): d.text((330, 150 + i * 52), ln, font=F(INTER, 40), fill=(220, 220, 226))
    paste_scaled(c, card, (540, 1420), s)

def semaforo(c, t, x, y, s, lights):
    L = Image.new("RGBA", (200, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([10, 10, 190, 510], 40, fill=(30, 30, 34), outline=INK, width=6)
    for k, (col, key) in enumerate([(COL["r"], "r"), (COL["a"], "a"), (COL["g"], "g")]):
        cy = 95 + k * 165; on = key in lights
        d.ellipse([30, cy - 70, 170, cy + 70], fill=col if on else (60, 60, 64))
    paste_scaled(c, L, (x, y), s)

STAMPS = {"PARA": stamp_img("PARA!", (238, 52, 44), size=130), "OFIC": stamp_img("OFICINA", (226, 150, 0), size=100, rot=6)}

def top_card(c):
    d = ImageDraw.Draw(c)
    d.rectangle([40, 200, 1040, 336], fill=CARD); d.rectangle([40, 332, 1040, 336], fill=(210, 196, 166))
    f = F(SB, 44); t = "LUZES DO PAINEL: O QUE CADA COR DIZ"; d.text(((W - d.textlength(t, font=f)) / 2, 222), t, font=f, fill=INK)
    f2 = F(SB, 26); h = "@INSTRUTORGUSTAVOVIEIRA"; d.text(((W - d.textlength(h, font=f2)) / 2, 288), h, font=f2, fill=(120, 108, 90))

def lower(c, t, text, t0, t1, bg, fg=WHITE, rot=-2, y=1210, size=60, **kw):
    if t0 <= t < t1 + 0.2:
        a, dy = slide_in(t, t0, t1); paste_scaled(c, tag(text, size, bg, fg, rot, **kw), (540, y + dy), 1, a)

ZOOMS = [("oleo", T["oleo"], T["termo"]), ("termo", T["termo"], T["bat"]), ("bat", T["bat"], T["freio"]), ("freio", T["freio"], T["amar"]),
         ("motor", T["injec"], T["abs"]), ("abs", T["abs"], T["pneu"]), ("pneu", T["pneu"], T["verde"]),
         ("seta", T["seta"], T["baixo"]), ("baixo", T["baixo"], T["alto"]), ("alto", T["alto"], T["resumo"])]

def frame(t):
    c = BG.copy(); dashboard(c, t); top_card(c)
    if t < T["pensa"]:
        lower(c, t, "acendeu uma luz no painel?", 0.05, T["pode"], WHITE, INK, size=62)
        lower(c, t, "pode continuar?", T["pode"], T["cor"], RED, rot=2, size=72)
        lower(c, t, "a COR já te diz o que fazer", T["cor"], T["pensa"], NAVY, size=62)
    if T["pensa"] <= t < T["exemplo"]:
        lights = "r" if t >= T["verm"] else ""
        semaforo(c, t, 270, 1480, 0.8 * pop(t, T["pensa"], 0.3), lights)
        lower(c, t, "pensa no SEMÁFORO", T["pensa"], T["verm"], NAVY, y=1210)
        lower(c, t, "VERMELHA = perigo", T["verm"], T["para"], (238, 52, 44), y=1210, size=70)
        lower(c, t, "para e desliga o motor", T["para"], T["exemplo"], (238, 52, 44), rot=2, y=1210)
        if t >= T["para"]:
            sc, sh = stamp(t, T["para"]); paste_scaled(c, STAMPS["PARA"], (700 + sh, 1480), sc)
    if T["amar"] <= t < T["injec"] - 0.3:
        semaforo(c, t, 270, 1480, 0.8 * pop(t, T["amar"], 0.3), "a")
        lower(c, t, "AMARELA = atenção", T["amar"], T["segue"], ORANGE, INK, y=1210, size=70)
        lower(c, t, "segue com cuidado…", T["segue"], T["ofic"], ORANGE, INK, rot=2, y=1210)
        lower(c, t, "…e leva na oficina LOGO", T["ofic"], T["injec"] - 0.3, ORANGE, INK, y=1210)
        if t >= T["ofic"]:
            sc, sh = stamp(t, T["ofic"]); paste_scaled(c, STAMPS["OFIC"], (700 + sh, 1480), sc, 1 - prog(t, T["injec"] - 0.5, T["injec"] - 0.3))
    if T["verde"] <= t < T["seta"] - 0.2:
        semaforo(c, t, 270, 1480, 0.8 * pop(t, T["verde"], 0.3), "g")
        b = Image.new("RGBA", (180, 180), (0, 0, 0, 0)); ImageDraw.Draw(b).ellipse([10, 10, 170, 170], fill=COL["b"], outline=INK, width=6)
        paste_scaled(c, b, (470, 1480), pop(t, T["verde"] + 0.6, 0.3))
        lower(c, t, "VERDE ou AZUL = só informação", T["verde"], T["ligada"], GREEN, y=1210, size=60)
        lower(c, t, "algo está LIGADO", T["ligada"], T["seta"] - 0.2, (60, 140, 255), rot=2, y=1210, size=66)
    for name, t0, t1 in ZOOMS:
        if t0 <= t < t1 - 0.05: zoom_card(c, t, name)
    if T["exemplo"] <= t < T["oleo"]: lower(c, t, "por exemplo:", T["exemplo"], T["oleo"], NAVY, y=1210)
    if T["oleo"] <= t < T["amar"]: lower(c, t, "VERMELHAS: para o carro", T["oleo"], T["amar"], (238, 52, 44), y=1210, size=56)
    if T["injec"] <= t < T["verde"]: lower(c, t, "AMARELAS: leva na oficina", T["injec"], T["verde"], ORANGE, INK, y=1210, size=56)
    if T["seta"] <= t < T["resumo"]: lower(c, t, "VERDE / AZUL: tudo certo", T["seta"], T["resumo"], GREEN, y=1210, size=56)
    if T["resumo"] <= t < T["cada"]:
        paste_scaled(c, tag("resumindo:", 64, NAVY, WHITE, -2), (540, 1210), pop(t, T["resumo"], 0.3))
        for i, (txt, col, fg, key) in enumerate([("VERMELHA = PARA", (238, 52, 44), WHITE, "rv"), ("AMARELA = ATENÇÃO", ORANGE, INK, "ra"),
                                                  ("VERDE/AZUL = TUDO CERTO", GREEN, WHITE, "rg")]):
            if t >= T[key]: paste_scaled(c, tag(txt, 60, col, fg, -2 + 2 * (i % 2)), (540, 1340 + i * 120), pop(t, T[key], 0.3))
    if T["cada"] <= t < T["salva"]:
        book = Image.new("RGBA", (360, 440), (0, 0, 0, 0)); bd = ImageDraw.Draw(book)
        bd.rounded_rectangle([20, 20, 340, 420], 20, fill=NAVY, outline=INK, width=8); bd.rectangle([20, 20, 64, 420], fill=(36, 40, 62))
        bd.text((84, 110), "MANUAL", font=F(SB, 44), fill=WHITE); bd.text((84, 170), "DO", font=F(SB, 36), fill=WHITE); bd.text((84, 220), "VEÍCULO", font=F(SB, 40), fill=WHITE)
        paste_scaled(c, book, (840, 1470), pop(t, T["cada"], 0.3))
        lower(c, t, "cada carro tem símbolos diferentes", T["cada"], T["manual"], NAVY, y=1210, size=50)
        lower(c, t, "confere no MANUAL", T["manual"], T["salva"], RED, rot=2, y=1210, size=70)
    if t >= T["salva"]:
        a = ease_out(prog(t, T["salva"], T["salva"] + 0.3)); c.alpha_composite(Image.new("RGBA", (W, H), PAPER + (int(235 * a),)))
        if t < T["me"]:
            s = pop(t, T["salva"], 0.35); bounce = abs(math.sin((t - T["salva"]) * 5)) * 30 if t > T["salva"] + 0.4 else 0
            ic = Image.new("RGBA", (260, 320), (0, 0, 0, 0)); ImageDraw.Draw(ic).polygon([(30, 20), (230, 20), (230, 300), (130, 220), (30, 300)], fill=YEL, outline=INK, width=10)
            paste_scaled(c, ic, (540, 760 - bounce), s)
            paste_scaled(c, tag("SALVA esse vídeo", 90, NAVY, WHITE, -2), (540, 1060), pop(t, T["salva"] + 0.2, 0.3))
            paste_scaled(c, tag("pra consultar quando acender", 60, WHITE, INK, 2), (540, 1200), pop(t, T["salva"] + 1.0, 0.3))
        else:
            paste_scaled(c, tag("Me segue para mais", 74, NAVY, WHITE, -2), (540, 880), pop(t, T["me"], 0.3))
            paste_scaled(c, tag("dicas de trânsito", 92, YEL, INK, 2), (540, 1020), pop(t, T["me"] + 0.35, 0.3))
            q = ease_out(prog(t, T["me"] + 0.7, T["me"] + 1.0))
            if q > 0: paste_scaled(c, tag("@instrutorgustavovieira", 52, WHITE, INK, 0, font=INTER), (540, 1200 + (1 - q) * 30), 1, q)
    return c.convert("RGB")

def main():
    out = sys.argv[1]; t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else T_END
    if len(sys.argv) > 4:
        for tt in sys.argv[4].split(","): frame(float(tt)).save(f"{out}_{float(tt):05.2f}.png")
        return
    n = int(round((t1 - t0) * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(t0 + i / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    main()
