import numpy as np,cv2 as cv,onnxruntime as ort,json,re,csv,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps,ImageFont
cv.setNumThreads(1)
base=Path('../../MarkerPictures');out=Path('Whole');out.mkdir(exist_ok=True)
op=ort.SessionOptions();op.intra_op_num_threads=2;op.inter_op_num_threads=1;op.enable_cpu_mem_arena=False;op.enable_mem_pattern=False
vit=ort.InferenceSession('../vit.onnx',op,providers=['CPUExecutionProvider'])
def read(f):return json.loads(f.read_text('utf8'))
def dump(f,z):f.write_text(json.dumps(z,ensure_ascii=False,indent=2),encoding='utf8')
def jpg(im,p):im.convert('RGB').save(p,quality=96,subsampling=0)
def getmeta(d):
 raw=read(d/'raw.json');src=base/'fixed'/raw['file']
 assert hashlib.sha256(src.read_bytes()).hexdigest()==raw['sha256']
 im=ImageOps.exif_transpose(Image.open(src)).convert('RGB')
 im.thumbnail((1920,1920),Image.Resampling.LANCZOS)
 assert im.size==tuple(raw['processed'])
 w,h=im.size
 b=read(d/'v5-template.json');box=[round(t*j/k) for t,j,k in zip(b['photo_window'],im.size*2,b['size']*2)]
 fs=[]
 for pts,t,s in read(d/'ocr5.json'):
  x,y,bw,bh=cv.boundingRect(np.array(pts,dtype='int32'));x=max(0,x);y=max(0,y);bw=min(w-x,bw);bh=min(h-y,bh)
  if min(bw,bh)<3:continue
  X=(x+bw/2)/w;Y=(y+bh/2)/h
  if min(X,1-X,Y,1-Y)<.16 or any(xx<=X*w<=xx+ww and yy<=Y*h<=yy+hh and sc>=.25 for xx,yy,ww,hh,sc in raw['detections']):
   fs.append(dict(box=[x,y,x+bw,y+bh],text=t,score=s))
 return raw,im,box,fs
