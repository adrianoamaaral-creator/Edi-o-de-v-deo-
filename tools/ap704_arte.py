"""Personagens e cenários da série Apartamento 704 (cairo). Uso: ap704_arte.py PASTA_SAIDA FONTE.ttf"""
import sys, math, random, cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W, H = 1080, 1920; INK = "#0b0b12"
def rgb(h): return tuple(int(h[i:i+2], 16)/255 for i in (1, 3, 5))
def paint(c, fill, lw=9, stroke=INK):
    if fill: c.set_source_rgb(*rgb(fill)); c.fill_preserve() if lw else c.fill()
    if lw: c.set_source_rgb(*rgb(stroke)); c.set_line_width(lw); c.set_line_join(1); c.set_line_cap(1); c.stroke()
def poly(c, pts, fill, lw=9, close=True):
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
    if close: c.close_path()
    paint(c, fill, lw)
def blob(c, pts, fill, lw=9, stroke=INK):
    """curva fechada suave (Catmull-Rom)"""
    n = len(pts); c.move_to(*pts[0])
    for i in range(n):
        a, b, d, e = pts[i-1], pts[i], pts[(i+1)%n], pts[(i+2)%n]
        c.curve_to(b[0]+(d[0]-a[0])/6, b[1]+(d[1]-a[1])/6, d[0]-(e[0]-b[0])/6, d[1]-(e[1]-b[1])/6, *d)
    c.close_path(); paint(c, fill, lw, stroke)
def ell(c, x, y, rx, ry, fill, lw=9, stroke=INK):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 2*math.pi); c.restore(); paint(c, fill, lw, stroke)
def rect(c, x, y, w, h, fill, lw=9, r=0):
    if r:
        c.new_sub_path()
        for cx, cy, a in ((x+w-r, y+r, -90), (x+w-r, y+h-r, 0), (x+r, y+h-r, 90), (x+r, y+r, 180)): c.arc(cx, cy, r, math.radians(a), math.radians(a+90))
        c.close_path()
    else: c.rectangle(x, y, w, h)
    paint(c, fill, lw)
def line(c, pts, col=INK, lw=9):
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; paint(c, None, lw, col)
def curve(c, a, b, d, e, col=INK, lw=9): c.move_to(*a); c.curve_to(*b, *d, *e); paint(c, None, lw, col)
def limb(c, pts, col, w):
    for ww, cc in ((w+18, INK), (w, col)):
        c.move_to(*pts[0]); c.curve_to(*pts[1], *pts[2], *pts[3]); paint(c, None, ww, cc)

MARINA = dict(skin="#e3ab85", shade="#c98d69", hair="#1d1c2b", hl="#34334c", iris="#4a7a5a", top="#e0a030", top2="#b97d1d")
MAE    = dict(skin="#d9a586", shade="#b98268", hair="#8f8fa0", hl="#b5b5c4", iris="#4a7a5a", top="#8a2f45", top2="#64202f")
OUTRA  = dict(MAE, skin="#a9b0ae", shade="#7f8a8a", iris="#e9eef0", top="#6f2a3b", hair="#74747f", hl="#8d8d99")

