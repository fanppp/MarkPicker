from pathlib import Path
import csv,json,numpy as np,collections
from PIL import Image
r=Path('MP_GT')
def read(p):return json.loads(p.read_text('utf8').split('=',1)[1])
route=read(r/'routed.js');tr=read(r/'trace.js');db=json.loads((r/'data.json').read_text('utf8'))
vals=[];n=0;empty=[];finals=[]
for x in db:
 i=x['id'];res=route[i]
 for _,_,url in res['steps']:
  t=Image.open(r/url);t.load();n+=1
  if x['regions']:assert t.size==(x['width'],x['height'])
 if res['ocr']+res['seg'] and not any(v[2]=='frame' for v in tr[i]):
  if (r/res['steps'][-1][2]).read_bytes()==(r/res['steps'][0][2]).read_bytes():empty.append(i)
 for j,b in res['regions'].items():
  key=i+'_'+j;typ=b['kind'];folder='routes' if typ in ('ocr','seg') else 'trace'
  expected={'ocr':['asset']+['f'+str(v) for v in range(len(b.get('fonts',[])))],'seg':['seed','tri','matte','asset']}.get(typ,['m','a'])
  for suffix in expected:Image.open(r/folder/f'{key}_{suffix}.png').verify()
  if folder!='routes':continue
  gt=r/'bir'/'truth'/(key+'.png')
  if not gt.exists():continue
  mask=np.array(Image.open(gt)).astype(float)/255
  l,t,u,v=x['regions'][int(j)-1]['bbox_xyxy']
  win=np.zeros_like(mask)
  for a in x['regions']:
   if a['category']=='T01':
    X,Y,U,V=a['bbox_xyxy'];win[max(0,Y-t):max(0,V-t),max(0,X-l):max(0,U-l)]=1
  mask*=win
  def iou(arr):
   v=np.asarray(arr).astype(float)/255
   return round(np.minimum(mask,v).sum()/max(1.,np.maximum(mask,v).sum()),4)
  z=iou(Image.open(r/'routes'/f'{key}_asset.png').getchannel('A'))
  prev=r/'bir'/f'{key}_m.png'
  if not prev.exists():prev=r/'trace'/f'{key}_m.png'
  vals.append([i,j,typ,iou(Image.open(prev)),z])
print('steps',n,'unchanged',empty)
for typ in ['ocr','seg']:
 rows=[v for v in vals if v[2]==typ];z=np.array([v[-2:] for v in rows]);print(typ,len(z),z.mean(0),int((z[:,1]<.1).sum()),sorted(rows,key=lambda v:v[-1])[:3])
with (r/'合成区域重叠度.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['样本','区域','分支','旧版软IoU','新版软IoU']);w.writerows(vals)
