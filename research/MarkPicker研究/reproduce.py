from pathlib import Path
import hashlib, json, csv,sys,subprocess
import numpy as np,cv2
root=Path(__file__).resolve().parent
manifest=json.loads((root/'manifest.json').read_text(encoding='utf8'))
for f,h in manifest['inputs'].items():
 if f.startswith('MarkerPictures/'):
  assert hashlib.sha256((root.parent/f).read_bytes()).hexdigest()==h, f
for file in ['bench.py','ring.py']:
 subprocess.run([sys.executable,str(root/file)],cwd=root,check=True)
read=lambda name:list(csv.DictReader((root/name).open(encoding='utf-8-sig')))
a=read('alpha.csv')
g=read('geometry.csv')
r=read('ring.csv')
assert (len(a),len(g),len(r))==(702,21,4)
for idx,gt in [(3,[0,0,0,344]),(4,[120,460,120,612]),(5,[120,120,120,612])]:
 assert [int(g[idx*3][k]) for k in ['left','top','right','bottom']]==gt
assert abs(float(r[0]['opacity'])-.5931)<.001 and r[3]['cx']=='reject'
for m,expected in [('inpaint',[36,21,3]),('trueB',[72,66,19]),('copy',[0,0,0])]:
 counts=[]
 for q in ['0','90','65']:
  rows=[v for v in a if v['background'] in ('moving','fixed') and v['jpeg']==q and v['method']==m]
  assert len(rows)==72
  counts.append(sum(float(v['worst_background_MAE'])<=8 and float(v['worst_background_pixel_P95'])<=20 for v in rows))
 print(m,counts)
 assert counts==expected
print('Verified 702 method records, 21 geometry records and 4 ring records')
