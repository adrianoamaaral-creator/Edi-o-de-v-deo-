import numpy as np,json
from PIL import Image
S='/tmp/claude-0/s/626882520215/scratchpad/loja5/'
meta=json.load(open(S+'dresses.json'))
STRAPLESS={'M-corset','q9','q7','A-laco','q3','q10','VM'}
for m in meta:
  a=np.array(Image.open(S+'img/'+m['img']))[...,3]>128;H,W=a.shape
  band=a[int(H*.13):int(H*.2)];xs=[np.nonzero(r)[0] for r in band if r.any()]
  bl=np.median([x.min() for x in xs]);br=np.median([x.max() for x in xs]);bx=(bl+br)/2;bw=br-bl
  def side(x0,x1):
    x0=int(max(0,x0));x1=int(min(W,x1));sub=a[:,x0:x1];r=np.nonzero(sub.any(1))[0];yt=r.min()
    c=np.nonzero(sub[yt:yt+8].any(0))[0]+x0
    # take the cluster nearest the outside
    return [round(float(np.median(c))/W,4),round(yt/H,4)]
  L=side(bl-0.15*bw,bx-0.03*bw);R=side(bx+0.03*bw,br+0.15*bw)
  m.update(bx=round(bx/W,4),bw=round(bw/W,4),L=L,R=R,mode='strapless' if m['key'] in STRAPLESS else 'shoulders')
  print(m['key'],m['mode'],L,R)
json.dump(meta,open(S+'dresses.json','w'),ensure_ascii=False,indent=0)
