#!/usr/bin/env python3
import argparse,json,urllib.request,concurrent.futures
from pathlib import Path
from bs4 import BeautifulSoup as B
p=argparse.ArgumentParser();p.add_argument('file');p.add_argument('--network',action='store_true');a=p.parse_args();s=B(Path(a.file).read_text(),'html.parser');ids=[x['id'] for x in s.select('[id]')];errors=[]
if len(ids)!=len(set(ids)):errors.append('duplicate IDs')
for x in s.select('a[href^="#"]'):
 if x['href'][1:] not in ids:errors.append('broken anchor '+x['href'])
for name in ['expandAll','collapseAll','openCount','feedbackText','copyFeedback','feedbackStatus']:
 if name not in ids:errors.append('missing JS target '+name)
for image in s.select('img[src]'):
 src=image['src']
 if not src.startswith(('https://','data:')) and not (Path(a.file).parent/src).is_file():errors.append('missing local image '+src)
urls=sorted({x[k] for tag,k in [('a','href'),('img','src')] for x in s.select(tag+'['+k+']') if x[k].startswith('https:')});results=[]
if a.network:
 def check(u):
  try:
   with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'AstroDigest validation'}),timeout=25) as f:return {'url':u,'status':f.status,'type':f.headers.get('Content-Type')}
  except Exception as e:return {'url':u,'error':str(e)}
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(check,urls))
 errors.extend('network failure '+x['url'] for x in results if x.get('error'))
print(json.dumps({'structural_errors':errors,'images':len(s.select('img')),'details':len(s.select('.deep-dive')),'urls':results},ensure_ascii=False,indent=2))
if errors:raise SystemExit(1)
