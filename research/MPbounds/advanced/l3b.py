from pathlib import Path
import numpy as np,cv2 as cv,json,re,onnxruntime as ort
from PIL import Image,ImageDraw,ImageOps,ImageFont
cv.setNumThreads(1)
op=ort.SessionOptions();op.intra_op_num_threads=2;op.inter_op_num_threads=1;op.enable_cpu_mem_arena=False;op.enable_mem_pattern=False
vit=ort.InferenceSession('../vit.onnx',op,providers=['CPUExecutionProvider'])
for path in sorted(Path('L3').glob('*/raw.json')):
 d=path.parent;meta=json.loads(path.read_text('utf8'));im=Image.open(d/'input.png');w,h=im.size
 v=np.array(im).astype('int16');edges=[];scores=[]
 for j in range(4):
  u=np.rot90(v,j);score=(np.abs(np.diff(u[:int(.46*len(u)),::3],axis=0)).max(2)>16).mean(1);score[:5]=0
  i=int(score.argmax());scores.append(float(score[i]));edges.append(i+1 if score[i]>.5 else 0)
 top,right,bottom,left=edges;rect=[left,top,w-right,h-bottom]
 layout=im.copy();draw=ImageDraw.Draw(layout)
 if any(edges):draw.rectangle(rect,outline='#00ffb0',width=6)
 a=np.zeros((h,w),np.uint8);trim=np.zeros_like(a);colors=np.zeros_like(v,dtype='uint8')
 fields=[]
 for points,t,conf in meta['ocr']:
  x,y,b,c=cv.boundingRect(np.array(points,dtype='int32'));x=max(0,x);y=max(0,y);b=min(b,w-x);c=min(c,h-y)
  if min(b,c)<2:continue
  X=x+b/2;Y=y+c/2;frame=not(left<=X<w-right and top<=Y<h-bottom)
  overlay=not any(edges) and min(X/w,1-X/w,Y/h,1-Y/h)<.16
  if not(frame or overlay):continue
  draw.rectangle((x,y,x+b,y+c),outline='#ffbf26',width=3)
  field=dict(box=[x,y,b,c],text=t,ocr_confidence=conf,location='frame' if frame else 'overlay');fields.append(field)
  region=v[y:y+c,x:x+b].astype('uint8')
  g=cv.cvtColor(region,cv.COLOR_RGB2GRAY).astype('f')
  med=cv.medianBlur(g.astype('uint8'),max(7,(c//2)|1)).astype('f')
  diff=g-med;sign=1 if np.percentile(diff,99)>-np.percentile(diff,1) else -1
  contrast=diff*sign;peak=max(26,float(np.percentile(contrast,98)))
  fg=contrast>max(18,.65*peak);col=np.median(region[fg],axis=0).astype(int).tolist() if fg.any() else [0]*3
  field['color']=col
  if frame:continue
  tmap=cv.dilate((contrast>max(9,.18*peak)).astype('uint8'),np.ones((3,3),'uint8')).astype('f')*.5;tmap[fg]=1
  trim[y:y+c,x:x+b]=np.uint8(255*tmap)
  H=((c+31)//32+1)*32;W=((b+31)//32+1)*32
  z=np.zeros((H,W,4),'f');z[16:16+c,16:16+b,:3]=region/127.5-1;z[16:16+c,16:16+b,3]=tmap
  alpha=vit.run(None,{'pixel_values':z.transpose(2,0,1)[None]})[0][0,0,16:16+c,16:16+b]
  a[y:y+c,x:x+b]=np.uint8(np.where(tmap==.5,alpha.clip(0,1),tmap)*255)
  colors[y:y+c,x:x+b]=col
 layout.thumbnail((1000,1000));layout.save(d/'b-layout.jpg',quality=94)
 Image.fromarray(trim).save(d/'b-trim.png')
 source=ImageOps.exif_transpose(Image.open('../../MarkerPictures/fixed'/Path(meta['file']))).convert('RGB')
 W,H=source.size
 def scale(box):return [round(q*(H/h if i%2 else W/w)) for i,q in enumerate(box)]
 R=scale(rect)
 if any(edges):
  layer=source.copy().convert('RGBA');layer.paste((0,0,0,0),tuple(R))
 else:layer=Image.fromarray(np.dstack([colors,a])).resize(source.size,Image.Resampling.BILINEAR)
 layer.save(d/'b-layer.png')
 conf=dict(size=[W,H],photo_window=R,edge_scores=scores,fields_1920=fields,working_size=[w,h],asset='b-layer.png')
 # Independent target is first read after the layer is frozen.
 target=ImageOps.fit(Image.open('../../MarkerPictures/moving/0.jpg').convert('RGB'),(R[2]-R[0],R[3]-R[1]))
 out=Image.new('RGB',source.size);out.paste(target,R);out.paste(layer,mask=layer.getchannel('A'));out.save(d/'b-transfer.jpg',quality=95,subsampling=0)
 count=0;draw=ImageDraw.Draw(out)
 for q in fields:
  if not re.search('[0-9]',q['text']):continue
  x,y,b,c=q['box'];x,y,x2,y2=scale([x,y,x+b,y+c])
  if any(edges):
   bg=np.array(source.crop((x,y,x2,y2)));base=np.median(bg,axis=(0,1))
   if (np.abs(bg-base).max(2)<20).mean()<.55:continue
   out.paste(tuple(map(int,base)),(x,y,x2,y2))
  else:out.paste(target.crop((x,y,x2,y2)),(x,y))
  new=re.sub('[0-9]',lambda m:str((int(m[0])+1)%10),q['text'])
  font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',max(20,2*(y2-y)));bounds=font.getbbox(new)
  g=Image.new('L',(max(1,bounds[2]-bounds[0]),max(1,bounds[3]-bounds[1])))
  ImageDraw.Draw(g).text((-bounds[0],-bounds[1]),new,font=font,fill=255)
  out.paste(tuple(q['color']),(x,y,x2,y2),g.resize((x2-x,y2-y)))
  q['replacement']=new;count+=1
 if count:out.save(d/'b-edit.jpg',quality=95,subsampling=0)
 conf['edits']=count
 (d/'b-template.json').write_text(json.dumps(conf,ensure_ascii=False,indent=2),encoding='utf8')
 print(d.name,R,len(fields),count,flush=True)
