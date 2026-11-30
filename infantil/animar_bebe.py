"""Animador do Bebê Téo (rotinas: lavar as mãos, escovar os dentes). Tudo desenhado em código.
Braços articulados (cinemática inversa): basta dizer onde cada mão deve estar em cada momento.
Uso: animar_bebe.py linha_tempo.json FONTS_DIR -            → frames RGB24 1920x1080@30 em stdout
     animar_bebe.py linha_tempo.json FONTS_DIR PREVIEW_DIR  → PNGs nos tempos de PREV_TS (env)
     THUMB=arquivo.jpg ...                                   → também salva a miniatura 1280x720"""
import sys, os, math, random, json
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho as D
from desenho import Tela, ease, ease_io, back, lerp, lerp2, cola, texto, estrela, bolha, WHITE, INK

LT = json.load(open(sys.argv[1], encoding="utf-8")); D.FONT_DIR = sys.argv[2]; OUT = sys.argv[3]
W, H, FPS = 1920, 1080, LT["fps"]; DUR = LT["dur"]
CENAS = LT["cenas"]; BOCA = LT["boca"]

SKIN, SKIN_O = (255, 214, 186), (200, 128, 104)
ROUPA, ROUPA_O = (255, 204, 70), (214, 150, 30)
HAIR = (160, 98, 60)
AZUL, ROSA, VERDE = (90, 170, 255), (255, 120, 170), (100, 196, 110)
BX = 960
SL0, SR0 = (840, 612), (1080, 612)          # ombros
UA, FA = 142, 136                            # braço e antebraço
REST_L, REST_R = (858, 772), (1062, 772)
KNOB = (1018, 704); CUP = (688, 700); TUBE = (1236, 770); PUMP = (1262, 586)

# ---------- cenário fixo ----------
def fundo():
    t = Tela(W, H)
    t.rrect((0, 0, W, H), 0, (206, 238, 232))
    for x in range(0, W + 1, 96): t.line([(x, 0), (x, 760)], (226, 248, 244), 4)
    for y in range(0, 761, 96): t.line([(0, y), (W, y)], (226, 248, 244), 4)
    t.rrect((0, 0, W, 34), 0, (180, 222, 214))
    # espelho
    t.rrect((150, 170, 520, 600), 60, (232, 190, 140), (190, 140, 90), 8); t.rrect((182, 202, 488, 568), 44, (200, 230, 250))
    t.poly([(230, 520), (420, 230), (460, 260), (270, 548)], (230, 246, 255)); t.poly([(320, 540), (460, 330), (476, 352), (342, 556)], (230, 246, 255))
    # prateleira com patinho e plantinha
    t.rrect((1440, 300, 1800, 326), 10, (232, 190, 140), (190, 140, 90), 5)
    t.ell(1520, 268, 44, 32, (255, 214, 60), (210, 160, 30), 5); t.ell(1552, 230, 24, 22, (255, 214, 60), (210, 160, 30), 5)
    t.poly([(1572, 228), (1600, 236), (1572, 242)], (255, 140, 40)); t.ell(1558, 224, 4, 4, INK)
    t.rrect((1680, 240, 1750, 300), 12, (240, 140, 110), (190, 90, 70), 5)
    for a, l in ((-40, 70), (0, 80), (40, 70), (-15, 60), (20, 62)):
        r = math.radians(a - 90); t.capsula((1715, 244), (1715 + l * math.cos(r), 244 + l * math.sin(r)), 9, (110, 190, 110), (60, 130, 70), 3)
    # ganchinho da toalha
    t.ell(1650, 412, 16, 16, (190, 200, 215), (120, 130, 150), 4)
    return t.fim()

def toalha_pendurada():
    t = Tela(220, 330, 1, 1540, 400)
    t.poly([(1560, 416), (1740, 416), (1730, 720), (1570, 720)], (255, 170, 200), (220, 110, 150), 6)
    for y in (640, 670): t.line([(1572, y), (1728, y)], WHITE, 10)
    t.ell(1650, 416, 92, 18, (255, 150, 190), (220, 110, 150), 5)
    return t.fim()

