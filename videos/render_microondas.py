"""Vídeo "A história do micro-ondas" (como foi inventado e como esquenta).

Uso: python3 render_microondas.py [microondas-narracao.mp3]
"""
import math
import random

from PIL import Image

from motor import (Video, run, gradient, label, draw_arrow, W, H, SKY, RED, GREEN, YELLOW, ORANGE, WHITE,
                   ease_out, back_out, lerp_color, font, FONT_BLACK)

CHOC = (92, 52, 28)
CHOC_L = (122, 72, 40)

BG_OLD = gradient((48, 30, 18), (14, 8, 4))
BG_NEW = gradient((6, 24, 64), (30, 100, 180))
OLD_SCENES = ("historia", "magnetron", "pipoca")


def draw_chocolate(d, cx, cy, melt, t):
    w, h = 380, 180
    x0, y0 = cx - w / 2, cy - h / 2
    rng = random.Random(5)
    # poça
    if melt > 0:
        pw = w * (0.6 + 0.6 * melt)
        d.ellipse([cx - pw / 2, y0 + h + 120 * melt - 20, cx + pw / 2, y0 + h + 120 * melt + 30], fill=CHOC)
    # barra (o topo afunda quando derrete)
    sag = 40 * melt
    top = [(x0 + i * w / 10, y0 + sag * math.sin(math.pi * i / 10)) for i in range(11)]
    d.polygon(top + [(x0 + w, y0 + h), (x0, y0 + h)], fill=CHOC)
    for i in range(4):
        for j in range(2):
            gx, gy = x0 + 18 + i * (w - 36) / 4, y0 + 22 + j * (h - 44) / 2
            gy += sag * math.sin(math.pi * (gx - x0) / w) * 0.8
            d.rounded_rectangle([gx + 6, gy + 6, gx + (w - 36) / 4 - 6, gy + (h - 44) / 2 - 6], 10, fill=CHOC_L)
    # pingos
    for k in range(6):
        x = x0 + 30 + k * (w - 60) / 5 + rng.uniform(-10, 10)
        ln = melt * rng.uniform(40, 120) * (1 + 0.06 * math.sin(t * 3 + k))
        if ln > 4:
            d.rounded_rectangle([x - 14, y0 + h - 10, x + 14, y0 + h + ln], 14, fill=CHOC)


def draw_magnetron(d, cx, cy, t, waves=True, wave_dir=(1, 0), reach=520):
    if waves:
        for k in range(5):
            r = ((t * 260) + k * reach / 5) % reach + 40
            a = 1 - r / (reach + 40)
            col = lerp_color((30, 20, 10), YELLOW, a)
            ang = math.degrees(math.atan2(wave_dir[1], wave_dir[0]))
            ox = cx + wave_dir[0] * 100
            oy = cy + wave_dir[1] * 100
            d.arc([ox - r, oy - r, ox + r, oy + r], ang - 35, ang + 35, fill=col, width=10)
    d.rounded_rectangle([cx - 110, cy - 130, cx + 110, cy + 130], 26, fill=(150, 160, 175), outline=(220, 225, 235), width=6)
    for i in range(7):
        y = cy - 100 + i * 33
        d.line([(cx - 90, y), (cx + 90, y)], fill=(110, 120, 135), width=8)
    d.rounded_rectangle([cx - 26, cy - 200, cx + 26, cy - 130], 12, fill=(200, 205, 215))


def draw_microwave(d, cx, cy, s, t, on=True, display="0:30"):
    w, h = 660 * s, 400 * s
    x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], int(36 * s), fill=(225, 230, 238), outline=(255, 255, 255), width=int(5 * s) or 1)
    wx1 = x0 + w * 0.68
    win = (255, 205, 90) if on else (30, 40, 55)
    d.rounded_rectangle([x0 + 30 * s, y0 + 30 * s, wx1, y0 + h - 30 * s], int(24 * s), fill=(20, 26, 36))
    d.rounded_rectangle([x0 + 50 * s, y0 + 50 * s, wx1 - 20 * s, y0 + h - 50 * s], int(18 * s),
                        fill=lerp_color((30, 40, 55), win, 0.75 + 0.25 * math.sin(t * 5) if on else 0))
    # prato giratório
    pcx, pcy = (x0 + 50 * s + wx1 - 20 * s) / 2, y0 + h - 95 * s
    d.ellipse([pcx - 150 * s, pcy - 28 * s, pcx + 150 * s, pcy + 28 * s], fill=(200, 210, 225))
    if on:
        a = t * 2.2
        mx, my = pcx + 110 * s * math.cos(a), pcy + 20 * s * math.sin(a)
        d.ellipse([mx - 26 * s, my - 34 * s, mx + 26 * s, my + 6 * s], fill=(255, 140, 60))
    # painel
    px = wx1 + 24 * s
    d.rounded_rectangle([px, y0 + 40 * s, x0 + w - 30 * s, y0 + 110 * s], int(12 * s), fill=(15, 25, 20))
    d.text(((px + x0 + w - 30 * s) / 2, y0 + 75 * s), display, font=font(FONT_BLACK, max(10, int(44 * s))),
           fill=(80, 255, 140), anchor="mm")
    for i in range(3):
        for j in range(2):
            bx = px + 25 * s + j * 85 * s
            by = y0 + 150 * s + i * 60 * s
            d.rounded_rectangle([bx, by, bx + 65 * s, by + 40 * s], int(10 * s), fill=(170, 180, 195))


