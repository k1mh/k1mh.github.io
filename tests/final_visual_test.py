from pathlib import Path
from playwright.sync_api import sync_playwright
import base64,re,os
root=Path(__file__).resolve().parents[1];pub=root/'public'
def html(route):
 h=(pub/route/'index.html').read_text().replace('<link rel="stylesheet" href="/style.css">','<style>'+(pub/'style.css').read_text()+'</style>').replace('<script src="/app.js" defer></script>','').replace('loading="lazy"','loading="eager"')
 h=re.sub(r'(src|srcset)="(/assets/[^\"]+)"',lambda m:m.group(1)+'="data:image/'+('png' if m.group(2).endswith('.png') else 'webp')+';base64,'+base64.b64encode((pub/m.group(2)[1:]).read_bytes()).decode()+'"',h)
 return h.replace('</body>','<script>'+(pub/'app.js').read_text()+'</script></body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce'); page.set_default_timeout(5000)
 for route in ['', 'products']:
  page.close(); page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce'); page.set_default_timeout(5000)
  page.set_content(html(route),wait_until='load',timeout=15000)
  result=page.evaluate('async()=>{const imgs=[...document.images];return await Promise.all(imgs.map(async i=>{try{await i.decode();return i.naturalWidth>0}catch{return false}}))}')
  assert all(result), (route,result)
  sel=page.locator('[data-bottle-selector]'); choices=sel.locator('[data-bottle-choice]')
  for i in range(5):
   c=choices.nth(i); c.evaluate('(e)=>e.click()'); assert c.get_attribute('aria-current')=='true'; assert sel.locator('[data-selected-size]').inner_text()==c.get_attribute('data-size');assert sel.locator('[data-selected-link]').get_attribute('href')==c.get_attribute('href')
  choices.nth(4).evaluate('(e)=>e.dispatchEvent(new KeyboardEvent("keydown",{key:"Home",bubbles:true}))');assert choices.nth(0).get_attribute('aria-current')=='true'
  choices.nth(1).evaluate('(e)=>e.click()')
  if route=='':
   assert page.locator('.footer-logo').evaluate('(e)=>getComputedStyle(e).backgroundColor')=='rgba(0, 0, 0, 0)'
   page.screenshot(path=str(root/'tests'/'Eau-Kulen-V5-Homepage.png'),full_page=True,timeout=15000)
   page.locator('.journal').screenshot(path=str(root/'tests'/'Eau-Kulen-V5-Journal.png'),timeout=15000)
   page.locator('footer').screenshot(path=str(root/'tests'/'Eau-Kulen-V5-Footer.png'),timeout=15000)
   page.set_viewport_size({'width':390,'height':844}); assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(root/'tests'/'Eau-Kulen-V5-Mobile.png'),full_page=True,timeout=15000);page.set_viewport_size({'width':1440,'height':900})
 b.close()
result='PASS: offline Chromium homepage and products: all images decoded; all five bottle choices update size and link; Home keyboard event; transparent footer styling; mobile viewport width.'
print(result);(root/'tests/results.txt').open('a').write(result+'\n')