def frente():
    """Bancada, pia, torneira, copo e sabonete (fica na frente do corpo do bebê). Origem em y=560."""
    t = Tela(W, 520, 1, 0, 560)
    t.rrect((0, 740, W, 806), 0, (250, 250, 253)); t.line([(0, 740), (W, 740)], (210, 214, 226), 6)
    t.rrect((0, 806, W, 1080), 0, (196, 178, 240)); t.line([(0, 806), (W, 806)], (160, 140, 210), 8)
    for x0 in (60, 520, 1420): t.rrect((x0, 840, x0 + 420, 1060), 26, (210, 194, 248), (170, 150, 220), 5)
    for x in (460, 940, 1440): t.ell(x, 950, 14, 14, (255, 214, 90), (200, 150, 40), 4)
    t.ell(BX, 772, 206, 40, (255, 255, 255), (180, 190, 210), 6); t.ell(BX, 776, 176, 26, (204, 224, 240)); t.ell(BX, 784, 12, 5, (150, 165, 190))
    # torneira
    t.rrect((942, 626, 978, 748), 14, (200, 212, 226), (110, 130, 150), 5)
    t.ell(BX, 622, 34, 18, (214, 226, 238), (110, 130, 150), 5)
    t.rrect((946, 622, 974, 660), 10, (214, 226, 238), (110, 130, 150), 5); t.ell(BX, 660, 15, 7, (80, 96, 120))
    t.ell(902, 712, 20, 14, (110, 170, 255), (60, 110, 200), 4); t.ell(KNOB[0], 712, 20, 14, (255, 120, 120), (200, 70, 70), 4)
    # copo (escova entra/sai)
    t.rrect((648, 650, 728, 750), 16, (120, 200, 255), (60, 140, 210), 5); t.ell(688, 650, 40, 10, (90, 170, 230), (60, 140, 210), 4)
    for i, x in enumerate((662, 688, 714)): t.ell(x, 708, 7, 7, (255, 255, 255, 170))
    # sabonete líquido (sem a cabeça da bomba)
    t.rrect((1214, 640, 1300, 752), 24, (255, 160, 200), (210, 100, 150), 5)
    t.rrect((1226, 672, 1288, 724), 14, WHITE); t.ell(1247, 692, 10, 9, (255, 110, 160)); t.ell(1266, 692, 10, 9, (255, 110, 160))
    t.poly([(1238, 696), (1275, 696), (1257, 716)], (255, 110, 160))
    t.rrect((1248, 606, 1266, 642), 5, (240, 240, 245), (150, 150, 170), 4)
    return t.fim()

# ---------- poses por cena ----------
def falas(c): return c.get("falas", [])
def secao_feita(ci):
    """Sujeira e espuma dependem de quanto da lavagem já aconteceu."""
    return [c["tipo"] for c in CENAS[:ci]]

