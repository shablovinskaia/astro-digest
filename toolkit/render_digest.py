#!/usr/bin/env python3
"""Deterministic renderer. HTML fields contain trusted editorial fragments, never CSS/JS."""
import argparse,json,re,html
from pathlib import Path
from bs4 import BeautifulSoup as BS

def validate(d):
 assert d['schema_version']==1
 ids=set()
 for s in d['sections']:
  for x in [s]+s['articles']:
   assert re.fullmatch(r'[A-Za-z][\w-]*',x['id']) and x['id'] not in ids, 'Invalid/duplicate id'
   ids.add(x['id'])
  for a in s['articles']:
   for field in ['meta_html','summary_html','detail_html','links_html']:
    frag=BS(a.get(field,''),'html.parser')
    assert not frag.select('script,style,iframe,object,form'), 'Unsafe editorial HTML'
    for tag in frag.find_all(True):
     assert not any(k.lower().startswith('on') for k in tag.attrs)
     for key in ['href','src']:
      if tag.has_attr(key): assert not re.match(r'\s*(javascript|file):',tag[key],re.I)

def render(d,template):
 validate(d);esc=html.escape; sections=[]; toc=[]
 for s in d['sections']:
  cards=[]
  for a in s['articles']:
   aid=a['id']; title=esc(a['title']);toc.append(f'<li><a href="#{aid}">{title}</a></li>')
   figures=''.join(f['html'] if 'html' in f else '<figure><a href="'+esc(f['source_url'],quote=True)+'"><img loading="lazy" src="'+esc(f['src'],quote=True)+'" alt="'+esc(f['alt'],quote=True)+'"></a><figcaption>'+esc(f['caption'])+'</figcaption></figure>' for f in a.get('figures',[]))
   details=('<details class="deep-dive" id="detail-'+aid+'"><summary><span>Подробный разбор</span><span class="hint">данные · метод · выводы</span></summary><div class="detail-body">'+a['detail_html']+'</div></details>') if a.get('detail_html') else ''
   vote=f'<div class="rating" data-key="{aid}" data-title="{esc(a["title"],quote=True)}"><span>В следующих выпусках</span>'+''.join(f'<button type="button" data-value="{v}" aria-pressed="false">{label}</button>' for v,label in [('yes','Нужно'),('maybe','Иногда'),('no','Мимо')])+'</div>'
   cards.append(f'<article class="card" id="{aid}"><div class="eyebrow">{esc(a.get("label",""))}</div><h2>{title}</h2><p class="meta">{a.get("meta_html","")}</p><div class="lead">{a.get("summary_html","")}</div>{figures}{details}<div class="source-links">{a.get("links_html","")}</div>{vote}</article>')
  sections.append('<section id="'+s['id']+'"><h2>'+esc(s['title'])+'</h2>'+''.join(cards)+'</section>')
 values={'TITLE':esc(d['title']),'EDITION':esc(d['edition']),'INTRO':d['intro_html'],'NAV':'<nav>'+''.join(f'<a href="#{s["id"]}">{esc(s["title"])}</a>' for s in d['sections'])+'</nav>','TOC':'<ol class="toc">'+''.join(toc)+'</ol>','SECTIONS':''.join(sections),'FOOTER':d['footer_html'],'STORAGE_KEY':d['storage_key']}
 for k,v in values.items():template=template.replace('{{'+k+'}}',v)
 assert not re.search(r'{{[A-Z_]+}}',template)
 return template

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');a=p.parse_args();out=Path(a.output)
 if out.exists():raise SystemExit('Refusing to overwrite an existing edition; choose a fresh output path')
 out.write_text(render(json.loads(Path(a.input).read_text()),Path(__file__).with_name('template.html').read_text()))
 print(json.dumps({'output':str(out),'bytes':out.stat().st_size}))
