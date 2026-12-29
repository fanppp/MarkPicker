import sys,hashlib,json
sys.path.insert(0,'l3deps')
from rapidocr_onnxruntime import RapidOCR
import onnxruntime as ort,numpy as np,cv2
from PIL import Image,ImageOps
from pathlib import Path
cv2.setNumThreads(1)
assert hashlib.sha256(Path('y.onnx').read_bytes()).hexdigest()=='f3638870eedb2ac4ea202d25da35ac2ae520ba33d572479d1d9cfc671aaa253e'
op=ort.SessionOptions();op.intra_op_num_threads=2;op.inter_op_num_threads=1
net=ort.InferenceSession('y.onnx',op,providers=['CPUExecutionProvider'])
print(net.get_inputs()[0].shape,net.get_outputs()[0].shape,flush=True)
ocr=RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1,max_side_len=1920)
base=Path('../../MarkerPictures/fixed');dest=Path('L3');dest.mkdir(exist_ok=True)
for p in sorted(base.rglob('*.jpg')):
 k=p.relative_to(base).as_posix();d=dest/k[:-4].replace('/','-');d.mkdir(exist_ok=True)
 if (d/'raw.json').exists():continue
 im=ImageOps.exif_transpose(Image.open(p)).convert('RGB');size=im.size
 im.thumbnail((1920,1920),Image.Resampling.LANCZOS);w,h=im.size;im.save(d/'input.png')
 s=640/max(w,h);nw,nh=round(w*s),round(h*s)
 X=np.zeros((640,640,3),np.float32);X[:nh,:nw]=np.array(im.resize((nw,nh),Image.Resampling.BILINEAR))/255.
 pred=net.run(None,{net.get_inputs()[0].name:X.transpose(2,0,1)[None]})[0][0]
 if pred.shape[0]==5:pred=pred.T
 assert pred.shape[1]==5
 boxes=[];conf=[]
 for cx,cy,bw,bh,sc in pred:
  if sc<.05:continue
  x,y=max(0,round((cx-bw/2)/s)),max(0,round((cy-bh/2)/s))
  b=[x,y,min(w,round((cx+bw/2)/s))-x,min(h,round((cy+bh/2)/s))-y]
  if min(b[2:])>0:boxes.append(b);conf.append(float(sc))
 det=[boxes[j]+[conf[j]] for j in np.array(cv2.dnn.NMSBoxes(boxes,conf,.05,.45)).flatten()]
 results,_=ocr(np.asarray(im)[:,:,::-1].copy())
 raw=dict(file=k,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),original=size,processed=im.size,best=float(pred[:,4].max()),detections=det,ocr=results or [])
 (d/'raw.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2,default=lambda x:x.tolist()),encoding='utf8')
 print(k,size,raw['best'],len(det),len(raw['ocr']),flush=True)
