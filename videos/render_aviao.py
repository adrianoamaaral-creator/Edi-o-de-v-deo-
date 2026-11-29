"""Vídeo animado "Como um avião voa".

Uso:
  python3 render_aviao.py                 -> prévia sem voz (tempos estimados)
  python3 render_aviao.py narracao.mp3    -> vídeo final sincronizado com a narração

A sincronia é automática: as N-1 pausas mais longas do áudio viram as divisões entre as N frases.
Gera aviao-animado.mp4 e aviao-animado-sem-musica.mp4 (ou aviao-previa.mp4 sem áudio de voz).
"""
import math
import os
import random
import re
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

from render_geladeira import W, H, FPS, FONT_BLACK, WHITE, font, ease_out, lerp_color
from render_geladeira_animado import (back_out, sticker_image, tone, whoosh, add, make_music, SR,
                                      YELLOW, ORANGE)

HERE = os.path.dirname(os.path.abspath(__file__))
SKY = (80, 190, 255)
RED = (255, 80, 70)
GREEN = (60, 220, 120)
PINK = (255, 110, 200)

SENTENCES = [
    ("Um avião pode pesar mais de 400 toneladas.", "intro"),
    ("E mesmo assim... ele fica no ar.", "intro"),
    ("Como?", "intro"),
    ("O segredo está na asa.", "asa"),
    ("Ela é levemente inclinada, e empurra o ar para baixo.", "asa"),
    ("E, pela terceira lei de Newton, se a asa empurra o ar para baixo... o ar empurra a asa para cima.", "newton"),
    ("Ao mesmo tempo, o ar passa mais rápido por cima da asa.", "pressao"),
    ("E ali, a pressão fica menor do que embaixo.", "pressao"),
    ("Essa diferença de pressão é o que segura o avião no céu.", "pressao"),
    ("E aquela história de que o ar de cima precisa chegar junto com o de baixo?", "mito"),
    ("É mito.", "mito"),
    ("Ele chega até antes.", "mito"),
    ("Você tem medo de avião? Comenta aí.", "fim"),
]

HIGHLIGHT = {
    "400": YELLOW, "toneladas": YELLOW, "ar.": SKY, "como?": YELLOW, "asa": SKY, "asa.": SKY,
    "inclinada,": YELLOW, "baixo.": SKY, "baixo...": SKY, "newton,": YELLOW, "cima.": GREEN,
    "rápido": YELLOW, "pressão": RED, "menor": SKY, "céu.": SKY, "mito.": RED, "antes.": GREEN,
    "medo": YELLOW, "comenta": YELLOW,
}


# ---------- Tempos ----------

def audio_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def timings_from_audio(path):
    dur = audio_duration(path)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-35dB:d=0.12",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    gaps = [(s, e) for s, e in zip(starts, ends) if s > 0.05 and e < dur - 0.05]
    n = len(SENTENCES)
    if len(gaps) < n - 1:
        raise SystemExit(f"Achei só {len(gaps)} pausas no áudio, preciso de {n - 1}. Confira se o texto é o mesmo.")
    lead = [s for s in starts if s <= 0.05]
    first = ends[starts.index(lead[0])] if lead else 0.0
    trail = [s for s, e in zip(starts, ends) if e >= dur - 0.05]
    last = trail[-1] if trail else dur

    # Escolhe as pausas que deixam cada frase com a duração mais próxima da esperada
    # (proporcional ao nº de letras), com um pequeno bônus para pausas mais longas.
    chars = [len(txt) for txt, _ in SENTENCES]
    rate = (last - first) / sum(chars)
    exp = [c * rate for c in chars]
    m = len(gaps)
    INF = float("inf")

    def cost(i, a, b):
        return ((b - a - exp[i]) / exp[i]) ** 2

    # best[i][j]: melhor custo com as frases 0..i terminando na pausa j
    best = [[INF] * m for _ in range(n - 1)]
    prev = [[-1] * m for _ in range(n - 1)]
    for j in range(m):
        best[0][j] = cost(0, first, gaps[j][0]) - 1.5 * (gaps[j][1] - gaps[j][0])
    for i in range(1, n - 1):
        for j in range(i, m):
            for k in range(i - 1, j):
                if best[i - 1][k] == INF:
                    continue
                c = best[i - 1][k] + cost(i, gaps[k][1], gaps[j][0]) - 1.5 * (gaps[j][1] - gaps[j][0])
                if c < best[i][j]:
                    best[i][j], prev[i][j] = c, k
    j = min(range(m), key=lambda j: best[n - 2][j] + cost(n - 1, gaps[j][1], last))
    idx = []
    for i in range(n - 2, -1, -1):
        idx.append(j)
        j = prev[i][j]
    cuts = [gaps[k] for k in reversed(idx)]
    bounds = [first] + [x for c in cuts for x in c] + [last]
    return [(bounds[2 * i], bounds[2 * i + 1]) for i in range(len(SENTENCES))], dur


