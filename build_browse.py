# -*- coding: utf-8 -*-
import json, os, re, math, html

ROOT = '/tmp/bkam'
os.chdir(ROOT)
BASE = 'https://beshoy-drugguide.github.io'

LETTERS = [
    ('ا','alif'),('ب','ba'),('ت','ta'),('ث','tha'),('ج','jeem'),('ح','hah'),('خ','kha'),
    ('د','dal'),('ذ','thal'),('ر','ra'),('ز','zay'),('س','seen'),('ش','sheen'),('ص','sad'),
    ('ض','dad'),('ط','tah'),('ظ','zah'),('ع','ain'),('غ','ghain'),('ف','fa'),('ق','qaf'),
    ('ك','kaf'),('ل','lam'),('م','meem'),('ن','nun'),('ه','ha'),('و','waw'),('ي','ya'),
]
LETTER_SET = {l for l,_ in LETTERS}
LETTER_NAME = {'ا':'الألف','ب':'الباء','ت':'التاء','ث':'الثاء','ج':'الجيم','ح':'الحاء','خ':'الخاء',
 'د':'الدال','ذ':'الذال','ر':'الراء','ز':'الزاي','س':'السين','ش':'الشين','ص':'الصاد','ض':'الضاد',
 'ط':'الطاء','ظ':'الظاء','ع':'العين','غ':'الغين','ف':'الفاء','ق':'القاف','ك':'الكاف','ل':'اللام',
 'م':'الميم','ن':'النون','ه':'الهاء','و':'الواو','ي':'الياء','أخرى':'أخرى'}

PER_PAGE = 300

def norm(s):
    s = (s or '').strip()
    s = s.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ٱ','ا')
    s = re.sub('[\u064B-\u0652\u0640]', '', s)
    return s

# data
items = []
for i in range(8):
    items += json.load(open(f'index-{i}.json'))
files = [f for f in os.listdir('d') if f.endswith('.html')]
fmap = {}
for f in files:
    m = re.match(r'(\d+)', f)
    if m: fmap.setdefault(int(m.group(1)), f)

recs = []
seen_files = set()
byid = {}
for it in items:
    byid[int(it[0])] = it
for iid, f in fmap.items():
    it = byid.get(iid)
    if it:
        en = it[1] or ''; ar = (it[2] or '').strip(); price = it[5]
    else:
        txt = open('d/'+f, encoding='utf-8', errors='ignore').read(4000)
        m = re.search(r'<title>(.*?)</title>', txt, re.S)
        ar = re.sub(r'\s*—.*$', '', m.group(1)).strip() if m else f
        en = ''; price = None
    n = norm(ar)
    letter = n[:1] if n[:1] in LETTER_SET else 'أخرى'
    recs.append({'id':iid,'en':en,'ar':ar or en,'file':f,'letter':letter,'sort':n or en,'price':price})
    seen_files.add(f)
print('files not covered:', len(files) - len(seen_files))

groups = {}
for r in recs:
    groups.setdefault(r['letter'], []).append(r)
for k in groups:
    groups[k].sort(key=lambda r:(r['sort'], r['id']))

print('total recs:', len(recs), 'groups:', len(groups))

CSS = """
:root{--nv:#1d3557;--tl:#2a9d8f;--bg:#f6f8fb;--tx:#16202b;--mut:#5b6b7c;--ln:#e2e8f0}
*{box-sizing:border-box}
body{margin:0;font-family:Cairo,system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;background:var(--bg);color:var(--tx);line-height:1.6}
a{color:var(--nv);text-decoration:none}
a:hover{text-decoration:underline}
.top{background:var(--nv);color:#fff;padding:12px 16px;display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap}
.top a{color:#fff;font-weight:700}
.top .hs{flex:1;min-width:200px}
.top input{width:100%;padding:8px 12px;border-radius:10px;border:0;font-family:inherit;font-size:15px}
.wrap{max-width:980px;margin:0 auto;padding:16px}
h1{font-size:22px;margin:14px 0 4px}
.sub{color:var(--mut);font-size:14px;margin:0 0 14px}
.letters{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px;padding:0;list-style:none}
.letters a{display:block;min-width:42px;text-align:center;background:#fff;border:1px solid var(--ln);border-radius:10px;padding:8px 10px;font-weight:700;color:var(--nv)}
.letters a.on{background:var(--nv);color:#fff;border-color:var(--nv)}
.letters .cnt{display:block;font-size:11px;font-weight:400;color:var(--mut)}
.letters a.on .cnt{color:#cfe3f5}
ol.az{list-style:none;margin:0;padding:0;background:#fff;border:1px solid var(--ln);border-radius:14px;overflow:hidden}
ol.az li{border-bottom:1px solid var(--ln)}
ol.az li:last-child{border-bottom:0}
ol.az a{display:flex;justify-content:space-between;gap:10px;padding:11px 14px;font-weight:600}
ol.az .p{color:var(--tl);font-weight:700;white-space:nowrap;font-size:14px}
.pager{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin:18px 0 8px}
.pager a,.pager span{min-width:38px;text-align:center;padding:7px 10px;border-radius:10px;border:1px solid var(--ln);background:#fff;font-weight:700}
.pager span.cur{background:var(--nv);color:#fff;border-color:var(--nv)}
.pager span.dots{border:0;background:transparent}
footer{color:var(--mut);font-size:13px;text-align:center;padding:22px 16px}
"""

def head(title, desc, canonical):
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index,follow">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap">
<link rel="icon" href="/icons/favicon.ico" sizes="any">
<style>{CSS}</style>
</head>
<body>
<header class="top">
  <a href="/">بكام</a>
  <form class="hs" action="/" method="get"><input type="search" name="q" placeholder="ابحث عن دوا…" aria-label="بحث في الأدوية"></form>
