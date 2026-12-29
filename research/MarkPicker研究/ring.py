from pathlib import Path
import numpy as np,cv2 as cv,csv
root=Path(__file__).resolve().parent
def roi(f):return cv.imdecode(np.fromfile(root.parent/'MarkerPictures'/f,dtype=np.uint8),1)[3850:4034,113:297].astype(float)
i=roi('fixed/2.jpg')
b=roi('fixed/0.jpg')
def estimate(b):
 b=b.astype(float)
 d=255-b
 return np.clip(((i-b)*d).sum(2)/np.maximum(1,(d*d).sum(2)),0,1)
oracle=estimate(b)
print('outside',np.abs(i-b)[:15].mean())
Y,X=np.mgrid[:184,:184]
for t in [140,155,170,185]:
 mask=(i.min(2)>t).astype('uint8')
 contours=cv.findContours(mask,cv.RETR_CCOMP,cv.CHAIN_APPROX_NONE)[0]
 print(t,[(cv.boundingRect(c),round(cv.contourArea(c))) for c in contours if cv.contourArea(c)>150])
print('values',np.median(i[90:95,31:39],axis=(0,1)),np.median(b[90:95,31:39],axis=(0,1)))
out=[]
for t in [140,155,170,185]:
 mask=(i.min(2)>t).astype('uint8')
 cs=sorted(cv.findContours(mask,cv.RETR_CCOMP,cv.CHAIN_APPROX_NONE)[0],key=cv.contourArea,reverse=True)
 if len(cs)<2 or cv.contourArea(cs[1])<150:
  out.append([t,'reject']);continue
 (cx,cy),axes,_=cv.fitEllipse(cs[0])
 outer=np.mean(axes)/2+.5
 inner=np.mean(cv.fitEllipse(cs[1])[1])/2-.5
 r=np.hypot(X-cx,Y-cy)
 matte=np.clip(outer+.5-r,0,1)*np.clip(r-inner+.5,0,1)
 predB=cv.inpaint(i.astype('uint8'),cv.dilate(mask,np.ones((7,7),np.uint8)),4,cv.INPAINT_TELEA)
 opacity=np.median(estimate(predB)[(r>inner+3)&(r<outer-3)])
 pred=matte*opacity
 region=(r<outer+4)&(r>inner-4)
 residual=np.abs(pred-oracle)[region]
 out.append([t,*np.round([cx,cy,outer,inner,opacity,np.median(oracle[matte>.99]),residual.mean(),np.percentile(residual,95),np.abs(pred-oracle)[r<inner-4].mean()],4)])
print(out)
with (root/'ring.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['min_channel_threshold','cx','cy','outer_radius','inner_radius','opacity','proxy_opacity','band_MAE','band_P95','hole_MAE']);w.writerows(out)

