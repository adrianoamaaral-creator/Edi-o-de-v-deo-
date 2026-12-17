"""Flor de Lótus · "Cuidado com cada peça" — narrado (jornada da peça até a cliente).

Tempos em segundos da narração já sem pausas.
Uso: python3 tools/anim_cuidado.py SAIDA.mp4 [DURACAO] [INICIO]
"""
import math
import subprocess
import sys
from multiprocessing import Pool

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import anim_ajustes as A  # noqa: E402
import anim_ajustes_voz as V  # noqa: E402
from anim_ajustes import (BRANCO, CINZA, FPS, H, ROSA, S, W, check_row, clamp, ease,  # noqa: E402
                          fade, font, layer, line, partial, prog, quad, spaced, text_parts, tf)

DUR = 38.7
T = dict(
    hook_out=2.62,
    p1=2.91, medidas=4.04,
    p2=4.81, costureira=6.26, ajustes=7.62,
    p3=8.81, costura=10.05, ziper=10.95, botoes=11.61, revisado=12.27,
    p4=13.16, higien=14.22, passad=15.46, limpinha=17.28, amassado=18.12,
    p5=19.34, denovo=21.0,
    p6=21.96, capinha=24.36, pronta=24.96,
    dia=26.24, marcado=26.57, buscar=27.35,
    frase=28.35, fim=30.2,
    final=31.31,
)
ORDEM = ["p1", "p2", "p3", "p4", "p5", "p6", "dia", "frase", "final"]
OUT = {k: T[ORDEM[i + 1]] - 0.3 for i, k in enumerate(ORDEM[:-1])}
V.T["final"] = T["final"]

SONS = [
    ("whoosh", 0.0, -15),
    ("whoosh", T["p1"], -17), ("whoosh", T["p2"], -17), ("pop", T["ajustes"] + 0.2, -15),
    ("whoosh", T["p3"], -17), ("pop", T["costura"] + 0.2, -15), ("pop", T["ziper"] + 0.2, -15), ("pop", T["botoes"] + 0.2, -15),
    ("whoosh", T["p4"], -17), ("pop", T["higien"] + 0.2, -15), ("pop", T["passad"] + 0.2, -15), ("ding", T["limpinha"] + 0.2, -17),
    ("whoosh", T["p5"], -17), ("impacto", T["denovo"] + 0.15, -10),
    ("whoosh", T["p6"], -17), ("whoosh", T["capinha"] + 0.3, -18),
    ("whoosh", T["dia"], -17), ("tique", T["marcado"] + 0.3, -14), ("pop", T["buscar"] + 0.2, -15),
    ("whoosh", T["frase"], -17), ("ding", T["final"] + 0.2, -15),
]


def sa(t, k, d=0.3):
    return fade(t, T[k], OUT[k], d, d)


def ffrom(t, ti, d=0.3):
    return ease(prog(t, ti, d))


# ------------------------------------------------------------------ cenas

