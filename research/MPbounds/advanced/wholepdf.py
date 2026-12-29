from pathlib import Path
import fitz
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch()
 a=b.new_page(viewport={'width':1450,'height':930})
 a.goto(Path('Whole/index.html').resolve().as_uri())
 a.evaluate('document.querySelectorAll("img").forEach(i=>i.loading="eager")')
 a.wait_for_function('[...document.querySelectorAll("figure img")].every(i=>i.complete && i.naturalWidth>0)',timeout=100000)
 print(a.locator('section').count(),a.locator('figure img').count(),flush=True)
 a.locator('#s2 figure a').first.click()
 assert a.locator('dialog').is_visible()
 a.keyboard.press('Escape')
 a.emulate_media(media='print')
 a.pdf(path='Whole/Full.pdf',print_background=True,prefer_css_page_size=True)
 b.close()
doc=fitz.open('Whole/Full.pdf')
print(len(doc),[len(page.get_images()) for page in doc])
for i in (0,3,8):doc[i].get_pixmap(matrix=fitz.Matrix(.47,.47)).save(f'fullproof{i}.png')
