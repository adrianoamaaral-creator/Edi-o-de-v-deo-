import numpy as np,cv2,json,sys
from PIL import Image
S='/tmp/claude-0/s/626882520215/scratchpad/'
names={ (1,0):('Vestido Amarelo','Chiffon com decote em V','A-chiffon'),(1,1):('Vestido Verde Bandeira','Brilho drapeado com fenda','VB'),
 (2,0):('Vestido Verde Pistache','Cetim frente única','P-cetim'),(2,1):('Vestido Verde Pistache','Brilho com recortes na cintura','P-recortes'),
 (2,2):('Vestido Verde Pistache','Tule com babados','P-babados'),(2,3):('Vestido Verde Pistache','Ombro a ombro com manga bufante','P-bufante'),
 (3,0):('Vestido Verde Esmeralda','Chiffon com manga capa','E-capa'),(3,1):('Vestido Amarelo Claro','Cetim com laço nos ombros','A-laco'),
 (4,0):('Vestido Verde Musgo','Veludo bordado','VM'),(4,1):('Vestido Verde Esmeralda','Corset com tule e brilho','E-corset'),
 (5,0):('Vestido Azul Marinho','Paetê sereia','N-paete'),(5,1):('Vestido Azul Marinho','Manga longa em camadas','N-camadas'),
 (5,2):('Vestido Azul Marinho','Brilho com decote transpassado','N-brilho'),(5,3):('Vestido Azul Marinho','Ombro caído com manga','N-ombro'),
 (6,0):('Vestido Verde Esmeralda','Tule com manga longa e fenda','E-tule'),(6,1):('Vestido Verde Esmeralda','Paetê com alça fina','V-paete'),
 (7,0):('Vestido Marsala','Corset com paetê','M-corset'),(7,1):('Vestido Marsala','Ombro único com laço','M-laco'),
 (7,2):('Vestido Marsala','Decote em V com babados','M-babados'),(7,3):('Vestido Marsala','Manga única em paetê','M-manga')}
order_ng=['M-corset','N-paete','A-chiffon','M-laco','N-camadas','M-babados','A-laco','N-brilho','M-manga','N-ombro']
order_g=['E-capa','P-cetim','VB','P-recortes','VM','P-babados','E-tule','P-bufante','E-corset','V-paete']
seq=[x for pair in zip(order_ng,order_g) for x in pair]
FIX={'M-corset','M-babados','M-manga','P-recortes'}
cuts={}
for i in range(1,8):
  im=np.array(Image.open(f'p{i}.png').convert('RGB'));z=np.load(f'cuts{i}.npz')
  for j in range(len(z.files)):
    d=z[f'arr_{j}'].astype(np.uint8);key=names[(i,j)][2]
    if key in FIX:
      ys,xs=np.nonzero(d);y0,y1=ys.min(),ys.max();Hh=y1-y0
      occ=d[y0+int(Hh*.3):y0+int(Hh*.7)].mean(0);xa,xb=xs.min(),xs.max();c=(xa+xb)//2
      x=c
      while x>xa and occ[x]>0.4:x-=1
      if x-xa<0.22*(xb-xa): d[y0+int(Hh*.12):,:x]=0
      x=c
      while x<xb and occ[x]>0.4:x+=1
      if xb-x<0.22*(xb-xa): d[y0+int(Hh*.12):,x+1:]=0
      n,cc,st,_=cv2.connectedComponentsWithStats(d);d=(cc==1+np.argmax(st[1:,4])).astype(np.uint8)
    a=cv2.GaussianBlur(d.astype(np.float32),(0,0),1.2);a=np.clip((a-0.5)*2.5+0.5,0,1)
    ys,xs=np.nonzero(d);rgba=np.dstack([im,(a*255).astype(np.uint8)])[ys.min():ys.max()+1,xs.min():xs.max()+1]
    cuts[key]=(rgba,names[(i,j)])
meta=[]
for k,key in enumerate(seq):
  rgba,(nm,desc,_)=cuts[key];img=Image.fromarray(rgba)
  img=img.resize((max(1,round(img.width*1100/img.height)),1100),Image.LANCZOS)
  a=np.array(img)[...,3];cols=np.nonzero((a[:66]>128).any(0))[0]
  fn=f'n{k+1:02d}.png';img.save(S+'loja2/img/'+fn,optimize=True)
  meta.append(dict(img=fn,key=key,name=nm,desc=desc,ar=round(img.width/img.height,4),sl=round(cols.min()/img.width,3),sr=round(cols.max()/img.width,3)))
json.dump(meta,open(S+'loja2/dresses.json','w'),ensure_ascii=False,indent=0)
sheet=Image.new('RGB',(10*160,2*360),(240,236,232))
for k,m in enumerate(meta):
  im=Image.open(S+'loja2/img/'+m['img']);im.thumbnail((150,350));sheet.paste(im,((k%10)*160+5,(k//10)*360+5),im)
sheet.save('order.jpg')
