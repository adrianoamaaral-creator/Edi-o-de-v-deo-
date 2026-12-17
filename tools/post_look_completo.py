exec(open('tools/carrossel_terno_azul.py').read().split('# ---------- 1 CAPA')[0])
img=Image.new('RGBA',(W,H),NAVY+(255,))
ph=Image.open('foto1_sem_etiqueta.jpg').convert('RGBA'); s=H/ph.height
ph=ph.resize((round(ph.width*s),H),Image.LANCZOS); ox=W-ph.width+40
img.alpha_composite(ph,(ox,0))
fa=np.zeros((H,W,4),np.uint8); fa[...,:3]=NAVY
xs=np.arange(W); al=np.clip((ox+260-xs)/260,0,1); al=al*al*(3-2*al); fa[...,3]=(al*255).astype(np.uint8)[None,:]
img.alpha_composite(Image.fromarray(fa,'RGBA')); top_shade(img,0.15,140); img.alpha_composite(grad_v(W,H,(*NAVY,0),(*NAVY,200),0.85,1.0))
logo(img,250,(50,44)); d=ImageDraw.Draw(img)
spaced(d,(64,190),'O LOOK COMPLETO',f('MS-Medium.ttf',24),GOLD,sp=8)
d.text((60,228),'3 peças,',font=f('PF-Black.ttf',92),fill=CREAM)
d.text((60,330),'um só impacto.',font=f(SCRIPT,104),fill=GOLD)
P=lambda X,Y:(ox+X*s,Y*s)
pts=[('Colete',P(576,740)),('Bolso com lapela',P(372,930)),('Botões da manga',P(335,1085)),('Corte slim',P(505,1450))]
fnt=f('MS-Medium.ttf',30)
for i,(lab,(x,y)) in enumerate(pts):
    ly=560+i*125; tw=d.textlength(lab,font=fnt)
    d.rounded_rectangle((64,ly-28,64+tw+32,ly+28),radius=28,fill=(*NAVY,230),outline=(*GOLD,200),width=2)
    d.text((80,ly),lab,font=fnt,fill=CREAM,anchor='lm')
    sx=64+tw+32; mid=sx+40
    d.line((sx,ly,mid,ly),fill=GOLD,width=2); d.line((mid,ly,x,y),fill=GOLD,width=2)
    d.ellipse((x-15,y-15,x+15,y+15),outline=GOLD,width=3); d.ellipse((x-6,y-6,x+6,y+6),fill=GOLD)
d.line((66,1135,200,1135),fill=GOLD,width=3)
d.text((64,1165),'Blazer · Colete · Calça',font=f('MS-Medium.ttf',36),fill=CREAM)
save(img,'look_completo.jpg')