def timings_estimated():
    t, out = 0.3, []
    for text, _ in SENTENCES:
        d = len(text) / 14.5
        out.append((t, t + d))
        t += d + 0.35
    return out, t + 0.3


def build_chunks(times):
    chunks = []
    for (a, b), (text, _) in zip(times, SENTENCES):
        words = text.split()
        groups, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) == 3 or w.endswith((",", ".", "...", "?")):
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        total = sum(len(" ".join(g)) for g in groups)
        t = a
        for g in groups:
            d = (b - a) * len(" ".join(g)) / total
            chunks.append((t, t + d, g))
            t += d
    return chunks


# ---------- Geometria da asa ----------

CHORD = 640
WCX, WCY = 540, 860
AOA = math.radians(7)
LE_X = WCX - CHORD / 2
TE_X = WCX + CHORD / 2


def naca(xc, m=0.04, p=0.4, th=0.13):
    yt = 5 * th * (0.2969 * math.sqrt(xc) - 0.1260 * xc - 0.3516 * xc ** 2 + 0.2843 * xc ** 3 - 0.1015 * xc ** 4)
    yc = m / p ** 2 * (2 * p * xc - xc ** 2) if xc < p else m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * xc - xc ** 2)
    return yc + yt, yc - yt


def wing_surface(xc):
    """y (em pixels) das superfícies superior e inferior em x relativo da corda, já com inclinação."""
    up, lo = naca(xc)
    x = LE_X + xc * CHORD
    tilt = (xc - 0.5) * CHORD * math.tan(AOA)
    return x, WCY - up * CHORD + tilt, WCY - lo * CHORD + tilt


WING_POLY = []
for i in range(0, 41):
    xc = (i / 40) ** 1.8
    x, yu, _ = wing_surface(xc)
    WING_POLY.append((x, yu))
for i in range(40, -1, -1):
    xc = (i / 40) ** 1.8
    x, _, yl = wing_surface(xc)
    WING_POLY.append((x, yl))


def surface_offset(x, upper):
    if x <= LE_X or x >= TE_X:
        return 0.0
    _, yu, yl = wing_surface((x - LE_X) / CHORD)
    return (yu if upper else yl) - WCY


def smoothstep(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def stream_y(x, r, downwash):
    upper = r < 0
    infl = math.exp(-(abs(r) - 50) / 170)
    y = WCY + r + infl * surface_offset(x, upper)
    y += downwash * infl * 110 * smoothstep((x - LE_X) / (CHORD * 1.4))
    return y


ROWS = [-330, -230, -150, -85, 95, 165, 245, 340]


def row_speed(r, scene_fast):
    if r < 0:
        return 470 if scene_fast else 380
    return 300 if scene_fast else 340


# ---------- Desenhos ----------

def gradient(top, bot):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp_color(top, bot, y / H))
    return img


BG = gradient((6, 24, 64), (30, 100, 180))

