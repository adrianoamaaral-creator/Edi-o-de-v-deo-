"""Animador das "Historinhas da Bia" (Bia, 3 anos, e a Vovó Nena). Visual "3D" brilhante: cada parte é desenhada
chapada e recebe volume (luz, sombra e brilho especular) pela função desenho.inflar. Personagens de frente (3/4).
Uso: animar_bia.py linha_tempo.json FONTS_DIR -            → frames RGB24 1920x1080@30 em stdout
     animar_bia.py linha_tempo.json FONTS_DIR PREVIEW_DIR  → PNGs (PREV_TS=...)
     THUMB=arquivo.jpg ...                                  → também salva a miniatura"""
import sys, os, math, random, json
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho as D
from desenho import Tela, ease, ease_io, back, lerp, cola, texto, estrela, inflar, WHITE

LT = json.load(open(sys.argv[1], encoding="utf-8")); D.FONT_DIR = sys.argv[2]; OUT = sys.argv[3]
W, H, FPS = 1920, 1080, LT["fps"]; DUR = LT["dur"]; CENAS = LT["cenas"]; BOCAS = LT["bocas"]
TODAS = [f for c in CENAS for f in c.get("falas", [])]
WS = 1.8; CHAO = 1000
INK = (40, 26, 30)

def rot(p, piv, ang):
    a = math.radians(ang); x, y = p[0] - piv[0], p[1] - piv[1]
    return (piv[0] + x * math.cos(a) - y * math.sin(a), piv[1] + x * math.sin(a) + y * math.cos(a))

# ---------- personagens ----------
CH = {
    "bia": dict(sc=1.0, pele=(204, 140, 100), pele_s=(176, 112, 78), cab=(0, -258, 84, 80), ombro=(40, -176), ua=42, fa=40, rb=16, mao=17,
                quad=(18, -96), perna=94, rp=19, box=(-200, -440, 200, 30)),
    "vovo": dict(sc=1.0, pele=(246, 208, 184), pele_s=(222, 176, 152), cab=(0, -428, 80, 76), ombro=(62, -334), ua=62, fa=58, rb=20, mao=20,
                 quad=(28, -134), perna=130, rp=21, box=(-210, -560, 210, 30)),
}
BASE = dict(aL=10, bL=6, aR=10, bR=6, lL=0, lR=0, tilt=0, head=0, pulo=0, vira=0.25)
POSES = {
    "em_pe": {}, "procura": dict(aR=150, bR=70, aL=14, head=-6), "chama": dict(aR=120, bR=-95, aL=120, bL=-95),
    "triste": dict(aL=4, bL=2, aR=4, bR=2, head=8), "cruza": dict(aL=40, bL=-128, aR=40, bR=-128, head=-6),
    "vibra": dict(aL=158, bL=10, aR=158, bR=10), "aponta_d": dict(aR=96, bR=0), "aponta_e": dict(aL=96, bL=0),
    "palmas": dict(aL=40, bL=-96, aR=40, bR=-96), "abraco": dict(aL=26, bL=-112, aR=26, bR=-112),
    "tchau": dict(aR=150, bR=20), "cintura": dict(aL=40, bL=-130, aR=40, bR=-130),
    "joga": dict(aR=140, bR=-20), "segura": dict(aR=40, bR=-70), "estica": dict(aR=170, bR=0),
    "abre": dict(aL=120, bL=10, aR=120, bR=10),
}
def pose(n, **k): p = dict(BASE); p.update(POSES.get(n, {})); p.update(k); return p
def andar(ph, vira):
    s = math.sin(ph); return pose("em_pe", lL=max(0, s), lR=max(0, -s), aL=10 - 14 * s, aR=10 + 14 * s, pulo=5 * abs(s), vira=vira, tilt=2 * s)

