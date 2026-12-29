import sys,json,yaml
from pathlib import Path
sys.path.insert(0,'l3deps')
from rapidocr_onnxruntime import RapidOCR
import numpy as np,cv2
from PIL import Image,ImageDraw
cv2.setNumThreads(1)
base=Path('l3deps/rapidocr_onnxruntime').resolve()
c=yaml.safe_load((base/'config.yaml').read_text('utf8'))
c['Det'].update(mean=[.485,.456,.406],std=[.229,.224,.225],box_thresh=.6,unclip_ratio=1.5,limit_type='max',limit_side_len=1536,model_path=str(Path('ch_PP-OCRv5_server_det.onnx').resolve()))
c['Rec']['model_path']=str(Path('ch_PP-OCRv5_rec_server_infer.onnx').resolve())
c['Cls']['model_path']=str(base/c['Cls']['model_path'])
Path('v5config.yml').write_text(yaml.safe_dump(c),encoding='utf8')
ocr=RapidOCR(config_path='v5config.yml',intra_op_num_threads=2,inter_op_num_threads=1,max_side_len=1920)
for f in sorted(Path('L3').glob('*/input.png')):
 if f.with_name("ocr5.json").exists():continue
 im=Image.open(f);res,_=ocr(np.asarray(im)[:,:,::-1].copy());res=res or []
 od=ImageDraw.Draw(im)
 for pts,t,s in res:od.line([tuple(p) for p in pts+[pts[0]]],fill='#00ff88',width=4)
 im.thumbnail((1000,1000));im.save(f.with_name('ocr5.jpg'),quality=93)
 f.with_name('ocr5.json').write_text(json.dumps(res,ensure_ascii=False,indent=2,default=lambda x:x.tolist()),encoding='utf8')
 print(f.parent.name,len(res),flush=True)