rng = random.Random(3)
CLOUDS = [(rng.uniform(0, W + 400), rng.uniform(200, 1700), rng.uniform(0.5, 1.2), rng.uniform(80, 220))
          for _ in range(9)]


def draw_clouds(d, t, speed):
    for (x0, y, s, sp) in CLOUDS:
        x = (x0 - t * sp * speed) % (W + 500) - 250
        col = lerp_color((30, 80, 150), (200, 225, 250), 0.35 * s)
        for dx, dy, r in ((0, 0, 70), (60, -25, 80), (125, 0, 65), (60, 20, 70)):
            rr = r * s
            d.ellipse([x + dx * s - rr, y + dy * s - rr, x + dx * s + rr, y + dy * s + rr], fill=col)


def draw_plane(d, cx, cy, scale=1.0, tilt=0.0):
    def P(x, y):
        x, y = x * scale, y * scale
        c, s = math.cos(tilt), math.sin(tilt)
        return (cx + x * c - y * s, cy + x * s + y * c)

    body = (235, 240, 250)
    d.polygon([P(-260, -120), P(-200, -120), P(-140, -20), P(-300, -20)], fill=(200, 60, 60))  # leme
    d.polygon([P(-300, -30), P(250, -45), P(320, -10), P(330, 20), P(250, 45), P(-280, 30)], fill=body)
    d.polygon([P(-20, 10), P(70, 10), P(-60, 150), P(-120, 150)], fill=(180, 190, 210))  # asa
    d.rounded_rectangle([P(-40, 50)[0] - 50 * scale, P(-40, 50)[1] - 18 * scale,
                         P(-40, 50)[0] + 50 * scale, P(-40, 50)[1] + 18 * scale], int(16 * scale), fill=(120, 130, 150))
    for i in range(10):
        x, y = P(-200 + i * 40, -12)
        d.ellipse([x - 7 * scale, y - 7 * scale, x + 7 * scale, y + 7 * scale], fill=(40, 80, 140))
    x, y = P(290, -8)
    d.ellipse([x - 16 * scale, y - 12 * scale, x + 16 * scale, y + 12 * scale], fill=(40, 80, 140))


def draw_arrow(d, x0, y0, x1, y1, col, width=22):
    d.line([(x0, y0), (x1, y1)], fill=col, width=width)
    ang = math.atan2(y1 - y0, x1 - x0)
    hl = width * 2.4
    pts = [(x1 + math.cos(ang) * hl * 0.4, y1 + math.sin(ang) * hl * 0.4),
           (x1 + math.cos(ang + 2.5) * hl, y1 + math.sin(ang + 2.5) * hl),
           (x1 + math.cos(ang - 2.5) * hl, y1 + math.sin(ang - 2.5) * hl)]
    d.polygon(pts, fill=col)


def label(d, x, y, text, col, size=40):
    d.text((x, y), text, font=font(FONT_BLACK, size), fill=col, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))


