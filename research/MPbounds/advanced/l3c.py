from pathlib import Path
import time
s=Path('l3b.py').read_text('utf-8-sig').replace("'b-","'v5-")
s=s.replace(';w,h=im.size',""" 
 while not (d/'ocr5.json').exists():time.sleep(3)
 meta['ocr']=json.loads((d/'ocr5.json').read_text('utf8'))
 w,h=im.size;""")
exec(s)
