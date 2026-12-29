from pathlib import Path
import cv2 as cv,numpy as np,json,math
from PIL import Image,ImageFont,ImageDraw
from fontTools.ttLib import TTFont
r=Path('MP_GT');out=r/'routes'
files=[Path('C:/Windows/Fonts')/n for n in 'msyh.ttc msyhbd.ttc msyhl.ttc simkai.ttf simhei.ttf simsun.ttc arial.ttf arialbd.ttf times.ttf timesbd.ttf calibri.ttf segoeui.ttf seguisb.ttf tahoma.ttf verdana.ttf cour.ttf impact.ttf'.split()]+list(map(Path,['MPbounds/OPPOSans.ttf','MPbounds/Harmony30.ttf','MPbounds/Harmony42.ttf','NotoSC-v2.ttf']))
fonts=[]
for f in files:
 try:
  ft=ImageFont.truetype(str(f),64);tt=TTFont(f,fontNumber=0,lazy=True)
  fonts.append((ft,set(tt.getBestCmap()),' '.join(ft.getname()),str(f)));tt.close()
 except Exception as e:print(f,e)
print(len(fonts))
def render(ft,txt):
 a,b,c,d=ft.getbbox(txt);im=Image.new('L',(max(1,c-a),max(1,d-b)))
 ImageDraw.Draw(im).text((-a,-b),txt,255,font=ft)
 return np.asarray(im.crop(im.getbbox()))
def fit(patch,info,k):
 txt,conf,angle=info;txt=txt.strip()
 if angle:patch=np.rot90(patch,angle//90).copy()
 h,w=patch.shape[:2];gray=cv.cvtColor(patch,cv.COLOR_RGB2GRAY);rgb=patch.astype(float)
 opts=[]
 for p in [np.min(patch,axis=2),gray,255-gray]:
  cut,_=cv.threshold(p,0,255,cv.THRESH_OTSU);v=np.clip((p.astype(float)-max(0,cut-18))/max(18,np.percentile(p,94)-cut+18),0,1)
  opts.append(v)
 whites=np.min(patch,axis=2)
 if .02<np.mean(whites>231)<.65:
  opts=[np.clip((whites.astype(float)-155)/95,0,1)]
 elif .02<np.mean((patch[:,:,0]>240)&(patch[:,:,1]>90))<.65:
  opts=[np.clip((patch[:,:,0].astype(float)-180)/70,0,1)]
 rank=[]
 for ft,cmap,name,path in fonts:
  if not txt or any(ord(c) not in cmap for c in txt if not c.isspace()):continue
  raw=render(ft,txt)
  if ' ' not in txt and len(txt)>4 and len(opts)==1:
   free=np.where((opts[0]>.58).mean(0)<.012)[0]
   gaps=[z for z in np.split(free,np.where(np.diff(free)>1)[0]+1) if len(z)>.21*h and z[0]>0 and z[-1]<w-1]
   if gaps:
    boundaries=np.array([ft.getlength(txt[:jj]) for jj in range(1,len(txt))])/max(ft.getlength(txt),1)
    ix={1+int(abs(boundaries-z.mean()/w).argmin()) for z in gaps}
    raw=render(ft,''.join((' ' if j in ix else '')+c for j,c in enumerate(txt)))
  for pad in ([0,.08,.15] if h>40 else [0,.08]):
   y=int(h*pad);x=min(y,int(w*.08));m=np.zeros((h,w),np.uint8)
   m[y:h-y,x:w-x]=cv.resize(raw,(w-2*x,h-2*y),interpolation=cv.INTER_AREA)
   a=m.astype(float)/255;aspect=abs(math.log((raw.shape[1]/raw.shape[0])/((w-2*x)/(h-2*y))))
   z=[(np.minimum(a,v).sum()/max(1,np.maximum(a,v).sum()),i) for i,v in enumerate(opts)]
   score,mode=max(z);rank.append((float(score-.04*aspect),name,mode,m,path))
 rank.sort(key=lambda t:-t[0]);top={}
 for score,name,_,m,path in rank:
  if name not in top:top[name]=[round(score,4),m,path]
 choices=list(top.items())[:3]
 meta=dict(txt=txt,conf=round(conf,4),angle=angle,fonts=[[name,s,f.split('\\')[-1]] for name,(s,m,f) in choices])
 if not choices:
  meta.update(status='无可用文字或字库缺字',color='');mask=np.zeros((h,w),np.uint8);rgba=np.zeros((h,w,4),np.uint8)
 else:
  score,name,mode,mask,path=rank[0]
  for n,(nm,(sc,mat,_)) in enumerate(choices):
   cv.imwrite(str(out/f'{k}_f{n}.png'),mat)
  bright=opts[mode];hits=(mask>120)&(bright>.66)
  if not hits.any():hits=mask>80
  color=np.median(rgb[hits],0) if hits.any() else np.array([255,255,255])
  rgba=np.zeros((h,w,4),np.uint8);rgba[:,:,:3]=color;rgba[:,:,3]=mask
  effect='单色'
  if w>=160 and h>=45:
   means=[];pos=[]
   for n in range(8):
    l=n*w//8;u=(n+1)*w//8;a=rgb[:,l:u][hits[:,l:u]]
    if len(a)>15:means.append(np.median(a,0));pos.append((l+u)/2)
   if len(pos)>=6 and np.ptp(means,axis=0).max()>48:
    for c in range(3):rgba[:,:,c]=np.interp(np.arange(w),pos,np.array(means)[:,c])
    effect='横向分段采色'
  meta.update(status='待核对' if conf<.75 or score<.26 else '已重排',color='#%02X%02X%02X'%tuple(color.astype(int)),effect=effect)
 if angle:rgba=np.rot90(rgba,-angle//90).copy()
 Image.fromarray(rgba).save(out/f'{k}_text.png')
 return meta
if __name__=='__main__':
 ocr=json.loads((out/'ocr.json').read_text('utf8'));res={}
 for x in json.loads((r/'data.json').read_text('utf8')):
  for b in x['regions']:
   key=x['id']+'_'+str(b['id'])
   if key in ocr:
    patch=np.asarray(Image.open(r/'images'/(x['id']+'.jpg')).crop(b['bbox_xyxy']))
    res[key]=fit(patch,ocr[key],key)
 (out/'fonts.json').write_text(json.dumps(res,ensure_ascii=False),encoding='utf8')
 print(len(res),[(k,v['status']) for k,v in res.items() if not v['fonts']])
