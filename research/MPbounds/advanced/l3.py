from pathlib import Path
import cv2 as cv,numpy as np,json,re
from PIL import Image,ImageDraw,ImageFont
cv.setNumThreads(1)
for f in sorted(Path('L3').glob('*/raw.json')):
 d=f.parent;raw=json.loads(f.read_text('utf8'));im=Image.open(d/'input.png').convert('RGB')
 w,h=im.size;I=np.array(im);det=im.copy();dd=ImageDraw.Draw(det);ocr=im.copy();od=ImageDraw.Draw(ocr)
 m=np.zeros((h,w),np.uint8);bands=[];valid=[]
 for x,y,b,c,s in raw['detections']:
  dd.rectangle((x,y,x+b,y+c),outline='red' if s>=.25 else 'orange',width=6)
  if s>=.25:m[y:y+c,x:x+b]=1;valid.append([x,y,b,c,s])
 for j in range(4):
  v=np.rot90(I,j);n=len(v);lim=int(n*.32)
  col=np.median(v[:min(6,n),::6],axis=(0,1)).astype(int)
  cover=(np.max(np.abs(v[:lim,::4].astype('int16')-col.astype('int16')),axis=2)<14).mean(1)
  end=next((i for i in range(lim-4) if np.max(cover[i:i+5])<.52),0)
  if end>=n*.012 and cover[:end].mean()>.75:
   np.rot90(m,j)[:end]=2
   bands.append(dict(side=['top','right','bottom','left'][j],pixels=end,color=col.tolist()))
 fields=[]
 for points,text,sc in raw['ocr']:
  x,y,b,c=cv.boundingRect(np.array(points,dtype='int32'));x=max(x,0);y=max(y,0);b=min(b,w-x);c=min(c,h-y)
  if min(b,c)<1:continue
  keep=(m[y:y+c,x:x+b]>0).mean()>=.4
  od.rectangle((x,y,x+b,y+c),outline='#00ffaf' if keep else '#ff6b12',width=4)
  if keep:fields.append(dict(box=[x,y,b,c],text=text,score=sc))
 for l,obj in [('det',det),('ocr',ocr)]:obj.thumbnail((1000,1000));obj.save(d/(l+'.jpg'),quality=91)
 M=Image.fromarray(m*120);M.save(d/'layout.png')
 rgba=np.zeros((h,w,4),np.uint8)
 for band in bands:
  j=['top','right','bottom','left'].index(band['side']);v=np.rot90(I,j)[:band['pixels']].astype('f')
  B=np.array(band['color'],dtype='f')
  a=np.max(np.where(v<B,(B-v)/np.maximum(B,1),(v-B)/np.maximum(255-B,1)),2)
  a[a<.075]=0
  F=B+(v-B)/np.maximum(.001,a[:,:,None])
  np.rot90(rgba,j)[:band['pixels']]=np.uint8(np.clip(np.dstack([F,a*255]),0,255))
 for x,y,b,c,s in valid:
  v=I[y:y+c,x:x+b];gray=cv.cvtColor(v,cv.COLOR_RGB2GRAY)
  base=cv.medianBlur(gray,21).astype('f')
  delta=gray-base
  a=np.where(delta>0,delta/np.maximum(255-base,1),-delta/np.maximum(base,1))
  a[np.abs(delta)<22]=0;u=np.where(delta[:,:,None]>0,255,0)*np.ones_like(v)
  part=rgba[y:y+c,x:x+b];keep=m[y:y+c,x:x+b]==1
  part[keep]=np.uint8(np.clip(np.dstack([u,a*255]),0,255))[keep]
 layer=Image.fromarray(rgba);layer.save(d/'layer.png')
 bg=Image.new('RGB',(w,h),'#263951');bg.paste('#a0abb8',(w//2,0,w,h))
 def render(t,name):
  out=bg.copy();out.paste(t,mask=t.getchannel('A'));out.save(d/name)
 render(layer,'transfer.png')
 edit=layer.copy();ed=ImageDraw.Draw(edit);count=0
 for field in fields:
  x,y,b,c=field['box'];text=field['text']
  if not re.search('[0-9]',text):continue
  new=re.sub('[0-9]',lambda q:str((int(q[0])+1)%10),text)
  font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',max(12,c*2));bounds=font.getbbox(new)
  ink=Image.new('L',(max(1,bounds[2]-bounds[0]),max(1,bounds[3]-bounds[1])))
  ImageDraw.Draw(ink).text((-bounds[0],-bounds[1]),new,font=font,fill=255)
  region=rgba[y:y+c,x:x+b];fg=region[region[:,:,3]>100,:3]
  if not len(fg):continue
  color=tuple(map(int,np.median(fg,axis=0)))
  patch=Image.new('RGBA',(b,c),color);patch.putalpha(ink.resize((b,c)))
  edit.paste(patch,(x,y));field.update(replacement=new,color=color);count+=1
 if count:render(edit,'edit.png')
 config=dict(size=[w,h],detector=valid,bands=bands,fields=fields,alpha_pixels=int((rgba[:,:,3]>25).sum()),edits=count,asset='layer.png')
 (d/'template.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf8')
 print(d.name,len(valid),len(bands),len(fields),count,flush=True)
