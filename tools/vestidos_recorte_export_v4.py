import numpy as np,cv2,json,sys
from PIL import Image
sys.path.insert(0,'../novas')
S='/tmp/claude-0/s/626882520215/scratchpad/'
src=open('../novas/export3.py').read();names=eval(src[src.index('names=')+6:src.index('order_ng')])
key2ij={v[2]:k for k,v in names.items()}
new={'q1':('Vestido Fúcsia','Tule plissado com laço'),'q2':('Vestido Verde Oliva','Ombro único com laço'),
 'q3':('Vestido Preto','Tule com brilho em camadas'),'q4':('Vestido Terracota','Corset em cetim com capa'),
 'q5':('Vestido Grafite','Cetim com decote transpassado'),'q6':('Vestido Pêssego','Ombro único com manga e recorte'),
 'q7':('Vestido Azul Marinho','Cetim ombro a ombro com fenda'),'q8':('Vestido Preto','Cetim com corset e fenda'),
 'q9':('Vestido Azul Turquesa','Brilho tomara que caia'),'q10':('Vestido Verde Sálvia','Cetim com corset drapeado')}
NG=['M-corset','q9','A-chiffon','q7','q1','N-paete','q4','A-laco','q6','q3','M-laco','q5','N-camadas','q8','M-manga']
G=['E-capa','P-cetim','VB','q2','E-tule','P-babados','q10','VM','E-corset']
gpos=[round((k+0.5)*24/9) for k in range(9)];seq=[];ni=iter(NG);gi=iter(G)
for p in range(24): seq.append(next(gi) if p in gpos else next(ni))
print(seq)
def rgba_of(key):
  if key in new:
    i=int(key[1:]);im=np.array(Image.open(f'q{i}.png').convert('RGB'));a=np.load(f'cut{i}.npy').astype(np.float32);nm=new[key]
  else:
    i,j=key2ij[key];im=np.array(Image.open(f'../novas/p{i}.png').convert('RGB'))
    old=np.load(f'../novas/cuts{i}.npz')[f'arr_{j}'];a=np.load(f'../novas/cut4_{i}.npz')[f'arr_{j}'].astype(np.float32)
    a[:np.nonzero(old.any(1))[0].min()]=0
    n,cc,st,_=cv2.connectedComponentsWithStats((a>0.5).astype(np.uint8));k=1+np.argmax(st[1:,4])
    a=a*(cv2.dilate((cc==k).astype(np.uint8),np.ones((5,5),np.uint8))>0);nm=names[(i,j)][:2]
  ys,xs=np.nonzero(a>0.05)
  return np.dstack([im,(np.clip(a,0,1)*255).astype(np.uint8)])[ys.min():ys.max()+1,xs.min():xs.max()+1],nm
meta=[]
for k,key in enumerate(seq):
  rgba,(nm,desc)=rgba_of(key);img=Image.fromarray(rgba)
  img=img.resize((max(1,round(img.width*1100/img.height)),1100),Image.LANCZOS)
  a=np.array(img)[...,3];cols=np.nonzero((a[:66]>128).any(0))[0]
  fn=f'n{k+1:02d}.png';img.save(S+'loja4/img/'+fn,optimize=True)
  meta.append(dict(img=fn,key=key,name=nm,desc=desc,ar=round(img.width/img.height,4),sl=round(cols.min()/img.width,3),sr=round(cols.max()/img.width,3)))
json.dump(meta,open(S+'loja4/dresses.json','w'),ensure_ascii=False,indent=0)
sheet=Image.new('RGB',(12*160,2*360),(240,236,232))
for k,m in enumerate(meta):
  im=Image.open(S+'loja4/img/'+m['img']);im.thumbnail((150,350));sheet.paste(im,((k%12)*160+5,(k//12)*360+5),im)
sheet.save('order.jpg')
