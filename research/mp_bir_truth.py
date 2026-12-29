from pathlib import Path
s=Path('gt_build.py').read_text('utf-8-sig')
s=s[:s.index('  records.append(rec)')].replace('for i in range(14):shutil.copyfile(paths[i],S/f\'local{i}.jpg\')','')
s=s.replace('def layer():',"""from io import BytesIO
truth=R/'bir'/'truth';truth.mkdir(exist_ok=True)
def layer():""").replace('def text(s,x,y',"""  if t>2 and items[-1]['relation']!='Frame':
   a.getchannel(3).crop(items[-1]['bbox_xyxy']).save(truth/f'{key}_{len(items)}.png')
def text(s,x,y""")
s+="""
  records.append(rec)
  buf=BytesIO();im.save(buf,'JPEG',quality=96,subsampling=0)
  assert buf.getvalue()==(R/'images'/(key+'.jpg')).read_bytes(),key
print('all 162 match',len(list(truth.glob('*.png'))))
"""
exec(s)
