"""Vídeo "Como funciona o radar".

Uso: python3 render_radar.py [radar-narracao.mp3]
"""
import math
import random

from PIL import Image, ImageDraw

from motor import (Video, run, gradient, label, draw_arrow, W, H, SKY, RED, GREEN, YELLOW, ORANGE, WHITE,
                   ease_out, back_out, lerp_color, font, FONT_BLACK)
from render_aviao import draw_plane, draw_clouds
from render_microondas import draw_magnetron, draw_microwave

RGREEN = (70, 255, 150)
DISH = (210, 1090)
PLANE = (820, 520)


def make_bg():
    bg = gradient((4, 18, 30), (2, 6, 12))
    d = ImageDraw.Draw(bg)
    rng = random.Random(9)
    for _ in range(120):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H * 0.75), rng.uniform(1, 3.2)
        c = int(rng.uniform(90, 200))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(c, c, c + 30))
    return bg


def plane_sprite(scale, flip=False):
    im = Image.new("RGBA", (int(760 * scale), int(420 * scale)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    draw_plane(d, im.width / 2, im.height / 2, scale)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


PLANE_SMALL = plane_sprite(0.55)
PLANE_LEFT = plane_sprite(0.55, flip=True)


def paste_center(img, sprite, cx, cy):
    img.paste(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)), sprite)


def draw_dish(d, cx, cy, aim):
    """Antena parabólica apontando para o ângulo aim (radianos)."""
    d.polygon([(cx - 70, cy + 90), (cx + 70, cy + 90), (cx + 20, cy), (cx - 20, cy)], fill=(120, 130, 145))
    pts = []
    for k in range(-10, 11):
        u = k / 10
        px, py = -40 * u * u, 110 * u
        c, s = math.cos(aim), math.sin(aim)
        pts.append((cx + px * c - py * s, cy + px * s + py * c))
    d.line(pts, fill=(225, 232, 245), width=18)
    fx, fy = cx + 70 * math.cos(aim), cy + 70 * math.sin(aim)
    d.line([(cx, cy), (fx, fy)], fill=(200, 205, 215), width=8)
    d.ellipse([fx - 12, fy - 12, fx + 12, fy + 12], fill=RED)


def pulse_arcs(d, ox, oy, ang, r, col, spread=14, n=3, gap=26, width=10):
    for k in range(n):
        rr = r - k * gap
        if rr <= 10:
            continue
        a = math.degrees(ang)
        d.arc([ox - rr, oy - rr, ox + rr, oy + rr], a - spread, a + spread, fill=col, width=width)


def draw_ppi(d, t, cx=540, cy=820, R=390, blips=None, plane_label=False):
    d.ellipse([cx - R - 14, cy - R - 14, cx + R + 14, cy + R + 14], fill=(40, 50, 55))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(0, 28, 14))
    sweep = t * 2.2
    for k in range(18):  # rastro da varredura
        a1 = math.degrees(sweep) - (k + 1) * 3
        d.pieslice([cx - R, cy - R, cx + R, cy + R], a1, a1 + 3.2,
                   fill=lerp_color((0, 28, 14), (20, 140, 70), (1 - k / 18) ** 2))
    for f in (0.33, 0.66, 1.0):
        r = R * f
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(20, 120, 60), width=3)
    d.line([(cx - R, cy), (cx + R, cy)], fill=(20, 120, 60), width=3)
    d.line([(cx, cy - R), (cx, cy + R)], fill=(20, 120, 60), width=3)
    for ang, rf, size in (blips or []):
        dt = ((sweep - ang) % (2 * math.pi)) / 2.2
        b = math.exp(-dt * 0.9)
        x, y = cx + R * rf * math.cos(ang), cy + R * rf * math.sin(ang)
        s = size * (0.7 + 0.5 * b)
        d.ellipse([x - s, y - s, x + s, y + s], fill=lerp_color((0, 28, 14), RGREEN, b))
        if plane_label and size > 14:
            label(d, x + 90, y - 40, "AVIÃO", RGREEN, 36)
    d.line([(cx, cy), (cx + R * math.cos(sweep), cy + R * math.sin(sweep))], fill=RGREEN, width=6)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=RGREEN)


