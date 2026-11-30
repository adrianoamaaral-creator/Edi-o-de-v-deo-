"""Funções de desenho compartilhadas pelos animadores do canal infantil (supersampling, contorno, textos, easing)."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

SS = 2
WHITE, INK = (255, 255, 255), (40, 34, 52)
FONT_DIR = "."

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_io(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def back(x, c=1.9):
    x = min(max(x, 0), 1); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k
def lerp2(p, q, k): return (lerp(p[0], q[0], k), lerp(p[1], q[1], k))

class Tela:
    """Desenha em 2x e reduz no final (bordas suaves). Coordenadas em unidades 1x; (ox, oy) desloca a origem."""
    def __init__(s, w, h, k=1.0, ox=0, oy=0):
        s.k = k * SS; s.ox, s.oy = ox, oy; s.w, s.h = int(w * k), int(h * k)
        s.im = Image.new("RGBA", (s.w * SS, s.h * SS), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def P(s, x, y): return ((x - s.ox) * s.k, (y - s.oy) * s.k)
    def box(s, x0, y0, x1, y1): return [*s.P(x0, y0), *s.P(x1, y1)]
    def _tr(s, fill): return fill is not None and len(fill) == 4 and fill[3] < 255
    def _layer(s): return Image.new("RGBA", s.im.size, (0, 0, 0, 0))
    def ell(s, cx, cy, rx, ry, fill, out=None, w=0):
        if s._tr(fill):
            lay = s._layer(); ImageDraw.Draw(lay).ellipse(s.box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill); s.im.alpha_composite(lay); return
        s.d.ellipse(s.box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill, outline=out, width=int(w * s.k))
    def poly(s, pts, fill, out=None, w=0):
        pts = [s.P(x, y) for x, y in pts]
        if s._tr(fill):
            lay = s._layer(); ImageDraw.Draw(lay).polygon(pts, fill=fill); s.im.alpha_composite(lay); return
        s.d.polygon(pts, fill=fill, outline=out, width=int(w * s.k) if out else 0)
    def line(s, pts, fill, w):
        pts = [s.P(x, y) for x, y in pts]
        if s._tr(fill):
            lay = s._layer(); ImageDraw.Draw(lay).line(pts, fill=fill, width=int(w * s.k), joint="curve"); s.im.alpha_composite(lay); return
        s.d.line(pts, fill=fill, width=int(w * s.k), joint="curve")
    def capsula(s, p, q, r, fill, out=None, w=0):
        """Traço grosso com pontas redondas (braços, cabos)."""
        if out: s.capsula(p, q, r + w, out)
        s.d.line([s.P(*p), s.P(*q)], fill=fill, width=int(2 * r * s.k))
        for x, y in (p, q): s.d.ellipse(s.box(x - r, y - r, x + r, y + r), fill=fill)
    def arc(s, cx, cy, rx, ry, a0, a1, fill, w): s.d.arc(s.box(cx - rx, cy - ry, cx + rx, cy + ry), a0, a1, fill=fill, width=max(1, int(w * s.k)))
    def rrect(s, box, r, fill, out=None, w=0):
        if s._tr(fill):
            lay = s._layer(); ImageDraw.Draw(lay).rounded_rectangle(s.box(*box), r * s.k, fill=fill); s.im.alpha_composite(lay); return
        s.d.rounded_rectangle(s.box(*box), r * s.k, fill=fill, outline=out, width=int(w * s.k))
    def fim(s): return s.im.resize((s.w, s.h), Image.LANCZOS)

def contorna(sprite, cor, w):
    a = sprite.getchannel("A"); size = int(w) * 2 + 1
    o = Image.new("RGBA", sprite.size, cor + (0,)); o.putalpha(a.filter(ImageFilter.MaxFilter(size))); o.alpha_composite(sprite); return o
def corta(layer, mask):
    layer = layer.copy(); layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask.getchannel("A"))); return layer
def alfa(im, k):
    if k >= 0.999: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(k, 0)))); return im
def cola(fr, im, cx, cy, sc=1.0, k=1.0, ang=0):
    if im is None or k <= 0.01 or sc <= 0.01: return
    if abs(sc - 1) > 0.01: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if ang: im = im.rotate(ang, Image.BICUBIC, expand=True)
    if k < 0.999: im = alfa(im, k)
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

_tx = {}
def texto(s, size, fill=WHITE, stroke=(240, 110, 60), sw=None, nome="Baloo2-ExtraBold.ttf", sombra=True):
    key = (s, size, fill, stroke, sw, nome, sombra)
    if key in _tx: return _tx[key]
    f = ImageFont.truetype(f"{FONT_DIR}/{nome}", size); sw = sw if sw is not None else max(4, size // 12)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); x0, y0, x1, y1 = d.textbbox((0, 0), s, font=f, stroke_width=sw)
    pad = 20; im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad + 10), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    if sombra: dd.text((pad - x0, pad - y0 + 8), s, font=f, fill=(0, 0, 0, 60), stroke_width=sw, stroke_fill=(0, 0, 0, 60))
    dd.text((pad - x0, pad - y0), s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    _tx[key] = im; return im

def estrela(r=40, cor=(255, 236, 120)):
    t = Tela(2 * r + 4, 2 * r + 4); c = r + 2
    pts = []
    for i in range(8):
        a = i * math.pi / 4 - math.pi / 2; rr = r if i % 2 == 0 else r * 0.28
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    t.poly(pts, cor); t.ell(c, c, r * 0.22, r * 0.22, WHITE); return t.fim()

def bolha(r):
    t = Tela(2 * r + 6, 2 * r + 6); c = r + 3
    t.ell(c, c, r, r, (190, 228, 255, 110)); t.arc(c, c, r, r, 0, 360, (120, 180, 240, 200), max(3, r * 0.16))
    t.arc(c, c, r * 0.92, r * 0.92, 0, 360, (255, 255, 255, 240), max(2, r * 0.08))
    t.arc(c, c, r * 0.72, r * 0.72, 200, 260, (255, 255, 255, 220), max(2, r * 0.1))
    t.ell(c + r * 0.35, c + r * 0.4, r * 0.12, r * 0.12, (255, 190, 240, 160)); return t.fim()

def inflar(im, raio, brilho=0.38, forca=1.0, luz=(-0.45, -0.62, 0.64)):
    """Dá volume de "3D" a uma camada chapada: usa o alfa borrado como relevo e ilumina (difusa + brilho especular)."""
    import numpy as np
    from PIL import ImageFilter as _F
    a = im.getchannel("A")
    if a.getbbox() is None: return im
    h = np.asarray(a.filter(_F.GaussianBlur(max(1, raio))), np.float32) / 255.0
    gy, gx = np.gradient(h)
    k = raio * 2.2 * forca
    nx, ny, nz = -gx * k, -gy * k, np.ones_like(h)
    n = np.sqrt(nx * nx + ny * ny + nz * nz); nx /= n; ny /= n; nz /= n
    L = np.array(luz, np.float32); L /= np.linalg.norm(L)
    dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    hv = L + np.array([0, 0, 1], np.float32); hv /= np.linalg.norm(hv)
    spec = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** 28
    rgb = np.asarray(im.convert("RGB"), np.float32)
    sh = (0.5 + 0.72 * dif)[..., None]
    out = rgb * sh + (255 * brilho) * spec[..., None]
    o = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); o.putalpha(a); return o