def pessoa(quem, x, chao, ps, t, boca=0.0, ex="normal", olhar=None, K=WS):
    c = CH[quem]; sc = c["sc"]; x0, y0, x1, y1 = c["box"]
    pul = ps["pulo"]
    def tela(): return Tela((x1 - x0) * sc, (y1 - y0) * sc + pul * sc, K, x + x0 * sc, chao + (y0 - pul) * sc)
    def Tf(p): q = rot(p, (0, 0), ps["tilt"]); return (x + q[0] * sc, chao + (q[1] - pul) * sc)
    hc = c["cab"]; neck = (hc[0], hc[1] + hc[3] * 0.85)
    v = ps["vira"]
    def Hd(p): return Tf(rot(p, neck, ps["head"]))
    def E(T, p, rx, ry, cor, f=Tf): q = f(p); T.ell(q[0], q[1], rx * sc, ry * sc, cor)
    def Cp(T, p, q, r, cor, f=Tf): T.capsula(f(p), f(q), r * sc, cor)
    def Pg(T, pts, cor, f=Tf): T.poly([f(p) for p in pts], cor)
    def Ar(T, p, rx, ry, a0, a1, cor, w, f=Tf): q = f(p); T.arc(q[0], q[1], rx * sc, ry * sc, a0, a1, cor, w * sc)
    camadas = []
    # cabelo de trás
    hb = tela()
    if quem == "bia":
        for s_ in (-1, 1):
            cx_, cy_ = s_ * 80 + v * 6, -332
            for a in range(8): E(hb, (cx_ + 30 * math.cos(a * 0.785), cy_ + 30 * math.sin(a * 0.785)), 20, 20, (72, 44, 34), Hd)
            E(hb, (cx_, cy_), 34, 34, (78, 48, 36), Hd)
    else:
        for a in range(-6, 7): E(hb, (a * 13 - v * 4, -452 + abs(a) * 5), 24, 24, (214, 214, 222), Hd)
    camadas.append((hb, 12))
    # pernas e sapatos
    pl = tela(); qx, qy = c["quad"]; L = c["perna"]
    for s_, lk in ((-1, "lL"), (1, "lR")):
        hip = (s_ * qx, qy); foot = (s_ * (qx + 3), -ps[lk] * L * 0.32)
        Cp(pl, hip, foot, c["rp"], c["pele"] if quem == "bia" else (236, 204, 186))
        sap = (250, 112, 170) if quem == "bia" else (140, 46, 66)
        E(pl, (foot[0] + s_ * 3, foot[1] - 4), c["rp"] + 9, 13, sap); E(pl, (foot[0] + s_ * 3, foot[1] + 4), c["rp"] + 9, 6, WHITE if quem == "bia" else (90, 30, 44))
    camadas.append((pl, 7))
    # tronco / roupa
    tr = tela()
    if quem == "bia":
        Pg(tr, [(-34, -190), (34, -190), (62, -90), (-62, -90)], (168, 112, 226)); E(tr, (0, -178), 40, 22, (168, 112, 226))
        E(tr, (0, -94), 63, 10, (168, 112, 226))
        for s_ in (-1, 1): E(tr, (s_ * 38, -180), 17, 15, WHITE)
        E(tr, (0, -188), 20, 8, WHITE)
        for a in range(5):
            ang = a * 1.2566; E(tr, (8 * math.cos(ang), -140 + 8 * math.sin(ang)), 7, 7, (255, 206, 80))
        E(tr, (0, -140), 5, 5, (255, 140, 60))
    else:
        Pg(tr, [(-78, -204), (78, -204), (104, -108), (-104, -108)], (240, 120, 112)); E(tr, (0, -110), 104, 12, (240, 120, 112))
        Pg(tr, [(-64, -350), (64, -350), (82, -188), (-82, -188)], (178, 152, 222)); E(tr, (0, -336), 66, 28, (178, 152, 222)); E(tr, (0, -194), 82, 14, (178, 152, 222))
        Pg(tr, [(-14, -350), (14, -350), (20, -192), (-20, -192)], (240, 120, 112))
        for yy in (-318, -282, -246): E(tr, (26, yy), 5.5, 5.5, (255, 236, 200))
    camadas.append((tr, 14 if quem == "bia" else 18))
    # braços
    br = tela(); maos = {}
    sx, sy = c["ombro"]
    for s_, a_, b_ in ((-1, "aL", "bL"), (1, "aR", "bR")):
        S = (s_ * sx, sy); a = math.radians(ps[a_]); b = math.radians(ps[a_] + ps[b_])
        el = (S[0] + s_ * c["ua"] * math.sin(a), S[1] + c["ua"] * math.cos(a)); hd = (el[0] + s_ * c["fa"] * math.sin(b), el[1] + c["fa"] * math.cos(b))
        manga = (178, 152, 222) if quem == "vovo" else None
        Cp(br, S, el, c["rb"], manga or c["pele"]); Cp(br, el, hd, c["rb"] - 1, manga if quem == "vovo" else c["pele"])
        if quem == "vovo": E(br, hd, c["rb"] + 1, 7, (178, 152, 222))
        E(br, hd, c["mao"], c["mao"], c["pele"]); E(br, (hd[0] - s_ * c["mao"] * 0.7, hd[1] - c["mao"] * 0.5), c["mao"] * 0.42, c["mao"] * 0.42, c["pele"])
        if quem == "bia": E(br, S, 16, 14, WHITE)
        maos["L" if s_ < 0 else "R"] = Tf(hd)
    # cabeça
    hd_ = tela()
    for s_ in (-1, 1): E(hd_, (s_ * (hc[2] - 4) + v * 4, hc[1] + 6), 15, 18, c["pele"], Hd)
    E(hd_, (hc[0], hc[1]), hc[2], hc[3], c["pele"], Hd)
    camadas.append((hd_, 22 if quem == "bia" else 18))
    # rosto (sem volume)
    fc = tela()
    if quem == "bia": olhos, rx_, ry_, ycen, iris = (-32, 32), 22, 27, -250, (122, 74, 42)
    else: olhos, rx_, ry_, ycen, iris = (-30, 30), 17, 19, -424, (88, 122, 156)
    pisca = ex == "fechado" or (ex not in ("feliz",) and (t + (3 if quem == "vovo" else 0)) % 3.6 < 0.12)
    for ox in olhos:
        cx_ = ox + v * (16 if quem == "bia" else 12); far = (ox < 0 and v > 0) or (ox > 0 and v < 0)
        sx_ = 1 - 0.22 * abs(v) if far else 1
        if ex == "feliz" or pisca:
            Ar(fc, (cx_, ycen + (6 if ex == "feliz" else 0)), rx_ * sx_ * 0.9, ry_ * 0.55, 200 if ex == "feliz" else 20, 340 if ex == "feliz" else 160, INK, 4.2, Hd)
            continue
        k_ = 1.15 if ex == "surpresa" else 1
        E(fc, (cx_, ycen), rx_ * sx_ * k_, ry_ * k_, WHITE, Hd)
        vx = vy = 0.0
        if olhar is not None:
            q = Hd((cx_, ycen)); vx, vy = olhar[0] - q[0], olhar[1] - q[1]; n = math.hypot(vx, vy) or 1; vx, vy = vx / n, vy / n
        ic = (cx_ + vx * rx_ * 0.3 * sx_, ycen + vy * ry_ * 0.22 + 2)
        ik = 0.62 if ex == "surpresa" else 0.76
        E(fc, ic, rx_ * ik * sx_, ry_ * ik, tuple(int(cc * 0.75) for cc in iris), Hd); E(fc, ic, rx_ * ik * 0.82 * sx_, ry_ * ik * 0.82, iris, Hd)
        E(fc, ic, rx_ * 0.4 * sx_, ry_ * 0.38, (24, 14, 12), Hd)
        E(fc, (ic[0] - rx_ * 0.28, ic[1] - ry_ * 0.3), rx_ * 0.3, rx_ * 0.3, WHITE, Hd); E(fc, (ic[0] + rx_ * 0.25, ic[1] + ry_ * 0.25), rx_ * 0.13, rx_ * 0.13, WHITE, Hd)
        Ar(fc, (cx_, ycen + 2), rx_ * sx_ * 1.02, ry_ * 1.02, 200, 340, INK, 3.2, Hd)
        if quem == "bia":
            so = 1 if ox > 0 else -1
            for i in range(2): Cp(fc, (cx_ + so * rx_ * sx_ * (0.75 + 0.15 * i), ycen - ry_ * (0.72 - 0.18 * i)), (cx_ + so * rx_ * sx_ * (1.05 + 0.15 * i), ycen - ry_ * (0.98 - 0.2 * i)), 1.7, INK, Hd)
        if ex in ("triste", "chorando"):
            E(fc, (cx_, ycen + ry_ * 0.75), rx_ * 0.9 * sx_, 3.5, (160, 210, 255), Hd)
            if ex == "chorando":
                ph = (t * 1.3 + ox * 0.01) % 1; E(fc, (cx_ + 4, ycen + ry_ + ph * 50), 5, 7.5, (130, 196, 255), Hd)
    # bochechas, nariz, boca
    yb = ycen + (28 if quem == "bia" else 24)
    for ox in olhos: E(fc, (ox * 1.62 + v * 12, yb), 16 if quem == "bia" else 13, 10 if quem == "bia" else 8, (255, 120, 140, 105), Hd)
    nz = (v * (26 if quem == "bia" else 20), ycen + (26 if quem == "bia" else 30))
    E(fc, nz, 8 if quem == "bia" else 11, 6 if quem == "bia" else 9, c["pele_s"], Hd); E(fc, (nz[0] - 2, nz[1] - 2), 3, 2, (255, 255, 255, 120), Hd)
    m = (v * (18 if quem == "bia" else 14), ycen + (52 if quem == "bia" else 52))
    labio = (190, 80, 90) if quem == "vovo" else (150, 60, 60)
    if boca > 0.06:
        E(fc, (m[0], m[1] + 4 * boca), 11 + 7 * boca, 4 + 14 * boca, (120, 36, 50), Hd); E(fc, (m[0], m[1] + 10 * boca + 4), 7 + 4 * boca, 3 + 5 * boca, (240, 120, 130), Hd)
        E(fc, (m[0], m[1] - 2 + 0 * boca), 9 + 4 * boca, 3, WHITE, Hd)
    elif ex == "surpresa": E(fc, m, 8, 10, (120, 36, 50), Hd)
    elif ex in ("triste", "chorando"): Ar(fc, (m[0], m[1] + 10), 14, 9, 200, 340, labio, 3.6, Hd)
    else: Ar(fc, (m[0], m[1] - 8), 16, 11, 25, 155, labio, 3.8, Hd)
    # cabelo da frente, sobrancelhas, óculos, acessórios
    hf = tela(); ex_ = tela()
    if quem == "bia":
        E(hf, (v * 6, -322), 84, 40, (78, 48, 36), Hd)
        for a in range(-4, 5): E(hf, (a * 18 + v * 8, -290 + abs(a) * 3.2), 14, 12, (78, 48, 36), Hd)
        for s_ in (-1, 1): E(ex_, (s_ * 54 + v * 6, -314), 13, 11, (255, 96, 160), Hd); E(ex_, (s_ * 54 + v * 6 - 3, -317), 4, 3, (255, 200, 230), Hd)
        sob, sw = -280, 3.6
    else:
        for a in range(-5, 6): E(hf, (a * 14 + v * 4, -490 + abs(a) * 4.5), 21, 18, (226, 226, 234), Hd)
        for s_ in (-1, 1): E(ex_, (s_ * 78, -400), 7, 7, (250, 250, 255), Hd)
        sob, sw = -452, 3.4
    for ox in olhos:
        cx_ = ox + v * (16 if quem == "bia" else 12)
        dy_ = {"triste": (6, -4), "chorando": (6, -4), "surpresa": (-8, -8), "feliz": (-3, -3)}.get(ex, (0, 0))
        if ox < 0: dy_ = (dy_[1], dy_[0])
        Cp(ex_, (cx_ - 11, sob + dy_[0]), (cx_ + 11, sob + dy_[1]), sw * 0.9, (70, 42, 34) if quem == "bia" else (190, 190, 200), Hd)
    if quem == "vovo":
        for ox in olhos:
            cx_ = ox + v * 12; q = Hd((cx_, ycen)); ex_.d.rounded_rectangle(ex_.box(q[0] - 28 * sc, q[1] - 24 * sc, q[0] + 28 * sc, q[1] + 24 * sc), 12 * sc * ex_.k, outline=(204, 52, 84), width=int(4.5 * sc * ex_.k))
        Cp(ex_, (olhos[0] + v * 12 + 28, ycen - 4), (olhos[1] + v * 12 - 28, ycen - 4), 2.2, (204, 52, 84), Hd)
        for i in range(9): E(ex_, (-32 + i * 8, -350 + 7 * math.sin(i / 8 * math.pi)), 4.6, 4.6, (250, 248, 240))
    camadas.append((fc, 0)); camadas.append((hf, 10 if quem == "bia" else 9)); camadas.append((ex_, 0))
    camadas.insert(4, (br, 7 if quem == "bia" else 9))
    out = None
    for T, r in camadas:
        im = T.fim()
        if r: im = inflar(im, r * K * sc / 2, brilho=0.3)
        if out is None: out = im
        else: out.alpha_composite(im)
    pos = ((x + x0 * sc) * K, (chao + (y0 - pul) * sc) * K)
    return out, pos, maos

