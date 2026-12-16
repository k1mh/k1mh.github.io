"""Render V2 selector offline with real assets and verify interaction."""
from pathlib import Path
import base64,re,os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1];pub=root/'public'
def html(route):
 h=(pub/route/'index.html').read_text().replace('<link rel="stylesheet" href="/style.css">','<style>'+(pub/'style.css').read_text()+'</style>').replace('<script src="/app.js" defer></script>','')
 h=re.sub(r'(src|srcset)="(/assets/[^\"]+)"',lambda m:m.group(1)+'="data:image/'+('png' if m.group(2).endswith('.png') else 'webp')+';base64,'+base64.b64encode((pub/m.group(2)[1:]).read_bytes()).decode()+'"',h)
 return h.replace('</body>','<script>'+(pub/'app.js').read_text()+'</script></body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 for route in ['', 'products']:
  page.set_content(html(route)); sel=page.locator('[data-bottle-selector]');choices=sel.locator('[data-bottle-choice]');assert choices.count()==5;assert sel.locator('.is-selected').count()==1
  for i in range(5):
   choice=choices.nth(i);choice.click();assert choice.get_attribute('aria-current')=='true';assert sel.locator('.is-selected').count()==1;assert sel.locator('[data-selected-size]').inner_text()==choice.get_attribute('data-size');assert sel.locator('[data-selected-link]').get_attribute('href')==choice.get_attribute('href');assert choice.locator('img').evaluate('(im)=>im.complete && im.naturalWidth>0')
  choices.nth(4).press('Home');assert choices.nth(0).get_attribute('aria-current')=='true';choices.nth(0).press('ArrowRight');assert choices.nth(1).get_attribute('aria-current')=='true'
  if route=='products':
   page.locator('.collection').screenshot(path=str(root/'tests'/'lineup-desktop.png'));
   page.set_viewport_size({'width':390,'height':844});choices.nth(4).click();assert sel.locator('[data-selected-size]').inner_text()=='2 L';assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');sel.screenshot(path=str(root/'tests'/'lineup-mobile.png'));
 assert not errors,errors
 b.close()
 result='PASS V2: offline Chromium, both selectors, all five bottle selections, detail links, image loading, keyboard controls and mobile horizontal scrolling.';print(result);(root/'tests'/'results.txt').open('a').write(result+'\n')
