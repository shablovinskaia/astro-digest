#!/usr/bin/env python3
"""Mechanical editorial checks; scientific accuracy still requires full-text review."""
import argparse, json, re
from bs4 import BeautifulSoup as B
from pathlib import Path

def words(fragment):
    return len(B(fragment, 'html.parser').get_text(' ', strip=True).split())

def check(d):
    errors, warnings, articles = [], [], []
    kinds = {s.get('kind', 'main') for s in d['sections']}
    if 'imageweek' not in kinds and not d.get('image_section_exception'):
        errors.append('Missing scientific image section or explicit absence explanation')
    for section in d['sections']:
        for a in section['articles']:
            if section.get('kind', 'main') != 'main':
                continue
            short, long = words(a['summary_html']), words(a.get('detail_html', ''))
            ratio = round(long / max(short, 1), 2)
            row = dict(id=a['id'], summary_words=short, detail_words=long,
                       ratio=ratio, figures=len(a.get('figures', [])))
            articles.append(row)
            prefix = a['id'] + ': '
            if not 55 <= short <= 130:
                errors.append(prefix + 'summary must have 55–130 words')
            if not 3 <= ratio <= 5:
                errors.append(prefix + 'detail must be 3–5 times the summary length')
            if len(B(a.get('detail_html', ''), 'html.parser').select('h3')) < 3:
                errors.append(prefix + 'detail needs data, method/results, and limitations subsections')
            if not a.get('figures') and not a.get('figure_exception'):
                errors.append(prefix + 'missing original figure or documented exception')
            if a.get('full_text_status') != 'reviewed':
                errors.append(prefix + 'main analysis requires reviewed full text')
            if not a.get('source_url', '').startswith('https://'):
                errors.append(prefix + 'missing full-text provenance')
            for f in a.get('figures', []):
                if 'html' not in f and not all(f.get(k) for k in ('src','alt','source_url','caption')):
                    errors.append(prefix + 'incomplete figure attribution')
    warnings.append('Word counts and structure do not certify scientific accuracy or Russian prose quality.')
    return dict(errors=errors, warnings=warnings, main_articles=articles)

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('input'); p.add_argument('--report')
    args = p.parse_args(); result = check(json.loads(Path(args.input).read_text()))
    if args.report: Path(args.report).write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(bool(result['errors']))