# ---------- objetos ----------
def obj(fn, w, h, r=10, brilho=0.35):
    t = Tela(w, h, WS); fn(t); return inflar(t.fim(), r * WS, brilho=brilho)
def bloco(cor, letra):
    def f(t):
        t.rrect((4, 4, 66, 66), 12, cor)
    im = obj(f, 70, 70, 9)
    cola(im, texto(letra, int(40 * WS), fill=WHITE, stroke=tuple(int(c * 0.7) for c in cor), sw=int(4 * WS), sombra=False), im.width / 2, im.height / 2)
    return im
def bola():
    def f(t):
        t.ell(40, 40, 36, 36, (240, 70, 80)); t.d.pieslice(t.box(4, 4, 76, 76), 300, 360, fill=(255, 220, 80)); t.d.pieslice(t.box(4, 4, 76, 76), 120, 180, fill=(255, 220, 80))
        t.d.pieslice(t.box(4, 4, 76, 76), 30, 60, fill=(90, 170, 250)); t.d.pieslice(t.box(4, 4, 76, 76), 210, 240, fill=(90, 170, 250))
    return obj(f, 80, 80, 14, 0.5)
def carrinho():
    def f(t):
        t.rrect((10, 28, 130, 64), 16, (236, 64, 70)); t.rrect((34, 8, 100, 40), 14, (236, 64, 70)); t.rrect((44, 14, 92, 34), 8, (190, 230, 255))
        for x in (36, 104): t.ell(x, 66, 15, 15, (50, 46, 56)); t.ell(x, 66, 6, 6, (200, 200, 210))
    return obj(f, 140, 84, 8, 0.45)
