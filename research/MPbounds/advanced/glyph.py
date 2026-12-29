from PIL import Image,ImageDraw,ImageFont
import numpy as np
from pathlib import Path
r=Path('runs')
def pic(i):return Image.open('../op%d.png'%i).crop((435,50,602,73)).convert('RGB')
src=pic(1)
def cut(x,y):return src.crop((x,0,y,23))
def make(s):
 out=Image.new('RGB',(100,23),'white');x=0
 for v in s:
  if isinstance(v,str):
   a=Image.new('L',(140,130),0);ImageDraw.Draw(a).text((8,0),v,font=ImageFont.truetype('../OPPOSans.ttf',96),fill=255)
   a=a.crop(a.getbbox()).resize((6,9),Image.Resampling.LANCZOS)
   v=Image.new('RGB',(8,23),'white');v.paste((48,48,48),(1,6,7,15),a)
  out.paste(v,(x,0));x+=v.width
 return out.crop((0,0,x+2,23))
a=make([cut(76,96),cut(147,163)])
b=make([cut(76,90),'8','9'])
c=make([cut(76,90),'2',cut(147,155),cut(90,96)])
sheet=Image.new('RGB',(1160,620),'#edf0f4');d=ImageDraw.Draw(sheet)
def text(x,y,t,n=20):d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n),fill='#152942')
text(16,8,'OPPO 快门参数改字   /   原字拼接与缺字补绘',26)
text(16,61,'唯一参考',19);sheet.paste(src.resize((835,115),0),(250,50))
for j,l in enumerate(['目标与素材来源','原字拼接或补绘','真实目标','TextCtrl']):text(18+j*287,184,l)
for j,(n,z,l,end) in enumerate([(2,a,'1/100   全部见过',117),(3,b,'1/89   缺 8、9',111),(4,c,'1/201   缺 2',116)]):
 y=230+115*j;text(16,y+25,l)
 target=pic(n).crop((79,0,end,23));f=r/f'op{n}_2.png'
 for t,im in enumerate([z,target,Image.open(f) if f.exists() else None]):
  x=285+t*286
  if im is None:text(x+18,y+25,'尚未出图');continue
  sheet.paste(im.resize((im.width*5,im.height*5),0),(x,y))
text(16,579,'手工定位。00 来自 ISO400，缺字用 OPPOSans 补绘。各列均放大 5 倍，目标图只用于对照。',18)
sheet.save(r/'glyph.png')
