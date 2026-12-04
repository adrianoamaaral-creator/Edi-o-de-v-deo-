import numpy as np,cv2
from PIL import Image
def split(i):
  im=np.array(Image.open(f'p{i}.png').convert('RGB'));H,W=im.shape[:2]
  M=np.load(f'bir{i}.npy').astype(np.float32)
  z=np.load(f'cuts{i}.npz');ds=[z[f'arr_{j}'].astype(np.uint8) for j in range(len(z.files))]
  dist=np.stack([cv2.distanceTransform((1-d).astype(np.uint8),cv2.DIST_L2,5) for d in ds])
  own=dist.argmin(0);mind=dist.min(0)
  outs=[]
  for j,d in enumerate(ds):
    ys,xs=np.nonzero(d);top=ys.min();x0,x1=xs.min(),xs.max()
    cx=xs[ys<top+40].mean()
    keep=(own==j)&(mind<35)
    keep[:top+60]=False
    cxs=[np.nonzero(dd)[1][np.nonzero(dd)[0]<np.nonzero(dd)[0].min()+40].mean() for dd in ds]
    X=np.arange(W);nearest=np.argmin(np.abs(X[None,:]-np.array(cxs)[:,None]),0)==j
    hz=np.zeros((H,W),bool);hz[max(0,top-200):top+60,max(0,int(cx-170)):int(cx+170)]=True
    keep|=hz&nearest[None,:]&((own==j)|(mind>=35)|(np.arange(H)[:,None]<top+60))
    a=M*keep
    b=(a>0.5).astype(np.uint8)
    # remove rack bar rows near the top of this item: rows with long runs in the hook area
    ys2=np.nonzero(b.any(1))[0];t2=ys2.min()
    for y in range(t2,min(t2+60,H)):
      r=np.nonzero(b[y])[0]
      if len(r) and (r.max()-r.min())>60: a[y]=0;b[y]=0
    n,cc,st,_=cv2.connectedComponentsWithStats(b)
    k=1+np.argmax(st[1:,4]);comp=(cc==k)
    comp=cv2.dilate(comp.astype(np.uint8),np.ones((3,3),np.uint8))>0
    a=a*comp
    # remove neighbour slivers: components (above 85% height) not connected to the main body
    b=(a>0.5).astype(np.uint8);ys3,xs3=np.nonzero(b);y0,y1=ys3.min(),ys3.max();hh=y1-y0
    up=b.copy();cut=y0+int(hh*0.86);up[cut:]=0
    n,cc,st,_=cv2.connectedComponentsWithStats(up)
    if n>2:
      col=int(cx);lab_main=np.bincount(cc[:,max(0,col-3):col+4].ravel(),minlength=n);lab_main[0]=0;mk=int(np.argmax(lab_main))
      for k in range(1,n):
        if k==mk or st[k,4]<30: continue
        sl=(cc==k);a[sl]=0
        xk=np.nonzero(sl)[1]
        if xk.mean()<cx: a[cut:,:xk.max()+1]=0
        else: a[cut:,xk.min():]=0
    b=(a>0.5).astype(np.uint8);n,cc,st,_=cv2.connectedComponentsWithStats(b);k=1+np.argmax(st[1:,4])
    a=a*(cv2.dilate((cc==k).astype(np.uint8),np.ones((3,3),np.uint8))>0)
    outs.append(a)
  return im,outs
if __name__=='__main__':
  ovs=[]
  for i in range(1,8):
    im,outs=split(i);np.savez_compressed(f'cut2_{i}.npz',*[o.astype(np.float16) for o in outs])
    H,W=im.shape[:2];v=np.full((H,W,3),(235,230,225),np.float32)
    pal=[(255,60,60),(60,160,255),(255,200,0),(180,60,255)]
    for j,a in enumerate(outs):
      ed=(cv2.morphologyEx((a>0.5).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8))>0)
      v=v*(1-a[...,None])+im*a[...,None];v[ed]=pal[j]
    ovs.append(Image.fromarray(v.astype(np.uint8)).resize((300,int(300*H/W))));print(i)
  s=Image.new('RGB',(2100,500),(235,230,225));[s.paste(o,(k*300,0)) for k,o in enumerate(ovs)];s.save('split2.jpg')
