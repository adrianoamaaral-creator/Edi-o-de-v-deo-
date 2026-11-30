"""Animador da Família Capivara (Pipoca, Feijão e Papai) — histórias de brincadeira em família.
Estilo: cores chapadas, sem contorno, formas macias; personagens com esqueleto (poses), cortes de câmera nos diálogos.
Uso: animar_familia.py linha_tempo.json FONTS_DIR -            → frames RGB24 1920x1080@30 em stdout
     animar_familia.py linha_tempo.json FONTS_DIR PREVIEW_DIR  → PNGs (PREV_TS=...)
     THUMB=arquivo.jpg ...                                      → também salva a miniatura"""
import sys, os, math, random, json
from multiprocessing import Pool
from PIL import Image, ImageDraw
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
    "papai":  dict(sc=1.58, pelo=(156, 108, 72), sombra=(124, 84, 56), barriga=(198, 154, 112), nariz=(66, 44, 34)),
    "pipoca": dict(sc=1.16, pelo=(214, 146, 86), sombra=(180, 116, 64), barriga=(240, 196, 146), nariz=(92, 56, 40)),
    "feijao": dict(sc=0.84, pelo=(226, 176, 116), sombra=(196, 146, 92), barriga=(248, 214, 170), nariz=(104, 66, 46)),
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