def estado(ci, lt):
    c = CENAS[ci]; tp = c["tipo"]; F = falas(c); t = c["ini"] + lt; dur = c["fim"] - c["ini"]
    antes = secao_feita(ci)
    S = dict(L=REST_L, R=REST_R, dx=0.0, dy=0.0, expr="normal", escova="copo", pasta="enxaguar" in antes or tp in ("escovar",) and False,
             tubo="balcao", toalha="gancho", agua=0.0, espuma=0.0, sujeira=0.0 if "enxaguar" in antes else 1.0,
             boca_espuma=0.0, inc=0.0, bomba=0.0, sorriso=False, brilho_maos=0.0, brilho_boca=0.0, olhar=None)
    S["pasta"] = False
    if "pasta" in antes and "cuspir" not in antes: S.update(escova="E", pasta=True)
    if "cuspir" in antes: S.update(escova="copo")
    sway = math.sin(t * 2 * math.pi * 0.9)
    S["dy"] = -4 * abs(sway)
    def fala(i): return F[i] if i < len(F) else None
    def em(i, pad=0.0): f = fala(i); return f is not None and f["ini"] - pad <= t < f["fim"] + pad
    if tp == "abertura":
        S["dy"] = 680 * (1 - back((t - (c["fim"] - 1.2)) / 0.9)); S["expr"] = "feliz"
    elif tp == "oi":
        if t < F[1]["ini"] - 0.15:
            S["R"] = (1196 + 36 * math.sin(t * 10), 432 + 10 * math.cos(t * 10)); S["expr"] = "feliz"
        else:
            S["L"] = (884 + 8 * math.sin(t * 18), 556); S["R"] = (1036 - 8 * math.sin(t * 18), 556); S["expr"] = "surpresa"
            S["olhar"] = (BX, 560)
    elif tp in ("molhar", "enxaguar"):
        liga = 0.4 if tp == "enxaguar" else 0.9
        if lt < liga + 0.45: S["R"] = KNOB; S["agua"] = ease((lt - liga) / 0.3)
        else:
            k = 7 if tp == "molhar" else 9
            S["L"] = (926 + 12 * math.sin(t * k), 742); S["R"] = (994 - 12 * math.sin(t * k), 742); S["agua"] = 1
        if lt > dur - 0.75: S["R"] = KNOB; S["agua"] = 1 - ease((lt - (dur - 0.5)) / 0.25)
        S["olhar"] = (BX, 720)
        if tp == "molhar" and em(1): S["expr"] = "surpresa"; S["dx"] = 5 * math.sin(t * 45)
        if tp == "enxaguar":
            S["espuma"] = 1 - ease((lt - 0.8) / 1.6); S["sujeira"] = 1 - ease((lt - 0.8) / 1.8)
            if em(1): S["expr"] = "feliz"
    elif tp == "sabao":
        if lt < 2.3:
            S["R"] = (PUMP[0], PUMP[1] + 4); S["olhar"] = PUMP
            if 0.6 < lt < 2.1:
                b = max(0, math.sin((lt - 0.6) * 2 * math.pi * 1.4)); S["bomba"] = 18 * b; S["R"] = (PUMP[0], PUMP[1] + 4 + 18 * b)
            S["espuma"] = 0.35 * ease((lt - 1.0) / 1.0)
        else:
            S["L"] = (926 + 22 * math.sin(t * 8), 726); S["R"] = (994 - 22 * math.sin(t * 8), 726); S["espuma"] = lerp(0.35, 1, ease((lt - 2.3) / 0.8))
            S["olhar"] = (BX, 720)
        if em(1): S["expr"] = "feliz"
    elif tp == "esfregar":
        w = 2 * math.pi * (2.0 if not em(1, 0.2) else 3.0)
        S["L"] = (926 + 32 * math.sin(w * t), 722 + 14 * math.cos(w * t)); S["R"] = (994 - 32 * math.sin(w * t), 722 - 14 * math.cos(w * t))
        S["dx"] = 16 * math.sin(t * 2 * math.pi); S["dy"] = -10 * abs(math.sin(t * 2 * math.pi)); S["espuma"] = 1; S["expr"] = "feliz"; S["olhar"] = (BX, 720)
    elif tp == "secar":
        if t < F[1]["ini"] - 0.1:
            S["toalha"] = "maos"; S["L"] = (904, 704 + 24 * math.sin(t * 9)); S["R"] = (1016, 704 - 24 * math.sin(t * 9)); S["olhar"] = (BX, 700)
        else:
            S["L"] = (856, 556 + 6 * math.sin(t * 6)); S["R"] = (1064, 556 + 6 * math.sin(t * 6 + 1)); S["expr"] = "feliz"
            S["brilho_maos"] = ease((t - F[1]["ini"]) / 0.4)
            if em(2, 0.3): S["dy"] = -26 * abs(math.sin(t * 7))
    elif tp == "pasta":
        S["escova"] = "E"; S["tubo"] = "D"
        if lt < 0.4: S["escova"] = "copo"; S["tubo"] = "balcao"; S["L"] = (CUP[0] + 4, 640); S["R"] = TUBE
        elif lt < 1.1: S["L"] = (CUP[0] + 4, 640); S["R"] = TUBE
        else: S["L"] = (884, 694); S["R"] = (1016, 640 + 3 * math.sin(t * 20) * (1 if em(2) else 0))
        if em(1): S["expr"] = "feliz"
        if len(F) > 2 and t > F[2]["ini"] + 1.4: S["pasta"] = True
        S["olhar"] = (980, 680)
    elif tp == "escovar":
        S["escova"] = "E"; S["pasta"] = True; S["sorriso"] = True
        if lt < 0.6: S["tubo"] = "D"; S["R"] = TUBE
        w = t * 2 * math.pi * 2.6
        S["L"] = (838 + 26 * math.sin(w), 474 + 8 * math.sin(2 * w)); S["boca_espuma"] = ease((lt - 0.4) / 1.5)
        S["dx"] = 6 * math.sin(t * 2 * math.pi * 0.8); S["expr"] = "feliz"
    elif tp == "cuspir":
        S["boca_espuma"] = 1.0; S["escova"] = "E"; S["pasta"] = True
        if lt < 1.0: S["L"] = (CUP[0] + 4, 638)
        if lt >= 0.85: S["escova"] = "copo"
        if em(1, 0.25):
            k = math.sin(min(1, max(0, (t - F[1]["ini"] + 0.25) / (F[1]["fim"] - F[1]["ini"] + 0.5))) * math.pi); S["inc"] = 60 * k; S["dy"] = 30 * k
            S["L"] = (880, 770); S["R"] = (1040, 770)
        if t > F[1]["fim"]: S["boca_espuma"] = 0.0
        if len(F) > 2 and t >= F[2]["ini"] - 0.15:
            S["sorriso"] = True; S["expr"] = "feliz"; S["brilho_boca"] = ease((t - F[2]["ini"]) / 0.3)
            S["L"] = (856, 470); S["R"] = (1064, 470)
            if len(F) > 3 and em(3, 0.3): S["dy"] = -26 * abs(math.sin(t * 7))
    elif tp == "final":
        S["expr"] = "feliz"
        if t < F[1]["ini"]:
            S["L"] = (738 + 16 * math.sin(t * 12), 392); S["R"] = (1182 - 16 * math.sin(t * 12), 392); S["dy"] = -36 * abs(math.sin(t * 6))
        elif t < F[2]["ini"]:
            a = abs(math.sin(t * math.pi * 2.6)); S["L"] = (928 - 50 * a, 560); S["R"] = (992 + 50 * a, 560); S["dy"] = -10 * a
        else:
            S["R"] = (1196 + 36 * math.sin(t * 10), 432 + 10 * math.cos(t * 10)); S["dy"] = -8 * abs(math.sin(t * 5))
    return S

