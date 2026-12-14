"""Latin prose runs, not code inference. Math, SVG and functional UI are opaque."""
import html
import re
from bs4 import NavigableString

LATIN = re.compile(r'[\x21-\x7e\u00a0-\u024f\u1e00-\u1eff]+(?:[ \t]+[\x21-\x7e\u00a0-\u024f\u1e00-\u1eff]+)*')
OPAQUE_TAGS = {'svg', 'math', 'mjx-container', 'script', 'style', 'pre', 'code', 'kbd', 'samp', 'textarea', 'button', 'input', 'select', 'option'}
OPAQUE_CLASSES = {'math-inline', 'math-display', 'inline-code', 'font-latin', 'font-ui', 'code-panel', 'learning-controls', 'trace-controls', 'social-step-actions', 'invest-toolbar', 'queens-controls'}


def latin_html(text):
    pieces = []; start = 0
    for match in LATIN.finditer(text):
        pieces.extend((html.escape(text[start:match.start()]), '<span class="font-latin">', html.escape(match.group()), '</span>'))
        start = match.end()
    pieces.append(html.escape(text[start:]))
    return ''.join(pieces)


def annotate_prose(soup):
    for node in list(soup.find_all(string=True)):
        if type(node) is not NavigableString:
            continue
        if any(parent.name in OPAQUE_TAGS or OPAQUE_CLASSES.intersection(parent.get('class', [])) for parent in node.parents):
            continue
        value = str(node); matches = list(LATIN.finditer(value))
        if not matches:
            continue
        start = 0
        for match in matches:
            if match.start() > start:
                node.insert_before(NavigableString(value[start:match.start()]))
            span = soup.new_tag('span', attrs={'class': 'font-latin'})
            span.string = match.group(); node.insert_before(span); start = match.end()
        if start < len(value):
            node.insert_before(NavigableString(value[start:]))
        node.extract()