def cabeca(c, p, quem, boca="fechada", olhar=(0, 0), aberto=1., medo=0.):
    """centro da cabeça = 0,0; raio ~150"""
    if quem == "marina":   # chanel com franja
        blob(c, [(-178,-60),(-150,-190),(0,-240),(150,-190),(178,-60),(188,90),(160,170),(0,150),(-160,170),(-188,90)], p["hair"])
    else:                  # trança grossa sobre o ombro
        blob(c, [(-160,-40),(-140,-180),(0,-225),(140,-180),(160,-40),(150,60),(-150,60)], p["hair"])
        for i in range(5): ell(c, 158+(-6 if i%2 else 6), 80+i*58, 42-i*3, 40, p["hair"], 8)
        rect(c, 134, 336, 44, 20, "#c9a24a", 7); blob(c, [(138,356),(174,356),(182,410),(156,396),(132,412)], p["hair"], 8)
    ell(c, -146, 20, 26, 36, p["skin"], 8)
    if quem == "marina": ell(c, 146, 20, 26, 36, p["skin"], 8)
    blob(c, [(-140,-60),(-85,-160),(85,-160),(140,-60),(138,50),(92,140),(0,178),(-92,140),(-138,50)], p["skin"])
    c.save(); c.move_to(70,-170); c.curve_to(150,-120,150,80,40,190); c.line_to(150,190); c.line_to(150,-170); c.close_path(); c.clip()
    blob(c, [(-136,-60),(-85,-156),(85,-156),(136,-60),(134,50),(90,136),(0,174),(-90,136),(-134,50)], p["shade"], 0); c.restore()
    # olhos
    r = 42 + 6*medo
    for sx in (-62, 62):
        ell(c, sx, -5, r, (r+4)*aberto, "#f7f4ec", 7)
        if aberto > .25:
            c.save(); c.translate(sx,-5); c.scale(r-3,(r+1)*aberto); c.arc(0,0,1,0,7); c.restore(); c.clip()
            ox, oy = sx+olhar[0]*18, -5+olhar[1]*18
            ell(c, ox, oy, 20-4*medo, 20-4*medo, p["iris"], 5); ell(c, ox, oy, 9-3*medo, 9-3*medo, INK, 0); ell(c, ox-7, oy-7, 5, 5, "#ffffff", 0)
            c.reset_clip()
        if quem != "marina":
            curve(c, (sx-34,46),(sx-15,60),(sx+15,60),(sx+34,46), p["shade"], 6)
            s = -1 if sx < 0 else 1
            line(c, [(sx+s*50,-8),(sx+s*68,-16)], p["shade"], 5); line(c, [(sx+s*50,4),(sx+s*68,6)], p["shade"], 5)
    for s in (-1, 1): curve(c, (s*104,-66+14*medo),(s*85,-84-6*medo),(s*52,-86-14*medo),(s*28,-66-26*medo), p["hair"] if quem=="marina" else "#5d5d6b", 13)
    curve(c, (4,20),(20,48),(22,58),(-6,60), INK, 7)
    if quem == "marina":
        for x, y in ((-96,48),(-80,58),(-102,64),(82,50),(98,58),(86,68)): ell(c, x, y, 4, 4, p["shade"], 0)
    # boca
    if boca == "fechada": curve(c, (-32,106),(-12,98),(12,98),(32,106), INK, 8)
    elif boca == "fala": ell(c, 0, 108, 30, 22, "#5a1420", 8); ell(c, 0, 121, 16, 7, "#c4525c", 0)
    elif boca == "medo": ell(c, 0, 112, 22, 30, "#3a0d16", 8)
    elif boca == "sorriso":
        c.move_to(-104,70); c.curve_to(-60,120,60,120,104,70); c.curve_to(70,166,-70,166,-104,70); c.close_path(); path = c.copy_path(); paint(c, "#efe9d2", 0)
        c.save(); c.append_path(path); c.clip()
        for i in range(-6, 7): line(c, [(i*17,60),(i*16,170)], "#6b6350", 4)
        curve(c, (-104,72),(-60,143),(60,143),(104,72), "#6b6350", 4); c.restore(); c.append_path(path); paint(c, None, 8)
        for s in (-1, 1): curve(c, (s*96,56),(s*114,62),(s*116,78),(s*106,86), INK, 6)
    # cabelo da frente
    if quem == "marina":
        blob(c, [(-168,-30),(-160,-150),(-60,-222),(70,-222),(160,-150),(168,-30),(138,-72),(100,-112),(30,-100),(-40,-104),(-110,-96),(-140,-68)], p["hair"])
        curve(c, (-105,-150),(-60,-196),(0,-204),(50,-200), p["hl"], 12)
        for x in (-60,0,60): line(c, [(x,-150),(x-8,-112)], p["hl"], 5)
    else:
        blob(c, [(-154,-20),(-150,-130),(-60,-212),(60,-212),(150,-130),(154,-20),(118,-90),(20,-150),(-70,-126),(-128,-76)], p["hair"])
        for q in (-110,-60,70,112): curve(c, (20,-152),(q*.4,-190),(q*.8,-180),(q,-130 if abs(q)<100 else -108), p["hl"], 6)