def vision(im,raw,fs):
 w,h=im.size;I=np.asarray(im);rgba=np.zeros((h,w,4),np.uint8)
 rois=[[x,y,x+b,y+c] for x,y,b,c,s in raw['detections'] if s>=.25]+[q['box'] for q in fs]
 for x,y,r,b in rois:
  v=I[y:b,x:r];H,W=v.shape[:2]
  if min(H,W)<3:continue
  g=cv.cvtColor(v,cv.COLOR_RGB2GRAY);diff=g.astype('f')-cv.medianBlur(g,min(51,max(7,(H//2)|1)))
  d=diff if np.percentile(diff,99)>-np.percentile(diff,1) else -diff
  peak=max(26,float(np.percentile(d,98)));fg=d>max(18,.65*peak)
  if not fg.any():continue
  col=np.median(v[fg],axis=0)
  t=cv.dilate((d>max(9,.18*peak)).astype('uint8'),np.ones((3,3),'uint8')).astype('f')*.5;t[fg]=1
  z=np.zeros((((H+31)//32+1)*32,((W+31)//32+1)*32,4),'f')
  z[16:16+H,16:16+W,:3]=v/127.5-1;z[16:16+H,16:16+W,3]=t
  a=vit.run(None,{'pixel_values':z.transpose(2,0,1)[None]})[0][0,0,16:16+H,16:16+W]
  a=np.uint8(np.where(t==.5,a.clip(0,1),t)*255);u=rgba[y:b,x:r];pick=a>u[:,:,3];u[pick,:3]=col;u[pick,3]=a[pick]
 return Image.fromarray(rgba)
def render(o,k,layer,box,fields):
 layer.save(o/(k+'.png'));bg=Image.new('RGB',layer.size)
 bg.paste(ImageOps.fit(Image.open(base/'moving/0.jpg').convert('RGB'),(box[2]-box[0],box[3]-box[1])),box)
 result=bg.copy();result.paste(layer,mask=layer.getchannel('A'))
 jpg(result,o/(k+'-out.jpg'))
 status={'photo':box,'fields':fields,'has_layer':bool(layer.getbbox()),'edit':None}
 for q in sorted(fields,key=lambda q:q['box'][1]*10000+q['box'][0]):
  if not re.search('[0-9]',q['text']):continue
  rect=q['box'];x,y,r,b=rect;v=np.asarray(layer.crop(rect));fg=v[v[:,:,3]>100,:3]
  if not len(fg):continue
  color=tuple(map(int,np.median(fg,0)))
  label='LUMEN 2026';font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',max(24,(b-y)*2))
  bb=font.getbbox(label);g=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]));ImageDraw.Draw(g).text((-bb[0],-bb[1]),label,font=font,fill=255)
  g.thumbnail((r-x,b-y),Image.Resampling.LANCZOS)
  result.paste(bg.crop(rect),rect);result.paste(color,(x,y+(b-y-g.height)//2,x+g.width,y+(b-y-g.height)//2+g.height),g)
  jpg(result,o/(k+'-edit.jpg'));status['edit']=q;break
 return status
data={}
for file in sorted(Path('L3').glob('*/raw.json')):
 d=file.parent;k=d.name;o=out/k;o.mkdir(exist_ok=True)
 raw,im,box,fs=getmeta(d);w,h=im.size;allbox=[0,0,w,h]
 jpg(im,o/'ref.jpg')
 if k!='0':jpg(ImageOps.exif_transpose(Image.open(base/'moving'/raw['file'])).convert('RGB'),o/'cloud.jpg')
 geom=im.convert('RGBA');geom.paste((0,0,0,0),tuple(box))
 vis=vision(im,raw,fs)
 entry=dict(file=raw['file'],size=im.size,sha=raw['sha256'],geom=render(o,'geo',geom,box,[]),visual=render(o,'vis',vis,allbox,fs))
 data[k]=entry;dump(o/'result.json',entry);print(k,len(fs),flush=True)
# Freeze candidates before nearest-neighbour retrieval. Exclude identical files and near-duplicate photo interiors.
def fingerprint(k):
 z=data[k];w,h=z['size'];x,y,r,b=z['geom']['photo']
 g=np.asarray(Image.open(out/k/'ref.jpg').crop((x,y,r,b)).convert('L').resize((24,24)),float).ravel()
 g=(g-g.mean())/(g.std()+1e-5)
 loc=np.zeros((12,12))
 for q in z['visual']['fields']:
  l,t,u,v=q['box'];loc[min(11,int((t+v)*6/h)),int(l*12/w):min(12,1+int(u*12/w))]=1
 margin=np.array([x/w,y/h,1-r/w,1-b/h])
 if margin.sum():
  arr=np.asarray(Image.open(out/k/'geo.png').resize((80,80)))
  col=np.median(arr[arr[:,:,3]>100,:3],0)/255
 else:col=np.zeros(3)
 return g,loc,margin,col
index={k:fingerprint(k) for k in data}
for k,z in data.items():
 g,l,m,c=index[k];matches=[]
 for j,(G,L,M,C) in index.items():
  if j==k or data[j]['sha']==z['sha'] or (g*G).mean()>.80:continue
  if bool(m.sum())!=bool(M.sum()):continue
  if not m.sum() and (not l.any() or not L.any()):continue
  dist=1-(l*L).sum()/max(1,np.maximum(l,L).sum())+1.7*abs(m-M).sum()+abs(c-C).mean()
  matches.append((round(float(dist),5),j))
 matches.sort();o=out/k;z['candidates']=matches;z['match']=None
 if matches and matches[0][0]<.90:
  v,j=matches[0];other=data[j];frame=bool(m.sum());source=out/j/('geo.png' if frame else 'vis.png')
  layer=Image.open(source);fields=other['visual']['fields'] if not frame else []
  z['match']=dict(source=j,distance=v,result=render(o,'ret',layer,other['geom']['photo'],fields))
 dump(o/'result.json',z);print('match',k,matches[:1],bool(z['match']),flush=True)
dump(out/'data.json',data)
