"""Motor reutilizável dos vídeos "Como funciona".

Cada vídeo cria uma subclasse de `Video` definindo:
  SENTENCES  -> lista de (frase, cena) na ordem da narração
  HIGHLIGHT  -> {"palavra": cor} para destacar na legenda (comparado em minúsculas, com pontuação)
  OUT        -> prefixo dos arquivos de saída
  make_stickers(s, e) -> lista de figurinhas; s(i)/e(i) = início/fim da frase i
  draw_scene(img, d, t, scene, st) -> desenha a cena (st = tempo desde o início da cena)
e chama `run(MinhaClasse)`.

Uso: python3 render_x.py [narracao.mp3]
Sem áudio, gera uma prévia sem voz com tempos estimados.
Com áudio, as cenas se sincronizam sozinhas pelas pausas da narração.
"""
import math
import os
import re
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

from render_geladeira import W, H, FPS, FONT_BLACK, WHITE, font, ease_out, lerp_color  # noqa: F401
from render_geladeira_animado import back_out, sticker_image, tone, whoosh, add, make_music, SR, YELLOW, ORANGE  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
SKY = (80, 190, 255)
RED = (255, 80, 70)
GREEN = (60, 220, 120)
PINK = (255, 110, 200)


# ---------- Tempos ----------

def audio_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def timings_from_audio(path, sentences):
    """Escolhe as pausas que deixam cada frase com a duração mais próxima da esperada (pelo nº de letras)."""
    dur = audio_duration(path)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-35dB:d=0.12",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    if len(ends) < len(starts):
        ends.append(dur)
    gaps = [(s, e) for s, e in zip(starts, ends) if s > 0.05 and e < dur - 0.05]
    n = len(sentences)
    if len(gaps) < n - 1:
        raise SystemExit(f"Achei só {len(gaps)} pausas no áudio, preciso de {n - 1}. Confira se o texto é o mesmo.")
    lead = [i for i, s in enumerate(starts) if s <= 0.05]
    first = ends[lead[0]] if lead else 0.0
    trail = [s for s, e in zip(starts, ends) if e >= dur - 0.05]
    last = trail[-1] if trail else dur

    chars = [len(txt) for txt, _ in sentences]
    rate = (last - first) / sum(chars)
    exp = [c * rate for c in chars]
    m = len(gaps)
    INF = float("inf")

    def cost(i, a, b):
        return ((b - a - exp[i]) / exp[i]) ** 2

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
    return [(bounds[2 * i], bounds[2 * i + 1]) for i in range(n)], dur


def timings_estimated(sentences):
    t, out = 0.3, []
    for text, _ in sentences:
        d = len(text) / 14.5
        out.append((t, t + d))
        t += d + 0.35
    return out, t + 0.3


# ---------- Utilidades de desenho ----------

def gradient(top, bot):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp_color(top, bot, y / H))
    return img


def draw_arrow(d, x0, y0, x1, y1, col, width=22):
    d.line([(x0, y0), (x1, y1)], fill=col, width=width)
    ang = math.atan2(y1 - y0, x1 - x0)
    hl = width * 2.4
    d.polygon([(x1 + math.cos(ang) * hl * 0.4, y1 + math.sin(ang) * hl * 0.4),
               (x1 + math.cos(ang + 2.5) * hl, y1 + math.sin(ang + 2.5) * hl),
               (x1 + math.cos(ang - 2.5) * hl, y1 + math.sin(ang - 2.5) * hl)], fill=col)


def label(d, x, y, text, col, size=40):
    d.text((x, y), text, font=font(FONT_BLACK, size), fill=col, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))


# ---------- Vídeo ----------

