from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np,csv
r=Path('runs')
edges=[[0,43,76,115,167],[0,45,79,117,167],[0,45,79,111,167],[0,45,79,116,167]]
def get(i,j):return Image.open('../op%d.png'%i).crop((435+edges[i-1][j],50,435+edges[i-1][j+1],73))
rows=[('华为 · 日期改时间',Image.open('../HWinput.png'),Image.open(r/'hw.png'),Image.open('../HWtarget.png'))]
for i in (3,4,2):
 for j in range(4):
  f=r/f'op{i}_{j}.png'
  if f.exists():rows.append(('OPPO '+str(i)+' · '+['焦距','光圈','快门','感光度'][j],get(1,j),Image.open(f),get(i,j)))
sheet=Image.new('RGB',(1170,125+126*len(rows)),'#edf0f4')
d=ImageDraw.Draw(sheet)
def label(x,y,t,n):d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n),fill='#152942')
label(16,8,'TextCtrl   /   真实水印改字 · 按目标框缩放后展示',26)
for j,s in enumerate(['原始字样','模型输出','真实目标']):label(228+310*j,56,s,21)
data=[]
for i,(l,*ims) in enumerate(rows):
 y=98+i*126;label(12,y+30,l,19)
 for j,im in enumerate(ims):
  x=200+j*319
  d.rectangle((x,y,x+310,y+111),fill='white')
  scale=min(300/im.width,104/im.height,4 if i else 1)
  m=im.convert('RGB').resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.NEAREST)
  sheet.paste(m,(x+(310-m.width)//2,y+(111-m.height)//2))
 a,b=[1-np.array(im.convert('L'))/255. for im in ims[1:]]
 data.append([l,round(float(np.minimum(a,b).sum()/np.maximum(a,b).sum()),4)])
sheet.save(r/'TextCtrl.png')
with open('text.csv','w',newline='',encoding='utf-8-sig') as h:
 w=csv.writer(h);w.writerow(['field','raw_darkness_soft_iou']);w.writerows(data)
print(data)
