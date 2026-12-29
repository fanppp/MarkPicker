from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont,ImageOps
p=Path('L3');font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def page(w,h,title):
 m=Image.new('RGB',(w,h),'#edf1f5');draw=ImageDraw.Draw(m)
 draw.text((20,10),title,font=font(27),fill='#14293f')
 return m,draw
def paste(m,im,x,y,w,h):
 im=ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS);m.paste(im,(int(x+(w-im.width)/2),int(y+(h-im.height)/2)))
def mark(g,x,y,t):g.text((x,y),t,fill='#233951',font=font(19))
def crop(d,n,box):
 v=Image.open(d/n);return v.crop([round(q*u)for q,u in zip(box,v.size*2)])
m,g=page(1480,1300,'L3   /   全图自动换图 · 路线 B（PP-OCRv4）')
for i,d in enumerate(sorted(x.parent for x in p.glob('*/raw.json'))):
 x=i%5*292+12;y=i//5*410+58
 mark(g,x,y,d.name)
 v=Image.open(d/'b-transfer.jpg');v.draft('RGB',(280,360));paste(m,v,x,y+30,280,360)
m.save(p/'overview.jpg',quality=93)
m,g=page(1260,838,'白环在哪里丢失？   /   fixed/2.jpg')
d=p/'2';box=(0,.91,.62,1.)
for j,(name,label) in enumerate([('input.png','参考成片'),('b-transfer.jpg','v4 换图'),('v5-transfer.jpg','v5 换图'),('v5-edit.jpg','v5 改字')]):
 mark(g,12,63+j*159,label);paste(m,crop(d,name,box),135,54+j*159,1100,150)
for j,color in enumerate(['#10141a','#ffffff']):
 v=crop(d,'v5-layer.png',box);bg=Image.new('RGB',v.size,color);bg.paste(v,mask=v.getchannel('A'));paste(m,bg,135+j*550,700,544,97)
mark(g,12,724,'v5 换底')
mark(g,136,796,'v5 把环识别为字母 O。深浅背景上仍呈米色，原始透明度未知。')
m.save(p/'ring.jpg',quality=96,subsampling=0)
for d in sorted(x.parent for x in p.glob('*/v5-template.json')):
 c=json.loads((d/'v5-template.json').read_text('utf8'));fields=c['fields_1920'];w,h=c['working_size']
 if not fields:continue
 m,g=page(1400,110+len(fields)*126,d.name+'    /    v5 自动字段 · 对照框由模型输出决定')
 for i,l in enumerate(['原片','换图','数字改写','识别文本与替换值']):mark(g,15+345*i,60,l)
 for j,q in enumerate(fields):
  x,y,b,z=q['box'];box=(max(0,(x-8)/w),max(0,(y-8)/h),min(1,(x+b+8)/w),min(1,(y+z+8)/h))
  Y=100+126*j
  for i,n in enumerate(['input.png','v5-transfer.jpg','v5-edit.jpg']):
   if i==2 and not q.get('replacement'):mark(g,15+345*i,Y+37,'未改写');continue
   paste(m,crop(d,n,box),15+345*i,Y,335,112)
  for l,s in enumerate([q['text'],q.get('replacement','')]):
   for t in range(2):g.text((1050,Y+5+l*52+t*21),s[32*t:32*(t+1)],fill='#233951',font=font(15))
 m.save(d/'fields.jpg',quality=95,subsampling=0)
