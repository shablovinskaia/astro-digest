#!/usr/bin/env python3
"""Collect ALL new/cross-listed announcements; no keyword prefilter."""
import argparse,json,urllib.request,re,datetime
from bs4 import BeautifulSoup
p=argparse.ArgumentParser();p.add_argument('--start',required=True);p.add_argument('--end',required=True);p.add_argument('--output',required=True);a=p.parse_args()
start=datetime.date.fromisoformat(a.start);end=datetime.date.fromisoformat(a.end)
url='https://arxiv.org/list/astro-ph/recent?show=2000'
req=urllib.request.Request(url,headers={'User-Agent':'AstroDigest/1.0 (research metadata collection)'})
s=BeautifulSoup(urllib.request.urlopen(req,timeout=60).read(),'html.parser');rows={};days=[]
for dl in s.select('dl'):
 h=dl.find('h3')
 if not h:continue
 match=re.search(r'\w+, (\d+ \w+ \d{4})',h.get_text())
 if not match:continue
 date=datetime.datetime.strptime(match[1],'%d %b %Y').date()
 if not start<=date<=end:continue
 days.append(str(date))
 for dt in dl.find_all('dt'):
  dd=dt.find_next_sibling('dd');id=re.search(r'\d{4}\.\d{4,5}',dt.get_text())
  if not id or not dd:continue
  rows[id[0]]={'arxiv_id':id[0],'announcement_date':str(date),'title':dd.select_one('.list-title').get_text(' ',strip=True).removeprefix('Title:').strip(),'metadata':dd.get_text(' ',strip=True),'url':'https://arxiv.org/abs/'+id[0]}
# Recent endpoint is bounded: fail rather than silently claiming historical coverage.
expected={str(start+datetime.timedelta(days=i)) for i in range((end-start).days+1) if (start+datetime.timedelta(days=i)).weekday()<5}
missing=sorted(expected-set(days));result={'source':url,'days':sorted(days),'missing_weekdays':missing,'complete':not missing,'count':len(rows),'articles':list(rows.values())}
open(a.output,'w').write(json.dumps(result,ensure_ascii=False,indent=2))
if missing:raise SystemExit('Incomplete announcement coverage; inspect holidays/delays or supply archived lists: '+','.join(missing))
