"""Versão mais animada do vídeo "A geladeira não produz frio".

Reaproveita a animação da geladeira de render_geladeira.py e adiciona:
zoom/tremor de câmera, flashes nas trocas de cena, legenda karaokê com efeito mola,
figurinhas, termômetro, partículas, efeitos sonoros e batida de fundo.

Uso: python3 render_geladeira_animado.py
Gera: geladeira-animado.mp4 (com batida) e geladeira-animado-sem-musica.mp4
"""
import math
import os
import random
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw

import render_geladeira as base
from render_geladeira import (W, H, FPS, DUR, FONT_BLACK, ICE, HOT, WHITE, CHUNKS, HIGHLIGHT,
                              font, ease_out, lerp_color, phase_at, draw_fridge, draw_hand, draw_badge)

HERE = base.HERE
SR = 44100
YELLOW = (255, 214, 0)
ORANGE = (255, 140, 0)

PHASE_CHANGES = [4.6, 8.6, 14.1, 20.8, 27.3, 30.1]

# (início, fim, texto, cor, centro, ângulo)
STICKERS = [
    (1.30, 4.40, "NÃO!", HOT, (880, 420), -12),
    (5.00, 8.50, "PRA FORA!", HOT, (860, 330), 8),
    (9.30, 13.90, "TUBOS", ICE, (900, 620), -8),
    (14.60, 18.20, "EVAPORA!", ICE, (860, 470), 9),
    (18.40, 20.70, "TIPO SUOR", YELLOW, (850, 980), -7),
    (21.00, 27.20, "PRESSÃO!", ORANGE, (850, 1290), 8),
    (31.50, 33.40, "TESTA AÍ!", YELLOW, (300, 1290), -9),
]


def back_out(x):
    x = max(0.0, min(1.0, x))
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def heat_at(t):
    """0 = cena fria (azul), 1 = cena quente (vermelha)."""
    return ease_out((t - 20.8) / 1.2)


# ---------- Fundo ----------

def gradient(top, bot):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp_color(top, bot, y / H))
    return img


BG_COLD = gradient((8, 22, 52), (2, 6, 18))
BG_HOT = gradient((60, 12, 10), (14, 3, 6))

rng = random.Random(7)
PARTICLES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(60, 180), rng.uniform(3, 9), rng.uniform(0, 6.28))
             for _ in range(70)]


def draw_particles(d, t, k):
    for (x0, y0, speed, r, ph) in PARTICLES:
        if k < 1:  # neve caindo
            y = (y0 + t * speed) % H
            x = x0 + 25 * math.sin(t * 1.3 + ph)
            col = lerp_color((10, 25, 55), (200, 230, 255), 0.55 * (1 - k))
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        if k > 0:  # brasas subindo
            y = (y0 - t * speed * 1.4) % H
            x = x0 + 18 * math.sin(t * 2 + ph)
            col = lerp_color((40, 8, 6), (255, 150, 50), 0.7 * k)
            rr = r * 0.8
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)


# ---------- Termômetro ----------

def temp_at(t):
    if t < 20.8:
        return "DENTRO", 22 - 18 * ease_out((t - 4.86) / 14), False
    return "ATRÁS", 25 + 17 * ease_out((t - 20.8) / 5), True


def draw_thermometer(d, t):
    label, temp, hot = temp_at(t)
    x0, x1, y0, y1 = 120, 176, 470, 1060
    cx = (x0 + x1) / 2
    d.rounded_rectangle([x0, y0, x1, y1], 28, fill=(230, 240, 255))
    d.ellipse([cx - 58, y1 - 30, cx + 58, y1 + 86], fill=(230, 240, 255))
    col = lerp_color(ICE, HOT, min(1.0, max(0.0, (temp - 4) / 30)))
    level = (temp + 5) / 55
    fy = y1 - (y1 - y0 - 20) * level
    d.rounded_rectangle([x0 + 12, fy, x1 - 12, y1 + 10], 18, fill=col)
    d.ellipse([cx - 44, y1 - 16, cx + 44, y1 + 72], fill=col)
    for i in range(1, 10):
        yy = y0 + i * (y1 - y0) / 10
        d.line([(x1 - 4, yy), (x1 + 14, yy)], fill=(150, 170, 200), width=4)
    d.text((cx, y0 - 46), label, font=font(FONT_BLACK, 34), fill=WHITE, anchor="mm",
           stroke_width=5, stroke_fill=(0, 0, 0))
    d.text((cx, y1 + 140), f"{round(temp)}°C", font=font(FONT_BLACK, 56), fill=col, anchor="mm",
           stroke_width=6, stroke_fill=(0, 0, 0))


# ---------- Câmera ----------

