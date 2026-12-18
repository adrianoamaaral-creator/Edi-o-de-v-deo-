"""Reels com fotos/vídeos reais do Drive, nas cores da marca (creme, bege, rosa, preto).
Tipos de cena: photo (Ken Burns + card de texto), clip (vídeo + card), ba (antes/depois empilhados, "depois" entra com cortina),
grid (2-3 fotos em mosaico), end (cartela BBLips).
Uso: photo_reel.py STORY FONTS_DIR REPO_DIR SAIDA.mp4 MUSICA.wav     (STORY = hyaluronpen | hidragloss | hidragloss_proceso | hyaluronpen_resultados)"""
import sys, os, json, math, subprocess, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
STORY, FD, R, OUT, MUS = sys.argv[1:6]
TMP = os.path.join(os.path.dirname(OUT), f"_reel_{STORY}"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = 1080, 1920, 30
CREAM = (248, 243, 237); BEIGE = (236, 225, 212); INK = (22, 18, 19); ROSE = (214, 120, 146); ROSE_D = (176, 72, 104); GRAY = (110, 98, 94)
def F(n, s): return ImageFont.truetype(f"{FD}/{n}", s)
def SER(s):
    f = F("PlayfairDisplay-Italic%5Bwght%5D.ttf", s); f.set_variation_by_axes([600]); return f
PB = lambda s: F("Poppins-Bold.ttf", s); PM = lambda s: F("Poppins-Medium.ttf", s); MONO = lambda s: F("SpaceMono-Bold.ttf", s)
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def card(lines, y):
    """Card creme centralizado. lines: [(texto, fonte, cor, kicker?)]; devolve camada RGBA de tela cheia."""
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    def tw(t, f, k): return sum(d0.textlength(c, font=f) + (6 if k else 0) for c in t) + (34 if k else 0)
    hs = [f.size * 1.32 for _, f, _, _ in lines]; cw = int(max(tw(t, f, k) for t, f, _, k in lines) + 110); ch = int(sum(hs) + 64)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x0 = (W - cw) // 2
    ImageDraw.Draw(sh).rounded_rectangle((x0, y + 10, x0 + cw, y + ch + 10), radius=34, fill=(60, 40, 30, 80)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y, x0 + cw, y + ch), radius=34, fill=CREAM + (242,)); cy = y + 32
    for (t, f, col, k), h in zip(lines, hs):
        if k:
            x = (W - tw(t, f, k)) / 2; d.ellipse((x, cy + h / 2 - 8, x + 16, cy + h / 2 + 8), fill=ROSE + (255,)); x += 34
            for c in t: d.text((x, cy + h / 2), c, font=f, fill=col + (255,), anchor="lm"); x += d0.textlength(c, font=f) + 6
        else: d.text((W / 2, cy + h / 2), t, font=f, fill=col + (255,), anchor="mm")
        cy += h
    return im
def K(t): return (t.upper(), MONO(28), GRAY, True)
def T(t, s=74): return (t, SER(s), INK, False)
def Sb(t, s=38): return (t, PM(s), GRAY, False)

def cover(im, w, h):
    s = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))
def load(p): return ImageOps.exif_transpose(Image.open(f"{R}/assets/{p}")).convert("RGB")
def bg():
    im = Image.new("RGB", (W, H), CREAM); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 600, 500, W / 2 + 600, 1700), fill=110)
    return Image.composite(Image.new("RGB", (W, H), (236, 222, 207)), im, g.filter(ImageFilter.GaussianBlur(230))).convert("RGBA")
BG = bg()

