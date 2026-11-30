"""Animador da Família Capivara (Pipoca, Feijão e Papai) — histórias de brincadeira em família.
Estilo: cores chapadas, sem contorno, formas macias; personagens com esqueleto (poses), cortes de câmera nos diálogos.
Uso: animar_familia.py linha_tempo.json FONTS_DIR -            → frames RGB24 1920x1080@30 em stdout
     animar_familia.py linha_tempo.json FONTS_DIR PREVIEW_DIR  → PNGs (PREV_TS=...)
     THUMB=arquivo.jpg ...                                      → também salva a miniatura"""
import sys, os, math, random, json
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho as D
from desenho import Tela, ease, ease_io, back, lerp, cola, texto, WHITE

LT = json.load(open(sys.argv[1], encoding="utf-8")); D.FONT_DIR = sys.argv[2]; OUT = sys.argv[3]
W, H, FPS = 1920, 1080, LT["fps"]; DUR = LT["dur"]; CENAS = LT["cenas"]; BOCAS = LT["bocas"]
WS = 1.6                      # o "mundo" é desenhado 1,6x maior para a câmera poder dar zoom sem perder nitidez
CHAO = 962
TODAS = [f for c in CENAS for f in c.get("falas", [])]

# ---------- personagens ----------
P = {
    "papai":  dict(sc=1.62, pelo=(158, 110, 74), sombra=(128, 88, 60), focinho=(198, 152, 110), nariz=(64, 42, 34), sobrancelha=(92, 62, 44),
                   roupa=(92, 146, 122), roupa_s=(72, 120, 100), gola=(244, 240, 228), manga=1.0, sapato=(96, 66, 50)),
    "pipoca": dict(sc=1.2, pelo=(216, 148, 88), sombra=(186, 120, 68), focinho=(242, 198, 150), nariz=(96, 58, 42), sobrancelha=(150, 92, 52),
                   roupa=(252, 194, 74), roupa_s=(226, 160, 54), gola=(255, 255, 255), manga=0.55, sapato=(228, 74, 86)),
    "feijao": dict(sc=0.9, pelo=(228, 178, 118), sombra=(200, 148, 94), focinho=(250, 216, 172), nariz=(106, 68, 48), sobrancelha=(170, 116, 70),
                   roupa=(108, 168, 236), roupa_s=(84, 140, 210), gola=(255, 255, 255), manga=0.55, sapato=(200, 150, 96)),
}
OLHO = (44, 30, 28)
BASE = dict(an=8, cn=12, af=-6, cf=12, pn=0, jn=0, pf=0, jf=0, lean=0, head=0, pulo=0)
POSES = {
    "em_pe": {},
    "contar": dict(an=58, cn=118, af=52, cf=118, head=16, lean=8),
    "flamingo": dict(an=96, cn=0, af=-96, cf=0, pn=82, jn=-122, lean=-4),
    "pensador": dict(an=34, cn=128, af=44, cf=46, pn=58, jn=-98, pf=46, jf=-86, lean=20, head=8),
    "bailarina": dict(an=78, cn=62, af=64, cf=70, pf=-78, jf=10, pn=-4, lean=14, head=-16),
    "sorriso": dict(an=0, cn=0, af=0, cf=0),
    "apontar": dict(an=96, cn=0, af=-6, cf=10, lean=5),
    "entediada": dict(an=12, cn=4, af=6, cf=4, lean=14, head=24),
    "pensando": dict(an=46, cn=122, af=-8, cf=70, head=-8),
    "vibrar": dict(an=112, cn=-20, af=-112, cf=20, head=-10),
    "triste": dict(an=4, cn=4, af=2, cf=4, head=26, lean=8),
    "dar": dict(an=82, cn=24, af=-4, cf=10, lean=6),
    "segurar": dict(an=62, cn=70, af=-4, cf=10),
    "comer": dict(an=62, cn=124, af=-4, cf=10, head=-4),
    "inspecionar": dict(an=-34, cn=-50, af=-30, cf=-50, lean=16, head=-6),
    "curiosa": dict(an=10, cn=10, af=-6, cf=10, head=-14),
}
def pose(nome, **extra):
    p = dict(BASE); p.update(POSES.get(nome, {})); p.update(extra); return p
def andar(ph, amp=24, furtivo=False):
    s = math.sin(ph)
    if furtivo:
        return pose("em_pe", pn=34 * s, pf=-34 * s, jn=-70 * max(0, s), jf=-70 * max(0, -s), an=72 + 10 * s, cn=52, af=60 - 10 * s, cf=52, lean=12, head=-4)
    return pose("em_pe", pn=amp * s, pf=-amp * s, jn=-38 * max(0, s), jf=-38 * max(0, -s), an=-0.8 * amp * s + 4, af=0.8 * amp * s + 4, cn=22, cf=22, lean=3)
def mistura(a, b, k): return {key: lerp(a[key], b[key], k) for key in a}

def rot(p, piv, ang):
    a = math.radians(ang); x, y = p[0] - piv[0], p[1] - piv[1]
    return (piv[0] + x * math.cos(a) - y * math.sin(a), piv[1] + x * math.sin(a) + y * math.cos(a))