def scene_hook(t):
    if t > T["hook_out"] + 0.3:
        return None
    a_out = 1 - ease(prog(t, T["hook_out"], 0.25))
    p = ease(prog(t, 0.0, 0.13))
    s = 0.9 + 0.1 * p
    tmp, td = layer()
    text_parts(td, 640, [("Tudo o que o seu ", False), ("traje", True)], 90, 1.0)
    text_parts(td, 750, [("passa antes de", False)], 90, 1.0)
    text_parts(td, 860, [("chegar até ", False), ("você", True), ("?", False)], 90, 1.0)
    if s != 1:
        sm = tmp.resize((int(W * S * s), int(H * S * s)), Image.BILINEAR)
        tmp = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        tmp.paste(sm, ((W * S - sm.width) // 2, (H * S - sm.height) // 2))
    a = p * a_out
    if a < 1:
        tmp.putalpha(tmp.split()[3].point(lambda v: int(v * a)))
    return tmp


def dots(d, t):
    a = fade(t, T["p1"], OUT["p6"], 0.3, 0.3)
    if a <= 0:
        return
    cur = sum(1 for k in ["p1", "p2", "p3", "p4", "p5", "p6"] if t >= T[k])
    for i in range(6):
        x, y, r = 540 + (i - 2.5) * 64, 1480, 9
        if i < cur:
            pp = ease(prog(t, T[f"p{i + 1}"], 0.3))
            rr = r * (1 + 0.4 * math.sin(math.pi * pp)) if pp < 1 else r
            d.ellipse(((x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S), fill=ROSA + (int(255 * a),))
        else:
            d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), outline=ROSA + (int(150 * a),), width=int(2 * S))
        if i < 5:
            line(d, [(x + 16, y), (x + 48, y)], ROSA, 1.5, 0.4 * a)


def scene_p1(d, gd, t):
    if not (T["p1"] - 0.05 <= t <= OUT["p1"] + 0.35):
        return
    V.pill(d, t, T["p1"], OUT["p1"], "PASSO 1 · MEDIDAS")
    a = sa(t, "p1")
    text_parts(d, 420, [("Tiramos suas ", False), ("medidas", True)], 84, a)
    pg = ease(prog(t, T["p1"] - 0.6, 0.9))
    for pts in A.VESTIDO["base"] + A.VESTIDO["alca"] + A.VESTIDO["barra"] + A.VESTIDO["cintura"]:
        line(d, partial(tf(pts), pg), BRANCO, 3.2, 0.9 * a)
    for pts in A.VESTIDO["fino"]:
        line(d, partial(tf(pts), pg), BRANCO, 1.8, 0.45 * a)
    # fita métrica na cintura
    pt = ease(prog(t, T["p1"] + 0.4, 0.8))
    if pt > 0:
        cx, cy, rx, ry = 540, 776, 74, 18
        pts = [(cx + rx * math.cos(math.radians(a_)), cy + ry * math.sin(math.radians(a_))) for a_ in range(90, 451, 6)]
        pp = partial(pts, pt)
        line(d, pp, ROSA, 6, a)
        line(gd, pp, ROSA, 14, 0.8 * a)
        for i, (x, y) in enumerate(pp[::2]):
            if y > cy:
                line(d, [(x, y - 5), (x, y + 5)], (20, 16, 18), 1.6, a)
    # fita pendurada
    pf = ease(prog(t, T["medidas"], 0.5))
    if pf > 0:
        tail = partial([(610, 780), (650, 860), (640, 960)], pf)
        line(d, tail, ROSA, 6, a)


def scene_p2(d, gd, t):
    if not (T["p2"] - 0.05 <= t <= OUT["p2"] + 0.35):
        return
    V.pill(d, t, T["p2"], OUT["p2"], "PASSO 2 · COSTUREIRA")
    a = sa(t, "p2")
    text_parts(d, 420, [("Vai para a ", False), ("costureira", True)], 84, a)
    # agulha
    pn = ease(prog(t, T["p2"] + 0.1, 0.6))
    if pn > 0:
        ax, ay, bx, by = 420, 640, 700, 930
        line(d, partial([(ax, ay), (bx, by)], pn), BRANCO, 7, 0.95 * a)
        line(d, partial([(ax, ay), (bx, by)], pn), (14, 12, 13), 2.2, a)
        ex, ey = ax + 26, ay + 27
        d.ellipse(((ex - 9) * S, (ey - 14) * S, (ex + 9) * S, (ey + 14) * S), outline=BRANCO + (int(240 * a * pn),), width=int(2.5 * S))
    # linha saindo do buraco e costurando a barra
    pl = ease(prog(t, T["costureira"], 1.6))
    if pl > 0:
        thread = quad((446, 667), (300, 780), (330, 1000), 20) + quad((330, 1000), (350, 1060), (300, 1080), 10)[1:]
        line(d, partial(thread, min(1, pl * 1.6)), ROSA, 3, a)
        # pontos da costura
        n = int(12 * pl)
        for i in range(n):
            x0 = 300 + i * 44
            line(d, [(x0, 1080), (x0 + 26, 1080)], ROSA, 4, a)
            line(gd, [(x0, 1080), (x0 + 26, 1080)], ROSA, 12, 0.6 * a)
        line(d, [(260, 1110), (820, 1110)], BRANCO, 2, 0.35 * a)
    aa = fade(t, T["ajustes"], OUT["p2"], 0.3, 0.3)
    if aa > 0:
        text_parts(d, 1260, [("ajustes no ", False), ("seu corpo", True)], 64, aa, fonts=("pf6", "pf6i"))


def scene_p3(d, gd, t):
    if not (T["p3"] - 0.05 <= t <= OUT["p3"] + 0.35):
        return
    V.pill(d, t, T["p3"], OUT["p3"], "PASSO 3 · CONFERÊNCIA")
    a = sa(t, "p3")
    text_parts(d, 420, [("Tudo ", False), ("revisado", True)], 84, a)
    pm = ease(prog(t, T["p3"] + 0.1, 0.8))
    cx, cy, r = 540, 690, 120
    ring = [(cx + r * math.cos(math.radians(u)), cy + r * math.sin(math.radians(u))) for u in range(-90, 271, 6)]
    line(d, partial(ring, pm), BRANCO, 5, 0.95 * a)
    if pm > 0.6:
        hp = ease((pm - 0.6) / 0.4)
        line(d, partial([(cx + 85, cy + 85), (cx + 175, cy + 175)], hp), BRANCO, 14, 0.95 * a)
    # brilho no vidro
    if pm > 0.8:
        arc = [(cx + 80 * math.cos(math.radians(u)), cy + 80 * math.sin(math.radians(u))) for u in range(200, 250, 5)]
        line(d, arc, BRANCO, 3, 0.5 * a)
    a_out = 1 - ease(prog(t, OUT["p3"], 0.3))
    for ti, y, lab in ((T["costura"], 1010, "Costura"), (T["ziper"], 1100, "Zíper"), (T["botoes"], 1190, "Botões")):
        check_row(d, t, ti, y, lab, a_out, x=400)


def iron_shape():
    return [
        [(370, 1060), (720, 1060)],
        quad((370, 1060), (420, 960), (560, 935), 16),
        [(560, 935), (700, 935), (720, 1060)],
        quad((480, 935), (520, 850), (640, 860), 14),
        [(640, 860), (660, 935)],
    ]


def scene_p4(d, gd, t):
    if not (T["p4"] - 0.05 <= t <= OUT["p4"] + 0.35):
        return
    V.pill(d, t, T["p4"], OUT["p4"], "PASSO 4 · LIMPEZA")
    a = sa(t, "p4")
    text_parts(d, 420, [("Cuidado com a ", False), ("peça", True)], 84, a)
    a_out = 1 - ease(prog(t, OUT["p4"], 0.3))
    check_row(d, t, T["higien"], 620, "Higienização", a_out, x=330)
    check_row(d, t, T["passad"], 710, "Passadoria", a_out, x=330)
    pi = ease(prog(t, T["passad"], 0.8))
    if pi > 0:
        for pts in iron_shape():
            line(d, partial(pts, pi), BRANCO, 3.4, 0.95 * a)
        # vapor
        ts = t - T["passad"] - 0.5
        if ts > 0:
            for j, x0 in enumerate((420, 470, 520)):
                ph = ts * 2.2 + j * 0.7
                pts = [(x0 - 60 + 14 * math.sin(ph + y / 26), y) for y in range(940, 790, -6)]
                prog_s = clamp(ts / 0.8)
                line(d, partial(pts, prog_s), BRANCO, 2.4, 0.45 * a * (0.6 + 0.4 * math.sin(ph)))
        # tecido liso sob o ferro
        line(d, [(250, 1090), (830, 1090)], ROSA, 3, a * pi)
        line(gd, [(250, 1090), (830, 1090)], ROSA, 10, 0.6 * a * pi)
    al = fade(t, T["limpinha"], OUT["p4"], 0.3, 0.3)
    if al > 0:
        text_parts(d, 1250, [("limpinha e ", False), ("sem amassado", True)], 64, al, fonts=("pf6", "pf6i"))
        for i, (sx, sy, sr, dl) in enumerate(((240, 860, 26, 0.0), (850, 880, 22, 0.15), (800, 1180, 16, 0.3), (270, 1170, 18, 0.45))):
            tt = t - T["limpinha"] - dl
            if tt > 0:
                V.star(d, sx, sy, sr * ease(clamp(tt / 0.3)) * (0.85 + 0.15 * math.sin(tt * 5)), al)


def stamp(base, t, ts, t_out, w1, w2, y=980):
    if t < ts:
        return
    p = prog(t, ts, 0.18)
    s = 1.6 - 0.65 * ease(p / 0.75) if p < 0.75 else 0.95 + 0.05 * ease((p - 0.75) / 0.25)
    aa = clamp((t - ts) / 0.08) * (1 - ease(prog(t, t_out, 0.3)))
    st = Image.new("RGBA", (760 * S, 300 * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((10 * S, 10 * S, 750 * S, 290 * S), 18 * S, outline=ROSA + (255,), width=9 * S)
    sd.text((380 * S, 150 * S), w1, font=font("inter", 92), fill=ROSA + (255,), anchor="ms")
    sd.text((380 * S, 232 * S), w2, font=font("inter", 44), fill=ROSA + (255,), anchor="ms")
    st = st.rotate(8, resample=Image.BICUBIC, expand=True)
    st = st.resize((int(st.width * s), int(st.height * s)), Image.BICUBIC)
    if aa < 1:
        st.putalpha(st.split()[3].point(lambda v: int(v * aa)))
    base.alpha_composite(st, (540 * S - st.width // 2, y * S - st.height // 2))


def scene_p5(d, base, t):
    if not (T["p5"] - 0.05 <= t <= OUT["p5"] + 0.35):
        return
    V.pill(d, t, T["p5"], OUT["p5"], "PASSO 5 · CONFERÊNCIA FINAL")
    a = sa(t, "p5")
    text_parts(d, 560, [("Antes da capa,", False)], 72, a, fonts=("pf6", "pf6i"))
    text_parts(d, 680, [("conferimos ", False), ("de novo", True)], 92, a)
    stamp(base, t, T["denovo"], OUT["p5"], "CONFERIDO", "PEÇA PERFEITA")


def scene_p6(d, gd, t):
    if not (T["p6"] - 0.05 <= t <= OUT["p6"] + 0.35):
        return
    V.pill(d, t, T["p6"], OUT["p6"], "PASSO 6 · CAPA")
    a = sa(t, "p6")
    text_parts(d, 420, [("Tudo ", False), ("perfeito", True), ("?", False)], 84, a)
    a_out = 1 - ease(prog(t, OUT["p6"], 0.3))
    sh = V.bag_shape()
    pb = ease(prog(t, T["p6"] + 0.4, 0.9))
    if pb > 0:
        for pts in sh["hook"] + sh["bag"]:
            line(d, partial(pts, pb), BRANCO, 3.2, 0.92 * a_out)
        line(d, [(470, 770), (610, 770)], BRANCO, 2, 0.35 * a_out * pb)
        pz = ease(prog(t, T["capinha"], 1.0))
        if pz > 0:
            zz = partial(sh["zip"], pz)
            line(d, zz, ROSA, 4, a_out)
            line(gd, zz, ROSA, 12, 0.8 * a_out)
            zx, zy = zz[-1]
            d.rounded_rectangle(((zx - 9) * S, (zy - 4) * S, (zx + 9) * S, (zy + 22) * S), 5 * S, fill=ROSA + (int(255 * a_out),))
    ap = fade(t, T["pronta"], OUT["p6"], 0.3, 0.3)
    if ap > 0:
        text_parts(d, 1370, [("prontinha para ", False), ("você", True)], 72, ap)


def scene_dia(d, gd, t):
    if not (T["dia"] - 0.05 <= t <= OUT["dia"] + 0.35):
        return
    a = sa(t, "dia")
    text_parts(d, 420, [("No dia ", False), ("marcado", True)], 92, a)
    x0, y0, x1, y1 = 250, 540, 830, 1080
    pc = ease(prog(t, T["dia"], 0.35))
    d.rounded_rectangle((x0 * S, (y0 + 30 * (1 - pc)) * S, x1 * S, (y1 + 30 * (1 - pc)) * S), 28 * S,
                        outline=BRANCO + (int(200 * a * pc),), width=int(3 * S))
    oy = 30 * (1 - pc)
    d.rounded_rectangle((x0 * S, (y0 + oy) * S, x1 * S, (y0 + 90 + oy) * S), 28 * S, fill=ROSA + (int(230 * a * pc),))
    spaced(d, 540, y0 + 60 + oy, "AGENDA", 30, (20, 16, 18), a * pc, 0.3)
    cw, ch = (x1 - x0 - 60) / 7, 72
    f = font("inter6", 30)
    alvo = 18
    for k in range(28):
        r_, c_ = divmod(k, 7)
        cx = x0 + 30 + cw * (c_ + 0.5)
        cy = y0 + 150 + ch * r_ + oy
        dia = k + 1
        col = (235, 230, 228) if dia != alvo else (255, 255, 255)
        d.text((cx * S, cy * S), str(dia), font=f, fill=col + (int(200 * a * pc),), anchor="mm")
        if dia == alvo:
            pm = ease(prog(t, T["marcado"], 0.4))
            if pm > 0:
                ring = [(cx + 30 * math.cos(math.radians(u)), cy + 28 * math.sin(math.radians(u))) for u in range(-100, 271, 8)]
                line(d, partial(ring, pm), ROSA, 4, a)
                line(gd, partial(ring, pm), ROSA, 12, 0.7 * a)
    ab = fade(t, T["buscar"], OUT["dia"], 0.3, 0.3)
    if ab > 0:
        text_parts(d, 1250, [("é só vir ", False), ("buscar", True)], 80, ab)


def scene_frase(d, t):
    if not (T["frase"] - 0.05 <= t <= OUT["frase"] + 0.35):
        return
    a = sa(t, "frase")
    text_parts(d, 760, [("Cada peça,", False)], 92, a)
    text_parts(d, 870, [("cuidada", False)], 92, a)
    af = fade(t, T["fim"], OUT["frase"], 0.3, 0.3)
    text_parts(d, 990, [("do ", False), ("começo ao fim", True)], 92, af)
    for sx, sy, sr, dl in ((200, 700, 26, 0.0), (880, 740, 22, 0.15), (850, 1060, 18, 0.3), (230, 1050, 18, 0.45)):
        tt = t - T["fim"] - dl
        if tt > 0:
            V.star(d, sx, sy, sr * ease(clamp(tt / 0.3)) * (0.85 + 0.15 * math.sin(tt * 5)), af)


def frame(i):
    t = i / FPS
    base, d = layer()
    gl, gd = layer()
    hk = scene_hook(t)
    if hk is not None:
        base.alpha_composite(hk)
    scene_p1(d, gd, t)
    scene_p2(d, gd, t)
    scene_p3(d, gd, t)
    scene_p4(d, gd, t)
    scene_p5(d, base, t)
    scene_p6(d, gd, t)
    scene_dia(d, gd, t)
    scene_frase(d, t)
    dots(d, t)
    V.scene_final(base, t)
    small = base.resize((W, H), Image.LANCZOS)
    glow = gl.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(12))
    glow.putalpha(glow.split()[3].point(lambda v: int(v * 0.55)))
    out = A.BG.copy()
    out.alpha_composite(glow)
    out.alpha_composite(small)
    return out.convert("RGB").tobytes()


def main():
    out = sys.argv[1]
    dur = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    first = int(float(sys.argv[3]) * FPS) if len(sys.argv) > 3 else 0
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(4, initializer=A.init) as pool:
        for buf in pool.imap(frame, range(first, int(dur * FPS)), chunksize=4):
            ff.stdin.write(buf)
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()