BLIPS = [(-0.9, 0.7, 18), (2.1, 0.45, 10), (0.6, 0.85, 10), (3.6, 0.6, 10)]


def draw_car(d, cx, cy):
    d.rounded_rectangle([cx - 170, cy - 40, cx + 170, cy + 50], 30, fill=(230, 60, 60))
    d.polygon([(cx - 100, cy - 40), (cx - 60, cy - 105), (cx + 70, cy - 105), (cx + 115, cy - 40)], fill=(200, 45, 45))
    d.polygon([(cx - 80, cy - 45), (cx - 50, cy - 95), (cx, cy - 95), (cx, cy - 45)], fill=(150, 210, 255))
    d.polygon([(cx + 10, cy - 45), (cx + 10, cy - 95), (cx + 62, cy - 95), (cx + 98, cy - 45)], fill=(150, 210, 255))
    for wx in (cx - 100, cx + 100):
        d.ellipse([wx - 42, cy + 10, wx + 42, cy + 94], fill=(25, 25, 30))
        d.ellipse([wx - 18, cy + 34, wx + 18, cy + 70], fill=(160, 160, 170))
    d.ellipse([cx + 150, cy - 20, cx + 172, cy + 4], fill=(255, 230, 120))


class Radar(Video):
    OUT = "radar"
    SENTENCES = [
        ("Como um avião é visto a centenas de quilômetros, à noite, no meio das nuvens?", "noite"),
        ("A resposta é o radar.", "noite"),
        ("Ele funciona como um grito num lugar vazio... só que com ondas de rádio.", "grito"),
        ("A antena dispara um pulso de onda, que viaja na velocidade da luz.", "pulso"),
        ("Quando bate em um avião, uma parte volta: é o eco.", "pulso"),
        ("O radar mede quanto tempo o eco demorou pra voltar e calcula a distância.", "tempo"),
        ("Se o avião estiver a 150 quilômetros, o eco volta em só um milésimo de segundo.", "tempo"),
        ("E como a antena fica girando, ele também descobre a direção.", "tela"),
        ("É assim que aparece aquele pontinho na tela.", "tela"),
        ("E tem mais: se o avião está chegando, a onda volta mais apertadinha, e o radar descobre até a velocidade.", "doppler"),
        ("É o mesmo truque da pistola de radar que a polícia usa nos carros.", "transito"),
        ("E o magnetron, aquela peça do micro-ondas, foi aperfeiçoado justamente para os radares da Segunda Guerra.", "magnetron"),
        ("Você já levou multa por excesso de velocidade? Comenta aí.", "fim"),
    ]
    HIGHLIGHT = {
        "centenas": YELLOW, "noite": SKY, "nuvens": SKY, "radar": GREEN, "grito": YELLOW, "rádio": GREEN,
        "pulso": GREEN, "luz": YELLOW, "avião": SKY, "eco": ORANGE, "tempo": YELLOW, "distância": YELLOW,
        "150": YELLOW, "milésimo": RED, "girando": GREEN, "direção": GREEN, "pontinho": GREEN,
        "apertadinha": ORANGE, "velocidade": RED, "pistola": RED, "polícia": SKY, "magnetron": ORANGE,
        "micro-ondas": SKY, "guerra": RED, "multa": RED, "comenta": YELLOW,
    }
    BG = make_bg()
    ACCENT = SKY

    def make_stickers(self, s, e):
        w = self.word
        self.impacts = [w(4, "eco"), w(6, "milésimo")]
        self.extra_sfx = [(s(12) + 0.4, "ding")]
        return [
            (s(0) + 0.6, e(0) + 0.2, "?!", RED, (800, 380), 10, 80),
            (w(1, "radar"), e(1) + 0.2, "RADAR", GREEN, (540, 1270), -5, 80),
            (w(2, "ondas"), e(2), "ONDAS DE RÁDIO", GREEN, (540, 1270), -4),
            (w(3, "velocidade"), e(3), "300 MIL KM/S", YELLOW, (760, 330), 7),
            (w(4, "eco"), e(4) + 0.2, "ECO!", ORANGE, (760, 330), -8, 80),
            (w(6, "milésimo"), e(6) + 0.2, "0,001 s", RED, (760, 1270), 6, 72),
            (w(7, "direção"), e(7), "DIREÇÃO", GREEN, (800, 330), 8),
            (w(9, "velocidade"), e(9) + 0.2, "VELOCIDADE!", RED, (540, 1270), -5),
            (w(10, "pistola"), e(10), "PISTOLA DE RADAR", RED, (540, 400), -5),
            (w(11, "Segunda"), e(11) + 0.2, "2ª GUERRA", RED, (540, 1290), 6),
            (s(12) + 0.6, self.dur, "COMENTA AÍ!", YELLOW, (540, 1290), -6),
        ]

    def draw_scene(self, img, d, t, sc, st):
        s, e = (lambda i: self.times[i][0]), (lambda i: self.times[i][1])
        if sc == "noite":
            x = 300 + st * 60
            paste_center(img, PLANE_SMALL, x, 760)
            if int(t * 3) % 2 == 0:
                d.ellipse([x + 155, 740, x + 175, 760], fill=RED)
            draw_clouds(d, t, 0.8)
        elif sc == "grito":
            # megafone e montanha
            d.polygon([(150, 780), (260, 730), (260, 910), (150, 860)], fill=(230, 200, 80))
            d.rounded_rectangle([110, 770, 160, 870], 12, fill=(200, 170, 60))
            d.polygon([(760, 1180), (900, 560), (1080, 520), (1080, 1180)], fill=(70, 80, 95))
            d.polygon([(860, 740), (900, 560), (960, 548), (930, 700)], fill=(110, 120, 135))
            period = 2.0
            p = (st % period) / period
            if p < 0.5:
                pulse_arcs(d, 260, 820, 0, 40 + p * 2 * 520, GREEN, spread=22)
            else:
                q = (p - 0.5) * 2
                pulse_arcs(d, 800, 820, math.pi, 40 + q * 520, lerp_color((10, 30, 40), ORANGE, 1 - q * 0.6), spread=22)
                label(d, 640, 640, "ECO", ORANGE, 56)
        elif sc in ("pulso", "tempo"):
            d.rectangle([0, 1180, W, H], fill=(10, 24, 20))
            ang = math.atan2(PLANE[1] - DISH[1], PLANE[0] - DISH[0])
            draw_dish(d, DISH[0], DISH[1], ang)
            paste_center(img, PLANE_SMALL, PLANE[0], PLANE[1])
            dist = math.dist(DISH, PLANE)
            period, travel = 2.4, 0.8
            tau = st % period
            if tau < travel:
                pulse_arcs(d, DISH[0], DISH[1], ang, 60 + (dist - 60) * tau / travel, GREEN)
            elif tau < 2 * travel:
                q = (tau - travel) / travel
                pulse_arcs(d, PLANE[0], PLANE[1], ang + math.pi, 40 + (dist - 60) * q, ORANGE, n=2)
                if q < 0.25:
                    r = 120 * (1 - q * 4)
                    d.ellipse([PLANE[0] - r, PLANE[1] - r, PLANE[0] + r, PLANE[1] + r], outline=ORANGE, width=8)
            if sc == "tempo":
                for k in range(0, int(dist), 40):  # linha tracejada da distância
                    f0, f1 = k / dist, min(1, (k + 20) / dist)
                    d.line([(DISH[0] + (PLANE[0] - DISH[0]) * f0 + 40, DISH[1] + (PLANE[1] - DISH[1]) * f0 + 40),
                            (DISH[0] + (PLANE[0] - DISH[0]) * f1 + 40, DISH[1] + (PLANE[1] - DISH[1]) * f1 + 40)],
                           fill=YELLOW, width=6)
                label(d, 600, 900, "150 km", YELLOW, 56)
                val = min(1.0, tau / (2 * travel)) * 0.001
                d.rounded_rectangle([90, 300, 470, 420], 24, fill=(10, 20, 16), outline=RGREEN, width=5)
                d.text((280, 360), f"{val:.4f} s".replace(".", ","), font=font(FONT_BLACK, 64), fill=RGREEN, anchor="mm")
        elif sc == "tela":
            draw_ppi(d, t, blips=BLIPS, plane_label=t >= s(8))
        elif sc == "doppler":
            ox, oy = 190, 820
            draw_dish(d, ox, oy, 0)
            px = 900 - 120 * ease_out(st / 4)
            paste_center(img, PLANE_LEFT, px + 60, 820)
            go = [(x, 760 + 30 * math.sin((x - t * 500) * 2 * math.pi / 110)) for x in range(270, int(px - 140), 5)]
            back = [(x, 890 + 30 * math.sin((x + t * 500) * 2 * math.pi / 62)) for x in range(270, int(px - 140), 5)]
            if len(go) > 1:
                d.line(go, fill=GREEN, width=7)
                d.line(back, fill=ORANGE, width=7)
            label(d, 450, 690, "VAI", GREEN, 44)
            label(d, 450, 970, "VOLTA APERTADINHA", ORANGE, 44)
            draw_arrow(d, px + 200, 1060, px - 20, 1060, SKY, 14)
            label(d, px + 90, 1120, "CHEGANDO", SKY, 38)
        elif sc == "transito":
            d.rectangle([0, 920, W, 1220], fill=(45, 48, 55))
            off = (t * 900) % 160
            for x in range(-160, W + 160, 160):
                d.rectangle([x + off, 1065, x + off + 90, 1080], fill=(240, 220, 120))
            draw_car(d, 600, 1010)
            # pistola de radar
            gx, gy = 170, 640
            d.rounded_rectangle([gx - 90, gy - 50, gx + 120, gy + 40], 18, fill=(40, 42, 50), outline=(150, 150, 160), width=4)
            d.polygon([(gx - 40, gy + 40), (gx + 10, gy + 40), (gx - 10, gy + 150), (gx - 60, gy + 150)], fill=(40, 42, 50))
            d.rounded_rectangle([gx - 70, gy - 36, gx + 40, gy + 26], 8, fill=(10, 20, 10))
            spd = int(min(1, st / 1.5) * 112)
            d.text((gx - 15, gy - 5), str(spd), font=font(FONT_BLACK, 44), fill=RED if spd > 80 else RGREEN, anchor="mm")
            label(d, gx + 30, gy - 95, "KM/H", WHITE, 36)
            ang = math.atan2(1010 - gy, 600 - gx)
            p = (st % 1.0)
            pulse_arcs(d, gx + 120, gy, ang, 30 + p * 380, GREEN, spread=18)
        elif sc == "magnetron":
            draw_microwave(d, 280, 560, 0.6, t, on=True)
            label(d, 280, 430, "MICRO-ONDAS", SKY, 38)
            draw_dish(d, 820, 560, -math.pi / 4)
            label(d, 820, 410, "RADAR", GREEN, 44)
            draw_magnetron(d, 540, 980, t, waves=False)
            label(d, 540, 1170, "MAGNETRON", ORANGE, 52)
            k = ease_out(st / 0.8)
            draw_arrow(d, 470, 860, 470 - 140 * k, 720 - 0 * k, ORANGE, 12)
            draw_arrow(d, 610, 860, 610 + 140 * k, 720, ORANGE, 12)
        elif sc == "fim":
            more = BLIPS + [(1.3, 0.3, 10), (4.4, 0.8, 12), (5.4, 0.5, 10)]
            draw_ppi(d, t, blips=more)


if __name__ == "__main__":
    run(Radar)
