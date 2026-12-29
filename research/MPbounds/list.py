from PIL import Image,ImageDraw
from pathlib import Path
p=Path('../MPstudy')
lst=list(p.glob('op?.jpg'))+[p/'ex02.jpg',p/'ex20.jpg']+sorted((p/'materials').glob('38883413_*s.jpg'))+sorted((p/'materials').glob('39226162_*s.jpg'))
im=Image.new('RGB',(1000,((len(lst)+5)//6)*126),'#ddd')
for i,f in enumerate(lst):
 a=Image.open(f);a.thumbnail((162,105))
 x=i%6*166;y=i//6*126;im.paste(a,(x,y));ImageDraw.Draw(im).text((x,y+105),f.stem,fill='black')
im.save('list.jpg')
