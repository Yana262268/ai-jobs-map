"""Build a self-contained static entry page with useful HTML before JS runs."""
import base64
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'

def data_url(path):
    return 'data:image/svg+xml;base64,' + base64.b64encode(path.read_bytes()).decode()

def inline_script(value):
    return re.sub(r'</script', r'<\/script', value, flags=re.I)

def initial_cards(jobs):
    # Show several employers in the first paint; the app then applies its ranking.
    selected = []
    for company in ['腾讯', '字节跳动', '百度', '美团', '京东', '小米']:
        match = next((j for j in jobs if j['company'] == company), None)
        if match:
            selected.append(match)
    seen = {j['id'] for j in selected}
    selected.extend(j for j in jobs if j['id'] not in seen)
    esc = lambda value: html.escape(str(value or ''), quote=True)
    cards = []
    for j in selected[:16]:
        cards.append(
            '<article class="job"><div class="jobhead">'
            '<span class="logo palette0">%s</span><div class="jobname">'
            '<h3><a href="%s" target="_blank" rel="noopener noreferrer">%s</a></h3>'
            '<span>%s</span></div></div><div class="meta"><div class="facts">'
            '<span>%s</span><span>%s</span></div><div class="tags">'
            '<span class="tag palette0">%s</span></div></div>'
            '<div class="bottom"><span>%s</span><a href="%s" target="_blank" '
            'rel="noopener noreferrer">查看职位 →</a></div></article>' % (
                esc(j['company'][:1]), esc(j['url']), esc(j['title']), esc(j['company']),
                esc(j.get('loc')), esc(' / '.join(j.get('types', []))), esc(j.get('category')),
                esc((j.get('date') or '日期未标注') + ' ' + j.get('kind', '')),
                esc(j['url'])))
    return ''.join(cards)

def build():
    page = (ROOT / 'src/index.html').read_text()
    raw_data = (DIST / 'data.js').read_text()
    data = json.loads(raw_data.split('=', 1)[1].rstrip(';\n'))
    logo = data_url(DIST / 'tie.svg')
    page = page.replace('href="tie.svg"', 'href="' + logo + '"').replace('src="tie.svg"', 'src="' + logo + '"')
    page = page.replace('<link rel="stylesheet" href="main.css">', '<style>' + (DIST / 'main.css').read_text() + '</style>')
    for asset in ['sky.js', 'data.js', 'app.js']:
        tag = '<script src="%s" defer></script>' % asset
        assert tag in page, 'Template is missing ' + asset
        page = page.replace(tag, '')
    companies = len({j['company'] for j in data['jobs']})
    stats = '汇集 <strong>%s</strong> 家公司 · <strong>%s</strong> 个工作机会' % (format(companies, ','), format(len(data['jobs']), ','))
    page = page.replace('<p id="stats"></p>', '<p id="stats">' + stats + '</p>')
    page = page.replace('<div id="cards" class="cards"></div>', '<div id="cards" class="cards">' + initial_cards(data['jobs']) + '</div>')
    page = page.replace('<span id="updated"></span>', '<span id="updated">数据整理于 ' + html.escape(data['date'].replace('-', '.')) + '</span>')
    page = page.replace('打开 JavaScript 后即可浏览与筛选工作机会。', '当前展示部分岗位。开启 JavaScript 后可搜索、筛选和收藏全部岗位。')
    logos = {p.stem: data_url(p) for p in sorted((DIST / 'logos').glob('*.svg'))}
    bundle = '\n'.join([
        'window.JOB_LOGOS=' + json.dumps(logos, separators=(',', ':')) + ';',
        (DIST / 'sky.js').read_text(), raw_data, (DIST / 'app.js').read_text(),
    ])
    page = page.replace('</body>', '<script>\n' + inline_script(bundle) + '\n</script>\n</body>')
    assert not re.search(r'<script[^>]+src=|<link[^>]+(?:main\.css|tie\.svg)', page)
    (DIST / 'index.html').write_text(page)
    print('Built self-contained index: %s jobs, %s companies, %s bytes' % (len(data['jobs']), companies, len(page.encode())))

if __name__ == '__main__':
    build()
