import json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter,ImageFont
S='/tmp/claude-0/s/626882520215/scratchpad/'
items={i['ref']:i for i in json.load(open(S+'cat/items.json'))}
from seglist import picks,mannequin,wide,straps
W,H=1080,1350
def dress_cut(ref):
  it=items[ref];im=np.array(Image.open(f"{S}cat/site_flordelotus/fotos/{it['foto']}.jpg").convert('RGB'))
  lab=np.load(f"{S}work/{ref}.npy")
  m=np.isin(lab,[4,5,7,8]).astype(np.uint8)
  h,w=m.shape
  hsv=cv2.cvtColor(im,cv2.COLOR_RGB2HSV)
  if ref in mannequin: m[(hsv[...,2]<95)&(hsv[...,1]<90)]=0
  bot=int(h*0.90)
  br=((hsv[...,1]<60)&(hsv[...,2]>190)).mean(1)
  bars=[y for y in range(bot,h) if br[y]>0.2]
  if bars: m[min(bars)-1:]=0
  m[bot:][(hsv[bot:,...,1]<40)&(hsv[bot:,...,2]>200)]=0
  m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
  n,cc,st,_=cv2.connectedComponentsWithStats(m);k=1+np.argmax(st[1:,4]);m=(cc==k).astype(np.uint8)
  # fill enclosed holes
  ff=m.copy();h,w=m.shape;msk=np.zeros((h+2,w+2),np.uint8);cv2.floodFill(ff,msk,(0,0),1);m=m|(1-ff)
  ys,xs=np.nonzero(m);ya,yb=ys.min(),ys.max()
  start=ya+int((yb-ya)*0.18)
  from scipy.ndimage import minimum_filter1d as mn, maximum_filter1d as mx
  rows=range(start,yb+1);Ls=[];Rs=[]
  for y in rows:
    r=np.nonzero(m[y])[0]
    Ls.append(r[0] if len(r) else w);Rs.append(r[-1] if len(r) else 0)
  Ls=np.array(Ls,float);Rs=np.array(Rs,float);k=max(5,int((yb-ya)*(0.45 if ref in wide else 0.25)))
  Lc=mx(mn(Ls,k,mode='nearest'),k,mode='nearest');Lc=np.minimum(Ls,Lc)
  Rc=mn(mx(Rs,k,mode='nearest'),k,mode='nearest');Rc=np.maximum(Rs,Rc)
  if ref in wide:
    wi=int(len(Ls)*0.15)
    Lc[wi:]=np.minimum.accumulate(Lc[wi:]);Rc[wi:]=np.maximum.accumulate(Rc[wi:])
  fill=np.zeros_like(m)
  for i,y in enumerate(rows):
    if Rc[i]>=Lc[i]: fill[y,int(Lc[i]):int(Rc[i])+1]=1
  occ=cv2.dilate(np.isin(lab,[2,11,12,13,14,15,16]).astype(np.uint8),np.ones((5,5),np.uint8))
  fill=fill&(occ|m)
  if ref in wide:
    hgt=yb-ya;a0,a1=ya+int(hgt*.2),ya+int(hgt*.45)
    wd=[m[y].sum() for y in range(a0,a1)];wy=a0+int(np.argmin(wd))
    if ref=='Preto 280': wy=ya+int(hgt*.17)
    pts=np.column_stack(np.nonzero(m[wy:]))[:,::-1]+[0,wy]
    hull=cv2.convexHull(pts.astype(np.int32));hm2=np.zeros_like(m);cv2.fillConvexPoly(hm2,hull,1)
    fill=m|hm2
  hole=(fill==1)&(m==0)
  if hole.any():
    unk=((cv2.erode(m,np.ones((5,5),np.uint8))==0)|cv2.dilate(hole.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)).astype(np.uint8)*255
    inp=cv2.inpaint(im,unk,7,cv2.INPAINT_TELEA);hm=cv2.dilate(hole.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)[...,None];im=np.where(hm,inp,im)
  m=m|fill
  m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),2.2)>0.5).astype(np.uint8)
  ys,xs=np.nonzero(m);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
  pad=4;y0=max(0,y0-pad);x0=max(0,x0-pad);y1=min(h,y1+pad+1);x1=min(w,x1+pad+1)
  crop=im[y0:y1,x0:x1];mc=m[y0:y1,x0:x1]
  from vestido_upscale import up
  U=np.asarray(up(Image.fromarray(crop))).astype(np.float32)
  L=cv2.resize(crop,(U.shape[1],U.shape[0]),interpolation=cv2.INTER_CUBIC).astype(np.float32)
  sg=6;U=U+(cv2.GaussianBlur(L,(0,0),sg)-cv2.GaussianBlur(U,(0,0),sg))
  mU=cv2.resize(mc.astype(np.float32),(U.shape[1],U.shape[0]),interpolation=cv2.INTER_LINEAR)
  mU=cv2.GaussianBlur(mU,(0,0),3)
  return np.clip(U,0,255).astype(np.uint8),mU
