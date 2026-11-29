"""Renderiza o vídeo vertical "A geladeira não produz frio" com legendas sincronizadas.

Uso: python3 render_geladeira.py
Gera: geladeira.mp4 e geladeira.srt na mesma pasta.
"""
import math
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(HERE, "geladeira-narracao.mp3")
OUT = os.path.join(HERE, "geladeira.mp4")
SRT = os.path.join(HERE, "geladeira.srt")

W, H, FPS = 1080, 1920, 30
DUR = 33.4
FONT_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

# Trechos de fala (início, fim, texto), medidos pelas pausas do áudio.
SEGMENTS = [
    (0.00, 2.04, "Sua geladeira não cria frio."),
    (2.40, 4.46, "Ela faz exatamente o contrário."),
    (4.86, 6.94, "A geladeira tira o calor de dentro..."),
    (7.23, 8.39, "e joga para fora."),
    (8.83, 13.91, "Um líquido chamado fluido refrigerante circula por tubos escondidos nas paredes."),
    (14.31, 18.05, "Lá dentro, ele evapora e absorve o calor dos alimentos."),
    (18.33, 20.57, "Igual ao suor, que esfria a sua pele."),
    (20.96, 23.43, "Depois, o compressor aperta esse gás."),
    (23.73, 27.09, "Ele esquenta... e solta o calor pela grade de trás."),
    (27.46, 29.99, "Por isso, coloca a mão atrás da sua geladeira."),
    (30.27, 31.13, "Ela está quente."),
    (31.48, 32.19, "Vai lá testar..."),
    (32.54, 33.40, "e me conta."),
]

HIGHLIGHT = {
    "frio": (90, 200, 255), "contrário": (255, 214, 0), "calor": (255, 90, 60),
    "fora": (255, 90, 60), "fluido": (90, 200, 255), "refrigerante": (90, 200, 255),
    "evapora": (90, 200, 255), "absorve": (255, 214, 0), "suor": (255, 214, 0),
    "compressor": (255, 140, 0), "esquenta": (255, 90, 60), "quente": (255, 90, 60),
    "mão": (255, 214, 0), "testar": (255, 214, 0), "conta": (255, 214, 0),
}

BG_TOP, BG_BOT = (8, 18, 40), (2, 6, 16)
ICE = (90, 200, 255)
HOT = (255, 90, 60)
WHITE = (240, 246, 255)

_fonts = {}


def font(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def build_chunks():
    """Divide cada trecho em blocos de até 3 palavras, com tempo proporcional ao nº de letras."""
    chunks = []
    for start, end, text in SEGMENTS:
        words = text.split()
        groups, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) == 3 or w.endswith((",", ".", "...")):
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        total = sum(len(" ".join(g)) for g in groups)
        t = start
        for g in groups:
            d = (end - start) * len(" ".join(g)) / total
            chunks.append((t, t + d, g))
            t += d
    return chunks


CHUNKS = build_chunks()


