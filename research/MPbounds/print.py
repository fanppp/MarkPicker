from playwright.sync_api import sync_playwright
from pathlib import Path
import fitz
with sync_playwright() as pw:
 b=pw.chromium.launch()
 a=b.new_page(viewport={'width':1200,'height':1050})
 err=[]
 a.on('pageerror',lambda e:err.append(str(e)))
 a.goto(next(Path('.').glob('MarkPicker*.html')).resolve().as_uri())
 a.wait_for_function("document.querySelector('#diff').naturalWidth>0")
 a.select_option('#subject','grasssoft');a.select_option('#model','vit');a.select_option('#bg','white')
 a.wait_for_timeout(600)
 print(a.locator('#metric').inner_text(),err)
 assert a.evaluate("Array.from(document.images).filter(x=>x.id!='zoom').every(x=>x.naturalWidth>0)")
 a.locator('#result').click();assert a.locator('dialog').is_visible();a.keyboard.press('Escape');a.emulate_media(media='print')
 print(a.evaluate("""Array.from(document.querySelectorAll('section:not(#lab)')).map((s,i)=>{let a=s.querySelector('article'),f=s.querySelector('footer');let gap=()=>f.getBoundingClientRect().top-a.getBoundingClientRect().bottom;let l=0;while(gap()<16 && l++<22){a.style.fontSize=(15.5-.13*l)+'px';a.querySelectorAll('img').forEach(n=>n.style.height=(parseFloat(n.style.height)-2)+'px')}return [i+1,Math.round(gap())]})"""))
 a.pdf(path='MarkPicker_高保真边界实测.pdf',print_background=True,prefer_css_page_size=True)
 for n in [2,6,8,11,13]:
  a.locator('#s'+str(n)).screenshot(path='view'+str(n)+'.png')
 b.close()
doc=fitz.open('MarkPicker_高保真边界实测.pdf')
print(len(doc),[len(s.get_images()) for s in doc],sum(len(s.get_links()) for s in doc))
for i in [1,2,3,6,7,8,9,10,12,14]:
 doc[i-1].get_pixmap(matrix=fitz.Matrix(.48,.48)).save('pv%d.png'%i)
assert len(doc)==16