def livros():
    def f(t):
        t.rrect((6, 40, 116, 60), 6, (90, 170, 250)); t.rrect((14, 20, 110, 40), 6, (120, 200, 110)); t.rrect((10, 4, 104, 20), 6, (255, 190, 70))
    return obj(f, 120, 64, 6, 0.3)
def urso():
    def f(t):
        for x in (34, 86): t.ell(x, 24, 18, 18, (196, 132, 80)); t.ell(x, 24, 9, 9, (240, 190, 150))
        t.ell(60, 100, 42, 40, (196, 132, 80)); t.ell(60, 52, 40, 36, (196, 132, 80)); t.ell(60, 64, 16, 12, (240, 190, 150))
        for x in (28, 92): t.ell(x, 108, 16, 13, (196, 132, 80))
        t.ell(60, 104, 22, 20, (240, 190, 150))
    im = obj(f, 120, 150, 10, 0.3); d = Tela(120, 150, WS)
    for x in (46, 74): d.ell(x, 46, 5.5, 6.5, INK); d.ell(x - 1.5, 44, 2, 2, WHITE)
    d.ell(60, 60, 6, 4.5, INK); d.arc(60, 64, 7, 6, 20, 160, INK, 2.5); d.ell(60, 82, 10, 6, (240, 70, 100)); d.ell(48, 80, 7, 6, (240, 70, 100)); d.ell(72, 80, 7, 6, (240, 70, 100))
    im.alpha_composite(d.fim()); return im
def caixa(cor, cesto=False):
    def f(t):
        if cesto:
            t.d.polygon([t.P(6, 10), t.P(154, 10), t.P(140, 110), t.P(20, 110)], fill=cor)
            for x in range(20, 150, 22): t.line([(x, 14), (x - 6 + (x - 80) * -0.08, 106)], tuple(int(c * 0.8) for c in cor), 4)
        else: t.rrect((6, 10, 154, 110), 14, cor); t.rrect((40, 40, 120, 80), 12, tuple(min(255, c + 40) for c in cor))
        t.rrect((2, 4, 158, 22), 9, tuple(int(c * 0.85) for c in cor))
    return obj(f, 160, 116, 10, 0.3)

def quarto():
    t = Tela(W, H, WS)
    g = np.zeros((int(H * WS), 1, 3), np.uint8)
    for y in range(g.shape[0]):
        yy = y / WS
        if yy < 820: k = yy / 820; g[y, 0] = [int(lerp(255, 250, k)), int(lerp(222, 206, k)), int(lerp(236, 226, k))]
        else: k = (yy - 820) / 260; g[y, 0] = [int(lerp(232, 214, k)), int(lerp(180, 160, k)), int(lerp(140, 120, k))]
    t.im = Image.fromarray(g).resize((int(W * WS) * 2, int(H * WS) * 2)).convert("RGBA"); t.d = ImageDraw.Draw(t.im)
    rnd = random.Random(3)
    for _ in range(46):
        x, y = rnd.uniform(0, W), rnd.uniform(40, 780); r = rnd.uniform(5, 9); t.ell(x, y, r, r, (255, 236, 246))
    for y in (884, 950, 1030): t.line([(0, y), (W, y)], (222, 168, 128), 3)
    t.rrect((0, 806, W, 826), 0, (250, 240, 246))
    base = t.fim()
    def cam(fn, w, h, ox, oy, r, b=0.3):
        tt = Tela(w, h, WS, ox, oy); fn(tt); base.alpha_composite(inflar(tt.fim(), r * WS, brilho=b), (int(ox * WS), int(oy * WS)))
    # janela ensolarada
    def jan(t):
        t.rrect((700, 170, 1080, 560), 26, (255, 255, 255)); t.rrect((724, 194, 1056, 536), 16, (150, 214, 255))
        t.ell(980, 270, 40, 40, (255, 236, 130)); t.ell(800, 470, 70, 28, (255, 255, 255)); t.ell(860, 456, 50, 26, (255, 255, 255))
        t.rrect((882, 194, 898, 536), 0, WHITE); t.rrect((724, 356, 1056, 372), 0, WHITE)
    cam(jan, 400, 410, 690, 160, 6)
    def cort(t):
        for x0 in (650, 1060): t.rrect((x0, 150, x0 + 70, 600), 34, (255, 150, 190))
        t.rrect((630, 140, 1150, 162), 10, (240, 200, 120))
    cam(cort, 540, 470, 620, 130, 12)
    def tap(t): t.ell(1010, 1010, 520, 58, (255, 196, 120)); t.ell(1010, 1010, 440, 44, (255, 220, 150))
    cam(tap, 1060, 140, 480, 940, 10, 0.15)
    def cama(t):
        t.rrect((50, 600, 120, 950), 30, (255, 210, 120)); t.rrect((520, 700, 590, 950), 30, (255, 210, 120))
        t.rrect((70, 760, 600, 880), 30, (255, 255, 255)); t.rrect((60, 720, 600, 840), 40, (120, 200, 250))
        t.rrect((90, 680, 260, 760), 40, (255, 255, 255))
        for x in (330, 440): t.ell(x, 780, 18, 16, (255, 120, 170))
    cam(cama, 600, 380, 40, 590, 16)
    def sombra_cama(t): t.rrect((80, 880, 580, 940), 20, (90, 60, 70, 200))
    tt = Tela(600, 120, WS, 40, 860); sombra_cama(tt); base.alpha_composite(tt.fim().filter(ImageFilter.GaussianBlur(6)), (int(40 * WS), int(860 * WS)))
    def prat(t): t.rrect((1370, 470, 1770, 494), 10, (240, 190, 120)); t.rrect((1390, 494, 1410, 520), 4, (210, 160, 100)); t.rrect((1730, 494, 1750, 520), 4, (210, 160, 100))
    cam(prat, 420, 70, 1360, 460, 6)
    def quadro(t):
        t.rrect((1200, 220, 1360, 380), 20, (255, 255, 255)); t.ell(1280, 290, 40, 40, (255, 200, 80)); t.ell(1260, 340, 50, 18, (120, 210, 140))
    cam(quadro, 170, 170, 1195, 215, 8)
    def lua(t):
        t.ell(1560, 220, 60, 60, (255, 230, 140)); t.ell(1590, 200, 52, 52, (255, 222, 236))
        for x, y in ((1660, 300), (1500, 330), (1700, 190)): t.ell(x, y, 10, 10, (255, 230, 140))
    cam(lua, 240, 200, 1480, 150, 10)
    return base

