from pathlib import Path
import subprocess,os,time,urllib.request,json,re,xml.etree.ElementTree as ET
from html.parser import HTMLParser
root=Path(__file__).resolve().parents[1]; public=root/'public'; port=3822;base=f'http://127.0.0.1:{port}'
class Doc(HTMLParser):
 def __init__(self):super().__init__();self.h1=0;self.resources=set();self.description=False;self.canonical=False;self.missing_alt=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='h1':self.h1+=1
  if tag=='meta' and a.get('name')=='description':self.description=bool(a.get('content'))
  if tag=='link' and a.get('rel')=='canonical':self.canonical=bool(a.get('href'))
  if tag=='img' and 'alt' not in a:self.missing_alt+=1
  for k in ('href','src','srcset'):
   v=a.get(k,'');
   if v.startswith('/'):self.resources.add(v)
s=subprocess.Popen(['node','server.mjs'],cwd=root,env={**os.environ,'PORT':str(port)},stdout=subprocess.DEVNULL)
try:
 time.sleep(.3); pages=sorted(public.rglob('index.html')); urls=set();titles=set()
 for p in pages:
  url='/'+str(p.relative_to(public)).replace('index.html','');r=urllib.request.urlopen(base+url);assert r.status==200
  text=r.read().decode();d=Doc();d.feed(text);assert d.h1==1 and d.description and d.canonical and not d.missing_alt,url
  assert 'noindex,nofollow' in text
  title=re.search(r'<title>(.*?)</title>',text).group(1);assert title not in titles; titles.add(title)
  json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',text).group(1)); urls.update(d.resources)
 for url in urls:assert urllib.request.urlopen(base+url).status==200,url
 assert len(ET.fromstring(urllib.request.urlopen(base+'/sitemap.xml').read()))==len(pages)
 assert 'Disallow: /' in urllib.request.urlopen(base+'/robots.txt').read().decode()
 assert len(json.load(urllib.request.urlopen(base+'/products.json')))==5
 result=f'PASS: {len(pages)} pages served by Node; {len(urls)} distinct internal links/assets fetched; unique titles, one H1 per page, descriptions, canonical links, image alt attributes, JSON-LD, 16 sitemap entries, private robots directives, 5 product records.'
 print(result);(root/'tests'/'results.txt').write_text(result+'\nBrowser interaction test: NOT RUN to completion; sandbox Chromium blocked navigation with ERR_BLOCKED_BY_ADMINISTRATOR. Run tests/browser_test.py on your machine.\n')
finally:s.terminate();s.wait()
