from pathlib import Path
import json,collections,statistics,zipfile
from PIL import Image
p=Path('MP_TextEditResults')
s=(p/'results.json').read_text('utf8');db,rows=json.loads(s)
print(len(db),len(rows),collections.Counter(x['kind'] for x in db.values()))
assert len(rows)==363
for k in ['base','edit','switch','long']:
 a=[x for x in rows if x['mode']==k]
 print(k,sum(x['exact'] for x in a),collections.Counter(x['status'] for x in a),statistics.median(x['ink_height'] for x in a),sum(all(x['exact'] for x in a if x['id']==i) for i in db))
for i in db:
 for m in db[i]['sets']+['input','target']:
  with Image.open(p/i/(m+'.webp')) as im:im.verify()
print([(x['id'],x['mode'],x['expected'],x['readback']) for x in rows if x['id'] in ['C04H','B01M'] and not x['exact']][:6])
(p/'index.html').write_text(Path('text_report.html.in').read_text('utf-8-sig').replace('DATAJSON',s.replace('</','<\\/')),'utf8')
with zipfile.ZipFile('MarkPicker_文字编辑实验.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for f in p.rglob('*'):
  if f.is_file():z.write(f,f.relative_to(p))
 for f in ['edit_mobile.py','mp_routes_fonts.py']:z.write(f,'scripts/'+f)