R_ = {}
BLOCOS = [((240, 80, 90), "A", (780, 1012)), ((80, 160, 240), "B", (842, 1034)), ((255, 196, 60), "C", (906, 1006))]
CX = dict(blocos=(1320, 890), bola=(1500, 890), carrinho=(1680, 890)); LIVRO_DEST = (1560, 440)
def prepara():
    if R_: return
    R_["quarto"] = quarto(); R_["quarto_blur"] = R_["quarto"].filter(ImageFilter.GaussianBlur(8 * WS))
    R_["blocos"] = [bloco(c, l) for c, l, _ in BLOCOS]; R_["bola"] = bola(); R_["carro"] = carrinho(); R_["livros"] = livros(); R_["urso"] = urso()
    R_["caixas"] = {"blocos": caixa((236, 70, 80)), "bola": caixa((80, 150, 240), True), "carrinho": caixa((255, 196, 50))}
    R_["estrela"] = estrela(int(26 * WS)); R_["coracao"] = coracao()
    sh = Image.new("RGBA", (300, 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((30, 20, 270, 60), fill=(120, 60, 60, 110)); R_["sombra"] = sh.filter(ImageFilter.GaussianBlur(8))
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
    ov = Image.new("RGBA", (W, H), (120, 50, 70, 0)); ov.putalpha(Image.fromarray((np.clip((r - 0.55) / 0.45, 0, 1) ** 1.8 * 60).astype(np.uint8))); R_["vin"] = ov
def coracao():
    t = Tela(60, 56, WS); t.ell(18, 20, 15, 15, (255, 80, 130)); t.ell(42, 20, 15, 15, (255, 80, 130)); t.poly([(5, 26), (55, 26), (30, 52)], (255, 80, 130))
    return inflar(t.fim(), 6 * WS, brilho=0.5)

# ---------- história ----------
def cena_de(t):
    for i, c in enumerate(CENAS):
        if t < c["fim"]: return i, c
    return len(CENAS) - 1, CENAS[-1]
def cena_tipo(tp, brinquedo=None):
    return next(c for c in CENAS if c["tipo"] == tp and (brinquedo is None or c.get("brinquedo") == brinquedo))
def em(f, t, pad=0.0): return f is not None and f["ini"] - pad <= t < f["fim"] + pad
def anda(t, t0, t1, x0, x1):
    if t <= t0: return x0, None
    if t >= t1: return x1, None
    k = (t - t0) / (t1 - t0); vira = 0.7 if x1 > x0 else -0.7
    return lerp(x0, x1, ease_io(k)), andar((t - t0) * 9, vira)

def arco(p0, p1, k, alt):
    k = min(max(k, 0), 1); return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k) - alt * 4 * k * (1 - k))

