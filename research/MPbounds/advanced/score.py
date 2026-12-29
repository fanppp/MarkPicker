import os,sys,csv
os.environ.update(OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1',NUMBA_NUM_THREADS='3')
sys.path.insert(0,'../libs')
import pymatting as pm,numpy as np
from pathlib import Path
from PIL import Image
p=Path('../out');r=Path('runs')
rows=list(csv.reader(open(p/'summary.csv')))
for file in sorted(r.glob('*.npy')):
 k,m,s=file.stem.split('-')
 a=np.clip(np.load(file).astype(float),0,1)
 i=np.array(Image.open(p/(k+'-input.png')).convert('RGB'))/255.
 f=pm.estimate_foreground_ml(i,a)
 a=a[:,:,None]
 def save(n,x):Image.fromarray(np.rint(255*np.clip(x,0,1)).astype('uint8')).save(r/(file.stem+n+'.png'))
 save('-rgba',np.dstack([f,a]))
 save('-dark',a*f)
 save('-white',a*f+1-a)
 if k in ['lion','vivo']:continue
 d=np.load(p/(k+'-truth.npz'));A=d['a'].astype(float)[:,:,None];F=d['f'].astype(float);area=A[:,:,0]>.03
 err=[np.abs(A*F-a*f+(a-A)*bg).mean(2)*255 for bg in [0,1,np.array([1.,0.,1.]),np.array([0.,1.,0.])]]
 mx=max(e[area].mean() for e in err);pc=max(np.percentile(e[area],95) for e in err)
 leak=((a[:,:,0]>.10)&~area).sum()/area.sum()
 rows.append([k,m+'-'+s,round(abs(A-a)[area].mean(),4),round(mx,3),round(pc,3),round(leak*100,2),int(mx<=8 and pc<=20)])
with open('scores.csv','w',newline='') as h:csv.writer(h).writerows(rows)
for m in sorted(set(x[1] for x in rows[1:])):
 z=[x for x in rows if x[1]==m];print(m,len(z),np.median(np.array(z)[:,2:6].astype(float),0),[x[0] for x in z if int(x[-1])])
