#!/usr/bin/env python3
"""Cache exact original figures; preserve captions and source provenance."""
import argparse,json,hashlib,urllib.request,mimetypes
from pathlib import Path
from bs4 import BeautifulSoup as B
p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');p.add_argument('--assets',default='assets');a=p.parse_args();d=json.loads(Path(a.input).read_text());root=Path(a.output).parent;manifest=[]
for s in d['sections']:
 for article in s['articles']:
  for fig in article.get('figures',[]):
   frag=B(fig['html'],'html.parser') if 'html' in fig else None
   image=frag.find('img') if frag else None;url=image['src'] if image else fig['src']
   if not url.startswith('https://'):continue
   with urllib.request.urlopen(url,timeout=40) as res:
    content=res.read(20000001);mime=res.headers.get_content_type()
   if not mime.startswith('image/') or len(content)>20000000:raise ValueError('Invalid figure response')
   sha=hashlib.sha256(content).hexdigest();ext=mimetypes.guess_extension(mime) or '.bin';relative=Path(a.assets)/(sha[:20]+ext);dest=root/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(content)
   if image:image['src']=relative.as_posix();fig['html']=str(frag)
   else:fig['src']=relative.as_posix()
   manifest.append({'source':url,'path':relative.as_posix(),'sha256':sha,'mime':mime,'bytes':len(content)})
Path(a.output).write_text(json.dumps(d,ensure_ascii=False,indent=2));Path(a.output+'.images.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
