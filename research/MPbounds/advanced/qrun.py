import subprocess,os,sys
from pathlib import Path
for a,b in [('q','qwen-image-layered-Q3_K_M.gguf'),('qenc','Qwen2.5-VL-7B-Instruct-Q3_K_M.gguf'),('qvae','qwen_image_layered_vae.safetensors')]:
 if not Path(b).exists():os.link(a,b)
for k in sys.argv[1:]:
 with open(k+'.log','w') as f:
  rc=subprocess.call(['sdcli/sd-cli.exe','--diffusion-model','qwen-image-layered-Q3_K_M.gguf','--llm','Qwen2.5-VL-7B-Instruct-Q3_K_M.gguf','--vae','qwen_image_layered_vae.safetensors','--mmap','--vae-tiling','--qwen-image-layers','2','-r','../out/'+k+'-input.png','-p','A photograph with a watermark overlaid on top.','-W','384','-H','256','--steps','20','--cfg-scale','4','--sampling-method','euler','-s','42','-t','4','-o','runs/q-'+k+'.png'],stdout=f,stderr=subprocess.STDOUT)
  print(k,rc,flush=True)
  if rc:break
