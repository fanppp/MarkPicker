from pathlib import Path
from PIL import Image,ImageOps
import json,cv2 as cv,numpy as np,csv,collections
r=Path('MP_GT');out=r/'routes'
def load(p):return json.loads(p.read_text('utf8').split('=',1)[1]) if p.suffix=='.js' else json.loads(p.read_text('utf8'))
db=load(r/'data.json');flow=load(r/'flow.js');tr=load(r/'trace.js');seg=load(out/'seg.json');texts=load(out/'fonts.json')
assert len(texts)==90 and len(seg)==232
report={};stats=[];progress=[]
for x in db:
 i=x['id'];ref=Image.open(r/'images'/f'{i}.jpg').convert('RGB');base=ImageOps.exif_transpose(Image.open(r/'sources'/flow[i]['target'])).convert('RGB')
 win=Image.new('L',ref.size);im=Image.new('RGB',ref.size,(225,225,225))
 a=x['regions'];stages=flow[i]['steps'];regions={};steps=[]
 for b in a:
  if b['category']=='T01':
   l,t,u,v=b['bbox_xyxy'];im.paste(ImageOps.fit(base,(u-l,v-t)),(l,t));win.paste(255,(l,t,u,v))
 if not a:im=base
 for n,(name,desc,fn) in enumerate(stages,1):
  grp=[v for v in tr[i] if v[1]==n]
  total=0;empty=0;warn=0
  if name=='复用画框与底栏':im.paste(ref,(0,0),ImageOps.invert(win))
  for j,stage,method,old in grp:
   k=f'{i}_{j}';b=a[j-1];l,t,u,v=b['bbox_xyxy'];c=b['category'];box=(l,t,u,v)
   z=dict(stage=n,kind=method)
   if method in ('frame','inside'):
    z.update(cnt=old,title='整框复用' if method=='frame' else '随框复用',state='原像素保留')
   else:
    total+=1
    if c=='T03':
     rgba=Image.open(out/f'{k}_text.png').convert('RGBA');z.update(texts[k]);z.update(kind='ocr',title='OCR 与字体匹配',state=z['status'])
    else:
     mat=Image.open(out/f'{k}_matte.png').convert('L')
     rgba=ref.crop(box).convert('RGBA');rgba.putalpha(mat)
     z.update(kind='seg',title='ViTMatte 前景分离',seed=seg[k])
    mask=np.array(rgba.getchannel(3));mask[np.asarray(win.crop(box))==0]=0
    rgba.putalpha(Image.fromarray(mask));rgba.save(out/f'{k}_asset.png')
    z['cnt']=int((mask>0).sum());z['peak']=int(mask.max())
    if not z['cnt']:z['state']='空蒙版';empty+=1
    elif z['peak']<20:z['state']='极淡'
    elif c!='T03':z['state']='近整框保留' if (mask>220).mean()>.94 else '已分离'
    if z['state'] not in ('已分离','已重排','空蒙版'):warn+=1
    im.paste(rgba,(l,t),rgba)
   regions[j]=z
   stats.append([i,j,b['name'],b['relation'],z['title'],z['state'],z['cnt'],z.get('txt',''),z.get('conf',''),z['fonts'][0][0] if z.get('fonts') else '',z.get('seed','')])
  if total:
   name='文字重排' if all(regions[v[0]]['kind']=='ocr' for v in grp) else name
   desc=f'本步处理 {total} 个区域，空蒙版 {empty} 个，另有 {warn} 个需重点复核。'
  if not a:desc='GT 无水印。直接采用未裁切浮动原图。'
  if a:im.save(out/fn,quality=94,method=2)
  steps.append([name,desc,'routes/'+fn if a else 'sources/'+flow[i]['target']])
 overlay=[b for b in regions.values() if b['kind'] in ('ocr','seg')]
 flags=collections.Counter(b['state'] for b in overlay)
 blank=bool(overlay) and all(not b['cnt'] for b in overlay) and not any(b['kind']=='frame' for b in regions.values())
 report[i]=dict(steps=steps,regions=regions,empty=flags['空蒙版'],blank=blank,review=sum(flags[t] for t in ('待核对','极淡','近整框保留')),ocr=sum(b['kind']=='ocr' for b in overlay),seg=sum(b['kind']=='seg' for b in overlay))
 progress.append([i,x['scene'],x['difficulty'],x['source_type'],len(overlay),report[i]['ocr'],report[i]['seg'],report[i]['empty'],report[i]['review'],steps[-1][-1]])
assert len(stats)==503
for name,header,rows in [('分流明细','样本 区域 标签 位置 算法 状态 像素 OCR 置信度 字体 引导来源',stats),('整图结果','样本 场景 难度 来源 处理区域 OCR 分离 空蒙版 需复核 最终图',progress)]:
 with (r/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f);wr.writerow(header.split());wr.writerows(rows)
(r/'routed.js').write_text('const routed='+json.dumps(report,ensure_ascii=False),encoding='utf8')
print(len(report),len(stats),collections.Counter(a[5] for a in stats),sum(x['blank'] for x in report.values()),sum(x['ocr']>0 for x in report.values()),sum(x['seg']>0 for x in report.values()))