def write_srt():
    def ts(s):
        ms = int(round(s * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        sec, ms = divmod(ms, 1000)
        return f"{h:02}:{m:02}:{sec:02},{ms:03}"

    with open(SRT, "w", encoding="utf-8") as f:
        for i, (a, b, g) in enumerate(CHUNKS, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{' '.join(g).upper()}\n\n")


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def make_background():
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp_color(BG_TOP, BG_BOT, y / H))
    return bg


BACKGROUND = make_background()

# Geometria da geladeira
FX0, FY0, FX1, FY1 = 290, 330, 790, 1230
WALL = 34


def phase_at(t):
    if t < 4.6:
        return "intro"
    if t < 8.6:
        return "calor_sai"
    if t < 14.1:
        return "tubos"
    if t < 20.8:
        return "evapora"
    if t < 27.3:
        return "compressor"
    if t < 30.1:
        return "mao"
    return "quente"


def phase_start(name):
    return {"intro": 0, "calor_sai": 4.6, "tubos": 8.6, "evapora": 14.1,
            "compressor": 20.8, "mao": 27.3, "quente": 30.1}[name]


def draw_fridge(d, t, ph):
    hot_back = ph in ("compressor", "mao", "quente")
    show_tubes = ph not in ("intro", "calor_sai")
    pulse = 0.5 + 0.5 * math.sin(t * 6)

    # Brilho quente atrás da geladeira
    if hot_back:
        k = ease_out((t - 20.8) / 1.5)
        for r in range(6, 0, -1):
            c = lerp_color(BG_TOP, HOT, 0.10 * k * (7 - r) / 6 * (0.8 + 0.2 * pulse))
            d.rounded_rectangle([FX0 - r * 22, FY0 - r * 22, FX1 + r * 22, FY1 + r * 22], 60 + r * 10, fill=c)

    # Corpo
    d.rounded_rectangle([FX0, FY0, FX1, FY1], 46, fill=(28, 44, 72), outline=(150, 190, 230), width=8)
    d.rounded_rectangle([FX0 + WALL, FY0 + WALL, FX1 - WALL, FY1 - 190], 22, fill=(14, 26, 48))
    # Divisória do freezer e prateleiras
    d.line([(FX0 + WALL, FY0 + 260), (FX1 - WALL, FY0 + 260)], fill=(150, 190, 230), width=6)
    for y in (FY0 + 470, FY0 + 680):
        d.line([(FX0 + WALL + 10, y), (FX1 - WALL - 10, y)], fill=(70, 100, 140), width=5)

    # Alimentos (esquentam quando o calor sai e esfriam depois)
    food_heat = 1.0 if ph == "intro" else max(0.0, 1 - (t - 4.6) / 12)
    food = [(FX0 + 120, FY0 + 420, 48), (FX0 + 300, FY0 + 410, 40), (FX0 + 200, FY0 + 630, 52), (FX0 + 350, FY0 + 610, 40)]
    for (cx, cy, r) in food:
        c = lerp_color(ICE, (255, 160, 80), food_heat * 0.7)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)

    # Compressor
    shake = (math.sin(t * 60) * 4) if ph == "compressor" else 0
    cc = lerp_color((90, 100, 120), (255, 140, 0), 1.0 if hot_back else 0.0)
    d.rounded_rectangle([FX0 + 150 + shake, FY1 - 150, FX1 - 150 + shake, FY1 - 50], 20, fill=cc)
    if hot_back:
        d.text(((FX0 + FX1) / 2 + shake, FY1 - 100), "COMPRESSOR", font=font(FONT_BLACK, 24), fill=(20, 10, 0), anchor="mm")

    # Tubos nas paredes com fluido circulando
    if show_tubes:
        appear = ease_out((t - 8.6) / 0.8)
        path = [(FX0 + 16, FY1 - 100), (FX0 + 16, FY0 + 16), (FX1 - 16, FY0 + 16), (FX1 - 16, FY1 - 100)]
        tube_col = lerp_color((60, 80, 110), ICE, appear)
        d.line(path, fill=tube_col, width=14, joint="curve")
        # Gotas de fluido percorrendo o tubo
        seg_len = [math.dist(path[i], path[i + 1]) for i in range(3)]
        total = sum(seg_len)
        for k in range(14):
            pos = ((t * 260) + k * total / 14) % total
            acc = 0
            for i, L in enumerate(seg_len):
                if pos <= acc + L:
                    f = (pos - acc) / L
                    x = path[i][0] + (path[i + 1][0] - path[i][0]) * f
                    y = path[i][1] + (path[i + 1][1] - path[i][1]) * f
                    break
                acc += L
            # No lado direito (saída), o fluido fica quente na fase do compressor
            col = ICE
            if hot_back and x > (FX0 + FX1) / 2:
                col = HOT
            elif ph == "evapora":
                col = (200, 240, 255)
            r = 11 * appear
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    # Calor saindo da geladeira (setas vermelhas)
    if ph in ("calor_sai", "evapora"):
        base = phase_start(ph)
        for i, (cx, cy, _) in enumerate(food):
            prog = ((t - base) * 0.9 + i * 0.25) % 1.0
            direction = -1 if cx < (FX0 + FX1) / 2 else 1
            if ph == "calor_sai":
                x = cx + direction * prog * 420
                y = cy - prog * 60
            else:  # calor indo para os tubos
                x = cx + direction * prog * (abs((FX1 - 16 if direction > 0 else FX0 + 16) - cx))
                y = cy
            a = 1 - prog
            col = lerp_color(BG_BOT, HOT, a)
            draw_arrow(d, x, y, direction, col)

    # Ondas de calor saindo pela traseira
    if hot_back:
        for i in range(3):
            for side in (-1, 1):
                prog = (t * 0.7 + i / 3) % 1.0
                x = (FX1 + 40 + prog * 120) if side > 0 else (FX0 - 40 - prog * 120)
                col = lerp_color(BG_BOT, HOT, 1 - prog)
                pts = [(x + side * 12 * math.sin(yy / 40 + t * 5), yy) for yy in range(FY0 + 200, FY1 - 120, 12)]
                d.line(pts, fill=col, width=8)

    # Fumacinha fria na abertura
    if ph == "intro":
        for i in range(5):
            prog = (t * 0.5 + i / 5) % 1.0
            x = FX0 + 80 + i * 85
            y = FY0 + 240 - prog * 200
            r = 20 + prog * 40
            col = lerp_color(BG_TOP, (180, 220, 255), 0.5 * (1 - prog))
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def draw_arrow(d, x, y, direction, col):
    d.line([(x - direction * 50, y), (x + direction * 20, y)], fill=col, width=12)
    d.polygon([(x + direction * 50, y), (x + direction * 10, y - 26), (x + direction * 10, y + 26)], fill=col)


def draw_hand(d, t):
    prog = ease_out((t - 27.3) / 1.6)
    hx = W + 120 - prog * (W + 120 - (FX1 + 90))
    hy = 780
    skin = (255, 205, 160)
    d.rounded_rectangle([hx - 10, hy - 70, hx + 150, hy + 70], 50, fill=skin)
    for i, dy in enumerate((-60, -20, 20, 60)):
        d.rounded_rectangle([hx - 110, hy + dy - 18, hx + 20, hy + dy + 18], 18, fill=skin)
    d.rounded_rectangle([hx + 20, hy - 120, hx + 70, hy - 20], 22, fill=skin)


def draw_badge(d, t):
    prog = ease_out((t - 30.1) / 0.4)
    if prog <= 0:
        return
    s = 0.6 + 0.4 * prog + 0.04 * math.sin(t * 8)
    w, h = 420 * s, 130 * s
    cx, cy = W / 2, 250
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 40, fill=HOT)
    d.text((cx, cy), "QUENTE!", font=font(FONT_BLACK, int(78 * s)), fill=(255, 255, 255), anchor="mm")