def capivara(quem, x, chao, dr, ps, t, boca=0.0, olho="normal", K=WS, giro=0.0, extra=None):
    """Desenha uma capivara de perfil virada para dr (+1 direita, -1 esquerda). Retorna (sprite, posição em px)."""
    c = P[quem]; sc = c["sc"]; extra = extra or {}
    T = Tela(470 * sc, 540 * sc, K, x - 235 * sc, chao - 500 * sc)
    def Wp(p): return (x + p[0] * sc * dr, chao + p[1] * sc)
    def E(p, rx, ry, cor): q = Wp(p); T.ell(q[0], q[1], rx * sc, ry * sc, cor)
    def C(p, q, r, cor): T.capsula(Wp(p), Wp(q), r * sc, cor)
    L1, L2, U, F = 44, 42, 40, 38
    pernas = {}
    for lado, a1, a2, hx in (("n", ps["pn"], ps["jn"], 6), ("f", ps["pf"], ps["jf"], -6)):
        k = seg((hx, 0), L1, a1); f = seg(k, L2, a1 + a2); pernas[lado] = (hx, k, f)
    alt = max(v[2][1] for v in pernas.values())
    hipy = -alt - ps["pulo"]
    def Pl(p): return (p[0], p[1] + hipy)            # perna: coordenadas relativas ao quadril
    def B(p): return rot((p[0], p[1] + hipy), (0, hipy), ps["lean"])   # corpo inclinado
    pesc = B((14, -128))
    def Hd(p): return rot((pesc[0] + p[0], pesc[1] + p[1]), pesc, ps["head"] + ps["lean"] * 0)
    # braço/perna de trás (tom mais escuro)
    def braco(lado, cor):
        sh = B((8 if lado == "n" else -8, -104)); a = ps["a" + lado] + ps["lean"]; b = ps["c" + lado]
        el = seg(sh, U, a); hd = seg(el, F, a + b)
        if lado == "n":   # sombra suave em volta do braço da frente (sem contorno, mas separa do corpo)
            C(sh, el, 15.5, c["sombra"]); C(el, hd, 14.5, c["sombra"]); E(hd, 16.5, 16.5, c["sombra"])
        C(sh, el, 13, cor); C(el, hd, 12, cor); E(hd, 14, 14, cor); return hd
    def perna(lado, cor):
        hx, k, f = pernas[lado]; C(Pl((hx, 0)), Pl(k), 16, cor); C(Pl(k), Pl(f), 14, cor); E(Pl((f[0] + 9, f[1] - 2)), 21, 11, cor)
    mao_f = braco("f", c["sombra"]); perna("f", c["sombra"])
    perna("n", c["pelo"])
    # tronco e barriga
    E(B((0, -62)), 60, 78, c["pelo"]); E(B((0, -24)), 66, 46, c["pelo"]); E(B((16, -44)), 34, 46, c["barriga"])
    # cabeça
    E(Hd((-34, -64)), 14, 12, c["sombra"]); E(Hd((-32, -63)), 7, 6, c["barriga"])
    E(Hd((-4, -30)), 50, 45, c["pelo"]); E(Hd((22, -38)), 40, 34, c["pelo"]); E(Hd((42, -34)), 44, 32, c["pelo"])
    E(Hd((56, -14)), 26, 14, c["barriga"])
    E(Hd((78, -50)), 11, 8, c["nariz"])
    if quem == "feijao":
        for dx_, r in ((-12, 9), (-2, 11), (8, 8)): E(Hd((dx_, -76)), r * 0.8, r, c["sombra"])
    # olho e sobrancelha
    ep = Hd((18, -52))
    if olho in ("fechado",) or (olho == "normal" and (t + hash(quem) % 7 * 0.37) % 3.4 < 0.12):
        T.arc(*Wp(ep), 8 * sc, 4 * sc, 0, 180, OLHO, 3.2 * sc)
    elif olho == "feliz": T.arc(*Wp((ep[0], ep[1] + 3)), 8 * sc, 7 * sc, 190, 350, OLHO, 3.4 * sc)
    else:
        r = 7.5 if olho == "surpresa" else 6.5
        E(ep, r, r * 1.08, OLHO); E((ep[0] + 2, ep[1] - 2.5), 2.2, 2.2, WHITE)
        if olho == "desconfiado": C((ep[0] - 9, ep[1] - 5), (ep[0] + 9, ep[1] - 3), 3.2, c["pelo"])
    sob = {"desconfiado": (-6, 4), "triste": (6, -6), "surpresa": (0, 0)}.get(olho, (0, 0))
    yb = -10 if olho == "surpresa" else 0
    C((ep[0] - 9, ep[1] - 14 + sob[0] * 0.3 + yb), (ep[0] + 8, ep[1] - 14 + sob[1] * 0.3 + yb), 2.4, c["sombra"])
    if quem == "papai":   # óculos
        q = Wp(ep); T.arc(q[0], q[1], 15 * sc, 15 * sc, 0, 360, (60, 44, 40), 3 * sc)
        T.line([Wp((ep[0] - 15, ep[1] - 2)), Wp(Hd((-24, -50)))], (60, 44, 40), 3 * sc)
    if quem == "pipoca":  # florzinha no cabelo
        fc = Hd((-22, -78))
        for i in range(5):
            a = i * 72 * math.pi / 180; E((fc[0] + 9 * math.cos(a), fc[1] + 9 * math.sin(a)), 7, 7, (236, 76, 92))
        E(fc, 5, 5, (255, 214, 90))
    # boca
    mp = Hd((54, -12))
    if boca > 0.06:
        E((mp[0], mp[1] + 2 + 4 * boca), 8 + 4 * boca, 3 + 9 * boca, (110, 46, 46)); E((mp[0], mp[1] + 5 + 8 * boca), 5 + 2 * boca, 2 + 3 * boca, (230, 120, 120))
    else: C((mp[0] - 7, mp[1] + 1), (mp[0] + 6, mp[1] - 1 if olho != "triste" else mp[1] + 3), 2.2, c["nariz"])
    mao_n = braco("n", c["pelo"])
    if extra.get("suor"):
        s = Hd((-48 + 4 * math.sin(t * 3), -60 + 10 * ((t * 1.5) % 1))); E(s, 6, 9, (140, 200, 255)); E((s[0], s[1] - 8), 3.5, 5, (140, 200, 255))
    if extra.get("biscoito"): biscoito(T, Wp(mao_n), 22 * sc * extra.get("biscoito_k", 1), extra.get("pedaco", False))
    sp = T.fim(); px, py = (x - 235 * sc - T.ox) * 0 + 0, 0
    pos = ((x - 235 * sc) * K, (chao - 500 * sc) * K)
    if giro:
        pe = ((x - (x - 235 * sc)) * K, (chao - (chao - 500 * sc)) * K)
        big = Image.new("RGBA", (sp.width * 2, sp.height * 2), (0, 0, 0, 0)); big.alpha_composite(sp, (sp.width // 2, sp.height // 2))
        big = big.rotate(giro, Image.BICUBIC, center=(pe[0] + sp.width // 2, pe[1] + sp.height // 2))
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
    if cam in P: cx = alvo(cam); z = 1.55; cy = CHAO - 250 * P[cam]["sc"]
    elif "_" in cam:
        a, b = cam.split("_"); xa, xb = alvo(a), alvo(b); cx = (xa + xb) / 2; z = max(1.0, min(1.4, 1920 / (abs(xa - xb) + 820)))
        cy = CHAO - 250 * max(P[a]["sc"], P[b]["sc"])
    else: cx, z, cy = 960, 1.0, H / 2
    dt = t - (f["ini"] if f else 0); z *= 1 + 0.012 * min(dt, 4)
    if c["tipo"] == "final" and f is c["falas"][-1] and t > f["fim"]: z = lerp(z, 1.0, ease((t - f["fim"]) / 1.5)); cx = lerp(cx, 960, ease((t - f["fim"]) / 1.5))
    z = min(z, WS); vw, vh = W / z, H / z
    cx = min(max(cx, vw / 2), W - vw / 2); cy = min(max(cy, vh / 2), H - vh / 2)
    return cx - vw / 2, cy - vh / 2, vw, vh

# ---------- quadro ----------
R_ = {}
def prepara():
    if R_: return
    R_["sala"] = sala(); R_["jan"] = {}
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
        st = S[q]; sp, pos = capivara(q, st["x"] / 1.25, 1050 / 1.25, st["d"], st["p"], t, b[q], st["o"], K=1.25)
        fr.alpha_composite(sp, (int(pos[0]), int(pos[1])))
    c = CENAS[0]; lt = t - c["ini"]
    cola(fr, texto("Batatinha Frita", 190, stroke=(214, 96, 60), sw=16), W / 2, 140 + 6 * math.sin(t * 3), sc=back(lt / 0.6))
    cola(fr, texto("1, 2, 3!", 150, stroke=(110, 150, 220), sw=13), W / 2, 300, sc=back((lt - 0.4) / 0.5), ang=-3)
    return fr

def mundo(t, fi, S, sol):
    w = R_["sala"].copy()
    w.alpha_composite(janela_k(sol), (int(120 * WS), int(170 * WS)))
    if sol < 0.95:   # chuva no vidro
        d = ImageDraw.Draw(w); a = int(200 * (1 - sol))
        for i in range(46):
            x = 140 + (i * 47) % 360; y = 190 + ((t * 520 + i * 97) % 450)
            if 400 <= y <= 430 or 310 <= x <= 330: continue
            d.line((x * WS, y * WS, (x - 4) * WS, (y + 26) * WS), fill=(225, 238, 250, a), width=int(3 * WS))
    if sol > 0.01:
        luz = Image.new("RGBA", w.size, (0, 0, 0, 0)); ImageDraw.Draw(luz).polygon([(140 * WS, 660 * WS), (520 * WS, 660 * WS), (900 * WS, 1080 * WS), (300 * WS, 1080 * WS)], fill=(255, 240, 180, int(60 * sol)))
        w.alpha_composite(luz)
    sombra = ImageDraw.Draw(w)
    for q, st in S.items():
        rx = 70 * P[q]["sc"] * WS; sombra.ellipse((st["x"] * WS - rx, CHAO * WS - 14 * WS, st["x"] * WS + rx, CHAO * WS + 14 * WS), fill=(170, 120, 80))
    pega = any(st["e"].get("biscoito") for st in S.values())
    if not pega:
        mini = Tela(80, 60, WS, 430, 810); biscoito(mini, (470, 842), 22); w.alpha_composite(mini.fim(), (int(430 * WS), int(810 * WS)))
    b = bocas(fi)
    for q in ("papai", "feijao", "pipoca"):
        st = S[q]; sp, pos = capivara(q, st["x"], CHAO, st["d"], st["p"], t, b[q], st["o"], WS, st["g"], st["e"])
        w.alpha_composite(sp, (int(pos[0]), int(pos[1])))
    return w

def frame(fi):
    prepara(); t = fi / FPS; S = estado_suave(t); ci, c = cena_de(t)
    if c["tipo"] == "titulo": fr = cartela(t, fi, S)
    else:
        fin = CENAS[-1]; sol = ease((t - fin["falas"][3]["ini"]) / 2.0) if c["tipo"] == "final" else 0.0
        w = mundo(t, fi, S, sol); x0, y0, vw, vh = camera(t, S)
        fr = w.resize((W, H), Image.BICUBIC, box=(x0 * WS, y0 * WS, (x0 + vw) * WS, (y0 + vh) * WS))
    if t < 0.4 or t > DUR - 1.0:
        k = min(t / 0.4, (DUR - t) / 1.0); fr = Image.blend(Image.new("RGBA", fr.size, (255, 255, 255, 255)), fr, max(0, min(k, 1)))
    return fr.convert("RGB")
def frame_bytes(fi): return frame(fi).tobytes()

def miniatura(path):
    prepara(); r = next(c for c in CENAS if c["tipo"] == "rodada")
    t = r["falas"][0]["fim"] + 0.8; S = estado(t); w = mundo(t, 0, S, 0.0)
    fr = w.resize((W, H), Image.LANCZOS)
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
