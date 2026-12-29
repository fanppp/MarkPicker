import json,hashlib,csv,re
from pathlib import Path
from PIL import Image,ImageOps
import numpy as np
p=Path('L3')
rows=[]
for path in sorted(p.glob('*/raw.json')):
 d=path.parent
 raw=json.loads(path.read_text('utf8'))
 src=Path('../../MarkerPictures/fixed')/raw['file']
 assert hashlib.sha256(src.read_bytes()).hexdigest()==raw['sha256']
 ref=ImageOps.exif_transpose(Image.open(src)).convert('RGB')
 conf=json.loads((d/'b-template.json').read_text('utf8'))
 x,y,r,b=conf['photo_window'];w,h=ref.size
 matte=Image.open(d/'b-layer.png')
 assert matte.size==(w,h)
 n=hits=0
 for box in [(0,0,w,y),(0,b,w,h),(0,y,x,b),(r,y,w,b)]:
  if min(box[2]-box[0],box[3]-box[1])<=0:continue
  a=np.asarray(ref.crop(box));z=np.asarray(matte.crop(box));n+=a.shape[0]*a.shape[1]
  hits+=int(np.sum(np.all(a==z[:,:,:3],axis=2)&(z[:,:,3]==255)))
 assert matte.getchannel('A').crop((x,y,r,b)).getbbox() is None or n==0
 rows.append([raw['file'],n,hits,n-hits])
 print(rows[-1],flush=True)
with open(p/'pixelcheck.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['file','outside_window_pixels','identical_RGB_and_opaque','mismatch']);w.writerows(rows)
print(np.sum([row[1] for row in rows]),sum(row[1]>0 for row in rows))
if (p/'index.html').exists():
 html=(p/'index.html').read_text('utf8')
 urls=re.findall('(?:href|src)="([^"]+)"',html)
 missing=[x for x in urls if not x.startswith(('https','#')) and not (p/x).is_file()]
 print('missing',missing,'sections',html.count('<section'))
 assert not missing and html.count('<section')==13
 for x in set(urls):
  if not x.startswith(('https','#')) and x.endswith(('.jpg','.png')):Image.open(p/x).verify()
 print('OK')
