"""Compõe o reel "web de prueba": a tela renderizada (render_screen.js) vira um monitor numa mesa escura,
filmado por uma câmera 3D que se move a cada cena, com desfoque por profundidade, luz quente e as etiquetas.
Uso: compose.py PASTA_TELAS SAIDA.mp4            (vídeo sem áudio, 1080x1920@30)
     compose.py PASTA_TELAS PASTA_PREVIEW t1 t2 ...   (só quadros soltos em JPG)"""
import sys, os, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(f"{HERE}/../..")
TL = json.load(open(f"{HERE}/timeline.json")); FPS = TL["fps"]; DUR = TL["duration"]
W, H = 1080, 1920; F = 1700.0; CX, CY = W / 2, H / 2
SW, SH = 0.60, 0.375; SY0 = 0.30                       # tela: 60 x 37,5 cm, base a 30 cm da mesa
FD = f"{REPO}/assets/fonts"
CREAM = (248, 243, 237); INK = (22, 18, 19); ROSE = (214, 120, 146); ROSE_HI = (240, 146, 172); GRAY = (110, 98, 94)

def scr(px, py): return np.array([-SW / 2 + SW * px / 1600, SY0 + SH * (1 - py / 1000), 0.0])

# ---------- câmera ----------
def basis(C, T, roll=0.0):
    f = T - C; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    if roll:
        c, s = math.cos(roll), math.sin(roll); r, u = c * r + s * u, -s * r + c * u
    return r, u, f
def project(P, C, B):
    r, u, f = B; d = np.atleast_2d(P) - C
    x, y, z = d @ r, d @ u, d @ f
    return np.stack([CX + F * x / z, CY - F * y / z], 1).astype(np.float32), z
def rays(C, B):
    r, u, f = B; xs = (np.arange(W) - CX + .5) / F; ys = -(np.arange(H) - CY + .5) / F
    return xs[None, :, None] * r + ys[:, None, None] * u + f    # (H,W,3)

