"""Reel de Navidad BBLips (mismo estilo del reel de Natal de la Flor de Lótus: fotos con Ken Burns,
título en letra cursiva, brillos cayendo y música navideña suave) — todo en español.
Uso: navidad_bblips.py SALIDA.mp4 [--preview DIR] [--voz AUDIO.m4a]"""
import sys, os, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

OUT = sys.argv[1]
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(R, "assets"); FD = os.path.join(A, "fonts")
W, H, FPS, XF = 1080, 1920, 30, 0.35
CREAM = (250, 245, 239); BEIGE = (236, 222, 204); BLUSH = (244, 196, 202); ROSE_D = (176, 72, 104); INK = (22, 18, 19)

def corm(sz, w=400, it=False):
    f = ImageFont.truetype(os.path.join(FD, "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
def script(s): return ImageFont.truetype(os.path.join(FD, "GreatVibes-Regular.ttf"), s)
def inter(s): return ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", s)
def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def spaced(d, y, t, f, col, sp):
    tw = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = W / 2 - tw / 2
    for c in t: d.text((x, y), c, font=f, fill=col); x += d.textlength(c, font=f) + sp

BOTTOM = 1470  # último texto termina aquí (zona segura de Instagram)
def layer(lines):
    hs = {"kick": 70, "script": 180, "script_big": 230, "sub": 78}
    y = BOTTOM - sum(hs[k] for k, _ in lines) + 22
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for kind, t in lines:
        if kind == "kick": spaced(d, y, t, inter(25), BEIGE + (255,), 10); y += 70
        elif kind == "script": y += 150; d.text((W / 2, y), t, font=script(165), fill=BLUSH + (255,), anchor="ms"); y += 30
        elif kind == "script_big": y += 200; d.text((W / 2 - 12, y), t, font=script(215), fill=BLUSH + (255,), anchor="ms"); y += 30
        elif kind == "sub": y += 56; d.text((W / 2, y), t, font=corm(54, 500, True), fill=CREAM + (245,), anchor="ms"); y += 22
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.7)))
    sh.alpha_composite(L); return sh

# duraciones sincronizadas con assets/narracion_navidad.m4a (voz entra 0,5 s después; cada escena cambia 0,3 s antes de la frase)
# (foto, rotación CCW, duración, (cx, cy, h) inicio, (cx, cy, h) fin, líneas)
SHOTS = [
 ("bruna/bruna_hyaluron_pen.jpg", 0, 3.38, (.50, .42, 1.0), (.50, .36, .80), [("kick", "BBLIPS · 2026"), ("script_big", "Gracias"), ("sub", "por un año tan especial")]),
 ("drive_hidragloss/hg_0522.jpg", 0, 4.68, (.50, .50, 1.0), (.55, .45, .82), [("kick", "EN NUESTRA CLÍNICA"), ("script", "Con cariño"), ("sub", "abrimos cada día para ti")]),
 ("drive_hidragloss/hg_0525.jpg", 0, 3.35, (.50, .55, 1.0), (.50, .60, .80), [("kick", "CADA DETALLE"), ("script", "Pensado"), ("sub", "solo para ti")]),
 ("drive_hidragloss/hg_0544.jpg", 90, 3.84, (.50, .50, 1.0), (.50, .52, .90), [("kick", "HIDRAGLOSS"), ("script", "Glow"), ("sub", "labios suaves y jugosos")]),
 ("drive_hyaluronpen/hp_4210.jpg", 90, 4.90, (.553, .50, 1.0), (.553, .45, .80), [("kick", "HYALURON PEN"), ("script", "Natural"), ("sub", "resultados que dan confianza")]),
 ("drive_hidragloss/hg_0637.jpg", 0, 4.43, (.50, .45, 1.0), (.50, .40, .82), [("kick", "A CADA CLIENTA"), ("script", "Confianza"), ("sub", "gracias por elegirnos")]),
 ("drive_hidragloss/hg_b8d7.mp4@2.0-5.95", 0, 6.00, (.56, .56, .88), (.60, .54, .80), [("kick", "25 DE DICIEMBRE"), ("script", "Feliz Navidad"), ("sub", "llena de luz, amor y familia")]),
 ("drive_hyaluronpen/hp_4130.jpg", 90, 7.05, (.50, .50, 1.0), (.52, .52, .84), [("kick", "QUE LLEGUE 2027"), ("script", "Nuevos sueños"), ("sub", "y aquí estaremos para cuidarte")]),
]
OUTRO = float(os.environ.get("OUTRO", "5.5"))  # con voz: 7.4 (el cierre acompaña "Feliz Navidad… con cariño")

