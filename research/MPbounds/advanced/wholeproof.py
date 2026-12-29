from PIL import Image,ImageDraw,ImageOps
from pathlib import Path
names=['ref.jpg','cloud.jpg','geo-out.jpg','vis-out.jpg','vis-edit.jpg','ret-out.jpg']
for n,dirs in enumerate([list(map(str,range(7))),['more-'+str(i) for i in range(6)]]):
 m=Image.new('RGB',(1190,205*len(dirs)),'#eee')
 for j,k in enumerate(dirs):
  ImageDraw.Draw(m).text((0,j*205),k,fill='black')
  for i,f in enumerate(names):
   file=Path('Whole')/k/f
   if file.exists():
    a=Image.open(file);a.draft('RGB',(210,230));a.thumbnail((186,200));m.paste(a,(45+i*190,j*205))
 m.save(f'whole{n}.jpg',quality=94)
