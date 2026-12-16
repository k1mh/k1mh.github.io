"""Offline browser rendering and DOM interaction test. No URL navigation required."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import re,base64,json,os
root=Path(__file__).resolve().parents[1];pub=root/'public';results=[]
def html(route,js=True):
 h=(pub/route/'index.html').read_text();h=h.replace('<link rel="stylesheet" href="/style.css">','<style>'+(pub/'style.css').read_text()+'</style>');h=h.replace('<script src="/app.js" defer></script>','');h=re.sub(r'(src|srcset)="(/assets/[^\"]+)"',lambda m:m.group(1)+'="data:image/'+('png' if m.group(2).endswith('.png') else 'webp')+';base64,'+base64.b64encode((pub/m.group(2)[1:]).read_bytes()).decode()+'"',h)
 if js:
  # Only mocked product fetch/storage, for about:blank DOM testing.
  mock='<script>const store={}; Object.defineProperty(window,"localStorage",{value:{getItem:k=>store[k]||null,setItem:(k,v)=>{store[k]=v}}});window.fetch=async()=>({ok:true,json:async()=>'+(pub/'products.json').read_text()+'});</script>'
  h=h.replace('</body>',mock+'<script>'+(pub/'app.js').read_text()+'</script></body>')
 return h
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html(''),wait_until='load');page.wait_for_timeout(1300);page.screenshot(path=str(root/'tests'/'desktop.png'));
 for y in range(0,page.evaluate('document.body.scrollHeight'),500):page.evaluate('(y)=>window.scrollTo({top:y,behavior:"instant"})',y);page.wait_for_timeout(85)
 page.wait_for_timeout(700);assert page.locator('.reveal:not(.in)').count()==0
 page.evaluate('window.scrollTo({top:0,behavior:"instant"})');page.wait_for_timeout(300);page.screenshot(path=str(root/'tests'/'homepage.png'),full_page=True);results.append('Homepage: offline Chromium rendering, scroll down/up and scroll reveal passed')
 page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(400);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.screenshot(path=str(root/'tests'/'mobile.png'));page.locator('.menu-toggle').click();assert page.locator('#nav').is_visible();page.keyboard.press('Escape');assert not page.locator('#nav').is_visible();results.append('Mobile homepage: viewport, menu toggle and Escape passed')
 page.close();page=browser.new_page(viewport={'width':1440,'height':900});page.set_content(html('shop'),wait_until='load');page.wait_for_timeout(200);page.locator('#search').fill('500');assert page.locator('#shop-products .product-card:visible').count()==1;page.locator('[data-add="500ml"]').click();assert page.locator('#cart-total').text_content()=='$0.50';page.locator('[data-delta="1"]').click();assert page.locator('#cart-total').text_content()=='$1.00';assert page.evaluate('JSON.parse(localStorage.getItem("eau-kulen-demo-cart-v1"))["500ml"]')==2;page.locator('#search').fill('');page.locator('#filter').select_option('large');assert page.locator('#shop-products .product-card:visible').count()==3;page.locator('#checkout').click();assert 'No order' in page.locator('#checkout-result').text_content();assert page.locator('#cart-total').text_content()=='$0.00';results.append('Shop DOM: search, filter, add, quantity, mocked storage write and demo checkout passed')
 page.close();page=browser.new_page();page.set_content(html('contact'),wait_until='load');page.locator('[name=name]').fill('Test User');page.locator('[name=email]').fill('test@example.com');page.locator('[name=message]').fill('Test message');page.locator('button[type=submit]').click();assert 'Nothing was sent' in page.locator('#contact-result').text_content();results.append('Contact form DOM: local validation and confirmation passed')
 browser.close()
 assert not errors,errors
 print('\n'.join(results));(root/'tests'/'results.txt').open('a').write('\n'.join(results)+'\nOffline browser rendering uses inlined local assets; product fetch and storage mocked. Actual navigation and persistent browser storage across pages remain unverified.\n')
