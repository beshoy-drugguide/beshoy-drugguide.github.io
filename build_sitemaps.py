# -*- coding: utf-8 -*-
import json, os, re, math, subprocess
os.chdir('/tmp/bkam')
BASE='https://beshoy-drugguide.github.io/'
TODAY='2026-12-26T11:00:00+02:00'
out=subprocess.run(['git','log','--format=%x00%cI','--name-only'],capture_output=True,text=True).stdout
cur=None; last={}
for line in out.split('\n'):
    if line.startswith('\x00'): cur=line[1:].strip()
    elif line.strip():
        p=line.strip()
        if p not in last: last[p]=cur
drugs=sorted([f for f in os.listdir('d') if f.endswith('.html')],
             key=lambda f:(int(re.match(r'(\d+)',f).group(1)), f))
urls=[(BASE, TODAY), (BASE+'browse/', TODAY)]
for f in sorted(os.listdir('browse')):
    if f.endswith('.html'):
        urls.append((BASE+'browse/'+f, TODAY))
for f in drugs:
    urls.append((BASE+'d/'+f, last.get('d/'+f, TODAY)))
print('total urls:', len(urls))
N=10
per=math.ceil(len(drugs)/N)
drug_urls=[u for u in urls if '/d/' in u[0]]
head_urls=[u for u in urls if '/d/' not in u[0]]
os.makedirs('sitemaps', exist_ok=True)
chunks=[]
for i in range(N):
    part = (head_urls if i==0 else []) + drug_urls[i*per:(i+1)*per]
    name=f'sitemaps/sitemap-{i+1}.xml'
    lm=max(d for u,d in part)
    with open(name,'w',encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u,d in part:
            f.write(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n')
        f.write('</urlset>\n')
    chunks.append((name,len(part),lm,os.path.getsize(name)))
for c in chunks: print(c)
print('TOTAL:', sum(c[1] for c in chunks))
with open('sitemap.xml','w',encoding='utf-8') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for name,n,lm,sz in chunks:
        f.write(f'  <sitemap><loc>{BASE}{name}</loc><lastmod>{lm}</lastmod></sitemap>\n')
    f.write('</sitemapindex>\n')
print('index bytes:', os.path.getsize('sitemap.xml'))
