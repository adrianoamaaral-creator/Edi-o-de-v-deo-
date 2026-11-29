"""Vídeo "Como funciona um disco de vinil".

Uso: python3 render_vinil.py [vinil-narracao.mp3]
"""
import math

from motor import (Video, run, gradient, label, draw_arrow, W, SKY, RED, YELLOW, ORANGE, PINK, WHITE,
                   ease_out, back_out, lerp_color, font)

NOTE_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COPPER = (205, 120, 60)
GROOVE_A = 70


def wave(x):
    """Formato da 'música' gravada no sulco."""
    return 0.6 * math.sin(x * 0.02) + 0.3 * math.sin(x * 0.051 + 1) + 0.12 * math.sin(x * 0.11 + 2)


def draw_record(d, cx, cy, R, t, spiral=None):
    rot = t * 3.5
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(14, 14, 17))
    for k in range(2):  # reflexo girando
        a = math.degrees(rot) + k * 180
        d.pieslice([cx - R, cy - R, cx + R, cy + R], a, a + 28, fill=(48, 48, 56))
    r = R - 8
    while r > R * 0.36:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(30, 30, 36), width=2)
        r -= 13
    lr = R * 0.33
    d.ellipse([cx - lr, cy - lr, cx + lr, cy + lr], fill=(220, 60, 70))
    lx, ly = cx + lr * 0.55 * math.cos(rot), cy + lr * 0.55 * math.sin(rot)
    d.ellipse([lx - lr * 0.12, ly - lr * 0.12, lx + lr * 0.12, ly + lr * 0.12], fill=(255, 220, 120))
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(20, 20, 24))
    if spiral is not None and spiral > 0:
        turns, n = 9, int(900 * spiral)
        pts = []
        for i in range(n + 1):
            u = i / 900
            rr = (R - 15) - ((R - 15) - R * 0.37) * u
            th = u * turns * 2 * math.pi + rot
            pts.append((cx + rr * math.cos(th), cy + rr * math.sin(th)))
        if len(pts) > 1:
            d.line(pts, fill=YELLOW, width=5)


def draw_groove(d, t, cy=820, scroll_speed=420):
    scroll = t * scroll_speed
    d.rectangle([0, cy - 300, W, cy + 300], fill=(26, 26, 32))
    for k in range(-3, 4):  # sulcos vizinhos
        if k == 0:
            continue
        y0 = cy + k * 95
        pts = [(x, y0 + 0.25 * GROOVE_A * wave(x + scroll + k * 70)) for x in range(-10, W + 11, 10)]
        d.line(pts, fill=(12, 12, 16), width=26)
    top = [(x, cy - 55 + GROOVE_A * wave(x + scroll)) for x in range(-10, W + 11, 8)]
    bot = [(x, cy + 55 + GROOVE_A * wave(x + scroll)) for x in range(W + 10, -11, -8)]
    d.polygon(top + bot, fill=(6, 6, 9))
    d.line(top, fill=PINK, width=6)
    d.line(bot, fill=PINK, width=6)
    return scroll


def draw_notes(d, t, x0, y0, spread=400, n=5):
    for k in range(n):
        p = (t * 0.45 + k / n) % 1
        x = x0 + (k - n / 2) * spread / n + 30 * math.sin(t * 2 + k)
        y = y0 - p * 420
        col = lerp_color((20, 10, 30), [YELLOW, PINK, SKY][k % 3], 1 - p)
        d.text((x, y), "♪" if k % 2 else "♫", font=font(NOTE_FONT, 80), fill=col, anchor="mm")


def draw_speaker(d, cx, cy, s, pulse):
    d.rounded_rectangle([cx - 130 * s, cy - 200 * s, cx + 130 * s, cy + 200 * s], int(26 * s), fill=(40, 34, 50),
                        outline=(120, 110, 140), width=5)
    d.ellipse([cx - 40 * s, cy - 170 * s, cx + 40 * s, cy - 90 * s], fill=(20, 18, 26))
    r = (95 + 10 * pulse) * s
    d.ellipse([cx - r, cy + 40 * s - r, cx + r, cy + 40 * s + r], fill=(20, 18, 26), outline=(150, 140, 170), width=5)
    r2 = 35 * s
    d.ellipse([cx - r2, cy + 40 * s - r2, cx + r2, cy + 40 * s + r2], fill=(90, 80, 110))


