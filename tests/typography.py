"""Semantic preservation, CSS validity, font artifacts and template coverage.

python tests/typography.py [--baseline <git-ref>]
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import sys
from bs4 import BeautifulSoup
import tinycss2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from build_fonts import verify
from typography import annotate_prose

parser = argparse.ArgumentParser(); parser.add_argument('--baseline'); args = parser.parse_args()
manifest = verify()
fonts = [entry for entry in manifest['files'] if entry['path'].endswith('.woff2')]
assert {f['family'] for f in fonts} == {'HKB Sans', 'HKB Mono'}
assert manifest['english'] == {'family': 'Times New Roman', 'source': 'system', 'fallbacks': ['Times', 'Georgia', 'serif'], 'self_hosted': False}
assert not list((ROOT / 'assets/fonts/tinos').glob('*'))
assert not any('tinos' in entry['path'].lower() for entry in manifest['files'])
assert all('Tinos' not in source['file'] for source in manifest['sources'])
version = hashlib.sha256(b''.join((ROOT / name).read_text(encoding='utf-8').encode('utf-8') for name in ['assets/style.css', 'assets/typography.css', 'assets/app.js', 'assets/fonts/fonts.css'])).hexdigest()[:12]
for name in ['assets/typography.css', 'assets/fonts/fonts.css']:
    css = (ROOT / name).read_text(encoding='utf-8')
    nodes = tinycss2.parse_stylesheet(css, skip_whitespace=True, skip_comments=True)
    assert not [n for n in nodes if n.type == 'error'], name
    for node in nodes:
        if node.content and node.type in {'qualified-rule', 'at-rule'}:
            declarations = tinycss2.parse_declaration_list(node.content, skip_whitespace=True, skip_comments=True)
            assert not [d for d in declarations if d.type == 'error'], name
    assert 'https://' not in css and '!important' not in css and not re.search(r'\*\s*\{', css)

fixture = BeautifulSoup('<p>中文 Linear List 123 <code>int** next arr[i]</code><span class="math-inline">x + y</span><svg><text>SVG Text</text></svg></p>', 'html.parser')
before = fixture.get_text(); svg = str(fixture.svg); code = str(fixture.code); math = str(fixture.select_one('.math-inline'))
annotate_prose(fixture)
assert fixture.get_text() == before and str(fixture.svg) == svg and str(fixture.code) == code and str(fixture.select_one('.math-inline')) == math
assert fixture.select_one('.font-latin').get_text() == 'Linear List 123'
again = str(fixture); annotate_prose(fixture); assert str(fixture) == again

pages = [ROOT / 'index.html', *sorted((ROOT / 'subjects').rglob('*.html'))]
count = 0
for path in pages:
    soup = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
    # Standalone embedded experiments retain their own intentional visual design.
    if not soup.select_one('#typePanel'):
        continue
    assert soup.html['data-font-mode'] == 'web', path
    assert {o['value'] for o in soup.select('#fontMode option')} == {'web', 'system', 'legacy'}, path
    for stylesheet in ['typography.css', 'fonts/fonts.css']:
        link = next(l for l in soup.select('link[rel="stylesheet"]') if stylesheet in l['href'])
        assert (path.parent / link['href'].split('?')[0]).is_file(), path
        assert link['href'].endswith('?v=' + version), ('stale or platform-dependent cache version', path)
    assert not soup.select('code .font-latin, pre .font-latin, svg .font-latin, .math-inline .font-latin, .math-display .font-latin'), path
    article = soup.select_one('.reading-content')
    if args.baseline and article:
        previous = subprocess.run(['git', 'show', args.baseline + ':' + path.relative_to(ROOT).as_posix()], cwd=ROOT, capture_output=True, check=True).stdout.decode('utf-8')
        old = BeautifulSoup(previous, 'html.parser').select_one('.reading-content')
        assert article.get_text() == old.get_text(), ('article text changed', path)
        assert [e.get_text() for e in article.select('pre code')] == [e.get_text() for e in old.select('pre code')], ('code changed', path)
        assert [str(e) for e in article.select('svg')] == [str(e) for e in old.select('svg')], ('SVG changed', path)
        assert [str(e) for e in article.select('.math-inline, .math-display')] == [str(e) for e in old.select('.math-inline, .math-display')], ('math changed', path)
        assert [e['src'] for e in article.select('img[src]')] == [e['src'] for e in old.select('img[src]')], path
    count += 1
print(f'PASS: {count} reader pages, modes, resource paths, CSS syntax, semantic boundaries' + (', original text/code/SVG/math/images unchanged' if args.baseline else ''))
