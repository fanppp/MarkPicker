import sys,cv2,numpy as np,json,re
sys.path.insert(0,'l3deps')
from pathlib import Path
from rapidocr_onnxruntime import RapidOCR
cv2.setNumThreads(1)
ocr=RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1,max_side_len=1920)
for f in sorted(Path('Whole').glob('*/*-edit.jpg')):
 if f.with_suffix('.json').exists():continue
 res,_=ocr(cv2.imread(str(f)));texts=[i[1] for i in res or []]
 ok=any('LUMEN2026' in re.sub(r'\s','',t).upper() for t in texts)
 f.with_suffix('.json').write_text(json.dumps(dict(texts=texts,ok=ok),ensure_ascii=False),encoding='utf8')
 print(f,ok,flush=True)
