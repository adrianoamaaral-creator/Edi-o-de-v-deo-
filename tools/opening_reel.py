"""Reel "Buenos días desde BBLips": fachada -> chaves -> grade -> porta -> interior -> foto da Bruna -> cartela.
Gera os textos (PNG) nas cores da marca e monta tudo com ffmpeg.
Uso: opening_reel.py FONTS_DIR REPO_DIR SAIDA.mp4 MUSICA.wav"""
import sys, os, subprocess, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD, R, OUT, MUS = sys.argv[1:5]; A = f"{R}/assets/apertura"; TMP = os.path.dirname(OUT) + "/_reel_tmp"; os.makedirs(TMP, exist_ok=True)
W, H = 1080, 1920; CREAM = (248, 243, 237); INK = (22, 18, 19); ROSE = (214, 120, 146); GRAY = (110, 98, 94)
def F(n, s): return ImageFont.truetype(f"{FD}/{n}", s)
def SER(s):
    f = F("PlayfairDisplay-Italic%5Bwght%5D.ttf", s); f.set_variation_by_axes([600]); return f
PB = lambda s: F("Poppins-Bold.ttf", s); PM = lambda s: F("Poppins-Medium.ttf", s); MONO = lambda s: F("SpaceMono-Bold.ttf", s)

def card(lines, y, path, w=None):
    """lines: [(texto, fonte, cor, espaçamento_letras)] — card creme centralizado com sombra suave."""
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    def tw(t, f, tr): return sum(d0.textlength(c, font=f) + tr for c in t) - tr if tr else d0.textlength(t, font=f)
    hs = [f.size * 1.32 for _, f, _, _ in lines]; cw = w or int(max(tw(t, f, tr) for t, f, _, tr in lines) + 120); ch = int(sum(hs) + 70)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0 = (W - cw) // 2; ImageDraw.Draw(sh).rounded_rectangle((x0, y + 10, x0 + cw, y + ch + 10), radius=36, fill=(60, 40, 30, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y, x0 + cw, y + ch), radius=36, fill=CREAM + (240,))
    cy = y + 35
    for (t, f, col, tr), h in zip(lines, hs):
        x = (W - tw(t, f, tr)) / 2
        if t.startswith("● "):
            d.ellipse((x - 2, cy + h / 2 - 9, x + 14, cy + h / 2 + 7), fill=ROSE + (255,)); t = "  " + t[2:]
        if tr:
            for c in t: d.text((x, cy + h / 2), c, font=f, fill=col + (255,), anchor="lm"); x += d0.textlength(c, font=f) + tr
        else: d.text((W / 2, cy + h / 2), t, font=f, fill=col + (255,), anchor="mm")
        cy += h
    im.save(path)