def camera(t):
    """Retorna (zoom, dx, dy)."""
    z = 1.03 + 0.015 * math.sin(t * 0.9)
    for c in PHASE_CHANGES:
        if 0 <= t - c < 0.5:
            z += 0.10 * (1 - ease_out((t - c) / 0.5))
    for a, _, _ in CHUNKS:
        if 0 <= t - a < 0.25:
            z += 0.025 * (1 - ease_out((t - a) / 0.25))
    dx = dy = 0.0
    shake = 0.0
    if 20.8 <= t < 27.3:
        shake = 7
    if 1.3 <= t < 1.6:
        shake = 16 * (1 - (t - 1.3) / 0.3)
    if shake:
        dx = shake * math.sin(t * 71)
        dy = shake * math.cos(t * 53)
    return z, dx, dy


def apply_camera(img, t):
    z, dx, dy = camera(t)
    nw, nh = int(W * z), int(H * z)
    big = img.resize((nw, nh), Image.BILINEAR)
    left = (nw - W) / 2 + dx
    top = (nh - H) / 2 + dy
    left = max(0, min(nw - W, left))
    top = max(0, min(nh - H, top))
    return big.crop((int(left), int(top), int(left) + W, int(top) + H))


# ---------- Figurinhas ----------

_sticker_cache = {}


