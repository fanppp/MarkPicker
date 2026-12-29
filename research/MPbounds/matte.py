import os
os.environ.update(OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1',NUMBA_NUM_THREADS='3')
from pathlib import Path
import numpy as np,cv2 as cv,sys,csv,json,onnxruntime as ort
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'libs')
import pymatting as pm
opt=ort.SessionOptions();opt.intra_op_num_threads=4
vit=ort.InferenceSession('vit.onnx',opt,providers=['CPUExecutionProvider'])
def load(p):return np.array(Image.open(p).convert('RGB')).astype(float)/255
def u(x):return np.rint(np.clip(x,0,1)*255).astype('uint8')
def save(f,a):Image.fromarray(u(a)).save('out/'+f+'.png')
Path('out').mkdir(exist_ok=True)
def jpeg(x,q):return cv.imdecode(cv.imencode('.jpg',u(x)[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,q])[1],1)[:,:,::-1].astype(float)/255
def estimate(i,t):
 v=np.dstack([2*i-1,t]).transpose(2,0,1)[None].astype('f')
 a=vit.run(None,{'pixel_values':v})[0][0,0].astype(float)
 a=np.where(t==.5,np.clip(a,0,1),t)
 return a,pm.estimate_foreground_ml(i,a)
def cf(i,t):
 a=pm.estimate_alpha_cf(i,t)
 return a,pm.estimate_foreground_ml(i,a)
def white(i,t):
 m=(t>0).astype('uint8')
 b=cv.inpaint(u(i),m,4,cv.INPAINT_TELEA).astype(float)/255
 a=np.clip(((i-b)*(1-b)).sum(2)/np.maximum(.0001,((1-b)**2).sum(2)),0,1)*m
 return a,np.ones_like(i)
def loose(i,t):
 return estimate(i,np.minimum(t,.5))
def local(i,t):
 gray=i.min(2).astype('f')
 base=cv.morphologyEx(gray,cv.MORPH_OPEN,np.ones((11,11),'uint8'))
 return white(i,cv.dilate(((gray-base>.095)&(gray>.51)).astype('uint8'),np.ones((3,3),'uint8')))
def trim(a,r=3):
 m=(a>.03).astype('uint8')
 t=.5*cv.dilate(m,np.ones((2*r+1,)*2,'uint8'))
 t[cv.erode((a>.96).astype('uint8'),np.ones((3,3),'uint8'))>0]=1
 return t
def mix(f,a,b):return f*a[...,None]+b*(1-a[...,None])
def process(k,i,t,a=None,f=None):
 h,w=t.shape
 print(k,(t==1).sum(),flush=True)
 target=cv.resize(lake,(w,h))
 save(k+'-input',i);save(k+'-trim',t)
 for method in (['truth','white','cf','vit','loose','local'] if a is not None else ['white','cf','vit']):
  alpha,col=(a,f) if method=='truth' else {'local':local,'loose':loose,'white':white,'cf':cf,'vit':estimate}[method](i,t)
  np.savez_compressed('out/'+k+'-'+method,a=alpha.astype('f'),f=col.astype('f'))
  save(k+'-'+method+'-a',alpha)
  for nm,b in [('dark',0.),('white',1.),('pink',np.array([1,0,1])),('lake',target)]:
   y=mix(col,alpha,b);save(k+'-'+method+'-'+nm,y)
  if a is not None and method!='truth':
   m=a>.03
   diffs=[np.abs(mix(col,alpha,b)-mix(f,a,b)).mean(2)*255 for b in [0.,1.,np.array([1,0,1]),np.array([0,1,0])]]
   diff=np.abs(a-alpha)
   rows.append([k,method,*np.round([diff[m].mean(),max(v[m].mean() for v in diffs),max(np.percentile(v[m],95) for v in diffs),diff[(t>0)&~m].mean()],4)])
   print(rows[-1],flush=True)
lake=load('../MarkerPictures/moving/0.jpg')[300:780,340:1060]
rows=[]
# Known-truth inputs from real photographs
plant=cv.resize(load('../MarkerPictures/fixed/0.jpg'),(768,1024),interpolation=cv.INTER_AREA)
reed=cv.resize(load('../MarkerPictures/moving/0.jpg'),(768,1280),interpolation=cv.INTER_AREA)
W,H=384,256
s=Image.new('L',(8*W,4*H))
d=ImageDraw.Draw(s);ft=ImageFont.truetype('C:/Windows/Fonts/KUNSTLER.TTF',4*128)
d.text((26,90),'Luna Ray',font=ft,fill=255,stroke_width=1)
s=s.crop(s.getbbox());s.thumbnail((1400,812));z=Image.new('L',(4*W,4*H));z.paste(s,((4*W-s.width)//2,(4*H-s.height)//2))
sig=np.asarray(z.resize((W,H),Image.Resampling.LANCZOS))/255.
logo=np.array(Image.open('log.png'))/255.
bird=np.zeros((H,W));bird[22:190,32:355]=logo[:168,:,3]
Y,X=np.mgrid[:H,:W]
grad=np.stack([.2+.75*X/W,.15+.68*Y/H,.96-.68*X/W],2)
# genuine opaque accents plus translucent gradient
for name,b in [('leaf',plant[340:596,224:608]),('grass',reed[938:1194,128:512]),('sky',reed[5:261,5:389])]:
 for kind,a,f in [('ink',sig,np.ones_like(b)),('soft',sig*.55,np.ones_like(b)),('bird',bird*(.26+.74*np.clip((X-50)/185,0,1)),grad)]:
  t=trim(a)
  if not (t==1).any():
   # Explicitly log forced seeds for semi-transparent image, a violation of the hard-foreground assumption
   t[(sig>.97)&(X%10==0)&(Y%4==0)]=1
  process(name+kind,jpeg(mix(f,a,b),90),t,a,f)
with open('out/metrics.csv','w',newline='') as h:
 w=csv.writer(h);w.writerow(['case','method','alpha_mae','worst_rgb_mae','worst_rgb_p95','outside_alpha']);w.writerows(rows)
i=load('vsign.png')
m=(i.min(2)>.59)&(X[:64,:128]>5)&(Y[:64,:128]>16)
t=.5*cv.dilate(m.astype('uint8'),np.ones((5,5),'uint8'));t[m&(i.min(2)>.79)]=1
process('vivo',i,t)
i=load('lion.png')
poly=np.array([[49,111],[78,112],[104,107],[116,68],[117,30],[133,24],[153,16],[171,27],[190,32],[217,32],[215,60],[204,69],[212,98],[217,125],[238,149],[214,163],[180,191],[159,184],[140,168],[114,181],[77,200],[40,203],[37,182],[48,154],[68,134],[38,130]])
t=cv.fillPoly(np.zeros(i.shape[:2]),[poly],.5)
t=cv.dilate(t,np.ones((11,11)))
t[(t>0)&(i.min(2)>.84)]=1
for x,y in [(171,57),(143,44),(184,83),(165,123),(197,144),(116,133),(71,156),(134,159)]:cv.circle(t,(x,y),3,1,-1)
process('lion',i,t)