# textos por cena
card([("● BUENOS DÍAS DESDE", MONO(30), GRAY, 6), ("BBLips Estética", SER(84), INK, 0)], 300, f"{TMP}/t1.png")
card([("Abriendo las puertas…", SER(76), INK, 0)], 300, f"{TMP}/t2.png")
card([("…de tu clínica", SER(76), INK, 0), ("de estética avanzada", PM(40), GRAY, 0)], 300, f"{TMP}/t3.png")
card([("● BIENVENIDA", MONO(30), GRAY, 6), ("Tu espacio de belleza", SER(72), INK, 0)], 300, f"{TMP}/t4.png")
card([("Lista para recibirte", SER(78), INK, 0), ("Bruna Borges · especialista en labios", PM(36), GRAY, 0)], 1460, f"{TMP}/t5.png")
# cartela final
im = Image.new("RGB", (W, H), CREAM); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((W / 2 - 560, 380, W / 2 + 560, 1500), fill=90)
im = Image.composite(Image.new("RGB", (W, H), (236, 224, 210)), im, g.filter(ImageFilter.GaussianBlur(200))).convert("RGBA")
m = Image.open(f"{R}/assets/logo_bblips_mask.png").getchannel("A"); lw = 560; m = m.resize((lw, int(m.height * lw / m.width)), Image.LANCZOS)
logo = Image.new("RGBA", m.size, INK + (255,)); logo.putalpha(m); im.alpha_composite(logo, ((W - lw) // 2, 470))
d = ImageDraw.Draw(im); d.text((W / 2, 1110), "Bruna Borges · especialista en labios", font=SER(50), fill=INK, anchor="mm")
d.rounded_rectangle((W / 2 - 250, 1210, W / 2 + 250, 1316), radius=53, fill=INK); d.text((W / 2, 1263), "Reserva tu cita", font=PB(44), fill=CREAM, anchor="mm")
d.text((W / 2, 1400), "Te esperamos", font=SER(44), fill=ROSE, anchor="mm")
im.convert("RGB").save(f"{TMP}/end.png")

V1 = f"{A}/fachada_llaves.mov"; V2 = f"{A}/puerta_interior.mov"; PH = f"{A}/bruna_espejo.jpg"
LOOK = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,eq=contrast=1.04:saturation=1.06:brightness=0.01,colorbalance=rs=0.02:bs=-0.02,unsharp=5:5:0.6,setsar=1,format=yuv420p"
# (arquivo, início, fim, velocidade, texto, entrada_texto)
SEGS = [(V1, 0.0, 1.6, 0.8, "t1", 0.15), (V1, 2.6, 7.4, 1.6, "t2", 0.3), (V1, 9.2, 14.7, 1.6, "t3", 0.3), (V2, 0.0, 7.2, 1.15, "t4", 4.2)]
XF = 0.3; parts = []; durs = []
def run(cmd): subprocess.run(cmd, check=True)
for i, (src, a, b, sp, txt, tin) in enumerate(SEGS):
    d = (b - a) / sp; out = f"{TMP}/s{i}.mp4"; durs.append(d)
    fc = f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{sp},{LOOK}[v];[1:v]format=rgba,fade=t=in:st={tin}:d=0.35:alpha=1[t];[v][t]overlay=0:0:enable='gte(t,{tin})',format=yuv420p[o]"
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-loop", "1", "-t", str(d), "-i", f"{TMP}/{txt}.png", "-filter_complex", fc, "-map", "[o]", "-an", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-t", str(d), out])
    parts.append(out)
# foto da Bruna com zoom lento
d = 3.8; durs.append(d); out = f"{TMP}/s4.mp4"
fc = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,scale=2160:3840,zoompan=z='1+0.06*on/{int(d*30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(d*30)}:s=1080x1920:fps=30,"
      f"eq=contrast=1.03:saturation=1.04,setsar=1,format=yuv420p[v];[1:v]format=rgba,fade=t=in:st=0.5:d=0.4:alpha=1[t];[v][t]overlay=0:0:enable='gte(t,0.5)',format=yuv420p[o]")
run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", PH, "-loop", "1", "-t", str(d), "-i", f"{TMP}/t5.png", "-filter_complex", fc, "-map", "[o]", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-t", str(d), out]); parts.append(out)
d = 3.6; durs.append(d); out = f"{TMP}/s5.mp4"
run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", f"{TMP}/end.png", "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-t", str(d), out]); parts.append(out)
# encadeia com crossfade
inputs = sum([["-i", p] for p in parts], []); fc = ""; prev = "[0:v]"; off = 0.0; cuts = []
for i in range(1, len(parts)):
    off += durs[i - 1] - XF; lab = f"[x{i}]"; cuts.append(off)
    fc += f"{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}{lab};"; prev = lab
total = off + durs[-1]
fc = fc.rstrip(";")
mix = f"{TMP}/mix.wav"
sfx = [[round(c, 3), "whoosh"] for c in cuts]; json.dump(sfx, open(f"{TMP}/sfx.json", "w"))
run(["python3", "-I", f"{R}/tools/neon_audio.py", f"{TMP}/sfx.json", MUS, mix, str(total)])
run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", mix, "-filter_complex", fc + f";[{len(parts)}:a]afade=t=out:st={total-1.5:.2f}:d=1.5,loudnorm=I=-15:TP=-1.5[a]",
     "-map", prev, "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{total:.3f}", OUT])
print("total", round(total, 2), "cortes", [round(c, 2) for c in cuts])
