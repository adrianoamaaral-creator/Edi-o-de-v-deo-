"""Story de fim de ano (1080x1920): vídeo da cliente + 'Obrigada por 2026' / 'Te esperamos em 2027' + cartão final com logo.
Textos fora das faixas de interface do Story (y < 250 e y > 1580).
Uso: story_2027.py SAIDA.mp4"""
import sys, os, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets"); F = os.path.join(A, "fonts")
W, H, FPS = 1080, 1920, 30
GOLD, WHITE, ROSE = (238, 214, 168), (252, 248, 244), (240, 184, 182)
SRC = os.path.join(A, "flor_de_lotus", "videos", "karyna_vermelho.mov")
OUT = sys.argv[1]
def corm(sz, w=400, it=False):
    f = ImageFont.truetype(os.path.join(F, "CormorantGaramond-Italic[wght].ttf" if it else "CormorantGaramond[wght].ttf"), sz)
    f.set_variation_by_axes([w]); return f
def script(s): return ImageFont.truetype(os.path.join(F, "GreatVibes-Regular.ttf"), s)
INTER = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 28)
def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

def card(lines):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for kind, t, y in lines:
        if kind == "kick":
            tw = sum(d.textlength(c, font=INTER) + 11 for c in t) - 11; x = W / 2 - tw / 2
            for c in t: d.text((x, y), c, font=INTER, fill=ROSE + (255,)); x += d.textlength(c, font=INTER) + 11
        elif kind in ("script", "script_m"): d.text((W / 2 - 10, y), t, font=script(170 if kind == "script" else 140), fill=GOLD + (255,), anchor="ms")
        elif kind == "title": d.text((W / 2, y), t, font=corm(96, 500), fill=WHITE + (255,), anchor="ms")
        elif kind == "sub": d.text((W / 2, y), t, font=corm(52, 500, True), fill=WHITE + (240,), anchor="ms")
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.65)))
    sh.alpha_composite(L); return sh
T1 = card([("kick", "FLOR DE LÓTUS", 1080), ("script", "Obrigada", 1290), ("title", "por 2026", 1395), ("sub", "cada prova, cada sorriso, cada festa", 1475)])
T2 = card([("kick", "NOVO ANO, NOVAS FESTAS", 1080), ("script", "Te esperamos", 1290), ("title", "em 2027", 1395), ("sub", "com novidades para os seus momentos", 1475)])
lg = Image.open(os.path.join(A, "flor_de_lotus", "logo_alpha.png")).convert("RGBA"); lw = 640; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
T3 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); T3.alpha_composite(lg, ((W - lw) // 2, 640))
T3.alpha_composite(card([("script_m", "Feliz Ano Novo!", 1020), ("sub", "obrigada por estar com a gente", 1110), ("kick", "AGENDE SUA PROVA", 1260), ("title", "", 0)]))
_d = ImageDraw.Draw(T3); _d.text((W / 2, 1360), "(61) 99255-1874", font=corm(70, 500), fill=WHITE + (255,), anchor="ms")
_d.text((W / 2, 1430), "@flordelotusvestidos", font=corm(46, 500, True), fill=ROSE + (255,), anchor="ms")
_d.line((W / 2 - 160, 1185, W / 2 + 160, 1185), fill=GOLD + (170,), width=2)

GRAD = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(GRAD)
for y in range(H):
    k = max(0.0, min(1.0, (y - 900) / 560)); g.line((0, y, W, y), fill=(14, 6, 10, int(200 * k ** 1.2)))
rng = random.Random(7)
SPARK = [(rng.random(), rng.random(), rng.uniform(2, 6), rng.uniform(0.2, 0.6), rng.random() * 6.28, rng.uniform(0.6, 1.6)) for _ in range(70)]
def sparkle(img, T):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for x0, y0, r, sp, ph, tw in SPARK:
        x = (x0 * W + 25 * math.sin(T * 0.6 + ph)) % W; y = (y0 * H + T * sp * 90) % H
        a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(T * 2.2 * tw + ph))
        d.ellipse((x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2), fill=(255, 220, 160, int(40 * a)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 238, 200, int(200 * a)))
        if r > 4.8:
            d.line((x - r * 3, y, x + r * 3, y), fill=(255, 240, 210, int(170 * a)), width=2); d.line((x, y - r * 3, x, y + r * 3), fill=(255, 240, 210, int(170 * a)), width=2)
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(0.8)))
def with_alpha(L, a, dy=0):
    Lc = L.copy(); Lc.putalpha(L.getchannel("A").point(lambda v: int(v * a))); out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(Lc, (0, dy)); return out

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},eq=saturation=1.05:contrast=1.03",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
N = W * H * 3; n = 0; last = None
while True:
    b = dec.stdout.read(N)
    if len(b) < N: break
    T = n / FPS; fr = Image.frombuffer("RGB", (W, H), b, "raw", "RGB", 0, 1).convert("RGBA"); last = fr.copy()
    fr.alpha_composite(GRAD)
    a1 = min(ease((T - 0.3) / 0.6), 1 - ease((T - 3.7) / 0.4)); a2 = min(ease((T - 4.3) / 0.6), 1 - ease((T - 7.8) / 0.45))
    if a1 > 0: fr.alpha_composite(with_alpha(T1, a1, int(26 * (1 - a1))))
    if a2 > 0: fr.alpha_composite(with_alpha(T2, a2, int(26 * (1 - a2))))
    sparkle(fr, T); enc.stdin.write(fr.convert("RGB").tobytes()); n += 1
TV = n / FPS
bg = last.convert("RGB").filter(ImageFilter.GaussianBlur(28)).convert("RGBA")
bg.alpha_composite(Image.new("RGBA", (W, H), (22, 8, 14, 175)))
for k in range(int(4.3 * FPS)):
    T = TV + k / FPS; u = k / FPS
    fr = Image.blend(last.convert("RGB"), bg.convert("RGB"), ease(u / 0.6)).convert("RGBA")
    a = ease((u - 0.35) / 0.7); fr.alpha_composite(with_alpha(T3, a, int(22 * (1 - a))))
    sparkle(fr, T)
    if u > 3.6: fr = Image.blend(fr.convert("RGB"), Image.new("RGB", (W, H), (0, 0, 0)), ease((u - 3.6) / 0.7) * 0.0).convert("RGBA")
    enc.stdin.write(fr.convert("RGB").tobytes())
enc.stdin.close(); enc.wait(); print(f"{TV + 4.3:.2f}")
