import cv2 as cv,numpy as np,json
from pathlib import Path
from PIL import Image,ImageOps
r=Path('MP_GT');out=r/'steps';out.mkdir(exist_ok=True)
data=json.loads((r/'data.json').read_text('utf8'));flow={}
for x in data:
 i=x['id'];a=x['regions'];w=x['width'];h=x['height'];ref=cv.imread(str(r/'images'/f'{i}.jpg'))
 target='local0.jpg' if 'local13.jpg' in x['sources'] else 'local13.jpg'
 base=ImageOps.exif_transpose(Image.open(r/'sources'/target)).convert('RGB')
 steps=[];flow[i]=dict(target=target,steps=steps)
 def save(name,desc):
  p=f'{i}_{len(steps)}.webp';cv.imwrite(str(out/p),im,[cv.IMWRITE_WEBP_QUALITY,94]);steps.append([name,desc,p])
 if not a:
  im=np.array(base)[:,:,::-1].copy();save('保持浮动原图','GT 无水印区域，跳过换框和叠加。');continue
 im=np.full_like(ref,225);win=np.zeros((h,w),np.uint8)
 windows=[b for b in a if b['category']=='T01']
 for b in windows:
  l,t,u,v=b['bbox_xyxy'];im[t:v,l:u]=np.asarray(ImageOps.fit(base,(u-l,v-t)))[:,:,::-1];win[t:v,l:u]=1
 save('适配照片窗口',f'按 {len(windows)} 个 GT 矩形窗口居中裁切。灰色为待填区域。'+('多窗口重复使用同一浮动图。' if len(windows)>1 else ''))
 if (win==0).any():
  im[win==0]=ref[win==0];save('复用画框与底栏','直接复制窗口外的参考像素，含框内文字和图案。异形及旋转窗口按外接矩形近似。')
 used=np.zeros_like(win)
 for title,cats in [('叠加纹理与装饰',[9,10]),('叠加色块与几何图形',[7,8]),('叠加图标与品牌字标',[4,5]),('叠加艺术字与签名',[6]),('叠加普通文字',[3])]:
  group=[b for b in a if int(b['category'][1:]) in cats and b['relation']!='Frame']
  if not group:continue
  count=0
  for b in group:
   l,t,u,v=b['bbox_xyxy'];patch=ref[t:v,l:u];f=patch.astype('float32')
   smooth=cv.GaussianBlur(f,(0,0),max(2,min(15,min(u-l,v-t)/5)))
   dif=np.max(abs(f-smooth),axis=2)
   mask=np.clip((dif-14)/42,0,1)
   if b['category']=='T08':mask[:]=1
   alpha=(mask*win[t:v,l:u]*(1-used[t:v,l:u]))[:,:,None]
   count+=np.count_nonzero(alpha)
   sub=im[t:v,l:u];sub[:]=sub*(1-alpha)+f*alpha
   used[t:v,l:u]|=(alpha[:,:,0]>0).astype('uint8')
  save(title,f'{len(group)} 个 GT 区域 · {count} 个候选像素。局部对比度估计透明度，色块按矩形复制。'+('未识别文字或重建字体。' if 3 in cats else '可能带入原背景或丢失细节。'))
(r/'flow.js').write_text('const flow='+json.dumps(flow,ensure_ascii=False),encoding='utf8')
print(len(flow),sum(len(y['steps']) for y in flow.values()))
