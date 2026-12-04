import numpy as np,cv2
from PIL import Image
EXP=[2,4,2,2,4,2,4]
def run(i,show=True):
  im=np.array(Image.open(f'p{i}.png').convert('RGB'));H,W=im.shape[:2]
  lab=np.load(f'lab{i}.npy')
  m=np.isin(lab,[4,5,6,7,8,17]).astype(np.uint8)
  m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
  n,cc,st,_=cv2.connectedComponentsWithStats(m)
  big=[k for k in range(1,n) if st[k,4]>0.01*H*W]
  m=np.isin(cc,big).astype(np.uint8)
  # grabcut refine
  gc=np.full((H,W),cv2.GC_BGD,np.uint8)
  gc[cv2.dilate(m,np.ones((31,31),np.uint8))>0]=cv2.GC_PR_BGD
  gc[m>0]=cv2.GC_PR_FGD
  gc[cv2.erode(m,np.ones((25,25),np.uint8))>0]=cv2.GC_FGD
  bgd=np.zeros((1,65));fgd=np.zeros((1,65))
  cv2.grabCut(cv2.cvtColor(im,cv2.COLOR_RGB2BGR),gc,None,bgd,fgd,4,cv2.GC_INIT_WITH_MASK)
  g=((gc==cv2.GC_FGD)|(gc==cv2.GC_PR_FGD)).astype(np.uint8)
  g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
  ff=g.copy();msk=np.zeros((H+2,W+2),np.uint8);cv2.floodFill(ff,msk,(0,0),1);g|=(1-ff)
  # seeds from bodice band
  ys=np.nonzero(g.any(1))[0];y0,y1=ys.min(),ys.max();hh=y1-y0
  band=np.zeros_like(g);a,b=y0+int(hh*0.07),y0+int(hh*0.16);band[a:b]=g[a:b]
  band=cv2.erode(band,np.ones((9,9),np.uint8))
  n,cc,st,cen=cv2.connectedComponentsWithStats(band)
  comps=sorted([k for k in range(1,n)],key=lambda k:-st[k,4])[:EXP[i-1]]
  comps=sorted(comps,key=lambda k:cen[k][0])
  cx=np.array([cen[k][0] for k in comps])
  X=np.arange(W)[None,:]
  owner=np.argmin(np.abs(X[...,None]-cx[None,None,:]),axis=2)  # 1xW
  outs=[]
  for j in range(len(comps)):
    d=(g&(owner==j)).astype(np.uint8)
    n2,c2,s2,_=cv2.connectedComponentsWithStats(d)
    if n2>1: d=(c2==1+np.argmax(s2[1:,4])).astype(np.uint8)
    d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    ff=d.copy();msk=np.zeros((H+2,W+2),np.uint8);cv2.floodFill(ff,msk,(0,0),1);d|=(1-ff)
    lab_im=cv2.cvtColor(im,cv2.COLOR_RGB2LAB).astype(np.float32)
    med=np.median(lab_im[d>0],0);sd=lab_im[d>0].std(0)+4
    dist=np.sqrt((((lab_im-med)/sd)**2)[...,1:].sum(2)+(((lab_im[...,0]-med[0])/(sd[0]*2.2))**2))
    pts=cv2.findNonZero(d);hull=cv2.convexHull(pts);hm=np.zeros_like(d);cv2.fillConvexPoly(hm,hull,1)
    add=((dist<2.2)&(hm>0)&(owner==j)).astype(np.uint8)
    d=d|add
    d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    n2,c2,s2,_=cv2.connectedComponentsWithStats(d)
    if n2>1: d=(c2==1+np.argmax(s2[1:,4])).astype(np.uint8)
    d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8))
    ff=d.copy();msk=np.zeros((H+2,W+2),np.uint8);cv2.floodFill(ff,msk,(0,0),1);d|=(1-ff)
    outs.append(d)
  return im,outs
if __name__=='__main__':
  pal=[(255,0,0),(0,200,255),(255,220,0),(200,0,255)]
  ovs=[]
  for i in range(1,8):
    im,outs=run(i);ov=im.copy()
    for j,d in enumerate(outs): ov[d>0]=(ov[d>0]*0.4+np.array(pal[j])*0.6).astype(np.uint8)
    np.savez_compressed(f'cuts{i}.npz',*outs)
    H,W=im.shape[:2];ovs.append(Image.fromarray(ov).resize((300,int(300*H/W))));print(i,len(outs))
  s=Image.new('RGB',(300*7,500));[s.paste(o,(k*300,0)) for k,o in enumerate(ovs)];s.save('ov2.jpg')
