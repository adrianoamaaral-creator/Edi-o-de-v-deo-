import sys,numpy as np,onnxruntime as ort
from PIL import Image
S='/tmp/claude-0/s/626882520215/scratchpad/'
so=ort.SessionOptions();so.intra_op_num_threads=4
sess=ort.InferenceSession(S+'model/esrgan.onnx',so)
def up(img,T=64,O=8):
  a=np.asarray(img.convert('RGB'),np.float32)/255.;h,w,_=a.shape
  ph=(-(h-O))%(T-O);pw=(-(w-O))%(T-O)
  a=np.pad(a,((0,ph),(0,pw),(0,0)),mode='reflect');H,W,_=a.shape
  out=np.zeros((H*4,W*4,3),np.float32);wt=np.zeros((H*4,W*4,1),np.float32)
  ramp=np.ones(T*4,np.float32);r=np.linspace(0,1,O*4+2)[1:-1];ramp[:O*4]=r;ramp[-O*4:]=r[::-1]
  win=(ramp[:,None]*ramp[None,:])[...,None]
  batch=[];pos=[]
  def flush():
    x=np.stack(batch)
    for k in range(len(x)):
      y=sess.run(None,{'input.1':x[k:k+1]})[0][0].transpose(1,2,0)
      i,j=pos[k];out[i*4:(i+T)*4,j*4:(j+T)*4]+=y*win;wt[i*4:(i+T)*4,j*4:(j+T)*4]+=win
    batch.clear();pos.clear()
  for i in range(0,H-O,T-O):
    for j in range(0,W-O,T-O):
      batch.append(a[i:i+T,j:j+T].transpose(2,0,1));pos.append((i,j))
  flush()
  o=out/np.maximum(wt,1e-6);o=o[:h*4,:w*4]
  return Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8))
if __name__=='__main__':
  import time;t=time.time();up(Image.open(sys.argv[1])).save(sys.argv[2],quality=95);print(time.time()-t)