def seg(p, L, ang):
    a = math.radians(ang); return (p[0] + L * math.sin(a), p[1] + L * math.cos(a))

def capivara(quem, x, chao, dr, ps, t, boca=0.0, olho="normal", K=WS, giro=0.0, extra=None, olhar=None, mov=0.0):
    """Capivara em vista 3/4, virada para dr (+1 direita, -1 esquerda). Retorna (sprite, posição em px).
    olhar: ponto (x, y) do mundo para onde os olhos apontam; mov: quanto o personagem está se mexendo (orelhas balançam)."""
    c = P[quem]; sc = c["sc"]; extra = extra or {}
    sobe = ps["pulo"] * sc
    T = Tela(360 * sc, 420 * sc + sobe, K, x - 180 * sc, chao - 380 * sc - sobe)
    def Wp(p): return (x + p[0] * sc * dr, chao + p[1] * sc)
    def E(p, rx, ry, cor): q = Wp(p); T.ell(q[0], q[1], rx * sc, ry * sc, cor)
    def C(p, q, r, cor): T.capsula(Wp(p), Wp(q), r * sc, cor)
    def Pg(pts, cor): T.poly([Wp(p) for p in pts], cor)
    def A(p, rx, ry, a0, a1, cor, w):
        q = Wp(p)
        if dr < 0: a0, a1 = 180 - a1, 180 - a0
        T.arc(q[0], q[1], rx * sc, ry * sc, a0, a1, cor, w * sc)
    L1, L2, U, F = 34, 32, 32, 30
    pernas = {}
    for lado, a1, a2, hx in (("n", ps["pn"], ps["jn"], 7), ("f", ps["pf"], ps["jf"], -7)):
        k = seg((hx, 0), L1, a1); f = seg(k, L2, a1 + a2); pernas[lado] = (hx, k, f)
    hipy = -max(v[2][1] for v in pernas.values()) - ps["pulo"]
    resp = 1 + 0.014 * math.sin(t * 2.3 + sc * 3)                       # respiração
    estica = 1 + 0.07 * min(ps["pulo"] / 40, 1)                          # estica no pulo
    def Pl(p): return (p[0], p[1] + hipy)
    def B(p): return rot((p[0], p[1] * resp * estica + hipy), (0, hipy), ps["lean"])
    nk = B((8, -100))
    cab = ps["head"] - 5 * boca * math.sin(t * 13) - 3 * boca           # cabeça acompanha a fala
    def Hd(p): return rot((nk[0] + 4 + p[0], nk[1] - 50 + p[1]), nk, cab + ps["lean"] * 0.3)
    roupa, roupa_s = c["roupa"], c["roupa_s"]
    def braco(lado):
        sh = B((7 if lado == "n" else -7, -84)); a = ps["a" + lado] + ps["lean"]; b = ps["c" + lado]
        el = seg(sh, U, a); hd = seg(el, F, a + b)
        pelo = c["pelo"] if lado == "n" else c["sombra"]; manga = roupa if lado == "n" else roupa_s
        mid = (lerp(sh[0], el[0], c["manga"]), lerp(sh[1], el[1], c["manga"]))
        if lado == "n":
            C(sh, el, 12.5, roupa_s); C(el, hd, 11.5, c["sombra"]); E(hd, 13.5, 13.5, c["sombra"])
        C(el, hd, 9.5, pelo); C(sh, el, 10, pelo); C(sh, mid, 11, manga)
        E(hd, 11.5, 11.5, pelo); E((hd[0] + 6, hd[1] - 6), 5, 5, pelo)
        return hd
    def perna(lado):
        hx, k, f = pernas[lado]; pelo = c["pelo"] if lado == "n" else c["sombra"]
        C(Pl((hx, 0)), Pl(k), 13, pelo); C(Pl(k), Pl(f), 11.5, pelo)
        sap = c["sapato"] if lado == "n" else tuple(int(v * 0.85) for v in c["sapato"])
        E(Pl((f[0] + 8, f[1] - 3)), 18, 10, sap); E(Pl((f[0] + 4, f[1] - 7)), 9, 4, tuple(min(255, v + 30) for v in sap))
    braco("f"); perna("f"); perna("n")
    # tronco (roupa) com sombra de um lado: desenha a sombra e por cima a cor clara um pouco deslocada
    E(B((0, -48)), 48, 54, roupa_s); E(B((0, -20)), 52, 32, roupa_s)
    E(B((4, -50)), 43, 50, roupa); E(B((4, -22)), 47, 28, roupa)
    if quem == "pipoca":   # vestidinho rodado
        Pg([B((-44, -26)), B((50, -26)), B((62, 4)), B((-56, 4))], roupa_s); Pg([B((-38, -26)), B((50, -26)), B((60, 1)), B((-44, 1))], roupa)
        for i in range(4): E(B((-30 + i * 26, -2)), 5, 5, WHITE)
    if quem == "feijao": E(B((18, -48)), 13, 13, (255, 230, 110)); E(B((18, -48)), 6, 6, (255, 250, 200))
    if quem == "papai":
        for yy in (-70, -52, -34): E(B((30, yy)), 3.5, 3.5, (230, 230, 220))
    Pg([B((-6, -98)), B((24, -98)), B((10, -82))], c["gola"])
    # ---- cabeça (3/4) ----
    bal = (6 * mov + 2 * boca) * math.sin(t * 9)                         # orelhas balançam
    E(Hd((8 + bal * 0.3, -50)), 13, 11, c["sombra"]); E(Hd((8 + bal * 0.3, -49)), 6, 5, (226, 150, 150))
    E(Hd((0, 0)), 62, 55, c["sombra"]); E(Hd((4, -3)), 57, 51, c["pelo"])
    E(Hd((-36 - bal * 0.4, -40)), 15, 12, c["pelo"]); E(Hd((-35 - bal * 0.4, -39)), 7.5, 6, (236, 160, 160))
    if quem == "feijao":
        A(Hd((6, -66)), 10, 10, 160, 420, c["sombra"], 5); E(Hd((-6, -56)), 9, 7, c["sombra"])
    if quem == "pipoca":
        for i, dx_ in enumerate((-4, 10, 24)): E(Hd((dx_, -48 + i * 2)), 10, 8, c["sombra"])
    E(Hd((44, 16)), 49, 37, c["sombra"]); E(Hd((47, 13)), 46, 34, c["focinho"])
    # dentinhos de capivara
    # bochechas
    E(Hd((26, 14)), 12, 7, (255, 140, 140, 110)); E(Hd((-22, 12)), 8, 6, (255, 140, 140, 90))
    # nariz largo
    E(Hd((76, 0)), 20, 11, c["nariz"]); E(Hd((70, -4)), 7, 3, (255, 255, 255, 90))
    # boca
    m = Hd((62, 31))
    if boca > 0.06:
        o = boca; E((m[0], m[1] + 4 * o), 8 + 5 * o, 3 + 11 * o, (110, 40, 46)); E((m[0] + 1, m[1] + 8 * o + 3), 5 + 3 * o, 2 + 4 * o, (236, 120, 120))
        E((m[0], m[1] - 3), 5.5, 4, WHITE)                               # dentinhos
    else:
        sorri = olho in ("feliz", "normal", "surpresa", "fechado")
        A((m[0], m[1] - (6 if sorri else -2)), 11, 7, 20 if sorri else 200, 160 if sorri else 340, c["nariz"], 2.6)
        E((m[0] + 1, m[1] - 1), 4.5, 3.5, WHITE)
    # olhos
    ol = []
    for nome, p_, rx, ry in (("n", (20, -14), 13, 15.5), ("f", (-14, -16), 9.5, 14)):
        ep = Hd(p_); ol.append(ep)
        pisca = olho == "fechado" or (olho not in ("feliz",) and (t * 1.0 + (hash(quem) % 13) * 0.29) % 3.7 < 0.13)
        if olho == "feliz": A((ep[0], ep[1] + 4), rx * 0.9, ry * 0.7, 200, 340, OLHO, 3.6); continue
        if pisca: A((ep[0], ep[1] - 2), rx * 0.9, ry * 0.5, 20, 160, OLHO, 3.4); continue
        s_ = 1.15 if olho == "surpresa" else 1.0
        E(ep, rx * s_, ry * s_, WHITE)
        vx, vy = 0.0, 0.0
        if olhar is not None:
            wq = Wp(ep); vx, vy = (olhar[0] - wq[0]) * dr, olhar[1] - wq[1]; n_ = math.hypot(vx, vy) or 1; vx, vy = vx / n_, vy / n_
        ir = (0.52 if olho == "surpresa" else 0.68)
        ic = (ep[0] + vx * rx * 0.32 + 1.5, ep[1] + vy * ry * 0.25 + 1)
        E(ic, rx * ir, ry * ir, OLHO); E((ic[0] - rx * 0.22, ic[1] - ry * 0.26), rx * 0.24, rx * 0.24, WHITE); E((ic[0] + rx * 0.2, ic[1] + ry * 0.24), rx * 0.1, rx * 0.1, WHITE)
        if olho in ("desconfiado", "triste"):    # pálpebra
            cobre = 0.55 if olho == "desconfiado" else 0.4
            E((ep[0], ep[1] - ry * (1.05 + 0.0) + ry * cobre * 0.9), rx * 1.15, ry * 0.75, c["pelo"])
    # sobrancelhas
    for i, ep in enumerate(ol):
        w_ = 12 if i == 0 else 9; yb = ep[1] - (21 if i == 0 else 19) - (6 if olho == "surpresa" else 0)
        incl = {"desconfiado": (5, -3), "triste": (-4, 5), "feliz": (-2, -2), "surpresa": (-1, -1)}.get(olho, (0, 0))
        if i == 1: incl = (incl[1], incl[0])
        C((ep[0] - w_ * 0.6, yb + incl[0]), (ep[0] + w_ * 0.6, yb + incl[1]), 2.8, c["sobrancelha"])
    if quem == "papai":   # óculos redondos
        for i, ep in enumerate(ol):
            q = Wp(ep); r = (17 if i == 0 else 13) * sc; T.arc(q[0], q[1], r * (1 if i == 0 else 0.8), r, 0, 360, (58, 42, 38), 3.2 * sc)
        T.line([Wp((ol[1][0] + 10, ol[1][1] - 2)), Wp((ol[0][0] - 17, ol[0][1] - 2))], (58, 42, 38), 3 * sc)
    if quem == "pipoca":  # florzinha
        fc = Hd((-26 - bal * 0.5, -50))
        for i in range(5):
            a = i * 72 * math.pi / 180 + 0.3; E((fc[0] + 8 * math.cos(a), fc[1] + 8 * math.sin(a)), 6.5, 6.5, (238, 76, 98))
        E(fc, 4.5, 4.5, (255, 214, 90))
    mao_n = braco("n")
    if extra.get("suor"):
        s = Hd((-56 + 3 * math.sin(t * 3), -40 + 14 * ((t * 1.5) % 1))); E(s, 5, 8, (140, 200, 255)); E((s[0], s[1] - 7), 3, 4.5, (140, 200, 255))
    if extra.get("biscoito"): biscoito(T, Wp(mao_n), 20 * sc * extra.get("biscoito_k", 1), extra.get("pedaco", False))
    sp = T.fim(); pos = ((x - 180 * sc) * K, (chao - 380 * sc - sobe) * K)
    if giro:
        pe = (180 * sc * K, (380 * sc + sobe) * K)
        big = Image.new("RGBA", (sp.width * 2, sp.height * 2), (0, 0, 0, 0)); big.alpha_composite(sp, (sp.width // 2, sp.height // 2))
        big = big.rotate(giro * dr, Image.BICUBIC, center=(pe[0] + sp.width // 2, pe[1] + sp.height // 2))
        return big, (pos[0] - sp.width // 2, pos[1] - sp.height // 2)
    return sp, pos

def biscoito(T, p, r, pedaco=False):
    cx, cy = p
    if pedaco: T.d.pieslice(T.box(cx - r, cy - r, cx + r, cy + r), 200, 320, fill=(214, 158, 92))
    else: T.ell(cx, cy, r, r, (214, 158, 92))
    for a, d in ((0.5, 0.45), (2.2, 0.5), (3.8, 0.4), (5.2, 0.55), (1.3, 0.1)):
        if pedaco and not (200 < math.degrees(a) % 360 < 320): continue
        T.ell(cx + r * d * math.cos(a), cy + r * d * math.sin(a), r * 0.13, r * 0.13, (96, 58, 40))

# ---------- cenário (sala) ----------
def sala():
    t = Tela(W, H, WS)
    t.rrect((0, 0, W, 820), 0, (242, 230, 204)); t.rrect((0, 800, W, 824), 0, (224, 204, 172))
    t.rrect((0, 824, W, H), 0, (214, 170, 122))
    for y in (880, 950, 1030): t.line([(0, y), (W, y)], (204, 160, 112), 3)
    t.ell(1120, 990, 640, 74, (232, 154, 140)); t.ell(1120, 990, 560, 58, (240, 176, 160))
    # cortinas
    t.rrect((70, 140, 150, 700), 30, (232, 168, 156)); t.rrect((490, 140, 570, 700), 30, (232, 168, 156))
    t.rrect((60, 128, 580, 150), 10, (196, 140, 110))
    # quadros na parede (desenhos de criança)
    t.rrect((760, 240, 960, 400), 14, (250, 246, 236)); t.ell(820, 300, 30, 30, (255, 200, 80)); t.poly([(860, 380), (900, 320), (940, 380)], (120, 190, 140))
    t.rrect((1000, 270, 1130, 380), 14, (250, 246, 236)); t.ell(1065, 325, 34, 26, (156, 108, 72)); t.ell(1092, 318, 16, 12, (156, 108, 72))
    # sofá
    t.rrect((1240, 600, 1800, 760), 60, (110, 168, 166)); t.rrect((1210, 700, 1830, 900), 50, (98, 154, 152))
    for x0 in (1270, 1520): t.rrect((x0, 700, x0 + 240, 790), 30, (122, 180, 178))
    t.rrect((1250, 890, 1290, 930), 8, (90, 70, 60)); t.rrect((1750, 890, 1790, 930), 8, (90, 70, 60))
    t.ell(1350, 660, 50, 40, (244, 200, 90))   # almofada
    # luminária e planta
    t.rrect((1866, 360, 1878, 950), 6, (120, 100, 90)); t.poly([(1820, 360), (1924, 360), (1900, 280), (1844, 280)], (250, 220, 160))
    t.rrect((640, 840, 720, 930), 14, (210, 120, 90))
    for a in (-50, -20, 10, 40): r = math.radians(a - 90); t.capsula((680, 846), (680 + 80 * math.cos(r), 846 + 90 * math.sin(r)), 14, (100, 160, 100))
    # mesinha com o biscoito
    t.ell(470, 862, 70, 18, (190, 130, 90)); t.rrect((462, 862, 478, 958), 6, (170, 112, 76)); t.ell(470, 958, 40, 8, (170, 112, 76))
    t.ell(470, 852, 44, 10, (250, 250, 250))
    # bloquinhos no chão
    for x0, y0, cor in ((1500, 1000, (236, 90, 90)), (1546, 1000, (90, 150, 236)), (1523, 956, (250, 200, 70))):
        t.rrect((x0, y0, x0 + 44, y0 + 44), 8, cor)
    return t.fim()

def janela(sol):
    t = Tela(420, 500, WS, 120, 170)
    t.rrect((120, 170, 520, 660), 18, (250, 244, 232))
    c1 = tuple(int(lerp(a, b, sol)) for a, b in ((150, 140), (172, 206), (196, 250))); c2 = tuple(int(lerp(a, b, sol)) for a, b in ((176, 200), (192, 236), (206, 255)))
    for i, (x0, y0) in enumerate(((140, 190), (330, 190), (140, 430), (330, 430))):
        t.rrect((x0, y0, x0 + 170, y0 + 210), 8, c1 if i < 2 else c2)
    if sol > 0.01:
        k = int(200 * sol)
        for i, cor in enumerate(((240, 90, 90), (250, 170, 70), (250, 230, 90), (110, 200, 120), (100, 160, 240), (160, 120, 220))):
            r = 300 - i * 18; t.arc(470, 640, r, r, 200, 290, cor + (k,), 18)
        t.ell(470, 250, 50, 50, (255, 226, 120, k))
    t.rrect((310, 190, 330, 640), 0, (250, 244, 232)); t.rrect((140, 400, 500, 430), 0, (250, 244, 232))
    return t.fim()

# ---------- linha do tempo da história ----------
def cena_de(t):
    for i, c in enumerate(CENAS):
        if t < c["fim"]: return i, c
    return len(CENAS) - 1, CENAS[-1]
def em(f, t, pad=0.0): return f is not None and f["ini"] - pad <= t < f["fim"] + pad
def anda(t, t0, t1, x0, x1, vel=7.0, furtivo=False):
    """Posição e pose andando de x0 a x1 entre t0 e t1."""
    if t <= t0 or x0 == x1: return x0, None, None
    if t >= t1: return x1, None, None
    k = (t - t0) / (t1 - t0); x = lerp(x0, x1, ease_io(k)) if not furtivo else lerp(x0, x1, k)
    return x, andar((t - t0) * vel, furtivo=furtivo), (1 if x1 > x0 else -1)

def estado(t):
    """Para cada personagem: x, direção, pose, olho, giro, extras."""
    ci, c = cena_de(t); tp = c["tipo"]; F = c.get("falas", []); f = lambda i: F[i] if i < len(F) else None
    S = {"pipoca": dict(x=330, d=1, p=pose("em_pe"), o="normal", g=0, e={}),
         "papai": dict(x=1650, d=-1, p=pose("em_pe"), o="normal", g=0, e={}),
         "feijao": dict(x=1480, d=-1, p=pose("em_pe"), o="normal", g=0, e={})}
    pi, pa, fe = S["pipoca"], S["papai"], S["feijao"]
    def caminha(st, *a, **k):
        x, ps, d = anda(t, *a, **k); st["x"] = x
        if ps: st["p"] = ps; st["d"] = d
        return ps is not None
    if tp == "titulo":
        for i, (q, x) in enumerate((("papai", 700), ("pipoca", 980), ("feijao", 1240))):
            S[q].update(x=x, d=1 if i < 2 else -1, o="feliz", p=pose("vibrar", pulo=60 * abs(math.sin(t * 5 + i * 1.1))))
        return S
    if tp == "sala":
        pi.update(x=760, d=1); pa.update(x=1150, d=-1); fe.update(x=1400, d=-1)
        if em(f(0), t, 0.2): pi.update(p=pose("entediada"), o="desconfiado")
        if em(f(1), t, 0.1): pa.update(p=pose("pensando"))
        if em(f(2), t):
            pi["o"] = "feliz"
            if t < f(2)["ini"] + 1.0: pi["p"] = pose("vibrar", pulo=50 * abs(math.sin((t - f(2)["ini"]) * 6)))
        caminha(pi, f(2)["ini"] + 1.0, f(2)["fim"] + 0.3, 760, 330, vel=9)
        if t > f(2)["fim"] + 0.3: pi["d"] = 1
        if em(f(3), t, 0.1): fe.update(p=pose("vibrar", pulo=40 * abs(math.sin(t * 7))), o="feliz")
        if em(f(4), t, 0.1): pi.update(p=pose("apontar"))
        caminha(pa, f(4)["ini"], f(4)["fim"] + 0.3, 1150, 1650); caminha(fe, f(4)["ini"] + 0.2, f(4)["fim"], 1400, 1480, vel=11)
        if t > f(4)["fim"] + 0.3: pa["d"] = -1
        if t > f(4)["fim"]: fe["d"] = -1
        return S
    # ---- rodadas ----
    if tp == "rodada":
        F0 = f(0); T0, T1 = F0["ini"], F0["fim"] + 0.05
        (pa0, pa1), (fe0, fe1) = c["papai"], c["feijao"]
        pa["x"], fe["x"] = pa0, fe0
        if t < T1:
            pi.update(d=-1, p=pose("contar"), o="fechado")
            vel = 11 if c.get("rapida") else 6
            caminha(pa, T0, T1, pa0, pa1, vel=vel, furtivo=True)
            if c.get("feijao_vence"): caminha(fe, T0, T1, fe0, fe1, vel=13)
            else: caminha(fe, T0, T1, fe0, fe1, vel=vel + 2, furtivo=True)
            pa["d"] = fe["d"] = -1
            return S
        dt = t - T1
        pi.update(d=1, p=pose("em_pe", pulo=24 * math.sin(min(dt / 0.3, 1) * math.pi)), o="desconfiado" if dt > 0.3 else "normal")
        pa.update(x=pa1, p=pose(c["pose_papai"])); fe.update(x=fe1, p=pose(c["pose_feijao"]))
        bal = c["pose_papai"] in ("flamingo", "bailarina")
        if bal:
            pa["p"]["lean"] += 5 * math.sin(t * 9) * (2 if c.get("papai_pego") else 1); pa["e"]["suor"] = True
            if c["pose_feijao"] == "flamingo": fe["p"]["lean"] += 6 * math.sin(t * 8 + 1)
        if c["pose_feijao"] == "sorriso": fe["o"] = "feliz"
        if c.get("feijao_cai"):
            q1 = f(1)["ini"]
            if t < q1: fe["p"]["lean"] += 10 * math.sin(t * 10) * ease((t - T1 - 0.4) / 0.6)
            elif t < f(3)["ini"]:
                fe["g"] = 82 * ease((t - q1) / 0.3); fe["o"] = "feliz"
            else:
                fe["o"] = "triste"; fe["p"] = pose("triste")
                caminha(fe, f(3)["ini"] + 0.3, f(4)["fim"] + 0.2, fe1, 1480)
            if em(f(2), t, 0.1): pi.update(p=pose("apontar"), o="surpresa")
            if t >= f(4)["fim"] + 0.2: fe["d"] = -1
        if c["pose_papai"] == "flamingo" and em(f(1), t):   # Pipoca vai inspecionar de perto
            pass
        if not c.get("feijao_cai") and not c.get("papai_pego") and not c.get("feijao_vence"):
            caminha(pi, f(1)["ini"], f(1)["fim"], 330, 1000, vel=6)
            if f(1)["ini"] <= t: pi.update(p=pose("inspecionar") if t > f(1)["fim"] else pi["p"], o="desconfiado")
            if t > f(1)["fim"]: pi.update(x=1000, d=1)
            caminha(pi, f(2)["fim"] + 0.1, c["fim"] - 0.05, 1000, 330, vel=10)
            if t >= c["fim"] - 0.05: pi["x"] = 330
        if c.get("papai_pego"):
            if em(f(1), t, 0.2) or em(f(3), t, 0.1): pi.update(p=pose("apontar"), o="surpresa" if em(f(1), t, 0.2) else "feliz")
            if em(f(2), t): pa["o"] = "desconfiado"
            if t >= f(4)["ini"]:
                pa["p"] = pose("em_pe"); pa["e"] = {}
                caminha(pa, f(4)["ini"] + 0.2, f(4)["fim"] + 0.4, pa1, 1650, vel=8)
                if t > f(4)["fim"] + 0.4: pa["d"] = -1
        if c.get("feijao_vence"):
            if em(f(1), t, 0.1): pi.update(o="surpresa", p=pose("em_pe"))
            if t >= f(2)["ini"]:
                fe.update(p=pose("vibrar" if t < f(2)["fim"] + 0.3 else "segurar", pulo=40 * abs(math.sin(t * 8)) * (t < f(2)["fim"] + 0.3)), o="feliz")
                fe["e"].update(biscoito=True)
            if t >= f(3)["ini"] - 0.1: pi.update(p=pose("triste"), o="triste")
        return S
    if tp == "final":
        pi.update(x=330, d=1, p=pose("triste"), o="triste"); fe.update(x=560, d=-1, p=pose("segurar"), o="feliz", e=dict(biscoito=True))
        caminha(fe, f(0)["ini"], f(0)["ini"] + 0.8, 560, 470, vel=10); fe["d"] = -1
        if t >= f(0)["ini"] + 0.5:
            fe.update(p=pose("dar" if t < f(1)["ini"] else "segurar"), e=dict(biscoito=True, pedaco=True))
            pi.update(p=pose("segurar"), o="surpresa" if t < f(1)["ini"] else "normal", e=dict(biscoito=True, pedaco=True))
        pa.update(x=1560, d=-1)
        caminha(pa, f(0)["ini"] + 0.3, f(1)["ini"] + 0.6, 1560, 700, vel=7)
        if t > f(1)["ini"] + 0.6: pa.update(x=700, d=-1)
        if t > f(1)["ini"] + 0.6: pa["e"] = dict(biscoito=True, pedaco=True); pa["p"] = pose("segurar")
        if em(f(2), t, 0.2): pi.update(p=pose("curiosa", an=60, cn=70), o="normal")
        if t >= f(3)["ini"]: pi["o"] = "feliz" if t > f(3)["fim"] else "normal"; pa["o"] = "feliz"; fe["o"] = "feliz"
        if t >= f(4)["ini"] - 0.1: pi.update(p=pose("comer"), o="feliz")
        if t > f(4)["fim"] + 0.2:
            for st in (pi, pa, fe): st["p"] = dict(st["p"], pulo=18 * abs(math.sin(t * 6 + st["x"] * 0.01))); st["o"] = "feliz"
        return S
    return S

def estado_suave(t):
    """Média de alguns instantes: as mudanças de pose ficam rápidas, mas sem 'teleporte'."""
    base = estado(t); ts = [t - 0.04, t - 0.08, t - 0.12]
    outros = [estado(max(0, x)) for x in ts]
    for q in base:
        ps = [base[q]["p"]] + [o[q]["p"] for o in outros]
        if base[q]["d"] == outros[-1][q]["d"]:
            base[q]["p"] = {k: sum(p[k] for p in ps) / len(ps) for k in base[q]["p"]}
    return base

def fala_atual(t):
    cur = None
    for f in TODAS:
        if f["ini"] <= t: cur = f
    return cur

def camera(t, S):
    f = fala_atual(t); cam = (f or {}).get("cam", "geral"); ci, c = cena_de(t)
    if c["tipo"] == "rodada" and f is c["falas"][0]: cam = "geral"
    def alvo(q): st = S[q]; return st["x"] + 30 * st["d"] * P[q]["sc"]
    foco = 0.0
    if cam in P: cx = alvo(cam); z = 1.55; cy = CHAO - 230 * P[cam]["sc"]; foco = 1.0
    elif "_" in cam:
        a, b = cam.split("_"); xa, xb = alvo(a), alvo(b); cx = (xa + xb) / 2; z = max(1.0, min(1.4, 1920 / (abs(xa - xb) + 820)))
        cy = CHAO - 230 * max(P[a]["sc"], P[b]["sc"]); foco = 0.6
    else: cx, z, cy = 960, 1.0, H / 2
    dt = t - (f["ini"] if f else 0); z *= 1 + 0.012 * min(dt, 4)
    if c["tipo"] == "final" and f is c["falas"][-1] and t > f["fim"]: z = lerp(z, 1.0, ease((t - f["fim"]) / 1.5)); cx = lerp(cx, 960, ease((t - f["fim"]) / 1.5))
    z = min(z, WS); vw, vh = W / z, H / z
    cx = min(max(cx, vw / 2), W - vw / 2); cy = min(max(cy, vh / 2), H - vh / 2)
    if c["tipo"] == "rodada" and c.get("feijao_cai") and len(c["falas"]) > 1:   # tremidinha quando o Feijão cai
        a = t - c["falas"][1]["ini"] - 0.25
        if 0 <= a < 0.4: k = (1 - a / 0.4) * 9; cx += k * math.sin(a * 90); cy += k * math.cos(a * 77)
    cx = min(max(cx, vw / 2), W - vw / 2); cy = min(max(cy, vh / 2), H - vh / 2)
    return cx - vw / 2, cy - vh / 2, vw, vh, foco

# ---------- quadro ----------
R_ = {}
def prepara():
    if R_: return
    R_["sala"] = sala(); R_["jan"] = {}
    R_["sala_blur"] = R_["sala"].filter(ImageFilter.GaussianBlur(9 * WS))
    sh = Image.new("RGBA", (300, 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((30, 20, 270, 60), fill=(120, 74, 44, 110))
    R_["sombra"] = sh.filter(ImageFilter.GaussianBlur(8))
    # vinheta quente bem suave + grão de papel (acabamento de animação atual)
    import numpy as np
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
    al = (np.clip((r - 0.5) / 0.5, 0, 1) ** 1.6 * 70).astype(np.uint8)
    ov = Image.new("RGBA", (W, H), (90, 50, 30, 0)); ov.putalpha(Image.fromarray(al))
    rng = np.random.default_rng(1); g = (128 + rng.normal(0, 40, (H, W))).clip(0, 255).astype(np.uint8)
    gi = Image.fromarray(g); gr = Image.merge("RGBA", (gi, gi, gi, Image.new("L", (W, H), 7)))
    ov.alpha_composite(gr); R_["acab"] = ov
def janela_k(sol):
    k = round(sol * 20) / 20
    if k not in R_["jan"]: R_["jan"][k] = janela(k)
    return R_["jan"][k]

def bocas(fi):
    return {q: (BOCAS.get(q) or [0])[min(fi, len(BOCAS.get(q) or [0]) - 1)] for q in P}

def cartela(t, fi, S):
    fr = Image.new("RGBA", (W, H), (255, 196, 96, 255)); d = ImageDraw.Draw(fr)
    for i in range(14):
        x = (i * 173 + t * 30) % (W + 200) - 100; y = 120 + (i * 241) % 860; r = 40 + (i * 37) % 70
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 210, 128))
    b = bocas(fi)
    for q in ("papai", "pipoca", "feijao"):
        st = S[q]; sp, pos = capivara(q, st["x"] / 1.25, 1050 / 1.25, st["d"], st["p"], t, b[q], st["o"], K=1.25, olhar=(W / 2 / 1.25, 300 / 1.25), mov=0.5)
        fr.alpha_composite(sp, (int(pos[0]), int(pos[1])))
    c = CENAS[0]; lt = t - c["ini"]
    cola(fr, texto("Batatinha Frita", 190, stroke=(214, 96, 60), sw=16), W / 2, 140 + 6 * math.sin(t * 3), sc=back(lt / 0.6))
    cola(fr, texto("1, 2, 3!", 150, stroke=(110, 150, 220), sw=13), W / 2, 300, sc=back((lt - 0.4) / 0.5), ang=-3)
    return fr

def olhares(t, S):
    f = fala_atual(t); fal = f["voz"] if f and t < f["fim"] + 0.6 else None
    par = {"pipoca": "papai", "papai": "pipoca", "feijao": "pipoca"}
    out = {}
    for q in S:
        alvo = fal if fal and fal != q else par[q]
        st = S[alvo]; out[q] = (st["x"], CHAO - 250 * P[alvo]["sc"])
    return out

def mundo(t, fi, S, sol, foco=0.0):
    w = (R_["sala_blur"] if foco > 0.3 else R_["sala"]).copy()
    jan = janela_k(sol)
    if foco > 0.3: jan = jan.filter(ImageFilter.GaussianBlur(9 * WS))
    w.alpha_composite(jan, (int(120 * WS), int(170 * WS)))
    if sol < 0.95:   # chuva no vidro
        d = ImageDraw.Draw(w); a = int((200 if foco < 0.3 else 90) * (1 - sol))
        for i in range(46):
            x = 140 + (i * 47) % 360; y = 190 + ((t * 520 + i * 97) % 450)
            if 400 <= y <= 430 or 310 <= x <= 330: continue
            d.line((x * WS, y * WS, (x - 4) * WS, (y + 26) * WS), fill=(225, 238, 250, a), width=int((3 if foco < 0.3 else 6) * WS))
    if sol > 0.01:
        luz = Image.new("RGBA", w.size, (0, 0, 0, 0)); ImageDraw.Draw(luz).polygon([(140 * WS, 660 * WS), (520 * WS, 660 * WS), (900 * WS, 1080 * WS), (300 * WS, 1080 * WS)], fill=(255, 240, 180, int(60 * sol)))
        w.alpha_composite(luz)
    for q, st in S.items():
        sc = P[q]["sc"]; up = st["p"]["pulo"]; k = max(0.5, 1 - up / 120)
        sh = R_["sombra"].resize((int(300 * sc * 0.62 * WS * k), int(80 * sc * 0.6 * WS)))
        w.alpha_composite(sh, (int(st["x"] * WS - sh.width / 2), int(CHAO * WS - sh.height / 2)))
    pega = any(st["e"].get("biscoito") for st in S.values())
    if not pega:
        mini = Tela(80, 60, WS, 430, 810); biscoito(mini, (470, 842), 22); w.alpha_composite(mini.fim(), (int(430 * WS), int(810 * WS)))
    b = bocas(fi); ol = olhares(t, S)
    for q in ("papai", "feijao", "pipoca"):
        st = S[q]; mov = min(1, abs(st["p"]["pn"] - st["p"]["pf"]) / 40)
        sp, pos = capivara(q, st["x"], CHAO, st["d"], st["p"], t, b[q], st["o"], WS, st["g"], st["e"], ol[q], mov)
        w.alpha_composite(sp, (int(pos[0]), int(pos[1])))
    return w

def frame(fi):
    prepara(); t = fi / FPS; S = estado_suave(t); ci, c = cena_de(t)
    if c["tipo"] == "titulo": fr = cartela(t, fi, S)
    else:
        fin = CENAS[-1]; sol = ease((t - fin["falas"][3]["ini"]) / 2.0) if c["tipo"] == "final" else 0.0
        x0, y0, vw, vh, foco = camera(t, S); w = mundo(t, fi, S, sol, foco)
        fr = w.resize((W, H), Image.BICUBIC, box=(x0 * WS, y0 * WS, (x0 + vw) * WS, (y0 + vh) * WS))
    fr.alpha_composite(R_["acab"])
    if t < 0.4 or t > DUR - 1.0:
        k = min(t / 0.4, (DUR - t) / 1.0); fr = Image.blend(Image.new("RGBA", fr.size, (255, 255, 255, 255)), fr, max(0, min(k, 1)))
    return fr.convert("RGB")
def frame_bytes(fi): return frame(fi).tobytes()

def miniatura(path):
    prepara(); r = next(c for c in CENAS if c["tipo"] == "rodada")
    t = r["falas"][0]["fim"] + 0.8; S = estado(t); w = mundo(t, 0, S, 0.0)
    fr = w.resize((W, H), Image.LANCZOS); fr.alpha_composite(R_["acab"])
    cola(fr, texto("Batatinha", 150, stroke=(214, 96, 60), sw=14), 560, 170, ang=-4)
    cola(fr, texto("Frita 1, 2, 3!", 150, stroke=(110, 150, 220), sw=14), 760, 330, ang=-4)
    fr.convert("RGB").resize((1280, 720), Image.LANCZOS).save(path, quality=92)

if __name__ == "__main__":
    if os.environ.get("THUMB"): miniatura(os.environ["THUMB"])
    if OUT != "-":
        os.makedirs(OUT, exist_ok=True)
        ts = os.environ.get("PREV_TS")
        tss = [float(x) for x in ts.split(",")] if ts else [f["ini"] + 0.5 for f in TODAS]
        for x in tss: frame(int(x * FPS)).save(f"{OUT}/t{x:05.1f}.png"); print("preview", round(x, 1), file=sys.stderr)
    else:
        nf = int(DUR * FPS)
        with Pool(int(os.environ.get("JOBS", os.cpu_count() or 2))) as pool:
            for b in pool.imap(frame_bytes, range(nf), chunksize=8): sys.stdout.buffer.write(b)