def estado(t):
    ci, c = cena_de(t); tp = c["tipo"]; F = c.get("falas", []); f = lambda i: F[i] if i < len(F) else None
    S = {"bia": dict(x=900, p=pose("em_pe"), o="normal"), "vovo": dict(x=2200, p=pose("em_pe", vira=-0.4), o="feliz")}
    bi, vo = S["bia"], S["vovo"]
    def caminha(st, t0, t1, x0, x1):
        x, ps = anda(t, t0, t1, x0, x1); st["x"] = x
        if ps: st["p"] = ps
        return ps is not None
    # posições acumuladas por cena
    if tp == "titulo":
        bi.update(x=960, p=pose("tchau", bR=20 + 25 * math.sin(t * 9), vira=0, pulo=14 * abs(math.sin(t * 4))), o="feliz"); return S
    if tp == "procura":
        bi["x"] = 900
        caminha(bi, f(0)["ini"], f(0)["ini"] + 1.4, 900, 720)
        if t >= f(0)["ini"] + 1.4: bi.update(x=720, p=pose("procura", vira=0.7 * math.sin((t - f(0)["ini"]) * 2.4)), o="normal")
        if t >= f(1)["ini"] - 0.1: bi.update(p=pose("chama", vira=0.5), o="triste")
        if t >= f(1)["fim"]: bi.update(p=pose("triste", vira=0.3), o="chorando")
        return S
    bi["x"] = 720
    if tp == "vovo_chega":
        bi.update(p=pose("triste", vira=0.5), o="chorando")
        vo["x"] = 1340; caminha(vo, c["ini"] - 0.2, f(0)["fim"] + 0.4, 2200, 1340)
        if vo["p"]["vira"] == -0.4: vo["p"] = pose("em_pe", vira=-0.5)
        if em(f(1), t, 0.1): bi.update(p=pose("cruza", vira=0.5, pulo=8 * abs(math.sin(t * 8))), o="chorando")
        if em(f(2), t): vo.update(p=pose("cintura", vira=0.7 * math.sin((t - f(2)["ini"]) * 2)), o="normal")
        if em(f(3), t, 0.2): vo.update(p=pose("aponta_d", vira=0.5), o="feliz"); bi.update(o="triste")
        if t >= f(4)["ini"] - 0.1:
            bi.update(p=pose("vibra", vira=0.3, pulo=50 * abs(math.sin((t - f(4)["ini"]) * 6))), o="feliz"); vo["o"] = "feliz"
        caminha(bi, f(4)["fim"] + 0.1, c["fim"], 720, 940); caminha(vo, f(4)["fim"] + 0.1, c["fim"], 1340, 1200)
        return S
    bi["x"], vo["x"] = 940, 1200; vo["p"] = pose("em_pe", vira=-0.5); bi["p"] = pose("em_pe", vira=0.4)
    if tp == "arrumar":
        bq = c["brinquedo"]
        if bq == "blocos":
            if em(f(0), t, 0.3): vo.update(p=pose("aponta_d", vira=0.6), o="feliz")
            if t >= f(1)["ini"]:
                for k in range(3):
                    t0 = joga_t("blocos", k); d = t - t0
                    if -0.35 <= d < 0.35: bi.update(p=pose("joga", vira=0.6, aR=lerp(30, 150, ease((d + 0.35) / 0.3))), o="feliz")
                vo.update(p=pose("palmas", aL=40 + 10 * math.sin(t * 20), aR=40 + 10 * math.sin(t * 20), vira=-0.4), o="feliz")
        if bq == "bola":
            caminha(bi, c["ini"], f(0)["ini"] + 0.5, 940, 1010)
            if t >= f(0)["ini"] + 0.5:
                bi["x"] = 1010; d = t - (f(0)["ini"] + 0.7)
                bi.update(p=pose("em_pe", vira=0.6, lR=0.9 if 0 < d < 0.35 else 0, aL=40, aR=40, tilt=-4 if 0 < d < 0.35 else 0), o="feliz")
                if d > 0.8: bi.update(p=pose("vibra", vira=0.4, pulo=30 * abs(math.sin(d * 7))))
            vo.update(p=pose("palmas", aL=40 + 10 * math.sin(t * 20), aR=40 + 10 * math.sin(t * 20), vira=-0.3) if t > f(0)["fim"] - 0.6 else pose("em_pe", vira=-0.5), o="feliz")
            if t > f(0)["ini"] + 0.5: bi["x"] = 1010
        if bq in ("carrinho", "livros"): bi["x"] = 1010
        if bq == "carrinho":
            if em(f(0), t, 0.2): vo.update(p=pose("aponta_e", vira=-0.7), o="surpresa"); bi.update(p=pose("em_pe", vira=0.5))
            if t >= f(1)["ini"] - 0.1: bi.update(p=pose("vibra", vira=0.7, pulo=24 * abs(math.sin(t * 8))), o="feliz")
        if bq == "livros":
            caminha(vo, c["ini"], f(0)["ini"] + 0.8, 1200, 1500)
            if t >= f(0)["ini"] + 0.8:
                vo["x"] = 1500; d = t - livro_t()
                vo.update(p=pose("estica", vira=0.2) if -0.6 < d < 0.4 else pose("segura", vira=-0.2), o="feliz")
                if d >= 0.4: vo["p"] = pose("em_pe", vira=-0.5)
            if t >= f(1)["ini"] - 0.1: bi.update(p=pose("palmas", aL=40 + 12 * math.sin(t * 22), aR=40 + 12 * math.sin(t * 22), vira=0.4, pulo=20 * abs(math.sin(t * 8))), o="feliz")
        return S
    vo["x"] = 1500; bi["x"] = 1010
    if tp == "achou":
        vo.update(p=pose("aponta_e", vira=-0.8), o="surpresa")
        if t >= f(1)["ini"] - 0.2:
            bi.update(p=pose("em_pe", vira=-0.6), o="surpresa"); caminha(bi, f(1)["ini"], f(1)["fim"] + 0.3, 1010, 600)
            if t >= f(1)["fim"] + 0.3: bi.update(x=600, p=pose("em_pe", vira=-0.6, aL=20, aR=20))
        else: bi.update(p=pose("em_pe", vira=-0.8), o="surpresa")
        if t >= f(2)["ini"] - 0.2:
            bi.update(x=600, p=pose("abraco", vira=0.0, pulo=10 * abs(math.sin(t * 5)), tilt=5 * math.sin(t * 3)), o="feliz"); vo.update(p=pose("palmas", vira=-0.6), o="feliz")
        return S
    if tp == "licao":
        bi.update(x=600, p=pose("abraco", vira=0.4), o="feliz"); vo.update(x=1500, p=pose("em_pe", vira=-0.6), o="feliz")
        caminha(vo, c["ini"], f(0)["ini"] + 1.6, 1500, 860)
        if t >= f(0)["ini"] + 1.6: vo.update(x=860, p=pose("em_pe", vira=-0.6))
        if em(f(1), t, 0.1): bi.update(p=pose("abraco", vira=0.2, tilt=8 * math.sin(t * 4), pulo=14 * abs(math.sin(t * 6))))
        if t >= f(2)["ini"] - 0.1:
            caminha(bi, f(2)["ini"], f(2)["ini"] + 0.6, 600, 700)
            if t >= f(2)["ini"] + 0.6: bi.update(x=700, p=pose("abraco", vira=0.6, tilt=6), o="feliz"); vo.update(p=pose("abraco", vira=-0.6, tilt=-6, aL=40, aR=40), o="feliz")
        if t >= f(4)["ini"] - 0.1: bi.update(x=700, p=pose("tchau", vira=0.0, aL=26, bL=-112, bR=20 + 25 * math.sin(t * 9), tilt=0), o="feliz"); vo.update(p=pose("tchau", vira=-0.2, bR=20 + 20 * math.sin(t * 7 + 1)), o="feliz")
        return S
    return S

def joga_t(bq, k):
    c = cena_tipo("arrumar", bq); f1 = c["falas"][1]; d = f1["fim"] - f1["ini"]
    return f1["ini"] + 0.15 + k * d * 0.3
def livro_t():
    c = cena_tipo("arrumar", "livros"); return c["falas"][0]["ini"] + 1.6

