"""Actual Chrome/Chromium fonts (CDP), A–J fault injection and reader regression.

python tests/typography_browser.py [--channel chrome|msedge] [--out output/...json]
Requires Playwright and an installed browser (bundled Chromium by default).
"""
from pathlib import Path
import argparse
import functools
import http.server
import json
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = [
    'subjects/data-structures/02-linear-lists.html', 'subjects/data-structures/04-strings.html',
    'subjects/data-structures/05-arrays-generalized-lists.html', 'subjects/data-structures/06-trees.html',
    'subjects/discrete-math/01-propositional-logic.html', 'subjects/discrete-math/03-normal-forms.html',
    'subjects/physics/13-thermodynamics.html', 'subjects/physics/14-oscillations.html',
    'subjects/physics/17-wave-optics.html', 'subjects/programming/cpp-stl-quick-reference.html',
    'index.html', 'subjects/data-structures/index.html', 'subjects/data-structures/02-linear-lists-mindmap.html',
    'subjects/discrete-math/index.html', 'subjects/discrete-math/01-propositional-logic-mindmap.html',
    'subjects/physics/index.html', 'subjects/physics/13-thermodynamics-mindmap.html',
    'subjects/programming/index.html', 'subjects/programming/cpp-stl-quick-reference-mindmap.html',
]


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def translate_path(self, path):
        # Test an actual GitHub Pages-style project prefix as well as relative assets.
        return super().translate_path(path.removeprefix('/My_HTML_Knowledge_Base'))


parser = argparse.ArgumentParser(); parser.add_argument('--channel'); parser.add_argument('--out', default='output/typography-browser.json'); args = parser.parse_args()
server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{server.server_port}/My_HTML_Knowledge_Base/'
results = []


def probe(page):
    page.evaluate('''() => {
      const host=document.createElement('section');host.className='reading-content';host.id='fontProbe';
      host.innerHTML='<p id="cnProbe">中文阅读</p><p><span id="enProbe" class="font-latin">Linear List 123</span></p><pre><code id="monoProbe">int** arr[i] 中文注释</code></pre><p><code id="inlineProbe">int**</code></p><div class="callout"><div class="callout-title">标题 <code id="calloutProbe">arr[i]</code></div></div><table><tr><td><code id="tableProbe">next</code></td></tr></table><p><span id="italicProbe" class="font-latin" style="font-style:italic">Italic</span><span id="boldProbe" class="font-latin" style="font-weight:700">Bold</span><span id="boldItalicProbe" class="font-latin" style="font-weight:700;font-style:italic">Bold Italic</span></p>';
      host.insertAdjacentHTML('beforeend','<p><b id="semanticParent"><code class="semantic-code" id="semanticProbe">pTop</code></b></p>');
      document.querySelector('.page-main').append(host);
      host.getBoundingClientRect();
    }''')
    page.evaluate('document.fonts.ready')


def actual(page, selector):
    session = page.context.new_cdp_session(page); session.send('DOM.enable'); session.send('CSS.enable')
    doc = session.send('DOM.getDocument', {'depth': -1})
    node = session.send('DOM.querySelector', {'nodeId': doc['root']['nodeId'], 'selector': selector})
    fonts = session.send('CSS.getPlatformFontsForNode', {'nodeId': node['nodeId']})['fonts']; session.detach()
    return [{'family': f['familyName'], 'postscript': f.get('postScriptName'), 'custom': f['isCustomFont'], 'glyphs': f['glyphCount']} for f in fonts if f['glyphCount']]


def has(fonts, family):
    return any(f['family'] == family for f in fonts)


