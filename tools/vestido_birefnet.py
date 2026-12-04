import numpy as np,cv2,onnxruntime as ort,sys
from PIL import Image
S='/tmp/claude-0/s/626882520215/scratchpad/'
so=ort.SessionOptions();so.intra_op_num_threads=4
sess=ort.InferenceSession(S+'model/birefnet.onnx',so)
mean=np.array([.485,.456,.406]);std=np.array([.229,.224,.225])
def matte(img):
  h,w=img.shape[:2]
  x=cv2.resize(img,(1024,1024),interpolation=cv2.INTER_LINEAR)/255.;x=((x-mean)/std).transpose(2,0,1)[None].astype(np.float32)
  o=sess.run(None,{'input_image':x})[0][0,0]
  if o.min()<0 or o.max()>1: o=1/(1+np.exp(-o))
  return cv2.resize(o.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR)
if __name__=='__main__':
  import time
  for i in range(1,8):
    t=time.time();im=np.array(Image.open(f'p{i}.png').convert('RGB'))
    m=matte(im);np.save(f'bir{i}.npy',m.astype(np.float16));print(i,round(time.time()-t,1),m.min(),m.max())