def pipe(path, dur, frame_fn):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(int(round(dur * FPS))): p.stdin.write(frame_fn(n / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

def seg_photo(path, s):
    img = load(s["img"])
    if s.get("rot"): img = img.rotate(s["rot"], expand=True)
    if s.get("crop"): img = img.crop(s["crop"])          # recorte (ex.: tirar pessoas que não querem aparecer)
    big = cover(img, int(W * 1.12), int(H * 1.12)); dur = s["dur"]; z0, z1 = s.get("zoom", (1.0, 1.08))
    ov = card(s["text"], s.get("ty", 1440)) if s.get("text") else None; tin = s.get("tin", 0.5)
    def fr(t):
        k = t / dur; z = z0 + (z1 - z0) * k; cw, chh = int(W * 1.12 / z), int(H * 1.12 / z)
        fx, fy = s.get("focus", (0.5, 0.5)); x = int((big.width - cw) * fx); y = int((big.height - chh) * fy)
        f = big.crop((x, y, x + cw, y + chh)).resize((W, H), Image.BICUBIC).convert("RGBA")
        if ov is not None and t >= tin:
            a = ease((t - tin) / 0.4); o = ov if a >= 1 else ov.copy()
            if a < 1: o.putalpha(o.getchannel("A").point(lambda v: int(v * a)))
            f.alpha_composite(o, (0, int((1 - a) * 20)))
        return f
    pipe(path, dur, fr)

def framed(img, w, h, label, lab_col):
    ph = cover(img, w, h).convert("RGBA"); m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=28, fill=255); ph.putalpha(m)
    out = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0)); ImageDraw.Draw(out).rounded_rectangle((16, 16, w + 16, h + 16), radius=28, fill=ROSE + (255,)); out.alpha_composite(ph, (0, 0))
    d = ImageDraw.Draw(out); f = PB(36); tw = d.textlength(label, font=f)
    d.rounded_rectangle((24, 24, 24 + tw + 44, 24 + 62), radius=31, fill=lab_col + (255,)); d.text((46, 55), label, font=f, fill=(CREAM if lab_col == INK else (255, 255, 255)) + (255,), anchor="lm")
    return out
def seg_ba(path, s):
    """Antes/depois LADO A LADO, tudo dentro da área segura do Instagram (sem nada nos 25% de baixo)."""
    A = load(s["before"]).crop(s["bbox"]); B = load(s["after"]).crop(s["abox"]); w, h = 470, 470
    FA = framed(A, w, h, "Antes", INK); FB = framed(B, w, h, "Después", ROSE); dur = s["dur"]
    head = card(s["text"], 300) if s.get("text") else None
    note = Image.new("RGBA", (W, 60), (0, 0, 0, 0)); ImageDraw.Draw(note).text((W / 2, 30), "Resultados reales · pueden variar", font=PM(28), fill=GRAY + (255,), anchor="mm")
    gap = 20; xa = (W - (FA.width * 2 + gap)) // 2; xb = xa + FA.width + gap; y = 600
    def fr(t):
        f = BG.copy()
        if head is not None:
            a = ease((t - 0.1) / 0.4); o = head.copy(); o.putalpha(o.getchannel("A").point(lambda v: int(v * a))); f.alpha_composite(o)
        a = ease((t - 0.25) / 0.5); o = FA.copy(); o.putalpha(o.getchannel("A").point(lambda v: int(v * a))); f.alpha_composite(o, (xa, int(y + (1 - a) * 30)))
        k = ease((t - s.get("reveal", 1.4)) / 0.9)          # cortina revelando o "Depois"
        if k > 0:
            cut = FB.crop((0, 0, max(1, int(FB.width * k)), FB.height)); f.alpha_composite(cut, (xb, y))
            if k < 1: ImageDraw.Draw(f).rectangle((xb + int(FB.width * k) - 3, y, xb + int(FB.width * k) + 3, y + h), fill=CREAM + (255,))
        a = ease((t - s.get("reveal", 1.4) - 0.9) / 0.4); o = note.copy(); o.putalpha(o.getchannel("A").point(lambda v: int(v * a))); f.alpha_composite(o, (0, y + h + 60))
        return f
    pipe(path, dur, fr)

def seg_grid(path, s):
    imgs = [load(p) for p in s["imgs"]]; dur = s["dur"]; head = card(s["text"], 300) if s.get("text") else None
    n = len(imgs); w = 900; h = {1: 820, 2: 520, 3: 330}[n]; gap = 30; y0 = 540
    tiles = [framed(im, w, h, "", ROSE) for im in imgs]
    for t_ in tiles: ImageDraw.Draw(t_).rounded_rectangle((24, 24, 25, 25), fill=(0, 0, 0, 0))
    tiles = []
    for im in imgs:
        ph = cover(im, w, h).convert("RGBA"); m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=28, fill=255); ph.putalpha(m)
        o = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0)); ImageDraw.Draw(o).rounded_rectangle((16, 16, w + 16, h + 16), radius=28, fill=ROSE + (255,)); o.alpha_composite(ph, (0, 0)); tiles.append(o)
    def fr(t):
        f = BG.copy()
        if head is not None:
            a = ease((t - 0.1) / 0.4); o = head.copy(); o.putalpha(o.getchannel("A").point(lambda v: int(v * a))); f.alpha_composite(o)
        for i, tl in enumerate(tiles):
            a = ease((t - 0.3 - i * 0.45) / 0.45)
            if a <= 0: continue
            o = tl.copy(); o.putalpha(o.getchannel("A").point(lambda v: int(v * a))); f.alpha_composite(o, ((W - tl.width) // 2, int(y0 + i * (h + gap) + (1 - a) * 30)))
        return f
    pipe(path, dur, fr)

LOOK = "crop=iw*0.9:ih*0.9:iw*0.04:ih*0.08,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,eq=contrast=1.04:saturation=1.06:brightness=0.01,unsharp=5:5:0.5,setsar=1,format=yuv420p"
def seg_clip(path, s):
    ov = f"{TMP}/ov_{os.path.basename(path)}.png"; card(s["text"], s.get("ty", 1440)).save(ov); dur = s["dur"]; sp = s.get("speed", 1.0)
    fc = f"[0:v]trim={s.get('start', 0)}:{s.get('start', 0) + dur * sp},setpts=(PTS-STARTPTS)/{sp},{LOOK}[v];[1:v]format=rgba,fade=t=in:st={s.get('tin', 0.4)}:d=0.35:alpha=1[t];[v][t]overlay=0:0,format=yuv420p[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{R}/assets/{s['clip']}", "-loop", "1", "-t", str(dur), "-i", ov, "-filter_complex", fc, "-map", "[o]", "-an",
                    "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-t", str(dur), path], check=True)