def draw_molecule(d, cx, cy, ang, heat):
    o_col = lerp_color((220, 60, 60), (255, 170, 40), heat)
    for side in (-1, 1):
        a = ang + side * math.radians(52)
        hx, hy = cx + 64 * math.cos(a), cy + 64 * math.sin(a)
        d.line([(cx, cy), (hx, hy)], fill=(230, 230, 240), width=10)
        d.ellipse([hx - 28, hy - 28, hx + 28, hy + 28], fill=(245, 248, 255))
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=o_col)


def draw_person(d, cx, ground, height):
    head = height * 0.13
    d.ellipse([cx - head / 2, ground - height, cx + head / 2, ground - height + head], fill=(30, 40, 60))
    d.rounded_rectangle([cx - height * 0.13, ground - height + head * 1.1, cx + height * 0.13, ground - height * 0.45],
                        int(height * 0.06), fill=(30, 40, 60))
    for side in (-1, 1):
        d.rounded_rectangle([cx + side * height * 0.07 - 22, ground - height * 0.47, cx + side * height * 0.07 + 22, ground],
                            18, fill=(30, 40, 60))


class Microondas(Video):
    OUT = "microondas"
    SENTENCES = [
        ("Em 1945, um engenheiro americano percebeu uma coisa estranha.", "historia"),
        ("A barra de chocolate no bolso dele... tinha derretido.", "historia"),
        ("Ele trabalhava perto de um magnetron, a peça que gerava as ondas dos radares.", "magnetron"),
        ("Curioso, ele testou com milho de pipoca.", "pipoca"),
        ("E as pipocas começaram a estourar.", "pipoca"),
        ("Assim nasceu o micro-ondas.", "titulo"),
        ("Mas como ele esquenta?", "titulo"),
        ("As ondas mudam de direção bilhões de vezes por segundo.", "ondas"),
        ("E as moléculas de água da comida tentam acompanhar, girando sem parar.", "ondas"),
        ("Essa agitação vira calor.", "ondas"),
        ("Por isso um prato vazio quase não esquenta: ele tem pouca água.", "prato"),
        ("E o primeiro micro-ondas tinha quase dois metros de altura e pesava mais de 300 quilos.", "gigante"),
        ("Você usa o seu todo dia? Comenta aí.", "fim"),
    ]
    HIGHLIGHT = {
        "1945": YELLOW, "estranha": YELLOW, "chocolate": ORANGE, "derretido": ORANGE, "magnetron": SKY,
        "radares": SKY, "pipoca": YELLOW, "estourar": YELLOW, "micro-ondas": SKY, "esquenta": RED,
        "bilhões": YELLOW, "água": SKY, "girando": YELLOW, "calor": RED, "vazio": SKY, "pouca": SKY,
        "dois": YELLOW, "metros": YELLOW, "300": RED, "quilos": RED, "comenta": YELLOW,
    }

    def make_stickers(self, s, e):
        self.s, self.e = s, e

        def word(i, w):
            """Momento estimado em que a palavra w é dita na frase i."""
            txt = self.SENTENCES[i][0]
            return s(i) + (e(i) - s(i)) * txt.index(w) / len(txt)

        kg = word(11, "300")
        self.impacts = [word(1, "derretido"), s(4) + 0.3, kg]
        # pipocas estourando
        rng = random.Random(11)
        self.pops = sorted(s(4) + 0.2 + rng.uniform(0, 1.8) for _ in range(14))
        self.extra_sfx = [(p, "pop") for p in self.pops] + [(s(12) + 0.4, "ding")]
        return [
            (s(0) + 0.2, e(0) + 0.3, "1945", YELLOW, (540, 330), -6, 80),
            (word(1, "derretido"), e(1) + 0.2, "DERRETEU!", ORANGE, (760, 1180), 8),
            (s(2) + 0.6, e(2), "MAGNETRON", SKY, (300, 1190), -6),
            (s(4) + 0.3, e(4), "POC! POC!", YELLOW, (780, 420), 9),
            (s(5) + 0.2, e(5) + 0.2, "MICRO-ONDAS", SKY, (540, 400), -5, 76),
            (s(6) + 0.1, e(6) + 0.2, "COMO?", RED, (800, 1170), 10),
            (s(7) + 0.4, e(7), "2,45 GHz", YELLOW, (800, 330), 7),
            (s(8) + 0.4, e(8), "ÁGUA", SKY, (250, 1230), -8),
            (s(9) + 0.1, e(9) + 0.2, "CALOR!", RED, (780, 1230), 8, 72),
            (s(10) + 0.4, e(10), "POUCA ÁGUA", SKY, (540, 1260), -5),
            (s(11) + 0.4, e(11), "1947", YELLOW, (820, 330), 8),
            (kg, e(11) + 0.2, "+300 KG", RED, (720, 1290), -7, 72),
            (s(12) + 0.6, self.dur, "COMENTA AÍ!", YELLOW, (540, 1250), -6),
        ]

    def bg_at(self, t):
        sc = self.scene_at(t)
        if sc in OLD_SCENES:
            return BG_OLD
        k = ease_out((t - self.scene_start["titulo"]) / 0.4)
        return BG_NEW if k >= 1 else Image.blend(BG_OLD, BG_NEW, k)

    def draw_scene(self, img, d, t, sc, st):
        s, e = self.s, self.e
        if sc == "historia":
            melt = ease_out((t - (s(1) + 0.3)) / 2.0)
            draw_chocolate(d, 540, 820, melt, t)
            # vapor de calor
            if melt > 0:
                for i in range(4):
                    p = (t * 0.6 + i / 4) % 1
                    x = 420 + i * 80
                    pts = [(x + 12 * math.sin(y / 30 + t * 4), y) for y in range(int(680 - p * 200), int(720 - p * 200), 4)]
                    d.line(pts, fill=lerp_color((48, 30, 18), (255, 170, 80), 1 - p), width=8)
        elif sc == "magnetron":
            draw_magnetron(d, 270, 820, t)
            draw_chocolate(d, 790, 820, 1.0, t)
        elif sc == "pipoca":
            draw_magnetron(d, 540, 520, t, wave_dir=(0, 1), reach=420)
            rng = random.Random(3)
            for i, p in enumerate(self.pops):
                bx = 300 + (i % 7) * 80 + rng.uniform(-10, 10)
                by = 1080 + (i // 7) * 50
                if t < p:
                    jig = 3 * math.sin(t * 40 + i) if t > s(4) else 0
                    d.ellipse([bx - 20 + jig, by - 26, bx + 20 + jig, by + 26], fill=(240, 190, 40))
                else:
                    tau = t - p
                    vy = rng.uniform(700, 1000)
                    vx = rng.uniform(-200, 200)
                    y = by - vy * tau + 1500 * tau * tau
                    y = min(y, by)
                    x = bx + vx * min(tau, 0.65)
                    sc_ = min(1.0, tau / 0.1)
                    for dx, dy, r in ((0, 0, 30), (22, -14, 24), (-22, -12, 24), (0, -28, 22), (16, 14, 20)):
                        rr = r * sc_
                        d.ellipse([x + dx * sc_ - rr, y + dy * sc_ - rr, x + dx * sc_ + rr, y + dy * sc_ + rr],
                                  fill=(255, 250, 235))
            d.rounded_rectangle([230, 1110, 850, 1160], 24, fill=(70, 70, 80))
        elif sc == "titulo":
            p = back_out(st / 0.6)
            draw_microwave(d, 540, 1900 - p * 1080, 1.25, t, on=True)
            if t >= s(6):
                label(d, 540, 500, "?", RED, 180)
        elif sc == "ondas":
            # onda viajando
            amp = 110
            freq = 2 * math.pi / 360
            speed = 9 + 4 * ease_out((t - s(7)) / 2)
            pts = [(x, 470 + amp * math.sin(freq * x - t * speed)) for x in range(-10, W + 11, 8)]
            d.line(pts, fill=YELLOW, width=12)
            for x in range(60, W, 180):
                v = math.sin(freq * x - t * speed)
                draw_arrow(d, x, 470, x, 470 + v * 90, lerp_color(SKY, YELLOW, 0.5), 8) if abs(v) > 0.3 else None
            # moléculas de água
            spin = ease_out((t - (s(8) + 0.2)) / 0.6)
            heat = ease_out((t - s(9)) / 1.0)
            for i in range(3):
                for j in range(3):
                    cx, cy = 300 + i * 240, 760 + j * 190
                    ph = (i * 3 + j) * 0.7
                    ang = -math.pi / 2 + ph * 0.3 + spin * 1.2 * math.sin(t * speed * 1.3 + ph * 0.2)
                    jit = heat * 6
                    draw_molecule(d, cx + jit * math.sin(t * 50 + ph), cy + jit * math.cos(t * 47 + ph), ang, heat)
            if heat > 0:
                for k in range(6):
                    p = (t * 0.7 + k / 6) % 1
                    x = 220 + k * 130
                    pts = [(x + 14 * math.sin(y / 30 + t * 5), y) for y in range(int(1200 - p * 500), int(1260 - p * 500), 4)]
                    d.line(pts, fill=lerp_color((20, 60, 120), RED, heat * (1 - p)), width=10)
        elif sc == "prato":
            d.rounded_rectangle([110, 420, 970, 1150], 50, fill=(225, 230, 238))
            d.rounded_rectangle([150, 460, 930, 1110], 36, fill=lerp_color((60, 50, 30), (255, 205, 90), 0.8 + 0.2 * math.sin(t * 5)))
            d.ellipse([200, 960, 880, 1060], fill=(200, 210, 225))
            # prato vazio
            d.ellipse([230, 900, 500, 980], fill=(170, 210, 255), outline=(255, 255, 255), width=6)
            d.ellipse([290, 920, 440, 960], fill=(150, 195, 245))
            # tigela de sopa
            d.chord([600, 840, 860, 1000], 0, 180, fill=(240, 240, 245))
            d.ellipse([600, 890, 860, 950], fill=(255, 120, 40))
            for k in range(3):
                p = (t * 0.8 + k / 3) % 1
                x = 670 + k * 60
                pts = [(x + 10 * math.sin(y / 25 + t * 5), y) for y in range(int(860 - p * 220), int(900 - p * 220), 4)]
                d.line(pts, fill=lerp_color((255, 205, 90), (255, 255, 255), 1 - p), width=8)
            label(d, 365, 560, "PRATO VAZIO", WHITE, 40)
            label(d, 365, 620, "FRIO", SKY, 64)
            label(d, 730, 560, "COMIDA", WHITE, 40)
            label(d, 730, 620, "QUENTE", RED, 64)
        elif sc == "gigante":
            ground = 1220
            d.line([(60, ground), (W - 60, ground)], fill=(150, 180, 220), width=6)
            grow = back_out(st / 0.7)
            hpx = 720 * grow
            d.rounded_rectangle([560, ground - hpx, 880, ground], 24, fill=(160, 170, 185), outline=(230, 235, 245), width=6)
            if grow > 0.5:
                d.rounded_rectangle([600, ground - hpx + 60, 840, ground - hpx + 260], 16, fill=(40, 50, 65))
                for i in range(4):
                    d.ellipse([610 + i * 60, ground - hpx + 300, 650 + i * 60, ground - hpx + 340], fill=(90, 100, 115))
                for i in range(6):
                    y = ground - hpx + 400 + i * 45
                    if y < ground - 30:
                        d.line([(600, y), (840, y)], fill=(130, 140, 155), width=6)
            draw_person(d, 330, ground, 700)
            if grow > 0.9:
                d.line([(930, ground), (930, ground - 720)], fill=YELLOW, width=6)
                d.line([(905, ground - 720), (955, ground - 720)], fill=YELLOW, width=6)
                d.line([(905, ground), (955, ground)], fill=YELLOW, width=6)
                label(d, 900, ground - 770, "~1,8 m", YELLOW, 46)
            # micro-ondas moderno pequeno para comparar
            if t > s(11) + 1.5:
                draw_microwave(d, 330, ground - 780, 0.35, t, on=False, display="")
                label(d, 330, ground - 870, "HOJE", WHITE, 36)
        elif sc == "fim":
            secs = max(0, 3 - int(st))
            draw_microwave(d, 540, 820, 1.25, t, on=secs > 0, display=f"0:0{secs}")


if __name__ == "__main__":
    run(Microondas)
