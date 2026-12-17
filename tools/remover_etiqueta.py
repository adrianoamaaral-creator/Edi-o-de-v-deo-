import cv2, numpy as np
im=cv2.imread('/root/.claude/uploads/f1e198c9-8800-5571-9586-353c3ee41682/06f0aba3-image.jpg')
x0,y0,x1,y1=778,668,872,772
roi=im[y0:y1,x0:x1]
g=cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY)
m=(g>70).astype(np.uint8)*255
# keep only largest component (tag)
n,lab,st,_=cv2.connectedComponentsWithStats(m)
k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); m=((lab==k)*255).astype(np.uint8)
# fill holes: convex hull
cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
hull=cv2.convexHull(np.vstack(cnts)); mm=np.zeros_like(m); cv2.fillPoly(mm,[hull],255)
mm=cv2.dilate(mm,np.ones((9,9),np.uint8))
full=np.zeros(im.shape[:2],np.uint8); full[y0:y1,x0:x1]=mm
out=cv2.inpaint(im,full,7,cv2.INPAINT_TELEA)
# add subtle grain inside mask
rng=np.random.default_rng(1); noise=rng.normal(0,3,im.shape).astype(np.float32)
blur=cv2.GaussianBlur(full,(15,15),0).astype(np.float32)/255
out=np.clip(out.astype(np.float32)+noise*blur[...,None],0,255).astype(np.uint8)
cv2.imwrite('foto1_sem_etiqueta.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,97])
z=cv2.resize(out[600:850,700:950],(500,500)); cv2.imwrite('tagzoom2.png',z)
