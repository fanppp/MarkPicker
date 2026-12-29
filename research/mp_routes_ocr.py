import os
from pathlib import Path
r=Path('MP_GT').resolve()
out=r/'routes';out.mkdir(exist_ok=True)
os.chdir('MPbounds/advanced')
exec(open('l3v5.py',encoding='utf-8-sig').read().split('for f in sorted')[0].replace("Path('v5config.yml').write_text(yaml.safe_dump(c),encoding='utf8')",""))
d={}
for x in json.loads((r/'data.json').read_text('utf8')):
 for b in x['regions']:
  if b['category']!='T03' or b['relation']=='Frame':continue
  key=x['id']+'_'+str(b['id'])
  im=Image.open(r/'images'/(x['id']+'.jpg')).crop(b['bbox_xyxy'])
  def run(im):
   pred=ocr(np.asarray(im)[:,:,::-1].copy(),use_det=False,use_cls=False)[0]
   return [pred[0][0],float(pred[0][1])] if pred else ['',0.]
  pred=[]
  for angle in ([90,270,0] if im.height>im.width*1.3 else [0]):
   pred.append(run(im.rotate(angle,expand=True))+[angle])
  if pred[0][1]<.8:
   pred.append(run(Image.fromarray(cv2.equalizeHist(np.asarray(im.convert('L')))).convert('RGB'))+[0])
  d[key]=max(pred,key=lambda p:p[1])
  (out/'ocr.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
print(len(d))
