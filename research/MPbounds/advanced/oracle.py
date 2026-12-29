from pathlib import Path
import numpy as np,cv2 as cv,csv
from PIL import Image,ImageDraw,ImageFont
p=Path('../out');r=Path('runs')
def rgb(x):return np.asarray(Image.open(x).convert('RGB'))/255.
plant=cv.resize(rgb('../../MarkerPictures/fixed/0.jpg'),(768,1024),interpolation=cv.INTER_AREA)
reed=cv.resize(rgb('../../MarkerPictures/moving/0.jpg'),(768,1280),interpolation=cv.INTER_AREA)
log=[]
for name,b in [('leaf',plant[340:596,224:608]),('grass',reed[938:1194,128:512]),('sky',reed[5:261,5:389])]:
 for kind in ('ink','soft','bird','historical'):
  k=name+kind;data=np.load(p/(k+'-truth.npz'));A=data['a'][:,:,None].astype(float);F=data['f'].astype(float)
  i=rgb(p/(k+'-input.png'))
  known=(F-b)
  a=np.clip(((i-b)*known).sum(2,keepdims=True)/np.maximum(1e-8,(known**2).sum(2,keepdims=True)),0,1)
  f=np.clip((i-(1-A)*b)/np.maximum(A,1e-8),0,1)
  mask=A[:,:,0]>.03
  for l,x,y in [('known_background_color',a,F),('known_background_alpha',A,f)]:
   errs=[255*np.abs(x*y-A*F+(A-x)*v).mean(2)[mask] for v in [0,1,np.array([1,0,1]),np.array([0,1,0])]]
   e=max(z.mean() for z in errs);t=max(np.percentile(z,95) for z in errs)
   log.append([k,l,round(e,3),round(t,3),int(e<=8 and t<=20)])
   Image.fromarray(np.uint8(np.clip(255*x*y+.5,0,255))).save(r/(k+'-'+l+'.png'))
with open('oracle.csv','w',newline='') as h:
 w=csv.writer(h);w.writerow(['case','oracle','mae','p95','pass']);w.writerows(log)
for l in ('known_background_color','known_background_alpha'):
 z=[v for v in log if v[1]==l]
 print(l,np.median([v[2] for v in z]),sum(v[-1] for v in z),[v[0] for v in z if not v[-1]])
