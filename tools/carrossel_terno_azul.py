from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np, os
U='/root/.claude/uploads/f1e198c9-8800-5571-9586-353c3ee41682/'
F='fonts/'; W,H=1080,1350
NAVY=(11,9,10); NAVY2=(40,26,28); GOLD=(214,150,146); CREAM=(246,238,234)
LOGO=Image.open('logo_full.png'); ICON=Image.open('logo_icon.png')
def logo(img,w,xy):
    l=LOGO.resize((w,round(LOGO.height*w/LOGO.width)),Image.LANCZOS); img.alpha_composite(l,(int(xy[0]),int(xy[1]))); return l.size
SCRIPT='GreatVibes.ttf'
def f(n,s): return ImageFont.truetype(F+n,s)
OUT='car'; os.makedirs(OUT,exist_ok=True)
TOTAL=6

def grad_v(w,h,top,bot,y0=0.0,y1=1.0):
    a=np.linspace(0,1,h); a=np.clip((a-y0)/(y1-y0),0,1); a=a*a*(3-2*a)
    arr=np.zeros((h,w,4),np.uint8)
    for i in range(4): arr[...,i]=(np.array(top[i])*(1-a)+np.array(bot[i])*a)[:,None]
    return Image.fromarray(arr,'RGBA')
def cover(im,box_w,box_h,cx=0.5,cy=0.5):
    s=max(box_w/im.width,box_h/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    x=int((im.width-box_w)*cx); y=int((im.height-box_h)*cy); return im.crop((x,y,x+box_w,y+box_h))
def spaced(d,xy,txt,font,fill,sp=6,anchor='l'):
    x,y=xy; tw=sum(d.textlength(c,font=font) for c in txt)+sp*(len(txt)-1)
    if anchor=='r': x-=tw
    if anchor=='m': x-=tw/2
    for c in txt: d.text((x,y),c,font=font,fill=fill); x+=d.textlength(c,font=font)+sp
    return tw
def chrome(img,n,dark_top=True):
    d=ImageDraw.Draw(img)
    logo(img,250,(50,44)); d=ImageDraw.Draw(img)
    spaced(d,(W-64,66),f'{n:02d} / {TOTAL:02d}',f('MS-Light.ttf',22),CREAM,sp=4,anchor='r')
def bottom_shade(img,start=0.45,alpha=235):
    img.alpha_composite(grad_v(W,H,(*NAVY,0),(*NAVY,alpha),start,1.0))
def top_shade(img,end=0.18,alpha=150):
    img.alpha_composite(grad_v(W,H,(*NAVY,alpha),(*NAVY,0),0,end))
def pill(d,xy,txt,font,fg=NAVY,bg=GOLD,pad=(22,10)):
    x,y=xy; tw=d.textlength(txt,font=font); b=font.getbbox(txt)
    h=b[3]-b[1]; d.rounded_rectangle((x,y,x+tw+2*pad[0],y+h+2*pad[1]),radius=(h+2*pad[1])//2,fill=bg)
    d.text((x+pad[0],y+pad[1]-b[1]),txt,font=font,fill=fg)
def callout(d,pt,label,side,font):
    x,y=pt; d.ellipse((x-14,y-14,x+14,y+14),outline=GOLD,width=3); d.ellipse((x-5,y-5,x+5,y+5),fill=GOLD)
    ex=x+(150 if side=='r' else -150); ey=y-60
    d.line((x+(10 if side=='r' else -10),y-10,ex,ey),fill=GOLD,width=2)
    ex2=ex+(30 if side=='r' else -30); d.line((ex,ey,ex2,ey),fill=GOLD,width=2)
    tw=d.textlength(label,font=font); tx=ex2+12 if side=='r' else ex2-12-tw
    b=font.getbbox(label); d.rounded_rectangle((tx-14,ey-24,tx+tw+14,ey+22),radius=10,fill=(*NAVY,210))
    d.text((tx,ey),label,font=font,fill=CREAM,anchor='lm')
def swipe(d,y=H-80,txt='ARRASTE'):
    fnt=f('MS-Medium.ttf',22); tw=spaced(d,(W-64-60,y),txt,fnt,CREAM,sp=6,anchor='r')
    d.line((W-64-48,y+12,W-64,y+12),fill=GOLD,width=3); d.polygon([(W-64,y+12),(W-78,y+4),(W-78,y+20)],fill=GOLD)
def save(img,name): img.convert('RGB').save(f'{OUT}/{name}',quality=95,subsampling=0)

# ---------- 1 CAPA ----------
img=Image.new('RGBA',(W,H),NAVY+(255,))
yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-800)/700)**2+((yy-600)/800)**2); a=np.clip(1-r,0,1)**1.5
glow=np.zeros((H,W,4),np.uint8); glow[...,:3]=(120,62,66); glow[...,3]=(a*200).astype(np.uint8)
img.alpha_composite(Image.fromarray(glow,'RGBA'))
d=ImageDraw.Draw(img)
ic=ICON.resize((760,round(ICON.height*760/ICON.width)),Image.LANCZOS); ica=ic.split()[3].point(lambda v:int(v*0.22)); ic.putalpha(ica); img.alpha_composite(ic,(470,330)); d=ImageDraw.Draw(img)
d.ellipse((640,1240,1060,1300),fill=(0,0,0,0))
person=Image.open('rapaz_cut.png'); s=1300/person.height
p=person.resize((round(person.width*s),1300),Image.LANCZOS)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).ellipse((660,1150,1060,1270),fill=(0,0,0,150)); sh=sh.filter(ImageFilter.GaussianBlur(18))
img.alpha_composite(sh)
img.alpha_composite(p,(W-p.width,H-p.height-20))
img.alpha_composite(grad_v(W,H,(*NAVY,0),(*NAVY,170),0.85,1.0))
d=ImageDraw.Draw(img)
logo(img,330,(46,46)); d=ImageDraw.Draw(img)
spaced(d,(64,330),'COLEÇÃO SOCIAL',f('MS-Medium.ttf',24),GOLD,sp=8)
d.text((58,370),'Terno',font=f('PF-Black.ttf',150),fill=CREAM)
d.text((60,535),'Azul',font=f(SCRIPT,150),fill=GOLD)
d.text((60,665),'Marinho',font=f(SCRIPT,150),fill=GOLD)
d.line((66,840,200,840),fill=GOLD,width=3)
fnt=f('MS-Light.ttf',34)
for i,t in enumerate(['Blazer · Colete · Calça','elegância que impõe','presença.']):
    d.text((66,875+i*48),t,font=fnt if i else f('MS-Medium.ttf',34),fill=CREAM)
