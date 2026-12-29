from pathlib import Path
import numpy as np, cv2 as cv,json,onnxruntime as ort,time
from PIL import Image
r=Path('MP_GT');dst=r/'bir';dst.mkdir(exist_ok=True)
tr=json.loads((r/'trace.js').read_text().split('=',1)[1]);data=json.loads((r/'data.json').read_text('utf8'))
opt=ort.SessionOptions();opt.intra_op_num_threads=6;opt.log_severity_level=4
net=ort.InferenceSession('MPbounds/bir512.onnx',opt,providers=['CPUExecutionProvider'])
print([(k.name,k.type,k.shape) for k in net.get_inputs()+net.get_outputs()],flush=True)
start=time.time();n=0
for x in sorted(data,key=lambda x:x['id']!='B02H'):
 i=x['id'];ref=cv.imread(str(r/'images'/f'{i}.jpg'))
 for j,_,kind,_ in tr[i]:
  if kind!='contrast':continue
  f=dst/f'{i}_{j}_raw.png'
  if f.exists():continue
  l,t,u,v=x['regions'][j-1]['bbox_xyxy'];patch=ref[t:v,l:u,::-1]
  a=np.asarray(Image.fromarray(patch).resize((512,512),Image.Resampling.BILINEAR))/255.
  a=((a-[.485,.456,.406])/[.229,.224,.225]).astype('f').transpose(2,0,1)[None]
  y=net.run(None,{'input_image':a})[0][0,0].astype(float)
  if n==0:print(y.min(),y.max(),flush=True)
  if y.min()<0 or y.max()>1:y=1/(1+np.exp(-np.clip(y,-80,80)))
  alpha=cv.resize(y,(u-l,v-t),interpolation=cv.INTER_LINEAR)
  assert np.isfinite(alpha).all()
  cv.imwrite(str(f),np.rint(alpha*255).astype('uint8'));n+=1
  if n%25==0 or n==1:print(n,round(time.time()-start,2),flush=True)
