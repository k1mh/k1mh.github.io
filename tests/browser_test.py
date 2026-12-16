import subprocess,time,re,json,sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
server=subprocess.Popen(['node','server.mjs'],cwd=root,env={**os.environ,'PORT':'3821'},stdout=subprocess.PIPE,stderr=subprocess.PIPE)
base='http://127.0.0.1:3821'; results=[]; errors=[]
try:
 time.sleep(.5)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox'])
  page=browser.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('response',lambda r:errors.append(f'{r.status}: {r.url}') if r.status>=400 and r.url.startswith(base) else None)
  routes=[str(x.relative_to(root/'public')).replace('index.html','') for x in (root/'public').rglob('index.html')]
  for route in routes:
   resp=page.goto(base+'/'+route,wait_until='load');assert resp.status==200,route
   assert page.locator('h1').count()==1,route
   assert page.locator('meta[name=description]').get_attribute('content'),route
   assert page.locator('link[rel=canonical]').get_attribute('href').endswith('/'+route),route
   json.loads(page.locator('script[type="application/ld+json"]').text_content())
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),route
   for a in page.locator('a[href^="/"]').evaluate_all('(els)=>els.map(e=>e.getAttribute("href"))'):
    assert a.lstrip('/') in routes,(route,a)
  results.append(f'{len(routes)} routes: HTTP 200, single H1, metadata, parseable JSON-LD, internal links and desktop width passed')
  page.goto(base+'/',wait_until='load');page.wait_for_timeout(1200);page.screenshot(path=str(root/'tests'/'desktop.png'));
  for y in range(0, page.evaluate('document.body.scrollHeight'),550):page.evaluate('(y)=>window.scrollTo({top:y,behavior:"instant"})',y);page.wait_for_timeout(90)
  page.wait_for_timeout(700);assert page.locator('.reveal:not(.in)').count()==0
  page.evaluate('window.scrollTo({top:0,behavior:"instant"})');page.wait_for_timeout(500);assert page.evaluate('scrollY')==0
  page.screenshot(path=str(root/'tests'/'homepage.png'),full_page=True)
  results.append('Homepage: scroll down/up, reveal animations and desktop screenshots passed')
  page.goto(base+'/shop/',wait_until='load');page.wait_for_timeout(200);page.locator('#search').fill('500');assert page.locator('#shop-products .product-card:visible').count()==1;page.locator('[data-add="500ml"]').click();assert page.locator('#cart-total').text_content()=='$0.50';page.locator('[data-delta="1"]').click();assert page.locator('#cart-total').text_content()=='$1.00';page.reload(wait_until='load');page.wait_for_timeout(200);assert page.locator('#cart-total').text_content()=='$1.00';page.locator('#filter').select_option('large');assert page.locator('#shop-products .product-card:visible').count()==3;page.locator('#checkout').click();assert 'No order' in page.locator('#checkout-result').text_content();assert page.locator('#cart-total').text_content()=='$0.00';results.append('Shop: search, filter, add, quantity, persistence and demo checkout passed')
  page.goto(base+'/contact/',wait_until='load');page.locator('[name=name]').fill('Test User');page.locator('[name=email]').fill('test@example.com');page.locator('[name=message]').fill('Test message');page.locator('button[type=submit]').click();assert 'Nothing was sent' in page.locator('#contact-result').text_content();results.append('Contact: local form validation and preview passed')
  page.set_viewport_size({'width':390,'height':844});
  for route in routes:
   page.goto(base+'/'+route,wait_until='domcontentloaded');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),('mobile overflow',route)
  page.goto(base+'/',wait_until='load');page.wait_for_timeout(1100);page.screenshot(path=str(root/'tests'/'mobile.png'));page.locator('.menu-toggle').click();assert page.locator('#nav').is_visible();page.locator('#nav a').first.click();assert page.url.endswith('/about/');results.append('390px mobile: all routes fit viewport; menu open and navigation passed')
  page.set_viewport_size({'width':768,'height':1024});page.goto(base+'/',wait_until='load');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');results.append('768px tablet homepage passed viewport width check')
  page.emulate_media(reduced_motion='reduce');page.reload(wait_until='load');assert page.locator('html').get_attribute('class') is None;results.append('Reduced-motion mode: scroll reveal disabled')
  browser.close()
 assert not errors,errors
 results.append('No JavaScript page errors or failed local HTTP resources observed.')
finally:
 server.terminate();server.wait(timeout=5)
 print('\n'.join(results))
 (root/'tests'/'results.txt').write_text('\n'.join(results)+'\n'+('\n'.join(errors) if errors else ''))
