"""Static smoke test: python tests/smoke.py (after build)."""
from pathlib import Path
from bs4 import BeautifulSoup
import json
import hashlib

root = Path(__file__).resolve().parents[1]
assert (root / '.nojekyll').is_file(), 'GitHub Pages must serve sources/*/_assets/'
report = json.loads((root / 'docs/conversion-report.json').read_text(encoding='utf8'))
assert report['total_documents'] == len(report['files'])
assert not report['warnings'] and not report['math_errors']

articles = []
for page in (root / 'subjects').rglob('*.html'):
    doc = BeautifulSoup(page.read_text(encoding='utf8'), 'html.parser')
    article = doc.select_one('article.reading-content')
    if not article:
        continue
    articles.append(page)
    diagrams = article.select('figure.concept-visual')
    images = article.select('img[src]')
    native = article.select('figure.archive-native')
    if page.parent.name not in ('computer-handbook', 'programming'):
        assert len(diagrams) + len(images) + len(native) >= 15, page
    assert all((fig.find('svg') or fig.find('table')) and fig.find('figcaption') and fig.parent.name != 'p' for fig in diagrams), page
    for image in images:
        assert (page.parent / image['src']).is_file(), (page, image['src'])
    link = article.select_one('.chapter-links a[href$="-mindmap.html"]')
    assert link, page
    map_page = page.parent / link['href']
    mindmap = BeautifulSoup(map_page.read_text(encoding='utf8'), 'html.parser')
    assert mindmap.select('details.map-branch a.map-leaf[href]'), map_page
    ids = {node['id'] for node in article.select('[id]')}
    for leaf in mindmap.select('a.map-leaf[href]'):
        file, anchor = leaf['href'].split('#', 1)
        assert (map_page.parent / file).resolve() == page.resolve()
        assert anchor in ids, (map_page, anchor)

assert len(articles) == report['total_documents']
linux_page = root / 'subjects' / 'computer-handbook' / '08-linux-commands.html'
assert linux_page in articles
linux_doc = BeautifulSoup(linux_page.read_text(encoding='utf8'), 'html.parser')
index_links = linux_doc.select('article.reading-content a[href^="#"]')
assert len(index_links) >= 21
assert all(linux_doc.select_one('[id="' + link['href'][1:] + '"]') for link in index_links)
for number, stem, output in (
    ('09', 'IA-32 AT&T汇编语言手册', 'ia32-att-assembly'),
    ('10', 'x86-64 AT&T汇编语言手册', 'x86-64-att-assembly'),
    ('11', 'x86-64 Intel汇编语言手册', 'x86-64-intel-assembly'),
):
    handbook_source = (root / 'sources' / 'computer-handbook' / f'{number} {stem}.md').read_text(encoding='utf8')
    programming_source = (root / 'sources' / 'programming' / f'{stem}.md').read_text(encoding='utf8')
    assert programming_source == handbook_source.replace(f'# {number} ', '# ', 1)
    for course, filename in (('computer-handbook', f'{number}-{output}.html'),
                             ('programming', f'{output}.html')):
        page = root / 'subjects' / course / filename
        assert page in articles
        document = BeautifulSoup(page.read_text(encoding='utf8'), 'html.parser')
        title = document.select_one('h1.page-title').get_text(strip=True)
        assert title.startswith(f'{number} ') == (course == 'computer-handbook')
        links = document.select('article.reading-content a[href^="#"]')
        assert len(links) >= 15
        assert all(document.find(id=link['href'][1:]) for link in links)
        overview = BeautifulSoup((page.parent / 'index.html').read_text(encoding='utf8'), 'html.parser')
        assert overview.select_one(f'a[href="{filename}"]')
programming_page = root / 'subjects' / 'programming' / 'cpp-stl-quick-reference.html'
programming_doc = BeautifulSoup(programming_page.read_text(encoding='utf8'), 'html.parser')
outline = programming_doc.select_one('article #全书目录').find_next_sibling('ul')
outline_links = outline.select('a[href^="#"]')
assert len(outline.find_all('li', recursive=False)) == 15
assert len(outline_links) >= 490
outline_targets = {link['href'][1:] for link in outline_links}
chapter_targets = {heading.select_one('.anchor-alias')['id'] for heading in
                   programming_doc.select('article.reading-content h2, article.reading-content h3')
                   if heading.get('id') != '全书目录'}
assert outline_targets == chapter_targets
assert all(programming_doc.find(id=target) for target in outline_targets)
assert programming_doc.select_one('#tocExpandAll').get_text(strip=True) == '一键展开'
assert programming_doc.select_one('#tocCollapseAll').get_text(strip=True) == '一键折叠'
assert all(item['visual_count'] >= 15 for key, item in report['files'].items()
           if not key.startswith(('computer-handbook/', 'programming/')))
requested = json.loads((root / 'docs/requested-import-report.json').read_text(encoding='utf8'))['selected']
assert len(requested) == 15
assert sum(item['referenced_images'] for item in requested) == 926
for item in requested:
    key = Path(item['source']).relative_to('sources').as_posix()
    assert (root / item['source']).is_file() and key in report['files'], item
expected = {'12-gas-theory.html': 40, '13-thermodynamics.html': 28,
            '14-oscillations.html': 42, '15-waves.html': 35}