def corpo(c, p, quem, tipo="pe"):
    """gola em 0,0; cintura ~380"""
    rect(c, -38, -70, 76, 110, p["shade"], 8)
    if quem == "marina":   # moletom com bolso canguru
        blob(c, [(-60,0),(60,0),(160,38),(176,190),(166,390),(0,404),(-166,390),(-176,190),(-160,38)], p["top"])
        curve(c, (-70,4),(-40,62),(40,62),(70,4), p["top2"], 20)
        line(c, [(-26,52),(-30,140)], "#f4e6c4", 7); line(c, [(26,52),(30,128)], "#f4e6c4", 7)
        poly(c, [(-80,260),(80,260),(112,372),(-112,372)], p["top2"], 7)
    else:                  # roupão com bolinhas
        blob(c, [(-60,0),(60,0),(164,40),(184,200),(186,410),(0,424),(-186,410),(-184,200),(-164,40)], p["top"])
        for i in range(24):
            x, y = -150+(i%6)*60+(30 if (i//6)%2 else 0), 100+(i//6)*80
            if abs(x) < 158: ell(c, x, y, 6, 6, "#d9a0a8", 0)
        poly(c, [(-46,0),(46,0),(0,170)], "#efe3d6", 7)
        limb(c, [(-54,0),(-46,60),(-20,130),(6,190)], p["top2"], 24); limb(c, [(54,0),(46,60),(20,130),(-6,190)], p["top2"], 24)
        rect(c, -182, 268, 364, 38, p["top2"], 8); ell(c, 0, 288, 24, 22, p["top2"], 8)
def mao(c, x, y, p, r=30):
    ell(c, x, y, r, r*.95, p["skin"], 8)
    for i in (-1, 0, 1): line(c, [(x+i*11, y+4), (x+i*12, y+r*.75)], INK, 5)

def grad(im, topo, base):
    g = Image.linear_gradient("L").resize(im.size); return Image.composite(Image.new("RGB", im.size, base), Image.new("RGB", im.size, topo), g)
def nova(topo, base):
    im = grad(Image.new("RGB", (W, H)), topo, base).convert("RGBA"); r, g, b, a = im.split()
    buf = bytearray(Image.merge("RGBA", (b, g, r, a)).tobytes()); s = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)
def pil(s):
    s.flush(); b, g, r, a = Image.frombytes("RGBA", (W, H), bytes(s.get_data())).split(); return Image.merge("RGB", (r, g, b))
def luz(im, manchas, ambiente=(120, 125, 160)):
    """multiplica a cena por um mapa de luz: ambiente frio + focos (x,y,raio,cor)"""
    m = Image.new("RGB", (W//4, H//4), ambiente)
    for x, y, r, cor in manchas:
        l = Image.new("RGB", m.size); ImageDraw.Draw(l).ellipse([(x-r)/4, (y-r)/4, (x+r)/4, (y+r)/4], fill=cor); m = ImageChops.add(m, l.filter(ImageFilter.GaussianBlur(r/9)))
    v = Image.new("L", m.size, 70); ImageDraw.Draw(v).ellipse([-50, -20, W//4+50, H//4+20], fill=255); v = v.filter(ImageFilter.GaussianBlur(45))
    m = ImageChops.multiply(m, Image.merge("RGB", (v, v, v))); return ImageChops.multiply(im, m.resize((W, H), Image.BICUBIC))
def legenda(im, partes, fonte, y=1430):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(fonte, 66); sp = d.textlength(" ", f); x = (W-sum(d.textlength(t, f) for t, _ in partes)-sp*(len(partes)-1))/2
    for t, cor in partes: d.text((x, y), t, font=f, fill=cor, stroke_width=8, stroke_fill="#08080c"); x += d.textlength(t, f)+sp
def titulo(im, a, b, fonte):
    d = ImageDraw.Draw(im)
    for t, y, s, cor in ((a, 300, 96, "#ff5a4a"), (b, 416, 48, "#ffffff")): d.text((W/2, y), t, font=ImageFont.truetype(fonte, s), fill=cor, anchor="mm", stroke_width=8, stroke_fill="#08080c")
def em(c, x, y, s, fn, *a, rot=0, **k): c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); fn(c, *a, **k); c.restore()

def sala(fonte):
    s, c = nova((58,64,92), (44,46,70)); random.seed(4)
    for x in range(0, W, 90): line(c, [(x,0),(x,1240)], "#39405e", 4)
    rect(c, 90, 520, 330, 430, "#10182e"); 
    for _ in range(16): x, y = random.randint(110,380), random.randint(700,920); rect(c, x, y, 18, 24, "#e6b653", 0)
    for _ in range(45): x, y = random.randint(105,400), random.randint(530,900); line(c, [(x,y),(x-7,y+36)], "#6f86b8", 3)
    line(c, [(255,520),(255,950)]); line(c, [(90,735),(420,735)]); rect(c, 66, 940, 378, 30, "#6d5a55")
    rect(c, 0, 1240, W, 680, "#4b3431"); rect(c, -20, 1225, 1120, 34, "#6d5a55")
    for y in (1350,1500,1690): line(c, [(0,y),(W,y)], "#3b2826", 5)
    ell(c, 330, 1480, 480, 90, "#5b2b3d", 8)
    line(c, [(560,760),(560,1310)], INK, 22); ell(c, 560, 1318, 70, 18, "#30303c"); poly(c, [(500,640),(620,640),(670,780),(450,780)], "#f3c56a")
    rect(c, 10, 960, 500, 300, "#35606a", r=50)
    em(c, 250, 990, .72, corpo, MAE, "mae"); em(c, 250, 860, .72, cabeca, MAE, "mae", olhar=(.9,0))
    rect(c, -10, 1180, 540, 190, "#3f7480", r=40); rect(c, -40, 1080, 110, 300, "#2f5660", r=40); rect(c, 450, 1080, 110, 300, "#2f5660", r=40)
    limb(c, [(150,1040),(110,1120),(130,1180),(215,1190)], MAE["top"], 50); limb(c, [(350,1040),(390,1120),(370,1180),(285,1190)], MAE["top"], 50); mao(c, 228, 1196, MAE); mao(c, 272, 1196, MAE)
    rect(c, 960, 700, 96, 220, "#d8d4c8", r=14); rect(c, 984, 730, 48, 60, "#2c3a33", 6)
    for i in range(6): ell(c, 990+(i%2)*36, 820+(i//2)*30, 8, 8, "#55534e", 0)
    c.save(); c.translate(790, 1010); limb(c, [(-70,360),(-72,480),(-70,600),(-70,700)], "#3a4668", 92); limb(c, [(70,360),(72,480),(70,600),(70,700)], "#3a4668", 92)
    ell(c, -84, 748, 70, 34, "#ece7dc"); ell(c, 84, 748, 70, 34, "#ece7dc"); corpo(c, MARINA, "marina")
    limb(c, [(-150,80),(-190,200),(-190,270),(-170,350)], MARINA["top"], 62); mao(c, -168, 384, MARINA, 36); c.restore()
    em(c, 790, 830, 1., cabeca, MARINA, "marina", olhar=(-1,.1), medo=.8, boca="medo")
    curve(c, (985,900),(1060,1050),(1050,1180),(965,1010), "#22222a", 8)
    limb(c, [(935,1090),(1030,1180),(1050,1050),(965,930)], MARINA["top"], 62); rect(c, 926, 770, 44, 190, "#d8d4c8", r=20); mao(c, 950, 890, MARINA, 38)
    im = luz(pil(s), [(560,800,520,(150,105,40)), (980,760,200,(20,60,50))]); titulo(im, "APARTAMENTO 704", "Capítulo 1: O interfone", fonte)
    legenda(im, [("A mãe dela","#fff"),("estava","#ffc83d"),("ali.","#fff")], fonte); return im
def elevador(fonte):
    s, c = nova((84,96,100), (60,70,74))
    poly(c, [(0,0),(210,330),(210,1330),(0,1920)], "#59676b"); poly(c, [(W,0),(870,330),(870,1330),(W,1920)], "#4d5a5e"); poly(c, [(0,0),(W,0),(870,330),(210,330)], "#39444a"); poly(c, [(0,1920),(210,1330),(870,1330),(W,1920)], "#2d3337")
    rect(c, 210, 330, 660, 1000, "#7d8b8e"); line(c, [(540,330),(540,1330)]); rect(c, 380, 150, 320, 70, "#e9f3e6", r=20)
    line(c, [(60,1030),(210,980)], "#a9b6b8", 16); line(c, [(870,980),(1020,1030)], "#a9b6b8", 16)
    c.save(); c.translate(540, 900); limb(c, [(-60,420),(-60,500),(-60,560),(-60,620)], OUTRA["skin"], 56); limb(c, [(60,420),(60,500),(60,560),(60,620)], OUTRA["skin"], 56)
    corpo(c, OUTRA, "mae"); limb(c, [(-155,90),(-215,230),(-205,360),(-200,460)], OUTRA["top"], 64); limb(c, [(155,90),(215,230),(205,360),(200,460)], OUTRA["top"], 64); mao(c,-200,500,OUTRA,36); mao(c,200,500,OUTRA,36); c.restore()
    em(c, 540, 720, 1.08, cabeca, OUTRA, "mae", boca="sorriso", olhar=(0,-.35), medo=.6, rot=.16)
    im = luz(pil(s), [(540,300,560,(70,85,70))], (105,125,120)); px = im.load(); d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, H, 6): d.line([(0,y),(W,y)], fill=(0,0,0,55), width=2)
    f = ImageFont.truetype(fonte, 40); d.ellipse([84,262,110,288], fill="#ff3b30"); d.text((126,250), "ELEVADOR", font=f, fill="#fff"); d.text((W-84,250), "02:14:07", font=f, fill="#fff", anchor="ra")
    d.text((W-84,310), "7º ANDAR", font=f, fill="#fff", anchor="ra")
    legenda(im, [("E","#fff"),("sorriu.","#ff5a4a")], fonte); return im
def close_mae(fonte):
    s, c = nova((48,46,66), (30,30,44)); rect(c, 60, 860, 960, 900, "#35606a", 12, r=90)
    c.save(); c.translate(540, 1180); c.scale(1.75,1.75); corpo(c, MAE, "mae"); limb(c, [(-155,90),(-200,190),(-190,300),(-180,430)], MAE["top"], 64); limb(c, [(155,90),(200,190),(190,300),(180,430)], MAE["top"], 64); c.restore()
    em(c, 540, 860, 1.8, cabeca, MAE, "mae", boca="sorriso", olhar=(0,0), medo=.5)
    im = luz(pil(s), [(180,700,560,(130,85,30))], (95,98,135)); legenda(im, [("Ontem...","#fff"),("você","#fff"),("abriu.","#ff5a4a")], fonte, 1560); return im
if __name__ == "__main__":
    for n, fn in (("sala", sala), ("elevador", elevador), ("close_mae", close_mae)): fn(sys.argv[2]).save(f"{sys.argv[1]}/{n}.png")
