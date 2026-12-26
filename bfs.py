import os, re, collections, urllib.parse
os.chdir('/tmp/bkam')
HREF=re.compile(r'href="([^"#?]+)')
def local(url):
    p=urllib.parse.urlparse(url)
    if p.netloc and p.netloc!='beshoy-drugguide.github.io': return None
    path=p.path
    if not path.startswith('/'): return None
    if path.endswith('/'): path+='index.html'
    f=path.lstrip('/')
    if os.path.isfile(f) and f.endswith('.html'): return f
    return None
seen={'index.html':0}
q=collections.deque(['index.html'])
drugs=set(f for f in os.listdir('d') if f.endswith('.html'))
drug_depth={}
maxd=0
while q:
    cur=q.popleft(); d=seen[cur]
    if d>6: continue
    try: s=open(cur,encoding='utf-8',errors='ignore').read()
    except Exception: continue
    for h in set(HREF.findall(s)):
        f=local(h)
        if not f: continue
        if f not in seen:
            seen[f]=d+1; q.append(f)
        if f.startswith('d/') and (f not in drug_depth or drug_depth[f]>d+1):
            drug_depth[f]=d+1
print("pages visited:", len(seen))
print("drug pages reached:", len(drug_depth), "of", len(drugs))
unreached=[f for f in drugs if f not in drug_depth]
print("unreached drugs:", len(unreached), unreached[:5])
c=collections.Counter(drug_depth.values())
print("drug pages by depth:", dict(sorted(c.items())))
print("reached at depth<=4:", sum(v for k,v in c.items() if k<=4))
print("browse pages visited:", len([k for k in seen if k.startswith('browse/')]))