def assert_english(page, selector, stack='"Times New Roman", Times, Georgia, serif'):
    observed = actual(page, selector)
    assert observed and not any(font['custom'] for font in observed), (selector, observed)
    declared = page.locator(selector).first.evaluate('(e)=>getComputedStyle(e).fontFamily')
    assert declared == stack, (selector, declared, stack)
    # Compare actual faces with a system-only reference, also on Linux without TNR.
    page.locator(selector).first.evaluate('''(element, stack) => {
      const ref=document.createElement('span'),style=getComputedStyle(element);
      ref.id='englishReference';ref.textContent=element.textContent;
      ref.style.cssText='position:absolute;left:0;top:0';ref.style.fontFamily=stack;
      for(const key of ['fontWeight','fontStyle','fontSize','fontStretch','fontVariantCaps'])ref.style[key]=style[key];
      document.body.append(ref);ref.getBoundingClientRect();
    }''', stack)
    page.evaluate('document.fonts.ready')
    reference = actual(page, '#englishReference'); page.locator('#englishReference').evaluate('(e)=>e.remove()')
    faces = lambda fonts: sorted((font['family'], font['postscript'] or '', font['custom']) for font in fonts)
    assert faces(observed) == faces(reference), (selector, observed, reference)
    return observed


def code_family(page):
    families = [page.locator('#' + name).evaluate('(e)=>getComputedStyle(e).fontFamily') for name in ['monoProbe', 'inlineProbe', 'calloutProbe', 'tableProbe']]
    assert len(set(families)) == 1, families
    assert page.locator('#monoProbe').evaluate('(e)=>getComputedStyle(e).fontVariantLigatures') == 'none'
    widths = page.locator('#monoProbe').evaluate('''e=>{const c=document.createElement('canvas').getContext('2d');c.font='500 20px '+getComputedStyle(e).fontFamily;return ['iiii','WWWW','0000','->!='].map(t=>c.measureText(t).width)}''')
    assert max(widths) - min(widths) < .1, widths
    return families[0]


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True, **({'channel': args.channel} if args.channel else {}))
    browser_version = browser.version
    try:
        for scenario, blocked, mode, js in [
            ('A-normal', '', 'web', True), ('B-all-404', '.woff2', 'web', True),
            ('C-chinese-404', 'noto-sans-sc/', 'web', True), ('D-system-serif-fallback', '', 'web', True),
            ('E-code-404', 'maple-mono-cn/', 'web', True), ('F-stylesheet-404', '/fonts/fonts.css', 'web', True),
            ('G-no-JavaScript', '', 'web', False), ('H-system', '', 'system', True), ('I-legacy', '', 'legacy', True),
            ('corrupt-fonts', '.woff2', 'web', True), ('storage-denied', '', 'web', True),
        ]:
            context = browser.new_context(java_script_enabled=js, viewport={'width': 1440, 'height': 1000})
            if js:
                context.add_init_script(f"localStorage.setItem('hkb:font-mode','{mode}')")
                if scenario == 'storage-denied':
                    context.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('denied')}})")
            requests = []
            context.on('request', lambda req: requests.append(req.url) if '.woff2' in req.url else None)
            if blocked:
                context.route('**/*', lambda route: route.fulfill(status=200 if scenario == 'corrupt-fonts' else 404, body=b'corrupt font' if scenario == 'corrupt-fonts' else b'') if blocked in route.request.url else route.continue_())
            page = context.new_page(); page.goto(base + SAMPLES[0]); probe(page)
            if scenario == 'D-system-serif-fallback':
                page.evaluate('document.documentElement.style.setProperty("--font-english", \'"HKB Missing Serif", serif\')')
                page.evaluate('document.fonts.ready')
            assert page.locator('html').get_attribute('data-font-mode') == mode
            observed = {name: actual(page, '#' + selector) for name, selector in [('cn', 'cnProbe'), ('en', 'enProbe'), ('code', 'monoProbe')]}
            if mode != 'legacy':
                family = code_family(page)
                assert 'serif' in page.locator('#enProbe').evaluate('(e)=>getComputedStyle(e).fontFamily')
            else:
                family = page.locator('#monoProbe').evaluate('(e)=>getComputedStyle(e).fontFamily')
            for key, name, failure in [('cn', 'HKB Sans', 'C-chinese-404'), ('code', 'HKB Mono', 'E-code-404')]:
                expected = mode == 'web' and scenario not in {'B-all-404', 'F-stylesheet-404', 'corrupt-fonts', failure}
                assert has(observed[key], name) == expected, (scenario, key, observed)
            if mode != 'legacy':
                assert_english(page, '#enProbe', '"HKB Missing Serif", serif' if scenario == 'D-system-serif-fallback' else '"Times New Roman", Times, Georgia, serif')
            assert not any('/tinos/' in url or '/times-new-roman/' in url for url in requests), requests
            if mode in {'system', 'legacy'}:
                assert not requests, (scenario, requests)
            if scenario == 'A-normal':
                for selector in ['italicProbe', 'boldProbe', 'boldItalicProbe']:
                    assert_english(page, '#' + selector)
                # Character missing from the complete official cmap uses fallback.
                page.evaluate("document.querySelector('#cnProbe').textContent='𠀀'")
                page.evaluate('document.fonts.ready')
                missing = actual(page, '#cnProbe'); assert missing and not has(missing, 'HKB Sans'), missing
                results.append({'scenario': 'J-missing-character', 'fonts': missing})
            if scenario == 'I-legacy':
                assert page.locator('#semanticProbe').evaluate('(e)=>getComputedStyle(e).fontFamily') == page.locator('#semanticParent').evaluate('(e)=>getComputedStyle(e).fontFamily')
                baseline = [page.locator(s).first.evaluate('(e)=>getComputedStyle(e).fontFamily') for s in ['body', '.page-title', '.reading-content', '.reading-content pre', '.reading-content code', '.code-copy', '.font-latin']]
                page.evaluate("document.querySelectorAll('link[href*=\"typography.css\"],link[href*=\"fonts/fonts.css\"]').forEach(e=>e.remove())")
                assert baseline == [page.locator(s).first.evaluate('(e)=>getComputedStyle(e).fontFamily') for s in ['body', '.page-title', '.reading-content', '.reading-content pre', '.reading-content code', '.code-copy', '.font-latin']]
            results.append({'scenario': scenario, 'fonts': observed, 'code_family': family, 'woff2_requests': len(requests)})
            print('PASS:', scenario, observed, flush=True); context.close()

        context = browser.new_context(viewport={'width': 1440, 'height': 1000})
        page = context.new_page(); errors = []; page.on('pageerror', lambda error: errors.append(str(error)))
        for path in SAMPLES:
            assert (ROOT / path).is_file(), path
            page.goto(base + path); page.evaluate('document.fonts.ready')
            assert page.locator('#fontMode').count(), path
            if page.locator('.reading-content').count():
                code = page.locator('.reading-content code')
                if code.count():
                    assert 'HKB Mono' in code.first.evaluate('(e)=>getComputedStyle(e).fontFamily'), path
                latin = page.locator('.reading-content .font-latin')
                if latin.count():
                    assert_english(page, '.reading-content .font-latin')
            print('PASS: sample', path, flush=True)
        # Reader controls, persistence across pages and reset.
        page.goto(base + SAMPLES[0]); context.grant_permissions(['clipboard-read', 'clipboard-write'])
        original_code = page.locator('.code-panel pre code').first.text_content()
        page.locator('.code-copy').first.click()
        page.wait_for_function("document.querySelector('.code-copy-label').textContent==='已复制'")
        clipboard_code = page.evaluate('navigator.clipboard.readText()')
        # Windows clipboard text uses CRLF; compare logical line breaks and exact indentation.
        assert clipboard_code.replace('\r\n', '\n') == original_code.replace('\r\n', '\n'), (repr(clipboard_code[:150]), repr(original_code[:150]), len(clipboard_code), len(original_code))
        page.locator('#openTypography').click(); page.locator('#fontMode').select_option('system')
        page.goto(base + SAMPLES[1]); assert page.locator('html').get_attribute('data-font-mode') == 'system'
        page.reload(); assert page.locator('#fontMode').input_value() == 'system'
        page.locator('#openTypography').click(); page.locator('#fontRange').fill('22'); page.locator('#fontRange').dispatch_event('input')
        page.locator('#lineRange').fill('2'); page.locator('#lineRange').dispatch_event('input'); page.locator('#themeSetting').click()
        assert page.locator('html').get_attribute('data-theme') == 'dark'
        assert page.locator('html').evaluate("e=>e.style.getPropertyValue('--reading-size')") == '22px'
        page.locator('#restoreDefaults').click(); assert page.locator('#fontMode').input_value() == 'web'
        assert page.locator('#fontRange').input_value() == '19' and page.locator('#lineRange').input_value() == '1.85'
        page.locator('#closeTypography').click(); page.locator('#openSearch').click(); page.locator('#searchInput').fill('线性表')
        page.wait_for_function("document.querySelector('#searchResults a')")
        assert page.locator('#pageToc a').count() > 5 and page.locator('.sidebar a').count() > 10
        assert not errors, errors
        page.keyboard.press('Escape'); page.set_viewport_size({'width': 390, 'height': 844})
        page.goto(base + SAMPLES[2]); page.evaluate('document.fonts.ready')
        web_width = page.evaluate('document.documentElement.scrollWidth')
        page.evaluate("document.documentElement.dataset.fontMode='legacy'"); page.evaluate('document.fonts.ready')
        legacy_width = page.evaluate('document.documentElement.scrollWidth')
        assert web_width <= max(392, legacy_width + 2), ('New narrow-screen overflow', web_width, legacy_width)
        results.append({'scenario': 'narrow-screen-comparison', 'viewport': 390, 'web_scroll_width': web_width, 'legacy_scroll_width': legacy_width})
        page.evaluate("document.documentElement.dataset.fontMode='web'"); page.evaluate('document.fonts.ready')
        screenshot = ROOT / args.out.replace('.json', '-mobile.png'); screenshot.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(screenshot))
        page.set_viewport_size({'width': 1440, 'height': 1000}); page.goto(base + SAMPLES[2]); page.evaluate('document.fonts.ready')
        page.screenshot(path=str(ROOT / args.out.replace('.json', '-desktop.png')))
        results.append({'scenario': 'samples-and-reader-controls', 'pages': len(SAMPLES), 'page_errors': errors})
        context.close()
        # Saved invalid preferences and iPad desktop UA are enhancements, not prerequisites.
        context = browser.new_context(user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15', has_touch=True)
        context.add_init_script("localStorage.setItem('hkb:font-mode','invalid');Object.defineProperty(navigator,'platform',{get:()=> 'MacIntel'});Object.defineProperty(navigator,'maxTouchPoints',{get:()=>5})")
        page = context.new_page(); page.goto(base + SAMPLES[0])
        assert page.locator('html').get_attribute('data-font-platform') == 'ipad' and page.locator('#fontMode').input_value() == 'web'
        context.close(); results.append({'scenario': 'invalid-storage-and-iPad-detection', 'passed': True})
        # File scheme reading has the same independent system path.
        context = browser.new_context(); context.add_init_script("localStorage.setItem('hkb:font-mode','system')")
        page = context.new_page(); page.goto((ROOT / SAMPLES[0]).as_uri()); probe(page); code_family(page)
        context.close(); results.append({'scenario': 'local-file-system', 'passed': True})
    finally:
        browser.close(); server.shutdown()

out = ROOT / args.out; out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({'browser': args.channel or 'chromium', 'browser_version': browser_version, 'results': results}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('PASS: actual fonts, A–J failures, styles, modes, reader regression; report', out)
