#!/usr/bin/env python3
"""Check local dashboard links and manifest-backed media before publishing."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import csv, json, sys

ROOT = Path(__file__).resolve().parents[1]

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.ids=set()
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if a.get('id'): self.ids.add(a['id'])
        for key in ('href','src','poster'):
            if a.get(key): self.links.append((tag,key,a[key]))

errors=[]
html=(ROOT/'index.html').read_text(encoding='utf-8')
for ch in html:
    if ord(ch)<32 and ch not in '\n\r\t': errors.append(f'HTML contains control character U+{ord(ch):04X}')
parser=Links(); parser.feed(html)
for tag,key,url in parser.links:
    u=urlparse(url)
    if u.scheme or url.startswith('//'): continue
    if u.fragment and not u.path:
        if u.fragment not in parser.ids: errors.append(f'broken anchor #{u.fragment}')
    elif u.path:
        target=(ROOT/u.path).resolve()
        if not target.exists(): errors.append(f'missing HTML {key}: {url}')

d=json.loads((ROOT/'data/runs.json').read_text(encoding='utf-8'))
for group in ('media','figures','downloads'):
    for obj in d[group]:
        keys={'media':['src','poster','source'],'figures':['src','pdf'],'downloads':['href']}[group]
        for key in keys:
            path=obj.get(key)
            if path and not path.startswith(('http://','https://')) and not (ROOT/path).is_file():
                errors.append(f'missing manifest {group} {key}: {path}')
for m in d['media']:
    if not (m.get('width',0)>0 and m.get('height',0)>0):
        errors.append(f"missing intrinsic video dimensions for {m.get('run')}")
init={f'Q{i}':f'assets/previews/Q{i}_flux_preview_initial.png' for i in (1,2,4,5,6)}
init.update({'Q3':'assets/previews/Q3_preview_initial.png','Q7':'assets/previews/Q7_flux_preview_partial_initial.png'})
for i in (8,9,10,11): init[f'Q{i}']=f'assets/initial/Q{i}_initial.png'
for run,path in init.items():
    if not (ROOT/path).is_file(): errors.append(f'missing run preview {run}: {path}')
csvpath=ROOT/'assets/data/run_matrix.csv'
if not csvpath.is_file(): errors.append('missing assets/data/run_matrix.csv')
else:
    rows=list(csv.DictReader(csvpath.open(encoding='utf-8')))
    if [r['run'] for r in rows] != [r['id'] for r in d['runs']]: errors.append('CSV run matrix does not match JSON manifest order/content')
for rel in ('assets/css/site.css','assets/js/dashboard.js','assets/favicon.svg','assets/reports/Q1_Q7_THIN_SHEET_RECONNECTION_RESEARCH.pdf'):
    if not (ROOT/rel).is_file() or (ROOT/rel).stat().st_size==0: errors.append(f'missing/empty required asset: {rel}')
for stem in ('web_seed_comparison','web_noise_comparison','web_mode_island','web_low_resistivity'):
    for ext in ('png','pdf'):
        rel=f'assets/figures/{stem}.{ext}'
        if not (ROOT/rel).is_file() or (ROOT/rel).stat().st_size==0: errors.append(f'missing/empty selected plot: {rel}')
if errors:
    print('\n'.join('FAIL: '+e for e in errors)); sys.exit(1)
print(f'PASS: {len(parser.links)} static references; {len(d["runs"])} runs; {len(d["media"])} movies; {len(d["figures"])} figures; matrix CSV consistent.')
