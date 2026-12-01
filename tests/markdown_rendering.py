"""Regression checks for the Markdown/MathJax conversion boundary.

Run after the site build: python tests/markdown_rendering.py
"""
from pathlib import Path
from base64 import b64decode
import json
import sys
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from build import Batch, md  # noqa: E402


sample = '''**空集（empty set）**没有任何元素。

> [!important] 分清 $\\varnothing$ 与 $\\{\\varnothing\\}$
> $\\varnothing\\subseteq A$，但是 $\\varnothing\\in A$ 不一定成立。

\\[x^2+1=0\\]

\\(x+y\\)

> $$\\frac{1}{2}
> +1$$

$$\\begin{aligned}
x&=1
\\end{aligned}$$

```tex
$not_a_formula$ **not strong**
```
'''
batch = Batch()
protected = batch.protect(sample, 'sample')
parsed = BeautifulSoup(md(protected), 'html.parser')
assert parsed.select_one('p > strong').get_text() == '空集（empty set）'
assert len(parsed.select('blockquote')[0].find_all('p', recursive=False)) == 2, 'callout title and body must be separate paragraphs'
assert len(batch.formulas) == 8, 'both dollar and LaTeX delimiters must be recognized'
assert all('>' not in item['tex'] for item in batch.formulas.values())
assert '$not_a_formula$ **not strong**' in parsed.select_one('pre code').get_text()

highlight = Batch()
highlight_sample = '前文。==注意 $A$ 与 **重点**==后文；`==代码==`，a == b。'
highlight_html = BeautifulSoup(md(highlight.protect(highlight_sample, 'highlight')), 'html.parser')
marked = highlight_html.select_one('p > mark')
assert marked and marked.select_one('strong').get_text() == '重点'
assert 'MATHPLACEHOLDER' in marked.get_text()
assert highlight_html.select_one('code').get_text() == '==代码=='
assert 'a == b' in highlight_html.get_text()

page = BeautifulSoup((ROOT / 'subjects/discrete-math/09-sets.html').read_text(encoding='utf8'), 'html.parser')
heading = page.find(id='61-空集')
assert heading is not None
intro = heading.find_next('p')
assert intro.select_one('strong').get_text() == '空集（empty set）'
assert '**空集' not in intro.get_text()
callout = next(box for box in page.select('.callout')
               if '三个永远正确的式子' in box.select_one('.callout-title').get_text())
assert callout.select_one('.callout-title').get_text(strip=True) == '三个永远正确的式子'
assert len(callout.select('.callout-content .math-inline')) == 6
assert all(node.select_one('svg') for node in callout.select('.math-inline'))
quote_page = BeautifulSoup((ROOT / 'subjects/discrete-math/11-set-identities.html').read_text(encoding='utf8'), 'html.parser')
quote_math = quote_page.find(class_='math-display', attrs={'data-tex': lambda value: value and 'A\\cup(\\sim A\\cap B)' in value})
assert quote_math and quote_math.name == 'div' and quote_math.find_parent(class_='callout-content')
assert '>' not in quote_math['data-tex']
note = next(mark for mark in quote_page.select('article.reading-content mark')
            if '减去并集' in mark.get_text())
assert '减去交集' in note.get_text() and '==' not in note.get_text()
math_headings = 0
for output in (ROOT / 'subjects').rglob('*.html'):
    document = BeautifulSoup(output.read_text(encoding='utf8'), 'html.parser')
    toc_data = document.select_one('#tocData')
    if not toc_data:
        continue
    for item in json.loads(toc_data.string):
        if '$' in item['title']:
            math_headings += 1
            assert '<svg' in item['html'], (output, item['title'])
    icon = document.select_one('link[rel="icon"]')
    brand = document.select_one('a.brand img')
    assert icon and brand and icon['href'] == brand['src'], output
    assert (output.parent / icon['href']).is_file(), output
    svg_icon = document.select_one('link[rel="icon"][type="image/svg+xml"]')
    assert svg_icon and (output.parent / svg_icon['href']).is_file(), output
    assert document.select_one('#tocExpandAll') and document.select_one('#tocCollapseAll'), output
    assert document.select_one('#navExpandAll') and document.select_one('#navCollapseAll'), output
assert math_headings > 0
favicon = ET.parse(ROOT / 'assets/brand-favicon.svg').getroot()
assert favicon.attrib['viewBox'] == '159 163 932 932'
embedded = next(iter(favicon)).attrib['{http://www.w3.org/1999/xlink}href'].split(',', 1)[1]
assert b64decode(embedded) == (ROOT / 'assets/brand-logo.png').read_bytes()
print('PASS: CJK emphasis, callout boundaries, four math delimiters, and rendered formulas')