def brinquedos(t, S, maos):
    """Lista de (sprite, x, y, angulo, camada) com camada: 'guardado' (atrás da caixa) / 'chao' / 'voando'."""
    out = []
    # blocos
    cb = cena_tipo("arrumar", "blocos")
    for k, (cor, l, p0) in enumerate(BLOCOS):
        t0 = joga_t("blocos", k) if t > cb["ini"] - 1 else 1e9; d = t - t0
        dest = (CX["blocos"][0] - 30 + k * 30, CX["blocos"][1] - 10 - k * 6)
        if d < 0: out.append((R_["blocos"][k], p0[0], p0[1] - 30, 0, "chao"))
        elif d < 0.7: q = arco(p0, dest, d / 0.7, 280); out.append((R_["blocos"][k], q[0], q[1] - 30, d * 600, "voando"))
        else: out.append((R_["blocos"][k], dest[0], dest[1] - 30 - 10 * max(0, 1 - (d - 0.7) / 0.2) * 0, 0, "guardado"))
    # bola: quica até o cesto
    c = cena_tipo("arrumar", "bola"); t0 = c["falas"][0]["ini"] + 0.85; d = t - t0
    p0 = (1080, 1000); dest = (CX["bola"][0], CX["bola"][1] - 6)
    if d < 0: out.append((R_["bola"], p0[0], p0[1] - 36, 0, "chao"))
    else:
        pts = [p0, (1250, 1000), (1390, 1000), dest]; ds = [0.55, 0.45, 0.6]; acc = 0
        for i, dd in enumerate(ds):
            if d < acc + dd:
                q = arco(pts[i], pts[i + 1], (d - acc) / dd, [240, 150, 220][i]); out.append((R_["bola"], q[0], q[1] - 36, -d * 500, "voando")); break
            acc += dd
        else: out.append((R_["bola"], dest[0], dest[1] - 36, 0, "guardado"))
    # carrinho: anda pelo chão e pula na caixa
    c = cena_tipo("arrumar", "carrinho"); f1 = c["falas"][1]; t0 = f1["ini"] + 0.5; d = t - t0
    p0 = (1170, 1052); mid = (1600, 1052); dest = (CX["carrinho"][0], CX["carrinho"][1] - 4)
    if d < 0: out.append((R_["carro"], p0[0], p0[1] - 40, 0, "chao"))
    elif d < 1.6: k = ease_io(d / 1.6); out.append((R_["carro"], lerp(p0[0], mid[0], k), p0[1] - 40 - 4 * abs(math.sin(d * 30)), 3 * math.sin(d * 25), "voando"))
    elif d < 2.2: q = arco(mid, dest, (d - 1.6) / 0.6, 200); out.append((R_["carro"], q[0], q[1] - 40, -(d - 1.6) * 60, "voando"))
    else: out.append((R_["carro"], dest[0], dest[1] - 40, 0, "guardado"))
    # livros: a vovó leva até a prateleira
    tl = livro_t(); c = cena_tipo("arrumar", "livros"); d = t - tl
    p0 = (1010, 1046)
    if t < c["falas"][0]["ini"] + 0.8: out.append((R_["livros"], p0[0], p0[1] - 32, 0, "chao"))
    elif d < 0:
        k = ease((t - c["falas"][0]["ini"] - 0.8) / 0.4); m = maos["vovo"]["R"]; q = (lerp(p0[0], m[0], k), lerp(p0[1] - 32, m[1], k)); out.append((R_["livros"], q[0], q[1], 0, "voando"))
    elif d < 0.4: m = maos["vovo"]["R"]; q = arco((m[0], m[1]), (LIVRO_DEST[0], LIVRO_DEST[1] - 2), d / 0.4, 60); out.append((R_["livros"], q[0], q[1], 0, "voando"))
    else: out.append((R_["livros"], LIVRO_DEST[0], LIVRO_DEST[1] - 2, 0, "guardado"))
    # urso Bolinha: espia debaixo da cama até ser achado
    c = cena_tipo("achou"); f2 = c["falas"][2]; d = t - (f2["ini"] - 0.4)
    esc = (540, 912)
    if d < 0:
        wig = 6 * math.sin(t * 6) if t > c["ini"] else 0
        out.append((R_["urso"].crop((0, 0, R_["urso"].width, int(R_["urso"].height * 0.24))), esc[0], esc[1] + wig * 0.3, wig, "cama"))
    else:
        m = maos["bia"]; peito = ((m["L"][0] + m["R"][0]) / 2, (m["L"][1] + m["R"][1]) / 2 - 10)
        q = arco((esc[0], esc[1] + 40), peito, d / 0.5, 160) if d < 0.5 else peito
        out.append((R_["urso"], q[0], q[1], 8 * math.sin(t * 5) if d >= 0.5 else d * 400, "abraco"))
    return out

def fala_atual(t):
    cur = None
    for f in TODAS:
        if f["ini"] <= t: cur = f
    return cur
def olhares(t, S):
    f = fala_atual(t); fal = f["voz"] if f and t < f["fim"] + 0.5 else None; out = {}
    for q in S:
        o = "vovo" if q == "bia" else "bia"; alvo = fal if fal and fal != q else o
        out[q] = (S[alvo]["x"], CHAO - (270 if alvo == "bia" else 430))
    return out

def camera(t, S):
    f = fala_atual(t); cam = (f or {}).get("cam", "geral")
    def head(q): return S[q]["x"], CHAO - (270 if q == "bia" else 400)
    foco = 0.0
    if cam in S: (cx, cy), z, foco = head(cam), 1.75, 1.0
    elif cam == "dupla":
        (xa, ya), (xb, yb) = head("bia"), head("vovo"); cx = (xa + xb) / 2; cy = (ya + yb) / 2 + 40; z = max(1.0, min(1.35, 1920 / (abs(xa - xb) + 900))); foco = 0.6
    else: cx, cy, z = 960, 540, 1.0
    dt = t - (f["ini"] if f else 0); z *= 1 + 0.015 * min(dt, 4)
    if t > DUR - 2.5: z = lerp(z, 1.0, ease((t - DUR + 2.5) / 1.5)); cx = lerp(cx, 960, ease((t - DUR + 2.5) / 1.5)); cy = lerp(cy, 540, ease((t - DUR + 2.5) / 1.5))
    z = min(z, WS); vw, vh = W / z, H / z
    cx = min(max(cx, vw / 2), W - vw / 2); cy = min(max(cy, vh / 2), H - vh / 2)
    return cx - vw / 2, cy - vh / 2, vw, vh, foco

def bocas(fi): return {q: (BOCAS.get(q) or [0])[min(fi, len(BOCAS.get(q) or [0]) - 1)] for q in ("bia", "vovo")}

def faiscas(w, t):
    """Brilhos quando um brinquedo chega na casinha."""
    eventos = [(joga_t("blocos", k) + 0.7, (CX["blocos"][0], CX["blocos"][1] - 40)) for k in range(3)]
    cb = cena_tipo("arrumar", "bola"); eventos.append((cb["falas"][0]["ini"] + 0.85 + 1.6, (CX["bola"][0], CX["bola"][1] - 40)))
    cc = cena_tipo("arrumar", "carrinho"); eventos.append((cc["falas"][1]["ini"] + 0.5 + 2.2, (CX["carrinho"][0], CX["carrinho"][1] - 40)))
    eventos.append((livro_t() + 0.4, (LIVRO_DEST[0], LIVRO_DEST[1] - 20)))
    for t0, (x, y) in eventos:
        d = t - t0
        if 0 <= d < 0.9:
            for j in range(6):
                a = j * 1.047 + 0.3; r = 30 + 110 * ease(d / 0.9)
                cola(w, R_["estrela"], (x + r * math.cos(a)) * WS, (y + r * math.sin(a) * 0.7) * WS, sc=(1 - d / 0.9) * (0.8 + 0.3 * (j % 2)), ang=d * 200)

