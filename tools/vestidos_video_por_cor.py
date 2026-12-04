import numpy as np,json,sys,shutil,os
from PIL import Image
S='/tmp/claude-0/s/626882520215/scratchpad/'
CFG=json.loads(sys.argv[1]);out=S+CFG['dir']+'/'
shutil.rmtree(out,ignore_errors=True);shutil.copytree(S+'loja9',out)
for f in os.listdir(out+'img'):
  if f.startswith('n') and f[1].isdigit(): os.remove(out+'img/'+f)
os.chdir(S+'novas2')
src=open('export4.py').read();exec(src[:src.index('meta=[]')].replace("print(seq)",""))
STRAPLESS={'M-corset','q9','q7','A-laco','q3','q10','VM','P-bufante'}
EXT={'q1':(179,344,570,7,26),'VB':(72,254,348,7.5,26),'E-corset':(106,272,400,9,24)}
meta=[]
for k,key in enumerate(CFG['keys']):
  rgba,(nm,desc)=rgba_of(key);img=Image.fromarray(rgba)
  img=img.resize((max(1,round(img.width*1100/img.height)),1100),Image.LANCZOS)
  fn=f'n{k+1:02d}.png';img.save(out+'img/'+fn,optimize=True)
  im=np.array(img);a=im[...,3]>128;H,W=a.shape
  band=a[int(H*.13):int(H*.2)];xs=[np.nonzero(r)[0] for r in band if r.any()]
  bl=np.median([x.min() for x in xs]);br=np.median([x.max() for x in xs]);bx=(bl+br)/2;bw=br-bl
  def side(x0,x1):
    x0=int(max(0,x0));x1=int(min(W,x1));sub=a[:,x0:x1];r=np.nonzero(sub.any(1))[0];yt=r.min()
    c=np.nonzero(sub[yt:yt+8].any(0))[0]+x0;return [round(float(np.median(c))/W,4),round(yt/H,4)]
  def topat(x):
    x=int(np.clip(x,0,W-1));c=np.nonzero(a[:,max(0,x-3):x+4].any(1))[0];return c.min()
  reg=im[int(H*.02):int(H*.12)];msk=reg[...,3]>200;px=reg[...,:3][msk].astype(float);lum=px.mean(1)
  px=px[(lum>np.percentile(lum,25))&(lum<np.percentile(lum,75))]
  m=dict(img=fn,key=key,name=nm,desc=desc,ar=round(W/H,4),bx=round(bx/W,4),bw=round(bw/W,4),
    L=side(bl-0.15*bw,bx-0.03*bw),R=side(bx+0.03*bw,br+0.15*bw),mode='strapless' if key in STRAPLESS else 'shoulders',
    col='#%02x%02x%02x'%tuple(int(v) for v in np.median(px,0)))
  for kk,sg in (('inL',-1),('inR',1)):
    x=bx+sg*0.27*bw;m[kk]=[round(x/W,4),round(topat(x)/H,4)]
  if key in EXT:
    t1,t2,w0,sw,dr=EXT[key];m['ext']=dict(tips=[round(t1/w0,4),round(t2/w0,4)],sw=sw,drop=dr,halter=0)
  meta.append(m)
json.dump(meta,open(out+'dresses.json','w'),ensure_ascii=False,indent=0)
s=open(out+'index.html').read()
for a,b in [('COLEÇÃO AZUL MARINHO',CFG['title']),("'Vestido azul marinho · ","m.name+' · "),('#1f2a4d',CFG['accent']),('💙',CFG['emoji'])]:
  assert a in s,a;s=s.replace(a,b)
open(out+'index.html','w').write(s)
print('ok',len(meta))