def draw_wing_scene(d, t, scene, scene_t, mito_t0):
    fast = scene in ("pressao", "mito")
    downwash = 1.0 if scene != "asa" else ease_out(scene_t / 1.5)
    if scene == "asa" and scene_t < 1.5:
        downwash *= 0.0 if scene_t < 0.6 else 1.0

    # Zonas de pressão
    if scene == "pressao" or scene == "mito":
        k = ease_out(scene_t / 0.6) if scene == "pressao" else 1.0
        top_col = lerp_color((6, 24, 64), (40, 120, 255), 0.35 * k)
        bot_col = lerp_color((20, 70, 140), (255, 70, 60), 0.35 * k)
        d.rounded_rectangle([LE_X - 40, WCY - 330, TE_X + 40, WCY - 40], 60, fill=top_col)
        d.rounded_rectangle([LE_X - 40, WCY + 50, TE_X + 40, WCY + 330], 60, fill=bot_col)
        if scene == "pressao":
            label(d, WCX + 180, WCY - 290, "PRESSÃO BAIXA", (150, 210, 255), 44)
            label(d, WCX + 180, WCY + 290, "PRESSÃO ALTA", (255, 150, 140), 44)

    # Linhas de corrente + partículas
    for r in ROWS:
        pts = [(x, stream_y(x, r, downwash)) for x in range(-20, W + 21, 20)]
        d.line(pts, fill=(90, 150, 220), width=3)
        sp = row_speed(r, fast)
        for k in range(14):
            x = (k * 95 + t * sp) % (W + 200) - 100
            y = stream_y(x, r, downwash)
            col = (190, 230, 255) if r < 0 else (230, 240, 255)
            if fast and r < 0:
                col = (120, 255, 255)
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=col)

    # Asa
    d.polygon(WING_POLY, fill=(225, 232, 245), outline=(255, 255, 255))
    d.line(WING_POLY + [WING_POLY[0]], fill=(150, 170, 200), width=4)

    # Ar empurrado para baixo atrás da asa
    if scene in ("asa", "newton") and downwash > 0.5:
        for i in range(3):
            prog = (scene_t * 0.9 + i / 3) % 1.0
            x = TE_X + 20 + i * 60
            y0 = WCY + 60 + prog * 160
            col = lerp_color((20, 70, 140), SKY, 1 - prog)
            draw_arrow(d, x, y0, x + 25, y0 + 90, col, 16)
        if scene == "asa" or scene_t > 0.3:
            label(d, WCX + 150, WCY + 360, "AR PRA BAIXO", SKY, 44)

    # Sustentação
    if scene in ("newton", "pressao"):
        grow = ease_out(scene_t / 0.8) if scene == "newton" else 1.0
        pulse = 1 + 0.08 * math.sin(t * 6)
        length = 300 * grow * pulse * (1.25 if scene == "pressao" else 1.0)
        draw_arrow(d, WCX - 40, WCY - 40, WCX - 40, WCY - 40 - length, GREEN, 30)
        if grow > 0.6:
            label(d, WCX - 40, WCY - 120 - length, "SUSTENTAÇÃO", GREEN, 48)

    # Corrida: ar de cima x ar de baixo
    if scene == "mito":
        race = max(0.0, t - mito_t0)
        d.line([(TE_X, WCY - 260), (TE_X, WCY + 260)], fill=(255, 255, 255), width=4)
        for upper, col, sp in ((True, YELLOW, 300), (False, PINK, 205)):
            x = min(TE_X + 40, LE_X - 60 + race * sp)
            r = -85 if upper else 95
            y = stream_y(x, r, 1.0)
            d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=col, outline=(0, 0, 0), width=4)
        label(d, LE_X - 60, WCY - 150, "CIMA", YELLOW, 38)
        label(d, LE_X - 60, WCY + 175, "BAIXO", PINK, 38)


# ---------- Montagem ----------

