import numpy as np,cv2
from PIL import Image
res={}
for i in range(1,8):
  z=np.load(f'cut2_{i}.npz');old=np.load(f'cuts{i}.npz')
  out={}
  for f in z.files:
    a=z[f].astype(np.float32)
    om=old[f] if f in old.files else None
    b=a>0.4;ys,xs=np.nonzero(b);y0,y1=ys.min(),ys.max()
    cx=int(np.median(xs[ys>y0+(y1-y0)*0.5]))
    for y in range(y0+int((y1-y0)*0.45),y1+1):
      r=b[y].astype(np.int8);d=np.diff(np.r_[0,r,0]);st=np.nonzero(d==1)[0];en=np.nonzero(d==-1)[0]
      if len(st)<2: continue
      # main = run nearest to center, then merge neighbours with gap<=18
      k=int(np.argmin([0 if s<=cx<e else min(abs(s-cx),abs(e-cx)) for s,e in zip(st,en)]))
      lo,hi=k,k
      while lo>0 and st[lo]-en[lo-1]<=18: lo-=1
      while hi<len(st)-1 and st[hi+1]-en[hi]<=18: hi+=1
      a[y,:max(0,st[lo]-2)]=0;a[y,en[hi]+2:]=0
    b=(a>0.5).astype(np.uint8);n,cc,s2,_=cv2.connectedComponentsWithStats(b);k=1+np.argmax(s2[1:,4])
    a=a*(cv2.dilate((cc==k).astype(np.uint8),np.ones((3,3),np.uint8))>0)
    out[f]=a.astype(np.float16)
  np.savez_compressed(f'cut3_{i}.npz',**out)
tiles=[]
for i in range(1,8):
  im=np.array(Image.open(f'p{i}.png').convert('RGB')).astype(np.float32);z=np.load(f'cut3_{i}.npz')
  for f in z.files:
    a=z[f].astype(np.float32);ys,xs=np.nonzero(a>0.3)
    v=im*a[...,None]+np.array([235,230,225])*(1-a[...,None])
    c=Image.fromarray(v[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.uint8));c.thumbnail((190,420));tiles.append(c)
s=Image.new('RGB',(10*200,2*430),(235,230,225))
for k,t in enumerate(tiles): s.paste(t,((k%10)*200+5,(k//10)*430+5))
s.save('tiles3.jpg')
