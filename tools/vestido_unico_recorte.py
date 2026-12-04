import numpy as np,cv2
from PIL import Image
tiles=[]
for i in range(1,11):
  im=np.array(Image.open(f'q{i}.png').convert('RGB'));H,W=im.shape[:2]
  lab=np.load(f'lab{i}.npy');b=np.load(f'bir{i}.npy').astype(np.float32)
  m=np.isin(lab,[4,5,6,7,8,17]).astype(np.uint8)
  # component of seg mask with most overlap with birefnet foreground
  n,cc,st,_=cv2.connectedComponentsWithStats(m)
  ov=[((cc==k)&(b>0.5)).sum() for k in range(n)];ov[0]=0;k=int(np.argmax(ov));sm=(cc==k).astype(np.uint8)
  top=np.nonzero(sm.any(1))[0].min()
  reg=cv2.dilate(sm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))
  a=b*reg;a[:top]=0
  n,cc,st,_=cv2.connectedComponentsWithStats((a>0.5).astype(np.uint8));k=1+np.argmax(st[1:,4])
  a=a*(cv2.dilate((cc==k).astype(np.uint8),np.ones((5,5),np.uint8))>0)
  np.save(f'cut{i}.npy',a.astype(np.float16))
  ys,xs=np.nonzero(a>0.3);v=im*a[...,None]+np.array([235,230,225])*(1-a[...,None])
  c=Image.fromarray(v[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.uint8));c.thumbnail((190,420));tiles.append(c)
s=Image.new('RGB',(10*200,430),(235,230,225))
for k,t in enumerate(tiles): s.paste(t,(k*200+5,5))
s.save('tiles.jpg')
