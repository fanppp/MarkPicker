from pathlib import Path
import csv,numpy as np,cv2 as cv
from PIL import Image
p=Path('out')
def load(n):return np.asarray(Image.open(p/(n+'.png')).convert('RGB'))/255.
def save(n,x):Image.fromarray((np.clip(x,0,1)*255).round().astype('uint8')).save(p/(n+'.png'))
def get(n):
 d=np.load(p/(n+'.npz'));return d['a'].astype(float)[:,:,None],d['f'].astype(float)
def mix(a,f,b):return a*f+(1-a)*b
# Same observation and same known background, different valid foreground and alpha
from PIL import Image
b=cv.resize(np.asarray(Image.open('../MarkerPictures/fixed/0.jpg').convert('RGB'))/255.,(768,1024),interpolation=cv.INTER_AREA)[340:596,224:608]
a,f=get('leafink-truth')
i=mix(.45*a,f,b)
g=(f+b)/2
j=mix(.9*a,g,b)
assert np.max(abs(i-j))<1e-10
print('identical input',np.max(abs(i-j)))
save('same',i)
for key,back in [('d',0),('w',1),('l',load('skyink-truth-lake'))]:
 save('same'+key+'1',mix(.45*a,f,back));save('same'+key+'2',mix(.9*a,g,back))
print('BG dark diff',np.abs(.45*a*f-.9*a*g)[a[:,:,0]>.9].mean()*255)
rows=[]
for x in ['leaf','grass','sky']:
 for y in ['ink','soft','bird','historical']:
  case=x+y
  A,F=get(case+'-truth')
  for m in ['white','local','cf','vit','loose','hi','auto']:
   a,f=get(case+'-'+m)
   area=A[:,:,0]>.03
   err=[np.abs(mix(A,F,bg)-mix(a,f,bg)).mean(2)*255 for bg in [0,1,np.array([1.,0.,1.]),np.array([0.,1.,0.])]]
   mx=max(e[area].mean() for e in err)
   pc=max(np.percentile(e[area],95) for e in err)
   leak=((a[:,:,0]>.10)&~area).sum()/area.sum()
   rows.append([case,m,round(abs(A-a)[area].mean(),4),round(mx,3),round(pc,3),round(leak*100,2),int(mx<=8 and pc<=20)])
   save(case+'-'+m+'-err',np.clip(np.maximum.reduce(err)*4/255,0,1)*1.)
   rgba=np.dstack([f,a]);rgba[a[:,:,0]<.5/255]=0;save(case+'-'+m+'-rgba',rgba)
with open(p/'summary.csv','w',newline='') as h:
 w=csv.writer(h);w.writerow(['case','method','alpha_mae','mae','p95','leak_pct','pass']);w.writerows(rows)
for row in rows:
 if row[-1] or (row[0]=='grasssoft') or row[0]=='leafbird':print(row)
for y in ['ink','soft','bird','historical']:
 print(y,[(m,round(float(np.median([r[3] for r in rows if r[0].endswith(y) and r[1]==m])),1)) for m in ['white','local','cf','vit','loose','hi','auto']])