swipe(d)
save(img,'01_capa.jpg')

# ---------- 2 LOOK COMPLETO (sem etiqueta) ----------
img=Image.new('RGBA',(W,H),NAVY+(255,))
ph=Image.open('foto1_sem_etiqueta.jpg').convert('RGBA'); s=H/ph.height
ph=ph.resize((round(ph.width*s),H),Image.LANCZOS)   # ~761 wide
ox=W-ph.width+40; img.alpha_composite(ph.crop((0,0,ph.width-40,H)) if False else ph,(ox,0))
fade=Image.new('RGBA',(W,H),(0,0,0,0)); fa=np.zeros((H,W,4),np.uint8); fa[...,:3]=NAVY
xs=np.arange(W); al=np.clip((ox+260-xs)/260,0,1); al=al*al*(3-2*al); fa[...,3]=(al*255).astype(np.uint8)[None,:]
img.alpha_composite(Image.fromarray(fa,'RGBA')); top_shade(img,0.15,140); img.alpha_composite(grad_v(W,H,(*NAVY,0),(*NAVY,200),0.85,1.0))
chrome(img,2); d=ImageDraw.Draw(img)
spaced(d,(64,300),'O LOOK COMPLETO',f('MS-Medium.ttf',24),GOLD,sp=8)
d.text((60,340),'3 peças,',font=f('PF-Black.ttf',92),fill=CREAM)
d.text((60,445),'um só',font=f(SCRIPT,112),fill=GOLD)
d.text((60,545),'impacto.',font=f(SCRIPT,112),fill=GOLD)
items=[('01','Blazer','corte moderno'),('02','Colete','5 botões'),('03','Calça','caimento reto')]
for i,(n,t,sub) in enumerate(items):
    y=740+i*130; d.text((64,y),n,font=f('PF-Bold.ttf',40),fill=GOLD)
    d.text((140,y-2),t,font=f('MS-Bold.ttf',38),fill=CREAM); d.text((140,y+48),sub,font=f('MS-Light.ttf',28),fill=CREAM)
    if i<2: d.line((64,y+108,330,y+108),fill=(*GOLD,90),width=1)
swipe(d)
save(img,'02_look_completo.jpg')

