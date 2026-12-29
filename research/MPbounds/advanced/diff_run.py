from pathlib import Path
import sys,types,os,hashlib
sys.path[:0]=['deps','../libs']
import torch,torch.nn as nn, numpy as np,cv2
from PIL import Image
torch.set_num_threads(3)
root=Path('DiffMatte-main/modeling')
# Import only inference modules of the released code. Match Detectron2 CNNBlockBase/LN/Conv2d.
def load(path,name,pre=''):
 s=(root/(path+'.py')).read_text(encoding='utf-8')
 s='\n'.join(l for l in s.splitlines() if not l.startswith(('from detectron2','from fairscale','import fvcore','import torchvision')))
 s=s.replace('from .backbone import Backbone','from backbone import Backbone').replace('from .utils import (','from dutils import (')
 m=types.ModuleType(name);sys.modules[name]=m
 exec(compile(pre+'\n'+s,path,'exec'),m.__dict__);return m
back=load('backbone/backbone','backbone','ShapeSpec=object')
utils=load('backbone/utils','dutils')
vit=load('backbone/vit','v',"""import torch.nn as nn,types
Conv2d=nn.Conv2d
class CNNBlockBase(nn.Module):
 def __init__(self,i,o,s):
  super().__init__(); self.in_channels=i;self.out_channels=o;self.stride=s
def get_norm(norm,ch):
 assert norm=='LN'
 return LayerNorm(ch,eps=1e-6,data_format="channels_first")
weight_init=types.SimpleNamespace(c2_msra_fill=lambda m:nn.init.kaiming_normal_(m.weight,mode='fan_out'))
""")
un=load('decoder/DUNet','un')
md=load('meta_arch/difmodel','md');mt=load('meta_arch/difmatte','mt')
ga=load('diffusion/uniform_gauss','ga')
from functools import partial
net=vit.ViT(in_chans=4,img_size=1024,patch_size=16,embed_dim=384,depth=12,num_heads=6,drop_path_rate=0,window_size=14,mlp_ratio=4,qkv_bias=True,norm_layer=partial(nn.LayerNorm,eps=1e-6),window_block_indexes=[0,1,3,4,6,7,9,10],residual_block_indexes=[2,5,8,11],use_rel_pos=True,out_feature='last_feat')
decoder=un.DUNet(model_channels=32,emb_channels=32,downsample_in=[7,32,64,128],upsample_in=[384,256,128,64,32])
clf=md.DifModel(backbone=net,pixel_mean=[.485,.456,.406],pixel_std=[.229,.224,.225],decoder=decoder,backbone_in_channel=4,decoder_in_channel=7)
diff=ga.UniformGauss(ga.ModelMeanType.START_X,None,timesteps=10,noise_schedule='linear',scale=.2)
model=mt.DifMatte(model=clf,diffusion=diff,input_format='RGB',size_divisibility=32,args={'use_ddim':True,'batch_size':8,'image_size':512,'clip_denoised':True})
print('built',sum(t.numel() for t in model.parameters()),flush=True)
with open('dm','rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='685fdd14fd07a26be1075b8a4c2b4175e448a298f9d92bb857f54e3fb8636029'
state=torch.load('dm_only.pt',map_location='cpu',weights_only=True,mmap=True)
print(state.keys());print(model.load_state_dict(state['model'],strict=True));del state
device='cpu'
model.eval().to(device)
folder=Path('runs');folder.mkdir(exist_ok=True)
@torch.inference_mode()
def run(k,scale,seed):
 ref=Path('../out')
 x=np.asarray(Image.open(ref/(k+'-input.png')).convert('RGB'))
 m=np.array(Image.open(ref/(k+'-trim.png')).convert('L'))
 h,w=m.shape
 if scale>1:
  x=cv2.resize(x,(w*scale,h*scale),interpolation=cv2.INTER_CUBIC)
  m=cv2.resize(m,(w*scale,h*scale),interpolation=cv2.INTER_NEAREST)
 d={'image':torch.tensor(x.transpose(2,0,1).copy())[None].float().to(device)/255.,'trimap':torch.tensor(np.where(m>229,1.,np.where(m<26,0.,.5)))[None,None].float().to(device)}
 torch.manual_seed(seed)
 a=model(d)/255.
 if scale>1:a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
 assert np.isfinite(a).all() and a.shape==(h,w)
 print(k,scale,seed,round(float(a.mean()),4),flush=True)
 np.save(folder/f'{k}-dm{scale}-{seed}.npy',a)
cases=sorted(x.stem[:-6] for x in Path('../out').glob('*-input.png'))
for sc in (1,2):
 for k in cases:
  run(k,sc,42)
for seed in (17,73):
 for k in cases:run(k,1,seed)