class Vinil(Video):
    OUT = "vinil"
    SENTENCES = [
        ("Esse disco não tem chip, nem memória, nem arquivo.", "disco"),
        ("E mesmo assim... guarda uma música inteira.", "disco"),
        ("Cada lado do vinil tem um único sulco: uma espiral com centenas de metros.", "espiral"),
        ("E se você der zoom nesse sulco... vai ver o formato do próprio som.", "zoom"),
        ("As paredes dele têm ondinhas microscópicas, gravadas igual à vibração da música.", "zoom"),
        ("Quando o disco gira, a agulha, que tem uma ponta de diamante, passa por essas ondinhas e vibra.", "agulha"),
        ("Essa vibração mexe um pequeno ímã perto de bobinas de fio.", "ima"),
        ("E isso gera uma corrente elétrica bem fraquinha, com o mesmo formato do som.", "ima"),
        ("O amplificador aumenta essa corrente... e a caixa de som transforma de volta em música.", "som"),
        ("E o som estéreo? Cada parede do sulco guarda um lado: uma é o som da esquerda, a outra é o da direita.", "estereo"),
        ("Você ainda tem algum disco de vinil em casa? Comenta aí.", "fim"),
    ]
    HIGHLIGHT = {
        "chip": RED, "memória": RED, "arquivo": RED, "música": YELLOW, "inteira": YELLOW, "único": YELLOW,
        "sulco": PINK, "espiral": YELLOW, "centenas": YELLOW, "zoom": SKY, "som": PINK, "ondinhas": PINK,
        "microscópicas": SKY, "agulha": SKY, "diamante": SKY, "vibra": YELLOW, "ímã": RED, "bobinas": ORANGE,
        "corrente": YELLOW, "elétrica": YELLOW, "amplificador": ORANGE, "aumenta": ORANGE, "estéreo": PINK,
        "esquerda": SKY, "direita": PINK, "vinil": YELLOW, "comenta": YELLOW,
    }
    BG = gradient((34, 12, 52), (8, 4, 18))

    def make_stickers(self, s, e):
        w = self.word
        self.impacts = [s(0) + 0.3]
        self.extra_sfx = [(s(3) + 0.2, "whoosh")]
        return [
            (s(0) + 0.3, e(0) + 0.2, "SEM CHIP", RED, (800, 330), 8),
            (s(1) + 0.3, e(1) + 0.2, "MÚSICA INTEIRA", YELLOW, (540, 1290), -5),
            (s(2) + 0.5, e(2), "1 SULCO SÓ", YELLOW, (800, 330), 8),
            (s(3) + 0.3, e(3), "ZOOM", SKY, (250, 450), -8, 72),
            (s(4) + 0.3, e(4), "FORMATO DO SOM", PINK, (540, 1240), -5),
            (w(5, "diamante"), e(5), "DIAMANTE", SKY, (790, 1240), 7),
            (w(6, "ímã"), e(6), "ÍMÃ", RED, (540, 470), -6, 72),
            (s(7) + 0.3, e(7), "ELETRICIDADE", YELLOW, (540, 1300), 5),
            (w(8, "aumenta"), e(8), "AMPLIFICA!", ORANGE, (300, 520), -8),
            (s(9) + 0.2, e(9), "ESTÉREO", PINK, (540, 1230), -5, 72),
            (s(10) + 0.5, self.dur, "COMENTA AÍ!", YELLOW, (540, 1290), -6),
        ]

    def draw_scene(self, img, d, t, sc, st):
        s, e = (lambda i: self.times[i][0]), (lambda i: self.times[i][1])
        if sc == "disco":
            p = back_out(st / 0.8)
            draw_record(d, 540, 820, 420 * p, t)
        elif sc == "espiral":
            prog = ease_out((t - (s(2) + 0.3)) / max(0.5, e(2) - s(2) - 0.5))
            draw_record(d, 540, 820, 420, t, spiral=prog)
        elif sc == "zoom":
            z = ease_out(st / 0.5)
            if z < 1:
                f = 1 + 4 * z  # zoom mirando os sulcos, não o rótulo
                draw_record(d, 540 - 0.7 * 420 * (f - 1), 820, 420 * f, t)
            else:
                draw_groove(d, t)
                if t > s(4):
                    label(d, 540, 1060, "ONDINHAS = MÚSICA", PINK, 44)
        elif sc == "agulha":
            scroll = draw_groove(d, t)
            tip_y = 820 + GROOVE_A * wave(540 + scroll)
            d.rounded_rectangle([400, 290, 680, 430], 24, fill=(60, 60, 72), outline=(170, 170, 190), width=5)
            label(d, 540, 360, "CÁPSULA", WHITE, 38)
            d.line([(540, 430), (540, tip_y - 30)], fill=(200, 200, 215), width=12)
            d.polygon([(540, tip_y + 14), (518, tip_y - 30), (562, tip_y - 30)], fill=(170, 240, 255))
            # rastro da vibração
            pts = [(540 - k * 4, 820 + GROOVE_A * wave(540 - k * 4 + scroll)) for k in range(0, 100)]
            d.line(pts, fill=(170, 240, 255), width=4)
        elif sc == "ima":
            off = 70 * math.sin(t * 9)
            for cx in (300, 780):
                d.rounded_rectangle([cx - 90, 650, cx + 90, 880], 22, fill=(70, 45, 30))
                for k in range(9):
                    y = 665 + k * 24
                    d.line([(cx - 85, y), (cx + 85, y)], fill=COPPER, width=12)
                label(d, cx, 615, "BOBINA", ORANGE, 38)
            mx = 540 + off
            d.rounded_rectangle([mx - 110, 730, mx, 800], 12, fill=RED)
            d.rounded_rectangle([mx, 730, mx + 110, 800], 12, fill=(70, 130, 255))
            d.text((mx - 55, 765), "N", font=font(NOTE_FONT, 44), fill=WHITE, anchor="mm")
            d.text((mx + 55, 765), "S", font=font(NOTE_FONT, 44), fill=WHITE, anchor="mm")
            draw_arrow(d, 540, 640, 540 + 60 * math.copysign(1, math.cos(t * 9)), 640, YELLOW, 10)
            # fio com a corrente
            d.line([(300, 880), (300, 1110), (180, 1110)], fill=COPPER, width=8)
            d.line([(780, 880), (780, 1110), (900, 1110)], fill=COPPER, width=8)
            amp = 22 if t > s(7) else 10
            pts = [(x, 1110 + amp * wave(x * 2 - t * 900)) for x in range(320, 761, 6)]
            d.line(pts, fill=YELLOW, width=6)
        elif sc == "som":
            d.rounded_rectangle([150, 700, 470, 940], 26, fill=(50, 50, 62), outline=(170, 170, 190), width=5)
            label(d, 310, 790, "AMP", ORANGE, 64)
            for k in range(4):
                d.ellipse([195 + k * 70, 860, 235 + k * 70, 900], fill=(110, 110, 125))
            small = [(x, 820 + 12 * wave(x * 2 - t * 900)) for x in range(-10, 150, 6)]
            d.line(small, fill=YELLOW, width=5)
            big = [(x, 820 + 70 * wave(x * 2 - t * 900)) for x in range(470, 650, 6)]
            d.line(big, fill=ORANGE, width=9)
            pulse = math.sin(t * 18)
            draw_speaker(d, 790, 820, 1.15, pulse)
            for k in range(3):
                p = (t * 0.9 + k / 3) % 1
                r = 200 + p * 260
                d.arc([790 - r, 860 - r, 790 + r, 860 + r], 290, 340, fill=lerp_color((20, 8, 30), PINK, 1 - p), width=10)
            draw_notes(d, t, 790, 520, 360, 4)
        elif sc == "estereo":
            ox, oy = 540, 980
            # corte do sulco em V
            d.polygon([(220, 560), (ox, oy), (860, 560), (860, 520), (220, 520)], fill=(26, 26, 32))
            d.polygon([(250, 560), (ox, oy - 20), (830, 560)], fill=(6, 6, 9))
            d.line([(250, 560), (ox, oy - 20)], fill=SKY, width=14)
            d.line([(830, 560), (ox, oy - 20)], fill=PINK, width=14)
            label(d, 300, 720, "ESQUERDA", SKY, 46)
            label(d, 780, 720, "DIREITA", PINK, 46)
            a1, a2 = math.sin(t * 7), math.sin(t * 5.3 + 1)
            tx = ox + 30 * a2 - 30 * a1
            ty = oy - 140 - 30 * a1 - 30 * a2
            d.line([(ox, 440), (tx, ty - 40)], fill=(200, 200, 215), width=12)
            d.polygon([(tx, ty + 30), (tx - 30, ty - 40), (tx + 30, ty - 40)], fill=(170, 240, 255))
            draw_speaker(d, 220, 1200, 0.55, a1)
            draw_speaker(d, 860, 1200, 0.55, a2)
        elif sc == "fim":
            d.rounded_rectangle([110, 520, 970, 1180], 40, fill=(70, 44, 30), outline=(140, 95, 65), width=8)
            d.ellipse([170, 560, 790, 1180], fill=(40, 40, 46))
            draw_record(d, 480, 870, 290, t)
            d.ellipse([835, 590, 915, 670], fill=(170, 170, 185))
            d.line([(875, 630), (870, 980), (700, 1060)], fill=(200, 200, 215), width=14)
            d.rounded_rectangle([660, 1035, 730, 1095], 12, fill=(60, 60, 72))
            draw_notes(d, t, 480, 560, 500, 5)


if __name__ == "__main__":
    run(Vinil)
