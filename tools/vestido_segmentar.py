import json,sys,numpy as np,onnxruntime as ort,cv2
from PIL import Image
S='/tmp/claude-0/s/626882520215/scratchpad/'
items={i['ref']:i for i in json.load(open(S+'cat/items.json'))}
from seglist import picks
sess=ort.InferenceSession(S+'model/seg.onnx')
mean=np.array([.485,.456,.406]);std=np.array([.229,.224,.225])
for p in picks:
  it=items[p];im=np.array(Image.open(f"{S}cat/site_flordelotus/fotos/{it['foto']}.jpg").convert('RGB'))
  H,W=im.shape[:2]
  x=cv2.resize(im,(512,512),interpolation=cv2.INTER_LINEAR)/255.;x=((x-mean)/std).transpose(2,0,1)[None].astype(np.float32)
  lg=sess.run(None,{sess.get_inputs()[0].name:x})[0][0]
  lg=np.stack([cv2.resize(c,(W,H),interpolation=cv2.INTER_LINEAR) for c in lg]);lab=lg.argmax(0).astype(np.uint8)
  np.save(f"{S}work/{p}.npy",lab)
  col=np.array([[0,0,0]]+[[int(255*((k*37)%11)/11),int(255*((k*71)%13)/13),int(255*((k*13)%7)/7)] for k in range(1,18)],np.uint8)
  ov=(im*.5+col[lab]*.5).astype(np.uint8)
  Image.fromarray(np.hstack([im,ov])).resize((W//2*2//2,H//2)).save(f"{S}work/ov_{p}.jpg")
  print(p,W,H,{k:int((lab==k).sum()) for k in np.unique(lab)})
