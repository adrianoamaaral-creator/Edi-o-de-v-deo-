"""Reel 9:16 a partir do carrossel 'A mãe dos noivos não é madrinha'.
Cada slide (4:5) fica centralizado na área segura do feed (y 285-1635), com zoom lento,
transição suave e barra de progresso no topo.
Uso: video_paletas.py SAIDA.mp4 [--narrado DURS separados por vírgula]"""
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BG = (247, 242, 236); ACC = (164, 44, 86); LINE = (206, 188, 180)
DURS = [4.0, 11.0, 4.2, 4.2, 4.2, 4.2, 4.2, 4.2, 7.5, 6.5]
args = sys.argv[1:]; out = args[0]
if "--narrado" in args: DURS = [float(x) for x in args[args.index("--narrado") + 1].split(",")]
tmp = tempfile.mkdtemp()
subprocess.run([sys.executable, os.path.join(HERE, "carrossel_paletas.py"), tmp], check=True, env={**os.environ, "CARROSSEL_VIDEO": "1"})
slides = [Image.open(os.path.join(tmp, f"{i:02d}.png")).convert("RGB") for i in range(1, 11)]
SW, SH = slides[0].size  # 2160x2700
Y0 = 285; XF = 0.35  # duração do fade
starts = [sum(DURS[:i]) for i in range(len(DURS))]; TOT = sum(DURS)
def ease(t): return t * t * (3 - 2 * t)
def frame_of(i, lt):
    z = 1.0 + 0.035 * (lt / DURS[i])            # zoom lento
    cw, ch = SW / z, SH / z; x0 = (SW - cw) / 2; y0 = (SH - ch) / 2
    return slides[i].resize((1080, 1350), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch), reducing_gap=2.0)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
N = int(round(TOT * FPS))
for f in range(N):
    t = f / FPS
    i = max(k for k in range(len(DURS)) if starts[k] <= t + 1e-9); lt = t - starts[i]
    canvas = Image.new("RGB", (W, H), BG)
    cur = frame_of(i, lt)
    if i > 0 and lt < XF:  # transição: novo slide entra deslizando e em fade sobre o anterior
        a = ease(lt / XF); prev = frame_of(i - 1, DURS[i - 1])
        canvas.paste(prev, (0, Y0))
        layer = Image.new("RGB", (W, H), BG); layer.paste(cur, (int((1 - a) * 60), Y0))
        canvas = Image.blend(canvas, layer, a)
    else:
        canvas.paste(cur, (0, Y0))
    d = ImageDraw.Draw(canvas)
    # barra de progresso (10 segmentos) acima do slide
    gx, gw, gy = 60, (W - 120 - 9 * 10) / 10, 232
    for k in range(10):
        x = gx + k * (gw + 10)
        d.rounded_rectangle((x, gy, x + gw, gy + 6), radius=3, fill=LINE)
        p = 1.0 if k < i else (min(1.0, lt / DURS[i]) if k == i else 0.0)
        if p > 0: d.rounded_rectangle((x, gy, x + max(6, gw * p), gy + 6), radius=3, fill=ACC)
    ff.stdin.write(canvas.tobytes())
ff.stdin.close(); ff.wait()
print("ok", TOT)