def seg_end(path, s):
    im = BG.copy(); m = Image.open(f"{R}/assets/logo_bblips_mask.png").getchannel("A"); lw = 540; m = m.resize((lw, int(m.height * lw / m.width)), Image.LANCZOS)
    logo = Image.new("RGBA", m.size, INK + (255,)); logo.putalpha(m)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W / 2, 1120), s.get("line", "Bruna Borges · especialista en labios"), font=SER(50), fill=INK + (255,), anchor="mm")
    d.rounded_rectangle((W / 2 - 250, 1220, W / 2 + 250, 1326), radius=53, fill=INK + (255,)); d.text((W / 2, 1273), "Reserva tu cita", font=PB(44), fill=CREAM + (255,), anchor="mm")
    d.text((W / 2, 1410), s.get("sub", "Te esperamos"), font=SER(44), fill=ROSE + (255,), anchor="mm")
    def fr(t):
        f = im.copy(); a = ease(t / 0.6); o = logo.copy(); o.putalpha(o.getchannel("A").point(lambda v: int(v * a))); f.alpha_composite(o, ((W - lw) // 2, int(470 + (1 - a) * 20)))
        a = ease((t - 0.6) / 0.5); o = lay.copy(); o.putalpha(o.getchannel("A").point(lambda v: int(v * a))); f.alpha_composite(o)
        return f
    pipe(path, s["dur"], fr)

STORIES = {
 "hyaluronpen": [   # fotos da Bruna com luvas e máscara em preto (tools/recolor_black.py), sem repetições
  # a cliente (senhora) não aparece: fotos recortadas acima dela
  dict(type="photo", img="drive_hyaluronpen/hp_1075_preto.jpg", crop=(0, 0, 1350, 1880), dur=3.8, focus=(0.5, 0.3), zoom=(1.0, 1.06), ty=1150, tin=0.3, text=[K("Hyaluron Pen · BBLips"), T("Así es tu sesión")]),
  dict(type="photo", img="drive_hyaluronpen/hp_1078_preto.jpg", crop=(0, 0, 1350, 1600), dur=3.8, focus=(0.3, 0.5), zoom=(1.0, 1.06), ty=300, text=[T("Sin agujas", 70), Sb("el ácido hialurónico entra por presión")]),
  dict(type="ba", before="drive_hyaluronpen/hp_4203.jpg", bbox=(288, 708, 1008, 1248), after="drive_hyaluronpen/hp_4218.jpg", abox=(211, 904, 931, 1444),
       dur=5.2, text=[K("Resultado real"), T("Volumen natural", 66)]),
  dict(type="ba", before="drive_hyaluronpen/hp_4122.jpg", bbox=(288, 886, 1008, 1426), after="drive_hyaluronpen/hp_4130.jpg", abox=(401, 811, 1121, 1351),
       dur=5.2, text=[K("Otra clienta"), T("Labios hidratados", 66)]),
  dict(type="end", dur=4.0, sub="Sin agujas · Resultados naturales"),
 ],
 "hidragloss_proceso": [   # clipes curtos do Drive (sem bumerangue) + bandeja + antes/depois na lupa
  dict(type="clip", clip="drive_hidragloss/hg_f87d.mp4", start=0.3, dur=3.6, ty=300, tin=0.3, text=[K("Hidragloss · BBLips"), T("Tu sesión, paso a paso", 64)]),
  dict(type="photo", img="drive_hidragloss/hg_0525.jpg", dur=3.4, focus=(0.5, 0.85), zoom=(1.05, 1.12), ty=300, text=[K("Todo preparado"), T("Material listo para ti", 62)]),
  dict(type="ba", before="drive_crops/hg_0542.jpg", bbox=(0, 0, 900, 900), after="drive_crops/hg_0543.jpg", abox=(0, 0, 900, 900),
       dur=5.4, text=[K("Antes y después"), T("Hidratación profunda", 62)]),
  dict(type="clip", clip="drive_hidragloss/hg_f87d.mp4", start=7.2, dur=3.6, ty=300, text=[T("Glow natural", 70), Sb("labios suaves y jugosos")]),
  dict(type="end", dur=4.0, sub="Labios hidratados · con glow"),
 ],
 "hyaluronpen_resultados": [   # 3 clientas; a senhora não aparece (foto da Bruna recortada acima dela)
  dict(type="photo", img="bruna/bruna_hyaluron_pen.jpg", dur=3.8, focus=(0.5, 0.45), zoom=(1.0, 1.05), ty=300, tin=0.3, text=[K("Hyaluron Pen · BBLips"), T("Resultados reales")]),
  dict(type="ba", before="drive_crops/hp_4099.jpg", bbox=(0, 0, 900, 900), after="drive_crops/hp_4101.jpg", abox=(0, 0, 900, 900),
       dur=5.0, text=[K("Clienta 1"), T("Más volumen, sin agujas", 58)]),
  dict(type="ba", before="drive_crops/hp_4206.jpg", bbox=(0, 0, 900, 900), after="drive_crops/hp_4210.jpg", abox=(0, 0, 900, 900),
       dur=5.0, text=[K("Clienta 2"), T("Contorno definido", 64)]),
  dict(type="ba", before="drive_crops/hp_4120.jpg", bbox=(0, 0, 900, 900), after="drive_crops/hp_4135.jpg", abox=(0, 0, 900, 900),
       dur=5.0, text=[K("Clienta 3"), T("Natural y armónico", 64)]),
  dict(type="end", dur=4.0, sub="Sin agujas · Resultados naturales"),
 ],
 "hidragloss": [    # sem os clipes "bumerangue" e sem fotos repetidas
  dict(type="photo", img="drive_hidragloss/hg_0523.jpg", dur=3.8, focus=(0.5, 0.4), ty=1240, tin=0.3, text=[K("Hidragloss · BBLips"), T("Labios hidratados")]),
  dict(type="ba", before="drive_hidragloss/hg_0633.jpg", bbox=(0, 0, 551, 365), after="drive_hidragloss/hg_0634.jpg", abox=(0, 0, 853, 600),
       dur=5.4, text=[K("Antes y después"), T("De secos a jugosos", 64)]),
  dict(type="grid", imgs=["drive_hidragloss/hg_0629.jpg"], dur=4.0, text=[K("El resultado"), T("Glow, textura y suavidad", 58)]),
  dict(type="end", dur=4.0, sub="Labios hidratados · con glow"),
 ],
}
SEGS = STORIES[STORY]; parts, durs = [], []
for i, s in enumerate(SEGS):
    p = f"{TMP}/s{i}.mp4"; {"photo": seg_photo, "clip": seg_clip, "ba": seg_ba, "grid": seg_grid, "end": seg_end}[s["type"]](p, s); parts.append(p); durs.append(s["dur"])
XF = 0.35; inputs = sum([["-i", p] for p in parts], []); fc = ""; prev = "[0:v]"; off = 0.0; cuts = []
for i in range(1, len(parts)):
    off += durs[i - 1] - XF; lab = f"[x{i}]"; cuts.append(off); fc += f"{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}{lab};"; prev = lab
total = off + durs[-1]
json.dump([[round(c, 3), "whoosh"] for c in cuts] + [[0.0, "pop"]], open(f"{TMP}/sfx.json", "w"))
mix = f"{TMP}/mix.wav"; subprocess.run(["python3", "-I", f"{R}/tools/neon_audio.py", f"{TMP}/sfx.json", MUS, mix, str(total)], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", mix, "-filter_complex", fc + f"[{len(parts)}:a]afade=t=out:st={total - 1.5:.2f}:d=1.5,loudnorm=I=-15:TP=-1.5[a]",
                "-map", prev, "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                "-movflags", "+faststart", "-t", f"{total:.3f}", OUT], check=True)
print(STORY, "total", round(total, 2))
