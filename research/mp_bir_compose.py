from pathlib import Path
import json,cv2 as cv,numpy as np,csv,sys
from PIL import Image,ImageOps
r=Path('MP_GT');dst=r/'bir'
def read(n):return json.loads((r/n).read_text('utf8').split('=',1)[1])
flow=read('flow.js');tr=read('trace.js');db=json.loads((r/'data.json').read_text('utf8'))
results={};summary=[];preview='preview' in sys.argv
for x in db:
 i=x['id'];a=x['regions'];steps=flow[i]['steps'];lst=tr[i]
 if not any(b[2]=='contrast' for b in lst):continue
 if preview and i!='B02H':continue
 ref=cv.imread(str(r/'images'/f'{i}.jpg'));h,w=ref.shape[:2]
 win=np.zeros((h,w),bool);im=ref.copy()
 base=ImageOps.exif_transpose(Image.open(r/'sources'/flow[i]['target'])).convert('RGB')
 for b in a:
  if b['category']=='T01':
   l,t,u,v=b['bbox_xyxy'];win[t:v,l:u]=True;im[t:v,l:u]=np.asarray(ImageOps.fit(base,(u-l,v-t)))[:,:,::-1]
 used=np.zeros_like(win);results[i]={}
 for n,(name,desc,file) in enumerate(steps,1):
  group=[row for row in lst if row[1]==n and row[2] in ('contrast','block')]
  if not group:continue
  for j,stage,method,count in group:
   b=a[j-1];l,t,u,v=b['bbox_xyxy'];key=f'{i}_{j}';patch=ref[t:v,l:u];available=win[t:v,l:u]&~used[t:v,l:u]
   raw=cv.imread(str(dst/(key+'_raw.png')),0) if method=='contrast' else np.full(patch.shape[:2],255,np.uint8)
   assert raw is not None,key
   m=raw*available
   rgba=cv.cvtColor(patch,cv.COLOR_BGR2BGRA);rgba[:,:,3]=m;rgba[m==0]=0
   cv.imwrite(str(dst/(key+'_a.png')),rgba);cv.imwrite(str(dst/(key+'_m.png')),m)
   alpha=m[:,:,None].astype('float32')/255
   sub=im[t:v,l:u];sub[:]=np.rint(sub*(1-alpha)+patch*alpha)
   used[t:v,l:u]|=m>0
   d={'pixels':int((m>0).sum()),'stage':n,'cat':b['category']}
   truth=dst/'truth'/(key+'.png')
   if method=='contrast':
    if truth.exists():
     gt=cv.imread(str(truth),0);sel=win[t:v,l:u]
     old=cv.imread(str(r/'trace'/(key+'_m.png')),0)
     def score(z):
      diff=np.abs(z.astype(float)-gt)[sel]
      return round(float(diff.mean()/255),4) if diff.size else None
     d['old']=score(old);d['model']=score(m)
    summary.append([i,j,b['name'],b['relation'],d['pixels'],d.get('old'),d.get('model')])
   results[i][j]=d
  cv.imwrite(str(dst/file),im,[cv.IMWRITE_WEBP_QUALITY,94])
 if i=='B02H':print(results[i])
if not preview:
 assert len(summary)==311
 (r/'models.js').write_text('const modelRuns='+json.dumps(results),encoding='utf8')
 with (r/'模型对照.csv').open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f);wr.writerow(['样本','区域','类别','关系','模型保留像素','色差蒙版MAE','BiRefNet蒙版MAE']);wr.writerows(summary)
 paired=[s for s in summary if s[-1]!=None]
 for cat in ['全部']+sorted(set(s[2] for s in paired)):
  z=np.array([s[-2:] for s in paired if cat in ('全部',s[2])])
  print(cat,len(z),z.mean(0),(z[:,1]<z[:,0]).sum())
