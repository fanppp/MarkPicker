import cv2 as c,numpy as np,onnxruntime as o,yaml,json
from pathlib import Path
from PIL import Image
def image(k,box):return np.asarray(Image.open(k+'.png').convert('RGB').crop(box))
cases=[('HW','2026/12/25','09:44',image('hw2',(266,169,562,239)),image('hw2',(571,169,735,239))),('OP','65mm f/4.5 1/164 ISO400','72mm f/2.6 1/89 ISO1166',image('op1',(435,50,602,73)),image('op3',(437,50,602,73))),('OPname','OPPO Find X6 Pro','OPPO Find X9 Ultra',image('op3',(32,27,270,67)),None),('HWname','Mate80 Pro Max','Mate90 Ultra',np.asarray(Image.open('../MarkerPictures/fixed/3.jpg').convert('RGB').crop((583,4200,1470,4335))),None)]
if __name__=='__main__':
 net=o.InferenceSession('font.onnx',providers=['CPUExecutionProvider']);config=yaml.safe_load(open('model_config.yaml',encoding='utf8'));results={}
 for k,src,dst,a,b in cases:
  c.imwrite(k+'input.png',a)
  if b is not None:c.imwrite(k+'target.png',b)
  x=a[:1024,:1024];h,w=x.shape[:2];q=320/max(h,w);x=c.resize(x,(int(w*q),int(h*q)))
  z=np.ones((320,320,3))*255;h,w=x.shape[:2];z[(320-h)//2:(320-h)//2+h,(320-w)//2:(320-w)//2+w]=x
  v=((z/255-[.485,.456,.406])/[.229,.224,.225]).astype('f').transpose(2,0,1)[None]
  y=net.run(None,{net.get_inputs()[0].name:v})[0][0]
  ids=np.argsort(-y)[:10];results[k]=[config['classnames'][i] for i in ids];print(k,results[k])
 Path('storia.json').write_text(json.dumps(results))
