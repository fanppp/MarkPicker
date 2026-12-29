from features import *
from PIL import ImageFont,ImageDraw
from scipy.optimize import minimize_scalar
import csv
out=Path('out')
names=json.loads(Path('storia.json').read_text())
fonts=sorted(list(Path('C:/Windows/Fonts').glob('*.ttf'))+list(Path('gfonts').glob('*.ttf'))+[Path('OPPOSans.ttf')]+[q for q in Path('.').glob('Harmony*.ttf') if 25<int(q.stem[7:])<50])
def tight(a,thr=0.14):
 y,x=np.nonzero(a>thr)
 return a[y.min():y.max()+1,x.min():x.max()+1]
def mask(p):
 a=1-p[:,:,0].astype('f')/255
 return tight(a/np.percentile(a,99.4))
def draw(file,txt,spacing=0):
 f=ImageFont.truetype(str(file),72)
 b=Image.new('L',(2600,180))
 d=ImageDraw.Draw(b)
 x=40
 for ch in txt:
  d.text((x,15),ch,fill=255,font=f)
  x+=f.getlength(ch)+spacing
 return tight(np.asarray(b).astype('f')/255)
def resize(a,w,h):
 return c.resize(a,(int(w),int(h)),interpolation=c.INTER_AREA)
def edit(a,delta,blur):
 if delta:
  kernel=np.ones((3,3),'uint8')
  a=(1-abs(delta))*a+abs(delta)*(c.dilate(a,kernel) if delta>0 else c.erode(a,kernel))
 return c.GaussianBlur(a,(5,5),blur) if blur else a
def iou(a,b):return float(np.minimum(a,b).sum()/np.maximum(a,b).sum())
def compare(a,b):
 y,x=np.maximum(a.shape,b.shape)
 crop=lambda u:np.pad(u,((0,y-u.shape[0]),(0,x-u.shape[1])))
 return round(iou(crop(a),crop(b)),4)
def save(key,a):
 Image.fromarray(np.uint8(255*(1-np.clip(a,0,1)))).save(out/(key+'.png'))
def score(x,y):
 return iou(x,y)
rows=[]
for k,src,dst,input,target in cases:
 a=mask(input);h,w=a.shape
 save(k+'ref',a)
 predictions=names[k]
 if target is not None:
  b=mask(target);save(k+'gt',b)
 else:b=None
 print(k,src,a.shape,flush=True)
 shortlist=[]
 for file in fonts:
  try:
   glyphs=draw(file,src)
   if glyphs.shape[1]<45:continue
   x=resize(glyphs,w,h)
   shortlist.append((max(iou(a,x),iou(a,edit(x,.3,.5))),file))
  except Exception:continue
 ordered=sorted(shortlist,reverse=True)
 print('valid',len(ordered),flush=True)
 picks=set([p for _,p in ordered[:14]]+[p for _,p in ordered if p.stem in predictions[:6] or p.name.startswith(('OPPO','Harmony'))])
 matches=[]
 for p in sorted(picks):
  best=(-1,)
  for sp in range(-4,7):
   g=draw(p,src,sp)
   base=resize(g,w,h)
   for d in [-.25,0,.18,.4]:
    for s in [0,.55,.95]:
     x=edit(base,d,s)
     val=score(x,a)
     if val>best[0]:best=(val,sp,d,s,x,g.shape)
  val,sp,d,s,x,(gh,gw)=best
  test=draw(p,dst,sp)
  y=edit(resize(test,round(test.shape[1]*w/gw),round(test.shape[0]*h/gh)),d,s)
  matches.append((val,p,sp,d,s,x,y))
 matches.sort(key=lambda r:-r[0])
 plain=next(row[1] for row in matches if not row[1].stem.startswith(('Harmony','OPPO')) )
 for rank,(v,p,sp,d,s,x,y) in enumerate(matches):
  r=ImageFont.truetype(str(p),72)
  nm=' '.join(r.getname())
  rec=[k,rank+1,p.name,nm,sp,d,s,round(v,4),compare(b,y) if b is not None else '',round(iou(b,resize(y,b.shape[1],b.shape[0])),4) if b is not None else '',y.shape[1],b.shape[1] if b is not None else '']
  rows.append(rec)
  tags=[]
  if p==plain:tags+=['plain']
  if rank<3:tags+=[str(rank+1)]
  if p.stem==predictions[0]:tags+=['net']
  if p.stem=='OPPOSans':tags+=['oppo']
  if p.stem.startswith('Harmony'):tags+=[p.stem]
  if rank==0:print(rec,flush=True)
  for tag in tags:
   if k=='OP':
    for id,txt in [('2','65mm f/4.5 1/100 ISO752'),('4','72mm f/2.6 1/201 ISO134')]:
     m=draw(p,src,sp);n=draw(p,txt,sp)
     alt=edit(resize(n,round(n.shape[1]*w/m.shape[1]),round(n.shape[0]*h/m.shape[0])),d,s)
     save('OPalt'+id+tag,alt)
     save('OPalt'+id+'gt',mask(image('op'+id,(437,50,602,73))))
   save(k+tag+'fit',x);save(k+tag+'edit',y)
with open('out/font.csv','w',newline='',encoding='utf-8-sig') as fp:
 wri=csv.writer(fp);wri.writerow(['case','rank','file','family','tracking_at72','weight','blur','source_softIoU','edit_top_left','edit_size_normalized','width','gt_width']);wri.writerows(rows)
