from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.request import Request,urlopen
from html.parser import HTMLParser
import re,json,os,time
URL='https://malatyakuyumcular.net/'
class Parser(HTMLParser):
 def __init__(self): super().__init__(); self.parts=[]; self.skip=0
 def handle_starttag(self,tag,attrs):
  if tag in ('script','style'): self.skip+=1
 def handle_endtag(self,tag):
  if tag in ('script','style'): self.skip=max(0,self.skip-1)
 def handle_data(self,data):
  if not self.skip and data.strip(): self.parts.append(' '.join(data.split()))
NAMES=['Paketli Cumhuriyet 2.5','Paketli Ata Lira','Paketli Liralık','Paketli Yarım','Paketli Çeyrek','14 Ayar','22 Ayar Bilezik','24 Ayar Altın']
def parse(html):
 p=Parser(); p.feed(html); s=' '.join(p.parts); rows=[]
 for name in NAMES:
  m=re.search(re.escape(name)+r'\s+([\d.,]+|-)\s*(?:₺|TL)?\s+([\d.,]+|-)',s,re.I)
  if not m: raise ValueError('Kaynak biçimi değişti: '+name)
  rows.append([name,*m.groups()])
 date=re.search(r'Tarih\s*:?\s*(\d{2}\.\d{2}\.\d{4})',s); clock=re.search(r'Saat\s*:?\s*(\d{2}:\d{2}:\d{2})',s)
 ons=re.search(r'\bONS\s*:?\s*([\d.,]+)\s*(?:\$|USD)?',s,re.I)
   mkoa=re.search(r'''<span\b[^>]*\bid=["']has-value["'][^>]*>\s*([\d.,]+)\s*</span>''',html,re.I)
 return dict(ons=ons.group(1) if ons else None,mkoa=mkoa.group(1) if mkoa else None,rows=rows,sourceDate=date.group(1) if date else '',sourceTime=clock.group(1) if clock else '')
class Handler(SimpleHTTPRequestHandler):
 def do_GET(self):
  if self.path.split('?')[0]!='/api/prices': return super().do_GET()
  try:
   with urlopen(Request(URL,headers={'User-Agent':'Mozilla/5.0'}),timeout=12) as r: data=parse(r.read().decode(r.headers.get_content_charset() or 'utf-8',errors='replace'))
   status=200
  except Exception: data={'error':'Fiyat kaynağına ulaşılamadı.'}; status=502
  body=json.dumps(data,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(body)
if __name__=='__main__':
 os.chdir(os.path.dirname(os.path.abspath(__file__))); ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT',8000))),Handler).serve_forever()
