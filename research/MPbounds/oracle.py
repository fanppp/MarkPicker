from pathlib import Path
import numpy as np, cv2 as cv,csv
from PIL import Image
exec(Path('stats.py').read_text().split('# Same')[0])
def read(group,size):
 return cv.resize(np.asarray(Image.open('../MarkerPictures/'+group+'/0.jpg').convert('RGB'))/255.,size,interpolation=cv.INTER_AREA)
plant=read('fixed',(768,1024));reed=read('moving',(768,1280))
z=[]
for x,b in [('leaf',plant[340:596,224:608]),('grass',reed[938:1194,128:512]),('sky',reed[5:261,5:389])]:
 for y in ['ink','soft','bird']:
  key=x+y
  a,f=get(key+'-truth')
  m=a[:,:,0]>.03
  for src,i in [('q90',load(key+'-input')),('lossless',np.round(mix(a,f,b)*255)/255)]:
   d=f-b
   alpha=np.clip(((i-b)*d).sum(2)/np.maximum(.000001,(d*d).sum(2)),0,1)[:,:,None]
   alpha[a==0]=0
   err=[np.abs(mix(a,f,bg)-mix(alpha,f,bg)).mean(2)*255 for bg in [0,1,np.array([1.,0.,1.]),np.array([0.,1.,0.])]]
   mx=max(e[m].mean() for e in err)
   pc=max(np.percentile(e[m],95) for e in err)
   z.append([key,src,round(mx,3),round(pc,3),int(mx<=8 and pc<=20)])
   save(key+'-'+src+'-dark',mix(alpha,f,0))
   print(z[-1])
with open(p/'privileged.csv','w',newline='') as h:
 w=csv.writer(h);w.writerow(['case','input','mae','p95','pass']);w.writerows(z)
