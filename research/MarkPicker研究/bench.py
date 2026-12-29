"""Reproduce with Python 3, numpy and OpenCV, from the study folder. No network."""
from pathlib import Path
import cv2 as cv, numpy as np, csv
root=Path(__file__).resolve().parent
def read(f): return cv.imdecode(np.fromfile(root.parent/'MarkerPictures'/f,dtype=np.uint8),cv.IMREAD_COLOR)
def write(name,rows):
 with (root/name).open('w',newline='',encoding='utf-8-sig') as f:csv.writer(f).writerows(rows)
geom=[['sample','threshold','width','height','left','top','right','bottom']]
for i in range(7):
 im=read(f'fixed/{i}.jpg')
 h,w=im.shape[:2]
 gray=im.min(2)
 for t in (225,240,250):
  dark=gray<t
  rows=np.flatnonzero(dark.mean(1)>.56)
  cols=np.flatnonzero(dark.mean(0)>.56)
  geom.append([i,t,w,h,cols[0],rows[0],w-1-cols[-1],h-1-rows[-1]])
write('geometry.csv',geom)
print(geom[1::3]);print(geom[10:19])
# Synthetic opacity benchmarks. BGR pixel space. Both methods get the same conservative mask.
n=192
a=np.zeros((n*4,n*4),np.uint8)
cv.circle(a,(384,384),228,255,28,cv.LINE_AA)
cv.putText(a,'M1',(210,444),cv.FONT_HERSHEY_SIMPLEX,4.6,255,12,cv.LINE_AA)
a=cv.resize(a,(n,n),interpolation=cv.INTER_AREA).astype(float)/255
mask=cv.dilate((a>0).astype('uint8'),np.ones((5,5),np.uint8))
edge=(a>0)&(a<1)
support=a>0
def encode(b,q):
 if not q:return b
 return cv.imdecode(cv.imencode('.jpg',b,[cv.IMWRITE_JPEG_QUALITY,q])[1],1)
records=[['background','x','y','opacity','jpeg','method','alpha_MAE','edge_alpha_MAE','worst_background_MAE','worst_background_pixel_P95','leakage_MAE']]
np.random.seed(23)
bg=[('flat',0,0,np.full((n,n,3),(55,105,147),np.uint8)),('bright',0,0,np.full((n,n,3),245,np.uint8))]
for key in ('fixed','moving'):
 b=read(key+'/0.jpg')
 for j in range(12):
  h,w=b.shape[:2];x=np.random.randint(w-n);y=np.random.randint(h-n)
  bg.append((key,x,y,b[y:y+n,x:x+n]))
new=[np.array(x,float) for x in [(0,0,0),(255,255,255),(255,0,255),(0,255,0)]]
for typ,x,y,b in bg:
 for op in (.25,.55,.9):
  A=a[:,:,None]*op
  for q in (0,90,65):
   obs=encode(np.rint(A*255+(1-A)*b).astype('uint8'),q).astype(float)
   for method,B in [('trueB',b),('inpaint',cv.inpaint(obs.astype('uint8'),mask,4,cv.INPAINT_TELEA)),('copy',b)]:
    B=B.astype(float)
    v=255-B
    est=np.clip(((obs-B)*v).sum(2,keepdims=True)/np.maximum((v*v).sum(2,keepdims=True),1),0,1)*mask[:,:,None]
    F=255
    if method=='copy':est=mask[:,:,None].astype(float);F=obs
    err=np.abs(est-A)[:,:,0]
    diff=[np.abs(est*F+(1-est)*t-(A*255+(1-A)*t)).mean(2) for t in new]
    records.append([typ,x,y,op,q,method,*np.round([err[support].mean(),err[edge].mean(),max(e[support].mean() for e in diff),max(np.percentile(e[support],95) for e in diff),max(e[(mask==1)&~support].mean() for e in diff)],5)])
write('alpha.csv',records)
for typ in ['flat','bright','photo']:
 for q in [0,90,65]:
  for m in ['trueB','inpaint','copy']:
   z=np.array([r[6:] for r in records[1:] if (r[0]==typ if typ!='photo' else r[0] in ('fixed','moving')) and r[4:6]==[q,m]])
   if m!='copy' or q==90:print(typ,q,m,len(z),np.round(np.median(z,axis=0),3),round(np.percentile(z[:,2],95),2))
