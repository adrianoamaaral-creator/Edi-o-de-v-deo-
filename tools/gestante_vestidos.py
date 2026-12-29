"""Arte Flor de Lótus: 3 vestidos para ensaio de gestante. Uso: script LOGO DIR_FOTOS DIR_FONTES SAIDA"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
logo_p, fotos, fontes, out = sys.argv[1:]
K = 2; W, H = 1080*K, 1350*K
ROSE = (220, 150, 146); CLARO = (244, 233, 232); MUTED = (190, 168, 166)
def font(nome, s, w=None):
    f = ImageFont.truetype(nome, s*K)
    if w: f.set_variation_by_axes([w])
    return f
GV = "assets/fonts/GreatVibes-Regular.ttf"
PF = fontes + "/PlayfairDisplay%5Bwght%5D.ttf"; MS = fontes + "/Montserrat%5Bwght%5D.ttf"
im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
def txt(x, y, t, f, c): d.text((x*K, y*K), t, font=f, fill=c, anchor="mm")
lg = Image.open(logo_p).convert("RGB")
box = lg.convert("L").point(lambda v: 255 if v > 45 else 0).getbbox()
print("logo", lg.size, box)
box = (box[0]-8, box[1]-4, box[2]+8, box[3]+4)
lg = lg.crop(box); lw = 560*K; lg = lg.resize((lw, round(lg.height*lw/lg.width)), Image.LANCZOS)
im.paste(lg, ((W-lw)//2, 50*K))
txt(540, 292, "Ensaio de gestante", font(GV, 92), ROSE)
txt(540, 372, "Três vestidos leves para valorizar a barriga", font(MS, 25, 400), CLARO)
itens = [("1becf8ff95b7f602729c013fea828b31", (91, 0, 347, 375), "Serenity 2023", "Azul-claro", "G"),
         ("0939ca1ce83ea6f1b6c06fa12efd4b6e", (64, 0, 320, 375), "Verde Menta 254", "Mangas tipo capa", "GG"),
         ("6f790dba488ae1bc812d5c230a213cb3", (55, 0, 670, 900), "Azul Marinho 238", "Tule em camadas", "GG")]
cw, ch, y0 = 328, 480, 430
for i, (a, b, nome, det, tam) in enumerate(itens):
    x = 30+i*(cw+18); cx = x+cw/2
    p = Image.open(f"{fotos}/{a}.jpg").convert("RGB").crop(b).resize((cw*K, ch*K), Image.LANCZOS)
    m = Image.new("L", p.size); ImageDraw.Draw(m).rounded_rectangle((0, 0, p.width-1, p.height-1), 18*K, fill=255)
    im.paste(p, (x*K, y0*K), m)
    d.rounded_rectangle((x*K, y0*K, (x+cw)*K, (y0+ch)*K), 18*K, outline=ROSE, width=2*K)
    txt(cx, 952, nome, font(PF, 33, 600), ROSE)
    txt(cx, 997, det, font(MS, 22, 400), CLARO)
    txt(cx, 1034, f"Tamanho {tam}", font(MS, 22, 400), MUTED)
    txt(cx, 1084, "R$ 300", font(PF, 38, 600), CLARO)
d.line((390*K, 1140*K, 690*K, 1140*K), fill=ROSE, width=K)
txt(540, 1190, "Agende sua prova", font(GV, 58), ROSE)
txt(540, 1248, "WhatsApp (61) 9255-1874", font(MS, 28, 600), CLARO)
txt(540, 1294, "Consulte a disponibilidade para a sua data", font(MS, 21, 400), MUTED)
im.save(out, quality=94)