_cache = {}
def clip_frames(p):
    """'video.mp4@2.0-5.95': decodifica el trecho (resolución original) en una lista de imágenes"""
    if p not in _cache:
        f, _, rg = p.partition("@"); t0, t1 = map(float, rg.split("-"))
        cmd = ["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", os.path.join(A, f), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", os.path.join(A, f)], capture_output=True, text=True).stdout.split(","))
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout; n = len(raw) // (w * h * 3)
        _cache[p] = [ImageEnhance.Color(Image.frombuffer("RGB", (w, h), raw[i * w * h * 3:(i + 1) * w * h * 3], "raw", "RGB", 0, 1)).enhance(1.05) for i in range(n)]
    return _cache[p]
def photo(p, rot, u=0.0):
    if "@" in p:  # clip en cámara lenta: recorre el trecho entero a lo largo de la escena
        fr = clip_frames(p); return fr[min(len(fr) - 1, int(u * len(fr)))]
    k = (p, rot)
    if k not in _cache:
        im = ImageOps.exif_transpose(Image.open(os.path.join(A, p))).convert("RGB")
        if rot: im = im.rotate(rot, expand=True)
        im = ImageEnhance.Color(im).enhance(1.05); _cache[k] = ImageEnhance.Contrast(im).enhance(1.04)
    return _cache[k]

GRAD = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _g = ImageDraw.Draw(GRAD)
for y in range(H):
    k = max(0.0, min(1.0, (y - 900) / 600)); top = max(0.0, 1 - y / 260)
    _g.line((0, y, W, y), fill=(14, 10, 11, int(195 * k ** 1.2 + 90 * top ** 1.6)))
LAYERS = [layer(s[5]) for s in SHOTS]

def shot_frame(i, lt):
    p, rot, dur, a, b, _ = SHOTS[i]; im = photo(p, rot, max(0.0, min(1.0, lt / (dur + XF)))); pw, ph = im.size
    u = max(0.0, min(1.0, lt / (dur + XF))); u = u * u * (3 - 2 * u)
    cx, cy, h = [a[j] + (b[j] - a[j]) * u for j in range(3)]
    ch = h * ph; cw = ch * W / H
    if cw > pw: cw = pw; ch = cw * H / W
    x0 = min(max(cx * pw - cw / 2, 0), pw - cw); y0 = min(max(cy * ph - ch / 2, 0), ph - ch)
    fr = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")
    fr.alpha_composite(GRAD)
    al = min(ease((lt - 0.25) / 0.6), 1 - ease((lt - (dur - 0.35)) / 0.35))
    if al > 0:
        La = LAYERS[i].copy(); La.putalpha(LAYERS[i].getchannel("A").point(lambda v: int(v * al)))
        fr.alpha_composite(La, (0, int(28 * (1 - al))))
    return fr.convert("RGB")

# ---------- cierre: fondo claro, logo, "Feliz Navidad" ----------
LOGO_M = Image.open(os.path.join(A, "logo_bblips_mask.png")).getchannel("A")
LW = 470; LOGO_M = LOGO_M.resize((LW, int(LOGO_M.height * LW / LOGO_M.width)), Image.LANCZOS)
LOGO = Image.new("RGBA", LOGO_M.size, INK + (255,)); LOGO.putalpha(LOGO_M)
OBG = Image.new("RGB", (W, H)); _o = ImageDraw.Draw(OBG)
for y in range(H):
    k = y / H; _o.line((0, y, W, y), fill=tuple(int(CREAM[j] * (1 - k) + BEIGE[j] * k) for j in range(3)))
def fade_in(im, a):
    o = im.copy(); o.putalpha(im.getchannel("A").point(lambda v: int(v * a))); return o
def outro_frame(t):
    f = OBG.convert("RGBA")
    f.alpha_composite(fade_in(LOGO, ease(t / 0.7)), ((W - LW) // 2, int(420 + 20 * (1 - ease(t / 0.7)))))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text((W / 2 - 10, 1060), "Feliz Navidad", font=script(150), fill=ROSE_D + (255,), anchor="ms")
    d.text((W / 2, 1150), "y un próspero 2027", font=corm(58, 500, True), fill=INK + (255,), anchor="ms")
    d.line((W / 2 - 60, 1215, W / 2 + 60, 1215), fill=ROSE_D + (200,), width=2)
    spaced(d, 1250, "CON CARIÑO, BRUNA BORGES", inter(25), (110, 98, 94, 255), 8)
    spaced(d, 1300, "Y TODO EL EQUIPO BBLIPS", inter(25), (110, 98, 94, 255), 8)
    a = ease((t - 0.5) / 0.8); f.alpha_composite(fade_in(L, a), (0, int(24 * (1 - a))))
    return f.convert("RGB")

starts, t = [], 0.0
for s in SHOTS: starts.append(t); t += s[2]
OUT_START = t; TOTAL = t + OUTRO
def frame(T):
    for i in range(len(SHOTS)):
        if starts[i] <= T < starts[i] + SHOTS[i][2]: return shot_frame(i, T - starts[i])
    return outro_frame(T - OUT_START)
def frame_x(T):
    base = frame(T)
    for i in range(len(SHOTS)):
        e0 = starts[i] + SHOTS[i][2]
        if e0 <= T < e0 + XF: return Image.blend(shot_frame(i, T - starts[i]), base, (T - e0) / XF)
    return base

_rng = random.Random(11)
SPARK = [(_rng.random(), _rng.random(), _rng.uniform(2, 6), _rng.uniform(0.2, 0.6), _rng.random() * 6.28, _rng.uniform(0.6, 1.6), _rng.random() < 0.3) for _ in range(70)]
def fx(img, T):
    dark = T < OUT_START
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for x0, y0, r, sp, ph, tw, pink in SPARK:
        x = (x0 * W + 25 * math.sin(T * 0.6 + ph)) % W; y = (y0 * H + T * sp * 90) % H
        a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(T * 2.2 * tw + ph))
        core = ((255, 214, 222) if pink else (255, 236, 200)) if dark else ((214, 150, 160) if pink else (205, 168, 110))
        d.ellipse((x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2), fill=core + (int(40 * a),))
        d.ellipse((x - r, y - r, x + r, y + r), fill=core + (int(200 * a),))
        if r > 4.8:
            d.line((x - r * 3, y, x + r * 3, y), fill=core + (int(170 * a),), width=2)
            d.line((x, y - r * 3, x, y + r * 3), fill=core + (int(170 * a),), width=2)
    out = img.convert("RGBA"); out.alpha_composite(L.filter(ImageFilter.GaussianBlur(0.8))); return out.convert("RGB")

if "--preview" in sys.argv:
    pd = sys.argv[sys.argv.index("--preview") + 1]; os.makedirs(pd, exist_ok=True)
    th = [fx(shot_frame(i, SHOTS[i][2] * 0.6), starts[i] + 2) for i in range(len(SHOTS))] + [fx(outro_frame(4.5), OUT_START + 4.5)]
    sh = Image.new("RGB", (270 * 5, 480 * 2), "white"); dd = ImageDraw.Draw(sh)
    for k, x in enumerate(th):
        x = x.resize((270, 480)); sh.paste(x, (270 * (k % 5), 480 * (k // 5)))
        X, Y = 270 * (k % 5), 480 * (k // 5)
        dd.line((X, Y + 55, X + 270, Y + 55), fill="red"); dd.line((X, Y + 375, X + 270, Y + 375), fill="red")
    sh.save(os.path.join(pd, "navidad.jpg"), quality=85); print(f"{TOTAL:.2f}"); sys.exit()

# ---------- video + música (Jingle Bells calmo, Kevin MacLeod, CC-BY) ----------
VID = OUT + ".v.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", VID], stdin=subprocess.PIPE)
for n in range(int(TOTAL * FPS)): p.stdin.write(fx(frame_x(n / FPS), n / FPS).tobytes())
p.stdin.close(); p.wait()
MUS = os.path.join(A, "musicas", "Kevin_MacLeod_Jingle_Bells_Calm.mp3")
voz = sys.argv[sys.argv.index("--voz") + 1] if "--voz" in sys.argv else None
fo = f"afade=t=in:d=0.6,afade=t=out:st={TOTAL - 2.0:.2f}:d=2.0"
if voz:
    VCH = "highpass=f=80,afftdn=nf=-25,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=3"
    fc = (f"[1:a]atrim=0:{TOTAL:.2f},volume=0.30,{fo}[m];[2:a]adelay=500|500,{VCH},apad,atrim=0:{TOTAL:.2f},asplit[v][sc];"
          f"[m][sc]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=400[md];[md][v]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    ins = ["-i", MUS, "-i", voz]
else:
    fc = f"[1:a]atrim=0:{TOTAL:.2f},{fo},loudnorm=I=-16:TP=-1.5:LRA=11[a]"; ins = ["-i", MUS]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VID] + ins + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT], check=True)
os.remove(VID); print(f"{TOTAL:.2f}")
