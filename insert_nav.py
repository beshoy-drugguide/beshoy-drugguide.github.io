# -*- coding: utf-8 -*-
import json, os, html
os.chdir('/tmp/bkam')
slices = json.load(open('/tmp/slices.json'))
LETTER_NAME = {'alif':'الألف','ba':'الباء','ta':'التاء','tha':'الثاء','jeem':'الجيم','hah':'الحاء','kha':'الخاء',
 'dal':'الدال','thal':'الذال','ra':'الراء','zay':'الزاي','seen':'السين','sheen':'الشين','sad':'الصاد','dad':'الضاد',
 'tah':'الطاء','zah':'الظاء','ain':'العين','ghain':'الغين','fa':'الفاء','qaf':'القاف','kaf':'الكاف','lam':'اللام',
 'meem':'الميم','nun':'النون','ha':'الهاء','waw':'الواو','ya':'الياء','other':'أخرى'}

def page_url(slug, p):
    return f'/browse/{slug}.html' if p == 1 else f'/browse/{slug}-{p}.html'

STYLE_A = 'color:#1d3557;font-weight:700;text-decoration:none'
STYLE_B = 'color:#2a9d8f;text-decoration:none'

def block(slug, p, idx, part):
    name = LETTER_NAME.get(slug, '')
    rows = []
    rows.append(f'<div style="margin-bottom:8px"><a href="{page_url(slug,p)}" style="{STYLE_A}">كل الأدوية بحرف {name}</a> <span style="color:#8a97a6">·</span> <a href="/browse/" style="{STYLE_A}">تصفح كل الحروف</a></div>')
    navs = []
    if idx > 0:
        f, n = part[idx-1]
        navs.append(f'<span>السابق: <a href="/d/{f}" style="{STYLE_B}">{html.escape(n)}</a></span>')
    if idx + 1 < len(part):
        f, n = part[idx+1]
        navs.append(f'<span>التالي: <a href="/d/{f}" style="{STYLE_B}">{html.escape(n)}</a></span>')
    if navs:
        rows.append('<div style="display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap">' + ''.join(navs) + '</div>')
    inner = '\n'.join(rows)
    return ('<nav class="bk-az" aria-label="تصفح بالحرف" style="max-width:900px;margin:26px auto 34px;padding:16px 18px 14px;'
            'border-top:1px solid #e2e8f0;font-family:Cairo,system-ui,-apple-system,Tahoma,sans-serif;font-size:14px;line-height:1.95;'
            'color:#16202b;direction:rtl;text-align:right">\n' + inner + '\n</nav>\n')

where = {}
for key, part in slices.items():
    slug, p = key.split('|'); p = int(p)
    for idx, (f, n) in enumerate(part):
        where[f] = (slug, p, idx)

assert len(where) == 27633, len(where)
done = 0; skipped = []
import re as _re
NAVRE = _re.compile(r'<nav class="bk-az".*?</nav>\n', _re.S)
for f, (slug, p, idx) in where.items():
    path = 'd/' + f
    s = open(path, encoding='utf-8').read()
    s2 = NAVRE.sub('', s)
    i = s2.rfind('</main>')
    if i < 0:
        i = s2.rfind('</body>')
    if i < 0:
        skipped.append(f); continue
    blk = block(slug, p, idx, slices[f'{slug}|{p}'])
    s2 = s2[:i] + blk + s2[i:]
    if s2 != s:
        open(path, 'w', encoding='utf-8').write(s2)
    done += 1
print('updated:', done, 'skipped:', len(skipped), skipped[:5])
