from pathlib import Path
import hashlib,json,sys,cv2,numpy as np
d=Path.cwd().parent
src=list(d.glob('*v2.pptx'))+list(d.glob('*v2*.md'))+list(d.glob('MarkerPictures/fixed/*.jpg'))+[d/'MarkerPictures/moving/0.jpg']+list(d.glob('MarkPicker/docs/*.md'))+[x for x in d.glob('MarkPicker/entry/src/main/ets/**/*.ets') if x.stem in ('History','Template','Index','Renderer','Photos','Recognition')]
Path('manifest.json').write_text(json.dumps(dict(inputs={x.relative_to(d).as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in src},python=sys.version.split()[0],numpy=np.__version__,opencv=cv2.__version__),ensure_ascii=False,indent=2),encoding='utf8')