for filename, image_count in expected.items():
    page = root / 'subjects' / 'physics' / filename
    assert page in articles
    doc = BeautifulSoup(page.read_text(encoding='utf8'), 'html.parser')
    images = doc.select('article.reading-content img[src]')
    assert len(images) == image_count, page
    chapter = filename.split('-', 1)[0]
    for image in images:
        published = (page.parent / image['src']).resolve()
        original_name = published.name[11:]  # 10-character path key plus a hyphen
        source = root / 'sources' / 'physics' / '_assets' / f'zip{chapter}' / 'images' / original_name
        key = f'physics/_assets/zip{chapter}/images/{original_name}'
        assert published.name.startswith(hashlib.sha1(key.encode()).hexdigest()[:10] + '-')
        assert source.read_bytes() == published.read_bytes(), image['src']
    assert len(doc.select('article.reading-content .math-inline, article.reading-content .math-display')) > 100, page
    assert len(doc.select('article.reading-content .callout')) >= 15, page

physics_pages = [BeautifulSoup((root / 'subjects' / 'physics' / filename).read_text(encoding='utf8'), 'html.parser')
                 for filename in expected]
widgets = [widget for page in physics_pages for widget in page.select('article figure.physics-widget')]
assert len(widgets) == 10
assert all(widget.select_one('svg[role="img"]') and widget.select_one('.physics-controls input[type="range"]')
           for widget in widgets)
assert physics_pages[0].select_one('article .inline-viz #maxwellPlot')
assert sum(bool(page.select_one('script[src$="physics-widgets.js"]')) for page in physics_pages) == 3

learning = []
scientific = []
traces = []
for page in articles:
    doc = BeautifulSoup(page.read_text(encoding='utf8'), 'html.parser')
    learning.extend(doc.select('article figure.learning-widget'))
    scientific.extend(doc.select('article figure.scientific-widget'))
    traces.extend(doc.select('article figure.trace-widget'))
assert len(learning) == 9
assert all(node.select_one('.scientific-controls input[type="range"]') for node in scientific)
assert all(node.select_one('.trace-controls button[data-step="next"]') for node in traces)
assert {node['data-kind'] for node in learning} == {'stepper', 'truth'}
for node in learning:
    assert node.select_one('svg[role="img"]') and node.select_one('.learning-controls')
    if node['data-kind'] == 'stepper':
        assert len(json.loads(node['data-states'])) >= 3
    else:
        assert len(json.loads(node['data-rows'])) in (4, 8)
archive = json.loads((root / 'docs/archive-import-report.json').read_text(encoding='utf8'))
assert len(archive['selected']) == 21
for item in archive['selected']:
    assert (root / item['source']).is_file(), item
    source_key = Path(item['source']).relative_to('sources').as_posix()
    assert report['files'][source_key]['source_image_count'] > 0, item
social = json.loads((root / 'docs/social-archive-import-report.json').read_text(encoding='utf8'))['selected']
assert len(social) == 8
assert sum(item['figures'] for item in social) == 682
assert sum(item['vectors'] for item in social) == 680
assert sum(item['raster_fallbacks'] for item in social) == 2
social_widgets = []
redrawn = 0
for item in social:
    key = Path(item['source']).relative_to('sources').as_posix()
    assert report['files'][key]['source_image_count'] == item['figures'], item
    page = next(page for page in articles if page.name == {
        '01': '01-world-law.html', '02': '02-political-science.html',
        '03': '03-economics.html', '04': '04-finance.html',
        '05': '05-investing.html', '06': '06-accounting.html',
        '07': '07-management.html', '08': '08-psychology.html',
    }[Path(item['source']).name[:2]])
    doc = BeautifulSoup(page.read_text(encoding='utf8'), 'html.parser')
    assert doc.select_one('script[src$="social-widgets.js"]'), page
    assert not doc.select('article a[href$=".html"][href*="_assets/"]'), page
    redrawn += sum('/assets/social-redrawn/' in '/' + img['src'] for img in doc.select('article img[src]'))
    if page.name == '05-investing.html':
        native = doc.select('article figure.invest-native')
        assert len(native) == 93, len(native)
        assert len(doc.select('article figure.invest-inline svg')) == 88
        assert len(doc.select('article figure.invest-table table')) == 2
        assert len(doc.select('article figure.invest-dashboard')) == 3
        assert not doc.select('article img[src$=".jpg"]')
        assert doc.select_one('script[src$="investment-native.js"]')
        assert all(fig.select_one('[data-invest-copy]') for fig in native)
        redrawn += len(doc.select('article figure.invest-inline svg'))
        redrawn += len(doc.select('article figure.invest-table table'))
        redrawn += len(doc.select('article figure.invest-dashboard[data-invest-panel="quote"]'))
    social_widgets.extend(doc.select('article figure.social-widget'))
assert len(social_widgets) == 43
assert redrawn == 680, redrawn
assert all(w.select_one('svg[role="img"]') and w.select_one('.social-original img[src]')
           and w.select_one('.social-controls') for w in social_widgets)
print(f'PASS: {len(articles)} articles, 8 social systems, 680 vector-derived figures, 43 social widgets, 93 investment DOM figures')
