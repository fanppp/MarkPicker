from markdown_it import MarkdownIt
from pathlib import Path
from playwright.sync_api import sync_playwright
import fitz,zipfile,re
md=next(Path('.').glob('*.md'))
s=md.read_text(encoding='utf-8-sig').replace('算法与工程见第 6–11 页。发布判据与执行计划见第 12–15 页。','算法与工程见第 6–12 页。发布判据与执行计划见第 13–16 页。').replace('带内像素误差 P95 ≤20','支撑域像素误差 P95 ≤20')
md.write_text(s,encoding='utf8')
parts=re.split(r'\n---\s*\n',s)
assert len(parts)==17
css="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Microsoft YaHei',sans-serif;color:#202d39;background:#eaeef2}section{width:210mm;height:296.7mm;background:white;padding:15mm 16mm 14mm;margin:12px auto;position:relative;break-after:page}article{font-size:14.8px;line-height:1.72}header,footer{display:flex;justify-content:space-between;letter-spacing:1px;font-size:11px;color:#687986}header{border-bottom:2px solid #b2182a;padding-bottom:10px;margin-bottom:23px}footer{position:absolute;bottom:10mm;left:16mm;right:16mm}header b,footer b{color:#ae132c}h1,h2{color:#b20f28;letter-spacing:-.5px;line-height:1.32;font-size:1.64em;margin:.3em 0 .8em}h1{font-size:1.85em}h3{font-size:1.12em;color:#142539;margin:1.05em 0 .45em}p,ul,ol{margin:.62em 0}li{margin:.4em 0}ol,ul{padding-left:1.5em}table{border-collapse:collapse;width:100%;font-size:.94em;line-height:1.51;margin:.8em 0}td,th{padding:.5em .62em;border-bottom:1px solid #d5dde2;text-align:left}th{background:#233848;color:white}tr:nth-child(even){background:#f1f5f7}td:first-child{font-weight:bold;min-width:6em}blockquote{border-left:3px solid #bb1e37;margin:1em 0;padding:.48em 1em;background:#fbf3f3}a{color:#086485;text-decoration:underline;text-underline-offset:2px}strong{color:#172839}@media print{section{margin:0}body{background:white}}"""
m=MarkdownIt().enable('table')
html='<meta charset="utf-8"><title>MarkPicker · 方案二端侧商用可行性报告</title><style>'+css+'</style>'
for i,x in enumerate(parts):
 html+='<section><header><b>MarkPicker　 /　 技术预研</b><span>HarmonyOS　 ·　 端侧水印复刻</span></header><article>'+m.render(x)+'</article><footer><span>方案二　 /　 素材提取与分层重建</span><b>%02d　 /　 17</b></footer></section>'%(i+1)
with sync_playwright() as pw:
 b=pw.chromium.launch()
 p=b.new_page()
 p.set_content(html)
 print(p.evaluate("""()=>Array.from(document.querySelectorAll('section')).map(sec=>{let a=sec.querySelector('article'),f=sec.querySelector('footer'),sz=15.8;while(a.getBoundingClientRect().bottom>f.getBoundingClientRect().top-18&&sz>10){sz-=.15;a.style.fontSize=sz+'px'}return [Math.round(sz*10)/10,Math.round(f.getBoundingClientRect().top-a.getBoundingClientRect().bottom)]})"""))
 md.with_suffix('.html').write_text(p.content(),encoding='utf8')
 p.pdf(path=str(md.with_suffix('.pdf')),print_background=True,prefer_css_page_size=True)
 b.close()
doc=fitz.open(md.with_suffix('.pdf'))
print(len(doc),sum(len(i.get_links()) for i in doc))
assert len(doc)==17
for i,p in enumerate(doc):
 assert str(i+1).zfill(2) in p.get_text() and len(p.get_text())>300
 if i in (0,4,11,16):p.get_pixmap(matrix=fitz.Matrix(.55,.55)).save('review%d.png'%i)
with zipfile.ZipFile('MarkPicker_研究与实验包.zip','w',zipfile.ZIP_DEFLATED) as z:
 for x in ['bench.py','ring.py','reproduce.py','manifest.json',*Path('.').glob('*.csv'),md,md.with_suffix('.html'),md.with_suffix('.pdf')]:z.write(x)
