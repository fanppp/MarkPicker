import numpy as np,csv
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path('../out');r=Path('runs')
log=[]
def measure(a,f,A,F):
 mask=A[:,:,0]>.03
 errs=[255*np.abs(a*f-A*F+(A-a)*b).mean(2)[mask] for b in [0,1,np.array([1,0,1]),np.array([0,1,0])]]
 return max(e.mean() for e in errs),max(np.percentile(e,95) for e in errs)
for path in sorted(p.glob('*-truth.npz')):
 k=path.stem[:-6];data=np.load(path)
 A=data['a'][:,:,None].astype(float);F=data['f'].astype(float)
 a=np.load(r/(k+'-dm2-42.npy')).clip(0,1)[:,:,None].astype(float)
 f=np.array(Image.open(r/(k+'-dm2-42-rgba.png')))[:,:,:3]/255.
 # The export clears invisible RGB. Recompute foreground for the intervention.
 import sys,os
 sys.path.insert(0,'../libs')
 os.environ['NUMBA_NUM_THREADS']='2'
 import pymatting as pm
 i=np.array(Image.open(p/(k+'-input.png')).convert('RGB'))/255.
 f=pm.estimate_foreground_ml(i,a[:,:,0])
 g=pm.estimate_foreground_ml(i,A[:,:,0])
 cases=[('原始输出',a,f),('仅换真值色',a,F),('仅换真值透明度',A,f),('真值透明度重估颜色',A,g),('真值',A,F)]
 sheet=Image.new('RGB',(1188,650),'#edf0f4')
 d=ImageDraw.Draw(sheet)
 def label(x,y,t,n=19):d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n),fill='#18283a')
 label(12,4,k+'   /   单项替换诊断 · 黑底展示 · 分数为四种底色中最差的 MAE 和 P95',22)
 sheet.paste(Image.open(p/(k+'-input.png')),(8,44));label(8,305,'参考成片')
 for j,(l,x,y) in enumerate(cases,1):
  e,t=measure(x,y,A,F)
  log.append([k,l,round(e,3),round(t,3),int(e<=8 and t<=20)])
  X=8+j%3*395;Y=44+j//3*302
  sheet.paste(Image.fromarray(np.uint8(np.clip(x*y*255+.5,0,255))),(X,Y));label(X,Y+261,l+'   %.1f / %.1f'%(e,t))
 sheet.save(r/(k+'-separate.png'))
with open('separate.csv','w',newline='',encoding='utf-8-sig') as h:
 w=csv.writer(h);w.writerow(['case','intervention','mae','p95','pass']);w.writerows(log)
for l,*_ in cases:
 for s in ('bird','historical','all'):
  z=[row for row in log if row[1]==l and (s=='all' or row[0].endswith(s))]
  print(l,s,round(float(np.median([v[2] for v in z])),2),sum(v[-1] for v in z))