# ---------- texturas fixas ----------
rng = np.random.default_rng(7)
def desk_tex():
    w, h = 2400, 1500                                   # x -1.2..1.2, z -0.3..1.2 (1 px = 1 mm)
    n = cv2.resize(rng.normal(0, 1, (h // 30, w)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    n = cv2.GaussianBlur(n, (0, 0), 3, 1)
    base = np.array([24, 32, 44], np.float32)            # BGR madeira escura
    img = base + n[..., None] * np.array([4, 6, 8], np.float32)
    yy, xx = np.mgrid[0:h, 0:w]; zz = -0.3 + yy / 1000; xw = -1.2 + xx / 1000
    spill = np.exp(-((xw / 0.45) ** 2 + ((zz - 0.06) / 0.22) ** 2))      # luz da tela na mesa
    warm = np.exp(-(((xw + 0.42) / 0.25) ** 2 + ((zz - 0.30) / 0.25) ** 2))  # luz da vela
    img += spill[..., None] * np.array([38, 34, 32]) + warm[..., None] * np.array([30, 70, 120])
    return np.clip(img, 0, 255).astype(np.uint8)
def kb_tex():
    w, h = 1320, 450; im = Image.new("RGB", (w, h), (0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=(16, 16, 18))
    kw = (w - 60) / 15
    for row in range(6):
        y0 = 24 + row * 68; x = 30
        keys = [1] * 15 if row < 5 else [1.5, 1, 1.5, 6.5, 1.5, 1, 1, 1]
        for k in keys:
            x1 = x + k * kw - 8
            d.rounded_rectangle((x, y0, x1, y0 + 58), 9, fill=(34, 33, 36)); d.line((x + 6, y0 + 3, x1 - 6, y0 + 3), fill=(58, 56, 60), width=2)
            x += k * kw
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
DESK, KB = desk_tex(), kb_tex()
WALL = np.zeros((H, W, 3), np.float32)
g = np.linspace(0, 1, H)[:, None]; gx = np.linspace(-1, 1, W)[None, :]
WALL[:] = (np.array([14, 17, 22]) + (1 - g)[..., None] * np.array([6, 10, 16]) + np.exp(-((gx + .6) ** 2) / .4)[..., None] * np.array([4, 9, 16]))

def warp_quad(tex, src_w, src_h, dst, out, mask_out=None):
    src = np.float32([[0, 0], [src_w, 0], [src_w, src_h], [0, src_h]])
    M = cv2.getPerspectiveTransform(src, dst)
    im = cv2.warpPerspective(tex, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    m = cv2.warpPerspective(np.full((src_h, src_w), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
    a = (m.astype(np.float32) / 255)[..., None]
    out[:] = out * (1 - a) + im.astype(np.float32) * a
    if mask_out is not None: np.maximum(mask_out, a[..., 0], out=mask_out)
def quad_world(c0, c1, c2, c3, C, B):
    p, z = project(np.array([c0, c1, c2, c3]), C, B); return p, z

# ---------- cenas: câmera (C,T) no início/fim, força do desfoque ----------
def lerp(a, b, u): return a + (b - a) * u
def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def cam(shot, u, t):
    i = shot["id"]
    if i == "hook":
        T = scr(225, 300); C0, C1 = T + [-.07, .03, .25], T + [-.05, .02, .19]; k = 7
    elif i == "wide":
        T = scr(760, 420); C0, C1 = T + [-.24, .20, .58], T + [-.20, .17, .50]; k = 2.6
    elif i == "hover":
        T = lerp(scr(260, 330), scr(820, 330), ease(u)); C0, C1 = T + [-.20, .10, .44], T + [-.18, .09, .42]; k = 4
    elif i == "side":
        T = lerp(scr(1100, 330), scr(560, 330), u); C0, C1 = T + [.34, .02, .15], T + [.32, .02, .14]; k = 7
    elif i == "open":
        T = scr(820, 470); C0, C1 = T + [.07, .12, .66], T + [.05, .10, .56]; k = 3
    elif i == "drag":
        T = lerp(scr(500, 500), scr(620, 480), u); C0, C1 = T + [-.10, .06, .40], T + [-.08, .05, .35]; k = 4
    else:  # dos
        T = scr(800, 545); C0, C1 = T + [0, .03, .76], T + [0, .025, .70]; k = 1.2
    C = lerp(C0, C1, u)
    sh = np.array([math.sin(t * 1.7) + .5 * math.sin(t * 3.1 + 1), math.sin(t * 1.3 + 2) + .5 * math.sin(t * 2.7), 0]) * .0025
    C = C + sh; T = T + sh * .4
    focus = np.linalg.norm(T - C)
    if i == "open": focus *= lerp(.45, 1, ease(u * 2.8 / 0.6))     # entra fora de foco e foca
    if i == "hook": focus *= lerp(.8, 1, ease(u * 3))
    return C, T, k, focus

def layers_blur(img, amt):
    """Desfoque variável: mistura níveis de blur conforme amt (0 = nítido, 3+ = muito desfocado)."""
    lv = [img, cv2.GaussianBlur(img, (0, 0), 2.5)]
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    lv.append(cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.2), (W, H), interpolation=cv2.INTER_LINEAR))
    lv.append(cv2.resize(cv2.GaussianBlur(small, (0, 0), 6), (W, H), interpolation=cv2.INTER_LINEAR))
    a = np.clip(amt, 0, 3)[..., None]; out = np.zeros_like(img)
    for j in range(4):
        w = np.clip(1 - np.abs(a - j), 0, 1); out += lv[j] * w
    return out

def render_scene(screen_bgr, shot, u, t):
    C, T, k, focus = cam(shot, u, t); B = basis(C, T)
    img = WALL.copy()
    # mesa (corta o plano antes de passar por trás da câmera)
    zn = C[2] - 0.12
    p, _ = quad_world([-1.2, 0, -0.3], [1.2, 0, -0.3], [1.2, 0, zn], [-1.2, 0, zn], C, B)
    hpx = int((zn + 0.3) * 1000)
    warp_quad(DESK[:hpx], 2400, hpx, p, img)
    # suporte do monitor
    p, _ = quad_world([-.03, SY0, -.06], [.03, SY0, -.06], [.04, 0, -.06], [-.04, 0, -.06], C, B)
    cv2.fillConvexPoly(img, p.astype(np.int32), (18, 17, 16), cv2.LINE_AA)
    # teclado
    p, _ = quad_world([-.22, .012, .145], [.22, .012, .145], [.22, .012, .295], [-.22, .012, .295], C, B)
    warp_quad(KB, 1320, 450, p, img)
    # moldura e tela
    b = .012
    p, _ = quad_world([-SW / 2 - b, SY0 + SH + b, 0.002], [SW / 2 + b, SY0 + SH + b, 0.002], [SW / 2 + b, SY0 - .02, 0.002], [-SW / 2 - b, SY0 - .02, 0.002], C, B)
    cv2.fillConvexPoly(img, p.astype(np.int32), (12, 11, 11), cv2.LINE_AA)
    smask = np.zeros((H, W), np.float32)
    p, _ = quad_world([-SW / 2, SY0 + SH, 0], [SW / 2, SY0 + SH, 0], [SW / 2, SY0, 0], [-SW / 2, SY0, 0], C, B)
    tex = screen_bgr.astype(np.float32) * np.array([.93, .95, .97])   # tela levemente fria vs. quarto quente
    warp_quad(tex, 1600, 1000, p, img, smask)
    # vela (bokeh quente) e brilho
    vp, vz = project(np.array([[-.42, .06, .30], [.52, .09, .05]]), C, B)
    glow = np.zeros((H, W, 3), np.float32)
    for (x, y), z, s in zip(vp, vz, (1.0, .45)):
        if z > .05 and -600 < x < W + 600 and -600 < y < H + 600:
            r = 60 / z
            cv2.circle(glow, (int(x), int(y)), int(max(4, r * .35)), (170 * s, 225 * s, 255 * s), -1, cv2.LINE_AA)
            cv2.circle(glow, (int(x), int(y)), int(r * 2.2), (20 * s, 55 * s, 110 * s), -1, cv2.LINE_AA)
    img += cv2.GaussianBlur(glow, (0, 0), 30)
    # profundidade por pixel -> desfoque
    D = rays(C, B)
    with np.errstate(divide="ignore", invalid="ignore"):
        s_scr = -C[2] / D[..., 2]
        s_desk = -C[1] / D[..., 1]
        s_wall = (-0.7 - C[2]) / D[..., 2]
    hitz = C[2] + s_desk * D[..., 2]
    depth = np.where(smask > .01, s_scr, np.where((s_desk > 0) & (hitz > -0.3), s_desk, np.where(s_wall > 0, s_wall, 5)))
    amt = k * np.abs(1 - focus / np.clip(depth, .02, 50))
    img = layers_blur(img, amt.astype(np.float32))
    # bloom, grade quente, vinheta, grão
    br = np.clip(img - 170, 0, None)
    img += cv2.GaussianBlur(cv2.resize(br, (W // 4, H // 4)), (0, 0), 10).repeat(4, 0).repeat(4, 1)[:H, :W] * .35
    img *= np.array([.94, 1.0, 1.05])
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - .42 * (((xx - CX) / W) ** 2 * 1.6 + ((yy - CY) / H) ** 2 * 1.3)
    img *= v[..., None]
    img += rng.normal(0, 3.2, (H, W, 1)).astype(np.float32)
    return np.clip(img, 0, 255).astype(np.uint8)

# ---------- etiquetas ----------
def font(n, s): return ImageFont.truetype(f"{FD}/{n}", s)
PS = font("poppins-latin-600-normal.woff", 46); PB = font("poppins-latin-700-normal.woff", 74)
def caption(parts, big=False):
    a, b = parts; f = PB if big else PS
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    wa = d0.textlength(a + " ", font=f); wb = d0.textlength(b, font=f); tw = wa + wb
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if big:
        lines = [(a, None), (b, ROSE_HI)]; y = 120
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        for txt, col in lines:
            ds.text((W / 2, y), txt, font=f, fill=(0, 0, 0, 200), anchor="mm"); y += 96
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); y = 120
        for txt, col in lines:
            d.text((W / 2, y), txt, font=f, fill=(col or (255, 255, 255)) + (255,), anchor="mm"); y += 96
        return im
    ph, pw = 92, tw + 64; x0 = (W - pw) / 2; y0 = 160
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 6, x0 + pw, y0 + ph + 6), 24, fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), 24, fill=(30, 28, 29, 226))
    tx = (W - tw) / 2; cy = y0 + ph / 2 + 2
    d.text((tx, cy), a, font=f, fill=(255, 255, 255, 255), anchor="lm"); d.text((tx + wa, cy), b, font=f, fill=ROSE_HI + (255,), anchor="lm")
    return im
CAPS = {s["id"]: caption(s["cap"], s["id"] == "dos") for s in TL["shots"] if "cap" in s}
def put_caption(frame, cap, age):
    k = ease(age / 0.22); sc = .9 + .1 * k
    c = cap.resize((int(W * sc), int(cap.height * sc)), Image.LANCZOS) if sc < .999 else cap
    arr = np.array(c).astype(np.float32); al = arr[..., 3:] / 255 * k
    x0 = (W - c.width) // 2; y0 = int(70 + (1 - sc) * 180)
    roi = frame[y0:y0 + c.height, x0:x0 + c.width].astype(np.float32)
    rgb = arr[..., :3][..., ::-1]
    frame[y0:y0 + c.height, x0:x0 + c.width] = np.clip(roi * (1 - al) + rgb * al, 0, 255).astype(np.uint8)

# ---------- cartela final ----------
def end_card():
    SER = font("playfair-display-latin-600-italic.woff", 52); BTN = font("poppins-latin-600-normal.woff", 44); SM = font("playfair-display-latin-600-italic.woff", 44)
    im = Image.new("RGB", (W, H), CREAM); gm = Image.new("L", (W, H), 0); ImageDraw.Draw(gm).ellipse((W / 2 - 560, 380, W / 2 + 560, 1500), fill=90)
    im = Image.composite(Image.new("RGB", (W, H), (236, 224, 210)), im, gm.filter(ImageFilter.GaussianBlur(200))).convert("RGBA")
    m = Image.open(f"{REPO}/assets/logo_bblips_mask.png").getchannel("A"); lw = 560; m = m.resize((lw, int(m.height * lw / m.width)), Image.LANCZOS)
    logo = Image.new("RGBA", m.size, INK + (255,)); logo.putalpha(m); im.alpha_composite(logo, ((W - lw) // 2, 470))
    d = ImageDraw.Draw(im); d.text((W / 2, 1110), "Bruna Borges · especialista en labios", font=SER, fill=INK, anchor="mm")
    d.rounded_rectangle((W / 2 - 250, 1210, W / 2 + 250, 1316), radius=53, fill=INK); d.text((W / 2, 1265), "Reserva tu cita", font=BTN, fill=CREAM, anchor="mm")
    d.text((W / 2, 1400), "Te esperamos", font=SM, fill=ROSE, anchor="mm")
    return cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR)
END = end_card()

def shot_at(t):
    for s in TL["shots"]:
        if s["t0"] <= t < s["t1"]: return s
    return TL["shots"][-1]
_last = {}
def frame_at(fi, sdir):
    t = fi / FPS; s = shot_at(t)
    if s["id"] == "end":
        u = (t - s["t0"]) / (s["t1"] - s["t0"]); zoom = 1.04 - .04 * ease(u * 1.5)
        M = cv2.getRotationMatrix2D((CX, CY), 0, zoom); f = cv2.warpAffine(END, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        a = ease((t - s["t0"]) / .3)
        if a < 1 and "prev" in _last: f = (f * a + _last["prev"] * (1 - a)).astype(np.uint8)
        return f
    p = f"{sdir}/s_{fi:04d}.png"
    if not os.path.exists(p): p = f"{sdir}/s_{fi - fi % 2:04d}.png"
    scr_img = cv2.imread(p)
    u = (t - s["t0"]) / (s["t1"] - s["t0"])
    f = render_scene(scr_img, s, u, t)
    put_caption(f, CAPS[s["id"]], t - s["t0"])
    _last["prev"] = f.astype(np.float32)
    return f

if __name__ == "__main__":
    sdir, out = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3:
        os.makedirs(out, exist_ok=True)
        for ts in sys.argv[3:]:
            fi = int(round(float(ts) * FPS)); cv2.imwrite(f"{out}/c_{float(ts):05.2f}.jpg", frame_at(fi, sdir), [cv2.IMWRITE_JPEG_QUALITY, 88])
    else:
        n = int(round(DUR * FPS))
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for fi in range(n):
            ff.stdin.write(frame_at(fi, sdir).tobytes())
            if fi % 60 == 0: print(f"{fi}/{n}", file=sys.stderr, flush=True)
        ff.stdin.close(); ff.wait()