class Video:
    SENTENCES = []
    HIGHLIGHT = {}
    OUT = "video"
    TAG = "COMO FUNCIONA"
    ACCENT = SKY
    BG = None

    def __init__(self, times, dur):
        self.times = times
        self.dur = dur
        self.chunks = self._chunks()
        self.scene_start = {}
        prev = None
        for (a, _), (_, sc) in zip(times, self.SENTENCES):
            if sc != prev:
                self.scene_start.setdefault(sc, a - 0.15)
                prev = sc
        first_scene = self.SENTENCES[0][1]
        self.changes = sorted(v for k, v in self.scene_start.items() if k != first_scene)
        self.impacts = []  # momentos de tremor + som de impacto
        self.extra_sfx = []  # (tempo, "pop"|"whoosh"|"ding")
        self.stickers = self.make_stickers(lambda i: times[i][0], lambda i: times[i][1])
        if self.BG is None:
            self.BG = gradient((6, 24, 64), (30, 100, 180))

    def word(self, i, w):
        """Momento estimado em que o trecho w é dito na frase i (proporcional à posição no texto)."""
        txt = self.SENTENCES[i][0]
        a, b = self.times[i]
        return a + (b - a) * txt.index(w) / len(txt)

    # para sobrescrever
    def make_stickers(self, s, e):
        return []

    def draw_scene(self, img, d, t, scene, st):
        pass

    def bg_at(self, t):
        return self.BG

    # ---
    def _chunks(self):
        chunks = []
        for (a, b), (text, _) in zip(self.times, self.SENTENCES):
            words = text.split()
            groups, cur = [], []
            for w in words:
                cur.append(w)
                if len(cur) == 3 or w.endswith((",", ".", "...", "?", ":")):
                    groups.append(cur)
                    cur = []
            if cur:
                groups.append(cur)
            total = sum(len(" ".join(g)) for g in groups)
            t = a
            for g in groups:
                dd = (b - a) * len(" ".join(g)) / total
                chunks.append((t, t + dd, g))
                t += dd
        return chunks

    def scene_at(self, t):
        cur = self.SENTENCES[0][1]
        for (a, _), (_, sc) in zip(self.times, self.SENTENCES):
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
        for c in self.impacts:
            if 0 <= t - c < 0.35:
                sh = max(sh, 18 * (1 - (t - c) / 0.35))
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
                kw = self.HIGHLIGHT.get(words[i].lower()) or self.HIGHLIGHT.get(words[i].lower().strip(".,!?:…"))
                active = times[i][0] <= t < times[i][1] or (i == len(words) - 1 and t >= times[i][1])
                if active:
                    pad = size * 0.14
                    d.rounded_rectangle([x - pad, y - size * 0.62, x + ww + pad, y + size * 0.62],
                                        int(size * 0.22), fill=kw or YELLOW)
                    d.text((x, y), w, font=f, fill=(10, 10, 20), anchor="lm")
                else:
                    d.text((x, y), w, font=f, fill=kw or WHITE, anchor="lm", stroke_width=10, stroke_fill=(0, 0, 0))
                x += ww + space

    def draw_stickers(self, img, t):
        for st in self.stickers:
            a, b, text, color, (cx, cy), ang = st[:6]
            size = st[6] if len(st) > 6 else 62
            if not (a <= t < b):
                continue
            s = back_out((t - a) / 0.35)
            if t > b - 0.2:
                s *= 1 - ease_out((t - (b - 0.2)) / 0.2)
            if s <= 0.05:
                continue
            im = sticker_image(text, color, size)
            im2 = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
            im2 = im2.rotate(ang + 4 * math.sin((t - a) * 6), expand=True, resample=Image.BICUBIC)
            img.paste(im2, (int(cx - im2.width / 2), int(cy - im2.height / 2)), im2)

    def frame(self, t, preview):
        sc = self.scene_at(t)
        st = t - self.scene_start.get(sc, 0)
        img = self.bg_at(t).copy()
        d = ImageDraw.Draw(img)
        self.draw_scene(img, d, t, sc, st)

        z, dx, dy = self.camera(t)
        nw, nh = int(W * z), int(H * z)
        big = img.resize((nw, nh), Image.BILINEAR)
        left = max(0, min(nw - W, (nw - W) / 2 + dx))
        top = max(0, min(nh - H, (nh - H) / 2 + dy))
        img = big.crop((int(left), int(top), int(left) + W, int(top) + H))
        d = ImageDraw.Draw(img)

        self.draw_stickers(img, t)
        f = font(FONT_BLACK, 42)
        tw = d.textlength(self.TAG, font=f)
        y = 146 + 6 * math.sin(t * 4)
        d.rounded_rectangle([W / 2 - tw / 2 - 36, y - 38, W / 2 + tw / 2 + 36, y + 38], 38, fill=self.ACCENT)
        d.text((W / 2, y), self.TAG, font=f, fill=(6, 16, 36), anchor="mm")
        if preview:
            label(d, W / 2, 240, "PRÉVIA SEM VOZ", (255, 255, 255), 34)
        self.caption(d, t)
        d.rectangle([0, H - 16, W * t / self.dur, H], fill=self.ACCENT)
        fa = self.flash(t)
        if fa > 0:
            img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), fa)
        return img

    def audio(self, voice_path, with_music, out_wav):
        n = int((self.dur + 0.2) * SR)
        mix = np.zeros(n)
        if voice_path:
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", voice_path, "-f", "s16le", "-ac", "1",
                                  "-ar", str(SR), "-"], capture_output=True, check=True).stdout
            v = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
            mix[: min(n, len(v))] += v[:n]
        w = whoosh()
        for c in self.changes:
            add(mix, w, c - 0.2, 0.35)
        pop = tone(500, 1100, 0.12, 0.04)
        for st in self.stickers:
            add(mix, pop, st[0], 0.35)
        for c in self.impacts:
            add(mix, tone(110, 40, 0.4, 0.15), c, 0.8)
        for c, kind in self.extra_sfx:
            if kind == "pop":
                add(mix, tone(300, 900, 0.07, 0.03), c, 0.3)
            elif kind == "ding":
                add(mix, tone(880, 880, 0.6, 0.2) + tone(1320, 1320, 0.6, 0.2) * 0.5, c, 0.25)
            elif kind == "whoosh":
                add(mix, whoosh(0.8), c, 0.3)
        if with_music:
            mix += make_music(n) * 0.16
        mix /= max(1.0, np.abs(mix).max() / 0.95)
        with wave.open(out_wav, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes((mix * 32767).astype(np.int16).tobytes())


def run(cls, argv=None):
    argv = sys.argv[1:] if argv is None else argv
    voice = argv[0] if argv else None
    if voice:
        times, dur = timings_from_audio(voice, cls.SENTENCES)
        dur += 0.4
    else:
        times, dur = timings_estimated(cls.SENTENCES)
    for (a, b), (txt, sc) in zip(times, cls.SENTENCES):
        print(f"{a:6.2f}-{b:6.2f}  [{sc}] {txt}")
    video = cls(times, dur)

    silent = os.path.join(HERE, f"_{cls.OUT}_sem_audio.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", silent]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        proc.stdin.write(video.frame(i / FPS, preview=voice is None).tobytes())
    proc.stdin.close()
    proc.wait()

    if voice:
        outs = ((True, f"{cls.OUT}-animado.mp4"), (False, f"{cls.OUT}-animado-sem-musica.mp4"))
    else:
        outs = ((True, f"{cls.OUT}-previa.mp4"),)
    for with_music, name in outs:
        wav = os.path.join(HERE, f"_{cls.OUT}_mix.wav")
        video.audio(voice, with_music, wav)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k", "-shortest", "-movflags", "+faststart", os.path.join(HERE, name)], check=True)
        os.remove(wav)
    os.remove(silent)
    print("ok")
