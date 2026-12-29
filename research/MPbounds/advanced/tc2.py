import sys,types,os
from pathlib import Path
sys.path[:0]=[str(Path(x).resolve()) for x in ['TextCtrl-main','tcdeps','deps']]
import torch,torch.nn as nn,numpy as np
torch.set_num_threads(4)
for n,attrs in [('Base','expand_hidden_states log_txt_as_img'),('utils','count_params pl_on_train_tart module_requires_grad get_obj_from_str instantiate_from_config')]:
 name='src.trainer.'+n
 m=types.ModuleType(name);sys.modules[name]=m
 m.BaseTrainer=nn.Module
 for a in attrs.split():setattr(m,a,None)
from src.trainer.CtrlBase import ControlUNetModel, StylePyramidNet
from src.module.textencoder.modules import LabelEncoder
from src.MuSA.GaMuSA import GaMuSA
from src.MuSA.GaMuSA_app import text_editing
from diffusers import AutoencoderKL,PNDMScheduler
from PIL import Image
from omegaconf import OmegaConf
from safetensors.torch import load_file
import torchvision.transforms as T
print('imports OK')

class Model(nn.Module):
 device='cpu'
 NORMALIZER=.18215
 def get_text_conditioning(self,c):return self.text_encoder.encode(c) if hasattr(self.text_encoder,'encode') else self.text_encoder(c)
model=Model()
with torch.device('meta'):
 model.unet=ControlUNetModel(cross_attention_dim=768)
model.control_model=StylePyramidNet()
print(len(model.state_dict()),flush=True)
if 'test' in sys.argv:quit()
model.load_state_dict(torch.load('model.pth',map_location='cpu',weights_only=True,mmap=False),strict=True,assign=True)
model.text_encoder=LabelEncoder(24,768)
model.text_encoder.load_state_dict(torch.load('text_encoder.pth',map_location='cpu',weights_only=True))
model.vae=AutoencoderKL.from_config('vae.json')
model.vae.load_state_dict(load_file('sd'))
model.noise_scheduler=PNDMScheduler.from_config('scheduler.json')
model.eval()
cfg=dict(max_length=25,loss_weight=1.,attention='position',backbone='transformer',backbone_ln=3,checkpoint='vision_model.pth',charset_path='TextCtrl-main/src/module/abinet/data/charset_36.txt')
pipe=GaMuSA(model,cfg)
pipe.monitor.eval()
def run(key,im,s,t,w):
 torch.manual_seed(42)
 x=T.ToTensor()(T.Resize((256,256))(im.convert('RGB')))[None]
 _,out=text_editing(pipe,x,x,s,t,starting_layer=10,ddim_steps=50,scale=2)
 assert np.isfinite(out).all()
 Image.fromarray((out*255).astype(np.uint8)).resize((w,im.height)).save('runs/'+key+'.png')
 print(key,s,t,flush=True)
run('hw',Image.open('../HWinput.png'),'2026/12/25','09:44',164)
edges=[[0,43,76,115,167],[0,45,79,117,167],[0,45,79,111,167],[0,45,79,116,167]]
texts=['65mm f/4.5 1/164 ISO400','65mm f/4.5 1/100 ISO752','72mm f/2.6 1/89 ISO1166','72mm f/2.6 1/201 ISO134']
for n in [2,3,1]:
 for j,(s,t) in enumerate(zip(texts[0].split(),texts[n].split())):
  im=Image.open('../op1.png').crop((435+edges[0][j],50,435+edges[0][j+1],73))
  if s!=t:run('op%d_%d'%(n+1,j),im,s,t,edges[n][j+1]-edges[n][j])