# ---------- 3 DETALHES (manga) ----------
src=Image.open(U+'415f69ab-image.jpg').convert('RGBA')   # 1170x2039
cy0=420; crop=src.crop((0,cy0,1170,cy0+1462)); s=W/1170; img=crop.resize((W,H),Image.LANCZOS)
top_shade(img,0.22,170); bottom_shade(img,0.55,240); chrome(img,3); d=ImageDraw.Draw(img)
fnt=f('MS-Medium.ttf',28)
callout(d,(int(640*s),int((1040-cy0)*s)),'4 botões na manga','l',fnt)
callout(d,(int(950*s),int((1420-cy0)*s)),'Bolso com lapela','l',fnt)
callout(d,(int(800*s),int((540-cy0)*s)),'Bolso no peito','r',fnt) if False else None
spaced(d,(64,1010),'ACABAMENTO',f('MS-Medium.ttf',24),GOLD,sp=8)
d.text((60,1048),'Detalhes que',font=f('PF-Black.ttf',76),fill=CREAM)
d.text((60,1132),'fazem diferença.',font=f(SCRIPT,96),fill=GOLD)
swipe(d,txt='ARRASTE')
save(img,'03_detalhes.jpg')

# ---------- 4 CAIMENTO ----------
src=Image.open(U+'3531099a-image.jpg').convert('RGBA')   # 1170x2030
cy0=170; crop=src.crop((0,cy0,1170,cy0+1462)); s=W/1170; img=crop.resize((W,H),Image.LANCZOS)
top_shade(img,0.2,160); bottom_shade(img,0.58,240); chrome(img,4); d=ImageDraw.Draw(img)
callout(d,(int(410*s),int((880-cy0)*s)),'Colete ajustado','r',fnt)
callout(d,(int(400*s),int((1140-cy0)*s)),'Corte slim','r',fnt)
spaced(d,(64,1010),'CAIMENTO',f('MS-Medium.ttf',24),GOLD,sp=8)
d.text((60,1048),'Ajuste que',font=f('PF-Black.ttf',76),fill=CREAM)
d.text((60,1132),'valoriza você.',font=f(SCRIPT,96),fill=GOLD)
swipe(d)
save(img,'04_caimento.jpg')

# ---------- 5 DUPLA ----------
src=Image.open(U+'09b385c9-image.jpg').convert('RGBA')   # 1170x2076
cy0=100; crop=src.crop((0,cy0,1170,cy0+1462)); img=crop.resize((W,H),Image.LANCZOS)
top_shade(img,0.18,150); bottom_shade(img,0.5,245); chrome(img,5); d=ImageDraw.Draw(img)
spaced(d,(64,940),'PADRINHOS · FORMATURAS · EVENTOS',f('MS-Medium.ttf',24),GOLD,sp=6)
d.text((60,980),'Combine o look',font=f('PF-Black.ttf',76),fill=CREAM)
d.text((60,1064),'com a sua turma.',font=f(SCRIPT,96),fill=GOLD)
d.text((64,1170),'Todos alinhados no grande dia.',font=f('MS-Light.ttf',32),fill=CREAM)
swipe(d)
save(img,'05_turma.jpg')

# ---------- 6 CTA ----------
src=Image.open('foto1_sem_etiqueta.jpg').convert('RGBA')
bg=cover(src,W,H,0.5,0.25).filter(ImageFilter.GaussianBlur(6)); bg=ImageEnhance.Brightness(bg).enhance(0.55)
img=bg.copy(); img.alpha_composite(Image.new('RGBA',(W,H),(*NAVY,185)))
d=ImageDraw.Draw(img); spaced(d,(W-64,66),'06 / 06',f('MS-Light.ttf',22),CREAM,sp=4,anchor='r')
d.rectangle((60,150,W-60,H-150),outline=(*GOLD,160),width=2)
logo(img,560,(W//2-280,190)); d=ImageDraw.Draw(img)
spaced(d,(W//2,350),'PRONTO PARA BRILHAR?',f('MS-Medium.ttf',26),GOLD,sp=8,anchor='m')
d.text((W//2,480),'Garanta',font=f('PF-Black.ttf',120),fill=CREAM,anchor='mm')
d.text((W//2,610),'o seu terno.',font=f(SCRIPT,120),fill=GOLD,anchor='mm')
d.line((W//2-70,700,W//2+70,700),fill=GOLD,width=3)
d.text((W//2,770),'Chame no Direct e',font=f('MS-Light.ttf',38),fill=CREAM,anchor='mm')
d.text((W//2,822),'agende a sua prova.',font=f('MS-Light.ttf',38),fill=CREAM,anchor='mm')
bf=f('MS-Bold.ttf',32); txt='ENVIAR MENSAGEM'; tw=d.textlength(txt,font=bf)
bx0=W//2-tw/2-50; d.rounded_rectangle((bx0,900,W-bx0,990),radius=45,fill=GOLD); d.text((W//2,945),txt,font=bf,fill=NAVY,anchor='mm')
d.text((W//2,1090),'Salve este post  ·  Envie para quem vai casar',font=f('MS-Medium.ttf',26),fill=CREAM,anchor='mm')
save(img,'06_cta.jpg')
print('ok')