class Video:
    def __init__(self, times, dur):
        self.times = times
        self.dur = dur
        self.chunks = build_chunks(times)
        self.scene_start = {}
        prev = None
        for (a, _), (_, sc) in zip(times, SENTENCES):
            if sc != prev:
                self.scene_start[sc] = a - 0.15
                prev = sc
        self.changes = [v for k, v in self.scene_start.items() if k != "intro"]
        s = lambda i: times[i][0]  # noqa: E731
        e = lambda i: times[i][1]  # noqa: E731
        self.stickers = [
            (s(0) + 0.9, e(1), "400 TONELADAS", YELLOW, (540, 1180), -6),
            (s(2), e(2) + 0.3, "?!", RED, (800, 560), 10),
            (s(5) + 0.4, e(5), "NEWTON!", YELLOW, (300, 1200), -8),
            (s(6) + 0.3, e(6), "MAIS RÁPIDO EM CIMA!", SKY, (540, 1260), -5),
            (s(10), e(11), "MITO!", RED, (540, 470), -10),
            (s(11), e(11) + 0.3, "CHEGA ANTES!", GREEN, (760, 1180), 6),
            (s(12) + 0.5, dur, "COMENTA AÍ!", YELLOW, (540, 1200), -6),
        ]
        self.mito_t0 = times[9][0] + 0.6
        self.stamp_t = times[10][0]

    def scene_at(self, t):
        cur = "intro"
        for (a, _), (_, sc) in zip(self.times, SENTENCES):
            if t >= a - 0.15:
                cur = sc
        return cur

    def camera(self, t):
        z = 1.03 + 0.015 * math.sin(t * 0.9)
        for c in self.changes:
            if 0 <= t - c < 0.5:
                z += 0.10 * (1 - ease_out((t - c) / 0.5))
        for a, _, _ in self.chunks:
            if 0 <= t - a < 0.25:
                z += 0.025 * (1 - ease_out((t - a) / 0.25))
        sh = 0.0
        if 0 <= t - self.stamp_t < 0.35:
            sh = 18 * (1 - (t - self.stamp_t) / 0.35)
        return z, sh * math.sin(t * 71), sh * math.cos(t * 53)

    def flash(self, t):
        for c in self.changes:
            if 0 <= t - c < 0.18:
                return 0.45 * (1 - (t - c) / 0.18)
        return 0.0

    def caption(self, d, t):
        cur = None
        for a, b, g in self.chunks:
            if a <= t < b + 0.15:
                cur = (a, b, g)
        if cur is None:
            return
        a, b, words = cur
        s = back_out((t - a) / 0.22)
        size = max(20, int(104 * (0.6 + 0.4 * s)))
        f = font(FONT_BLACK, size)
        total_c = sum(len(w) + 1 for w in words)
        times, tt = [], a
        for w in words:
            dd = (b - a) * (len(w) + 1) / total_c
            times.append((tt, tt + dd))
            tt += dd
        up = [w.upper() for w in words]
        space = d.textlength(" ", font=f)
        widths = [d.textlength(w, font=f) for w in up]
        lines, cl, cw = [], [], 0
        for i, (w, ww) in enumerate(zip(up, widths)):
            add_w = ww + (space if cl else 0)
            if cl and cw + add_w > W - 140:
                lines.append(cl)
                cl, cw, add_w = [], 0, ww
            cl.append((i, w, ww))
            cw += add_w
        lines.append(cl)
        lh = size * 1.22
        y0 = 1560 - (len(lines) - 1) * lh / 2
        for li, line in enumerate(lines):
            tot = sum(ww for _, _, ww in line) + space * (len(line) - 1)
            x = (W - tot) / 2
            y = y0 + li * lh
            for i, w, ww in line:
                kw = HIGHLIGHT.get(words[i].lower())
                active = times[i][0] <= t < times[i][1] or (i == len(words) - 1 and t >= times[i][1])
                if active:
                    pad = size * 0.14
                    d.rounded_rectangle([x - pad, y - size * 0.62, x + ww + pad, y + size * 0.62],
                                        int(size * 0.22), fill=kw or YELLOW)
                    d.text((x, y), w, font=f, fill=(10, 10, 20), anchor="lm")
                else:
                    d.text((x, y), w, font=f, fill=kw or WHITE, anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0))
                x += ww + space

    def stickers_draw(self, img, t):
        for a, b, text, color, (cx, cy), ang in self.stickers:
            if not (a <= t < b):
                continue
            s = back_out((t - a) / 0.35)
            if t > b - 0.2:
                s *= 1 - ease_out((t - (b - 0.2)) / 0.2)
            if s <= 0.05:
                continue
            im = sticker_image(text, color, 72 if text == "MITO!" else 62)
            im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
            im2 = im2.rotate(ang + 4 * math.sin((t - a) * 6), expand=True, resample=Image.BICUBIC)
            img.paste(im2, (int(cx - im2.width / 2), int(cy - im2.height / 2)), im2)

    def frame(self, t, preview):
        sc = self.scene_at(t)
        st = t - self.scene_start.get(sc, 0)
        img = BG.copy()
        d = ImageDraw.Draw(img)
        draw_clouds(d, t, 2.5 if sc in ("intro", "fim") else 1.0)
        if sc == "intro":
            enter = ease_out(t / 1.4)
            x = -350 + enter * 890
            draw_plane(d, x, 860 + 18 * math.sin(t * 2.2), 1.25, math.radians(-4 + 2 * math.sin(t * 1.6)))
        elif sc == "fim":
            p = ease_out(st / 2.5)
            draw_plane(d, 540 + p * 700, 860 - p * 520, 1.25 - p * 0.5, math.radians(-4 - 14 * p))
        else:
            draw_wing_scene(d, t, sc, st, self.mito_t0)

        z, dx, dy = self.camera(t)
        nw, nh = int(W * z), int(H * z)
        big = img.resize((nw, nh), Image.BILINEAR)
        left = max(0, min(nw - W, (nw - W) / 2 + dx))
        top = max(0, min(nh - H, (nh - H) / 2 + dy))
        img = big.crop((int(left), int(top), int(left) + W, int(top) + H))
        d = ImageDraw.Draw(img)

        self.stickers_draw(img, t)
        f = font(FONT_BLACK, 42)
        lab = "COMO FUNCIONA"
        tw = d.textlength(lab, font=f)
        y = 146 + 6 * math.sin(t * 4)
        d.rounded_rectangle([W / 2 - tw / 2 - 36, y - 38, W / 2 + tw / 2 + 36, y + 38], 38, fill=SKY)
        d.text((W / 2, y), lab, font=f, fill=(6, 16, 36), anchor="mm")
        if preview:
            label(d, W / 2, 240, "PRÉVIA SEM VOZ", (255, 255, 255), 34)
        self.caption(d, t)
        d.rectangle([0, H - 16, W * t / self.dur, H], fill=SKY)
        fa = self.flash(t)
        if fa > 0:
            img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), fa)
        return img


