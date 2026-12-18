"""Regression checks for lazy search and page-local SVG glyph reuse (after build)."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[1]
for page in [ROOT / 'index.html', *ROOT.glob('subjects/**/*.html')]:
    text = page.read_text(encoding='utf8')
    assert not re.search(r'<script[^>]+src="[^"]*search-data.js', text), page
    ids = re.findall(r'\bid="(hkb-glyph-\d+)"', text)
    assert len(ids) == len(set(ids)), (page, 'duplicate glyph definitions')
    references = re.findall(r'<use href="#(hkb-glyph-\d+)"', text)
    assert set(references) <= set(ids), (page, 'missing SVG glyph')
    if page.name == 'calculus.html':
        assert len(references) > 1000, 'long chapter should reuse formula paths'
        assert page.stat().st_size < 12_000_000, 'formula paths must stay shared'
print('PASS: search loads on demand; SVG references resolve within each page')
