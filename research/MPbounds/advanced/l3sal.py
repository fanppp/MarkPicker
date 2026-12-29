from pathlib import Path
from PIL import Image
import numpy as np,onnxruntime as ort
op=ort.SessionOptions();op.intra_op_num_threads=2;op.inter_op_num_threads=1;op.enable_cpu_mem_arena=False;op.enable_mem_pattern=False;op.log_severity_level=4
net=ort.InferenceSession('../bir512.onnx',op,providers=['CPUExecutionProvider'])
for f in sorted(Path('L3').glob('*/input.png')):
 im=Image.open(f);x=np.asarray(im.resize((512,512),Image.Resampling.BILINEAR))/255.
 x=((x-[.485,.456,.406])/[.229,.224,.225]).astype('f').transpose(2,0,1)[None]
 y=net.run(None,{'input_image':x})[0][0,0]
 if y.min()<0 or y.max()>1:y=1/(1+np.exp(-y))
 Image.fromarray(np.uint8(y*255)).resize(im.size).save(f.with_name('saliency.png'))
 print(f,flush=True)
