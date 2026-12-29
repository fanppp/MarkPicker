import time,psutil,subprocess,json,sys
from PIL import Image,ImageOps
from pathlib import Path
r=Path('Whole');r.mkdir(exist_ok=True)
def busy():
 return any(p.info['name']=='sd-cli.exe' and 'qwen-image-layered-Q3_K_M.gguf' in (p.info['cmdline'] or []) for p in psutil.process_iter(['name','cmdline'],ad_value=None))
while busy():time.sleep(20)
for k in ['2','more-1','more-5','5','6','more-0','more-3','more-2','4','3','1','more-4','0']:
 if (r/'STOP').exists():break
 o=r/k;o.mkdir(exist_ok=True)
 if (o/'q.json').exists():continue
 im=Image.open('L3/'+k+'/input.png')
 w,h=[max(32,32*round(v*16/max(im.size))) for v in im.size]
 im.resize((w,h),Image.Resampling.LANCZOS).save(o/'q-input.png')
 cmd=['sdcli/sd-cli.exe','--diffusion-model','qwen-image-layered-Q3_K_M.gguf','--llm','Qwen2.5-VL-7B-Instruct-Q3_K_M.gguf','--vae','qwen_image_layered_vae.safetensors','--mmap','--vae-tiling','--qwen-image-layers','2','-r',str(o/'q-input.png'),'-p','A photograph.','-W',str(w),'-H',str(h),'--steps','20','--cfg-scale','4','--sampling-method','euler','-s','42','-t','4','-o',str(o/'q.png')]
 print(k,flush=True)
 with (o/'q.log').open('w') as f:rc=subprocess.call(cmd,stdout=f,stderr=subprocess.STDOUT)
 if rc:print('error',rc);break
 sizes=[];layer=Image.new('RGBA',(w,h))
 for i in range(3):
  img=Image.open(o/f'q_{i}.png').convert('RGBA')
  a=img.getchannel('A');fraction=sum(a.histogram()[26:])/(img.width*img.height);sizes.append(fraction)
  if .0001<fraction<.85:layer.alpha_composite(img.resize((w,h)))
 if layer.getbbox():
  bg=ImageOps.fit(Image.open('../../MarkerPictures/moving/0.jpg').convert('RGB'),(w,h))
  bg.paste(layer,mask=layer.getchannel('A'));bg.save(o/'q-out.png')
 (o/'q.json').write_text(json.dumps(dict(command=cmd,coverage=sizes)))
 if Path('wholepage.py').exists():subprocess.run([sys.executable,'wholepage.py'])

