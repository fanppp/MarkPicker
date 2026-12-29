from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch()
 page=b.new_page(viewport={'width':1300,'height':880})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(Path('L3/index.html').resolve().as_uri(),wait_until='domcontentloaded')
 assert page.locator('section').count()==13
 page.locator('a[href="#s2"]').click()
 page.locator('#s2 details summary').last.click()
 page.locator('#s2 figure a[href="2/v5-layer.png"]').click()
 page.wait_for_function('document.querySelector("dialog img").naturalWidth===3072')
 page.get_by_text('黑底',exact=True).click()
 print(page.locator('dialog img').evaluate('e=>e.style.background'))
 page.locator('dialog button').last.click()
 assert not errors,errors
 print('OK gallery')
 b.close()