def draw_header(d):
    f = font(FONT_BLACK, 40)
    label = "COMO FUNCIONA"
    tw = d.textlength(label, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 34, 110, W / 2 + tw / 2 + 34, 182], 36, fill=ICE)
    d.text((W / 2, 146), label, font=f, fill=(6, 16, 36), anchor="mm")


def draw_caption(d, t):
    current = None
    for a, b, g in CHUNKS:
        if a <= t < b + 0.15:
            current = (a, b, g)
    if current is None:
        return
    a, _, words = current
    pop = ease_out((t - a) / 0.12)
    size = int(104 * (0.85 + 0.15 * pop))
    f = font(FONT_BLACK, size)
    words_up = [w.upper() for w in words]
    space = d.textlength(" ", font=f)
    widths = [d.textlength(w, font=f) for w in words_up]

    # Quebra em linhas que cabem na largura
    lines, cur, cur_w = [], [], 0
    for w, ww in zip(words_up, widths):
        add = ww + (space if cur else 0)
        if cur and cur_w + add > W - 140:
            lines.append(cur)
            cur, cur_w = [], 0
            add = ww
        cur.append((w, ww))
        cur_w += add
    lines.append(cur)

    line_h = size * 1.15
    y0 = 1490 - (len(lines) - 1) * line_h / 2
    for li, line in enumerate(lines):
        total = sum(ww for _, ww in line) + space * (len(line) - 1)
        x = (W - total) / 2
        y = y0 + li * line_h
        for w, ww in line:
            key = w.lower().strip(".,!?")
            col = HIGHLIGHT.get(key, WHITE)
            d.text((x, y), w, font=f, fill=col, anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
            x += ww + space


def draw_progress(d, t):
    d.rectangle([0, H - 14, W * t / DUR, H], fill=ICE)


def render():
    write_srt()
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", AUDIO,
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        img = BACKGROUND.copy()
        d = ImageDraw.Draw(img)
        ph = phase_at(t)
        draw_header(d)
        draw_fridge(d, t, ph)
        if ph in ("mao", "quente"):
            draw_hand(d, t)
        if ph == "quente":
            draw_badge(d, t)
        draw_caption(d, t)
        draw_progress(d, t)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    proc.wait()
    print("ok", OUT, SRT)


if __name__ == "__main__":
    render()