</header>
<div class="wrap">
"""

FOOT = """</div>
<footer>بكام — دليل الأدوية المصري · <a href="/">الصفحة الرئيسية</a> · <a href="/browse/">تصفح بالحرف</a></footer>
</body>
</html>
"""

def letters_nav(current=None, counts=None):
    out = ['<ul class="letters">']
    out.append('<li><a href="/browse/"' + (' class="on"' if current is None else '') + '>كل الحروف</a></li>')
    for ch, slug in LETTERS:
        c = (counts or {}).get(ch, 0)
        cls = ' class="on"' if current == ch else ''
        out.append(f'<li><a href="/browse/{slug}.html"{cls}>{ch}<span class="cnt">{c}</span></a></li>')
    if (counts or {}).get('أخرى'):
        cls = ' class="on"' if current == 'أخرى' else ''
        out.append(f'<li><a href="/browse/other.html"{cls}>أخرى<span class="cnt">{counts["أخرى"]}</span></a></li>')
    out.append('</ul>')
    return '\n'.join(out)

counts = {k: len(v) for k, v in groups.items()}

def pager_html(slug, page, npages):
    def url(p):
        return f'/browse/{slug}.html' if p == 1 else f'/browse/{slug}-{p}.html'
    parts = []
    if page > 1:
        parts.append(f'<a href="{url(page-1)}" rel="prev">السابق</a>')
    show = list(range(1, npages+1))
    last = 0
    for p in show:
        if last and p - last > 1:
            parts.append('<span class="dots">…</span>')
        parts.append(f'<span class="cur">{p}</span>' if p == page else f'<a href="{url(p)}">{p}</a>')
        last = p
    if page < npages:
        parts.append(f'<a href="{url(page+1)}" rel="next">التالي</a>')
    return '<nav class="pager" aria-label="صفحات الحرف">' + ''.join(parts) + '</nav>'

pages_written = []
drug_slice = {}   # file -> (slug, page, index_in_page, slice_list)

for ch, slug in LETTERS + [('أخرى','other')]:
    lst = groups.get(ch, [])
    npages = max(1, math.ceil(len(lst)/PER_PAGE))
    for p in range(1, npages+1):
        part = lst[(p-1)*PER_PAGE:p*PER_PAGE]
        for idx, r in enumerate(part):
            drug_slice[r['file']] = (slug, p, idx, part)
        name = LETTER_NAME[ch]
        fname = f'browse/{slug}.html' if p == 1 else f'browse/{slug}-{p}.html'
        canonical = f'{BASE}/{fname}'
        if ch == 'أخرى':
            title = 'أدوية بأسماء لاتينية أو أرقام — بكام' + (f' — صفحة {p}' if p > 1 else '')
            desc = 'أصناف في دليل بكام اسمها مش بيبدأ بحرف عربي (أسماء إنجليزية أو أرقام).'
        else:
            title = f'أدوية بحرف {name} — بكام' + (f' — صفحة {p}' if p > 1 else '')
            desc = f'كل الأدوية المصرية اللي اسمها يبدأ بحرف {name} في دليل بكام' + (f' — صفحة {p} من {npages}.' if p > 1 else f' — {len(lst)} صنف.')
        h = [head(title, desc, canonical), letters_nav(ch, counts)]
        h.append(f'<h1>أدوية بحرف {name}</h1>')
        h.append(f'<p class="sub">{len(lst)} صنف · صفحة {p} من {npages}</p>')
        h.append('<ol class="az">')
        for r in part:
            pr = f"{r['price']:g} ج.م" if isinstance(r['price'], (int, float)) and r['price'] else ''
            h.append(f'<li><a href="/d/{r["file"]}"><span>{html.escape(r["ar"])}</span><span class="p">{pr}</span></a></li>')
        h.append('</ol>')
        if npages > 1:
            h.append(pager_html(slug, p, npages))
        h.append(FOOT)
        open(fname, 'w', encoding='utf-8').write('\n'.join(h))
        pages_written.append((fname, len(part)))

# browse index
h = [head('تصفح الأدوية بالحرف — بكام', 'كل أصناف دليل الأدوية المصري مرتبة بالحرف الأول من الاسم.', f'{BASE}/browse/'), letters_nav(None, counts)]
h.append('<h1>تصفح الأدوية بالحرف</h1>')
h.append(f'<p class="sub">{len(recs)} صنف مرتبين بالحرف الأول من الاسم العربي.</p>')
h.append('<ol class="az">')
for ch, slug in LETTERS + [('أخرى','other')]:
    lst = groups.get(ch, [])
    if not lst: continue
    h.append(f'<li><a href="/browse/{slug}.html"><span>حرف {LETTER_NAME[ch]}</span><span class="p">{len(lst)} صنف</span></a></li>')
h.append('</ol>')
h.append(FOOT)
open('browse/index.html','w',encoding='utf-8').write('\n'.join(h))
pages_written.append(('browse/index.html', len(recs)))

print('browse pages written:', len(pages_written))
slices = {}
for ch, slug in LETTERS + [('أخرى','other')]:
    lst = groups.get(ch, [])
    npages = max(1, math.ceil(len(lst)/PER_PAGE))
    for p in range(1, npages+1):
        part = lst[(p-1)*PER_PAGE:p*PER_PAGE]
        slices[f'{slug}|{p}'] = [[r['file'], r['ar']] for r in part]
json.dump(slices, open('/tmp/slices.json','w'), ensure_ascii=False)
json.dump({k:[v[0],v[1],v[2]] for k,v in drug_slice.items()}, open('/tmp/drug_slice.json','w'))
print('drug_slice entries:', len(drug_slice))