def estado_t(t):
    ci = next((i for i, c in enumerate(CENAS) if t < c["fim"]), len(CENAS) - 1)
    S = estado(ci, t - CENAS[ci]["ini"])
    lt = t - CENAS[ci]["ini"]
    if ci > 0 and lt < 0.45:   # transição suave das mãos entre cenas
        P = estado(ci - 1, CENAS[ci - 1]["fim"] - CENAS[ci - 1]["ini"] - 1e-3); k = ease_io(lt / 0.45)
        for h in ("L", "R"): S[h] = lerp2(P[h], S[h], k)
        for h in ("dx", "dy", "inc"): S[h] = lerp(P[h], S[h], k)
    return ci, S

# ---------- bebê ----------
def ik(s, alvo, lado):
    dx, dy = alvo[0] - s[0], alvo[1] - s[1]; d = math.hypot(dx, dy); dmax = UA + FA - 2
    if d > dmax: alvo = (s[0] + dx * dmax / d, s[1] + dy * dmax / d); d = dmax
    d = max(d, abs(UA - FA) + 1); base = math.atan2(dy, dx)
    a = math.acos(max(-1, min(1, (UA ** 2 + d ** 2 - FA ** 2) / (2 * UA * d))))
    cands = [(s[0] + UA * math.cos(base + sg * a), s[1] + UA * math.sin(base + sg * a)) for sg in (1, -1)]
    cot = max(cands, key=lambda p: (p[0] - BX) * lado + 0.35 * p[1])   # cotovelo para fora e para baixo
    return cot, alvo

def corpo_cabeca(t, fi, S):
    ox, oy = 520, 80; T = Tela(880, 840, 1, ox, oy)
    dx, dy = S["dx"], S["dy"]
    T.rrect((800 + dx, 566 + dy, 1120 + dx, 900 + dy), 130, ROUPA, ROUPA_O, 7)
    T.ell(BX + dx, 640 + dy, 34, 30, (255, 240, 200)); T.poly([(BX + dx, 618 + dy), (BX + 20 + dx, 650 + dy), (BX - 20 + dx, 650 + dy)], (255, 160, 60))
    T.ell(BX + dx, 566 + dy, 92, 26, WHITE, ROUPA_O, 5)
    hx = BX + dx + 6 * math.sin(t * 1.7); hy = 360 + dy + S["inc"]
    for s in (-1, 1): T.ell(hx + s * 172, hy + 22, 34, 38, SKIN, SKIN_O, 6); T.ell(hx + s * 172, hy + 22, 16, 20, (255, 180, 160))
    T.ell(hx, hy, 180, 168, SKIN, SKIN_O, 7)
    T.ell(hx - 60, hy - 100, 60, 26, (255, 255, 255, 60))
    # cabelinho (topete enroladinho)
    T.ell(hx - 10, hy - 160, 46, 20, HAIR); T.arc(hx + 18, hy - 196, 30, 30, 120, 400, HAIR, 12); T.ell(hx + 42, hy - 178, 7, 7, HAIR)
    # olhos
    pisc = (t % 3.1) < 0.12 and S["expr"] != "feliz"
    look = S["olhar"] or (lerp(S["L"][0], S["R"][0], 0.5), lerp(S["L"][1], S["R"][1], 0.5))
    for s in (-1, 1):
        ex, ey = hx + s * 66, hy - 8
        vx, vy = look[0] - ex, look[1] - ey; n = math.hypot(vx, vy) or 1; px, py = ex + 7 * vx / n, ey + 7 * vy / n
        if S["expr"] == "feliz" and not S["sorriso"]: T.arc(ex, ey + 10, 30, 26, 200, 340, INK, 9)
        elif pisc: T.arc(ex, ey - 6, 28, 18, 20, 160, INK, 8)
        else:
            sc = 1.18 if S["expr"] == "surpresa" else 1.0
            T.ell(px, py, 30 * sc, 36 * sc, INK); T.ell(px - 9, py - 12, 11 * sc, 12 * sc, WHITE); T.ell(px + 10, py + 12, 5, 5, WHITE)
        sob = -16 if S["expr"] == "surpresa" else 0
        T.arc(ex, ey - 56 + sob, 26, 12, 200, 340, HAIR, 7)
    for s in (-1, 1): T.ell(hx + s * 108, hy + 58, 32, 20, (255, 130, 150, 120))
    T.ell(hx, hy + 40, 13, 10, (240, 170, 150))
    # boca
    mx, my = hx, hy + 90; o = BOCA[min(fi, len(BOCA) - 1)]
    if S["sorriso"]:
        T.d.chord(T.box(mx - 60, my - 44, mx + 60, my + 44), 0, 180, fill=(150, 40, 60), outline=SKIN_O, width=int(6 * T.k))
        T.rrect((mx - 46, my, mx + 46, my + 16), 6, WHITE)
        for xx in (-23, 0, 23): T.line([(mx + xx, my), (mx + xx, my + 16)], (230, 230, 236), 2)
        T.ell(mx, my + 32, 26, 9, (255, 120, 140))
    elif o < 0.08:
        T.arc(mx, my - 14, 34, 26, 25, 155, (150, 60, 70), 8)
    else:
        rx, ry = 22 + 18 * o, 8 + 30 * o
        T.ell(mx, my + ry * 0.3, rx, ry, (150, 40, 60), (120, 30, 50), 4)
        T.rrect((mx - 12, my + ry * 0.3 - ry + 2, mx + 12, my + ry * 0.3 - ry + 12), 3, WHITE)
        T.ell(mx, my + ry * 0.85, rx * 0.6, ry * 0.4, (255, 120, 140))
    if S["boca_espuma"] > 0.02:
        rnd = random.Random(int(t * 6))
        for i in range(int(14 * S["boca_espuma"])):
            a = i / 14 * 2 * math.pi; r = 64 + 6 * math.sin(t * 9 + i)
            T.ell(mx + r * math.cos(a) * 1.0, my + 4 + r * 0.55 * math.sin(a), 12 + 6 * ((i * 7) % 3), 11 + 5 * ((i * 5) % 3), (255, 255, 255, 235))
    return T.fim(), (ox, oy)

