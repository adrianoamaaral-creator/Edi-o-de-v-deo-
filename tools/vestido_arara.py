import numpy as np,cv2
from PIL import Image,ImageFilter
S='/tmp/claude-0/s/626882520215/scratchpad/'
bg0=Image.open(S+'scene/bg_hangers2.png').convert('RGB')
HOOKS=[218,447,690,937];TOP=372;HEM=1222
groups=[['Azul Royal 179','Fúcsia 142','Dourado 203','Verde Oliva 155'],
        ['Lavanda 218','Vermelho 080','Preto 280'],
        ['Terracota 196','Amarelo Manteiga 178','Rose 173']]
MIDI={'Verde Oliva 155'}
WIDE={'Fúcsia 142','Lavanda 218','Amarelo Manteiga 178','Preto 280'}
def place(canvas,ref,cx):
  d=Image.open(f"{S}cut/{ref}.png");w,h=d.size
  a=np.array(d)[...,3]
  # top: first row with alpha
  rows=np.nonzero(a.max(1)>128)[0];t=rows[0]
  L=(HEM-TOP)*(0.78 if ref in MIDI else 1.0)
  sc=L/(h-t);cap=(400 if ref in WIDE else 300)
  sx=max(min(sc,cap/w),0.62*sc)
  d=d.resize((int(w*sx),int(h*sc)),Image.LANCZOS)
  # tone: slightly match scene warmth
  arr=np.array(d).astype(np.float32);arr[...,:3]*=np.array([1.02,1.0,0.97]);d=Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
  x=int(cx-d.width/2);y=int(TOP-t*sc)
  # soft shadow behind (to the right/down) on the scene
  sh=Image.new('L',canvas.size,0);sh.paste(d.split()[3],(x+10,y+12));sh=sh.filter(ImageFilter.GaussianBlur(14))
  c=np.array(canvas).astype(np.float32);c*=1-np.array(sh)[...,None]/255*0.25;canvas=Image.fromarray(c.astype(np.uint8))
  # contact shadow on the floor under the hem
  fs=Image.new('L',canvas.size,0);from PIL import ImageDraw as D
  D.Draw(fs).ellipse([x+8,y+d.height-10,x+d.width-8,y+d.height+22],fill=150);fs=fs.filter(ImageFilter.GaussianBlur(12))
  c=np.array(canvas).astype(np.float32);c*=1-np.array(fs)[...,None]/255*0.45;canvas=Image.fromarray(c.astype(np.uint8))
  canvas.paste(d,(x,y),d)
  return canvas,(y+d.height)
def scene(refs,out):
  c=bg0.copy()
  slots=HOOKS[:len(refs)] if len(refs)==4 else [HOOKS[0],HOOKS[1],HOOKS[2]]
  bottoms=[]
  for r,cx in zip(refs,slots):
    c,b=place(c,r,cx);bottoms.append((cx,b))
  c.save(out,quality=94)
if __name__=='__main__':
  import os;os.makedirs(S+'rack',exist_ok=True)
  for k,g in enumerate(groups): scene(g,f"{S}rack/arara_{k+1}.jpg")
