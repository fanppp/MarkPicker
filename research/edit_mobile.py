import mp_routes_fonts as mf
from PIL import ImageOps
import os,csv,collections,unicodedata
root=mf.Path.cwd()
dest=root/'MP_TextEditResults'
dest.mkdir(exist_ok=True)
os.chdir('MPbounds/advanced')
exec(open('l3v5.py',encoding='utf-8-sig').read().split('for f in sorted')[0].replace("Path('v5config.yml').write_text(yaml.safe_dump(c),encoding='utf8')",""))
os.chdir(root)
from rapidocr_onnxruntime.ch_ppocr_rec.text_recognize import TextRecognizer
rec=TextRecognizer(dict(c['Rec'],model_path=str(base/'models/ch_PP-OCRv4_rec_infer.onnx'),intra_op_num_threads=2,inter_op_num_threads=1))

r=root/'MP_GT'
def load(p):return json.loads(p.read_text('utf8').split('=',1)[-1] if p.suffix=='.js' else p.read_text('utf8'))
f0=load(r/'routes/fonts.json')
print(f0['B07L_2'],flush=True)

from PIL import ImageFont,ImageColor
mf.out=dest
db={x['id']:x for x in load(r/'data.json')}
tr=load(r/'trace.js');flow=load(r/'flow.js')
def read(im):
 z=ocr(np.asarray(im.convert('RGB'))[:,:,::-1].copy(),use_det=False,use_cls=False)[0]
 return [z[0][0],round(float(z[0][1]),4)] if z else ['',0.]
def eq(a,b):return int(bool(a) and ''.join(a.split())==''.join(b.split()))
def byname(name):
 return next(x for x in mf.fonts if x[2]==name or x[3].endswith(name))
def make(text,font,meta,sz):
 w,h=sz;ang=meta['angle']
 if ang:w,h=h,w
 ft,cm,nm,fp=byname(font)
 if not text or any(ord(c) not in cm for c in text if not c.isspace()):return None,0
 m=mf.render(ft.font_variant(size=144),text)
 scale=min(w/m.shape[1],h*.84/m.shape[0])
 tw,th=max(1,round(scale*m.shape[1])),max(1,round(scale*m.shape[0]))
 alpha=Image.new('L',(w,h));alpha.paste(Image.fromarray(m).resize((tw,th),Image.Resampling.LANCZOS),(0,(h-th)//2))
 rgb=Image.new('RGBA',(w,h),meta['color'] or 'white');rgb.putalpha(alpha)
 return rgb.rotate(-ang,expand=True),th
dbout={};entries=[]
keys=list(dict.fromkeys(['B07L','B01M','C04H','C06H','D07H','H06H']+[k.split('_')[0] for k in f0]))
for ix,i in enumerate(keys):
 x=db[i];folder=dest/i;folder.mkdir(exist_ok=True)
 ref=Image.open(r/'images'/f'{i}.jpg').convert('RGB')
 target=ImageOps.exif_transpose(Image.open(r/'sources'/flow[i]['target'])).convert('RGB')
 win=Image.new('L',ref.size);im=Image.new('RGB',ref.size,(225,225,225))
 for b in x['regions']:
  if b['category']=='T01':
   l,t,u,v=b['bbox_xyxy'];im.paste(ImageOps.fit(target,(u-l,v-t)),(l,t));win.paste(255,(l,t,u,v))
 if any(m=='frame' for _,_,m,_ in tr[i]):im.paste(ref,(0,0),ImageOps.invert(win))
 groups=sorted(tr[i],key=lambda g:g[1])
 regs={}
 for j,_,method,_ in groups:
  k=f'{i}_{j}'
  if k not in f0:continue
  box=x['regions'][j-1]['bbox_xyxy'];md=f0[k]
  if i=='B07L':
   q=ref.crop(box);val=read(q);md=mf.fit(np.asarray(q),val+[0],k)
   print('date rescan',val,md['fonts'],flush=True)
  regs[k]=(box,md)
 if not regs:continue
 ref.save(folder/'input.webp',quality=96);target.save(folder/'target.webp',quality=95)
 date=i=='B07L'
 variants=['base','edit','switch','long']+(['custom','kai','zhlong'] if date else [])
 dbout[i]=dict(title=x['scene']+' · '+x['case'],kind=x['source_type'],sets=variants)
 for tag in variants:
  im2=im.copy();rows=[]
  for j,_,method,_ in groups:
   if method in ['frame','inside']:continue
   k=f'{i}_{j}';box=x['regions'][j-1]['bbox_xyxy'];l,t,u,v=box
   if k in regs:
    md=regs[k][1];name=md['fonts'][0][0] if md['fonts'] else ''
    text={'base':md['txt'],'edit':'MAY 2027','switch':'MAY 2027','long':'A WALK BY THE LAKE IN MAY 2027','custom':'2027年01月01日星期五08:30:00','kai':'2027年01月01日星期五08:30:00','zhlong':'2027年01月01日星期五08:30:00  北京市海淀区颐和园昆明湖畔'}[tag]
    font='simkai.ttf' if tag=='kai' else 'times.ttf' if tag=='switch' else name
    if not name:layer=None;th=0
    elif tag=='base':
     layer=Image.open((dest if date else r/'routes')/(k+'_text.png')).convert('RGBA')
     rect=layer.getbbox();th=(rect[2]-rect[0] if md['angle'] else rect[3]-rect[1]) if rect else 0
    else:layer,th=make(text,font,md,(u-l,v-t))
    if layer:
     aa=np.array(layer.getchannel('A'));aa[np.asarray(win.crop(box))==0]=0;layer.putalpha(Image.fromarray(aa))
    rows.append(dict(id=i,region=j,mode=tag,source=md['txt'],expected=text,font=byname(font)[2] if font else '',ink_height=th,bbox=box,angle=md['angle'],color=md['color'],status='无原文识别' if not name else '缺字' if layer is None else '已绘制'))
    if layer is None:continue
    if date:layer.save(folder/(tag+'_layer.png'))
   else:layer=Image.open(r/'routes'/(k+'_asset.png')).convert('RGBA')
   im2.paste(layer,(l,t),layer)
  im2.save(folder/(tag+'.webp'),quality=96,method=1)
  saved=Image.open(folder/(tag+'.webp')).convert('RGB')
  for row in rows:
   crop=saved.crop(row['bbox']);txt,conf=rec(np.asarray(crop.rotate(row['angle'],expand=True))[:,:,::-1].copy())[0][0];conf=round(float(conf),4)
   row.update(readback=txt,confidence=conf,exact=eq(txt,row['expected']) if row['status']=='已绘制' else 0)
   if date:crop.save(folder/(tag+'_crop.png'))
   entries.append(row)
 (dest/'results.json').write_text(json.dumps([dbout,entries],ensure_ascii=False),encoding='utf8')
 print(ix,i,[(t['mode'],t['readback'],t['ink_height']) for t in rows] if date else '',flush=True)
with (dest/'逐框读回.csv').open('w',newline='',encoding='utf-8-sig') as f:
 wr=csv.DictWriter(f,fieldnames=list(entries[0]));wr.writeheader();wr.writerows(entries)