def bracos(t, S):
    ox, oy = 470, 300; T = Tela(980, 620, 1, ox, oy)
    dx, dy = S["dx"], S["dy"]
    SL, SR = (SL0[0] + dx, SL0[1] + dy), (SR0[0] + dx, SR0[1] + dy)
    ab = 0 if S["dy"] < 300 else S["dy"]   # na abertura, as mãos sobem junto com o corpo
    L = (S["L"][0], S["L"][1] + ab); R = (S["R"][0], S["R"][1] + ab)
    # cabeça da bomba do sabonete
    py = PUMP[1] + 10 + S["bomba"]
    T.rrect((1238, py, 1290, py + 18), 6, (240, 240, 245), (150, 150, 170), 4); T.rrect((1214, py + 3, 1240, py + 13), 4, (240, 240, 245), (150, 150, 170), 3)
    # escova no copo / tubo no balcão
    def escova(p, ang, pasta):
        c, s_ = math.cos(ang), math.sin(ang); hp = (p[0] + 104 * c, p[1] + 104 * s_)
        T.capsula((p[0] - 44 * c, p[1] - 44 * s_), hp, 11, (90, 180, 255), (40, 110, 200), 4)
        nx, ny = -s_, c   # normal (cerdas)
        cab = [(hp[0] - 6 * c - 10 * nx, hp[1] - 6 * s_ - 10 * ny), (hp[0] + 34 * c - 10 * nx, hp[1] + 34 * s_ - 10 * ny),
               (hp[0] + 34 * c - 36 * nx, hp[1] + 34 * s_ - 36 * ny), (hp[0] - 6 * c - 36 * nx, hp[1] - 6 * s_ - 36 * ny)]
        T.poly(cab, WHITE, (150, 170, 200), 3)
        if pasta: T.ell(hp[0] + 14 * c - 46 * nx, hp[1] + 14 * s_ - 46 * ny, 24, 14, (150, 230, 210), (80, 170, 150), 3)
    def tubo(p, aperta=0):
        T.capsula((p[0] - 52, p[1]), (p[0] + 40, p[1]), 18 - 5 * aperta, WHITE, (150, 160, 190), 4)
        T.rrect((p[0] + 38, p[1] - 12, p[0] + 64, p[1] + 12), 5, (255, 100, 120), (190, 60, 80), 3)
        T.line([(p[0] - 30, p[1] - 6), (p[0] + 20, p[1] - 6)], (110, 200, 180), 6)
    if S["escova"] == "copo": escova((CUP[0] + 8, 636), -math.pi / 2 - 0.12, False)
    if S["tubo"] == "balcao": tubo(TUBE)
    if S["toalha"] == "maos":
        a, b = L, R; w = 16 * math.sin(t * 9)
        T.poly([(a[0] - 30, a[1] - 40), (b[0] + 30, b[1] - 40 + w), (b[0] + 36, b[1] + 70 + w), (a[0] - 36, a[1] + 70)], (255, 170, 200), (220, 110, 150), 5)
        for k in (0.55, 0.75): T.line([(lerp(a[0] - 34, a[0] - 34, 0), a[1] - 40 + 110 * k), (b[0] + 34, b[1] - 40 + 110 * k + w)], WHITE, 8)
    for s, lado, alvo in ((SL, -1, L), (SR, 1, R)):
        cot, mao = ik(s, alvo, lado)
        T.capsula(s, cot, 36, ROUPA, ROUPA_O, 6); T.capsula(cot, mao, 29, SKIN, SKIN_O, 6)
        T.ell(cot[0], cot[1], 30, 30, ROUPA)                           # costura manga/antebraço
        T.ell(s[0], s[1], 34, 34, ROUPA)
    for lado, alvo, s in ((-1, L, SL), (1, R, SR)):
        _, m = ik(s, alvo, lado)
        if lado == -1 and S["escova"] == "E": escova((m[0], m[1] + 4), 0.0, S["pasta"])
        if lado == 1 and S["tubo"] == "D": tubo((m[0] - 6, m[1] + 4), 0.4 * abs(math.sin(t * 20)))
        T.ell(m[0], m[1], 40, 38, SKIN, SKIN_O, 6); T.ell(m[0] - 30 * lado, m[1] - 18, 15, 18, SKIN, SKIN_O, 5); T.ell(m[0] - 22 * lado, m[1] - 10, 14, 14, SKIN)
        if S["sujeira"] > 0.02:
            for ddx, ddy, r in ((-12, -6, 10), (14, 8, 8), (2, 18, 6), (-18, 14, 5)):
                T.ell(m[0] + ddx, m[1] + ddy, r, r * 0.8, (130, 90, 60, int(200 * S["sujeira"])))
        if S["espuma"] > 0.02:
            for i in range(int(3 + 9 * S["espuma"])):
                a = i * 2.4 + t * 0.6; r = 30 + 8 * ((i * 3) % 4)
                T.ell(m[0] + r * math.cos(a), m[1] + r * 0.8 * math.sin(a), 11 + 4 * (i % 3), 10 + 4 * (i % 3), (255, 255, 255, 235))
    return T.fim(), (ox, oy), L, R