def make_audio(video, voice_path, with_music, out_wav):
    n = int((video.dur + 0.2) * SR)
    mix = np.zeros(n)
    if voice_path:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", voice_path, "-f", "s16le", "-ac", "1",
                              "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        v = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
        mix[: min(n, len(v))] += v[:n]
    w = whoosh()
    for c in video.changes:
        add(mix, w, c - 0.2, 0.35)
    add(mix, whoosh(0.9), 0.0, 0.3)  # avião passando
    pop = tone(500, 1100, 0.12, 0.04)
    for a, *_ in video.stickers:
        add(mix, pop, a, 0.35)
    add(mix, tone(110, 40, 0.4, 0.15), video.stamp_t, 0.8)  # impacto do MITO!
    if with_music:
        mix += make_music(n) * 0.16
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())


def main():
    voice = sys.argv[1] if len(sys.argv) > 1 else None
    if voice:
        times, dur = timings_from_audio(voice)
        dur += 0.4
    else:
        times, dur = timings_estimated()
    for (a, b), (txt, _) in zip(times, SENTENCES):
        print(f"{a:6.2f}-{b:6.2f}  {txt}")
    video = Video(times, dur)

    silent = os.path.join(HERE, "_aviao_sem_audio.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", silent]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        proc.stdin.write(video.frame(i / FPS, preview=voice is None).tobytes())
    proc.stdin.close()
    proc.wait()

    outs = ((True, "aviao-animado.mp4"), (False, "aviao-animado-sem-musica.mp4")) if voice else ((True, "aviao-previa.mp4"),)
    for with_music, name in outs:
        wav = os.path.join(HERE, "_aviao_mix.wav")
        make_audio(video, voice, with_music, wav)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k", "-shortest", "-movflags", "+faststart", os.path.join(HERE, name)], check=True)
        os.remove(wav)
    os.remove(silent)
    print("ok")


if __name__ == "__main__":
    main()