def hanger(d,cx,top,yl,xl,xr,yr,s):
  wood=(196,160,118);dark=(120,92,62);gold=(176,150,98)
  # hook
  r=int(34*s);hb=top+int(70*s)
  d.arc([cx-r,top,cx+r,top+2*r],200,360+20,fill=gold,width=int(7*s))
  d.line([cx+r*0.0,top+2*r-int(2*s),cx,hb],fill=gold,width=int(7*s))
  d.ellipse([cx-int(9*s),hb-int(9*s),cx+int(9*s),hb+int(9*s)],fill=gold)
  # arms (thick, rounded)
  t=int(20*s)
  for (ex,ey) in [(xl,yl),(xr,yr)]:
    d.line([cx,hb+int(6*s),ex,ey],fill=dark,width=t+int(4*s))
    d.line([cx,hb+int(4*s),ex,ey-int(2*s)],fill=wood,width=t)
    d.ellipse([ex-t//2-2,ey-t//2-2,ex+t//2+2,ey+t//2+2],fill=dark)
    d.ellipse([ex-t//2,ey-t//2-int(2*s),ex+t//2,ey+t//2-int(2*s)],fill=wood)
def bg():
  y=np.linspace(0,1,H)[:,None,None];x=np.linspace(-1,1,W)[None,:,None]
  top=np.array([246,238,232]);bot=np.array([232,216,206])
  img=top*(1-y)+bot*y; img=img*(1-0.06*x**2)
  # floor line hint
  return Image.fromarray(np.clip(img,0,255).astype(np.uint8))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',34)
fsm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
def render(ref,out):
  rgb,m=dress_cut(ref);h,w=m.shape
  maxh=H-300;maxw=W-200;sc=min(maxh/h,maxw/w)
  nw,nh=int(w*sc),int(h*sc)
  rgbB=cv2.resize(rgb,(nw,nh),interpolation=cv2.INTER_LANCZOS4)
  a=cv2.resize(m,(nw,nh),interpolation=cv2.INTER_AREA);a=np.clip((a-0.5)*3+0.5,0,1)
  ox=(W-nw)//2;oy=170
  canvas=bg()
  # shadow
  sh=np.zeros((H,W),np.float32);sh[oy+18:oy+18+nh,ox+22:ox+22+nw]=a
  sh=cv2.GaussianBlur(sh,(0,0),18)*0.28
  c=np.array(canvas).astype(np.float32);c=c*(1-sh[...,None]*0.9)
  canvas=Image.fromarray(c.astype(np.uint8))
  # shoulder points: in top 10% rows, extreme points
  ys,xs=np.nonzero(a[:max(3,int(nh*0.10))]>0.5)
  cx=ox+nw//2
  li=np.argmin(xs);ri=np.argmax(xs)
  # use topmost points left/right of center instead (straps)
  L=xs<nw//2;R=~L
  def topmost(mask):
    yy=ys[mask];xx=xs[mask];k=np.argmin(yy);return xx[k],yy[k]
  lx,ly=topmost(L) if L.any() else (xs[li],ys[li]);rx,ry=topmost(R) if R.any() else (xs[ri],ys[ri])
  s=1.0
  shoulder_y=oy+min(ly,ry)+14
  half=max(abs(lx-nw//2),abs(rx-nw//2))+12
  half=max(half,int(nw*0.22));half=min(half,int(nw*0.42))
  top=shoulder_y-int(150*s)
  d=ImageDraw.Draw(canvas)
  hanger(d,cx,top,shoulder_y+30,cx-half,cx+half,shoulder_y+30,s)
  # composite dress over hanger
  c=np.array(canvas).astype(np.float32);reg=c[oy:oy+nh,ox:ox+nw]
  reg[:]=reg*(1-a[...,None])+rgbB*a[...,None];canvas=Image.fromarray(c.astype(np.uint8))
  d=ImageDraw.Draw(canvas)
  if False:
    hb=top+70;arr=np.array(canvas)
    for (px,py),ex in [((lx,ly),cx-half),((rx,ry),cx+half)]:
      X=ox+px;Y=oy+py+6
      ty=hb+(shoulder_y+30-hb)*abs(X-cx)/max(1,abs(ex-cx))
      patch=rgbB[max(0,py):py+25,max(0,px-12):px+12].reshape(-1,3)
      col=tuple(int(v*0.85) for v in np.median(patch,0)) if len(patch) else (80,60,60)
      d.line([X,Y,X+(cx-X)*0.06,ty+4],fill=col,width=6)
  it=items[ref]
  t=it['ref'];tw=d.textlength(t,font=font);d.text(((W-tw)/2,H-92),t,font=font,fill=(92,64,58))
  t2=(f"Tam. {it['tam']}  ·  " if it['tam'] else '')+'Flor de Lótus';tw=d.textlength(t2,font=fsm);d.text(((W-tw)/2,H-48),t2,font=fsm,fill=(140,110,100))
  canvas.save(out,quality=93)
if __name__=='__main__':
  import sys,os
  os.makedirs(S+'final8',exist_ok=True)
  for k,p in enumerate(picks):
    render(p,f"{S}final8/{k+1:02d}_{p.replace(' ','_')}.jpg");print(p)