# ---------- partículas ----------
def gera_bolhas():
    rnd = random.Random(21); out = []
    for c in CENAS:
        dens = {"sabao": 5, "esfregar": 14, "enxaguar": 4, "final": 8}.get(c["tipo"], 0)
        if not dens: continue
        a = c["ini"] + (2.3 if c["tipo"] == "sabao" else 0.2); b = c["fim"] - (1.8 if c["tipo"] == "enxaguar" else 0.3)
        tt = a
        while tt < b:
            if c["tipo"] == "final": x, y = rnd.uniform(200, 1720), rnd.uniform(700, 1000)
            else: x, y = BX + rnd.uniform(-110, 110), rnd.uniform(680, 760)
            out.append((tt, x, y, rnd.uniform(60, 150), rnd.uniform(0, 6.28), rnd.choice((14, 20, 26, 34, 44)), rnd.uniform(1.4, 3.0)))
            tt += 1 / dens * rnd.uniform(0.5, 1.5)
    return out

R_ = {}
def prepara():
    if R_: return
    R_["bg"] = fundo(); R_["fg"] = frente(); R_["toalha"] = toalha_pendurada()
    R_["bolha"] = {r: bolha(r) for r in (14, 20, 26, 34, 44)}; R_["bolhas"] = gera_bolhas()
    R_["estrela"] = estrela(36); R_["estrela_p"] = estrela(22, (255, 255, 255))
    rnd = random.Random(9)
    R_["confete"] = [(rnd.uniform(0, W), rnd.uniform(-900, -20), rnd.uniform(180, 320), rnd.uniform(0, 6.28), rnd.uniform(2, 5),
                      rnd.choice([(255, 90, 110), (255, 200, 40), (90, 190, 255), (140, 220, 90), (190, 120, 255), (255, 150, 60)])) for _ in range(170)]
    R_["chips"] = {}

