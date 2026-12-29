import requests,json,concurrent.futures as cf
from bs4 import BeautifulSoup as B
from pathlib import Path
refs={i.text.replace('Compressed archive','').split('Shared')[0]:i['data-id'] for i in B(open('google.html',encoding='utf8').read(),'html.parser').select('[data-id]') if 'Shared' in i.text}
def hf(repo,file):return 'https://huggingface.co/'+repo+'/resolve/main/'+file
urls={k:'https://drive.usercontent.google.com/download?id='+v+'&export=download&confirm=t' for k,v in refs.items()}
urls.update(dm=hf('lcolok/DiffMatte','DiffMatte_ViTS_Com_1024.pth'),q=hf('unsloth/Qwen-Image-Layered-GGUF','qwen-image-layered-Q3_K_M.gguf'),rm=hf('Renz-7/RenderMatte','base_sft10000/transformer/diffusion_pytorch_model.safetensors'),flux=hf('black-forest-labs/FLUX.1-Kontext-dev','vae/diffusion_pytorch_model.safetensors'),qvae=hf('Qwen/Qwen-Image-Layered','vae/diffusion_pytorch_model.safetensors'),sd=hf('stable-diffusion-v1-5/stable-diffusion-v1-5','vae/diffusion_pytorch_model.safetensors'))
def probe(k):
 try:
  with requests.get(urls[k],headers={'Range':'bytes=0-8191'},stream=True,timeout=22) as r:
   b=next(r.iter_content(8192));print(k,r.status_code,r.headers.get('Content-Range'),r.headers.get('Content-Length'),str(b[:95]),flush=True)
   if 'html' in r.headers.get('Content-Type',''):Path(k+'.html').write_bytes(b+r.content)
 except Exception as e:print(k,str(e)[:110])
if __name__=='__main__':
 Path('urls.json').write_text(json.dumps(urls));print(refs)
 list(cf.ThreadPoolExecutor(7).map(probe,urls))