def sticker_image(text, color, size):
    key = (text, color, size)
    if key not in _sticker_cache:
        f = font(FONT_BLACK, size)
        tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        tw = tmp.textlength(text, font=f)
        pad_x, pad_y = size * 0.45, size * 0.3
        w, h = int(tw + pad_x * 2), int(size + pad_y * 2)
        im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([8, 14, w + 8, h + 14], h // 3, fill=(0, 0, 0, 160))
        d.rounded_rectangle([4, 4, w + 4, h + 4], h // 3, fill=color + (255,), outline=(255, 255, 255, 255), width=6)
        txt_col = (10, 10, 20) if color in (YELLOW, ICE) else (255, 255, 255)
        d.text((w / 2 + 4, h / 2 + 4), text, font=f, fill=txt_col, anchor="mm")
        _sticker_cache[key] = im
    return _sticker_cache[key]


def draw_stickers(img, t):
    for a, b, text, color, (cx, cy), ang in STICKERS:
        if not (a <= t < b):
            continue
        s = back_out((t - a) / 0.35)
        out = 1 - ease_out((t - (b - 0.2)) / 0.2) if t > b - 0.2 else 1
        s *= out
        if s <= 0.05:
            continue
        im = sticker_image(text, color, 64)
        wob = ang + 4 * math.sin((t - a) * 6)
        im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
        im2 = im2.rotate(wob, expand=True, resample=Image.BICUBIC)
        img.paste(im2, (int(cx - im2.width / 2), int(cy - im2.height / 2)), im2)


# ---------- Legenda karaokê ----------

def word_times(a, b, words):
    total = sum(len(w) + 1 for w in words)
    out, t = [], a
    for w in words:
        d = (b - a) * (len(w) + 1) / total
        out.append((t, t + d))
        t += d
    return out


def draw_caption(d, t):
    current = None
    for a, b, g in CHUNKS:
        if a <= t < b + 0.15:
            current = (a, b, g)
    if current is None:
        return
    a, b, words = current
    s = back_out((t - a) / 0.22)
    size = max(20, int(108 * (0.6 + 0.4 * s)))
    f = font(FONT_BLACK, size)
    times = word_times(a, b, words)
    up = [w.upper() for w in words]
    space = d.textlength(" ", font=f)
    widths = [d.textlength(w, font=f) for w in up]

    lines, cur, cur_w = [], [], 0
    for i, (w, ww) in enumerate(zip(up, widths)):
        add = ww + (space if cur else 0)
        if cur and cur_w + add > W - 140:
            lines.append(cur)
            cur, cur_w, add = [], 0, ww
        cur.append((i, w, ww))
        cur_w += add
    lines.append(cur)

    line_h = size * 1.22
    y0 = 1540 - (len(lines) - 1) * line_h / 2
    for li, line in enumerate(lines):
        total = sum(ww for _, _, ww in line) + space * (len(line) - 1)
        x = (W - total) / 2
        y = y0 + li * line_h
        for i, w, ww in line:
            key = w.lower().strip(".,!?")
            kw_col = HIGHLIGHT.get(key)
            active = times[i][0] <= t < times[i][1] or (i == len(words) - 1 and t >= times[i][1])
            if active:
                box_col = kw_col or YELLOW
                pad = size * 0.14
                d.rounded_rectangle([x - pad, y - size * 0.62, x + ww + pad, y + size * 0.62], int(size * 0.22),
                                    fill=box_col)
                d.text((x, y), w, font=f, fill=(10, 10, 20), anchor="lm")
            else:
                d.text((x, y), w, font=f, fill=kw_col or WHITE, anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0))
            x += ww + space


def draw_header(d, t):
    bounce = 6 * math.sin(t * 4)
    f = font(FONT_BLACK, 42)
    label = "COMO FUNCIONA"
    tw = d.textlength(label, font=f)
    col = lerp_color(ICE, ORANGE, heat_at(t))
    y = 146 + bounce
    d.rounded_rectangle([W / 2 - tw / 2 - 36, y - 38, W / 2 + tw / 2 + 36, y + 38], 38, fill=col)
    d.text((W / 2, y), label, font=f, fill=(6, 16, 36), anchor="mm")


def flash_alpha(t):
    for c in PHASE_CHANGES:
        if 0 <= t - c < 0.18:
            return 0.45 * (1 - (t - c) / 0.18)
    return 0.0


WHITE_IMG = Image.new("RGB", (W, H), (255, 255, 255))


def render_frame(t):
    k = heat_at(t)
    img = Image.blend(BG_COLD, BG_HOT, k) if 0 < k < 1 else (BG_HOT if k >= 1 else BG_COLD).copy()
    d = ImageDraw.Draw(img)
    draw_particles(d, t, k)
    ph = phase_at(t)
    # o brilho/setas da geladeira misturam com a cor do fundo atual
    base.BG_TOP = lerp_color((8, 22, 52), (60, 12, 10), k)
    base.BG_BOT = lerp_color((2, 6, 18), (14, 3, 6), k)
    draw_fridge(d, t, ph)
    draw_thermometer(d, t)
    if ph in ("mao", "quente"):
        draw_hand(d, t)
    img = apply_camera(img, t)
    d = ImageDraw.Draw(img)
    if ph == "quente":
        draw_badge(d, t)
    draw_stickers(img, t)
    draw_header(d, t)
    draw_caption(d, t)
    d.rectangle([0, H - 16, W * t / DUR, H], fill=lerp_color(ICE, ORANGE, k))
    fa = flash_alpha(t)
    if fa > 0:
        img = Image.blend(img, WHITE_IMG, fa)
    return img


# ---------- Áudio ----------

def load_narration():
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", base.AUDIO, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)


def tone(freq_start, freq_end, dur, decay, kind="sine"):
    n = int(dur * SR)
    f = np.linspace(freq_start, freq_end, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.sin(ph) if kind == "sine" else (2 / np.pi) * np.arcsin(np.sin(ph))
    return w * env(n, 0.002, decay)


def whoosh(dur=0.45):
    n = int(dur * SR)
    noise = np.random.default_rng(1).standard_normal(n)
    # passa-baixa com corte subindo e descendo
    out = np.zeros(n)
    y = 0.0
    for i in range(n):
        p = i / n
        a = 0.02 + 0.35 * math.sin(math.pi * p)
        y += a * (noise[i] - y)
        out[i] = y
    shape = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return out * shape * 0.9


def add(buf, clip, at, gain):
    i = int(at * SR)
    j = min(len(buf), i + len(clip))
    if i < len(buf):
        buf[i:j] += clip[: j - i] * gain


def make_music(n):
    buf = np.zeros(n)
    bpm = 104
    beat = 60 / bpm
    kick = tone(140, 42, 0.35, 0.12)
    hat_n = int(0.06 * SR)
    hat = np.diff(np.random.default_rng(2).standard_normal(hat_n + 1)) * env(hat_n, 0.001, 0.015)
    bass_notes = [55.0, 55.0, 43.65, 49.0]  # Lá, Lá, Fá, Sol
    t = 0.0
    i = 0
    while t < n / SR:
        add(buf, kick, t, 0.9)
        add(buf, hat, t + beat / 2, 0.25)
        bar = int(i / 4) % 4
        add(buf, tone(bass_notes[bar], bass_notes[bar], beat * 0.9, 0.25, "tri"), t, 0.5)
        t += beat
        i += 1
    # entrada e saída suaves
    fade = int(0.6 * SR)
    buf[:fade] *= np.linspace(0, 1, fade)
    buf[-fade:] *= np.linspace(1, 0, fade)
    return buf


def make_audio(with_music):
    voice = load_narration()
    n = int((DUR + 0.2) * SR)
    mix = np.zeros(n)
    mix[: min(n, len(voice))] += voice[:n]
    sfx = np.zeros(n)
    w = whoosh()
    for c in PHASE_CHANGES:
        add(sfx, w, c - 0.2, 0.35)
    pop = tone(500, 1100, 0.12, 0.04)
    for a, *_ in STICKERS:
        add(sfx, pop, a, 0.35)
    add(sfx, tone(110, 40, 0.4, 0.15), 1.3, 0.8)  # impacto do "NÃO!"
    add(sfx, tone(880, 880, 0.6, 0.2) + tone(1320, 1320, 0.6, 0.2) * 0.5, 30.1, 0.25)  # "ding" do QUENTE
    mix += sfx
    if with_music:
        mix += make_music(n) * 0.16
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    path = os.path.join(HERE, "_mix_musica.wav" if with_music else "_mix_sem_musica.wav")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    return path


def main():
    silent = os.path.join(HERE, "_video_sem_audio.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", silent]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        proc.stdin.write(render_frame(i / FPS).tobytes())
    proc.stdin.close()
    proc.wait()

    for with_music, name in ((True, "geladeira-animado.mp4"), (False, "geladeira-animado-sem-musica.mp4")):
        wav = make_audio(with_music)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k", "-shortest", "-movflags", "+faststart", os.path.join(HERE, name)], check=True)
        os.remove(wav)
    os.remove(silent)
    print("ok")


if __name__ == "__main__":
    main()
