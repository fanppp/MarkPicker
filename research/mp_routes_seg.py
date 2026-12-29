from pathlib import Path
import numpy as np,cv2 as cv,json,onnxruntime as ort,time
r=Path('MP_GT');out=r/'routes';out.mkdir(exist_ok=True)
opt=ort.SessionOptions();opt.intra_op_num_threads=3;opt.log_severity_level=3
vit=ort.InferenceSession('MPbounds/vit.onnx',opt,providers=['CPUExecutionProvider']);cv.setNumThreads(1)
def write(path,arr):
 assert cv.imwrite(str(path),np.uint8(np.clip(arr,0,255)))
def seed(im,category,prior):
 h,w=im.shape[:2]
 if prior is not None:
  area=np.mean(prior>128)
  if .015<area<.90 and prior.max()>180 and category not in ('T07','T10'):
   return prior,'BiRefNet 预估'
 px=im.astype('float32')
 gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 size=max(3,min(37,round(min(h,w)*.25))|1)
 kernel=cv.getStructuringElement(cv.MORPH_ELLIPSE,(size,size))
 light=cv.morphologyEx(gray,cv.MORPH_TOPHAT,kernel).astype(float)
 dark=cv.morphologyEx(gray,cv.MORPH_BLACKHAT,kernel).astype(float)
 if np.mean(np.std(px,axis=(0,1)))<4:return np.full_like(gray,255),'近纯色区域'
 white=np.min(px,axis=-1)
 sat=cv.cvtColor(im,cv.COLOR_BGR2HSV)[:,:,1].astype(float)
 if category in ('T05','T09','T08'):
  pts=im[::max(1,h//120),::max(1,w//120)].reshape(-1,3)
  vals,count=np.unique(pts//12,axis=0,return_counts=True)
  idx=np.argmax(count)
  if count[idx]>len(pts)*.075:
   center=np.median(pts[np.all(pts//12==vals[idx],axis=1)],axis=0)
   dist=np.linalg.norm(px-center,axis=2)
   return np.clip(255*(1-dist/52),0,255).astype('uint8'),'主色距离'
 if np.mean(white>221)>.018:
  return np.clip((white-155)*3.2,0,255).astype('uint8'),'亮色笔画'
 feature=light if np.percentile(light,95)>=np.percentile(dark,95)*.82 else dark
 if np.mean(sat>165)>.03 and np.mean(sat>165)<.45:feature=np.maximum(feature,(sat-135)*.55)
 vmax=max(12,np.percentile(feature,96))
 return np.uint8(np.clip((feature/vmax-.12)*330,0,255)),'形态学笔画'
def matte(im,s):
 h,w=s.shape;k=np.ones((3,3),np.uint8)
 hi=cv.erode(np.uint8(s>190),k)
 if not hi.any():hi=(s>210).astype('uint8')
 lo=cv.dilate(np.uint8(s>55),k)
 t=np.where(hi,1,np.where(lo,.5,0)).astype('float32')
 scale=min(1.,352/max(w,h))
 H,W=max(1,round(h*scale)),max(1,round(w*scale))
 img=cv.resize(im[:,:,::-1],(W,H),interpolation=cv.INTER_AREA)
 trim=cv.resize(t,(W,H),interpolation=cv.INTER_NEAREST)
 arr=np.dstack([img.astype('f')/127.5-1,trim])
 arr=np.pad(arr,((0,(-H)%32),(0,(-W)%32),(0,0)),mode='edge')
 y=vit.run(None,{'pixel_values':np.ascontiguousarray(arr.transpose(2,0,1)[None])})[0][0,0,:H,:W]
 y=cv.resize(y,(w,h))
 return t,np.where(t==.5,np.clip(y,0,1),t)
start=time.time();d={}
for x in json.loads((r/'data.json').read_text('utf8')):
 i=x['id'];ref=cv.imread(str(r/'images'/(i+'.jpg')))
 for b in x['regions']:
  c=b['category']
  if c in ('T01','T03') or b['relation']=='Frame':continue
  key=i+'_'+str(b['id']);l,t,u,v=b['bbox_xyxy'];im=ref[t:v,l:u]
  f=r/'bir'/(key+'_raw.png');prior=cv.imread(str(f),0) if f.exists() else None
  s,method=seed(im,c,prior);tri,a=matte(im,s)
  write(out/(key+'_seed.png'),s);write(out/(key+'_tri.png'),tri*255);write(out/(key+'_matte.png'),np.rint(a*255))
  d[key]=method
  if len(d)%40==0:print(len(d),round(time.time()-start),flush=True)
  (out/'seg.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
print(len(d))