PASSOS = {"maos": (["Molhar", "Sabão", "Esfregar", "Enxaguar", "Secar"], AZUL), "dentes": (["Pasta", "Escovar", "Cuspir"], ROSA)}
def chip(rot, n, estado_, cor):
    key = (rot, n, estado_)
    if key in R_["chips"]: return R_["chips"][key]
    f = texto(rot, 46, fill=(255, 255, 255) if estado_ != "todo" else (130, 130, 150), stroke=(0, 0, 0), sw=0, nome="Fredoka-SemiBold.ttf", sombra=False)
    w = f.width + 80; T = Tela(w + 10, 92)
    bg = {"todo": (255, 255, 255), "agora": cor, "feito": VERDE}[estado_]
    T.rrect((5, 5, w + 5, 87), 41, bg, (255, 255, 255) if estado_ != "todo" else (210, 214, 226), 4)
    T.ell(44, 43, 26, 26, (255, 255, 255) if estado_ != "todo" else (232, 236, 244))
    if estado_ == "feito": T.line([(32, 44), (41, 54), (58, 32)], VERDE, 8)
    im = T.fim()
    if estado_ != "feito":
        num = texto(str(n), 36, fill=cor if estado_ == "agora" else (150, 150, 170), stroke=(0, 0, 0), sw=0, nome="Fredoka-Bold.ttf", sombra=False)
        im.alpha_composite(num, (44 - num.width // 2, 43 - num.height // 2 - 2))
    im.alpha_composite(f, (70, 43 - f.height // 2))
    R_["chips"][key] = im; return im

def frame(fi, thumb=False):
    prepara(); t = fi / FPS; ci, S = estado_t(t); c = CENAS[ci]; tp = c["tipo"]; lt = t - c["ini"]
    fr = R_["bg"].copy()
    if S["toalha"] != "maos": fr.alpha_composite(R_["toalha"], (1540, 400))
    cb, (ox, oy) = corpo_cabeca(t, fi, S); fr.alpha_composite(cb, (ox, oy))
    fr.alpha_composite(R_["fg"], (0, 560))
    # água da torneira
    if S["agua"] > 0.01:
        ov = Image.new("RGBA", (200, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); a = S["agua"]
        top, bot = 6, int(lerp(10, 170, a)); d.rounded_rectangle((86, top, 114, bot), 12, fill=(150, 210, 255, 200))
        for k in range(4):
            y = top + ((t * 260 + k * 45) % max(bot - top, 1)); d.line((94, y, 94, y + 18), fill=(255, 255, 255, 230), width=4)
        fr.alpha_composite(ov, (BX - 100, 654))
    br, (bx, by), L, R = bracos(t, S); fr.alpha_composite(br, (bx, by))
    d = ImageDraw.Draw(fr)
    if S["agua"] > 0.5:   # respingos nas mãos
        for k in range(14):
            ph = (t * 2.2 + k * 0.137) % 1; ang = math.pi + (k % 7) / 6 * math.pi; v = 120 + 40 * (k % 3)
            x = BX + math.cos(ang) * v * ph * 1.4; y = 706 + math.sin(ang) * v * ph + 300 * ph * ph
            r = 7 * (1 - ph) + 2; d.ellipse((x - r, y - r, x + r, y + r), fill=(160, 215, 255))
    # bolhas de sabão
    for t0, x0, y0, v, ph, r, life in R_["bolhas"]:
        a = t - t0
        if not 0 <= a < life: continue
        x = x0 + 26 * math.sin(a * 2.4 + ph); y = y0 - v * a; k = back(a / 0.3) * (1 + 0.4 * ease((a - life + 0.15) / 0.15))
        cola(fr, R_["bolha"][r], x, y, sc=k, k=1 - ease((a - life + 0.12) / 0.12))
    # cuspe
    if tp == "cuspir" and len(c["falas"]) > 1:
        f1 = c["falas"][1]; a = t - f1["ini"] - 0.15
        if 0 <= a < 0.9:
            for k in range(9):
                x = BX + (k - 4) * 9 + 40 * a * ((k % 3) - 1); y = 500 + 60 + 520 * a * a + 120 * a
                if y < 780: d.ellipse((x - 10, y - 8, x + 10, y + 8), fill=(240, 250, 255))
    # brilhos
    if S["brilho_maos"] > 0:
        for i, (hx, hy) in enumerate((L, R)):
            for j in range(3):
                ang = t * 2 + j * 2.1 + i; k = (0.6 + 0.4 * math.sin(t * 8 + j * 2)) * S["brilho_maos"]
                cola(fr, R_["estrela"], hx + 62 * math.cos(ang), hy + 62 * math.sin(ang), sc=k)
    if S["brilho_boca"] > 0:
        for j, (ddx, ddy) in enumerate(((-110, 410), (115, 430), (70, 520), (-80, 520))):
            k = (0.55 + 0.45 * math.sin(t * 9 + j * 1.7)) * S["brilho_boca"]
            cola(fr, R_["estrela"] if j < 2 else R_["estrela_p"], BX + ddx + S["dx"], ddy + S["dy"], sc=k, ang=t * 40)
    if tp == "final":
        for x0, y0, v, ph, sp_, cor in R_["confete"]:
            y = y0 + v * lt
            if -20 < y < H + 20:
                x = x0 + 40 * math.sin(lt * 1.5 + ph); a = lt * sp_ + ph; s = 11
                d.polygon([(x + s * math.cos(a + q) * (1 if q in (0, math.pi) else 0.5), y + s * math.sin(a + q)) for q in (0, math.pi / 2, math.pi, 3 * math.pi / 2)], fill=cor)
    if thumb: return fr
    # ---- textos ----
    if tp == "abertura":
        sai = ease((t - (c["fim"] - 1.3)) / 0.6)
        cola(fr, texto("Bebê Téo", 200, stroke=(255, 140, 40), sw=16), W / 2, 300 - 500 * sai + 8 * math.sin(t * 3), sc=back(lt / 0.7), ang=2 * math.sin(t * 2))
        cola(fr, texto("aprende a se cuidar!", 104, stroke=(90, 150, 230)), W / 2, 490 - 500 * sai, sc=back((lt - 0.3) / 0.6))
    sec = c.get("secao")
    if sec:
        rots, cor = PASSOS[sec]; ims = []
        for i, r in enumerate(rots):
            st = "feito" if i < c["passo"] else "agora" if i == c["passo"] else "todo"; ims.append(chip(r, i + 1, st, cor))
        gap = 18; tot = sum(im.width for im in ims) + gap * (len(ims) - 1); x = W / 2 - tot / 2
        primeiro = c["passo"] == 0; kin = back(lt / 0.5) if primeiro else 1
        for i, im in enumerate(ims):
            agora = i == c["passo"]; sc = kin * ((1.1 + 0.04 * math.sin(t * 6)) if agora else 1)
            cola(fr, im, x + im.width / 2, 76 + (6 * math.sin(t * 5) if agora else 0), sc=sc); x += im.width + gap
    palavra, cor_p = c.get("palavra"), PASSOS[sec][1] if sec else (255, 140, 40)
    assim = next((f for f in c.get("falas", []) if "assim que se faz" in f["texto"]), None)
    if assim and t >= assim["ini"] - 0.1:
        k = back((t - assim["ini"] + 0.1) / 0.5)
        cola(fr, texto("É assim que se faz!", 120, stroke=(236, 64, 110), sw=12), W / 2, 946 + 6 * math.sin(t * 4), sc=k, ang=2 * math.sin(t * 3))
    elif palavra:
        k = back(lt / 0.55)
        cola(fr, texto(palavra, 140, stroke=cor_p, sw=13), W / 2, 946 + 6 * math.sin(t * 4), sc=k * (1 + 0.03 * math.sin(t * 8)), ang=2 * math.sin(t * 2.5))
    if tp == "final":
        F = c["falas"]
        if t < F[2]["ini"]: cola(fr, texto("Parabéns!", 150, stroke=(236, 64, 110), sw=13), W / 2, 946 + 8 * math.sin(t * 4), sc=back(lt / 0.6), ang=3 * math.sin(t * 3))
        else: cola(fr, texto("Tchau, tchau!", 150, stroke=(90, 150, 230), sw=13), W / 2, 946 + 8 * math.sin(t * 4), sc=back((t - F[2]["ini"]) / 0.5))
    if t < 0.4 or t > DUR - 0.8:
        k = min(t / 0.4, (DUR - t) / 0.8); fr = Image.blend(Image.new("RGBA", fr.size, (255, 255, 255, 255)), fr, max(0, min(k, 1)))
    return fr.convert("RGB")

def frame_bytes(fi): return frame(fi).tobytes()

def miniatura(path):
    c = next(c for c in CENAS if c["tipo"] == "esfregar"); fi = int((c["ini"] + 1.5) * FPS)
    fr = frame(fi, thumb=True)
    cola(fr, texto("Lavar as", 120, stroke=AZUL, sw=12), 330, 250, ang=4); cola(fr, texto("mãos!", 150, stroke=AZUL, sw=14), 330, 400, ang=4)
    cola(fr, texto("Escovar", 120, stroke=ROSA, sw=12), 1590, 250, ang=-4); cola(fr, texto("os dentes!", 120, stroke=ROSA, sw=12), 1590, 400, ang=-4)
    cola(fr, texto("Bebê Téo", 170, stroke=(255, 140, 40), sw=15), W / 2, 950, ang=-2)
    fr.convert("RGB").resize((1280, 720), Image.LANCZOS).save(path, quality=92)

if __name__ == "__main__":
    if os.environ.get("THUMB"): miniatura(os.environ["THUMB"])
    if OUT != "-":
        os.makedirs(OUT, exist_ok=True)
        ts = os.environ.get("PREV_TS")
        tss = [float(x) for x in ts.split(",")] if ts else [c["ini"] + (c["fim"] - c["ini"]) * 0.6 for c in CENAS]
        for x in tss: frame(int(x * FPS)).save(f"{OUT}/t{x:05.1f}.png"); print("preview", round(x, 1), file=sys.stderr)
    else:
        nf = int(DUR * FPS)
        with Pool(int(os.environ.get("JOBS", os.cpu_count() or 2))) as pool:
            for b in pool.imap(frame_bytes, range(nf), chunksize=8): sys.stdout.buffer.write(b)