def mundo(t, fi, S, foco):
    w = (R_["quarto_blur"] if foco > 0.3 else R_["quarto"]).copy()
    b = bocas(fi); ol = olhares(t, S)
    sprites = {}; maos = {}
    for q in ("vovo", "bia"):
        st = S[q]; sp, pos, m = pessoa(q, st["x"], CHAO, st["p"], t, b[q], st["o"], ol[q]); sprites[q] = (sp, pos); maos[q] = m
    itens = brinquedos(t, S, maos)
    def poe(lst):
        for sp, x, y, ang, _ in lst: cola(w, sp, x * WS, y * WS, ang=ang)
    poe([i for i in itens if i[4] in ("guardado", "cama")])
    for bq, (x, y) in CX.items(): cola(w, R_["caixas"][bq], x * WS, (y + 40) * WS)
    for q, st in S.items():
        sc = 1.2 if q == "vovo" else 1.0; k = max(0.5, 1 - st["p"]["pulo"] / 140)
        sh = R_["sombra"].resize((int(300 * sc * 0.62 * WS * k), int(80 * 0.6 * WS))); w.alpha_composite(sh, (int(st["x"] * WS - sh.width / 2), int((CHAO - 4) * WS - sh.height / 2)))
    poe([i for i in itens if i[4] == "chao"])
    for q in ("vovo", "bia"):
        sp, pos = sprites[q]; w.alpha_composite(sp, (int(pos[0]), int(pos[1])))
    poe([i for i in itens if i[4] in ("voando", "abraco")])
    if S["bia"]["o"] == "feliz" and cena_de(t)[1]["tipo"] in ("achou", "licao") and t > cena_tipo("achou")["falas"][2]["ini"]:
        for j in range(5):   # corações subindo
            ph = (t * 0.6 + j * 0.2) % 1; x = S["bia"]["x"] + 90 * math.sin(j * 2.1 + t) ; y = CHAO - 300 - ph * 260
            cola(w, R_["coracao"], x * WS, y * WS, sc=0.5 + 0.5 * math.sin(ph * math.pi), k=1 - ph)
    faiscas(w, t)
    return w

def cartela(t, fi, S):
    fr = Image.new("RGBA", (W, H), (255, 160, 200, 255)); d = ImageDraw.Draw(fr)
    for i in range(16):
        x = (i * 173 + t * 40) % (W + 200) - 100; y = 120 + (i * 241) % 860; r = 30 + (i * 37) % 60
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 190, 220))
    st = S["bia"]; sp, pos, _ = pessoa("bia", 960 / 1.9, 1070 / 1.9, st["p"], t, bocas(fi)["bia"], st["o"], (960, 900), K=1.9)
    fr.alpha_composite(sp, (int(pos[0]), int(pos[1])))
    lt = t - CENAS[0]["ini"]
    cola(fr, texto("Bia e a Bagunça", 170, stroke=(220, 60, 140), sw=15), W / 2, 120 + 6 * math.sin(t * 3), sc=back(lt / 0.6))
    cola(fr, texto("dos Brinquedos", 120, stroke=(120, 90, 220), sw=12), W / 2, 260, sc=back((lt - 0.4) / 0.5), ang=-2)
    return fr

def estado_suave(t):
    base = estado(t); outros = [estado(max(0, t - d)) for d in (0.04, 0.08, 0.12)]
    for q in base:
        ps = [base[q]["p"]] + [o[q]["p"] for o in outros]; base[q]["p"] = {k: sum(p[k] for p in ps) / len(ps) for k in base[q]["p"]}
    return base

def frame(fi):
    prepara(); t = fi / FPS; S = estado_suave(t); ci, c = cena_de(t)
    if c["tipo"] == "titulo": fr = cartela(t, fi, S)
    else:
        x0, y0, vw, vh, foco = camera(t, S); w = mundo(t, fi, S, foco)
        fr = w.resize((W, H), Image.BICUBIC, box=(x0 * WS, y0 * WS, (x0 + vw) * WS, (y0 + vh) * WS))
    fr.alpha_composite(R_["vin"])
    if t < 0.4 or t > DUR - 1.0:
        k = min(t / 0.4, (DUR - t) / 1.0); fr = Image.blend(Image.new("RGBA", fr.size, (255, 255, 255, 255)), fr, max(0, min(k, 1)))
    return fr.convert("RGB")
def frame_bytes(fi): return frame(fi).tobytes()

def miniatura(path):
    prepara(); c = cena_tipo("achou"); t = c["falas"][2]["ini"] + 1.0; S = estado(t)
    w = mundo(t, 0, S, 0.0); x0, y0 = 300, 330; fr = w.resize((W, H), Image.LANCZOS, box=(x0 * WS, y0 * WS, (x0 + 1200) * WS, (y0 + 675) * WS))
    fr.alpha_composite(R_["vin"])
    cola(fr, texto("Achei o", 140, stroke=(220, 60, 140), sw=14), 1420, 150, ang=4); cola(fr, texto("Bolinha!", 170, stroke=(120, 90, 220), sw=15), 1450, 310, ang=4)
    fr.convert("RGB").resize((1280, 720), Image.LANCZOS).save(path, quality=92)

if __name__ == "__main__":
    if os.environ.get("THUMB"): miniatura(os.environ["THUMB"])
    if OUT != "-":
        os.makedirs(OUT, exist_ok=True)
        ts = os.environ.get("PREV_TS"); tss = [float(x) for x in ts.split(",")] if ts else [f["ini"] + 0.6 for f in TODAS]
        for x in tss: frame(int(x * FPS)).save(f"{OUT}/t{x:05.1f}.png"); print("preview", round(x, 1), file=sys.stderr)
    else:
        nf = int(DUR * FPS)
        with Pool(int(os.environ.get("JOBS", os.cpu_count() or 2))) as pool:
            for b in pool.imap(frame_bytes, range(nf), chunksize=8): sys.stdout.buffer.write(b)
